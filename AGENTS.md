# AGENTS.md — Desa Jagad Liya (1996)

## 1. Project Overview

- **Canonical Title:** *Desa Jagad Liya* (1996) — Book 1 of 4 (*Catur Penguasa Mata Angin Nusantara*)
- **Genre & Tone:** Grounded, semi-realistic 1996 rural Central Java investigative survival horror (1–4 players, solo or co-op).
- **Core Gameplay Loop:** Drive/explore on foot -> interview NPCs & inspect physical clues -> solve grounded environmental tasks & locks (sweeping, firewood, fuel, keys, tools) -> track live objectives & journal -> survive dark exploration, weather, and (planned) stealth/chase encounters.
- **Naming Alias (`Desa Wening`):** Earlier asset-pipeline docs and Studio containers still use the working village codename **`Desa Wening`** (`ReplicatedStorage.DesaWeningTemplates`, `WeningLightingPresets`, `Workspace.WeningAssetShowcase`, `docs/art-style-spec.md`, `docs/budgets.md`, `docs/map-grid-plan.md`). The canonical in-game and story title is ***Desa Jagad Liya* (1996)**.
- **Authoritative Story Bible:** Always consult [docs/story-master.md](docs/story-master.md) (v2.9) for lore, characters, timeline, weather arc, and beat sheet, and [docs/exploration-design.md](docs/exploration-design.md) for the 100% building exploration matrix, logical obstacles, anti-sequence-break rules, `NpcBehaviorService`, and `HorrorDirector`.

## 2. Studio & Repository Anchors

- **Roblox Studio Place:** `testing-gemini` (`placeId: 113292621701485`, `universeId: 10781048567`, `CreatorType: Group`, `GroupId: 927479567`, uploader personal `UserId: 962902784`).
- **Group Asset Upload Policy:** Because the place is Group-owned (`927479567`), upload all new Audio (>6s) / Model / Image assets directly to Group `927479567` using `python scripts/upload_roblox_group_asset.py upload ...` (powered by `ROBLOX_OPEN_CLOUD_API_KEY` in local `.env`) so the experience has automatic access without manual Creator Hub Universe ID grants.
- **Source of Truth Split (3-Tier Hybrid Architecture):**
  - **Live Luau scripts, UI ScreenGuis, Remotes, Templates, and Maps** live inside Roblox Studio. Always inspect live instances via Roblox Studio MCP (`search_game_tree`, `script_read`, `script_grep`, `inspect_instance`).
  - **GitHub (`AxelS27/alam-lain`)** holds the shared Agent Harness (`AGENTS.md` + `context/` + `.agents/`), canon specs ([docs/](docs/story-master.md)), procedural Blender recipes (`scripts/blender/`), asset registries ([build/asset-ids.json](build/asset-ids.json), [build/drive-catalog.json](build/drive-catalog.json)), storage contract ([docs/drive-storage.json](docs/drive-storage.json)), and lightweight entity PR review files (`assets/entities/<id>/manifest.json` + `previews/*.png`).
  - **Google Drive (5 TB - `Alam Lain/`, [folder link](https://drive.google.com/drive/folders/1ERunKL9YOheoQD6qbvQIS8RMREo4B03y))** holds ALL heavy binary assets (`.blend` masters, `.glb`/`.fbx` houses/interiors/props/entities, baked PBR textures, audio, renders). Always discover binaries via [build/drive-catalog.json](build/drive-catalog.json) or `python scripts/drive_sync.py find <query>`, and sync via `scripts/drive_sync.py` (auto-detects Google Drive for Desktop mount or `JAGAD_LIYA_DRIVE_ROOT` in `.env`).

## 3. Core Runtime Architecture

### Server Bootstrap (`ServerScriptService`)
- `ServerScriptService.ServerMain` instantiates core infrastructure first (`AntiCheatService`, `LockService`), injects them into its domain services (25 registered services total), and calls `:Start()` in deterministic order:
  1. `AntiCheatService`
  2. `LockService`
  3. `InventoryService`
  4. `DoorService`
  5. `FlashlightService`
  6. `CameraService`
  7. `HolsterService`
  8. `BandageService`
  9. `CharacterSyncService`
  10. `LivesService`
  11. `MotorcycleService`
  12. `PrologueService`
  13. `WeatherService`
  14. `DialogueService`
  15. `SeatService`
  16. `WarungChoreService`
  17. `MapTransitionService`
  18. `Act1IntroService`
  19. `InteriorPropService`
  20. `LightSwitchService`
  21. `NpcBehaviorService`
  22. `WorldBarrierService`
  23. `HorrorDirectorService`
  24. `Act1StoryService`
  25. `PenariMerahService`
- **`ObjectiveService` & `DevAccess` Exceptions:** `ServerScriptService.Services.ObjectiveService` and `ServerScriptService.Services.DevAccess` are standalone helper modules (`require`d directly by domain services) — they are **not** instantiated in `ServerMain`'s `serviceList`. `DevAccess.CanUseChapterSelect(player)` guards `F8` chapter jumps in **both** Studio and Roblox **Team Test** cloud servers (where server-side `RunService:IsStudio()` is `false` while `PrivateServerId ~= "" and PrivateServerOwnerId == 0`, further scoped to `OWNER_USER_ID` or group creator rank >= 1).
- `ServerScriptService.RuntimeHorrorLighting` manages server-side lighting baseline.

### Shared Modules (`ReplicatedStorage.Shared`)
`GameConfig` (frozen gameplay/anti-cheat constants), `WorldBarrierConfig` (frozen single-source outer bounds & fade config for `WorldBarrierService` + `WorldBarrierController`), `DialogueData`, `DialogueClient`, `ObjectiveData`, `PhotoTargetData`, `NpcExpressions`, `KeyRegistry`, `RadioData`, `Maid`, `RemoteRateLimiter`, `TypeGuard`.

### Remotes (`ReplicatedStorage.Remotes`)
Static + service-created remotes: `Act1IntroEvent`, `Act1StoryEvent`, `BandageUseEvent`, `CameraEvent`, `CrouchEvent`, `DeathEvent`, `DialogueEvent`, `DoorEvent`, `FlashlightToggleEvent`, `FootstepEvent` [Unreliable], `HeadLookEvent` [Unreliable], `HorrorDirectorEvent`, `InteriorPropEvent`, `ItemDropEvent`, `ItemPickupEvent`, `LockInteractEvent`, `MapTransitionEvent`, `MotorcycleActionEvent`, `NpcBehaviorEvent`, `ObjectiveEvent`, `PenariMerahEvent`, `PrologueEvent`, `ReviveEvent`, `SeatEvent`, `WarungChoreEvent`, `WeatherThunderEvent`, `WorldBarrierEvent`.

## 4. Global Invariants & Critical Gotchas

1. **No Optional Side Quests:** Per [docs/story-master.md](docs/story-master.md) v2.9, both `SQ-01..SQ-06` (village mini-tasks) and `DOC-01..DOC-05` (35mm journalist documentation quests) are **mandatory Main Quest steps** woven into the linear progression. Never frame or gate them as optional side content.
2. **Anti-Cheat Playtest Grace:** `AntiCheatService` rubberbands/kicks fast teleports. Before teleporting a player during Studio playtests, set `ServerStorage:SetAttribute("StudioTeleportGraceUntil_" .. player.UserId, os.clock() + N)`.
3. **`execute_luau` Module Cache Isolation:** Studio MCP `execute_luau` runs with its own `require()` cache separate from `ServerMain`'s runtime cache. Do not assume `require(ObjectiveService)` inside `execute_luau` shares in-memory state with running server services.
4. **R15 Procedural Animation Split:**
   - **Player procedural rigs** (`MotorcycleDriveController`, `WarungSweepController`) must write `Motor6D.Transform` in `RunService.Stepped`.
   - **NPC procedural posing** (`NpcExpressionController`) lerps `Motor6D.C0` in `RunService.RenderStepped`.
5. **Elderly / "Mbah" NPC Rule:** Any NPC whose `Name`, `SpeakerKey`, or `DisplayName` contains `"mbah"` (case-insensitive) or has `IsElderly = true` automatically receives hunched elderly posture in `NpcExpressionController`.
6. **Audio Asset Policy:** Use verified Creator Store foley (`ProSoundEffects`) for SFX. Never generate synthetic SFX or NPC TTS audio unless explicitly requested by the user.
7. **Mandatory Visual Verification:** After any Roblox Studio visual, spatial, placement, pose, lighting, or UI change, capture a live `screen_capture` and inspect it with `read_file` before declaring the task complete.
8. **Clean Indicator Rule (User-Mandated):** Any new UI indicator, meter, hint, progress bar, or QTE must mimic either `MotorHintsUI` (motorcycle HUD) or the flashlight battery `StatusRow` in `EquippedItemHintsUI` — box-free `RobotoMono`, dark keycaps, thin rounded tracks. Exact specs in [context/ui/DESIGN_SYSTEM.md](context/ui/DESIGN_SYSTEM.md) §0.
9. **Intentionally Session-Scoped (No DataStore / No Checkpoint):** By design, the game has **no DataStore save/load and no persistent checkpoints**. All progression, inventory, notes, and chore states are strictly session-scoped (Player/Instance attributes and server memory). Do not add DataStore persistence unless the user explicitly reverses this rule.
10. **Dialogue Memory Ledger Mandatory Sync:** Before drafting or editing ANY dialogue/narration, ALWAYS read `.agents/skills/horror-dialogue-memory-ledger/references/dialogue-ledger.md` to verify who already met, what facts were already spoken, and what remains locked. Whenever ANY dialogue (`DialogueData`, cutscene controllers) or [docs/story-master.md](docs/story-master.md) changes, sync `dialogue-ledger.md` in the exact same turn.

## 5. Semantic System Map

| Semantic System | Child Context | Primary Scope |
| :--- | :--- | :--- |
| **Narrative, Dialogue & Objectives** | [context/narrative-objectives/AGENTS.md](context/narrative-objectives/AGENTS.md) | Story canon, dialogue beats/UI, NPC expressions & Mbah auto-hunch, live objective checklist & Journal sync |
| **Prologue, Map 1 & Warung Chore** | [context/prologue-warung/AGENTS.md](context/prologue-warung/AGENTS.md) | Prologue cutscene & road ride, Motorcycle system, Seating, SQ-01 Warung sweep/firewood/clue minigame, Map 1 landmarks |
| **Player, Inventory & Interactions** | [context/player-interactions/AGENTS.md](context/player-interactions/AGENTS.md) | First-person movement, `GameConfig`, `AntiCheatService`, Inventory/Tools/Inspect, Flashlight, Bandage, Lives/Revive, Doors/Locks |
| **UI & Visual Design System** | [context/ui/AGENTS.md](context/ui/AGENTS.md) & [context/ui/DESIGN_SYSTEM.md](context/ui/DESIGN_SYSTEM.md) | Static & dynamic ScreenGuis, UI mutual-exclusion attributes, `CustomPromptController`, Monochrome Horror HUD tokens |
| **World, Lighting, Audio & Assets** | [context/world-assets/AGENTS.md](context/world-assets/AGENTS.md) | Lighting presets, weather/ambience, Workspace areas, Blender procedural pipeline, `asset-ids.json`, unimplemented roadmap |

### Core Reference Docs
- [docs/story-master.md](docs/story-master.md) — Canonical lore, characters, weather arc, and full Main Story beat sheet (v2.9)
- [docs/exploration-design.md](docs/exploration-design.md) — ~3-hour Indoor/Outdoor exploration blueprint, 29-building matrix, anti-sequence-break rules, `NpcBehaviorService`, and `HorrorDirector`
- [docs/progress-tracker.md](docs/progress-tracker.md) — Granular checkbox-based development tracker across Milestone 0–6 (Prolog, Act 1A–1E, Act 2A–2C, Act 3A–3B, Act 4A–4B, QA/Polish)
- [docs/art-style-spec.md](docs/art-style-spec.md) — Locked color palette, matte PBR rules, lighting presets, mobile fairness
- [docs/budgets.md](docs/budgets.md) — Stud-to-meter scale (`1 stud = 0.28m`), closed-solid rules, LOD triangle caps
- [docs/map1-grid-plan.md](docs/map1-grid-plan.md) & [docs/map1-grid.json](docs/map1-grid.json) — Map 1 (Prologue forest road & Warung Mbah Ningsih)
- [docs/map-grid-plan.md](docs/map-grid-plan.md) & [docs/map-grid.json](docs/map-grid.json) — Main Village map blockout plan
- [build/asset-ids.json](build/asset-ids.json) — Approved Roblox asset IDs and PBR texture map registry

## 6. Automatic Skill Activation & Task Routing (Mandatory)

**Auto-Trigger Rule:** Never wait for the user to name a skill. Before planning, coding, modeling, set-dressing, or playtesting, **silently read and follow every `.agents/skills/<name>/SKILL.md` matching the task below** (plus relevant `context/<system>/AGENTS.md`).

| When the task involves... | Auto-Load Context & Skills (`.agents/skills/<name>/SKILL.md`) |
| :--- | :--- |
| **Any non-trivial feature, system, asset, polish, or bugfix (baseline quality bar)** | `do-your-best` |
| **Starting a work session, syncing GitHub updates, or finishing/submitting 3D entity work (especially for non-programmer collaborators)** | `github-collab-autosync` |
| **Horror pacing, scares, story beats, level flow, puzzles, transitions, or game feel** | `survival-horror-design-craft`, `horror-level-investigation-design`, `horror-game-feel-atmosphere`, `horror-zero-snap-continuity` |
| **Writing/refactoring Luau or running Studio MCP edits** | `roblox-modern-luau-studio-mcp`, `roblox-reusable-modular-oop` + Studio MCP `get_roblox_skill` (`rbx-docs-search`, `rbx-debug`, `rbx-device-simulator-lua`, `rbx-network-simulator`, `rbx-perf-profiling`, `rbx-unit-test`) |
| **Story beats, quests (`SQ-*`/`DOC-*`), dialogue, cutscenes, NPC posing** | [context/narrative-objectives/AGENTS.md](context/narrative-objectives/AGENTS.md), [docs/story-master.md](docs/story-master.md), `horror-dialogue-memory-ledger`, `horror-dialogue-conversation-craft`, `roblox-quest-beat-scaffolding`, `roblox-cinematic-cutscene`, `roblox-r15-procedural-pose-rig` |
| **Prologue ride, Motorcycle, Seating, or SQ-01 Warung Chore** | [context/prologue-warung/AGENTS.md](context/prologue-warung/AGENTS.md), `roblox-r15-procedural-pose-rig` |
| **Items, tools, keys, 3D clues, movement, doors/locks, co-op remotes, anti-cheat** | [context/player-interactions/AGENTS.md](context/player-interactions/AGENTS.md), `roblox-item-tool-onboarding`, `roblox-multiplayer-replication-security` |
| **HUD, prompts, modals, cross-device / mobile UI** | [context/ui/AGENTS.md](context/ui/AGENTS.md), [context/ui/DESIGN_SYSTEM.md](context/ui/DESIGN_SYSTEM.md), `roblox-ui-mobile-clean-indicator` |
| **Furnishing interiors (`B01`–`B23`), doors/switches, lighting, audio, AI/HorrorDirector, FPS** | [context/world-assets/AGENTS.md](context/world-assets/AGENTS.md), `roblox-interior-dressing-rigging`, `roblox-audio-soundscape`, `roblox-horror-ai-stealth`, `roblox-performance-profiling` |
| **Concept sheets, Blender 3D buildings/props/trees, UV texturing, map blockout, art look** | `reference-sheet-generator`, `blender-image-to-3d`, `blender-modular-kit-recipe`, `roblox-enterable-building`, `reference-modeling`, `game-asset-modeling`, `environment-artist`, `lowpoly-tree-generation`, `uv-guided-texturing`, `roblox-map-grid-blockout`, `roblox-stylized-art-direction` |
| **Verifying any visual, spatial, pose, UI, or gameplay change** | `roblox-visual-verification` (via `ServerStorage.CameraBookmarks`) + `roblox-automated-playtest-qa` |

### Custom Agents (`.agents/agents/`)

Delegate focused audits, playtests, reviews, or 3D builds via `invoke_subagent` (or select a `mainAgent: true` agent directly in the agent picker):

| Custom Agent | Access | When to Delegate / Select |
| :--- | :--- | :--- |
| [`game-director`](.agents/agents/game-director.md) | Read/Write + Shell + Web + MCP + Subagents (`mainAgent: true`, `subagent: false`) | Top-level Game Director, Lead Architect & Orchestrator: deep Q&A, root-cause debugging, freeform builds, and sequential `"next"` execution; enforces calm/slow/non-flashy/weighty (*berbobot*) craft, reuses assets first, and orchestrates specialists proportionally |
| [`story-canon-auditor`](.agents/agents/story-canon-auditor.md) | Read-only + MCP | Auditing `DialogueData`, cutscenes, `SQ-*`/`DOC-*` quests, and `docs/story-master.md` against `dialogue-ledger.md`, epistemic gates, and 1996 Indonesian voice craft |
| [`roblox-qa-playtester`](.agents/agents/roblox-qa-playtester.md) | Read-only + MCP | Running automated Studio playtests, capturing `CameraBookmarks` screenshots, checking console errors, and verifying Clean Indicator HUD compliance |
| [`luau-security-reviewer`](.agents/agents/luau-security-reviewer.md) | Read-only + MCP | Reviewing Luau services/controllers/remotes for 1–4 player co-op security, race conditions, Zero-Snap continuity, R15 pose split, and performance leaks |
| [`blender-3d-specialist`](.agents/agents/blender-3d-specialist.md) | Read/Write + Shell + MCP (`mainAgent: true`) | Building procedural `bpy` assets, enterable buildings, props, UVs, PBR textures, and Roblox-ready GLB/FBX exports in live active Blender |

## 7. Fresh-Session Protocol & Intent Check

1. **Start Here:** Read this root `AGENTS.md` first (loaded automatically every session).
2. **Auto-Sync Repo (Mandatory, Zero-Prompt):** On Turn 1 of every session inside this Git repo, immediately and silently run Phase 1 of `.agents/skills/github-collab-autosync/SKILL.md` (`git fetch origin main` + safe fast-forward/merge + `git lfs pull`) without asking the user. When a 3D entity task under `assets/entities/` finishes, immediately run Phase 2 (auto-branch `entity/<name>`, commit, push LFS, and open/update PR) without waiting to be asked.
3. **Auto-Load Skills & Context:** Immediately match the user's request against Section 6 and read the matching `.agents/skills/<name>/SKILL.md` + `context/<system>/AGENTS.md` **automatically without asking or waiting for the user to mention skill names**.
4. **Verify Live State:** Inspect the target Roblox Studio scripts/instances via MCP before editing.
5. **Intent Check:** After any meaningful change to services, remotes, attributes, UI patterns, or gameplay contracts, update the affected `AGENTS.md` (and `DESIGN_SYSTEM.md` if visual conventions changed), sync `.agents/skills/horror-dialogue-memory-ledger/references/dialogue-ledger.md` if any dialogue/story changed, and tick completed items in [docs/progress-tracker.md](docs/progress-tracker.md) in the same turn so the Intent Layer, dialogue memory, and tracker never drift.
