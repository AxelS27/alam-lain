#!/usr/bin/env python3
"""
Reusable Roblox Open Cloud Group Asset Uploader for Desa Jagad Liya (1996).

Uploads Audio, Model, Image, or Decal files directly to the Group that owns
the experience (default GroupId: 927479567) so the game has automatic playback
permission without manual Universe ID grants on Creator Hub.

Reads ROBLOX_OPEN_CLOUD_API_KEY and optional ROBLOX_GROUP_ID from the local
.env file (or environment variables). Never prints or logs the API key.

Usage:
  python scripts/upload_roblox_group_asset.py check
  python scripts/upload_roblox_group_asset.py status <asset_id>
  python scripts/upload_roblox_group_asset.py upload <file> --type Audio --name Act1B_VoiceAtlas_1996 [--desc "..."] [--group-id 927479567] [--wait-approved] [--poll-timeout 900]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional

import requests

REPO_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = REPO_ROOT / ".env"
DEFAULT_GROUP_ID = "927479567"
DEFAULT_UNIVERSE_ID = "10781048567"
TEST_ASSET_ID = "105225148785186"
API_BASE = "https://apis.roblox.com"
MAX_FILE_BYTES = 20 * 1024 * 1024  # 20 MB Roblox Open Cloud limit

MIME_BY_EXT = {
    ".wav": "audio/wav",
    ".ogg": "audio/ogg",
    ".mp3": "audio/mpeg",
    ".flac": "audio/flac",
    ".glb": "model/gltf-binary",
    ".fbx": "model/fbx",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}


def load_dotenv_file(env_path: Path = ENV_PATH) -> Dict[str, str]:
    values: Dict[str, str] = {}
    if not env_path.exists():
        return values
    for raw_line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key:
            values[key] = val
    return values


def get_config() -> tuple[Optional[str], str, str]:
    env_vals = load_dotenv_file()
    api_key = os.environ.get("ROBLOX_OPEN_CLOUD_API_KEY") or env_vals.get("ROBLOX_OPEN_CLOUD_API_KEY")
    group_id = os.environ.get("ROBLOX_GROUP_ID") or env_vals.get("ROBLOX_GROUP_ID") or DEFAULT_GROUP_ID
    universe_id = os.environ.get("ROBLOX_UNIVERSE_ID") or env_vals.get("ROBLOX_UNIVERSE_ID") or DEFAULT_UNIVERSE_ID
    return (api_key.strip() if api_key else None), str(group_id).strip(), str(universe_id).strip()


def grant_universe_permission(api_key: str, asset_ids: list[int], universe_id: str) -> Dict[str, Any]:
    url = f"{API_BASE}/asset-permissions-api/v1/assets/permissions"
    body = {
        "subjectType": "Universe",
        "subjectId": str(universe_id),
        "action": "Use",
        "requests": [{"assetId": int(aid), "grantToDependencies": False} for aid in asset_ids],
    }
    resp = requests.patch(
        url,
        headers={"x-api-key": api_key, "Content-Type": "application/json"},
        json=body,
        timeout=30,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"PATCH {url} -> HTTP {resp.status_code}: {resp.text[:500]}")
    return resp.json()


def fetch_asset_status(api_key: str, asset_id: str) -> Dict[str, Any]:
    url = f"{API_BASE}/assets/v1/assets/{asset_id}"
    resp = requests.get(url, headers={"x-api-key": api_key}, timeout=30)
    if resp.status_code != 200:
        raise RuntimeError(f"GET {url} -> HTTP {resp.status_code}: {resp.text[:400]}")
    data = resp.json()
    return {
        "assetId": data.get("assetId", asset_id),
        "displayName": data.get("displayName"),
        "assetType": data.get("assetType"),
        "creator": (data.get("creationContext") or {}).get("creator"),
        "moderationState": (data.get("moderationResult") or {}).get("moderationState"),
        "state": data.get("state"),
        "isPublished": data.get("isPublished"),
    }


def cmd_check(_args: argparse.Namespace) -> int:
    api_key, group_id, universe_id = get_config()
    print(f"Key configured: {'yes' if api_key else 'no'}")
    print(f"GroupId: {group_id}")
    print(f"UniverseId: {universe_id}")
    if not api_key:
        print(
            "Missing ROBLOX_OPEN_CLOUD_API_KEY in .env.\n"
            "Add these lines to d:\\Coding\\testing-gemini\\.env:\n"
            "  ROBLOX_OPEN_CLOUD_API_KEY=<your_group_api_key>\n"
            f"  ROBLOX_GROUP_ID={group_id}",
            file=sys.stderr,
        )
        return 1

    try:
        info = fetch_asset_status(api_key, TEST_ASSET_ID)
        print("Read check OK:")
        print(json.dumps(info, indent=2))
        return 0
    except Exception as exc:
        print(f"Read check failed: {exc}", file=sys.stderr)
        return 1


def cmd_status(args: argparse.Namespace) -> int:
    api_key, _, _ = get_config()
    if not api_key:
        print("ERROR: ROBLOX_OPEN_CLOUD_API_KEY is not configured in .env", file=sys.stderr)
        return 1
    info = fetch_asset_status(api_key, str(args.asset_id))
    print(json.dumps(info, indent=2))
    return 0


def cmd_grant(args: argparse.Namespace) -> int:
    api_key, _, default_universe_id = get_config()
    if not api_key:
        print("ERROR: ROBLOX_OPEN_CLOUD_API_KEY is not configured in .env", file=sys.stderr)
        return 1
    universe_id = str(args.universe_id or default_universe_id).strip()
    asset_ids = [int(aid) for aid in args.asset_ids]
    result = grant_universe_permission(api_key, asset_ids, universe_id)
    print(json.dumps({"universeId": universe_id, "result": result}, indent=2))
    return 0


def cmd_upload(args: argparse.Namespace) -> int:
    api_key, default_group_id, default_universe_id = get_config()
    if not api_key:
        print("ERROR: ROBLOX_OPEN_CLOUD_API_KEY is not configured in .env", file=sys.stderr)
        return 1

    file_path = Path(args.file).resolve()
    if not file_path.exists() or not file_path.is_file():
        print(f"ERROR: File not found: {file_path}", file=sys.stderr)
        return 1

    size_bytes = file_path.stat().st_size
    if size_bytes > MAX_FILE_BYTES:
        print(
            f"ERROR: File size {size_bytes} bytes exceeds Roblox 20 MB limit ({MAX_FILE_BYTES} bytes).",
            file=sys.stderr,
        )
        return 1

    ext = file_path.suffix.lower()
    mime_type = MIME_BY_EXT.get(ext)
    if not mime_type:
        print(f"ERROR: Unsupported file extension '{ext}'. Supported: {', '.join(sorted(MIME_BY_EXT))}", file=sys.stderr)
        return 1

    group_id = str(args.group_id or default_group_id).strip()
    payload = {
        "assetType": args.type,
        "displayName": args.name,
        "description": args.desc or f"{args.name} (Group {group_id})",
        "creationContext": {
            "creator": {
                "groupId": group_id,
            }
        },
    }

    url = f"{API_BASE}/assets/v1/assets"
    headers = {"x-api-key": api_key}

    with file_path.open("rb") as f:
        files = {
            "request": (None, json.dumps(payload), "application/json"),
            "fileContent": (file_path.name, f, mime_type),
        }
        resp = requests.post(url, headers=headers, files=files, timeout=180)

    if resp.status_code not in (200, 201, 202):
        print(f"ERROR: POST {url} -> HTTP {resp.status_code}: {resp.text[:500]}", file=sys.stderr)
        return 1

    op_data = resp.json()
    op_path = op_data.get("path") or ""
    op_id = op_data.get("operationId") or (op_path.split("/")[-1] if op_path else "")

    asset_info: Optional[Dict[str, Any]] = None
    if op_data.get("done") and op_data.get("response"):
        asset_info = op_data["response"]
    elif op_id:
        op_url = f"{API_BASE}/assets/v1/operations/{op_id}"
        deadline = time.time() + 120
        while time.time() < deadline:
            time.sleep(2)
            poll = requests.get(op_url, headers=headers, timeout=30)
            if poll.status_code != 200:
                print(f"ERROR: GET {op_url} -> HTTP {poll.status_code}: {poll.text[:400]}", file=sys.stderr)
                return 1
            pd = poll.json()
            if pd.get("done"):
                if pd.get("error"):
                    print(f"ERROR: Upload operation failed: {json.dumps(pd['error'])}", file=sys.stderr)
                    return 1
                asset_info = pd.get("response") or {}
                break
        if asset_info is None:
            print(f"ERROR: Timed out waiting for operation {op_id}", file=sys.stderr)
            return 1
    else:
        asset_info = op_data.get("response") or op_data

    asset_id = str(asset_info.get("assetId") or "")
    if not asset_id:
        print(f"ERROR: No assetId returned: {json.dumps(asset_info)}", file=sys.stderr)
        return 1

    mod_state = (asset_info.get("moderationResult") or {}).get("moderationState")
    state = asset_info.get("state")

    if args.wait_approved and mod_state == "Reviewing":
        deadline = time.time() + max(15, int(args.poll_timeout))
        while time.time() < deadline:
            time.sleep(15)
            latest = fetch_asset_status(api_key, asset_id)
            mod_state = latest.get("moderationState")
            state = latest.get("state")
            if mod_state != "Reviewing":
                break

    universe_grant: Any = None
    if not args.no_auto_grant:
        universe_id = str(args.universe_id or default_universe_id).strip()
        try:
            universe_grant = grant_universe_permission(api_key, [int(asset_id)], universe_id)
        except Exception as exc:
            universe_grant = {"error": str(exc)}

    summary = {
        "assetId": asset_id,
        "creatorGroupId": group_id,
        "displayName": args.name,
        "assetType": args.type,
        "moderationState": mod_state,
        "state": state,
        "universeGrant": universe_grant,
    }
    print(json.dumps(summary, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Upload Roblox assets directly to Group 927479567 via Open Cloud Assets API."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Check .env key presence and API read access.")
    p_check.set_defaults(func=cmd_check)

    p_status = sub.add_parser("status", help="Fetch moderation and publish status of an asset ID.")
    p_status.add_argument("asset_id", help="Numeric Roblox asset ID")
    p_status.set_defaults(func=cmd_status)

    p_grant = sub.add_parser("grant", help="Grant Universe Use permission to one or more asset IDs.")
    p_grant.add_argument("asset_ids", nargs="+", help="One or more numeric Roblox asset IDs")
    p_grant.add_argument("--universe-id", default=None, help=f"Override universe ID (default: {DEFAULT_UNIVERSE_ID})")
    p_grant.set_defaults(func=cmd_grant)

    p_upload = sub.add_parser("upload", help="Upload a local file directly to the Roblox Group.")
    p_upload.add_argument("file", help="Path to local asset file (<= 20 MB)")
    p_upload.add_argument("--type", required=True, choices=["Audio", "Model", "Image", "Decal"])
    p_upload.add_argument("--name", required=True, help="Display name in Roblox")
    p_upload.add_argument("--desc", default="", help="Optional description")
    p_upload.add_argument("--group-id", default=None, help=f"Override group ID (default: {DEFAULT_GROUP_ID})")
    p_upload.add_argument("--universe-id", default=None, help=f"Override universe ID for auto-grant (default: {DEFAULT_UNIVERSE_ID})")
    p_upload.add_argument("--no-auto-grant", action="store_true", help="Skip auto-granting Universe Use permission")
    p_upload.add_argument("--wait-approved", action="store_true", help="Poll until moderationState != Reviewing")
    p_upload.add_argument("--poll-timeout", type=int, default=900, help="Max seconds for --wait-approved (default: 900)")
    p_upload.set_defaults(func=cmd_upload)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
