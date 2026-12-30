"""Generate 3 high-key seamless detail ColorMaps (v2) calibrated specifically
for Roblox MaterialVariant multiply blending (Final = BaseColor * ColorMap).

Mean luminance sits around 0.76-0.80 with rich dark accents (0.22-0.42) and crisp
aggregate/pebble grit highlights (0.94-1.0) so BaseColor * ColorMap never crushes
to black AND never looks flat white/featureless.
"""

from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from generate_material_variants_1996 import fbm, tileable_voronoi, lerp_rgb, SIZE, OUT_DIR


def make_asphalt_color_v2(rng: np.random.Generator) -> np.ndarray:
    macro = fbm(SIZE, [(3, 0.45), (6, 0.35), (12, 0.20)], rng)
    mid = fbm(SIZE, [(16, 0.40), (32, 0.35), (64, 0.25)], rng)
    fine = fbm(SIZE, [(64, 0.45), (128, 0.55)], rng)
    micro = rng.random((SIZE, SIZE), dtype=np.float32)

    # Alligator & hairline cracks clustered organically (not uniform paving net!)
    _, edge1, _ = tileable_voronoi(SIZE, 5, rng, jitter=0.92)
    _, edge2, _ = tileable_voronoi(SIZE, 11, rng, jitter=0.90)
    crack_mask = np.clip((macro - 0.46) * 2.8, 0.0, 1.0)
    cracks_big = (np.clip(1.0 - (edge1 / 0.032), 0.0, 1.0) ** 1.7) * crack_mask
    cracks_small = (np.clip(1.0 - (edge2 / 0.025), 0.0, 1.0) ** 1.9) * np.clip((macro - 0.56) * 3.2, 0.0, 1.0)
    cracks = np.clip(cracks_big * 0.90 + cracks_small * 0.65, 0.0, 1.0)

    # Base warm-neutral high-key value map (around 0.78 mean)
    grit = fine * 0.55 + mid * 0.25 + micro * 0.20
    val = np.clip(0.68 + (grit - 0.42) * 0.48, 0.54, 0.98)

    # Dark damp / tar / tire-wear patches
    tar_patch = np.clip((0.46 - macro) * 2.2, 0.0, 1.0)
    val = val * (1.0 - tar_patch * 0.28)

    # Crisp light aggregate stone specks
    specks = np.clip((micro - 0.88) / 0.12, 0.0, 1.0) * 0.16
    val = np.clip(val + specks, 0.42, 1.0)

    # Subtle cool-slate tint in base, faint olive dust in cracks/edges
    c_col = np.stack([val * 0.97, val * 0.98, val * 1.00], axis=-1)
    moss_edge = np.clip((macro - 0.66) * 2.5, 0.0, 0.25) * np.clip(mid * 1.3, 0.0, 1.0)
    c_col = lerp_rgb(c_col, np.array([0.52, 0.56, 0.46], dtype=np.float32), moss_edge)

    # Deep dark cracks (0.22-0.32)
    c_col = lerp_rgb(c_col, np.array([0.23, 0.24, 0.26], dtype=np.float32), cracks * 0.92)
    return np.clip(c_col, 0.0, 1.0)


def make_damp_soil_color_v2(rng: np.random.Generator) -> np.ndarray:
    macro = fbm(SIZE, [(3, 0.42), (6, 0.35), (12, 0.23)], rng)
    clump = fbm(SIZE, [(16, 0.38), (32, 0.36), (64, 0.26)], rng)
    grain = fbm(SIZE, [(64, 0.45), (128, 0.55)], rng)
    micro = rng.random((SIZE, SIZE), dtype=np.float32)

    # Rich textured loam around 0.76 mean luminance with dark humus pockets
    v = np.clip(0.64 + (clump - 0.40) * 0.44 + (grain - 0.50) * 0.24, 0.44, 0.96)
    humus = np.clip((0.44 - macro) * 2.1, 0.0, 1.0)
    v *= (1.0 - humus * 0.36)

    # Slight warm earth hue shift
    c_col = np.stack([v * 1.03, v * 0.95, v * 0.85], axis=-1)

    # Pebble / dry grit flecks
    pebbles = np.clip((micro - 0.90) / 0.10, 0.0, 1.0) * (0.45 + 0.55 * grain)
    c_col = lerp_rgb(c_col, np.array([0.92, 0.90, 0.86], dtype=np.float32), pebbles * 0.45)

    # Subtle damp mossy earth streaks
    moss = np.clip((0.36 - macro) * 2.0, 0.0, 0.38) * np.clip((clump - 0.35) * 1.8, 0.0, 1.0)
    c_col = lerp_rgb(c_col, np.array([0.50, 0.58, 0.42], dtype=np.float32), moss)

    # Dark root/soil crevice speckles
    dark_pockets = np.clip((0.32 - clump) * 2.6, 0.0, 0.70) * humus
    c_col = lerp_rgb(c_col, np.array([0.30, 0.25, 0.20], dtype=np.float32), dark_pockets)
    return np.clip(c_col, 0.0, 1.0)


def make_goa_sela_color_v2(rng: np.random.Generator) -> np.ndarray:
    macro = fbm(SIZE, [(4, 0.45), (8, 0.30), (16, 0.25)], rng)
    detail = fbm(SIZE, [(24, 0.40), (64, 0.35), (128, 0.25)], rng)
    streak = fbm(SIZE, [(6, 0.55), (16, 0.45)], rng)
    _, edge, _ = tileable_voronoi(SIZE, 6, rng, jitter=0.88)
    frac_mask = np.clip((macro - 0.38) * 2.6, 0.0, 1.0)
    frac = (np.clip(1.0 - edge / 0.052, 0.0, 1.0) ** 1.6) * frac_mask

    v = np.clip(0.70 + (macro - 0.45) * 0.32 + (detail - 0.45) * 0.34, 0.52, 0.98)
    wet_vein = np.clip((streak - 0.56) * 2.3, 0.0, 0.70)
    v *= (1.0 - wet_vein * 0.26)

    c_col = np.stack([v * 0.96, v * 0.98, v * 1.02], axis=-1)
    c_col = lerp_rgb(c_col, np.array([0.24, 0.26, 0.29], dtype=np.float32), frac * 0.90)
    return np.clip(c_col, 0.0, 1.0)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(199602)

    items = [
        ("mv_asphalt_cracked_1996_color_v2", make_asphalt_color_v2(rng), np.array([96, 94, 90], dtype=np.float32) / 255.0),
        ("mv_damp_soil_1996_color_v2", make_damp_soil_color_v2(rng), np.array([112, 98, 78], dtype=np.float32) / 255.0),
        ("mv_goa_sela_stone_1996_color_v2", make_goa_sela_color_v2(rng), np.array([82, 84, 86], dtype=np.float32) / 255.0),
    ]

    tw = 256
    sheet = Image.new("RGB", (tw * 3, tw * len(items)), (18, 22, 26))
    draw = ImageDraw.Draw(sheet)

    for r, (name, col, base_rgb) in enumerate(items):
        out_p = OUT_DIR / f"{name}.png"
        Image.fromarray((col * 255).astype(np.uint8), "RGB").save(out_p)

        mean_lum = float((0.299 * col[..., 0] + 0.587 * col[..., 1] + 0.114 * col[..., 2]).mean())
        mult = np.clip(col * base_rgb[None, None, :], 0.0, 1.0)

        # Column 0: Raw ColorMap v2
        sheet.paste(Image.fromarray((col * 255).astype(np.uint8), "RGB").resize((tw, tw)), (0, r * tw))
        # Column 1: Simulated Roblox Multiply (BaseColor * ColorMap)
        sheet.paste(Image.fromarray((mult * 255).astype(np.uint8), "RGB").resize((tw, tw)), (tw, r * tw))
        # Column 2: 2x2 tiled simulated result (seam & pattern check)
        tile_src = Image.fromarray((mult * 255).astype(np.uint8), "RGB").resize((tw // 2, tw // 2))
        tile_img = Image.new("RGB", (tw, tw))
        for ty in range(2):
            for tx in range(2):
                tile_img.paste(tile_src, (tx * (tw // 2), ty * (tw // 2)))
        sheet.paste(tile_img, (tw * 2, r * tw))

        draw.rectangle([4, r * tw + 4, 250, r * tw + 24], fill=(10, 12, 14))
        draw.text((8, r * tw + 8), f"{name} (L={mean_lum:.2f})", fill=(235, 232, 224))
        draw.text((tw + 8, r * tw + 8), "ROBLOX MULTIPLY", fill=(255, 228, 175))
        draw.text((tw * 2 + 8, r * tw + 8), "2x2 SEAM CHECK", fill=(255, 228, 175))
        print(f"OK {out_p.name} mean_lum={mean_lum:.3f}")

    sheet_p = OUT_DIR / "contact_sheet_v2.png"
    sheet.save(sheet_p)
    print(f"Contact sheet: {sheet_p}")


if __name__ == "__main__":
    main()
