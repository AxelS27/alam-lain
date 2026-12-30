# UI Design System — Desa Jagad Liya (1996)

## Visual Direction: Monochrome Grounded Horror

All UI must feel understated, tactile, and diegetically restrained — matching the damp, overcast 1996 rural Java horror atmosphere. Gameplay HUDs float cleanly over the viewport **without heavy boxed backgrounds** so the world remains the focal point.

## 0. MANDATORY: Clone the Two Clean References

> [!IMPORTANT]
> **Every new indicator, meter, hint row, progress bar, QTE, or status widget MUST copy the look of one of these two live references.** Inspect them in Studio before building anything new. The user has explicitly rejected boxed/cluttered indicators.

| Reference | Live Path | Copy It For |
| :--- | :--- | :--- |
| **Motorcycle HUD** | `StarterGui.MotorHintsUI` (`UI.MotorHintsController`) | Keycap hint rows (bottom-right) + big center-bottom readout (number + unit + thin track + small status tags) |
| **Flashlight battery meter** | `StarterGui.EquippedItemHintsUI.HintsContainer.StatusRow` (`UI.EquippedItemHintsController`) | Small inline status: label `ON  87%` + tiny 58×4 bar |

**Exact measured specs (Edit mode):**
- **Hint rows container:** anchored bottom-right at `Position = {1,-24},{1,-20}`, `BackgroundTransparency = 1`, `UIListLayout`. Each row `Height 22`, transparent.
  - **Label:** `RobotoMono`, `TextSize 12`, color `212,210,202`, `TextTransparency 0.20`, `TextStrokeTransparency 0.45`, no background.
  - **Keycap:** text padded with spaces (`"  R  "`), `RobotoMono`, `TextSize 10`, `Height 20`, `BackgroundColor3 10,11,14`, `BackgroundTransparency 0.35`, `UICorner 4px`, `UIStroke Thickness 1 / Transparency 0.62`, `TextStrokeTransparency 1`.
- **Center readout (speedometer):** `Position = {0.5,0},{1,-112}`, width `220`, transparent, vertical `UIListLayout`.
  - Big number `RobotoMono 44`, color `224,222,214`, `TextTransparency 0.06`, stroke `0.55`; unit label `RobotoMono 13`, `TextTransparency 0.34`.
  - **Track:** `200×3`, `BackgroundTransparency 0.82`, fully rounded (`UICorner {1,0}`); **Fill** inside at `BackgroundTransparency 0.08`, rounded.
  - Status tags (`ENGINE OFF`, `FUEL 45%`): `RobotoMono 10–11`, `TextTransparency 0.12–0.28`, `OFF_RED` for bad states, pulse transparency with `sin(os.clock()*8)` when critical.
- **Flashlight StatusRow:** row `Height 18`; label `RobotoMono 11`, `TextTransparency 0.18`, stroke `0.50`; track `58×4` at `BackgroundTransparency 0.84`; fill at `0.15`. Turns `OFF_RED` + pulses when `<= 15%`.

**Never:** dark rectangular cards behind indicators, thick borders, gradients, icons-in-boxes, or new font families.

---

## 1. Color Tokens

| Token | RGB | Hex | Usage |
| :--- | :--- | :--- | :--- |
| `BONE_WHITE` | `224, 222, 214` | `#E0DED6` | Primary HUD labels, active objective text, dialogue text |
| `HINT_BONE` | `212, 210, 202` | `#D4D2CA` | Secondary hints, sub-labels, inactive/supporting HUD text |
| `PURE_WHITE` | `255, 255, 255` | `#FFFFFF` | Completed/cleared status callouts (e.g., `WarungSweepUI` `CLEARED` indicator) |
| `OFF_RED` | `215, 78, 78` | `#D74E4E` | Warnings, disabled/locked states, critical alerts |
| `KEYCAP_BG` | `10, 11, 14` | `#0A0B0E` | Keycap badge fill (`BackgroundTransparency = 0.35`) |
| `KEYCAP_STROKE` | `224, 222, 214` (subtle) | `#E0DED6` | Keycap border `UIStroke` (`Transparency = 0.62`) |

---

## 2. Typography

| Font | Scope | Notes |
| :--- | :--- | :--- |
| **`RobotoMono`** (`Enum.Font.RobotoMono`) | **All floating gameplay HUDs & Dialogue:** `MotorHintsUI`, `WarungSweepUI`, `ObjectiveHudUI`, `EquippedItemHintsUI`, `ControlHintsUI`, `DialogueUI`, `CustomPrompts` | Crisp typewriter/journalist-1996 readability; clean tabular alignment for counters (`4/12`, km/h) |
| **`Gotham`** (`Enum.Font.Gotham*`) | **Reserved strictly for `TabMenuUI` modal panels** | Used for dense structured tabs (`JOURNAL`, settings, controls) where modal readability benefits from geometric sans-serif |

---

## 3. Core Component Patterns

### Keycap Badges (`MotorHintsUI`, `ControlHintsUI`, `CustomPrompts`, `WarungSweepUI`)
- Dark translucent square/pill: `BackgroundColor3 = Color3.fromRGB(10, 11, 14)`, `BackgroundTransparency = 0.35`.
- `UICorner`: `CornerRadius = UDim.new(0, 4)`.
- `UIStroke`: `Thickness = 1`, `Transparency = 0.62`.
- Label: `RobotoMono`, `BONE_WHITE`, crisp center alignment.

### Floating Box-Free HUD Rows (`MotorHintsUI`, `WarungSweepUI`, `ObjectiveHudUI`, `EquippedItemHintsUI`)
- **No opaque or semi-opaque card container** wrapping the entire widget.
- Use subtle text stroke/shadow (`TextStrokeTransparency ~ 0.55–0.75`) for legibility against bright sky or dark forest foliage.
- Keep vertical padding tight and consistent (`UIListLayout`), anchored cleanly to screen edges (never crowding the center crosshair).

### Dialogue Subtitle Bar (`DialogueUI`)
- **Width:** `0.92` viewport width with `UISizeConstraint` `MaxSize = Vector2.new(1280, 200)`.
- **Font:** `RobotoMono`, `TextSize = 16`.
- **Line Budget:** **Maximum 2 lines** per dialogue beat. Keep copy concise or split long lines across beats rather than overflowing to 3+ lines.

### Zone Waypoints (`ObjectiveHudUI`)
- Minimal diamond/icon + uppercase zone label (`AREA WARUNG`) + approximate distance (`~42m`).
- Smoothly fades to invisible as the player enters `zone.radius` so the horror exploration remains unguided up close.

---

## 4. Do / Don't Checklist

- **DO** match `MotorHintsUI`'s box-free `RobotoMono` style for all new gameplay HUDs.
- **DO** use `PURE_WHITE` (`255, 255, 255`) for `CLEARED` / completion indicators unless an established system explicitly specifies otherwise.
- **DO** test legibility against both dusk/rain backgrounds and dark interiors via live `screen_capture`.
- **DON'T** wrap floating HUD hints or minigame progress bars in dark rectangular cards/boxes.
- **DON'T** mix bright neon/saturated accent colors (no neon green, bright cyan, or saturated game-show yellow) into the monochrome horror HUD.
- **DON'T** use `Gotham` in floating gameplay HUDs — reserve it for `TabMenuUI`.
- **DON'T** show any overhead nametags or healthbars on players or NPCs (`StarterPlayer.NameDisplayDistance = 0`, `HealthDisplayDistance = 0`, and `Humanoid.DisplayDistanceType = None` / `HealthDisplayType = AlwaysOff`).
