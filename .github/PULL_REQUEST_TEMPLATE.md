## Summary

Briefly describe what this PR adds, updates, or fixes:

- **Change Type:**
  - [ ] 3D Entity / Blender Ghost Asset (`assets/entities/`)
  - [ ] Environment / Prop / Kit (`scripts/blender/`, `assets/`)
  - [ ] Gameplay / Roblox Studio Sync
  - [ ] Story / Docs / Agent Harness (`AGENTS.md`, `.agents/`, `docs/`)
- **Related Entity / System:** *(e.g., `penari_merah`, `Act 2A`, `dialogue-ledger.md`)*

---

## 3D Ghost / Blender Asset Checklist (`assets/entities/`)

*(Complete if this PR adds or modifies 3D models, textures, or animations)*

- [ ] Saved under `assets/entities/<entity_id>/` with `manifest.json` (`"storage": "gdrive"` + `"drivePath"` when using Google Drive) and `previews/` (`front.png`, `side.png`, `back.png`)
- [ ] Heavy binaries (`.fbx`, `.glb`, `.blend`, PBR textures) uploaded to Google Drive `Desa_Jagad_Liya_1996/entities/<entity_id>/` (via `python scripts/drive_sync.py push-entity <entity_id>`) so GitHub LFS stays lightweight
- [ ] Calibrated to **`1 stud = 0.28m`**, `Ctrl+A -> All Transforms`, feet pivot at `Z = 0`, outward-facing normals
- [ ] Within triangle budget (**High `<= 6,500 tris`** / boss `<= 8,000`, **Low `<= 2,500 tris`**) and non-overlapping UVs
- [ ] **Matte PBR** materials (`Roughness 0.85-0.96` on cloth/skin, zero plastic shine) matching `docs/art-style-spec.md`
- [ ] **Roblox Moderation Safe** (no bright blood red, unintended text, watermarks, or third-party logos)
- [ ] **Preview renders attached** in the PR description for visual review

---

## Integration & Agent Harness Sync Checklist (Lead / Studio)

*(Completed by Lead on merge or when modifying scripts, story, or agent rules)*

- [ ] `AGENTS.md` / `context/*/AGENTS.md` updated if new contracts, folders, or assets were added
- [ ] `.agents/skills/horror-dialogue-memory-ledger/references/dialogue-ledger.md` synced if dialogue or `docs/story-master.md` changed
- [ ] `docs/progress-tracker.md` and `build/asset-ids.json` updated after uploading to **Roblox Group `927479567`**
