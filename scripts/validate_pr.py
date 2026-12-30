#!/usr/bin/env python3
"""
Automated PR & Repository Validator for AxelS27/alam-lain (Desa Jagad Liya 1996).

Runs in GitHub Actions (with lfs: false to preserve Git LFS bandwidth) and locally:
  1. Checks for forbidden files (.env secrets, *.blend1..3 backups, heavy build/ caches).
  2. Validates JSON syntax across build/*.json and assets/entities/**/*.json.
  3. Validates any entity folder under assets/entities/<entity_id>/ that contains
     real deliverables (beyond .gitkeep): manifest.json schema, scale, moderation flag,
     triangle budgets, exported .fbx/.glb presence, and required previews/.
  4. Prevents entity/* branches from accidentally editing build/asset-ids.json.
  5. Enforces the zero em-dash / en-dash rule on public repo docs.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTITIES_DIR = ROOT / "assets" / "entities"

FORBIDDEN_PATTERNS = [
    (re.compile(r"(^|/)\.env(\.|$)"), "Secret .env file committed (use .env.example instead)"),
    (re.compile(r"\.blend[123]$", re.IGNORECASE), "Blender autosave backup (.blend1/.blend2/.blend3)"),
    (
        re.compile(r"^build/(textures|audio|meshes|previews|renders|blend)/"),
        "Heavy local build/ binary cache should remain gitignored",
    ),
    (
        re.compile(r"^build/[^/]+\.(blend|wav|ogg|mp3)$", re.IGNORECASE),
        "Heavy local build/ media or .blend file should remain gitignored",
    ),
]

DASH_CHECK_FILES = [
    "README.md",
    "docs/collaboration.md",
    "docs/drive-storage.json",
    "assets/entities/README.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/CODEOWNERS",
    ".github/workflows/validate-pr.yml",
]

REQUIRED_MANIFEST_KEYS = [
    "entityId",
    "displayName",
    "actAppearance",
    "scaleStandard",
    "exports",
    "polycount",
    "moderationChecked",
]


def git_output(args: list[str]) -> list[str]:
    try:
        out = subprocess.check_output(
            ["git", *args],
            cwd=ROOT,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        return [line.strip() for line in out.splitlines() if line.strip()]
    except Exception:
        return []


def get_changed_files() -> list[str]:
    base_ref = os.environ.get("GITHUB_BASE_REF", "").strip()
    if base_ref:
        files = git_output(["diff", "--name-only", f"origin/{base_ref}...HEAD"])
        if files:
            return files
    return git_output(["ls-files"])


def check_forbidden_files(tracked_files: list[str], errors: list[str]) -> None:
    for rel in tracked_files:
        if rel == ".env.example":
            continue
        for pattern, reason in FORBIDDEN_PATTERNS:
            if pattern.search(rel):
                errors.append(f"Forbidden file tracked: `{rel}` ({reason})")


def check_json_files(errors: list[str]) -> int:
    checked = 0
    candidates: list[Path] = []
    build_dir = ROOT / "build"
    if build_dir.exists():
        candidates.extend(sorted(build_dir.glob("*.json")))
    storage_spec = ROOT / "docs" / "drive-storage.json"
    if storage_spec.exists():
        candidates.append(storage_spec)
    if ENTITIES_DIR.exists():
        candidates.extend(sorted(ENTITIES_DIR.rglob("*.json")))

    for path in candidates:
        checked += 1
        try:
            json.loads(path.read_text(encoding="utf-8-sig"))
        except Exception as exc:
            rel = path.relative_to(ROOT).as_posix()
            errors.append(f"Invalid JSON in `{rel}`: {exc}")
    return checked


def check_entity_deliverables(
    errors: list[str], summary_rows: list[str]
) -> int:
    if not ENTITIES_DIR.exists():
        return 0

    validated_count = 0
    for child in sorted(ENTITIES_DIR.iterdir()):
        if not child.is_dir() or child.name.startswith("_"):
            continue

        non_placeholder_files = [
            p for p in child.rglob("*") if p.is_file() and p.name != ".gitkeep"
        ]
        if not non_placeholder_files:
            continue

        validated_count += 1
        entity_id = child.name
        rel_dir = child.relative_to(ROOT).as_posix()

        # 1. Check manifest.json
        manifest_path = child / "manifest.json"
        if not manifest_path.exists():
            errors.append(
                f"`{rel_dir}` is missing `manifest.json` (copy from `assets/entities/_template/manifest.example.json`)."
            )
            continue

        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
        except Exception as exc:
            errors.append(f"`{rel_dir}/manifest.json` is invalid JSON: {exc}")
            continue

        for key in REQUIRED_MANIFEST_KEYS:
            if key not in manifest:
                errors.append(f"`{rel_dir}/manifest.json` missing required key `{key}`.")

        if manifest.get("scaleStandard") != "1_stud_eq_0.28m":
            errors.append(
                f"`{rel_dir}/manifest.json`: `scaleStandard` must be `\"1_stud_eq_0.28m\"`."
            )

        if manifest.get("moderationChecked") is not True:
            errors.append(
                f"`{rel_dir}/manifest.json`: `moderationChecked` must be `true` (verify zero bright blood red or watermarks)."
            )

        # 2. Check triangle budgets
        poly = manifest.get("polycount", {})
        max_high = 8000 if entity_id == "ratu_pedut_kidul" else 6500
        high_tris = poly.get("highTris")
        low_tris = poly.get("lowTris")
        if not isinstance(high_tris, int) or high_tris <= 0 or high_tris > max_high:
            errors.append(
                f"`{rel_dir}/manifest.json`: `polycount.highTris` ({high_tris}) must be between 1 and {max_high}."
            )
        if low_tris is not None and (
            not isinstance(low_tris, int) or low_tris <= 0 or low_tris > 2500
        ):
            errors.append(
                f"`{rel_dir}/manifest.json`: `polycount.lowTris` ({low_tris}) must be between 1 and 2500."
            )

        # 3. Check storage mode and exported 3D model files (.fbx or .glb)
        storage = str(manifest.get("storage", "git-lfs")).strip().lower()
        exports = manifest.get("exports", {})
        high_mesh = exports.get("highMesh")
        low_mesh = exports.get("lowMesh")
        drive_path = str(manifest.get("drivePath", "")).strip()

        if storage not in ("gdrive", "git-lfs"):
            errors.append(
                f"`{rel_dir}/manifest.json`: `storage` (`{storage}`) must be `\"gdrive\"` or `\"git-lfs\"`."
            )

        if not high_mesh:
            errors.append(f"`{rel_dir}/manifest.json`: missing `exports.highMesh`.")
        elif Path(high_mesh).suffix.lower() not in (".fbx", ".glb", ".gltf"):
            errors.append(
                f"`{rel_dir}`: `exports.highMesh` (`{high_mesh}`) must be `.fbx` or `.glb`."
            )

        if storage == "gdrive":
            # Hybrid mode: heavy binaries live in Google Drive; GitHub keeps manifest + previews
            if not drive_path or not drive_path.startswith("entities/"):
                errors.append(
                    f"`{rel_dir}/manifest.json`: `storage: \"gdrive\"` requires `drivePath` starting with `\"entities/\"` (e.g. `\"entities/{entity_id}/\"`)."
                )
            storage_label = f"`gdrive` (`{drive_path}`)"
        else:
            # Legacy Git LFS mode: model files must be present inside the repo folder
            if high_mesh and not (child / high_mesh).is_file():
                errors.append(
                    f"`{rel_dir}`: `exports.highMesh` (`{high_mesh}`) does not exist in folder."
                )
            if low_mesh and not (child / low_mesh).is_file():
                errors.append(
                    f"`{rel_dir}`: `exports.lowMesh` (`{low_mesh}`) listed in manifest but file not found."
                )
            storage_label = "`git-lfs`"

        # 4. Check required preview renders for visual PR review
        for preview_name in ("front.png", "side.png", "back.png"):
            preview_path = child / "previews" / preview_name
            if not preview_path.is_file():
                errors.append(
                    f"`{rel_dir}` is missing required preview render `previews/{preview_name}`."
                )

        summary_rows.append(
            f"| `{entity_id}` | {manifest.get('displayName', '-')} | `{manifest.get('rigType', '-')}` | "
            f"{high_tris} / {low_tris or '-'} | `{high_mesh}` | {storage_label} |"
        )

    return validated_count


def check_branch_scope(changed_files: list[str], errors: list[str]) -> None:
    head_ref = os.environ.get("GITHUB_HEAD_REF", "").strip()
    if head_ref.startswith("entity/"):
        for protected_json in ("build/asset-ids.json", "build/drive-catalog.json"):
            if protected_json in changed_files:
                errors.append(
                    f"Branch `entity/*` must not modify `{protected_json}`. "
                    "Lead (@AxelS27) updates shared registries on `main` after merging and uploading to Roblox Group 927479567."
                )


def check_no_em_dashes(errors: list[str]) -> None:
    for rel in DASH_CHECK_FILES:
        path = ROOT / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        if "\u2014" in text or "\u2013" in text:
            errors.append(f"`{rel}` contains an em-dash or en-dash (use plain hyphens `-` instead).")


def write_step_summary(
    json_count: int, entity_count: int, summary_rows: list[str], errors: list[str]
) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY", "").strip()
    if not summary_path:
        return

    lines = [
        "## Desa Jagad Liya (1996) - PR Validation Summary",
        "",
        f"- **JSON files validated:** `{json_count}`",
        f"- **3D Entity folders validated:** `{entity_count}`",
        f"- **Status:** {'PASSED' if not errors else f'FAILED ({len(errors)} issue(s))'}",
        "",
    ]

    if summary_rows:
        lines.extend(
            [
                "### Submitted 3D Entities",
                "",
                "| Entity ID | Display Name | Rig Type | High / Low Tris | Primary Mesh | Storage |",
                "| :--- | :--- | :--- | :---: | :--- | :--- |",
                *summary_rows,
                "",
            ]
        )

    if errors:
        lines.extend(["### Issues to Fix", ""])
        for err in errors:
            lines.append(f"- {err}")
        lines.append("")

    Path(summary_path).write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    errors: list[str] = []
    summary_rows: list[str] = []

    tracked_files = git_output(["ls-files"])
    changed_files = get_changed_files()

    check_forbidden_files(tracked_files, errors)
    json_count = check_json_files(errors)
    entity_count = check_entity_deliverables(errors, summary_rows)
    check_branch_scope(changed_files, errors)
    check_no_em_dashes(errors)
    write_step_summary(json_count, entity_count, summary_rows, errors)

    print(f"[validate_pr] Tracked files checked: {len(tracked_files)}")
    print(f"[validate_pr] JSON files validated:  {json_count}")
    print(f"[validate_pr] Entity folders checked: {entity_count}")

    if errors:
        print(f"[validate_pr] FAILED with {len(errors)} error(s):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("[validate_pr] PASSED: All checks clean.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
