"""Desa Jagad Liya (1996) — Generate & Pack ALL 26 Act 1A Intro Cutscene & Bedroom Inspect TTS Lines into 1 Audio Atlas WAV.

Uses Gemini 3.8 Flash TTS (gemini-3.8-flash-tts) with round-robin rotation across
all GEMINI_API_KEY* entries in .env (respecting per-key rate limits).

Covers:
  - Act1_WakeUp_Monologue (3 lines — Raka)
  - Bedroom Clue Inspects (5 lines — Raka: TehMinyak, JamDinding, JendelaKamar, FotoRatna, DoorLocked)
  - Act1_KangDarma_Intro (9 lines — KangDarma & Raka)
  - 5 Aerial Drone Montage Narrations (5 lines — KangDarma)
  - Act1_KangDarma_AfterDrone (4 lines — KangDarma & Raka)

Output:
  build/audio/act1_intro_clips/<clip_id>.wav
  build/audio/act1_intro_voice_atlas.wav
  build/audio/act1_intro_voice_atlas.json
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
CLIPS_DIR = ROOT_DIR / "build" / "audio" / "act1_intro_clips"
ATLAS_WAV = ROOT_DIR / "build" / "audio" / "act1_intro_voice_atlas.wav"
ATLAS_JSON = ROOT_DIR / "build" / "audio" / "act1_intro_voice_atlas.json"

MODEL_ID = "gemini-3.8-flash-tts"
PAD_SECONDS = 1.00
PER_KEY_COOLDOWN_SEC = 21.5

SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male journalist from the city, natural grounded Indonesian voice, clear diction",
    },
    "KangDarma": {
        "voice": "Rami",
        "persona": "34-year-old Central Javanese village motorcycle mechanic, warm approachable grounded male voice, natural casual Central Javanese Indonesian accent",
    },
}

# Exact 26 Act 1A lines synced verbatim with ReplicatedStorage.Shared.DialogueData & Act1IntroController
ACT1_LINES: list[tuple[str, str, str, str]] = [
    # --- Act1_WakeUp_Monologue (3 lines) ---
    (
        "A1_Wake_01",
        "Raka",
        "groggy, just waking up with a heavy headache, soft raspy disoriented internal monologue",
        "Ugh... kepalaku berat banget... Aku... di mana ini?",
    ),
    (
        "A1_Wake_02",
        "Raka",
        "groggy, quiet tired internal monologue, soft natural grounded voice just waking up, gently puzzled and slightly uneasy",
        "Bukannya tadi aku masih di dalem terowongan ya? Kayak ada sesuatu yang ngejar di belakang...",
    ),
    (
        "A1_Wake_03",
        "Raka",
        "quiet, observant, steadying himself to look around an unfamiliar room",
        "Bentar... rasanya asing sekali. Coba aku lihat sekeliling dulu.",
    ),

    # --- Bedroom Inspect Thoughts (5 lines) ---
    (
        "A1_Insp_Teh",
        "Raka",
        "quietly surprised, relieved, soft observant internal thought",
        "Ada segelas teh masih hangat sama botol minyak kayu putih... berarti ada yang bawa dan merawatku ke sini.",
    ),
    (
        "A1_Insp_Jam",
        "Raka",
        "puzzled, quietly shocked realizing he lost nearly a whole day, thoughtful pace",
        "Jam setengah empat sore...? Tunggu, kemarin waktu masuk terowongan sudah hampir maghrib. Berarti aku nggak sadar dari kemarin sore sampai sore ini...",
    ),
    (
        "A1_Insp_Jendela",
        "Raka",
        "quiet, curious, looking outside through a sunlit window after rain",
        "Di luar udah terang, tanahnya basah bekas hujan... aku udah keluar dari terowongan. Tapi ini rumah siapa?",
    ),
    (
        "A1_Insp_Foto",
        "Raka",
        "soft, intrigued, slightly uneasy examining an old yellowed 1980s photograph",
        "Foto lama yang sudah menguning... kelihatannya potret tahun delapan puluhan. Di pojoknya cuma ada inisial 'R.'",
    ),
    (
        "A1_DoorLocked",
        "Raka",
        "mildly tense, muted internal thought after trying a stuck bedroom door",
        "Pintunya nggak bisa dibuka... coba aku periksa dulu sekeliling kamar ini.",
    ),

    # --- Act1_KangDarma_Intro (9 lines) ---
    (
        "A1_Darma_01",
        "KangDarma",
        "warm, gently surprised, friendly rural Javanese greeting at a bedroom doorway",
        "Eh... udah bangun toh, Mas?",
    ),
    (
        "A1_Darma_02",
        "KangDarma",
        "caring, calm, reassuring, speaking to someone recovering from a fever",
        "Pelan-pelan aja, jangan buru-buru gerak dulu. Dari semalam sampai siang tadi badan Mas panas dingin banget.",
    ),
    (
        "A1_Raka_03",
        "Raka",
        "polite, slightly dizzy and confused, asking cautiously",
        "Maaf, Mas... saya di mana ini? Bukannya terakhir saya masih di dalem terowongan ya?",
    ),
    (
        "A1_Darma_04",
        "KangDarma",
        "warm, friendly, reassuring, introducing himself casually",
        "Tenang dulu, Mas. Kenalkan, saya Darma, tukang bengkel deket gerbang sana.",
    ),
    (
        "A1_Darma_05",
        "KangDarma",
        "matter-of-fact, helpful, calm storytelling pace",
        "Kemarin menjelang maghrib saya nemuin Mas pingsan di mulut keluar goa, jadi langsung saya bawa ke sini. Sekarang sudah besok sorenya, hampir seharian penuh Mas nggak sadar.",
    ),
    (
        "A1_Raka_06",
        "Raka",
        "startled, anxious, urgently asking about his vehicle and recalling the shadow in the tunnel",
        "Seharian penuh...? Tunggu, Mas, kendaraan saya gimana?! Terus di dalem terowongan kemarin lampunya mati semua, kayak ada sosok di belakang...",
    ),
    (
        "A1_Darma_07",
        "KangDarma",
        "brief thoughtful pause, calm measured tone, subtly brushing off the supernatural mention",
        "...Terowongan buatan tujuh delapan itu emang pengap, Mas. Kalau kabut udah turun, orang baru sering linglung sendiri.",
    ),
    (
        "A1_Darma_08",
        "KangDarma",
        "reassuring, practical mechanic tone, explaining the spark plug and landslide clearly",
        "Kendaraan Mas aman, udah saya dorong ke bengkel depan. Cuma semalam kehujanan berat jadi businya kemasukan air, ditambah tebing terowongan longsor ketutup total.",
    ),
    (
        "A1_Darma_09",
        "KangDarma",
        "warm, steady, inviting him to listen briefly before stepping outside",
        "Yaudah, nggak usah dipikirin berat dulu. Biar saya ceritain sekilas tentang Desa Jagad Liya ini sebelum kita keluar ke bengkel.",
    ),

    # --- 5 Aerial Drone Montage Narrations (5 lines — KangDarma) ---
    (
        "A1_Drone_01",
        "KangDarma",
        "calm cinematic voiceover narration, steady unhurried pace, describing a secluded valley village",
        "Desa Jagad Liya ini tersembunyi di dasar lembah. Satu-satunya jalan keluar masuk cuma lewat terowongan barat yang semalam tertutup longsor.",
    ),
    (
        "A1_Drone_02",
        "KangDarma",
        "warm grounded cinematic narration describing familiar village landmarks in the afternoon",
        "Di tengah desa ada warung Bu Sari, pos ronda Pak Slamet, pendopo, sampai Balai Desa Pak Lurah Suroto. Kalau sore desa masih ramai dan tenang.",
    ),
    (
        "A1_Drone_03",
        "KangDarma",
        "steady narration starting warm about the rice fields, then shifting slightly serious on the chained bridge",
        "Di selatan terhampar sawah yang nggak pernah gagal panen. Tapi di sisi timur, jembatan beton menuju seberang sungai selalu dirantai menjelang malam.",
    ),
    (
        "A1_Drone_04",
        "KangDarma",
        "lowered, serious, earnest hushed warning with quiet dread, unhurried cinematic weight",
        "Satu pesan saya, Mas... jangan melewati Beringin Utara atau keluyuran lewat jam enam sore. Kalau dengar ada yang memanggil dari kabut, jangan menoleh.",
    ),
    (
        "A1_Drone_05",
        "KangDarma",
        "returning to a calm reassuring friendly tone, wrapping up the overview",
        "Sementara Mas tenangin pikiran dulu selagi terang. Abis ini kita keluar cek kendaraan Mas di bengkel depan.",
    ),

    # --- Act1_KangDarma_AfterDrone (4 lines) ---
    (
        "A1_After_01",
        "KangDarma",
        "relaxed, grounded, slightly wistful conversational tone",
        "Nah, kurang lebih begitu keadaan desa kami, Mas. Tenang kalau sore begini...",
    ),
    (
        "A1_After_02",
        "Raka",
        "sincere, grateful, then earnest and focused as a journalist explaining his purpose",
        "Makasih banyak udah nolongin saya, Mas Darma. Saya mau cek kendaraan saya dulu, sekaligus sebenarnya saya wartawan dari kota yang mau cari tahu soal kabar anak kecil yang hilang di desa ini.",
    ),
    (
        "A1_After_03",
        "KangDarma",
        "suddenly tense, hushed urgent warning, glancing around cautiously before shushing him",
        "...Anak kecil yang hilang? Maksud Mas, anaknya Bu Lastri? Ssst, jangan disebut keras-keras di luar nanti, Mas.",
    ),
    (
        "A1_After_04",
        "KangDarma",
        "composed, helpful, lowered practical tone inviting Raka to follow him outside",
        "Ayo keluar ikut saya ke bengkel depan sekarang, biar Mas lihat sendiri kendaraannya. Sekalian saya pinjemin senter sama HT sebelum Mas ketemu Bu Lastri.",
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
    print(f"Loaded {len(keys)} Gemini API key(s). Synthesizing {len(ACT1_LINES)} Act 1A Intro TTS clips...", flush=True)
    clients = [genai.Client(api_key=k, http_options=types.HttpOptions(api_version="v1beta")) for k in keys]
    key_last_used = [0.0] * len(keys)
    exhausted: set[int] = set()
    rr_cursor = [0]

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    for clip_id, speaker, delivery, text in ACT1_LINES:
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

    manifest: dict[str, dict[str, float | str]] = {}
    for clip_id, speaker, _, text in ACT1_LINES:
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
    ATLAS_JSON.write_text(
        json.dumps({"totalDuration": round(total_dur, 3), "clips": manifest}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"\n[DONE] Packed {len(ACT1_LINES)} clips into {ATLAS_WAV} ({total_dur:.2f}s) -> {ATLAS_JSON}", flush=True)


if __name__ == "__main__":
    main()
