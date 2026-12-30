"""Generate 2 organic soft-feathered RGBA road-edge decals (512x512) for
Desa Jagad Liya (1996) to replace flat circular cylinder WornEdgePatch & MakadamPatch parts.

Outputs:
  - build/textures/material_variants/decal_worn_dirt_edge_1996.png
  - build/textures/material_variants/decal_makadam_gravel_1996.png
  - build/textures/material_variants/decal_contact_sheet.png
"""

from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from generate_material_variants_1996 import fbm, hex_to_rgb, lerp_rgb, tileable_voronoi, OUT_DIR

SIZE = 512


def make_organic_alpha(rng: np.random.Generator, stretch_x: float = 0.85, stretch_y: float = 1.15) -> np.ndarray:
    """Domain-warped irregular blotch alpha mask — zero circle outlines, zero square edges."""
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    nx = (xx / SIZE - 0.5) * 2.0 * stretch_x
    ny = (yy / SIZE - 0.5) * 2.0 * stretch_y

    warp_x = (fbm(SIZE, [(3, 0.55), (6, 0.30), (12, 0.15)], rng) - 0.5) * 0.55
    warp_y = (fbm(SIZE, [(3, 0.55), (6, 0.30), (12, 0.15)], rng) - 0.5) * 0.55
    edge_noise = fbm(SIZE, [(5, 0.45), (10, 0.35), (20, 0.20)], rng)
    fine_break = fbm(SIZE, [(24, 0.5), (48, 0.5)], rng)

    dist = np.sqrt((nx + warp_x) ** 2 + (ny + warp_y) ** 2)
    # Hard safety fade to zero inside margins (no clipped box edge ever)
    raw_r = np.sqrt((xx / SIZE - 0.5) ** 2 + (yy / SIZE - 0.5) ** 2) * 2.0
    safety = np.clip((0.94 - raw_r) / 0.22, 0.0, 1.0)
    safety = safety * safety * (3.0 - 2.0 * safety)

    shape = (0.68 - dist) + (edge_noise - 0.5) * 0.46 + (fine_break - 0.5) * 0.16
    alpha = np.clip((shape + 0.12) / 0.34, 0.0, 1.0)
    alpha = (alpha ** 1.35) * safety
    return np.clip(alpha, 0.0, 1.0)


def make_worn_dirt_edge(rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    macro = fbm(SIZE, [(4, 0.45), (8, 0.35), (16, 0.20)], rng)
    clump = fbm(SIZE, [(16, 0.40), (32, 0.35), (64, 0.25)], rng)
    fine = fbm(SIZE, [(64, 0.5), (128, 0.5)], rng)
    micro = rng.random((SIZE, SIZE), dtype=np.float32)

    col = lerp_rgb(hex_to_rgb("#3F3326"), hex_to_rgb("#534434"), macro * 0.6 + clump * 0.4)
    col = lerp_rgb(col, hex_to_rgb("#665543"), np.clip((fine - 0.48) * 1.6, 0.0, 0.65))

    # Tiny pebbles & mossy specks matched to MV_DampSoil_1996 v2
    pebbles = np.clip((micro - 0.91) / 0.09, 0.0, 1.0)
    col = lerp_rgb(col, hex_to_rgb("#7A7368"), pebbles * 0.48)
    moss = np.clip((0.36 - macro) * 2.4, 0.0, 0.35) * clump
    col = lerp_rgb(col, hex_to_rgb("#434F39"), moss)

    alpha = make_organic_alpha(rng, stretch_x=0.82, stretch_y=1.18)
    return np.clip(col, 0.0, 1.0), alpha


def make_makadam_gravel(rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    f1, edge, cid = tileable_voronoi(SIZE, 22, rng, jitter=0.86)
    noise = fbm(SIZE, [(6, 0.45), (18, 0.35), (48, 0.20)], rng)
    fine = fbm(SIZE, [(64, 0.5), (128, 0.5)], rng)

    stone_mask = np.clip((edge - 0.04) / 0.14, 0.0, 1.0)
    # Scatter stones sparser near the edge
    base_alpha = make_organic_alpha(rng, stretch_x=0.88, stretch_y=1.12)
    scatter = np.clip((stone_mask * 0.8 + (noise - 0.35) * 0.6), 0.0, 1.0)

    dirt_bg = lerp_rgb(hex_to_rgb("#3B342C"), hex_to_rgb("#4C4338"), noise)
    stone_col = lerp_rgb(hex_to_rgb("#4A4C49"), hex_to_rgb("#747670"), cid * 0.68 + fine * 0.32)
    stone_col = lerp_rgb(stone_col, hex_to_rgb("#5E605B"), (1.0 - f1) * 0.25)

    col = lerp_rgb(dirt_bg, stone_col, stone_mask)
    alpha = np.clip(base_alpha * (0.38 + 0.62 * scatter), 0.0, 1.0)
    return np.clip(col, 0.0, 1.0), alpha


def composite_on_bg(bg_rgb: np.ndarray, fg_rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    a = alpha[..., None]
    return np.clip(bg_rgb * (1.0 - a) + fg_rgb * a, 0.0, 1.0)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(199603)

    dirt_rgb, dirt_a = make_worn_dirt_edge(rng)
    gravel_rgb, gravel_a = make_makadam_gravel(rng)

    dirt_path = OUT_DIR / "decal_worn_dirt_edge_1996.png"
    gravel_path = OUT_DIR / "decal_makadam_gravel_1996.png"

    Image.fromarray((np.dstack([dirt_rgb, dirt_a]) * 255).astype(np.uint8), "RGBA").save(dirt_path)
    Image.fromarray((np.dstack([gravel_rgb, gravel_a]) * 255).astype(np.uint8), "RGBA").save(gravel_path)

    # Contact sheet preview composited onto dark cracked asphalt & humid soil
    asphalt_bg = np.clip(
        np.load(str(OUT_DIR / "dummy.npy")) if False else
        np.array(Image.open(OUT_DIR / "mv_asphalt_cracked_1996_color_v2.png").convert("RGB"), dtype=np.float32) / 255.0 * (np.array([96, 94, 90], dtype=np.float32) / 255.0),
        0.0, 1.0,
    )
    soil_bg = np.clip(
        np.array(Image.open(OUT_DIR / "mv_damp_soil_1996_color_v2.png").convert("RGB"), dtype=np.float32) / 255.0 * (np.array([112, 98, 78], dtype=np.float32) / 255.0),
        0.0, 1.0,
    )

    tw = 256
    sheet = Image.new("RGB", (tw * 3, tw * 2), (18, 22, 26))
    draw = ImageDraw.Draw(sheet)

    rows = [
        ("decal_worn_dirt_edge_1996", dirt_rgb, dirt_a, asphalt_bg),
        ("decal_makadam_gravel_1996", gravel_rgb, gravel_a, soil_bg),
    ]
    for r, (name, rgb, a, bg) in enumerate(rows):
        sheet.paste(Image.fromarray((a * 255).astype(np.uint8), "L").convert("RGB").resize((tw, tw)), (0, r * tw))
        sheet.paste(Image.fromarray((composite_on_bg(asphalt_bg, rgb, a) * 255).astype(np.uint8), "RGB").resize((tw, tw)), (tw, r * tw))
        sheet.paste(Image.fromarray((composite_on_bg(bg, rgb, a) * 255).astype(np.uint8), "RGB").resize((tw, tw)), (tw * 2, r * tw))
        draw.rectangle([4, r * tw + 4, 240, r * tw + 24], fill=(10, 12, 14))
        draw.text((8, r * tw + 8), f"{name} (ALPHA)", fill=(235, 232, 224))
        draw.text((tw + 8, r * tw + 8), "ON ASPHALT", fill=(255, 228, 175))
        draw.text((tw * 2 + 8, r * tw + 8), "ON NATIVE SURFACE", fill=(255, 228, 175))

    sheet_path = OUT_DIR / "decal_contact_sheet.png"
    sheet.save(sheet_path)
    print(f"OK {dirt_path.name}")
    print(f"OK {gravel_path.name}")
    print(f"Contact sheet: {sheet_path}")


if __name__ == "__main__":
    main()
