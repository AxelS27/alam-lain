"""Desa Jagad Liya (1996) — Generate & Pack 10 Natural Raka World-Border TTS Lines into 1 Audio Atlas WAV.

Explicitly requested by the user ("generate text notifnya yg natural aja ya dan sekalian ttsnya").
Uses Gemini 3.8 Flash TTS (gemini-3.8-flash-tts) with Raka's canonical voice (Elio)
and round-robin key rotation across all GEMINI_API_KEY* entries in .env.

Output:
  build/audio/barrier_clips/<clip_id>.wav
  build/audio/world_barrier_voice_atlas.wav
  build/audio/world_barrier_voice_atlas.json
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
CLIPS_DIR = ROOT_DIR / "build" / "audio" / "barrier_clips"
ATLAS_WAV = ROOT_DIR / "build" / "audio" / "world_barrier_voice_atlas.wav"
ATLAS_JSON = ROOT_DIR / "build" / "audio" / "world_barrier_voice_atlas.json"

MODEL_ID = "gemini-3.8-flash-tts"
VOICE_NAME = "Elio"
BASE_PERSONA = "26-year-old Indonesian male journalist from the city, natural grounded Indonesian voice, clear diction"
PAD_SECONDS = 0.85
PER_KEY_COOLDOWN_SEC = 21.5

BARRIER_LINES: list[tuple[str, str, str, str]] = [
    (
        "BR_Forest_01",
        "forest",
        "calm, slightly uneasy quiet muttering to himself while looking into dark dense woods",
        "Hutannya makin gelap sama rapat... mending balik ke jalan aja.",
    ),
    (
        "BR_Forest_02",
        "forest",
        "soft sigh, grounded cautious realization stepping back from thick forest",
        "Nggak kelihatan ujungnya di dalam sana... jangan jauh-jauh dari jalan.",
    ),
    (
        "BR_Marsh_01",
        "marsh",
        "quiet observant muttering, slightly cautious looking at muddy overgrown rice edge",
        "Tanahnya makin lembek sama rimbun... udah nggak ada jalan ke selatan.",
    ),
    (
        "BR_Marsh_02",
        "marsh",
        "mild resigned sigh, practical quiet muttering stepping back from tall reeds",
        "Semaknya terlalu tinggi di sini... mending puter balik ke arah sawah.",
    ),
    (
        "BR_Village_01",
        "village",
        "calm grounded caution, quiet muttering looking back toward village",
        "Udah kejauhan dari desa ini... bahaya kalau sampai nyasar di hutan.",
    ),
    (
        "BR_Village_02",
        "village",
        "unhurried quiet caution, muttering softly to himself in the dusk",
        "Makin gelap aja kalau terus masuk... balik ke arah desa dulu.",
    ),
    (
        "BR_Pedut_01",
        "pedut",
        "quietly puzzled, mildly unsettled hushed voice inside thick eerie mist",
        "Lho... kabutnya pekat banget. Kok jalannya malah kerasa muter balik ke desa?",
    ),
    (
        "BR_Pedut_02",
        "pedut",
        "hushed, slightly eerie disbelief muttering in cold dense fog",
        "Nggak kelihatan apa-apa di depan... kayaknya percuma maksa tembus kabut ini.",
    ),
    (
        "BR_River_01",
        "river",
        "brief cold shiver, stepping back cautiously from icy rushing river water",
        "Brr... airnya sedingin es, arusnya juga kenceng banget. Nggak mungkin nyeberang.",
    ),
    (
        "BR_River_02",
        "river",
        "cautious grounded muttering looking at a fast dark river current",
        "Arusnya terlalu deras di sini... harus cari jembatan lain buat nyebrang.",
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


def trim_silence(pcm: bytes, rate: int, threshold: int = 180, keep_sec: float = 0.06) -> bytes:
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
    delivery: str,
    text: str,
    out_path: Path,
):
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
    n_keys = len(clients)

    for attempt in range(1, 16):
        if len(exhausted) >= n_keys:
            raise RuntimeError(f"All {n_keys} Gemini API keys exhausted on {clip_id}: {last_err}")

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
            for chunk in clients[k_idx].models.generate_content_stream(
                model=MODEL_ID,
                contents=contents,
                config=config,
            ):
                if chunk.parts is None:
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
                print(f"  [OK] {clip_id} (Raka/{VOICE_NAME}, key#{k_idx+1}): {dur:.2f}s", flush=True)
                return
            last_err = RuntimeError("Empty audio response")
        except Exception as e:
            last_err = e
            msg = str(e)
            if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
                if "PerDay" in msg or "daily" in msg.lower():
                    exhausted.add(k_idx)
                    print(f"  [KEY#{k_idx+1} DAILY LIMIT] marking exhausted", flush=True)
                else:
                    print(f"  [429] {clip_id} key#{k_idx+1} -> rotating...", flush=True)
                    time.sleep(4.0)
            else:
                print(f"  [ERR] {clip_id} key#{k_idx+1} attempt {attempt}: {e}", flush=True)
                time.sleep(2.5)

    raise RuntimeError(f"Failed to synthesize {clip_id}: {last_err}")


def main():
    force = "--force" in sys.argv
    keys = load_api_keys()
    print(f"Loaded {len(keys)} Gemini API key(s). Synthesizing {len(BARRIER_LINES)} Raka border TTS clips...", flush=True)
    clients = [genai.Client(api_key=k, http_options=types.HttpOptions(api_version="v1beta")) for k in keys]
    key_last_used = [0.0] * len(keys)
    exhausted: set[int] = set()
    rr_cursor = [0]

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    for clip_id, _, delivery, text in BARRIER_LINES:
        out_path = CLIPS_DIR / f"{clip_id}.wav"
        if out_path.exists() and not force:
            pcm, rate = read_pcm_wav(out_path)
            print(f"  [CACHED] {clip_id} ({len(pcm) / (rate * 2):.2f}s)", flush=True)
            continue
        synthesize_clip(clients, key_last_used, exhausted, rr_cursor, clip_id, delivery, text, out_path)

    atlas_pcm = bytearray()
    atlas_rate = 24000
    pad_bytes = b"\x00\x00" * int(atlas_rate * PAD_SECONDS)
    atlas_pcm.extend(pad_bytes)

    manifest: dict[str, dict[str, float | str]] = {}
    for clip_id, kind, _, text in BARRIER_LINES:
        pcm, rate = read_pcm_wav(CLIPS_DIR / f"{clip_id}.wav")
        assert rate == atlas_rate, f"Rate mismatch on {clip_id}: {rate} != {atlas_rate}"
        start_sec = len(atlas_pcm) / (atlas_rate * 2)
        atlas_pcm.extend(pcm)
        end_sec = len(atlas_pcm) / (atlas_rate * 2)
        manifest[clip_id] = {
            "kind": kind,
            "start": round(start_sec, 3),
            "end": round(end_sec, 3),
            "duration": round(end_sec - start_sec, 3),
            "text": text,
        }
        atlas_pcm.extend(pad_bytes)

    write_pcm_wav(ATLAS_WAV, bytes(atlas_pcm), atlas_rate)
    total_dur = len(atlas_pcm) / (atlas_rate * 2)
    ATLAS_JSON.write_text(
        json.dumps({"totalDuration": round(total_dur, 3), "clips": manifest}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"\n[DONE] Packed {len(BARRIER_LINES)} clips into {ATLAS_WAV} ({total_dur:.2f}s) -> {ATLAS_JSON}", flush=True)


if __name__ == "__main__":
    main()
