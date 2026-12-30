"""Desa Jagad Liya (1996) — Generate & Pack AAA Title-Card Voice-Over + Kuntilanak Giggle into 1 Audio Atlas WAV.

Clips:
  1. Title_VO_01 (Raka/Elio): Explains Desa Jagad Liya & the 1978 mystery during the aerial drone zoom-out.
  2. Title_VO_02 (Raka/Elio): Raka's resolve to find Bima despite all the warnings.
  3. Title_Kuntilanak_Laugh (Kuntilanak/Fola): Chilling distant Indonesian kuntilanak "hihihihihi..." ghostly giggle on final fade-out.
"""

import json
import struct
import sys
import time
import wave
from pathlib import Path
from google import genai
from google.genai import types

ROOT_DIR = Path(__file__).resolve().parent.parent
CLIPS_DIR = ROOT_DIR / "build" / "audio" / "titlecard_clips"
ATLAS_WAV = ROOT_DIR / "build" / "audio" / "titlecard_voice_atlas.wav"
ATLAS_JSON = ROOT_DIR / "build" / "audio" / "titlecard_voice_atlas.json"

MODEL_ID = "gemini-3.8-flash-tts"
PAD_SECONDS = 1.00
PER_KEY_COOLDOWN_SEC = 21.5

SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male investigative journalist, grounded calm cinematic narrator voice, clear diction",
    },
    "Kuntilanak": {
        "voice": "Fola",
        "persona": "eerie supernatural Indonesian female ghost spirit (kuntilanak), high-pitched breathy chilling ghostly giggle echoing faintly from afar",
    },
}

TITLE_LINES: list[tuple[str, str, str, str]] = [
    (
        "Title_VO_01",
        "Raka",
        "slow cinematic documentary horror narration, solemn hushed reflective tone, deliberate measured pace with dramatic pauses",
        "Di balik terowongan gelap itu, berdiri Desa Jagad Liya... tempat di mana kabut tak pernah benar-benar pergi, dan setiap orang yang kutemui memperingatkan untuk tidak melangkah lebih jauh.",
    ),
    (
        "Title_VO_02",
        "Raka",
        "solemn haunted cinematic horror narration, quiet resolve mixed with deep dread, measured slow pace",
        "Entah apa yang sebenarnya menanti di dalam sana... apakah aku sanggup memecahkan misteri hilangnya anak di Desa Jagad Liya, atau justru aku yang tak akan pernah kembali?",
    ),
    (
        "Title_Kuntilanak_Laugh",
        "Kuntilanak",
        "creepy ghostly Indonesian kuntilanak giggle, eerie soft high-pitched laughing 'hihihihihi', chilling breathy horror whisper fading into darkness",
        "Hihihihihihi... hihihihi...",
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


def trim_silence(pcm: bytes, rate: int, threshold: int = 200, keep_sec: float = 0.08) -> bytes:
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


def synthesize_clip(clients, key_last_used, exhausted, rr_cursor, clip_id, speaker, delivery, text, out_path):
    profile = SPEAKER_PROFILES[speaker]
    full_style = f"{profile['persona']}; {delivery}"
    contents = [
        types.Content(
            role="user",
            parts=[types.Part(text=text, speech_metadata=types.SpeechMetadata(style=full_style))],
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
            raise RuntimeError(f"All keys exhausted on {clip_id}: {last_err}")
        k_idx = rr_cursor[0] % n_keys
        for _ in range(n_keys):
            if k_idx not in exhausted:
                break
            k_idx = (k_idx + 1) % n_keys
        rr_cursor[0] = (k_idx + 1) % n_keys
        elapsed = time.monotonic() - key_last_used[k_idx]
        if key_last_used[k_idx] > 0 and elapsed < PER_KEY_COOLDOWN_SEC:
            time.sleep(PER_KEY_COOLDOWN_SEC - elapsed)
        try:
            pcm.clear()
            key_last_used[k_idx] = time.monotonic()
            for chunk in clients[k_idx].models.generate_content_stream(model=MODEL_ID, contents=contents, config=config):
                if not chunk.parts:
                    continue
                for part in chunk.parts:
                    if part.inline_data and part.inline_data.data:
                        pcm.extend(part.inline_data.data)
                        if part.inline_data.mime_type:
                            rate = parse_rate(part.inline_data.mime_type)
            if len(pcm) > 400:
                trimmed = trim_silence(bytes(pcm), rate)
                write_pcm_wav(out_path, trimmed, rate)
                dur = len(trimmed) / (rate * 2)
                print(f"  [OK] {clip_id} ({speaker}/{profile['voice']}, key#{k_idx+1}): {dur:.2f}s", flush=True)
                return
        except Exception as e:
            last_err = e
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                if "PerDay" in str(e) or "daily" in str(e).lower():
                    exhausted.add(k_idx)
                else:
                    time.sleep(5.0)
            else:
                print(f"  [ERR] {clip_id}: {e}", flush=True)
                time.sleep(2.5)
    raise RuntimeError(f"Failed {clip_id}: {last_err}")


def main():
    force = "--force" in sys.argv
    keys = load_api_keys()
    clients = [genai.Client(api_key=k, http_options=types.HttpOptions(api_version="v1beta")) for k in keys]
    key_last_used = [0.0] * len(keys)
    exhausted: set[int] = set()
    rr_cursor = [0]

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    for clip_id, speaker, delivery, text in TITLE_LINES:
        out_path = CLIPS_DIR / f"{clip_id}.wav"
        if out_path.exists() and not force:
            pcm, rate = read_pcm_wav(out_path)
            print(f"  [CACHED] {clip_id} ({len(pcm) / (rate * 2):.2f}s)", flush=True)
            continue
        synthesize_clip(clients, key_last_used, exhausted, rr_cursor, clip_id, speaker, delivery, text, out_path)

    atlas_pcm = bytearray()
    atlas_rate = 24000
    pad_bytes = b"\x00\x00" * int(atlas_rate * PAD_SECONDS)
    atlas_pcm.extend(pad_bytes)

    manifest = {}
    for clip_id, speaker, _, text in TITLE_LINES:
        pcm, rate = read_pcm_wav(CLIPS_DIR / f"{clip_id}.wav")
        start_sec = len(atlas_pcm) / (atlas_rate * 2)
        atlas_pcm.extend(pcm)
        end_sec = len(atlas_pcm) / (atlas_rate * 2)
        manifest[clip_id] = {
            "speaker": speaker,
            "start": round(start_sec, 3),
            "end": round(end_sec, 3),
            "duration": round(end_sec - start_sec, 3),
            "text": text,
        }
        atlas_pcm.extend(pad_bytes)

    write_pcm_wav(ATLAS_WAV, bytes(atlas_pcm), atlas_rate)
    total_dur = len(atlas_pcm) / (atlas_rate * 2)
    ATLAS_JSON.write_text(json.dumps({"totalDuration": round(total_dur, 3), "clips": manifest}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[DONE] Packed {len(TITLE_LINES)} clips into {ATLAS_WAV} ({total_dur:.2f}s)", flush=True)


if __name__ == "__main__":
    main()
