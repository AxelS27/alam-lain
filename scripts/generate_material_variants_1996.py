"""Generate seamless tileable matte PBR MaterialVariant textures (512x512)
and a feathered soft volumetric light cone texture (256x256 RGBA) for
Desa Jagad Liya (1996), strictly matched to docs/art-style-spec.md.

Outputs to: build/textures/material_variants/
  - <variant>_color.png (sRGB)
  - <variant>_normal.png (tangent-space RGB)
  - <variant>_roughness.png (grayscale L)
  - soft_light_cone_1996.png (RGBA)
  - contact_sheet.png (preview & Roblox moderation pre-check)
"""

from __future__ import annotations

import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT_DIR / "build" / "textures" / "material_variants"
SIZE = 512


def hex_to_rgb(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) / 255.0


def tileable_value_noise(size: int, freq: int, rng: np.random.Generator) -> np.ndarray:
    """Seamless periodic value noise via bilinear/smoothstep interpolation on a freq x freq grid."""
    grid = rng.random((freq, freq), dtype=np.float32)
    y = np.linspace(0, freq, size, endpoint=False, dtype=np.float32)
    x = np.linspace(0, freq, size, endpoint=False, dtype=np.float32)
    yi = np.floor(y).astype(np.int32)
    xi = np.floor(x).astype(np.int32)
    yf = y - yi
    xf = x - xi
    # Smoothstep
    yf = yf * yf * (3.0 - 2.0 * yf)
    xf = xf * xf * (3.0 - 2.0 * xf)

    y0 = yi % freq
    y1 = (yi + 1) % freq
    x0 = xi % freq
    x1 = (xi + 1) % freq

    v00 = grid[np.ix_(y0, x0)]
    v10 = grid[np.ix_(y0, x1)]
    v01 = grid[np.ix_(y1, x0)]
    v11 = grid[np.ix_(y1, x1)]

    top = v00 * (1.0 - xf[None, :]) + v10 * xf[None, :]
    bot = v01 * (1.0 - xf[None, :]) + v11 * xf[None, :]
    return top * (1.0 - yf[:, None]) + bot * yf[:, None]


def fbm(size: int, octaves: list[tuple[int, float]], rng: np.random.Generator) -> np.ndarray:
    acc = np.zeros((size, size), dtype=np.float32)
    wsum = 0.0
    for freq, w in octaves:
        acc += tileable_value_noise(size, freq, rng) * w
        wsum += w
    acc /= max(wsum, 1e-6)
    return np.clip((acc - acc.min()) / max(acc.max() - acc.min(), 1e-6), 0.0, 1.0)


def tileable_voronoi(size: int, cells: int, rng: np.random.Generator, jitter: float = 0.78):
    """Returns (f1, f2 - f1 edge dist, cell_id_norm) seamlessly wrapped."""
    px = (np.arange(cells) + 0.5 + (rng.random(cells) - 0.5) * jitter).astype(np.float32)
    # 2D cell points
    pts_y = np.zeros((cells, cells), dtype=np.float32)
    pts_x = np.zeros((cells, cells), dtype=np.float32)
    cell_val = rng.random((cells, cells), dtype=np.float32)
    for cy in range(cells):
        for cx in range(cells):
            pts_y[cy, cx] = cy + 0.5 + (rng.random() - 0.5) * jitter
            pts_x[cy, cx] = cx + 0.5 + (rng.random() - 0.5) * jitter

    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) * (cells / size)
    icy = np.floor(yy).astype(np.int32)
    icx = np.floor(xx).astype(np.int32)

    f1 = np.full((size, size), 1e9, dtype=np.float32)
    f2 = np.full((size, size), 1e9, dtype=np.float32)
    cid = np.zeros((size, size), dtype=np.float32)

    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            ncy = (icy + dy) % cells
            ncx = (icx + dx) % cells
            py = pts_y[ncy, ncx] + (icy + dy - ncy)
            px_val = pts_x[ncy, ncx] + (icx + dx - ncx)
            d = np.sqrt((yy - py) ** 2 + (xx - px_val) ** 2)
            mask1 = d < f1
            f2 = np.where(mask1, f1, np.minimum(f2, d))
            f1 = np.where(mask1, d, f1)
            cid = np.where(mask1, cell_val[ncy, ncx], cid)

    edge = np.clip(f2 - f1, 0.0, 1.0)
    return np.clip(f1, 0.0, 1.0), edge, cid


def height_to_normal(height: np.ndarray, strength: float = 2.6) -> np.ndarray:
    """Periodic Sobel-like gradient to tangent-space OpenGL normal map (Y up)."""
    dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * strength
    dy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * strength
    nx = -dx
    ny = dy  # OpenGL tangent Y+ up
    nz = np.ones_like(height)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    rgb = np.stack([nx * inv_len * 0.5 + 0.5, ny * inv_len * 0.5 + 0.5, nz * inv_len * 0.5 + 0.5], axis=-1)
    return np.clip(rgb, 0.0, 1.0)


def lerp_rgb(c0: np.ndarray, c1: np.ndarray, t: np.ndarray) -> np.ndarray:
    tt = np.clip(t, 0.0, 1.0)[..., None]
    a = c0[None, None, :] if c0.ndim == 1 else c0
    b = c1[None, None, :] if c1.ndim == 1 else c1
    return a * (1.0 - tt) + b * tt


def save_variant(name: str, color: np.ndarray, height: np.ndarray, roughness: np.ndarray, normal_strength: float = 2.8):
    normal = height_to_normal(height, strength=normal_strength)
    c_path = OUT_DIR / f"{name}_color.png"
    n_path = OUT_DIR / f"{name}_normal.png"
    r_path = OUT_DIR / f"{name}_roughness.png"
    Image.fromarray((np.clip(color, 0.0, 1.0) * 255).astype(np.uint8), "RGB").save(c_path)
    Image.fromarray((normal * 255).astype(np.uint8), "RGB").save(n_path)
    Image.fromarray((np.clip(roughness, 0.0, 1.0) * 255).astype(np.uint8), "L").save(r_path)
    return c_path, n_path, r_path


def make_asphalt(rng: np.random.Generator):
    macro = fbm(SIZE, [(4, 0.50), (8, 0.30), (16, 0.20)], rng)
    agg = fbm(SIZE, [(32, 0.35), (64, 0.35), (128, 0.30)], rng)
    fine = rng.random((SIZE, SIZE), dtype=np.float32) * 0.35 + agg * 0.65
    _, edge1, _ = tileable_voronoi(SIZE, 5, rng, jitter=0.92)
    cracks = np.clip(1.0 - (edge1 / 0.042), 0.0, 1.0) ** 1.8
    # Break cracks organically with macro noise
    cracks *= np.clip((macro - 0.32) * 2.4, 0.0, 1.0)

    c_base = hex_to_rgb("#3F4449")
    c_light = hex_to_rgb("#4C5258")
    c_dark = hex_to_rgb("#2E3338")
    col = lerp_rgb(c_dark, c_base, macro * 0.75 + fine * 0.25)
    col = lerp_rgb(col, c_light, np.clip((fine - 0.52) * 1.6, 0.0, 0.65))
    col = lerp_rgb(col, hex_to_rgb("#23272B"), cracks * 0.85)

    # Subtle damp darker patches
    damp = np.clip((0.46 - macro) * 2.2, 0.0, 1.0)
    col *= (1.0 - damp[..., None] * 0.14)

    height = np.clip(fine * 0.55 + macro * 0.25 - cracks * 0.70, 0.0, 1.0)
    rough = np.clip(0.84 - damp * 0.16 + (fine - 0.5) * 0.08 + cracks * 0.08, 0.68, 0.88)
    return save_variant("mv_asphalt_cracked_1996", col, height, rough, normal_strength=3.4)


def make_damp_soil(rng: np.random.Generator):
    macro = fbm(SIZE, [(4, 0.45), (8, 0.35), (16, 0.20)], rng)
    clump = fbm(SIZE, [(16, 0.35), (32, 0.35), (64, 0.30)], rng)
    grain = fbm(SIZE, [(64, 0.5), (128, 0.5)], rng)

    col = lerp_rgb(hex_to_rgb("#3B3127"), hex_to_rgb("#4A3E32"), macro * 0.65 + clump * 0.35)
    col = lerp_rgb(col, hex_to_rgb("#584B3D"), np.clip((grain - 0.55) * 1.5, 0.0, 0.55))
    # Faint dampness variation
    moss_speck = np.clip((0.35 - macro) * 2.0, 0.0, 0.22) * clump
    col = lerp_rgb(col, hex_to_rgb("#3E4A36"), moss_speck)

    height = np.clip(macro * 0.35 + clump * 0.40 + grain * 0.25, 0.0, 1.0)
    rough = np.clip(0.86 + grain * 0.10 - np.clip((0.40 - macro) * 0.15, 0.0, 0.06), 0.85, 0.96)
    return save_variant("mv_damp_soil_1996", col, height, rough, normal_strength=3.2)


def make_tropical_grass(rng: np.random.Generator):
    macro = fbm(SIZE, [(4, 0.45), (8, 0.35), (16, 0.20)], rng)
    clump = fbm(SIZE, [(24, 0.40), (48, 0.35), (96, 0.25)], rng)
    blades = fbm(SIZE, [(64, 0.45), (128, 0.55)], rng)

    col = lerp_rgb(hex_to_rgb("#2D422C"), hex_to_rgb("#3B5439"), macro * 0.55 + clump * 0.45)
    col = lerp_rgb(col, hex_to_rgb("#4A6646"), np.clip((blades - 0.48) * 1.6, 0.0, 0.60))
    # Subtle earthy patch peeking through grass
    earth = np.clip((0.28 - macro) * 2.5, 0.0, 0.35)
    col = lerp_rgb(col, hex_to_rgb("#423A2E"), earth)

    height = np.clip(clump * 0.45 + blades * 0.40 + macro * 0.15, 0.0, 1.0)
    rough = np.clip(0.85 + (1.0 - blades) * 0.09, 0.84, 0.95)
    return save_variant("mv_tropical_grass_1996", col, height, rough, normal_strength=3.0)


def make_village_cobble(rng: np.random.Generator):
    f1, edge, cid = tileable_voronoi(SIZE, 9, rng, jitter=0.72)
    noise = fbm(SIZE, [(8, 0.45), (24, 0.35), (64, 0.20)], rng)
    stone_mask = np.clip((edge - 0.045) / 0.095, 0.0, 1.0)
    stone_dome = stone_mask * (1.0 - np.clip(f1 * 0.55, 0.0, 0.45))

    # Per-stone value variation
    stone_base = lerp_rgb(hex_to_rgb("#5E625D"), hex_to_rgb("#7B7E79"), cid * 0.72 + noise * 0.28)
    stone_base = lerp_rgb(stone_base, hex_to_rgb("#4E534E"), (1.0 - stone_mask) * 0.35)
    mortar = lerp_rgb(hex_to_rgb("#394037"), hex_to_rgb("#50584B"), noise)  # mossy crevice AO

    col = lerp_rgb(mortar, stone_base, stone_mask)
    height = np.clip(stone_dome * 0.78 + noise * 0.22, 0.0, 1.0)
    rough = np.clip(0.84 + (1.0 - stone_mask) * 0.10 + (noise - 0.5) * 0.06, 0.82, 0.96)
    return save_variant("mv_village_cobble_1996", col, height, rough, normal_strength=4.2)


def make_goa_sela_stone(rng: np.random.Generator):
    macro = fbm(SIZE, [(4, 0.45), (8, 0.30), (16, 0.25)], rng)
    detail = fbm(SIZE, [(24, 0.40), (64, 0.35), (128, 0.25)], rng)
    _, edge, _ = tileable_voronoi(SIZE, 6, rng, jitter=0.88)
    frac = np.clip(1.0 - edge / 0.065, 0.0, 1.0) ** 1.4

    # Slight vertical damp mineral streaks
    streak = fbm(SIZE, [(8, 0.6), (16, 0.4)], rng)
    wet_vein = np.clip((np.roll(streak, 3, axis=0) - 0.58) * 2.2, 0.0, 0.65)

    col = lerp_rgb(hex_to_rgb("#262A2F"), hex_to_rgb("#393E43"), macro * 0.65 + detail * 0.35)
    col = lerp_rgb(col, hex_to_rgb("#484E54"), wet_vein * 0.32)
    col = lerp_rgb(col, hex_to_rgb("#1C1F24"), frac * 0.75)

    height = np.clip(macro * 0.35 + detail * 0.40 - frac * 0.55, 0.0, 1.0)
    # Wet basalt roughness contrast (damp slick streaks vs rough dry rock)
    rough = np.clip(0.89 - wet_vein * 0.22 - np.clip((0.40 - macro) * 0.20, 0.0, 0.08) + frac * 0.06, 0.68, 0.92)
    return save_variant("mv_goa_sela_stone_1996", col, height, rough, normal_strength=4.0)


def make_weathered_concrete(rng: np.random.Generator):
    macro = fbm(SIZE, [(4, 0.45), (8, 0.30), (16, 0.25)], rng)
    fine = fbm(SIZE, [(32, 0.40), (64, 0.35), (128, 0.25)], rng)
    moss = np.clip((0.38 - macro) * 2.3, 0.0, 0.55) * np.clip(fine * 1.4, 0.0, 1.0)

    col = lerp_rgb(hex_to_rgb("#696C67"), hex_to_rgb("#8C8E89"), macro * 0.65 + fine * 0.35)
    col = lerp_rgb(col, hex_to_rgb("#545C4F"), moss * 0.65)

    height = np.clip(macro * 0.30 + fine * 0.55 + moss * 0.15, 0.0, 1.0)
    rough = np.clip(0.88 + (fine - 0.5) * 0.08 + moss * 0.05, 0.86, 0.97)
    return save_variant("mv_weathered_concrete_1996", col, height, rough, normal_strength=2.6)


def make_soft_light_cone():
    s = 256
    u = np.linspace(0.0, 1.0, s, dtype=np.float32)[None, :]  # width across cone
    v = np.linspace(0.0, 1.0, s, dtype=np.float32)[:, None]  # along beam (0=origin, 1=far)

    horiz = np.clip(np.sin(np.pi * u), 0.0, 1.0) ** 2.2
    # Smooth fade-in near bulb/lens (0..0.08) + gentle atmospheric decay to 0 at end
    v_in = np.clip(v / 0.08, 0.0, 1.0)
    v_in = v_in * v_in * (3.0 - 2.0 * v_in)
    v_out = np.clip(1.0 - (v - 0.08) / 0.92, 0.0, 1.0) ** 1.35
    alpha = np.clip(horiz * v_in * v_out, 0.0, 1.0)

    rgba = np.zeros((s, s, 4), dtype=np.uint8)
    rgba[..., 0] = 255
    rgba[..., 1] = 255
    rgba[..., 2] = 255
    rgba[..., 3] = (alpha * 255).astype(np.uint8)

    out_path = OUT_DIR / "soft_light_cone_1996.png"
    Image.fromarray(rgba, "RGBA").save(out_path)
    return out_path


def make_contact_sheet(variants: list[tuple[str, tuple[Path, Path, Path]]], cone_path: Path):
    tw = 256
    cols = 4
    rows = len(variants)
    sheet = Image.new("RGB", (tw * cols, tw * rows), (18, 22, 26))
    draw = ImageDraw.Draw(sheet)

    for r, (name, (cp, np_, rp)) in enumerate(variants):
        c_img = Image.open(cp).resize((tw, tw))
        n_img = Image.open(np_).resize((tw, tw))
        r_img = Image.open(rp).convert("RGB").resize((tw, tw))
        sheet.paste(c_img, (0, r * tw))
        sheet.paste(n_img, (tw, r * tw))
        sheet.paste(r_img, (tw * 2, r * tw))
        draw.rectangle([4, r * tw + 4, 240, r * tw + 24], fill=(10, 12, 14))
        draw.text((8, r * tw + 8), f"{name}", fill=(235, 232, 224))
        draw.text((tw + 8, r * tw + 8), "NORMAL", fill=(235, 232, 224))
        draw.text((tw * 2 + 8, r * tw + 8), "ROUGHNESS", fill=(235, 232, 224))

    # Show soft light cone alpha composited onto dark night-blue backdrop in column 4
    cone_rgba = Image.open(cone_path).resize((tw, tw))
    bg = Image.new("RGBA", (tw, tw), (14, 18, 26, 255))
    comp = Image.alpha_composite(bg, cone_rgba).convert("RGB")
    sheet.paste(comp, (tw * 3, 0))
    draw.text((tw * 3 + 8, 8), "SOFT_CONE_ALPHA", fill=(255, 224, 170))

    # Also show 2x2 tiled preview of asphalt & cobble in col 4 rows 1-2
    for row_idx, (_, (cp, _, _)) in ((1, variants[0]), (2, variants[3])):
        tile_src = Image.open(cp).resize((tw // 2, tw // 2))
        tile_img = Image.new("RGB", (tw, tw))
        for ty in range(2):
            for tx in range(2):
                tile_img.paste(tile_src, (tx * (tw // 2), ty * (tw // 2)))
        sheet.paste(tile_img, (tw * 3, row_idx * tw))
        draw.text((tw * 3 + 8, row_idx * tw + 8), "2x2 SEAM CHECK", fill=(255, 235, 190))

    out = OUT_DIR / "contact_sheet.png"
    sheet.save(out)
    return out


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(1996)

    variants = [
        ("mv_asphalt_cracked_1996", make_asphalt(rng)),
        ("mv_damp_soil_1996", make_damp_soil(rng)),
        ("mv_tropical_grass_1996", make_tropical_grass(rng)),
        ("mv_village_cobble_1996", make_village_cobble(rng)),
        ("mv_goa_sela_stone_1996", make_goa_sela_stone(rng)),
        ("mv_weathered_concrete_1996", make_weathered_concrete(rng)),
    ]
    cone_path = make_soft_light_cone()
    sheet_path = make_contact_sheet(variants, cone_path)
    print(f"Generated {len(variants)} PBR MaterialVariant sets + soft_light_cone_1996.png")
    print(f"Contact sheet: {sheet_path}")


if __name__ == "__main__":
    main()
