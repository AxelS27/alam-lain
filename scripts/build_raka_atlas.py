"""Desa Jagad Liya (1996) — Generate & Pack ALL Raka Spoken Lines into 1 Audio Atlas WAV.

Supports multiple GEMINI_API_KEY* entries in .env (auto-rotates if a key hits
daily quota) and respects the Free-Tier 3 RPM limit cleanly.

Output:
  build/audio/raka_voice_atlas.wav   (single Roblox-ready 24kHz 16-bit mono WAV)
  build/audio/raka_voice_atlas.json  (exact startTime/endTime timestamps per clip)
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
CLIPS_DIR = ROOT_DIR / "build" / "audio" / "raka_clips"
ATLAS_WAV = ROOT_DIR / "build" / "audio" / "raka_voice_atlas.wav"
ATLAS_JSON = ROOT_DIR / "build" / "audio" / "raka_voice_atlas.json"

MODEL_ID = "gemini-3.8-flash-tts"
VOICE_NAME = "Elio"
BASE_PERSONA = "26-year-old Indonesian male journalist, natural grounded Indonesian voice, clear diction"
PAD_SECONDS = 1.00

# All Raka spoken lines (blackscreen intro cards stay silent!)
RAKA_LINES: list[tuple[str, str, str]] = [
    # --- Prologue Cutscene: Motorcycle Ride in Rain (5 lines) ---
    (
        "Prologue_Ride1",
        "shivering slightly, muttering to himself in the cold rain, casual",
        "Hujan sore-sore gini... dingin banget rasanya.",
    ),
    (
        "Prologue_Ride2",
        "nervous, uneasy, looking around in a dark forest, hushed muttering",
        "Hutannya terasa agak serem ya... sepi banget, kabutnya juga makin turun.",
    ),
    (
        "Prologue_Ride3",
        "anxious, uneasy, hopeful sigh, muttering to himself",
        "Firasatku kurang enak... semoga sebentar lagi sampai di Desa Jagad Liya.",
    ),
    (
        "Prologue_Stall",
        "surprised, confused, startled reaction",
        "Lho... kenapa brebet-brebet?",
    ),
    (
        "Prologue_NoFuel",
        "frustrated sigh, mildly relieved at the end, casual muttering",
        "Aduh, bensinnya habis... untung di depan ada warung.",
    ),
    # --- Motorcycle Contextual Thoughts (2 lines) ---
    (
        "Moto_DriveNoEngine",
        "casual realization, quiet muttering to himself",
        "Mesinnya belum nyala... perlu distarter dulu.",
    ),
    (
        "Moto_StarterNoFuel",
        "mildly resigned muttering to himself",
        "Bensinnya memang sudah kosong... harus isi dulu.",
    ),
    # --- NPC Dialogue Replies (5 lines, synced with DialogueData) ---
    (
        "NPC_MbahNingsih_02",
        "polite, grateful, slightly tired conversational tone",
        "Makasih, Mbah. Motor saya mendadak mogok di depan. Desa Jagad Liya masih jauh?",
    ),
    (
        "NPC_KangDarma_03",
        "polite, earnest, curious investigative tone",
        "Makasih banyak, Kang. Saya Raka, wartawan dari kota. Saya mau tanya soal anak yang hilang...",
    ),
    (
        "NPC_BuLastri_03",
        "calm, empathetic, reassuring, firm promise",
        "Saya janji bakal cari tahu kebenarannya, Bu. Terakhir Bima sering main ke mana?",
    ),
    (
        "NPC_BuSari_02",
        "casual, polite, inquisitive conversational tone",
        "Kopi aja, Bu. Sekalian mau tanya... warga di sini memang selalu masuk rumah sebelum maghrib ya?",
    ),
    (
        "NPC_Bima_02",
        "urgent, warm, relieved, protective",
        "Bima! Ini Om Raka, Ibu nyuruh Om jemput kamu. Pegang tangan Om, kita pulang sekarang!",
    ),
]


def load_api_keys(prefer_idx: int = 0) -> list[str]:
    env_file = ROOT_DIR / ".env"
    keys: list[str] = []
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("GEMINI_API_KEY") and "=" in line:
                val = line.split("=", 1)[1].strip().strip('"').strip("'")
                if val and val not in keys:
                    keys.append(val)
    if 0 <= prefer_idx < len(keys):
        keys = [keys[prefer_idx]] + [k for i, k in enumerate(keys) if i != prefer_idx]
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


def synthesize_clip(clients: list[genai.Client], key_idx: list[int], clip_id: str, delivery: str, text: str, out_path: Path):
    full_style = f"{BASE_PERSONA}; {delivery}"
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
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=VOICE_NAME)
            ),
        ),
    )

    pcm = bytearray()
    rate = 24000
    last_err = None
    for attempt in range(1, 8):
        client = clients[key_idx[0]]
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
            if "PerDay" in msg and key_idx[0] + 1 < len(clients):
                key_idx[0] += 1
                print(f"SWITCHING to backup API key #{key_idx[0] + 1} for {clip_id}")
                continue
            m = re.search(r"retry in (\d+(?:\.\d+)?)s", msg)
            wait_s = int(float(m.group(1))) + 2 if m else min(25, 6 * attempt)
            print(f"RETRY {clip_id} (attempt {attempt}, wait {wait_s}s)")
            time.sleep(wait_s)
    else:
        raise RuntimeError(f"Failed {clip_id}: {last_err}")

    write_pcm_wav(out_path, bytes(pcm), rate)
    dur = (len(pcm) / 2) / rate
    print(f"OK {clip_id:20s} ({dur:.2f}s)")


def main():
    force = "--force" in sys.argv[1:]
    prefer_idx = 0
    for idx, flag in enumerate(["--key1", "--key2", "--key3", "--key4"]):
        if flag in sys.argv[1:]:
            prefer_idx = idx
    keys = load_api_keys(prefer_idx=prefer_idx)
    clients = [
        genai.Client(api_key=k, http_options=types.HttpOptions(api_version="v1beta"))
        for k in keys
    ]
    key_idx = [0]

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    generated_count = 0
    for clip_id, delivery, text in RAKA_LINES:
        clip_path = CLIPS_DIR / f"{clip_id}.wav"
        if clip_path.exists() and not force:
            print(f"CACHED {clip_id}")
            continue
        if generated_count > 0:
            # Stay safely under 3 RPM Free-Tier limit
            time.sleep(21.0)
        synthesize_clip(clients, key_idx, clip_id, delivery, text, clip_path)
        generated_count += 1

    # Concatenate all clips into 1 combined WAV atlas with exact timestamps
    atlas_pcm = bytearray()
    atlas_rate = 24000
    manifest: dict[str, dict] = {}
    pad_bytes = b"\x00\x00" * int(atlas_rate * PAD_SECONDS)
    atlas_pcm.extend(b"\x00\x00" * int(atlas_rate * 0.10))

    for clip_id, _, text in RAKA_LINES:
        clip_path = CLIPS_DIR / f"{clip_id}.wav"
        raw_pcm, rate = read_pcm_wav(clip_path)
        atlas_rate = rate
        trimmed = trim_silence(raw_pcm, rate)

        start_sec = round((len(atlas_pcm) / 2) / rate, 3)
        atlas_pcm.extend(trimmed)
        end_sec = round((len(atlas_pcm) / 2) / rate, 3)
        manifest[clip_id] = {
            "startTime": start_sec,
            "endTime": end_sec,
            "duration": round(end_sec - start_sec, 3),
            "text": text,
        }
        atlas_pcm.extend(pad_bytes)

    write_pcm_wav(ATLAS_WAV, bytes(atlas_pcm), atlas_rate)
    total_sec = round((len(atlas_pcm) / 2) / atlas_rate, 2)
    ATLAS_JSON.write_text(
        json.dumps(
            {
                "voice": VOICE_NAME,
                "sampleRate": atlas_rate,
                "totalDuration": total_sec,
                "clips": manifest,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    print(f"\nATLAS READY: {ATLAS_WAV.relative_to(ROOT_DIR)} ({total_sec}s, {ATLAS_WAV.stat().st_size:,} bytes, {len(manifest)} clips)")
    print(f"MANIFEST   : {ATLAS_JSON.relative_to(ROOT_DIR)}")


if __name__ == "__main__":
    main()
