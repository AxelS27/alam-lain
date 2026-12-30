# EXPLORATION & HORROR DESIGN BLUEPRINT — *DESA JAGAD LIYA* (1996)

> **Pendamping Resmi:** [docs/story-master.md](story-master.md) (v2.9)
> **Target Kualitas:** Standar Game Horor Eksplorasi Steam (*Silent Hill 2*, *Visage*, *Resident Evil 7*, *Darkwood*, *Fatal Frame*) — membumi di Jawa Tengah 1996.
> **Target Durasi:** **± 3,5 Jam (205–230 Menit)** untuk Solo maupun Co-op 1–4 Pemain.
> **Cakupan Map Live Studio:** 100% bangunan terexplore (`3/3` di `Workspace.Map1_Blockout` + `31/31` di `Workspace.MapBlockout`, termasuk Dusun Selatan `D01–D05`) + seluruh zona outdoor/landmark + `Map3_GoaSela`.

---

## 1. Peta Durasi & Ritme (*Tension & Release* ~3 Jam)

| Babak | Estimasi Waktu | Fokus Eksplorasi | Intensitas Horor | `HorrorDirector` (Dinamis) |
| :--- | :---: | :--- | :---: | :---: |
| **Prolog** *(Map 1)* | **15–20 mnt** | Jalan hutan, `SQ-01` warung, pos pantau, gubuk bensin, terowongan | Rendah → Tease | Nonaktif *(scripted only)* |
| **Act 1** *(Desa Sore 15.30–18.30)* | **45–50 mnt** | Bangun di `B18`, escort Mas Darma, `DOC-01..03`, `SQ-02..06`, stealth `B16`, bobol `B15_SDDesa` | Hangat → Merinding (SD) | Mulai tipis di petang (`15%`) |
| **Act 2A** *(Desa Kosong 20.15)* | **25–30 mnt** | Cek warung/pos kosong, 3 rumah indoor (`B06`, `B19`, `B08`), **Chase Penari Merah** (`L02` → `B12`), `B09` & `SW_WoodcutterGubuk` | Tinggi *(Paranoia + Chase)* | Aktif penuh (`65%`) |
| **Act 2B–2C** *(Sawah, Pulau & Utara 21.30–01.15)* | **40–45 mnt** | Sawah petir (`D01–D05`, `B11`, `B22`, `B23`), Pulau Kecil (`B24`, `B14`, `L05`, `B10`, `RiverDam_3D`, `B25` **bareng Mas Darma — selamat!**), Utara (`B03`, `B20`, `L03`, `B07`, `L04`, `L08` buka `MulutGoaSela`) | Sangat Tinggi *(Stealth + Chase)* | Aktif tinggi (`80–90%`) |
| **Act 3** *(Map 3: Labirin & Ritual `Goa Sela`)* | **25–30 mnt** | Masuk `MulutGoaSela` (runtuh di belakang), **Maze 3 Sektor** (`Kamp 1978`, `Lueng Hujan`, `Ceruk Sesajen`), ujung goa `Watu Sela`: warga menumbalkan Laras (`DOC-05` #2) → tersedot ke Alam Lain | Sangat Tinggi *(Labirin Gelap + Dread)* | Cave Ambience + *Bayangan Sela* |
| **Act 4 & Epilog** *(*Jagad Liya*, Polisi & Makam)* | **30–35 mnt** | **Cutscene Ratu diarak prajurit**, jalur tikus selamatkan Laras, dikejar prajurit → kabur gagal → **pengorbanan Mas Darma** → Epilog Polisi & Pemakaman Mas Darma (`L04`) | Klimaks → Haru & Tuntas | Aktif (`85%`, *pause* saat Chase/Cutscene) |
| **TOTAL** | **185–210 mnt** | **± 3 Jam Penuh** | Naik-turun terukur | 0 spam, 0 *unfair death* |

---

## 2. Tata Bahasa Rintangan & Puzzle Logis (8 Tipe — 1996 Grounded)

Seluruh rintangan menghindari logika "kunci warna-warni video game" dan memanfaatkan sistem yang sudah ada atau terintegrasi di Studio (`LockService`, `DoorService`, `InteriorPropService`, `CameraService`, `HTRadioController`):

1. **Kunci & Gembok Fisik (`Key`):**
   - `GubukKey` (Map 1), `KunciKelasSD` & `KunciBelakangLurah` (dari `B16`), `KunciGudangHutan` (dari `B15`), `KunciGudangTimur` (dari `B13`), `KunciGerbangMakam` (dari `B25`), `KunciBelakangSesepuh` (dari `B20`).
2. **Sekrup, Engsel & Ventilasi Berbaut (`Screwdriver` — dari Mas Darma `B17`):**
   - Melepas papan ventilasi belakang `B15_SDDesa`, mencongkel engsel jendela `B08_LimasanTimur`, membantu pemasangan panel `RiverDam_3D`, dan membuka panel rahasia siklus `1951–1996` di `B07_JogloSesepuh`.
3. **Papan Paku, Bambu Tumbang & Akar Hidup (`Axe` — dari `SW_WoodcutterGubuk`):**
   - Menebas pagar kebun pisang menuju Sawah Selatan, bambu tumbang di `L06_RiverBambooFootbridge`, palang papan/kain pantangan di `B20_RumahLimasanUtara`, serta akar ghaib *Jagad Liya* di Act 4.
4. **Rantai Besi Tebal & Gembok Karatan (`BoltCutter` — dari `B14_WarungKopi_3D`):**
   - Memotong rantai `ChainTestWall` Jembatan Beton `L05_RiverConcreteBridge` (membuka *shortcut* permanen) dan memotong ikatan gerbang/rantai di Act 3.
5. **Pintu Palang Satu Arah (*One-Way Barred Door* — Ala *Resident Evil / Silent Hill*):**
   - Pintu depan terkunci palang kayu dari dalam → pemain mencari jalan masuk alternatif lewat jendela samping/pintu dapur belakang (`B19_RumahKayuTengah`, `B12_RumahKayuBarat`, `B06_JogloLurah`), lalu melepas palang pintu depan untuk membuka *shortcut* permanen yang sangat berguna saat *chase* & Act 4.
6. **Listrik & Sekring (`FuseBox` + Sekring 30A):**
   - Menyalakan MCB ruang guru `B15_SDDesa` (memulihkan sebagian lampu lorong & memicu *scare*) dan memasang **Sekring Pompa 30A** (diambil dari Lantai 2 `B10_RumahTigaLantai`) pada `RiverDam_3D`.
7. **Mekanisme Fisik Lingkungan & Kode Logis 1996:**
   - **Brankas `B06_JogloLurah`:** Kode 4 digit nyata **`1978`** (tahun proyek bendungan — bisa disimpulkan dari `NOTE 01`/kliping di meja).
   - **Roda Katup (`ValveWheel`):** Diambil dari `B24_RumahKebunTimur`, dipasang + diputar via `[QTE]` di `RiverDam_3D`.
   - **Kerekan Sumur Tua (`OldWell_Rim`):** `[QTE]` ritmis pelan di `L04_OldCemetery` (kalau terlalu cepat, rantai berisik menarik perhatian Penunggu Makam!).
   - **Isi Ulang Lentera Pusaka:** Membutuhkan **Jerigen Minyak Tanah** dari `B09_RumahBataUtara` agar Lentera dari `B25` bisa menyala menembus kabut *Pedut*.
8. **Alat Investigasi Menjadi Mekanik Unik (`Camera35mm` & `HTRadio`):**
   - **Kamera Film 35mm:** (a) Foto bukti wajib `DOC-01..05` (*Before–After*), (b) **Flash Stun 2,5 detik** saat terpojok *(kecuali **Penari Merah** di Act 2A yang kebal penuh dan tidak bisa di-stun)*, dan (c) ***Camera Flash Reveal*** di lorong gelap (`B15_SDDesa`, `B20_RumahLimasanUtara`) di mana kilatan `0,16 dtk` menampakkan sosok/petunjuk yang tidak terlihat oleh mata biasa!
   - **HT VHF (`HTRadio`):** Saluran 3 (Mas Darma), Saluran 7 (anomali statis & gamelan — makin kencang saat mendekati 3 Gema Memori & celah *Jagad Liya*).

### Peta Dependensi Item & Jaminan *Zero Softlock* (Solo & 1–4 Co-op)
```text
[Act 1]
  B18 (Bangun) -> Escort B17 (Senter + HT) -> SQ-04 B12 (Palang Shortcut + Sekring Bengkel) -> B17 (Obeng)
  B16 Stealth (Kunci Kelas SD + Kunci Belakang Lurah) + Obeng -> B15_SDDesa (Kunci Gudang Hutan + Kotak Pensil Laras)

[Act 2A]
  Kunci Belakang Lurah -> B06_JogloLurah (Brankas 1978: Film + Petunjuk Surat)
  Jendela Belakang -> B19_RumahKayuTengah (NOTE 07 + Buka Palang Shortcut)
  Obeng -> B08_LimasanTimur (Catatan Jembatan L05 -> Arahkan ke L06 + Kapak)
  B09_RumahBataUtara -> Jerigen Minyak Tanah
  Kunci Gudang Hutan -> SW_WoodcutterGubuk -> Kapak (Axe)

[Act 2A -> 2B]
  Kapak -> Tebas Pagar Kebun Pisang -> Sawah (B11 -> B22 Boneka Laras -> B23)
  B13_RumahKayuSungai -> Kunci Gudang Kebun Timur
  Kapak -> Tebas Bambu L06 -> Pulau Kecil Timur
  Kunci Gudang Timur -> B24_RumahKebunTimur -> Roda Katup (ValveWheel)
  B14_WarungKopi_3D -> Bolt Cutter + Catatan Sekring Lantai 2 B10
  Bolt Cutter -> Potong Rantai L05 -> B10_RumahTigaLantai (Lantai 2) -> Sekring Pompa 30A
  Sekring 30A + ValveWheel + Obeng -> RiverDam_3D (QTE Turunkan Air) -> B25 (Lentera Pusaka + Kunci Makam)
  Lentera Pusaka + Jerigen Minyak Tanah (B09) -> Lentera Menyala!

[Act 2C -> Act 3 -> Act 4]
  Kapak/Bolt Cutter -> B20_RumahLimasanUtara -> Kunci Belakang B07
  Lentera Menyala -> Tembus Looping Fog L03_OldBanyan
  Kunci Belakang B07 + Obeng -> B07_JogloSesepuh (Segel #1 + NOTE 10)
  Kunci Makam -> L04_OldCemetery (Segel #2 Cungkup + Segel #3 Sumur Tua)
  Segel #1+#2+#3 -> L08_ForbiddenRuins -> Buka MulutGoaSela (Act 3 Maze 3 Sektor -> Ritual Penumbalan Laras di Watu Sela) -> Act 4 Jagad Liya (Kirab Ratu + Foto Keluarga & SQ-06 + Pengorbanan Mas Darma) -> Epilog (Polisi & Pemakaman Mas Darma di L04)
```
> **Aturan Anti-Softlock Co-op (1–4 Pemain):** Seluruh item progresi unik (`Key`, `Screwdriver`, `Axe`, `BoltCutter`, `ValveWheel`, `Fuse30A`, `KeroseneCan`, `LenteraPusaka`, `Segel #1–3`) mengikuti kebijakan `GameConfig.Items` (`DropOnDisconnect = true`, auto-drop aman jika pemegang keluar server). Jika pemain menemukan item lebih awal secara legal (misal `Jerigen Minyak Tanah` di `B09` atau `Sekring 30A` di `B10` sebelum catatan penunjuknya dibaca), item tetap valid disimpan dan objektif langsung menyesuaikan (*smart progression check*).

---

## 3. Sistem Anti-*Sequence-Break* Alami (Nol Tembok Transparan Kaku)

Berdasarkan audit fisik `Workspace.MapBlockout` (termasuk Sungai Timur `Terrain Water: 1.163 voxels` dan area hutan terbuka), seluruh potensi celah eksplorasi awal ditutup secara logis sesuai dunia cerita:

| Potensi Celah Player | Mekanisme Pengunci Alami | Terbuka Saat |
| :--- | :--- | :--- |
| **Berenang nyeberang Sungai Timur (`X=1920..2010`) di Act 1/2A** | Sebelum bendungan ditutup, arus sungai deras & **air sedingin es** (`NOTE 01`). Jika player turun ke air, gaya dorong mengembalikan ke tepi barat + efek kedinginan + monolog Raka (*"Arusnya terlalu deras dan airnya sedingin es, nggak mungkin berenang."*). | Setelah `L06` ditebas (Act 2A) atau `RiverDam_3D` ditutup menampakkan `EastSteppingStones` (Act 2B). |
| **Lompat melewati Jembatan Beton `L05` atau Jembatan Bambu `L06`** | `L05` ditutup gerbang besi tinggi + rantai penuh (`ChainTestWall`, tidak bisa dilompati). `L06` diblokir rumpun bambu roboh rapat berduri. | `L06`: setelah punya **Kapak** (Act 2A). `L05`: setelah punya **Bolt Cutter** (Act 2B). |
| **Berjalan langsung ke Utara (`L03` → `L04` → `L08`) di Act 1/2** | **Mekanik *Looping Fog (Pedut)*:** Melangkah lewat `L03_OldBanyan` tanpa **Lentera Pusaka** menyala menebalkan kabut + gamelan samar lalu halus memutar orientasi & posisi pemain kembali ke arah desa/pendopo (*"Lho... jalannya malah muter balik?"*). Selain itu di Act 1 sore, warga/Pak Slamet menegur verbal; gerbang `L04_OldCemetery` hanya dibuka Mbah Wiro saat `SQ-03` lalu digembok pukul 18.00. | Setelah menyalakan **Lentera Minyak Pusaka** & membawa **Kunci Gerbang Makam** (Act 3). |
| **Masuk Sawah Timur sebelum dapat Kapak** | Dusun Selatan (`D01–D05`, `X < 1548`) bebas dieksplorasi sejak Act 1 Sore. Sawah Timur (`X ≥ 1548, Z ≥ 211`) dijaga `Act1SouthSawahBarriers` & *soft turn-back* `WorldBarrierService` di tepi pematang timur (dorong `-X` ke `X=1532` dari dusun atau `-Z` ke `Z=194` dari utara). | Setelah `SouthSawahUnlocked = true` / punya **Kapak** dari `SW_WoodcutterGubuk` (Act 2B). |
| **Mencoba masuk rumah warga (`B06`, `B08`, `B10`, `B19`, `B20`, `SW_WoodcutterGubuk`) duluan saat Sore** | **Diperbolehkan cek/ketuk pintu!** Pintu terkunci normal dengan respon kontekstual (suara warga dari dalam pada sore hari, atau monolog Raka soal gembok/palang) sehingga dunia terasa bebas & hidup tanpa merusak urutan cerita. | Malam hari (Act 2A–3) sesuai alat/kunci masing-masing. |
| ***Corner-clip* jendela / atap / noclip** | `AntiCheatService` aktif di server; seluruh kusen jendela & pagar non-jalur menggunakan collider rapat, sementara jendela yang memang jalur masuk (`B16`, `B19`, `B08`) punya prompt interaktif resmi. | — |

---

## 4. Blueprint Urutan Objektif Master (Prolog → Epilog)

> Seluruh objektif berikut terhubung ke `ObjectiveService` + `ObjectiveHudController` + `TabMenuController` (`JOURNAL`), memakai *soft-fade zone waypoints* (menunjuk area umum, bukan koordinat item pasti).

### PROLOG — *Senja di Jalan Hutan* (Map 1 | 15–20 Menit) `[SUDAH IMPLEMENTASI]`
1. `Prolog_CariBantuanWarung` — Jalan ke `M1_B01_WarungMbahNingsih`, ngobrol dinamis dengan Mbah Ningsih & Pak Karno.
2. `Prolog_BantuWarung` (`SQ-01`) — Sapu daun teras, rapikan kayu bakar, temukan Kelereng Retak & `NOTE 01`.
3. `Prolog_LaporMbahNingsih` — Lapor, terima `1 Bandage` & petunjuk bensin.
4. `Prolog_CariBensin` — Cek gembok `M1_B03_GubukJalan` → baca catatan → ke `M1_B02_PosPantau` (ambil `GubukKey` + cutscene horor Pak Warsito) → balik buka gubuk & ambil `FuelCan`.
5. `Prolog_KembaliKeMotor` → `Prolog_MenujuTerowongan` — Isi bensin, QTE *kick-start*, kendarai motor masuk `L09_WestEntranceTunnel` → *Fake-Out* lorong 1978 → pingsan.

### ACT 1 — *Desa yang Hidup, Namun Bungkam* (45–50 Menit)
6. `Act1_CariTahuKeberadaan` `[SUDAH IMPLEMENTASI]` — Bangun di `B18_RumahTigaLantaiB`, periksa 4 objek kamar, buka pintu bertemu Mas Darma → Drone View 5-Shot Desa.
7. `Act1_IkutiKangDarma` *(NPC Escort)* — Ikuti Mas Darma berjalan kaki dari `B18` ke `B17_BengkelMotor` (~110 studs) → terima **Senter** & **HT (Ch 3)**.
8. `Act1_PotretAwalDesa` (`DOC-01`) — Ambil 3 foto 35mm: longsoran `L09`, `GerbangWening_3D`, & warga sore di pusat desa (`B04`/`B02`/`B05`).
9. `Act1_TemuiBuLastri` — Ke `B01_FamilyHouse`, bicara dengan Bu Lastri → **Bu Lastri mengantar jalan kaki ke pintu kamar Laras** → foto sketsa (`DOC-02` #1), ambil `NOTE 02`, Foto Keluarga Laras, mulai `SQ-06`.
10. `Act1_BantuBengkelBarat` (`SQ-04`) — Dari `B17` ke `B12_RumahKayuBarat` (ambil kunci pas & 2 sekring + buka palang gang belakang *shortcut*) → balik ke `B17` nyalakan lampu bengkel (`+1 Bandage`).
11. `Act1_KelilingPusatDesa` (`SQ-02` & `DOC-02` #2–#4) — Temui Bu Sari (`B04_WarungBuSari`), antar kopi & gorengan ke Pak Slamet (`B05_PosRonda_3D`) dan Mbah Wiro (`B07_JogloSesepuh`), balik ke `B04` (`+1 Roll Film`). Di sela rute: foto papan larangan `L03`, rantai `L05`, dan pintu `B15_SDDesa` yang dipaku.
12. `Act1_BersihkanMakamSore` (`SQ-03` & `DOC-02` #5) — Ke `L04_OldCemetery` sebelum jam 18.00: sapu daun & bersihkan 3 nisan (`1951, 1966, 1981 R.`), foto lubang kosong ke-4, lapor ke Mbah Wiro (`B07`).
13. `Act1_RapikanMusholla` (`SQ-05`) — Ke `B03_Musholla`: rapikan 3 sajadah, nyalakan lampu serambi, isi gentong wudhu sebelum maghrib; hadap Pak Lurah di `B16_BalaiDesa`.
14. `Act1_SusupBalaiDesa` (`DOC-03` — Stealth Petang) — Hindari patroli senter **Pak Slamet** di poros `B05`–`B02`–`B16`, masuk lewat jendela samping `B16_BalaiDesa`, foto `NOTE 06` & catatan kas sesajen, ambil **Kunci Kelas SD** + **Kunci Belakang Rumah Lurah**.
15. `Act1_BobolSDDesa` *(First Indoor Horror!)* — Ambil **Obeng** dari Mas Darma (`B17`), lepas ventilasi belakang `B15_SDDesa`, nyalakan `FuseBox` ruang guru (*lampu berkedip padam + Camera Flash Reveal*), ambil Kotak Pensil Laras (`SQ-06`), `NOTE 05`, & **Kunci Gudang Hutan** → **pintu kelas membanting + langkah lari di luar jendela + QTE engsel darurat!** → *Black Screen 20.15*.

### ACT 2A — *Desa Kosong & Penari Sandekala* (25–30 Menit)
16. `Act2A_PeriksaDesaKosong` (`DOC-04` Part 1) — Cek `B04_WarungBuSari` & `B05_PosRonda_3D` (kompor menyala, termos berasap, semua warga hilang!), foto *After*, ambil `NOTE 03`, terima panggilan HT panik dari Mas Darma.
17. `Act2A_SelidikiRumahWarga` *(3 Bangunan Indoor Logis)*:
    - **`B06_JogloLurah` (2 Lantai):** Buka pintu belakang → *poltergeist* TV nyala & pintu kamar Lantai 2 digedor sendiri → buka brankas kode `1978` (bukti suap + `1 Roll Film`).
    - **`B19_RumahKayuTengah`:** Masuk lewat jendela samping → radio nyala sendiri → ambil **`NOTE 07` (Draf Surat Kaleng)** & lepas palang pintu depan (*shortcut*).
    - **`B08_LimasanTimur`:** Congkel jendela dengan Obeng → baca catatan rantai jembatan `L05` (petunjuk jalur alternatif `L06` + butuh Kapak) + `1 Bandage` & `1 Roll Film`.
18. `Act2A_PenariMerah_Investigasi` → `Act2A_PenariMerah_Kejar` → `Act2A_PenariMerah_Kabur` *(Mini-Arc 3 Objektif)* — Ikuti gamelan ke `L02_VillageSquare`/`B02_Pendopo_3D` → dekati Penari Merah → **Chase panjang ke barat** (`B05` → `B04` → gang `B06`/`B18` → `B12_RumahKayuBarat`) → **QTE ganjal pintu** → kabur lewat pintu belakang `B12` menuju barat laut sampai Penari Merah lenyap permanen.
19. `Act2A_CariMinyakDanKapak` — Lewati `B09_RumahBataUtara` (*siluet jendela + jebakan "Jangan Noleh!"* → ambil **Jerigen Minyak Tanah** & `1 Bandage`) → buka gembok `SW_WoodcutterGubuk` (Kunci Gudang Hutan) → ambil **Kapak (`Axe`)**.

### ACT 2B–2C — *Hujan Petir Sawah, Pulau Kecil (Mas Darma Selamat!) & Pembukaan Segel Goa* (40–45 Menit)
20. `Act2B_TebasJalurSawah` — Hujan deras & petir turun! Tebas pagar kebun pisang dekat `B01` pakai **Kapak** → lewati Dusun Selatan (`D01–D05`) → masuk pos tepi sawah **`B11_RumahBataSelatan`** (*intip Scarecrows pindah posisi tiap petir* → ambil Peta Pematang & `1 Roll Film`).
21. `Act2B_LintasiSawahDanSungai` *(Stealth Petir)* — Hindari **Penunggu Sawah** di pematang: masuk `B22_GubukSawah_A` (**Boneka Kain Laras `SQ-06`**) & berlindung di `B23_GubukSawah_B` (*suara langkah lumpur mengitari gubuk* + `1 Bandage`). Cek audio trap suara menimba air di `L07_RiverWashingArea` → masuk `B13_RumahKayuSungai` (ambil **Kunci Gudang Kebun Timur** & `1 ReviveKit`) → tebas bambu tumbang di `L06_RiverBambooFootbridge` pakai **Kapak** menuju Pulau Kecil Timur.
22. `Act2B_JelajahPulauSelatanTengah` — Buka gudang `B24_RumahKebunTimur` (ambil **Roda Katup Besi**) → stealth halaman `B14_WarungKopi_3D` (baca `NOTE 08`, ambil **Bolt Cutter** + catatan Sekring 30A di `B10`) → potong rantai `L05_RiverConcreteBridge` (**unlock shortcut!**).
23. `Act2B_AmbilSekringB10` *(Eksplorasi Vertikal 2 Lantai)* — Seberang balik lewat `L05` ke `B10_RumahTigaLantai` (*siluet di jendela Lantai 2*) → naik tangga gelap ke Lantai 2 ambil **Sekring Pompa 30A** → **pintu tangga terbanting menutup + micro-scare & QTE grendel!**
24. `Act2B_OperasiBendungan` — Temui **Mas Darma** di `RiverDam_3D` → pasang Sekring 30A (`FuseBox`) + Roda Katup + Obeng → **QTE putar katup** turunkan air sungai (`EastSteppingStones` muncul).
25. `Act2B_RumahPenjagaHutan` (`DOC-04` Part 2 + *NPC Escort*) — Jalan bareng Mas Darma ke `B25_RumahPenjagaHutan` → foto tungku dupa panas, obor, & `NOTE 09` → ambil **Lentera Minyak Pusaka** (isi pakai minyak tanah `B09`!) & **Kunci Gerbang Makam** → lari bersama Mas Darma melewati kepungan kabut menuju Jembatan `L05` & `B21` (**Mas Darma & Raka keduanya selamat!**).
26. `Act2C_BukaSegelUtaraGoa` — Revisit `B03_Musholla` (`SQ-05` payoff) & `B20_RumahLimasanUtara` (ambil Kunci Belakang `B07`) → nyalakan **Lentera Minyak Pusaka** menembus *Looping Fog* `L03_OldBanyan` → puzzle siklus `B07_JogloSesepuh` (`NOTE 10` & **Segel #1**) → stealth `L04_OldCemetery` (nisan baru `1996` `DOC-05` Part 1, **Segel #2 & #3**) → lepas segel luar di `L08_ForbiddenRuins` hingga **`MulutGoaSela`** di tebing timur terbuka (Mas Darma mengabarkan lewat HT ia menyusul ke tebing timur).

### ACT 3 — *GOA SELA: Labirin Gelap & Penumbalan Laras* (`Map3_GoaSela` | 25–30 Menit)
27. `Act3_MasukMulutGoaSela` — Masuk `MulutGoaSela` → cutscene hipnotis bisikan `"Rakaaa"` & runtuhan batu `RuntuhanMulutGoa_Blender` memutus jalan balik serta sinyal HT Mas Darma.
28. `Act3_LabirinGoaSela` *(3 Sektor Maze `Map3_GoaSela`)* — Tembus **Sektor 1** (`KampSurvei1978` `NOTE 11`, rakit `BatangTuas` + `RodaGigi` → `Gate1_Besi1978`) → **Sektor 2** (`Rongga Lueng Hujan` & tutup 3 katup `ValveLever_1..3` kuras banjir) → **Sektor 3** (`Ceruk Sesajen`, stealth *Bayangan Sela*, cabut 3 Pasak Siklus `1951 · 1966 · 1981`).
29. `Act3_PenumbalanWatuSela` (`DOC-05` Part 2 + Klimaks Goa) — Di penghujung maze (`Gerbang Watu Sela`), pergoki seluruh warga desa menumbalkan Laras → foto bukti ritual **tanpa flash** (`DOC-05` Part 2) → jiwa Laras sudah berpindah ke Alam Lain & Raka ikut tersedot masuk ke ***Jagad Liya***.

### ACT 4 & EPILOG — *Jagad Liya, Pengorbanan Mas Darma & Keadilan Polisi* (30–35 Menit)
30. `Act4_KirabRatuDanJalurTikus` — Terbangun di Alam Lain (*Jagad Liya*) → **Cutscene Sang Ratu diarak bersama barisan Prajurit Kraton** → menyelinap lewat jalur tikus dalam bangunan (`B08`, `B10`, `B15`, `B01`, `B12`/`B18`, `B17` siluet Ratna) menghindari patroli prajurit menuju aula `B02_Pendopo_3D`.
31. `Act4_SadarkanLaras` — Masuk aula berkabut, gunakan Foto Keluarga Laras + barang kenangan `SQ-06` untuk menyadarkan Laras.
32. `Act4_KejaranPrajuritDanPengorbananDarma` — Bawa Laras lari dikejar **Prajurit-Prajurit Kraton** melintasi desa berkabut (`B04` → `B17` → `GerbangWening_3D`/`L09`) → **usaha kabur Raka & Laras gagal/terpojok** → **Mas Darma muncul menyusul & mengorbankan dirinya** menahan prajurit serta gerbang batas agar Raka dan Laras keluar selamat ke alam normal.
33. `Epilog_PolisiDanMakamDarma` — Bukti foto 35mm Raka (`DOC-01..05`) diserahkan ke polisi → **seluruh warga desa diperiksa/diamankan polisi** → adegan penutup di **Makam (`L04_OldCemetery`)** mengantarkan **Mas Darma** untuk terakhir kalinya bersama Bu Lastri & Laras (`END`).

---

## 5. Matriks 100% Bangunan (34 Bangunan) & Landmark Outdoor

> **Diverifikasi langsung terhadap `Workspace.Map1_Blockout` & `Workspace.MapBlockout` di Roblox Studio.**

### 5.1 Map 1 — Jalan Hutan & Warung (3/3 Bangunan)
| ID Studio | Struktur Fisik | Babak | Rintangan / Akses | Prop Interaktif & Loot | Momen Horor |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `M1_B01_WarungMbahNingsih` | 1 Lantai + Teras | Prolog | Terbuka | Sapu lidi, kayu bakar, bangku (`SeatService`), `NOTE 01`, `1 Bandage` | Cerita pantangan & suara hutan |
| `M1_B02_PosPantau` | Pos Kayu Panggung | Prolog | Terbuka | Meja, `GubukKey`, lampu gantung | Cutscene FP Pak Warsito + lampu padam + petir |
| `M1_B03_GubukJalan` | Gubuk Tertutup | Prolog | Gembok (`GubukKey`) | Catatan dinding luar, `FuelCan` | Suara kresek-kresek semak barat |

### 5.2 Map Utama — Desa Jagad Liya & Dusun Selatan (31/31 Bangunan)
| ID Studio | Struktur Fisik Live | Babak | Rintangan / Cara Masuk | Prop (`InteriorPropService`) & Loot/Note | Momen Horor Spesifik |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **`B01_FamilyHouse`** | 1 Lantai (`Interior`, kamar tidur) | Act 1, 2A, 4 | Terbuka (Act 1); jalur tikus (Act 4) | Laci kamar, lampu, `NOTE 02`, Foto Keluarga, `DOC-02` #1 | Bu Lastri gemetar di depan pintu; Gema Memori #1 (Act 4) |
| **`B02_Pendopo_3D`** | Pendopo Terbuka | Act 1, 2A, 4 | Terbuka | Bangku, `DOC-01` #3 | Gamelan & awal Chase **Penari Merah**; Gema #3 & portal Laras (Act 4) |
| **`B03_Musholla`** | 1 Lantai (`Interior`, serambi) | Act 1, 3 | Terbuka | Saklar lampu, 3 sajadah, gentong wudhu (`SQ-05`), catatan doa, `1 ReviveKit` | Sajadah terlipat menunjuk utara sendiri (Act 3) |
| **`B04_WarungBuSari`** *(Selesai dibangun & diisi interior)* | 1 Lantai + Etalase | Act 1, 2A, 4 | Terbuka; pintu belakang (unlock `SQ-02`) | Kompor (`StoveFire`), baki kopi (`SQ-02`), laci (`NOTE 03`), `1 Roll Film`, `DOC-01`/`DOC-04` | Kompor masih nyala & termos berasap tapi warga lenyap (Act 2A) |
| **`B05_PosRonda_3D`** | Pos Panggung | Act 1, 2A | Terbuka | Radio (`RadioToggle`), kentongan, gelas kopi (`SQ-02`), `DOC-04` | Radio mendesis kosong; rute kejaran Penari Merah |
| **`B06_JogloLurah`** | **2 Lantai Terbesar** (`StairCollision`, balkon, kamar) | Act 1 (kunci), **Act 2A** | Pintu depan terkunci; masuk pintu belakang pakai **Kunci Belakang Lurah** (dari `B16`) + brankas kode `1978` | TV tabung (`TvToggle`), laci kerja, saklar, brankas, bukti suap, `1 Roll Film` | **TV menyala sendiri + pintu kamar Lantai 2 digedor kencang dari dalam**, dibuka kosong (hanya jejak basah) |
| **`B07_JogloSesepuh`** | 1 Lantai (`Interior`) | Act 1 (teras), **Act 3** | Pintu depan dikunci Mbah Wiro; masuk pintu belakang (**Kunci dari `B20`**) + panel sekrup (**Obeng**) | Lemari panel `1951–1996`, lampu minyak (`OilLamp`), `NOTE 10`, **Segel #1 (Keris Batas)** | Suasana dupa berat & bisikan tua saat panel terbuka |
| **`B08_LimasanTimur`** | 1 Lantai (`Interior`) | **Act 2A**, Act 4 | Pintu depan terhalang; congkel jendela samping (**Obeng**) | Laci meja, catatan rantai jembatan `L05`, `1 Bandage`, `1 Roll Film` | Lampu padam tiba-tiba saat baca catatan; jalur tikus Act 4 |
| **`B09_RumahBataUtara`** | 1 Lantai (`Interior`) | **Act 2A** | Pintu sedikit renggang setelah lolos dari Penari Merah | Saklar lampu, lemari dapur, **Jerigen Minyak Tanah**, `1 Bandage` | **Siluet mengintip dari balik gorden**; di dalam jebakan audio ***"Jangan Noleh!"*** (tangisan kamar belakang) |
| **`B10_RumahTigaLantai`** | **2 Lantai** (`b10_int_2f_rooms`, tangga + `StairCollisionRamp`) | **Act 2B**, Act 4 | Pintu depan dibuka setelah potong rantai `L05` | Kotak perkakas Lantai 2 (**Sekring Pompa 30A**), laci, saklar | **Siluet berdiri di jendela Lantai 2** dari luar; saat turun tangga **pintu terbanting menutup + QTE grendel!** |
| **`B11_RumahBataSelatan`** | 1 Lantai (`Interior`) | **Act 2B** | Setelah tebas pagar kebun pisang (**Kapak**) | Meja tengah (**Peta Pematang Sawah**), `1 Roll Film`, jendela belakang | Mengintip sawah: ***Scarecrows* berpindah posisi menghadap rumah setiap kilat petir menyambar!** |
| **`B12_RumahKayuBarat`** | 1 Lantai (`Interior`) | Act 1 (`SQ-04`), **Act 2A**, Act 4 | Palang pintu belakang dibuka saat `SQ-04` (*one-way shortcut*) | Gudang kecil (kunci pas & 2 sekring `SQ-04`), palang pintu | **QTE banting & ganjal pintu** saat Penari Merah menggaruk jendela luar |
| **`B13_RumahKayuSungai`** | 1 Lantai (`Interior`) | **Act 2B** | Pintu samping dekat `L07_RiverWashingArea` | Laci, kotak kayu, **Kunci Gudang Kebun Timur**, `1 ReviveKit` | Menyambung langsung dari audio trap suara orang menimba/mencuci air di `L07` |
| **`B14_WarungKopi_3D`** | Warung Semi-Terbuka | **Act 2B**, 2C | Lewat Pulau Kecil Timur (setelah `L06`) | Laci konter (`NOTE 08`), **Bolt Cutter**, catatan teknisi `B10` | Stealth patroli bayangan di halaman & kabut hutan timur |
| **`B15_SDDesa`** | 1 Lantai (3 kelas + ruang guru) | **Act 1 Akhir**, Act 4 | Pintu depan dipaku; lepas papan ventilasi belakang (**Obeng**) + **Kunci Kelas SD** (`B16`) | `FuseBox` ruang guru, loker Laras (Kotak Pensil `SQ-06`), `NOTE 05`, **Kunci Gudang Hutan** | **Indoor Horror #1:** Lampu lorong padam berurutan + ***Camera Flash Reveal*** + pintu membanting + QTE engsel darurat! |
| **`B16_BalaiDesa`** | 1 Lantai (`Interior`, ruang arsip) | **Act 1** (sore & petang) | Petang: stealth patroli Pak Slamet → masuk lewat jendela samping | Lemari arsip (`NOTE 06`, `DOC-03`), **Kunci Kelas SD**, **Kunci Belakang Lurah** | Ketegangan stealth senter ronda di luar jendela |
| **`B17_BengkelMotor`** | Bengkel Terbuka | Act 1, Act 4 | Terbuka (Escort Mas Darma dari `B18`) | Motor Raka, kotak perkakas (**Senter**, **HT**, **Obeng**, `NOTE 04`), saklar lampu bengkel (`SQ-04`) | Siluet **Ratna (1981)** menunjuk arah & rute kejaran Prajurit Kraton (Act 4) |
| **`B18_RumahTigaLantaiB`** | 1 Lantai (`Interior` — Rumah Mas Darma) | **Act 1 Awal**, Act 2A, Act 4 | Titik spawn Act 1 | 4 objek intro kamar (teh, minyak kayu putih, jam dinding, foto Ratna), gang samping | Awal misteri pingsan; gang potong saat Chase Penari Merah |
| **`B19_RumahKayuTengah`** | 1 Lantai (`Interior`) | **Act 2A** | Pintu depan dipalang dari dalam (*one-way latch*) → masuk lewat jendela samping/dapur | Radio (`RadioToggle`), meja sudut (**`NOTE 07` eksklusif**), tempat sampah sobekan draf | Radio menyala pelan sendiri & bayangan melintas di balik tirai dapur |
| **`B20_RumahLimasanUtara`** | 1 Lantai (`Interior`, kamar tidur) | **Act 3 Awal** | Pintu depan dipaku & diikat kain pantangan → tebas (**Kapak**) / potong (**Bolt Cutter**) | Meja sesajen berasap, laci kamar, **Kunci Belakang `B07_JogloSesepuh`** | Suara gamelan dari dalam; ***Camera Flash Reveal*** di lorong belakang (siluet persis di depan kamera!) |
| **`B21_PosRondaTimur_3D`** | Pos Panggung | **Act 2B** | Sisi barat/timur Jembatan Beton `L05` | Kentongan bambu, lampu pos | Titik bertahan & lolos bersama Mas Darma saat kepungan kabut Pulau Kecil |
| **`B22_GubukSawah_A`** | Gubuk Sawah Terbuka *(digeser ke Sawah Timur `~(1618, -2.8, 319)`)* | **Act 2B** | Pematang sawah timur | Jerami *cover*, **Boneka Kain Lusuh Laras (`SQ-06` Part 3)** | Bisikan gema di HT & *stealth* dari Penunggu Sawah |
| **`B23_GubukSawah_B`** | Gubuk Sawah Terbuka | **Act 2B** | Pematang sawah timur | *Cover* sembunyi, catatan jalur `L06`, `1 Bandage` | **Suara langkah berat di lumpur mengitari gubuk** saat pemain berjongkok di dalam |
| **`B24_RumahKebunTimur`** | 1 Lantai (`Interior`) | **Act 2B** | Pintu gudang dikunci (**Kunci dari `B13`**) | Rak kebun, **Roda Katup Besi (`ValveWheel`)**, catatan mandor | Hening pulau terisolasi + ketukan jendela dari hutan timur |
| **`B25_RumahPenjagaHutan`** | 1 Lantai (`Interior`) | **Act 2B** | Setelah tutup `RiverDam_3D` (bareng Mas Darma) | Tungku dupa panas, obor, `NOTE 09`, **Lentera Minyak Pusaka**, **Kunci Gerbang Makam**, `DOC-04` Part 2 | Tepat saat keluar pintu, kabut tebal menelan pulau → Chase `Act 2C`! |
| **`SW_WoodcutterGubuk`** | Gubuk Kayu Hutan | **Act 2A** | Gembok tebal (**Kunci Gudang Hutan** dari `B15`) | Tumpukan kayu, **Kapak (`Axe`)** | Hening hutan barat laut sebelum hujan badai mulai bergemuruh |
| **`D01_RumahLimasanBarat`** *(Selesai 3D PBR, pintu & interior)* | 1 Lantai Limasan L (`3` pintu `InteractableDoor`, dapur sayap barat) | Act 1 (sore), **Act 2B** | Terbuka (`Sw_D01` terhubung `D01_Lampu_Utama`) | Set kursi tamu, meja makan, dipan double, lemari, bufet+TV, `tungku_pawon`, `rak_dapur`, prop gabah | Kontras rumah desa tua tenang di tepi barat dusun sebelum badai |
| **`D02_RumahTaniSelatan`** *(Selesai 3D PBR, pintu & interior)* | 1 Lantai Kayu Jati (`2` pintu `InteractableDoor`, *awning* seng dapur belakang) | Act 1 (sore), **Act 2B** | Terbuka (`Sw_D02` terhubung `D02_Lampu_Utama`) | Kursi tamu, bufet, peti koper, *bale* bawaan, `tungku_pawon`, `rak_dapur`, prop gabah | Sunyi lembap di selatan dusun menghadap `Dusun_SouthLoop` |
| **`D03_LumbungPadi`** *(Hero Enterable Lumbung — Selesai 3D PBR, pintu & interior)* | 1 Lantai Tinggi + Sayap *Ruang Timbang* Barat & *loading bay* Timur (`2` pintu `InteractableDoor`) | Act 1 (sore), **Act 2B** | Terbuka (`Sw_Lumbung` terhubung `Lumbung_Lampu`) | `33` prop `prop_lumbung_gabah_1996` (karung gabah tumpuk/terbuka, timbangan 1996, tampah, keranjang, sekop) | Bukti fisik mitos panen (*Perjanjian Sela*): bulir gabah hitam & catatan jatah sesajen *(wiring story menyusul)* |
| **`D04_RumahWargaSawah`** *(Selesai 3D PBR, pintu & interior)* | 1 Lantai Bata-Plester L (`2` pintu `InteractableDoor`, sayap timur menuju pematang) | Act 1 (sore), **Act 2B** | Terbuka (`Sw_D04` terhubung `D04_Lampu_Utama`) | Set kursi tamu, bufet+TV, lemari pajangan/pakaian, dipan single, peti koper, `tungku_pawon`, `rak_dapur` | Jalur tikus & pos pantau *Scarecrows* Sawah Timur di sisi barat pematang |
| **`D05_KandangTernak`** *(Selesai 3D PBR & interior)* | Semi-Terbuka Bilah Kayu + Atap Seng Karat | Act 1 (sore), **Act 2B** | Terbuka (`Sw_D05` terhubung `D05_Lampu_Kandang`) | Rak kayu bakar & palung pakan bawaan, karung gabah, tampah, keranjang, sekop | Gudang alat tani & cadangan darurat tepi selatan dusun |

### 5.3 Landmark & Zona Outdoor (10 Zona)
| Landmark Studio | Babak Aktif | Fungsi Gameplay & Horor Outdoor |
| :--- | :---: | :--- |
| `L09_WestEntranceTunnel` & `GerbangWening_3D` | Prolog, Act 1, Act 4, Epilog | Longsoran (*Natural Lock #1*, `DOC-01`) → titik terpojok kejaran Prajurit Kraton & **pengorbanan Mas Darma** (Act 4) → jalan masuk mobil polisi (Epilog). |
| `L02_VillageSquare` | Act 1, 2A, 4 | Jantung desa (ramai sore → awal **Penari Merah** malam → **Cutscene Sang Ratu diarak Prajurit Kraton** & aula Laras di Act 4). |
| `SWFarmAndNWClearing` | Act 2A–2B | Jalur barat laut ke `SW_WoodcutterGubuk` + pagar kebun pisang selatan yang ditebas **Kapak**. |
| `SouthRiceExploration` | Act 2B | Sawah Timur (`3×3` petak, `X ≥ 1548`, *dipangkas ~50%*); stealth hujan deras & petir di antara *Scarecrows*, `B22`/`B23`, dan Penunggu Sawah. |
| `DusunSelatanEnv_REAL` | Act 1 (sore), Act 2B | Pemukiman barat sawah (`X ≈ 1212..1548`, `Z ≈ 218..398`): 5 bangunan tradisional (`D01–D05`), 5 rantai `DusunRoads` tersambung dari `Lane_SouthVillageLoop` ke pematang sawah timur, dan kanopi tropis padat. |
| `L07_RiverWashingArea` | Act 2B | **Audio Trap:** suara orang mencuci/menimba air di tengah hujan deras → kosong (gayung mengapung). |
| `L06_RiverBambooFootbridge` | Act 2B | Diblokir bambu tumbang (**Kapak**) → jembatan sempit rapuh menyeberang ke selatan Pulau Kecil Timur. |
| `L05_RiverConcreteBridge` | Act 1, 2B, 3 | Dirantai `ChainTestWall` (`DOC-02` #3) → dipotong (**Bolt Cutter**) jadi *shortcut* & jalur lolos bersama Mas Darma → akses menuju `MulutGoaSela`. |
| `RiverDam_3D` & `EastSteppingStones` | Act 2B | Puzzle kerjasama dengan Mas Darma (Sekring 30A + Roda Katup + Obeng + QTE) menurunkan arus sungai. |
| `L03_OldBanyan` & Hutan Bambu | Act 1, 2C | Papan larangan (`DOC-02` #2) → ***Looping Fog (Pedut)*** sebelum punya Lentera Pusaka menyala. |
| `L04_OldCemetery` & `L08_ForbiddenRuins` | Act 1 (`SQ-03`), Act 2C, **Epilog** | Makam luas (`SQ-03` sore → stealth malam + nisan baru `1996` + Segel `L08` pembuka `MulutGoaSela`) → **adegan penutup pemakaman Mas Darma di Epilog**. |

---

## 6. Spesifikasi NPC Interaktif & Escort (`NpcBehaviorService`)

Seluruh karakter NPC utama sudah tersedia di `Workspace.BaseplateNPCs` (R15 + `Humanoid` + `NpcExpressionController`). Sistem baru **`NpcBehaviorService`** menangani 4 mode perilaku hidup:

1. **Mode `Escort` ("Ikuti Aku" / Jalan Bareng):**
   - Memakai `PathfindingService` + waypoint terkalibrasi, kecepatan adaptif (berjalan pelan saat player berjalan, berhenti & menoleh memanggil jika jarak > `22 studs`, berlari cepat saat fase *Chase*).
   - **4 Momen Escort Utama:**
     - **Act 1 Awal:** Mas Darma menuntun Raka dari `B18_RumahTigaLantaiB` → `B17_BengkelMotor` sambil bercerita.
     - **Act 1 (`B01`):** Bu Lastri mengantar Raka dari ruang tamu ke depan pintu kamar Laras.
     - **Act 2B:** Mas Darma berjalan ke `B25` lalu **berlari bersama Raka** melewati `B14` ke Jembatan `L05` (keduanya selamat!).
     - **Act 4:** Laras berlari mendampingi Raka saat dikejar Prajurit Kraton menuju celah batas `L09_WestEntranceTunnel` (sebelum diselamatkan oleh pengorbanan Mas Darma).
2. **Mode `Patrol` (Stealth Realistis Act 1 Petang):**
   - **Pak Slamet** berjalan membawa senter aktif menyusuri rute `B05` → `B02` → `B16`. Deteksi kerucut cahaya senter memicu teguran & mengantar Raka balik ke jalan utama (bukan *instant death*).
3. **Mode `AmbientVillage` (Kontras Hidup vs Lenyap):**
   - Warga ambient (`PakGito`, `MbokTini`, `MasBagus`, `PakKarno`) duduk/mengobrol/jalan santai di sekitar `B04`, `B02`, dan jalan utama pada Act 1 Sore (`15.30–18.00`), lalu seluruhnya di-*despawn* bersih saat transisi pukul `20.15` (Act 2A).
4. **Mode `ContextualReaction`:**
   - NPC menoleh ke pemain, bereaksi menutup mata/kaget jika difoto memakai **flash Kamera 35mm** saat sore, dan menegur verbal jika pemain berjalan terlalu dekat ke `L03_OldBanyan` di Act 1.

---

## 7. Spesifikasi AI `HorrorDirector` (*Dynamic Ambient Paranoia* — Di Luar Story)

Agar eksplorasi 3 jam tidak pernah terasa kosong/membosankan **tanpa** menaruh hantu patroli menyebalkan yang nge-camp di setiap koridor, sistem **`HorrorDirectorService` + `AmbientScareController`** bekerja di latar belakang berdasarkan *Tension & Cooldown Budget*:

### 7.1 Aturan Pacing & Anti-Spam
- **Skala Aktivitas per Babak:** Prolog `0%` → Act 1 Sore `0%` → Act 1 Petang `15%` → Act 2A `65%` → Act 2B–2C `80%` → Act 3 `90%` → Act 4 `85%`.
- **Auto-Pause:** Otomatis berhenti saat cutscene, dialog aktif, mini-arc Penari Merah, chase Mas Darma, atau *Final Escape*.
- **Cooldown & Release Window:** Interval kejadian acak **`45–120 detik`** saat pemain sedang eksplorasi tenang. Setelah 1 kejadian intens, Director masuk masa tenang (`60–90 detik`) agar pemain bisa bernapas, fokus puzzle, lalu lengah kembali.
- **Zero Unfair Death:** Kejadian dinamis **tidak pernah** *instant-kill* tanpa peringatan; selalu ada *audio/visual cue* dan cara mengatasinya.

### 7.2 6 Tipe Gangguan Dinamis (Rasio 80% Paranoia / 20% Ancaman Nyata)
| Tipe Gangguan | Lokasi | Deskripsi Mekanik | Kategori | Co-op Sync |
| :--- | :---: | :--- | :---: | :---: |
| **1. Distant Watcher** | Outdoor & Koridor | Sosok berkain putih / siluet gelap berdiri diam di jarak `55–120 studs` (ujung jalan, balik tiang, balkon `B06`/`B10`, celah bambu). Begitu disenter > `1–1,5 dtk` atau didekati < `35 studs`, mundur perlahan ke balik tembok/kabut lalu lenyap. | 80% Paranoia *(+ Gaze Dread jika ditatap terlalu lama)* | **Client-Local** *(hanya 1 pemain melihat!)* |
| **2. Phantom Stalker Footsteps** | Outdoor & Indoor | Memutar `1–3` suara langkah kaki tambahan tepat `0,35 dtk` setelah langkah pemain berhenti, dari jarak `6–12 studs` di belakang punggung. Saat menoleh: kosong (kadang tertinggal jejak basah / bayangan baru belok sudut). | 80% Paranoia | Client-Local |
| **3. Indoor Poltergeist Ringan** | Indoor (`B06`, `B10`, rumah warga) | Ketukan pelan kaca jendela (`tok.. tok..`), pintu kamar sebelah berderit terbuka sedikit, atau **suara langkah kaki pelan di lantai 2** saat pemain sendirian di lantai 1. | 80% Paranoia | Shared (Server) |
| **4. Outdoor Audio Traps** | Outdoor (Utara, Sungai, Sawah) | Gamelan pelog samar terbawa angin, kentongan berbunyi `1x` dari pos ronda kosong, tawa halus dari rumpun bambu, atau bisikan *"Mas..."* dekat telinga. | 80% Paranoia | Shared / Local |
| **5. Equipment Dread (HT & Senter)** | Semua Zona | HT berdesis statis + `2 dtk` gamelan/tangisan samar; atau senter berkedip redup `0,4 dtk` tepat sebelum bayangan melintas jauh. | 80% Paranoia | Client-Local |
| **6. Micro-Threat Event ("Jangan Noleh!" / Close Watcher)** | Act 2–4 (Outdoor & Indoor) | **20% Kejadian Berisiko:** (a) Panggilan/tangisan persis di belakang punggung → jika nekat menoleh dalam 3 detik kena sambaran dingin `-30 HP`; atau (b) *Watcher* muncul di jarak sedang dalam rumah → pemain wajib **matikan senter & jongkok diam 3 detik** atau **tembak Flash Kamera 35mm** agar mundur. | **20% Ancaman Nyata** *(membuat `Bandage` & `Camera35mm` tetap krusial!)* | Shared (Server) |

---

## 8. Checklist Sinkronisasi Studio (Pra-Implementasi Act 1–4)

1. **`B04_WarungBuSari`:** Belum ada di `Workspace.MapBlockout.Buildings` — perlu ditempatkan di sisi barat alun-alun (sekitar `X = 1420, Z = 35`) dengan etalase + pintu belakang (`SQ-02`) + prop `StoveFire` (`DOC-04`).
2. **Interior & Prop 1996 (`InteriorPropsShowcase_1996`):** 17 bangunan tertutup di `MapBlockout` sudah punya folder `Interior` dan `Doors`; tinggal mengisi ruangan tiap bangunan memakai prop `InteractableProp` (`Drawer`, `FuseBox`, `TvToggle`, `RadioToggle`, `LightSwitch`, `OilLamp`, `StoveFire`) sesuai matriks Bagian 5.2.
3. **Verifikasi 2 Lantai:** `B06_JogloLurah` dan `B10_RumahTigaLantai` sudah memiliki tangga & collision ramp 2 lantai — cocok untuk event poltergeist pintu Lantai 2 (`B06`) dan Sekring 30A (`B10`).
4. **Pengunci Fisik Anti-Sequence-Break:** Tambahkan `ChainTestWall` di `L05`, rumpun bambu tebas di `L06` & kebun pisang barat daya, skrip arus dingin Sungai Timur, dan zona *Looping Fog* di `L03_OldBanyan`.
