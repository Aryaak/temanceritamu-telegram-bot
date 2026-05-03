from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from sqlalchemy.future import select
from database.database import async_session
from database.models import User, UserStatus
from states import Registration, ChatState
from utils.name_generator import get_suggestions
from utils.logger import event_logger
import keyboards as kb

router = Router()

@router.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == message.from_user.id))
        user = result.scalar_one_or_none()
        
        if user:
            from config import config
            if user.is_admin != (message.from_user.id == config.ADMIN_ID):
                user.is_admin = (message.from_user.id == config.ADMIN_ID)
                await session.commit()
            
            await message.answer(f"Selamat datang kembali, {user.username}!", reply_markup=kb.main_menu)
            await state.set_state(ChatState.idle)
        else:
            suggestions = get_suggestions(3)
            await message.answer(
                "Halo! Selamat datang di Teman Ceritamu.\n\n"
                "Silakan **pilih salah satu nama** di bawah ini atau **ketik sendiri** nama samaranmu:",
                reply_markup=kb.get_suggestion_keyboard(suggestions),
                parse_mode="Markdown"
            )
            await state.set_state(Registration.entering_name)

@router.message(Registration.entering_name, F.text == "🔄 Acak Nama Lain")
async def refresh_suggestions(message: types.Message):
    suggestions = get_suggestions(3)
    await message.answer(
        "Berikut adalah saran nama lainnya:",
        reply_markup=kb.get_suggestion_keyboard(suggestions)
    )

@router.message(Registration.entering_name)
async def process_registration(message: types.Message, state: FSMContext):
    username = message.text.strip()
    
    # Validation: Length
    if len(username) < 3 or len(username) > 20:
        await message.answer("Nama samaran harus antara 3-20 karakter. Coba lagi:")
        return

    # Validation: No emojis or special symbols (Alphanumeric and spaces only)
    import re
    if not re.match(r"^[a-zA-Z0-9 ]+$", username):
        await message.answer("Nama samaran hanya boleh berisi huruf, angka, dan spasi (tanpa emoji atau simbol). Coba lagi:")
        return

    # Validation: Banned Keywords
    from utils.filter import content_filter
    violations = content_filter.get_violations(username)
    if violations:
        bad_words = ", ".join(set(violations))
        await message.answer(f"Nama samaran ditolak karena mengandung kata terlarang ({bad_words}). Silakan pilih nama lain:")
        return

    async with async_session() as session:
        # Check uniqueness
        result = await session.execute(select(User).where(User.username == username))
        if result.scalar_one_or_none():
            await message.answer("Nama samaran sudah digunakan. Pilih yang lain:")
            return

        data = await state.get_data()
        if data.get("is_update"):
            # Update existing user name only
            result = await session.execute(select(User).where(User.telegram_id == message.from_user.id))
            user = result.scalar_one()
            user.username = username
            await session.commit()
            await message.answer(f"Nama samaran berhasil diubah menjadi **{username}**.", reply_markup=kb.main_menu, parse_mode="Markdown")
            await state.clear()
            await state.set_state(ChatState.idle)
            return

        await state.update_data(chosen_username=username)
        
        from utils.bio_generator import get_bio_suggestions
        suggestions = get_bio_suggestions(3)
        await message.answer(
            f"Nama **{username}** tersedia!\n\n"
            "Sekarang, pilih atau ketik bio singkatmu (biar teman ceritamu tau sedikit tentangmu):",
            reply_markup=kb.get_suggestion_keyboard(suggestions),
            parse_mode="Markdown"
        )
        await state.set_state(Registration.entering_bio)

@router.message(Registration.entering_bio, F.text == "🔄 Acak Nama Lain") # I should rename this button in keyboard for bio
async def refresh_bio_suggestions(message: types.Message):
    from utils.bio_generator import get_bio_suggestions
    suggestions = get_bio_suggestions(3)
    await message.answer(
        "Berikut saran bio lainnya:",
        reply_markup=kb.get_suggestion_keyboard(suggestions)
    )

@router.message(Registration.entering_bio)
async def process_bio(message: types.Message, state: FSMContext):
    bio = message.text.strip()
    
    if len(bio) > 100:
        await message.answer("Bio kepanjangan (maks 100 karakter). Coba singkat lagi:")
        return

    # Validation: Banned Keywords
    from utils.filter import content_filter
    violations = content_filter.get_violations(bio)
    if violations:
        bad_words = ", ".join(set(violations))
        await message.answer(f"Bio ditolak karena mengandung kata terlarang ({bad_words}). Silakan gunakan kata-kata lain:")
        return

    data = await state.get_data()
    
    async with async_session() as session:
        if data.get("is_update"):
            # Update existing user bio only
            result = await session.execute(select(User).where(User.telegram_id == message.from_user.id))
            user = result.scalar_one()
            user.bio = bio
            await session.commit()
            event_logger.info(f"USER_UPDATE: {message.from_user.id} set bio to '{bio}'")
            await message.answer(f"Bio berhasil diubah menjadi:\n_{bio}_", reply_markup=kb.main_menu, parse_mode="Markdown")
            await state.clear()
            await state.set_state(ChatState.idle)
            return

        username = data.get("chosen_username")
        # Create user
        from config import config
        is_admin = message.from_user.id == config.ADMIN_ID
        new_user = User(telegram_id=message.from_user.id, username=username, bio=bio, is_admin=is_admin)
        session.add(new_user)
        await session.commit()
        event_logger.info(f"USER_REG: {message.from_user.id} set pseudonym to '{username}'")
        
        await message.answer(
            f"Pendaftaran selesai!\n\nNama: **{username}**\nBio: _{bio}_",
            reply_markup=kb.main_menu,
            parse_mode="Markdown"
        )
        await state.set_state(ChatState.idle)
        await state.clear()

@router.message(F.text == "✏️ Profil")
async def show_profile(message: types.Message):
    from utils.level_system import get_level_info, get_streak_badge
    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == message.from_user.id))
        user = result.scalar_one_or_none()
        if not user:
            return

        lvl = get_level_info(user.exp or 0)
        streak = get_streak_badge(user)
        streak_line = f"{streak}\n" if streak else ""

        next_info = (
            f"_+{lvl['exp_to_next']} EXP lagi ke level berikutnya_"
            if not lvl['is_max']
            else "_🎉 Level Maksimum!_"
        )

        await message.answer(
            f"👤 *Profilmu*\n\n"
            f"*Nama Samaran:*  {user.username} {streak_line}\n"
            f"*Bio:*  _{user.bio or 'Belum ada bio'}_\n\n"
            f"{lvl['emoji']}  *{lvl['label']}  —  {lvl['title']}*\n"
            f"`{lvl['progress_bar']}`\n"
            f"💠 EXP: *{user.exp or 0}*  •  {next_info}",
            reply_markup=kb.profile_menu,
            parse_mode="Markdown"
        )

@router.callback_query(F.data == "change_name")
async def change_name_start(callback: types.CallbackQuery, state: FSMContext):
    suggestions = get_suggestions(3)
    await callback.message.answer(
        "Masukkan nama samaran baru atau pilih dari saran berikut:",
        reply_markup=kb.get_suggestion_keyboard(suggestions)
    )
    await state.set_state(Registration.entering_name)
    await state.update_data(is_update=True) # Flag for update only
    await callback.answer()

@router.callback_query(F.data == "change_bio")
async def change_bio_start(callback: types.CallbackQuery, state: FSMContext):
    from utils.bio_generator import get_bio_suggestions
    suggestions = get_bio_suggestions(3)
    await callback.message.answer(
        "Masukkan bio baru atau pilih dari saran berikut:",
        reply_markup=kb.get_suggestion_keyboard(suggestions)
    )
    await state.set_state(Registration.entering_bio)
    await state.update_data(is_update=True) # Flag for update only
    await callback.answer()
