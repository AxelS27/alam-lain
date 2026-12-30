#!/usr/bin/env python3
"""
Hybrid Google Drive (5TB) + GitHub Sync Utility - Desa Jagad Liya (1996)
=========================================================================
Connects the lightweight GitHub repository (`AxelS27/alam-lain`) with the
shared Google Drive folder (`Desa_Jagad_Liya_1996/`) mounted locally via
Google Drive for Desktop.

Features:
  - Auto-detects Google Drive mount path across Windows/macOS/Linux
    (or uses `--drive-root` / `JAGAD_LIYA_DRIVE_ROOT` in local `.env`).
  - Incrementally mirrors ALL heavy binaries (houses, interiors, props,
    .blend masters, .glb/.fbx meshes, PBR textures, audio, and 3D entities)
    between local workspace and Google Drive (skips unchanged files).
  - Generates `build/drive-catalog.json` (tracked in GitHub) so EVERY AI
    agent harness can discover and search every binary asset even without
    downloading it locally.

Examples:
  python scripts/drive_sync.py status
  python scripts/drive_sync.py init-dirs
  python scripts/drive_sync.py push-build --dry-run
  python scripts/drive_sync.py push-build
  python scripts/drive_sync.py push-entity penari_merah
  python scripts/drive_sync.py push-all-entities
  python scripts/drive_sync.py pull-entity bayangan_sela
  python scripts/drive_sync.py pull-build --category blend
  python scripts/drive_sync.py catalog --from-local
  python scripts/drive_sync.py find warung
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import string
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / ".env"
STORAGE_SPEC_PATH = ROOT / "docs" / "drive-storage.json"
CATALOG_PATH = ROOT / "build" / "drive-catalog.json"
ENTITIES_DIR = ROOT / "assets" / "entities"

IGNORE_SUFFIXES = (".blend1", ".blend2", ".blend3", ".pyc", ".tmp")
IGNORE_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini", ".gitkeep"}
HEAVY_ENTITY_EXTS = {
    ".fbx",
    ".glb",
    ".gltf",
    ".blend",
    ".png",
    ".jpg",
    ".jpeg",
    ".tga",
    ".psd",
    ".wav",
    ".ogg",
    ".mp3",
}


def load_dotenv(path: Path = ENV_FILE) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        values[k.strip()] = v.strip().strip('"').strip("'")
    return values


def load_spec() -> dict[str, Any]:
    if not STORAGE_SPEC_PATH.exists():
        raise FileNotFoundError(f"Missing storage spec: {STORAGE_SPEC_PATH}")
    return json.loads(STORAGE_SPEC_PATH.read_text(encoding="utf-8-sig"))


def detect_drive_root(spec: dict[str, Any], cli_root: str | None = None) -> Path | None:
    folder_name = spec.get("driveRootFolderName", "Desa_Jagad_Liya_1996")
    env_var = spec.get("envVar", "JAGAD_LIYA_DRIVE_ROOT")
    dotenv = load_dotenv()

    # 1. Explicit CLI flag
    if cli_root:
        p = Path(cli_root).expanduser()
        return p if p.exists() else None

    # 2. Environment variable or .env
    env_val = os.environ.get(env_var) or dotenv.get(env_var)
    if env_val:
        p = Path(env_val).expanduser()
        return p if p.exists() else None

    # 3. Auto-scan common Google Drive for Desktop mount locations
    my_drive_names = (
        "My Drive",
        "Drive Saya",
        "Shared drives",
        "Drive bersama",
        "Shared with me",
        "Dibagikan kepada saya",
        ".shortcut-targets-by-id",
    )
    candidates: list[Path] = []
    if os.name == "nt":
        for letter in string.ascii_uppercase:
            if letter in ("A", "B"):
                continue
            drive_root = Path(f"{letter}:\\")
            if not drive_root.exists():
                continue
            candidates.append(drive_root / folder_name)
            for name in my_drive_names:
                candidates.append(drive_root / name / folder_name)

    home = Path.home()
    for base in (
        home / "Google Drive",
        home / "Library" / "CloudStorage",
    ):
        if base.exists():
            candidates.append(base / folder_name)
            for name in my_drive_names:
                candidates.append(base / name / folder_name)
            if base.name == "CloudStorage":
                for sub in base.glob("GoogleDrive-*"):
                    for name in my_drive_names:
                        candidates.append(sub / name / folder_name)

    for cand in candidates:
        try:
            if cand.exists() and cand.is_dir():
                return cand
        except OSError:
            continue

    # 4. Also check if My Drive itself exists so init-dirs can create folder_name
    return None


def find_creatable_drive_parent(spec: dict[str, Any]) -> Path | None:
    folder_name = spec.get("driveRootFolderName", "Desa_Jagad_Liya_1996")
    my_drive_names = ("My Drive", "Drive Saya")
    if os.name == "nt":
        for letter in string.ascii_uppercase:
            if letter in ("A", "B", "C", "D"):
                continue
            for name in my_drive_names:
                cand = Path(f"{letter}:\\") / name
                if cand.exists() and cand.is_dir():
                    return cand / folder_name
    home = Path.home()
    for name in my_drive_names:
        cand = home / "Google Drive" / name
        if cand.exists() and cand.is_dir():
            return cand / folder_name
    return None


def should_skip_file(path: Path) -> bool:
    if path.name in IGNORE_NAMES:
        return True
    if path.suffix.lower() in IGNORE_SUFFIXES:
        return True
    return False


def format_bytes(num_bytes: int) -> str:
    value = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024.0 or unit == "TB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024.0
    return f"{num_bytes} B"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_if_newer_or_different(
    src: Path, dst: Path, dry_run: bool
) -> tuple[bool, int]:
    src_stat = src.stat()
    if dst.exists():
        dst_stat = dst.stat()
        if dst_stat.st_size == src_stat.st_size and int(dst_stat.st_mtime) >= int(src_stat.st_mtime) - 2:
            return False, 0

    if not dry_run:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    return True, src_stat.st_size


def iter_local_category_files(cfg: dict[str, Any]) -> list[tuple[Path, str]]:
    local_dir = ROOT / cfg["localPath"]
    if not local_dir.exists():
        return []

    glob_pat = cfg.get("glob")
    items: list[tuple[Path, str]] = []
    if glob_pat:
        for p in sorted(local_dir.glob(glob_pat)):
            if p.is_file() and not should_skip_file(p):
                items.append((p, p.name))
    else:
        for p in sorted(local_dir.rglob("*")):
            if p.is_file() and not should_skip_file(p):
                rel = p.relative_to(local_dir).as_posix()
                items.append((p, rel))
    return items


def build_catalog(
    spec: dict[str, Any],
    source_mode: str,
    drive_root: Path | None = None,
    compute_hash: bool = False,
) -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    totals_by_cat: dict[str, dict[str, int]] = {}
    total_bytes = 0

    def add_entry(category: str, drive_rel: str, file_path: Path) -> None:
        nonlocal total_bytes
        st = file_path.stat()
        rec: dict[str, Any] = {
            "category": category,
            "drivePath": drive_rel.replace("\\", "/"),
            "sizeBytes": st.st_size,
            "ext": file_path.suffix.lower(),
            "modifiedUtc": datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        if compute_hash and st.st_size <= 50 * 1024 * 1024:
            rec["sha256"] = sha256_file(file_path)
        entries.append(rec)
        total_bytes += st.st_size
        cat_stat = totals_by_cat.setdefault(category, {"files": 0, "bytes": 0})
        cat_stat["files"] += 1
        cat_stat["bytes"] += st.st_size

    folders: dict[str, dict[str, Any]] = spec.get("folders", {})

    if source_mode == "drive" and drive_root and drive_root.exists():
        for cat, cfg in folders.items():
            d_base = drive_root / cfg["drivePath"]
            if not d_base.exists():
                continue
            for p in sorted(d_base.rglob("*")):
                if p.is_file() and not should_skip_file(p):
                    rel = p.relative_to(drive_root).as_posix()
                    add_entry(cat, rel, p)
    else:
        for cat, cfg in folders.items():
            d_prefix = cfg["drivePath"].rstrip("/")
            for src_path, rel_sub in iter_local_category_files(cfg):
                if cat == "entities":
                    # Include entity assets (skip bare templates)
                    if rel_sub.startswith("_template/"):
                        continue
                add_entry(cat, f"{d_prefix}/{rel_sub}", src_path)

    entries.sort(key=lambda r: r["drivePath"])

    summary_by_cat = {
        cat: {
            "files": stat["files"],
            "sizeBytes": stat["bytes"],
            "sizeHuman": format_bytes(stat["bytes"]),
        }
        for cat, stat in sorted(totals_by_cat.items())
    }

    return {
        "schemaVersion": 1,
        "project": spec.get("project", "Desa Jagad Liya (1996)"),
        "driveRootFolderName": spec.get("driveRootFolderName", "Desa_Jagad_Liya_1996"),
        "sourceMode": source_mode,
        "generatedUtc": datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "totalFiles": len(entries),
        "totalBytes": total_bytes,
        "totalHuman": format_bytes(total_bytes),
        "byCategory": summary_by_cat,
        "files": entries,
    }


def save_catalog(
    catalog: dict[str, Any], spec: dict[str, Any], drive_root: Path | None = None
) -> None:
    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CATALOG_PATH.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[drive_sync] Wrote catalog: {CATALOG_PATH.relative_to(ROOT)} ({catalog['totalFiles']} files, {catalog['totalHuman']})")

    if drive_root and drive_root.exists():
        mirror_rel = spec.get("driveCatalogMirror", "_catalog/drive-catalog.json")
        mirror_path = drive_root / mirror_rel
        mirror_path.parent.mkdir(parents=True, exist_ok=True)
        mirror_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[drive_sync] Mirrored catalog to Drive: {mirror_path}")


def require_drive_root(spec: dict[str, Any], cli_root: str | None) -> Path:
    drive_root = detect_drive_root(spec, cli_root)
    if drive_root is not None:
        return drive_root
    folder_name = spec.get("driveRootFolderName", "Desa_Jagad_Liya_1996")
    env_var = spec.get("envVar", "JAGAD_LIYA_DRIVE_ROOT")
    print(
        f"[drive_sync] Google Drive folder '{folder_name}' not detected on this machine.\n"
        f"  Setup (2 minutes):\n"
        f"  1. Install Google Drive for Desktop and sign in.\n"
        f"  2. Create or add shortcut to '{folder_name}' in My Drive.\n"
        f"  3. Re-run this command (or set {env_var}=<full-path> in .env).",
        file=sys.stderr,
    )
    raise SystemExit(2)


def cmd_status(spec: dict[str, Any], args: argparse.Namespace) -> int:
    drive_root = detect_drive_root(spec, args.drive_root)
    dotenv = load_dotenv()
    folder_url = (
        os.environ.get(spec.get("folderUrlEnvVar", "JAGAD_LIYA_DRIVE_FOLDER_URL"))
        or dotenv.get(spec.get("folderUrlEnvVar", "JAGAD_LIYA_DRIVE_FOLDER_URL"))
        or spec.get("sharedFolderUrl", "")
    )
    print("=== Hybrid Storage Status (GitHub + Google Drive 5TB) ===")
    print(f"Drive folder name : {spec.get('driveRootFolderName')}")
    print(f"Drive mount status: {'MOUNTED -> ' + str(drive_root) if drive_root else 'NOT MOUNTED (install Google Drive for Desktop or set JAGAD_LIYA_DRIVE_ROOT)'}")
    if folder_url:
        print(f"Shared Drive URL  : {folder_url}")

    if CATALOG_PATH.exists():
        cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8-sig"))
        print(f"Catalog index     : {cat.get('totalFiles', 0)} files ({cat.get('totalHuman', '0 B')}), sourceMode={cat.get('sourceMode')}, updated={cat.get('generatedUtc')}")
        for cname, cstat in cat.get("byCategory", {}).items():
            print(f"  - {cname:14s}: {cstat['files']:4d} files  ({cstat['sizeHuman']})")
    else:
        print("Catalog index     : missing (run `python scripts/drive_sync.py catalog --from-local`)")
    return 0


def cmd_init_dirs(spec: dict[str, Any], args: argparse.Namespace) -> int:
    drive_root = detect_drive_root(spec, args.drive_root)
    if drive_root is None:
        if args.drive_root:
            drive_root = Path(args.drive_root).expanduser()
        else:
            drive_root = find_creatable_drive_parent(spec)
    if drive_root is None:
        return require_drive_root(spec, args.drive_root)  # exits with setup guide

    created = 0
    dirs_to_make = [cfg["drivePath"] for cfg in spec.get("folders", {}).values()]
    dirs_to_make.append("_catalog/")
    for entity_dir in sorted(ENTITIES_DIR.iterdir()) if ENTITIES_DIR.exists() else []:
        if entity_dir.is_dir() and not entity_dir.name.startswith("_"):
            dirs_to_make.append(f"entities/{entity_dir.name}/")

    for rel in dirs_to_make:
        p = drive_root / rel
        if not p.exists():
            if not args.dry_run:
                p.mkdir(parents=True, exist_ok=True)
            created += 1

    print(f"[drive_sync] Drive folder structure ready at '{drive_root}' (+{created} folders{' [dry-run]' if args.dry_run else ''}).")
    return 0


def cmd_push_build(spec: dict[str, Any], args: argparse.Namespace) -> int:
    drive_root = require_drive_root(spec, args.drive_root)
    folders = spec.get("folders", {})
    copied = 0
    copied_bytes = 0
    skipped = 0

    for cat, cfg in folders.items():
        if cat == "entities":
            continue
        if args.category and args.category != "all" and args.category not in (cat, cat.replace("env_", "")):
            continue
        d_base = drive_root / cfg["drivePath"]
        for src_path, rel_sub in iter_local_category_files(cfg):
            dst_path = d_base / rel_sub
            did_copy, sz = copy_if_newer_or_different(src_path, dst_path, args.dry_run)
            if did_copy:
                copied += 1
                copied_bytes += sz
            else:
                skipped += 1

    print(
        f"[drive_sync] push-build {'(dry-run) ' if args.dry_run else ''}complete: "
        f"{copied} copied ({format_bytes(copied_bytes)}), {skipped} unchanged."
    )
    if not args.dry_run:
        cat_data = build_catalog(spec, "drive", drive_root=drive_root, compute_hash=False)
        save_catalog(cat_data, spec, drive_root=drive_root)
    return 0


def push_one_entity(
    spec: dict[str, Any], drive_root: Path, entity_id: str, dry_run: bool, update_manifest: bool = True
) -> tuple[int, int]:
    entity_dir = ENTITIES_DIR / entity_id
    if not entity_dir.exists() or not entity_dir.is_dir():
        print(f"[drive_sync] Entity folder not found: {entity_dir}", file=sys.stderr)
        return 0, 0

    drive_rel_dir = f"entities/{entity_id}"
    dst_base = drive_root / drive_rel_dir
    copied = 0
    copied_bytes = 0
    total_heavy_bytes = 0

    for src_path in sorted(entity_dir.rglob("*")):
        if not src_path.is_file() or should_skip_file(src_path):
            continue
        rel = src_path.relative_to(entity_dir).as_posix()
        dst_path = dst_base / rel
        if src_path.suffix.lower() in HEAVY_ENTITY_EXTS and not rel.startswith("previews/"):
            total_heavy_bytes += src_path.stat().st_size
        did_copy, sz = copy_if_newer_or_different(src_path, dst_path, dry_run)
        if did_copy:
            copied += 1
            copied_bytes += sz

    manifest_path = entity_dir / "manifest.json"
    if update_manifest and manifest_path.exists() and not dry_run:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
        manifest["storage"] = "gdrive"
        manifest["drivePath"] = f"{drive_rel_dir}/"
        manifest.setdefault("driveUrl", "")
        manifest["totalBinaryBytes"] = total_heavy_bytes
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        # Mirror updated manifest back to Drive
        shutil.copy2(manifest_path, dst_base / "manifest.json")

    print(
        f"[drive_sync] entity '{entity_id}' {'(dry-run) ' if dry_run else ''}-> "
        f"'{drive_rel_dir}/': {copied} copied ({format_bytes(copied_bytes)})."
    )
    return copied, copied_bytes


def cmd_push_entity(spec: dict[str, Any], args: argparse.Namespace) -> int:
    drive_root = require_drive_root(spec, args.drive_root)
    push_one_entity(spec, drive_root, args.entity_id, args.dry_run, update_manifest=not args.no_manifest_update)
    if not args.dry_run:
        cat_data = build_catalog(spec, "drive", drive_root=drive_root, compute_hash=False)
        save_catalog(cat_data, spec, drive_root=drive_root)
    return 0


def cmd_push_all_entities(spec: dict[str, Any], args: argparse.Namespace) -> int:
    drive_root = require_drive_root(spec, args.drive_root)
    total_copied = 0
    total_bytes = 0
    for child in sorted(ENTITIES_DIR.iterdir()):
        if not child.is_dir() or child.name.startswith("_"):
            continue
        has_real = any(p.is_file() and p.name != ".gitkeep" for p in child.rglob("*"))
        if not has_real:
            continue
        c, b = push_one_entity(spec, drive_root, child.name, args.dry_run, update_manifest=not args.no_manifest_update)
        total_copied += c
        total_bytes += b
    print(f"[drive_sync] push-all-entities complete: {total_copied} copied ({format_bytes(total_bytes)}).")
    if not args.dry_run:
        cat_data = build_catalog(spec, "drive", drive_root=drive_root, compute_hash=False)
        save_catalog(cat_data, spec, drive_root=drive_root)
    return 0


def cmd_pull_entity(spec: dict[str, Any], args: argparse.Namespace) -> int:
    drive_root = require_drive_root(spec, args.drive_root)
    src_base = drive_root / "entities" / args.entity_id
    if not src_base.exists():
        print(f"[drive_sync] Entity folder not found on Drive: {src_base}", file=sys.stderr)
        return 1

    dst_base = ENTITIES_DIR / args.entity_id
    copied = 0
    copied_bytes = 0
    for src_path in sorted(src_base.rglob("*")):
        if not src_path.is_file() or should_skip_file(src_path):
            continue
        rel = src_path.relative_to(src_base).as_posix()
        # Preserve local manifest.json unless --overwrite-manifest is passed
        if rel == "manifest.json" and not args.overwrite_manifest and (dst_base / "manifest.json").exists():
            continue
        did_copy, sz = copy_if_newer_or_different(src_path, dst_base / rel, args.dry_run)
        if did_copy:
            copied += 1
            copied_bytes += sz
    print(
        f"[drive_sync] pull-entity '{args.entity_id}' {'(dry-run) ' if args.dry_run else ''}complete: "
        f"{copied} copied ({format_bytes(copied_bytes)})."
    )
    return 0


def cmd_pull_build(spec: dict[str, Any], args: argparse.Namespace) -> int:
    drive_root = require_drive_root(spec, args.drive_root)
    folders = spec.get("folders", {})
    copied = 0
    copied_bytes = 0
    for cat, cfg in folders.items():
        if cat == "entities":
            continue
        if args.category != "all" and args.category not in (cat, cat.replace("env_", "")):
            continue
        src_base = drive_root / cfg["drivePath"]
        if not src_base.exists():
            continue
        dst_base = ROOT / cfg["localPath"]
        for src_path in sorted(src_base.rglob("*")):
            if not src_path.is_file() or should_skip_file(src_path):
                continue
            rel = src_path.relative_to(src_base).as_posix()
            did_copy, sz = copy_if_newer_or_different(src_path, dst_base / rel, args.dry_run)
            if did_copy:
                copied += 1
                copied_bytes += sz
    print(
        f"[drive_sync] pull-build ({args.category}) {'(dry-run) ' if args.dry_run else ''}complete: "
        f"{copied} copied ({format_bytes(copied_bytes)})."
    )
    return 0


def cmd_catalog(spec: dict[str, Any], args: argparse.Namespace) -> int:
    if args.from_local:
        cat_data = build_catalog(spec, "local-snapshot", drive_root=None, compute_hash=args.hash)
        save_catalog(cat_data, spec, drive_root=None)
        return 0

    drive_root = detect_drive_root(spec, args.drive_root)
    if drive_root is not None:
        cat_data = build_catalog(spec, "drive", drive_root=drive_root, compute_hash=args.hash)
        save_catalog(cat_data, spec, drive_root=drive_root)
        return 0

    print("[drive_sync] Drive not mounted; generating catalog from local workspace snapshot instead.")
    cat_data = build_catalog(spec, "local-snapshot", drive_root=None, compute_hash=args.hash)
    save_catalog(cat_data, spec, drive_root=None)
    return 0


def cmd_find(spec: dict[str, Any], args: argparse.Namespace) -> int:
    if not CATALOG_PATH.exists():
        print("[drive_sync] Catalog missing. Run `python scripts/drive_sync.py catalog --from-local` first.", file=sys.stderr)
        return 1
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8-sig"))
    query = args.query.lower()
    matches = [
        f for f in cat.get("files", [])
        if query in f.get("drivePath", "").lower() or query in f.get("category", "").lower()
    ]
    print(f"[drive_sync] {len(matches)} match(es) for '{args.query}' (catalog sourceMode={cat.get('sourceMode')}):")
    for m in matches[: args.limit]:
        print(f"  [{m['category']:12s}] {m['drivePath']}  ({format_bytes(m['sizeBytes'])})")
    if len(matches) > args.limit:
        print(f"  ... and {len(matches) - args.limit} more (use --limit to see more)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Hybrid Google Drive (5TB) + GitHub Sync for Desa Jagad Liya (1996)")
    parser.add_argument("--drive-root", help="Explicit path to mounted Desa_Jagad_Liya_1996 Drive folder")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="Show Drive mount status and catalog summary")

    p_init = sub.add_parser("init-dirs", help="Create canonical folder layout inside Google Drive")
    p_init.add_argument("--dry-run", action="store_true")

    p_pb = sub.add_parser("push-build", help="Incrementally mirror local build/ binaries (houses, interiors, props, audio) to Drive")
    p_pb.add_argument("--category", default="all", help="all | blend | meshes | textures | previews | renders | audio")
    p_pb.add_argument("--dry-run", action="store_true")

    p_pe = sub.add_parser("push-entity", help="Upload one entity folder to Drive and tag manifest.json with storage=gdrive")
    p_pe.add_argument("entity_id")
    p_pe.add_argument("--dry-run", action="store_true")
    p_pe.add_argument("--no-manifest-update", action="store_true")

    p_pae = sub.add_parser("push-all-entities", help="Mirror all populated entity folders to Drive")
    p_pae.add_argument("--dry-run", action="store_true")
    p_pae.add_argument("--no-manifest-update", action="store_true")

    p_ple = sub.add_parser("pull-entity", help="Download one entity's heavy binaries from Drive into local assets/entities/")
    p_ple.add_argument("entity_id")
    p_ple.add_argument("--dry-run", action="store_true")
    p_ple.add_argument("--overwrite-manifest", action="store_true")

    p_plb = sub.add_parser("pull-build", help="Download environment/house/interior/audio assets from Drive into local build/")
    p_plb.add_argument("--category", default="blend", help="all | blend | meshes | textures | previews | renders | audio")
    p_plb.add_argument("--dry-run", action="store_true")

    p_cat = sub.add_parser("catalog", help="Rebuild build/drive-catalog.json index")
    p_cat.add_argument("--from-local", action="store_true", help="Snapshot from local build/ and assets/entities/")
    p_cat.add_argument("--hash", action="store_true", help="Compute SHA-256 for files <= 50 MB")

    p_find = sub.add_parser("find", help="Search the Drive asset catalog by filename or category")
    p_find.add_argument("query")
    p_find.add_argument("--limit", type=int, default=40)

    args = parser.parse_args()
    spec = load_spec()

    dispatch = {
        "status": cmd_status,
        "init-dirs": cmd_init_dirs,
        "push-build": cmd_push_build,
        "push-entity": cmd_push_entity,
        "push-all-entities": cmd_push_all_entities,
        "pull-entity": cmd_pull_entity,
        "pull-build": cmd_pull_build,
        "catalog": cmd_catalog,
        "find": cmd_find,
    }
    return dispatch[args.command](spec, args)


if __name__ == "__main__":
    raise SystemExit(main())
