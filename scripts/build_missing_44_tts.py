#!/usr/bin/env python3
"""Desa Jagad Liya (1996) — Generate ALL 44 Live Missing TTS Lines (excl. 21 legacy/Act 2-4 placeholders).

Batches:
  1. Act 1B/1C Revised (8 lines)
  2. v882 Bu Sari / Pak Karno / Mbah Karto / SQ-05 (13 lines)
  3. Extra Live Unvoiced (23 lines)

Voices (exact canon parity):
  Raka=Elio, KangDarma=Rami, BuSari=Aoede, PakKarno=Daro,
  KangYanto=Rami, MbahKarto=Bodi, PakWarsito=Arlo, Ghost=Arlo.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from google import genai
from google.genai import types

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

import build_act1b_village_voice_atlas as base_tts  # noqa: E402
import build_act1c_voice_atlas as c_mod  # noqa: E402

CLIPS_DIR = ROOT_DIR / "build" / "audio" / "missing_44_clips"
OUT_MANIFEST = ROOT_DIR / "build" / "audio" / "missing_44_manifest.json"
PAD_SECONDS = 0.60
MAX_PART_BYTES = 16 * 1024 * 1024
PER_KEY_COOLDOWN = 21.0
MODELS_ORDER = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"]

SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old young Indonesian male journalist from the city, clear bright-neutral youthful male voice (consistent natural mid tenor pitch, never deep or gravelly), natural grounded Indonesian diction",
    },
    "KangDarma": {
        "voice": "Rami",
        "persona": "34-year-old Central Javanese village motorcycle mechanic, warm approachable grounded male voice, natural casual Central Javanese Indonesian accent",
    },
    "BuSari": {
        "voice": "Aoede",
        "persona": "45-year-old Central Javanese village warung owner woman, unmistakably feminine warm motherly welcoming voice, natural casual Central Javanese Indonesian accent",
    },
    "PakKarno": {
        "voice": "Daro",
        "persona": "46-year-old friendly Central Javanese village man, relaxed warm slightly weathered male voice, casual rural Javanese accent",
    },
    "KangYanto": {
        "voice": "Rami",
        "persona": "36-year-old practical Central Javanese village man, relaxed casual male voice, natural rural Central Javanese Indonesian accent",
    },
    "MbahKarto": {
        "voice": "Bodi",
        "persona": "74-year-old elderly Central Javanese musholla caretaker, gentle frail warm aged male voice, slow calm pace, rural Javanese accent",
    },
    "PakWarsito": {
        "voice": "Arlo",
        "persona": "45-year-old Central Javanese rural forest watch-post guard, earthy warm slightly gruff honest male voice, natural Central Javanese accent",
    },
    "Ghost": {
        "voice": "Arlo",
        "persona": "eerie supernatural Indonesian dark spirit, deep hollow breathy raspy whisper with crystal-clear Indonesian articulation",
    },
}

# Format: (clip_id, speaker, delivery_style, exact_live_text, [(seq_id, line_idx)], vol)
ALL_44_ITEMS: list[tuple[str, str, str, str, list[tuple[str, int]], float]] = [
    # --- Batch 1: Act 1B/1C Revised (8 lines) ---
    ("M44_AfterDOC01_02", "KangDarma", "friendly simple straightforward directions pointing down the road right in front of the workshop, single clean take", "Di depan bengkel ada jalan kan, Mas? Tinggal lurus aja sampai ujung, itu rumah Bu Lastri, RT 02 nomor 05.", [("Act1B_Darma_AfterDOC01", 2)], 0.93),
    ("M44_GoBuLastri_Rep", "KangDarma", "brief helpful calm reminder pointing straight down the road, single clean take", "Di depan bengkel tinggal lurus aja sampai ujung, itu rumah Bu Lastri, RT 02 nomor 05. Ketuk aja pelan-pelan.", [("Act1B_Darma_GoBuLastri_Repeat", 1)], 0.93),
    ("M44_SQ04_Done_07", "KangDarma", "calm matter-of-fact Central Javanese explanation, unhurried pace, single clean take", "Sebelum sekolah ditutup, anak-anak biasa pulang lewat depan situ, Mas. Warungnya juga paling ramai kalau sore.", [("Act1C_Darma_SQ04_Done", 7)], 0.93),
    ("M44_SQ04_Done_08", "KangDarma", "quiet thoughtful helpful closing hint, single clean take", "Siapa tahu Bu Sari sempat lihat siapa aja yang lewat waktu Laras hilang.", [("Act1C_Darma_SQ04_Done", 8)], 0.93),
    ("M44_SQ04_During", "KangDarma", "warm brief reminder pointing to the wooden house right beside the workshop, single clean take", "Ambil di rumah kayu persis sebelah bengkel ini, Mas Raka, alamatnya RT 02 nomor 02. Cari kunci inggris sama dua sekring cadangan di dalam ya.", [("Act1C_Darma_SQ04_During", 1)], 0.93),
    ("M44_SQ04_Intro_05", "KangDarma", "warm practical village mechanic asking a clear favor and giving the exact house number right next door, single clean take", "Bisa tolong ambilin kunci inggris sama dua sekring cadangan saya di rumah kayu persis sebelah bengkel ini? Alamatnya RT 02 nomor 02, yang punya lagi ke ladang.", [("Act1C_Darma_SQ04_Intro", 5)], 0.93),
    ("M44_SQ04_Intro_06", "Raka", "polite attentive confirmation from a 26-year-old male journalist, clear youthful male pitch, single clean take", "Baik, Mas. Saya ambil di rumah kayu RT 02 nomor 02 yang persis sebelah bengkel ini ya. Pintunya nggak dikunci?", [("Act1C_Darma_SQ04_Intro", 6)], 0.90),
    ("M44_LeaveB01", "Raka", "quiet reflective internal monologue of a 26-year-old journalist stepping out of Bu Lastri's house, clear youthful pitch, single clean take", "Aku balik ke bengkel dulu, mau ngobrol sama Mas Darma soal temuan di kamar Laras.", [("Act1C_Raka_LeaveB01", 1)], 0.90),

    # --- Batch 2: v882 Bu Sari / Pak Karno / Mbah Karto / SQ-05 (13 lines) ---
    ("M44_Karno_Rep", "PakKarno", "warm relaxed hospitable neighbor chatting casually in front of the warung, single clean take", "Ngopi dulu aja di warung Bu Sari sini, Mas. Suasananya lumayan tenang kalau sore begini.", [("Act1B_Ambient_PakKarno_Repeat", 1)], 0.93),
    ("M44_PreBuSari_01", "BuSari", "warm welcoming motherly Javanese warung owner woman greeting a newcomer, clearly feminine voice, single clean take", "Monggo, Mas, mampir dulu ke Warung Bu Sari. Kopi sama teh hangatnya masih ngebul nih.", [("Act1B_Pre_BuSari", 1)], 0.93),
    ("M44_PreBuSari_03", "BuSari", "warm easygoing Javanese warung owner woman inviting a visitor back anytime, clearly feminine voice, single clean take", "Oh ya udah, Mas, nggak apa-apa. Kalau nanti ada perlu atau mau tanya-tanya soal desa, mampir aja lagi ya.", [("Act1B_Pre_BuSari", 3)], 0.93),
    ("M44_PreBuSari_Rep", "BuSari", "warm friendly brief reminder from a Javanese warung woman, clearly feminine voice, single clean take", "Kalau nanti udah beres urusannya, mampir aja, Mas. Warung masih buka sampai sore.", [("Act1B_Pre_BuSari_Repeat", 1)], 0.93),
    ("M44_BuSari_SQ02_01", "BuSari", "warm welcoming Javanese warung owner woman greeting a visitor, clearly feminine voice, single clean take", "Monggo mampir, Mas. Saya Bu Sari, yang jaga warung sini. Ada yang perlu dicari, Mas?", [("NPC_BuSari", 1)], 0.93),
    ("M44_BuSari_SQ02_06", "BuSari", "hushed warm promise leaning closer across the counter, clearly feminine voice, single clean take", "Iya, nanti pas bakinya balik saya ceritain pelan-pelan di sini. Di laci juga ada roll film lebih.", [("NPC_BuSari", 6)], 0.93),
    ("M44_BuSari_Known_01", "BuSari", "warm cheerful motherly Javanese warung owner woman recognizing a visitor from earlier, clearly feminine voice, single clean take", "Eh, Mas yang tadi mampir lagi. Ada perlu apa sore-sore begini?", [("Act1D_BuSari_SQ02_Intro_Known", 1)], 0.93),
    ("M44_BuSari_Known_06", "BuSari", "hushed warm promise from a Javanese warung woman, clearly feminine voice, single clean take", "Iya, pas bakinya balik nanti saya ceritain pelan-pelan di sini. Ada roll film lebih juga di laci.", [("Act1D_BuSari_SQ02_Intro_Known", 6)], 0.93),
    ("M44_BuSari_Done_01", "BuSari", "warm relieved hushed voice inviting the visitor closer, clearly feminine voice, single clean take", "Makasih ya, Mas Raka. Sini mendekat sedikit, dengerin pelan-pelan aja.", [("Act1D_BuSari_SQ02_Done", 1)], 0.93),
    ("M44_Karto_Intro_04", "MbahKarto", "gentle frail warm elderly caretaker speaking slowly, calm tone, single clean take", "Tolong bantu luruskan tiga sajadah di dalam, sama nyalakan ketiga lampu musholla. Nanti Mbah cerita.", [("Act1D_MbahKarto_SQ05_Intro", 4)], 0.93),
    ("M44_Karto_Known_04", "MbahKarto", "gentle frail warm elderly caretaker asking politely, slow calm pace, single clean take", "Bantu Mbah sebentar luruskan tiga sajadah di dalam, sama nyalakan ketiga lampu musholla. Nanti Mbah cerita.", [("Act1D_MbahKarto_SQ05_Intro_Known", 4)], 0.93),
    ("M44_Karto_During", "MbahKarto", "gentle frail warm elderly caretaker brief reminder, slow calm pace, single clean take", "Tiga sajadah di ruang sholat, sama tiga saklar lampu musholla ya, Nak.", [("Act1D_MbahKarto_SQ05_During", 1)], 0.93),
    ("M44_SQ05_AllDone", "Raka", "quiet satisfied internal monologue of a 26-year-old journalist inside a quiet musholla, clear youthful pitch, single clean take", "Sajadah sama semua lampu musholla sudah beres. Kembali ke Mbah Karto dulu.", [("Act1D_SQ05_AllDone", 1)], 0.90),

    # --- Batch 3: Extra Live Unvoiced (23 lines) ---
    ("M44_Amb_Yanto_01", "KangYanto", "relaxed friendly afternoon greeting from a villager checking street drains, single clean take", "Eh, sore, Mas. Baru lihat wajahnya di gang ini... main ke tempat saudara?", [("Ambient_KangYanto", 1)], 0.93),
    ("M44_Amb_Yanto_02", "Raka", "polite casual reply from a 26-year-old male journalist, clear youthful pitch, single clean take", "Sore, Mas. Bukan, saya Raka, baru mampir kemarin sore. Mas lagi sibuk apa nih?", [("Ambient_KangYanto", 2)], 0.90),
    ("M44_Amb_Yanto_03", "KangYanto", "warm relaxed self-introduction in a rural village lane, single clean take", "Oh, salam kenal, Mas Raka. Saya Yanto, biasa bantu urus saluran air. Ini lagi ngecek selokan habis hujan semalam.", [("Ambient_KangYanto", 3)], 0.93),
    ("M44_Amb_Yanto_04", "Raka", "polite natural conversational follow-up, clear youthful pitch, single clean take", "Pantas masih agak menggenang ya. Kalau jalan ke sawah selatan sebelah sana masih bisa dilewati?", [("Ambient_KangYanto", 4)], 0.90),
    ("M44_Amb_Yanto_05", "KangYanto", "friendly practical caution, single clean take", "Wah, jangan dulu, Mas Raka. Pagarnya masih ditutup, pematangnya licin banget habis hujan. Tunggu agak kering besok aja.", [("Ambient_KangYanto", 5)], 0.93),
    ("M44_Amb_Karto_03", "MbahKarto", "gentle frail warm elderly caretaker speaking slowly, single clean take", "Alhamdulillah, Nak. Panggil saja Mbah Karto. Habis hujan begini, halaman musholla jadi sejuk sekali buat duduk-duduk.", [("Ambient_MbahKarto", 3)], 0.93),
    ("M44_Amb_Karto_Rep", "MbahKarto", "gentle frail warm elderly caretaker offering a rest, single clean take", "Monggo duduk dulu kalau capek jalan, Nak. Anginnya lagi enak sore ini.", [("Ambient_MbahKarto_Repeat", 1)], 0.93),
    ("M44_Barrier_CemClosed", "Raka", "quiet observant internal monologue noting the cemetery gate is locked again, clear youthful pitch, single clean take", "Gerbang makamnya sudah digembok lagi oleh Mbah Wiro.", [("Barrier_CemeteryClosedAfterSQ03", 1)], 0.90),
    ("M44_Barrier_RiverDam", "Raka", "quiet observant internal monologue inspecting a rusted spiked iron dam gate, clear youthful pitch, single clean take", "Pintu besi bendungannya berkarat parah, digembok rapat, dan atasnya penuh tombak. Jelas jalur pintu air ini sengaja ditutup.", [("Barrier_RiverDam_Gate", 1)], 0.90),
    ("M44_GoaSela_Trance_01", "Raka", "quiet unsettled trance-like internal monologue drawn toward a cave, clear youthful pitch, single clean take", "Suara itu lagi... dari dalam sana...", [("GoaSela_HypnoticTrance", 1)], 0.90),
    ("M44_GoaSela_Trance_02", "Ghost", "eerie distant hollow echoing supernatural whisper beckoning deeper into a cave, single clean take", "...Sini... turun lebih dalam...", [("GoaSela_HypnoticTrance", 2)], 0.85),
    ("M44_GoaSela_Inspect", "Raka", "quiet tense internal monologue inspecting collapsed limestone boulders, clear youthful pitch, single clean take", "Batu kapur dan balok tuanya ambruk menutup celah. Harus terus ke dalam.", [("GoaSela_InspectCollapsedExit", 1)], 0.90),
    ("M44_GoaSela_Wake_01", "Raka", "startled breathless confused awakening inside a dark cave, clear youthful pitch, single clean take", "Hah...?! Kapan aku sudah masuk sejauh ini...?", [("GoaSela_WakeCollapsedExit", 1)], 0.90),
    ("M44_GoaSela_Wake_02", "Raka", "quiet dismayed internal monologue realizing the exit collapsed, clear youthful pitch, single clean take", "Celahnya runtuh tertutup batu... nggak ada jalan balik.", [("GoaSela_WakeCollapsedExit", 2)], 0.90),
    ("M44_Moto_Headlight", "Raka", "quiet practical internal monologue while riding on a dark forest road, clear youthful pitch, single clean take", "Gelap banget jalannya... mending nyalain lampu depan dulu pakai tombol L.", [("Moto_HeadlightAtNight", 1)], 0.90),
    ("M44_Moto_Rain", "Raka", "quiet cautious internal monologue riding in rain, clear youthful pitch, single clean take", "Hujan turun pas di jalan... pandangan mulai buram, harus pelan-pelan.", [("Moto_RideInRain", 1)], 0.90),
    ("M44_Moto_Storm", "Raka", "tense urgent internal monologue during a heavy storm, clear youthful pitch, single clean take", "Badainya makin kencang! Jalanan licin banget, lebih aman cari tempat berteduh dulu.", [("Moto_RideInStorm", 1)], 0.90),
    ("M44_Warsito_Rep", "PakWarsito", "calm steady helpful forest watch-post guard reminder, single clean take", "Bensinnya ada di dalam gubuk jalan sebelah timur sana, Mas. Ingat pesan saya, jangan berhenti di tengah terowongan.", [("NPC_PakWarsito_Repeat", 1)], 0.93),
    ("M44_Prolog_EngStart", "Raka", "relieved hushed urgent internal monologue as the engine finally starts, clear youthful pitch, single clean take", "Akhirnya nyala juga... cepat masuk ke terowongan sebelum kabutnya makin tebal.", [("Prolog_EngineStarted", 1)], 0.90),
    ("M44_Prolog_Kedip_01", "Raka", "quiet uneasy internal monologue in pouring rain, clear youthful pitch, single clean take", "Hujannya makin deras... lampu motorku juga mulai kedip-kedip.", [("Prolog_MotorKedip", 1)], 0.90),
    ("M44_Prolog_Kedip_02", "Raka", "quiet relieved internal monologue spotting a warung light ahead, clear youthful pitch, single clean take", "Di depan ada cahaya warung. Lebih baik menepi dulu sebentar.", [("Prolog_MotorKedip", 2)], 0.90),
    ("M44_Prolog_KedipCar_01", "Raka", "quiet uneasy internal monologue driving a car in pouring rain, clear youthful pitch, single clean take", "Hujannya makin deras... lampu mobilku juga mulai kedip-kedip.", [("Prolog_MotorKedip_Car", 1)], 0.90),
    ("M44_Prolog_KedipCar_02", "Raka", "quiet relieved internal monologue spotting a warung light ahead from the car, clear youthful pitch, single clean take", "Di depan ada cahaya warung. Lebih baik menepi dulu sebentar.", [("Prolog_MotorKedip_Car", 2)], 0.90),
]


class SmartPool:
    def __init__(self, keys: list[str]) -> None:
        self.slots: list[dict[str, Any]] = []
        for idx, k in enumerate(keys):
            for mdl in MODELS_ORDER:
                self.slots.append({
                    "keyIdx": idx,
                    "key": k,
                    "model": mdl,
                    "client": genai.Client(api_key=k, http_options=types.HttpOptions(api_version="v1beta")),
                    "lastUsed": 0.0,
                    "disabled": False,
                })
        self.cursor = 0

    def active_count(self) -> int:
        return sum(1 for s in self.slots if not s["disabled"])

    def acquire(self) -> dict[str, Any]:
        while True:
            alive = [s for s in self.slots if not s["disabled"]]
            if not alive:
                raise RuntimeError("All (key, model) TTS slots exhausted!")
            now = time.monotonic()
            for off in range(len(self.slots)):
                idx = (self.cursor + off) % len(self.slots)
                s = self.slots[idx]
                if not s["disabled"] and (now - s["lastUsed"]) >= PER_KEY_COOLDOWN:
                    s["lastUsed"] = now
                    self.cursor = (idx + 1) % len(self.slots)
                    return s
            wait = min(max(0.5, PER_KEY_COOLDOWN - (now - s["lastUsed"])) for s in alive)
            time.sleep(min(wait, 4.0))

    def disable_key(self, key_idx: int) -> None:
        for s in self.slots:
            if s["keyIdx"] == key_idx:
                s["disabled"] = True


def synthesize_one(pool: SmartPool, cid: str, speaker: str, style: str, text: str, out_path: Path) -> None:
    prof = SPEAKER_PROFILES[speaker]
    voice_name = prof["voice"]
    # Gemini 3.8 TTS loops/repeats 2x-4x when given verbose English preambles;
    # passing the exact Indonesian line bare yields one crisp, natural take.
    prompt = text
    last_err = None
    for attempt in range(1, 6):
        slot = pool.acquire()
        try:
            resp = slot["client"].models.generate_content(
                model=slot["model"],
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_modalities=["AUDIO"],
                    speech_config=types.SpeechConfig(
                        voice_config=types.VoiceConfig(
                            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice_name)
                        )
                    ),
                ),
            )
            parts = resp.candidates[0].content.parts if resp.candidates else []
            inline = getattr(parts[0], "inline_data", None) if parts else None
            if not inline or not inline.data:
                raise RuntimeError("Empty audio bytes returned")
            pcm = inline.data
            rate = 24000
            if inline.mime_type and "rate=" in inline.mime_type:
                m_r = re.search(r"rate=(\d+)", inline.mime_type)
                if m_r:
                    rate = int(m_r.group(1))
            trimmed = base_tts.trim_silence(bytes(pcm), rate)
            dur = (len(trimmed) / 2) / rate
            words = max(1, len(text.split()))
            max_ok = max(4.5, words * 0.56 + 1.8)
            min_ok = max(0.75, words * 0.19)
            if dur > max_ok or dur < min_ok:
                print(f"  [BAD DUR] {cid}: trimmed={dur:.2f}s (expected {min_ok:.2f}..{max_ok:.2f}s for {words} words) -> retrying", flush=True)
                last_err = RuntimeError(f"Bad duration {dur:.2f}s")
                continue
            f0 = c_mod.estimate_f0_hz(trimmed, rate) if speaker in ("Raka", "KangDarma", "BuSari") else (0, 0, 0)
            if speaker == "Raka" and f0[1] > 0 and (f0[1] < 103.0 or f0[1] > 165.0) and attempt < 5:
                print(f"  [BAD PITCH] {cid} Raka F0={f0} outside [103..165] Hz -> retrying", flush=True)
                last_err = RuntimeError(f"Bad pitch {f0}")
                continue
            if speaker == "BuSari" and f0[1] > 0 and f0[1] < 168.0 and attempt < 5:
                print(f"  [BAD PITCH] {cid} BuSari F0={f0} < 168 Hz -> retrying", flush=True)
                last_err = RuntimeError(f"Bad female pitch {f0}")
                continue
            base_tts.write_pcm_wav(out_path, bytes(pcm), rate)
            print(f"  OK [{speaker:10s}/{voice_name:5s}] {cid:22s} (raw={(len(pcm)/2)/rate:5.2f}s trim={dur:5.2f}s) key#{slot['keyIdx']+1}/{slot['model'].replace('gemini-3.8-','')} F0={f0}", flush=True)
            return
        except Exception as exc:
            last_err = exc
            msg = str(exc)
            if "401" in msg or "API_KEY_INVALID" in msg or "API key not valid" in msg:
                print(f"  [DISABLE KEY #{slot['keyIdx']+1}] invalid key", flush=True)
                pool.disable_key(slot["keyIdx"])
                continue
            if "429" in msg or "RESOURCE_EXHAUSTED" in msg or "quota" in msg.lower():
                if "PerDay" in msg or "limit: 0" in msg or "per day" in msg.lower():
                    print(f"  [DISABLE SLOT key#{slot['keyIdx']+1}/{slot['model']}] daily/zero quota", flush=True)
                    slot["disabled"] = True
                    continue
                m = re.search(r"retry in (\d+(?:\.\d+)?)s", msg)
                wait_s = min(65, int(float(m.group(1))) + 3) if m else 24
                print(f"  [RATE WAIT {wait_s}s] key#{slot['keyIdx']+1}/{slot['model']}", flush=True)
                slot["lastUsed"] = time.monotonic() + wait_s - PER_KEY_COOLDOWN
                continue
            if "400" in msg or "404" in msg:
                slot["disabled"] = True
                print(f"  [DISABLE SLOT key#{slot['keyIdx']+1}/{slot['model']}] {msg[:90]}", flush=True)
                continue
            time.sleep(min(15, 3 * attempt))
    raise RuntimeError(f"Failed {cid}: {last_err}")


def pack_atlas(stem: str, items: list[tuple[str, str, str, str, list[tuple[str, int]], float]], clips_dir: Path) -> list[tuple[Path, Path]]:
    ready = []
    for cid, spk, _st, txt, refs, vol in items:
        p = clips_dir / f"{cid}.wav"
        if p.exists() and p.stat().st_size > 2000:
            ready.append((cid, spk, txt, refs, vol, p))
    if not ready:
        return []
    rate_req = 24000
    pad_bytes = b"\x00\x00" * int(rate_req * PAD_SECONDS)
    parts = []
    cur_pcm = bytearray(pad_bytes)
    cur_clips: dict[str, Any] = {}
    cur_sec = PAD_SECONDS
    for cid, spk, txt, refs, vol, wp in ready:
        pcm, rate = base_tts.read_pcm_wav(wp)
        assert rate == rate_req
        trimmed = base_tts.trim_silence(pcm, rate)
        if cur_clips and (len(cur_pcm) + len(trimmed) + len(pad_bytes)) > MAX_PART_BYTES:
            parts.append((cur_pcm, cur_clips))
            cur_pcm = bytearray(pad_bytes)
            cur_clips = {}
            cur_sec = PAD_SECONDS
        dur = round((len(trimmed) / 2) / rate, 3)
        st = round(cur_sec, 3)
        en = round(cur_sec + dur, 3)
        cur_clips[cid] = {
            "speaker": spk,
            "voice": SPEAKER_PROFILES[spk]["voice"],
            "start": st,
            "end": en,
            "duration": dur,
            "volume": vol,
            "text": txt,
            "refs": [[sq, li] for sq, li in refs],
        }
        cur_pcm.extend(trimmed)
        cur_pcm.extend(pad_bytes)
        cur_sec += dur + PAD_SECONDS
    if cur_clips:
        parts.append((cur_pcm, cur_clips))
    outputs = []
    for idx, (pcm_buf, cmap) in enumerate(parts):
        suf = "" if len(parts) == 1 else f"_part{idx+1}"
        wout = ROOT_DIR / "build" / "audio" / f"{stem}{suf}.wav"
        jout = ROOT_DIR / "build" / "audio" / f"{stem}{suf}.json"
        base_tts.write_pcm_wav(wout, bytes(pcm_buf), rate_req)
        jout.write_text(json.dumps({
            "atlasWav": str(wout.relative_to(ROOT_DIR)).replace("\\", "/"),
            "sampleRate": rate_req,
            "padSeconds": PAD_SECONDS,
            "clipCount": len(cmap),
            "totalDurationSec": round((len(pcm_buf) / 2) / rate_req, 3),
            "sizeBytes": wout.stat().st_size,
            "clips": cmap,
        }, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"PACKED {wout.name}: {len(cmap)} clips, {(len(pcm_buf)/2)/rate_req:.2f}s, {wout.stat().st_size/(1024*1024):.2f} MB", flush=True)
        outputs.append((wout, jout))
    return outputs


def upload_wav(wav_path: Path, display_name: str, desc: str) -> dict[str, Any]:
    cmd = [sys.executable, str(ROOT_DIR / "scripts" / "upload_roblox_group_asset.py"), "upload", str(wav_path), "--type", "Audio", "--name", display_name, "--desc", desc]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Upload failed {wav_path.name}: {proc.stderr or proc.stdout}")
    info = json.loads(proc.stdout.strip())
    print(f"UPLOADED {wav_path.name} -> rbxassetid://{info['assetId']} (mod={info.get('moderationState')})", flush=True)
    return info


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-upload", action="store_true")
    parser.add_argument("--pack-only", action="store_true")
    args = parser.parse_args()

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    if not args.pack_only:
        keys = base_tts.load_api_keys()
        pool = SmartPool(keys)
        print(f"Loaded {len(keys)} keys -> {pool.active_count()} (key, model) slots. Target={len(ALL_44_ITEMS)} lines.", flush=True)
        done, failed = 0, []
        for i, (cid, spk, style, txt, _refs, _vol) in enumerate(ALL_44_ITEMS, 1):
            out = CLIPS_DIR / f"{cid}.wav"
            if out.exists() and out.stat().st_size > 2000:
                print(f"  CACHED [{i}/{len(ALL_44_ITEMS)}] {cid}", flush=True)
                done += 1
                continue
            print(f"[{i}/{len(ALL_44_ITEMS)}] {cid} ({spk}/{SPEAKER_PROFILES[spk]['voice']})...", flush=True)
            try:
                synthesize_one(pool, cid, spk, style, txt, out)
                done += 1
            except Exception as e:
                print(f"  [HALT] {cid}: {e}", flush=True)
                failed.append(cid)
                break
        print(f"\nSYNTH SUMMARY: {done}/{len(ALL_44_ITEMS)} cached/ok, remaining={len(ALL_44_ITEMS)-done}, failed={failed}", flush=True)

    if args.no_upload:
        return

    packed = pack_atlas("missing_44_voice_atlas", ALL_44_ITEMS, CLIPS_DIR)
    manifest_atlases = []
    for p_idx, (wp, jp) in enumerate(packed, 1):
        md = json.loads(jp.read_text(encoding="utf-8"))
        dname = "DJL1996_Missing44_VoiceAtlas" if len(packed) == 1 else f"DJL1996_Missing44_VoiceAtlas_P{p_idx}"
        info = upload_wav(wp, dname, f"Desa Jagad Liya (1996) Missing Live Voice Lines ({md['clipCount']} clips)")
        manifest_atlases.append({
            "wavName": wp.name,
            "jsonPath": str(jp.relative_to(ROOT_DIR)).replace("\\", "/"),
            "clipCount": md["clipCount"],
            "totalDurationSec": md["totalDurationSec"],
            "assetId": info["assetId"],
            "displayName": dname,
            "moderationState": info.get("moderationState"),
        })

    line_map = {}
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
