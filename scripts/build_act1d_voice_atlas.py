"""Desa Jagad Liya (1996) — Generate & Pack Act 1D Voice Clips (Cached & Resumable).

Generates all 105 Act 1D voice clips into build/audio/act1d_clips/<clip_id>.wav,
packs to build/audio/act1d_voice_atlas.wav (24kHz 16-bit mono, auto-splits if >18 MB),
and outputs build/audio/act1d_voice_atlas.json with exact start/end timestamps.

Uses ONLY canonical verified prebuilt voices from Act 1B/1C:
  Raka: Elio · BuSari: Aoede (official female) · PenjagaRonda: Daro
  MbahKarto: Bodi · MbahWiro: Bodi (deeper solemn persona) · PakLurah: Arlo · Dimas: Koda

Run:
  python scripts/build_act1d_voice_atlas.py          # resume generation & pack
  python scripts/build_act1d_voice_atlas.py --pack   # pack only already-cached clips
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

import build_act1b_village_voice_atlas as base_tts  # noqa: E402

CLIPS_DIR = ROOT_DIR / "build" / "audio" / "act1d_clips"
OUT_WAV = ROOT_DIR / "build" / "audio" / "act1d_voice_atlas.wav"
OUT_JSON = ROOT_DIR / "build" / "audio" / "act1d_voice_atlas.json"
PAD_SECONDS = 0.60

SPEAKER_PROFILES: dict[str, dict[str, str]] = {
    "Raka": {
        "voice": "Elio",
        "persona": "26-year-old Indonesian male journalist from the city, natural grounded Indonesian voice, clear diction",
    },
    "BuSari": {
        "voice": "Aoede",
        "persona": "45-year-old Central Javanese village warung owner woman, unmistakably feminine warm motherly welcoming voice, natural casual Central Javanese Indonesian accent",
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
    "PakLurah": {
        "voice": "Arlo",
        "persona": "52-year-old composed formal Central Javanese village chief, calm authoritative bureaucratic male voice, restrained and subtly cold",
    },
    "Dimas": {
        "voice": "Koda",
        "persona": "9-year-old energetic Indonesian village boy, bright youthful cheeky child voice",
    },
}

# Exact verbatim lines synced 1:1 with ReplicatedStorage.Shared.DialogueData (105 lines)
ACT1D_LINES: list[tuple[str, str, str, str, list[tuple[str, int]]]] = [
    ("D_BuSari_Repeat_01", "BuSari", "warm welcoming casual Javanese warung owner", "Jangan bilang siapa-siapa saya ngomong tadi ya, Mas. Tanya langsung aja ke Mbah Wiro yang tadi Mas anterin kopi.", [("Act1D_BuSari_Repeat", 1)]),
    ("D_BuSari_SQ02_Done_01", "BuSari", "warm welcoming casual Javanese warung owner", "Makasih ya, Mas Raka. Ini gorengannya masih hangat, dengerin pelan-pelan aja.", [("Act1D_BuSari_SQ02_Done", 1)]),
    ("D_BuSari_SQ02_Done_02", "BuSari", "hushed uneasy glancing around", "Sore waktu Laras hilang, saya nggak lihat dia jalan ke arah kali atau bendungan sama sekali.", [("Act1D_BuSari_SQ02_Done", 2)]),
    ("D_BuSari_SQ02_Done_03", "BuSari", "low cautious guarded", "Yang lewat depan sini malah orang-orang balai desa, borong minyak tanah sama kemenyan lalu belok ke jalur makam tua.", [("Act1D_BuSari_SQ02_Done", 3)]),
    ("D_BuSari_SQ02_Done_04", "BuSari", "calm helpful neighborly", "Ini roll filmnya. Pintu belakang warung juga saya buka kalau Mas mau jalan memutar.", [("Act1D_BuSari_SQ02_Done", 4)]),
    ("D_BuSari_SQ02_Done_05", "BuSari", "calm helpful neighborly", "Kalau mau tanya soal jalur makam itu, coba tanya lebih lengkap ke Mbah Wiro yang tadi Mas anterin kopi. Beliau juru kuncinya.", [("Act1D_BuSari_SQ02_Done", 5)]),
    ("D_BuSari_SQ02_During_01", "BuSari", "warm welcoming casual Javanese warung owner", "Antar dulu kopinya ke Pak Slamet di pos ronda depan sama ke rumah Mbah Wiro di RT 03 nomor 03 ya, Mas.", [("Act1D_BuSari_SQ02_During", 1)]),
    ("D_BuSari_SQ02_Intro_Known_01", "BuSari", "warm welcoming casual Javanese warung owner", "Eh, Mas mampir lagi. Jadi cari makan sore sekarang?", [("Act1D_BuSari_SQ02_Intro_Known", 1)]),
    ("D_BuSari_SQ02_Intro_Known_02", "Raka", "calm polite grounded young journalist", "Iya, Bu. Saya Raka. Kata Mas Darma, sebelum sekolah ditutup anak-anak biasa pulang lewat sini. Waktu Laras hilang, Ibu sempat lihat dia?", [("Act1D_BuSari_SQ02_Intro_Known", 2)]),
    ("D_BuSari_SQ02_Intro_Known_03", "BuSari", "hushed uneasy glancing around", "Ssst, jangan kencang-kencang di depan warung begini, Mas. Dapur saya juga lagi keteteran.", [("Act1D_BuSari_SQ02_Intro_Known", 3)]),
    ("D_BuSari_SQ02_Intro_Known_04", "BuSari", "calm helpful neighborly", "Tolong antar baki kopi ini dulu ke Pak Slamet di pos ronda depan, sama ke rumah Mbah Wiro di RT 03 nomor 03.", [("Act1D_BuSari_SQ02_Intro_Known", 4)]),
    ("D_BuSari_SQ02_Intro_Known_05", "Raka", "calm polite grounded young journalist", "Boleh, Bu. Sesudah bakinya balik, Ibu mau cerita?", [("Act1D_BuSari_SQ02_Intro_Known", 5)]),
    ("D_BuSari_SQ02_Intro_Known_06", "BuSari", "warm welcoming casual Javanese warung owner", "Iya, pas bakinya balik nanti saya ceritain sambil saya siapin gorengan hangat. Ada roll film lebih juga di laci.", [("Act1D_BuSari_SQ02_Intro_Known", 6)]),
    ("D_DOC02_Complete_01", "Raka", "calm polite grounded young journalist", "Lima foto jejak awal lengkap di kamera. Sekarang tinggal selesaikan urusan sama Pak Lurah.", [("Act1D_DOC02_Complete", 1)]),
    ("D_DuskComplete_01", "Raka", "calm polite grounded young journalist", "Jawaban Pak Lurah terlalu rapi. Kalau pintu ruang arsip di sebelah terus ditutup rapat, pasti ada yang disembunyikan.", [("Act1D_DuskComplete", 1)]),
    ("D_Flash_Anak_01", "Dimas", "bright startled curious kid", "Wah, silau banget! Mas punya kamera beneran ya?", [("Act1D_Flash_Anak", 1)]),
    ("D_Flash_BuSari_01", "BuSari", "surprised annoyed shielding eyes", "Aduh, silau banget, Mas! Jangan main blitz ke arah muka dong.", [("Act1D_Flash_BuSari", 1)]),
    ("D_Flash_Mbah_01", "MbahKarto", "startled polite elderly", "Astaghfirullah, silau sekali, Nak. Kameranya diarahkan ke tempat lain saja.", [("Act1D_Flash_Mbah", 1)]),
    ("D_Flash_MbahWiro_01", "MbahWiro", "stern annoyed elderly", "Silau, Nak. Jangan menyorot wajah orang tua dengan lampu seperti itu.", [("Act1D_Flash_MbahWiro", 1)]),
    ("D_Flash_PakLurah_01", "PakLurah", "stern restrained disapproval", "Mas, saya tidak mengizinkan foto dengan lampu kilat di dalam balai desa.", [("Act1D_Flash_PakLurah", 1)]),
    ("D_Flash_PakSlamet_01", "PenjagaRonda", "startled squinting annoyed", "Waduh, Mas, matanya perih nih. Tolong jangan difoto langsung pakai lampu.", [("Act1D_Flash_PakSlamet", 1)]),
    ("D_Flash_Warga_01", "Raka", "calm polite grounded young journalist", "Warganya kelihatan kaget dan buru-buru memalingkan wajah dari lampu kilat.", [("Act1D_Flash_Warga", 1)]),
    ("D_Inspect_JejakSepatu_01", "Raka", "calm polite grounded young journalist", "Jejak lumpur sepatu ukuran anak kecil... masih baru menempel di dekat halaman SD.", [("Act1D_Inspect_JejakSepatu", 1)]),
    ("D_Inspect_PapanBeringin_01", "Raka", "calm polite grounded young journalist", "Catnya sudah mengelupas, tapi tulisannya masih tegas. Dilarang melintas lewat jam 18.00.", [("Act1D_Inspect_PapanBeringin", 1)]),
    ("D_Inspect_PetaDesa_01", "Raka", "calm polite grounded young journalist", "Peta desa tahun 1996. Jalan keluar memang cuma satu lewat terowongan yang longsor itu.", [("Act1D_Inspect_PetaDesa", 1)]),
    ("D_Kentongan_Tap_01", "Raka", "calm polite grounded young journalist", "Bunyinya nyaring sekali... sebaiknya nggak dipukul keras-keras sore begini.", [("Act1D_Kentongan_Tap", 1)]),
    ("D_MbahKarto_Repeat_01", "MbahKarto", "gentle frail warm elderly", "Terima kasih sudah bantu tadi, Nak. Pak Lurah biasanya masih di Balai Desa menjelang petang.", [("Act1D_MbahKarto_Repeat", 1)]),
    ("D_MbahKarto_SQ05_Done_01", "MbahKarto", "gentle frail warm elderly", "Terima kasih sudah bantu menyiapkan musholla, Nak Raka. Sebentar lagi kentongan jam enam dipukul.", [("Act1D_MbahKarto_SQ05_Done", 1)]),
    ("D_MbahKarto_SQ05_Done_02", "MbahKarto", "slow fearful solemn elderly warning", "Dengarkan pesan orang tua baik-baik. Kalau kentongan jam enam sudah dipukul, kunci pintu rapat dan jangan keluar.", [("Act1D_MbahKarto_SQ05_Done", 2)]),
    ("D_MbahKarto_SQ05_Done_03", "MbahKarto", "hushed frightened elderly", "Biarpun ada suara memanggil dari kabut, jangan pernah menengok dari jendela. Mbah tidak berani bicara lebih dari itu.", [("Act1D_MbahKarto_SQ05_Done", 3)]),
    ("D_MbahKarto_SQ05_Done_04", "MbahKarto", "calm frail elderly", "Kalau Nak masih mencari penjelasan soal anak yang hilang, hadap langsung Pak Lurah di Balai Desa sebelum kantornya tutup.", [("Act1D_MbahKarto_SQ05_Done", 4)]),
    ("D_MbahKarto_SQ05_During_01", "MbahKarto", "gentle frail warm elderly", "Tiga sajadah di ruang sholat, saklar lampu serambi, sama gentong air wudhu di samping musholla ya, Nak.", [("Act1D_MbahKarto_SQ05_During", 1)]),
    ("D_MbahKarto_SQ05_Intro_01", "MbahKarto", "gentle frail warm elderly", "Sore, Nak. Panggil saja Mbah Karto. Sebentar lagi maghrib, ada perlu apa kemari?", [("Act1D_MbahKarto_SQ05_Intro", 1)]),
    ("D_MbahKarto_SQ05_Intro_02", "Raka", "calm polite grounded young journalist", "Sore, Mbah. Saya Raka. Kata Mbah Wiro, mungkin Mbah bisa cerita kenapa semua pintu wajib ditutup jam enam.", [("Act1D_MbahKarto_SQ05_Intro", 2)]),
    ("D_MbahKarto_SQ05_Intro_03", "MbahKarto", "hushed frightened elderly", "Itu soal yang berat untuk diceritakan sambil berdiri begini, Nak. Musholla juga belum siap buat adzan.", [("Act1D_MbahKarto_SQ05_Intro", 3)]),
    ("D_MbahKarto_SQ05_Intro_04", "MbahKarto", "gentle frail warm elderly", "Tolong bantu luruskan tiga sajadah di dalam, nyalakan lampu serambi, dan isi gentong wudhu. Nanti Mbah cerita.", [("Act1D_MbahKarto_SQ05_Intro", 4)]),
    ("D_MbahKarto_SQ05_Intro_Known_01", "MbahKarto", "gentle frail warm elderly", "Eh, Nak mampir lagi. Sebentar lagi maghrib, Mbah lagi keteteran siap-siap sendiri.", [("Act1D_MbahKarto_SQ05_Intro_Known", 1)]),
    ("D_MbahKarto_SQ05_Intro_Known_02", "Raka", "calm polite grounded young journalist", "Iya, Mbah. Saya Raka. Mbah Wiro menyuruh saya bertanya kenapa pintu wajib ditutup jam enam.", [("Act1D_MbahKarto_SQ05_Intro_Known", 2)]),
    ("D_MbahKarto_SQ05_Intro_Known_03", "MbahKarto", "hushed frightened elderly", "Bukan hal ringan buat diceritakan buru-buru begini, Nak. Musholla juga belum siap buat adzan.", [("Act1D_MbahKarto_SQ05_Intro_Known", 3)]),
    ("D_MbahKarto_SQ05_Intro_Known_04", "MbahKarto", "gentle frail warm elderly", "Bantu Mbah sebentar luruskan tiga sajadah di dalam, nyalakan lampu serambi, dan isi gentong wudhu. Nanti Mbah cerita.", [("Act1D_MbahKarto_SQ05_Intro_Known", 4)]),
    ("D_MbahWiro_Repeat_01", "MbahWiro", "slow weighty stern guarded elder", "Makam sudah Mbah gembok lagi, Nak. Jangan berkeliaran di sini kalau kentongan jam enam hampir bunyi.", [("Act1D_MbahWiro_Repeat", 1)]),
    ("D_MbahWiro_SQ02_Deliver_01", "MbahWiro", "slow weighty stern guarded elder", "Taruh saja di meja situ, Nak. Orang-orang sini memanggilku Mbah Wiro.", [("Act1D_MbahWiro_SQ02_Deliver", 1)]),
    ("D_MbahWiro_SQ02_Deliver_02", "Raka", "calm polite grounded young journalist", "Titipan kopi dari Bu Sari, Mbah. Saya Raka, baru masuk desa kemarin sore.", [("Act1D_MbahWiro_SQ02_Deliver", 2)]),
    ("D_MbahWiro_SQ02_Deliver_03", "MbahWiro", "slow weighty stern guarded elder", "Sudah cukup. Nampannya ditunggu Bu Sari di warung, lekas kembalikan sebelum gelap.", [("Act1D_MbahWiro_SQ02_Deliver", 3)]),
    ("D_MbahWiro_SQ02_WaitTray_01", "MbahWiro", "slow weighty stern guarded elder", "Nampan Bu Sari belum kamu kembalikan ke warung, Nak. Jangan berdiri lama-lama di sini.", [("Act1D_MbahWiro_SQ02_WaitTray", 1)]),
    ("D_MbahWiro_SQ03_Done_01", "MbahWiro", "slow weighty stern guarded elder", "Sapunya sudah balik di dalam. Sini kunci gemboknya, biar Mbah tutup lagi makamnya.", [("Act1D_MbahWiro_SQ03_Done", 1)]),
    ("D_MbahWiro_SQ03_Done_02", "Raka", "calm polite grounded young journalist", "Tiga makam yang rumputnya saya cabut itu bertahun 1951, 1966, dan 1981 berinisial R. Di sudut makam juga ada liang galian baru, Mbah.", [("Act1D_MbahWiro_SQ03_Done", 2)]),
    ("D_MbahWiro_SQ03_Done_03", "MbahWiro", "cold guarded suspicious elder", "Batu lama memang sering aus kena hujan, Nak. Pahatan namanya habis dimakan lumut, jangan disambung-sambungkan sendiri.", [("Act1D_MbahWiro_SQ03_Done", 3)]),
    ("D_MbahWiro_SQ03_Done_04", "MbahWiro", "slow weighty stern guarded elder", "Lubang di sudut itu cuma galian resapan air hujan supaya tanah makam tidak becek. Sudah cukup kamu melihatnya.", [("Act1D_MbahWiro_SQ03_Done", 4)]),
    ("D_MbahWiro_SQ03_Done_05", "MbahWiro", "curt calm elder", "Sebentar lagi kentongan maghrib dipukul. Kalau mau tanya aturan jam enam, tanya saja Mbah Karto di musholla.", [("Act1D_MbahWiro_SQ03_Done", 5)]),
    ("D_MbahWiro_SQ03_During_01", "MbahWiro", "slow weighty stern guarded elder", "Kuncinya di dalam nakas kamar tidur, sapunya di samping pintu depan, sebelah dalam. Bereskan sebelum jam enam lalu taruh balik sapunya.", [("Act1D_MbahWiro_SQ03_During", 1)]),
    ("D_MbahWiro_SQ03_Intro_01", "MbahWiro", "cold guarded suspicious elder", "Nampannya sudah balik, tapi kamu malah kembali kemari, Nak. Ada urusan apa lagi?", [("Act1D_MbahWiro_SQ03_Intro", 1)]),
    ("D_MbahWiro_SQ03_Intro_02", "Raka", "calm polite grounded young journalist", "Saya dengar Mbah juru kunci makam tua. Waktu anak Bu Lastri hilang, katanya ada yang membawa minyak tanah dan kemenyan ke sana.", [("Act1D_MbahWiro_SQ03_Intro", 2)]),
    ("D_MbahWiro_SQ03_Intro_03", "MbahWiro", "slow weighty stern guarded elder", "Itu cuma untuk bersih-bersih makam, malam Jumat kemarin. Tidak usah dipikir macam-macam, Nak.", [("Act1D_MbahWiro_SQ03_Intro", 3)]),
    ("D_MbahWiro_SQ03_Intro_04", "Raka", "calm polite grounded young journalist", "Kalau memang cuma bersih-bersih biasa, boleh saya tengok sebentar sebelum jam enam, Mbah?", [("Act1D_MbahWiro_SQ03_Intro", 4)]),
    ("D_MbahWiro_SQ03_Intro_05", "MbahWiro", "cold guarded suspicious elder", "Pinggang Mbah sedang kaku. Kalau kamu ngotot mau masuk, sekalian sapu daun kamboja dan cabut rumput liar di tiga makam tua yang tak terurus.", [("Act1D_MbahWiro_SQ03_Intro", 5)]),
    ("D_MbahWiro_SQ03_Intro_06", "MbahWiro", "slow weighty stern guarded elder", "Kunci gemboknya Mbah simpan di dalam nakas kamar tidur, sapunya di samping pintu depan, sebelah dalam. Selesai nanti kembalikan keduanya.", [("Act1D_MbahWiro_SQ03_Intro", 6)]),
    ("D_PakLurah_Repeat_01", "PakLurah", "composed formal authoritative village chief", "Balai desa sebentar lagi saya tutup, Mas Raka. Tidak perlu membuang waktu menanyai warga malam begini.", [("Act1D_PakLurah_Repeat", 1)]),
    ("D_PakSlamet_SQ02_Deliver_01", "PenjagaRonda", "warm relieved watchman", "Wah, pas banget kopi dari Bu Sari. Saya Slamet, Mas, yang jaga pos ronda sini.", [("Act1D_PakSlamet_SQ02_Deliver", 1)]),
    ("D_PakSlamet_SQ02_Deliver_02", "Raka", "calm polite grounded young journalist", "Sore, Pak Slamet. Saya Raka. Kenapa jembatan beton di ujung selalu dirantai kalau sudah sore?", [("Act1D_PakSlamet_SQ02_Deliver", 2)]),
    ("D_PakSlamet_SQ02_Deliver_03", "PenjagaRonda", "serious grounded caution", "Kalau jembatan memang selalu dirantai tiap sore, Mas. Tapi beberapa hari lalu balai desa juga perintahkan pintu SD dipaku papan.", [("Act1D_PakSlamet_SQ02_Deliver", 3)]),
    ("D_PakSlamet_SQ02_Deliver_04", "PenjagaRonda", "low worried warning", "Lewat jam enam jangan keluyuran dekat pohon beringin, apalagi ikutin bunyi kentongan yang bukan dari pos sini.", [("Act1D_PakSlamet_SQ02_Deliver", 4)]),
    ("D_PakSlamet_SQ02_Deliver_Known_01", "PenjagaRonda", "warm relieved watchman", "Lho, Mas Raka yang nganter kopi Bu Sari? Taruh situ aja, repot-repot amat.", [("Act1D_PakSlamet_SQ02_Deliver_Known", 1)]),
    ("D_PakSlamet_SQ02_Deliver_Known_02", "Raka", "calm polite grounded young journalist", "Nggak apa-apa, Pak Slamet. Kenapa jembatan beton di ujung selalu dirantai sore begini?", [("Act1D_PakSlamet_SQ02_Deliver_Known", 2)]),
    ("D_PakSlamet_SQ02_Deliver_Known_03", "PenjagaRonda", "serious grounded caution", "Jembatan memang selalu dirantai tiap sore. Cuma beberapa hari lalu balai desa ikut perintahkan pintu SD dipaku papan biar nggak ada yang lewat.", [("Act1D_PakSlamet_SQ02_Deliver_Known", 3)]),
    ("D_PakSlamet_SQ02_Deliver_Known_04", "PenjagaRonda", "low worried warning", "Mas Raka jangan keluyuran lewat jam enam ya. Nanti saya sendiri yang mulai keliling bawa senter.", [("Act1D_PakSlamet_SQ02_Deliver_Known", 4)]),
    ("D_PakSlamet_SQ02_Repeat_01", "PenjagaRonda", "serious grounded caution", "Makasih kopinya, Mas Raka. Cepat beresin urusannya mumpung belum terlalu gelap.", [("Act1D_PakSlamet_SQ02_Repeat", 1)]),
    ("D_Photo_Nisan_01", "Raka", "quiet unsettled internal thought", "Masuk. Liang lahat baru yang masih menganga kosong di sudut makam, tanah galiannya masih basah.", [("Act1D_Photo_Nisan", 1)]),
    ("D_Photo_PapanUtara_01", "Raka", "quiet unsettled internal thought", "Masuk. Papan larangan lewat jam enam tepat di depan pohon beringin besar.", [("Act1D_Photo_PapanUtara", 1)]),
    ("D_Photo_PintuSD_01", "Raka", "quiet unsettled internal thought", "Pintu kelas dipaku silang dari luar. Padahal ini masih hari sekolah biasa.", [("Act1D_Photo_PintuSD", 1)]),
    ("D_Photo_RantaiL05_01", "Raka", "quiet unsettled internal thought", "Rantai besi tebal mengunci jembatan beton ke seberang sungai. Sengaja ditutup rapat.", [("Act1D_Photo_RantaiL05", 1)]),
    ("D_SQ02_NeedTray_01", "Raka", "calm polite grounded young journalist", "Nampan kopinya belum kuambil dari meja Warung Bu Sari.", [("Act1D_SQ02_NeedTray", 1)]),
    ("D_SQ02_PickupTray_01", "Raka", "calm polite grounded young journalist", "Masih hangat. Antar dulu ke pos ronda depan, lalu ke rumah Mbah Wiro di RT 03 nomor 03.", [("Act1D_SQ02_PickupTray", 1)]),
    ("D_SQ03_AfterWiroLie_01", "Raka", "quiet unsettled internal thought", "Galian resapan air apa yang disiapkan papan penutup liang lahat di pinggirnya... Mbah Wiro jelas berbohong.", [("Act1D_SQ03_AfterWiroLie", 1)]),
    ("D_SQ03_AllDone_01", "Raka", "calm polite grounded young journalist", "Semua sudah bersih dan fotonya masuk. Aku kembalikan sapu lidinya ke rumah Mbah Wiro dulu.", [("Act1D_SQ03_AllDone", 1)]),
    ("D_SQ03_BroomReturned_01", "Raka", "calm polite grounded young journalist", "Sapunya sudah balik di tempatnya. Sekarang aku tanya langsung ke Mbah Wiro di teras.", [("Act1D_SQ03_BroomReturned", 1)]),
    ("D_SQ03_EmptyPit_01", "Raka", "quiet unsettled internal thought", "Liang lahat baru yang sudah digali dalam, lengkap dengan papan penutup di pinggirnya... padahal tidak ada kabar warga meninggal.", [("Act1D_SQ03_EmptyPit", 1)]),
    ("D_SQ03_GateLockedNoKey_01", "Raka", "calm polite grounded young journalist", "Gerbang besinya digembok rapat. Harus cari kuncinya dulu di dalam nakas kamar rumah Mbah Wiro.", [("Act1D_SQ03_GateLockedNoKey", 1)]),
    ("D_SQ03_GateUnlocked_01", "Raka", "calm polite grounded young journalist", "Gemboknya terbuka. Kubersihkan daun kamboja dan rumput liar di makam tua itu sambil memeriksa ke dalam.", [("Act1D_SQ03_GateUnlocked", 1)]),
    ("D_SQ03_HoldKey_01", "Raka", "calm polite grounded young journalist", "Pegang dulu kunci gerbang makamnya di tangan untuk membuka gembok ini.", [("Act1D_SQ03_HoldKey", 1)]),
    ("D_SQ03_NeedBroom_01", "Raka", "calm polite grounded young journalist", "Ambil dulu sapu lidi di samping pintu depan, sebelah dalam rumah Mbah Wiro.", [("Act1D_SQ03_NeedBroom", 1)]),
    ("D_SQ03_NeedBroomToReturn_01", "Raka", "calm polite grounded young journalist", "Bawa sapu lidinya dulu untuk ditaruh balik di sini.", [("Act1D_SQ03_NeedBroomToReturn", 1)]),
    ("D_SQ03_NeedReturnBroom_01", "MbahWiro", "curt calm elder", "Sapu lidinya taruh balik dulu di samping pintu depan, sebelah dalam, Nak. Jangan ditinggal di luar.", [("Act1D_SQ03_NeedReturnBroom", 1)]),
    ("D_SQ03_Weed_1_1951_01", "Raka", "quiet unsettled internal thought", "Di balik rumput liarnya ada pahatan tahun 1951... tanpa nama lengkap sama sekali.", [("Act1D_SQ03_Weed_1_1951", 1)]),
    ("D_SQ03_Weed_1_1966_01", "Raka", "quiet unsettled internal thought", "Batu makamnya tertutup rumput rapat... cuma terukir angka tahun 1966 tanpa nama.", [("Act1D_SQ03_Weed_1_1966", 1)]),
    ("D_SQ03_Weed_1_1981_01", "Raka", "quiet unsettled internal thought", "Di balik rumputnya terukir tahun 1981 dan satu huruf R. Sama kayak inisial di foto lama rumah Mas Darma.", [("Act1D_SQ03_Weed_1_1981", 1)]),
    ("D_SQ03_Weed_2_1951_01", "Raka", "quiet unsettled internal thought", "Tahun 1951, juga tanpa nama lengkap... kenapa makam tanpa nama ini terpisah jauh begini?", [("Act1D_SQ03_Weed_2_1951", 1)]),
    ("D_SQ03_Weed_2_1966_01", "Raka", "quiet unsettled internal thought", "Tahun 1966, lagi-lagi tanpa nama. Selisih tahunnya pas kelipatan lima belas tahun.", [("Act1D_SQ03_Weed_2_1966", 1)]),
    ("D_SQ03_Weed_2_1981_01", "Raka", "quiet unsettled internal thought", "Tahun 1981 dengan inisial R., persis kayak foto lama di rumah Mas Darma. Selisih tahunnya juga kelipatan lima belas.", [("Act1D_SQ03_Weed_2_1981", 1)]),
    ("D_SQ03_Weed_3_1951_01", "Raka", "quiet unsettled internal thought", "1951, 1966, 1981... tiga makam terpisah, semuanya selisih persis lima belas tahun. Dan tahun ini 1996.", [("Act1D_SQ03_Weed_3_1951", 1)]),
    ("D_SQ03_Weed_3_1966_01", "Raka", "quiet unsettled internal thought", "1951, 1966, 1981... ketiganya selisih persis lima belas tahun tanpa nama lengkap. Dan sekarang tahun 1996.", [("Act1D_SQ03_Weed_3_1966", 1)]),
    ("D_SQ03_Weed_3_1981_01", "Raka", "quiet unsettled internal thought", "Tahun 1981 berinisial R. kayak foto di rumah Mas Darma... 1951, 1966, 1981. Selisih lima belas tahun, dan sekarang 1996.", [("Act1D_SQ03_Weed_3_1981", 1)]),
    ("D_SQ05_AllDone_01", "Raka", "calm polite grounded young journalist", "Sajadah, lampu serambi, sama gentong wudhu beres. Bicara lagi ke Mbah Karto.", [("Act1D_SQ05_AllDone", 1)]),
    ("D_BuSari_01", "BuSari", "warm welcoming casual Javanese warung owner", "Monggo mampir, Mas. Saya Bu Sari, yang jaga warung sini. Mau cari makan sore?", [("NPC_BuSari", 1)]),
    ("D_BuSari_02", "Raka", "calm polite grounded young journalist", "Sore, Bu Sari. Saya Raka. Kata Mas Darma, sebelum sekolah ditutup anak-anak biasa pulang lewat sini. Waktu Laras hilang, Ibu sempat lihat dia lewat?", [("NPC_BuSari", 2)]),
    ("D_BuSari_03", "BuSari", "hushed uneasy glancing around", "Ssst, jangan kencang-kencang di depan sini, Mas. Dapur saya juga lagi keteteran sendiri.", [("NPC_BuSari", 3)]),
    ("D_BuSari_04", "BuSari", "warm welcoming casual Javanese warung owner", "Tolong antar baki kopi ini dulu ke Pak Slamet di pos ronda depan, sama ke rumah Mbah Wiro di RT 03 nomor 03.", [("NPC_BuSari", 4)]),
    ("D_BuSari_05", "Raka", "calm polite grounded young journalist", "Boleh, Bu. Sesudah bakinya balik, Ibu mau cerita?", [("NPC_BuSari", 5)]),
    ("D_BuSari_06", "BuSari", "warm welcoming casual Javanese warung owner", "Iya, nanti pas bakinya balik saya ceritain sambil Mas ambil gorengan hangat. Di laci juga ada roll film lebih.", [("NPC_BuSari", 6)]),
    ("D_PakLurah_01", "PakLurah", "composed formal authoritative village chief", "Mas Raka, silakan duduk. Saya Suroto, Lurah desa ini. Kabar tamu kota yang menginap di rumah Darma sudah sampai ke saya.", [("NPC_PakLurah", 1)]),
    ("D_PakLurah_02", "Raka", "calm polite grounded young journalist", "Sore, Pak Lurah. Saya wartawan lokal, cuma mau pastikan kondisi desa sama kabar anak Bu Lastri yang hilang.", [("NPC_PakLurah", 2)]),
    ("D_PakLurah_03", "PakLurah", "composed formal authoritative village chief", "Laporan kami sudah jelas, Mas. Anak itu terpeleset di dekat bendungan. Warga masih berduka, nggak perlu ditulis jadi berita besar.", [("NPC_PakLurah", 3)]),
    ("D_PakLurah_04", "Raka", "calm polite grounded young journalist", "Tapi Bu Lastri bilang anaknya takut air, Pak. Gedung SD juga dipaku papan seperti ditutup mendadak.", [("NPC_PakLurah", 4)]),
    ("D_PakLurah_05", "PakLurah", "controlled cold restrained warning", "Ibu yang sedang terpukul sering bicara macam-macam. Saya minta Mas berhenti bertanya ke warga soal urusan internal desa.", [("NPC_PakLurah", 5)]),
    ("D_PakLurah_06", "PakLurah", "composed formal authoritative village chief", "Sudah lewat jam enam, Mas. Sebaiknya Mas segera kembali dan beristirahat sampai jalan terowongan selesai dibersihkan.", [("NPC_PakLurah", 6)]),
]


def pack_ready_atlases(max_part_bytes: int = 17 * 1024 * 1024) -> None:
    ready = [
        (cid, spk, text, refs, CLIPS_DIR / f"{cid}.wav")
        for cid, spk, _st, text, refs in ACT1D_LINES
        if (CLIPS_DIR / f"{cid}.wav").exists() and (CLIPS_DIR / f"{cid}.wav").stat().st_size > 2000
    ]
    if not ready:
        print("0 cached Act 1D clips ready to pack yet.")
        return

    atlas_rate = 24000
    pad_bytes = b"\x00\x00" * int(atlas_rate * PAD_SECONDS)
    parts: list[tuple[bytearray, dict[str, dict], float]] = []
    cur_pcm = bytearray(pad_bytes)
    cur_clips: dict[str, dict] = {}
    cur_sec = PAD_SECONDS

    for cid, spk, text, refs, wav_path in ready:
        pcm, rate = base_tts.read_pcm_wav(wav_path)
        assert rate == atlas_rate, f"Unexpected sample rate {rate} for {cid}"
        trimmed = base_tts.trim_silence(pcm, rate)
        if cur_clips and (len(cur_pcm) + len(trimmed) + len(pad_bytes)) > max_part_bytes:
            parts.append((cur_pcm, cur_clips, cur_sec))
            cur_pcm = bytearray(pad_bytes)
            cur_clips = {}
            cur_sec = PAD_SECONDS
        dur = (len(trimmed) / 2) / rate
        start_t = round(cur_sec, 3)
        end_t = round(cur_sec + dur, 3)
        cur_clips[cid] = {
            "speaker": spk,
            "voice": SPEAKER_PROFILES[spk]["voice"],
            "start": start_t,
            "end": end_t,
            "duration": round(dur, 3),
            "text": text,
            "refs": [[seq, ln] for seq, ln in refs],
        }
        cur_pcm.extend(trimmed)
        cur_pcm.extend(pad_bytes)
        cur_sec += dur + PAD_SECONDS
    if cur_clips:
        parts.append((cur_pcm, cur_clips, cur_sec))

    for p_idx, (pcm_buf, clips_map, _dur_s) in enumerate(parts):
        suffix = "" if len(parts) == 1 else f"_part{p_idx + 1}"
        wav_out = ROOT_DIR / "build" / "audio" / f"act1d_voice_atlas{suffix}.wav"
        json_out = ROOT_DIR / "build" / "audio" / f"act1d_voice_atlas{suffix}.json"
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
        print(f"PACKED {wav_out.name}: {len(clips_map)} clips, {total_dur:.2f}s, {wav_out.stat().st_size / (1024*1024):.2f} MB")


def main() -> None:
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    pack_only = "--pack" in sys.argv
    if not pack_only:
        base_tts.SPEAKER_PROFILES.update(SPEAKER_PROFILES)
        keys = base_tts.load_api_keys()
        if not keys:
            print("No GEMINI_API_KEY found in .env; exiting cleanly.")
            return
        pool = base_tts.KeyPool(keys)
        print(f"Found {len(keys)} Gemini key(s); {len(ACT1D_LINES)} Act 1D clips configured.")
        for idx, (cid, spk, style, text, _refs) in enumerate(ACT1D_LINES):
            out = CLIPS_DIR / f"{cid}.wav"
            if out.exists() and out.stat().st_size > 2000:
                continue
            print(f"[{idx + 1}/{len(ACT1D_LINES)}] Generating {cid} ({spk})...")
            try:
                base_tts.synthesize_clip(pool, cid, spk, style, text, out)
            except Exception as exc:
                print(f"Stopped at {cid}: {exc}")
                break

    pack_ready_atlases()


if __name__ == "__main__":
    main()
