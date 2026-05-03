from aiogram import Router, F, types, Bot
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey
from sqlalchemy.future import select
from database.database import async_session
from database.models import User, UserStatus, Match, GroupMember
from states import ChatState
from utils.matchmaking import matchmaker
from utils.filter import content_filter
import keyboards as kb
from datetime import datetime

router = Router()

def md_escape(text: str) -> str:
    for ch in r'\_*[]()~`>#+-=|{}.!':
        text = text.replace(ch, f'\\{ch}')
    return text

def build_connected_card(partner: User) -> str:
    from utils.level_system import get_display_name, get_streak_badge
    streak = get_streak_badge(partner)
    streak_part = f" {md_escape(streak)}" if streak else ""
    bio_line = f"\n_{md_escape(partner.bio)}_" if partner.bio else ""

    return (
        f"✅ *Berhasil Menemukan Teman Cerita\\!*\n\n"
        f"👤 *{md_escape(get_display_name(partner, short=False))}*{streak_part}"
        f"{bio_line}\n\n"
        f"_Sekarang kamu bisa cerita bareng\\!_"
    ).strip()


@router.message(F.text == "🔍 Cari Teman Cerita")
async def start_searching(message: types.Message, state: FSMContext, bot: Bot):
    user_id = message.chat.id

    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            await message.answer("Silakan daftar terlebih dahulu dengan perintah /start")
            return

        group_check = await session.execute(select(GroupMember).where(GroupMember.user_uuid == user.uuid))
        if group_check.scalar_one_or_none():
            await message.answer("Kamu tidak bisa mencari teman cerita saat sedang berada di dalam grup. Silakan keluar grup terlebih dahulu.")
            return

        if user.status == UserStatus.SEARCHING:
            await message.answer("⏳ Kamu sedang dalam antrian pencarian teman cerita. Tunggu sebentar ya...", reply_markup=kb.searching_menu)
            return

        if user.status == UserStatus.CHATTING:
            match_res = await session.execute(
                select(Match).where(
                    ((Match.user_a_uuid == user.uuid) | (Match.user_b_uuid == user.uuid)) &
                    (Match.ended_at == None)
                ).order_by(Match.started_at.desc())
            )
            match = match_res.scalars().first()

            if match:
                partner_uuid = match.user_b_uuid if match.user_a_uuid == user.uuid else match.user_a_uuid
                partner_res = await session.execute(select(User).where(User.uuid == partner_uuid))
                partner = partner_res.scalar_one_or_none()
                if partner:
                    from utils.level_system import get_display_name, get_streak_badge
                    streak = get_streak_badge(partner)
                    streak_part = f" {md_escape(streak)}" if streak else ""
                    bio_line = f"\n_{md_escape(partner.bio)}_" if partner.bio else ""
                    await message.answer(
                        f"💬 *Kamu Masih Memiliki Teman Cerita\\!*\n\n"
                        f"👤 *{md_escape(get_display_name(partner, short=False))}*{streak_part}"
                        f"{bio_line}\n\n",
                        reply_markup=kb.chat_controls,
                        parse_mode="MarkdownV2"
                    )
                else:
                    await message.answer("💬 Kamu masih memiliki teman cerita.", reply_markup=kb.chat_controls)
            else:
                user.status = UserStatus.IDLE
                await session.commit()
                await message.answer("Percakapan sebelumnya sudah berakhir. Mencari teman cerita baru...")
                await start_searching(message, state, bot)
            return

        user.status = UserStatus.SEARCHING
        await session.commit()
        user_uuid = user.uuid

    await state.set_state(ChatState.searching)
    msg = await message.answer("Sedang mencari teman cerita untukmu...", reply_markup=kb.searching_menu)
    await state.update_data(search_msg_id=msg.message_id)

    partner_uuid = await matchmaker.find_match(user_uuid)

    if partner_uuid:
        await connect_users(user_uuid, partner_uuid, bot, state.storage)
    else:
        await matchmaker.add_to_queue(user_uuid)


async def connect_users(user_a_uuid: str, user_b_uuid: str, bot: Bot, storage):
    async with async_session() as session:
        res_a = await session.execute(select(User).where(User.uuid == user_a_uuid))
        u_a = res_a.scalar_one()
        res_b = await session.execute(select(User).where(User.uuid == user_b_uuid))
        u_b = res_b.scalar_one()

        u_a.status = UserStatus.CHATTING
        u_b.status = UserStatus.CHATTING

        new_match = Match(user_a_uuid=user_a_uuid, user_b_uuid=user_b_uuid)
        session.add(new_match)
        await session.commit()

        tg_id_a = u_a.telegram_id
        tg_id_b = u_b.telegram_id

    key_a = StorageKey(chat_id=tg_id_a, user_id=tg_id_a, bot_id=bot.id)
    key_b = StorageKey(chat_id=tg_id_b, user_id=tg_id_b, bot_id=bot.id)

    data_a = await storage.get_data(key=key_a)
    data_b = await storage.get_data(key=key_b)

    if data_a and data_a.get("search_msg_id"):
        try: await bot.delete_message(chat_id=tg_id_a, message_id=data_a["search_msg_id"])
        except Exception: pass

    if data_b and data_b.get("search_msg_id"):
        try: await bot.delete_message(chat_id=tg_id_b, message_id=data_b["search_msg_id"])
        except Exception: pass

    await storage.set_state(key=key_a, state=ChatState.chatting_1on1)
    await storage.set_state(key=key_b, state=ChatState.chatting_1on1)
    await storage.update_data(key=key_a, data={})
    await storage.update_data(key=key_b, data={})

    await bot.send_message(tg_id_a, build_connected_card(u_b), reply_markup=kb.chat_controls, parse_mode="MarkdownV2")
    await bot.send_message(tg_id_b, build_connected_card(u_a), reply_markup=kb.chat_controls, parse_mode="MarkdownV2")


@router.callback_query(F.data == "cancel_search")
async def cancel_search(callback: types.CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id

    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == user_id))
        user = result.scalar_one_or_none()
        if user:
            await matchmaker.remove_from_queue(user.uuid)
            user.status = UserStatus.IDLE
            await session.commit()

    await state.set_state(ChatState.idle)
    await callback.message.edit_text("Pencarian dibatalkan.")
    await callback.answer()


@router.message(ChatState.chatting_1on1)
async def relay_message(message: types.Message, bot: Bot):
    MENU_BUTTONS = ["🔍 Cari Teman Cerita", "👨‍👩‍👧‍👦 Grup Cerita", "✏️ Profil"]

    if message.text in MENU_BUTTONS:
        await message.answer("Selesaikan atau batalkan percakapanmu terlebih dahulu sebelum mengakses menu lain.", reply_markup=kb.chat_controls)
        return

    text_to_check = message.text or message.caption or ""
    violations = content_filter.get_violations(text_to_check)
    if violations:
        bad_words = ", ".join(set(violations))
        await message.answer(f"Pesanmu mengandung kata terlarang ({bad_words}) dan tidak dikirim.")
        return

    async with async_session() as session:
        user_res = await session.execute(select(User).where(User.telegram_id == message.from_user.id))
        sender = user_res.scalar_one()
        user_uuid = sender.uuid
        from utils.level_system import get_display_name
        sender_name = get_display_name(sender)

        result = await session.execute(
            select(Match).where(
                ((Match.user_a_uuid == user_uuid) | (Match.user_b_uuid == user_uuid)) &
                (Match.ended_at == None)
            ).order_by(Match.started_at.desc())
        )
        match = result.scalars().first()

        if not match:
            await message.answer("Percakapan telah berakhir.", reply_markup=kb.main_menu)
            return

        partner_uuid = match.user_b_uuid if match.user_a_uuid == user_uuid else match.user_a_uuid

        partner_res = await session.execute(select(User).where(User.uuid == partner_uuid))
        partner = partner_res.scalar_one()
        partner_tg_id = partner.telegram_id

        levelup_msg = None
        streak_updated = False
        if not sender.is_admin:
            from utils.level_system import exp_for_message, get_level_info, update_user_streak, build_levelup_message
            earned = exp_for_message(message)
            old_level = get_level_info(sender.exp or 0)['level']
            sender.exp = (sender.exp or 0) + earned
            new_level = get_level_info(sender.exp)['level']
            streak_updated = update_user_streak(sender)
            await session.commit()
            if new_level > old_level:
                levelup_msg = build_levelup_message(sender, sender.exp)
        else:
            await session.commit()

    if streak_updated:
        try:
            from aiogram.types import ReactionTypeEmoji
            await bot.set_message_reaction(
                chat_id=message.chat.id,
                message_id=message.message_id,
                reaction=[ReactionTypeEmoji(type="emoji", emoji="🔥")]
            )
        except Exception:
            pass

    if levelup_msg:
        try:
            await message.answer(f"🎉 Kamu naik level!\n{levelup_msg}", parse_mode="Markdown")
            await bot.send_message(partner_tg_id, f"✨ {levelup_msg}", parse_mode="Markdown")
        except Exception:
            pass

    try:
        caption = message.caption or ""
        formatted_caption = f"{sender_name}: {caption}" if caption else f"{sender_name} mengirim lampiran"

        if message.text:
            await bot.send_message(partner_tg_id, f"{sender_name}: {message.text}")
        elif message.photo:
            await bot.send_photo(partner_tg_id, message.photo[-1].file_id, caption=formatted_caption)
        elif message.video:
            await bot.send_video(partner_tg_id, message.video.file_id, caption=formatted_caption)
        elif message.animation:
            await bot.send_animation(partner_tg_id, message.animation.file_id, caption=formatted_caption)
        elif message.voice:
            await bot.send_voice(partner_tg_id, message.voice.file_id, caption=formatted_caption)
        elif message.audio:
            await bot.send_audio(partner_tg_id, message.audio.file_id, caption=formatted_caption)
        elif message.document:
            await bot.send_document(partner_tg_id, message.document.file_id, caption=formatted_caption)
        elif message.sticker:
            await bot.send_message(partner_tg_id, f"{sender_name} mengirim stiker:")
            await bot.send_sticker(partner_tg_id, message.sticker.file_id)
        elif message.video_note:
            await bot.send_message(partner_tg_id, f"{sender_name} mengirim pesan video:")
            await bot.send_video_note(partner_tg_id, message.video_note.file_id)
        elif message.location:
            await bot.send_message(partner_tg_id, f"{sender_name} membagikan lokasi:")
            await bot.send_location(partner_tg_id, latitude=message.location.latitude, longitude=message.location.longitude)
        elif message.contact:
            await bot.send_message(partner_tg_id, f"{sender_name} membagikan kontak:")
            await bot.send_contact(partner_tg_id, phone_number=message.contact.phone_number, first_name=message.contact.first_name)
        else:
            await bot.send_message(partner_tg_id, f"{sender_name} mengirim tipe pesan yang tidak didukung.")
    except Exception:
        await message.answer("Partner tidak dapat menerima pesan (mungkin telah memblokir bot).")


@router.callback_query(F.data == "skip_chat")
async def skip_chat(callback: types.CallbackQuery, state: FSMContext, bot: Bot):
    user_id = callback.from_user.id

    async with async_session() as session:
        user_res = await session.execute(select(User).where(User.telegram_id == user_id))
        user_a = user_res.scalar_one_or_none()

        if not user_a:
            await callback.answer("Terjadi kesalahan.")
            return

        result = await session.execute(
            select(Match).where(
                ((Match.user_a_uuid == user_a.uuid) | (Match.user_b_uuid == user_a.uuid)) &
                (Match.ended_at == None)
            ).order_by(Match.started_at.desc())
        )
        match = result.scalars().first()

        if not match:
            await callback.answer("Tidak ada percakapan aktif.")
            await state.set_state(ChatState.idle)
            return

        partner_uuid = match.user_b_uuid if match.user_a_uuid == user_a.uuid else match.user_a_uuid
        match.ended_at = datetime.utcnow()

        res_b = await session.execute(select(User).where(User.uuid == partner_uuid))
        user_b = res_b.scalar_one()

        user_a.status = UserStatus.IDLE
        user_b.status = UserStatus.IDLE
        partner_tg_id = user_b.telegram_id
        await session.commit()

    partner_key = StorageKey(chat_id=partner_tg_id, user_id=partner_tg_id, bot_id=bot.id)
    await state.storage.set_state(key=partner_key, state=ChatState.idle)
    await state.storage.update_data(key=partner_key, data={})

    try:
        await bot.send_message(partner_tg_id, "Partner telah menghentikan percakapan. Kamu kembali ke menu utama.", reply_markup=kb.main_menu)
    except Exception: pass

    await state.clear()
    await callback.message.edit_text("Percakapan dihentikan. Mencari teman cerita baru...")
    await callback.answer()
    await start_searching(callback.message, state, bot)


@router.callback_query(F.data == "stop_chat")
async def stop_chat(callback: types.CallbackQuery, state: FSMContext, bot: Bot):
    user_id = callback.from_user.id

    async with async_session() as session:
        user_res = await session.execute(select(User).where(User.telegram_id == user_id))
        user_a = user_res.scalar_one_or_none()

        if not user_a:
            await callback.answer("Terjadi kesalahan.")
            return

        result = await session.execute(
            select(Match).where(
                ((Match.user_a_uuid == user_a.uuid) | (Match.user_b_uuid == user_a.uuid)) &
                (Match.ended_at == None)
            ).order_by(Match.started_at.desc())
        )
        match = result.scalars().first()

        if not match:
            await callback.answer("Tidak ada percakapan aktif.")
            await state.set_state(ChatState.idle)
            await callback.message.edit_text("Kamu kembali ke menu utama.")
            await callback.message.answer("Menu utama:", reply_markup=kb.main_menu)
            return

        partner_uuid = match.user_b_uuid if match.user_a_uuid == user_a.uuid else match.user_a_uuid
        match.ended_at = datetime.utcnow()

        res_b = await session.execute(select(User).where(User.uuid == partner_uuid))
        user_b = res_b.scalar_one()

        user_a.status = UserStatus.IDLE
        user_b.status = UserStatus.IDLE
        partner_tg_id = user_b.telegram_id
        await session.commit()

    partner_key = StorageKey(chat_id=partner_tg_id, user_id=partner_tg_id, bot_id=bot.id)
    await state.storage.set_state(key=partner_key, state=ChatState.idle)
    await state.storage.update_data(key=partner_key, data={})

    try:
        await bot.send_message(partner_tg_id, "Partner telah mengakhiri percakapan. Kamu kembali ke menu utama.", reply_markup=kb.main_menu)
    except Exception: pass

    await state.set_state(ChatState.idle)
    await callback.message.edit_text("Percakapan diakhiri.")
    await callback.message.answer("Kamu kembali ke menu utama.", reply_markup=kb.main_menu)
    await callback.answer()


@router.callback_query(F.data == "report_user")
async def report_user(callback: types.CallbackQuery):
    await callback.message.answer("Laporanmu telah diterima dan akan ditinjau oleh tim kami.")
    await callback.answer()