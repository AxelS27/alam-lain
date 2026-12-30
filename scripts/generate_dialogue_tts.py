"""Desa Jagad Liya (1996) — Batch NPC Dialogue Voice Generator (Gemini 3.8 Flash TTS).

Reads GEMINI_API_KEY from environment or project .env, generates 1996
Indonesian/Javanese dialogue WAV files into build/audio/dialogue/ with full
per-character vocal persona + per-line SpeechMetadata(style=...) emotion cues,
and skips any line whose WAV already exists (pass --force to regenerate).

Usage:
  python scripts/generate_dialogue_tts.py                        # generate all NPCs
  python scripts/generate_dialogue_tts.py NPC_MbahNingsih        # generate one sequence
  python scripts/generate_dialogue_tts.py --force NPC_MbahNingsih # regenerate even if cached
"""

import mimetypes
import os
import struct
import sys
import time
from pathlib import Path
from google import genai
from google.genai import types

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT_DIR / "build" / "audio" / "dialogue"
MODEL_ID = "gemini-3.8-flash-tts"

# Base prebuilt voice + vocal persona (age, texture, accent) per character
SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male journalist from the city, clear natural voice",
    },
    "MbahNingsih": {
        "voice": "Fola",
        "persona": "72-year-old elderly Central Javanese grandmother, frail slightly raspy aged woman voice, slow pace, Javanese accent",
    },
    "KangDarma": {
        "voice": "Rami",
        "persona": "34-year-old Javanese village mechanic man, warm approachable voice, casual Central Javanese accent",
    },
    "BuLastri": {
        "voice": "Kore",
        "persona": "32-year-old Javanese village mother, unmistakably feminine heartfelt female voice, subtle rural Javanese accent",
    },
    "BuSari": {
        "voice": "Aoede",
        "persona": "45-year-old Javanese village warung owner woman, unmistakably feminine mature motherly voice, warm Central Javanese accent",
    },
    "PakLurah": {
        "voice": "Arlo",
        "persona": "52-year-old Javanese village headman, deep authoritative composed male voice, formal Central Javanese accent",
    },
    "MbahWiro": {
        "voice": "Bodi",
        "persona": "78-year-old elderly Javanese village elder man, very deep raspy gravelly aged voice, slow solemn pace, strong Javanese accent",
    },
    "PenjagaRonda": {
        "voice": "Daro",
        "persona": "40-year-old Javanese village night watchman, firm alert slightly gruff male voice, rural Central Javanese accent",
    },
    "Bima": {
        "voice": "Koda",
        "persona": "8-year-old young Indonesian boy, small youthful child voice, innocent and fragile",
    },
    "Ratna": {
        "voice": "Fola",
        "persona": "9-year-old young Indonesian girl, soft fragile child voice, ghostly whispery delivery",
    },
}

# Synced with ReplicatedStorage.Shared.DialogueData (NPC_* sequences)
# Format: (speaker, line_delivery_style, dialogue_text)
DIALOGUES: dict[str, list[tuple[str, str, str]]] = {
    "NPC_MbahNingsih": [
        ("MbahNingsih", "warm, welcoming, mildly worried", "Hujan begini kok nekat lewat jalan hutan, Nak? Masuk dulu, kopi masih hangat."),
        ("Raka", "polite, slightly tired, grateful", "Makasih, Mbah. Motor saya mendadak mogok di depan. Desa Jagad Liya masih jauh?"),
        ("MbahNingsih", "hushed, fearful, serious warning, lowered voice", "Kalau sudah lewat terowongan barat dan malam turun... jangan sekali-kali ke arah beringin utara."),
        ("MbahNingsih", "tense, urgent whisper, anxious", "Kalau warga mendadak hilang dari jalanan, kunci pintu dan tunggu pagi."),
    ],
    "NPC_KangDarma": [
        ("KangDarma", "friendly, warm, reassuring", "Untung masih nyampe sini, Mas. Taruh aja motornya di halaman bengkel biar nggak kehujanan."),
        ("KangDarma", "helpful, practical, steady", "Nih bawa senter sama HT saya—pakai saluran tiga. Di lembah sini sinyal radio suka putus-putus."),
        ("Raka", "polite, curious, earnest", "Makasih banyak, Kang. Saya Raka, wartawan dari kota. Saya mau tanya soal anak yang hilang..."),
        ("KangDarma", "lowered voice, cautious, worried, serious", "Jangan ngomong keras-keras di jalan, Mas. Temui Bu Lastri dulu di rumahnya, dia paling butuh bantuan."),
    ],
    "NPC_BuLastri": [
        ("BuLastri", "desperate, pleading, anxious, voice slightly trembling", "Mas ini wartawan yang datang dari kota? Tolong... tolong cariin anak saya, Bima..."),
        ("BuLastri", "emotional, fearful, distressed, urgent", "Orang-orang balai desa bilang Bima hanyut di bendungan. Tapi dia takut air, Mas... nggak mungkin dia ke sungai sendirian!"),
        ("Raka", "calm, empathetic, reassuring, firm", "Saya janji bakal cari tahu kebenarannya, Bu. Terakhir Bima sering main ke mana?"),
        ("BuLastri", "sad, hushed, uneasy, haunted", "Di kamarnya ada buku gambarnya. Akhir-akhir ini dia sering gambar bayangan di balik kabut utara..."),
    ],
    "NPC_BuSari": [
        ("BuSari", "cheerful, warm, hospitable", "Monggo mampir, Mas. Mau kopi tubruk apa gorengan hangat? Hujannya baru aja reda."),
        ("Raka", "casual, polite, inquisitive", "Kopi aja, Bu. Sekalian mau tanya... warga di sini memang selalu masuk rumah sebelum maghrib ya?"),
        ("BuSari", "hushed, cautious, secret warning, uneasy", "Sst... udah aturan adat dari dulu, Mas. Jangan banyak nanya soal urusan utara kalau masih mau selamat di desa ini."),
    ],
    "NPC_PakLurah": [
        ("PakLurah", "composed, formal, subtly guarded", "Jadi sampeyan wartawan yang baru masuk lewat terowongan barat? Namaku Suroto, Lurah di sini."),
        ("PakLurah", "serious, firm, stern, subtly dismissive", "Desa ini lagi berduka, Mas. Soal anak Bu Lastri sudah ditangani warga—nggak perlu ditulis besar-besaran di koran."),
        ("PakLurah", "measured, authoritative warning, cold", "Jembatan timur sedang dikunci. Sebaiknya sebelum malam, sampeyan tinggal di dalam rumah saja."),
    ],
    "NPC_MbahWiro": [
        ("MbahWiro", "cryptic, slow, calm, knowing", "Matamu terlalu tajam memandang kabut, anak muda... tapi tanah ini punya aturan sendiri."),
        ("MbahWiro", "solemn, grave, storytelling, heavy tone", "Sawah di lembah ini subur bukan karena air hujan semata. Setiap rong windu—lima belas tahun—ada batas yang harus dijaga."),
        ("MbahWiro", "eerie, hushed, ominous warning", "Kalau sudah mendengar gamelan dari balik beringin tanpa ada yang menabuh... jangan pernah coba melangkah lebih jauh."),
    ],
    "NPC_PenjagaRonda": [
        ("PenjagaRonda", "alert, direct, brisk", "Eh, pendatang ya? Saya Slamet, jaga ronda malam ini. Sebentar lagi jam enam sore, warga sudah harus masuk rumah."),
        ("PenjagaRonda", "stern, serious warning, tense", "Jangan keluyuran ke utara atau ke arah jembatan beton. Kalau dengar suara manggil-manggil dari kabut, jangan ditoleh!"),
    ],
    "NPC_Bima": [
        ("Bima", "shivering, scared, timid, soft pleading", "...Om? Om kenal sama Ibu? Di sini dingin banget... Bima nggak bisa lihat jalan pulang."),
        ("Raka", "urgent, warm, relieved, protective", "Bima! Ini Om Raka, Ibu nyuruh Om jemput kamu. Pegang tangan Om, kita pulang sekarang!"),
        ("Bima", "fearful, hesitant, quiet, trembling", "Tapi kata orang-orang bertopi hitam tadi... kalau Bima pulang, sawahnya nanti kering semua..."),
    ],
    "NPC_Ratna": [
        ("Ratna", "eerie, melancholic, very soft distant whisper", "...Mas Darma masih nunggu di bengkel..."),
        ("Ratna", "soft, pleading, hushed ghostly guide", "Lewat gang belakang pendopo, Kak... di sana nggak ada yang jaga. Tolong bawa Bima pulang."),
    ],
}


def load_api_key() -> str:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return key
    env_file = ROOT_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("GEMINI_API_KEY="):
                val = line.split("=", 1)[1].strip().strip('"').strip("'")
                if val:
                    return val
    raise RuntimeError("GEMINI_API_KEY belum diisi! Masukkan API key kamu ke d:\\Coding\\testing-gemini\\.env")


def parse_audio_mime_type(mime_type: str) -> dict[str, int]:
    bits_per_sample = 16
    rate = 24000
    for param in mime_type.split(";"):
        param = param.strip()
        if param.lower().startswith("rate="):
            try:
                rate = int(param.split("=", 1)[1])
            except (ValueError, IndexError):
                pass
        elif param.startswith("audio/L"):
            try:
                bits_per_sample = int(param.split("L", 1)[1])
            except (ValueError, IndexError):
                pass
    return {"bits_per_sample": bits_per_sample, "rate": rate}


def convert_to_wav(audio_data: bytes, mime_type: str) -> bytes:
    params = parse_audio_mime_type(mime_type)
    bits_per_sample = params["bits_per_sample"]
    sample_rate = params["rate"]
    num_channels = 1
    data_size = len(audio_data)
    bytes_per_sample = bits_per_sample // 8
    block_align = num_channels * bytes_per_sample
    byte_rate = sample_rate * block_align
    chunk_size = 36 + data_size
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF", chunk_size, b"WAVE", b"fmt ", 16, 1,
        num_channels, sample_rate, byte_rate, block_align, bits_per_sample,
        b"data", data_size,
    )
    return header + audio_data


def synthesize_line(client: genai.Client, speaker: str, delivery: str, text: str, out_path: Path):
    profile = SPEAKER_PROFILES.get(speaker, {"voice": "Elio", "persona": "natural Indonesian voice"})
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
                prebuilt_voice_config=types.PrebuiltVoiceConfig(
                    voice_name=voice_name
                )
            ),
        ),
    )

    audio_data = bytearray()
    mime_type = "audio/L16;rate=24000"
    for chunk in client.models.generate_content_stream(
        model=MODEL_ID,
        contents=contents,
        config=config,
    ):
        if not chunk.parts:
            continue
        p0 = chunk.parts[0]
        if p0.inline_data and p0.inline_data.data:
            audio_data.extend(p0.inline_data.data)
            if p0.inline_data.mime_type:
                mime_type = p0.inline_data.mime_type

    if not audio_data:
        raise RuntimeError(f"Empty audio response for {out_path.name}")

    ext = mimetypes.guess_extension(mime_type)
    buf = bytes(audio_data)
    if ext is None or ext == ".wav":
        buf = convert_to_wav(buf, mime_type)
        final_path = out_path.with_suffix(".wav")
    else:
        final_path = out_path.with_suffix(ext)

    final_path.parent.mkdir(parents=True, exist_ok=True)
    final_path.write_bytes(buf)
    print(f"OK [{voice_name} | {delivery}] -> {final_path.relative_to(ROOT_DIR)} ({len(buf):,} bytes)")


def main():
    args = sys.argv[1:]
    force = False
    if "--force" in args:
        force = True
        args = [a for a in args if a != "--force"]

    api_key = load_api_key()
    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(api_version="v1beta"),
    )

    targets = args if args else list(DIALOGUES.keys())
    for seq_id in targets:
        lines = DIALOGUES.get(seq_id)
        if not lines:
            print(f"SKIP unknown sequence: {seq_id}")
            continue
        for idx, (speaker, delivery, text) in enumerate(lines, start=1):
            out_base = OUT_DIR / seq_id / f"line_{idx:02d}_{speaker}.wav"
            if out_base.exists() and not force:
                print(f"CACHED -> {out_base.relative_to(ROOT_DIR)}")
                continue
            synthesize_line(client, speaker, delivery, text, out_base)
            time.sleep(2.5)  # Free-Tier rate-limit safe spacing


if __name__ == "__main__":
    main()
