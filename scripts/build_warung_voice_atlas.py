"""Desa Jagad Liya (1996) — Generate & Pack ALL 25 Warung Zone TTS Lines into 1 Audio Atlas WAV.

Uses Gemini 3.8 Flash TTS (gemini-3.8-flash-tts) with round-robin rotation across
all GEMINI_API_KEY* entries in .env (respecting per-key Free-Tier 3 RPM limit).

Output:
  build/audio/warung_clips/<clip_id>.wav  (cached individual clips)
  build/audio/warung_voice_atlas.wav      (single Roblox-ready 24kHz 16-bit mono WAV)
  build/audio/warung_voice_atlas.json     (exact start/end/duration timestamps per clip)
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
CLIPS_DIR = ROOT_DIR / "build" / "audio" / "warung_clips"
ATLAS_WAV = ROOT_DIR / "build" / "audio" / "warung_voice_atlas.wav"
ATLAS_JSON = ROOT_DIR / "build" / "audio" / "warung_voice_atlas.json"

MODEL_ID = "gemini-3.8-flash-tts"
PAD_SECONDS = 1.00
PER_KEY_COOLDOWN_SEC = 21.5

SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male journalist, natural grounded Indonesian voice, clear diction",
    },
    "MbahNingsih": {
        "voice": "Fola",
        "persona": "72-year-old elderly Central Javanese grandmother, frail slightly raspy aged woman voice, slow warm pace, Javanese accent",
    },
    "PakKarno": {
        "voice": "Daro",
        "persona": "46-year-old friendly Central Javanese village man, relaxed warm slightly weathered male voice, casual rural Javanese accent",
    },
}

# Exact 25 finalized Warung Zone lines synced verbatim with ReplicatedStorage.Shared.DialogueData (lines 291-542)
# Format: (clip_id, speaker, delivery_style, text)
WARUNG_LINES: list[tuple[str, str, str, str]] = [
    # --- NPC_MbahNingsih (6 lines) ---
    (
        "NPC_MbahNingsih_01",
        "MbahNingsih",
        "warm, welcoming, mildly worried",
        "Hujan-hujan begini kok nekat lewat jalan hutan, Nak? Berteduh dulu, kopi masih hangat.",
    ),
    (
        "NPC_MbahNingsih_02",
        "PakKarno",
        "warm, friendly, hospitable",
        "Iya, Mas. Sini ikut berteduh di teras, motor Mas mogok tepat di depan warung ya?",
    ),
    (
        "NPC_MbahNingsih_03",
        "Raka",
        "polite, slightly tired, conversational",
        "Iya, Pak, Mbah... motor saya kehabisan bensin tepat di depan warung. Desa Jagad Liya masih jauh dari sini?",
    ),
    (
        "NPC_MbahNingsih_04",
        "PakKarno",
        "composed, helpful, introducing himself",
        "Sudah dekat kok, tinggal lewat terowongan barat. Kenalkan, saya Karno, warga dusun seberang yang mampir ngopi.",
    ),
    (
        "NPC_MbahNingsih_05",
        "MbahNingsih",
        "warm, gently worried, asking a favor",
        "Panggil saja Mbah Ningsih, Nak. Soal bensin nanti kita pikirkan. Ini teras lagi penuh daun basah kena angin, bantu Mbah sapukan dulu sama rapikan kayu bakar di samping ya.",
    ),
    (
        "NPC_MbahNingsih_06",
        "PakKarno",
        "warm, encouraging, practical",
        "Bantu sebentar ya, Mas, mumpung gerimisnya belum tambah deras. Nanti habis beres saya kasih tahu soal titipan bensin mandor kebun.",
    ),
    # --- NPC_MbahNingsih_KnownKarno (4 lines) ---
    (
        "NPC_MbahNingsih_KnownKarno_01",
        "MbahNingsih",
        "warm, welcoming, mildly worried",
        "Hujan-hujan begini kok nekat lewat jalan hutan, Nak? Tadi sudah ngobrol sama Pak Karno ya? Berteduh dulu, kopi masih hangat.",
    ),
    (
        "NPC_MbahNingsih_KnownKarno_02",
        "Raka",
        "polite, tired, hopeful",
        "Sudah, Mbah. Kata Pak Karno mungkin di sini ada info bensin cadangan, soalnya motor saya kehabisan bensin tepat di depan warung.",
    ),
    (
        "NPC_MbahNingsih_KnownKarno_03",
        "MbahNingsih",
        "warm, gently worried, asking a favor",
        "Panggil saja Mbah Ningsih, Nak. Sebentar ya, teras lagi kotor penuh daun basah kena angin. Bantu Mbah ambil sapu lidi buat nyapu teras sama rapikan kayu bakar di samping dulu, nanti baru kita urus bensinnya.",
    ),
    (
        "NPC_MbahNingsih_KnownKarno_04",
        "PakKarno",
        "warm, friendly, casual",
        "Bantu sebentar ya, Mas, biar terasnya nggak licin kena gerimis.",
    ),
    # --- NPC_MbahNingsih_DuringTask (1 line) ---
    (
        "NPC_MbahNingsih_DuringTask_01",
        "MbahNingsih",
        "warm, gentle reminder",
        "Sapu lidinya ada di teras warung, Nak. Sapukan daun basahnya dulu sama rapikan tumpukan kayu bakar di samping ya.",
    ),
    # --- NPC_MbahNingsih_AfterTask (5 lines) ---
    (
        "NPC_MbahNingsih_AfterTask_01",
        "Raka",
        "relieved, polite, curious",
        "Sudah beres semua, Mbah, Pak. Oh iya, pas nyapu di bawah bangku tadi saya nemu kliping koran lama tahun 1978 tentang bendungan Desa Jagad Liya.",
    ),
    (
        "NPC_MbahNingsih_AfterTask_02",
        "MbahNingsih",
        "hushed, fearful, grave warning, lowered voice",
        "Kamu nemu koran itu ya, Nak... Dengar pesan Mbah baik-baik. Kalau sudah lewat terowongan barat dan malam turun, jangan sekali-kali ke arah beringin utara.",
    ),
    (
        "NPC_MbahNingsih_AfterTask_03",
        "MbahNingsih",
        "scared, urgent whisper, caring at the end",
        "Kalau warga di sana mendadak hilang dari jalanan, cepat kunci pintu dan tunggu sampai pagi. Nih, simpan perban ini buat jaga-jaga di jalan.",
    ),
    (
        "NPC_MbahNingsih_AfterTask_04",
        "PakKarno",
        "serious, practical, pointing",
        "Sekarang soal motormu, Mas. Tadi mandor kebun lewat arah seberang jalan. Coba cek gubuk tua di depan sana, biasanya dia nitip jerigen bensin cadangan di dalam.",
    ),
    (
        "NPC_MbahNingsih_AfterTask_05",
        "Raka",
        "quiet uneasy internal monologue, muttering to himself",
        "Dua orang itu sama-sama mewanti-wanti soal desa di balik terowongan... ada apa sebenarnya di Desa Jagad Liya?",
    ),
    # --- NPC_MbahNingsih_Repeat (2 lines) ---
    (
        "NPC_MbahNingsih_Repeat_01",
        "MbahNingsih",
        "worried, helpful reminder",
        "Coba cek gubuk tua di jalur hutan seberang sana, Nak. Kadang mandor jalan nitip jerigen bensin cadangan di sana.",
    ),
    (
        "NPC_MbahNingsih_Repeat_02",
        "PakKarno",
        "serious, cautionary",
        "Begitu tangki motormu terisi nanti, jangan berlama-lama di jalan ya, Mas. Sebentar lagi kabutnya turun tebal.",
    ),
    # --- Ambient_PakKarno (4 lines) ---
    (
        "Ambient_PakKarno_01",
        "PakKarno",
        "warm, relaxed, welcoming",
        "Gerimis sore begini enaknya memang ngopi dulu di teras, Mas. Kenalkan, saya Karno, motor Mas mogok tepat di depan warung ya?",
    ),
    (
        "Ambient_PakKarno_02",
        "Raka",
        "polite, slightly tired",
        "Iya, Pak... motor saya kehabisan bensin pas depan sini. Desa Jagad Liya masih jauh?",
    ),
    (
        "Ambient_PakKarno_03",
        "PakKarno",
        "helpful, practical, pointing",
        "Sudah dekat kok, tinggal lewat terowongan barat. Coba ngobrol dulu sama yang punya warung sebelah sini, barangkali beliau tahu di mana mandor kebun nitip bensin cadangan.",
    ),
    (
        "Ambient_PakKarno_04",
        "PakKarno",
        "lowered voice, worried, cautionary warning",
        "Cuma pesan saya nanti kalau udah lewat terowongan, jangan keluyuran setelah maghrib ya. Warga di lembah sana agak tertutup sama orang kota.",
    ),
    # --- Ambient_PakKarno_DuringTask (1 line) ---
    (
        "Ambient_PakKarno_DuringTask_01",
        "PakKarno",
        "warm, encouraging, relaxed",
        "Pelan-pelan aja beresin terasnya, Mas, sapu lidinya ada di sebelah situ. Nanti habis rapi baru kita urus soal bensin motormu.",
    ),
    # --- Ambient_PakKarno_Known (2 lines) ---
    (
        "Ambient_PakKarno_Known_01",
        "PakKarno",
        "warm, relaxed, friendly",
        "Sini duduk lagi kalau masih gerimis, Mas. Kopi tubruk di teras memang paling pas buat sore dingin begini.",
    ),
    (
        "Ambient_PakKarno_Known_02",
        "PakKarno",
        "serious, cautionary reminder",
        "Ingat pesan tadi ya, warga di lembah sana agak curigaan sama orang kota. Jangan asal masuk pekarangan rumah orang sebelum permisi.",
    ),
]


def load_api_keys() -> list[str]:
    env_file = ROOT_DIR / ".env"
    keys: list[str] = []
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("GEMINI_API_KEY") and "=" in line:
                val = line.split("=", 1)[1].strip().strip('"').strip("'")
                if val and val not in keys:
                    keys.append(val)
    if not keys:
        raise RuntimeError("No GEMINI_API_KEY found in .env")
    # Prefer newest key first (e.g. GEMINI_API_KEY_5) so exhausted keys are skipped quickly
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
        # Pick the active key that is ready soonest (round-robin tie-break)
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
                print(f"KEY #{idx + 1} rejected ({msg[:140]}); marking unusable", flush=True)
                continue
            m = re.search(r"retry in (\d+(?:\.\d+)?)s", msg)
            wait_s = int(float(m.group(1))) + 2 if m else min(25, 5 * attempt)
            print(f"RETRY {clip_id} (key #{idx + 1}, attempt {attempt}, wait {wait_s}s): {msg[:120]}", flush=True)
            time.sleep(wait_s)
    else:
        raise RuntimeError(f"Failed {clip_id}: {last_err}")

    write_pcm_wav(out_path, bytes(pcm), rate)
    dur = (len(pcm) / 2) / rate
    print(f"OK [{speaker:11s}/{voice_name}] {clip_id:32s} ({dur:.2f}s)", flush=True)


def main():
    force = "--force" in sys.argv[1:]
    keys = load_api_keys()
    print(f"Loaded {len(keys)} Gemini API key(s). Total Warung clips: {len(WARUNG_LINES)}", flush=True)
    pool = KeyPool(keys)

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    for clip_id, speaker, delivery, text in WARUNG_LINES:
        clip_path = CLIPS_DIR / f"{clip_id}.wav"
        if clip_path.exists() and not force:
            pcm, rate = read_pcm_wav(clip_path)
            if (len(pcm) / 2) / rate > 0.4:
                print(f"CACHED {clip_id}", flush=True)
                continue
        synthesize_clip(pool, clip_id, speaker, delivery, text, clip_path)

    # Pack all 25 clips into 1 combined WAV atlas with exact timestamps
    atlas_pcm = bytearray()
    atlas_rate = 24000
    pad_bytes = b"\x00\x00" * int(atlas_rate * PAD_SECONDS)
    atlas_pcm.extend(pad_bytes)

    manifest_clips: dict[str, dict] = {}
    cursor_sec = PAD_SECONDS

    for clip_id, speaker, delivery, text in WARUNG_LINES:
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
