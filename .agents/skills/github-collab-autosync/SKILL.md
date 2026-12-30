---
name: github-collab-autosync
description: >-
  Fully automatic, zero-prompt Hybrid GitHub + Google Drive (5TB) sync, branch
  management, commit, push, and Pull Request workflow for AxelS27/alam-lain
  (Desa Jagad Liya 1996). Runs automatically on Turn 1 of every session inside
  this repo without asking the user, mirrors heavy .glb/.fbx/.blend/texture
  binaries to Google Drive when mounted, and automatically commits, pushes
  lightweight manifest + previews to entity/<name>, and opens/updates a Pull
  Request as soon as any 3D entity task finishes.
---

# Hybrid GitHub + Google Drive Auto-Sync (`AxelS27/alam-lain`)

This skill makes Git, Google Drive (5 TB) asset handoff, branching, and Pull Requests **100% automatic** inside the `alam-lain` local repository. **Never wait for the user to ask to check for updates, sync, upload, commit, or push.**

- **Storage Contract:** Read `docs/drive-storage.json` and search `build/drive-catalog.json` (`python scripts/drive_sync.py find <query>`) to discover every house, interior, prop, `.blend`, `.glb`, `.fbx`, texture, audio, and entity binary across the project.
- **Sync CLI:** `python scripts/drive_sync.py` (auto-detects Google Drive for Desktop mount path or uses `JAGAD_LIYA_DRIVE_ROOT` in `.env`).

## Non-Negotiable Safety Rules

1. **Never lose local work:** NEVER run `git reset --hard`, `git checkout -- .`, `git clean -fd`, or `git push --force`.
2. **Never push collaborator work directly to `main`:** Only `@AxelS27` (Lead) is allowed to merge into `main` after reviewing the PR. Every new task/entity MUST live on its own dedicated branch (`entity/<entity-kebab>`).
3. **Prefer Google Drive (5 TB) for heavy binaries:** When Google Drive is mounted locally, route all `.fbx`, `.glb`, `.gltf`, `.blend`, PBR textures, and `source/` folders to `Desa_Jagad_Liya_1996/entities/<entity_id>/` via `scripts/drive_sync.py push-entity <entity_id>`. Keep GitHub PRs lightweight (`manifest.json` + `previews/*.png` + optional `scripts/blender/entities/*.py`) so GitHub's free 1 GB LFS quota never fills up.
4. **Never stage secrets or local build caches:** Verify `.env`, `*.blend1..3`, and `build/textures|meshes|audio|previews|renders|blend` are never staged.
5. **Zero-jargon reporting:** Keep status notes brief and plain (for example, *"Synced 2 latest updates from GitHub"* or *"Uploaded `bayangan_sela` to Google Drive and opened PR for review"*).

---

## Phase 1: Mandatory Automatic Sync on Turn 1 (No Prompting Required)

On **Turn 1 of every session** inside this repository (before reading/editing/modeling anything else), immediately run this safe sync check without asking:

```powershell
git fetch origin main --quiet
$behind = [int](git rev-list --count HEAD..origin/main)
```

- **If `$behind -eq 0`:** Already up to date on Git.
- **If `$behind -gt 0`:**
  - **Clean working tree (`(git status --porcelain).Count -eq 0`) and on `main`:**
    ```powershell
    git pull --ff-only origin main
    git lfs pull
    ```
  - **Clean working tree and on a scoped branch (`entity/<name>`, etc.):**
    ```powershell
    git merge origin/main --no-edit
    git lfs pull
    ```
    *(If a merge conflict ever occurs, immediately run `git merge --abort` and tell the user calmly so they can coordinate with the Lead.)*
  - **Uncommitted local files exist (`(git status --porcelain).Count -gt 0`):**
    Protect local work with a named stash, sync, then restore:
    ```powershell
    git stash push -u -m "autosync-wip"
    git merge origin/main --no-edit
    git lfs pull
    git stash pop
    ```
    *(If `stash pop` conflicts, stop and explain that their work is safely preserved in stash `autosync-wip`.)*
- **Also check Google Drive mount status silently:**
  ```powershell
  python scripts/drive_sync.py status
  ```
  - If mounted, you can pull reference houses/props anytime with `python scripts/drive_sync.py pull-build --category blend` (or `meshes`).
  - If NOT mounted yet, continue smoothly without failing; `build/drive-catalog.json` still tells you every asset path and size.
- Briefly mention in one line what was synced (if anything changed) and continue immediately.

---

## Phase 2: Automatic Handoff When a 3D Entity Task Finishes

As soon as a 3D ghost/entity task under `assets/entities/<entity_id>/` is complete (exports `.fbx`/`.glb`, textures, `previews/`, and `manifest.json` are ready), **automatically execute this handoff without waiting for the user to ask**:

1. **Quick pre-flight validation:**
   - Verify primary export exists locally (`<entity_id>_high.fbx` or `.glb`).
   - Validate `manifest.json` (`python -m json.tool assets/entities/<entity_id>/manifest.json`).
   - Verify `previews/front.png`, `side.png`, `back.png` exist (render them via Blender MCP first if missing).
   - Ensure `build/asset-ids.json` was NOT edited (Lead updates that after uploading to Group `927479567`).

2. **Guarantee a dedicated branch for this entity (NEVER `main`, NEVER mixed with another entity):**
   ```powershell
   $targetBranch = "entity/<entity-name-kebab-case>"
   $branch = (git branch --show-current).Trim()
   if ($branch -ne $targetBranch) {
     if (git show-ref --verify --quiet "refs/heads/$targetBranch") {
       git checkout $targetBranch
     } else {
       git checkout -b $targetBranch
     }
     $branch = $targetBranch
   }
   ```
   *(If the user starts a brand-new entity while an older entity PR is still open, stash/carry only the new entity's files onto a fresh `entity/<new-entity>` branched from `origin/main` so each PR stays clean and reviewable by `@AxelS27`.)*

3. **Upload heavy binaries (Hybrid Google Drive mode first, LFS fallback only if Drive unavailable):**
   - Run `python scripts/drive_sync.py status`:
     - **Case A - Google Drive IS MOUNTED (Preferred Hybrid Mode):**
       ```powershell
       python scripts/drive_sync.py push-entity <entity_id>
       ```
       This copies `.fbx`, `.glb`, `.blend`, `textures/`, `source/`, and `previews/` into `Desa_Jagad_Liya_1996/entities/<entity_id>/`, stamps `"storage": "gdrive"` and `"drivePath": "entities/<entity_id>/"` in `manifest.json`, and updates `build/drive-catalog.json`.
       Then stage **ONLY lightweight review files** in Git (keep heavy binaries OUT of Git LFS):
       ```powershell
       git add assets/entities/<entity_id>/manifest.json assets/entities/<entity_id>/previews
       # Optional procedural Python recipe:
       # git add scripts/blender/entities/<entity_id>.py
       ```
       *(Do NOT stage `build/drive-catalog.json` inside `entity/*` branches if multiple entity PRs are open in parallel, avoiding JSON merge conflicts; Lead refreshes `build/drive-catalog.json` on `main` after merging!)*
     - **Case B - Google Drive NOT mounted yet (Safe Fallback):**
       Stage `assets/entities/<entity_id>` normally via Git LFS (legacy mode) and note in the PR body that binaries were pushed via LFS pending Google Drive setup.

4. **Commit and push:**
   ```powershell
   git commit -m "feat(entity): update <entity_id> model, textures, and previews"
   git push -u origin $branch
   ```

5. **ALWAYS open or update a Pull Request into `main` for `@AxelS27` to review (never merge it yourself):**
   - If `gh` CLI is installed and authenticated (`gh auth status`):
     - Check `gh pr view --json url`. If already open, the push updated it automatically.
     - Otherwise run:
       ```powershell
       gh pr create --base main --head $branch --reviewer AxelS27 --title "feat(entity): <DisplayName>" --body "Manifest and preview renders for `<entity_id>` ready for @AxelS27 review. Heavy binaries uploaded to Google Drive `Desa_Jagad_Liya_1996/entities/<entity_id>/` (or Git LFS if fallback)."
       ```
   - If `gh` is not installed or not logged in, give the user a single one-click link:
     `https://github.com/AxelS27/alam-lain/compare/main...<branch>?expand=1`

---

## Phase 3: Automatic Cleanup After PR Merge

If on Turn 1 the current `entity/<name>` branch is already merged into `origin/main` (`git branch --merged origin/main`) and the working tree is clean:
- Switch back to `main` and run `git pull --ff-only origin main` + `git lfs pull` so the next task starts cleanly from the latest state.

---

## Optional Continuous Background Watcher (Even Without AI Chat Open)

For continuous background syncing every 60 seconds while working in Blender, run:
```powershell
powershell -ExecutionPolicy Bypass -File scripts/auto_sync_watch.ps1
```
(It polls `origin/main` safely, never overwrites uncommitted files, and pulls new Git LFS assets automatically.)
