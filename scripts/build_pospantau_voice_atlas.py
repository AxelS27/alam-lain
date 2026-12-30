"""Desa Jagad Liya (1996) — Generate & Pack ALL 18 Pos Pantau & Penjaga Pos TTS Lines into 1 Audio Atlas WAV.

Uses Gemini 3.8 Flash TTS (gemini-3.8-flash-tts) with round-robin rotation across
all GEMINI_API_KEY* entries in .env.

Output:
  build/audio/pospantau_clips/<clip_id>.wav  (cached individual clips)
  build/audio/pospantau_voice_atlas.wav      (single Roblox-ready 24kHz 16-bit mono WAV)
  build/audio/pospantau_voice_atlas.json     (exact start/end/duration timestamps per clip)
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
CLIPS_DIR = ROOT_DIR / "build" / "audio" / "pospantau_clips"
ATLAS_WAV = ROOT_DIR / "build" / "audio" / "pospantau_voice_atlas.wav"
ATLAS_JSON = ROOT_DIR / "build" / "audio" / "pospantau_voice_atlas.json"

MODEL_ID = "gemini-3.8-flash-tts"
PAD_SECONDS = 1.00
PER_KEY_COOLDOWN_SEC = 21.5

SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male journalist, natural grounded Indonesian voice, clear diction",
    },
    "PakWarsito": {
        "voice": "Arlo",
        "persona": "45-year-old Central Javanese rural forest watch-post guard, earthy warm slightly gruff honest male voice, natural Central Javanese accent",
    },
}

# Exact 18 Pos Pantau lines (4 cutscene + 1 Gubuk note + 11 shared dialogue + 1 Motor + 1 Car)
POSPANTAU_LINES: list[tuple[str, str, str, str]] = [
    # --- Cutscene Raka Whispers & Scream (4 lines, tempo-matched to cutscene slots) ---
    (
        "Pos_Raka_Cut1",
        "Raka",
        "tense hushed whisper, brisk natural tempo, uneasy listening to footsteps in the dark",
        "Eh... kayak ada yang mendekat...",
    ),
    (
        "Pos_Raka_Cut2",
        "Raka",
        "quick hushed startled whisper, brief and tense, spotting a faint shadow in the bushes",
        "Eh... apaan itu?",
    ),
    (
        "Pos_Raka_Cut3",
        "Raka",
        "quick confused nervous whisper in sudden pitch darkness when the bulb dies",
        "Lah, kok lampunya mati...?",
    ),
    (
        "Pos_Raka_Cut4",
        "Raka",
        "terrified panicked stuttered scream with a long drawn-out high-intensity yell on the last word, dramatic horror jumpscare shriek, hold out the final syllable longer",
        "Se-se-setaaannnnnnn!!",
    ),
    # --- Gubuk Note Thought (1 line) ---
    (
        "Pos_GubukNote_01",
        "Raka",
        "quiet thoughtful muttering, natural conversational pace",
        "Catatan dari Penjaga Pos Warsito... kunci gubuk ditaruh di Pos Pantau ujung barat. Aku cek ke sana dulu.",
    ),
    # --- Post-Jumpscare Dialogue: Pak Warsito & Raka (11 shared + 1 Motor + 1 Car) ---
    (
        "Warsito_01",
        "PakWarsito",
        "startled fast lively reaction, half-exasperated half-relieved, brisk natural rural Javanese tempo",
        "Walah, ngawur kamu, Mas! Saya ini orang, bukan setan! Saya malah ikut kaget, saya kira babi hutan atau maling...",
    ),
    (
        "Warsito_02",
        "PakWarsito",
        "slightly breathless, tired casual explanation, natural conversational pace",
        "Tadi saya cuma turun ke semak sebentar buat buang air kecil, balik-balik kok sudah ada orang di atas pos.",
    ),
    (
        "Warsito_03",
        "PakWarsito",
        "mildly annoyed, gesturing up at the old porch bulb, natural pace",
        "Mana lampu pos ini memang suka mati-nyala sendiri lagi... kabelnya sudah tua, memang sudah waktunya diganti.",
    ),
    (
        "Warsito_04_Motor",
        "Raka",
        "apologetic, catching his breath, slightly hurried natural pace",
        "Maaf, Pak... beneran saya kira kenapa-kenapa, pas lampunya mati langsung petir kenceng. Saya Raka, motor saya mogok kehabisan bensin di depan warung Mbah Ningsih.",
    ),
    (
        "Warsito_04_Car",
        "Raka",
        "apologetic, catching his breath, slightly hurried natural pace",
        "Maaf, Pak... beneran kami kira kenapa-kenapa, pas lampunya mati langsung petir kenceng. Saya Raka, mobil kami mogok kehabisan bensin di depan warung Mbah Ningsih.",
    ),
    (
        "Warsito_05",
        "Raka",
        "polite, explaining clearly, natural pace",
        "Kata Pak Karno ada bensin cadangan di gubuk jalan, dan di pintunya ada catatan kalau kuncinya di pos ini.",
    ),
    (
        "Warsito_06",
        "PakWarsito",
        "warm, welcoming, relaxed smile, introducing himself",
        "Oh, disuruh Mbah Ningsih sama Karno? Saya Warsito, penjaga pos jalur hutan sini. Pakai saja kuncinya, Mas.",
    ),
    (
        "Warsito_07",
        "PakWarsito",
        "helpful, practical, curious at the end",
        "Di dalam gubuk masih ada satu jerigen penuh buat cadangan genset. Ngomong-ngomong, gerimis begini Mas mau ke mana?",
    ),
    (
        "Warsito_08",
        "Raka",
        "earnest, composed, focused journalist tone",
        "Saya mau ke Desa Jagad Liya, Pak. Saya wartawan, mau cari tahu soal kabar anak kecil yang hilang di sana.",
    ),
    (
        "Warsito_09",
        "PakWarsito",
        "suddenly serious, lowered cautious voice, warning",
        "...Desa Jagad Liya? Kalau begitu Mas harus ekstra hati-hati. Suasana jalur sana aneh sejak tiga hari terakhir.",
    ),
    (
        "Warsito_10",
        "PakWarsito",
        "worried, recounting eerie recent events, steady serious pace",
        "Dua hari lalu ada warga dari sana lewat buru-buru pakai mobil, disapa nggak mau berhenti. Lampu terowongan barat juga sering padam sendiri.",
    ),
    (
        "Warsito_11",
        "PakWarsito",
        "uneasy, hushed eerie tone, slightly chilled",
        "Teman-teman jaga pos yang lain sampai nggak ada yang berani ambil shift malam lewat maghrib. Semalam... dari mulut terowongan terdengar kayak suara gamelan pelan.",
    ),
    (
        "Warsito_12",
        "PakWarsito",
        "firm, earnest final warning",
        "Ambil saja bensinnya di gubuk, Mas. Cuma pesan saya... kalau nanti sudah masuk terowongan, jangan sekali-kali berhenti di tengah.",
    ),
    (
        "Warsito_13",
        "Raka",
        "quiet solemn internal thought, uneasy realization",
        "Mbah Ningsih, Pak Karno, sekarang Pak Warsito... semuanya memperingatkan hal yang sama tentang Desa Jagad Liya.",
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
                print(f"  [OK] {clip_id} ({speaker}/{profile['voice']}, key#{k_idx+1}): {dur:.2f}s", flush=True)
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
                    print(f"  [429] {clip_id} key#{k_idx+1} -> cooling down & rotating...", flush=True)
                    time.sleep(6.0)
            else:
                print(f"  [ERR] {clip_id} key#{k_idx+1} attempt {attempt}: {e}", flush=True)
                time.sleep(3.0)

    raise RuntimeError(f"Failed to synthesize {clip_id}: {last_err}")


def main():
    force = "--force" in sys.argv
    keys = load_api_keys()
    print(f"Loaded {len(keys)} Gemini API key(s). Synthesizing {len(POSPANTAU_LINES)} Pos Pantau TTS clips...", flush=True)
    clients = [genai.Client(api_key=k, http_options=types.HttpOptions(api_version="v1beta")) for k in keys]
    key_last_used = [0.0] * len(keys)
    exhausted: set[int] = set()
    rr_cursor = [0]

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    for clip_id, speaker, delivery, text in POSPANTAU_LINES:
        out_path = CLIPS_DIR / f"{clip_id}.wav"
        if out_path.exists() and not force:
            pcm, rate = read_pcm_wav(out_path)
            print(f"  [CACHED] {clip_id} ({len(pcm) / (rate * 2):.2f}s)", flush=True)
            continue
        synthesize_clip(clients, key_last_used, exhausted, rr_cursor, clip_id, speaker, delivery, text, out_path)

    # Pack into single WAV atlas with 1.0s silence padding
    atlas_pcm = bytearray()
    atlas_rate = 24000
    pad_bytes = b"\x00\x00" * int(atlas_rate * PAD_SECONDS)
    atlas_pcm.extend(pad_bytes)

    manifest: dict[str, dict[str, float | str]] = {}
    for clip_id, speaker, _, text in POSPANTAU_LINES:
        pcm, rate = read_pcm_wav(CLIPS_DIR / f"{clip_id}.wav")
        assert rate == atlas_rate, f"Rate mismatch on {clip_id}: {rate} != {atlas_rate}"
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
    print(f"\n[DONE] Packed {len(POSPANTAU_LINES)} clips into {ATLAS_WAV} ({total_dur:.2f}s) -> {ATLAS_JSON}", flush=True)


if __name__ == "__main__":
    main()
