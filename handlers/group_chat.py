from aiogram import Router, F, types, Bot
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey
from sqlalchemy.future import select
from sqlalchemy import func, delete
from database.database import async_session
from database.models import User, Group, GroupMember, GroupStatus, UserStatus
from states import ChatState, Registration
from utils.logger import event_logger, error_logger
import keyboards as kb
from utils.filter import content_filter
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

router = Router()

def md_escape(text: str) -> str:
    for ch in r'\_*[]()~`>#+-=|{}.!':
        text = text.replace(ch, f'\\{ch}')
    return text


@router.message(F.text == "👨‍👩‍👧‍👦 Grup Cerita")
async def group_menu_handler(message: types.Message):
    user_id = message.from_user.id
    async with async_session() as session:
        user_res = await session.execute(select(User).where(User.telegram_id == user_id))
        user = user_res.scalar_one_or_none()
        if not user:
            await message.answer("Silakan daftar terlebih dahulu.")
            return

        result = await session.execute(
            select(GroupMember).where(GroupMember.user_uuid == user.uuid)
        )
        membership = result.scalar_one_or_none()
        
        if membership:
            group_res = await session.execute(select(Group).where(Group.uuid == membership.group_uuid))
            group = group_res.scalar_one()
            
            is_admin = group.admin_uuid == user.uuid
            is_open = group.status == GroupStatus.OPEN
            markup = kb.get_group_admin_keyboard(is_open) if is_admin else kb.group_member_controls
            role = "Admin" if is_admin else "Anggota"
            
            await message.answer(
                f"**Info Grup Kamu**\n\n"
                f"Nama Grup: **{group.name}**\n"
                f"Peranmu: {role}\n"
                f"Status: {group.status.value.upper()}\n\n"
                "Gunakan tombol di bawah untuk mengelola grup:",
                reply_markup=markup,
                parse_mode="Markdown"
            )
            return

    await message.answer(
        "**Menu Grup Cerita**\n\n"
        "Kamu bisa membuat grup baru (max 4 orang) atau mencari grup yang sedang terbuka.",
        reply_markup=kb.group_menu,
        parse_mode="Markdown"
    )


@router.callback_query(F.data == "toggle_group")
async def toggle_group_status(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    async with async_session() as session:
        user_res = await session.execute(select(User).where(User.telegram_id == user_id))
        user = user_res.scalar_one_or_none()
        if not user: return
        
        result = await session.execute(select(Group).where(Group.admin_uuid == user.uuid))
        group = result.scalar_one_or_none()
        
        if not group:
            await callback.answer("Hanya Admin yang bisa mengubah status grup.", show_alert=True)
            return

        if group.status == GroupStatus.OPEN:
            group.status = GroupStatus.CLOSED
            msg = "Grup sekarang **DITUTUP** (tidak ada anggota baru)."
        else:
            count_res = await session.execute(select(func.count(GroupMember.uuid)).where(GroupMember.group_uuid == group.uuid))
            if count_res.scalar() >= 4:
                await callback.answer("Grup sudah penuh (max 4 orang).", show_alert=True)
                return
            group.status = GroupStatus.OPEN
            msg = "Grup sekarang **DIBUKA** (anggota baru bisa bergabung)."
        
        await session.commit()
        
        is_open = group.status == GroupStatus.OPEN
        await callback.message.edit_text(
            f"**Status Berhasil Diubah!**\n\n{msg}",
            reply_markup=kb.get_group_admin_keyboard(is_open),
            parse_mode="Markdown"
        )
    await callback.answer()


@router.callback_query(F.data == "create_group")
async def create_group_start(callback: types.CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == user_id))
        user = result.scalar_one()
        if user.status != UserStatus.IDLE:
            await callback.answer("Kamu tidak bisa membuat grup saat sedang dalam pencarian atau percakapan.", show_alert=True)
            return

        check = await session.execute(select(GroupMember).where(GroupMember.user_uuid == user.uuid))
        if check.scalar_one_or_none():
            await callback.answer("Kamu sudah berada di dalam sebuah grup. Keluar dulu jika ingin membuat yang baru.", show_alert=True)
            return

    from utils.name_generator import get_group_suggestions
    suggestions = get_group_suggestions(3)
    await callback.message.answer(
        "Silakan masukkan nama grup yang ingin kamu buat atau pilih dari saran berikut:",
        reply_markup=kb.get_suggestion_keyboard(suggestions)
    )
    await state.set_state(Registration.entering_group_name)
    await callback.answer()


@router.message(Registration.entering_group_name, F.text == "🔄 Acak Nama Lain")
async def refresh_group_suggestions(message: types.Message):
    from utils.name_generator import get_group_suggestions
    suggestions = get_group_suggestions(3)
    await message.answer(
        "Berikut adalah saran nama grup lainnya:",
        reply_markup=kb.get_suggestion_keyboard(suggestions)
    )


@router.message(Registration.entering_group_name)
async def process_create_group(message: types.Message, state: FSMContext):
    group_name = message.text.strip()
    if len(group_name) < 3 or len(group_name) > 30:
        await message.answer("Nama grup harus antara 3-30 karakter. Coba lagi:")
        return

    violations = content_filter.get_violations(group_name)
    if violations:
        bad_words = ", ".join(set(violations))
        await message.answer(f"Nama grup ditolak karena mengandung kata terlarang ({bad_words}). Silakan pilih nama lain:")
        return

    async with async_session() as session:
        user_res = await session.execute(select(User).where(User.telegram_id == message.from_user.id))
        user = user_res.scalar_one()

        new_group = Group(admin_uuid=user.uuid, name=group_name)
        session.add(new_group)
        await session.flush()
        
        new_member = GroupMember(group_uuid=new_group.uuid, user_uuid=user.uuid)
        session.add(new_member)
        await session.commit()
        event_logger.info(f"GROUP_CREATE: {message.from_user.id} created group '{group_name}'")

    await message.answer(
        f"Grup **{group_name}** berhasil dibuat!\nKamu adalah Admin. Menunggu anggota lain bergabung...",
        reply_markup=kb.get_group_admin_keyboard(True),
        parse_mode="Markdown"
    )
    await message.answer("Memasuki ruang obrolan grup. Semua pesan teks/media yang kamu kirim di sini akan diteruskan ke grup.", reply_markup=kb.main_menu)
    await state.set_state(ChatState.chatting_group)


@router.callback_query(F.data == "join_group")
async def join_random_group(callback: types.CallbackQuery, state: FSMContext, bot: Bot):
    user_id = callback.from_user.id
    async with async_session() as session:
        u_res = await session.execute(select(User).where(User.telegram_id == user_id))
        user = u_res.scalar_one()
        if user.status != UserStatus.IDLE:
            await callback.answer("Kamu tidak bisa mencari grup saat sedang dalam pencarian atau percakapan.", show_alert=True)
            return

        check = await session.execute(select(GroupMember).where(GroupMember.user_uuid == user.uuid))
        if check.scalar_one_or_none():
            await callback.answer("Kamu sudah berada di dalam sebuah grup.", show_alert=True)
            return

        result = await session.execute(select(Group).where(Group.status == GroupStatus.OPEN))
        groups = result.scalars().all()
        
        target_group = None
        for group in groups:
            count_res = await session.execute(select(func.count(GroupMember.uuid)).where(GroupMember.group_uuid == group.uuid))
            count = count_res.scalar()
            if count < 4:
                target_group = group
                break
        
        if not target_group:
            await callback.message.answer("Tidak ada grup yang tersedia saat ini. Silakan buat grup baru!")
            await callback.answer()
            return

        new_member = GroupMember(group_uuid=target_group.uuid, user_uuid=user.uuid)
        session.add(new_member)
        if count + 1 >= 4:
            target_group.status = GroupStatus.CLOSED
        await session.commit()
        event_logger.info(f"GROUP_JOIN: {user_id} joined group '{target_group.name}'")

        await callback.message.answer(
            f"Berhasil bergabung ke grup **{target_group.name}**!",
            reply_markup=kb.group_member_controls,
            parse_mode="Markdown"
        )
        await state.set_state(ChatState.chatting_group)

        members_res = await session.execute(
            select(User.telegram_id)
            .join(GroupMember, User.uuid == GroupMember.user_uuid)
            .where(GroupMember.group_uuid == target_group.uuid)
        )
        from utils.level_system import get_display_name, get_streak_badge
        streak = get_streak_badge(user)
        streak_part = f" {md_escape(streak)}" if streak else ""
        bio_line = f"\n_{md_escape(user.bio)}_" if user.bio else ""

        for tg_id in members_res.scalars().all():
            if tg_id != user_id:
                await bot.send_message(
                    tg_id,
                    f"👋 *Anggota Baru Telah Bergabung\\!*\n\n"
                    f"👤 *{md_escape(get_display_name(user, short=False))}*{streak_part}"
                    f"{bio_line}",
                    parse_mode="MarkdownV2"
                )
    await callback.answer()


@router.callback_query(F.data == "list_members")
async def list_group_members(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    async with async_session() as session:
        user_res = await session.execute(select(User).where(User.telegram_id == user_id))
        user_obj = user_res.scalar_one_or_none()
        if not user_obj: return
        
        mem_res = await session.execute(select(GroupMember).where(GroupMember.user_uuid == user_obj.uuid))
        membership = mem_res.scalar_one_or_none()
        if not membership:
            try:
                await callback.message.edit_text("Kamu tidak lagi berada di dalam grup ini.", reply_markup=None)
            except Exception:
                pass
            await callback.answer("Akses ditolak: Kamu bukan lagi anggota grup.", show_alert=True)
            return

        group_uuid = membership.group_uuid
        group_res = await session.execute(select(Group).where(Group.uuid == group_uuid))
        group = group_res.scalar_one()
        is_admin = group.admin_uuid == user_obj.uuid

        all_m_res = await session.execute(
            select(User).join(GroupMember, User.uuid == GroupMember.user_uuid).where(GroupMember.group_uuid == group_uuid)
        )
        members_data = all_m_res.scalars().all()

        text = f"👥 **Anggota Grup: {group.name}**\n\n"
        buttons = []
        for user in members_data:
            role = " (Admin)" if user.uuid == group.admin_uuid else ""
            text += f"• {user.username}{role}\n"
            if is_admin and user.uuid != user_obj.uuid:
                buttons.append([InlineKeyboardButton(text=f"❌ Kick {user.username}", callback_data=f"kick_{user.telegram_id}")])

        buttons.append([InlineKeyboardButton(text="⬅️ Kembali", callback_data="back_to_group_info")])
        markup = InlineKeyboardMarkup(inline_keyboard=buttons)
        try:
            await callback.message.edit_text(text, reply_markup=markup, parse_mode="Markdown")
        except Exception:
            pass
    await callback.answer()


@router.callback_query(F.data.startswith("kick_"))
async def kick_member(callback: types.CallbackQuery, bot: Bot, state: FSMContext):
    admin_id = callback.from_user.id
    target_id = int(callback.data.split("_")[1])
    
    kick_successful = False
    
    async with async_session() as session:
        admin_res = await session.execute(select(User).where(User.telegram_id == admin_id))
        admin = admin_res.scalar_one_or_none()
        if not admin: return
        
        group_res = await session.execute(select(Group).where(Group.admin_uuid == admin.uuid))
        group = group_res.scalar_one_or_none()
        if not group:
            await callback.answer("Hanya Admin yang bisa melakukan kick.", show_alert=True)
            return

        target_res = await session.execute(select(User).where(User.telegram_id == target_id))
        target = target_res.scalar_one_or_none()
        if not target: return

        target_mem_res = await session.execute(select(GroupMember).where(GroupMember.group_uuid == group.uuid, GroupMember.user_uuid == target.uuid))
        target_membership = target_mem_res.scalar_one_or_none()
        
        if target_membership:
            await session.execute(delete(GroupMember).where(GroupMember.group_uuid == group.uuid, GroupMember.user_uuid == target.uuid))
            group.status = GroupStatus.OPEN
            await session.commit()
            
            kick_successful = True
            
            try:
                await state.storage.set_state(key=StorageKey(chat_id=target_id, user_id=target_id, bot_id=bot.id), state=ChatState.idle)
                await bot.send_message(target_id, f"Kamu telah dikeluarkan dari grup {group.name}.", reply_markup=kb.main_menu)
            except Exception as e:
                error_logger.error(f"Failed to notify kicked member: {e}")
            
            await callback.answer("Anggota berhasil dikick.", show_alert=True)
        else:
            await callback.answer("Anggota tidak ditemukan.")

    if kick_successful:
        await list_group_members(callback)


@router.callback_query(F.data == "back_to_group_info")
async def back_to_group_info(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    async with async_session() as session:
        user_res = await session.execute(select(User).where(User.telegram_id == user_id))
        user = user_res.scalar_one_or_none()
        if not user: return
        
        result = await session.execute(select(GroupMember).where(GroupMember.user_uuid == user.uuid))
        membership = result.scalar_one_or_none()
        if membership:
            group_res = await session.execute(select(Group).where(Group.uuid == membership.group_uuid))
            group = group_res.scalar_one()
            is_admin = group.admin_uuid == user.uuid
            is_open = group.status == GroupStatus.OPEN
            markup = kb.get_group_admin_keyboard(is_open) if is_admin else kb.group_member_controls
            await callback.message.edit_text(
                f"**Info Grup Kamu**\n\nNama Grup: **{group.name}**\nPeranmu: {'Admin' if is_admin else 'Anggota'}\nStatus: {group.status.value.upper()}",
                reply_markup=markup, parse_mode="Markdown"
            )
        else:
            try:
                await callback.message.edit_text("Kamu tidak lagi berada di dalam grup ini.", reply_markup=None)
            except Exception:
                pass
            await callback.answer("Akses ditolak: Kamu bukan lagi anggota grup.", show_alert=True)
            return
    await callback.answer()


@router.message(ChatState.chatting_group)
async def group_relay(message: types.Message, bot: Bot):
    MENU_BUTTONS = ["🔍 Cari Teman Cerita", "👨‍👩‍👧‍👦 Grup Cerita", "✏️ Profil"]
    if message.text in MENU_BUTTONS:
        await message.answer("Selesaikan atau batalkan percakapan grupmu terlebih dahulu sebelum mengakses menu lain.")
        return

    text_to_check = message.text or message.caption or ""
    violations = content_filter.get_violations(text_to_check)
    if violations:
        bad_words = ", ".join(set(violations))
        await message.answer(f"Pesan ditolak karena mengandung kata terlarang: {bad_words}.")
        return

    async with async_session() as session:
        sender_res = await session.execute(select(User).where(User.telegram_id == message.from_user.id))
        sender = sender_res.scalar_one_or_none()
        if not sender:
            return

        membership_res = await session.execute(
            select(GroupMember).where(GroupMember.user_uuid == sender.uuid)
        )
        membership = membership_res.scalars().first()
        if not membership:
            return

        members_res = await session.execute(
            select(User.telegram_id, User.uuid)
            .join(GroupMember, User.uuid == GroupMember.user_uuid)
            .where(GroupMember.group_uuid == membership.group_uuid)
        )
        members = members_res.all()

        from utils.level_system import exp_for_message, get_level_info, get_display_name, build_levelup_message, update_user_streak
        
        raw_display_name = get_display_name(sender)
        sender_name = raw_display_name.replace('_', '\_').replace('*', '\*').replace('`', '\`')
        prefix = f"**{sender_name}**: "
        
        levelup_msg = None
        streak_updated = False
        if not sender.is_admin:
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
            await message.answer(f"🎉 Kamu naik level!\n{levelup_msg.replace(chr(92), '')}", parse_mode="Markdown")
        except Exception:
            pass
        for tg_id, uuid in members:
            if tg_id == message.from_user.id:
                continue
            try:
                await bot.send_message(tg_id, f"✨ {levelup_msg.replace(chr(92), '')}", parse_mode="Markdown")
            except Exception:
                pass

    for tg_id, uuid in members:
        if tg_id == message.from_user.id:
            continue
        try:
            caption = message.caption or ""
            safe_caption = caption.replace('_', '\_').replace('*', '\*').replace('`', '\`')
            formatted_caption = f"{prefix}{safe_caption}" if safe_caption else f"{prefix}mengirim lampiran"

            if message.text:
                safe_text = message.text.replace('_', '\_').replace('*', '\*').replace('`', '\`')
                await bot.send_message(tg_id, f"{prefix}{safe_text}", parse_mode="Markdown")
            elif message.photo:
                await bot.send_photo(tg_id, message.photo[-1].file_id, caption=formatted_caption, parse_mode="Markdown")
            elif message.video:
                await bot.send_video(tg_id, message.video.file_id, caption=formatted_caption, parse_mode="Markdown")
            elif message.animation:
                await bot.send_animation(tg_id, message.animation.file_id, caption=formatted_caption, parse_mode="Markdown")
            elif message.voice:
                await bot.send_voice(tg_id, message.voice.file_id)
                await bot.send_message(tg_id, f"{prefix}mengirim pesan suara ⬆️", parse_mode="Markdown")
            elif message.audio:
                await bot.send_audio(tg_id, message.audio.file_id, caption=formatted_caption, parse_mode="Markdown")
            elif message.document:
                await bot.send_document(tg_id, message.document.file_id, caption=formatted_caption, parse_mode="Markdown")
            elif message.sticker:
                await bot.send_message(tg_id, f"{prefix}mengirim stiker:", parse_mode="Markdown")
                await bot.send_sticker(tg_id, message.sticker.file_id)
            elif message.video_note:
                await bot.send_message(tg_id, f"{prefix}mengirim video note:", parse_mode="Markdown")
                await bot.send_video_note(tg_id, message.video_note.file_id)
            elif message.location:
                await bot.send_message(tg_id, f"{prefix}membagikan lokasi:", parse_mode="Markdown")
                await bot.send_location(tg_id, latitude=message.location.latitude, longitude=message.location.longitude)
            elif message.contact:
                await bot.send_message(tg_id, f"{prefix}membagikan kontak:", parse_mode="Markdown")
                await bot.send_contact(tg_id, phone_number=message.contact.phone_number, first_name=message.contact.first_name)
            else:
                await bot.send_message(tg_id, f"{prefix}mengirim tipe pesan yang tidak didukung.", parse_mode="Markdown")
        except Exception as e:
            error_logger.warning(f"GROUP_RELAY: Failed to send to {tg_id}: {e}")


@router.callback_query(F.data == "leave_group")
async def leave_group(callback: types.CallbackQuery, state: FSMContext, bot: Bot):
    user_id = callback.from_user.id
    async with async_session() as session:
        user_res = await session.execute(select(User).where(User.telegram_id == user_id))
        leaving_user = user_res.scalar_one_or_none()
        if not leaving_user:
            await callback.answer("Terjadi kesalahan. Silakan coba lagi.")
            return

        membership_res = await session.execute(
            select(GroupMember).where(GroupMember.user_uuid == leaving_user.uuid)
        )
        membership = membership_res.scalars().first()
        if not membership:
            await callback.answer("Kamu tidak sedang dalam grup.")
            await state.set_state(ChatState.idle)
            try:
                await callback.message.edit_text("Kamu tidak sedang dalam grup.", reply_markup=None)
            except Exception:
                pass
            await callback.message.answer("Kamu kembali ke menu utama.", reply_markup=kb.main_menu)
            return

        group_uuid = membership.group_uuid
        leaver_name = f"{leaving_user.username} 👑" if leaving_user.is_admin else leaving_user.username
        is_admin_leaving = False

        group_res = await session.execute(select(Group).where(Group.uuid == group_uuid))
        group = group_res.scalar_one_or_none()
        if not group:
            await session.delete(membership)
            await session.commit()
            await state.set_state(ChatState.idle)
            await callback.message.answer("Grup sudah tidak ada. Kamu kembali ke menu utama.", reply_markup=kb.main_menu)
            await callback.answer()
            return

        is_admin_leaving = group.admin_uuid == leaving_user.uuid

        await session.delete(membership)
        await session.flush()

        remaining_res = await session.execute(
            select(User)
            .join(GroupMember, User.uuid == GroupMember.user_uuid)
            .where(GroupMember.group_uuid == group_uuid)
        )
        remaining_members = remaining_res.scalars().all()

        if not remaining_members:
            await session.delete(group)
        else:
            for m in remaining_members:
                try:
                    await bot.send_message(m.telegram_id, f"**{leaver_name}** telah keluar dari grup.", parse_mode="Markdown")
                except Exception as e:
                    error_logger.warning(f"LEAVE_GROUP: Failed to notify {m.telegram_id}: {e}")

            if is_admin_leaving:
                mem_res = await session.execute(
                    select(GroupMember)
                    .where(GroupMember.group_uuid == group_uuid)
                    .order_by(GroupMember.joined_at.asc())
                )
                new_admin_mem = mem_res.scalars().first()
                if new_admin_mem:
                    group.admin_uuid = new_admin_mem.user_uuid
                    new_admin_user_res = await session.execute(
                        select(User).where(User.uuid == new_admin_mem.user_uuid)
                    )
                    new_admin_user = new_admin_user_res.scalar_one_or_none()
                    if new_admin_user:
                        try:
                            await bot.send_message(
                                new_admin_user.telegram_id,
                                f"Admin sebelumnya telah keluar. Kamu sekarang menjadi **Admin** grup ini!",
                                parse_mode="Markdown"
                            )
                        except Exception as e:
                            error_logger.warning(f"LEAVE_GROUP: Failed to notify new admin {new_admin_user.telegram_id}: {e}")

            if len(remaining_members) < 4:
                group.status = GroupStatus.OPEN

        await session.commit()

    await state.set_state(ChatState.idle)
    try:
        await callback.message.edit_text("Kamu telah keluar dari grup.", reply_markup=None)
    except Exception:
        pass
    await callback.message.answer("Kamu kembali ke menu utama.", reply_markup=kb.main_menu)
    await callback.answer()