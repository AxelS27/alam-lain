#!/usr/bin/env python3
"""Desa Jagad Liya (1996) — Generate & Upload 10 Act 1E End-Flow + Act 2A HT TTS Lines.

Voices (exact canon parity):
  Raka=Elio, KangDarma=Rami.
Uploads directly to Group 927479567 via build_missing_44_tts.upload_wav().
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

import build_act1b_village_voice_atlas as base_tts  # noqa: E402
import build_missing_44_tts as m44  # noqa: E402

CLIPS_DIR = ROOT_DIR / "build" / "audio" / "act1e_end_clips"
OUT_MANIFEST = ROOT_DIR / "build" / "audio" / "act1e_end_tts_manifest.json"

ACT1E_END_ITEMS: list[tuple[str, str, str, str, list[tuple[str, int]], float]] = [
    (
        "A1EE_SD_AllDone",
        "Raka",
        "quiet relieved yet tense internal monologue of a 26-year-old journalist leaving an abandoned school at night, clear youthful male pitch, pronounce 1966 naturally in Indonesian as seribu sembilan ratus enam puluh enam, single clean take",
        "Catatan tahun 1966, kunci gudang hutan, dan kotak pensil Laras sudah ada semua. Sebaiknya aku kembali ke rumah Mas Darma.",
        [("Act1E_SD_AllDone", 1)],
        0.90,
    ),
    (
        "A1EE_Darma_After_01",
        "Raka",
        "serious hushed evening report to an older friend indoors, clear youthful male pitch, pronounce 1966 naturally in Indonesian, single clean take",
        "Mas Darma, saya menemukan catatan guru tahun 1966 di Ruang Guru, dan kunci gudang hutan di Kelas 3.",
        [("Act1E_Darma_AfterSD", 1)],
        0.90,
    ),
    (
        "A1EE_Darma_After_02",
        "Raka",
        "quiet grim lowered voice sharing an unsettling clue indoors, clear youthful male pitch, single clean take",
        "Isinya soal anak hilang, dan malam hari warga mengosongkan rumah menuju hutan.",
        [("Act1E_Darma_AfterSD", 2)],
        0.90,
    ),
    (
        "A1EE_Darma_After_03",
        "KangDarma",
        "quiet shaken realization with gentle restrained tremor, short somber pause after the ellipsis, natural Javanese accent, pronounce 1981 naturally in Indonesian as seribu sembilan ratus delapan puluh satu, single clean take",
        "Sebelum 1981... ternyata sudah pernah terjadi juga. Kunci gudang itu simpan rapat-rapat dulu.",
        [("Act1E_Darma_AfterSD", 3)],
        0.93,
    ),
    (
        "A1EE_Darma_After_04",
        "KangDarma",
        "tired protective hushed voice of a 34-year-old Javanese village mechanic warning a guest not to go out at night, warm yet worried, pronounce 1966 naturally in Indonesian, single clean take",
        "Sudah lewat jam delapan, Mas. Guru tahun 1966 itu juga hilang karena keluar malam-malam. Istirahat dulu sampai besok pagi, siapa tahu longsornya mulai dibersihkan.",
        [("Act1E_Darma_AfterSD", 4)],
        0.93,
    ),
    (
        "A1EE_Darma_After_05",
        "KangDarma",
        "quiet weary caring goodnight heading to his bedroom, natural Javanese accent, single clean take",
        "Saya masuk kamar dulu, jangan nekat keluar rumah ya, Mas.",
        [("Act1E_Darma_AfterSD", 5)],
        0.93,
    ),
    (
        "A1EE_Empty_01",
        "Raka",
        "hushed stunned internal monologue stepping out into an unexpectedly pitch-dark silent village at night, clear youthful male pitch, single clean take",
        "Pukul delapan lewat seperempat... lampu jalan, warung, dan pos ronda padam semua?",
        [("Act1E_EmptyVillage_2015", 1)],
        0.90,
    ),
    (
        "A1EE_Empty_02",
        "Raka",
        "quiet uneasy cautious internal monologue deciding not to wake his host yet, clear youthful male pitch, pronounce HT as Ha-Te, single clean take",
        "Senter ronda Pak Slamet juga tidak ada. Sebaiknya jangan bangunkan Mas Darma dulu... nanti kalau ada apa-apa baru kupanggil lewat HT.",
        [("Act1E_EmptyVillage_2015", 2)],
        0.90,
    ),
    (
        "A2A_Darma_HT_01",
        "KangDarma",
        "calm lowered grounded 34-year-old male voice speaking over a 1996 VHF walkie-talkie at night, steady warm mid-low male pitch, worried yet composed, natural Javanese accent, pronounce 1966 naturally in Indonesian, single clean take",
        "Mas Raka, Mas sudah keluar? Rumah tetangga kosong semua, pintunya nggak dikunci... kayaknya persis seperti catatan tahun 1966 itu.",
        [("Act2_Darma_RadioDesaKosong", 1)],
        0.93,
    ),
    (
        "A2A_Darma_HT_02",
        "KangDarma",
        "calm tense lowered voice over walkie-talkie giving a careful parting warning, natural Javanese accent, single clean take",
        "Hati-hati di jalan, Mas. Cek rumah sekitar dulu, saya coba susul pantau arah hutan.",
        [("Act2_Darma_RadioDesaKosong", 2)],
        0.93,
    ),
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-upload", action="store_true")
    parser.add_argument("--pack-only", action="store_true")
    args = parser.parse_args()

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    if not args.pack_only:
        keys = base_tts.load_api_keys()
        pool = m44.SmartPool(keys)
        print(f"Loaded {len(keys)} keys -> {pool.active_count()} slots. Target={len(ACT1E_END_ITEMS)} lines.", flush=True)
        done, failed = 0, []
        for i, (cid, spk, style, txt, _refs, _vol) in enumerate(ACT1E_END_ITEMS, 1):
            out = CLIPS_DIR / f"{cid}.wav"
            if out.exists() and out.stat().st_size > 2000:
                print(f"  CACHED [{i}/{len(ACT1E_END_ITEMS)}] {cid}", flush=True)
                done += 1
                continue
            print(f"[{i}/{len(ACT1E_END_ITEMS)}] {cid} ({spk}/{m44.SPEAKER_PROFILES[spk]['voice']})...", flush=True)
            try:
                m44.synthesize_one(pool, cid, spk, style, txt, out)
                done += 1
            except Exception as e:
                print(f"  [HALT] {cid}: {e}", flush=True)
                failed.append(cid)
                break
        print(f"\nACT1E_END SYNTH SUMMARY: {done}/{len(ACT1E_END_ITEMS)} ok, failed={failed}", flush=True)

    if args.no_upload:
        return

    packed = m44.pack_atlas("act1e_end_voice_atlas", ACT1E_END_ITEMS, CLIPS_DIR)
    manifest_atlases: list[dict[str, Any]] = []
    for p_idx, (wp, jp) in enumerate(packed, 1):
        md = json.loads(jp.read_text(encoding="utf-8"))
        dname = "DJL1996_Act1EEnd_VoiceAtlas" if len(packed) == 1 else f"DJL1996_Act1EEnd_VoiceAtlas_P{p_idx}"
        info = m44.upload_wav(wp, dname, f"Desa Jagad Liya (1996) Act 1E End + Act 2A HT ({md['clipCount']} clips)")
        manifest_atlases.append({
            "wavName": wp.name,
            "jsonPath": str(jp.relative_to(ROOT_DIR)).replace("\\", "/"),
            "clipCount": md["clipCount"],
            "totalDurationSec": md["totalDurationSec"],
            "assetId": info["assetId"],
            "displayName": dname,
            "moderationState": info.get("moderationState"),
        })

    line_map: dict[str, Any] = {}
    for a in manifest_atlases:
        aid = f"rbxassetid://{a['assetId']}"
        data = json.loads((ROOT_DIR / a["jsonPath"]).read_text(encoding="utf-8"))
        for cid, ci in data["clips"].items():
            for sq, li in ci["refs"]:
                line_map[f"{sq}:{li}"] = {
                    "seq": sq,
                    "idx": li,
                    "clipId": cid,
                    "speaker": ci["speaker"],
                    "soundId": aid,
                    "soundStart": ci["start"],
                    "soundEnd": ci["end"],
                    "soundVolume": ci["volume"],
                    "text": ci["text"],
                }

    OUT_MANIFEST.write_text(json.dumps({
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "atlases": manifest_atlases,
        "totalMappedLines": len(line_map),
        "lines": line_map,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nDONE: {len(manifest_atlases)} atlas(es), {len(line_map)} lines mapped -> {OUT_MANIFEST.name}", flush=True)


if __name__ == "__main__":
    main()
