from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🔍 Cari Teman Cerita")],
        [KeyboardButton(text="👨‍👩‍👧‍👦 Grup Cerita")],
        [KeyboardButton(text="✏️ Profil")],
        [KeyboardButton(text="☕ Donasi")]
    ],
    resize_keyboard=True
)

profile_menu = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Ganti Nama", callback_data="change_name")],
        [InlineKeyboardButton(text="📝 Ganti Bio", callback_data="change_bio")]
    ]
)

searching_menu = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="❌ Batalkan Pencarian", callback_data="cancel_search")]
    ]
)

chat_controls = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="⏭️ Skip", callback_data="skip_chat")],
        [InlineKeyboardButton(text="🛑 Stop", callback_data="stop_chat")]
    ]
)

def get_suggestion_keyboard(suggestions: list[str]) -> ReplyKeyboardMarkup:
    buttons = [[KeyboardButton(text=name)] for name in suggestions]
    # Tambahkan tombol untuk acak ulang saran jika perlu
    buttons.append([KeyboardButton(text="🔄 Acak Nama Lain")])
    
    return ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        one_time_keyboard=True
    )

group_menu = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="Gabung Otomatis", callback_data="join_group")],
        [InlineKeyboardButton(text="Buat Grup Cerita", callback_data="create_group")]
    ]
)

def get_group_admin_keyboard(is_open: bool) -> InlineKeyboardMarkup:
    toggle_text = "🔒 Tutup Grup" if is_open else "🔓 Buka Grup"
    toggle_data = "toggle_group"
    
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=toggle_text, callback_data=toggle_data)],
            [InlineKeyboardButton(text="👤 Anggota", callback_data="list_members")],
            [InlineKeyboardButton(text="🚪 Keluar", callback_data="leave_group")]
        ]
    )

group_member_controls = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🚪 Keluar", callback_data="leave_group")]
    ]
)
