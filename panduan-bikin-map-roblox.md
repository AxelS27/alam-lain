# Panduan Membuat Map 3D Stylized untuk Roblox (AI Procedural Workflow)

Panduan ini merangkum alur kerja pembuatan map 3D skala besar bergaya *stylized* (seperti anime/watercolor) di Roblox Studio menggunakan **AI Agent + kode prosedural (recipe-based)**—tanpa bergantung pada AI 3D model generator atau AI texture generator biasa.

---

## Peta Alur & Aplikasi (Di Mana Tiap Tahap Dikerjakan)

**Penting:** Map 3D-nya **tidak** dibangun langsung dari nol di Roblox Studio. Dapur produksi 3D dan teksturnya ada di **Blender** dan **Brush Engine eksternal**, sedangkan **Roblox Studio** dipakai di awal (tes *gray box* & gameplay) dan di akhir (import/assembly, lighting, efek, dan *destruction*).

| Fase | Tahap | Dikerjakan di | Skill Lokal yang Dipakai |
| :--- | :--- | :--- | :--- |
| **Fase 1: Konsep & Gameplay** | 1. Concept Art | AI Image Generator | — |
| | 2. Grid Plan | File 2D / JSON (`map-grid.json`) | `roblox-map-grid-blockout` |
| | 3. Gray-Box & Playtest 24 Bot | **Roblox Studio** *(box ini disimpan, tidak dibuang)* | `roblox-map-grid-blockout` |
| **Fase 2: Produksi di Luar Roblox** | 4. Buat 183+ Potongan Modular (High + Low + Solid) | **Blender (Python `bpy`)** | `blender-modular-kit-recipe`, `game-asset-modeling`, `reference-modeling`, `blender-image-to-3d`, `lowpoly-tree-generation` |
| | 5. Lukis Tekstur per Sapuan Kuas | **Brush Engine Eksternal** (skrip stroke) | `roblox-stylized-art-direction`, `uv-guided-texturing` |
| | 6. Rakit 15 Bangunan & Preview Kota Utuh | **Blender (Python `bpy`)** *(sebelum upload!)* | `blender-modular-kit-recipe`, `environment-artist` |
| **Fase 3: Masuk Roblox & Finishing** | 7. Upload Mesh & Tekstur Unik | **Roblox Web / Open Cloud API** | `blender-modular-kit-recipe` |
| | 8. Lighting, Atmosfer & Set Dressing | **Roblox Studio** | `roblox-stylized-art-direction` |
| | 9. Edge of Map (Skybox 6 Sisi, Backdrop, Badai) | **Brush Engine** → **Roblox Studio** | `roblox-stylized-art-direction` |
| | 10. Ikat Visual ke Gray-Box (*Destruction*) | **Roblox Studio** | `roblox-map-grid-blockout` |

---

## Prinsip Utama: Kenapa Pakai "Resep Kode"?

Alih-alih meminta AI men-generate mesh 3D sekali jadi (yang hasilnya sering berantakan, tidak konsisten, berat di HP, dan sulit direvisi), semua aset dan bangunan dibuat sebagai **resep (skrip kode)**:
- **Konsisten:** Semua bangunan dan tekstur mengikuti satu palet warna & *concept art* yang sama.
- **Mudah direvisi:** Jika ada yang salah, cukup perbaiki skripnya lalu jalankan ulang.
- **Otomatis siap produksi:** Setiap aset bisa langsung menghasilkan versi normal, versi *low-graphics* (HP), dan berbentuk *closed solid* agar bisa dihancurkan.

---

## Tahap 1: Concept Art sebagai Patokan Tunggal

Sebelum membuat satu blok pun:
1. Buat **1 gambar *concept art* utama** (gaya visual, warna, pencahayaan, nuansa dunia).
2. Jadikan gambar ini sebagai **tolok ukur mutlak**.
3. Setiap kali aset selesai dibuat, uji dengan satu pertanyaan:
   > *"Kalau ditaruh di sebelah concept art, apakah kelihatan seperti dilukis oleh artis yang sama di hari yang sama?"*

---

## Tahap 2: Perencanaan Grid, Gray Box & Playtest Bot

Pastikan map **seru dan adil** sebelum membuatnya cantik.

1. **Rancang di atas Grid:**
   - Tentukan ukuran grid yang konsisten (contoh: `1 kotak = 8 studs`, total `40 x 32 kotak`).
   - Petakan: jumlah bangunan, area *spawn*, jalan utama, titik objektif/pertarungan (misal 3 area kunci), dan titik *cover* (tempat berlindung).
2. **Bangun Gray Box (Blockout) di Roblox Studio:**
   - Bangun seluruh map hanya memakai kotak abu-abu polos tanpa model/tekstur.
   - **Jangan buang *box map* ini:** jika map mendukung *destruction*, kotak-kotak inilah yang tetap dipakai di akhir sebagai kerangka struktur & HP di balik visual cantik dari Blender.
3. **Uji dengan Bot (atau Playtest Terukur):**
   - Jalankan bot untuk mengecek alur pergerakan (apakah semua menumpuk di satu jalur?).
   - Tambahkan *lanes* (jalur alternatif) jika rute terlalu sempit/monoton.
   - Ukur **waktu tempuh** tiap tim ke titik tengah dan cek semua **sightline** jarak jauh.
   - Jika satu tim sampai lebih cepat (misal selisih 2 detik), geser jalur/posisi di grid sampai seimbang.

**Prompt ke AI:**
> *"Plan the map on a grid (8 studs per square), build it as plain gray boxes, and test routes, timing, and sightlines with bots before making any art."*

---

## Tahap 3: Modular Kit Berbasis Resep Kode (Blender)

Jangan membuat bangunan utuh satu per satu secara manual. Pecah menjadi **potongan modular** (dinding, jendela, pintu, atap, tangga, kolom, prop).

1. Setiap potongan adalah **1 resep (skrip)** yang terdiri dari 2 bagian:
   - **Geometri:** Skrip Python di Blender untuk membentuk mesh.
   - **Painting:** Skrip untuk melukis teksturnya.
2. **Standar wajib tiap potongan:**
   - Otomatis menghasilkan versi normal **dan** versi ringan (*LOD / low graphics*).
   - Bentuknya **closed solid** (tertutup rapat, tidak bolong) agar siap jika suatu saat dibuat sistem *destruction*.
   - Mematuhi *triangle budget* (misal ringan untuk perangkat mobile).

**Prompt ke AI:**
> *"Make every modular piece a recipe script that builds the geometry in Blender (closed solid + low-graphics variant) and paints its texture automatically, so we can tweak and re-run it anytime."*

---

## Tahap 4: Merakit Bangunan & Kota di Atas Grid

Bangunan juga dibuat sebagai **resep kode** yang menaruh potongan modular ke atas grid, lantai demi lantai.

1. **Beri "pekerjaan" pada tiap bangunan:** Misal rumah teh, toko rempah, bengkel, pemandian, gudang—termasuk interior ruangan yang bisa dimasuki.
2. **Variasikan siluet/bentuk:** Hindari semua bangunan berbentuk kotak sama. Gunakan bentuk `L`, `U`, `H`, melingkari halaman (*courtyard*), atau sudut bangunan yang runtuh.
3. **Aturan anti-repetisi:**
   - Tetapkan pola arsitektur konsisten (misal aksen warna tertentu selalu di lantai dasar).
   - **Dua dinding yang bersebelahan tidak boleh memakai tekstur yang sama persis.**
4. **Kerjakan dalam 3 Pass:**
   - **Pass 1:** Bentuk awal & penempatan di grid.
   - **Pass 2:** Detail penuh (*max effort pass*, termasuk semua ruangan dalam).
   - **Pass 3:** Penyesuaian akhir agar 100% cocok dengan *concept art*.
5. **Build & Preview Kota Utuh di Blender Dulu, Baru Upload ke Roblox:**
   - Seluruh kota (ribuan potongan) dirakit dan diperiksa dulu secara utuh **di dalam Blender** (bisa selesai dalam hitungan detik lewat skrip).
   - Setelah lolos cek di Blender, barulah potongan kit unik dan teksturnya di-upload ke Roblox lewat Web/Open Cloud API lalu disusun ulang di Studio sesuai koordinat grid.

**Prompt ke AI:**
> *"Give every building a specific role and a unique footprint (L, U, H, courtyard), and assemble all of them—including interiors—from the same modular kit on the grid."*

---

## Tahap 5: Art Direction, Tekstur Sapuan Kuas & Lighting

Kunci agar map terlihat seperti lukisan (bukan plastik atau tekstur AI generik):

### Aturan Warna & Material
1. **Satu keluarga warna per material:** Ukur warna langsung dari *concept art* dan kunci paletnya (misal dinding hanya boleh variasi *peach, apricot, salmon, pale orange*).
2. **Mulai dari warna dasar datar (*flat color*)** di seluruh permukaan.
3. **Sapuan kuas halus & searah:** Tambahkan beberapa sapuan lebar yang halus di kedua ujungnya dengan arah konsisten.
4. **Kontras tipis antar sapuan:** Setiap sapuan hanya boleh **1 tingkat lebih terang atau lebih gelap** dari warna di bawahnya—jangan lompat terlalu jauh.
5. **Variasi per dinding:** Beri sedikit perbedaan nuansa di tiap dinding agar satu jalan terasa seperti satu lukisan utuh, bukan *tile* berulang.
6. **Jangan melukis bayangan di tekstur:** Biarkan matahari/lampu di Roblox yang membuat bayangan. Untuk celah sempit yang tidak kena cahaya (bawah atap/tepian), beri sedikit sapuan **warna dingin/lavender, bukan abu-abu**.
7. **Dua lapis glaze tipis:** Glaze terang hanya di tepian yang menonjol (*edge highlight*), dan glaze gelap hanya di sudut/retakan (*crevice/AO*).
8. **Matte (tanpa kilap):** Hindari permukaan mengilap karena membuat aset *stylized* terlihat seperti plastik.

### Teknik Melukis Tekstur (No Noise, No AI Texture)
- AI menulis setiap sapuan kuas sebagai **data angka** (titik awal, panjang, sudut, lebar, warna), lalu dirender oleh *brush engine* yang menyimulasikan bulu kuas asli.
- **Hindari:** *procedural noise*, gradien polos, atau tekstur hasil AI image generator langsung.

### Pengaturan Lighting di Roblox Studio
- Sesuaikan warna bayangan (*Ambient / OutdoorAmbient*) agar senada dengan konsep (misal biru-lavender di luar, lavender hangat di bawah atap).
- Buat cahaya matahari sedikit lebih redup dari default agar dinding terang tidak *overexposed* (terbakar jadi putih) dan detail sapuan kuas tetap terlihat.
- Gunakan pencahayaan realistis (*Future / Realistic lighting*) agar lampu ruangan menghasilkan bayangan nyata, lalu tambah detail atmosfer (sinar matahari lewat jendela, debu di dasar dinding).

**Prompt ke AI:**
> *"Give every material one locked color family from the concept art: start with a flat base color, add soft directional brush strokes (each only one step lighter or darker), never paint cast shadows, use lavender instead of gray for crevices, keep everything matte, and generate strokes mathematically via a brush engine—no noise, no gradients, no generated textures."*

---

## Tahap 6: Set Dressing (Dekorasi Ruangan & Jalanan)

1. **Dekorasi sesuai fungsi ruangan:** Toko rempah diisi karung, timbangan, dan lapak; bengkel diisi meja kerja; tiap ruangan minimal punya jangkar visual (karpet, lampu, dan kelompok kecil berisi **3–5 prop**).
2. **Selalu jaga jalur lari tetap bersih (*clear lane*):** Dekorasi tidak boleh menyangkut atau menghalangi pergerakan pemain.
3. **Jalanan & titik cover:** Isi kotak *cover* dari tahap blockout dengan objek yang masuk akal (gerobak, peti, tong, lapak pasar yang menghadap alun-alun).
4. **Tetap adil (*gameplay fairness*) & ramah HP:**
   - Semua objek yang berfungsi sebagai **cover wajib tampil sama** di semua level grafis.
   - Dekorasi kecil non-gameplay (guci, bantal, pernak-pernik) disembunyikan otomatis pada pengaturan grafis rendah.

**Prompt ke AI:**
> *"Dress every room according to its function in small clusters of 3–5 props, always keep a clear running lane, keep all gameplay cover identical across graphics levels, and hide small decorative props on low graphics."*

---

## Tahap 7: Menyembunyikan Ujung Map (Edge of Map)

Agar pemain di atap atau tempat tinggi tidak melihat ujung dunia yang kosong abu-abu:
1. **Tembok keliling** di batas luar area bermain.
2. **Skybox lukisan 6 sisi:** Lukis langit sebagai satu gambar utuh, lalu potong jadi 6 sisi kubus.
   - *Catatan khusus Roblox:* Orientasi beberapa sisi *skybox* Roblox terbalik/berpindah posisi (termasuk rotasi sisi atas), jadi wajib koreksi urutan & rotasi face agar awan tidak terpotong di sambungan (*seamless*).
3. **Backdrop berlapis di luar tembok:** Taruh bidang lukisan datar (seperti set panggung teater) berisi kota jauh, bukit, atau benteng.
4. **Efek atmosfer penutup:** Tambahkan lapisan kabut, awan rendah, atau badai pasir bergerak di depan area kosong supaya batas map tersamarkan alami.

**Prompt ke AI:**
> *"Hide the map edges with a perimeter wall, a seamless 6-face painted skybox corrected for Roblox face orientation, layered painted backdrops outside the wall, and moving atmospheric effects (fog/sandstorm) in front of empty space."*

---

## Tahap 8: Sistem Destruction Berbasis Box (Opsional)

Jika map bisa dihancurkan:
1. Pertahankan **box map struktural** di balik semua aset visual—setiap dinding, kolom, lantai, dan tangga adalah box yang memiliki **Health (HP)**.
2. **Ikat (*bind*) setiap potongan visual** ke box struktural di bawahnya.
3. Saat ledakan terjadi:
   - Semua box dalam radius menerima *damage*.
   - Saat HP box habis, box dan visual yang menempel padanya langsung hancur/hilang.
   - Lakukan pengecekan penyangga (*structural support*): jika tidak ada lagi dinding/kolom yang menopang sebuah lantai, lantai tersebut ikut runtuh.

---

## Checklist QA Sebelum Publish Map

- [ ] **Balance & Navigasi:** Waktu tempuh kedua tim seimbang, tidak ada *sightline* yang merusak permainan, dan semua ruangan punya jalur lari bersih.
- [ ] **Konsistensi Visual:** Aset dibandingkan langsung dengan *concept art* (warna, *matte*, tidak ada dua dinding identik bersebelahan).
- [ ] **Skybox & Batas Map:** Cek dari titik tertinggi (atap)—tidak ada sambungan skybox terpotong atau ruang kosong abu-abu terlihat.
- [ ] **Performa Mobile:** Semua potongan punya versi *low-graphics*, prop kecil otomatis nonaktif di grafis rendah, dan *cover* tetap identik.
- [ ] **Moderasi Roblox:** Semua tekstur/gambar sudah dicek manual (bebas teks tak sengaja, logo lain, atau visual mirip darah) sebelum upload massal.
- [ ] **Destruction (jika ada):** Tes ledakan pada dinding, kolom, dan lantai bertingkat untuk memastikan keruntuhan berjalan mulus tanpa bagian melayang.
