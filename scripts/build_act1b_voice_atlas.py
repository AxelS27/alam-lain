"""Desa Jagad Liya (1996) — Generate & Pack ALL 45 Unique Act 1B TTS Lines into 1 Audio Atlas WAV.

Uses Gemini 3.8 Flash TTS (gemini-3.8-flash-tts) with round-robin rotation across
all GEMINI_API_KEY* entries in .env (respecting per-key Free-Tier 3 RPM limit).

Output:
  build/audio/act1b_clips/<clip_id>.wav  (cached individual clips)
  build/audio/act1b_voice_atlas.wav      (single Roblox-ready 24kHz 16-bit mono WAV)
  build/audio/act1b_voice_atlas.json     (exact start/end/duration timestamps per clip)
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
CLIPS_DIR = ROOT_DIR / "build" / "audio" / "act1b_clips"
ATLAS_WAV = ROOT_DIR / "build" / "audio" / "act1b_voice_atlas.wav"
ATLAS_JSON = ROOT_DIR / "build" / "audio" / "act1b_voice_atlas.json"

MODEL_ID = "gemini-3.8-flash-tts"
PAD_SECONDS = 1.00
PER_KEY_COOLDOWN_SEC = 21.5

# Canonical speaker voice profiles (matching Prolog & Act 1A)
SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male journalist from the city, natural grounded Indonesian voice, clear diction",
    },
    "KangDarma": {
        "voice": "Rami",
        "persona": "34-year-old Central Javanese village motorcycle mechanic, warm approachable grounded male voice, natural casual Central Javanese Indonesian accent",
    },
    "PakKarno": {
        "voice": "Daro",
        "persona": "46-year-old friendly Central Javanese village man, relaxed warm slightly weathered male voice, casual rural Javanese accent",
    },
    "PakGito": {
        "voice": "Bodi",
        "persona": "50-year-old Central Javanese rural rice farmer, grounded slightly weathered warm male voice, calm rural Central Javanese Indonesian accent",
    },
    "MbokTini": {
        "voice": "Fola",
        "persona": "48-year-old Central Javanese village housewife, warm neighborly mature female voice, natural rural Central Javanese Indonesian accent",
    },
    "MasBagus": {
        "voice": "Arlo",
        "persona": "32-year-old Indonesian timber truck driver from the sub-district town, steady blunt practical male voice, casual Indonesian accent",
    },
}

# Exact 45 unique Act 1B clips synced verbatim with ReplicatedStorage.Shared.DialogueData
# Format: (clip_id, speaker, delivery_style, text)
ACT1B_LINES: list[tuple[str, str, str, str]] = [
    # --- Escort B18 -> B17 ---
    (
        "Escort_Wait_01",
        "KangDarma",
        "warm, friendly, calling over a guest walking behind him",
        "Sini, Mas... jangan ketinggalan. Bengkelnya nggak jauh di depan.",
    ),
    (
        "Walk1_01",
        "KangDarma",
        "warm, casual, walking outdoors after rain, helpful caution",
        "Pelan-pelan keluarnya, Mas, halaman depan masih becek habis hujan.",
    ),
    (
        "Walk1_02",
        "Raka",
        "polite, relaxed, friendly casual introduction",
        "Siap, Mas Darma. Panggil Raka aja.",
    ),
    (
        "Walk2_01",
        "Raka",
        "curious, casual walking conversation, asking plainly",
        "Selain terowongan barat, memang nggak ada jalan lain keluar?",
    ),
    (
        "Walk2_02",
        "KangDarma",
        "matter-of-fact, slightly serious, grounded explanation",
        "Nggak ada, Mas Raka. Timur sungai deras, utara hutan rapat.",
    ),

    # --- NPC_KangDarma / NPC_KangDarma_Car (B17 Workshop Handoff) ---
    (
        "B17_01",
        "KangDarma",
        "warm, helpful mechanic pointing at the parked vehicle",
        "Tuh, Mas Raka, aman di depan bengkel. Businya udah saya lepas tadi pagi biar kering, tinggal karburatornya belum kebongkar.",
    ),
    (
        "B17_02",
        "KangDarma",
        "practical, relaxed, slightly apologetic about the dim workshop",
        "Besok pagi baru sempat saya beresin tuntas. Sekring lampu bengkel juga lagi putus, jadi sore ini dalemnya agak remang.",
    ),
    (
        "B17_03",
        "Raka",
        "polite, appreciative, reassured",
        "Nggak masalah, Mas Darma. Saya udah kebantu banget kendaraan saya diamanin ke sini.",
    ),
    (
        "B17_03_Car",
        "Raka",
        "polite, appreciative, reassured",
        "Nggak masalah, Mas Darma. Saya udah kebantu banget kendaraan kami diamanin ke sini.",
    ),
    (
        "B17_04",
        "KangDarma",
        "warm, practical, handing over a flashlight and walkie-talkie",
        "Nah, sesuai janji tadi... bawa senter sama HT cadangan saya dulu. Puter aja ke saluran tiga.",
    ),
    (
        "B17_05",
        "KangDarma",
        "steady, grounded, slightly serious explaining local valley communication",
        "Di lembah sini belum ada telepon, Mas. Paling cuma pakai HT buat kabar-kabaran, kalau ada apa-apa panggil saya di saluran tiga.",
    ),
    (
        "B17_06",
        "Raka",
        "grateful at first, then cautiously inquisitive, lowered voice",
        "Makasih banyak, Mas. Tadi di rumah Mas sempet wanti-wanti jangan sebut soal anaknya Bu Lastri keras-keras... memangnya kenapa?",
    ),
    (
        "B17_07",
        "KangDarma",
        "brief tense pause, quiet guarded voice, mildly worried",
        "...Di kampung sini, urusan orang hilang selalu ditutup rapat, Mas. Nggak ada yang mau bahas.",
    ),
    (
        "B17_08",
        "KangDarma",
        "serious, cautious warning, hushed practical tone",
        "Kalau nanti Mas ketemu Pak Lurah atau warga lain, jangan langsung kelihatan kayak lagi ngorek berita.",
    ),
    (
        "B17_09",
        "Raka",
        "understanding, calm, practical journalist tone",
        "Paham, Mas. Kebetulan kamera film saya masih aman di tas. Sebelum ke rumah Bu Lastri, saya keliling ambil beberapa foto desa dulu aja.",
    ),
    (
        "B17_10",
        "Raka",
        "steady, matter-of-fact, planning his cover story",
        "Longsoran terowongan, gerbang depan, sama suasana sore di tengah kampung... biar kelihatan kayak liputan desa biasa.",
    ),
    (
        "B17_11",
        "KangDarma",
        "warm, approving, gentle sympathetic caution about Bu Lastri",
        "Nah, itu lebih aman, Mas Raka. Habis foto-foto, rumah Bu Lastri ada di ujung selatan sana. Pelan-pelan aja ngobrolnya, beliau masih syok banget.",
    ),

    # --- Darma Re-Talks ---
    (
        "Darma_DuringDOC01",
        "KangDarma",
        "warm, helpful, casually giving directions",
        "Mumpung cahayanya masih terang, Mas Raka. Terowongan sama gerbang di arah barat, kalau warga biasanya kumpul di dekat warung Bu Sari.",
    ),
    (
        "Darma_AfterDOC01",
        "KangDarma",
        "slightly serious, helpful nudge toward south end before dusk",
        "Fotonya udah cukup, Mas? Langsung aja ke rumah Bu Lastri di ujung selatan sebelum matahari turun.",
    ),

    # --- DOC-01 Photo Thoughts ---
    (
        "Photo_Longsor",
        "Raka",
        "quiet, focused internal thought after taking a photo",
        "Masuk. Tebing terowongan barat benar-benar ketutup total, nggak mungkin keluar lewat sini sebelum dibersihkan.",
    ),
    (
        "Photo_Gerbang",
        "Raka",
        "quiet, observant, slightly uneasy internal monologue",
        "Gerbang Desa Jagad Liya... kalau dilihat sore begini, tenang sekali. Beda jauh sama peringatan orang-orang di jalan tadi.",
    ),
    (
        "Photo_PusatDesa",
        "Raka",
        "puzzled, quietly unsettled internal thought",
        "Warganya kelihatan santai ngobrol sore begini, padahal baru saja ada anak kampung yang hilang... aneh juga.",
    ),
    (
        "DOC01_Complete",
        "Raka",
        "calm, resolved internal thought, ready for the next step",
        "Foto pembukanya udah cukup. Sekarang waktunya saya mampir ke rumah Bu Lastri di ujung selatan.",
    ),

    # --- Pak Karno (Reunion at B04) ---
    (
        "Karno_01",
        "PakKarno",
        "warm, pleasantly surprised recognizing a familiar face",
        "Lho... sebentar, Mas yang kemarin sore ketemu di warung Mbah Ningsih bukan?",
    ),
    (
        "Karno_02",
        "Raka",
        "pleasantly surprised, warm polite greeting",
        "Eh, Pak Karno! Iya, Pak. Bapak ternyata di dalam desa juga?",
    ),
    (
        "Karno_03",
        "PakKarno",
        "mildly wry, tired, casual rural storytelling",
        "Saya duluan lewat terowongan kemarin sebelum hujan tambah gede, Mas. Eh malah ikut ketahan longsor di sini.",
    ),
    (
        "Karno_04",
        "PakKarno",
        "relieved at first, then lowered serious cautionary tone",
        "Syukurlah Mas sampai juga. Cuma ingat omongan saya kemarin ya, kalau udah sore begini jangan mendekat ke arah beringin utara.",
    ),
    (
        "Karno_Repeat",
        "PakKarno",
        "warm, relaxed, inviting for afternoon coffee",
        "Ngopi dulu aja di warung Bu Sari sini, Mas, mumpung belum gelap. Nanti habis maghrib jalanan langsung sepi.",
    ),

    # --- Pak Gito (Ambient Farmer) ---
    (
        "Gito_01",
        "PakGito",
        "tired but polite, casual late-afternoon greeting from a stranger",
        "Sore, Mas... baru kelihatan di kampung sini. Lagi mampir tempat saudara?",
    ),
    (
        "Gito_02",
        "Raka",
        "polite, friendly, casual introduction",
        "Sore, Pak. Saya Raka, baru mampir dari kota. Bapak habis dari sawah?",
    ),
    (
        "Gito_03",
        "PakGito",
        "warm, proud, grounded farmer tone",
        "Iya, saya Gito, baru balik dari petak selatan. Syukur tahun ini padinya penuh lagi, padahal desa sebelah kena wereng.",
    ),
    (
        "Gito_04",
        "PakGito",
        "serious, earnest caution, steady rural tone",
        "Cuma kalau nanti dengar kentongan sore dari pos ronda, jangan masih jalan-jalan dekat pematang ya, Mas. Orang sini wajib pulang sebelum gelap.",
    ),
    (
        "Gito_Repeat",
        "PakGito",
        "tired, polite parting remark",
        "Saya mau langsung pulang beres-beres dulu, Mas. Jangan kemalaman di luar ya.",
    ),

    # --- Mbok Tini (Ambient Shopper) ---
    (
        "Tini_01",
        "MbokTini",
        "warm, neighborly greeting after rain clears",
        "Mari, Mas... mumpung hujannya udah reda. Baru datang dari luar ya?",
    ),
    (
        "Tini_02",
        "Raka",
        "polite, relaxed, friendly introduction",
        "Iya, Bu, saya Raka. Lagi jalan-jalan lihat suasana desa aja mumpung masih sore.",
    ),
    (
        "Tini_03",
        "MbokTini",
        "neutral, practical, mildly hurried village housewife",
        "Saya Mbok Tini dari RT sebelah, Mas. Ini lagi buru-buru belanja dulu sebelum warung tutup sama pintu rumah dikunci semua.",
    ),
    (
        "Tini_04",
        "MbokTini",
        "hushed, worried, sympathetic tone glancing cautiously",
        "Suasana kampung lagi kurang enak beberapa hari ini... kasihan Bu Lastri di ujung selatan, sampai sekarang belum tenang.",
    ),
    (
        "Tini_Repeat",
        "MbokTini",
        "warm, slightly hurried polite excuse",
        "Permisi ya, Mas, saya buru-buru mau masak dulu sebelum pintu rumah dikunci semua.",
    ),

    # --- Mas Bagus (Ambient Timber Driver) ---
    (
        "Bagus_01",
        "MasBagus",
        "polite, observant, speaking cautiously to an unfamiliar face",
        "Permisi, Mas... orang baru di sini ya? Saya jarang lihat muka Mas.",
    ),
    (
        "Bagus_02",
        "Raka",
        "polite, casual, friendly introduction",
        "Iya, Mas, saya Raka, baru masuk kemarin sore. Mas sendiri warga sini?",
    ),
    (
        "Bagus_03",
        "MasBagus",
        "tired, blunt, mildly annoyed outsider driver explaining his situation",
        "Bukan, saya Bagus, sopir narik kayu dari kecamatan. Harusnya pagi tadi udah balik keluar, eh terowongan barat malah ketutup longsor.",
    ),
    (
        "Bagus_04",
        "Raka",
        "commiserating, mildly wry casual agreement",
        "Sama dong, Mas... kendaraan saya juga nggak bisa keluar lewat sana.",
    ),
    (
        "Bagus_05",
        "MasBagus",
        "lowered, suspicious, uneasy tone sharing a strange observation",
        "Makin sore makin nggak enak rasa kampung ini, Mas. Tadi saya sempat nanya soal bangunan SD yang dipaku papan itu, eh warga langsung buang muka.",
    ),
    (
        "Bagus_Repeat",
        "MasBagus",
        "tired, slightly grumpy, eager to leave",
        "Semoga besok pagi longsorannya beneran dibersihin dah, Mas. Saya nggak betah nginep lama-lama di sini.",
    ),

    # --- North Border Warning ---
    (
        "North_Warn",
        "Raka",
        "quiet, cautious internal thought turning back from the north banyan",
        "Pohon beringin besar di utara itu... Mas Darma sama Mbah Ningsih udah wanti-wanti jangan lewat batas sana. Mending balik ke arah desa dulu.",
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
    print(f"OK [{speaker:10s}/{voice_name}] {clip_id:22s} ({dur:.2f}s)", flush=True)


def main():
    force = "--force" in sys.argv[1:]
    keys = load_api_keys()
    print(f"Loaded {len(keys)} Gemini API key(s). Total Act 1B unique clips: {len(ACT1B_LINES)}", flush=True)
    pool = KeyPool(keys)

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    for clip_id, speaker, delivery, text in ACT1B_LINES:
        clip_path = CLIPS_DIR / f"{clip_id}.wav"
        if clip_path.exists() and not force:
            pcm, rate = read_pcm_wav(clip_path)
            if (len(pcm) / 2) / rate > 0.35:
                print(f"CACHED {clip_id}", flush=True)
                continue
        synthesize_clip(pool, clip_id, speaker, delivery, text, clip_path)

    atlas_pcm = bytearray()
    atlas_rate = 24000
    pad_bytes = b"\x00\x00" * int(atlas_rate * PAD_SECONDS)
    atlas_pcm.extend(pad_bytes)

    manifest_clips: dict[str, dict] = {}
    cursor_sec = PAD_SECONDS

    for clip_id, speaker, _, text in ACT1B_LINES:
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
