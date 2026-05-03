from aiogram import Router, F, types
from aiogram.filters import StateFilter
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

router = Router()

@router.message(StateFilter("*"), F.text == "☕ Donasi")
async def show_donation_menu(message: types.Message):
    text = (
        "**Dukung Teman Ceritamu** ☕\n\n"
        "Terima kasih telah menggunakan bot ini. Dukungan Anda sangat berarti untuk pengembangan "
        "fitur dan keberlangsungan server kami.\n\n"
        "Donasi via Saweria:\n"
        "(Klik & tahan link lalu open in browser)\n"
        "https://saweria.co/ekalawya\n\n"
        "Kami juga menerima kritik dan saran yang membangun."
    )
    
    await message.answer(text, parse_mode="Markdown")
