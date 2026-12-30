# Collaboration, Agent Harness & Workflow Guide - *Desa Jagad Liya* (1996)

Technical guide for collaborating on [`https://github.com/AxelS27/alam-lain`](https://github.com/AxelS27/alam-lain), covering the hybrid GitHub + Roblox Studio architecture, shared AI Agent Harness setup, Blender MCP connection, and conflict-free branching and Pull Requests.

---

## Roblox Studio & Repository Anchors

| Anchor | Value |
| :--- | :--- |
| **GitHub Repository** | [`https://github.com/AxelS27/alam-lain`](https://github.com/AxelS27/alam-lain) |
| **Roblox Place Name** | `testing-gemini` *(legacy working codename in older containers: `Desa Wening`)* |
| **Place ID** | `113292621701485` |
| **Universe ID** | `10781048567` |
| **Creator Type / Group ID** | `Group` / **`927479567`** *(all new assets must be uploaded to this Group)* |
| **Authoritative Story Bible** | [`docs/story-master.md`](story-master.md) (v2.9) |

---

## 1. Hybrid Source of Truth (GitHub vs. Roblox Studio)

This repository serves as the **shared brain** connecting our AI Agent Harnesses, canon docs, procedural Blender recipes, and 3D ghost/entity handoff assets (`.fbx`/`.glb`), while live Luau scripts, ScreenGuis, and maps live inside Roblox Studio.

```mermaid
flowchart LR
    subgraph Repo["GitHub: AxelS27/alam-lain (Shared Brain)"]
        Harness["AGENTS.md + context/ + .agents/"]
        Docs["docs/ (Story, Art, Budgets, Map)"]
        Entities["assets/entities/ (Git LFS: .fbx / .glb / PBR / previews)"]
        Registry["build/asset-ids.json + build/sfx-catalog.json"]
    end

    subgraph Artist["3D Ghost Artist"]
        A_Agent["AI Agent Harness (blender-3d-specialist)"]
        Blender["Live Blender + tools/blender_mcp_addon.py"]
    end

    subgraph Lead["Lead / Studio Integration"]
        L_Agent["AI Agent Harness (game-director + MCP)"]
        Uploader["scripts/upload_roblox_group_asset.py"]
        Studio["Roblox Studio (Group 927479567, Team Create)"]
    end

    Entities -->|"PR branch entity/<name>"| Repo
    Docs --> A_Agent
    Harness --> A_Agent
    A_Agent <--> Blender
    Blender --> Entities

    Repo -->|"git pull origin main"| L_Agent
    L_Agent --> Uploader
    Uploader -->|"Upload to Group 927479567"| Studio
    Studio -->|"Record Asset ID"| Registry
```

### What Lives Where

| Location | Git Status | Purpose |
| :--- | :---: | :--- |
| `AGENTS.md`, `context/`, `.agents/` | **Tracked (Git)** | Shared **AI Agent Harness**: rules, skills, custom agents, `DESIGN_SYSTEM.md`, and `dialogue-ledger.md` |
| `docs/` | **Tracked (Git)** | Story bible v2.9, exploration blueprint, art style spec, 3D budgets, map plans, and `progress-tracker.md` |
| `assets/entities/` | **Tracked (Git LFS)** | **Dedicated ghost/entity dropzone** (`.fbx`, `.glb`, PBR textures, `previews/`, `manifest.json`) |
| `assets/roblox_sync/` | **Tracked (Git LFS)** | Image and audio assets synced via `Asphalt` (`asphalt.toml`) |
| `scripts/blender/`, `tools/` | **Tracked (Git)** | Procedural `bpy` recipes, `entities/` helpers, and `blender_mcp_addon.py` |
| `build/*.json`, `build/generated/` | **Tracked (Git)** | Approved Asset ID registry (`asset-ids.json`), SFX catalog (`sfx-catalog.json`), SHA-256 lockfile, and generated Luau |
| `build/textures/`, `build/meshes/`, `build/audio/`, `build/previews/`, `build/*.blend`, `*.blend1` | **Gitignored** | Heavy local build cache (~2.0 GB), already uploaded to Group `927479567` and reproducible from `scripts/blender/` |
| `.env` | **Gitignored** | Local Open Cloud API key (safe template provided in [`.env.example`](../.env.example)) |
| Live Luau scripts, ScreenGuis, Maps, Remotes | **Roblox Studio** | Lives directly in Place `113292621701485` (inspected via Roblox Studio MCP) |

---

## 2. Connecting AI Agent Harnesses Across Collaborators

Because `AGENTS.md`, `context/`, and `.agents/` are committed directly in this repository, every collaborator's AI assistant automatically shares the same canon, art rules, and technical standards the moment they open the workspace:

| Harness Component | Location | Shared Benefit |
| :--- | :--- | :--- |
| **Intent Layer** | [`AGENTS.md`](../AGENTS.md) & `context/*/AGENTS.md` | Service architecture, project invariants, and automatic task routing on every new session |
| **Custom Agents** | `.agents/agents/` | 5 specialist agents: `blender-3d-specialist` (primary for the 3D Ghost Artist), `game-director`, `luau-security-reviewer`, `roblox-qa-playtester`, `story-canon-auditor` |
| **Skills & SOPs** | `.agents/skills/*/SKILL.md` | Includes **`github-collab-autosync`** (automatic pull/push/PR for non-programmers), `blender-image-to-3d`, `reference-modeling`, `game-asset-modeling`, `uv-guided-texturing`, and `dialogue-ledger.md` |
| **Blender MCP Bridge** | [`tools/blender_mcp_addon.py`](../tools/blender_mcp_addon.py) | Connects the AI agent directly to live Blender for mesh validation and preview renders |

### First-Time Setup for a New Collaborator (3D Ghost Artist)

1. **Install Git LFS** (once per machine):
   ```powershell
   git lfs install
   ```
2. **Clone the repository:**
   ```powershell
   git clone https://github.com/AxelS27/alam-lain.git
   cd alam-lain
   ```
3. **No API Key required:** 3D Ghost Artists do **not** need `ROBLOX_OPEN_CLOUD_API_KEY`. Submit models via Pull Request and the Lead handles uploading to Group `927479567`.
4. **Enable the Blender MCP Addon (2 minutes):**
   - Open **Blender** -> `Edit` -> `Preferences` -> `Add-ons` -> `Install from Disk...` -> select `tools/blender_mcp_addon.py` -> enable the checkbox.
5. **Open the `alam-lain` folder in your agent IDE** (Antigravity / Cursor / Claude Code) and select the **`blender-3d-specialist`** agent.
   - Thanks to [`github-collab-autosync`](../.agents/skills/github-collab-autosync/SKILL.md), syncing is **100% automatic with zero manual commands**. Every time a session starts inside this repo, the AI agent silently pulls new updates from `origin/main`, and whenever a model is finished, it automatically pushes to `entity/<name>` and opens/updates a Pull Request.
   - *(Optional continuous background sync even while Blender is open without chatting)* Run `powershell -ExecutionPolicy Bypass -File scripts/auto_sync_watch.ps1` to poll and sync `origin/main` safely every 60 seconds.

---

## 3. Branching, Pull Requests & Anti-Conflict Rules

We use **Protected `main` + Scoped Branches**. Never push work directly to `main`.

| Branch Prefix | Example | Owner & Scope |
| :--- | :--- | :--- |
| `main` | `main` | **Protected** - canonical stable state, updated only via Pull Request |
| `entity/<name>` | `entity/penari-merah` | **3D Ghost Artist** - touches only `assets/entities/<entity_id>/` (and optional `scripts/blender/entities/`) |
| `env/<asset>` | `env/b06-props` | Environment/Prop artist - environment models and `scripts/blender/pieces/` recipes |
| `feat/<feature>` | `feat/act2a-penari-merah` | Lead/Programmer - gameplay integration, docs, and `build/asset-ids.json` |
| `fix/<issue>` | `fix/b15-door` | Bug fixes or broken asset patches |
| `harness/<topic>` | `harness/entity-skill` | Updates to `AGENTS.md`, `context/`, or `.agents/` |

### 5 Golden Rules to Prevent Merge Conflicts

1. **One entity = one folder = one branch.** `entity/penari-merah` only edits `assets/entities/penari_merah/`. Never have two people edit the same `.blend`/`.fbx`/`.glb` file on separate branches.
2. **Always pull `origin/main` before starting** (handled automatically by `github-collab-autosync`) so `AGENTS.md` and `docs/story-master.md` stay current.
3. **Single owner for `build/asset-ids.json`:** The 3D Artist pushes models, textures, `previews/`, and `manifest.json` via PR. The **Lead** reviews, merges, uploads to Group `927479567`, and updates `build/asset-ids.json` (zero JSON conflicts).
4. **Always include `previews/` (`front.png`, `side.png`, `back.png`) in PRs**, since GitHub does not render full PBR materials for `.fbx` files.
5. **Never commit `.env` or local `build/meshes|textures|audio` caches.**

### Daily Workflow - 3D Ghost Artist (Manual or Automatic via Agent)

```powershell
# 1. Pull the latest updates before starting
git checkout main
git pull origin main

# 2. Create a scoped branch for one entity
git checkout -b entity/penari-merah

# 3. Save .fbx/.glb, textures/, previews/, and manifest.json inside assets/entities/penari_merah/
# 4. Commit and push (Git LFS handles binary files automatically)
git add assets/entities/penari_merah
git commit -m "feat(entity): add penari_merah high/low fbx and previews"
git push -u origin entity/penari-merah
```

### Daily Workflow - Lead (Review & Roblox Studio Integration)

1. Review `previews/`, `manifest.json`, triangle budgets, and Roblox moderation safety on the PR.
2. **Merge the PR** into `main`, then run `git pull origin main` locally.
3. Upload approved assets to **Roblox Group `927479567`**:
   ```powershell
   python scripts/upload_roblox_group_asset.py upload assets/entities/penari_merah/penari_merah_high.fbx --type Model --name PenariMerah_High_1996 --wait-approved
   ```
4. Import the model into `ReplicatedStorage.HorrorTemplates` (or the target entity rig container) in Roblox Studio, record the Asset ID in `build/asset-ids.json`, and update `docs/progress-tracker.md` + `context/world-assets/AGENTS.md`.
