# Desa Wening — Map Grid Plan (Milestone 1: Gray-Box Blockout)

- **Source Worldbuilding:** `d:\Downloads\Wening_Worldbuilding.md`
- **Machine-Readable Spec:** `docs/map-grid.json`
- **Status:** `[PROPOSAL]` — Menunggu persetujuan user sebelum membangun gray-box di Roblox Studio.

---

## 1. Map Contract

| Parameter | Nilai | Status |
| :--- | :--- | :--- |
| **Mode & Pemain** | Solo / Co-op 1–4 pemain (eksplorasi, cerita, puzzle lingkungan, stealth) | `[CONFIRMED]` |
| **Cakupan Blockout** | Full 5 zona Desa Wening (Gerbang Barat, Pusat Desa, Sawah Selatan, Sungai Timur, Hutan & Makam Utara) | `[CONFIRMED]` |
| **Bangunan Enterable** | Semua **14 bangunan** bisa dimasuki interiornya (pintu, ruangan, koridor bersih) | `[CONFIRMED]` |
| **Gaya Visual Target** | Grounded semi-realistic lembap ala desa Jawa (Fase 2 Blender & Fase 3 Lighting) | `[CONFIRMED]` |
| **Ukuran Grid** | `48 x 40 cells` (`1 cell = 12 studs` → `576 x 480 studs` area playable) + lereng bukit hutan di luar batas | `[PROPOSAL]` |
| **Tinggi Lantai** | `14 studs` per lantai (pintu R15 minimal `5 x 7.5 studs`, lorong gang minimal `8 studs`) | `[PROPOSAL]` |
| **Destruction** | `false` (horror psikologis/naratif; fokus ke pintu interaktif, *hiding spots*, dan *environmental triggers*) | `[PROPOSAL]` |
| **Elevasi Organik** | Bertingkat halus (tidak datar simetris): Gerbang Barat (`+6`), Pusat Desa (`0`), Sawah Selatan (`-3`), Sungai Timur (`-6`), Hutan Bambu & Makam Utara (`+4` hingga `+14`) | `[PROPOSAL]` |

---

## 2. Peta Grid ASCII (`48 x 40`, Orientasi: Utara di Atas)

Legenda:
- `W` = Gerbang Wening (West Entrance) | `=` = Jalan Aspal Utama | `.` = Gang Beton / Tanah
- `S` = Village Square & Pendopo | `F` = Family House (Limasan) | `B` = Old Banyan (Batas Hutan)
- `M` = Musholla | `R` = Pos Ronda | `V` = Warung | `J` = Joglo | `H` = Rumah Warga (Bata/Kayu/Limasan)
- `~` = Sungai Timur | `#` = Jembatan (Beton / Bambu) | `P` = Sawah & Kebun Selatan
- `T` = Hutan Bambu | `C` = Makam Tua (Deep Forest) | `X` = Hutan Terlarang (Forbidden Forest)

```text
   0         1         2         3         4
   012345678901234567890123456789012345678901234567
00 TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT  <- Lereng Bukit Hutan Utara (+14)
02 TTTTTT...TTTTTTTTTT..CCCC..TTTTTT..XXXXXXX..TTTT  <- C: Makam Tua | X: Forbidden Forest
04 TTTTTT...TTTTTTTTT...CCCC...TTTTT..XXXXXXX..TTTT
06 TTTTTTTTTTTTTTTTT....TTTT....TTTT..XXXXXXX..TTTT  <- Deep Forest (+10)
08 TTTTTTT..TTTTTTTT....TTTT....TTTTTT.......~~TTTT  <- Bamboo Forest (+6) & Hulu Sungai
10 TTTTTT...H09.TTTT..BB....J07....TTTT.....~~~TTTT  <- B: Old Banyan | J07: Joglo Sesepuh
12 TTTTT....H09......BB....J07......TTT.....~~.TTTT
14 ...H12......R05.....====....H10.........~~~.TTTT  <- R05: Pos Ronda | H10: Rumah Bata
16 W..H12...=======....S02S....H10...H08..~~~..TTTT  <- W: Gerbang Barat (+6 -> 0)
18 W=======........====S02S====......H08..###..TTTT  <- S02: Village Square & Pendopo | ### Jembatan Beton
20 W=======..V04...====S02S====..M03......~~~V14TTT  <- V04: Warung Bu Sari | M03: Musholla | V14: Warung Kopi
22 .....H12..V04.......====......M03......~~~..TTTT
24 ............J06.....====.........H13...~~~..TTTT  <- J06: Joglo Lurah | H13: Rumah Kayu + Area Cuci
26 ..........F01..J06..====.........H13...~~~..TTTT  <- F01: Family House (Safe Hub)
28 ..........F01.......H11..............~~###..TTTT  <- H11: Rumah Bata Selatan | ### Jembatan Bambu
30 ..........F01.......H11..........PPPP~~~....TTTT
32 ....PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP~~~.....TTTT  <- Sawah & Kebun Bertingkat (-3)
34 ....PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP~~~.....TTTT
36 ....PPPPPPPPPPPPPPPPPPPPPPPPPPPPPP~~~~......TTTT
38 TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT~~~~~~~~TTTT  <- Tepi Hutan Selatan
```

---

## 3. Daftar 14 Bangunan (*Semua Enterable*)

| ID | Nama & Peran | Tipe Arsitektur | Footprint | Posisi Grid `(X, Z)` | Elevasi | Ruangan Interior Utama |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `B01_FamilyHouse` | Rumah Keluarga *(Safe Hub & Puzzle)* | Limasan Tua | `L` + Halaman Luas | `(10..13, 26..30)` | `0` | Teras depan, ruang tamu, 2 kamar tidur, dapur belakang |
| `B02_Pendopo` | Pendopo & Alun-Alun | Pendopo Terbuka | `Pavilion` + Gudang | `(21..24, 17..20)` | `0` | Lantai panggung terbuka (tiang kayu), ruang penyimpanan belakang |
| `B03_Musholla` | Musholla Desa | Bata + Atap Limas | `Rect` + Serambi | `(30..32, 19..22)` | `0` | Tempat wudhu/serambi, ruang sholat utama, ruang toa/penyimpanan |
| `B04_WarungBuSari` | Warung Bu Sari | Toko Kaca + Rumah | `L` | `(11..13, 19..22)` | `+1` | Etalase warung depan, ruang keluarga & gudang belakang |
| `B05_PosRonda` | Pos Ronda Simpang | Kayu Panggung | `Compact` | `(15..16, 14..15)` | `+1` | Dek jaga terbuka, bangku kayu, area kentongan |
| `B06_JogloLurah` | Rumah Joglo Lurah | Joglo Besar | `Courtyard / U` | `(15..18, 23..26)` | `0` | Pendopo kecil, dalem ageng, kamar terkunci (story clue), dapur |
| `B07_JogloSesepuh` | Joglo Sesepuh Utara | Joglo Tua | `U` | `(24..27, 10..12)` | `+2` | Teras kayu tua, ruang utama, ruang belakang menghadap hutan |
| `B08_LimasanTimur` | Rumah Limasan Timur | Limasan | `L` | `(33..35, 16..18)` | `-1` | Teras, ruang tengah, 1 kamar, dapur menghadap sungai |
| `B09_RumahBataUtara` | Rumah Bata Tepi Bambu | Rumah Bata | `Rect` | `(10..12, 10..12)` | `+2` | Teras sempit, ruang tamu, 2 kamar kecil |
| `B10_RumahBataTengah` | Rumah Bata Jalan Utama | Rumah Bata | `L` | `(28..30, 14..16)` | `0` | Teras, ruang tamu, 1 kamar, dapur |
| `B11_RumahBataSelatan` | Rumah Bata Tepi Sawah | Rumah Bata | `Rect` | `(21..23, 27..29)` | `-1` | Teras menghadap sawah, ruang tengah, gudang tani |
| `B12_RumahKayuBarat` | Rumah Kayu Lereng Barat | Rumah Kayu Tua | `Rect` | `(6..8, 14..16)` | `+3` | Teras kayu, ruang utama, bilik belakang |
| `B13_RumahKayuSungai` | Rumah Kayu Tepi Sungai | Rumah Kayu Tua | `L` | `(33..35, 24..26)` | `-2` | Teras, ruang utama, pintu samping ke area cuci sungai |
| `B14_WarungKopi` | Warung Kopi Jembatan | Semi-Permanen Kayu | `Compact` | `(40..41, 19..21)` | `-2` | Konter kopi, bangku panjang, ruang belakang kecil |

---

## 4. Landmark Non-Bangunan & Zona Hutan

1. **`L01_GerbangWening` `(2, 17..20)` — Elevasi `+6` turun ke `+2`:** Gapura beton sederhana dengan papan nama pudar; jalan menurun perlahan membuka pemandangan desa di antara pepohonan.
2. **`L02_VillageSquare` `(19..26, 17..21)` — Elevasi `0`:** Ruang terbuka di tengah desa di depan Pendopo; terasa ramai di pagi hari dan terlalu terbuka (*exposed*) di malam hari.
3. **`L03_OldBanyan` `(20..22, 10..12)` — Elevasi `+3`:** Pohon beringin raksasa di perbatasan desa dan hutan bambu, dikelilingi akar besar dan batu.
4. **`L04_OldCemetery` `(22..27, 2..5)` — Elevasi `+11`:** Makam tua di dalam *Deep Forest* dengan nisan terbaca dan nisan rusak/tak bernama.
5. **`L05_RiverConcreteBridge` `(37..39, 18..19)` — Elevasi `-3`:** Jembatan beton kecil di jalan utama timur.
6. **`L06_RiverBambooFootbridge` `(37..39, 28)` — Elevasi `-4`:** Jembatan bambu sempit menuju kebun/sawah timur.
7. **`L07_RiverWashingArea` `(36, 25..26)` — Elevasi `-5`:** Tangga batu tua tempat mencuci di tepi sungai (area puzzle aliran air & suara gorong-gorong).
8. **`L08_ForbiddenForest` `(33..41, 2..7)` — Elevasi `+12`:** Hutan terlarang dengan jalur samar, minim landmark, dan sisa struktur tak terjelaskan.

---

## 5. Estimasi Jarak & Waktu Tempuh (Walk `12 studs/s` | Sprint `18 studs/s`)

| Rute | Jarak (Studs) | Jalan Santai | Lari (Sprint) | Tujuan Desain |
| :--- | :--- | :--- | :--- | :--- |
| Gerbang Wening → Village Square | ~230 | ~19 dtk | ~13 dtk | Intro atmosferik menurun ke lembah |
| Village Square → Family House | ~130 | ~11 dtk | ~7 dtk | Cukup dekat sebagai *safe hub*, tapi agak terpisah |
| Village Square → Old Banyan | ~110 | ~9 dtk | ~6 dtk | Titik transisi psikologis desa → hutan |
| Old Banyan → Makam Tua (via Hutan Bambu) | ~120 (berkelok) | ~12 dtk | ~8 dtk | Sempit, klaustrofobik, jarak pandang pendek |
| Village Square → Jembatan Beton Timur | ~195 | ~16 dtk | ~11 dtk | Akses ke zona sungai & puzzle air |
| Family House → Sawah Selatan | ~75 | ~6 dtk | ~4 dtk | Area terbuka untuk eksplorasi & orientasi |

---

## 6. Stealth, Cover & Sightline Rules (Khusus Horror)
- **Tidak ada sightline lurus dari ujung ke ujung desa:** Jalan utama agak melengkung/bergeser dan rumah memiliki *setback* tidak rata agar kabut + bangunan + vegetasi memotong pandangan jauh.
- **Cover & Hiding Points (`~40` titik):** Pagar pekarangan, rumpun pisang, gerobak/motor terparkir, tumpukan kayu, parit dangkal, dan sudut ruangan interior (lemari/kolong/balik pintu).
- **Looping Paths (Anti-Dead-End):** Setiap zona utama punya minimal **2 jalur keluar/masuk** (misal dari Sawah Selatan bisa naik lewat jalan tengah atau lewat Jembatan Bambu di Sungai Timur) agar pemain bisa menghindar saat dikejar di malam hari.
