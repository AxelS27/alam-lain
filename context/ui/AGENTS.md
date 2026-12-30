# UI Architecture & Interaction States

## Scope & Ownership

Owns all client HUDs, modal menus, custom proximity prompts, crosshair, notifications, inspect overlays, cursor-unlock behavior, and UI mutual-exclusion state flags.

- **Visual Tokens & Layout Rules:** Always read [DESIGN_SYSTEM.md](DESIGN_SYSTEM.md) before creating or modifying any UI element.

## ScreenGui Inventory

### Static ScreenGuis (`StarterGui` — 11 Total)
| ScreenGui | Controller (`StarterPlayerScripts`) | Purpose |
| :--- | :--- | :--- |
| `ControlHintsUI` | `UI.ControlHintsController` | General movement & control keycap hints |
| `CrosshairUI` | `Core.CrosshairController` | Subtle center reticle & interaction focus feedback |
| `CustomHotbarUI` | `UI.HotbarController` | 8-slot custom inventory hotbar (replaces Roblox default backpack) |
| `EquippedItemHintsUI` | `UI.EquippedItemHintsController` | Context hints for the currently equipped Tool |
| `HealthUI` | `StarterCharacterScripts.HealthBarController` | Health bar & low-HP horror feedback |
| `InspectUI` | `Systems.InspectController` | 3D item inspection & readable note viewer |
| `MotorHintsUI` | `UI.MotorHintsController` | Motorcycle speed/gear/controls HUD (gold-standard layout reference) |
| `NotificationUI` | `Core.NotificationController` | Minimal transient status toasts |
| `ObjectiveHudUI` | `UI.ObjectiveHudController` | Live objective checklist + soft-fade zone waypoint |
| `StaminaUI` | `StarterCharacterScripts.CustomFirstPerson` / movement | Sprint stamina bar |
| `TabMenuUI` | `UI.TabMenuController` | Tab-toggled modal menu (includes live-synced `JOURNAL` tab) |

### Dynamic ScreenGuis (Created at Runtime on Client — 8 Total)
| ScreenGui | Creator Controller | Purpose |
| :--- | :--- | :--- |
| `GameLoaderUI` | `ReplicatedFirst.GameLoader` | Initial join loader (`DESA JAGAD LIYA`, wide hairline, long bottom progress bar, `ContentProvider:PreloadAsync`, `[SPACE] LEWATI`) |
| `MapTransitionUI` | `UI.LoadingScreenController` | Reusable map-transition overlay (`MapTransitionEvent`); preloaded transitions (e.g., Map Perjalanan -> Desa) omit progress bar |
| `DialogueUI` | `UI.DialogueController` | Widened 2-line subtitle bar & dialogue choices |
| `WarungSweepUI` | `Systems.WarungSweepController` | Box-free sweeping progress & pure white `CLEARED` indicator |
| `CustomPrompts` | `Core.CustomPromptController` | Custom styled world proximity prompts (`ProximityPromptStyle.Custom`, thin `96×3` hold bar) |
| `PrologueSelectUI` | `Core.PrologueCutsceneController` | 7-part Prologue playtest stage selector (`1–7` / click + `ESC`) triggered at `StartPrologStand` |
| `FMRadioUI` | `Systems.FMRadioController` | Box-free 1996 analog FM radio tuner (87.5–108.0 MHz dial, clickable station pips, random `CARI` seek, `DAYA ON/OFF`, thin volume track, `MotorHintsUI` keycaps; sets `IsInspecting = true` and `Modal = true`) |
| `PenariMerahHorrorUI` | `Systems.PenariMerahStruggleController` | Box-free Monochrome Horror choke struggle QTE (`RobotoMono`, `200×3` rounded tracks, `PreferredInput` hints, local-only chase music, sets `IsInCutscene = true`) |

## Key Contracts & Invariants

### 1. Mutual-Exclusion "Busy" Attributes
Controllers coordinate visibility, camera lock, and input blocking through boolean attributes. **Note where each lives:**
- **On the Character model** (`localPlayer.Character`):
  - `IsMenuOpen` — `TabMenuUI` open
  - `IsInspecting` — 3D item inspection active
  - `IsReadingNote` — Reading note/clipping (set by `TabMenuController`)
  - `IsSweeping` — Active SQ-01 leaf-pile sweeping lock (set by `WarungSweepController`)
  - `IsSitting` — Sitting on a world bench/chair/bed (set by `SitController`)
  - `IsInDialogue` — Active NPC conversation lock (set by `DialogueController`)
  - `IsFillingFuel` — Active fuel-drum cranking lock (set by `FuelFillController`)
  - `IsInCutscene` — Generic cutscene lock
- **On the Player** (`localPlayer`): `PrologueCutsceneActive` — set server-side by `PrologueService` during the Prologue cutscene (also checked by `SeatService`); `IsGameLoading` — set client-side while `GameLoaderUI` or `MapTransitionUI` is active; `InitialAssetsPreloaded` / `CurrentMapId` / `IsMapTransitioning` — tracked by `MapTransitionService`.

Canonical busy check (see `MotorHintsController`): `char:GetAttribute("IsMenuOpen") or IsInspecting or IsReadingNote or IsInCutscene` **or** `localPlayer:GetAttribute("PrologueCutsceneActive")`. Hint/HUD controllers (`EquippedItemHintsController`, `CrosshairController`, `TabMenuController`) additionally check `IsSweeping`.

Any new modal or focus-stealing UI **must** check and respect these attributes so HUDs never stack or fight over mouse/keyboard input.

### 2. First-Person Cursor Unlock (`Modal` Pattern)
Because `CustomFirstPerson` locks the mouse center in first-person, any interactive UI requiring cursor clicks (`TabMenuUI`, `InspectUI`, `DialogueUI` choices, death screen) must explicitly unlock the cursor while open (e.g., a `Modal = true` button / `MouseBehavior` override) and restore the lock on close. Check the existing controller's implementation before adding a new modal.

### 3. Custom Proximity Prompts (`CustomPromptController`)
- World `ProximityPrompt` instances use `Style = Enum.ProximityPromptStyle.Custom` and default interaction key **`F`**.
- `CustomPromptController` renders all custom prompts uniformly under `CustomPrompts` matching the monochrome keycap style in [DESIGN_SYSTEM.md](DESIGN_SYSTEM.md), including a thin `96×3` rounded `HoldTrack` bar when `prompt.HoldDuration > 0`.

### 4. Dual Objective Sync
- `ObjectiveHudController` (always-visible HUD) and `TabMenuController` (`JOURNAL` tab) both listen to `ReplicatedStorage.Remotes.ObjectiveEvent`. Never update one without ensuring both consume the same `ActiveObjectiveState` payload.

## Known Pitfalls
- **Every new indicator must clone `MotorHintsUI` or the flashlight `StatusRow` in `EquippedItemHintsUI`** (user-mandated clean references) — exact specs in [DESIGN_SYSTEM.md](DESIGN_SYSTEM.md) §0. Never create heavy boxed panels for gameplay HUDs.
- Always run a Play-mode `screen_capture` and inspect it via `read_file` after any UI layout, anchor, or typography edit.
