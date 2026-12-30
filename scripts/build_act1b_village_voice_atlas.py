"""Desa Jagad Liya (1996) — Generate & Pack ALL 47 Unique Act 1B Living Village, Kids, DOC-01 & Barrier TTS Clips.

Uses Gemini 3.8 Flash TTS (gemini-3.8-flash-tts) with round-robin rotation across
all GEMINI_API_KEY* entries in .env (respecting per-key Free-Tier 3 RPM limit).

Output:
  build/audio/act1b_village_clips/<clip_id>.wav  (cached individual clips)
  build/audio/act1b_village_voice_atlas.wav      (single Roblox-ready 24kHz 16-bit mono WAV)
  build/audio/act1b_village_voice_atlas.json     (exact start/end/duration timestamps per clip)
"""

import json
import re
import struct
import sys
import time
import wave
from pathlib import Path
from google import genai
from google.genai import types

ROOT_DIR = Path(__file__).resolve().parent.parent
CLIPS_DIR = ROOT_DIR / "build" / "audio" / "act1b_village_clips"
ATLAS_WAV = ROOT_DIR / "build" / "audio" / "act1b_village_voice_atlas.wav"
ATLAS_JSON = ROOT_DIR / "build" / "audio" / "act1b_village_voice_atlas.json"

MODEL_ID = "gemini-3.8-flash-tts"
PAD_SECONDS = 1.00
PER_KEY_COOLDOWN_SEC = 21.5

# Proven prebuilt Gemini voices only (official female voices: Aoede, Kore, Leda — NOT Fola!)
SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male journalist from the city, natural grounded Indonesian voice, clear diction",
    },
    "BuSari": {
        "voice": "Aoede",
        "persona": "45-year-old Central Javanese village warung owner woman, unmistakably feminine warm motherly welcoming voice, natural casual Central Javanese Indonesian accent",
    },
    "PenjagaRonda": {
        "voice": "Daro",
        "persona": "42-year-old Central Javanese village watchman, firm alert grounded slightly gruff male voice, rural Central Javanese Indonesian accent",
    },
    "PakHendra": {
        "voice": "Arlo",
        "persona": "38-year-old Central Javanese village clerk, polite composed steady male voice, natural Central Javanese Indonesian accent",
    },
    "BuNarti": {
        "voice": "Fola",
        "persona": "36-year-old friendly Central Javanese village mother, slightly brighter livelier neighborly female voice, natural Central Javanese Indonesian accent",
    },
    "MbahKarto": {
        "voice": "Bodi",
        "persona": "74-year-old elderly Central Javanese musholla caretaker, gentle frail slightly raspy aged male voice, slow calm pace, rural Javanese accent",
    },
    "KangYanto": {
        "voice": "Rami",
        "persona": "36-year-old practical Central Javanese village man, relaxed casual male voice, natural rural Central Javanese Indonesian accent",
    },
    "BuWati": {
        "voice": "Fola",
        "persona": "42-year-old Central Javanese housewife, brisk slightly hurried neighborly female voice, natural Central Javanese Indonesian accent",
    },
    "Dimas": {
        "voice": "Koda",
        "persona": "9-year-old energetic Indonesian village boy, bright youthful cheeky child voice, playful natural delivery",
    },
    "Bima": {
        "voice": "Koda",
        "persona": "8-year-old playful Indonesian village boy, slightly higher breathier youthful child voice, curious natural delivery",
    },
    "Siti": {
        "voice": "Fola",
        "persona": "9-year-old shy Indonesian village girl, soft sweet youthful childlike female voice, calm gentle delivery",
    },
}

# Exact 47 unique clips verbatim synced with ReplicatedStorage.Shared.DialogueData
# Format: (clip_id, speaker, delivery_style, text)
VILLAGE_LINES: list[tuple[str, str, str, str]] = [
    # --- Bu Sari (Warung B04) ---
    ("BuSari_01", "BuSari", "warm, cheerful, inviting a passerby into her warung",
     "Monggo, Mas, mampir dulu ke Warung Bu Sari. Nasi hangat sama gorengan baru diangkat nih."),
    ("BuSari_02", "Raka", "polite, appreciative, politely declining food because in a hurry",
     "Makasih banyak, Bu, tapi belum dulu. Saya masih buru-buru mau lihat-lihat sekitar desa mumpung belum gelap."),
    ("BuSari_03", "BuSari", "warm, easygoing, hospitable, completely understanding",
     "Oh ya udah, Mas, nggak apa-apa. Kalau nanti sudah selesai keliling atau kerasa lapar, mampir aja lagi ya."),
    ("BuSari_Rep_01", "BuSari", "warm, casual, friendly reminder from behind the counter",
     "Kalau nanti udah beres urusannya, mampir aja, Mas. Gorengan sama teh hangatnya masih ada kok."),

    # --- Pak Slamet (Pos Ronda B05) ---
    ("Slamet_01", "PenjagaRonda", "polite, observant, casual guard noticing a newcomer",
     "Sore, Mas. Maaf, kayaknya baru kelihatan di kampung sini ya? Saya Slamet, yang biasa jaga pos ronda sini."),
    ("Slamet_02", "Raka", "polite, relaxed, casual introduction",
     "Sore, Pak Slamet. Iya, saya Raka, baru masuk kemarin sore. Cuma jalan-jalan sebentar lihat desa."),
    ("Slamet_03", "PenjagaRonda", "steady, mildly serious, practical village caution",
     "Oh, hati-hati ya, Mas, jalanan masih licin habis hujan. Jangan keasyikan di luar lewat maghrib, kabutnya cepat turun."),
    ("Slamet_Rep_01", "PenjagaRonda", "calm, matter-of-fact reminder",
     "Silakan lanjut jalan, Mas Raka. Sebelum jam enam udah usahakan balik ke tempat aman aja."),

    # --- Bu Narti (Ibu Warga B16) ---
    ("Narti_01", "BuNarti", "warm, gently curious neighbor noticing a stranger",
     "Eh, sore, Mas... baru kelihatan ya? Lagi mampir ke tempat saudara di sini?"),
    ("Narti_02", "Raka", "polite, casual, relaxed small talk",
     "Sore, Bu. Bukan, cuma lagi mampir aja. Lumayan ramai juga ya sore begini, anak-anak masih pada main."),
    ("Narti_03", "BuNarti", "warm, conversational, lightly reminding about dusk curfew",
     "Iya, mumpung hujan reda dan udaranya adem. Tapi begitu kentongan maghrib bunyi, biasanya langsung dipanggil masuk semua."),
    ("Narti_Rep_01", "BuNarti", "warm, polite parting greeting",
     "Monggo dilanjut jalan-jalannya, Mas. Hati-hati kalau nanti kabut udah mulai turun."),

    # --- Pak Hendra (Perangkat Desa B16) ---
    ("Hendra_01", "PakHendra", "polite, composed village clerk greeting a visitor",
     "Sore, Mas. Ada perlu ke balai desa atau mau ketemu Pak Lurah?"),
    ("Hendra_02", "Raka", "polite, casual, unhurried",
     "Belum, Pak, cuma lagi jalan keliling kampung aja mumpung masih terang."),
    ("Hendra_03", "PakHendra", "warm, helpful, casual introduction at the end",
     "Oh silakan, Mas. Kalau nanti ada urusan surat, cari aja saya, Hendra. Biasanya masih di balai sampai sore."),
    ("Hendra_Rep_01", "PakHendra", "neutral, helpful, brief",
     "Balai desa buka sampai sore, Mas. Kalau butuh apa-apa, bilang aja."),

    # --- Mbah Karto (Mbah Penjaga Musholla B03) ---
    ("Karto_01", "MbahKarto", "warm, gentle, unhurried elderly greeting",
     "Monggo, Nak... baru lihat wajahnya. Datang dari kota ya?"),
    ("Karto_02", "Raka", "respectful, polite, appreciative of the quiet atmosphere",
     "Iya, Mbah. Suasananya tenang banget ya di sekitar musholla sini."),
    ("Karto_03", "MbahKarto", "warm, gentle caution, slightly hushed at the end",
     "Alhamdulillah, Nak. Asal jangan terlalu sore aja di luar. Kalau bedug maghrib udah bunyi, desa ini langsung sunyi."),
    ("Karto_Rep_01", "MbahKarto", "warm, slow, elderly parting advice",
     "Hati-hati di jalan, Nak. Sebentar lagi udah masuk waktu petang."),

    # --- Kang Yanto (Warga Desa strolling south-center) ---
    ("Yanto_01", "KangYanto", "casual, practical villager pausing from checking drainage",
     "Sore, Mas. Lagi ngecek selokan aja nih, habis hujan deras semalam takutnya mampet."),
    ("Yanto_02", "Raka", "polite, casually inquiring",
     "Oh iya, Mas. Jalur ke sawah selatan masih bisa dilewati nggak?"),
    ("Yanto_03", "KangYanto", "mildly concerned, practical warning pointing south",
     "Wah, jangan dulu, Mas. Pagar selatan ditutup, pematangnya masih becek banget habis hujan. Tunggu besok aja kalau mau ke sana."),
    ("Yanto_Rep_01", "KangYanto", "casual, matter-of-fact",
     "Selokannya udah lumayan surut, Mas. Tapi arah sawah selatan masih becek banget."),

    # --- Bu Wati (Ibu Warga strolling north-warung) ---
    ("Wati_01", "BuWati", "hurried, polite, slightly rushed walking past",
     "Permisi, Mas... maaf agak buru-buru, mau cepet pulang ngangkat jemuran sebelum angin sore turun."),
    ("Wati_02", "Raka", "polite, accommodating",
     "Oh silakan, Bu, nggak apa-apa."),
    ("Wati_Rep_01", "BuWati", "hurried, polite brief nod",
     "Permisi dulu ya, Mas, takut keburu gelap."),

    # --- Dimas (Anak Desa playing tag at B02) ---
    ("Dimas_01", "Dimas", "curious, slightly shy then cheeky village boy noticing a stranger",
     "Eh...? Mas siapa? Bukan orang kampung sini ya?"),
    ("Dimas_02", "Raka", "warm, friendly adult talking gently to a child",
     "Bukan, Dek, baru mampir dari kota. Lagi main apa nih, kok lari-larian terus?"),
    ("Dimas_03", "Dimas", "cheerful, playful, protesting to his friend mid-tag game",
     "Main kejar-kejaran, Mas! Eh, jangan curang dong, aku kan lagi berhenti ngomong!"),
    ("Dimas_Rep_01", "Dimas", "playful, hurried, laughing mid-chase",
     "Minggir dulu, Mas, nanti ketangkap!"),

    # --- Bima (Anak Desa playing tag at B02) ---
    ("Bima_01", "Bima", "out of breath, giggling, curious young boy noticing a camera",
     "Hosh... hosh... Mas dari mana? Kok bawa kamera gitu di tas?"),
    ("Bima_02", "Raka", "warm, calm, gentle friendly reminder",
     "Dari kota, Dek, lagi jalan-jalan lihat kampung aja. Hati-hati larinya ya, tanahnya masih agak licin."),
    ("Bima_03", "Bima", "cheerful, honest, innocent kid explaining mom's rule",
     "Nggak apa-apa, Mas, yang penting nggak lari jauh-jauh. Kata ibu kalau udah bunyi kentongan sore harus langsung pulang."),
    ("Bima_Rep_01", "Bima", "playful, excited, hurrying after his friend",
     "Aduh, dia larinya cepet banget, Mas! Aku kejar dulu!"),

    # --- Siti (Anak Desa resting at B02 edge) ---
    ("Siti_01", "Siti", "shy, soft, polite young village girl",
     "Eh... sore, Mas. Lagi nyari siapa di pendopo?"),
    ("Siti_02", "Raka", "warm, gentle, reassuring",
     "Nggak nyari siapa-siapa kok, Dek, cuma jalan santai. Kamu nggak ikut main sama mereka?"),
    ("Siti_03", "Siti", "tired, sweet, innocent kid sighing gently",
     "Capek, Mas... mereka larinya nggak berhenti-berhenti. Bentar lagi juga udah dipanggil pulang sama ibu."),
    ("Siti_Rep_01", "Siti", "soft, quiet, calm",
     "Sebentar lagi sore banget, Mas. Abis ini aku juga mau pulang."),

    # --- 2 New DOC-01 Photo Thoughts (Raka) ---
    ("Photo_Pendopo", "Raka", "quiet observant internal monologue, mildly struck by how normal the village looks",
     "Anak-anak masih main kejar-kejaran di depan pendopo... sore di sini kelihatannya benar-benar normal."),
    ("Photo_BalaiDesa", "Raka", "quiet thoughtful internal monologue, subtle unease under the surface",
     "Balai Desa Jagad Liya. Warganya santai ngobrol di depan, nggak ada tanda-tanda kampung ini lagi geger."),

    # --- 5 Act 1 Barrier Thoughts (Raka) ---
    ("Barrier_Sawah1", "Raka", "calm matter-of-fact internal monologue",
     "Pagar ke sawah selatan ditutup rapat. Lagian pematangnya masih becek banget habis hujan, nggak ada perlu ke sana sore ini."),
    ("Barrier_Sawah2", "Raka", "brief practical internal monologue",
     "Lumpurnya dalam banget di balik pagar itu... mending fokus dulu di area desa."),
    ("Barrier_L05", "Raka", "observant internal monologue examining heavy chains",
     "Jembatan beton ke timur dirantai besi tebal sama digembok. Nggak bakal bisa lewat tanpa pemotong besi."),
    ("Barrier_L06", "Raka", "observant practical internal monologue",
     "Jembatan bambunya ketutup tumpukan bambu tumbang yang rapat. Butuh kapak buat buka jalan ini."),
    ("Barrier_Cemetery", "Raka", "quiet cautious internal monologue",
     "Gerbang makamnya digembok dari luar. Mungkin harus minta izin penjaganya dulu nanti."),

    # --- 6 Cheerful Outdoor Kids Chasing Callouts (3D spatial ambiance) ---
    ("KidsPlay_Dimas_1", "Dimas", "energetic laughing playful boy shouting outdoors while running away",
     "Hahaha, nggak kena! Sini kejar aku!"),
    ("KidsPlay_Dimas_2", "Dimas", "cheeky teasing playful boy shouting while jogging outdoors",
     "Ayo buruan, pelan banget larinya!"),
    ("KidsPlay_Dimas_3", "Dimas", "giggling excited young boy teasing his friend outdoors",
     "Wleee, nggak bakal ketangkep!"),
    ("KidsPlay_Bima_1", "Bima", "playful slightly breathless boy shouting outdoors chasing his friend",
     "Heh, tungguin dong! Jangan curang!"),
    ("KidsPlay_Bima_2", "Bima", "excited playful boy laughing and chasing outdoors",
     "Awas ya, sebentar lagi kena nih!"),
    ("KidsPlay_Bima_3", "Bima", "laughing out of breath young boy calling out outdoors",
     "Hahaha, capek... jangan lari jauh-jauh!"),
]


def load_api_keys() -> list[str]:
    env_file = ROOT_DIR / ".env"
    keys: list[str] = []
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if line.startswith("GEMINI_API_KEY") and "=" in line:
                val = line.split("=", 1)[1].strip().strip('"').strip("'")
                if val and val not in keys:
                    keys.append(val)
    if not keys:
        raise RuntimeError("No GEMINI_API_KEY found in .env")
    # Prioritize newest keys first
    keys.reverse()
    return keys


def parse_rate(mime_type: str) -> int:
    for param in mime_type.split(";"):
        p = param.strip()
        if p.lower().startswith("rate="):
            try:
                return int(p.split("=", 1)[1])
            except ValueError:
                pass
    return 24000


def write_pcm_wav(path: Path, pcm: bytes, rate: int = 24000):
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


class KeyPool:
    def __init__(self, keys: list[str]):
        self.keys = keys
        self.use_vertex = [k.startswith("AQ.") for k in keys]
        self.clients = [
            (
                genai.Client(vertexai=True, api_key=k)
                if k.startswith("AQ.")
                else genai.Client(api_key=k, http_options=types.HttpOptions(api_version="v1beta"))
            )
            for k in keys
        ]
        self.tried_fallback = [False] * len(keys)
        self.exhausted = [False] * len(keys)
        self.last_used = [0.0] * len(keys)
        self.cursor = 0

    def switch_aq_fallback(self, idx: int) -> bool:
        if self.use_vertex[idx] and not self.tried_fallback[idx]:
            self.tried_fallback[idx] = True
            self.use_vertex[idx] = False
            self.clients[idx] = genai.Client(
                api_key=self.keys[idx],
                http_options=types.HttpOptions(api_version="v1beta"),
            )
            self.last_used[idx] = 0.0
            return True
        return False

    def acquire(self) -> tuple[int, genai.Client]:
        active = [i for i, ex in enumerate(self.exhausted) if not ex]
        if not active:
            raise RuntimeError("ALL Gemini API keys exhausted daily quota (PerDay).")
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

    def mark_exhausted(self, idx: int):
        self.exhausted[idx] = True


def synthesize_clip(pool: KeyPool, clip_id: str, speaker: str, delivery: str, text: str, out_path: Path):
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
    rate = 24000
    last_err = None
    for attempt in range(1, 10):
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
            msg = str(err)
            if "PerDay" in msg or ("quota" in msg.lower() and "day" in msg.lower()):
                pool.mark_exhausted(idx)
                print(f"KEY #{idx + 1} exhausted daily quota; rotating for {clip_id}", flush=True)
                continue
            if any(code in msg for code in ("401", "403", "404", "NOT_FOUND", "API_KEY_INVALID", "PERMISSION_DENIED")):
                if pool.switch_aq_fallback(idx):
                    print(f"KEY #{idx + 1} Vertex failed ({msg[:100]}); trying Gemini v1beta fallback", flush=True)
                    continue
                pool.mark_exhausted(idx)
                print(f"KEY #{idx + 1} rejected ({msg[:120]}); marking unusable", flush=True)
                continue
            m = re.search(r"retry in (\d+(?:\.\d+)?)s", msg)
            wait_s = int(float(m.group(1))) + 2 if m else min(25, 5 * attempt)
            print(f"RETRY {clip_id} (key #{idx + 1}, attempt {attempt}, wait {wait_s}s): {msg[:100]}", flush=True)
            time.sleep(wait_s)
    else:
        raise RuntimeError(f"Failed {clip_id}: {last_err}")

    write_pcm_wav(out_path, bytes(pcm), rate)
    dur = (len(pcm) / 2) / rate
    print(f"OK [{speaker:12s}/{voice_name}] {clip_id:20s} ({dur:.2f}s)", flush=True)


def main():
    force = "--force" in sys.argv[1:]
    keys = load_api_keys()
    print(f"Loaded {len(keys)} Gemini API key(s). Total Act 1B Village clips: {len(VILLAGE_LINES)}", flush=True)
    pool = KeyPool(keys)

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    for clip_id, speaker, delivery, text in VILLAGE_LINES:
        clip_path = CLIPS_DIR / f"{clip_id}.wav"
        if clip_path.exists() and not force:
            pcm, rate = read_pcm_wav(clip_path)
            if (len(pcm) / 2) / rate > 0.30:
                print(f"CACHED {clip_id}", flush=True)
                continue
        synthesize_clip(pool, clip_id, speaker, delivery, text, clip_path)

    atlas_pcm = bytearray()
    atlas_rate = 24000
    pad_bytes = b"\x00\x00" * int(atlas_rate * PAD_SECONDS)
    atlas_pcm.extend(pad_bytes)

    manifest_clips: dict[str, dict] = {}
    cursor_sec = PAD_SECONDS

    for clip_id, speaker, _, text in VILLAGE_LINES:
        clip_path = CLIPS_DIR / f"{clip_id}.wav"
        pcm, rate = read_pcm_wav(clip_path)
        assert rate == atlas_rate, f"Unexpected sample rate {rate} for {clip_id}"
        trimmed = trim_silence(pcm, rate)
        dur = (len(trimmed) / 2) / rate
        start_t = round(cursor_sec, 3)
        end_t = round(cursor_sec + dur, 3)
        manifest_clips[clip_id] = {
            "speaker": speaker,
            "voice": SPEAKER_PROFILES[speaker]["voice"],
            "start": start_t,
            "end": end_t,
            "duration": round(dur, 3),
            "text": text,
        }
        atlas_pcm.extend(trimmed)
        atlas_pcm.extend(pad_bytes)
        cursor_sec += dur + PAD_SECONDS

    write_pcm_wav(ATLAS_WAV, bytes(atlas_pcm), atlas_rate)
    total_dur = round((len(atlas_pcm) / 2) / atlas_rate, 3)
    size_bytes = ATLAS_WAV.stat().st_size

    out_manifest = {
        "atlasWav": str(ATLAS_WAV.relative_to(ROOT_DIR)).replace("\\", "/"),
        "sampleRate": atlas_rate,
        "padSeconds": PAD_SECONDS,
        "clipCount": len(manifest_clips),
        "totalDurationSec": total_dur,
        "sizeBytes": size_bytes,
        "clips": manifest_clips,
    }
    ATLAS_JSON.write_text(json.dumps(out_manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"\nATLAS BUILT: {ATLAS_WAV.name} | {len(manifest_clips)} clips | {total_dur:.2f}s | {size_bytes / (1024*1024):.2f} MB",
        flush=True,
    )


if __name__ == "__main__":
    main()
