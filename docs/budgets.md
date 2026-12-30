# Desa Wening — 3D & Performance Budgets

- **Target Platforms:** PC, Mobile (low-to-mid Android/iOS), Console/Controller
- **Scale Standard:** `1 Roblox stud = 0.28 meters` (applied cleanly in `scripts/blender/kit_lib.py`)
- **Geometry Rule:** Every structural modular piece must be **closed solid (`0` non-manifold edges)** with outward-facing normals and non-overlapping UVs.

## Triangle Budgets per Asset Tier

| Tier | Examples | High LOD Max Tris | Low LOD (Mobile) Max Tris | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Small Prop / Detail** | Jars, sandals, lanterns, kentongan, benches | `400` | `150` (or hidden on Low) | Tagged `DetailProp` if non-gameplay |
| **Modular Structural Piece** | Wall segment, doorway, nako window, pillar, stair | `1,200` | `400` | Snaps cleanly to `12-stud` grid |
| **Roof / Trim Piece** | Limasan roof section, Joglo crown, tin awning | `2,500` | `800` | Beveled ridge & eave silhouette |
| **Hero Landmark** | Gerbang Wening, Pos Ronda, Cungkup, River Dam | `4,500` | `1,500` | High readability at player eye-level |
| **Hero Tree / Foliage** | Old Banyan, Bamboo Clump, Kamboja Tree | `3,500` | `1,200` | Cutout leaf cards + joined bark |

## Texture & Lighting Budgets
- **Albedo / PBR Resolution:** `1024×1024` for hero landmarks & modular wall atlases; `512×512` for small props.
- **Finish:** Strictly matte (`Roughness 0.85–0.96`, `Metalness 0.0` on non-metals) matching `docs/art-style-spec.md`.
- **Moderation Pre-Check:** Every texture inspected visually before Roblox upload (zero accidental text, logos, or blood-like splatters).
