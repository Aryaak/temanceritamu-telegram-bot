import re

BANNED_KEYWORDS = [
    # === BAHASA INDONESIA - Umum ===
    r"kontol", r"memek", r"ngentot", r"ngewe", r"jancok", r"bajingan",
    r"bangsat", r"brengsek", r"keparat", r"laknat", r"bedebah", r"bejat",
    r"lonte", r"sundal", r"pelacur", r"jablay", r"murahan", r"binal",
    r"anjing", r"njing", r"anjir", r"anjer", r"anjrit",
    r"babi", r"babon", r"monyet", r"kampret", r"tai", r"taik",
    r"goblok", r"tolol", r"idiot", r"dungu", r"bodoh", r"bego",
    r"sange", r"ngaceng", r"bokep", r"porn", r"bugil", r"telanjang",
    r"mampus", r"matilah", r"sialan", r"celaka", r"terkutuk",

    # === BAHASA JAWA ===
    r"jancok", r"jancuk", r"dancok", r"dancuk",
    r"cok", r"cuk", r"matamu", r"matane",
    r"asu", r"kirik", r"jembut", r"tempik",
    r"ndasmu", r"ndas", r"gapleh", r"pekok",
    r"mbokmu", r"mbahmu", r"semprul", r"gothel",

    # === BAHASA SUNDA ===
     r"goblog", r"berengsek",
    r"kepret", r"nyaho", r"hedog", r"sial",
    r"cocot", r"cicing", r"belegug",

    # === SLANG / LEETSPEAK / OBFUSCASI ===
    r"k0nt0l", r"m3m3k", r"ng3nt0t", r"b4jingan",
    r"4njing", r"4nj1r", r"b4bi", r"g0bl0k",
    r"t0l0l", r"t41k", r"b0k3p",
    r"vcs",
    r"engas",
    r"horny",
    r"genjot",
    r"peju",
    r"ngentod", r"ngentot",

    # === ENGLISH - Profanity ===
    r"fuck", r"f\*ck", r"fck", r"fuk",
    r"shit", r"sh1t", r"sht",
    r"bitch", r"b1tch", r"btch",
    r"asshole", r"a\*\*hole", r"a55hole",
    r"bastard", r"cunt", r"c\*nt",
    r"dick", r"d1ck", r"cock", r"c0ck",
    r"pussy", r"p\*ssy", r"puss",
    r"whore", r"wh0re", r"slut", r"sl\*t",
    r"damn", r"dammit", r"damned",
    r"crap", r"piss", r"pissed",
    r"motherfucker", r"mf", r"wtf", r"stfu",
    r"jackass", r"dumbass", r"smartass",
    r"retard", r"moron", r"imbecile",
    r"nigga", r"nigger",   # racial slur

    # === ANCAMAN / KEKERASAN ===
    r"bunuh", r"membunuh", r"kubunuh", r"tak bunuh",
    r"habisi", r"siksa", r"bantai", r"sembelih",
    r"bacok", r"tikam", r"tembak", r"penggal",
    r"ancam", r"terror", r"teror", r"bom",

    # === KONTEN SEKSUAL EKSPLISIT ===
    r"porn", r"porno", r"pornografi",
    r"seks", r"sex", r"s3x", r"s\*x",
    r"nudes", r"nude", r"bugil", r"telanjang",
    r"masturbasi", r"onani", r"cumshot", r"orgasm",
    r"blowjob", r"handjob", r"fingering",
    r"hentai", r"doujin", r"JAV",r"bj",r"hj",r"ml",
]

class ContentFilter:
    def __init__(self, keywords: list[str] = None):
        if keywords is None:
            keywords = BANNED_KEYWORDS
        self.pattern = re.compile("|".join(keywords), re.IGNORECASE)

    def is_safe(self, text: str) -> bool:
        if not text:
            return True
        return not bool(self.pattern.search(text))

    def get_violations(self, text: str) -> list[str]:
        """Kembalikan semua kata yang terdeteksi sebagai pelanggaran."""
        if not text:
            return []
        return self.pattern.findall(text)

    def censor(self, text: str, replacement: str = "***") -> str:
        """Ganti kata terlarang dengan tanda sensor."""
        if not text:
            return text
        return self.pattern.sub(replacement, text)

content_filter = ContentFilter()