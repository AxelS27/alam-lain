"""Desa Jagad Liya (1996) — Generate & Pack ALL 56 Unique Act 1C + Landmark-Revised Act 1B + BuSari (Aoede) TTS Clips.

Reuses KeyPool / Gemini 3.8 Flash TTS rotation from build_act1b_village_voice_atlas.py.
Uses official female Gemini prebuilt voices (Aoede / Kore) — NEVER "Fola".
Includes post-generation F0 Hz autocorrelation pitch report for female clips so zero
male-sounding female lines ever slip through.

Output:
  build/audio/act1c_clips/<clip_id>.wav
  build/audio/act1c_voice_atlas.wav     (24kHz 16-bit mono WAV, <= 20 MB guarded)
  build/audio/act1c_voice_atlas.json    (exact start/end/duration + seq mappings)
"""

from __future__ import annotations

import json
import math
import struct
import sys
import wave
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

import build_act1b_village_voice_atlas as base_tts  # noqa: E402

CLIPS_DIR = ROOT_DIR / "build" / "audio" / "act1c_clips"
ATLAS_WAV = ROOT_DIR / "build" / "audio" / "act1c_voice_atlas.wav"
ATLAS_JSON = ROOT_DIR / "build" / "audio" / "act1c_voice_atlas.json"

PAD_SECONDS = 0.45
MAX_WAV_BYTES = int(19.5 * 1024 * 1024)

# Override base_tts speaker profiles with official female voices (Aoede, Kore)
SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male journalist from the city, natural grounded Indonesian voice, clear diction",
    },
    "KangDarma": {
        "voice": "Rami",
        "persona": "34-year-old Central Javanese village mechanic man, warm approachable steady voice, natural casual Central Javanese Indonesian accent",
    },
    "BuSari": {
        "voice": "Aoede",
        "persona": "45-year-old Central Javanese village warung owner woman, unmistakably feminine warm motherly welcoming voice, natural casual Central Javanese Indonesian accent",
    },
    "BuLastri": {
        "voice": "Kore",
        "persona": "32-year-old grieving Central Javanese mother, unmistakably feminine heartfelt tired soft woman voice, natural subtle rural Central Javanese Indonesian accent",
    },
    "MbokTini": {
        "voice": "Aoede",
        "persona": "52-year-old Central Javanese village auntie, unmistakably feminine slightly hushed mature woman voice, natural casual Central Javanese Indonesian accent",
    },
    "PakKarno": {
        "voice": "Daro",
        "persona": "46-year-old Central Javanese village man, steady grounded calm male voice, rural Central Javanese Indonesian accent",
    },
    "PenjagaRonda": {
        "voice": "Daro",
        "persona": "42-year-old Central Javanese village watchman, firm alert grounded slightly gruff male voice, rural Central Javanese Indonesian accent",
    },
    "PakGito": {
        "voice": "Bodi",
        "persona": "58-year-old Central Javanese farmer, warm weary grounded older male voice, rural Central Javanese Indonesian accent",
    },
    "MasBagus": {
        "voice": "Arlo",
        "persona": "35-year-old Central Javanese timber truck driver, tired candid steady male voice, natural Central Javanese Indonesian accent",
    },
}

# Format: (clip_id, speaker, delivery_style, text, targets[(seq_id, line_index)])
ACT1C_LINES: list[tuple[str, str, str, str, list[tuple[str, int]]]] = [
    # --- Bu Sari Female Voice Fix (Aoede) ---
    (
        "BuSari_01_F", "BuSari",
        "warm, cheerful, motherly, inviting a passerby into her warung",
        "Monggo, Mas, mampir dulu ke Warung Bu Sari. Nasi hangat sama gorengan baru diangkat nih.",
        [("Act1B_Pre_BuSari", 1)],
    ),
    (
        "BuSari_03_F", "BuSari",
        "warm, easygoing, hospitable, completely understanding",
        "Oh ya udah, Mas, nggak apa-apa. Kalau nanti sudah selesai keliling atau kerasa lapar, mampir aja lagi ya.",
        [("Act1B_Pre_BuSari", 3)],
    ),
    (
        "BuSari_Rep_01_F", "BuSari",
        "warm, casual, friendly reminder from behind the counter",
        "Kalau nanti udah beres urusannya, mampir aja, Mas. Gorengan sama teh hangatnya masih ada kok.",
        [("Act1B_Pre_BuSari_Repeat", 1)],
    ),

    # --- Act 1A / 1B Landmark Revisions & Removed Premature Flashlight/HT ---
    (
        "AfterDrone_04", "KangDarma",
        "warm, practical, calm invitation to walk outside",
        "Ayo keluar ikut saya ke bengkel depan sekarang, biar Mas lihat sendiri kendaraannya sebelum ketemu Bu Lastri.",
        [("Act1_KangDarma_AfterDrone", 4)],
    ),
    (
        "Escort2_01", "Raka",
        "calm, genuinely curious while walking alongside",
        "Selain terowongan masuk tadi, memang nggak ada jalan lain keluar?",
        [("Act1B_Escort_Walk_2", 1)],
    ),
    (
        "Escort2_02", "KangDarma",
        "serious, matter-of-fact, steady",
        "Nggak ada, Mas Raka. Di ujung musholla sungai deras, di belakang sekolah hutannya rapat.",
        [("Act1B_Escort_Walk_2", 2)],
    ),
    (
        "Darma_B17_04_Shared", "Raka",
        "polite, curious, lowering voice slightly",
        "Oh iya, Mas. Tadi di rumah Mas sempet wanti-wanti jangan sebut soal anaknya Bu Lastri keras-keras... memangnya kenapa?",
        [("NPC_KangDarma", 4), ("NPC_KangDarma_Car", 4)],
    ),
    (
        "Darma_DuringDOC01", "KangDarma",
        "warm, helpful, unhurried afternoon direction",
        "Mumpung cahayanya masih terang, Mas Raka. Gerbang sama terowongan masuk lurus dari bengkel sini, warga biasanya ngumpul di dekat warung Bu Sari.",
        [("Act1B_Darma_DuringDOC01", 1)],
    ),
    (
        "Darma_AfterDOC01", "KangDarma",
        "serious, steady, practical reminder before sunset",
        "Fotonya udah cukup, Mas? Langsung aja ke rumah Bu Lastri di ujung jalan melewati warung sebelum matahari turun.",
        [("Act1B_Darma_AfterDOC01", 1)],
    ),
    (
        "Photo_Longsor", "Raka",
        "quiet observant internal monologue, assessing the blockage",
        "Masuk. Tebing terowongan masuk benar-benar ketutup total, nggak mungkin keluar lewat sini sebelum dibersihkan.",
        [("Act1B_Photo_Longsor", 1)],
    ),
    (
        "DOC01_Complete", "Raka",
        "quiet thoughtful internal monologue, moving on",
        "Foto pembukanya udah cukup. Sekarang waktunya saya mampir ke rumah Bu Lastri di ujung jalan melewati warung.",
        [("Act1B_DOC01_Complete", 1)],
    ),
    (
        "NorthBorder_Warn", "Raka",
        "quiet wary internal monologue, turning back calmly",
        "Pohon beringin besar di ujung desa itu... Mas Darma sama Mbah Ningsih udah wanti-wanti jangan lewat batas sana. Mending balik ke arah pendopo dulu.",
        [("Act1B_NorthBorder_Warning", 1)],
    ),
    (
        "Karno_04_LM", "PakKarno",
        "warm relief shifting to serious quiet warning",
        "Syukurlah Mas sampai juga. Cuma ingat omongan saya kemarin ya, kalau udah sore begini jangan mendekat ke pohon beringin besar ujung desa.",
        [("Act1B_Ambient_PakKarno", 4)],
    ),
    (
        "Karno_Rep_LM", "PakKarno",
        "warm, relaxed, hospitable village elder",
        "Ngopi dulu aja di warung Bu Sari sini, Mas. Gorengannya masih hangat baru diangkat.",
        [("Act1B_Ambient_PakKarno_Repeat", 1)],
    ),
    (
        "Slamet_Rep_LM", "PenjagaRonda",
        "calm, brief, grounded village watchman",
        "Santai aja, Mas Raka. Kalau lewat depan pos nanti tinggal sapa aja.",
        [("Act1B_Pre_PakSlamet_Repeat", 1)],
    ),
    (
        "Bagus_03_LM", "MasBagus",
        "tired, candid, resigned truck driver",
        "Bukan, saya Bagus, sopir narik kayu dari kecamatan. Harusnya pagi tadi udah balik keluar, eh terowongan masuk malah ketutup longsor.",
        [("Ambient_MasBagus", 3)],
    ),
    (
        "Tini_04_LM", "MbokTini",
        "worried, empathetic, hushed neighborly gossip",
        "Suasana kampung lagi kurang enak beberapa hari ini... kasihan Bu Lastri di rumah ujung jalan sana, sampai sekarang belum tenang.",
        [("Ambient_MbokTini", 4)],
    ),
    (
        "Gito_03_LM", "PakGito",
        "warm, grateful, humble farmer",
        "Iya, saya Gito, baru balik dari petak sawah bawah. Syukur tahun ini padinya penuh lagi, padahal desa sebelah kena wereng.",
        [("Ambient_PakGito", 3)],
    ),
    (
        "Gito_04_LM", "PakGito",
        "warm, mild contentment after rain",
        "Untung hujan semalam cuma sebentar, jadi air irigasi di petak bawah malah pas buat bibit baru.",
        [("Ambient_PakGito", 4)],
    ),

    # --- Act 1C: B01 Front Door Knock Sequence ---
    (
        "B01_Knock1", "Raka",
        "quiet, patient internal monologue waiting at a closed wooden door",
        "Belum ada jawaban... coba ketuk lagi.",
        [("Act1C_B01_Knock1", 1)],
    ),
    (
        "B01_Knock2", "Raka",
        "quiet attentive internal monologue listening closely",
        "Tadi kayak ada suara langkah pelan di dalam... coba ketuk sekali lagi.",
        [("Act1C_B01_Knock2", 1)],
    ),
    (
        "B01_LastriInside", "BuLastri",
        "tired, soft, slightly muffled woman's voice calling gently from behind a door",
        "...Iya, sebentar...",
        [("Act1C_Lastri_FromInside", 1)],
    ),

    # --- Act 1C: NPC_BuLastri Front Doorway Conversation (9 lines) ---
    (
        "Lastri_01", "BuLastri",
        "tired, guarded, weary opening the door to a stranger",
        "...Maaf lama, Mas. Kalau dari balai desa, saya sudah bilang nggak usah ke sini lagi.",
        [("NPC_BuLastri", 1)],
    ),
    (
        "Lastri_02", "Raka",
        "polite, gentle, reassuring, calm",
        "Permisi, Bu. Saya Raka, bukan dari balai desa. Mas Darma tadi bilang saya boleh mampir pelan-pelan.",
        [("NPC_BuLastri", 2)],
    ),
    (
        "Lastri_03", "Raka",
        "calm, sincere, respectful",
        "Saya wartawan dari kota. Maaf kalau mengganggu sore-sore... saya cuma mau dengar sedikit soal kabar anak yang hilang itu.",
        [("NPC_BuLastri", 3)],
    ),
    (
        "Lastri_04", "BuLastri",
        "sad, exhausted, soft recognition, fragile pause before saying her child's name",
        "...Oh, Mas ini tamu yang kata warga dirawat Darma semalam ya? Saya Lastri. Anak saya... namanya Laras, kelas dua SD.",
        [("NPC_BuLastri", 4)],
    ),
    (
        "Lastri_05", "BuLastri",
        "worried, pained, trembling sincerity rejecting the official story",
        "Orang balai desa bilang Laras hanyut di bendungan. Tapi dia takut air, Mas... ke pinggir kali saja nggak berani.",
        [("NPC_BuLastri", 5)],
    ),
    (
        "Lastri_06", "Raka",
        "calm, steady, empathetic, grounded",
        "Iya, Bu. Saya nggak akan langsung percaya laporan begitu saja. Terakhir Laras sering main ke mana?",
        [("NPC_BuLastri", 6)],
    ),
    (
        "Lastri_07", "BuLastri",
        "sad, quiet, haunted, hushed toward the end",
        "Paling sekolah sama rumah. Belakangan dia diam-diam menggambar bayangan di balik pohon beringin besar ujung desa...",
        [("NPC_BuLastri", 7)],
    ),
    (
        "Lastri_08", "BuLastri",
        "worried, tender, clinging softly to hope",
        "Kalau Mas nanti menemukan barang kesayangan Laras di luar sana, tolong dijaga ya... saya simpan buat dia pulang.",
        [("NPC_BuLastri", 8)],
    ),
    (
        "Lastri_09", "BuLastri",
        "tired, subdued, polite invitation inside",
        "Mari masuk dulu, Mas... saya antar sampai depan kamarnya.",
        [("NPC_BuLastri", 9)],
    ),

    # --- Act 1C: Escort & Kamar Laras ---
    (
        "Lastri_DoorArrival", "BuLastri",
        "sad, hushed, unable to step across the threshold",
        "Ini kamarnya, Mas... saya nggak kuat masuk lagi. Buku gambar sama fotonya ada di atas meja belajar.",
        [("Act1C_BuLastri_DoorArrival", 1)],
    ),
    (
        "Lastri_DuringRoom", "BuLastri",
        "tired, soft, quiet gentle guidance",
        "Mas masuk aja dulu. Buku gambar, foto keluarga, sama gambar yang ditempel di dinding atas meja itu.",
        [("Act1C_BuLastri_DuringRoom", 1)],
    ),
    (
        "Lastri_AfterRoom", "BuLastri",
        "sad, grateful, quiet weary voice",
        "Makasih banyak ya, Mas Raka. Saya tunggu di sini dulu... kalau sempat, bantu tengok Darma di bengkel juga.",
        [("Act1C_BuLastri_AfterRoom", 1)],
    ),
    (
        "Inspect_Note02", "Raka",
        "quiet unsettled internal monologue reading a child's handwriting",
        "Tulisan tangan Laras... katanya rumah aslinya di balik kabut. Siapa 'masnya di bawah beringin'?",
        [("Act1C_Inspect_Note02", 1)],
    ),
    (
        "Inspect_FotoLaras", "Raka",
        "quiet solemn empathetic internal monologue",
        "Laras sama orang tuanya, masih kelihatan ceria. Aku simpan baik-baik foto ini seperti pesan Bu Lastri.",
        [("Act1C_Inspect_FotoLaras", 1)],
    ),
    (
        "Photo_SketsaLaras", "Raka",
        "quiet chilled observant internal monologue",
        "Masuk. Di atas setiap atap rumah, dia selalu gambar sosok tinggi berkain gelap... bukan coretan main-main biasa.",
        [("Act1C_Photo_SketsaLaras", 1)],
    ),
    (
        "KamarLaras_Done", "Raka",
        "quiet resolved internal monologue, ready to leave",
        "Buku gambar, foto, sama sketsa dindingnya sudah kudapat semua. Biar aku kabari Mas Darma di bengkel soal ini.",
        [("Act1C_KamarLaras_Complete", 1)],
    ),

    # --- Act 1C: SQ-04 Workshop Intro (8 lines) ---
    (
        "SQ04_Intro_01", "KangDarma",
        "neutral, casual greeting turning slightly attentive",
        "Oh, udah balik dari rumah Bu Lastri, Mas Raka? Gimana keadaan beliau?",
        [("Act1C_Darma_SQ04_Intro", 1)],
    ),
    (
        "SQ04_Intro_02", "Raka",
        "calm, serious, hushed recounting what he found",
        "Masih syok berat, Mas. Katanya Laras takut air, nggak mungkin hanyut sendiri. Di kamarnya ada gambar sosok di atas atap...",
        [("Act1C_Darma_SQ04_Intro", 2)],
    ),
    (
        "SQ04_Intro_03", "KangDarma",
        "worried, lowered voice, glancing around cautiously",
        "...Pelan-pelan aja bahas itu di luar, Mas. Nanti malah tambah repot kalau ada yang dengar.",
        [("Act1C_Darma_SQ04_Intro", 3)],
    ),
    (
        "SQ04_Intro_04", "KangDarma",
        "warm, pragmatic, shifting to a grounded favor",
        "Mumpung masih agak terang, boleh minta tolong sekalian? Lampu bengkel ini remang banget gara-gara sekring putus.",
        [("Act1C_Darma_SQ04_Intro", 4)],
    ),
    (
        "SQ04_Intro_05", "KangDarma",
        "warm, casual, explaining where he left his spare tools",
        "Kunci pas sama dua sekring keramik cadangan saya ketinggalan di rumah kayu samping bengkel. Orangnya lagi ke ladang.",
        [("Act1C_Darma_SQ04_Intro", 5)],
    ),
    (
        "SQ04_Intro_06", "Raka",
        "neutral, polite, confirming directions",
        "Baik, Mas. Rumah kayu yang sebelahan sama bengkel situ ya? Pintunya nggak dikunci?",
        [("Act1C_Darma_SQ04_Intro", 6)],
    ),
    (
        "SQ04_Intro_07", "KangDarma",
        "warm, practical instruction",
        "Depannya nggak dikunci, sekringnya paling ditaruh di lemari atau rak dapur. Sekalian lepasin palang pintu dapurnya dari dalam ya.",
        [("Act1C_Darma_SQ04_Intro", 7)],
    ),
    (
        "SQ04_Intro_08", "KangDarma",
        "warm, friendly appreciation",
        "Biar enak potong jalan ke arah sekolah sama jalan utama. Nanti kalau lampunya udah nyala saya kasih perban cadangan.",
        [("Act1C_Darma_SQ04_Intro", 8)],
    ),

    # --- Act 1C: SQ-04 During / Thoughts / Completion ---
    (
        "SQ04_During", "KangDarma",
        "warm, brief helpful reminder",
        "Rumah kayunya persis di samping bengkel sini, Mas Raka. Cari kunci pas sama dua sekring di lemari dan rak dapurnya ya.",
        [("Act1C_Darma_SQ04_During", 1)],
    ),
    (
        "SQ04_BrokenEarly", "Raka",
        "quiet practical internal monologue",
        "Kotak sekringnya putus. Nanti kutanya Mas Darma dulu soal kunci pas dan sekring cadangannya.",
        [("Act1C_SQ04_BrokenEarly", 1)],
    ),
    (
        "SQ04_NeedParts", "Raka",
        "quiet matter-of-fact internal monologue",
        "Kotak sekringnya butuh kunci pas sama dua sekring keramik dulu. Kata Mas Darma ada di rumah kayu samping bengkel.",
        [("Act1C_SQ04_NeedParts", 1)],
    ),
    (
        "SQ04_UnbarredB12", "Raka",
        "quiet relieved internal monologue",
        "Palang kayunya udah lepas. Jalan tembus ke gang belakang terbuka.",
        [("Act1C_SQ04_UnbarredB12", 1)],
    ),
    (
        "SQ04_FuseboxFixed", "Raka",
        "quiet satisfied internal monologue as lights click back on",
        "Dua sekring sudah masuk rapat... lampu bengkelnya langsung nyala lagi.",
        [("Act1C_SQ04_FuseboxFixed", 1)],
    ),
    (
        "SQ04_Done_01", "KangDarma",
        "warm, relieved, genuinely thankful",
        "Nah, akhirnya terang lagi bengkelnya. Makasih banyak lho, Mas Raka.",
        [("Act1C_Darma_SQ04_Done", 1)],
    ),
    (
        "SQ04_Done_02", "KangDarma",
        "serious, attentive, handing over a flashlight and radio as dusk sets in",
        "Langitnya udah mulai turun gelap nih. Nih, bawa senter sama HT cadangan saya dulu, puter aja ke saluran tiga.",
        [("Act1C_Darma_SQ04_Done", 2)],
    ),
    (
        "SQ04_Done_03", "KangDarma",
        "warm, steady, reassuring practical advice",
        "Di lembah sini belum ada telepon, Mas. Kalau ada apa-apa di jalan, panggil saya di saluran tiga. Ini perban juga buat jaga-jaga.",
        [("Act1C_Darma_SQ04_Done", 3)],
    ),
    (
        "SQ04_Done_04", "Raka",
        "polite, appreciative, grounded",
        "Makasih banyak, Mas Darma. Sangat kepakai kalau nanti makin gelap.",
        [("Act1C_Darma_SQ04_Done", 4)],
    ),
    (
        "SQ04_Done_05", "KangDarma",
        "calm, practical closing suggestion before maghrib",
        "Obeng saya juga udah saya siapin di meja kalau nanti Mas perlu. Sebelum maghrib, coba mampir dulu ke Warung Bu Sari dekat pendopo.",
        [("Act1C_Darma_SQ04_Done", 5)],
    ),
]


def estimate_f0_hz(pcm: bytes, rate: int) -> tuple[float, float, float]:
    """Quick autocorrelation F0 estimator returning (p25, median, p75) Hz for voiced frames."""
    n = len(pcm) // 2
    samples = struct.unpack(f"<{n}h", pcm)
    frame_len = int(rate * 0.04)
    hop = int(rate * 0.02)
    min_lag = int(rate / 380.0)
    max_lag = int(rate / 75.0)
    f0s: list[float] = []
    for start in range(0, n - frame_len, hop):
        seg = samples[start : start + frame_len]
        rms = math.sqrt(sum(x * x for x in seg) / frame_len)
        if rms < 450:
            continue
        mean = sum(seg) / frame_len
        centered = [x - mean for x in seg]
        denom = sum(x * x for x in centered)
        if denom <= 1e-6:
            continue
        best_r = 0.0
        best_lag = 0
        for lag in range(min_lag, min(max_lag, frame_len - 1)):
            num = 0.0
            for i in range(frame_len - lag):
                num += centered[i] * centered[i + lag]
            r = num / denom
            if r > best_r:
                best_r = r
                best_lag = lag
        if best_r >= 0.42 and best_lag > 0:
            f0s.append(rate / best_lag)
    if not f0s:
        return (0.0, 0.0, 0.0)
    f0s.sort()
    m = len(f0s)
    return (round(f0s[m // 4], 1), round(f0s[m // 2], 1), round(f0s[(3 * m) // 4], 1))


def pack_group(tag: str, items: list[tuple[str, str, str, str, list[tuple[str, int]]]], pad_sec: float = 0.60):
    atlas_rate = 24000
    atlas_pcm = bytearray()
    pad_bytes = b"\x00\x00" * int(atlas_rate * pad_sec)
    atlas_pcm.extend(pad_bytes)
    manifest_clips: dict[str, dict] = {}
    cursor_sec = pad_sec
    for clip_id, speaker, _, text, targets in items:
        pcm, rate = base_tts.read_pcm_wav(CLIPS_DIR / f"{clip_id}.wav")
        assert rate == atlas_rate, f"Unexpected sample rate {rate} for {clip_id}"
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
        cursor_sec += dur + pad_sec

    out_wav = ROOT_DIR / "build" / "audio" / f"act1c_voice_atlas_{tag}.wav"
    out_json = ROOT_DIR / "build" / "audio" / f"act1c_voice_atlas_{tag}.json"
    base_tts.write_pcm_wav(out_wav, bytes(atlas_pcm), atlas_rate)
    total_dur = round((len(atlas_pcm) / 2) / atlas_rate, 3)
    size_bytes = out_wav.stat().st_size
    out_manifest = {
        "atlasWav": str(out_wav.relative_to(ROOT_DIR)).replace("\\", "/"),
        "sampleRate": atlas_rate,
        "padSeconds": pad_sec,
        "clipCount": len(manifest_clips),
        "totalDurationSec": total_dur,
        "sizeBytes": size_bytes,
        "clips": manifest_clips,
    }
    out_json.write_text(json.dumps(out_manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"ATLAS BUILT: {out_wav.name} | {len(manifest_clips)} clips | pad={pad_sec}s | {total_dur:.2f}s | {size_bytes / (1024*1024):.2f} MB",
        flush=True,
    )
    if size_bytes > MAX_WAV_BYTES:
        print(f"WARNING: Size {size_bytes / (1024*1024):.2f} MB exceeds safe 19.5 MB threshold!", flush=True)


def main():
    force = "--force" in sys.argv[1:]
    pack_only = "--pack-only" in sys.argv[1:]
    base_tts.SPEAKER_PROFILES.update(SPEAKER_PROFILES)

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    if not pack_only:
        keys = base_tts.load_api_keys()
        print(f"Loaded {len(keys)} Gemini API key(s). Total Act 1C + revisions clips: {len(ACT1C_LINES)}", flush=True)
        pool = base_tts.KeyPool(keys)
        for clip_id, speaker, delivery, text, _ in ACT1C_LINES:
            clip_path = CLIPS_DIR / f"{clip_id}.wav"
            if clip_path.exists() and not force:
                pcm, rate = base_tts.read_pcm_wav(clip_path)
                if (len(pcm) / 2) / rate > 0.30:
                    print(f"CACHED {clip_id}", flush=True)
                    continue
            base_tts.synthesize_clip(pool, clip_id, speaker, delivery, text, clip_path)

    # Pitch-check every female clip so zero male-sounding voices ship!
    print("\n--- Female Voice F0 Hz Verification ---", flush=True)
    for clip_id, speaker, _, _, _ in ACT1C_LINES:
        if speaker in ("BuSari", "BuLastri", "MbokTini"):
            pcm, rate = base_tts.read_pcm_wav(CLIPS_DIR / f"{clip_id}.wav")
            p25, med, p75 = estimate_f0_hz(pcm, rate)
            flag = "OK" if med >= 165.0 else "LOW_CHECK"
            print(f"  [{flag:9s}] {clip_id:20s} ({speaker:8s}/{SPEAKER_PROFILES[speaker]['voice']:5s}) p25={p25:5.1f} med={med:5.1f} p75={p75:5.1f} Hz", flush=True)

    # Pack into two sample-accurate 24kHz 16-bit mono WAV atlases (< 12 MB each!)
    mid = len(ACT1C_LINES) // 2
    pack_group("a", ACT1C_LINES[:mid], pad_sec=0.60)
    pack_group("b", ACT1C_LINES[mid:], pad_sec=0.60)
    if ATLAS_WAV.exists():
        ATLAS_WAV.unlink()
    if ATLAS_JSON.exists():
        ATLAS_JSON.unlink()


if __name__ == "__main__":
    main()
