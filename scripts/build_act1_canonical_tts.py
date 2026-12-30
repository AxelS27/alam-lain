"""Desa Jagad Liya (1996) — Canonical Act 1 Voice Regeneration (Act 1E + Act 1 Missing44).

Enforces 100% parity with Act 1A-1D canonical voice pipeline:
  - Model: ONLY `gemini-3.8-flash-tts` (NO `flash-lite-tts` fallback!)
  - API: `v1beta` with `api_key` (required for `AQ.` keys)
  - Prompt: `types.Part(text=text, speech_metadata=types.SpeechMetadata(style=persona + "; " + delivery))`
  - Generation: `temperature=1`, `generate_content_stream(...)`
  - Resumable per-clip WAV cache + F0 Hz sanity report + auto-pack (<= 17 MB per atlas WAV)

Usage:
  python scripts/build_act1_canonical_tts.py --batch act1e
  python scripts/build_act1_canonical_tts.py --batch m44
  python scripts/build_act1_canonical_tts.py --batch act1e --pack
"""

from __future__ import annotations

import json
import math
import re
import struct
import sys
import time
import wave
from pathlib import Path
from google import genai
from google.genai import types

ROOT_DIR = Path(__file__).resolve().parent.parent
MODEL_ID = "gemini-3.8-flash-tts"  # STRICT: NEVER fall back to flash-lite-tts!
SAMPLE_RATE = 24000
PAD_SECONDS = 0.55
PER_KEY_COOLDOWN_SEC = 22.0
MAX_PART_BYTES = 17 * 1024 * 1024

# Exact canonical Act 1A-1D speaker profiles (verbatim from build_act1_intro / 1b / 1c / 1d scripts)
SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male journalist from the city, natural grounded Indonesian voice, clear diction",
    },
    "KangDarma": {
        "voice": "Rami",
        "persona": "34-year-old Central Javanese village motorcycle mechanic, warm approachable grounded male voice, natural casual Central Javanese Indonesian accent",
    },
    "PenjagaRonda": {
        "voice": "Daro",
        "persona": "42-year-old Central Javanese village watchman, firm alert grounded slightly gruff male voice, rural Central Javanese Indonesian accent",
    },
    "BuSari": {
        "voice": "Aoede",
        "persona": "45-year-old Central Javanese village warung owner woman, unmistakably feminine warm motherly welcoming voice, natural casual Central Javanese Indonesian accent",
    },
    "MbahKarto": {
        "voice": "Bodi",
        "persona": "74-year-old elderly Central Javanese musholla caretaker, gentle frail slightly raspy aged male voice, slow calm pace, rural Javanese accent",
    },
    "KangYanto": {
        "voice": "Rami",
        "persona": "36-year-old practical Central Javanese village man, relaxed casual male voice, natural rural Central Javanese Indonesian accent",
    },
    "PakKarno": {
        "voice": "Daro",
        "persona": "46-year-old Central Javanese village man, steady grounded calm male voice, rural Central Javanese Indonesian accent",
    },
}

# Format: (clip_id, seq_id, line_idx, speaker, delivery_style, text)
ACT1E_LINES: list[tuple[str, str, int, str, str, str]] = [
    ("E_RestAtB18_01", "Act1D_RestAtB18", 1, "Raka",
     "quiet tired evening internal monologue, calm restrained pace",
     "Sudah makin gelap dan warga mulai menutup pintu. Lebih baik kembali ke kamar rumah Mas Darma dulu, istirahat sebentar sambil menunggu suasana sepi."),
    ("E_DuskLockdown_01", "Act1E_DuskLockdown", 1, "Raka",
     "low hushed evening internal monologue, observant and slightly uneasy",
     "Warga sudah masuk rumah semua. Pintu depan balai desa juga sudah dikunci."),
    ("E_DuskLockdown_02", "Act1E_DuskLockdown", 2, "Raka",
     "low cautious internal monologue, noticing patrol flashlight",
     "Ada senter ronda lewat di halaman depan. Jendela samping ruang arsip tadi agak terbuka."),
    ("E_SlametCatch_01", "Act1E_Slamet_CatchB16", 1, "PenjagaRonda",
     "firm alert slightly stern village watchman catching someone at night",
     "Mas Raka? Balai desa sudah tutup sejak maghrib."),
    ("E_SlametCatch_02", "Act1E_Slamet_CatchB16", 2, "PenjagaRonda",
     "calm firm polite escort tone, subtly protective yet guarded",
     "Tolong jangan mendekat ke sisi samping. Mari saya antar kembali ke depan pos."),
    ("E_Note06_01", "Act1E_Inspect_Note06", 1, "Raka",
     "hushed unsettled internal monologue reading a damaged 1981 record",
     "17 Oktober 1981... namanya ternoda, cuma terbaca huruf depannya, R."),
    ("E_Note06_02", "Act1E_Inspect_Note06", 2, "Raka",
     "quiet cold realization, slow measured journalist tone",
     "Ada surat camat juga di baliknya. Kasus itu ditutup karena panen sawah desa ini."),
    ("E_LeaveArsip_01", "Act1E_B16_LeaveArsipReady", 1, "Raka",
     "quiet hushed urgent whisper, careful not to be heard",
     "Foto dan kuncinya sudah lengkap. Keluar lewat jendela tadi sebelum senter ronda balik lagi."),
    ("E_B16Exited_01", "Act1E_B16_Exited", 1, "Raka",
     "quiet focused internal monologue walking carefully at dusk",
     "Sebaiknya kutemui Mas Darma di bengkel. Dia perlu tahu soal berkas tahun 1981 itu."),
    ("E_Consult_01", "Act1E_Darma_Consult", 1, "Raka",
     "low polite slightly tense voice arriving at night",
     "Mas Darma, maaf mengganggu malam-malam. Saya habis melihat arsip balai desa."),
    ("E_Consult_02", "Act1E_Darma_Consult", 2, "Raka",
     "serious hushed journalist tone reporting the stained record",
     "Ada berita acara anak hilang bulan Oktober 1981. Namanya rusak kena noda, cuma tersisa huruf R."),
    ("E_Consult_03", "Act1E_Darma_Consult", 3, "KangDarma",
     "low guarded startled voice checking the street, keeping quiet",
     "Jangan bicara itu di luar, Mas. Dari mana Mas bisa masuk ke ruang arsip?"),
    ("E_Consult_04", "Act1E_Darma_Consult", 4, "Raka",
     "calm concise low-voiced explanation",
     "Dari jendela samping. Di sana juga tersimpan kunci Ruang Guru SD, tapi ruang kelas Laras dipaku papan dari luar."),
    ("E_Consult_05", "Act1E_Darma_Consult", 5, "KangDarma",
     "quiet heavy stunned pause, shaken realizing the old archive still exists",
     "17 Oktober 1981... ternyata arsipnya belum dibuang."),
    ("E_Consult_06", "Act1E_Darma_Consult", 6, "KangDarma",
     "thoughtful low steady voice weighing whether to help",
     "Kalau barang sekolah Laras masih ada di loker, atau ada catatan lama di meja guru itu, mungkin bisa membantu."),
    ("E_Consult_07", "Act1E_Darma_Consult", 7, "KangDarma",
     "calm grounded practical voice recalling old repair work",
     "Dulu saya pernah diminta membetulkan kipas dan kisi ventilasi di belakang gedung SD. Bautnya cuma pakai obeng biasa."),
    ("E_Consult_08", "Act1E_Darma_Consult", 8, "KangDarma",
     "low steady careful instructions with a quiet warning at the end",
     "Obeng saya ada di kamar saya di rumah. Ini kuncinya. Buka dulu Ruang Guru dari halaman SD, lalu perhatikan sekitar kelas Laras kalau ada jalan masuk lain. Hati-hati dengan senter Pak Slamet."),
    ("E_ConsultRep_01", "Act1E_Darma_Consult_Repeat", 1, "KangDarma",
     "low calm brief reminder",
     "Kuncinya sudah Mas bawa. Ambil obeng di kamar saya di rumah, lalu periksa Ruang Guru dan sekitar kelas Laras di gedung SD."),
    ("E_Fuse_01", "Act1E_SD_FuseRestored", 1, "Raka",
     "low startled unsettled internal monologue as lights die",
     "Loh, baru menyala sebentar sudah mati lagi dari ujung sana..."),
    ("E_Fuse_02", "Act1E_SD_FuseRestored", 2, "Raka",
     "quiet tense whisper listening closely in a dark hallway",
     "Tadi seperti ada bunyi kapur menggores papan tulis di lorong kelas."),
    ("E_FlashRev_01", "Act1E_SD_FlashReveal", 1, "Raka",
     "hushed shaken breathless internal thought after camera flash",
     "Barusan... siapa yang berdiri di ujung lorong itu?"),
    ("E_Note05_01", "Act1E_SD_InspectNote05", 1, "Raka",
     "quiet chilled internal monologue reading a 1966 teacher diary",
     "Catatan guru tahun 1966. Warga tidak mencari anaknya... mereka sedang menutup gerbang."),
    ("E_ClimaxTrap_01", "Act1E_SD_ClimaxTrap", 1, "Raka",
     "startled tense grounded reaction as heavy door slams shut",
     "Suara apa itu?! Pintu Ruang Guru membanting sendiri..."),
    ("E_KotakPensil_01", "Act1E_SD_PickupKotakPensil", 1, "Raka",
     "soft somber empathetic internal monologue finding a missing child's pencil box",
     "Kotak pensil dengan nama Laras. Sebaiknya kusimpan bersama buku gambarnya."),
    ("E_SDAllDone_01", "Act1E_SD_AllDone", 1, "Raka",
     "quiet tired determined internal monologue ready to leave school",
     "Catatan tahun 1966, kunci gudang hutan, dan kotak pensil Laras sudah ada semua. Sebaiknya aku kembali ke rumah Mas Darma."),
    ("E_AfterSD_01", "Act1E_Darma_AfterSD", 1, "Raka",
     "quiet serious low-voiced report inside a dim house at night",
     "Mas Darma, saya menemukan catatan guru tahun 1966 di Ruang Guru, dan kunci gudang hutan di Kelas 3."),
    ("E_AfterSD_02", "Act1E_Darma_AfterSD", 2, "Raka",
     "low tense serious tone revealing what the diary says",
     "Isinya soal anak hilang, dan malam hari warga mengosongkan rumah menuju hutan."),
    ("E_AfterSD_03", "Act1E_Darma_AfterSD", 3, "KangDarma",
     "quiet grave uneasy exhale, trying to stay composed",
     "Sebelum 1981... ternyata sudah pernah terjadi juga. Kunci gudang itu simpan rapat-rapat dulu."),
    ("E_AfterSD_04", "Act1E_Darma_AfterSD", 4, "KangDarma",
     "low protective heavy weary voice urging Raka to stay indoors",
     "Sudah lewat jam delapan, Mas. Guru tahun 1966 itu juga hilang karena keluar malam-malam. Istirahat dulu sampai besok pagi, siapa tahu longsornya mulai dibersihkan."),
    ("E_AfterSD_05", "Act1E_Darma_AfterSD", 5, "KangDarma",
     "quiet warm yet firmly cautious goodnight",
     "Saya masuk kamar dulu, jangan nekat keluar rumah ya, Mas."),
    ("E_Empty2015_01", "Act1E_EmptyVillage_2015", 1, "Raka",
     "hushed bewildered uneasy internal monologue stepping into dead silence at night",
     "Pukul delapan lewat seperempat... lampu jalan, warung, dan pos ronda padam semua?"),
    ("E_Empty2015_02", "Act1E_EmptyVillage_2015", 2, "Raka",
     "low tense cautious internal monologue deciding not to wake Mas Darma",
     "Senter ronda Pak Slamet juga tidak ada. Sebaiknya jangan bangunkan Mas Darma dulu... nanti kalau ada apa-apa baru kupanggil lewat HT."),
]

# Act 1B / 1C / 1D / Ambient / Barrier lines currently on Missing44 (83413005529547)
ACT1_M44_LINES: list[tuple[str, str, int, str, str, str]] = [
    ("M_PakKarnoRep_01", "Act1B_Ambient_PakKarno_Repeat", 1, "PakKarno",
     "calm relaxed friendly villager",
     "Ngopi dulu aja di warung Bu Sari sini, Mas. Suasananya lumayan tenang kalau sore begini."),
    ("M_DarmaDOC01_02", "Act1B_Darma_AfterDOC01", 2, "KangDarma",
     "warm casual helpful village mechanic giving clear simple directions",
     "Di depan bengkel ada jalan kan, Mas? Tinggal lurus aja sampai ujung, itu rumah Bu Lastri, RT 02 nomor 05."),
    ("M_DarmaLastriRep_01", "Act1B_Darma_GoBuLastri_Repeat", 1, "KangDarma",
     "calm warm helpful reminder",
     "Di depan bengkel tinggal lurus aja sampai ujung, itu rumah Bu Lastri, RT 02 nomor 05. Ketuk aja pelan-pelan."),
    ("M_PreBuSari_01", "Act1B_Pre_BuSari", 1, "BuSari",
     "warm cheerful inviting warung owner",
     "Monggo, Mas, mampir dulu ke Warung Bu Sari. Kopi sama teh hangatnya masih ngebul nih."),
    ("M_PreBuSari_03", "Act1B_Pre_BuSari", 3, "BuSari",
     "warm easygoing hospitable",
     "Oh ya udah, Mas, nggak apa-apa. Kalau nanti ada perlu atau mau tanya-tanya soal desa, mampir aja lagi ya."),
    ("M_PreBuSariRep_01", "Act1B_Pre_BuSari_Repeat", 1, "BuSari",
     "warm casual friendly reminder",
     "Kalau nanti udah beres urusannya, mampir aja, Mas. Warung masih buka sampai sore."),
    ("M_SQ04Done_07", "Act1C_Darma_SQ04_Done", 7, "KangDarma",
     "calm thoughtful casual suggestion",
     "Sebelum sekolah ditutup, anak-anak biasa pulang lewat depan situ, Mas. Warungnya juga paling ramai kalau sore."),
    ("M_SQ04Done_08", "Act1C_Darma_SQ04_Done", 8, "KangDarma",
     "calm helpful understated hint",
     "Siapa tahu Bu Sari sempat lihat siapa aja yang lewat waktu Laras hilang."),
    ("M_SQ04Dur_01", "Act1C_Darma_SQ04_During", 1, "KangDarma",
     "calm clear helpful mechanic",
     "Ambil di rumah kayu persis sebelah bengkel ini, Mas Raka, alamatnya RT 02 nomor 02. Cari kunci inggris sama dua sekring cadangan di dalam ya."),
    ("M_SQ04Intro_05", "Act1C_Darma_SQ04_Intro", 5, "KangDarma",
     "warm casual practical request",
     "Bisa tolong ambilin kunci inggris sama dua sekring cadangan saya di rumah kayu persis sebelah bengkel ini? Alamatnya RT 02 nomor 02, yang punya lagi ke ladang."),
    ("M_SQ04Intro_06", "Act1C_Darma_SQ04_Intro", 6, "Raka",
     "polite agreeable young journalist",
     "Baik, Mas. Saya ambil di rumah kayu RT 02 nomor 02 yang persis sebelah bengkel ini ya. Pintunya nggak dikunci?"),
    ("M_LeaveB01_01", "Act1C_Raka_LeaveB01", 1, "Raka",
     "quiet somber reflective internal monologue leaving grieving mother's house",
     "Aku balik ke bengkel dulu, mau ngobrol sama Mas Darma soal temuan di kamar Laras."),
    ("M_BuSariDone_01", "Act1D_BuSari_SQ02_Done", 1, "BuSari",
     "warm appreciative softly hushed leaning closer",
     "Makasih ya, Mas Raka. Sini mendekat sedikit, dengerin pelan-pelan aja."),
    ("M_BuSariKnown_01", "Act1D_BuSari_SQ02_Intro_Known", 1, "BuSari",
     "warm casual neighborly recognition",
     "Eh, Mas yang tadi mampir lagi. Ada perlu apa sore-sore begini?"),
    ("M_BuSariKnown_06", "Act1D_BuSari_SQ02_Intro_Known", 6, "BuSari",
     "warm hushed helpful promise",
     "Iya, pas bakinya balik nanti saya ceritain pelan-pelan di sini. Ada roll film lebih juga di laci."),
    ("M_KartoDur_01", "Act1D_MbahKarto_SQ05_During", 1, "MbahKarto",
     "gentle frail calm elderly reminder",
     "Tiga sajadah di ruang sholat, sama tiga saklar lampu musholla ya, Nak."),
    ("M_KartoIntro_04", "Act1D_MbahKarto_SQ05_Intro", 4, "MbahKarto",
     "gentle frail warm elderly request",
     "Tolong bantu luruskan tiga sajadah di dalam, sama nyalakan ketiga lampu musholla. Nanti Mbah cerita."),
    ("M_KartoKnown_04", "Act1D_MbahKarto_SQ05_Intro_Known", 4, "MbahKarto",
     "gentle frail warm elderly request",
     "Bantu Mbah sebentar luruskan tiga sajadah di dalam, sama nyalakan ketiga lampu musholla. Nanti Mbah cerita."),
    ("M_SQ05Done_01", "Act1D_SQ05_AllDone", 1, "Raka",
     "calm grounded internal monologue",
     "Sajadah sama semua lampu musholla sudah beres. Kembali ke Mbah Karto dulu."),
    ("M_Yanto_01", "Ambient_KangYanto", 1, "KangYanto",
     "casual friendly villager greeting a newcomer",
     "Eh, sore, Mas. Baru lihat wajahnya di gang ini... main ke tempat saudara?"),
    ("M_Yanto_02", "Ambient_KangYanto", 2, "Raka",
     "polite relaxed casual small talk",
     "Sore, Mas. Bukan, saya Raka, baru mampir kemarin sore. Mas lagi sibuk apa nih?"),
    ("M_Yanto_03", "Ambient_KangYanto", 3, "KangYanto",
     "casual relaxed practical villager",
     "Oh, salam kenal, Mas Raka. Saya Yanto, biasa bantu urus saluran air. Ini lagi ngecek selokan habis hujan semalam."),
    ("M_Yanto_04", "Ambient_KangYanto", 4, "Raka",
     "polite casually inquiring",
     "Pantas masih agak menggenang ya. Kalau jalan ke sawah selatan sebelah sana masih bisa dilewati?"),
    ("M_Yanto_05", "Ambient_KangYanto", 5, "KangYanto",
     "practical mildly cautionary casual villager",
     "Wah, jangan dulu, Mas Raka. Pagarnya masih ditutup, pematangnya licin banget habis hujan. Tunggu agak kering besok aja."),
    ("M_AmbKarto_03", "Ambient_MbahKarto", 3, "MbahKarto",
     "warm gentle unhurried elderly greeting",
     "Alhamdulillah, Nak. Panggil saja Mbah Karto. Habis hujan begini, halaman musholla jadi sejuk sekali buat duduk-duduk."),
    ("M_AmbKartoRep_01", "Ambient_MbahKarto_Repeat", 1, "MbahKarto",
     "warm slow gentle elderly invitation",
     "Monggo duduk dulu kalau capek jalan, Nak. Anginnya lagi enak sore ini."),
    ("M_BarCem_01", "Barrier_CemeteryClosedAfterSQ03", 1, "Raka",
     "calm matter-of-fact internal monologue",
     "Gerbang makamnya sudah digembok lagi oleh Mbah Wiro."),
    ("M_BarDam_01", "Barrier_RiverDam_Gate", 1, "Raka",
     "quiet observant cautious internal monologue",
     "Pintu besi bendungannya berkarat parah, digembok rapat, dan atasnya penuh tombak. Jelas jalur pintu air ini sengaja ditutup."),
    ("M_NPCBuSari_01", "NPC_BuSari", 1, "BuSari",
     "warm welcoming casual warung owner",
     "Monggo mampir, Mas. Saya Bu Sari, yang jaga warung sini. Ada yang perlu dicari, Mas?"),
    ("M_NPCBuSari_06", "NPC_BuSari", 6, "BuSari",
     "warm hushed helpful promise",
     "Iya, nanti pas bakinya balik saya ceritain pelan-pelan di sini. Di laci juga ada roll film lebih."),
]


def load_api_keys() -> list[str]:
    env_file = ROOT_DIR / ".env"
    keys: list[str] = []
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = line.strip()
            if s.startswith("GEMINI_API_KEY") and "=" in s:
                val = s.split("=", 1)[1].strip().strip('"').strip("'")
                if val and val not in keys:
                    keys.append(val)
    if not keys:
        raise RuntimeError("No GEMINI_API_KEY found in .env")
    return keys


def parse_rate(mime_type: str) -> int:
    for param in mime_type.split(";"):
        p = param.strip()
        if p.lower().startswith("rate="):
            try:
                return int(p.split("=", 1)[1])
            except ValueError:
                pass
    return SAMPLE_RATE


def write_pcm_wav(path: Path, pcm: bytes, rate: int = SAMPLE_RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(pcm)


def read_pcm_wav(path: Path) -> tuple[bytes, int]:
    with wave.open(str(path), "rb") as wf:
        assert wf.getnchannels() == 1 and wf.getsampwidth() == 2
        return wf.readframes(wf.getnframes()), wf.getframerate()


def trim_silence(pcm: bytes, rate: int, threshold: int = 220, keep_sec: float = 0.05) -> bytes:
    n = len(pcm) // 2
    if n == 0:
        return pcm
    samples = struct.unpack(f"<{n}h", pcm)
    first = 0
    while first < n and abs(samples[first]) < threshold:
        first += 1
    last = n - 1
    while last > first and abs(samples[last]) < threshold:
        last -= 1
    keep = int(rate * keep_sec)
    start = max(0, first - keep)
    end = min(n, last + keep + 1)
    return pcm[start * 2 : end * 2]


def estimate_f0_hz(pcm: bytes, rate: int) -> float:
    n = len(pcm) // 2
    if n < rate // 5:
        return 0.0
    samples = struct.unpack(f"<{n}h", pcm)
    win = int(rate * 0.03)
    hop = int(rate * 0.015)
    min_lag = int(rate / 380)
    max_lag = int(rate / 70)
    f0s: list[float] = []
    for pos in range(0, n - win - max_lag, hop):
        seg = samples[pos : pos + win]
        energy = sum(s * s for s in seg)
        if energy < win * (650 ** 2):
            continue
        best_lag = 0
        best_corr = 0.0
        for lag in range(min_lag, max_lag):
            c = sum(seg[j] * samples[pos + j + lag] for j in range(0, win, 2))
            if c > best_corr:
                best_corr = c
                best_lag = lag
        if best_lag > 0 and best_corr > 0.35 * (energy / 2.0):
            f0s.append(rate / best_lag)
    if not f0s:
        return 0.0
    f0s.sort()
    return round(f0s[len(f0s) // 2], 1)


class KeyPool:
    def __init__(self, keys: list[str]):
        self.keys = keys
        self.clients = [
            genai.Client(api_key=k, http_options=types.HttpOptions(api_version="v1beta"))
            for k in keys
        ]
        self.exhausted = [False] * len(keys)
        self.last_used = [0.0] * len(keys)
        self.cursor = 0

    def active_count(self) -> int:
        return sum(1 for ex in self.exhausted if not ex)

    def acquire(self) -> tuple[int, genai.Client]:
        active = [i for i, ex in enumerate(self.exhausted) if not ex]
        if not active:
            raise RuntimeError("ALL Gemini API keys exhausted quota on gemini-3.8-flash-tts.")
        best_i = active[0]
        best_wait = float("inf")
        now = time.monotonic()
        for offset in range(len(self.clients)):
            idx = (self.cursor + offset) % len(self.clients)
            if self.exhausted[idx]:
                continue
            wait = max(0.0, PER_KEY_COOLDOWN_SEC - (now - self.last_used[idx])) if self.last_used[idx] > 0 else 0.0
            if wait < best_wait:
                best_wait = wait
                best_i = idx
        if best_wait > 0:
            time.sleep(best_wait)
        self.cursor = (best_i + 1) % len(self.clients)
        self.last_used[best_i] = time.monotonic()
        return best_i, self.clients[best_i]

    def mark_exhausted(self, idx: int) -> None:
        self.exhausted[idx] = True


def synthesize_clip(pool: KeyPool, clip_id: str, speaker: str, delivery: str, text: str, out_path: Path) -> float:
    profile = SPEAKER_PROFILES[speaker]
    voice_name = profile["voice"]
    full_style = f"{profile['persona']}; {delivery}"

    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part(
                    text=text,
                    speech_metadata=types.SpeechMetadata(style=full_style),
                ),
            ],
        ),
    ]
    config = types.GenerateContentConfig(
        temperature=1,
        response_modalities=["audio"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice_name)
            ),
        ),
    )

    pcm = bytearray()
    rate = SAMPLE_RATE
    last_err: Exception | None = None
    for attempt in range(1, 12):
        idx, client = pool.acquire()
        try:
            pcm.clear()
            for chunk in client.models.generate_content_stream(
                model=MODEL_ID,
                contents=contents,
                config=config,
            ):
                if not chunk.parts:
                    continue
                p0 = chunk.parts[0]
                if p0.inline_data and p0.inline_data.data:
                    pcm.extend(p0.inline_data.data)
                    if p0.inline_data.mime_type:
                        rate = parse_rate(p0.inline_data.mime_type)
            if pcm:
                break
        except Exception as err:
            last_err = err
            msg = str(err).replace("\n", " ")
            if "401" in msg or "403" in msg or "UNAUTHENTICATED" in msg or "API_KEY_INVALID" in msg or "PERMISSION_DENIED" in msg:
                pool.mark_exhausted(idx)
                print(f"KEY#{idx+1} rejected ({msg[:110]}); skipping", flush=True)
                continue
            if "PerDay" in msg or ("quota" in msg.lower() and "day" in msg.lower()) or ("429" in msg and "PerMinute" not in msg and "minute" not in msg.lower()):
                pool.mark_exhausted(idx)
                print(f"KEY#{idx+1} exhausted daily quota; rotating ({pool.active_count()} left)", flush=True)
                continue
            m = re.search(r"retry in (\d+(?:\.\d+)?)s", msg)
            wait_s = int(float(m.group(1))) + 2 if m else min(28, 6 * attempt)
            print(f"RETRY {clip_id} (key#{idx+1}, att {attempt}, wait {wait_s}s): {msg[:100]}", flush=True)
            time.sleep(wait_s)
    else:
        raise RuntimeError(f"Failed {clip_id}: {last_err}")

    trimmed = trim_silence(bytes(pcm), rate)
    f0 = estimate_f0_hz(trimmed, rate)
    if speaker == "BuSari" and 0 < f0 < 150:
        print(f"WARN LOW F0 on female BuSari clip {clip_id}: {f0:.1f} Hz", flush=True)
    write_pcm_wav(out_path, bytes(pcm), rate)
    dur = (len(trimmed) / 2) / rate
    print(f"OK [{speaker:12s}/{voice_name:5s}] {clip_id:22s} dur={dur:4.2f}s f0={f0:5.1f}Hz", flush=True)
    return f0


def pack_batch(batch_name: str, lines: list[tuple[str, str, int, str, str, str]], clips_dir: Path) -> None:
    ready = []
    for cid, seq_id, line_idx, spk, _st, text in lines:
        p = clips_dir / f"{cid}.wav"
        if p.exists() and p.stat().st_size > 2000:
            ready.append((cid, seq_id, line_idx, spk, text, p))
    if not ready:
        print(f"0 cached clips for batch {batch_name}", flush=True)
        return

    pad_bytes = b"\x00\x00" * int(SAMPLE_RATE * PAD_SECONDS)
    parts: list[tuple[bytearray, dict[str, dict]]] = []
    cur_pcm = bytearray(pad_bytes)
    cur_clips: dict[str, dict] = {}
    cur_sec = PAD_SECONDS

    for cid, seq_id, line_idx, spk, text, wav_path in ready:
        pcm, rate = read_pcm_wav(wav_path)
        assert rate == SAMPLE_RATE, f"Unexpected rate {rate} on {cid}"
        trimmed = trim_silence(pcm, rate)
        if cur_clips and (len(cur_pcm) + len(trimmed) + len(pad_bytes)) > MAX_PART_BYTES:
            parts.append((cur_pcm, cur_clips))
            cur_pcm = bytearray(pad_bytes)
            cur_clips = {}
            cur_sec = PAD_SECONDS
        dur = (len(trimmed) / 2) / rate
        start_t = round(cur_sec, 3)
        end_t = round(cur_sec + dur, 3)
        cur_clips[cid] = {
            "seqId": seq_id,
            "lineIdx": line_idx,
            "speaker": spk,
            "voice": SPEAKER_PROFILES[spk]["voice"],
            "model": MODEL_ID,
            "start": start_t,
            "end": end_t,
            "duration": round(dur, 3),
            "f0Hz": estimate_f0_hz(trimmed, rate),
            "text": text,
        }
        cur_pcm.extend(trimmed)
        cur_pcm.extend(pad_bytes)
        cur_sec += dur + PAD_SECONDS
    if cur_clips:
        parts.append((cur_pcm, cur_clips))

    out_dir = ROOT_DIR / "build" / "audio"
    summary = []
    for p_idx, (pcm_buf, clips_map) in enumerate(parts, 1):
        suffix = "" if len(parts) == 1 else f"_p{p_idx}"
        wav_out = out_dir / f"{batch_name}_canonical_atlas{suffix}.wav"
        json_out = out_dir / f"{batch_name}_canonical_atlas{suffix}.json"
        write_pcm_wav(wav_out, bytes(pcm_buf), SAMPLE_RATE)
        total_dur = round((len(pcm_buf) / 2) / SAMPLE_RATE, 3)
        manifest = {
            "batch": batch_name,
            "model": MODEL_ID,
            "speechMetadata": True,
            "atlasWav": str(wav_out.relative_to(ROOT_DIR)).replace("\\", "/"),
            "sampleRate": SAMPLE_RATE,
            "padSeconds": PAD_SECONDS,
            "clipCount": len(clips_map),
            "totalDurationSec": total_dur,
            "sizeBytes": wav_out.stat().st_size,
            "clips": clips_map,
        }
        json_out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"PACKED {wav_out.name}: {len(clips_map)} clips | {total_dur:.2f}s | {wav_out.stat().st_size / (1024*1024):.2f} MB", flush=True)
        summary.append(str(json_out))
    missing = [cid for cid, *_ in lines if not ((clips_dir / f"{cid}.wav").exists() and (clips_dir / f"{cid}.wav").stat().st_size > 2000)]
    print(f"BATCH {batch_name}: {len(ready)}/{len(lines)} ready | missing={len(missing)}", flush=True)
    if missing:
        print("MISSING:", ", ".join(missing), flush=True)


def run_batch(pool: KeyPool | None, batch_name: str, lines: list[tuple[str, str, int, str, str, str]], clips_dir: Path, pack_only: bool) -> bool:
    clips_dir.mkdir(parents=True, exist_ok=True)
    ok_all = True
    if not pack_only and pool is not None:
        for i, (cid, _seq, _idx, spk, style, text) in enumerate(lines, 1):
            out = clips_dir / f"{cid}.wav"
            if out.exists() and out.stat().st_size > 2000:
                print(f"[{i}/{len(lines)}] CACHED {cid}", flush=True)
                continue
            print(f"[{i}/{len(lines)}] GEN {cid} ({spk}/{SPEAKER_PROFILES[spk]['voice']})...", flush=True)
            try:
                synthesize_clip(pool, cid, spk, style, text, out)
            except Exception as exc:
                print(f"STOPPED batch {batch_name} at {cid}: {exc}", flush=True)
                ok_all = False
                break
    pack_batch(batch_name, lines, clips_dir)
    return ok_all


def main() -> None:
    batch_arg = "act1e"
    pack_only = "--pack" in sys.argv
    for idx, a in enumerate(sys.argv):
        if a == "--batch" and idx + 1 < len(sys.argv):
            batch_arg = sys.argv[idx + 1]

    pool: KeyPool | None = None
    if not pack_only:
        keys = load_api_keys()
        print(f"Loaded {len(keys)} Gemini API key(s) | STRICT MODEL={MODEL_ID} + SpeechMetadata", flush=True)
        pool = KeyPool(keys)

    if batch_arg in ("act1e", "all"):
        ok1 = run_batch(pool, "act1e", ACT1E_LINES, ROOT_DIR / "build" / "audio" / "act1e_canonical_clips", pack_only)
        if not ok1 and batch_arg == "all":
            print("Halting before m44 because quota ran out.", flush=True)
            return
    if batch_arg in ("m44", "all"):
        run_batch(pool, "act1_m44", ACT1_M44_LINES, ROOT_DIR / "build" / "audio" / "act1_m44_canonical_clips", pack_only)


if __name__ == "__main__":
    main()
