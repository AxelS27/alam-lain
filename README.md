# *Desa Jagad Liya* (1996) — `alam-lain`

**Book 1 dari 4** (*Catur Penguasa Mata Angin Nusantara* — **Penguasa Selatan / *Kidul***)  
Grounded, semi-realistic 1996 rural Central Java investigative survival horror untuk **1–4 pemain (solo atau co-op)** di Roblox.

> **Standar Kualitas:** *Berbobot, bukan flashy.* Atmosfer tenang, realistis Jawa Tengah 1996 (18–20 Oktober 1996), Zero-Snap continuity, matte PBR, dan horor psikologis terkendali tanpa *spam jumpscare* atau *neon glow*.

---

## Anchor Roblox Studio & Repository

| Anchor | Nilai |
| :--- | :--- |
| **Repository GitHub** | [`https://github.com/AxelS27/alam-lain`](https://github.com/AxelS27/alam-lain) |
| **Roblox Place Name** | `testing-gemini` *(working codename lama di beberapa container: `Desa Wening`)* |
| **Place ID** | `113292621701485` |
| **Universe ID** | `10781048567` |
| **Creator Type / Group ID** | `Group` / **`927479567`** *(semua aset baru wajib di-upload ke Group ini)* |
| **Authoritative Story Bible** | [`docs/story-master.md`](docs/story-master.md) (v2.9) |

---

## 1. Arsitektur *Hybrid Source of Truth* (GitHub vs Roblox Studio)

Repository ini **sengaja** bukan tempat menyimpan file `.rbxl` mentah atau cache biner lokal `~2 GB`. Repository ini adalah **otak bersama (*Shared Brain*)** untuk menyambungkan **AI Agent Harness**, dokumentasi kanon, skrip Blender, dan ruang serah-terima model 3D hantu/entitas (`.fbx`/`.glb`).

```mermaid
flowchart LR
    subgraph Repo["GitHub: AxelS27/alam-lain (Shared Brain)"]
        Harness["AGENTS.md + context/ + .agents/"]
        Docs["docs/ (Story, Art, Budgets, Map)"]
        Entities["assets/entities/ (Git LFS: .fbx / .glb / PBR / previews)"]
        Registry["build/asset-ids.json + build/sfx-catalog.json"]
    end

    subgraph Artist["Teman (3D Ghost Artist)"]
        A_Agent["AI Agent Harness (blender-3d-specialist)"]
        Blender["Live Blender + tools/blender_mcp_addon.py"]
    end

    subgraph Lead["Axel (Lead / Integrasi)"]
        L_Agent["AI Agent Harness (game-director + MCP)"]
        Uploader["scripts/upload_roblox_group_asset.py"]
        Studio["Roblox Studio (Group 927479567, Team Create)"]
    end

    Entities -->|"PR branch entity/<nama>"| Repo
    Docs --> A_Agent
    Harness --> A_Agent
    A_Agent <--> Blender
    Blender --> Entities

    Repo -->|"git pull origin main"| L_Agent
    L_Agent --> Uploader
    Uploader -->|"Upload otomatis ke Group 927479567"| Studio
    Studio -->|"Catat Asset ID"| Registry
```

### Pembagian Isi Repository

| Lokasi | Status Git | Fungsi |
| :--- | :---: | :--- |
| `AGENTS.md`, `context/`, `.agents/` | **Tracked (Git)** | **AI Agent Harness** bersama: aturan, skills, custom agents, `DESIGN_SYSTEM.md`, & `dialogue-ledger.md` |
| `docs/` | **Tracked (Git)** | Story bible v2.9, blueprint eksplorasi, art style spec, 3D budgets, grid plan, & `progress-tracker.md` |
| `assets/entities/` | **Tracked (Git LFS)** | **Dropzone khusus model hantu/entitas** (`.fbx`, `.glb`, tekstur PBR, `previews/`, `manifest.json`) |
| `assets/roblox_sync/` | **Tracked (Git LFS)** | Aset gambar/audio yang disinkronkan lewat `Asphalt` (`asphalt.toml`) |
| `scripts/blender/`, `tools/` | **Tracked (Git)** | Resep prosedural `bpy`, helper `entities/`, & addon `blender_mcp_addon.py` |
| `build/*.json`, `build/generated/` | **Tracked (Git)** | Registri Asset ID (`asset-ids.json`), SFX catalog (`sfx-catalog.json`), SHA-256 lockfile, & generated Luau |
| `build/textures/`, `build/meshes/`, `build/audio/`, `build/previews/`, `build/*.blend`, `*.blend1` | **Gitignored** | Cache lokal `~2.0 GB` — sudah di-upload ke Group `927479567` dan bisa direproduksi dari `scripts/blender/` |
| `.env` | **Gitignored** | API key Open Cloud lokal (template aman tersedia di [`.env.example`](.env.example)) |
| Live Luau scripts, ScreenGuis, Maps, Remotes | **Roblox Studio** | Hidup langsung di dalam Place `113292621701485` (diinspeksi via Roblox Studio MCP) |

---

## 2. Menyambungkan AI Agent Harness Antar-Kolaborator

Karena `AGENTS.md`, `context/`, dan `.agents/` di-commit langsung di root repo ini, **AI Agent milik kamu dan AI Agent milik temanmu otomatis punya "otak", standar visual, dan konteks cerita yang sama** begitu membuka folder repo:

| Komponen Harness | Lokasi | Manfaat Bersama |
| :--- | :--- | :--- |
| **Intent Layer** | [`AGENTS.md`](AGENTS.md) & `context/*/AGENTS.md` | Arsitektur service, invariant proyek, & routing tugas otomatis tiap sesi baru |
| **Custom Agents** | `.agents/agents/` | 5 agen spesialis: `blender-3d-specialist` (utama untuk teman pembuat hantu!), `game-director`, `luau-security-reviewer`, `roblox-qa-playtester`, `story-canon-auditor` |
| **SOP & Skills** | `.agents/skills/*/SKILL.md` | Standar `github-collab-autosync` (auto-pull/push/PR tanpa hafal Git!), `blender-image-to-3d`, `reference-modeling`, `game-asset-modeling`, `uv-guided-texturing`, `roblox-stylized-art-direction`, `dialogue-ledger.md`, dll. |
| **Blender MCP Bridge** | [`tools/blender_mcp_addon.py`](tools/blender_mcp_addon.py) | Menghubungkan AI agent langsung ke Blender aktif untuk memvalidasi mesh & merender preview |

### Setup Awal untuk Kolaborator Baru (Teman — 3D Ghost Artist)

1. **Install Git LFS** (sekali saja per komputer):
   ```powershell
   git lfs install
   ```
2. **Clone repository:**
   ```powershell
   git clone https://github.com/AxelS27/alam-lain.git
   cd alam-lain
   ```
3. ***(Opsional — hanya untuk yang upload ke Roblox)* Salin `.env.example` ke `.env`:**
   - **3D Ghost Artist tidak membutuhkan `ROBLOX_OPEN_CLOUD_API_KEY`.** Cukup kirim model via Pull Request; Lead yang akan meng-upload ke Group `927479567`.
4. **Aktifkan Blender MCP Addon (2 menit):**
   - Buka **Blender** → `Edit` → `Preferences` → `Add-ons` → `Install from Disk...` → pilih `tools/blender_mcp_addon.py` → aktifkan centangnya.
5. **Buka folder `alam-lain` di IDE ber-agent** (Antigravity / Cursor / Claude Code).
   - Minta agent membaca `AGENTS.md` dan `assets/entities/README.md` (atau pilih agent **`blender-3d-specialist`**) sebelum mulai membuat model hantu.

---

## 3. Workspace Khusus Model Hantu & Entitas (`assets/entities/`)

Panduan teknis lengkap ada di **[`assets/entities/README.md`](assets/entities/README.md)**.

- **Format Export:**
  - **`.fbx`** → karakter *rigged/skinned* + animasi (`Idle`, `Walk`, `Chase`, `Stun`, `Grab`)
  - **`.glb`** → siluet statis, topeng, senjata/tombak, keris, tandu kirab, atau prop non-skinned
- **Spesifikasi Wajib:**
  - Skala **`1 Roblox stud = 0.28 meter`**, `Ctrl+A → All Transforms`, hadap depan `-Y` di Blender, kaki tepat di **`Z = 0`**.
  - Triangle budget: **High `4,500–6,500 tris`** (boss `ratu_pedut_kidul` maks. `8,000 tris`); **Low (Mobile) `1,500–2,500 tris`**.
  - **Matte PBR** (`Roughness 0.85–0.96`, `Metalness 0.0` pada kain/kulit) sesuai [`docs/art-style-spec.md`](docs/art-style-spec.md).
  - **Aman Moderasi Roblox:** **dilarang** bercak darah merah terang / *gore* (untuk *Penari Merah*, gunakan palet maroon/terakota tua `#6B4435` / `#4A2520`), tanpa *neon glow*, tanpa teks/watermark.
- **Wajib per PR:** `<entity_id>_high/low.(fbx|glb)`, `textures/`, `previews/front.png` + `side.png` + `back.png`, dan `manifest.json` (template di [`assets/entities/_template/manifest.example.json`](assets/entities/_template/manifest.example.json)).

### Daftar 7 Entitas Kanon (`docs/story-master.md` v2.9)

| Folder (`entity_id`) | Babak | Deskripsi Singkat | Rekomendasi Format |
| :--- | :---: | :--- | :--- |
| `assets/entities/penari_merah/` | Act 2A | *Penari Sandekala* (`L02 → B12`), kebal flash 35mm | `.fbx` (skinned + anims) |
| `assets/entities/penunggu_sawah/` | Act 2B | Stalker sawah petir & varian *scarecrow* | `.fbx` / `.glb` |
| `assets/entities/penunggu_makam/` | Act 2C | Penjaga stealth `L04_OldCemetery` | `.fbx` (skinned + anims) |
| `assets/entities/bayangan_sela/` | Act 3 | Patroli labirin `Map3_GoaSela` Sektor 3 (bisa di-stun flash) | `.fbx` (skinned + anims) |
| `assets/entities/prajurit_kraton/` | Act 4 | Prajurit bertombak kirab & pengejar klimaks *Jagad Liya* | `.fbx` (R15/skinned) |
| `assets/entities/ratu_pedut_kidul/` | Act 4 | *Sang Ratu Pedut Kidul* + tandu kirab keraton | `.fbx` + tandu `.glb` |
| `assets/entities/siluet_watcher/` | Act 1–4 | `distant_watcher` & siluet **Ratna (1981)** (`~1.20 m`) | `.glb` / `.fbx` |

---

## 4. Sistem Branching, Pull Request & Aturan Anti-Konflik

Gunakan model **Protected `main` + Scoped Branches**. Jangan push langsung ke `main`.

| Prefix Branch | Contoh | Pemilik & Cakupan File |
| :--- | :--- | :--- |
| `main` | `main` | **Protected** — state kanon stabil, hanya masuk via Pull Request |
| `entity/<nama>` | `entity/penari-merah` | **3D Ghost Artist** — hanya menyentuh `assets/entities/<entity_id>/` (& opsional `scripts/blender/entities/`) |
| `env/<kode>` | `env/b06-props` | Environment/Prop artist — aset lingkungan & resep `scripts/blender/pieces/` |
| `feat/<fitur>` | `feat/act2a-penari-merah` | Lead/Programmer — integrasi gameplay, docs, & `build/asset-ids.json` |
| `fix/<masalah>` | `fix/pintu-b15` | Perbaikan bug atau aset rusak |
| `harness/<topik>` | `harness/entity-skill` | Pembaruan `AGENTS.md`, `context/`, atau `.agents/` |

### 5 Aturan Emas Anti-Merge-Conflict

1. **Satu entitas = satu folder = satu branch.** Branch `entity/penari-merah` hanya boleh mengedit `assets/entities/penari_merah/`. Jangan pernah dua orang mengedit file `.blend`/`.fbx`/`.glb` yang sama di dua branch berbeda.
2. **Selalu `git pull origin main` sebelum membuka sesi AI Agent** agar konteks `AGENTS.md` dan `docs/story-master.md` selalu versi terbaru.
3. **Pemisahan upload `build/asset-ids.json`:** 3D Artist cukup push model + tekstur + `previews/` + `manifest.json` lewat PR. **Lead (Axel)** yang me-review, merge PR, meng-upload ke Roblox Group `927479567`, dan memperbarui `build/asset-ids.json` — **nol konflik JSON**.
4. **Wajib lampirkan render `previews/` (`front.png`, `side.png`, `back.png`) di PR**, karena GitHub tidak menampilkan material PBR lengkap untuk file `.fbx`.
5. **Jangan pernah commit `.env` atau folder cache `build/meshes|textures|audio`.**

### Alur Kerja Harian — Teman (3D Ghost Artist)

```powershell
# 1. Sinkronkan konteks terbaru sebelum mulai
git checkout main
git pull origin main

# 2. Buat branch khusus 1 entitas
git checkout -b entity/penari-merah

# 3. Taruh .fbx/.glb, textures/, previews/, manifest.json di assets/entities/penari_merah/
# 4. Commit & push (Git LFS otomatis menangani file biner)
git add assets/entities/penari_merah
git commit -m "feat(entity): add penari_merah high/low fbx and previews"
git push -u origin entity/penari-merah
```
Buka **Pull Request** ke `main` di GitHub, isi checklist template PR yang muncul otomatis, dan lampirkan preview gambar.

### Alur Kerja Harian — Lead (Axel — Review & Integrasi Roblox Studio)

1. Review `previews/`, `manifest.json`, triangle count, dan aman moderasi Roblox pada PR.
2. **Merge PR** ke `main`, lalu `git pull origin main` di komputer lokal.
3. Upload aset ke **Roblox Group `927479567`** (wajib menggunakan uploader Group agar game punya izin otomatis):
   ```powershell
   python scripts/upload_roblox_group_asset.py upload assets/entities/penari_merah/penari_merah_high.fbx --type Model --name PenariMerah_High_1996 --wait-approved
   ```
4. Import model ke `ReplicatedStorage.HorrorTemplates` (atau rig container terkait) di Roblox Studio, catat Asset ID di `build/asset-ids.json`, dan update `docs/progress-tracker.md` + `context/world-assets/AGENTS.md`.

### Inisialisasi Push Pertama ke `AxelS27/alam-lain` *(Untuk Axel)*

Jika folder lokal ini belum pernah di-init ke Git:
```powershell
git init -b main
git lfs install
git add .
git status   # pastikan .env dan build/textures|meshes|audio TIDAK muncul di daftar staged!
git commit -m "chore: initialize alam-lain shared repo, agent harness, and entity workspace"
git remote add origin https://github.com/AxelS27/alam-lain.git
git push -u origin main
```
> **Catatan:** Setelah push pertama, aktifkan **Branch Protection** pada `main` di GitHub (`Settings → Branches → Add rule`) dengan mencentang *"Require a pull request before merging"*.

---

## 5. Peta Direktori & Indeks Dokumentasi

```text
alam-lain/
├── README.md                          # Panduan kolaborasi & arsitektur ini
├── AGENTS.md                          # Root AI Agent Intent Layer
├── .gitattributes                     # Konfigurasi line endings & Git LFS
├── .gitignore                         # Memproteksi .env & cache lokal build/ (~2 GB)
├── .env.example                       # Template environment variable (tanpa secret)
├── .github/
│   └── PULL_REQUEST_TEMPLATE.md       # Checklist PR otomatis (3D Entity & Harness Sync)
├── .agents/
│   ├── agents/                        # 5 custom specialist agents
│   └── skills/                        # 27 SOP & standar proyek (+ dialogue-ledger.md)
├── context/                           # Child AGENTS.md per sistem + UI DESIGN_SYSTEM.md
├── assets/
│   ├── entities/                      # Dropzone Git LFS model hantu (7 entitas + template)
│   └── roblox_sync/                   # Aset sync Asphalt (gambar/audio)
├── docs/
│   ├── story-master.md                # Kanon cerita, lore, timeline, beat sheet (v2.9)
│   ├── exploration-design.md          # Matriks 34 bangunan, puzzle, HorrorDirector
│   ├── art-style-spec.md              # Palet warna, matte PBR, preset pencahayaan
│   ├── budgets.md                     # Skala 1 stud=0.28m & budget segitiga/tekstur
│   ├── progress-tracker.md            # Tracker pengembangan Milestone 0–6
│   ├── map1-grid-plan.md              # Blockout Map 1 (Prolog)
│   └── map-grid-plan.md               # Blockout Map Utama (Desa Jagad Liya)
├── scripts/
│   ├── blender/                       # Core kit_lib.py, foliage_lib.py, pieces/, entities/
│   ├── sync_assets.py                 # Wrapper Asphalt + Open Cloud lockfile sync
│   └── upload_roblox_group_asset.py   # Uploader resmi ke Roblox Group 927479567
├── tools/
│   └── blender_mcp_addon.py           # Bridge MCP untuk live Blender
└── build/
    ├── asset-ids.json                 # Registri Asset ID Roblox yang sudah approved
    ├── sfx-catalog.json               # Katalog SFX Creator Store terverifikasi
    └── generated/                     # Output Luau registry hasil sync_assets.py
```
