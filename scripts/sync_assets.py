#!/usr/bin/env python3
"""
Automated Roblox Asset Sync Pipeline — Desa Jagad Liya (1996)
=============================================================
Combines:
  1. Asphalt v2 (`asphalt sync cloud|studio|debug`) for `assets/roblox_sync/`
     (UI images, icons, decals, curated audio) -> `build/generated/Synced*.luau`
  2. Roblox Open Cloud Assets API v1 for Blender 3D meshes (`.glb`/`.fbx`) and
     PBR texture maps (`*_color.png`, `*_roughness.png`, `*_normal.png`) with
     SHA-256 lockfile (`build/asset-sync-lock.json`) so existing assets are
     NEVER re-uploaded unnecessarily.
  3. Auto-updates `build/asset-ids.json` and generates
     `build/generated/AssetRegistry.luau`.

Setup:
  Add one of the following to `.env` (gitignored):
    ROBLOX_OPEN_CLOUD_API_KEY=<your-open-cloud-key-with-assets:write>
    # (or ASPHALT_API_KEY=<same-key>)

Examples:
  python scripts/sync_assets.py --init-lock          # Baseline lockfile from existing build/asset-ids.json
  python scripts/sync_assets.py --all --dry-run      # Preview what would be uploaded
  python scripts/sync_assets.py --asphalt            # Run Asphalt cloud sync only
  python scripts/sync_assets.py --file build/meshes/my_prop.glb
  python scripts/sync_assets.py --all                # Full sync (Asphalt + new/changed meshes & PBR)
  python scripts/sync_assets.py --codegen-only       # Regenerate build/generated/AssetRegistry.luau
"""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / ".env"
ASSET_IDS_PATH = ROOT / "build" / "asset-ids.json"
LOCK_PATH = ROOT / "build" / "asset-sync-lock.json"
GENERATED_DIR = ROOT / "build" / "generated"
ASSET_REGISTRY_LUAU = GENERATED_DIR / "AssetRegistry.luau"

CREATOR_USER_ID = "962902784"
OPEN_CLOUD_ASSETS_URL = "https://apis.roblox.com/assets/v1/assets"
OPEN_CLOUD_OPS_URL = "https://apis.roblox.com/assets/v1/operations"

EXT_TO_ASSET_TYPE = {
    ".png": ("Decal", "image/png"),
    ".jpg": ("Decal", "image/jpeg"),
    ".jpeg": ("Decal", "image/jpeg"),
    ".tga": ("Decal", "image/tga"),
    ".bmp": ("Decal", "image/bmp"),
    ".glb": ("Model", "model/gltf-binary"),
    ".fbx": ("Model", "model/fbx"),
    ".ogg": ("Audio", "audio/ogg"),
    ".mp3": ("Audio", "audio/mpeg"),
    ".wav": ("Audio", "audio/wav"),
}

PBR_SUFFIX_RE = re.compile(
    r"^(?P<stem>.+?)_(?P<channel>color|albedo|basecolor|roughness|normal|metalness|metallic)$",
    re.IGNORECASE,
)


def load_dotenv(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    if not path.exists():
        return env
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def resolve_api_key(dotenv: dict[str, str]) -> str | None:
    for name in ("ROBLOX_OPEN_CLOUD_API_KEY", "ASPHALT_API_KEY", "ROBLOX_API_KEY"):
        val = os.environ.get(name) or dotenv.get(name)
        if val:
            return val
    return None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def init_lockfile_from_existing() -> int:
    """Record SHA-256 hashes of files already present in build/meshes & build/textures
    that correspond to entries in build/asset-ids.json (plus all current legacy files
    if requested) so first-run sync only uploads genuinely new/edited files."""
    lock = load_json(LOCK_PATH, {"version": 1, "files": {}})
    asset_ids = load_json(ASSET_IDS_PATH, {})
    files_map: dict[str, Any] = lock.setdefault("files", {})
    added = 0

    # 1. Index explicitly linked sources from build/asset-ids.json
    for key, entry in asset_ids.items():
        if not isinstance(entry, dict):
            continue
        src = entry.get("source")
        if src:
            p = ROOT / src
            if p.exists() and p.is_file():
                rel = p.relative_to(ROOT).as_posix()
                files_map[rel] = {
                    "sha256": sha256_file(p),
                    "assetId": str(entry.get("assetId", "")),
                    "assetType": entry.get("assetType", "Model"),
                    "registryKey": key,
                    "origin": "asset-ids.json",
                }
                added += 1

    # 2. Baseline existing build/meshes and build/textures so legacy files are not re-uploaded
    for folder in (ROOT / "build" / "meshes", ROOT / "build" / "textures"):
        if not folder.exists():
            continue
        for p in sorted(folder.rglob("*")):
            if not p.is_file() or p.suffix.lower() not in EXT_TO_ASSET_TYPE:
                continue
            rel = p.relative_to(ROOT).as_posix()
            if rel not in files_map:
                files_map[rel] = {
                    "sha256": sha256_file(p),
                    "assetId": "",
                    "assetType": EXT_TO_ASSET_TYPE[p.suffix.lower()][0],
                    "origin": "legacy-baseline",
                }
                added += 1

    save_json(LOCK_PATH, lock)
    print(f"[sync_assets] Lockfile initialized/updated: {LOCK_PATH.relative_to(ROOT)} ({len(files_map)} tracked files, +{added} baselined)")
    return 0


def build_multipart_body(
    request_json: str, file_path: Path, mime_type: str
) -> tuple[bytes, str]:
    boundary = f"----DesaJagadLiyaBoundary{int(time.time() * 1000)}"
    parts: list[bytes] = []

    parts.append(
        (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="request"\r\n'
            f"Content-Type: application/json\r\n\r\n"
            f"{request_json}\r\n"
        ).encode("utf-8")
    )

    file_bytes = file_path.read_bytes()
    parts.append(
        (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="fileContent"; filename="{file_path.name}"\r\n'
            f"Content-Type: {mime_type}\r\n\r\n"
        ).encode("utf-8")
        + file_bytes
        + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(parts), boundary


def upload_open_cloud_asset(
    file_path: Path, api_key: str, display_name: str, description: str
) -> dict[str, Any]:
    ext = file_path.suffix.lower()
    if ext not in EXT_TO_ASSET_TYPE:
        raise ValueError(f"Unsupported asset extension: {ext}")
    asset_type, mime_type = EXT_TO_ASSET_TYPE[ext]
    if not mime_type:
        mime_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"

    payload = {
        "assetType": asset_type,
        "displayName": display_name[:50],
        "description": description[:1000],
        "creationContext": {"creator": {"userId": CREATOR_USER_ID}},
    }
    body, boundary = build_multipart_body(json.dumps(payload), file_path, mime_type)

    req = urllib.request.Request(
        OPEN_CLOUD_ASSETS_URL,
        data=body,
        method="POST",
        headers={
            "x-api-key": api_key,
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            op = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Open Cloud upload HTTP {e.code}: {err_body}") from e

    op_path = op.get("path", "")
    op_id = op_path.split("/")[-1] if op_path else op.get("operationId", "")
    if not op_id:
        return op

    # Poll operation until done
    for attempt in range(45):
        time.sleep(2.0 if attempt < 10 else 4.0)
        poll_req = urllib.request.Request(
            f"{OPEN_CLOUD_OPS_URL}/{op_id}",
            headers={"x-api-key": api_key},
        )
        with urllib.request.urlopen(poll_req, timeout=30) as resp:
            status = json.loads(resp.read().decode("utf-8"))
        if status.get("done"):
            if "error" in status:
                raise RuntimeError(f"Open Cloud operation failed: {status['error']}")
            return status.get("response", status)

    raise TimeoutError(f"Timed out polling Open Cloud operation {op_id}")


def register_in_asset_ids(
    asset_ids: dict[str, Any], rel_path: str, asset_id: str, asset_type: str
) -> str:
    p = Path(rel_path)
    stem = p.stem
    m = PBR_SUFFIX_RE.match(stem)
    if m and asset_type == "Decal":
        base_key = m.group("stem")
        channel = m.group("channel").lower()
        field_map = {
            "color": "colorMap",
            "albedo": "colorMap",
            "basecolor": "colorMap",
            "roughness": "roughnessMap",
            "normal": "normalMap",
            "metalness": "metalnessMap",
            "metallic": "metalnessMap",
        }
        entry = asset_ids.setdefault(base_key, {})
        if isinstance(entry, dict):
            entry[field_map[channel]] = f"rbxassetid://{asset_id}"
            return base_key

    entry = asset_ids.get(stem, {})
    if not isinstance(entry, dict):
        entry = {}
    entry["assetId"] = str(asset_id)
    entry["assetType"] = asset_type
    entry["moderationState"] = "Submitted"
    entry["source"] = rel_path
    asset_ids[stem] = entry
    return stem


def sync_open_cloud_files(
    targets: list[Path], api_key: str | None, dry_run: bool
) -> int:
    if not LOCK_PATH.exists():
        print("[sync_assets] No lockfile found — running --init-lock first to protect legacy assets.")
        init_lockfile_from_existing()

    lock = load_json(LOCK_PATH, {"version": 1, "files": {}})
    files_map: dict[str, Any] = lock.setdefault("files", {})
    asset_ids = load_json(ASSET_IDS_PATH, {})

    pending: list[tuple[Path, str, str]] = []
    for p in targets:
        if not p.is_file() or p.suffix.lower() not in EXT_TO_ASSET_TYPE:
            continue
        rel = p.relative_to(ROOT).as_posix()
        digest = sha256_file(p)
        prev = files_map.get(rel)
        if prev and prev.get("sha256") == digest:
            continue
        pending.append((p, rel, digest))

    if not pending:
        print("[sync_assets] Open Cloud mesh/texture check: 0 new or modified files.")
        return 0

    print(f"[sync_assets] Found {len(pending)} new/modified asset(s) to sync:")
    for p, rel, _ in pending:
        print(f"  + {rel} ({EXT_TO_ASSET_TYPE[p.suffix.lower()][0]})")

    if dry_run:
        print("[sync_assets] --dry-run enabled; no uploads performed.")
        return 0

    if not api_key:
        print(
            "[sync_assets] ERROR: Missing ROBLOX_OPEN_CLOUD_API_KEY (or ASPHALT_API_KEY) in .env or environment.",
            file=sys.stderr,
        )
        return 2

    uploaded = 0
    for p, rel, digest in pending:
        asset_type = EXT_TO_ASSET_TYPE[p.suffix.lower()][0]
        print(f"[sync_assets] Uploading {rel} as {asset_type}...")
        res = upload_open_cloud_asset(
            p,
            api_key=api_key,
            display_name=p.stem,
            description=f"Desa Jagad Liya (1996) automated sync: {rel}",
        )
        asset_id = str(res.get("assetId") or res.get("id") or "")
        if not asset_id:
            print(f"[sync_assets] WARNING: Unexpected response for {rel}: {res}")
            continue
        reg_key = register_in_asset_ids(asset_ids, rel, asset_id, asset_type)
        files_map[rel] = {
            "sha256": digest,
            "assetId": asset_id,
            "assetType": asset_type,
            "registryKey": reg_key,
            "syncedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        save_json(LOCK_PATH, lock)
        save_json(ASSET_IDS_PATH, asset_ids)
        uploaded += 1
        print(f"[sync_assets] OK -> rbxassetid://{asset_id} (key: {reg_key})")

    print(f"[sync_assets] Uploaded {uploaded}/{len(pending)} asset(s).")
    return 0


def run_asphalt(target: str, api_key: str | None, dry_run: bool) -> int:
    asphalt_bin = shutil.which("asphalt") or str(
        Path.home() / ".rokit" / "bin" / "asphalt.exe"
    )
    if not Path(asphalt_bin).exists() and not shutil.which("asphalt"):
        print("[sync_assets] ERROR: asphalt binary not found. Run `rokit install`.", file=sys.stderr)
        return 2

    if dry_run and target == "cloud":
        print("[sync_assets] --dry-run: running `asphalt sync debug` instead of cloud upload.")
        target = "debug"

    cmd = [asphalt_bin, "sync", target]
    env = os.environ.copy()
    if api_key:
        env["ASPHALT_API_KEY"] = api_key
    elif target == "cloud":
        print(
            "[sync_assets] ERROR: Missing ASPHALT_API_KEY / ROBLOX_OPEN_CLOUD_API_KEY in .env for `asphalt sync cloud`.",
            file=sys.stderr,
        )
        return 2

    print(f"[sync_assets] Running: {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=str(ROOT), env=env)
    return proc.returncode


def luau_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def generate_asset_registry_luau() -> None:
    """Generate build/generated/AssetRegistry.luau from build/asset-ids.json."""
    asset_ids = load_json(ASSET_IDS_PATH, {})
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)

    lines = [
        "--!strict",
        "-- AUTO-GENERATED by scripts/sync_assets.py from build/asset-ids.json",
        "-- Do not edit manually; re-run `python scripts/sync_assets.py --codegen-only`.",
        "",
        "local AssetRegistry = {",
    ]
    for key in sorted(asset_ids.keys()):
        entry = asset_ids[key]
        if not isinstance(entry, dict):
            continue
        lines.append(f'\t["{luau_escape(key)}"] = {{')
        if "assetId" in entry and entry["assetId"]:
            aid = str(entry["assetId"])
            uri = aid if aid.startswith("rbxassetid://") else f"rbxassetid://{aid}"
            lines.append(f'\t\tassetId = "{luau_escape(uri)}",')
        for pbr_key in ("colorMap", "roughnessMap", "normalMap", "metalnessMap"):
            if pbr_key in entry and isinstance(entry[pbr_key], str):
                lines.append(f'\t\t{pbr_key} = "{luau_escape(entry[pbr_key])}",')
        lines.append("\t},")
    lines.append("}")
    lines.append("")
    lines.append("return table.freeze(AssetRegistry)")
    lines.append("")

    ASSET_REGISTRY_LUAU.write_text("\n".join(lines), encoding="utf-8")
    print(f"[sync_assets] Generated {ASSET_REGISTRY_LUAU.relative_to(ROOT)} ({len(asset_ids)} entries)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Automated Roblox Asset Sync for Desa Jagad Liya (1996)")
    parser.add_argument("--init-lock", action="store_true", help="Baseline SHA-256 lockfile from existing build/ assets")
    parser.add_argument("--asphalt", action="store_true", help="Run Asphalt sync for assets/roblox_sync/")
    parser.add_argument("--asphalt-target", choices=("cloud", "studio", "debug"), default="cloud")
    parser.add_argument("--meshes", action="store_true", help="Sync new/modified build/meshes/*.glb|fbx via Open Cloud")
    parser.add_argument("--textures", action="store_true", help="Sync new/modified build/textures/**/*.png via Open Cloud")
    parser.add_argument("--file", type=Path, help="Sync a single specific asset file via Open Cloud")
    parser.add_argument("--all", action="store_true", help="Run Asphalt + Open Cloud sync for meshes & textures + codegen")
    parser.add_argument("--codegen-only", action="store_true", help="Regenerate build/generated/AssetRegistry.luau only")
    parser.add_argument("--dry-run", action="store_true", help="Preview pending uploads without calling Open Cloud")
    args = parser.parse_args()

    dotenv = load_dotenv(ENV_FILE)
    api_key = resolve_api_key(dotenv)

    if args.init_lock:
        rc = init_lockfile_from_existing()
        generate_asset_registry_luau()
        return rc

    if args.codegen_only:
        generate_asset_registry_luau()
        return 0

    if not any((args.asphalt, args.meshes, args.textures, args.file, args.all)):
        parser.print_help()
        return 0

    rc = 0
    if args.asphalt or args.all:
        rc = run_asphalt(args.asphalt_target, api_key, args.dry_run)
        if rc != 0:
            return rc

    targets: list[Path] = []
    if args.file:
        p = args.file if args.file.is_absolute() else (ROOT / args.file)
        targets.append(p)
    if args.meshes or args.all:
        if (ROOT / "build" / "meshes").exists():
            targets.extend(sorted((ROOT / "build" / "meshes").rglob("*")))
    if args.textures or args.all:
        if (ROOT / "build" / "textures").exists():
            targets.extend(sorted((ROOT / "build" / "textures").rglob("*")))

    if targets:
        rc = sync_open_cloud_files(targets, api_key, args.dry_run)
        if rc != 0:
            return rc

    generate_asset_registry_luau()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
