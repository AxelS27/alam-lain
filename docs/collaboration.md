# Collaboration, Agent Harness & Workflow Guide — *Desa Jagad Liya* (1996)

Panduan teknis lengkap untuk kolaborasi tim di [`https://github.com/AxelS27/alam-lain`](https://github.com/AxelS27/alam-lain), mencakup arsitektur *Hybrid Source of Truth*, sinkronisasi AI Agent Harness, setup Blender MCP, dan sistem branching/PR anti-konflik.

---

## Anchor Roblox Studio & Repository

| Anchor | Nilai |
| :--- | :--- |
| **Repository GitHub** | [`https://github.com/AxelS27/alam-lain`](https://github.com/AxelS27/alam-lain) |
| **Roblox Place Name** | `testing-gemini` *(working codename lama di beberapa container: `Desa Wening`)* |
| **Place ID** | `113292621701485` |
| **Universe ID** | `10781048567` |
| **Creator Type / Group ID** | `Group` / **`927479567`** *(semua aset baru wajib di-upload ke Group ini)* |
| **Authoritative Story Bible** | [`docs/story-master.md`](story-master.md) (v2.9) |

---

## 1. Arsitektur *Hybrid Source of Truth* (GitHub vs Roblox Studio)

Repository ini adalah **otak bersama (*Shared Brain*)** untuk menyambungkan **AI Agent Harness**, dokumentasi kanon, skrip Blender, dan ruang serah-terima model 3D hantu/entitas (`.fbx`/`.glb`), sementara live Luau scripts, UI, dan map berada di Roblox Studio.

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
| `.env` | **Gitignored** | API key Open Cloud lokal (template aman tersedia di [`.env.example`](../.env.example)) |
| Live Luau scripts, ScreenGuis, Maps, Remotes | **Roblox Studio** | Hidup langsung di dalam Place `113292621701485` (diinspeksi via Roblox Studio MCP) |

---

## 2. Menyambungkan AI Agent Harness Antar-Kolaborator

Karena `AGENTS.md`, `context/`, dan `.agents/` di-commit langsung di root repo ini, **AI Agent milik Lead dan AI Agent milik kolaborator otomatis punya "otak", standar visual, dan konteks cerita yang sama** begitu membuka folder repo:

| Komponen Harness | Lokasi | Manfaat Bersama |
| :--- | :--- | :--- |
| **Intent Layer** | [`AGENTS.md`](../AGENTS.md) & `context/*/AGENTS.md` | Arsitektur service, invariant proyek, & routing tugas otomatis tiap sesi baru |
| **Custom Agents** | `.agents/agents/` | 5 agen spesialis: `blender-3d-specialist` (utama untuk 3D Ghost Artist), `game-director`, `luau-security-reviewer`, `roblox-qa-playtester`, `story-canon-auditor` |
| **SOP & Skills** | `.agents/skills/*/SKILL.md` | Termasuk **`github-collab-autosync`** (auto-pull/push/PR ramah non-programmer), `blender-image-to-3d`, `reference-modeling`, `game-asset-modeling`, `uv-guided-texturing`, `dialogue-ledger.md` |
| **Blender MCP Bridge** | [`tools/blender_mcp_addon.py`](../tools/blender_mcp_addon.py) | Menghubungkan AI agent langsung ke Blender aktif untuk validasi mesh & render preview |

### Setup Awal untuk Kolaborator Baru (3D Ghost Artist)

1. **Install Git LFS** (sekali saja per komputer):
   ```powershell
   git lfs install
   ```
2. **Clone repository:**
   ```powershell
   git clone https://github.com/AxelS27/alam-lain.git
   cd alam-lain
   ```
3. **API Key tidak diperlukan:** 3D Ghost Artist **tidak membutuhkan `ROBLOX_OPEN_CLOUD_API_KEY`**. Cukup kirim model via Pull Request; Lead yang meng-upload ke Group `927479567`.
4. **Aktifkan Blender MCP Addon (2 menit):**
   - Buka **Blender** → `Edit` → `Preferences` → `Add-ons` → `Install from Disk...` → pilih `tools/blender_mcp_addon.py` → aktifkan centangnya.
5. **Buka folder `alam-lain` di IDE ber-agent** (Antigravity / Cursor / Claude Code) dan pilih agent **`blender-3d-specialist`**.
   - Berkat skill [`github-collab-autosync`](../.agents/skills/github-collab-autosync/SKILL.md), kolaborator non-programmer **tidak perlu menghafal perintah Git** — AI agent otomatis menarik update terbaru dari `origin/main` di awal sesi, lalu membuat branch `entity/<nama>`, commit, push LFS, dan menyiapkan Pull Request saat task selesai.

---

## 3. Sistem Branching, Pull Request & Aturan Anti-Konflik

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
2. **Selalu `git pull origin main` sebelum mulai bekerja** (otomatis dilakukan oleh skill `github-collab-autosync`) agar konteks `AGENTS.md` dan `docs/story-master.md` selalu versi terbaru.
3. **Pemisahan upload `build/asset-ids.json`:** 3D Artist cukup push model + tekstur + `previews/` + `manifest.json` lewat PR. **Lead (Axel)** yang me-review, merge PR, meng-upload ke Roblox Group `927479567`, dan memperbarui `build/asset-ids.json` — **nol konflik JSON**.
4. **Wajib lampirkan render `previews/` (`front.png`, `side.png`, `back.png`) di PR**, karena GitHub tidak menampilkan material PBR lengkap untuk file `.fbx`.
5. **Jangan pernah commit `.env` atau folder cache `build/meshes|textures|audio`.**

### Alur Kerja Harian — 3D Ghost Artist (Manual / Otomatis via Agent)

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

### Alur Kerja Harian — Lead (Review & Integrasi Roblox Studio)

1. Review `previews/`, `manifest.json`, triangle count, dan aman moderasi Roblox pada PR.
2. **Merge PR** ke `main`, lalu `git pull origin main` di komputer lokal.
3. Upload aset ke **Roblox Group `927479567`**:
   ```powershell
   python scripts/upload_roblox_group_asset.py upload assets/entities/penari_merah/penari_merah_high.fbx --type Model --name PenariMerah_High_1996 --wait-approved
   ```
4. Import model ke `ReplicatedStorage.HorrorTemplates` (atau rig container terkait) di Roblox Studio, catat Asset ID di `build/asset-ids.json`, dan update `docs/progress-tracker.md` + `context/world-assets/AGENTS.md`.
