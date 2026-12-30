"""Desa Jagad Liya (1996) — Generate & Pack 6 Patch Voice Clips (Kunci Inggris + No-Spoiler SQ-04 + HoldWrench).

Reuses KeyPool & SPEAKER_PROFILES from build_act1b_village_voice_atlas / build_act1c_voice_atlas.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

import build_act1b_village_voice_atlas as base_tts  # noqa: E402

CLIPS_DIR = ROOT_DIR / "build" / "audio" / "act1c_patch_clips"
OUT_WAV = ROOT_DIR / "build" / "audio" / "act1c_patch_voice_atlas.wav"
OUT_JSON = ROOT_DIR / "build" / "audio" / "act1c_patch_voice_atlas.json"
PAD_SECONDS = 0.65

SPEAKER_PROFILES = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male journalist from the city, natural grounded Indonesian voice, clear diction",
    },
    "KangDarma": {
        "voice": "Rami",
        "persona": "34-year-old Central Javanese village mechanic man, warm approachable steady voice, natural casual Central Javanese Indonesian accent",
    },
}

PATCH_LINES: list[tuple[str, str, str, str, list[tuple[str, int]]]] = [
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
        "Aku pegang kunci inggrisnya dulu buat buka baut kotak sekring.",
        [("Act1C_SQ04_HoldWrench", 1)],
    ),
]


def main():
    base_tts.SPEAKER_PROFILES.update(SPEAKER_PROFILES)
    keys = base_tts.load_api_keys()
    pool = base_tts.KeyPool(keys)
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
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
