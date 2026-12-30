#!/usr/bin/env python3
"""Desa Jagad Liya (1996) — Generate, Pack & Upload ALL Missing Live Dialogue TTS Atlases.

Batches (ordered by story criticality so main story conversations always finish first):
  1. Batch 1 (act1abc_rev2_voice_atlas.wav — 22 clips):
     - Act 1A revised Mas Darma intro lines (Act1_KangDarma_Intro[2,5,9])
     - Act 1B revised lines + DOC-01 return-to-Darma & Bu Lastri RT 02 No. 05 handoff
       (Act1B_Escort_Walk_2[1], NPC_KangDarma[9] / _Car[9], Act1B_Darma_DuringDOC01[1],
        Act1B_Photo_Longsor[1], Act1B_Photo_Gerbang[1], Act1B_DOC01_Complete[1],
        Act1B_Darma_AfterDOC01[1..3], Act1B_Darma_GoBuLastri_Repeat[1])
     - Act 1C revised lines (NPC_BuLastri[3,6], Act1C_Darma_SQ04_Intro[5,7,8],
       Act1C_Darma_SQ04_Done[5..8])
  2. Batch 2 (act1d_voice_atlas*.wav — 105 clips from build_act1d_voice_atlas.py,
     sorted with Main NPC Cutscenes FIRST before thoughts/flash/weeds)
  3. Batch 3 (extra_missing_voice_atlas.wav — 27 clips):
     - Act 1B ambient unvoiced small-talk lines (13 clips)
     - Prolog vehicle & repeat unvoiced lines (7 clips)
     - World barriers (Barrier_CemeteryClosedAfterSQ03[1], Barrier_RiverDam_Gate[1] — 2 clips)
     - Act 3B.5 Goa Sela live entry lines (5 clips)

All clips are cached individually on disk (resumable), packed to 24kHz 16-bit mono WAV
(<= 17 MB per part), uploaded directly to Group 927479567 via upload_roblox_group_asset.py,
and recorded into build/audio/missing_tts_upload_manifest.json for 1-click DialogueData wiring.
"""

from __future__ import annotations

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
import build_act1d_voice_atlas as act1d_mod  # noqa: E402

MODEL_ID = "gemini-3.8-flash-lite-tts"
PER_KEY_COOLDOWN_SEC = 16.0
PAD_SECONDS = 0.60

REV2_CLIPS_DIR = ROOT_DIR / "build" / "audio" / "missing_rev2_clips"
ACT1D_CLIPS_DIR = ROOT_DIR / "build" / "audio" / "act1d_clips"
EXTRA_CLIPS_DIR = ROOT_DIR / "build" / "audio" / "extra_missing_clips"
UPLOAD_MANIFEST_PATH = ROOT_DIR / "build" / "audio" / "missing_tts_upload_manifest.json"

SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male journalist from the city, natural grounded Indonesian voice, clear diction",
    },
    "KangDarma": {
        "voice": "Rami",
        "persona": "34-year-old Central Javanese village motorcycle mechanic, warm approachable grounded male voice, natural casual Central Javanese Indonesian accent",
    },
    "BuLastri": {
        "voice": "Kore",
        "persona": "32-year-old grieving Central Javanese mother, unmistakably feminine heartfelt tired soft woman voice, natural subtle rural Central Javanese Indonesian accent",
    },
    "BuSari": {
        "voice": "Aoede",
        "persona": "45-year-old Central Javanese village warung owner woman, unmistakably feminine warm motherly welcoming voice, natural casual Central Javanese Indonesian accent",
    },
    "BuNarti": {
        "voice": "Aoede",
        "persona": "36-year-old friendly Central Javanese village mother, unmistakably feminine warm neighborly woman voice, natural casual Central Javanese Indonesian accent",
    },
    "BuWati": {
        "voice": "Leda",
        "persona": "42-year-old Central Javanese housewife, unmistakably feminine brisk slightly hurried neighborly woman voice, natural casual Central Javanese Indonesian accent",
    },
    "PenjagaRonda": {
        "voice": "Daro",
        "persona": "42-year-old Central Javanese village watchman, firm alert grounded slightly gruff male voice, rural Central Javanese Indonesian accent",
    },
    "MbahKarto": {
        "voice": "Bodi",
        "persona": "74-year-old elderly Central Javanese musholla caretaker, gentle frail warm aged male voice, slow calm pace, rural Javanese accent",
    },
    "MbahWiro": {
        "voice": "Bodi",
        "persona": "78-year-old stern guarded Central Javanese village elder, deeper gravelly quiet weighty aged male voice, very slow measured delivery",
    },
    "PakGito": {
        "voice": "Bodi",
        "persona": "50-year-old Central Javanese rural rice farmer, grounded slightly weathered warm male voice, calm rural Central Javanese Indonesian accent",
    },
    "PakLurah": {
        "voice": "Arlo",
        "persona": "52-year-old composed formal Central Javanese village chief, calm authoritative bureaucratic male voice, restrained and subtly cold",
    },
    "PakWarsito": {
        "voice": "Arlo",
        "persona": "45-year-old Central Javanese rural forest watch-post guard, earthy warm slightly gruff honest male voice, natural Central Javanese accent",
    },
    "MasBagus": {
        "voice": "Arlo",
        "persona": "32-year-old Indonesian timber truck driver from the sub-district town, steady blunt practical male voice, casual Indonesian accent",
    },
    "KangYanto": {
        "voice": "Rami",
        "persona": "36-year-old practical Central Javanese village man, relaxed casual male voice, natural rural Central Javanese Indonesian accent",
    },
    "Dimas": {
        "voice": "Koda",
        "persona": "9-year-old energetic Indonesian village boy, bright youthful cheeky child voice",
    },
    "Ghost": {
        "voice": "Arlo",
        "persona": "eerie supernatural Indonesian dark spirit, deep hollow breathy raspy whisper with crystal-clear Indonesian articulation",
    },
}

# ==============================================================================
# BATCH 1 — Act 1A, Act 1B (incl. DOC-01 -> Mas Darma -> Bu Lastri RT 02 No. 05) & Act 1C
# ==============================================================================
BATCH1_ACT1ABC_LINES: list[tuple[str, str, str, str, list[tuple[str, int]]]] = [
    # --- Act 1A (3 revised Mas Darma intro lines) ---
    (
        "A1A_Intro_02",
        "KangDarma",
        "warm relieved friendly village mechanic checking on a guest who just woke from fever",
        "Syukurlah. Dari semalam sampai siang tadi badan Mas panas dingin.",
        [("Act1_KangDarma_Intro", 2)],
    ),
    (
        "A1A_Intro_05",
        "KangDarma",
        "calm caring steady Central Javanese explanation, unhurried pace",
        "Kemarin menjelang maghrib saya menemukan Mas pingsan di mulut terowongan, jadi langsung saya bawa ke sini. Hampir seharian Mas tidak sadar.",
        [("Act1_KangDarma_Intro", 5)],
    ),
    (
        "A1A_Intro_09",
        "KangDarma",
        "reassuring warm neighborly tone, calm unhurried transition",
        "Sudah, tidak usah dipikirkan berat dulu. Biar saya ceritakan sekilas tentang Desa Jagad Liya ini sebelum kita keluar ke bengkel.",
        [("Act1_KangDarma_Intro", 9)],
    ),
    # --- Act 1B (10 lines: escort + DOC-01 return to Darma + Bu Lastri RT 02 No. 05) ---
    (
        "A1B_Walk2_01",
        "Raka",
        "curious calm conversational question while walking outdoors",
        "Selain terowongan barat, apa tidak ada jalan keluar lain?",
        [("Act1B_Escort_Walk_2", 1)],
    ),
    (
        "A1B_Darma_B17_09",
        "KangDarma",
        "low reassuring helpful mechanic agreeing with Raka's plan and asking him to return after photos",
        "Nah, itu lebih aman, Mas Raka. Habis ambil foto-fotonya, balik ke bengkel sini sebentar ya, nanti saya tunjukkan arah rumah Bu Lastri.",
        [("NPC_KangDarma", 9), ("NPC_KangDarma_Car", 9)],
    ),
    (
        "A1B_Darma_DuringDOC01",
        "KangDarma",
        "warm relaxed helpful directions in front of his workshop",
        "Mumpung cahayanya masih terang, Mas Raka. Gerbang sama terowongan barat lurus dari bengkel sini, warga biasanya ngumpul di dekat warung Bu Sari.",
        [("Act1B_Darma_DuringDOC01", 1)],
    ),
    (
        "A1B_Photo_Longsor",
        "Raka",
        "quiet observant internal monologue after photographing a landslide",
        "Masuk. Tebing terowongan barat benar-benar ketutup total, nggak mungkin keluar lewat sini sebelum dibersihkan.",
        [("Act1B_Photo_Longsor", 1)],
    ),
    (
        "A1B_Photo_Gerbang",
        "Raka",
        "quiet reflective internal monologue contrasting calm afternoon village gate with yesterday's warnings",
        "Gerbang Desa Jagad Liya... kalau dilihat sore begini, tenang sekali. Beda jauh sama peringatan orang-orang di jalan kemarin.",
        [("Act1B_Photo_Gerbang", 1)],
    ),
    (
        "A1B_DOC01_Complete",
        "Raka",
        "calm purposeful internal monologue after completing 5 village opening photos",
        "Foto pembukanya sudah cukup. Aku balik ke bengkel Mas Darma dulu untuk tanya alamat rumah Bu Lastri.",
        [("Act1B_DOC01_Complete", 1)],
    ),
    (
        "A1B_AfterDOC01_01",
        "Raka",
        "polite calm low-voiced question returning to Mas Darma at the workshop",
        "Fotonya sudah dapat semua, Mas Darma. Kalau rumah Bu Lastri tadi di sebelah mana ya?",
        [("Act1B_Darma_AfterDOC01", 1)],
    ),
    (
        "A1B_AfterDOC01_02",
        "KangDarma",
        "quiet helpful neighborly guidance giving exact RT address and landmark route",
        "Masih satu RT sini kok, Mas, di RT 02 nomor 05. Ikutin aja jalan lewat rumah saya atau warung Bu Sari sampai rumah limasan di ujung.",
        [("Act1B_Darma_AfterDOC01", 2)],
    ),
    (
        "A1B_AfterDOC01_03",
        "KangDarma",
        "gentle empathetic hushed reminder before Raka visits a grieving mother",
        "Ketuk aja pelan-pelan pintunya ya, Mas Raka. Beliau masih syok berat, jarang mau bukain pintu buat orang baru.",
        [("Act1B_Darma_AfterDOC01", 3)],
    ),
    (
        "A1B_GoBuLastri_Rep",
        "KangDarma",
        "quiet helpful reminder of Bu Lastri's RT 02 No. 05 address",
        "Rumah Bu Lastri di RT 02 nomor 05, rumah limasan di ujung jalan lewat warung Bu Sari ya, Mas. Ketuk aja pelan-pelan.",
        [("Act1B_Darma_GoBuLastri_Repeat", 1)],
    ),
    # --- Act 1C (9 revised lines) ---
    (
        "A1C_BuLastri_03",
        "Raka",
        "gentle respectful empathetic young journalist speaking softly to a grieving mother at her front door",
        "Saya wartawan dari kota. Maaf mengganggu sore-sore, Bu. Saya hanya mau mendengar sedikit soal putri Ibu.",
        [("NPC_BuLastri", 3)],
    ),
    (
        "A1C_BuLastri_06",
        "Raka",
        "sincere gentle reassuring tone asking a careful follow-up question",
        "Iya, Bu. Saya tidak akan langsung percaya laporan itu. Belakangan ini Laras sering main ke mana?",
        [("NPC_BuLastri", 6)],
    ),
    (
        "A1C_SQ04_Intro_05",
        "KangDarma",
        "warm practical village mechanic explaining where he left his wrench and spare fuses",
        "Kunci inggris dan dua sekring cadangan saya titip di rumah kayu samping bengkel, Mas. Yang punya sedang ke ladang.",
        [("Act1C_Darma_SQ04_Intro", 5)],
    ),
    (
        "A1C_SQ04_Intro_07",
        "KangDarma",
        "relaxed practical neighborly instruction, unhurried cadence",
        "Tidak dikunci, Mas. Pemiliknya juga minta palang pintu dapurnya dilepas. Kalau sempat, tolong dilepas dari dalam, ya.",
        [("Act1C_Darma_SQ04_Intro", 7)],
    ),
    (
        "A1C_SQ04_Intro_08",
        "KangDarma",
        "warm friendly helpful mechanic offering a spare bandage once the workshop light is back on",
        "Biar enak potong jalan ke arah sekolah sama jalan utama. Nanti kalau lampunya sudah nyala saya kasih perban cadangan.",
        [("Act1C_Darma_SQ04_Intro", 8)],
    ),
    (
        "A1C_SQ04_Done_05",
        "KangDarma",
        "warm caring neighborly realization noticing Raka hasn't eaten all day",
        "Ngomong-ngomong, dari bangun tadi Mas belum makan sama sekali lho.",
        [("Act1C_Darma_SQ04_Done", 5)],
    ),
    (
        "A1C_SQ04_Done_06",
        "Raka",
        "mildly tired natural human realization after a busy afternoon",
        "Iya juga ya, Mas. Perut baru kerasa kosong sekarang.",
        [("Act1C_Darma_SQ04_Done", 6)],
    ),
    (
        "A1C_SQ04_Done_07",
        "KangDarma",
        "calm natural suggestion pointing Raka toward Bu Sari's warung along the former school route",
        "Mampir dulu ke warung Bu Sari, Mas. Sebelum sekolah ditutup, anak-anak biasa pulang lewat situ.",
        [("Act1C_Darma_SQ04_Done", 7)],
    ),
    (
        "A1C_SQ04_Done_08",
        "KangDarma",
        "low thoughtful quiet suggestion, grounded subtext",
        "Siapa tahu Bu Sari sempat lihat siapa aja yang lewat sore waktu Laras hilang.",
        [("Act1C_Darma_SQ04_Done", 8)],
    ),
]

# ==============================================================================
# BATCH 3 — Remaining Ambient Villagers, Prolog Helpers, Barriers & Goa Sela
# ==============================================================================
BATCH3_EXTRA_LINES: list[tuple[str, str, str, str, list[tuple[str, int]]]] = [
    # --- Act 1B Ambient Villagers (13 clips) ---
    (
        "Ex_Amb_MasBagus_03",
        "MasBagus",
        "blunt practical slightly frustrated timber truck driver stuck by the landslide",
        "Bukan, saya Bagus, sopir narik kayu dari kecamatan. Harusnya pagi tadi udah balik keluar, eh terowongan barat malah ketutup longsor.",
        [("Ambient_MasBagus", 3)],
    ),
    (
        "Ex_Amb_PakGito_04",
        "PakGito",
        "calm relieved rural rice farmer chatting after heavy rain",
        "Hujan semalam deras sekali, untung petak bawah tidak kebanjiran.",
        [("Ambient_PakGito", 4)],
    ),
    (
        "Ex_Amb_PakGito_Rep",
        "PakGito",
        "calm slightly tired friendly farmer resting on a bench",
        "Numpang duduk bentar dulu, Mas, lumayan pegal habis dari sawah.",
        [("Ambient_PakGito_Repeat", 1)],
    ),
    (
        "Ex_Amb_BuNarti_Rep",
        "BuNarti",
        "warm hospitable smiling neighborly village woman",
        "Udah sempat mampir ke warung Bu Sari, Mas? Pisang gorengnya enak kalau masih hangat.",
        [("Ambient_BuNarti_Repeat", 1)],
    ),
    (
        "Ex_Amb_BuWati_03",
        "BuWati",
        "polite slightly hurried friendly housewife",
        "Saya Wati, Mas, rumah di ujung gang utara. Duluan ya.",
        [("Ambient_BuWati", 3)],
    ),
    (
        "Ex_Amb_BuWati_Rep",
        "BuWati",
        "polite brisk casual passing remark",
        "Duluan ya, Mas, jemuran di belakang belum diangkat semua.",
        [("Ambient_BuWati_Repeat", 1)],
    ),
    (
        "Ex_Amb_Yanto_01",
        "KangYanto",
        "casual polite mildly curious village man",
        "Eh, sore, Mas. Baru lihat wajahnya di gang ini... main ke tempat saudara?",
        [("Ambient_KangYanto", 1)],
    ),
    (
        "Ex_Amb_Yanto_02",
        "Raka",
        "polite friendly calm young journalist",
        "Sore, Mas. Bukan, saya Raka, baru mampir kemarin sore. Mas lagi sibuk apa nih?",
        [("Ambient_KangYanto", 2)],
    ),
    (
        "Ex_Amb_Yanto_03",
        "KangYanto",
        "relaxed welcoming practical village man",
        "Oh, salam kenal, Mas Raka. Saya Yanto, biasa bantu urus saluran air. Ini lagi ngecek selokan habis hujan semalam.",
        [("Ambient_KangYanto", 3)],
    ),
    (
        "Ex_Amb_Yanto_04",
        "Raka",
        "casual observant polite question",
        "Pantas masih agak menggenang ya. Kalau jalan ke sawah selatan sebelah sana masih bisa dilewati?",
        [("Ambient_KangYanto", 4)],
    ),
    (
        "Ex_Amb_Yanto_05",
        "KangYanto",
        "helpful mildly cautious neighborly tone",
        "Wah, jangan dulu, Mas Raka. Pagarnya masih ditutup, pematangnya licin banget habis hujan. Tunggu agak kering besok aja.",
        [("Ambient_KangYanto", 5)],
    ),
    (
        "Ex_Amb_Karto_03",
        "MbahKarto",
        "gentle serene slow elderly caretaker voice",
        "Alhamdulillah, Nak. Panggil saja Mbah Karto. Habis hujan begini, halaman musholla jadi sejuk sekali buat duduk-duduk.",
        [("Ambient_MbahKarto", 3)],
    ),
    (
        "Ex_Amb_Karto_Rep",
        "MbahKarto",
        "gentle warm unhurried elderly voice",
        "Monggo duduk dulu kalau capek jalan, Nak. Anginnya lagi enak sore ini.",
        [("Ambient_MbahKarto_Repeat", 1)],
    ),
    # --- World Barriers (2 clips) ---
    (
        "Ex_Bar_CemeteryClosed",
        "Raka",
        "quiet matter-of-fact internal monologue examining a padlocked cemetery gate",
        "Gerbang makamnya sudah digembok lagi oleh Mbah Wiro.",
        [("Barrier_CemeteryClosedAfterSQ03", 1)],
    ),
    (
        "Ex_Bar_RiverDamGate",
        "Raka",
        "quiet unsettled internal monologue examining a rusted spiked iron dam gate",
        "Pintu besi bendungannya berkarat parah, digembok rapat, dan atasnya penuh tombak. Jelas jalur pintu air ini sengaja ditutup.",
        [("Barrier_RiverDam_Gate", 1)],
    ),
    # --- Prolog Live Unvoiced Helpers (7 clips covering 8 lines) ---
    (
        "Ex_Prolog_Warsito_Rep",
        "PakWarsito",
        "earthy serious cautious forest guard reminder",
        "Bensinnya ada di dalam gubuk jalan sebelah timur sana, Mas. Ingat pesan saya, jangan berhenti di tengah terowongan.",
        [("NPC_PakWarsito_Repeat", 1)],
    ),
    (
        "Ex_Prolog_EngineStarted",
        "Raka",
        "relieved urgent quiet thought after kick-starting his motorcycle in heavy fog",
        "Akhirnya nyala juga... cepat masuk ke terowongan sebelum kabutnya makin tebal.",
        [("Prolog_EngineStarted", 1)],
    ),
    (
        "Ex_Prolog_Kedip_01",
        "Raka",
        "uneasy quiet thought riding through heavy rain as motorcycle headlight flickers",
        "Hujannya makin deras... lampu motorku juga mulai kedip-kedip.",
        [("Prolog_MotorKedip", 1)],
    ),
    (
        "Ex_Prolog_Kedip_Car_01",
        "Raka",
        "uneasy quiet thought driving through heavy rain as car headlights flicker",
        "Hujannya makin deras... lampu mobilku juga mulai kedip-kedip.",
        [("Prolog_MotorKedip_Car", 1)],
    ),
    (
        "Ex_Prolog_Kedip_02",
        "Raka",
        "relieved cautious thought spotting a dim warung light ahead in the rain",
        "Di depan ada cahaya warung. Lebih baik menepi dulu sebentar.",
        [("Prolog_MotorKedip", 2), ("Prolog_MotorKedip_Car", 2)],
    ),
    (
        "Ex_Moto_Headlight",
        "Raka",
        "quiet practical internal thought riding on a dark road",
        "Gelap banget jalannya... mending nyalain lampu depan dulu pakai tombol L.",
        [("Moto_HeadlightAtNight", 1)],
    ),
    (
        "Ex_Moto_Rain",
        "Raka",
        "cautious quiet internal thought riding as rain blurs visibility",
        "Hujan turun pas di jalan... pandangan mulai buram, harus pelan-pelan.",
        [("Moto_RideInRain", 1)],
    ),
    (
        "Ex_Moto_Storm",
        "Raka",
        "tense cautious internal thought riding in a heavy storm",
        "Badainya makin kencang! Jalanan licin banget, lebih aman cari tempat berteduh dulu.",
        [("Moto_RideInStorm", 1)],
    ),
    # --- Act 3B.5 Goa Sela Live Entry (5 clips) ---
    (
        "Ex_Goa_Trance_01",
        "Raka",
        "dazed hushed uneasy whisper drawn toward a voice inside a dark cave",
        "Suara itu lagi... dari dalam sana...",
        [("GoaSela_HypnoticTrance", 1)],
    ),
    (
        "Ex_Goa_Trance_02",
        "Ghost",
        "very slow hypnotic chilling deep breathy raspy whisper beckoning from deep underground",
        "...Sini... turun lebih dalam...",
        [("GoaSela_HypnoticTrance", 2)],
    ),
    (
        "Ex_Goa_Wake_01",
        "Raka",
        "startled breathless shaken whisper snapping out of a trance inside a cave",
        "Hah...?! Kapan aku sudah masuk sejauh ini...?",
        [("GoaSela_WakeCollapsedExit", 1)],
    ),
    (
        "Ex_Goa_Wake_02",
        "Raka",
        "tense quiet dread realizing the cave entrance behind him has collapsed shut",
        "Celahnya runtuh tertutup batu... nggak ada jalan balik.",
        [("GoaSela_WakeCollapsedExit", 2)],
    ),
    (
        "Ex_Goa_InspectExit",
        "Raka",
        "grim quiet internal thought examining collapsed limestone and timber blocking the cave exit",
        "Batu kapur dan balok tuanya ambruk menutup celah. Harus terus ke dalam.",
        [("GoaSela_InspectCollapsedExit", 1)],
    ),
]


class DirectV1BetaKeyPool:
    """Fast round-robin Gemini v1beta KeyPool (zero wasted Vertex 403 retries)."""

    def __init__(self, keys: list[str]):
        self.keys = keys
        self.clients = [
            genai.Client(api_key=k, http_options=types.HttpOptions(api_version="v1beta"))
            for k in keys
        ]
        self.exhausted = [False] * len(keys)
        self.last_used = [0.0] * len(keys)
        self.cursor = 0

    def active_count(self) -> int:
        return sum(1 for ex in self.exhausted if not ex)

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
            wait = (
                max(0.0, PER_KEY_COOLDOWN_SEC - (now - self.last_used[idx]))
                if self.last_used[idx] > 0
                else 0.0
            )
            if wait < best_wait:
                best_wait = wait
                best_i = idx
        if best_wait > 0:
            time.sleep(best_wait)
        self.cursor = (best_i + 1) % len(self.clients)
        self.last_used[best_i] = time.monotonic()
        return best_i, self.clients[best_i]

    def mark_exhausted(self, idx: int) -> None:
        self.exhausted[idx] = True


def synthesize_one(
    pool: DirectV1BetaKeyPool,
    clip_id: str,
    speaker: str,
    delivery: str,
    text: str,
    out_path: Path,
) -> None:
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
    last_err: Exception | None = None
    for attempt in range(1, 12):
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
                        rate = base_tts.parse_rate(p0.inline_data.mime_type)
            if pcm:
                break
        except Exception as err:
            last_err = err
            msg = str(err)
            if "PerDay" in msg or ("quota" in msg.lower() and "day" in msg.lower()):
                pool.mark_exhausted(idx)
                print(f"  [QUOTA] Key #{idx + 1} hit PerDay limit ({pool.active_count()} left)", flush=True)
                continue
            if any(c in msg for c in ("401", "403", "404", "API_KEY_INVALID", "PERMISSION_DENIED")):
                pool.mark_exhausted(idx)
                print(f"  [INVALID] Key #{idx + 1} unusable ({pool.active_count()} left)", flush=True)
                continue
            m = re.search(r"retry in (\d+(?:\.\d+)?)s", msg)
            wait_s = int(float(m.group(1))) + 2 if m else min(25, 5 * attempt)
            print(f"  [RETRY] {clip_id} key #{idx + 1} attempt {attempt} wait {wait_s}s: {msg[:90]}", flush=True)
            time.sleep(wait_s)
    else:
        raise RuntimeError(f"Failed {clip_id}: {last_err}")

    base_tts.write_pcm_wav(out_path, bytes(pcm), rate)
    dur = (len(pcm) / 2) / rate
    print(f"  OK [{speaker:12s}/{voice_name:5s}] {clip_id:24s} ({dur:.2f}s)", flush=True)


def generate_batch(
    batch_name: str,
    lines: list[tuple[str, str, str, str, list[tuple[str, int]]]],
    clips_dir: Path,
    pool: DirectV1BetaKeyPool,
) -> bool:
    """Generates all uncached clips in `lines`. Returns False if daily quota exhausted."""
    clips_dir.mkdir(parents=True, exist_ok=True)
    total = len(lines)
    print(f"\n=== {batch_name} ({total} clips -> {clips_dir.name}) ===", flush=True)
    for i, (cid, spk, style, text, _refs) in enumerate(lines, 1):
        out = clips_dir / f"{cid}.wav"
        if out.exists() and out.stat().st_size > 2000:
            try:
                pcm, rate = base_tts.read_pcm_wav(out)
                if (len(pcm) / 2) / rate > 0.25:
                    continue
            except Exception:
                pass
        if pool.active_count() == 0:
            print(f"  [STOP] 0 active keys remaining before {cid}.", flush=True)
            return False
        print(f"[{i}/{total}] {cid}...", flush=True)
        try:
            synthesize_one(pool, cid, spk, style, text, out)
        except Exception as exc:
            print(f"  [HALT] {batch_name} stopped at {cid}: {exc}", flush=True)
            return False
    return True


def pack_atlas_parts(
    base_stem: str,
    lines: list[tuple[str, str, str, str, list[tuple[str, int]]]],
    clips_dir: Path,
    max_part_bytes: int = 17 * 1024 * 1024,
) -> list[tuple[Path, Path]]:
    ready: list[tuple[str, str, str, list[tuple[str, int]], Path]] = []
    for cid, spk, _st, text, refs in lines:
        p = clips_dir / f"{cid}.wav"
        if p.exists() and p.stat().st_size > 2000:
            ready.append((cid, spk, text, refs, p))
    if not ready:
        return []

    atlas_rate = 24000
    pad_bytes = b"\x00\x00" * int(atlas_rate * PAD_SECONDS)
    parts: list[tuple[bytearray, dict[str, Any]]] = []
    cur_pcm = bytearray(pad_bytes)
    cur_clips: dict[str, Any] = {}
    cur_sec = PAD_SECONDS

    for cid, spk, text, refs, wav_path in ready:
        pcm, rate = base_tts.read_pcm_wav(wav_path)
        assert rate == atlas_rate, f"Unexpected rate {rate} on {cid}"
        trimmed = base_tts.trim_silence(pcm, rate)
        if cur_clips and (len(cur_pcm) + len(trimmed) + len(pad_bytes)) > max_part_bytes:
            parts.append((cur_pcm, cur_clips))
            cur_pcm = bytearray(pad_bytes)
            cur_clips = {}
            cur_sec = PAD_SECONDS
        dur = round((len(trimmed) / 2) / rate, 3)
        start_t = round(cur_sec, 3)
        end_t = round(cur_sec + dur, 3)
        cur_clips[cid] = {
            "speaker": spk,
            "voice": SPEAKER_PROFILES[spk]["voice"],
            "start": start_t,
            "end": end_t,
            "duration": dur,
            "text": text,
            "refs": [[seq, ln] for seq, ln in refs],
        }
        cur_pcm.extend(trimmed)
        cur_pcm.extend(pad_bytes)
        cur_sec += dur + PAD_SECONDS
    if cur_clips:
        parts.append((cur_pcm, cur_clips))

    outputs: list[tuple[Path, Path]] = []
    for idx, (pcm_buf, clips_map) in enumerate(parts):
        suffix = "" if len(parts) == 1 else f"_part{idx + 1}"
        wav_out = ROOT_DIR / "build" / "audio" / f"{base_stem}{suffix}.wav"
        json_out = ROOT_DIR / "build" / "audio" / f"{base_stem}{suffix}.json"
        base_tts.write_pcm_wav(wav_out, bytes(pcm_buf), atlas_rate)
        total_dur = round((len(pcm_buf) / 2) / atlas_rate, 3)
        manifest = {
            "atlasWav": str(wav_out.relative_to(ROOT_DIR)).replace("\\", "/"),
            "sampleRate": atlas_rate,
            "padSeconds": PAD_SECONDS,
            "clipCount": len(clips_map),
            "totalDurationSec": total_dur,
            "sizeBytes": wav_out.stat().st_size,
            "clips": clips_map,
        }
        json_out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        print(
            f"PACKED {wav_out.name}: {len(clips_map)} clips, {total_dur:.2f}s, "
            f"{wav_out.stat().st_size / (1024 * 1024):.2f} MB",
            flush=True,
        )
        outputs.append((wav_out, json_out))
    return outputs


def upload_wav_to_group(wav_path: Path, display_name: str, desc: str) -> dict[str, Any]:
    cmd = [
        sys.executable,
        str(ROOT_DIR / "scripts" / "upload_roblox_group_asset.py"),
        "upload",
        str(wav_path),
        "--type",
        "Audio",
        "--name",
        display_name,
        "--desc",
        desc,
    ]
    print(f"UPLOADING {wav_path.name} as '{display_name}' to Group 927479567...", flush=True)
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Upload failed for {wav_path.name}: {proc.stderr or proc.stdout}")
    info = json.loads(proc.stdout.strip())
    print(f"  UPLOADED {wav_path.name} -> rbxassetid://{info['assetId']} (mod={info.get('moderationState')})", flush=True)
    return info


def sort_act1d_main_first(
    lines: list[tuple[str, str, str, str, list[tuple[str, int]]]]
) -> list[tuple[str, str, str, str, list[tuple[str, int]]]]:
    """Orders main NPC cutscene lines before optional thoughts/weeds/flash reactions."""

    def priority(item: tuple[str, str, str, str, list[tuple[str, int]]]) -> tuple[int, str]:
        cid, _spk, _st, _txt, refs = item
        seq0 = refs[0][0] if refs else ""
        if seq0.startswith("NPC_") or any(
            k in seq0
            for k in (
                "_BuSari_",
                "_PakSlamet_",
                "_MbahWiro_",
                "_MbahKarto_",
                "_PakLurah_",
                "NeedReturnBroom",
            )
        ):
            return (0, cid)
        if "_Photo_" in seq0 or "DOC02_Complete" in seq0 or "DuskComplete" in seq0 or "AfterWiroLie" in seq0:
            return (1, cid)
        if "_Weed_" in seq0 or "EmptyPit" in seq0 or "_Inspect_" in seq0:
            return (2, cid)
        return (3, cid)

    return sorted(lines, key=priority)


def save_upload_manifest(entries: list[dict[str, Any]]) -> None:
    line_map: dict[str, dict[str, Any]] = {}
    for entry in entries:
        aid = f"rbxassetid://{entry['assetId']}"
        atlas_json = Path(ROOT_DIR / entry["jsonPath"])
        data = json.loads(atlas_json.read_text(encoding="utf-8"))
        for cid, cinfo in data["clips"].items():
            for seq_id, line_idx in cinfo["refs"]:
                line_map[f"{seq_id}:{line_idx}"] = {
                    "sequenceId": seq_id,
                    "lineIndex": line_idx,
                    "clipId": cid,
                    "speaker": cinfo["speaker"],
                    "soundId": aid,
                    "soundStart": cinfo["start"],
                    "soundDuration": cinfo["duration"],
                    "text": cinfo["text"],
                }
    payload = {
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "atlases": entries,
        "totalMappedLines": len(line_map),
        "lines": line_map,
    }
    UPLOAD_MANIFEST_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"SAVED {UPLOAD_MANIFEST_PATH.name} ({len(entries)} atlases, {len(line_map)} dialogue lines mapped)", flush=True)


def main() -> None:
    keys = base_tts.load_api_keys()
    print(f"Loaded {len(keys)} Gemini API keys from .env.", flush=True)
    pool = DirectV1BetaKeyPool(keys)

    uploaded_entries: list[dict[str, Any]] = []
    if UPLOAD_MANIFEST_PATH.exists():
        try:
            prev = json.loads(UPLOAD_MANIFEST_PATH.read_text(encoding="utf-8"))
            uploaded_entries = prev.get("atlases", [])
        except Exception:
            uploaded_entries = []

    already_uploaded_stems = {e.get("wavName"): e for e in uploaded_entries}

    def process_and_upload(
        batch_label: str,
        stem: str,
        display_prefix: str,
        lines: list[tuple[str, str, str, str, list[tuple[str, int]]]],
        clips_dir: Path,
    ) -> bool:
        ok = generate_batch(batch_label, lines, clips_dir, pool)
        packed = pack_atlas_parts(stem, lines, clips_dir)
        if len(packed) > 1:
            stale_single = f"{stem}.wav"
            uploaded_entries[:] = [e for e in uploaded_entries if e.get("wavName") != stale_single]
            already_uploaded_stems.pop(stale_single, None)
        for p_idx, (wav_p, json_p) in enumerate(packed, 1):
            manifest_data = json.loads(json_p.read_text(encoding="utf-8"))
            prev_e = already_uploaded_stems.get(wav_p.name)
            if prev_e and prev_e.get("clipCount") == manifest_data["clipCount"]:
                print(f"  SKIP RE-UPLOAD {wav_p.name} (already rbxassetid://{prev_e['assetId']} with {prev_e['clipCount']} clips)", flush=True)
                continue
            disp = display_prefix if len(packed) == 1 else f"{display_prefix}_P{p_idx}"
            up = upload_wav_to_group(
                wav_p,
                disp,
                f"Desa Jagad Liya (1996) {batch_label} ({manifest_data['clipCount']} clips)",
            )
            entry = {
                "batch": batch_label,
                "wavName": wav_p.name,
                "wavPath": str(wav_p.relative_to(ROOT_DIR)).replace("\\", "/"),
                "jsonPath": str(json_p.relative_to(ROOT_DIR)).replace("\\", "/"),
                "clipCount": manifest_data["clipCount"],
                "totalDurationSec": manifest_data["totalDurationSec"],
                "assetId": up["assetId"],
                "displayName": disp,
                "moderationState": up.get("moderationState"),
            }
            uploaded_entries[:] = [e for e in uploaded_entries if e.get("wavName") != wav_p.name]
            uploaded_entries.append(entry)
            already_uploaded_stems[wav_p.name] = entry
            save_upload_manifest(uploaded_entries)
        return ok

    # 1. Batch 1: Main Story Act 1A, 1B (+ DOC-01 return & RT 02 No. 05), 1C
    b1_ok = process_and_upload(
        "Batch 1 (Act 1A-1C Main Story & DOC-01 Return)",
        "act1abc_rev2_voice_atlas",
        "DJL1996_Act1ABC_Rev2_VoiceAtlas",
        BATCH1_ACT1ABC_LINES,
        REV2_CLIPS_DIR,
    )

    # 2. Batch 2: Act 1D (105 clips, main NPC dialogues first)
    act1d_sorted = sort_act1d_main_first(act1d_mod.ACT1D_LINES)
    b2_ok = False
    if b1_ok or pool.active_count() > 0:
        b2_ok = process_and_upload(
            "Batch 2 (Act 1D Full Village Tour)",
            "act1d_voice_atlas",
            "DJL1996_Act1D_VoiceAtlas",
            act1d_sorted,
            ACT1D_CLIPS_DIR,
        )

    # 3. Batch 3: Ambient Villagers, Prolog Helpers, Barriers & Goa Sela
    if b2_ok or pool.active_count() > 0:
        process_and_upload(
            "Batch 3 (Ambient, Prolog Helpers, Barriers & Goa Sela)",
            "extra_missing_voice_atlas",
            "DJL1996_ExtraMissing_VoiceAtlas",
            BATCH3_EXTRA_LINES,
            EXTRA_CLIPS_DIR,
        )

    # Poll moderation status briefly for all newly uploaded atlases
    print("\n=== Checking Moderation Status of Uploaded Atlases ===", flush=True)
    for e in uploaded_entries:
        proc = subprocess.run(
            [
                sys.executable,
                str(ROOT_DIR / "scripts" / "upload_roblox_group_asset.py"),
                "status",
                str(e["assetId"]),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            st = json.loads(proc.stdout.strip())
            e["moderationState"] = st.get("moderationState")
            print(f"  {e['wavName']} (rbxassetid://{e['assetId']}): {e['moderationState']}", flush=True)
    save_upload_manifest(uploaded_entries)
    print("\nALL DONE.", flush=True)


if __name__ == "__main__":
    main()
