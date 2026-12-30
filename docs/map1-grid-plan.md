# Map 1: Jalan Hutan & Warung Mbah Ningsih — Map Grid Plan (Prolog)

- **Bagian dari:** Book 1 — *Desa Jagad Liya* (1996) (`docs/story-master.md`)
- **Machine-Readable Spec:** `docs/map1-grid.json`
- **Status:** `[PROPOSAL]` — Menunggu persetujuan user sebelum membangun gray-box di Roblox Studio.

---

## 1. Map Contract & Penentuan Ukuran / Lebar

| Parameter | Nilai | Alasan Desain | Status |
| :--- | :--- | :--- | :--- |
| **Mode & Pemain** | Solo / Co-op 1–4 pemain (Prolog: `[RIDING]` motor + eksplorasi kaki) | Sesuai gameplay utama | `[CONFIRMED]` |
| **Ukuran Grid Total** | **`96 x 36 cells`** (`1 cell = 12 studs`) → **`1,152 x 432 studs`** | Bentuk koridor hutan memanjang Barat → Timur yang pas untuk berkendara motor sekaligus hemat memori. | `[PROPOSAL]` |
| **Lebar Jalan Utama** | **`24 studs` (`2 cells` aspal/tanah basah) + `6 studs` bahu jalan tiap sisi** (`Total koridor jalan = 36 studs / 3 cells`) | Cukup lega untuk manuver motor 1996, menyalip genangan air & ranting jatuh, serta menyamai lebar mulut `L09_WestEntranceTunnel` (`TunnelRoadbed = 22 studs`). | `[PROPOSAL]` |
| **Lebar Hutan Kiri–Kanan** | **`120–180 studs` (`10–15 cells`)** di sisi utara & selatan jalan | Cukup dalam untuk menyembunyikan garis batas tebing & memberi ruang bagi **3 kantong eksplorasi (*Roadside Pockets*)** di balik pepohonan. | `[PROPOSAL]` |
| **Tinggi Bangunan** | `14 studs` per lantai (pintu R15 minimal `5 x 7.5 studs`) | Konsisten dengan Map Utama (`docs/map-grid-plan.md`). | `[PROPOSAL]` |
| **Elevasi Organik & Lika-Liku** | Start gunung (`+32`) → turun berliku ke Pos Pantau (`+22`) → lembah berkabut Warung (`+6`) → tanjakan Gubuk (`+12`) → punggungan Gorong-Gorong (`+20`) → Mulut Terowongan (`+14`) | Memberi sensasi jalan pegunungan berkelok *S-curve* 5 tikungan yang memotong garis pandang jauh. | `[CONFIRMED]` |
| **Destruction** | `false` | Fokus ke *riding*, dialog, pencarian *sparepart*, dan *ambience* horor awal. | `[CONFIRMED]` |

---

## 2. Peta Grid ASCII (`96 x 36`, Barat di Kiri → Timur di Kanan)

Legenda:
- `F` = Hutan Lebat & Lereng Tebing (Batas Alami / *Sightline Blocker*)
- `=` = Jalan Hutan Utama (`24 studs` + bahu jalan) | `.` = Jalan Setapak Tanah
- `S` = Spawn Awal Motor (Barat) | `P` = Plang Jalan & Pos Pantau Hutan (`M1_B02`)
- `W` = **Warung Mbah Ningsih & Teras Parkir (`M1_B01`)**
- `G` = **Gubuk Pemeliharaan Jalan & Gudang Bensin (`M1_B03`)**
- `T` = Mulut Barat **`L09_WestEntranceTunnel`** (Pintu Masuk Menuju Desa Jagad Liya)
- `~` = Parit / Aliran Air Hujan Pinggir Jalan | `x` = Rintangan Jalan (Ranting / Genangan / Batu)

```text
   0         1         2         3         4         5         6         7         8         9
   012345678901234567890123456789012345678901234567890123456789012345678901234567890123456789012345
00 FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
03 FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
06 FFFFFFFFFFFFFFFFFFFF..FFFFFFFFFFFFFFFFFFFFF..WWWWWWW..FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF <- M1_B01 Warung Mbah Ningsih (+8)
09 FFFFFFFFFFFFFFFFFFF....FFFFFFFFFFFFFFFFFFFF..WWWWWWW..FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
12 FFFFFFFFFFFFFFFFFF..==..FFFFFFFFFFFFFFFFFFF.....=.....FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
15 FFFFF..======....==....===..........=========...=....======....====............================T <- Jalan Berkelok Menuju Terowongan L09 (+14)
17 S======......====..........=========.........===........====....============..................TT
20 FFFFFFFFFFF~~~~~~..FFFFFFFFFFFFFFFFFFFFFFFF~~~~~~~~~~~FFFFFFFFF..FFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
23 FFFFFFFFFFFFFFFFFF..FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF..FFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
26 FFFFFFFFFFFFFFFFF..PPP..FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF..GGGGGG..FFFFFFFFFFFFFFFFFFFFFFF <- M1_B02 Pos Pantau | M1_B03 Gubuk Jalan
29 FFFFFFFFFFFFFFFFF..PPP..FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF..GGGGGG..FFFFFFFFFFFFFFFFFFFFFFF
32 FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
35 FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
```

---

## 3. Daftar Bangunan & Landmark Map 1

| ID | Nama & Peran | Tipe | Footprint | Posisi Grid `(X, Z)` | Elevasi | Fungsi Gameplay (Prolog) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `M1_L01_StartRoad` | Tikungan Awal Jalan Hutan | Jalan & Gapura Kayu | `6 x 4` | `(0..5, 16..18)` | `+18` | Titik start `[CUTSCENE]` multi-POV motor melaju pelan 20 km/h menembus hujan sore. |
| `M1_L02_RoadSign` | Plang *"Desa Jagad Liya 2 KM"* | Landmark Pinggir Jalan | `2 x 2` | `(18..19, 18..19)` | `+14` | Penanda belokan ke Pos Pantau & momen kabut pertama. |
| `M1_B02_PosPantau` | Pos Pantau / Gardu Hutan Lama | Kayu Panggung | `5 x 4` | `(19..23, 25..28)` | `+13` | Area opsional/awal: lampu minyak padam, jas hujan tua, & bayangan pertama melintas di balik pohon. |
| `M1_B01_WarungMbahNingsih` | **Warung Mbah Ningsih** *(Hub Prolog)* | Warung Kayu + Teras Seng | `7 x 5` | `(46..52, 6..10)` | `+8` | Tempat berteduh dari hujan deras, dialog peringatan Mbah Ningsih, & **NOTE 01 (Kliping Koran 1978)**. |
| `M1_L03_MotorParking` | Dekat Warung Mbah Ningsih | Pinggir Jalan / Pelataran | `4 x 3` | `(48..51, 11..13)` | `+8` | Titik motor mogok kehabisan bensin (`Fuel = 0%`) di akhir cutscene — **titik awal player mulai playable**. |
| `M1_B03_GubukJalan` | Gubuk Pemeliharaan & Gudang | Semi-Permanen Kayu/Seng | `6 x 4` | `(66..71, 25..28)` | `+10` | Lokasi puzzle jalan kaki di tengah hujan: mencari **Busi Cadangan** & **Bensin Eceran** (terhalang gembok/papan rapuh). |
| `M1_L04_BrokenBridgeCulvert` | Gorong-Gorong & Longsoran Kecil | Jembatan Jalan Hutan | `4 x 3` | `(75..78, 15..17)` | `+11` | Rintangan kecil saat berkendara segmen 2 (genangan dalam & batu runtuh di bahu jalan). |
| `M1_L05_TunnelApproach` | Mulut Barat `L09_WestEntranceTunnel` | Terowongan Beton (`22 studs`) | `4 x 4` | `(92..95, 15..18)` | `+14` | Gerbang akhir Map 1 yang langsung menyambung ke Desa Jagad Liya. |

---

## 4. Alur Perjalanan & Estimasi Waktu (`[RIDING]` + Jalan Kaki)

| Segmen | Mode | Jarak Jalan | Estimasi Durasi | Catatan UX |
| :--- | :--- | :--- | :--- | :--- |
| `M1_L01_StartRoad` → `M1_L03_MotorParking` *(Warung)* | `[CUTSCENE]` Multi-POV *(Motor pelan `20 km/h` / `17.4 studs/s`)* | ~`722 studs` *(berkelok)* | ~`43–46 dtk` | Kamera berganti sudut (belakang 3/4, kanan-kiri environment, overhead/atas, depan 3/4) hingga motor mogok kehabisan bensin dekat Warung Mbah Ningsih → baru playable. |
| Eksplorasi Warung + Pos Pantau + `M1_B03_GubukJalan` *(Cari Busi & Bensin + NOTE 01)* | Jalan kaki (`12 studs/s`) + Dialog | ~`950 studs` *(PP)* | ~`15–18 mnt` | Hujan deras, senter, petunjuk dari Mbah Ningsih, penampakan sekelibat di balik hutan. |
| `M1_L03_MotorParking` → `M1_L05_TunnelApproach` *(Masuk L09)* | `[QTE]` → `[RIDING]` *(~42 studs/s)* | ~`560 studs` *(berkelok)* | ~`15–20 dtk` | Menyalakan motor, menerobos kabut & genangan menuju terowongan ke Desa Jagad Liya. |

---

## 5. Aturan *Sightline* & Atmosfer Hutan
- **Tidak ada garis pandang lurus dari Start ke Warung maupun dari Warung ke Terowongan:** Jalan sengaja dibuat **berkelok S-curve** (`Z = 17` naik ke `Z = 13` turun lagi ke `Z = 18` lalu naik ke `Z = 15`), sehingga lampu warung baru terlihat muncul perlahan di tikungan ke-2, dan mulut terowongan baru terlihat setelah melewati tanjakan akhir.
- **Batas Tebing & Hutan (`120–180 studs` di kiri-kanan):** Dinding lereng + pepohonan rapat mencegah player keluar ke area kosong tanpa *invisible wall* yang terasa kaku.
