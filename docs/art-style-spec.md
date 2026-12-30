# Desa Wening — Art Style & Palette Specification

- **Master Style Picture (Approved):** `docs/concept/wening_master_style_roblox.jpg`
- **Era & Setting:** 1996 rural interior Central Java, Indonesia (*Desa Jagad Liya*; working asset-pipeline codename: `Desa Wening`)
- **Visual Target:** Grounded Semi-Realistic Roblox Horror (`Future` Lighting, crisp readable MeshParts, matte PBR surfaces, zero plastic gloss, zero photorealistic clutter)
- **Rule Above All:** Every 3D piece, texture, and light source must look like it belongs in `wening_master_style_roblox.jpg`.

---

## 1. Locked Color Families (Sampled from Master Style Picture)

| Material / Element | Base Hex | Allowed Sibling Hues | Roughness / Finish | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Weathered Plaster Wall** | `#8D8679` | `#9A9284`, `#7C766B`, `#A69D8D`, `#6E6960` | Matte (`0.88–0.96`), `Metalness = 0` | Subtle damp moss tint (`#56604E`) near ground bases |
| **Exposed Old Brick** | `#6B4435` | `#7A4E3D`, `#59382C`, `#855947` | Matte (`0.90–0.98`) | Never bright saturated red (avoid blood-like tones) |
| **Terracotta Clay Roof Tiles** | `#7E4C3A` | `#8F5945`, `#683D2F`, `#5C4A3B` | Matte (`0.85–0.94`) | Aged brown-terracotta with mossy dark patches |
| **Weathered Teak / Wood** | `#4E3D2E` | `#5E4A38`, `#3E3024`, `#6B5642` | Matte (`0.85–0.95`) | Used for Joglo/Limasan beams, doors, Pos Ronda, Warung |
| **Concrete (Arch, Poles, Ditches)** | `#7B7E79` | `#8C8E89`, `#696C67`, `#5E645A` | Matte (`0.88–0.96`) | Clean beveled edges + subtle green moss streaks |
| **Damp Cracked Asphalt** | `#3F4449` | `#4C5258`, `#33383D`, `#585E64` | Semi-matte (`0.68–0.82`) | Slight damp sheen under porch/street lamps only |
| **Corrugated Tin Roof (Seng)** | `#767A7C` | `#878B8D`, `#6D5443` (rust) | `Roughness = 0.65`, `Metalness = 0.35` | Used on motorbike shelters & warung extensions |
| **Tropical Foliage & Bamboo** | `#3B5439` | `#4A6646`, `#2D422C`, `#546E44` | Matte (`0.82–0.92`) | Deep humid greens; never neon lime green |
| **Warm Porch / Street Lamp Light** | `#FFB85C` | `#FFA442`, `#FFD08A` | `Neon` bulb + `PointLight` | Warm amber tungsten contrast against cool fog |
| **Cool Shadow / Fog Haze** | `#526673` | `#435664`, `#667A87`, `#2E3E4A` | `Atmosphere` + `OutdoorAmbient` | Cool blue-slate-green shadows (never pure flat black) |

---

## 2. Texture & Moderation Rules
1. **No Plastic Shine:** Set `EnvironmentSpecularScale <= 0.15` globally; keep architectural `Roughness >= 0.85`.
2. **No Painted Cast Shadows:** Let Roblox `Future` Lighting cast real shadows from sun and porch lamps. Use subtle cool-slate/moss AO only in deep crevices.
3. **No Adjacent Wall Clones:** Every wall material has 3–4 subtle value/moss variations so streets read organically.
4. **Roblox Content Safety:** Visually check every texture before upload — strictly **zero** unintended text, **zero** third-party logos, and **zero** red blood-like splatters.

---

## 3. Four Time-of-Day Lighting Presets (`Lighting.Technology = Future`)

| Phase | ClockTime | Brightness | OutdoorAmbient (RGB) | Atmosphere Density | Atmosphere Color / Decay (RGB) | Mood |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Morning** (`06:00–10:00`) | `8.5` | `2.1` | `118, 130, 128` | `0.26` | `175, 192, 198` / `135, 152, 160` | Familiar, humid, safe village daylight |
| **Dusk** (`17:30` — *Master Match*) | `17.6` | `1.15` | `78, 96, 108` | `0.42` | `102, 122, 134` / `68, 86, 98` | Overcast mist + warm amber porch lights |
| **Evening** (`20:00`) | `20.5` | `0.35` | `38, 48, 58` | `0.52` | `46, 58, 68` / `28, 36, 46` | Quiet village, dark forest wall, isolated lights |
| **Midnight** (`01:30`) | `1.5` | `0.15` | `20, 26, 34` | `0.62` | `26, 34, 42` / `14, 18, 24` | Oppressive silence, low visibility, flashlight tension |

---

## 4. Mobile & Fairness Rules
- **Gameplay cover & stealth hiding spots** (`GameplayCover = true`) stay identical on all graphics tiers.
- **Small decorative clutter** (pots, sandals, bottles, small weeds) tagged `DetailProp` hides automatically on low-graphics mobile clients.
- **Map edges** framed by continuous forested valley hills + misty `Atmosphere` + custom overcast Roblox 6-face skybox (zero visible gray void from 3rd-floor attics).
