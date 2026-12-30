# 3D Ghost & Entity Handoff Guide (`assets/entities/`)

This folder is the dedicated workspace for the **3D Ghost / Entity Artist** (and the `blender-3d-specialist` AI agent) to submit *Desa Jagad Liya* (1996) entity models for review, upload to **Roblox Group `927479567`**, and integration into Roblox Studio (`ReplicatedStorage.HorrorTemplates`).

**Hybrid Storage Rule (Google Drive 5 TB + GitHub):**
- **Heavy binaries** (`.fbx`, `.glb`, `.gltf`, `.blend`, animations, PBR `textures/`, `source/`) go to Google Drive **[`Alam Lain/entities/<entity_id>/`](https://drive.google.com/drive/folders/1ERunKL9YOheoQD6qbvQIS8RMREo4B03y)** via `python scripts/drive_sync.py push-entity <entity_id>` so GitHub's free 1 GB LFS quota stays protected.
- **GitHub PR review files** stay lightweight inside `assets/entities/<entity_id>/`: **`manifest.json`** (`"storage": "gdrive"`, `"drivePath": "entities/<entity_id>/"`) and **`previews/`** (`front.png`, `side.png`, `back.png`).
- *(Backwards compatibility: the 6 already-merged entities committed before Drive migration continue to pass validation under `"storage": "git-lfs"` until mirrored to Drive.)*

---

## 1. Folder Layout per Entity

Each entity lives in its **own dedicated folder** to prevent merge conflicts during parallel work:

```text
assets/entities/<entity_id>/
├── <entity_id>_high.fbx        # Or .glb (see format guide below)
├── <entity_id>_low.fbx         # Mobile Low-LOD variant
├── manifest.json               # Copy from _template/manifest.example.json and fill in real values
├── textures/
│   ├── <entity_id>_color.png       # 1024x1024 (Hero/Entity) or 512x512 (Small props/accessories)
│   ├── <entity_id>_roughness.png   # Matte PBR (0.85-0.96 on cloth/skin)
│   └── <entity_id>_normal.png      # Clean OpenGL normal map
├── previews/                   # REQUIRED for PR review and AI agent verification
│   ├── front.png
│   ├── side.png
│   ├── back.png
│   └── wireframe.png           # Optional, helpful for topology review
└── source/
    └── <entity_id>.blend       # Optional if under 25 MB (*.blend1 is gitignored)
```

> **Procedural Blender scripts (`bpy`):** Place optional entity generator or rigging scripts in `scripts/blender/entities/<entity_id>.py`.

### Choosing `.fbx` vs. `.glb`

| Format | Use For | Roblox Studio Notes |
| :--- | :--- | :--- |
| **`.fbx`** | **Rigged/skinned characters & animations** (Armature bones + clips like `Idle`, `Walk`, `Chase`, `Stun`, `Grab`) | Ideal for `AnimationController` or R15-compatible rigs |
| **`.glb`** | **Static silhouettes, masks, weapons/spears, keris, palanquin props, or non-skinned pieces** | Lightweight, clean embedded PBR, fast import |

---

## 2. Mandatory Technical Specs (*Desa Jagad Liya* 1996)

Aligned with [`docs/art-style-spec.md`](../../docs/art-style-spec.md) and [`docs/budgets.md`](../../docs/budgets.md):

| Parameter | Required Standard |
| :--- | :--- |
| **Scale** | **`1 Roblox stud = 0.28 meters`** (Adult ~5.5-6.0 studs / `1.54-1.68 m`; towering entity ~6.5-7.5 studs / `1.82-2.10 m`; child silhouette **Ratna** ~4.3 studs / `1.20 m`) |
| **Transforms & Pivot** | `Ctrl+A -> All Transforms`, facing **`-Y` in Blender**, **feet resting cleanly at `Z = 0`** (world origin) |
| **Triangle Budget (High LOD)** | **`4,500-6,500 tris`** for standard entities; **max `8,000 tris`** strictly for hero boss `ratu_pedut_kidul` with regalia |
| **Triangle Budget (Low LOD / Mobile)** | **`1,500-2,500 tris`** |
| **Topology & UVs** | Outward-facing normals (`Shift+N`), clean non-overlapping UVs, zero non-manifold edges on solid pieces |
| **PBR Finish** | **Strict Matte PBR**: `Roughness 0.85-0.96` and `Metalness 0.0` on fabric, skin, wood, and hair. Muted metal (`Roughness 0.45-0.65`) only on brass keris, spear tips, or gamelan ornaments |
| **Texture Resolution** | `1024x1024` for hero entities; `512x512` for small accessories and props |

### Roblox Moderation Safety (Mandatory)
- **NO** bright saturated blood red or gore splatters.
- For **Penari Merah**, use aged Javanese **maroon/terracotta/dried-earth tones** (`#6B4435`, `#59382C`, `#4A2520`) on her traditional selendang and kemben so the asset passes Roblox moderation on the first upload.
- **NO** neon arcade glow, accidental text, watermarks, or third-party logos on textures.

---

## 3. The 7 Canonical Entities (`docs/story-master.md` v2.9)

| Folder (`entity_id`) | Act | Visual Direction & Gameplay Role | Recommended Rig / Format |
| :--- | :---: | :--- | :--- |
| `penari_merah` | **Act 2A** | *Penari Sandekala* (`L02 -> B12`): weathered dark maroon kebaya/kemben & selendang, traditional Javanese dance hairpiece. **Immune to 35mm camera flash** | `CustomSkinnedBones` (`.fbx`) - `Idle`, `Walk`, `Chase`, `Grab` |
| `penunggu_sawah` | **Act 2B** | Stormy rice-field stalker and shifting scarecrow silhouette; wet burlap, dark straw, tall gaunt frame | `CustomSkinnedBones` (`.fbx`) or `StaticApparition` (`.glb`) |
| `penunggu_makam` | **Act 2C** | Stealth guardian of `L04_OldCemetery`; weathered grey-brown burial cloth and damp moss, muted silhouette | `CustomSkinnedBones` (`.fbx`) - `Idle`, `Walk`, `Search`, `Stun` |
| `bayangan_sela` | **Act 3** | Cave patrol entity inside `Map3_GoaSela` Sector 3; tall cold limestone-shadow silhouette. **Stunnable via 35mm camera flash** | `CustomSkinnedBones` (`.fbx`) - `Idle`, `Patrol`, `Chase`, `Stun` |
| `prajurit_kraton` | **Act 4** | Ancient royal guards of *Jagad Liya* for the procession and final chase; dark weathered Javanese guard attire, muted brass spear | `R15_Compatible` / `CustomSkinnedBones` (`.fbx`) - `March`, `Idle`, `Chase`, `SpearAttack` |
| `ratu_pedut_kidul` | **Act 4** | Sovereign of *Kraton Jagad Liya*; aged royal southern court attire, muted brass crown/siger, and **procession palanquin** (can be exported as a separate `.glb` prop) | `CustomSkinnedBones` (`.fbx`) + palanquin (`.glb`) |
| `siluet_watcher` | **Act 1-4** | Ambient `HorrorDirector` apparitions: `distant_watcher` (55-120 studs) and **`siluet_ratna_1981`** (1980s elementary school uniform child silhouette, `~1.20 m / 4.3 studs`) | `StaticApparition` (`.glb`) or `R15_Compatible` (`.fbx`) |

---

## 4. Submitting Your Model (Hybrid Drive + PR Workflow)

If you are using the **`blender-3d-specialist`** AI agent, [`github-collab-autosync`](../../.agents/skills/github-collab-autosync/SKILL.md) runs all Drive upload, Git branch, push, and PR steps automatically. Manual steps if needed:

1. `git pull origin main`
2. Create a branch: `git checkout -b entity/<entity-name>` (for example, `entity/bayangan-sela`)
3. Save your files inside `assets/entities/<entity_id>/` including `manifest.json` and `previews/front.png`, `side.png`, `back.png`.
4. Upload heavy binaries to Google Drive (auto-tags `"storage": "gdrive"` and `"drivePath"` in `manifest.json`):
   ```powershell
   python scripts/drive_sync.py push-entity <entity_id>
   ```
5. Commit and push **only the lightweight review files** to GitHub:
   ```powershell
   git add assets/entities/<entity_id>/manifest.json assets/entities/<entity_id>/previews
   git commit -m "feat(entity): add <entity_id> manifest and previews (binaries on Drive)"
   git push -u origin entity/<entity-name>
   ```
6. Open a Pull Request into `main` for `@AxelS27` review. **Do not edit `build/asset-ids.json` or `build/drive-catalog.json` on `entity/*` branches.** After merge, the Lead pulls the binaries from Drive, uploads to Group `927479567`, and updates both registries.
