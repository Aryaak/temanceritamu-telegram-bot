import random

BIO_SUGGESTIONS = [
    # === CURHAT & EMOSIONAL ===
    "Lagi pusing mikirin hutang 💸",
    "Hidup banyak masalah ya, pengen temen curhat 😔",
    "Cuma butuh didengerin aja sebentar...",
    "Habis diputusin, dunianya lagi hancur 💔",
    "Lagi di titik terendah, butuh temen ngobrol",
    "Nangis tapi nggak tau kenapa 😶",
    "Lagi overthinking parah, ada yang mau dengerin?",
    "Galau level dewa, butuh temen cerita",
    "Baperan akut nyari temen yang sabar 🥺",
    "Pengen cerita tapi takut dihakimin",
    "Lagi banyak pikiran, butuh temen ngobrol malam ini",
    "Nyari orang yang mau dengerin tanpa langsung kasih solusi",
    "Baru aja nangis, sekarang nyari temen chat",
    "Lagi di kamar, gelap, butuh temen ngobrol 🌙",
    "Capek pura-pura baik-baik aja 😮‍💨",

    # === KESEPIAN & RANTAU ===
    "Anak rantau yang lagi homesick 🏠",
    "Jauh dari keluarga, kangen rumah banget",
    "Sendiri di kota orang, siapa mau temenin ngobrol?",
    "Nggak kenal siapa-siapa di sini, halo 👋",
    "Baru pindah kota, belum punya temen",
    "Malam minggu sendirian lagi 🌃",
    "Weekend kosong, siapa mau ngobrol?",
    "Temen-temen pada sibuk, gue nggak",
    "Introvert yang lagi kesepian — paradoks banget ya",
    "Rumah baru, temen belum ada 📦",

    # === SANTAI & CASUAL ===
    "Random person looking for random talks ☕",
    "Mager ngapa-ngapain, mending curhat",
    "Siap dengerin rahasiamu 🤫",
    "Sedang mencari ketenangan di tengah keramaian",
    "Seseorang yang butuh pelampiasan cerita",
    "Buka chat buat ngilangin bosen",
    "Sini ngobrol, gue dengerin kok 🙂",
    "Nggak ada agenda, cuma mau ngobrol aja",
    "Lagi rebahan sambil scrolling, halo 👀",
    "Pengguna baru yang masih bingung ini app apa 😅",
    "Suka ngobrol random jam 2 pagi",
    "Tukang dengerin cerita orang, free of charge",
    "Gue dengerin, kamu cerita 🫂",
    "Nyari temen ngobrol yang nggak judging",
    "Di sini buat cari temen baru, bukan drama baru",

    # === NOSTALGIA & REFLEKTIF ===
    "Lagi kangen masa lalu yang lebih simpel",
    "Pengen balik jadi anak kecil yang nggak mikirin apa-apa",
    "Ngeliatin foto lama, banyak yang bikin senyum sedih",
    "Kangen temen lama yang udah jauh 📷",
    "Nulis diari nggak cukup, butuh yang beneran dengerin",
    "Lagi refleksi hidup jam 3 pagi ⭐",
    "Ngerasa waktu jalan terlalu cepet belakangan ini",
    "Lagi di fase 'what am I doing with my life'",

    # === KERJA & BURNOUT ===
    "Deadline menumpuk, otak minta rehat 😵",
    "Habis lembur, capek tapi nggak ngantuk",
    "Burnout parah, butuh temen ngobrol bukan kerjaan",
    "WFH bikin makin sepi padahal di rumah terus",
    "Bos nyebelin, butuh tempat ngedumel 😤",
    "Baru resign, lagi bingung mau ke mana",
    "Nganggur, banyak waktu, butuh temen ngobrol",
    "Gap year yang lebih banyak anxious-nya",
    "Freelancer kesepian nyari temen ngobrol ☕",
    "Kerjaan remote = nggak ada temen kantor, sepi banget",

    # === RELATIONSHIP & KELUARGA ===
    "Abis ribut sama pasangan, butuh temen curhat",
    "Lagi berantem sama sahabat, hati berat banget",
    "Keluarga complicated, butuh temen yang ngerti",
    "Nggak bisa cerita ke orang terdekat, makanya di sini",
    "Habis putus, masih belum move on 😶",
    "Naksir seseorang tapi nggak berani, tolong 😭",
    "LDR struggle, butuh temen yang relate",
    "Ghosted orang penting, lagi proses nerima",
    "Mau nikah tapi banyak keraguan 💍",
    "Baru jadi orang tua baru, overwhelmed banget",

    # === MENTAL HEALTH & SELF-GROWTH ===
    "Lagi belajar buat lebih terbuka sama orang",
    "Anxiety-ku acting up lagi hari ini 😮‍💨",
    "Lagi di fase healing, butuh support system baru",
    "Nggak apa-apa nggak apa-apa — tapi sebenernya nggak apa-apa",
    "Lagi belajar loving myself, susah banget ternyata",
    "Mau cerita yang nggak bisa gue ceritain ke siapapun",
    "Self-improvement journey yang lonelier than expected",
    "Lagi terapi, tapi butuh temen juga 🌱",
    "Baru sadar banyak hal yang perlu diproses",
    "Hidup lagi nggak baik-baik aja, dan itu okay",

    # === UNIK & QUIRKY ===
    "Teman khayalan gue udah pensiun, giliran kamu 😁",
    "Orang paling normal di antara yang paling aneh",
    "Bisa dengerin cerita sambil makan mie instan 🍜",
    "Spesialis cerita absurd dan keluhan receh",
    "Tipe orang yang balas chat 2 hari kemudian tapi niatnya baik",
    "Pendengar profesional, bayarannya cukup cerita kamu 😄",
    "Tipe yang ketawa dulu, nangis belakangan",
    "Master of overthinking, apprentice of letting go",
    "Hadir 24/7 kecuali lagi mandi atau tidur",
    "Nggak punya solusi tapi punya telinga 👂",
]


def get_bio_suggestions(count: int = 3) -> list[str]:
    return random.sample(BIO_SUGGESTIONS, min(count, len(BIO_SUGGESTIONS)))


def get_bio_by_mood(mood: str, count: int = 3) -> list[str]:
    """Filter bio berdasarkan kata kunci mood/tema."""
    mood_keywords = {
        "sedih":      ["nangis", "hancur", "titik terendah", "galau", "baperan", "putus", "ghosted"],
        "kesepian":   ["sendiri", "sepi", "rantau", "homesick", "kesepian", "pindah", "weekend"],
        "burnout":    ["deadline", "lembur", "burnout", "WFH", "resign", "nganggur", "kerjaan"],
        "santai":     ["random", "bosen", "rebahan", "ngobrol", "mager", "casual", "halo"],
        "relationship": ["pasangan", "sahabat", "putus", "naksir", "LDR", "nikah", "ghosted"],
    }
    keywords = mood_keywords.get(mood.lower(), [])
    if not keywords:
        return get_bio_suggestions(count)
    filtered = [b for b in BIO_SUGGESTIONS if any(k.lower() in b.lower() for k in keywords)]
    if len(filtered) < count:
        filtered += random.sample(
            [b for b in BIO_SUGGESTIONS if b not in filtered],
            min(count - len(filtered), len(BIO_SUGGESTIONS) - len(filtered))
        )
    return random.sample(filtered, min(count, len(filtered)))


if __name__ == "__main__":
    print(f"Total bio tersedia: {len(BIO_SUGGESTIONS)}\n")

    print("=== 5 Bio Acak ===")
    for bio in get_bio_suggestions(5):
        print(f"  • {bio}")

    print("\n=== Bio bertema 'burnout' ===")
    for bio in get_bio_by_mood("burnout", 3):
        print(f"  • {bio}")

    print("\n=== Bio bertema 'kesepian' ===")
    for bio in get_bio_by_mood("kesepian", 3):
        print(f"  • {bio}")