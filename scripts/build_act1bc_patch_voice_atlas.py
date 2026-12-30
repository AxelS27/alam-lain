"""Desa Jagad Liya (1996) — Generate & Pack ALL 24 Missing/Revised Act 1B Ambient + Act 1C Voice Clips.

Generates into build/audio/act1bc_patch_clips/<clip_id>.wav (cached, resumable),
packs to build/audio/act1bc_patch_voice_atlas.wav (24kHz 16-bit mono, < 12 MB),
and outputs build/audio/act1bc_patch_voice_atlas.json with exact start/end timestamps.

Uses ONLY official feminine prebuilt voices (Aoede, Kore, Leda) for female/girl speakers!
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

import build_act1b_village_voice_atlas as base_tts  # noqa: E402

CLIPS_DIR = ROOT_DIR / "build" / "audio" / "act1bc_patch_clips"
OUT_WAV = ROOT_DIR / "build" / "audio" / "act1bc_patch_voice_atlas.wav"
OUT_JSON = ROOT_DIR / "build" / "audio" / "act1bc_patch_voice_atlas.json"
PAD_SECONDS = 0.60

SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male journalist from the city, natural grounded Indonesian voice, clear diction",
    },
    "KangDarma": {
        "voice": "Rami",
        "persona": "34-year-old Central Javanese village mechanic man, warm approachable steady voice, natural casual Central Javanese Indonesian accent",
    },
    "BuLastri": {
        "voice": "Kore",
        "persona": "32-year-old grieving Central Javanese mother, unmistakably feminine heartfelt tired soft woman voice, natural subtle rural Central Javanese Indonesian accent",
    },
    "BuNarti": {
        "voice": "Aoede",
        "persona": "36-year-old friendly Central Javanese village mother, unmistakably feminine warm neighborly woman voice, natural casual Central Javanese Indonesian accent",
    },
    "BuWati": {
        "voice": "Leda",
        "persona": "42-year-old Central Javanese housewife, unmistakably feminine brisk slightly hurried neighborly woman voice, natural casual Central Javanese Indonesian accent",
    },
    "Siti": {
        "voice": "Leda",
        "persona": "9-year-old shy Indonesian village girl, unmistakably feminine soft sweet youthful childlike voice, calm gentle delivery",
    },
    "Bima": {
        "voice": "Koda",
        "persona": "8-year-old playful Indonesian village boy, slightly higher breathier youthful child voice, curious natural delivery",
    },
    "KangYanto": {
        "voice": "Rami",
        "persona": "36-year-old practical Central Javanese village man, relaxed casual male voice, natural rural Central Javanese Indonesian accent",
    },
    "MbahKarto": {
        "voice": "Bodi",
        "persona": "74-year-old elderly Central Javanese musholla caretaker, gentle frail slightly raspy aged male voice, slow calm pace, rural Javanese accent",
    },
    "PakGito": {
        "voice": "Arlo",
        "persona": "48-year-old Central Javanese rice farmer, steady calm warm slightly tired male voice, natural rural Central Javanese Indonesian accent",
    },
}

# Exact verbatim strings synced 100% with ReplicatedStorage.Shared.DialogueData
PATCH_LINES: list[tuple[str, str, str, str, list[tuple[str, int]]]] = [
    # --- Act 1C (9 clips: 6 earlier + 2 rewritten + 1 new Raka leave B01) ---
    (
        "Lastri_AfterRoom_P", "BuLastri",
        "quiet, tired, grateful grieving mother, soft gentle slow cadence",
        "Makasih banyak ya, Mas Raka... titip dijaga baik-baik. Saya duduk di sini dulu.",
        [("Act1C_BuLastri_AfterRoom", 1)],
    ),
    (
        "KamarLaras_Complete_P", "Raka",
        "quiet thoughtful internal monologue, calm unhurried",
        "Buku gambar, foto, sama sketsa dindingnya sudah kudapat semua. Aku pamit dulu ke Bu Lastri di ruang tamu.",
        [("Act1C_KamarLaras_Complete", 1)],
    ),
    (
        "Raka_LeaveB01_P", "Raka",
        "quiet grounded internal monologue, calm unhurried",
        "Aku balik ke bengkel Mas Darma dulu... sekalian lihat kondisi kendaraanku.",
        [("Act1C_Raka_LeaveB01", 1)],
    ),
    (
        "SQ04_Intro_05_P", "KangDarma",
        "warm, casual, calm, explaining where he left his spare tools",
        "Kunci inggris sama dua sekring keramik cadangan saya ketinggalan di rumah kayu samping bengkel. Orangnya lagi ke ladang.",
        [("Act1C_Darma_SQ04_Intro", 5)],
    ),
    (
        "SQ04_Intro_07_P", "KangDarma",
        "warm, relaxed, practical instruction",
        "Depannya nggak dikunci, paling ditaruh di dalam sana. Kalau sempat, sekalian lepasin palang pintu dapurnya dari dalam ya.",
        [("Act1C_Darma_SQ04_Intro", 7)],
    ),
    (
        "SQ04_During_P", "KangDarma",
        "warm, unhurried, helpful reminder",
        "Rumah kayunya persis di samping bengkel sini, Mas Raka. Cari kunci inggris sama dua sekring cadangan di dalam ya.",
        [("Act1C_Darma_SQ04_During", 1)],
    ),
    (
        "SQ04_BrokenEarly_P", "Raka",
        "quiet practical internal monologue",
        "Kotak sekringnya putus. Nanti kutanya Mas Darma dulu soal kunci inggris dan sekring cadangannya.",
        [("Act1C_SQ04_BrokenEarly", 1)],
    ),
    (
        "SQ04_NeedParts_P", "Raka",
        "quiet matter-of-fact internal monologue",
        "Kotak sekringnya butuh kunci inggris sama dua sekring keramik dulu. Kata Mas Darma ada di rumah kayu samping bengkel.",
        [("Act1C_SQ04_NeedParts", 1)],
    ),
    (
        "SQ04_HoldWrench_P", "Raka",
        "quiet calm practical internal monologue",
        "Harus pakai kunci inggris buat buka baut kotak sekring ini.",
        [("Act1C_SQ04_HoldWrench", 1)],
    ),
    # --- Act 1B Living Village Ambient (15 missing clips) ---
    (
        "Amb_Bima_03_P", "Bima",
        "playful, defensive, cheeky 8-year-old village boy",
        "Nggak apa-apa, Mas, aku kan pakai sandal jepit. Tadi Dimas aja yang curang muter balik!",
        [("Ambient_Anak_Bima", 3)],
    ),
    (
        "Amb_Siti_03_P", "Siti",
        "soft, mildly out-of-breath, shy smiling 9-year-old girl",
        "Capek, Mas... mereka larinya nggak berhenti-berhenti. Nanti paling yang kalah disuruh beli es di warung.",
        [("Ambient_Anak_Siti", 3)],
    ),
    (
        "Amb_Siti_Rep_P", "Siti",
        "gentle, catching breath, shy little girl",
        "Tunggu napas dulu, Mas, abis ini aku ikut ngejar mereka lagi.",
        [("Ambient_Anak_Siti_Repeat", 1)],
    ),
    (
        "Amb_BuNarti_03_P", "BuNarti",
        "warm, friendly, casual afternoon chat",
        "Iya, mumpung hujan reda dan udaranya adem. Saya Narti, Mas. Dari tadi anak-anak nggak berhenti kejar-kejaran di depan pendopo.",
        [("Ambient_BuNarti", 3)],
    ),
    (
        "Amb_BuNarti_Rep_P", "BuNarti",
        "warm, hospitable, smiling neighborly woman",
        "Udah sempat mampir ke warung Bu Sari, Mas? Pisang gorengnya enak kalau masih hangat.",
        [("Ambient_BuNarti_Repeat", 1)],
    ),
    (
        "Amb_BuWati_03_P", "BuWati",
        "polite, slightly hurried friendly housewife",
        "Saya Wati, Mas, rumah di ujung gang utara. Duluan ya.",
        [("Ambient_BuWati", 3)],
    ),
    (
        "Amb_BuWati_Rep_P", "BuWati",
        "polite, brisk, casual passing remark",
        "Duluan ya, Mas, jemuran di belakang belum diangkat semua.",
        [("Ambient_BuWati_Repeat", 1)],
    ),
    (
        "Amb_Yanto_01_P", "KangYanto",
        "casual, polite, mildly curious village man",
        "Eh, sore, Mas. Baru lihat wajahnya di gang ini... main ke tempat saudara?",
        [("Ambient_KangYanto", 1)],
    ),
    (
        "Amb_Yanto_02_P", "Raka",
        "polite, friendly, calm young journalist",
        "Sore, Mas. Bukan, saya Raka, baru mampir kemarin sore. Mas lagi sibuk apa nih?",
        [("Ambient_KangYanto", 2)],
    ),
    (
        "Amb_Yanto_03_P", "KangYanto",
        "relaxed, welcoming, practical village man",
        "Oh, salam kenal, Mas Raka. Saya Yanto, biasa bantu urus saluran air. Ini lagi ngecek selokan habis hujan semalam.",
        [("Ambient_KangYanto", 3)],
    ),
    (
        "Amb_Yanto_04_P", "Raka",
        "casual, observant, polite question",
        "Pantas masih agak menggenang ya. Kalau jalan ke sawah selatan sebelah sana masih bisa dilewati?",
        [("Ambient_KangYanto", 4)],
    ),
    (
        "Amb_Yanto_05_P", "KangYanto",
        "helpful, mildly cautious neighborly tone",
        "Wah, jangan dulu, Mas Raka. Pagarnya masih ditutup, pematangnya licin banget habis hujan. Tunggu agak kering besok aja.",
        [("Ambient_KangYanto", 5)],
    ),
    (
        "Amb_Karto_03_P", "MbahKarto",
        "gentle, serene, slow elderly caretaker voice",
        "Alhamdulillah, Nak. Panggil saja Mbah Karto. Habis hujan begini, halaman musholla jadi sejuk sekali buat duduk-duduk.",
        [("Ambient_MbahKarto", 3)],
    ),
    (
        "Amb_Karto_Rep_P", "MbahKarto",
        "gentle, warm, unhurried elderly voice",
        "Monggo duduk dulu kalau capek jalan, Nak. Anginnya lagi enak sore ini.",
        [("Ambient_MbahKarto_Repeat", 1)],
    ),
    (
        "Amb_Gito_Rep_P", "PakGito",
        "calm, slightly tired friendly farmer voice",
        "Numpang duduk bentar dulu, Mas, lumayan pegal habis dari sawah.",
        [("Ambient_PakGito_Repeat", 1)],
    ),
]


def main():
    base_tts.SPEAKER_PROFILES.update(SPEAKER_PROFILES)
    keys = base_tts.load_api_keys()
    pool = base_tts.KeyPool(keys)
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)

    # Also reuse already-cached old clips if text matches? No — safer to only reuse inside act1bc_patch_clips
    for clip_id, speaker, delivery, text, _ in PATCH_LINES:
        clip_path = CLIPS_DIR / f"{clip_id}.wav"
        if clip_path.exists():
            pcm, rate = base_tts.read_pcm_wav(clip_path)
            if (len(pcm) / 2) / rate > 0.30:
                print(f"CACHED {clip_id}", flush=True)
                continue
        base_tts.synthesize_clip(pool, clip_id, speaker, delivery, text, clip_path)

    atlas_rate = 24000
    pad_bytes = b"\x00\x00" * int(atlas_rate * PAD_SECONDS)
    atlas_pcm = bytearray(pad_bytes)
    cursor_sec = PAD_SECONDS
    manifest_clips: dict[str, dict] = {}
    for clip_id, speaker, _, text, targets in PATCH_LINES:
        pcm, rate = base_tts.read_pcm_wav(CLIPS_DIR / f"{clip_id}.wav")
        trimmed = base_tts.trim_silence(pcm, rate)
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
            "targets": [{"seq": s, "line": i} for s, i in targets],
        }
        atlas_pcm.extend(trimmed)
        atlas_pcm.extend(pad_bytes)
        cursor_sec += dur + PAD_SECONDS

    base_tts.write_pcm_wav(OUT_WAV, bytes(atlas_pcm), atlas_rate)
    out_manifest = {
        "atlasWav": str(OUT_WAV.relative_to(ROOT_DIR)).replace("\\", "/"),
        "sampleRate": atlas_rate,
        "padSeconds": PAD_SECONDS,
        "clipCount": len(manifest_clips),
        "totalDurationSec": round((len(atlas_pcm) / 2) / atlas_rate, 3),
        "sizeBytes": OUT_WAV.stat().st_size,
        "clips": manifest_clips,
    }
    OUT_JSON.write_text(json.dumps(out_manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"PATCH ATLAS BUILT: {OUT_WAV.name} | {len(manifest_clips)} clips | {out_manifest['totalDurationSec']}s | {out_manifest['sizeBytes'] / (1024*1024):.2f} MB", flush=True)


if __name__ == "__main__":
    main()
