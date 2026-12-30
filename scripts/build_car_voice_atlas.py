"""Desa Jagad Liya (1996) — Generate & Pack ALL 15 Car-Mode TTS Lines into 1 Audio Atlas WAV.

Uses Gemini 3.8 Flash TTS (gemini-3.8-flash-tts) with round-robin rotation across
all GEMINI_API_KEY* entries in .env (respecting per-key Free-Tier 3 RPM limit).

Output:
  build/audio/car_clips/<clip_id>.wav  (cached individual clips)
  build/audio/car_voice_atlas.wav      (single Roblox-ready 24kHz 16-bit mono WAV)
  build/audio/car_voice_atlas.json     (exact start/end/duration timestamps per clip)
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
CLIPS_DIR = ROOT_DIR / "build" / "audio" / "car_clips"
ATLAS_WAV = ROOT_DIR / "build" / "audio" / "car_voice_atlas.wav"
ATLAS_JSON = ROOT_DIR / "build" / "audio" / "car_voice_atlas.json"

MODEL_ID = "gemini-3.8-flash-tts"
PAD_SECONDS = 1.00
PER_KEY_COOLDOWN_SEC = 21.5

SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male journalist, natural grounded Indonesian voice, clear diction",
    },
    "PakKarno": {
        "voice": "Daro",
        "persona": "46-year-old friendly Central Javanese village man, relaxed warm slightly weathered male voice, casual rural Javanese accent",
    },
}

# Exact 15 Car-specific lines (strictly zero em-dashes)
CAR_LINES: list[tuple[str, str, str, str]] = [
    # --- Car Prologue Ride & Driving (7 lines, Raka) ---
    (
        "Car_Prologue_Ride1",
        "Raka",
        "shivering slightly, muttering quietly inside a car in cold rain",
        "Hujan sore-sore gini... kaca depan makin buram, dingin banget udaranya.",
    ),
    (
        "Car_Prologue_Ride3",
        "Raka",
        "anxious, uneasy, hopeful sigh, speaking calmly",
        "Firasatku kurang enak... semoga kita sebentar lagi sampai di Desa Jagad Liya.",
    ),
    (
        "Car_Prologue_Stall",
        "Raka",
        "surprised, confused, startled reaction",
        "Lho... mesin mobilnya kenapa brebet-brebet gini?",
    ),
    (
        "Car_Prologue_NoFuel",
        "Raka",
        "frustrated sigh, mildly relieved at the end",
        "Aduh, bensin mobilnya habis... untung di depan ada warung.",
    ),
    (
        "Car_EngineStarted",
        "Raka",
        "relieved, urgent, focused",
        "Akhirnya mesin mobilnya nyala juga... ayo cepat masuk terowongan sebelum kabutnya makin tebal.",
    ),
    (
        "Car_DriveNoEngine",
        "Raka",
        "casual realization, quiet muttering",
        "Mesin mobilnya belum nyala... putar kontak dulu buat starter.",
    ),
    (
        "Car_StarterNoFuel",
        "Raka",
        "mildly resigned muttering",
        "Bensin mobilnya memang sudah kosong... harus diisi dulu.",
    ),
    # --- Warung Zone Car Dialogues (8 lines, PakKarno & Raka) ---
    (
        "Car_MbahNingsih_02",
        "PakKarno",
        "warm, friendly, hospitable",
        "Iya, Mas. Sini ikut berteduh di teras, mobilnya mogok tepat di depan warung ya?",
    ),
    (
        "Car_MbahNingsih_03",
        "Raka",
        "polite, slightly tired, conversational",
        "Iya, Pak, Mbah... mobil kami kehabisan bensin tepat di depan warung. Desa Jagad Liya masih jauh dari sini?",
    ),
    (
        "Car_MbahNingsih_KnownKarno_02",
        "Raka",
        "polite, tired, hopeful",
        "Sudah, Mbah. Kata Pak Karno mungkin di sini ada info bensin cadangan, soalnya mobil kami kehabisan bensin tepat di depan warung.",
    ),
    (
        "Car_MbahNingsih_AfterTask_04",
        "PakKarno",
        "serious, practical, pointing",
        "Sekarang soal mobilmu, Mas. Tadi mandor kebun lewat arah seberang jalan. Coba cek gubuk tua di depan sana, biasanya dia nitip jerigen bensin cadangan di dalam.",
    ),
    (
        "Car_MbahNingsih_Repeat_02",
        "PakKarno",
        "serious, cautionary",
        "Begitu tangki mobilmu terisi nanti, jangan berlama-lama di jalan ya, Mas. Sebentar lagi kabutnya turun tebal.",
    ),
    (
        "Car_PakKarno_01",
        "PakKarno",
        "warm, friendly, relaxed, introducing himself",
        "Gerimis sore begini enaknya memang ngopi dulu di teras, Mas. Kenalkan, saya Karno, mobilnya mogok tepat di depan warung ya?",
    ),
    (
        "Car_PakKarno_02",
        "Raka",
        "polite, slightly tired",
        "Iya, Pak... mobil kami kehabisan bensin pas depan sini. Desa Jagad Liya masih jauh?",
    ),
    (
        "Car_PakKarno_DuringTask_01",
        "PakKarno",
        "warm, encouraging, relaxed",
        "Pelan-pelan aja beresin terasnya, Mas, sapu lidinya ada di sebelah situ. Nanti habis rapi baru kita urus soal bensin mobilmu.",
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


def synthesize_clip(
    clients: list[genai.Client],
    key_last_used: list[float],
    exhausted: set[int],
    rr_cursor: list[int],
    clip_id: str,
    speaker: str,
    delivery: str,
    text: str,
    out_path: Path,
):
    profile = SPEAKER_PROFILES[speaker]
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
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=profile["voice"])
            ),
        ),
    )

    pcm = bytearray()
    rate = 24000
    last_err = None
    n_keys = len(clients)

    for attempt in range(1, 14):
        if len(exhausted) >= n_keys:
            raise RuntimeError(f"All {n_keys} Gemini API keys exhausted on {clip_id}: {last_err}")

        # Pick next non-exhausted key round-robin
        k_idx = rr_cursor[0] % n_keys
        for _ in range(n_keys):
            if k_idx not in exhausted:
                break
            k_idx = (k_idx + 1) % n_keys
        rr_cursor[0] = (k_idx + 1) % n_keys

        # Respect per-key cooldown
        elapsed = time.monotonic() - key_last_used[k_idx]
        if key_last_used[k_idx] > 0 and elapsed < PER_KEY_COOLDOWN_SEC:
            time.sleep(PER_KEY_COOLDOWN_SEC - elapsed)

        client = clients[k_idx]
        key_last_used[k_idx] = time.monotonic()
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
            if "PerDay" in msg or "API_KEY_INVALID" in msg or "PERMISSION_DENIED" in msg:
                exhausted.add(k_idx)
                print(f"KEY #{k_idx + 1} exhausted/invalid for {clip_id}, rotating...")
                continue
            m = re.search(r"retry in (\d+(?:\.\d+)?)s", msg)
            wait_s = min(25, int(float(m.group(1))) + 1) if m else min(15, 4 * attempt)
            print(f"RETRY {clip_id} (key #{k_idx + 1}, attempt {attempt}, wait {wait_s}s)")
            time.sleep(wait_s)
    else:
        raise RuntimeError(f"Failed {clip_id}: {last_err}")

    write_pcm_wav(out_path, bytes(pcm), rate)
    dur = (len(pcm) / 2) / rate
    print(f"OK {clip_id:32s} ({speaker:8s}, {dur:.2f}s)")


def main():
    force = "--force" in sys.argv[1:]
    keys = load_api_keys()
    print(f"Loaded {len(keys)} GEMINI_API_KEY(s) from .env")
    clients = [
        genai.Client(api_key=k, http_options=types.HttpOptions(api_version="v1beta"))
        for k in keys
    ]
    key_last_used = [0.0] * len(clients)
    exhausted: set[int] = set()
    rr_cursor = [0]

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    for clip_id, speaker, delivery, text in CAR_LINES:
        clip_path = CLIPS_DIR / f"{clip_id}.wav"
        if clip_path.exists() and not force:
            print(f"CACHED {clip_id}")
            continue
        synthesize_clip(clients, key_last_used, exhausted, rr_cursor, clip_id, speaker, delivery, text, clip_path)

    # Concatenate all 15 clips into 1 combined WAV atlas with exact timestamps
    atlas_pcm = bytearray()
    atlas_rate = 24000
    manifest: dict[str, dict] = {}
    pad_bytes = b"\x00\x00" * int(atlas_rate * PAD_SECONDS)
    atlas_pcm.extend(pad_bytes)

    for clip_id, speaker, _delivery, text in CAR_LINES:
        clip_path = CLIPS_DIR / f"{clip_id}.wav"
        raw_pcm, rate = read_pcm_wav(clip_path)
        assert rate == atlas_rate, f"Unexpected sample rate {rate} on {clip_id}"
        trimmed = trim_silence(raw_pcm, rate)
        start_s = round((len(atlas_pcm) / 2) / atlas_rate, 3)
        atlas_pcm.extend(trimmed)
        end_s = round((len(atlas_pcm) / 2) / atlas_rate, 3)
        manifest[clip_id] = {
            "speaker": speaker,
            "start": start_s,
            "end": end_s,
            "duration": round(end_s - start_s, 3),
            "text": text,
        }
        atlas_pcm.extend(pad_bytes)

    write_pcm_wav(ATLAS_WAV, bytes(atlas_pcm), atlas_rate)
    total_dur = round((len(atlas_pcm) / 2) / atlas_rate, 3)
    ATLAS_JSON.write_text(
        json.dumps({"totalDurationSec": total_dur, "padSeconds": PAD_SECONDS, "clips": manifest}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"DONE -> {ATLAS_WAV} ({total_dur:.2f}s, {len(manifest)} clips)")
    print(f"MANIFEST -> {ATLAS_JSON}")


if __name__ == "__main__":
    main()
