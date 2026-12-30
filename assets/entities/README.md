# Panduan Pengiriman Model Hantu & Entitas (`assets/entities/`)

Folder ini adalah **ruang kerja khusus 3D Ghost / Entity Artist** (dan AI Agent `blender-3d-specialist`) untuk mengirim model entitas **Desa Jagad Liya (1996)** sebelum di-review, di-upload ke **Roblox Group `927479567`**, dan diintegrasikan ke Roblox Studio (`ReplicatedStorage.HorrorTemplates`).

Semua file biner di bawah `assets/` (`.fbx`, `.glb`, `.gltf`, `.blend`, `.png`, `.jpg`) otomatis dikelola menggunakan **Git LFS** (lihat [`.gitattributes`](../../.gitattributes)).

---

## 1. Struktur Folder per Entitas

Setiap entitas menempati **1 folder sendiri** agar tidak terjadi *merge conflict* saat kolaborasi paralel:

```text
assets/entities/<entity_id>/
├── <entity_id>_high.fbx        # Atau .glb (lihat panduan pilihan format di bawah)
├── <entity_id>_low.fbx         # Varian LOD Mobile
├── manifest.json               # Salin dari _template/manifest.example.json lalu isi data real
├── textures/
│   ├── <entity_id>_color.png       # 1024x1024 (Hero/Entitas) atau 512x512 (Prop/Aksesori)
│   ├── <entity_id>_roughness.png   # Matte PBR (0.85–0.96 kain/kulit)
│   └── <entity_id>_normal.png      # OpenGL normal map bersih
├── previews/                   # WAJIB untuk PR review & verifikasi AI Agent
│   ├── front.png
│   ├── side.png
│   ├── back.png
│   └── wireframe.png           # Opsional tapi sangat membantu review topologi
└── source/
    └── <entity_id>.blend       # Opsional jika ukuran < 25 MB (*.blend1 otomatis di-gitignore)
```

> **Skrip prosedural Blender (`bpy`):** Jika memakai skrip generator Python, taruh di `scripts/blender/entities/<entity_id>.py`.

### Kapan Memilih `.fbx` vs `.glb`?

| Format | Gunakan Untuk | Catatan Roblox Studio |
| :--- | :--- | :--- |
| **`.fbx`** | **Karakter *rigged/skinned* & animasi** (Armature bones + klip `Idle`, `Walk`, `Chase`, `Stun`, `Grab`) | Ideal untuk `AnimationController` / R15-compatible rig |
| **`.glb`** | **Siluet statis, topeng, senjata/tombak, keris, tandu kirab, atau prop non-skinned** | Ringan, PBR tertanam rapi, cepat di-import |

---

## 2. Spesifikasi Teknis Wajib (*Desa Jagad Liya* 1996)

Mengacu pada [`docs/art-style-spec.md`](../../docs/art-style-spec.md) dan [`docs/budgets.md`](../../docs/budgets.md):

| Parameter | Standar Wajib |
| :--- | :--- |
| **Skala** | **`1 Roblox stud = 0.28 meter`** (Dewasa ~5.5–6.0 studs / `1.54–1.68 m`; entitas tinggi menjulang ~6.5–7.5 studs / `1.82–2.10 m`; siluet anak **Ratna** ~4.3 studs / `1.20 m`) |
| **Transform & Pivot** | `Ctrl+A → All Transforms`, hadap depan **`-Y` di Blender**, **telapak kaki menempel tepat di `Z = 0`** (world origin) |
| **Budget Segitiga (High LOD)** | **`4,500 – 6,500 tris`** untuk entitas standar; **maks. `8,000 tris`** khusus boss hero `ratu_pedut_kidul` beserta regalia/tandu |
| **Budget Segitiga (Low LOD / Mobile)** | **`1,500 – 2,500 tris`** |
| **Topologi & UV** | Normals menghadap keluar (`Shift+N`), UV rapi tidak tumpang tindih, tidak ada *non-manifold* pada bagian solid |
| **PBR Finish** | **Strict Matte PBR**: `Roughness 0.85–0.96` & `Metalness 0.0` pada kain, kulit, kayu, rambut. Logam redup (`Roughness 0.45–0.65`) hanya untuk ujung tombak, keris, atau ornamen kuningan/gamelan |
| **Resolusi Tekstur** | `1024×1024` untuk karakter/entitas hero; `512×512` untuk aksesori/prop kecil |

### Aturan Aman Moderasi Roblox (WAJIB)
- **DILARANG** memakai bercak merah darah terang / *gore*.
- Untuk **Penari Merah**, gunakan palet tradisional Jawa **maroon/terakota/tanah tua** (`#6B4435`, `#59382C`, `#4A2520`) pada selendang dan kemben — tetap ikonik, seram, dan lolos moderasi upload pertama.
- **DILARANG** *neon arcade glow*, teks tak sengaja, watermark, atau logo pihak ketiga pada tekstur.

---

## 3. Daftar 7 Entitas Kanon (`docs/story-master.md` v2.9)

| Folder (`entity_id`) | Babak | Nuansa Visual & Peran Gameplay | Rekomendasi Rig / Format |
| :--- | :---: | :--- | :--- |
| `penari_merah` | **Act 2A** | *Penari Sandekala* (`L02 → B12`): kebaya/kemben & selendang maroon tua kusam, sanggul & aksesori tari Jawa klasik redup. **Kebal flash kamera 35mm** | `CustomSkinnedBones` (`.fbx`) — `Idle`, `Walk`, `Chase`, `Grab` |
| `penunggu_sawah` | **Act 2B** | Stalker sawah malam badai petir & varian *scarecrow* pematang; kain goni basah, jerami gelap, siluet kurus tinggi | `CustomSkinnedBones` (`.fbx`) atau `StaticApparition` (`.glb` untuk pose pindah-pindah) |
| `penunggu_makam` | **Act 2C** | Penjaga stealth `L04_OldCemetery`; kain kafan/mori kusam keabuan & lumut tanah, tidak mencolok terang neon | `CustomSkinnedBones` (`.fbx`) — `Idle`, `Walk`, `Search`, `Stun` |
| `bayangan_sela` | **Act 3** | Patroli lorong sempit labirin gelap `Map3_GoaSela` Sektor 3; siluet tinggi batu kapur/bayangan dingin. **Bisa di-stun flash 35mm** | `CustomSkinnedBones` (`.fbx`) — `Idle`, `Patrol`, `Chase`, `Stun` |
| `prajurit_kraton` | **Act 4** | Barisan prajurit kuno *Jagad Liya* pengawal kirab & pengejar klimaks; beskap/baju prajurit kusam kelam, tombak kuningan redup | `R15_Compatible` / `CustomSkinnedBones` (`.fbx`) — `March`, `Idle`, `Chase`, `SpearAttack` |
| `ratu_pedut_kidul` | **Act 4** | Penguasa *Kraton Jagad Liya*; busana keraton selatan tua gelap, mahkota/siger kuningan redup, **tandu kirab** (bisa dipecah jadi prop `.glb` terpisah) | `CustomSkinnedBones` (`.fbx`) + tandu (`.glb`) |
| `siluet_watcher` | **Act 1–4** | Apparition ambient `HorrorDirector`: `distant_watcher` (55–120 studs) & **`siluet_ratna_1981`** (anak SD era 1980-an, tinggi `~1.20 m / 4.3 studs`) | `StaticApparition` (`.glb`) atau `R15_Compatible` (`.fbx`) |

---

## 4. Alur Kirim & Review (PR Workflow)

1. `git pull origin main`
2. Buat branch: `git checkout -b entity/<nama-entitas>` (contoh: `entity/penari-merah`)
3. Isi `assets/entities/<entity_id>/` + `manifest.json` + `previews/front.png`, `side.png`, `back.png`.
4. Commit & push:
   ```powershell
   git add assets/entities/<entity_id>
   git commit -m "feat(entity): add <entity_id> high/low models and previews"
   git push -u origin entity/<nama-entitas>
   ```
5. Buka Pull Request ke `main` — template PR akan muncul otomatis. **Tidak perlu upload ke Roblox sendiri & tidak perlu mengedit `build/asset-ids.json`.** Setelah di-review & di-merge, Lead (Axel) akan meng-upload ke Group `927479567` dan mencatat Asset ID-nya di `build/asset-ids.json`.
