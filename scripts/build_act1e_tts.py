#!/usr/bin/env python3
"""Desa Jagad Liya (1996) — Generate & Upload ALL 38 Act 1E Live TTS Lines.

Reuses SmartPool / synthesize_one / pack_atlas / upload_wav from build_missing_44_tts.py.
Exact voice canon parity:
  Raka=Elio, KangDarma=Rami, PenjagaRonda=Daro (Pak Slamet).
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

CLIPS_DIR = ROOT_DIR / "build" / "audio" / "act1e_clips"
OUT_MANIFEST = ROOT_DIR / "build" / "audio" / "act1e_tts_manifest.json"

# Ensure PenjagaRonda (Pak Slamet) matches Act 1D Daro voice canon!
if "PenjagaRonda" not in m44.SPEAKER_PROFILES:
    m44.SPEAKER_PROFILES["PenjagaRonda"] = {
        "voice": "Daro",
        "persona": "46-year-old watchful Central Javanese village night-patrol guard (ronda), steady grounded slightly firm male voice, polite Central Javanese Indonesian accent",
    }

# Exact 1:1 with live Studio ReplicatedStorage.Shared.DialogueData (26 sequences / 38 lines)
ACT1E_ITEMS: list[tuple[str, str, str, str, list[tuple[str, int]], float]] = [
    ("A1E_B16_ClimbIn", "Raka", "hushed tense internal monologue climbing through a wooden window at dusk, clear youthful male pitch, single clean take", "Engsel jendelanya agak longgar. Untung tidak ada yang mengunci dari dalam.", [("Act1E_B16_ClimbWindowIn", 1)], 0.90),
    ("A1E_B16_Exited", "Raka", "quiet focused internal monologue after slipping out of the archive room, clear youthful male pitch, single clean take", "Sebaiknya kutemui Mas Darma di bengkel. Dia perlu tahu soal berkas tahun delapan puluh satu itu.", [("Act1E_B16_Exited", 1)], 0.90),
    ("A1E_B16_FrontLocked", "Raka", "quiet observant internal monologue testing a locked wooden door at dusk, clear youthful male pitch, single clean take", "Pintunya terkunci rapat dari luar. Pak Lurah sudah pulang.", [("Act1E_B16_FrontLocked", 1)], 0.90),
    ("A1E_B16_LeaveReady", "Raka", "hushed alert internal monologue preparing to slip back out the window, clear youthful male pitch, single clean take", "Foto dan kuncinya sudah lengkap. Keluar lewat jendela tadi sebelum senter ronda balik lagi.", [("Act1E_B16_LeaveArsipReady", 1)], 0.90),

    ("A1E_Darma_01", "Raka", "polite hushed evening apology approaching the workshop mechanic, clear youthful male pitch, single clean take", "Mas Darma, maaf mengganggu malam-malam. Saya habis melihat arsip balai desa.", [("Act1E_Darma_Consult", 1)], 0.90),
    ("A1E_Darma_02", "Raka", "serious lowered voice reporting a damp-stained 1981 missing child report, clear youthful male pitch, single clean take", "Ada berita acara anak hilang bulan Oktober delapan puluh satu. Namanya rusak kena noda, cuma tersisa huruf R.", [("Act1E_Darma_Consult", 2)], 0.90),
    ("A1E_Darma_03", "KangDarma", "startled hushed guarded warning checking outside the workshop, natural Javanese accent, single clean take", "Jangan bicara itu di luar, Mas. Dari mana Mas bisa masuk ke ruang arsip?", [("Act1E_Darma_Consult", 3)], 0.93),
    ("A1E_Darma_04", "Raka", "calm honest lowered voice explaining what he saw inside, clear youthful male pitch, single clean take", "Dari jendela samping. Di sana juga tersimpan kunci meja guru SD, tapi pintu depan sekolahnya dipaku papan.", [("Act1E_Darma_Consult", 4)], 0.90),
    ("A1E_Darma_05", "KangDarma", "quiet shaken realization with slight restrained tremor, slow pause after the ellipsis, natural Javanese accent, single clean take", "Tujuh belas Oktober delapan puluh satu... ternyata arsipnya belum dibuang.", [("Act1E_Darma_Consult", 5)], 0.93),
    ("A1E_Darma_06", "KangDarma", "low thoughtful hesitant tone weighing whether to help, natural Javanese accent, single clean take", "Kalau barang sekolah Laras masih ada di loker, atau ada catatan lama di meja guru itu, mungkin bisa membantu.", [("Act1E_Darma_Consult", 6)], 0.93),
    ("A1E_Darma_07", "KangDarma", "grounded practical lowered voice recalling past repair work, natural Javanese accent, single clean take", "Dulu saya pernah diminta membetulkan kipas dan kisi ventilasi di belakang gedung SD. Bautnya cuma pakai obeng biasa.", [("Act1E_Darma_Consult", 7)], 0.93),
    ("A1E_Darma_08", "KangDarma", "quiet earnest handing over a tool with a careful warning, natural Javanese accent, single clean take", "Ini obeng saya. Masuk dari belakang gedung SD, di balik jalur warung Bu Sari. Hati-hati dengan senter Pak Slamet.", [("Act1E_Darma_Consult", 8)], 0.93),
    ("A1E_Darma_Rep", "KangDarma", "brief quiet cautious reminder at the workshop, natural Javanese accent, single clean take", "Obengnya sudah Mas bawa. Cek ventilasi di dinding belakang gedung SD, dan jangan lama-lama di dalam.", [("Act1E_Darma_Consult_Repeat", 1)], 0.93),

    ("A1E_Lockdown_01", "Raka", "quiet uneasy internal monologue noticing the village street emptied at dusk, clear youthful male pitch, single clean take", "Warga sudah masuk rumah semua. Pintu depan balai desa juga sudah dikunci.", [("Act1E_DuskLockdown", 1)], 0.90),
    ("A1E_Lockdown_02", "Raka", "hushed alert internal monologue spotting the patrol flashlight and ajar side window, clear youthful male pitch, single clean take", "Ada senter ronda lewat di halaman depan. Jendela samping ruang arsip tadi agak terbuka.", [("Act1E_DuskLockdown", 2)], 0.90),

    ("A1E_Note06_01", "Raka", "hushed shocked internal monologue reading a damp-stained 1981 archive folder, clear youthful male pitch, single clean take", "Tujuh belas Oktober delapan puluh satu... namanya ternoda, cuma terbaca huruf depannya, R.", [("Act1E_Inspect_Note06", 1)], 0.90),
    ("A1E_Note06_02", "Raka", "quiet grim internal monologue reading a suppressed official letter, clear youthful male pitch, single clean take", "Ada surat camat juga di baliknya. Kasus itu ditutup karena panen sawah desa ini.", [("Act1E_Inspect_Note06", 2)], 0.90),
    ("A1E_Photo_Arsip", "Raka", "hushed careful internal monologue after snapping a quiet photo, clear youthful male pitch, single clean take", "Berkas aslinya kubiarkan di meja supaya tidak ketahuan. Fotonya sudah cukup jelas.", [("Act1E_Photo_DOC03_Arsip", 1)], 0.90),
    ("A1E_Photo_Kas", "Raka", "quiet suspicious internal monologue reading a village cash ledger, clear youthful male pitch, single clean take", "Daftar belanja kemenyan, kain mori, dan minyak tanah ini pakai kas desa semua.", [("Act1E_Photo_DOC03_Kas", 1)], 0.90),
    ("A1E_Key_Lurah", "Raka", "hushed intrigued internal monologue discovering a tagged back-door key, clear youthful male pitch, single clean take", "Kunci pintu belakang rumah Pak Lurah. Disimpan di loker arsip ternyata.", [("Act1E_Pickup_KunciBelakangLurah", 1)], 0.90),
    ("A1E_Key_Guru", "Raka", "hushed observant internal monologue pocketing a labeled desk key, clear youthful male pitch, single clean take", "Labelnya kunci meja guru SD. Kusimpan dulu, siapa tahu nanti berguna.", [("Act1E_Pickup_KunciMejaGuru", 1)], 0.90),

    ("A1E_SD_Boarded", "Raka", "quiet observant internal monologue looking at nailed planks over a door, clear youthful male pitch, single clean take", "Pintunya dipaku rapat dari luar. Harus cari jalan masuk lewat belakang gedung.", [("Act1E_SD_BoardedDoor", 1)], 0.90),
    ("A1E_SD_Climax_01", "Raka", "startled breathless tense internal monologue as classroom doors slam shut, clear youthful male pitch, single clean take", "Suara apa itu?! Pintu kelas membanting sendiri...", [("Act1E_SD_ClimaxTrap", 1)], 0.90),
    ("A1E_SD_Climax_02", "Raka", "urgent hushed fearful internal monologue realizing the vent is blocked, clear youthful male pitch, single clean take", "Lubang ventilasinya tertutup lemari yang roboh. Cepat paksa buka grendel pintu keluar!", [("Act1E_SD_ClimaxTrap", 2)], 0.90),
    ("A1E_SD_DeskNeedKey", "Raka", "quiet practical internal monologue checking a locked desk drawer, clear youthful male pitch, single clean take", "Lacinya terkunci. Aku perlu memegang Kunci Meja Guru di tangan.", [("Act1E_SD_DeskNeedKey", 1)], 0.90),
    ("A1E_SD_DoorEarly", "Raka", "quiet cautious internal monologue inspecting a rusted inside slide bolt, clear youthful male pitch, single clean take", "Grendel besinya berkarat macet dari dalam. Coba periksa ruangan di sini dulu.", [("Act1E_SD_DoorJammedEarly", 1)], 0.90),
    ("A1E_SD_DoorOpen", "Raka", "relieved breathless hushed internal monologue forcing open the rusted bolt, clear youthful male pitch, single clean take", "Akhirnya terbuka... cepat keluar dari sini.", [("Act1E_SD_DoorOpened", 1)], 0.90),
    ("A1E_SD_FlashRev", "Raka", "shaken hushed whisper after a camera flash reveals a silhouette in the hall, clear youthful male pitch, single clean take", "Barusan... siapa yang berdiri di ujung lorong itu?", [("Act1E_SD_FlashReveal", 1)], 0.90),
    ("A1E_SD_Fuse_01", "Raka", "quiet startled internal monologue as hallway lights die one by one, clear youthful male pitch, single clean take", "Loh, baru menyala sebentar sudah mati lagi dari ujung sana...", [("Act1E_SD_FuseRestored", 1)], 0.90),
    ("A1E_SD_Fuse_02", "Raka", "hushed unsettled internal monologue hearing chalk scratch in the dark hall, clear youthful male pitch, single clean take", "Tadi seperti ada bunyi kapur menggores papan tulis di lorong kelas.", [("Act1E_SD_FuseRestored", 2)], 0.90),
    ("A1E_SD_Note05", "Raka", "quiet chilling realization reading a 1966 teacher's diary, clear youthful male pitch, single clean take", "Catatan guru tahun enam puluh enam. Warga tidak mencari anaknya... mereka sedang menutup gerbang.", [("Act1E_SD_InspectNote05", 1)], 0.90),
    ("A1E_SD_Pencil", "Raka", "quiet somber internal monologue picking up Laras's pencil case, clear youthful male pitch, single clean take", "Kotak pensil dengan nama Laras. Sebaiknya kusimpan bersama buku gambarnya.", [("Act1E_SD_PickupKotakPensil", 1)], 0.90),
    ("A1E_SD_VentBlkIn", "Raka", "quiet tense internal monologue seeing a toppled bookshelf blocking the vent, clear youthful male pitch, single clean take", "Tertutup rapat oleh lemari buku yang roboh. Satu-satunya jalan lewat grendel pintu kelas sebelah.", [("Act1E_SD_VentBlocked", 1)], 0.90),
    ("A1E_SD_VentBlkOut", "Raka", "quiet observant internal monologue peering at the blocked rear vent, clear youthful male pitch, single clean take", "Kisi ventilasinya tertutup sesuatu dari dalam.", [("Act1E_SD_VentBlockedOutside", 1)], 0.90),
    ("A1E_SD_VentNeedSD", "Raka", "quiet practical internal monologue inspecting bolted vent louvers, clear youthful male pitch, single clean take", "Kisi ventilasinya dibaut kuat. Aku harus memegang obeng di tangan untuk membukanya.", [("Act1E_SD_VentNeedScrewdriver", 1)], 0.90),
    ("A1E_SD_VentOpen", "Raka", "hushed careful internal monologue after unscrewing the rear vent cover, clear youthful male pitch, single clean take", "Sudah longgar semua. Pelan-pelan saja supaya tidak terdengar ke depan.", [("Act1E_SD_VentOpened", 1)], 0.90),

    ("A1E_Slamet_01", "PenjagaRonda", "calm firm surprised night-patrol guard recognizing Raka beside the town hall, polite Javanese accent, single clean take", "Mas Raka? Balai desa sudah tutup sejak maghrib.", [("Act1E_Slamet_CatchB16", 1)], 0.93),
    ("A1E_Slamet_02", "PenjagaRonda", "polite firm authoritative escort back toward the patrol post, polite Javanese accent, single clean take", "Tolong jangan mendekat ke sisi samping. Mari saya antar kembali ke depan pos.", [("Act1E_Slamet_CatchB16", 2)], 0.93),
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
        print(f"Loaded {len(keys)} keys -> {pool.active_count()} slots. Target={len(ACT1E_ITEMS)} Act 1E lines.", flush=True)
        done, failed = 0, []
        for i, (cid, spk, style, txt, _refs, _vol) in enumerate(ACT1E_ITEMS, 1):
            out = CLIPS_DIR / f"{cid}.wav"
            if out.exists() and out.stat().st_size > 2000:
                print(f"  CACHED [{i}/{len(ACT1E_ITEMS)}] {cid}", flush=True)
                done += 1
                continue
            print(f"[{i}/{len(ACT1E_ITEMS)}] {cid} ({spk}/{m44.SPEAKER_PROFILES[spk]['voice']})...", flush=True)
            try:
                m44.synthesize_one(pool, cid, spk, style, txt, out)
                done += 1
            except Exception as e:
                print(f"  [HALT] {cid}: {e}", flush=True)
                failed.append(cid)
                break
        print(f"\nACT1E SYNTH SUMMARY: {done}/{len(ACT1E_ITEMS)} cached/ok, remaining={len(ACT1E_ITEMS)-done}, failed={failed}", flush=True)

    if args.no_upload:
        return

    packed = m44.pack_atlas("act1e_voice_atlas", ACT1E_ITEMS, CLIPS_DIR)
    manifest_atlases: list[dict[str, Any]] = []
    for p_idx, (wp, jp) in enumerate(packed, 1):
        md = json.loads(jp.read_text(encoding="utf-8"))
        dname = "DJL1996_Act1E_VoiceAtlas" if len(packed) == 1 else f"DJL1996_Act1E_VoiceAtlas_P{p_idx}"
        info = m44.upload_wav(wp, dname, f"Desa Jagad Liya (1996) Act 1E Voice Atlas ({md['clipCount']} clips)")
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
                    "seq": sq, "idx": li, "clipId": cid, "speaker": ci["speaker"],
                    "soundId": aid, "soundStart": ci["start"], "soundEnd": ci["end"],
                    "soundVolume": ci["volume"], "text": ci["text"],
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
