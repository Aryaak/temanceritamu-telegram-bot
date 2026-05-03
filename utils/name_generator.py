import random

ADJECTIVES = [
    # Hewan lokal Indonesia
    "Ayam", "Ikan", "Kucing", "Kelinci", "Beruang", "Harimau", "Singa", "Gajah", "Zebra", "Jerapah",
    "Monyet", "Panda", "Koala", "Sapi", "Kambing", "Domba", "Kuda", "Babi", "Bebek", "Angsa",
    "Kancil", "Rusa", "Badak", "Tapir", "Orang Utan", "Lutung", "Kera", "Musang", "Luwak", "Tupai",
    "Landak", "Berang-berang", "Trenggiling", "Kelelawar", "Kukang",
    # Hewan buas
    "Macan", "Cheetah", "Serigala", "Rubah", "Rakun",
    # Hewan kecil
    "Hamster", "Marmut", "Tikus",
    # Reptil
    "Tokek", "Biawak", "Buaya", "Komodo", "Iguana", "Bunglon", "Kadal",
    "Kura-kura", "Penyu", "Ular", "Kobra", "Boa", "Piton", "Gecko",
    # Burung
    "Elang", "Rajawali", "Kakaktua", "Merak", "Flamingo", "Bangau", "Kuntul", "Cendrawasih",
    "Merpati", "Kenari", "Jalak", "Kutilang", "Nuri", "Beo", "Kasuari", "Pelikan", "Toucan",
    # Laut
    "Hiu", "Paus", "Lumba-lumba", "Gurita", "Cumi", "Udang", "Kepiting", "Clownfish", "Piranha",
    "Ubur-ubur", "Bintang Laut", "Belut", "Kuda Laut", "Kerang", "Rajungan",
    # Serangga
    "Semut", "Lebah", "Kupu-kupu", "Kumbang", "Capung", "Belalang", "Jangkrik", "Ulat",
    # Hewan endemik
    "Anoa", "Babirusa", "Tarsius", "Binturong",
    # Hewan luar negeri
    "Kanguru", "Wombat", "Platipus", "Echidna", "Quokka",
    "Panda Merah", "Wolverine", "Bison", "Gnu", "Kijang", "Impala", "Gazelle",
]

NOUNS = [
    # Gaya masak (asli)
    "Krispi", "Bandeng", "Goreng", "Bakar", "Penyet", "Balado", "Rebus", "Kukus", "Asap", "Guling",
    # Sifat umum
    "Lucu", "Imut", "Galak", "Santuy", "Mager", "Barbar", "Keren",
    "Gahar", "Ganteng", "Cantik", "Polos", "Jahil", "Lembut", "Keras", "Manja", "Berani", "Pemalu",
    "Aktif", "Malas", "Rajin", "Pintar", "Kreatif", "Random", "Absurd", "Lebay", "Alay",
    # Slang kekinian
    "Selow", "Receh", "Bucin", "Gabut", "Skena", "Healing", "Vibes", "Aesthetic", "Savage", "Chill",
    "Wibu", "Sultan", "Overthinking", "Introvert", "Ekstrovert", "Ambivert",
    "Humble", "Nyentrik", "Eksentrik",
    # Karakter sosial
    "Murah Hati", "Dermawan", "Pelit", "Boros", "Hemat", "Bijak", "Nekat",
    "Sopan", "Ramah", "Pendiam", "Cerewet", "Bawel", "Usil", "Ngeyel",
    "Serius", "Jenaka", "Sarkas", "Peduli", "Cuek", "Peka",
    "Melankolis", "Optimis", "Pesimis",
    "Pemberani", "Penakut", "Penyabar", "Pemarah", "Egois", "Altruistik", "Mandiri",
    "Ambisius", "Perfeksionis", "Prokrastinator", "Impulsif", "Analitis",
    # Ekspresi emosi
    "Kalem", "Galau", "Baper", "Bete", "Sumringah", "Bahagia", "Merana",
    "Ngegas", "Ngeselin", "Ngangenin", "Nyenengin",
    "Gokil", "Gila", "Waras", "Stabil", "Karismatik",
    "Nyablak", "Blakblakan", "Diplomatis", "Asertif",
    # Era / gaya hidup
    "Trendy", "Jadul", "Retro", "Futuristik", "Klasik", "Modern", "Vintage", "Kontemporer",
]


def generate_pseudonym() -> str:
    adj = random.choice(ADJECTIVES)
    noun = random.choice(NOUNS)
    return f"{adj} {noun}"


def get_suggestions(count: int = 5) -> list[str]:
    max_possible = len(ADJECTIVES) * len(NOUNS)
    if count > max_possible:
        raise ValueError(f"Maksimal {max_possible} kombinasi unik tersedia.")
    suggestions: set[str] = set()
    while len(suggestions) < count:
        suggestions.add(generate_pseudonym())
    return list(suggestions)


# ─────────────────────────────────────────────
# PREFIX NAMA GRUP – dikelompokkan per tema
# ─────────────────────────────────────────────

GROUP_PREFIXES_TEMPAT = [
    "Sarang", "Markas", "Tongkrongan", "Pojok", "Bilik", "Zona", "Rumah",
    "Warung", "Angkringan", "Gua", "Gudang", "Bunker", "Loker", "Studio",
    "Dapur", "Ruang", "Kamar", "Garasi", "Barak", "Pos", "Basecamp",
    "Lapak", "Kedai", "Kafe", "Tenda", "Shelter", "Balkon", "Teras",
    "Villa", "Gubuk", "Pondok", "Sanggar", "Galeri", "Depot", "Kantin",
]

GROUP_PREFIXES_KOMUNITAS = [
    "Klub", "Geng", "Pasukan", "Keluarga", "Kafilah", "Grup", "Perkumpulan",
    "Suku", "Komune", "Koloni", "Klan", "Brigade", "Divisi", "Korps",
    "Tim", "Regu", "Satuan", "Armada", "Koalisi", "Aliansi", "Federasi",
    "Asosiasi", "Komunitas", "Persatuan", "Forum", "Paguyuban",
    "Arisan", "Kopdar", "Kru", "Squad", "Tribe", "Crew",
]

GROUP_PREFIXES_PETUALANGAN = [
    "Ekspedisi", "Misi", "Operasi", "Petualangan", "Penjelajah", "Pemburu",
    "Pejuang", "Legenda", "Pahlawan", "Petarung", "Ksatria", "Ranger",
    "Hunter", "Raider", "Striker", "Ninja", "Samurai", "Gladiator",
    "Corsair", "Voyager", "Pioneer",
]

GROUP_PREFIXES_SANTAI = [
    "Nongkrong", "Gabut", "Healing", "Chill", "Rebahan", "Ngopi",
    "Ngobrol", "Keluyuran", "Gentayangan", "Jalan-jalan", "Makan-makan",
    "Kulineran", "Nyante", "Leha-leha", "Santuy",
]

GROUP_PREFIXES_FORMAL = [
    "Organisasi", "Lembaga", "Institusi", "Badan", "Yayasan", "Himpunan",
    "Ikatan", "Serikat", "Majelis", "Dewan", "Komite", "Biro",
    "Departemen", "Seksi", "Kelompok", "Satuan Kerja",
]

# Semua prefix digabung
ALL_GROUP_PREFIXES = (
    GROUP_PREFIXES_TEMPAT
    + GROUP_PREFIXES_KOMUNITAS
    + GROUP_PREFIXES_PETUALANGAN
    + GROUP_PREFIXES_SANTAI
    + GROUP_PREFIXES_FORMAL
)

# Kata tambahan khusus nama grup (alam, warna, kosmik, dll.)
GROUP_WORDS_EXTRA = [
    # Alam & kosmik
    "Rimba", "Samudra", "Langit", "Bumi", "Api", "Angin", "Badai", "Fajar", "Senja",
    "Nebula", "Galaksi", "Komet", "Aurora", "Topan", "Gelombang", "Arus",
    "Delta", "Puncak", "Lereng", "Nusantara",
    # Warna & kilauan
    "Hijau", "Merah", "Biru", "Kuning", "Ungu", "Pelangi", "Neon", "Emas", "Perak", "Perunggu",
    # Modifier keren
    "Mega", "Ultra", "Super", "Turbo", "Hyper", "Pro", "Elite", "Prime",
    "Ace", "Alpha", "Omega", "Delta",
    # Waktu
    "Pagi", "Siang", "Sore", "Malam", "Tengah Malam", "Subuh",
    "Musim", "Hujan", "Kemarau",
]

ALL_GROUP_WORDS = ADJECTIVES + NOUNS + GROUP_WORDS_EXTRA


# ─────────────────────────────────────────────
# Fungsi generator nama grup
# ─────────────────────────────────────────────

def generate_group_name(theme: str = "all") -> str:
    """
    theme: 'all' | 'tempat' | 'komunitas' | 'petualangan' | 'santai' | 'formal'
    """
    prefix_pools = {
        "all": ALL_GROUP_PREFIXES,
        "tempat": GROUP_PREFIXES_TEMPAT,
        "komunitas": GROUP_PREFIXES_KOMUNITAS,
        "petualangan": GROUP_PREFIXES_PETUALANGAN,
        "santai": GROUP_PREFIXES_SANTAI,
        "formal": GROUP_PREFIXES_FORMAL,
    }
    pool = prefix_pools.get(theme, ALL_GROUP_PREFIXES)
    prefix = random.choice(pool)
    word = random.choice(ALL_GROUP_WORDS)
    return f"{prefix} {word}"


def get_group_suggestions(count: int = 5, theme: str = "all") -> list[str]:
    suggestions: set[str] = set()
    max_tries = count * 200
    tries = 0
    while len(suggestions) < count and tries < max_tries:
        suggestions.add(generate_group_name(theme))
        tries += 1
    return list(suggestions)


def get_all_combinations() -> list[str]:
    """Kembalikan semua kombinasi pseudonim yang mungkin (bisa sangat besar)."""
    return [f"{adj} {noun}" for adj in ADJECTIVES for noun in NOUNS]


if __name__ == "__main__":
    total_pseudo = len(ADJECTIVES) * len(NOUNS)
    total_group = len(ALL_GROUP_PREFIXES) * len(ALL_GROUP_WORDS)

    print(f"Total kombinasi pseudonim : {total_pseudo:,}")
    print(f"Adjectives: {len(ADJECTIVES)} | Nouns: {len(NOUNS)}\n")

    print(f"Total kombinasi nama grup : {total_group:,}")
    print(f"Prefixes: {len(ALL_GROUP_PREFIXES)} | Words: {len(ALL_GROUP_WORDS)}\n")

    print("=== 3 Saran Pseudonim Acak ===")
    for name in get_suggestions(3):
        print(f"  {name}")

    print()
    themes = ["all", "tempat", "komunitas", "petualangan", "santai", "formal"]
    for t in themes:
        samples = get_group_suggestions(3, theme=t)
        print(f"=== Nama Grup [{t.upper()}] ===")
        for name in samples:
            print(f"  {name}")
        print()