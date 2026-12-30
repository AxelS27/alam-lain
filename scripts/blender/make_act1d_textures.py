"""Desa Jagad Liya (1996) — Act 1D Authentic Hand-Crafted 2D Textures.

Generates 7 grounded, matte, zero-gore, zero-logo, moderation-safe 1996 PNG assets
in build/textures/act1d/:
  1. nisan_1951.png (512x640)              — Volcanic-andesite headstone face: "1951"
  2. nisan_1966.png (512x640)              — Volcanic-andesite headstone face: "1966" + cracks
  3. nisan_1981_r.png (512x640)            — Volcanic-andesite headstone face: "1981" / "R."
  4. papan_beringin_1996.png (768x512)     — Peeling dark-timber warning sign
  5. peta_desa_1996.png (1024x768)         — Aged 1996 hand-inked village administrative map
  6. sajadah_1996.png (512x768)            — Muted woven maroon-olive & cream-bone prayer mat
  7. jejak_sepatu_kecil_1996.png (512x512) — RGBA transparent child-sized muddy shoe prints

Lore/Moderation Rules:
  - ZERO gore, ZERO blood-like red splatters, ZERO third-party trademarks/logos.
  - ZERO cardinal compass words (utara/selatan/timur/barat, N/S/E/W, U/S/T/B).
  - ZERO "Ratna" / "Perjanjian Sela" / "Sedekah Batas" / secret cave/ritual leaks.
  - Deterministic seeded numpy + Pillow synthesis.

Run: python scripts/blender/make_act1d_textures.py
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "build" / "textures" / "act1d"
FONT_DIR = Path(r"C:\Windows\Fonts")
MAP_GRID_PATH = REPO_ROOT / "docs" / "map-grid.json"


# ---------------------------------------------------------------------------
# Font & Noise Helpers
# ---------------------------------------------------------------------------

def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for name in candidates:
        p = FONT_DIR / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def smooth_noise(h: int, w: int, scale: int, rng: np.random.Generator) -> np.ndarray:
    gh = max(2, h // scale + 2)
    gw = max(2, w // scale + 2)
    grid = rng.random((gh, gw), dtype=np.float32)
    img = Image.fromarray((grid * 255.0).astype(np.uint8), mode="L").resize(
        (w, h), resample=Image.Resampling.BICUBIC
    )
    return np.asarray(img, dtype=np.float32) / 255.0


def fbm_noise(h: int, w: int, scales: list[tuple[int, float]], rng: np.random.Generator) -> np.ndarray:
    acc = np.zeros((h, w), dtype=np.float32)
    wsum = 0.0
    for sc, wt in scales:
        acc += smooth_noise(h, w, sc, rng) * wt
        wsum += wt
    return np.clip(acc / max(1e-6, wsum), 0.0, 1.0)


def draw_polyline_crack(draw: ImageDraw.ImageDraw, pts: list[tuple[float, float]], width: float, fill: int):
    for a, b in zip(pts[:-1], pts[1:]):
        draw.line([a, b], fill=fill, width=max(1, int(round(width))))


def make_crack_pts(x0, y0, angle_deg, length, steps, rng, branch_jitter=8.5):
    pts = [(x0, y0)]
    x, y = x0, y0
    ang = math.radians(angle_deg)
    step_len = length / steps
    for _ in range(steps):
        ang += math.radians(float(rng.normal(0.0, branch_jitter)))
        x += math.cos(ang) * step_len
        y += math.sin(ang) * step_len
        pts.append((x, y))
    return pts


def draw_text_centered(draw: ImageDraw.ImageDraw, cx: float, cy: float, text: str, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - tw * 0.5 - bb[0], cy - th * 0.5 - bb[1]), text, font=font, fill=fill)


# ---------------------------------------------------------------------------
# 1–3. VOLCANIC-ANDESITE CARVED HEADSTONE FACES (512x640)
# ---------------------------------------------------------------------------

def _draw_javanese_border(w: int, h: int, pad: int = 34) -> Image.Image:
    """Create a recessed height-mask (0=flat, 255=carved groove) with Javanese arched floral border."""
    mask = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(mask)

    # Outer double rectangular carved line
    dr.rectangle([pad, pad, w - pad, h - pad], outline=210, width=5)
    dr.rectangle([pad + 12, pad + 12, w - pad - 12, h - pad - 12], outline=160, width=3)

    # Inner traditional arched panel frame (tapered shoulders curving into Javanese lotus apex)
    ix0, ix1 = pad + 30, w - pad - 30
    iy_bot = h - pad - 30
    iy_sh = pad + 172
    cx = w * 0.5
    arch_pts = [(ix0, iy_bot), (ix1, iy_bot), (ix1, iy_sh)]
    # Smooth shoulder-to-ogive arch points
    n = 28
    for i in range(1, n):
        t = i / n
        # Pointed Javanese gunungan-like gentle ogee arch
        ang = t * math.pi
        rx = (ix1 - ix0) * 0.5
        px = cx + math.cos(ang) * rx
        s = math.sin(ang)
        py = iy_sh - (s ** 0.78) * 112.0 - (s ** 4.0) * 18.0
        arch_pts.append((px, py))
    arch_pts.append((ix0, iy_sh))
    dr.polygon(arch_pts, outline=220, width=5)

    # Subtle parallel inner hairline arch
    inner_pts = []
    for px, py in arch_pts:
        dx = px - cx
        dy = py - (iy_bot * 0.52 + iy_sh * 0.48)
        inner_pts.append((px - np.sign(dx) * 9.0, py - np.sign(dy) * 9.0))
    dr.polygon(inner_pts, outline=130, width=2)

    # Corner carved Javanese sulur / lotus leaf medallions (top-left, top-right, bottom corners)
    for sx in (-1, 1):
        # Upper floral spandrel curls flanking the arch
        ox = cx + sx * 162
        oy = pad + 68
        dr.ellipse([ox - 20, oy - 20, ox + 20, oy + 20], outline=185, width=3)
        dr.ellipse([ox - 8, oy - 8, ox + 8, oy + 8], fill=140)
        for k in range(6):
            a = k * (math.pi / 3.0) + (0.2 if sx > 0 else -0.2)
            px = ox + math.cos(a) * 18
            py = oy + math.sin(a) * 18
            dr.ellipse([px - 6, py - 6, px + 6, py + 6], outline=150, width=2)
        # Curving vine tendril dropping along inner edge
        tendril = [
            (ox - sx * 10, oy + 22),
            (ox + sx * 6, oy + 52),
            (ox - sx * 2, oy + 84),
            (ox + sx * 14, oy + 108),
        ]
        dr.line(tendril, fill=150, width=3, joint="curve")
        dr.ellipse([tendril[-1][0] - 5, tendril[-1][1] - 5, tendril[-1][0] + 5, tendril[-1][1] + 5], fill=135)

        # Lower carved floral corner rosettes
        bx = cx + sx * 172
        by = h - pad - 56
        dr.arc([bx - 18, by - 18, bx + 18, by + 18], start=0, end=360, fill=155, width=3)
        dr.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=125)

    # Small carved lotus bud ornament above year text (under arch apex)
    ly = pad + 114
    dr.polygon([(cx, ly - 24), (cx + 12, ly - 4), (cx, ly + 10), (cx - 12, ly - 4)], outline=200, width=3)
    dr.polygon([(cx - 22, ly + 2), (cx - 8, ly - 8), (cx - 4, ly + 10)], outline=170, width=2)
    dr.polygon([(cx + 22, ly + 2), (cx + 8, ly - 8), (cx + 4, ly + 10)], outline=170, width=2)
    dr.line([(cx - 56, ly + 16), (cx + 56, ly + 16)], fill=155, width=2)

    return mask


def build_nisan_texture(filename: str, year_text: str, sub_text: str | None, seed: int, cracks: int, moss_level: float, crispness: float):
    w, h = 512, 640
    rng = np.random.default_rng(seed)

    # Dark volcanic andesite base matching makam_kit.py stone family (slightly darker carved wet slate-grey)
    macro = fbm_noise(h, w, [(128, 0.45), (48, 0.30), (18, 0.25)], rng)
    pitting = fbm_noise(h, w, [(10, 0.50), (4, 0.35), (2, 0.15)], rng)
    pores = (rng.random((h, w)) < 0.018).astype(np.float32)
    pores = np.asarray(Image.fromarray((pores * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), dtype=np.float32) / 255.0

    # Base volcanic grey-olive stone (#5A5E58 .. #7E827A)
    base_val = 96.0 + (macro - 0.5) * 34.0 + (pitting - 0.5) * 26.0 - pores * 28.0
    stone = np.zeros((h, w, 3), dtype=np.float32)
    stone[..., 0] = base_val * 0.99
    stone[..., 1] = base_val * 1.02
    stone[..., 2] = base_val * 0.96

    # Vertical rainwater streaks descending from top edge
    streak_x = smooth_noise(1, w, 12, rng)[0]
    streak_y = smooth_noise(h, w, 56, rng)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    top_fade = np.clip(1.0 - yy / (h * 0.72), 0.0, 1.0)
    streaks = np.clip((streak_x[None, :] * 0.6 + streak_y * 0.4 - 0.46) * 2.4, 0.0, 1.0) * top_fade
    stone[..., 0] -= streaks * 20.0
    stone[..., 1] -= streaks * 17.0
    stone[..., 2] -= streaks * 18.0

    # Build chiseled carving depth mask (floral border + year + optional "R.")
    border_mask = _draw_javanese_border(w, h, pad=30)
    text_mask = Image.new("L", (w, h), 0)
    td = ImageDraw.Draw(text_mask)
    font_year = load_font(["ANTQUAB.TTF", "georgiab.ttf", "timesbd.ttf"], 118)
    year_y = 308 if sub_text else 334
    draw_text_centered(td, w * 0.5, year_y, year_text, font_year, 255)

    # Traditional horizontal chisel dividers above/below year
    td.line([(132, 234), (w - 132, 234)], fill=185, width=3)
    if sub_text:
        td.line([(158, 378), (w - 158, 378)], fill=180, width=3)
        font_sub = load_font(["ANTQUAB.TTF", "georgiab.ttf", "timesbd.ttf"], 88)
        draw_text_centered(td, w * 0.5, 446, sub_text, font_sub, 255)
    else:
        td.line([(146, 408), (w - 146, 408)], fill=185, width=3)
        # Subtle traditional horizontal diamond flourish below year (no name!)
        cx = w * 0.5
        td.polygon([(cx, 434), (cx + 10, 444), (cx, 454), (cx - 10, 444)], fill=175)
        td.line([(cx - 46, 444), (cx - 18, 444)], fill=150, width=2)
        td.line([(cx + 18, 444), (cx + 46, 444)], fill=150, width=2)

    # Slightly erode borders of carved letters on older stones (still crisp & readable!)
    erode_r = 0.45 + (1.0 - crispness) * 1.15
    b_arr = np.asarray(border_mask.filter(ImageFilter.GaussianBlur(0.8)), dtype=np.float32) / 255.0
    t_arr = np.asarray(text_mask.filter(ImageFilter.GaussianBlur(erode_r * 0.7)), dtype=np.float32) / 255.0
    weather_erosion = fbm_noise(h, w, [(22, 0.55), (7, 0.45)], rng)
    t_arr = np.clip(t_arr * (0.86 + 0.24 * (1.0 - weather_erosion * (1.0 - crispness))), 0.0, 1.0)
    b_arr = np.clip(b_arr * (0.72 + 0.36 * weather_erosion), 0.0, 1.0)

    carve_depth = np.clip(np.maximum(t_arr, b_arr * 0.72), 0.0, 1.0)

    # Add hairline weathering cracks
    crack_img = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(crack_img)
    if cracks >= 1:
        # Diagonal crack from upper-right edge downward near border (never blotting out digits!)
        pts1 = make_crack_pts(w - 58, 76, 138, 225, 16, rng, branch_jitter=16.0)
        draw_polyline_crack(cd, pts1, 3.0, 220)
        draw_polyline_crack(cd, make_crack_pts(pts1[7][0], pts1[7][1], 188, 72, 6, rng, 18.0), 1.8, 175)
    if cracks >= 2:
        pts2 = make_crack_pts(64, h - 155, -24, 195, 14, rng, branch_jitter=14.0)
        draw_polyline_crack(cd, pts2, 2.8, 210)
        pts3 = make_crack_pts(150, 24, 82, 142, 12, rng, branch_jitter=15.0)
        draw_polyline_crack(cd, pts3, 2.4, 190)
        # Hairline faint fissure across upper margin of middle digits on 1966
        pts4 = make_crack_pts(210, 392, -32, 122, 10, rng, branch_jitter=12.0)
        draw_polyline_crack(cd, pts4, 1.6, 140)
    c_arr = np.asarray(crack_img.filter(ImageFilter.GaussianBlur(0.6)), dtype=np.float32) / 255.0

    # V-groove fake chisel bevel relief: shift depth slightly down-right to catch pale bevel highlight
    total_depth = np.clip(np.maximum(carve_depth, c_arr * 0.95), 0.0, 1.0)
    shifted_tl = np.roll(np.roll(total_depth, 2, axis=0), 2, axis=1)
    shifted_br = np.roll(np.roll(total_depth, -2, axis=0), -2, axis=1)
    bevel_shadow = np.clip(total_depth - shifted_tl * 0.3, 0.0, 1.0)
    bevel_hi = np.clip(shifted_br - total_depth, 0.0, 1.0)

    # Darken inside carved grooves + faint chalky lichen/pale stone dust rim on bottom-right bevel
    groove_col = np.array([28.0, 30.0, 28.0], dtype=np.float32)
    stone = stone * (1.0 - t_arr[..., None] * 0.80) + groove_col * (t_arr[..., None] * 0.80)
    stone = stone * (1.0 - b_arr[..., None] * 0.44) + groove_col * (b_arr[..., None] * 0.44)
    stone = stone * (1.0 - c_arr[..., None] * 0.72) + np.array([20.0, 22.0, 20.0]) * (c_arr[..., None] * 0.72)
    stone -= bevel_shadow[..., None] * 14.0
    # Very subtle carved lip catch-light so "1951 / 1966 / 1981 R." reads cleanly in dark dusk lighting
    stone += bevel_hi[..., None] * (22.0 + 18.0 * crispness)
    # Faint aged bone/mineral lime inside digits for readability at distance (not pure white, grounded!)
    lime_alpha = np.clip(t_arr * (0.28 + 0.14 * crispness), 0.0, 0.48)
    lime_edge = np.clip(np.abs(np.roll(t_arr, 1, axis=0) - t_arr) + np.abs(np.roll(t_arr, 1, axis=1) - t_arr), 0.0, 1.0)
    stone += lime_edge[..., None] * (38.0 + 22.0 * crispness)
    # Keep letter interiors crisp dark soot/wet stone so contrast stays unmistakably high
    stone = stone * (1.0 - (lime_alpha * 0.0)[..., None])

    # Damp green-olive moss climbing organically in irregular feathered clumps (NO straight horizontal cutoff!)
    moss_macro = fbm_noise(h, w, [(96, 0.50), (34, 0.35), (12, 0.15)], rng)
    moss_detail = fbm_noise(h, w, [(16, 0.60), (5, 0.40)], rng)
    # Curved base profile so moss creeps higher along damp corners than center
    edge_climb = np.clip((np.abs(xx / w - 0.5) * 2.0) ** 1.6, 0.0, 1.0) * 0.22
    base_y = 0.88 - moss_level * 0.18 - edge_climb + (moss_macro - 0.5) * 0.36
    height_fac = np.clip((yy / h - base_y) / 0.22, 0.0, 1.0)
    corner_fac = np.clip((np.abs(xx / w - 0.5) * 2.0 - 0.58) * 1.4, 0.0, 1.0) * np.clip(1.0 - yy / h, 0.0, 1.0) * 0.38
    moss_mask = np.clip((height_fac * (0.55 + 0.72 * moss_detail) + corner_fac * moss_macro - 0.18) * 1.35, 0.0, 0.74)
    # Strongly protect carved numbers & "R." so every inscription reads crisply under flashlight!
    text_protect = np.clip(1.0 - np.asarray(text_mask.filter(ImageFilter.GaussianBlur(18.0)), dtype=np.float32) / 255.0 * 0.90, 0.08, 1.0)
    moss_mask *= text_protect
    moss_col = np.array([58.0, 72.0, 46.0], dtype=np.float32)
    stone = stone * (1.0 - moss_mask[..., None]) + moss_col * moss_mask[..., None]

    # Subtle grey-olive lichen crust speckles near perimeter/top only (no confetti!)
    lich_n = fbm_noise(h, w, [(22, 0.65), (7, 0.35)], rng)
    lich_ring = np.clip(np.abs(xx / w - 0.5) * 1.8 + np.clip(0.35 - yy / h, 0.0, 0.5), 0.0, 1.0)
    lich_mask = np.clip((lich_n - 0.74) * 3.2, 0.0, 0.32) * text_protect * lich_ring
    stone = stone * (1.0 - lich_mask[..., None]) + np.array([132.0, 140.0, 120.0]) * lich_mask[..., None]

    # Subtle edge darkening bevel so the plaque seats naturally inside the 3D stone headstone recess
    ex = np.minimum(xx, w - 1 - xx) / 28.0
    ey = np.minimum(yy, h - 1 - yy) / 28.0
    edge_ao = np.clip(np.minimum(ex, ey), 0.0, 1.0)
    stone *= (0.72 + 0.28 * edge_ao[..., None])

    out_path = OUT_DIR / filename
    Image.fromarray(np.clip(stone, 0, 255).astype(np.uint8), mode="RGB").save(out_path)
    return out_path


# ---------------------------------------------------------------------------
# 4. PAPAN PERINGATAN BERINGIN (768x512 — Peeling Aged Dark-Timber Sign)
# ---------------------------------------------------------------------------

def build_papan_beringin():
    w, h = 768, 512
    rng = np.random.default_rng(199614)

    # 4 horizontal weathered dark-teak planks (elongated authentic fibrous wood grain along X)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    grain_fibers_raw = smooth_noise(h, max(4, w // 14), 3, rng)
    grain_fibers = np.asarray(
        Image.fromarray((grain_fibers_raw * 255).astype(np.uint8)).resize((w, h), Image.Resampling.BICUBIC),
        dtype=np.float32,
    ) / 255.0
    grain_broad_raw = smooth_noise(h, max(4, w // 8), 9, rng)
    grain_broad = np.asarray(
        Image.fromarray((grain_broad_raw * 255).astype(np.uint8)).resize((w, h), Image.Resampling.BICUBIC),
        dtype=np.float32,
    ) / 255.0
    fine_grit = fbm_noise(h, w, [(18, 0.55), (5, 0.45)], rng)
    plank_h = h / 4.0
    plank_idx = np.clip((yy // plank_h).astype(np.int32), 0, 3)

    plank_shifts = np.array([+5.0, -5.0, +3.0, -6.0], dtype=np.float32)[plank_idx]
    grain_mix = (grain_fibers - 0.5) * 24.0 + (grain_broad - 0.5) * 18.0 + (fine_grit - 0.5) * 10.0
    base_r = 80.0 + plank_shifts + grain_mix * 0.95
    base_g = 62.0 + plank_shifts * 0.8 + grain_mix * 0.78
    base_b = 46.0 + plank_shifts * 0.6 + grain_mix * 0.58
    wood = np.stack([base_r, base_g, base_b], axis=-1)

    # Plank seams (subtle dark horizontal grooves + light edge chamfer)
    for py in (128, 256, 384):
        seam = np.exp(-((yy - py) ** 2) / 5.5)
        wood *= (1.0 - seam[..., None] * 0.72)
        lip = np.exp(-((yy - (py + 4.5)) ** 2) / 2.2)
        wood += lip[..., None] * 8.0

    # Weathered dark border trim wash (painted frame border fading off edges)
    border_img = Image.new("L", (w, h), 0)
    bd = ImageDraw.Draw(border_img)
    bd.rectangle([22, 20, w - 22, h - 20], outline=215, width=7)
    bd.rectangle([36, 34, w - 36, h - 34], outline=130, width=3)
    # Subtle warning divider bar between header and lower two lines (clear of bolt columns!)
    bd.line([(106, 194), (w - 106, 194)], fill=200, width=6)
    bd.line([(136, 208), (w - 136, 208)], fill=125, width=2)

    # Faded ochre-red terracotta paint for header "BATAS DESA" (strictly clay/oxide, zero blood red!)
    header_mask = Image.new("L", (w, h), 0)
    hd = ImageDraw.Draw(header_mask)
    font_h = load_font(["bahnschrift.ttf", "ROCKB.TTF", "arialbd.ttf"], 90)
    draw_text_centered(hd, w * 0.5, 114, "BATAS DESA", font_h, 255)

    # Faded bone-cream paint for warning lines
    body_mask = Image.new("L", (w, h), 0)
    td = ImageDraw.Draw(body_mask)
    font_b1 = load_font(["bahnschrift.ttf", "arialbd.ttf"], 60)
    font_b2 = load_font(["bahnschrift.ttf", "arialbd.ttf"], 66)
    draw_text_centered(td, w * 0.5, 290, "DILARANG MELINTAS", font_b1, 255)
    draw_text_centered(td, w * 0.5, 386, "LEWAT JAM 18.00", font_b2, 255)

    # Slight organic brush-edge roughness + directional peeling paint along wood grain!
    peel_macro = fbm_noise(h, w, [(44, 0.50), (14, 0.30), (5, 0.20)], rng)
    peel_h = smooth_noise(h, max(4, w // 3), 6, rng)
    peel_h = np.asarray(Image.fromarray((peel_h * 255).astype(np.uint8)).resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    paint_keep = np.clip((peel_macro * 0.56 + peel_h * 0.44 - 0.14) * 2.2, 0.34, 1.0)
    # Extra edge flaking near outer borders
    edge_dist = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    edge_flake = np.clip((edge_dist - 12.0) / 48.0, 0.38, 1.0)
    flake_mask = paint_keep * (0.66 + 0.34 * edge_flake)

    h_arr = (np.asarray(header_mask.filter(ImageFilter.GaussianBlur(0.5)), dtype=np.float32) / 255.0) * flake_mask
    b_arr = (np.asarray(body_mask.filter(ImageFilter.GaussianBlur(0.45)), dtype=np.float32) / 255.0) * flake_mask
    fr_arr = (np.asarray(border_img.filter(ImageFilter.GaussianBlur(0.7)), dtype=np.float32) / 255.0) * np.clip(paint_keep * 0.85, 0.18, 0.85)

    # Muted bone border, worn terracotta-ochre header, bone-cream warning text
    ochre_red = np.array([196.0, 108.0, 78.0], dtype=np.float32)   # clearly legible weathered oxide terracotta
    bone = np.array([224.0, 212.0, 184.0], dtype=np.float32)        # aged chalky bone
    wood = wood * (1.0 - fr_arr[..., None] * 0.66) + bone * (fr_arr[..., None] * 0.66)
    wood = wood * (1.0 - h_arr[..., None] * 0.92) + ochre_red * (h_arr[..., None] * 0.92)
    wood = wood * (1.0 - b_arr[..., None] * 0.92) + bone * (b_arr[..., None] * 0.92)

    # Rusted bolt/nail heads tucked cleanly near outer margins (away from lettering!)
    for bx in (64, w - 64):
        for by in (64, 192, 320, 448):
            d = np.sqrt((xx - bx) ** 2 + (yy - by) ** 2)
            drip = np.exp(-((xx - bx) ** 2) / 22.0) * np.clip((yy - by) / 52.0, 0.0, 1.0) * np.clip(1.0 - (yy - by) / 78.0, 0.0, 1.0)
            wood = wood * (1.0 - drip[..., None] * 0.34) + np.array([56.0, 36.0, 24.0]) * (drip[..., None] * 0.34)
            head = np.clip((7.5 - d) * 0.9, 0.0, 1.0)
            wood = wood * (1.0 - head[..., None]) + np.array([50.0, 36.0, 28.0]) * head[..., None]

    # Damp green moss creeping along lower plank and top edge
    moss_n = fbm_noise(h, w, [(40, 0.5), (14, 0.5)], rng)
    low_band = np.clip((yy / h - 0.72) * 3.0, 0.0, 1.0)
    top_band = np.clip((0.12 - yy / h) * 5.0, 0.0, 1.0) * 0.55
    moss_m = np.clip((moss_n + low_band * 0.85 + top_band - 0.92) * 2.1, 0.0, 0.62)
    wood = wood * (1.0 - moss_m[..., None]) + np.array([58.0, 74.0, 46.0]) * moss_m[..., None]

    out_path = OUT_DIR / "papan_beringin_1996.png"
    Image.fromarray(np.clip(wood, 0, 255).astype(np.uint8), mode="RGB").save(out_path)
    return out_path


# ---------------------------------------------------------------------------
# 5. PETA DESA JAGAD LIYA · 1996 (1024x768 — Hand-Inked Administrative Map)
# ---------------------------------------------------------------------------

def _draw_ink_label(draw: ImageDraw.ImageDraw, pos: tuple[float, float], text: str, font, ink=(36, 28, 22), halo=(216, 204, 174), anchor="mm"):
    x, y = pos
    for ox, oy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)]:
        draw.text((x + ox, y + oy), text, font=font, fill=halo, anchor=anchor)
    draw.text((x, y), text, font=font, fill=ink, anchor=anchor)


def build_peta_desa():
    w, h = 1024, 768
    rng = np.random.default_rng(199605)

    # Load actual coordinates from docs/map-grid.json for authentic layout match
    map_data = json.loads(MAP_GRID_PATH.read_text(encoding="utf-8"))

    # Aged yellowed drafting paper base
    macro = fbm_noise(h, w, [(128, 0.50), (42, 0.30), (10, 0.20)], rng)
    micro = rng.normal(0.0, 2.2, (h, w)).astype(np.float32)
    paper = np.zeros((h, w, 3), dtype=np.float32)
    paper[..., 0] = 222.0 + (macro - 0.5) * 24.0 + micro
    paper[..., 1] = 209.0 + (macro - 0.5) * 22.0 + micro
    paper[..., 2] = 179.0 + (macro - 0.5) * 26.0 + micro

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Soft corner darkening / moisture age vignette
    nx = (xx / w - 0.5) * 2.0
    ny = (yy / h - 0.5) * 2.0
    edge = np.clip((nx * nx * 0.72 + ny * ny * 0.85) * 0.42, 0.0, 0.45)
    paper[..., 0] -= edge * 36.0
    paper[..., 1] -= edge * 42.0
    paper[..., 2] -= edge * 48.0

    # Faint quarter-fold paper creases
    vc = np.exp(-((xx - w * 0.50) ** 2) / 14.0) * 18.0
    hc = np.exp(-((yy - h * 0.52) ** 2) / 14.0) * 16.0
    vh = np.exp(-((xx - w * 0.50 - 3.0) ** 2) / 9.0) * 8.0
    paper -= (vc + hc)[..., None]
    paper += vh[..., None]

    # Subtle tea/water ring stain near bottom-right corner
    rd = np.sqrt((xx - 865.0) ** 2 + (yy - 650.0) ** 2)
    ring = np.exp(-((rd - 54.0) ** 2) / 18.0) * 0.14
    paper[..., 0] -= ring * 45.0
    paper[..., 1] -= ring * 62.0
    paper[..., 2] -= ring * 82.0

    img = Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8), mode="RGB")
    dr = ImageDraw.Draw(img, "RGBA")

    ink = (42, 34, 26, 255)
    ink_soft = (76, 62, 48, 220)
    grid_line = (128, 114, 92, 44)
    halo = (218, 206, 178, 235)

    # Map viewport coordinate mapping: world X [1085, 2140] -> px [60, 964], world Z [-460, 380] -> py [104, 718]
    def wp(wx: float, wz: float) -> tuple[float, float]:
        px = 60.0 + (wx - 1085.0) / (2140.0 - 1085.0) * 904.0
        py = 104.0 + (wz - (-460.0)) / (380.0 - (-460.0)) * 614.0
        return (px, py)

    # 1) Subtle administrative survey grid lines inside map frame
    for gx in range(1140, 2100, 120):
        p0, p1 = wp(gx, -460), wp(gx, 380)
        dr.line([p0, p1], fill=grid_line, width=1)
    for gz in range(-420, 380, 100):
        p0, p1 = wp(1085, gz), wp(2140, gz)
        dr.line([p0, p1], fill=grid_line, width=1)

    # 2) Green-olive watercolor wash zones: Hutan Beringin (top) & Sawah (bottom)
    # Sawah terraced rice fields (across bottom Z >= 210, X in [1310..1950])
    sawah_poly = [wp(1310, 215), wp(1945, 205), wp(1940, 365), wp(1300, 365)]
    dr.polygon(sawah_poly, fill=(166, 176, 124, 120), outline=(92, 104, 68, 170))
    # Subtle paddy hatching stripes & terrace dividers
    for sx in range(1320, 1940, 48):
        p0, p1 = wp(sx, 214), wp(sx - 8, 362)
        dr.line([p0, p1], fill=(104, 114, 72, 110), width=1)
    for sz in (252, 290, 326):
        p0, p1 = wp(1310, sz), wp(1940, sz - 4)
        dr.line([p0, p1], fill=(104, 114, 72, 110), width=1)

    # Hutan Beringin woodland wash (gentle muted sage-olive canopy zone)
    hutan_poly = [wp(1100, -455), wp(1965, -455), wp(1955, -240), wp(1780, -225), wp(1560, -220), wp(1340, -238), wp(1100, -225)]
    dr.polygon(hutan_poly, fill=(134, 146, 114, 96))
    # Hand-drawn small round canopy clusters representing trees around Hutan Beringin & riverbanks
    tree_rng = np.random.default_rng(7711)
    for _ in range(88):
        tx = float(tree_rng.uniform(1120, 1940))
        tz = float(tree_rng.uniform(-440, -235))
        # Keep Makam clearing open!
        if 1585 < tx < 1760 and -450 < tz < -350:
            continue
        cx, cy = wp(tx, tz)
        r = float(tree_rng.uniform(9, 17))
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(116, 130, 96, 110), outline=(72, 84, 58, 130), width=1)
    # East riverbank tree fringe beyond Sungai
    for tz in range(-420, 340, 42):
        cx, cy = wp(float(tree_rng.uniform(2035, 2115)), float(tz))
        r = float(tree_rng.uniform(10, 16))
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(118, 132, 98, 95), outline=(72, 84, 58, 120), width=1)
    # Prominent Beringin tree symbol at L03_OldBanyan [1595, -215]
    bx, by = wp(1595, -215)
    dr.ellipse([bx - 21, by - 21, bx + 21, by + 21], fill=(96, 114, 78, 185), outline=(48, 58, 38, 220), width=2)
    dr.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=(74, 88, 58, 200))

    # 3) Makam walled graveyard enclosure [1670, -415] (clean stone rectangle + small grave marks!)
    mx0, my0 = wp(1600, -445)
    mx1, my1 = wp(1742, -370)
    dr.rectangle([mx0, my0, mx1, my1], fill=(184, 176, 152, 185), outline=(66, 56, 46, 235), width=2)
    for gx in range(1620, 1732, 24):
        for gz in (-428, -396):
            px, py = wp(gx, gz)
            dr.rectangle([px - 4, py - 7, px + 4, py + 7], fill=(104, 96, 86, 210), outline=(58, 50, 42, 210), width=1)

    # 4) Winding Sungai river curving naturally down X ~ 1950–2000
    river_pts = [
        wp(1955, -455), wp(1962, -350), wp(1945, -230), wp(1972, -135),
        wp(1992, -24),  wp(1968, 70),   wp(1940, 155),  wp(1972, 255),
        wp(1998, 375),
    ]
    dr.line(river_pts, fill=(116, 138, 150, 195), width=26, joint="curve")
    dr.line(river_pts, fill=(76, 98, 112, 215), width=2, joint="curve")
    dr.line([(p[0] - 12, p[1]) for p in river_pts], fill=(78, 92, 96, 160), width=1, joint="curve")
    dr.line([(p[0] + 12, p[1]) for p in river_pts], fill=(78, 92, 96, 160), width=1, joint="curve")

    # 5) Roads: Jalan Utama (curved asphalt road) + village side lanes + footpath to Makam
    main_road = [
        wp(1088, -24), wp(1210, -24), wp(1355, -18), wp(1485, -10),
        wp(1615, 6),   wp(1740, -6),  wp(1875, -18), wp(1992, -24),
        wp(2125, -12),
    ]
    dr.line(main_road, fill=(72, 62, 52, 220), width=16, joint="curve")
    dr.line(main_road, fill=(198, 184, 156, 230), width=11, joint="curve")
    # Dashed centerline along Jalan Utama
    for a, b in zip(main_road[:-1], main_road[1:]):
        dist = math.hypot(b[0] - a[0], b[1] - a[1])
        steps = max(2, int(dist / 16))
        for i in range(0, steps, 2):
            t0, t1 = i / steps, min(1.0, (i + 1) / steps)
            dr.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                     (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=(96, 82, 66, 150), width=1)

    # Secondary dirt village lanes connecting SD, Beringin, Makam, Warung, Musholla, Family House & Sawah
    lanes = [
        [wp(1485, -10), wp(1475, -92), wp(1435, -168)],
        [wp(1615, 6), wp(1605, -120), wp(1595, -215), wp(1635, -310), wp(1670, -370)],
        [wp(1740, -6), wp(1760, 62), wp(1735, 165), wp(1725, 255)],
        [wp(1430, 28), wp(1425, 125), wp(1400, 185), wp(1470, 295)],
        [wp(1475, -92), wp(1335, -92), wp(1265, -82)],
        [wp(1615, 6), wp(1705, -68), wp(1820, -82)],
        [wp(1845, 135), wp(1900, 240), wp(1972, 255)],
    ]
    for lane in lanes:
        dr.line(lane, fill=(104, 88, 68, 170), width=6, joint="curve")
        dr.line(lane, fill=(214, 200, 170, 210), width=3, joint="curve")

    # Village Square plaza rectangle in front of Pendopo [1615, 12]
    sq0, sq1 = wp(1568, -14), wp(1662, 34)
    dr.rectangle([sq0, sq1], fill=(198, 186, 158, 180), outline=(92, 78, 60, 160), width=1)

    # 6) Bridges: Jembatan Beton [1992, -24] & simple bamboo footbridge mark [1972, 255]
    jb0, jb1 = wp(1966, -42), wp(2018, -6)
    dr.rectangle([jb0, jb1], fill=(168, 160, 144, 255), outline=(44, 36, 28, 255), width=2)
    dr.line([wp(1966, -42), wp(2018, -42)], fill=ink, width=3)
    dr.line([wp(1966, -6), wp(2018, -6)], fill=ink, width=3)
    # Small crossing dashes for footbridge (unlabeled or subtle)
    dr.rectangle([wp(1952, 248), wp(1992, 262)], fill=(154, 132, 98, 235), outline=(58, 46, 34, 220), width=1)

    # 7) All village buildings plotted straight from map-grid.json (authentic scale!)
    key_ids = {
        "B02_Pendopo":     (146, 98, 72, 235),
        "B16_BalaiDesa":   (146, 98, 72, 235),
        "B04_WarungBuSari": (146, 98, 72, 235),
        "B05_PosRonda":    (128, 86, 62, 235),
        "B21_PosRondaTimur": (128, 86, 62, 235),
        "B03_Musholla":    (102, 128, 96, 235),
        "B15_SDDesa":      (148, 114, 78, 235),
    }
    for b in map_data["buildings"]:
        bid = b["id"]
        bx, bz = b["worldPos"]
        sw, sd = b["sizeStuds"]
        ang = math.radians(b.get("rotDeg", 0.0))
        fill_col = key_ids.get(bid, (158, 144, 122, 200))
        # Subtle rotated rectangle footprint
        hw_w, hd_w = sw * 0.42, sd * 0.42
        ca, sa = math.cos(ang), math.sin(ang)
        corners = []
        for cx, cz in [(-hw_w, -hd_w), (hw_w, -hd_w), (hw_w, hd_w), (-hw_w, hd_w)]:
            rx = bx + cx * ca - cz * sa
            rz = bz + cx * sa + cz * ca
            corners.append(wp(rx, rz))
        dr.polygon(corners, fill=fill_col, outline=(52, 42, 32, 225))
        # Subtle crosshatch roof ridge line for public/key buildings
        if bid in key_ids:
            dr.line([(corners[0][0] + corners[3][0]) * 0.5, (corners[0][1] + corners[3][1]) * 0.5,
                     (corners[1][0] + corners[2][0]) * 0.5, (corners[1][1] + corners[2][1]) * 0.5],
                    fill=(52, 42, 32, 180), width=1)

    # 8) Clean double drafting border & title header banner
    dr.rectangle([26, 24, w - 26, h - 24], outline=ink, width=4)
    dr.rectangle([36, 34, w - 36, h - 34], outline=ink_soft, width=2)
    # Header bar
    dr.rectangle([42, 40, w - 42, 96], fill=(214, 202, 174, 220), outline=ink_soft, width=1)
    dr.line([(42, 96), (w - 42, 96)], fill=ink, width=2)

    font_title = load_font(["georgia.ttf", "timesbd.ttf"], 34)
    draw_text_centered(dr, w * 0.5, 68, "PETA DESA JAGAD LIYA · 1996", font_title, ink)

    # 9) Legend Box (bottom-left empty margin — zero cardinal compass rose!)
    lx0, ly0, lx1, ly1 = 54, 540, 266, 714
    dr.rectangle([lx0, ly0, lx1, ly1], fill=(224, 214, 188, 232), outline=ink, width=2)
    dr.rectangle([lx0 + 4, ly0 + 4, lx1 - 4, ly1 - 4], outline=ink_soft, width=1)
    font_leg_h = load_font(["georgiab.ttf", "timesbd.ttf"], 15)
    font_leg = load_font(["georgia.ttf", "arial.ttf"], 14)
    dr.text((lx0 + 16, ly0 + 14), "KETERANGAN", font=font_leg_h, fill=ink)
    dr.line([(lx0 + 14, ly0 + 35), (lx1 - 14, ly0 + 35)], fill=ink_soft, width=1)

    rows = [
        ("road",   "Jalan Utama"),
        ("bldg",   "Bangunan / Fasilitas"),
        ("river",  "Sungai"),
        ("sawah",  "Lahan Sawah"),
        ("tree",   "Pepohonan"),
        ("grave",  "Area Makam"),
    ]
    for idx, (kind, label) in enumerate(rows):
        ry = ly0 + 50 + idx * 20
        sx, sy = lx0 + 26, ry
        if kind == "road":
            dr.line([(sx - 12, sy), (sx + 12, sy)], fill=(72, 62, 52, 230), width=5)
            dr.line([(sx - 12, sy), (sx + 12, sy)], fill=(200, 188, 160, 255), width=2)
        elif kind == "bldg":
            dr.rectangle([sx - 8, sy - 5, sx + 8, sy + 5], fill=(146, 98, 72, 235), outline=ink, width=1)
        elif kind == "river":
            dr.line([(sx - 12, sy), (sx + 12, sy)], fill=(116, 138, 150, 220), width=6)
        elif kind == "sawah":
            dr.rectangle([sx - 10, sy - 5, sx + 10, sy + 5], fill=(166, 176, 124, 180), outline=(92, 104, 68, 220), width=1)
        elif kind == "tree":
            dr.ellipse([sx - 7, sy - 7, sx + 7, sy + 7], fill=(108, 124, 88, 190), outline=(56, 68, 44, 210), width=1)
        elif kind == "grave":
            dr.rectangle([sx - 9, sy - 5, sx + 9, sy + 5], fill=(184, 176, 152, 220), outline=ink, width=1)
            dr.rectangle([sx - 2, sy - 3, sx + 2, sy + 3], fill=(92, 84, 72, 220))
        dr.text((sx + 20, sy), label, font=font_leg, fill=ink, anchor="lm")

    # Small administrative office scale stamp bottom-right (NO compass letters!)
    dr.rectangle([796, 654, 968, 716], fill=(224, 214, 188, 232), outline=ink_soft, width=1)
    font_sm = load_font(["georgia.ttf", "arial.ttf"], 13)
    dr.text((882, 670), "ARSIP DESA · 1996", font=font_sm, fill=ink, anchor="mm")
    dr.line([(822, 686), (942, 686)], fill=ink, width=2)
    for tx in (822, 862, 902, 942):
        dr.line([(tx, 681), (tx, 691)], fill=ink, width=2)
    dr.text((882, 704), "SKALA 1 : 2000", font=load_font(["arial.ttf"], 10), fill=ink_soft, anchor="mm")

    # 10) Clear, non-overlapping hand-inked geographic labels (strictly matching requested list!)
    font_lbl = load_font(["georgiab.ttf", "arialbd.ttf"], 16)
    font_lbl_lg = load_font(["georgiab.ttf", "arialbd.ttf"], 18)
    labels = [
        (wp(1258, 12),    "Jalan Utama",    font_lbl),
        (wp(1605, -24),   "Pendopo",        font_lbl),
        (wp(1715, -108),  "Balai Desa",     font_lbl),
        (wp(1386, 62),    "Warung",         font_lbl),
        (wp(1498, -118),  "Pos Ronda",      font_lbl),
        (wp(1778, 104),   "Musholla",       font_lbl),
        (wp(1435, -206),  "SD",             font_lbl_lg),
        (wp(1600, 290),   "Sawah",          font_lbl_lg),
        (wp(1950, 145),   "Sungai",         font_lbl),
        (wp(2014, -70),   "Jembatan Beton", font_lbl),
        (wp(1595, -274),  "Hutan Beringin", font_lbl_lg),
        (wp(1672, -346),  "Makam",          font_lbl_lg),
    ]
    for (lx, ly), text, fnt in labels:
        _draw_ink_label(dr, (lx, ly), text, fnt, ink=ink[:3] + (255,), halo=halo, anchor="mm")

    # Soft final ink-bleed / aging pass
    out = np.asarray(img, dtype=np.float32)
    speck = rng.normal(0.0, 1.4, (h, w, 1)).astype(np.float32)
    out = np.clip(out + speck, 0, 255).astype(np.uint8)
    out_path = OUT_DIR / "peta_desa_1996.png"
    Image.fromarray(out, mode="RGB").save(out_path)
    return out_path


# ---------------------------------------------------------------------------
# 6. SAJADAH 1996 (512x768 — Muted Woven Maroon-Olive & Cream Prayer Mat)
# ---------------------------------------------------------------------------

def build_sajadah():
    w, h = 512, 768
    rng = np.random.default_rng(199606)

    # Palette (matte, understated, grounded rural Javanese 1996 cotton weave)
    maroon = (96, 52, 48)
    maroon_dk = (72, 38, 36)
    olive = (74, 86, 62)
    olive_dk = (56, 66, 46)
    cream = (206, 194, 166)
    ochre = (138, 114, 74)

    img = Image.new("RGB", (w, h), maroon)
    dr = ImageDraw.Draw(img)

    # Subtle woven top/bottom end hem bands (where fringe connects on 3D mesh)
    dr.rectangle([0, 0, w, 24], fill=cream)
    dr.rectangle([0, h - 24, w, h], fill=cream)
    for x in range(0, w, 16):
        dr.rectangle([x, 4, x + 8, 20], fill=maroon_dk)
        dr.rectangle([x, h - 20, x + 8, h - 4], fill=maroon_dk)

    # Outer olive framing band
    dr.rectangle([16, 36, w - 16, h - 36], fill=olive)
    # Cream hairline borders
    dr.rectangle([24, 44, w - 24, h - 44], outline=cream, width=4)
    dr.rectangle([68, 88, w - 68, h - 88], outline=cream, width=4)

    # Traditional geometric diamond border motif around all 4 sides
    def diamond(cx, cy, rx, ry, col_out, col_in):
        dr.polygon([(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)], fill=col_out)
        dr.polygon([(cx, cy - ry * 0.45), (cx + rx * 0.45, cy), (cx, cy + ry * 0.45), (cx - rx * 0.45, cy)], fill=col_in)

    # Top & bottom diamond rows
    for cx in range(46, w - 40, 38):
        diamond(cx, 66, 13, 12, cream, maroon)
        diamond(cx, h - 66, 13, 12, cream, maroon)
    # Left & right diamond columns
    for cy in range(106, h - 98, 40):
        diamond(46, cy, 12, 13, cream, maroon)
        diamond(w - 46, cy, 12, 13, cream, maroon)

    # Inner cream-ochre pinstripe framing mihrab sanctuary
    dr.rectangle([76, 96, w - 76, h - 96], fill=maroon_dk)
    dr.rectangle([86, 106, w - 86, h - 106], outline=ochre, width=3)

    # Traditional arched Mihrab dome opening (pointing toward top = V=1 / -Z? Wait: top of mat!)
    cx = w * 0.5
    arch_y_base = h - 134
    col_l, col_r = 128, w - 128
    arch_spring_y = 330
    apex_y = 148

    # Construct symmetrical pointed Islamic mihrab arch polygon
    arch_pts = [(col_l, arch_y_base), (col_r, arch_y_base), (col_r, arch_spring_y)]
    n = 36
    for i in range(1, n):
        t = i / n
        if t <= 0.5:
            u = t / 0.5
            px = col_r - (col_r - cx) * (u ** 0.78)
            py = arch_spring_y - (arch_spring_y - apex_y) * math.sin(u * math.pi * 0.5) ** 0.85
        else:
            u = (t - 0.5) / 0.5
            px = cx - (cx - col_l) * (1.0 - (1.0 - u) ** 0.78)
            py = apex_y + (arch_spring_y - apex_y) * (1.0 - math.cos(u * math.pi * 0.5) ** 0.85)
        arch_pts.append((px, py))
    arch_pts.append((col_l, arch_spring_y))

    # Spandrel cream-olive woven corner panels outside the arch
    dr.rectangle([98, 118, w - 98, arch_spring_y], fill=olive_dk)
    # Subtle woven corner floral medallions in upper spandrels
    for sx in (-1, 1):
        mx = cx + sx * 124
        my = 162
        diamond(mx, my, 24, 24, ochre, maroon)
        diamond(mx, my, 10, 10, cream, olive_dk)

    # Fill mihrab arch interior with warm cream-bone woven field & muted maroon inner border!
    dr.polygon(arch_pts, fill=cream, outline=ochre, width=5)
    inner_arch = []
    for px, py in arch_pts:
        dx = px - cx
        dy = py - 420.0
        scale = 0.88 if py < arch_spring_y else 0.91
        inner_arch.append((cx + dx * scale, 420.0 + dy * 0.93))
    dr.polygon(inner_arch, fill=maroon, outline=cream, width=3)

    # Twin woven pillar columns flanking the arch
    for px in (col_l - 8, col_r + 8):
        dr.rectangle([px - 10, arch_spring_y - 4, px + 10, arch_y_base], fill=olive, outline=cream, width=2)
        dr.rectangle([px - 16, arch_spring_y - 12, px + 16, arch_spring_y], fill=ochre, outline=cream, width=2)
        dr.rectangle([px - 16, arch_y_base - 14, px + 16, arch_y_base], fill=ochre, outline=cream, width=2)

    # Understated geometric woven hanging lamp motif inside the upper mihrab arch
    dr.line([(cx, apex_y + 38), (cx, 272)], fill=cream, width=3)
    dr.polygon([(cx, 270), (cx + 16, 294), (cx + 10, 322), (cx - 10, 322), (cx - 16, 294)], fill=ochre, outline=cream, width=2)
    diamond(cx, 298, 6, 8, cream, olive_dk)

    # Subtle geometric lower woven floor medallion & horizontal prayer trim bars
    diamond(cx, 505, 48, 64, olive, ochre)
    diamond(cx, 505, 28, 38, cream, maroon_dk)
    diamond(cx, 505, 10, 14, olive, cream)
    for by in (h - 122, h - 110):
        dr.line([(98, by), (w - 98, by)], fill=cream if by == h - 122 else ochre, width=3)

    # Convert to numpy for realistic cotton warp/weft thread texture + soft wear
    arr = np.asarray(img, dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    warp = np.sin(xx * 2.15) * 0.5 + 0.5
    weft = np.sin(yy * 1.95 + (np.floor(xx / 2.0) % 2.0) * math.pi) * 0.5 + 0.5
    weave = (warp * 0.5 + weft * 0.5 - 0.5) * 18.0
    mottle = (fbm_noise(h, w, [(64, 0.55), (18, 0.45)], rng) - 0.5) * 18.0
    # Slight fold/knee matte wear brightening lightly at center
    fold_h = np.exp(-((yy - h * 0.50) ** 2) / 90.0) * -8.0
    wear = np.exp(-(((xx - cx) / 140.0) ** 2 + ((yy - h * 0.62) / 120.0) ** 2)) * 9.0
    arr += (weave + mottle + fold_h + wear)[..., None]

    # Slightly desaturate so it matches 1996 rural matte fabric aesthetic
    lum = arr.mean(axis=2, keepdims=True)
    arr = arr * 0.86 + lum * 0.14

    out_path = OUT_DIR / "sajadah_1996.png"
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB").save(out_path)
    return out_path


# ---------------------------------------------------------------------------
# 7. JEJAK SEPATU KECIL 1996 (512x512 RGBA Transparent — Child Shoe Stride Pair)
# ---------------------------------------------------------------------------

def _render_child_shoe_sole(size: int, is_right: bool, rng: np.random.Generator) -> np.ndarray:
    """Render an anatomically rounded 1996 child-sized rubber/canvas school shoe sole alpha map (0..1)."""
    w, h = size, int(size * 2.22)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Isotropic normalized coordinates where y in [-1.0 (toe tip) .. +1.0 (heel back)]
    yn = (yy / (h - 1) - 0.5) * 2.0
    aspect = w / float(h)
    xn = ((xx / (w - 1) - 0.5) * 2.0) * aspect
    if not is_right:
        xn = -xn  # Mirror horizontally so medial arch always faces inward

    # Smooth SDF union (log-sum-exp smooth-min) of rounded anatomical shoe circles/ellipses!
    def ellipse_sdf(cx, cy, rx, ry):
        return np.sqrt(((xn - cx) / rx) ** 2 + ((yn - cy) / ry) ** 2) - 1.0

    # Toe cap (broad rounded front — ZERO leaf point!), forefoot ball, waist, rounded heel pad
    d_toe  = ellipse_sdf(+0.015, -0.60, 0.255, 0.305)
    d_ball = ellipse_sdf(+0.025, -0.30, 0.305, 0.340)
    d_mid  = ellipse_sdf(+0.055, +0.16, 0.205, 0.270)
    d_heel = ellipse_sdf(+0.005, +0.62, 0.228, 0.310)

    # Smooth union via soft-min (sharpness k=11 -> natural curved sole contour)
    k = 11.0
    def smin(a, b):
        return -np.log(np.exp(-k * a) + np.exp(-k * b) + 1e-12) / k

    d_front = smin(d_toe, d_ball)
    d_sole_full = smin(smin(d_front, d_mid), d_heel)
    # Subtle inward medial arch scoop on inner left edge (xn < 0 near yn ~ +0.14)
    d_arch_cut = -ellipse_sdf(-0.27, +0.16, 0.22, 0.22)
    d_sole = np.maximum(d_sole_full, d_arch_cut * 0.85)

    # Outer crisp rubber sole mask (rounded smooth silhouette!)
    sole_mask = np.clip(-d_sole * 22.0, 0.0, 1.0)
    # Natural raised forefoot ball vs recessed arch gap (classic school sneaker sole!)
    fore_mask = np.clip(-smin(d_toe, d_ball) * 20.0, 0.0, 1.0)
    heel_mask = np.clip(-d_heel * 20.0, 0.0, 1.0)
    # Slight mud bridge on outer lateral waist so it reads like one cohesive child shoe print
    outer_edge_bridge = np.clip(sole_mask * np.clip((xn + 0.08) * 6.0, 0.0, 1.0) * 0.42, 0.0, 0.42)
    zone_mask = np.maximum(np.maximum(fore_mask, heel_mask), outer_edge_bridge) * sole_mask

    # Crisp perimeter rubber rim + authentic 1996 school canvas-shoe herringbone/waffle tread
    rim = np.clip((0.15 - np.abs(d_sole)) * 14.0, 0.0, 1.0) * sole_mask
    herring = np.sin((yn * 18.0 + np.abs(xn - 0.02) * 14.0) * math.pi)
    cross_groove = np.sin(xn * 22.0 * math.pi)
    tread_fore = np.clip(herring * 0.62 + cross_groove * 0.18 + 0.36, 0.0, 1.0)
    tread_heel = np.clip(np.sin(yn * 21.0 * math.pi) * 0.55 + 0.52, 0.0, 1.0)
    is_heel = np.clip((yn - 0.28) * 10.0, 0.0, 1.0)
    tread = tread_fore * (1.0 - is_heel) + tread_heel * is_heel
    tread = np.maximum(tread, rim * 0.88)

    # Organic damp mud transfer (strongest at heel strike & toe push-off)
    mud_n = fbm_noise(h, w, [(22, 0.55), (8, 0.30), (3, 0.15)], rng)
    pressure = (
        0.95 * np.exp(-((yn + 0.38) / 0.42) ** 2)
        + 0.98 * np.exp(-((yn - 0.60) / 0.30) ** 2)
        + 0.32
    )
    alpha = np.clip(zone_mask * tread * np.clip(pressure, 0.0, 1.0) * (0.68 + 0.50 * mud_n), 0.0, 1.0)
    return alpha


def build_jejak_sepatu_kecil():
    # Build at 1024x1024 for razor-clean downsampled alpha edges -> save 512x512 RGBA!
    ss = 1024
    rng = np.random.default_rng(199607)

    alpha_canvas = np.zeros((ss, ss), dtype=np.float32)

    # Child shoe stride pair: left footprint slightly behind-left, right slightly ahead-right
    specs = [
        (False, 328, 636, -8.5, 0.96),  # Left shoe (lower-left)
        (True,  692, 384, +6.5, 0.98),  # Right shoe (upper-right)
    ]
    for is_right, cx, cy, angle_deg, opacity in specs:
        sole_a = _render_child_shoe_sole(270, is_right=is_right, rng=rng) * opacity
        sole_img = Image.fromarray(np.clip(sole_a * 255.0, 0, 255).astype(np.uint8), mode="L")
        sole_rot = sole_img.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
        rw, rh = sole_rot.size
        x0, y0 = int(cx - rw * 0.5), int(cy - rh * 0.5)
        patch = np.asarray(sole_rot, dtype=np.float32) / 255.0
        # Safe paste clamp
        sx0, sy0 = max(0, x0), max(0, y0)
        sx1, sy1 = min(ss, x0 + rw), min(ss, y0 + rh)
        alpha_canvas[sy0:sy1, sx0:sx1] = np.maximum(
            alpha_canvas[sy0:sy1, sx0:sx1],
            patch[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0],
        )

        # Tiny realistic mud crumbs/grit flecks flicked sparingly around each print perimeter
        crumb_img = Image.new("L", (ss, ss), 0)
        cd = ImageDraw.Draw(crumb_img)
        for _ in range(28):
            a = float(rng.uniform(0, 6.28))
            rad_x = float(rng.uniform(86, 134))
            rad_y = float(rng.uniform(135, 290))
            px = cx + math.cos(a) * rad_x
            py = cy + math.sin(a) * rad_y
            rr = float(rng.uniform(2.0, 5.2))
            cd.ellipse([px - rr, py - rr * 0.8, px + rr, py + rr * 0.8], fill=int(rng.uniform(110, 210)))
        c_arr = (np.asarray(crumb_img.filter(ImageFilter.GaussianBlur(0.8)), dtype=np.float32) / 255.0) * 0.68
        alpha_canvas = np.maximum(alpha_canvas, c_arr)

    # Organic dark damp mud color variation (#34271C .. #544131 — rich damp mud, zero red!)
    grit = fbm_noise(ss, ss, [(32, 0.50), (10, 0.30), (3, 0.20)], rng)
    rgb = np.zeros((ss, ss, 3), dtype=np.float32)
    rgb[..., 0] = 54.0 + grit * 32.0
    rgb[..., 1] = 41.0 + grit * 24.0
    rgb[..., 2] = 29.0 + grit * 18.0

    # Downsample cleanly to 512x512 RGBA (pre-multiplied-safe clean RGB inside transparent border)
    rgba_hi = np.dstack([rgb, np.clip(alpha_canvas * 242.0, 0, 245)])
    img_out = Image.fromarray(np.clip(rgba_hi, 0, 255).astype(np.uint8), mode="RGBA").resize(
        (512, 512), resample=Image.Resampling.LANCZOS
    )
    out_path = OUT_DIR / "jejak_sepatu_kecil_1996.png"
    img_out.save(out_path)
    return out_path


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outputs = [
        build_nisan_texture("nisan_1951.png", "1951", None, seed=195101, cracks=1, moss_level=0.92, crispness=0.58),
        build_nisan_texture("nisan_1966.png", "1966", None, seed=196602, cracks=2, moss_level=0.76, crispness=0.70),
        build_nisan_texture("nisan_1981_r.png", "1981", "R.", seed=198103, cracks=0, moss_level=0.45, crispness=0.92),
        build_papan_beringin(),
        build_peta_desa(),
        build_sajadah(),
        build_jejak_sepatu_kecil(),
    ]
    for p in outputs:
        im = Image.open(p)
        print(f"GENERATED {p} ({im.size[0]}x{im.size[1]}, {im.mode}, {p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
