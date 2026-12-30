#!/usr/bin/env python3
"""Desa Jagad Liya (1996) — Recover ALL 39 Active Unvoiced / Rejected Act 1D-1E + Act 2A[3] Lines.

Reuses 25 exact-match cached WAVs from build/audio/act1e_clips/ and synthesizes
only the 14 new/edited lines into build/audio/act1e_recover_clips/.
Packs into 3 clean atlases (13 clips each) for reliable Roblox audio moderation.
Uploads straight to Group 927479567.
"""

from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

import build_act1b_village_voice_atlas as base_tts  # noqa: E402
import build_missing_44_tts as m44  # noqa: E402

OLD_CLIPS_DIR = ROOT_DIR / "build" / "audio" / "act1e_clips"
NEW_CLIPS_DIR = ROOT_DIR / "build" / "audio" / "act1e_recover_clips"
OUT_MANIFEST = ROOT_DIR / "build" / "audio" / "act1e_recover_39_manifest.json"

if "PenjagaRonda" not in m44.SPEAKER_PROFILES:
    m44.SPEAKER_PROFILES["PenjagaRonda"] = {
        "voice": "Daro",
        "persona": "46-year-old watchful Central Javanese village night-patrol guard (ronda), steady grounded slightly firm male voice, polite Central Javanese Indonesian accent",
    }

# (clip_id, speaker, style_or_None_if_cached, text, refs, vol, source_dir_tag)
Item = tuple[str, str, str, str, list[tuple[str, int]], float]

P1_ITEMS: list[tuple[Item, bool]] = [
    (("A1E_B16_ClimbIn", "Raka", "", "Engsel jendelanya agak longgar. Untung tidak ada yang mengunci dari dalam.", [("Act1E_B16_ClimbWindowIn", 1)], 0.90), True),
    (("A1E_B16_Exited", "Raka", "", "Sebaiknya kutemui Mas Darma di bengkel. Dia perlu tahu soal berkas tahun 1981 itu.", [("Act1E_B16_Exited", 1)], 0.90), True),
    (("A1E_B16_FrontLocked", "Raka", "", "Pintunya terkunci rapat dari luar. Pak Lurah sudah pulang.", [("Act1E_B16_FrontLocked", 1)], 0.90), True),
    (("A1E_B16_LeaveReady", "Raka", "", "Foto dan kuncinya sudah lengkap. Keluar lewat jendela tadi sebelum senter ronda balik lagi.", [("Act1E_B16_LeaveArsipReady", 1)], 0.90), True),
    (("A1E_Lockdown_01", "Raka", "", "Warga sudah masuk rumah semua. Pintu depan balai desa juga sudah dikunci.", [("Act1E_DuskLockdown", 1)], 0.90), True),
    (("A1E_Lockdown_02", "Raka", "", "Ada senter ronda lewat di halaman depan. Jendela samping ruang arsip tadi agak terbuka.", [("Act1E_DuskLockdown", 2)], 0.90), True),
    (("A1E_Note06_01", "Raka", "", "17 Oktober 1981... namanya ternoda, cuma terbaca huruf depannya, R.", [("Act1E_Inspect_Note06", 1)], 0.90), True),
    (("A1E_Note06_02", "Raka", "", "Ada surat camat juga di baliknya. Kasus itu ditutup karena panen sawah desa ini.", [("Act1E_Inspect_Note06", 2)], 0.90), True),
    (("A1E_Photo_Arsip", "Raka", "", "Berkas aslinya kubiarkan di meja supaya tidak ketahuan. Fotonya sudah cukup jelas.", [("Act1E_Photo_DOC03_Arsip", 1)], 0.90), True),
    (("A1E_Photo_Kas", "Raka", "", "Daftar belanja kemenyan, kain mori, dan minyak tanah ini pakai kas desa semua.", [("Act1E_Photo_DOC03_Kas", 1)], 0.90), True),
    (("A1E_Slamet_01", "PenjagaRonda", "", "Mas Raka? Balai desa sudah tutup sejak maghrib.", [("Act1E_Slamet_CatchB16", 1)], 0.93), True),
    (("A1E_Slamet_02", "PenjagaRonda", "", "Tolong jangan mendekat ke sisi samping. Mari saya antar kembali ke depan pos.", [("Act1E_Slamet_CatchB16", 2)], 0.93), True),
    (("A1D_RestAtB18_01", "Raka", "quiet tired reflective dusk internal monologue of a 26-year-old male journalist heading home to rest briefly, clear youthful mid tenor pitch, single clean take", "Sudah makin gelap dan warga mulai menutup pintu. Lebih baik kembali ke kamar rumah Mas Darma dulu, istirahat sebentar sambil menunggu suasana sepi.", [("Act1D_RestAtB18", 1)], 0.90), False),
]

P2_ITEMS: list[tuple[Item, bool]] = [
    (("A1E_Darma_01", "Raka", "", "Mas Darma, maaf mengganggu malam-malam. Saya habis melihat arsip balai desa.", [("Act1E_Darma_Consult", 1)], 0.90), True),
    (("A1E_Darma_02", "Raka", "", "Ada berita acara anak hilang bulan Oktober 1981. Namanya rusak kena noda, cuma tersisa huruf R.", [("Act1E_Darma_Consult", 2)], 0.90), True),
    (("A1E_Darma_03", "KangDarma", "", "Jangan bicara itu di luar, Mas. Dari mana Mas bisa masuk ke ruang arsip?", [("Act1E_Darma_Consult", 3)], 0.93), True),
    (("A1ER_Darma_04", "Raka", "calm lowered honest voice reporting what he found inside the village hall, clear youthful mid tenor male pitch, single clean take", "Dari jendela samping. Di sana juga tersimpan kunci Ruang Guru SD, tapi ruang kelas Laras dipaku papan dari luar.", [("Act1E_Darma_Consult", 4)], 0.90), False),
    (("A1E_Darma_05", "KangDarma", "", "17 Oktober 1981... ternyata arsipnya belum dibuang.", [("Act1E_Darma_Consult", 5)], 0.93), True),
    (("A1E_Darma_06", "KangDarma", "", "Kalau barang sekolah Laras masih ada di loker, atau ada catatan lama di meja guru itu, mungkin bisa membantu.", [("Act1E_Darma_Consult", 6)], 0.93), True),
    (("A1E_Darma_07", "KangDarma", "", "Dulu saya pernah diminta membetulkan kipas dan kisi ventilasi di belakang gedung SD. Bautnya cuma pakai obeng biasa.", [("Act1E_Darma_Consult", 7)], 0.93), True),
    (("A1ER_Darma_08", "KangDarma", "quiet earnest protective older friend handing over a house key with a careful warning, warm steady mid-low male pitch, natural Javanese accent, single clean take", "Obeng saya ada di kamar saya di rumah. Ini kuncinya. Buka dulu Ruang Guru dari halaman SD, lalu perhatikan sekitar kelas Laras kalau ada jalan masuk lain. Hati-hati dengan senter Pak Slamet.", [("Act1E_Darma_Consult", 8)], 0.93), False),
    (("A1ER_Darma_Rep", "KangDarma", "brief quiet cautious reminder at the workshop, steady mid-low male pitch, natural Javanese accent, single clean take", "Kuncinya sudah Mas bawa. Ambil obeng di kamar saya di rumah, lalu periksa Ruang Guru dan sekitar kelas Laras di gedung SD.", [("Act1E_Darma_Consult_Repeat", 1)], 0.93), False),
    (("A1ER_Key_Lurah", "Raka", "hushed intrigued internal monologue discovering a tagged back-door key inside a desk drawer, clear youthful mid tenor pitch, single clean take", "Kunci pintu belakang rumah Pak Lurah. Disimpan di laci meja kerjanya ternyata.", [("Act1E_Pickup_KunciBelakangLurah", 1)], 0.90), False),
    (("A1ER_Key_Gudang", "Raka", "hushed observant internal monologue finding a tagged forest-shed key in a classroom drawer, clear youthful mid tenor pitch, single clean take", "Labelnya kunci gudang hutan. Tersimpan di laci meja guru Kelas 3. Sebaiknya kutunjukkan ke Mas Darma nanti.", [("Act1E_Pickup_KunciGudangHutan", 1)], 0.90), False),
    (("A1ER_Key_Guru", "Raka", "hushed observant internal monologue pocketing a labeled teachers-room key, clear youthful mid tenor pitch, single clean take", "Labelnya kunci Ruang Guru SD. Kusimpan dulu, siapa tahu nanti berguna.", [("Act1E_Pickup_KunciRuangGuru", 1)], 0.90), False),
    (("A1ER_Key_K1", "Raka", "quiet practical internal monologue noticing a tagged classroom key, clear youthful mid tenor pitch, single clean take", "Labelnya kunci Kelas 1. Bisa dipakai untuk membuka gembok dari selasar.", [("Act1E_Pickup_KunciKelas1", 1)], 0.90), False),
]

P3_ITEMS: list[tuple[Item, bool]] = [
    (("A1ER_Key_K3", "Raka", "quiet practical internal monologue noticing a tagged classroom key, clear youthful mid tenor pitch, single clean take", "Labelnya kunci Kelas 3. Bisa dipakai untuk membuka gembok dari selasar.", [("Act1E_Pickup_KunciKelas3", 1)], 0.90), False),
    (("A1E_SD_FlashRev", "Raka", "", "Barusan... siapa yang berdiri di ujung lorong itu?", [("Act1E_SD_FlashReveal", 1)], 0.90), True),
    (("A1E_SD_Fuse_01", "Raka", "", "Loh, baru menyala sebentar sudah mati lagi dari ujung sana...", [("Act1E_SD_FuseRestored", 1)], 0.90), True),
    (("A1E_SD_Fuse_02", "Raka", "", "Tadi seperti ada bunyi kapur menggores papan tulis di lorong kelas.", [("Act1E_SD_FuseRestored", 2)], 0.90), True),
    (("A1E_SD_Note05", "Raka", "", "Catatan guru tahun 1966. Warga tidak mencari anaknya... mereka sedang menutup gerbang.", [("Act1E_SD_InspectNote05", 1)], 0.90), True),
    (("A1E_SD_Pencil", "Raka", "", "Kotak pensil dengan nama Laras. Sebaiknya kusimpan bersama buku gambarnya.", [("Act1E_SD_PickupKotakPensil", 1)], 0.90), True),
    (("A1E_SD_VentNeedSD", "Raka", "", "Kisi ventilasinya dibaut kuat. Aku harus memegang obeng di tangan untuk membukanya.", [("Act1E_SD_VentNeedScrewdriver", 1)], 0.90), True),
    (("A1E_SD_VentOpen", "Raka", "", "Sudah longgar semua. Pelan-pelan saja supaya tidak terdengar ke depan.", [("Act1E_SD_VentOpened", 1)], 0.90), True),
    (("A1ER_SD_Climax", "Raka", "startled hushed breathless reaction as a wooden door slams shut in a dark room, clear youthful mid tenor pitch, single clean take", "Suara apa itu?! Pintu Ruang Guru membanting sendiri...", [("Act1E_SD_ClimaxTrap", 1)], 0.90), False),
    (("A1ER_SD_GuruLock", "Raka", "quiet practical internal monologue checking a padlocked wooden school door, clear youthful mid tenor pitch, single clean take", "Pintu Ruang Guru digembok. Aku perlu kunci Ruang Guru untuk membukanya.", [("Act1E_SD_GuruDoorNeedKey", 1)], 0.90), False),
    (("A1ER_SD_K1Lock", "Raka", "quiet observant internal monologue checking a padlocked classroom door, clear youthful mid tenor pitch, single clean take", "Pintu Kelas 1 digembok. Mungkin kuncinya ada di Ruang Guru.", [("Act1E_SD_Kelas1NeedKey", 1)], 0.90), False),
    (("A1ER_SD_K3Lock", "Raka", "quiet observant internal monologue checking a padlocked classroom door, clear youthful mid tenor pitch, single clean take", "Pintu Kelas 3 digembok. Mungkin kuncinya ada di Ruang Guru.", [("Act1E_SD_Kelas3NeedKey", 1)], 0.90), False),
    (("A2A_Radio_03", "Raka", "quiet chilled stunned internal monologue standing in an abruptly deserted village at night, clear youthful mid tenor pitch, single clean take", "Semua warga lenyap begitu saja... kompor warung bahkan masih menyala.", [("Act2_Darma_RadioDesaKosong", 3)], 0.90), False),
]


def main() -> None:
    NEW_CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    all_groups = [("P1", P1_ITEMS), ("P2", P2_ITEMS), ("P3", P3_ITEMS)]

    # 1. Copy verified cached WAVs into NEW_CLIPS_DIR
    copied = 0
    to_synth: list[Item] = []
    for _gtag, grp in all_groups:
        for item, is_cached in grp:
            cid = item[0]
            dst = NEW_CLIPS_DIR / f"{cid}.wav"
            if is_cached:
                src = OLD_CLIPS_DIR / f"{cid}.wav"
                if not src.exists():
                    raise FileNotFoundError(f"Missing expected cached clip: {src}")
                if not dst.exists():
                    shutil.copy2(src, dst)
                copied += 1
            else:
                to_synth.append(item)

    print(f"Copied/reused {copied} cached WAVs. Need to synthesize {len(to_synth)} new clips.", flush=True)

    # 2. Synthesize 14 new clips
    keys = base_tts.load_api_keys()
    pool = m44.SmartPool(keys)
    print(f"Loaded {len(keys)} keys -> {pool.active_count()} slots.", flush=True)
    done, failed = 0, []
    for i, (cid, spk, style, txt, _refs, _vol) in enumerate(to_synth, 1):
        out = NEW_CLIPS_DIR / f"{cid}.wav"
        if out.exists() and out.stat().st_size > 2000:
            print(f"  CACHED [{i}/{len(to_synth)}] {cid}", flush=True)
            done += 1
            continue
        print(f"[{i}/{len(to_synth)}] {cid} ({spk}/{m44.SPEAKER_PROFILES[spk]['voice']})...", flush=True)
        try:
            m44.synthesize_one(pool, cid, spk, style, txt, out)
            done += 1
        except Exception as e:
            print(f"  [HALT] {cid}: {e}", flush=True)
            failed.append(cid)
            break

    if failed:
        raise RuntimeError(f"Synthesis stopped early; failed={failed} (completed {done}/{len(to_synth)})")

    # 3. Pack & upload each 13-clip atlas separately to Group 927479567
    manifest_atlases: list[dict[str, Any]] = []
    line_map: dict[str, Any] = {}
    for gtag, grp in all_groups:
        items = [it for it, _ in grp]
        packed = m44.pack_atlas(f"act1e_recover_{gtag.lower()}", items, NEW_CLIPS_DIR)
        for p_idx, (wp, jp) in enumerate(packed, 1):
            md = json.loads(jp.read_text(encoding="utf-8"))
            dname = f"DJL1996_Act1ERecover_{gtag}" if len(packed) == 1 else f"DJL1996_Act1ERecover_{gtag}_{p_idx}"
            info = m44.upload_wav(wp, dname, f"Desa Jagad Liya (1996) Act 1D-1E Recover {gtag} ({md['clipCount']} clips)")
            aid = f"rbxassetid://{info['assetId']}"
            manifest_atlases.append({
                "group": gtag,
                "wavName": wp.name,
                "jsonPath": str(jp.relative_to(ROOT_DIR)).replace("\\", "/"),
                "clipCount": md["clipCount"],
                "totalDurationSec": md["totalDurationSec"],
                "assetId": info["assetId"],
                "displayName": dname,
                "moderationState": info.get("moderationState"),
            })
            for cid, ci in md["clips"].items():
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
