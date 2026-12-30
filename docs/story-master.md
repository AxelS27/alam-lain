# STORY MASTER — BOOK 1: *DESA JAGAD LIYA* (1996)

> **Status:** Master Naskah Cerita, Lore & Director's Beat Sheet (v2.9 — Revisi Kanon Act 2–Epilog: Mas Darma Selamat di Act 2, Act 3 Labirin & Penumbalan Laras di `Goa Sela`, Act 4 Kirab Ratu + Pengorbanan Mas Darma, & Epilog Pemeriksaan Polisi + Pemakaman Mas Darma)
> **Seri Antologi:** **Book 1 dari 4** (*Catur Penguasa Mata Angin Nusantara*) — **Penguasa Selatan (*Kidul* / Jawa)**
> **Latar Waktu:** **Jumat, 18 Oktober – Minggu, 20 Oktober 1996** — Jawa Tengah Pedalaman
> **Target Durasi Gameplay:** **± 3,5 Jam (205–230 Menit)** (Map 1 Jalan Hutan, Map 2 Desa Jagad Liya + Dusun Selatan + Pulau Timur, Map 3 Labirin Gelap `Goa Sela`, & *Dynamic Paranoia*)
> **Blueprint Teknis Eksplorasi:** Lihat [docs/exploration-design.md](exploration-design.md) untuk matriks 34 bangunan (`3` Map 1 + `31` Map Utama termasuk `D01–D05`), urutan objektif, rintangan, *anti-sequence-break*, `NpcBehaviorService`, dan `HorrorDirector`.
>
> **Panduan Label Adegan di Bagian II (Main Story):**
> - `[BLACK SCREEN + TEXT]` — Layar hitam dengan teks ketikan/naratif + efek suara (*audio cue*)
> - `[CUTSCENE]` — Adegan sinematik kamera terkunci & dialog penuh
> - `[RIDING]` — Berkendara motor interaktif (*playable driving* menyusuri jalan hutan & masuk desa)
> - `[EXPLORATION]` — Penjelajahan bebas terarah, wawancara, inspeksi, & *notes*
> - `[PHOTO / DOC]` — Quest dokumentasi jurnalistik wajib memakai **Kamera Film 35mm** (foto liputan, bukti kejanggalan, arsip, & perbandingan *Before–After*)
> - `[PUZZLE / LOCK]` — Pembukaan jalur alami (*Obeng, Kapak, Bolt Cutter, Katup, Sumur, Segel*)
> - `[STEALTH]` — Mengendap, matikan senter, bersembunyi di *cover* / dalam bangunan
> - `[QTE]` — *Quick Time Event* interaktif (tekan cepat / tahan ritmis / arah menghindar)
> - `[CHASE]` — Lari berkejaran intens dengan rintangan aktif

---

# BAGIAN I: LORE MASTER (FONDASI DUNIA)

## 1.1 Semesta 4 Book (*Catur Penguasa Mata Angin*) & Hakikat *Jagad Liya*
Game ini merupakan **Book 1** dari empat kisah horor Nusantara yang terikat oleh satu mitologi purba tentang **Empat Penguasa Penjuru Mata Angin**:

| Book | Wilayah & Budaya | Arah Mata Angin | Penguasa / Tema |
| :--- | :--- | :--- | :--- |
| **Book 1 *(Sekarang)*** | **Jawa** *(Desa Jagad Liya)* | **Selatan (*Kidul*)** | **Sang Ratu Pedut Kidul** — Kraton kabut ghaib di balik lembah, perjanjian panen, gamelan & sesajen. |
| **Book 2** | **Sunda** *(Tanah Pasundan)* | **Barat (*Kulon*)** | Penguasa arah senja — hutan larangan (*leuweung*), gunung berkabut & sungai barat. |
| **Book 3** | **Bali** | **Timur (*Wetan*)** | Penguasa arah terbit matahari — pura batas suci/terlarang & kekuatan timur. |
| **Book 4** | **Kalimantan** *(Borneo)* | **Utara (*Lor*)** | Penguasa rimba utara — sungai besar & roh hutan belantara tertua. |

Dalam bahasa Jawa, **Jagad Liya** berarti *"Dunia Lain"*.

Jauh sebelum desa ini berdiri, lembah berhutan bambu tersebut merupakan wilayah kekuasaan kerajaan ghaib selatan bernama **Kraton Jagad Liya**, dipimpin entitas purba yang dalam serat lama disebut **Sang Ratu Pedut Kidul** *(Penguasa Kabut Selatan)*. Kraton ini tidak berada di tempat yang terpisah secara jarak, melainkan **menempati ruang yang sama pada lapisan dimensi yang berbeda**—sebuah cermin kelam dari lembah tempat manusia berpijak.

Sungai Timur (`X = 1894..2014`) sejak dahulu membelah wilayah menjadi dua daratan: **Daratan Utama (Desa)** dan **Pulau Kecil Timur (`EastFarBankSettlement`)** yang berbatasan langsung dengan lereng hutan timur. Ketika kabut tipis turun dari utara dan aliran sungai melemah, batas antara dunia manusia dan *Jagad Liya* menipis.

## 1.2 Perjanjian Panen Abadi (*Perjanjian Sela*)
Leluhur pendiri desa (*Cikal Bakal*) sengaja mengikat **Perjanjian Sela** dengan penghuni *Jagad Liya* saat membangun pemukiman di lembah:
1. **Imbalan bagi Manusia:** Tanah sawah lembah (*Sawah Selatan*) dijamin subur sepanjang masa—air tidak pernah kering, hama tidak merusak, dan panen tetap berlipat meski daerah lain paceklik.
2. **Syarat bagi Kraton:** Setiap **15 tahun sekali** (*limolas taun*), Kraton Jagad Liya berhak "memanggil" satu anak yang memiliki kepekaan batin untuk ditarik masuk sebagai *Pengiring Abadi* (*Pinilih*).
3. **Kewajiban Warga (*Ritual Sedekah Batas*):** Setiap kali satu anak hilang terpanggil, warga **dilarang mencarinya ke utara**. Sebaliknya, seluruh warga wajib berkumpul diam-diam di malam hari untuk menggelar **Ritual Sedekah Batas**—memanjatkan ujub pengakuan bahwa anak tersebut "diikhlaskan" demi menutup kembali gerbang dimensi agar penghuni Kraton tidak meluap ke desa.

## 1.3 Garis Waktu Sejarah Desa (1951 – 1996)

| Tahun | Peristiwa | Dampak terhadap Cerita Utama |
| :--- | :--- | :--- |
| **± Abad 19** | Leluhur menanam batu patok batas (*Punden*) di tepi sungai & mengikat *Perjanjian Sela*. | Sawah lembah makmur; tradisi ritual rahasia dimulai. |
| **1951** | **Siklus ke-1 (Tercatat):** Anak pertama hilang di dekat `L03_OldBanyan`. | Warga membungkam kasus; nisan pertama bertanda *Pinilih (1951)* ditanam di `L04_OldCemetery`. |
| **1966** | **Siklus ke-2:** Putra seorang guru `B15_SDDesa` hilang. Sang guru nekat menyusup ke hutan utara saat warga ritual. | Sang guru hilang; hanya tasnya ditemukan dekat `OldWell_Rim`. Warga makin takut pada orang luar. |
| **1978** | **Proyek Bendungan (`RiverDam_3D`) & Terowongan (`L09`):** Pekerja proyek membongkar batu patok kuno di dasar sungai timur. | Segel batas dunia melemah permanen. Sisi **Pulau Kecil Timur** dikarantina/ditutup jembatan betonnya malam hari. |
| **1981** | **Siklus ke-3:** **Ratna (9 thn)**, adik **Mas Darma**, terpanggil ke dekat sungai lalu lenyap. | Keluarga Darma dipaksa menandatangani surat "hanyut di bendungan". Dendam & rasa bersalah Darma lahir di sini. |
| **1996** | **Siklus ke-4 (Game Dimulai):** **Laras (8 thn)**, putri **Bu Lastri**, hilang. Surat kaleng anonim + kliping 1966 & 1981 masuk ke meja redaksi **Raka Pratama**. | Raka dikirim meliput "misteri desa terpencil"—tepat 15 tahun setelah 1981. |

## 1.4 Profil Karakter Kunci

- **Raka Pratama (26 thn — MC / Player):** Jurnalis investigasi muda tahun 1996. Membawa **Kamera Film 35mm**, **Perekam Kaset Mikro**, **Buku Saku**, **Senter**, dan **Peta Kertas**.
- **Mbah Ningsih (65–70 thn — Penjaga Warung Map 1):** Mantan warga Desa Jagad Liya yang keluar sebelum terowongan 1978 selesai dibangun karena menolak menyaksikan tumbal ke-3.
- **Pak Warsito (Mandor Jalan Map 1 — `M1_B02_PosPantau`):** Mandor pemeliharaan jalur hutan & terowongan; saksi langsung padamnya lampu Terowongan Barat dan suara gamelan samar menjelang maghrib.
- **Mas Darma (34 thn — Mekanik `B17_BengkelMotor`):** Kakak dari **Ratna (korban 1981)**. Hangat, praktis, satu-satunya warga yang menolong Raka dengan tulus. **Tetap hidup melewati seluruh Act 2**, nekat menyusul menembus celah goa demi menebus penyesalan tahun 1981, dan **gugur sebagai pahlawan di klimaks Act 4** di Alam Lain (*Jagad Liya*) demi meloloskan Raka dan Laras kembali ke alam normal.
- **Bu Lastri (32 thn — Ibu Laras, `B01_FamilyHouse`):** Pendatang yang menikah dengan warga desa; tidak terikat doktrin adat sehingga curiga pada alasan "Laras hanyut".
- **Bu Sari (`B04_WarungBuSari`):** Pemilik warung pusat desa yang ramah saat sore, namun menyimpan catatan belanja sesajen untuk Balai Desa.
- **Pak Lurah Suroto (`B06_JogloLurah` & `B16_BalaiDesa`):** Kepala desa yang tertekan; menganggap pembungkaman adalah satu-satunya cara menyelamatkan ratusan warga lain.
- **Mbah Wiro (`B07_JogloSesepuh`):** Sesepuh/juru kunci yang paling memahami naskah *Perjanjian Sela* dan cara membuka maupun menutup `L08_ForbiddenRuins`.
- **Pak Slamet (`B05_PosRonda_3D`):** Penjaga pos ronda malam desa; tegas menjaga jam malam pukul 18.00 dan memperingatkan pendatang agar tidak menoleh jika mendengar panggilan dari kabut.
- **Laras (8 thn — Putri Bu Lastri, Anak Hilang):** Anak perempuan peka batin yang lembut dan sering menggambar "istana di balik kabut".

---

# BAGIAN II: MAIN STORY & GAMEPLAY FLOW (2,5 – 3,5 JAM | 100% MAP)

## Mekanik Pendukung, Dinamika Horor & Progresi Cuaca (*Weather Arc*)
1. **Kamera Film 35mm (`Documentation, Evidence, Flash & Supernatural Reveal`):** Alat utama identitas Raka sebagai wartawan 1996. Dipakai menjalankan **Quest Dokumentasi Jurnalistik wajib (`DOC-01` – `DOC-05`)** sejak pertama kali tiba di desa (foto *establishing* desa & longsoran, bukti kejanggalan, arsip terlarang, hingga perbandingan horor *Sore vs Malam* yang tersimpan di **Log Liputan / Journal**). Di Act 2–4, kilatan *flash* kamera juga dapat **membutakan/menghentikan entitas selama 2,5 detik** serta memicu ***Camera Flash Reveal*** di lorong gelap tertentu (`B15_SDDesa`, `B20_RumahLimasanUtara`) yang menampakkan siluet/petunjuk tak kasatmata selama `0,16 detik`—jumlah *roll film* terbatas sehingga mendorong eksplorasi rumah-rumah warga (`B06`, `B08`, `B11`, dll.). *(Catatan desain: jepretan untuk target Quest Dokumentasi tetap terjamin selama ada film atau cadangan 1 frame khusus bukti).*
2. **HT (Walkie-Talkie) Tuning:** Dipakai mengobrol dengan Mas Darma (Act 1–2), lalu berubah menjadi alat pendeteksi anomali (bunyi statis/gamelan makin keras saat mendekati celah atau makhluk *Jagad Liya* di Act 3–4, serta menerima gangguan statis dinamis dari `HorrorDirector`).
3. **Hold Breath & Cover QTE:** Saat sembunyi di lemari, bawah meja, atau rumpun pisang/gubuk sawah, jika entitas melintas dekat, muncul QTE tahan napas agar posisi tidak ketahuan.
4. **Lentera Pusaka vs Senter:** Senter jarak jauh berguna di gelap biasa; **Lentera Pusaka** (diisi minyak tanah dari `B09_RumahBataUtara`) wajib untuk menembus kabut *Pedut* yang memutar balik arah jalan (*Looping Fog* di `L03_OldBanyan` & Act 4).
5. **AI `HorrorDirector` (*Dynamic Ambient Paranoia* — Di Luar Skrip Story):** Berjalan otomatis dari Act 1 Petang hingga Act 4 dengan *Tension & Cooldown Budget* (otomatis *pause* saat cutscene/dialog/chase) agar eksplorasi indoor maupun outdoor selalu terasa diawasi tanpa hantu yang terus-terusan nge-camp: memunculkan sosok putih/siluet di kejauhan (`55–120 studs`) yang lenyap saat disenter, langkah kaki tambahan `0,35 detik` di belakang punggung, ketukan jendela & langkah lantai atas (`B06`/`B10`), suara gamelan/kentongan/bisikan acak, serta rasio **80% paranoia psikologis / 20% ancaman nyata** (aturan *"Jangan Noleh!"* atau matikan senter/flash kamera). Dalam mode co-op 1–4 pemain, sebagian halusinasi jauh dirender *client-local* (hanya terlihat oleh 1 pemain) untuk membangun ketegangan tim.
6. **NPC Interaktif & *Escort* (`NpcBehaviorService`) + Anti-*Sequence-Break* Alami:** NPC utama benar-benar berjalan kaki mendampingi/memandu player (Mas Darma menuntun dari `B18` ke `B17` & lari bersama di Act 2B–2C; Bu Lastri mengantar ke pintu kamar Laras di `B01`; Pak Slamet berpatroli membawa senter di Act 1 Petang; Laras ikut berlari di *Final Escape* Act 4), sementara warga ambient aktif di sore hari lalu lenyap total pukul 20.15. Semua celah eksplorasi awal (*sequence-break*) dikunci secara logis sesuai lore tanpa tembok transparan kaku: arus deras & dingin es sungai timur sebelum bendungan ditutup, gerbang rantai `L05`, bambu tumbang `L06`, *Looping Fog* di `L03_OldBanyan`, pagar sawah, serta pintu rumah warga yang terkunci normal dengan respon hidup di sore hari.

### Peta Waktu Eksak, Tanggal & Cuaca (*18–20 Oktober 1996 — Dynamic Weather & Lighting Progression*)
> **Kontinuitas Waktu (Wajib Konsisten di Semua Dialog & Jam Dinding):** Raka memasuki `L09_WestEntranceTunnel` pada **Jumat, 18 Oktober 1996 sekitar pukul 18.00 WIB**, pingsan di mulut keluar terowongan karena kabut dingin, ditemukan Mas Darma menjelang maghrib, lalu demam berat semalaman hingga baru siuman keesokan sorenya pada **Sabtu, 19 Oktober 1996 pukul 15.30 WIB** (~21,5 jam kemudian). Seluruh siklus 15 tahunan jatuh pada musim hujan akhir tahun (`1966` di bulan November; `17 Okt 1981` Ratna → `18–20 Okt 1996` Laras).

| Babak & Sub-Act | Hari & Tanggal (1996) | Jam Eksak (WIB) | Cuaca & Atmosfer | Fungsi Gameplay & Emosi |
| :--- | :--- | :---: | :--- | :--- |
| **Prolog** *(Map 1)* | **Jumat, 18 Oktober 1996** | **17.44 – 18.05** *(Terkunci)* | **Gerimis (`Drizzle`) + Kabut Tipis** | Senja muram saat motor mogok di Warung Mbah Ningsih, cari bensin, masuk terowongan menjelang maghrib lalu pingsan (~18.05). |
| **Act 1A** *(Kamar `B18` & Drone)* | **Sabtu, 19 Oktober 1996** | **15.30 – 15.45** | **Cerah Lembap Pasca-Hujan (Hangat)** | Raka siuman hampir sehari penuh kemudian (~21,5 jam); jam dinding `15:30` memperjelas pergantian hari. |
| **Act 1B** *(Escort `B17` & `DOC-01`)* | **Sabtu, 19 Oktober 1996** | **15.45 – 16.10** | **Cerah Lembap + Genangan Air** | Cek kendaraan di bengkel Mas Darma, foto longsoran `L09` & suasana desa sore yang hidup. |
| **Act 1C** *(`B01` Bu Lastri & `SQ-04`)* | **Sabtu, 19 Oktober 1996** | **16.10 – 16.45** | **Sore Hangat Menjelang Senja** | Wawancara Bu Lastri, kamar Laras (`NOTE 02`), dan tugas bengkel `B12` (`SQ-04`). |
| **Act 1D** *(`SQ-02/03/05`, `DOC-02`, Lurah)* | **Sabtu, 19 Oktober 1996** | **16.45 – 18.00** | **Sore → Senja Jingga (Menuju Maghrib)** | Keliling pusat desa, bersihkan makam `L04` sebelum digembok jam 18.00, rapikan musholla, hadap Pak Lurah. |
| **Act 1E** *(Stealth `B16` & `B15_SDDesa`)* | **Sabtu, 19 Oktober 1996** | **18.15 – 20.15** | **Petang Gelap → Malam Awal** | Patroli senter Pak Slamet, penyusupan arsip `B16`, & *First Indoor Horror* di `B15_SDDesa`. |
| **Act 2A** *(Desa Kosong & Penari Merah)* | **Sabtu, 19 Oktober 1996** | **20.15 – 21.25** | **Hening Mendung Pekat (Kering)** | Desa sepi total karena warga pergi menumbalkan Laras; rumah kosong (`B06`, `B19`, `B08`), Chase Penari Merah, `B09` & Kapak. |
| **Act 2B** *(Sawah, Sungai & Pulau Kecil)* | **Sabtu, 19 Oktober 1996** | **21.30 – 23.30** | **Hujan Deras + Petir Menyambar** | Dusun Selatan (`D01–D05`), sawah petir, Pulau Kecil, `B10`, operasi `RiverDam_3D` & `B25` **bersama Mas Darma (keduanya selamat!)**. |
| **Act 2C** *(Batas Utara & Segel Mulut Goa)* | **Sabtu–Minggu, 19–20 Okt 1996** | **23.30 – 01.15** | **Hujan Reda → Kabut Dingin (*Pedut*)** | Menembus *Looping Fog* `L03` pakai Lentera Pusaka (`B03`, `B20`, `B07`, `L04`, `L08`) untuk membuka segel luar `MulutGoaSela`. |
| **Act 3** *(Map 3: Labirin & Ritual `Goa Sela`)* | **Minggu, 20 Oktober 1996** | **01.15 – 02.30** | **Gulita Total Bawah Tanah (`Brightness = 0`)** | Masuk `MulutGoaSela` (runtuh di belakang), tembus **Maze 3 Sektor**, tiba di ujung goa (`Watu Sela`) saat Laras ditumbalkan warga → jiwa Laras & Raka tersedot ke Alam Lain. |
| **Act 4** *(*Jagad Liya* — 4A & 4B)* | **Minggu, 20 Oktober 1996** *(Tak Berwaktu)* | **~02.30 – 05.15** | **Mist Tebal + Gerimis Abu / Kilat Bisu** | Alam Lain: **Cutscene Sang Ratu diarak prajurit**, selamatkan Laras, dikejar prajurit, kabur gagal/terpojok, & **Mas Darma berkorban** meloloskan Raka & Laras ke alam normal. |
| **Epilog** *(*Garis Polisi & Pusara Terakhir*)* | **Minggu–Senin, 20–21 Okt 1996** | **05.30 → Pagi** | **Cerah Teduh Pasca-Badai** | Seluruh warga desa diperiksa/diamankan polisi atas bukti foto Raka; Raka, Bu Lastri & Laras di makam (`L04`) mengantarkan Mas Darma untuk terakhir kalinya. |

### Sistem HP, *Lives* (`Bandage` / `ReviveKit`) & Aturan Penampakan Horor
> **Prinsip Utama Horor:** Entitas **tidak pernah** berkeliaran terang-terangan di depan kamera seperti monster biasa. Penampakan bersifat **sekelibat (*glimpse*), siluet dari kejauhan, di balik jendela/kabut, atau sekilas saat petir/lampu berkedip**. *Full-screen jumpscare* dibatasi **maksimal 1–2 kali saja** di momen paling klimaks (terutama saat *Final Escape* Act 4).

**6 Pemicu Berkurangnya HP (Agar `Bandage` & `ReviveKit` Tetap Krusial):**
1. **Luka Fisik & Lingkungan (Act 1–3):** Tersangkut paku/kaca saat membongkar papan SD, korsleting panel listrik saat hujan, papan jembatan rapuh (`L06`), atau gagal QTE memutar katup `RiverDam_3D` / membuka pintu macet.
2. **Kabut *Pedut* & Dingin Ekstrem (*Environmental Drain* — Act 2B–4):** Berada terlalu lama di zona kabut tebal tanpa cahaya **Lentera Pusaka** menyebabkan napas membeku & HP turun perlahan (*Damage over Time*).
3. **Tatapan Terlalu Lama (*Gaze Dread*):** Jika player terus menatap siluet gelap yang diam mengawasi dari kejauhan (atap rumah, pematang sawah, celah pohon) tanpa memutus pandangan atau mematikan senter, layar mulai berdenging dan HP terkuras.
4. **"Jangan Noleh!" (*Audio Lure Trap* — Act 2–3):** Sesuai peringatan Mbah Ningsih, saat terdengar suara tangisan anak kecil atau suara panggilan di belakang punggung di tengah kabut, jika player menoleh atau mendekati suara palsu itu, muncul sambaran bayangan sekelibat (0,2 detik) + serangan dingin tak kasatmata (`-35 HP`).
5. **Gagal *Stealth* / QTE Tahan Napas:** Jika ketahuan di jarak dekat saat bersembunyi atau gagal QTE, lampu senter mati seketika + efek cakaran/dorongan dingin dari belakang (`-30 HP`), lalu sosoknya langsung menghilang kembali ke kabut (tetap misterius, tidak *face-to-face* lama).
6. **Jebakan Akar & Klimaks *Jumpscare* (Act 3–4):** Akar hidup di sekitar `L08_ForbiddenRuins` saat salah langkah, serta **1–2 momen *jumpscare* utama** (termasuk wujud penuh *Sang Ratu Pedut Kidul* di penghujung *Final Escape* Act 4 yang bisa memicu kebutuhan **Bandage** maupun menghabiskan **Lives / `ReviveKit`** jika gagal QTE).

---

## PROLOG — *Senja di Jalan Hutan* (Map 1 | Jumat, 18 Oktober 1996 · 17.44–18.05 WIB | ~15–20 Menit)
**Cuaca & Waktu:** `17.44 Sore Mendung — Gerimis (Drizzle) & Kabut Tipis [WeatherLocked & TimeLocked]`

1. **`[BLACK SCREEN + TEXT]`** *(Hening + Ambient Hujan — Tanpa Narator)*
   - Layar hitam dengan 3 beat teks ketikan:
     - Beat 1: *"Namaku Raka Pratama, umur 26 tahun. Aku bekerja sebagai wartawan di sebuah koran lokal."*
     - Beat 2: *"Beberapa hari lalu, seorang anak kecil hilang begitu saja di Desa Jagad Liya. Tanpa jejak, tanpa kabar... seolah ditelan malam."*
     - Beat 3: *"Sore ini hujan turun makin deras di sepanjang jalan hutan menuju desa itu. Entah kenapa perasaanku tidak enak... tapi aku harus melihat sendiri apa yang sebenarnya terjadi di sana."*
2. **`[CUTSCENE]`** *(Multi-POV Perjalanan Motor 20 km/h & Mogok Kehabisan Bensin di Depan Warung Mbah Ningsih)*
   - Langsung masuk ke **cutscene sinematik multi-POV** (tanpa kendali manual dulu) memperlihatkan Raka mengendarai motor klasik tahun 1996 secara **pelan (~20 km/h)** menyusuri jalan berkelok hutan Map 1 di tengah gerimis sore sambil bergumam *(voice-over TTS Raka)*.
   - Kamera berganti sinematik (6 sudut: establishing 3/4, side-tracking kanan & kiri, overhead lembah berkabut, front 3/4, dan framing warung).
   - Mendekati cahaya lampu hangat **Warung Mbah Ningsih**, mesin brebet (*"Lho... kenapa brebet-brebet?"*) lalu **mogok total karena kehabisan bensin (`Fuel = 0%`)** (*"Aduh, bensinnya habis... untung di depan ada warung."*).
   - **Titik Awal Playable:** Raka turun di samping motor, objective pertama langsung mengarah ke **`AREA WARUNG`** (`Prolog_CariBantuanWarung`).
3. **`[EXPLORATION, MINI-TASK & PUZZLE]`** *(Warung Mbah Ningsih ↔ Area Gubuk Hutan)*
   - Player masuk ke **Warung Mbah Ningsih**, mengobrol secara dinamis dengan **Mbah Ningsih** & **Pak Karno** (siapa pun yang diajak bicara duluan memperkenalkan diri terlebih dahulu tanpa dialog berulang).
   - **Tugas Terintegrasi Main Quest (`SQ-01` — Sapu Teras & Kayu Warung):** Sebelum memberi petunjuk lokasi bensin, Mbah Ningsih meminta Raka membantu mengambil **Sapu Lidi**, menyapu daun basah di teras, dan merapikan kayu bakar di samping warung. Saat menyapu di bawah bangku panjang, tersingkap **Kelereng Retak & `NOTE 01` (Kliping Koran 1978)**.
   - Raka kembali melapor ke Mbah Ningsih → Mbah Ningsih memperingatkan pantangan beringin utara & memberi **`1 Bandage`**, lalu Pak Karno/Mbah Ningsih mengarahkan ke area **Gubuk Hutan (`M1_B03_GubukJalan`)** untuk mencari **Bensin Eceran (`FuelCan`)** (`Prolog_CariBensin`).
   - **Rintangan Kunci Gubuk & Cutscene Pak Warsito (`M1_B03_GubukJalan` ↔ `M1_B02_PosPantau`):** Pintu `M1_B03_GubukJalan` terkunci gembok (`GubukDoor`), dengan catatan fisik (`GubukKeyNote`) tertempel di dinding luar yang menyebut kunci ditaruh di meja **Pos Pantau (`M1_B02_PosPantau`)**. Sebelum kunci diambil, suara *kresek-kresek* samar sudah terdengar dari semak barat. Saat Raka mengambil **`GubukKey`** di Pos Pantau, terpicu **cutscene first-person horor (~10,6 dtk)**: zoom-in pelan ke semak kosong yang bergoyang + langkah kaki mendekat, lampu pos mendadak padam hingga Raka mendongak ke bohlam mati, lalu kamera menoleh turun tepat ke **Pak Warsito** (Mandor Jalan) disambar kilat dan petir kencang sebelum lampu kembali menyala. Ternyata ia baru selesai buang air kecil di semak dan lampu pos memang sudah tua; ia mengizinkan Raka mengambil bensin sambil memperingatkan soal warga desa yang buru-buru keluar, lampu Terowongan Barat yang sering padam sendiri, dan suara gamelan samar semalam (*"jangan berhenti di tengah terowongan"*).
   - Player kembali ke **Gubuk Jalan**, membuka gembok pintu dengan `GubukKey`, mengambil **`FuelCan`** di dalam gubuk, lalu **kembali ke motor depan warung** (`Prolog_KembaliKeMotor`), mengisi tangki, dan lanjut menuju **Terowongan Barat (`Prolog_MenujuTerowongan`)**.
4. **`[QTE → RIDING]`** *(Hidupkan Motor & Terobos Terowongan Barat)*
   - Player melakukan *kick-starter* motor lewat **`[QTE]`** ritmis hingga mesin menyala kembali, lalu **mengendarai motor lagi** menembus hujan & kabut menuju gerbang **Terowongan Barat (`L09_WestEntranceTunnel`)**.
   - **Cutscene Akhir Prolog & *Fake-Out* First-Person Terowongan (`TunnelCutsceneCorridor_1978`):** Setelah kendaraan masuk ke gelapnya terowongan, montase udara + *Title Card* **`DESA JAGAD LIYA`**, layar menggelap penuh disertai tawa Kuntilanak jauh sehingga player mengira Prolog sudah berakhir. Setelah 1,5 detik hening total, layar **tiba-tiba terbuka kembali dalam POV First-Person** di dalam lorong batu 1978 yang gelap dan berkabut: lampu-lampu terowongan padam satu per satu, suara gamelan samar terdengar dari belakang, Raka refleks menoleh ke belakang melihat **siluet hitam berdiri diam di bawah satu bohlam terakhir yang berkedip** sebelum *klak!* padam total. Raka panik menoleh balik ke depan (*"Astaghfirullah... jangan berhenti!"*), mesin sempat brebet & lampu kendaraan meredup sejenak sebelum ia tancap gas makin dalam menembus kegelapan pekat dan kabut dingin terowongan.
5. **`[BLACK SCREEN + AUDIO CUE]`** *(Pingsan di Dekat Mulut Keluar Goa/Terowongan)*
   - Begitu memasuki kegelapan ujung terowongan, layar *fade to black* total: terdengar mesin kendaraan batuk-batuk lalu mati, decit ban di tanah basah, napas Raka terengah terkena hawa kabut dingin, denging telinga (*tinnitus*), lalu hening sepenuhnya.
   - Teks singkat muncul di layar hitam:
     - *"Di ujung terowongan, napasku terasa sesak oleh kabut dingin... sebelum semuanya gelap total."*
     - *"Bau minyak kayu putih dan asap rokok kretek menyambut saat mataku perlahan terbuka."*
   - *(Transisi langsung ke Map Utama — `MapTransitionService:TransitionToVillage` — di dalam kamar rumah Mas Darma.)*

---

## ACT 1 — *Desa yang Hidup, Namun Bungkam* (Sabtu, 19 Oktober 1996 · 15.30–20.15 WIB | ~45–50 Menit)
**Cuaca & Waktu:** `15.30 Sore (Keesokan Hari) — Hujan Semalam Sudah Reda (Lembap, Genangan Air di Aspal, Cahaya Sore Hangat)`
**Cakupan Map:** `B18_RumahTigaLantaiB` *(Rumah Mas Darma — 1 Lantai, lega untuk 1–4 pemain)*, `B17_BengkelMotor`, `B12_RumahKayuBarat`, `B01_FamilyHouse`, `B04_WarungBuSari`, `B05_PosRonda_3D`, `B02_Pendopo_3D`, `B16_BalaiDesa`, `B06_JogloLurah`, `B15_SDDesa`.

1. **`[EXPLORATION]`** *(Bangun di Kamar Tidur Rumah Mas Darma — `B18_RumahTigaLantaiB`, Dekat Gerbang)*
   - Layar *fade-in* pelan dengan efek mata berkedip; Raka (dan tim hingga 4 pemain) terbangun di kamar tidur yang luas di rumah milik **Mas Darma** (`B18_RumahTigaLantaiB`, dekat gerbang desa dan hanya ~110 studs dari bengkel `B17_BengkelMotor`).
   - **Monolog Batin Raka (`Thought`) Saat Baru Sadar:** Begitu mata terbuka dan bangkit dari dipan, Raka bergumam dalam hati dengan bingung:
     - *"Ugh... kepalaku berat banget... Aku di mana ini?"*
     - *"Bukannya terakhir aku masih di dalam terowongan ya? Bagaimana aku bisa sampai di kamar ini..."*
   - **Objektif Awal Act 1 (`Act1_CariTahuKeberadaan` — Tanpa Spoiler Pemilik Rumah):**
     - *"Cari tahu di mana kamu berada"* — langkah natural: (1) Periksa sekeliling kamar, lalu (2) Keluar dari kamar untuk mencari tahu tempat apa ini. *(Objektif sengaja tidak menyebut "pemilik rumah" atau "Mas Darma" karena Raka belum tahu sama sekali di mana ia berada.)*
   - Player diberi kebebasan **mengeksplorasi kamar sebentar (~1–2 menit)** untuk *environmental storytelling*:
     1. **Gelas Teh Hangat & Botol Minyak Kayu Putih di meja samping dipan** — masih hangat dan menyambung langsung dengan teks pembuka (*"Ada teh hangat sama minyak kayu putih... berarti ada yang menolongku?"*). *(Kamera 35mm & Senter tetap aman terpasang di inventory/holster Raka.)*
     2. **Jam Dinding di kamar** — menunjukkan waktu sudah berganti ke sore hari berikutnya (*"Jam setengah empat sore? Sudah berapa lama aku tidak sadar?"*).
     3. **Foto Usang di Dinding/Meja (*Foreshadowing Halus*)** — foto pudar anak perempuan berseragam SD era 1980-an (**Ratna**, adik Mas Darma yang hilang tahun 1981), belum dijelaskan sekarang (*"Foto siapa ini? Kelihatannya sudah lama sekali..."*).
     4. **Jendela Kayu Kamar** — mengintip keluar, terlihat jalan desa yang basah pasca-hujan (*"Kayaknya aku sudah keluar dari terowongan... tapi ini rumah siapa?"*).
   - **Trigger Pintu Keluar:** Begitu Raka mendekati dan mencoba membuka **pintu kamar** untuk keluar mencari tahu tempat apa ini, pintu terbuka dan **Mas Darma** muncul menyambut sambil mengelap tangan beroli / membawa gelas teh hangat—barulah Raka tahu ia sedang berada di rumah tukang bengkel desa.
2. **`[CUTSCENE → DRONE VIEW DESA JAGAD LIYA]`** *(Pertemuan dengan Mas Darma & Pengenalan Lembah)*
   - **Penjelasan Kronologi:** Mas Darma memperkenalkan diri sebagai mekanik bengkel dekat gerbang. Ia menceritakan bahwa kemarin menjelang maghrib ia menemukan **Raka tergeletak pingsan persis di dekat mulut terowongan** dengan kendaraan mati di tepi jalan. Dari semalam sampai siang tadi badan Raka panas dingin dan hampir seharian penuh tidak sadar, sementara kendaraan Raka sudah ia dorong aman ke halaman **`B17_BengkelMotor`**.
   - **Respons Soal Terowongan & Longsor (`Natural Lock #1`):** Saat Raka menyinggung sosok di dalam terowongan, Darma terdiam sejenak lalu menanggapi hati-hati (*"Di terowongan tua buatan '78 itu udaranya memang pengap dan sering bikin orang linglung kalau kabut turun."*). Ia juga mengabarkan bahwa **hujan deras semalam membuat lereng di atas mulut `L09_WestEntranceTunnel` longsor menutup jalan keluar**, dan mesin kendaraan Raka kemasukan air sehingga butuh dicek dulu—membuat Raka terpaksa bertahan sementara di desa.
   - *(Detail UX: Kendaraan Raka tetap terparkir secara fisik di halaman `B17_BengkelMotor` sepanjang Act 1–4 sebagai pengingat visual ikatan dengan Mas Darma.)*
   - **Cutscene Drone View Desa Jagad Liya (5 Shot Sinematik + Narasi Mas Darma):** Darma mengajak Raka keluar ke teras / pinggir jalan gerbang (*"Sini Mas, hirup udara segar dulu. Selamat datang di Desa Jagad Liya."*). Kamera melayang naik menyapu lembah desa di bawah cahaya sore hangat pasca-hujan sambil Darma menjelaskan:
     1. **Shot 1 — Gerbang (`GerbangWening_3D`), Longsoran `L09_WestEntranceTunnel` & `B17_BengkelMotor`:** Posisi desa tersembunyi di dasar lembah dengan satu-satunya akses keluar-masuk lewat terowongan barat.
     2. **Shot 2 — Poros Pusat Desa (`B04_WarungBuSari`, `B05_PosRonda_3D`, `B02_Pendopo_3D`, `B16_BalaiDesa`):** Desa yang masih ramai dan tenang di sore hari — warung Bu Sari, pos ronda Pak Slamet, pendopo, dan Balai Desa Pak Lurah Suroto.
     3. **Shot 3 — Sawah Selatan (`SouthRiceExploration`) & Sungai Timur (`RiverDam_3D` / Jembatan `L05`):** Hamparan padi yang tak pernah gagal panen, serta jembatan beton timur yang selalu dirantai menjelang malam.
     4. **Shot 4 — Batas Utara (`L03_OldBanyan`, Hutan Bambu & `L04_OldCemetery`):** Kamera melambat di atas pepohonan berkabut tipis; nada Darma berubah serius (*"Warga sini ramah kalau siang, tapi jangan pernah melewati Beringin Utara atau keluyuran lewat jam enam sore. Kalau dengar ada yang memanggil dari kabut... jangan pernah menoleh."*).
     5. **Shot 5 — Kembali ke Teras/Bengkel Mas Darma (POV First-Person):** Kendali penuh kembali ke player.
   - **Escort Jalan Kaki & Cek Kendaraan (`B18` → `B17_BengkelMotor` + `DOC-01` → Lapor Balik ke `B17`):** Setelah Drone View selesai, **Mas Darma benar-benar berjalan kaki menuntun Raka** dari rumah `B18` menuju **`B17_BengkelMotor`** (~110 studs, menoleh & menunggu jika Raka tertinggal sambil mengobrol santai soal kondisi motor). Di halaman bengkel (tempat motor Raka terparkir), Mas Darma memperlihatkan kondisi kendaraan & menyinggung sekring lampu bengkel yang putus (`SQ-04`), lalu mengarahkan Raka memotret **`DOC-01`** dan **kembali dulu ke `B17_BengkelMotor`** sebelum menuju **`B01_FamilyHouse`**. Setelah `DOC-01` `5/5`, Raka melapor ke Mas Darma dan menerima arah lurus dari depan bengkel menuju rumah **Bu Lastri** (**`RT 02 · NO. 05`**) untuk mengetuk pelan-pelan selagi hari masih terang. *(Senter & HT Saluran 3 baru dipinjamkan setelah Raka menyelesaikan perbaikan sekring `SQ-04` saat langit mulai turun gelap ~17.25 WIB.)*
   - **Quest Dokumentasi #1 (`DOC-01` — Potret Awal Desa & Akses Terputus):** Sambil berjalan dari rumah/bengkel Mas Darma menuju pusat desa, Raka terlebih dulu mengambil **5 foto pembuka liputan** memakai **Kamera Film 35mm**:
     1. **Longsoran di mulut `L09_WestEntranceTunnel`** (bukti akses keluar desa terputus).
     2. **`GerbangWening_3D` / Papan Nama Desa & Panorama Jalan Masuk** saat cahaya sore hangat (foto *establishing* artikel).
     3. **Suasana warga sore di `B04_WarungBuSari`** (foto *establishing* warung & warga hidup).
     4. **Anak-anak & `B02_Pendopo_3D` Alun-Alun** saat sore hari.
     5. **`B16_BalaiDesa` & warga sore** — yang bersama foto #3–#4 menjadi kontras mengerikan saat malam tiba dan seluruh warga lenyap!
3. **`[EXPLORATION + PHOTO / DOC]`** *(Investigasi Jurnalis Sore Hari — Desa Masih Ramai)*
   - Di **`B01_FamilyHouse` (`RT 02 · NO. 05`)**, Raka mengetuk pintu depan **3 kali secara sunyi** (*hanya terbuka setelah Raka selesai melapor foto `DOC-01` ke Mas Darma di `B17`; tanpa monolog Raka → langkah pelan di dalam → Bu Lastri menyahut dan membuka pintu*). Bu Lastri (ibu Laras) berbicara di ambang pintu depan, lalu bangkit dan **berjalan pelan mengantar Raka sampai ke depan pintu kamar Laras** (*"Ini kamarnya, Mas... saya nggak kuat masuk lagi."*), kemudian **berjalan manual kembali duduk di ruang tamu (`Dalem_Kursi2`)**. Player masuk ke kamar Laras, memotret sketsa-sketsa aneh (**Note 02 — Buku Gambar Laras**), dan mengambil **Foto Keluarga Laras** *(Item Kunci untuk Act 4!)*, lalu **pamitan dulu kepada Bu Lastri di ruang tamu** sebelum kembali ke bengkel Mas Darma.
   - Player keliling pusat desa yang **masih ditempati warga**:
     - Ngobrol dengan **Bu Sari** di **`B04_WarungBuSari`** (warga belanja sore, aroma gorengan & kopi).
     - Bertemu **Pak Slamet** di **`B05_PosRonda_3D`** dan warga yang duduk di **`B02_Pendopo_3D`**.
     - *(Catatan Eksplorasi Bebas: Player boleh mencoba mengetuk pintu rumah warga lain seperti `B06`, `B08`, `B10`, `B19`, `B20`, atau mengecek gembok `SW_WoodcutterGubuk` sejak sore — pintu terkunci normal dengan respon hidup/monolog Raka tanpa merusak alur cerita).*
   - **Keterkaitan Mini-Task:** Di sela keliling desa sore hari, Raka menjalankan rangkaian **Mini-Task warga** yang memaksa bolak-balik antar zona (sambil menghafal peta sebelum malam):
     - **`SQ-04` *(Bengkel ↔ Rumah Barat)*:** Mas Darma meminta Raka **mengambil** **`Kunci Inggris`** (`KunciPas`) & 2 sekring cadangan di rumah kayu **persis sebelah bengkel (`B12_RumahKayuBarat`, `RT 02 · NO. 02`)** (tanpa membocorkan lokasi lemari/rak secara gamblang; pintu dapur belakang dapat dilepas palangnya lewat simulasi *Unbar* sebagai *shortcut* eksplorasi untuk kejaran Act 2A, tidak ditampilkan sebagai langkah objektif), lalu **memegang `Kunci Inggris` di tangan** untuk memperbaiki **`Bengkel_KotakSekring_SQ04`** (`B17`) lewat minigame 3 tahap (hadiah: lampu bengkel menyala, langit meredup ke `17.25`, **Senter + HT Saluran 3**, shortcut ke Obeng + `1 Bandage`).
     - **`SQ-02` *(Warung ↔ Pos Ronda ↔ Joglo Sesepuh — Tukar Informasi)*:** Dari bengkel Mas Darma (alasan murni investigasi — **bukan alasan makan** — karena sebelum sekolah ditutup anak-anak biasa pulang lewat depan warung Bu Sari yang paling ramai saat sore), Raka mampir ke **Bu Sari** (`B04`). Sebagai imbalan sebelum bercerita di depan ramai (tanpa tawaran makanan/gorengan karena tidak ada fitur makan), Raka mengantar **`Nampan Kopi`** ke **Pak Slamet** (*pos ronda depan*) dan **Mbah Wiro** (`B07`, `RT 03 · NO. 03` — Mbah Wiro tetap ketus & tertutup tanpa menawarkan sesi tanya jawab), lalu mengembalikan baki kosong ke `B04` (**payoff:** Laras tidak lewat ke arah kali/bendungan; orang balai justru borong minyak tanah & kemenyan menuju jalur makam tua; Bu Sari mengarahkan Raka kembali bertanya ke Mbah Wiro sebagai juru kunci + `1 Roll Film 35mm` + pintu belakang warung).
     - **`SQ-03` *(Joglo Sesepuh ↔ Makam Tua — Tukar Informasi)*:** Atas petunjuk Bu Sari, Raka kembali menemui **Mbah Wiro** di `B07_JogloSesepuh` (`RT 03 · NO. 03`). Dengan sikap enggan (selaras perannya sebagai sesepuh yang ikut menjaga *Perjanjian Sela*), Mbah Wiro baru mengizinkan masuk sebelum `18.00` jika Raka mengambil **`KunciMakamSore`** (disembunyikan di dalam **nakas kamar tidur `B07.Interior.Kamar_Nakas`**) dan **`SapuLidi`** (di samping pintu depan sebelah dalam `B07`; masuk ke inventory `TAB` tanpa auto-hotbar/auto-equip), membuka gembok 2 daun besi **`GerbangMakam_3D`** lewat **interaksi drag & putar kunci `LockService`/`LockInteractController`**, lalu **secara bersamaan menyapu `10` tumpukan daun kamboja (`8×` sapu, wajib memegang `SapuLidi` di tangan) & mencabut rumput liar di `3` makam tua tersebar (`MakamKijing_13/53/77` → menyingkap ukiran menghadap ke arah kuburan `-Z`: `1951`, `1966`, `1981 R.` sesuai urutan temuan), memotret lubang galian baru (`OpenGrave_LiangLahat` / `liang_lahat_1996`, `DOC-02`), mengembalikan `SapuLidi` ke `B07`**, lalu menyerahkan kembali kuncinya (**payoff ironi:** Mbah Wiro **berkilah dingin / gaslighting** — mengklaim pahatan aus dimakan lumut dan lubang itu cuma *galian resapan air hujan*, lalu mengarahkan ke Mbah Karto; monolog Raka `Act1D_SQ03_AfterWiroLie` langsung menangkap kebohongannya karena papan penutup liang lahat sudah disiapkan di tepi lubang!).
     - **`SQ-05` *(Musholla Sore — Tukar Informasi)*:** Atas petunjuk Mbah Wiro, Raka menemui **Mbah Karto** di `B03_Musholla` (`RT 01 · NO. 07`) untuk menanyakan alasan jam malam `18.00`. Sambil membantu merapikan `3` sajadah & menyalakan ketiga lampu musholla (*Teras, Ruang Sholat, Ruang Toa* — tugas gentong air wudhu dipensiunkan karena area keran wudhu sudah tersedia) secara paralel sebelum maghrib, Mbah Karto membalas sebagai tetua yang ketakutan dengan peringatan kentongan jam 18.00 (*kunci pintu & jangan menengok suara di kabut*), lalu menyuruh Raka meminta penjelasan resmi ke Pak Lurah di Balai Desa (tanpa membocorkan ruang arsip sebagai whistleblower).
     - **`SQ-06` *(Koleksi Laras — Part 1 & 2)*:** Atas permintaan Bu Lastri, kumpulkan **Buku Gambar Laras** di `B01` dan nanti **Kotak Pensil Laras** di loker `B15_SDDesa`.
     - Menghadap **Pak Lurah Suroto** di **`B16_BalaiDesa`**.
   - **Quest Dokumentasi #2 (`DOC-02` — Bukti Kejanggalan & Kasus Laras, 5 Foto):** Sambil wawancara & menjalankan tugas warga, Raka diam-diam memotret bukti liputan: (1) **sketsa kamar Laras** (`B01_FamilyHouse`), (2) **papan larangan ke utara** di dekat `L03_OldBanyan`, (3) **rantai gembok jembatan beton** `L05_RiverConcreteBridge`, (4) **pintu `B15_SDDesa` yang dipaku papan** & jejak lumpur sepatu kecil dekat halaman SD, serta (5) **deretan 3 nisan siklus (`1951, 1966, 1981 R.`) + 1 lubang tanah kosong** di `L04_OldCemetery`.
4. **`[INTERLUDE + TIMELAPSE]`** *(Istirahat di Kamar Rumah Mas Darma `B18_RumahTigaLantaiB`, `RT 02 · NO. 04`)*
   - Setelah wawancara Pak Lurah dan `DOC-02` `5/5`, Raka memutuskan pulang sebentar ke kamar tamu rumah Mas Darma (`B18`) sambil menunggu suasana desa sepi. Begitu duduk di dipan (`KamarTamu_Dipan.PropSeat`), kamera meluncur mulus mendekat ke **jam dinding aktif (`JamDindingKamar` — tersinkronisasi 1:1 di seluruh 15 jam dinding desa lewat `LiveClockController`)** dan melakukan **timelapse hening tanpa patah (`18.15 → 19.00 WIB`)** sebelum layar menggelap masuk ke malam petang Act 1E (`19.00 WIB`).
5. **`[STEALTH + PHOTO / DOC]`** *(Menyusup ke Ruang Arsip `B16_BalaiDesa` Saat Petang — `DOC-03`)*
   - Pukul `19.00 WIB`, warga sudah masuk rumah dan **Pak Slamet** berpatroli nyata membawa senter di poros `B05`–`B02`–`B16` (jika ketahuan senternya, ia menegur & mengantar Raka kembali ke jalan utama).
   - Raka mengendap menghindari senter patroli, masuk lewat jendela samping **`B16_BalaiDesa`** (pintu dalam `Door_Arsip` & `Door_Lurah` terbuka dari dalam sementara `Door_Front` tetap terkunci dari luar), lalu menyisir seluruh **3 ruangan Balai Desa**: **`Buku Kas Balai Desa` (`DOC-03` Kas)** di meja ruang arsip + **Kunci Ruang Guru (`KunciRuangGuru`, label `"R. GURU"`)** di loker ruang arsip, **`NOTE 06` (Berita Acara 1981 & Surat Camat 1982, nama korban `'R...'`)** di **Meja Pelayanan Lobi**, dan **Kunci Pagar Belakang Rumah Lurah** di **laci meja kerja Ruang Lurah** (salinan catatan masuk inventori pribadi tiap pemain & menghilang secara lokal di client yang sudah mengambilnya).
6. **`[PUZZLE / LOCK + FIRST INDOOR SCARE]`** *(Membobol `B15_SDDesa` — 5 Ruangan Independen Tanpa Pintu Tembusan)*
   - Kembali ke bengkel, Mas Darma (yang dulu pernah diminta memperbaiki kisi ventilasi & kipas SD, dan tergetar melihat tanggal `17 Oktober 1981`) memberi **Kunci Kamar Depannya (`KunciKamarDarma`)** agar Raka membuka kamar pribadi Mas Darma di **`B18_RumahTigaLantaiB` (`RT 02 · NO. 04`)** — yang sejak awal permainan selalu terkunci — dan mengambil **Obeng (`Screwdriver`)** dari laci meja belajarnya.
   - Gedung **`B15_SDDesa` (`RT 03 · NO. 01`)** terdiri dari **5 ruangan independen dari selasar halaman** (semua bukaan sekat dalam tertutup solid): **`Door_Guru`** (*Ruang Guru*, digembok `KunciRuangGuru`), **`Door_Kelas1`** (*Kelas 1*, digembok `KunciKelas1`), **`Door_Kelas3`** (*Kelas 3*, digembok `KunciKelas3`), **`Door_Toilet`** (*WC*, tidak dikunci), dan **`Door_Kelas2`** (*ruang Laras*, **dirantai & dipaku silang dari luar lintas semua Act** — satu-satunya akses lewat **ventilasi belakang** memakai Obeng + lompat jongkok manual tanpa tangga).
   - Di dalam **Ruang Guru** (fokus penuh satu ruangan dulu sebelum mencari jalan ke kelas lain), **`FuseBox_RuangGuru`** terpasang jelas di dinding samping **`Guru_RakArsip`** *(daya gedung tetap `ON` pasca-blackout sehingga saklar lampu tetap bisa dinyalakan kembali)*; menyalakannya memicu pemadaman berurutan + momen ***Camera Flash Reveal*** pertama. **`KunciKelas1`** & **`KunciKelas3`** tersimpan rapi di laci **`Guru_Meja2.LaciAtas` & `LaciBawah`**, dan membuka laci `Guru_Meja1` *(tanpa gembok kedua)* mengungkap **Note 05 (Buku Harian Guru 1966)** (`0/3` item Ruang Guru). Membuka **`Kelas 3`** memakai `KunciKelas3` menyingkap **Kunci Gudang Hutan** di laci **`K3_MejaGuru.LaciAtas`**.
7. **`[HORROR TEASE → CARI JALAN KELAS 2]`** *(Teror Ruang Guru → Kelas 3 → Kelas 2)*
   - Saat Raka membaca **Note 05 (1966)**, **`Door_Guru` membanting tertutup sendiri** disertai langkah kaki anak kecil di luar jendela kaca *(tanpa QTE grendel karatan — pintu tetap bisa dibuka kembali secara normal menuju selasar)*.
   - Setelah urusan Ruang Guru (`3/3`) dan **Kunci Gudang Hutan** di **`Kelas 3`** selesai, objektif meminta Raka **memperhatikan sekitar dan mencari jalan masuk lain ke `Kelas 2` (ruang Laras)** tanpa langsung membocorkan ventilasi belakang (`Door_Kelas2` dirantai & dipaku silang lintas semua Act) — di balik gedung, pemain menemukan sendiri kisi ventilasi untuk dibuka memakai **Obeng**, lalu mengambil barang Laras (`SQ-06` Kotak Pensil, tetap disimpan hingga Act 4 & Epilog!) di loker `K2_LokerLaras`.
8. **`[KEMBALI KE RUMAH MAS DARMA → DESA KOSONG 20.15 WIB]`** *(Tanpa Blackscreen Cut / Tanpa Tidur / Tanpa Objektif Keluar)*
   - Setelah seluruh tugas SD selesai, pencahayaan bergeser halus ke **`~20.10 WIB`** (`EVENING_2010_PRESET`), dan objektif **`Act1_LaporDarmaSD`** muncul berurutan 2 langkah: (1) **`Masuk ke rumah Mas Darma (RT 02 · NO. 04)`** `✓` → (2) **`Bicara dengan Mas Darma`** (duduk di `Tamu_Kursi3`). Raka melaporkan catatan `1966` dan `KunciGudangHutan`; Mas Darma (lelah & protektif, takut Raka bernasib sama seperti guru `1966` yang hilang saat keluar malam) menyarankan istirahat hingga besok pagi sambil menunggu kabar longsor, lalu **berjalan masuk ke `Door_KamarDarma` dan menguncinya dari dalam** (`StoryLocked = true`, `Sw_KamarDarma = false`), sementara checklist objektif menghilang bersih (`ClearObjectiveAll()`).
   - **Saat seluruh pemain berada di dalam `B18` (terhalang dinding — nol *pop-in*, tanpa blackscreen/teleport, dengan tunggu rekan co-op / *failsafe* `12 dtk`):** Pak Slamet dan seluruh warga desa lenyap diam-diam, lampu `B17`/`B16`/`B15`/`B04` (termasuk bara tungku pawon)/`B05` (termasuk lampu teras pos ronda) padam seluruhnya, dan waktu meluncur halus ke **`20.15 WIB`**. Karena penasaran, Raka tidak ikut tidur dan melangkah keluar sendiri dari pintu depan `B18` — jalanan sudah sunyi gelap dengan monolog Raka (`123596724624501`): *"Pukul delapan lewat seperempat... lampu jalan, warung, dan pos ronda padam semua? Senter ronda Pak Slamet juga tidak ada. Sebaiknya jangan bangunkan Mas Darma dulu... nanti kalau ada apa-apa baru kupanggil lewat HT."*

---

## ACT 2 — *Desa yang Sepi & Jejak Menuju Goa Penumbalan* (Sabtu, 19 Okt – Minggu, 20 Okt 1996 · 20.15–01.15 WIB | ~65–70 Menit)
**Cuaca & Waktu:** `20.15 Malam — Awalnya Hening Kering (Fase 2A), Hujan Deras & Petir (Fase 2B), lalu Reda menjadi Kabut Dingin Pedut (Fase 2C)`
**Cakupan Map:** Desa Kosong + **Pojok Barat Laut (`SW_WoodcutterGubuk`, `B09`)** + **Selatan Penuh (`D01–D05`, `SouthRiceExploration`, `B11`, `B22`, `B23`)** + **Pulau Kecil Timur (`B24`, `B14`, `B25`, `RiverDam_3D`, `L05`, `L06`, `B21`)** + **Batas Utara (`B03`, `B20`, `L03`, `B07`, `L04`, `L08`)**.
> **Aturan Kanon Penting Act 2:** Desa mendadak sepi kosong karena seluruh warga desa diam-diam pergi membawa Laras untuk ditumbalkan. **Mas Darma TIDAK GUGUR di Act 2**—ia tetap hidup berkomunikasi lewat HT, membantu Raka di bendungan & pulau timur, dan selamat hingga menyusul ke klimaks Act 4!

### Fase 2A — Desa Kosong & Pencarian ke Barat Laut / Selatan
1. **`[EXPLORATION + PHOTO / DOC]`** *(Menyadari Semua Warga Lenyap Demi Menumbalkan Laras — `DOC-04` Part 1)*
   - Di **`B04_WarungBuSari`**, kompor masih menyala kecil, cangkir kopi masih hangat, radio di **`B05_PosRonda_3D`** mendesis kosong—**seluruh warga desa menghilang tanpa jejak karena telah berangkat untuk menumbalkan Laras**.
   - **Quest Dokumentasi #4 (`DOC-04` — Desa Kosong & Bukti Pulau Kecil, Part 1):** Raka memotret kondisi **`B04_WarungBuSari` / `B05_PosRonda_3D` yang mendadak kosong** (kompor menyala & termos masih berasap) sebagai bukti pembanding *Before–After* terhadap foto sore `DOC-01`.
   - **Mas Darma** menghubungi lewat HT Saluran 3 dengan suara tegang (menyambung ketakutannya atas catatan `1966`): *"Mas Raka, Mas sudah keluar? Rumah tetangga kosong semua, pintunya nggak dikunci... kayaknya persis seperti catatan tahun 1966 itu. Hati-hati di jalan, Mas. Cek rumah sekitar dulu, saya coba susul pantau arah hutan."*
   - **Mini-Task & Revisit Payoff (`SQ-02` & `SQ-04`):** Saat balik mengecek `B04_WarungBuSari` dan `B05_PosRonda_3D`, termos kopi yang sore tadi Raka antar (`SQ-02`) masih hangat berasap namun warganya lenyap—di bawah gelasnya terselip sobekan buku ronda tinta merah (**Note 03**). Akses pintu samping `B12/B18` dari **`SQ-04`** juga terbuka sebagai gang aman memotong jalan.
   - **Investigasi Indoor Rumah-Rumah Kosong (`B06`, `B19`, `B08` — 100% Logis & Penuh Teror Psikologis):**
     - **`B06_JogloLurah` *(Bangunan 2 Lantai Terbesar di Desa)*:** Pintu depan terkunci rapat; Raka masuk lewat pintu belakang menggunakan **Kunci Pagar Belakang Rumah Lurah** dari `B16_BalaiDesa`. Di dalam terjadi teror *poltergeist* indoor: **TV tabung menyala sendiri memutar semut/statis dan pintu kamar Lantai 2 tiba-tiba digedor kencang dari dalam**—begitu dibuka, kamar kosong melompong dan hanya tersisa jejak kaki basah! Di ruang kerja pribadi Pak Lurah ditemukan brankas kecil berkode tahun proyek bendungan (**`1978`**) berisi bukti suap proyek + **`1 Roll Film 35mm`** + catatan curiga bahwa ada warga desa yang diam-diam mengirim surat ke kota.
     - **`B19_RumahKayuTengah` *(Lokasi Eksklusif `NOTE 07`)*:** Pintu depan dipalang kayu dari dalam (*one-way latch*), sehingga Raka masuk lewat jendela samping/pintu dapur. Radio menyala pelan sendiri & bayangan melintas cepat di balik tirai dapur; di meja sudut ditemukan **`NOTE 07` (Draf Surat Kaleng yang memanggil Raka ke desa!)**. Raka melepas palang pintu depan sebagai *shortcut* permanen.
     - **`B08_LimasanTimur` *(Rumah Penjaga Jembatan Timur)*:** Tepat sebelum Jembatan Beton `L05` yang dirantai. Raka mencongkel engsel jendela samping memakai **Obeng**, menemukan **Buku Catatan Rantai Jembatan** (menjelaskan bahwa `L05` dikunci dari sisi seberang sungai dan satu-satunya jalur darat masuk ke Pulau Kecil adalah lewat **Jembatan Bambu `L06`** di ujung Sawah Selatan yang terhalang bambu tumbang → butuh **Kapak**!), plus `1 Bandage` & `1 Roll Film 35mm`.
2. **`[INVESTIGATE → CHASE → QTE → ESCAPE]`** *(Mini-Arc 3 Objektif: **Hantu Penari Merah** di Alun-Alun `L02_VillageSquare` / `B02_Pendopo_3D`)*
   - **Objektif 1 — Hampiri Sosok di Alun-Alun (`L02_VillageSquare` / `B02_Pendopo_3D`):** Di tengah sunyi malam desa yang baru saja kosong, terdengar suara gamelan & gongseng pelan dari arah **`B02_Pendopo_3D` / `L02_VillageSquare`**. Di bawah cahaya lampu jalan, terlihat seorang perempuan berbaju & berselendang merah menari gemulai sendirian. Raka mengira ia salah satu warga yang masih tersisa (*"Mbak? Permisi, warga yang lain pada ke mana?"*). Begitu Raka mendekat, gerakan tarinya berhenti mendadak, kepalanya menoleh patah ke arah Raka, dan musik gamelan putus digantikan tawa lirih + derap langkah cepat—**fase kejar dimulai!**
   - **Objektif 2 — Lari Menjauh Lintas Desa Utama (`[CHASE]` Panjang ke Barat + `[QTE]` Pintu):** Penari Merah (*Penari Sandekala*—penjaga batas alun-alun yang terikat area tengah desa) mengejar Raka **cukup jauh menyusuri poros jalan utama desa ke arah barat**: dari `L02_VillageSquare`, berlari melewati **`B05_PosRonda_3D`** dan **`B04_WarungBuSari`** sambil menghindari gerobak warung/peti kayu yang tumbang, memotong gang di sekitar **`B06_JogloLurah` / `B18_RumahTigaLantaiB`** *(pintu samping dari `SQ-04` membantu memangkas jarak)*, hingga terus menanjak ke lereng barat menuju **`B12_RumahKayuBarat`**. Masuk ke dalam `B12_RumahKayuBarat`, Raka membanting dan mengganjal pintu kayu lewat **`[QTE]`**, sementara Penari Merah menari kaku dan menggaruk jendela luar beberapa detik sebelum meredup ke dalam kabut.
   - **Objektif 3 — Keluar dari Zona Alun-Alun (`[ESCAPE / STEALTH SINGKAT]`):** Raka menyelinap keluar lewat pintu belakang `B12_RumahKayuBarat` selagi Penari Merah masih berpatroli singkat di poros jalan utama (wajib dihindari lewat *stealth* — **Penari Merah kebal dan tidak dapat di-stun oleh Flash Kamera 35mm**). Begitu Raka melewati batas jalan barat laut menjauhi zona alun-alun menuju arah `B09_RumahBataUtara` / `SW_WoodcutterGubuk`, Penari Merah menghilang permanen dan tidak lagi mengejar hingga akhir game—Raka berkomentar singkat di HT (*"Itu bukan manusia... pantas warga selalu kunci pintu pas gelap."*).
3. **`[EXPLORATION + PUZZLE / LOCK]`** *(Pojok Barat Laut — `B09_RumahBataUtara` & `SW_WoodcutterGubuk`)*
   - **`B09_RumahBataUtara`:** Saat melintas menuju gubuk kayu, terlihat siluet sekelibat mengintip dari balik gorden jendela `B09`. Di dalam rumah terjadi jebakan audio ***"Jangan Noleh!"*** (suara tangisan anak kecil dari kamar belakang saat lampu padam); di dapur tersimpan **Jerigen Minyak Tanah Cadangan** *(wajib untuk mengisi Lentera Minyak Pusaka di Act 2B!)* + `1 Bandage`.
   - **`SW_WoodcutterGubuk`:** Menggunakan **Kunci Gudang Hutan** dari SD (`B15`), player membuka gembok gubuk di pojok barat laut (`SWFarmAndNWClearing`) untuk mengambil **Kapak (`Axe`)**.
4. **`[EXPLORATION + STEALTH]`** *(Kebun Pisang Barat Daya → **Dusun Selatan (`D01–D05`)** → `SouthRiceExploration` → `L07` & `B13`)*
   - Begitu keluar menuju pematang selatan, **langit mulai bergemuruh dan hujan deras turun kembali disertai kilatan petir!** Suara hujan menutupi langkah entitas, sementara debit air sungai timur makin tinggi (arus deras & sedingin es mencegah penyeberangan berenang).
   - Kembali ke sisi barat daya (`B01_FamilyHouse` → kebun pisang & `KandangPakan_SW` di `SWFarmAndNWClearing`), player menggunakan **Kapak** menebas pagar kayu paku & rumpun bambu tumbang yang memblokir **Dusun Selatan & Sawah Selatan (`Z >= 211`)**.
   - **Dusun Selatan (`DusunSelatanEnv_REAL` & `D01–D05` — Pemukiman Barat Sawah, `X ≈ 1212..1548`, sudah dibangun penuh dengan interior PBR, pintu & saklar lampu):**
     - **`D03_LumbungPadi` *(Hero Enterable Lumbung Desa)*:** Saksi kunci mitos *"padi tak pernah gagal panen"*. Di dalam tercium bau apek gabah basah; ditemukan karung-karung padi yang **bulir bagian dalamnya mulai menghitam** + catatan jatah sesajen panen tahunan yang terhubung ke *Perjanjian Sela*.
     - **`D04_RumahWargaSawah` *(Enterable Jalur Tikus Barat Sawah)*:** Rumah tepi barat sawah untuk mengintip *Scarecrows* & memotong jalur *stealth* menuju pematang.
     - **`D05_KandangTernak` *(Semi-Terbuka)*:** Gudang alat tani & persediaan darurat (`BatteryAA` / `Bandage`).
     - **`D01_RumahLimasanBarat` & `D02_RumahTaniSelatan`:** Rumah warga buruh tani enterable lengkap dengan interior 1996.
   - **`B11_RumahBataSelatan` (Pos Transisi Tepi Sawah):** Dari jendela belakang rumah ini, Raka mengintip hamparan **Sawah Timur (`3×3` petak, `X ≥ 1548..1882`)** yang penuh orang-orangan sawah (*Scarecrows*)—**setiap kali petir menyambar, beberapa orang-orangan sawah berubah posisi menghadap ke rumah!** Di meja tengah ditemukan **Peta Pematang Sawah** (menandai `B22` di `(1618, -2.8, 319)`, `B23`, & `L06`) serta `1 Roll Film 35mm`.
   - **Stealth Pematang Sawah (`B22_GubukSawah_A` & `B23_GubukSawah_B`):** **Entitas Pertama (*Penunggu Sawah*)** muncul berbaur dengan *Scarecrows* dan hanya terlihat jelas tiap kali **kilat petir menyambar** (atau bisa dihentikan sementara dengan **Flash Kamera 35mm**).
     - **Mini-Task (`SQ-06` — Part 3):** Di dalam **`B22_GubukSawah_A`**, player menemukan **Boneka Kain Lusuh Laras** (melengkapi 3 barang kenangan `SQ-06` & memicu bisikan gema di HT).
     - **`B23_GubukSawah_B`:** Menjadi titik sembunyi krusial di sisi timur sawah—saat player berjongkok di dalam, terdengar suara langkah berat di lumpur mengitari gubuk! Di dalamnya tersimpan catatan petani soal bambu roboh di `L06` + `1 Bandage`.
   - **`L07_RiverWashingArea` & `B13_RumahKayuSungai` (Tepi Sungai Tenggara):** Menjelang sudut sungai, terdengar **audio trap suara orang menimba & mencuci baju di `L07_RiverWashingArea`** di tengah hujan deras—begitu disenter langsung sunyi, hanya gayung plastik mengapung di arus dingin. Membuka pintu samping **`B13_RumahKayuSungai`** memberi **Kunci Gudang Kebun Timur** (untuk gudang `B24` di seberang!) + `1 ReviveKit` cadangan.
   - Di sudut tenggara sawah, player menebas bambu tumbang di **`L06_RiverBambooFootbridge`** memakai **Kapak** untuk menyeberang ke **Pulau Kecil Timur (`EastFarBankSettlement`)**.

### Fase 2B — Ekspedisi Pulau Kecil Timur, Operasi Bendungan & Pelarian Bersama Mas Darma *(Mas Darma Selamat!)*
5. **`[EXPLORATION & PUZZLE]`** *(Ujung Selatan & Tengah Pulau Kecil — `B24`, `B14`, `L05`, & `B10`)*
   - Masuk ke **`B24_RumahKebunTimur`** → membuka pintu gudang memakai **Kunci Gudang Kebun Timur** dari `B13` untuk mengambil **Roda Katup Besi (`ValveWheel`)**.
   - Menyusuri jalan ke **`B14_WarungKopi_3D`** → menghindari patroli bayangan, membaca **`NOTE 08`** di laci konter, serta mengambil **Pemotong Rantai (`Bolt Cutter`)** dan catatan teknisi bahwa **Sekring Pompa 30A** disimpan di **Lantai 2 `B10_RumahTigaLantai`**.
   - **Unlock Shortcut `L05`:** Memotong rantai **`ChainTestWall`** pada Jembatan Beton **`L05_RiverConcreteBridge`** menggunakan *Bolt Cutter*, membuka jalur cepat antara Pulau Kecil dan Desa Utama!
   - **`B10_RumahTigaLantai` *(Eksplorasi Vertikal 2 Lantai — Indoor Scare!)*:** Menyeberang lewat `L05` ke `B10_RumahTigaLantai` (*siluet menatap dari jendela Lantai 2*), naik ke Lantai 2 mengambil **Sekring Pompa 30A**, lalu lolos dari pintu tangga yang membanting menutup!
6. **`[PUZZLE + QTE + CHASE]`** *(Ujung Utara Pulau Kecil — Kerjasama Hidup dengan Mas Darma di `RiverDam_3D` & `B25`)*
   - Raka kembali ke utara pulau dan bertemu **Mas Darma** secara langsung di dekat **`RiverDam_3D`**! Mereka bekerja sama memasang **Sekring Pompa 30A**, **Roda Katup (`ValveWheel`)**, dan **Obeng**, lalu memutar katup lewat **`[QTE]`** hingga pintu air menutup dan arus Sungai Timur surut (`EastSteppingStones` muncul).
   - **Mas Darma berjalan bersama Raka** ke **`B25_RumahPenjagaHutan`**. Di dalam ditemukan tungku dupa masih panas, obor-obor bekas pakai, **Note 09 (Peta Jalur Kabut)**, **Lentera Minyak Pusaka** *(diisi memakai Jerigen Minyak Tanah dari `B09`!)*, dan **Kunci Gerbang Makam**.
   - **Quest Dokumentasi #4 (`DOC-04` — Part 2):** Raka memotret **tungku dupa panas, obor ritual, & `NOTE 09`** sebagai bukti keterlibatan warga.
   - **Fakta Terungkap & Pelarian Selamat (`B25` → `L05` / `B21`):** Dari `NOTE 09`, Raka dan Mas Darma sadar seluruh warga membawa Laras turun ke **Goa Penumbalan Bawah Tanah (`Goa Sela`)** yang segel batunya dikunci dari batas utara desa! Tepat saat keluar dari `B25`, kabut tebal dan patroli bayangan (*Abdi Kraton*) muncul mengepung pulau kecil. **Raka dan Mas Darma berlari bersama** menembus badai kembali ke Jembatan Beton **`L05`** & **`B21_PosRondaTimur_3D`**, berhasil mengganjal gerbang timur bersama-sama—**keduanya selamat!** Mas Darma berjaga memantau celah tebing timur dan memandu Raka lewat HT sementara Raka bergerak cepat ke batas utara untuk membuka segel mulut goa.

### Fase 2C — Menembus Batas Utara & Membuka Segel Mulut `Goa Sela`
7. **`[EXPLORATION, PUZZLE & STEALTH]`** *(Gerbang Utara `B03`, `B20`, *Looping Fog* `L03`, `B07`, Makam `L04`, & Segel `L08`)*
   - **Revisit `B03_Musholla` (`SQ-05` Payoff) & `B20_RumahLimasanUtara`:** Hujan mereda menyisakan kabut dingin (*Pedut*). Di `B03` ditemukan catatan doa penolak kabut & `1 ReviveKit`; di `B20_RumahLimasanUtara` Raka menebas palang pantangan memakai **Kapak**/*Bolt Cutter*, melewati ***Camera Flash Reveal*** di lorong belakang, dan mengambil **Kunci Pintu Belakang `B07_JogloSesepuh`**.
   - **Menembus *Looping Fog* `L03_OldBanyan` & Puzzle Siklus `B07_JogloSesepuh`:** Dengan menyalakan **Lentera Minyak Pusaka**, kabut pengalih di `L03_OldBanyan` tersibak! Masuk lewat pintu belakang `B07`, Raka membuka panel sekrup siklus (`1951 - 1966 - 1981 - 1996`) memakai **Obeng**, menemukan **Serat Wewaler (`NOTE 10`)** dan **Segel #1: Keris Batas**.
   - **Makam Tua `L04_OldCemetery` (`DOC-05` Part 1) & Pelepasan Segel `L08_ForbiddenRuins`:** Membuka `GerbangMakam_3D` di malam hari, Raka melihat lubang galian sore tadi (`SQ-03`) kini sudah ditancapi **nisan kayu baru bertuliskan `1996`** (`DOC-05` Part 1)! Sambil menghindari *Penunggu Makam*, Raka mengambil **Segel #2 (Kunci Tembaga)** di `CungkupMakam_3D` dan **Segel #3 (Lonceng Kuningan)** di `OldWell_Rim`, lalu memutar ketiga segel pada altar batu `L08_ForbiddenRuins`.
   - Tebing batu di seberang Sungai Timur bergemuruh keras! Mas Darma mengabarkan lewat HT Saluran 3 bahwa batu besar penutup **`MulutGoaSela`** di tebing timur belakang `B25` telah bergeser terbuka, dan ia sedang bergegas menyusul ke sana sementara Raka berlari masuk lebih dulu!

---

## ACT 3 — *GOA SELA: Labirin Gelap & Penumbalan Laras* (`Map3_GoaSela` | Minggu, 20 Oktober 1996 · 01.15–02.30 WIB | ~25–30 Menit)
**Cuaca & Atmosfer:** `Gulita Total Bawah Tanah (ClockTime = 0, Brightness = 0, pure black FogEnd = 42, AmbientReverb = Cave)` — **kecuali** di ruang terbuka **`Rongga Lueng Hujan`** (*skylight* malam badai berlubang sampai langit dengan *moonlight shaft*, lumut, & curah hujan nyata jatuh ke kolam!).
**Cakupan Map:** **Map 3 Terpisah (`Map3_GoaSela`, *sculpted* Roblox `Terrain` organik 3 sektor / 90 sel labirin bercabang `Y = 154 → 92`, diakses dari `MulutGoaSela` di tebing Pulau Kecil Timur via `MapTransitionService`).**

1. **`[CUTSCENE — HYPNOTIC WALK-IN & COLLAPSE]`** *(Masuk `MulutGoaSela` & Terpisah dari Mas Darma)*
   - Saat Raka melangkah masuk ke lorong gelap `MulutGoaSela` (`DeepEntryTriggerZone`, tanpa tombol interaksi), bisikan yang sama dengan Terowongan Prolog 1978 memanggil namanya dari dalam perut batu (**`"...Rakaaa..."`**). Raka berjalan masuk setengah terhipnotis menuju kegelapan sebelum batu kapur dan balok penyangga tua 1978 ambruk keras di belakangnya (**`RuntuhanMulutGoa_Blender`**, *point of no return*).
   - Sinyal HT dari Mas Darma di luar terputus oleh tebalnya runtuhan batu! Tersadar sendirian di **`EntryGrotto`**, Raka tidak punya jalan balik selain menembus **Maze Labirin `Goa Sela`** menuju ruang terdalam tempat Laras ditumbalkan *(sementara di luar, Mas Darma yang mendengar runtuhan itu langsung mencari celah alternatif warga demi menyusul Raka!)*.
2. **`[MAZE SEKTOR 1 — LABIRIN KAMP SURVEI 1978]`** *(`30` sel, `13` simpang 3–4 arah)*
   - Raka menyusuri labirin batu kapur gelap menuju **Kamp Survei Bendungan 1978** (`NOTE 11` + kotak sekring lampu kerja).
   - **Puzzle 1 (`Gate 1 — Pintu Besi 1978`):** Sesuai `NOTE 11`, mandor 1978 mencopot & memisahkan **`Batang Tuas Besi`** dan **`Roda Gigi 1978`** ke dua ujung cabang terjauh Sektor 1. Raka mencari keduanya dan merakit *winch* pintu besi untuk menembus ke Sektor 2.
3. **`[MAZE SEKTOR 2 — RONGGA LUENG HUJAN & KURAS CEKUNGAN BANJIR]`** *(`30` sel, `12` simpang 3–4 arah)*
   - Melewati **`Rongga Lueng Hujan`** (*skylight* alami yang menampakkan langit malam badai & hujan deras jatuh ke kolam berlumut).
   - **Puzzle 2 (`Cekungan Banjir S2 → S3`):** Jalur turun menuju Sektor 3 terendam banjir dari 3 pipa pengalih proyek 1978. Raka memutar **3 Katup Penahan Aliran (`ValveLever_1..3`)** di cabang labirin hingga air surut dan jalan terbuka.
4. **`[MAZE SEKTOR 3 — CERUK SESAJEN, BAYANGAN SELA & 3 PASAK SIKLUS]`** *(`30` sel, `15` simpang 3–4 arah)*
   - Mengendap menghindari patroli **`Bayangan Sela`** di lorong-lorong sempit (*stealth* ceruk batu + **Hold Breath QTE** / *Flash Stun* `Camera35mm`), melewati **`Ceruk Sesajen`**, dan mencabut **3 Pasak Batu Siklus (`1951 · 1966 · 1981`)** yang mengunci rongga terdalam di penghujung maze.
5. **`[PHOTO / DOC → CUTSCENE KLIMAKS PENGHUJUNG MAZE]`** *(Ritual Penumbalan Laras di **`Watu Sela`** & Tersedot ke Alam Lain)*
   - Begitu menembus ujung penghujung maze menuju rongga agung **`Gerbang Watu Sela`** (`1951 · 1966 · 1981 · 1996`), Raka memergoki **seluruh warga desa**—dipimpin **Pak Lurah Suroto** dan **Mbah Wiro** dengan lingkaran obor menyala, sementara **Bu Lastri** ditahan sambil menangis di barisan belakang—sedang melangsungkan **ritual penumbalan Laras**!
   - **Quest Dokumentasi #5 (`DOC-05` — Bukti Penumbalan Goa Sela, Part 2):** Dari balik batu penghujung lorong, Raka mengabadikan **1 jepretan foto bukti tanpa flash** yang merekam jelas Pak Lurah, Mbah Wiro, dan para warga sedang menumbalkan Laras di depan altar goa *(bukti tak terbantahkan untuk polisi di Ending!)*.
   - **Jiwa Laras Berpindah & Raka Tersedot Masuk:** Mantra penutup warga mencapai puncaknya—**Laras telah ditumbalkan sehingga jiwanya berpindah ditarik menembus gerbang ghaib `Watu Sela` menuju Alam Lain (*Jagad Liya*)**! Raka nekat berlari keluar dari persembunyiannya ke bibir altar untuk menarik Laras, namun pusaran kabut kehijauan-kelam dari `Watu Sela` meledak menyambar Raka, **menyeret Raka ikut berpindah masuk ke Alam Lain (*Jagad Liya*)**!

---

## ACT 4 — *ALAM LAIN (JAGAD LIYA): Kirab Sang Ratu, Penyelamatan Laras & Pengorbanan Mas Darma* (Minggu, 20 Oktober 1996 · ~02.30–05.15 WIB [Tak Berwaktu] | ~30–35 Menit)
**Cuaca & Waktu:** `Tak Berwaktu (Alam Lain) — Mist Tebal di Mana-Mana, Gerimis Abu Halus, Kilat Tanpa Suara, Gamelan Pelog Berat`
**Transformasi Visual di Alam Lain:**
- Raka terbangun sendirian di **Alam Lain (*Jagad Liya*)**—cermin kelam dari desa manusia yang diselimuti **kabut (*mist*) pekat**, langit gelap kelabu-kehijauan tanpa matahari maupun bulan, lampu pucat berkedip dingin, akar-akar raksasa menutup jalan aspal utama, dan barisan **Prajurit Kraton** berjaga di poros wilayah.

1. **`[CUTSCENE IKONIK — KIRAB SANG RATU & PRAJURITNYA]`** *(Sang Ratu Diarak Prajurit Kraton)*
   - Saat Raka bergerak mengendap mendekati poros tengah (`L02_VillageSquare` / jalan raya berkabut), tanah bergetar halus diiringi tabuhan gamelan pelog agung dan langkah kaki serempak dari balik kabut.
   - **`[CUTSCENE]`:** Raka bersembunyi di balik bayangan bangunan menyaksikan pemandangan megah sekaligus mencekam: **Sang Ratu penguasa alam lain (*Sang Ratu Pedut Kidul*) sedang diarak perlahan di atas tandu keraton ghaib, dikawal barisan panjang Prajurit-Prajurit Kraton bersenjata tombak dan berbusana prajurit kuno kelam**, membawa jiwa **Laras** menuju aula pusat pendopo Kraton!
2. **`[EXPLORATION, STEALTH & PUZZLE]`** *(Menyusup Jalur Tikus & Menyelamatkan Laras)*
   - Tugas tunggal Raka di alam lain ini jelas: **menyelamatkan Laras dan membawanya keluar hidup-hidup**.
   - Menghindari patroli ketat para **Prajurit Kraton** di jalan utama, Raka menyelinap memanfaatkan jalur tikus dalam bangunan yang sudah ia hafal (`B08`, `B10`, `B15`, `B01`, gang *shortcut* `SQ-04` `B12`/`B18`, `B17`) sambil mengandalkan **Lentera Pusaka** dan **Flash Kamera 35mm**. Di dekat bengkel versi ghaib (`B17`), siluet anak perempuan berseragam SD tahun 1980-an (**Ratna**, adik Mas Darma yang ditumbalkan tahun 1981) diam-diam menunjuk celah belakang tanpa penjaga menuju aula pendopo (`B02_Pendopo_3D`).
   - **Menyadarkan Laras (`SQ-06` Payoff):** Menyusup masuk ke aula berkabut tempat Laras ditahan, Raka mengeluarkan **Foto Keluarga Laras** bersama barang-barang kesayangannya dari **`SQ-06`** (Buku Gambar, Kotak Pensil, Boneka Kain) hingga Laras tersadar dari hipnosis ghaib dan menggenggam erat tangan Raka!
3. **`[CHASE PRAJURIT → PELARIAN GAGAL → PENGORBANAN MAS DARMA]`** *(Klimaks Puncak Act 4)*
   - **Dikejar Prajurit-Prajurit Kraton (`[CHASE + ESCORT]`):** Begitu Raka menarik tangan Laras kabur dari aula, gongseng peringatan Kraton berdentang keras! **Barisan Prajurit Kraton langsung berlari mengejar Raka dan Laras** dari segala penjuru melintasi desa berkabut (`B02` → `B04` → `B17` → mengarah ke celah batas dunia menuju alam normal di `GerbangWening_3D` / `L09`) dengan `2–3` QTE menghindar & menebas akar ghaib memakai **Kapak**!
   - **Usaha Kabur Gagal / Terpojok (`[CLIMAX TURN]`):** Hanya beberapa belas meter sebelum mencapai celah cahaya keluar ke alam normal, **pelarian Raka dan Laras GAGAL**—akar ghaib menjerat langkah mereka hingga Raka terjatuh melindungi tubuh Laras, sementara puluhan **Prajurit Kraton** (di bawah bayang-bayang murka Sang Ratu) telah mengepung rapat memutus jalan dan mulut celah batas dunia mulai menyempit menutup!
   - **Penyelamatan & Pengorbanan Mas Darma (`[CUTSCENE EMOSIONAL]`):** Tepat di detik tanpa harapan saat tombak prajurit terdepan hendak menghujam, **Mas Darma tiba-tiba menerobos masuk dari sisi celah batas!** *(Setelah runtuhan mulut goa memisahkan mereka di awal Act 3, Mas Darma nekat membongkar jalur ritual warga ke `Watu Sela` dan menyusul menembus kabut alam lain karena menolak membiarkan anak kecil hilang lagi seperti adiknya, Ratna, di tahun 1981!)*
   - Mas Darma menghantam mundur prajurit terdepan dan menahan paksa mulut celah antar-dunia yang hampir menutup dengan seluruh tubuh dan tenaganya. Ia menarik Laras dan Raka berdiri, lalu **mendorong keduanya terlempar keluar menembus cahaya kembali ke alam normal**, sambil menahan kepungan Prajurit Kraton dari sisi dalam:
     > *"Cepat keluar, Mas Raka! Bawa Laras pulang ke Bu Lastri! Dulu aku gagal jaga Ratna... kali ini kalian harus selamat!"*
   - Gerbang batas dua dunia menutup rapat dengan dentuman keras—**Mas Darma mengorbankan nyawanya di alam lain** agar Raka dan Laras selamat kembali ke dunia nyata.

---

## EPILOG — *Garis Polisi & Penghormatan Terakhir untuk Mas Darma* (Minggu–Senin, 20–21 Oktober 1996 | ~6–8 Menit)
**Cuaca & Waktu:** `Fajar Menyingsing → Pagi Cerah Teduh Pasca-Badai`

1. **`[CUTSCENE — KEMBALI KE ALAM NORMAL & PEMERIKSAAN POLISI]`** *(Keadilan atas Praktik Tumbal Desa)*
   - Raka dan Laras terlempar kembali ke alam normal dalam keadaan selamat; tangis haru pecah saat Laras berlari memeluk **Bu Lastri** yang berhasil lepas dari penahanan warga.
   - Begitu jalur longsoran Terowongan Barat dibuka keesokan paginya, Raka tidak tinggal diam—sebagai wartawan investigasi, ia menyerahkan **seluruh cetakan bukti foto Kamera Film 35mm (`DOC-01` s/d `DOC-05`: arsip pembungkaman 1981, buku kas sesajen Balai Desa, hingga foto langsung ritual penumbalan Laras di dalam `Goa Sela`)** beserta berkas catatan rahasia desa kepada aparat kepolisian!
   - **Semua Warga Diperiksa Polisi:** Sirine dan mobil kepolisian memasuki Desa Jagad Liya; garis polisi terpasang di Balai Desa dan mulut jalur goa. **Pak Lurah Suroto**, **Mbah Wiro**, dan seluruh warga desa yang terlibat dalam komplotan penumbalan siklus 15 tahunan diperiksa serta digiring oleh polisi untuk mempertanggungjawabkan perbuatan mereka.
2. **`[CUTSCENE PENUTUP — PEMAKAMAN MAS DARMA DI MAKAM DESA]`** *(`L04_OldCemetery` — Mengantarkan Mas Darma untuk Terakhir Kalinya)*
   - Suasana berganti hening di bawah cahaya pagi yang teduh di pemakaman desa (**`L04_OldCemetery`**).
   - Di samping nisan tua bertuliskan **`1981 · Ratna`**, kini terdapat satu pusara tanah merah baru yang ditaburi bunga kamboja segar milik **Mas Darma**—sang mekanik sederhana yang menolong Raka sejak hari pertama dan menebus penyesalan masa lalunya dengan nyawanya sendiri.
   - Raka berdiri hening bersama **Bu Lastri** dan **Laras** (yang memeluk barang kenangannya yang diselamatkan Raka di `SQ-06`) untuk mengantarkan Mas Darma ke peristirahatan terakhirnya. Raka meletakkan foto lama Ratna & Mas Darma dengan hormat di sisi nisan.
3. **`[BLACK SCREEN + TEXT — END]`** *(Penutup Cerita)*
   - Kamera perlahan naik menatap langit pagi lembah yang kini bersih dari kabut *Pedut*, lalu layar memudar hitam lembut (*fade to black*).
   - Teks penutup muncul tenang:
     *"Rantai penumbalan yang membungkam Desa Jagad Liya selama puluhan tahun akhirnya terputus di tangan hukum."*
     *"Laras kembali ke pelukan ibunya. Dan di bawah teduhnya pohon kamboja, Mas Darma akhirnya beristirahat tenang di samping adik kecil yang selama lima belas tahun ia rindukan."*
   - **`TAMAT` / `END`** *(Credits bergulir)*.

---

# BAGIAN III: STORY DARI NOTES & COLLECTIBLES (11 KEPINGAN INTI)

> Jumlah *collectible* dipadatkan menjadi **11 kepingan paling penting** (dilacak `0 / 11` di buku saku Raka; termasuk `NOTE 11` di Map 3 `Goa Sela`) agar tidak terlalu banyak, namun tiap kepingan membawa petunjuk besar untuk dirangkai komunitas.

---

#### NOTE 01 — Kliping Koran Lokal Kusut (1978)
- **Lokasi:** Map 1 — Warung Mbah Ningsih *(Prolog)*.
- **Isi Teks:**
  > **HARIAN JAWA TENGAH — 14 NOVEMBER 1978**
  > *"Pekerjaan Proyek Irigasi & Bendungan Desa Jagad Liya Terhenti Sementara"*
  > Tiga pekerja harian asal kota mendadak mengundurkan diri kemarin sore setelah pembongkaran batu besar di dasar Sungai Timur. Menurut mandor proyek, pekerja mengeluhkan suhu air yang mendadak sedingin es serta bunyi gamelan yang terdengar dari dalam tanah. Kepala Desa menyatakan hal tersebut hanya kelelahan kerja dan proyek tetap dilanjutkan minggu depan.

#### NOTE 02 — Buku Gambar Laras
- **Lokasi:** `B01_FamilyHouse` — Kamar tidur Laras *(Act 1)*.
- **Isi Teks / Visual:**
  > *(Halaman 1–4 menggambarkan rumah-rumah desa yang sama persis, tetapi di atas setiap atap digambar sosok tinggi berkain gelap.)*
  > *(Tulisan tangan anak kelas 2 SD di halaman akhir):*
  > **"Masnya yang main di bawah pohon beringin bilang rumahku yang asli ada di balik kabut. Kalau nanti orang-orang bawa obor, aku nggak boleh pulang dulu soalnya nanti sawahnya kering."**

#### NOTE 03 — Catatan Kas Warung & Sobekan Buku Ronda
- **Lokasi:** `B04_WarungBuSari` — Laci belakang etalase *(Act 1/2A)*.
- **Isi Teks:**
  > **Bon Khusus Balai Desa (Oktober 1996 — Untuk Urusan Utara):**
  > - Kemenyan putih (2 bungkus), Kembang tujuh rupa (12 keranjang), Kain mori 10 meter, Minyak tanah 15 liter (untuk obor warga) — *Lunas (Kas Desa / Pak Suroto)*.
  >
  > *(Diselipkan sobekan halaman buku jaga pos ronda bertulis tinta merah):*
  > *"Ronda malam ditiadakan sampai pemberitahuan lebih lanjut. Semua warga wajib masuk rumah sebelum pukul 18.00. Ya Gusti, jangan sampai anak saya sendiri yang kena giliran 15 tahun lagi."*

#### NOTE 04 — Transkrip Kaset Mikro Mas Darma
- **Lokasi:** `B17_BengkelMotor` — Kotak perkakas meja kerja *(Act 2)*.
- **Isi Transkrip Audio:**
  > *"Tes... ini Darma, 8 Agustus 1995. Empat belas tahun sudah lewat sejak Ratna hilang di sungai. Orang-orang di pendopo masih bilang dia hanyut. Tapi kemarin malam pas aku lembur benerin pompa air, aku lihat sendiri Ratna berdiri di tepi sawah... umurnya nggak bertambah sama sekali. Bajunya masih seragam merah putih yang sama. Kalau tahun depan ada anak hilang lagi, aku nggak bakal diam."*

#### NOTE 05 — Catatan Harian Guru SD (1966)
- **Lokasi:** `B15_SDDesa` — Laci meja besi ruang guru *(Act 1 Akhir)*.
- **Isi Teks:**
  > **21 November 1966**
  > Anakku belum kembali sejak kemarin sore. Anehnya, seluruh wali murid hari ini tidak ada yang mengantar anak ke sekolah. Malam harinya aku menyusup keluar melihat semua rumah kosong, lalu mengikuti cahaya obor menuju hutan.
  > Dari balik gelap, kulihat hampir seluruh warga berdiri mengelilingi batu batas sambil menangis. Mereka bukan mencarinya—mereka sedang **menyerahkan dan menutup gerbang** agar desa tetap aman. Aku harus menyusul sebelum gerbang itu tertutup selamanya.

#### NOTE 06 — Arsip Mesin Tik Balai Desa & Surat Camat (1981–1982)
- **Lokasi:** `B16_BalaiDesa` — Meja / ruang arsip *(Act 1E)*.
- **Isi Teks:**
  > **BERITA ACARA ORANG HILANG (17 Oktober 1981):** `R... binti Sumarno` *(bagian nama tertutup noda lembap)* (9 tahun) diduga hanyut di aliran sungai bendungan. Keluarga sepakat tidak melakukan pencarian lebih jauh.
  >
  > *(Terjepit lampiran surat rahasia dari Camat tahun 1982):*
  > *"Pak Suroto, pengajuan peninjauan batas hutan sudah saya batalkan. Desa-desa tetangga gagal panen total tahun lalu, sementara sawah Jagad Liya tetap menyuplai beras ke kecamatan. Jagalah tradisi leluhur dengan tenang, namun jika ada wartawan luar menanyakan kasus 1966 atau 1981, tahan mereka dan tutup akses jembatan beton."*

#### NOTE 07 — Draf Surat Kaleng *(Pemicu Kedatangan Raka!)*
- **Lokasi:** `B19_RumahKayuTengah` — Meja sudut tersembunyi *(Act 2A — masuk lewat jendela/dapur karena pintu depan dipalang dari dalam)*.
- **Isi Teks:**
  > *"Kepada Redaksi Majalah Fakta Nusantara di Kota.*
  > *Di Desa Jagad Liya baru saja ada anak hilang lagi. Jangan percaya laporan hanyut. Periksa arsip desa tahun 1966 dan 1981. Di desa ini seluruh warga bersekongkol menutup mulut setiap 15 tahun sekali. Datanglah sebelum bulan ini berakhir, atau anak itu tidak akan pernah kembali."*
  > *(Di tempat sampah dekat meja terdapat sobekan draf gagal yang bertinta sama: **"Maafkan aku, Pak Lurah, aku tidak sanggup melihat..."** — tanpa tanda tangan.)*

#### NOTE 08 — Surat Mandor Bendungan (1978) & Catatan Panen Abadi
- **Lokasi:** `B14_WarungKopi_3D` *(Pulau Kecil Timur)* — Terjepit di laci konter *(Act 2B)*.
- **Isi Teks:**
  > *"Dik Sari, titip pesan untuk Pak Lurah. Batu besar yang kami pecah di dasar Pintu Air Timur punya pahatan aksara Jawa dan lubang pasak tembaga—sesepuh marah besar karena kami dianggap merusak 'pagar rumah orang sebelah'. Sejak itu gerbang jembatan beton dirantai tiap maghrib agar tidak ada yang ke sisi timur."*
  >
  > *(Di balik kertas tertulis rekap panen sawah desa tahun 1981, 1983, dan 1991 saat kecamatan kemarau & hama):*
  > **"Tidak ada yang gratis di tanah ini. Setiap butir beras dibayar oleh kesepian satu keluarga."**

#### NOTE 09 — Peta Jalur Kabut & Segel Goa Sela
- **Lokasi:** `B25_RumahPenjagaHutan` *(Ujung Utara Pulau Kecil Timur)* — Di samping Lentera Pusaka *(Act 2B)*.
- **Isi Teks:**
  > **Catatan Penjaga Timur:**
  > 1. Jangan melintasi **Pohon Beringin (`L03`)** di malam hari tanpa **Lentera Minyak Pusaka**, karena kabut *Pedut* akan melipat jalan setapak kembali ke pendopo.
  > 2. Jika seluruh warga desa lenyap di malam hari, mereka semua turun membawa *Pinilih* ke altar terdalam **`Goa Sela`** untuk melangsungkan ritual penumbalan batas.
  > 3. **Kunci Celah Tebing Timur:** Batu penutup luar `MulutGoaSela` di tebing belakang pos ini hanya bergeser terbuka apabila ketiga segel batas utara dilepaskan.

#### NOTE 10 — *Serat Wewaler Jagad Liya* *(Naskah Sesepuh)*
- **Lokasi:** `B07_JogloSesepuh` — Ruang tersembunyi di balik panel sekrup *(Act 2C)*.
- **Isi Teks:**
  > **Serat Wewaler Jagad Liya:**
  > *"Tanah Nusantara dijaga oleh Empat Penguasa Penjuru (*Kidul, Kulon, Wetan, Lor*). Di lembah selatan ini bersemayam Kraton Jagad Liya di bawah kuasa Sang Ratu Pedut Kidul beserta barisan prajuritnya—desa manusia dan kratonnya ibarat dua sisi cermin yang disatukan oleh gerbang batu `Watu Sela` di perut bumi.*
  > *Anak yang ditumbalkan (*Pinilih*) berpindah jiwanya melintasi `Watu Sela` menuju kraton kabut. Hanya mereka yang memiliki ikatan kasih dari dunia nyata dan membawa penanda kenangan yang mampu menyadarkan *Pinilih* dari tidur ghaibnya—namun siapa pun yang berani merebut *Pinilih* dari arak-arakan Kraton akan diburu oleh seluruh prajurit penjaga batas."*

#### NOTE 11 — Laporan Tertutup Mandor Survei (1978)
- **Lokasi:** `Map3_GoaSela` — Kamp Survei Bendungan 1978 di Sektor 1 *(Act 3)*.
- **Isi Teks:**
  > **Catatan Lapangan — Proyek Bendungan Timur (15 November 1978)**
  > *"Setelah pekerja kota mengundurkan diri, saya mencopot batang tuas dan roda gigi pintu besi agar tak ada pekerja yang nekat masuk ke labirin cekungan bawah. Tiga pipa pengalih masih membanjiri jalur turun itu. Di penghujung terdalam goa, warga memiliki jalur ritual sendiri menuju gerbang batu `Watu Sela` dengan tiga pasak berukir `1951`, `1966`, dan `1981` — dan terdengar gema gamelan pelog dari balik batu yang sedingin es. Pagi ini kepala proyek memerintahkan mulut tebing ditutup dan seluruh catatan disegel."*

---

# BAGIAN IV: MATRIKS TEORI KOMUNITAS (PEGANGAN DEVELOPER)

| Pertanyaan Misteri untuk Pemain | Petunjuk di Notes | Kebenaran Internal (Canon Developer) |
| :--- | :--- | :--- |
| **1. Siapa pengirim surat kaleng ke majalah Raka?** | `NOTE 07` (Draf di `B19`), `NOTE 04` (Kaset Darma). | Sengaja dibuat ambigu antara **Mas Darma** atau warga tua yang menyesal ("Maafkan aku, Pak Lurah") agar fans berdebat. |
| **2. Mengapa Mbah Ningsih di Map 1 tahu pantangan desa?** | Dialog Prolog + `NOTE 01`. | Mantan warga yang keluar sebelum terowongan 1978 ditutup; ia menjaga perbatasan luar untuk memperingatkan orang asing. |
| **3. Bagaimana Mas Darma bisa muncul menyelamatkan Raka & Laras di Act 4?** | `NOTE 04` (*"aku nggak bakal diam"*), Runtuhan `MulutGoaSela` Act 3, Klimaks Act 4. | Mas Darma **tidak gugur di Act 2**. Saat mulut depan `Goa Sela` runtuh memisahkan mereka di awal Act 3, Darma nekat menelusuri jalur ritual warga menuju `Watu Sela` dan menyusul ke Alam Lain demi menebus penyesalannya gagal menyelamatkan Ratna (`1981`). |
| **4. Siapa siluet anak era 80-an yang menunjuk arah di Act 4?** | `NOTE 04`, `NOTE 06` (`1981`), Nisan `R. 1981`, Pemakaman Epilog. | **Ratna** (adik Mas Darma). Arwah Ratna membantu Raka menemukan jalan aman menuju Laras, dan di Epilog pusara Mas Darma dimakamkan berdampingan dengan nisan Ratna. |
| **5. Apa dampak terbongkarnya kasus ini bagi semesta Book 2–4?** | `NOTE 01`–`11`, Bukti Foto `DOC-01..05`, Epilog Polisi. | Tertangkapnya para tetua desa oleh polisi dan selamatnya Laras memutus *Perjanjian Sela* untuk selamanya—mengakhiri praktik tumbal di lembah selatan sekaligus mengguncang keseimbangan tiga penjuru mata angin lain (**Sunda, Bali, Kalimantan**). |

---

# BAGIAN V: SISTEM MINI-TASK WAJIB MAIN QUEST & BACKTRACKING LOOP

> **Filosofi Desain (Anti-Linear / *Mundane-Turns-Uncanny* — Tanpa Side Quest Terpisah):**
> Seluruh tugas warga di bawah ini (`SQ-01`–`SQ-06`) **terintegrasi langsung sebagai bagian wajib dari alur Main Quest** (bukan side quest opsional yang bisa dilewati).
> Di fase **Prolog & Act 1 (Sore)**, Raka menjalankan **tugas harian desa yang sederhana & membumi** (menyapu daun warung, mengantar termos kopi, membersihkan rumput makam, mengambil sekring bengkel). Lalu di **Act 2–4 (Malam → *Goa Sela* → *Jagad Liya*)**, pemain dipaksa **kembali bolak-balik ke tempat yang sama**—kali ini dalam keadaan sunyi, gelap, dan berubah secara mengerikan (*horror payoff* dari hal yang tadi Raka kerjakan sendiri!).

## 5.1 Daftar Mini-Task Main Quest (`SQ-01`–`SQ-06`) & *Revisit Payoff*

| ID | Babak | Pemberi Tugas | Rute Bolak-Balik (*Backtracking*) | Aktivitas Interaktif (Wajib Main Quest) | *Horror Revisit Payoff* (Saat Balik di Malam Hari / Ending) | Hadiah / Progres Cerita |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`SQ-01` — Sapu Teras & Kayu Warung** | **Prolog** *(Map 1)* | **Mbah Ningsih** | Teras Warung ↔ Samping Kanopi ↔ Tumpukan Kayu | Ambil **Sapu Lidi**, sapu tumpukan daun basah di teras/halaman warung + rapikan kayu bakar. | Saat menyapu di bawah bangku panjang, tersingkap **Kelereng Retak** & sobekan **Note 01 (1978)** — tanda anak-anak desa dulu sering main di sini sebelum dilarang. | Membuka dialog rahasia Mbah Ningsih & petunjuk lokasi bensin di Gubuk Hutan + 1 `Bandage`. |
| **`SQ-02` — Antar Kopi Sore** | **Act 1** *(Sore)* | **Bu Sari** (`B04`) | `B04_WarungBuSari` → `B05_PosRonda_3D` → `B07_JogloSesepuh` → balik ke `B04` | Pola tukar informasi: Raka membawa **Nampan Kopi** ke **Pak Slamet** (*pos ronda depan*) dan **Mbah Wiro** (`B07`, ketus & tertutup), lalu mengembalikan baki kosong ke Bu Sari. | **Act 2A (Malam):** Saat balik ke Pos Ronda & Warung, termos yang baru Raka antar masih hangat berasap tapi seluruh warganya lenyap untuk menumbalkan Laras—terselip `NOTE 03`. | Info borongan minyak tanah & kemenyan menuju jalur makam tua + akses pintu belakang `B04` & `1 Roll Film 35mm`. |
| **`SQ-03` — Bersihkan Nisan Makam Tua** | **Act 1** *(Sore)* | **Mbah Wiro** (`B07`, `RT 03 · NO. 03`) | `B07_JogloSesepuh` → `L04_OldCemetery` → balik ke `B07` | Raka mengambil **`KunciMakamSore`** & **`SapuLidi`** di `B07`, membuka **`GerbangMakam_3D`**, menyapu `10` tumpukan daun kamboja, mencabut rumput `3` makam tua (`1951`, `1966`, `1981 R.`), memotret lubang galian baru (`DOC-02`), lalu mengembalikan sapu & kunci. | **Act 2C (Malam) & Epilog (Pagi):** Malam hari tertancap nisan kayu baru `1996`; lalu di **Epilog**, makam yang sore tadi Raka bersihkan menjadi lokasi pemakaman haru **Mas Darma** di samping nisan `1981 R.` (Ratna)! | Mbah Wiro berkilah dingin (*galian resapan air hujan*) → Raka menangkap kebohongannya + arah ke Mbah Karto (`B03`). |
| **`SQ-04` — Sekring & Kunci Bengkel** | **Act 1** *(Sore)* | **Mas Darma** (`B17`) | `B17_BengkelMotor` → `B12_RumahKayuBarat` → balik ke `B17` | Mengambil **Kunci Inggris & 2 Sekring Cadangan** dari `B12` (+ lepas palang pintu belakang `B12`) untuk menyalakan lampu bengkel `B17`. | **Act 2A & Act 4:** Pintu belakang `B12` menjadi penyelamat saat dikejar Penari Merah & Prajurit Kraton; bengkel yang Raka terangi menjadi saksi ikatan persahabatan sebelum pengorbanan Mas Darma di Act 4. | Dapat **Senter + HT Saluran 3 + `1 Bandage`**, dan membuka pintu shortcut gang barat. |
| **`SQ-05` — Nyalakan Lampu & Rapikan Musholla** | **Act 1** *(Menjelang Maghrib)* | **Mbah Karto** (`B03`, `RT 01 · NO. 07`) | `B07_JogloSesepuh` → `B03_Musholla` → `B16_BalaiDesa` | Merapikan `3` sajadah & menyalakan ketiga saklar lampu `B03_Musholla` sebelum maghrib. | **Act 2C (Tengah Malam):** Saat kembali ke Musholla dalam gelap, salah satu sajadah terlipat membentuk arah ke utara & di serambi tergeletak catatan doa penolak kabut *Pedut*. | Peringatan kentongan jam 18.00 + arah resmi ke Pak Lurah di Balai Desa. |
| **`SQ-06` — Kenangan Laras (Multi-Visit)** | **Act 1 → Act 2B** | **Bu Lastri** (`B01`) | `B01` → `B15_SDDesa` → `B22_GubukSawah_A` | Mengumpulkan **3 Barang Favorit Laras** (Buku Gambar di `B01`, Kotak Pensil di loker `B15`, Boneka Kain Lusuh di gubuk sawah `B22`). | Di **Act 4**, dipakai menyadarkan jiwa Laras di Alam Lain; di **Epilog**, Laras memeluk kembali barang kenangannya saat berdiri bersama Bu Lastri & Raka di pemakaman Mas Darma. | Memperkuat ikatan cerita Bu Lastri–Laras–Mas Darma hingga adegan penutup di makam. |

## 5.2 Daftar Quest Dokumentasi Jurnalistik Wajib (`DOC-01`–`DOC-05`)

> **Identitas Wartawan (1996) & Payoff Polisi di Ending:** Seluruh bukti foto 35mm (`DOC-01`–`DOC-05`) yang Raka potret sepanjang permainan tidak sia-sia—seluruh cetakan foto ini menjadi **alat bukti hukum utama** yang diserahkan Raka kepada polisi di Epilog sehingga Pak Lurah, Mbah Wiro, dan seluruh warga yang terlibat penumbalan Laras diperiksa serta diproses hukum!

| ID | Babak | Judul Liputan | Target Objek Foto (Wajib) | Peran Naratif & Payoff Bukti Polisi |
| :--- | :--- | :--- | :--- | :--- |
| **`DOC-01`** | **Act 1 Awal** *(Baru Tiba di Desa)* | **Potret Awal Desa & Akses Terputus** | 1. Longsoran penutup mulut `L09_WestEntranceTunnel`<br>2. `GerbangWening_3D` / panorama jalan masuk desa sore<br>3. Suasana warga sore di `B04_WarungBuSari`<br>4. Anak-anak & `B02_Pendopo_3D` Alun-Alun<br>5. `B16_BalaiDesa` & warga sore | Arsip *"Before"* yang merekam wajah para warga desa saat sore hari sebelum mereka semua menghilang malam harinya. |
| **`DOC-02`** | **Act 1 Sore** *(Investigasi Desa)* | **Bukti Kejanggalan & Kasus Laras** | 1. Sketsa aneh kamar Laras (`B01_FamilyHouse`)<br>2. Papan larangan ke utara (`L03_OldBanyan`)<br>3. Rantai gembok Jembatan Beton (`L05`)<br>4. Pintu `B15_SDDesa` dipaku papan + jejak sepatu kecil<br>5. 3 nisan siklus (`1951, 1966, 1981 R.`) + lubang kosong (`L04`) | Bukti fisik berencana bahwa liang ke-4 sudah disiapkan sebelum malam penumbalan dimulai. |
| **`DOC-03`** | **Act 1 Petang** *(Stealth Balai Desa)* | **Arsip Terlarang Balai Desa** | 1. Berita Acara 1981 & Surat Rahasia Camat 1982 (`NOTE 06`)<br>2. Catatan kas / daftar belanja sesajen Balai Desa | Bukti dokumen resmi keterlibatan aparat desa dalam penutupan kasus 1981 & pembelian perlengkapan ritual dari kas desa. |
| **`DOC-04`** | **Act 2** *(Malam & Pulau Kecil)* | **Desa Kosong & Jejak Ritual Timur** | 1. `B04_WarungBuSari` / `B05_PosRonda_3D` kosong dengan kompor & termos masih menyala/berasap<br>2. Tungku dupa panas, obor ritual, & `NOTE 09` di `B25_RumahPenjagaHutan` | Kontras *"After"* dari `DOC-01` & bukti pergerakan terorganisir warga menuju jalur `Goa Sela`. |
| **`DOC-05`** | **Act 2C & Act 3** *(Makam & Penghujung `Goa Sela`)* | **Siklus 1996 & Penumbalan Goa Sela** | 1. Nisan kayu baru `1996` di lubang makam `L04_OldCemetery` *(Act 2C)*<br>2. Lingkaran obor warga saat menumbalkan Laras di penghujung maze **`Goa Sela` (`Watu Sela`)** *(Act 3 — tanpa flash!)* | **Bukti Puncak Tak Terbantahkan:** Foto tertangkap tangan seluruh warga desa saat menumbalkan Laras di dalam goa yang membuat polisi langsung memeriksa & menahan para pelaku di Epilog! |

## 5.3 Matriks *Location Revisit* (Audit Kunjungan Ulang — Nol Lokasi Sekali Lewat)

| Zona / Lokasi | Kunjungan #1 (Sore / Hidup) | Kunjungan #2 (Malam / Desa Kosong) | Kunjungan #3 (*Goa Sela* / *Jagad Liya* / Epilog) |
| :--- | :--- | :--- | :--- |
| **Warung Mbah Ningsih (Map 1)** | Prolog: Motor mogok, `SQ-01` sapu teras, wawancara. | Prolog (Backtrack): Balik dari Gubuk Hutan bawa bensin ke motor depan warung. | *(Referensi lore di `NOTE 01`)* |
| **`B17_BengkelMotor`** | Act 1: Motor masuk bengkel, `SQ-04`, dapat Senter & HT. | Act 1E: Konsultasi berkas 1981 dengan Mas Darma. | Act 4 (*Jagad Liya*): Siluet Ratna menunjuk jalan pintas & rute kejaran Prajurit Kraton! |
| **`B01_FamilyHouse`** | Act 1C: Temui Bu Lastri, ambil Foto Laras & `NOTE 02`. | Act 2B: Jalur masuk kebun pisang barat daya menuju Dusun Selatan & Sawah. | Act 4 (*Jagad Liya*): Jalur tikus aman dari patroli Prajurit Kraton. |
| **`B04_WarungBuSari` & `B05_PosRonda_3D`** | Act 1D: Wawancara & `SQ-02` antar kopi. | Act 2A: Kembali saat warga lenyap (kompor masih nyala, `NOTE 03`). | Act 4 (*Chase Prajurit*): Rute lari membawa Laras menembus kabut. |
| **`B07_JogloSesepuh` & `B03_Musholla`** | Act 1D: Antar kopi (`SQ-02`), tugas makam (`SQ-03`), `SQ-05`. | Act 2C: Cek doa Musholla & pecahkan panel sekrup `1951–1996` (`NOTE 10` & Segel #1). | Epilog: Polisi memeriksa para tetua desa. |
| **`L04_OldCemetery` (Makam Tua)** | Act 1D: `SQ-03` sapu daun kamboja & bersihkan 3 nisan (`1951, 1966, 1981 R.`). | Act 2C: Stealth malam, lihat nisan baru `1996` (`DOC-05` #1), ambil Segel #2 & #3. | **Epilog (Ending):** Pemakaman **Mas Darma** di samping nisan `1981 R.` dihadiri Raka, Bu Lastri, & Laras! |
| **`B15_SDDesa` & `B16_BalaiDesa`** | Act 1D: Wawancara Pak Lurah (`B16`) & foto pintu SD dipaku. | Act 1E: Menyusup arsip `B16` → bobol ventilasi `B15` pakai Obeng. | Act 4 (*Jagad Liya*): Jalur tikus indoor; Epilog: garis polisi di Balai Desa. |
| **Jembatan Beton `L05` & Pulau Kecil** | Act 1D: Foto rantai gembok `L05` (terkunci). | Act 2B: Nyeberang lewat `L06` → potong rantai `L05` → operasi bendungan & lolos bersama Mas Darma! | Act 3 Awal: Masuk ke **`MulutGoaSela`** di tebing timur Pulau Kecil menuju maze `Goa Sela`. |

---

# BAGIAN VI: CATATAN AUDIT NASKAH (v2.9)

Hasil audit konsistensi menyeluruh terhadap `story-master.md` & implementasi Roblox Studio:
1. **[FIXED] Akurasi Budaya Jawa (`rong windu` vs `15 tahun`):** Dibenarkan menjadi ***"limolas taun" (15 tahun)*** agar 100% cocok dengan seluruh garis waktu (`1951 → 1966 → 1981 → 1996`) dan `NOTE 04`/`NOTE 07`.
2. **[FIXED] Sinkronisasi Cuaca & Beat Prolog + Act 1A–1E (`v967`):** Seluruh alur Prolog (Map 1) dan Act 1A–1E (bangun di `B18`, Drone View, `DOC-01..03`, `SQ-02..06`, stealth `B16`, 5 ruangan `B15_SDDesa`, hingga transisi mulus desa kosong `20.15 WIB` tanpa blackscreen) 100% terkunci sesuai implementasi live di Studio.
3. **[UPDATED v2.9 — KANON UTAMA ACT 2 s/d EPILOG]:**
   - **Act 2 (Mas Darma TIDAK Gugur):** Desa sepi kosong karena seluruh warga pergi untuk menumbalkan Laras. Mas Darma **tetap hidup** melewati seluruh Act 2 (membantu via HT, mengoperasikan `RiverDam_3D`, lolos bersama Raka dari kepungan Pulau Kecil Timur, dan menyusul saat segel luar `MulutGoaSela` terbuka).
   - **Act 3 (`Map3_GoaSela` — Maze & Penumbalan Laras):** Fokus penuh pada Goa tempat Laras ditumbalkan. Raka masuk ke `MulutGoaSela` (runtuh di belakangnya memisahkan ia dari Mas Darma), menembus **Maze 3 Sektor**, dan di penghujung maze (`Watu Sela`) memergoki warga menumbalkan Laras (`DOC-05` #2). Jiwa Laras sudah berpindah ke Alam Lain, dan Raka ikut tersedot masuk ke Alam Lain (*Jagad Liya*).
   - **Act 4 (Alam Lain *Jagad Liya* — Kirab Ratu, Kejaran Prajurit & Pengorbanan Mas Darma):** Menampilkan **cutscene ikonik Sang Ratu (*Sang Ratu Pedut Kidul*) sedang diarak bersama barisan prajurit-prajuritnya**, penyusupan menyelamatkan Laras, kejar-kejaran intens diburu para prajurit Kraton hingga **usaha kabur Raka & Laras gagal/terpojok** di dekat celah keluar—sebelum **Mas Darma muncul menyusul dan mengorbankan dirinya** menahan prajurit & gerbang batas agar Raka dan Laras terlempar keluar selamat ke alam normal.
   - **Epilog / Ending (Pemeriksaan Polisi & Pemakaman Mas Darma):** Bukti foto 35mm Raka (`DOC-01..05`) membuahkan keadilan nyata—**seluruh warga desa yang terlibat diperiksa oleh polisi**, dan cerita ditutup dengan adegan emosional di **Makam (`L04_OldCemetery`)** saat Raka, Bu Lastri, dan Laras mengantarkan **Mas Darma** untuk terakhir kalinya di samping pusara adiknya, Ratna (`1981`).
