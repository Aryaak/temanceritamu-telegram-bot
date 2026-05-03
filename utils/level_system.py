"""
Sistem Level Teman Ceritamu
============================
EXP diperoleh dari mengirim pesan di private chat atau grup cerita.

Tabel Level:
  🌱 Level 1 :     0 – 49 EXP  (Benih)
  🌿 Level 2 :    50 – 199 EXP (Tumbuh)
  🍃 Level 3 :   200 – 499 EXP (Bersemi)
  🌸 Level 4 :   500 – 999 EXP (Mekar)
  🌳 Level 5 : 1.000 – 2.499 EXP (Berakar)
  🌟 Level 6 : 2.500+       EXP (Bercahaya)

Poin per pesan:
  - Teks         : 1 EXP
  - Gambar/Video : 2 EXP
  - Voice/Audio  : 2 EXP
  - Stiker/GIF   : 1 EXP
  - File/Dokumen : 2 EXP
  - Lokasi/Kontak: 1 EXP

Admin: tidak memiliki konsep EXP/level, selalu tampil 👑
"""
from datetime import datetime

LEVELS = [
    (0,    "🌱", "Level 1", "Benih"),
    (50,   "🌿", "Level 2", "Tumbuh"),
    (200,  "🍃", "Level 3", "Bersemi"),
    (500,  "🌸", "Level 4", "Mekar"),
    (1000, "🌳", "Level 5", "Berakar"),
    (2500, "🌟", "Level 6", "Bercahaya"),
]

# EXP per message type
EXP_TEXT    = 1
EXP_MEDIA   = 2   # photo, video, voice, audio, document, animation
EXP_STICKER = 1
EXP_OTHER   = 1   # location, contact, video_note


def get_level_info(exp: int) -> dict:
    """Return level number, emoji, label, title, and progress to next level."""
    current = LEVELS[0]
    for level in LEVELS:
        if exp >= level[0]:
            current = level
        else:
            break

    idx = LEVELS.index(current)
    is_max = idx == len(LEVELS) - 1

    if is_max:
        progress_bar = "██████████ 100%"
        exp_to_next = 0
    else:
        next_level = LEVELS[idx + 1]
        exp_in_current = exp - current[0]
        exp_needed = next_level[0] - current[0]
        pct = exp_in_current / exp_needed
        filled = int(pct * 10)
        progress_bar = "█" * filled + "░" * (10 - filled) + f" {int(pct * 100)}%"
        exp_to_next = next_level[0] - exp

    return {
        "level": idx + 1,
        "emoji": current[1],
        "label": current[2],
        "title": current[3],
        "progress_bar": progress_bar,
        "exp_to_next": exp_to_next,
        "is_max": is_max,
        "exp": exp,
    }


def get_level_badge(exp: int) -> str:
    """Return a short badge string, e.g. '🌿 Level 2'."""
    info = get_level_info(exp)
    return f"{info['emoji']}"


def get_level_emoji(exp: int) -> str:
    """Return just the emoji for the current level, e.g. '🌿'."""
    info = get_level_info(exp)
    return info['emoji']


def get_display_name(user, short: bool = True) -> str:
    """
    Return the formatted display name for a user.
    Admin → 'Username 👑'
    Normal user (short) → 'Username 🌱' (current level emoji)
    Normal user (long) → 'Username 🌱 Level X' (current level badge)
    """
    if user.is_admin:
        return f"{user.username} 👑"
        
    if short:
        emoji = get_level_emoji(user.exp or 0)
        return f"{user.username} {emoji}"
    else:
        badge = get_level_badge(user.exp or 0)
        return f"{user.username} {badge}"


def build_levelup_message(user, new_exp: int) -> str:
    """Build a public level-up announcement string (Markdown)."""
    lvl = get_level_info(new_exp)
    return (
        f"🎉 *{user.username}* naik level!\n"
        f"{lvl['emoji']} *{lvl['label']} — {lvl['title']}*"
    )


def exp_for_message(message) -> int:
    """Calculate EXP earned for a given aiogram message."""
    if message.text:
        return EXP_TEXT
    if message.photo or message.video or message.voice or message.audio or message.document or message.animation:
        return EXP_MEDIA
    if message.sticker:
        return EXP_STICKER
    # video_note, location, contact
    return EXP_OTHER

def update_user_streak(user) -> bool:
    """
    Update the user's streak based on today's UTC date.
    Returns True if the streak was incremented, False otherwise.
    """
    now_date = datetime.utcnow().date()
    
    if not user.last_active_date:
        user.streak_count = 1
        user.last_active_date = datetime.utcnow()
        return True
        
    last_date = user.last_active_date.date()
    delta = (now_date - last_date).days
    
    if delta == 1:
        # Consecutive day
        user.streak_count = (user.streak_count or 0) + 1
        user.last_active_date = datetime.utcnow()
        return True
    elif delta > 1:
        # Streak broken
        user.streak_count = 1
        user.last_active_date = datetime.utcnow()
        return True
    
    # Same day, no streak update
    return False

def get_streak_badge(user) -> str:
    """Return the streak badge for display."""
    streak = user.streak_count or 0
    if streak > 0:
        return f"🔥 {streak}x"
    return ""
