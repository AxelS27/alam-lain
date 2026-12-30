# Collaboration, Agent Harness & Workflow Guide - *Desa Jagad Liya* (1996)

Technical guide for collaborating on [`https://github.com/AxelS27/alam-lain`](https://github.com/AxelS27/alam-lain), covering the **3-tier hybrid architecture** (GitHub + Google Drive 5 TB + Roblox Studio), shared AI Agent Harness setup, Blender MCP connection, and conflict-free branching and Pull Requests.

---

## Roblox Studio & Repository Anchors

| Anchor | Value |
| :--- | :--- |
| **GitHub Repository** | [`https://github.com/AxelS27/alam-lain`](https://github.com/AxelS27/alam-lain) |
| **Google Drive Root Folder** | **[`Alam Lain/`](https://drive.google.com/drive/folders/1ERunKL9YOheoQD6qbvQIS8RMREo4B03y)** *(5 TB Drive, folder ID `1ERunKL9YOheoQD6qbvQIS8RMREo4B03y`, spec in [`docs/drive-storage.json`](drive-storage.json))* |
| **Roblox Place Name** | `testing-gemini` *(legacy working codename in older containers: `Desa Wening`)* |
| **Place ID** | `113292621701485` |
| **Universe ID** | `10781048567` |
| **Creator Type / Group ID** | `Group` / **`927479567`** *(all new assets must be uploaded to this Group)* |
| **Authoritative Story Bible** | [`docs/story-master.md`](story-master.md) (v2.9) |

---

## 1. 3-Tier Hybrid Architecture (GitHub + Google Drive + Roblox Studio)

To avoid GitHub's 100 MB file limit and 1 GB free Git LFS quota while keeping **every single 3D house, interior, prop, ghost, texture, `.blend`, and audio file** shared and searchable:

```mermaid
flowchart LR
    subgraph GitHub["GitHub: AxelS27/alam-lain (Shared Brain)"]
        Harness["AGENTS.md + context/ + .agents/"]
        Docs["docs/ (Story, Art, Budgets, drive-storage.json)"]
        Catalog["build/drive-catalog.json + asset-ids.json"]
        ReviewFiles["assets/entities/<id>/ (manifest.json + previews/)"]
    end

    subgraph GDrive["Google Drive 5TB: Alam Lain/"]
        DEntities["entities/ (.fbx, .glb, .blend, textures, source)"]
        DEnv["environments/ (blend/, meshes/, textures/, previews/)"]
        DAudio["audio/ (voice atlases, SFX backups)"]
    end

    subgraph Artist["3D Artist + AI Agent"]
        A_Agent["blender-3d-specialist + drive_sync.py"]
        Blender["Live Blender + blender_mcp_addon.py"]
    end

    subgraph Lead["Lead (@AxelS27) + Studio"]
        L_Agent["game-director + Studio MCP"]
        Uploader["scripts/upload_roblox_group_asset.py"]
        Studio["Roblox Studio (Group 927479567)"]
    end

    A_Agent <--> Blender
    A_Agent -->|"push-entity"| DEntities
    DEnv -->|"pull-build (reference houses)"| A_Agent
    A_Agent -->|"PR branch entity/<name>"| ReviewFiles

    Catalog -.->|"find <query> (zero-download search)"| A_Agent
    Catalog -.->|"find <query>"| L_Agent

    ReviewFiles -->|"Review & merge to main"| L_Agent
    DEntities -->|"pull-entity"| L_Agent
    L_Agent --> Uploader
    Uploader -->|"Upload to Group 927479567"| Studio
```

### What Lives Where

| Layer | Status | Contents |
| :--- | :---: | :--- |
| **GitHub (`AGENTS.md`, `context/`, `.agents/`)** | Tracked (Git) | Shared AI Agent Harness: rules, skills, custom agents, `DESIGN_SYSTEM.md`, `dialogue-ledger.md` |
| **GitHub (`docs/`, `scripts/`, `build/*.json`)** | Tracked (Git) | Story bible, exploration blueprint, art/budget specs, `drive-storage.json`, `drive-catalog.json`, `asset-ids.json`, `sfx-catalog.json`, procedural `bpy` recipes, sync tools |
| **GitHub (`assets/entities/<id>/`)** | Tracked (Git/LFS) | **New PRs:** lightweight `manifest.json` (`"storage": "gdrive"`, `"drivePath"`) + `previews/front|side|back.png` for instant visual PR review *(existing 6 merged entities remain backwards compatible)* |
| **Google Drive (`Alam Lain/`)** | 5 TB Cloud | **All heavy binaries:** `entities/` (`.fbx`, `.glb`, `.blend`, textures, animations, `source/`), `environments/` (`blend/`, `meshes/`, `textures/`, `previews/`, `renders/`), and `audio/` |
| **Roblox Studio (`113292621701485`)** | Cloud Place | Live Luau scripts, ScreenGuis, Remotes, Templates, and Maps |
| **`.env` & `*.blend1..3`** | Local Only | Secrets and Blender autosaves (never committed or uploaded) |

### Google Drive Folder Layout (`Alam Lain/`)

```text
Alam Lain/
├── entities/            # All ghost/entity deliverables per <entity_id>/
├── environments/
│   ├── blend/           # 31+ master .blend files (houses, interiors, props)
│   ├── meshes/          # 176+ .glb/.fbx houses, interiors, modular kits, props
│   ├── textures/        # Baked PBR maps & MaterialVariant textures
│   ├── previews/        # Environment preview renders
│   └── renders/         # Hero renders
├── audio/               # Voice atlases & SFX backups
└── _catalog/
    └── drive-catalog.json
```

---

## 2. Setting Up Google Drive + AI Agent Harness (2 Minutes)

### Step A: Install Google Drive for Desktop
1. Download and install **Google Drive for Desktop** on Windows/macOS and sign in.
2. **Owner (`@AxelS27`):** Share the [`Alam Lain`](https://drive.google.com/drive/folders/1ERunKL9YOheoQD6qbvQIS8RMREo4B03y) folder with collaborators as **Editor**.
3. **Collaborator (3D Artist):** Open **Shared with me** in Google Drive Web (or open the link above), right-click `Alam Lain` -> **Organize -> Add shortcut -> My Drive** so it mounts cleanly on your computer.
4. Run `python scripts/drive_sync.py status` to confirm it auto-detected the mount path! *(If your Drive lives in a custom path, set `JAGAD_LIYA_DRIVE_ROOT=<full-path>` inside local `.env`.)*

### Step B: Clone Repo & Enable Blender MCP
1. `git lfs install` *(once per machine)*
2. `git clone https://github.com/AxelS27/alam-lain.git && cd alam-lain`
3. Open **Blender** -> `Edit` -> `Preferences` -> `Add-ons` -> `Install from Disk...` -> select `tools/blender_mcp_addon.py` -> enable it.
4. Open the `alam-lain` folder in your agent IDE and select **`blender-3d-specialist`**.

### How AI Agent Harnesses Read Both GitHub & Drive
- Every agent automatically reads [`AGENTS.md`](../AGENTS.md), [`docs/drive-storage.json`](drive-storage.json), and [`build/drive-catalog.json`](../build/drive-catalog.json).
- To search for any house, interior, prop, `.blend`, `.glb`, or entity without downloading 2 GB locally:
  ```powershell
  python scripts/drive_sync.py find warung
  python scripts/drive_sync.py find b01_family_house
  ```
- To grab a specific reference `.blend` or `.glb` onto local disk:
  ```powershell
  python scripts/drive_sync.py pull-build --category blend
  python scripts/drive_sync.py pull-entity penari_merah
  ```
- Thanks to [`github-collab-autosync`](../.agents/skills/github-collab-autosync/SKILL.md), syncing from `origin/main` on Turn 1 and pushing completed entities to Drive + PR happen **100% automatically with zero manual Git commands**.

---

## 3. `scripts/drive_sync.py` Quick Reference

| Command | Who Uses It | What It Does |
| :--- | :---: | :--- |
| `python scripts/drive_sync.py status` | Everyone | Checks Google Drive mount status and prints catalog counts/sizes |
| `python scripts/drive_sync.py init-dirs` | Lead | Creates the canonical `Alam Lain/` folder tree in Drive |
| `python scripts/drive_sync.py push-build` | Lead | Incrementally backs up `build/` (`.blend`, `meshes`, `textures`, `audio`, `previews`, `renders`) to Drive & updates `build/drive-catalog.json` |
| `python scripts/drive_sync.py push-all-entities` | Lead | Mirrors all existing `assets/entities/` folders into Drive and updates manifests/catalog |
| `python scripts/drive_sync.py push-entity <id>` | 3D Artist | Uploads one entity's heavy files to Drive and stamps `"storage": "gdrive"` + `"drivePath"` in `manifest.json` |
| `python scripts/drive_sync.py pull-entity <id>` | Lead | Downloads an approved entity's `.fbx`/`.glb`/textures from Drive into local `assets/entities/<id>/` |
| `python scripts/drive_sync.py pull-build --category blend` | Everyone | Downloads reference `.blend` masters (`all | blend | meshes | textures | previews | renders | audio`) |
| `python scripts/drive_sync.py find <query>` | Everyone / Agents | Searches every indexed asset across Drive and local catalog |
| `python scripts/drive_sync.py catalog` | Lead | Rebuilds `build/drive-catalog.json` and mirrors it to `_catalog/drive-catalog.json` |

---

## 4. Branching, Pull Requests & Anti-Conflict Rules

We use **Protected `main` + Scoped Branches**. Only `@AxelS27` can merge into `main` (enforced via `.github/CODEOWNERS` + GitHub Ruleset `protect-main` + GitHub Actions check `Validate Repo, JSON & 3D Entities`).

| Branch Prefix | Example | Owner & Scope |
| :--- | :--- | :--- |
| `main` | `main` | **Protected** - canonical stable state, updated only via Pull Request |
| `entity/<name>` | `entity/bayangan-sela` | **3D Ghost Artist** - `manifest.json` + `previews/` (+ optional `scripts/blender/entities/`); heavy binaries go to Drive |
| `env/<asset>` | `env/b06-props` | Environment/Prop artist - procedural `scripts/blender/pieces/` recipes; heavy outputs go to Drive |
| `feat/<feature>` | `feat/act2a-penari-merah` | Lead - gameplay integration, docs, `build/asset-ids.json`, and `build/drive-catalog.json` |
| `fix/<issue>` | `fix/b15-door` | Bug fixes or broken asset patches |
| `harness/<topic>` | `harness/drive-sync` | Updates to `AGENTS.md`, `context/`, or `.agents/` |

### 5 Golden Rules
1. **One entity = one folder = one branch.**
2. **Heavy binaries go to Google Drive; PR review files go to GitHub.** (Zero LFS bloat; fallback to LFS only if Drive is temporarily unmounted.)
3. **Single owner for `build/asset-ids.json` and `build/drive-catalog.json`.** Collaborators never edit these on `entity/*` branches; Lead refreshes them on `main` after merging (zero JSON conflicts).
4. **Always include `previews/` (`front.png`, `side.png`, `back.png`) in every entity PR.**
5. **Never commit `.env`, `*.blend1..3`, or raw `build/meshes|textures|audio` caches.**

### Lead Integration Workflow After Merging an Entity PR
1. Pull `main` and fetch the entity binaries from Drive:
   ```powershell
   git checkout main
   git pull origin main
   python scripts/drive_sync.py pull-entity <entity_id>
   ```
2. Upload to **Roblox Group `927479567`**:
   ```powershell
   python scripts/upload_roblox_group_asset.py upload assets/entities/<entity_id>/<entity_id>_high.fbx --type Model --name <DisplayName>_High_1996 --wait-approved
   ```
3. Import into `ReplicatedStorage.HorrorTemplates` in Studio, record the Asset ID in `build/asset-ids.json`, refresh `python scripts/drive_sync.py catalog`, and update `docs/progress-tracker.md`.
