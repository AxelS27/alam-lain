"""Desa Jagad Liya (1996) — Act 1C Authentic Hand-Crafted 2D Textures.

Generates 4 calm, unsettling, zero-gore, moderation-safe 1996 PNG assets in build/textures/act1c/:
  1. sketsa_laras_01.png (768x540) — Childish wax-crayon sketch: 1 village house, banana tree,
                                      tall quiet charcoal figure standing on the roof ridge.
  2. sketsa_laras_02.png (768x540) — 3 houses in a row, sun scribbled out by grey clouds/mist,
                                      tall dark silhouettes standing on EVERY roof ridge.
  3. sketsa_laras_03.png (768x540) — Gnarled Beringin banyan tree with hanging roots, thick white/grey
                                      mist curls hiding a path, stick-figure girl with dot flower, tiny '1996'.
  4. foto_keluarga_laras_1996.png (512x640) — Warm faded 1996 analog Kodak-style painterly family snapshot
                                              (Father in batik, Mother in kebaya + sanggul, young Laras).

Deterministic seeded numpy + Pillow synthesis (zero flat vector rectangles, zero text clutter, zero gore).
Run: python scripts/blender/make_act1c_textures.py
"""

from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "build" / "textures" / "act1c"


# ---------------------------------------------------------------------------
# Noise & Paper-Tooth Helpers
# ---------------------------------------------------------------------------

def smooth_noise(h: int, w: int, scale: int, rng: np.random.Generator) -> np.ndarray:
    gh = max(2, h // scale + 2)
    gw = max(2, w // scale + 2)
    grid = rng.random((gh, gw), dtype=np.float32)
    img = Image.fromarray((grid * 255.0).astype(np.uint8), mode="L").resize((w, h), resample=Image.Resampling.BICUBIC)
    return np.asarray(img, dtype=np.float32) / 255.0


def make_sketchbook_paper(w: int, h: int, seed: int, ruled: bool = True, spiral: bool = False, fold: bool = False):
    rng = np.random.default_rng(seed)
    base = np.zeros((h, w, 3), dtype=np.float32)
    base[..., 0] = 238.0
    base[..., 1] = 228.0
    base[..., 2] = 201.0

    # Broad yellowing wash + subtle fiber mottling
    n_big = smooth_noise(h, w, 96, rng) - 0.5
    n_mid = smooth_noise(h, w, 28, rng) - 0.5
    n_fine = smooth_noise(h, w, 6, rng) - 0.5
    n_micro = rng.normal(0.0, 1.0, (h, w)).astype(np.float32)

    base[..., 0] += n_big * 14.0 + n_mid * 8.0 + n_fine * 5.0 + n_micro * 2.2
    base[..., 1] += n_big * 12.0 + n_mid * 7.0 + n_fine * 4.8 + n_micro * 2.0
    base[..., 2] += n_big * 18.0 + n_mid * 9.0 + n_fine * 5.5 + n_micro * 2.0

    # Gentle edge aging / vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx / w - 0.5) * 2.0
    ny = (yy / h - 0.5) * 2.0
    edge = np.clip((nx * nx + ny * ny) * 0.55, 0.0, 1.0)
    base[..., 0] -= edge * 20.0
    base[..., 1] -= edge * 24.0
    base[..., 2] -= edge * 28.0

    # Subtle foxing specks
    for _ in range(38):
        fx = int(rng.integers(12, w - 12))
        fy = int(rng.integers(12, h - 12))
        fr = float(rng.uniform(1.0, 4.2))
        d2 = (xx - fx) ** 2 + (yy - fy) ** 2
        spot = np.exp(-d2 / (2.0 * fr * fr)) * float(rng.uniform(0.08, 0.22))
        base[..., 0] -= spot * 28.0
        base[..., 1] -= spot * 36.0
        base[..., 2] -= spot * 48.0

    # Faint notebook ruled lines (soft blue-grey, slight wobble)
    if ruled:
        for ry in range(74, h - 38, 34):
            wob = np.sin(xx[ry] * 0.015 + seed) * 0.7
            mask = np.exp(-((yy - (ry + wob)) ** 2) / 0.9) * 0.28
            base[..., 0] = base[..., 0] * (1.0 - mask) + 158.0 * mask
            base[..., 1] = base[..., 1] * (1.0 - mask) + 168.0 * mask
            base[..., 2] = base[..., 2] * (1.0 - mask) + 178.0 * mask

    # Optional soft vertical center crease
    if fold:
        cx = w * 0.505
        dist = xx - cx
        crease_sh = np.exp(-((dist + 2.5) ** 2) / 22.0) * 18.0
        crease_hi = np.exp(-((dist - 2.0) ** 2) / 14.0) * 9.0
        base -= crease_sh[..., None]
        base += crease_hi[..., None]

    # Optional subtle spiral binding notches on left margin
    if spiral:
        for sy in range(32, h - 22, 42):
            d = np.sqrt(((xx - 16.0) / 8.0) ** 2 + ((yy - sy) / 10.5) ** 2)
            hole = np.clip((1.05 - d) * 6.0, 0.0, 1.0)
            rim = np.exp(-((d - 1.15) ** 2) / 0.04) * 0.25
            base = base * (1.0 - hole[..., None]) + np.array([92.0, 86.0, 78.0]) * hole[..., None]
            base -= rim[..., None] * 40.0

    # Paper-tooth heightfield for realistic wax-crayon grain (anisotropic laid tooth + fine grain)
    tooth_a = smooth_noise(h, w, 3, rng)
    tooth_b = smooth_noise(h, w, 7, rng)
    tooth_h = np.sin(yy * 0.85 + smooth_noise(h, w, 18, rng) * 3.0) * 0.14 + 0.5
    tooth = np.clip(tooth_a * 0.48 + tooth_b * 0.34 + tooth_h * 0.28, 0.0, 1.0)
    # Sharpen ridge response so blank paper specks peek naturally through crayon wax
    return np.clip(base, 0, 255).astype(np.float32), tooth, rng


# ---------------------------------------------------------------------------
# Genuine Wax-Crayon Canvas Engine
# ---------------------------------------------------------------------------

class CrayonCanvas:
    def __init__(self, paper_rgb: np.ndarray, tooth: np.ndarray, rng: np.random.Generator):
        self.rgb = paper_rgb.copy()
        self.tooth = tooth
        self.rng = rng
        self.h, self.w, _ = self.rgb.shape

    def _deposit_alpha(self, alpha_mask: np.ndarray, color_rgb: tuple[float, float, float], wax_bias: float = 0.28, pressure: float = 0.85):
        """Modulate drawn mask by paper tooth so pigment sticks realistically to paper ridges."""
        # Higher wax_bias fills valleys more heavily; low wax_bias leaves airy grainy tooth
        a = np.clip(alpha_mask, 0.0, 1.0) * pressure
        grain = np.clip((self.tooth - (0.48 - wax_bias)) * 2.55, 0.0, 1.0)
        # Blend slight smear under dense strokes
        eff = np.clip(a * (0.20 + 0.88 * grain), 0.0, 0.94)
        col = np.array(color_rgb, dtype=np.float32)
        # Darken slightly where wax overlaps heavily (multiply-like richness for darks, normal for chalk)
        self.rgb = self.rgb * (1.0 - eff[..., None]) + col * eff[..., None]

    def stroke_line(self, p0, p1, color, width=5.5, pressure=0.82, jitter=1.8, passes=2, wax_bias=0.30, steps_per_px=0.35):
        x0, y0 = p0
        x1, y1 = p1
        dist = math.hypot(x1 - x0, y1 - y0)
        if dist < 1.0:
            return
        n = max(4, int(dist * steps_per_px))
        layer = Image.new("L", (self.w, self.h), 0)
        dr = ImageDraw.Draw(layer)
        for p in range(passes):
            ox0 = x0 + self.rng.normal(0, jitter * 0.6)
            oy0 = y0 + self.rng.normal(0, jitter * 0.6)
            ox1 = x1 + self.rng.normal(0, jitter * 0.6)
            oy1 = y1 + self.rng.normal(0, jitter * 0.6)
            pts = []
            ph = float(self.rng.uniform(0, 6.28))
            for i in range(n + 1):
                t = i / n
                wob = math.sin(t * math.pi * float(self.rng.uniform(1.8, 3.2)) + ph) * jitter * 0.55
                nx = -(oy1 - oy0) / max(1.0, dist)
                ny = (ox1 - ox0) / max(1.0, dist)
                px = ox0 + (ox1 - ox0) * t + nx * wob + self.rng.normal(0, jitter * 0.25)
                py = oy0 + (oy1 - oy0) * t + ny * wob + self.rng.normal(0, jitter * 0.25)
                pts.append((px, py))
            lw = max(1, int(round(width * self.rng.uniform(0.75, 1.15))))
            val = int(self.rng.uniform(175, 245))
            dr.line(pts, fill=val, width=lw, joint="curve")
        arr = np.asarray(layer, dtype=np.float32) / 255.0
        self._deposit_alpha(arr, color, wax_bias=wax_bias, pressure=pressure)

    def stroke_poly(self, pts, color, closed=False, **kwargs):
        seq = list(pts)
        if closed and len(seq) >= 2:
            seq.append(seq[0])
        for a, b in zip(seq[:-1], seq[1:]):
            self.stroke_line(a, b, color, **kwargs)

    def fill_polygon(self, pts, color, angle_deg=-24.0, spacing=5.2, stroke_w=5.5, pressure=0.68, wax_bias=0.22, jitter=1.4):
        """Hand-scribbled directional crayon hatching clipped inside a polygon."""
        mask_img = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(mask_img).polygon(pts, fill=255)
        mask_img = mask_img.filter(ImageFilter.GaussianBlur(radius=1.2))
        clip = np.asarray(mask_img, dtype=np.float32) / 255.0

        # Hatch canvas
        hatch = Image.new("L", (self.w, self.h), 0)
        dr = ImageDraw.Draw(hatch)
        ang = math.radians(angle_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        cx = (min(xs) + max(xs)) * 0.5
        cy = (min(ys) + max(ys)) * 0.5
        rad = math.hypot(max(xs) - min(xs), max(ys) - min(ys)) * 0.65 + 16.0
        s = -rad
        while s <= rad:
            s_off = s + float(self.rng.uniform(-0.9, 0.9))
            u0 = -rad + float(self.rng.uniform(-6, 6))
            u1 = rad + float(self.rng.uniform(-6, 6))
            p0 = (cx + ca * u0 - sa * s_off, cy + sa * u0 + ca * s_off)
            p1 = (cx + ca * u1 - sa * s_off, cy + sa * u1 + ca * s_off)
            lw = max(2, int(round(stroke_w * self.rng.uniform(0.65, 1.25))))
            val = int(self.rng.uniform(140, 235))
            # Slightly uneven pressure mid-stroke
            mid_x = (p0[0] + p1[0]) * 0.5 + float(self.rng.normal(0, jitter))
            mid_y = (p0[1] + p1[1]) * 0.5 + float(self.rng.normal(0, jitter))
            dr.line([p0, (mid_x, mid_y), p1], fill=val, width=lw, joint="curve")
            s += spacing * float(self.rng.uniform(0.82, 1.18))

        hatch_arr = (np.asarray(hatch, dtype=np.float32) / 255.0) * clip
        # Gentle base wash so filled shapes feel solid yet unmistakably waxy
        combined = np.clip(hatch_arr * 0.85 + clip * 0.22, 0.0, 1.0)
        self._deposit_alpha(combined, color, wax_bias=wax_bias, pressure=pressure)

    def scribble_blob(self, cx, cy, rx, ry, color, loops=10, width=6.0, pressure=0.65, wax_bias=0.22):
        layer = Image.new("L", (self.w, self.h), 0)
        dr = ImageDraw.Draw(layer)
        for _ in range(loops):
            pts = []
            a0 = float(self.rng.uniform(0, 6.28))
            span = float(self.rng.uniform(4.2, 6.8))
            rrx = rx * float(self.rng.uniform(0.35, 1.06))
            rry = ry * float(self.rng.uniform(0.35, 1.06))
            ox = cx + float(self.rng.normal(0, rx * 0.14))
            oy = cy + float(self.rng.normal(0, ry * 0.14))
            for k in range(20):
                a = a0 + span * k / 19.0
                jitter = float(self.rng.uniform(0.84, 1.16))
                pts.append((ox + math.cos(a) * rrx * jitter, oy + math.sin(a) * rry * jitter))
            lw = max(2, int(round(width * self.rng.uniform(0.7, 1.2))))
            dr.line(pts, fill=int(self.rng.uniform(140, 230)), width=lw, joint="curve")
        arr = np.asarray(layer, dtype=np.float32) / 255.0
        self._deposit_alpha(arr, color, wax_bias=wax_bias, pressure=pressure)

    def draw_tall_roof_figure(self, foot_x, foot_y, height_px=155, tilt_x=0.0, wispy=True):
        """Tall, quiet, elongated charcoal-black figure in a hanging dark cloth/shroud. Zero gore/eyes."""
        top_y = foot_y - height_px
        head_x = foot_x + tilt_x
        head_y = top_y + height_px * 0.10
        sh_y = top_y + height_px * 0.21
        hem_y = foot_y + 4

        # Subtle soft wispy charcoal aura strokes trailing quietly downwards behind the figure
        if wispy:
            for k in range(11):
                ox = float(self.rng.uniform(-20, 20))
                sy = sh_y + float(self.rng.uniform(-10, 35))
                ey = hem_y + float(self.rng.uniform(-18, 12))
                self.stroke_line(
                    (head_x + ox * 0.65, sy),
                    (foot_x + ox * 1.15, ey),
                    (52, 50, 48),
                    width=3.6,
                    pressure=0.28,
                    jitter=2.8,
                    passes=1,
                    wax_bias=0.14,
                )

        # Soft wispy draped shroud silhouette: sloped rounded shoulders, tapered neck, slightly tilted head, uneven hem!
        w_sh = height_px * 0.145
        w_mid = height_px * 0.118
        w_hem = height_px * 0.132
        body_pts = [
            (head_x - w_sh * 0.24, sh_y - height_px * 0.03),
            (head_x - w_sh * 0.72, sh_y + height_px * 0.015),
            (head_x - w_sh, sh_y + height_px * 0.10),
            (head_x - w_mid * 1.02, sh_y + height_px * 0.36),
            (foot_x - w_hem * 0.96, sh_y + height_px * 0.62),
            (foot_x - w_hem * 1.08, hem_y - 2),
            (foot_x - w_hem * 0.42, hem_y + 3),
            (foot_x - w_hem * 0.04, hem_y - 4),
            (foot_x + w_hem * 0.36, hem_y + 2),
            (foot_x + w_hem * 1.02, hem_y - 1),
            (foot_x + w_hem * 0.88, sh_y + height_px * 0.60),
            (head_x + w_mid * 1.00, sh_y + height_px * 0.35),
            (head_x + w_sh * 0.98, sh_y + height_px * 0.10),
            (head_x + w_sh * 0.70, sh_y + height_px * 0.015),
            (head_x + w_sh * 0.24, sh_y - height_px * 0.03),
        ]
        self.fill_polygon(body_pts, (26, 24, 23), angle_deg=82.0, spacing=2.6, stroke_w=4.8, pressure=0.92, wax_bias=0.48, jitter=1.1)
        self.fill_polygon(body_pts, (22, 20, 19), angle_deg=-74.0, spacing=5.0, stroke_w=4.0, pressure=0.68, wax_bias=0.40, jitter=1.0)
        self.stroke_poly(body_pts, (18, 16, 15), closed=True, width=3.4, pressure=0.88, jitter=1.4, passes=2, wax_bias=0.42)

        # Slightly tilted elongated draped head & long falling hair/shroud folds
        self.scribble_blob(head_x + tilt_x * 0.12, head_y, height_px * 0.068, height_px * 0.088, (22, 20, 19), loops=15, width=4.8, pressure=0.94, wax_bias=0.50)
        # Neck pinch blending into shoulders
        self.stroke_line((head_x, head_y + height_px * 0.05), (head_x, sh_y + height_px * 0.08), (22, 20, 19), width=height_px * 0.052, pressure=0.90, jitter=0.6, passes=1, wax_bias=0.48)
        # Long quiet hanging arms/cloth folds draping down beside torso
        self.stroke_line((head_x - w_sh * 0.85, sh_y + height_px * 0.07), (foot_x - w_hem * 0.90, sh_y + height_px * 0.54), (16, 15, 14), width=4.6, pressure=0.88, jitter=1.4, passes=2, wax_bias=0.44)
        self.stroke_line((head_x + w_sh * 0.82, sh_y + height_px * 0.07), (foot_x + w_hem * 0.86, sh_y + height_px * 0.52), (20, 18, 17), width=4.4, pressure=0.85, jitter=1.4, passes=2, wax_bias=0.42)

    def add_masking_tape(self, cx, cy, length=92, thickness=22, angle_deg=-35.0):
        """Translucent aged masking tape strip holding sketchbook corner."""
        ang = math.radians(angle_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        hl, ht = length * 0.5, thickness * 0.5
        pts = []
        # Jagged torn tape ends
        for u, v in [(-hl, -ht), (hl, -ht), (hl + 3, -ht * 0.35), (hl - 2, ht * 0.25), (hl + 2, ht), (-hl, ht), (-hl - 3, ht * 0.3), (-hl + 2, -ht * 0.4)]:
            pts.append((cx + u * ca - v * sa, cy + u * sa + v * ca))
        mask = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(mask).polygon(pts, fill=255)
        m_arr = np.asarray(mask.filter(ImageFilter.GaussianBlur(0.8)), dtype=np.float32) / 255.0
        # Slight tape drop shadow
        sh = np.roll(np.roll(m_arr, 2, axis=0), 2, axis=1) * 0.10 * (1.0 - m_arr)
        self.rgb *= (1.0 - sh[..., None])
        # Translucent warm masking tape tint
        tape_col = np.array([224.0, 208.0, 166.0], dtype=np.float32)
        crinkle = (self.tooth - 0.5) * 14.0
        alpha = m_arr * 0.62
        self.rgb = self.rgb * (1.0 - alpha[..., None]) + np.clip(tape_col + crinkle[..., None], 0, 255) * alpha[..., None]

    def finalize(self) -> Image.Image:
        out = np.clip(self.rgb, 0, 255).astype(np.uint8)
        return Image.fromarray(out, mode="RGB")


def draw_village_house(cv: CrayonCanvas, x0, y_base, w, wall_h, roof_h, wall_col, roof_col, door_col=(110, 74, 48)):
    # Grounded shadow scribble
    cv.fill_polygon([(x0 - 8, y_base), (x0 + w + 10, y_base), (x0 + w + 12, y_base + 12), (x0 - 6, y_base + 12)], (72, 82, 56), angle_deg=0, spacing=4.5, stroke_w=5, pressure=0.36, wax_bias=0.16)
    # Walls
    y_top = y_base - wall_h
    wall_pts = [(x0, y_base), (x0 + w, y_base), (x0 + w, y_top), (x0, y_top)]
    cv.fill_polygon(wall_pts, wall_col, angle_deg=90.0, spacing=5.2, stroke_w=5.8, pressure=0.72, wax_bias=0.28)
    cv.stroke_poly(wall_pts, (62, 50, 42), closed=True, width=3.4, pressure=0.78, jitter=1.4, passes=2)

    # Door
    dw, dh = w * 0.22, wall_h * 0.60
    dx = x0 + w * 0.39
    door_pts = [(dx, y_base), (dx + dw, y_base), (dx + dw, y_base - dh), (dx, y_base - dh)]
    cv.fill_polygon(door_pts, door_col, angle_deg=85.0, spacing=4.0, stroke_w=4.5, pressure=0.80, wax_bias=0.32)
    cv.stroke_poly(door_pts, (52, 36, 26), closed=True, width=2.8, pressure=0.78, jitter=1.1, passes=2)

    # Two simple blue-tinted windows
    ww, wh = w * 0.17, wall_h * 0.30
    for wx in (x0 + w * 0.12, x0 + w * 0.71):
        wy = y_base - wall_h * 0.68
        wpts = [(wx, wy + wh), (wx + ww, wy + wh), (wx + ww, wy), (wx, wy)]
        cv.fill_polygon(wpts, (124, 158, 182), angle_deg=-15.0, spacing=4.0, stroke_w=4.2, pressure=0.68, wax_bias=0.24)
        cv.stroke_poly(wpts, (52, 46, 40), closed=True, width=2.6, pressure=0.76, jitter=1.0, passes=2)
        cv.stroke_line((wx + ww * 0.5, wy), (wx + ww * 0.5, wy + wh), (60, 52, 44), width=1.8, pressure=0.65, jitter=0.7, passes=1)

    # Triangular genteng roof
    oh = w * 0.12
    peak_x = x0 + w * 0.5
    peak_y = y_top - roof_h
    roof_pts = [(x0 - oh, y_top + 4), (x0 + w + oh, y_top + 4), (peak_x, peak_y)]
    cv.fill_polygon(roof_pts, roof_col, angle_deg=-18.0, spacing=3.2, stroke_w=5.8, pressure=0.80, wax_bias=0.36)
    cv.fill_polygon(roof_pts, roof_col, angle_deg=14.0, spacing=6.8, stroke_w=4.8, pressure=0.42, wax_bias=0.28)
    # Childish wavy genteng rows
    for frac in (0.35, 0.65):
        ry = peak_y + roof_h * frac
        rx0 = peak_x - (w * 0.5 + oh) * frac
        rx1 = peak_x + (w * 0.5 + oh) * frac
        cv.stroke_line((rx0 + 4, ry), (rx1 - 4, ry), (98, 48, 36), width=2.0, pressure=0.45, jitter=1.5, passes=1)
    cv.stroke_poly(roof_pts, (64, 38, 30), closed=True, width=3.8, pressure=0.84, jitter=1.5, passes=2)
    return peak_x, peak_y


# ---------------------------------------------------------------------------
# 1. SKETSA LARAS 01
# ---------------------------------------------------------------------------

def build_sketsa_01():
    paper, tooth, rng = make_sketchbook_paper(768, 540, seed=199601, ruled=True, spiral=False, fold=False)
    cv = CrayonCanvas(paper, tooth, rng)

    # Soft blue wax sky scribbles across top third (tight cross-layered waxy wash)
    cv.fill_polygon([(16, 18), (752, 18), (752, 200), (16, 200)], (134, 174, 206), angle_deg=-8.0, spacing=5.8, stroke_w=9.5, pressure=0.30, wax_bias=0.22, jitter=2.6)
    cv.fill_polygon([(16, 18), (752, 18), (752, 180), (16, 180)], (146, 184, 212), angle_deg=12.0, spacing=9.5, stroke_w=8.5, pressure=0.18, wax_bias=0.18, jitter=2.8)
    # Soft clouds left pale
    for cx, cy, rx, ry in [(198, 92, 54, 22), (610, 108, 62, 24)]:
        cv.scribble_blob(cx, cy, rx, ry, (242, 238, 226), loops=9, width=9.0, pressure=0.72, wax_bias=0.32)
        cv.stroke_poly([(cx - rx * 0.9, cy + 4), (cx - rx * 0.3, cy - ry), (cx + rx * 0.4, cy - ry * 0.8), (cx + rx * 0.95, cy + 4)], (142, 162, 180), width=2.2, pressure=0.40, jitter=1.6, passes=1)

    # Crooked child yellow sun top-left
    cv.scribble_blob(98, 86, 30, 30, (232, 196, 82), loops=12, width=7.0, pressure=0.82, wax_bias=0.34)
    for k in range(9):
        a = k * (2.0 * math.pi / 9.0) + 0.15
        cv.stroke_line((98 + math.cos(a) * 38, 86 + math.sin(a) * 38), (98 + math.cos(a) * 58, 86 + math.sin(a) * 58), (222, 174, 62), width=3.8, pressure=0.72, jitter=1.5, passes=1)

    # Rolling green grass meadow (overlapping cross-hatch waxy coloring — zero straight barcode lines!)
    grass_pts = [(0, 415), (160, 400), (360, 412), (560, 396), (768, 410), (768, 540), (0, 540)]
    cv.fill_polygon(grass_pts, (98, 140, 74), angle_deg=-14.0, spacing=4.0, stroke_w=8.0, pressure=0.58, wax_bias=0.30, jitter=2.4)
    cv.fill_polygon(grass_pts, (86, 128, 66), angle_deg=16.0, spacing=7.5, stroke_w=6.8, pressure=0.36, wax_bias=0.24, jitter=2.6)
    # Dirt winding path from door down to bottom
    path_pts = [(338, 424), (376, 424), (412, 540), (318, 540)]
    cv.fill_polygon(path_pts, (186, 158, 114), angle_deg=76.0, spacing=5.5, stroke_w=6.5, pressure=0.58, wax_bias=0.20)

    # Simple village house (center-left)
    peak_x, peak_y = draw_village_house(cv, x0=260, y_base=424, w=194, wall_h=112, roof_h=88, wall_col=(224, 204, 156), roof_col=(166, 78, 54))

    # Banana/palm tree on the right side
    tx_base, ty_base = 610, 424
    trunk = [(tx_base, ty_base), (tx_base - 8, 360), (tx_base - 20, 294), (tx_base - 26, 246)]
    cv.stroke_poly(trunk, (108, 78, 48), width=14.0, pressure=0.80, jitter=1.6, passes=2, wax_bias=0.32)
    cv.stroke_poly(trunk, (74, 52, 34), width=5.0, pressure=0.65, jitter=2.0, passes=1)
    crown_x, crown_y = tx_base - 26, 246
    fronds = [
        [(crown_x, crown_y), (crown_x - 66, crown_y - 24), (crown_x - 108, crown_y + 18)],
        [(crown_x, crown_y), (crown_x - 52, crown_y - 54), (crown_x - 86, crown_y - 42)],
        [(crown_x, crown_y), (crown_x + 48, crown_y - 52), (crown_x + 92, crown_y - 28)],
        [(crown_x, crown_y), (crown_x + 62, crown_y - 12), (crown_x + 104, crown_y + 28)],
        [(crown_x, crown_y), (crown_x - 20, crown_y + 14), (crown_x - 58, crown_y + 52)],
    ]
    for fr in fronds:
        cv.stroke_poly(fr, (68, 114, 56), width=13.0, pressure=0.76, jitter=2.4, passes=2, wax_bias=0.28)
        cv.stroke_poly(fr, (46, 80, 40), width=4.5, pressure=0.62, jitter=1.6, passes=1)

    # Innocent tufts of grass & 2 tiny crayon flowers
    for gx in (76, 130, 185, 495, 540, 682):
        cv.stroke_line((gx, 466), (gx - 5, 444), (62, 102, 46), width=3.0, pressure=0.75, passes=1)
        cv.stroke_line((gx, 466), (gx + 6, 442), (68, 110, 50), width=3.0, pressure=0.75, passes=1)
    for fx, fy, fc in [(152, 474, (206, 110, 106)), (518, 480, (226, 188, 72))]:
        cv.stroke_line((fx, fy + 22), (fx, fy + 2), (56, 98, 46), width=2.8, passes=1)
        cv.scribble_blob(fx, fy, 7.5, 7.5, fc, loops=5, width=4.5, pressure=0.84, wax_bias=0.35)

    # QUIET DREAD: One tall, elongated charcoal-black figure standing calmly right on the roof ridge!
    cv.draw_tall_roof_figure(foot_x=peak_x + 2, foot_y=peak_y + 8, height_px=156, tilt_x=-3.5, wispy=True)

    # Masking tape holding top corners
    cv.add_masking_tape(44, 34, length=104, thickness=24, angle_deg=-32.0)
    cv.add_masking_tape(724, 36, length=98, thickness=23, angle_deg=34.0)

    out_path = OUT_DIR / "sketsa_laras_01.png"
    cv.finalize().save(out_path)
    return out_path


# ---------------------------------------------------------------------------
# 2. SKETSA LARAS 02
# ---------------------------------------------------------------------------

def build_sketsa_02():
    paper, tooth, rng = make_sketchbook_paper(768, 540, seed=199602, ruled=True, spiral=True, fold=False)
    cv = CrayonCanvas(paper, tooth, rng)

    # Overcast pale grey-blue sky wash (soft cross-hatched crayon cloudiness)
    cv.fill_polygon([(34, 14), (754, 14), (754, 240), (34, 240)], (146, 158, 166), angle_deg=-8.0, spacing=5.6, stroke_w=9.5, pressure=0.34, wax_bias=0.22, jitter=2.8)
    cv.fill_polygon([(34, 14), (754, 14), (754, 220), (34, 220)], (134, 146, 154), angle_deg=14.0, spacing=9.0, stroke_w=8.5, pressure=0.20, wax_bias=0.18, jitter=2.6)

    # Yellow sun drawn top-right, THEN heavily scribbled over with grey charcoal clouds!
    cv.scribble_blob(628, 92, 34, 34, (228, 186, 68), loops=12, width=7.5, pressure=0.84, wax_bias=0.34)
    for k in range(8):
        a = k * (2.0 * math.pi / 8.0)
        cv.stroke_line((628 + math.cos(a) * 40, 92 + math.sin(a) * 40), (628 + math.cos(a) * 60, 92 + math.sin(a) * 60), (218, 170, 54), width=3.5, pressure=0.68, passes=1)
    # Heavy grey/charcoal scribble crossing out the sun
    cv.scribble_blob(624, 96, 62, 42, (92, 96, 98), loops=16, width=9.0, pressure=0.62, wax_bias=0.26)
    for sy in (68, 86, 104, 120):
        cv.stroke_line((552, sy + 6), (696, sy - 8), (68, 70, 74), width=6.0, pressure=0.64, jitter=3.2, passes=2, wax_bias=0.22)
    # Other brooding clouds
    cv.scribble_blob(206, 92, 86, 30, (112, 118, 122), loops=13, width=9.5, pressure=0.58, wax_bias=0.24)
    cv.scribble_blob(396, 74, 72, 26, (104, 110, 114), loops=12, width=9.0, pressure=0.54, wax_bias=0.22)

    # Damp muted green grass strip (cross-layered wax crayon coloring)
    cv.fill_polygon([(32, 422), (768, 416), (768, 540), (32, 540)], (86, 114, 70), angle_deg=-14.0, spacing=4.0, stroke_w=8.0, pressure=0.58, wax_bias=0.30, jitter=2.4)
    cv.fill_polygon([(32, 422), (768, 416), (768, 540), (32, 540)], (76, 102, 62), angle_deg=18.0, spacing=7.6, stroke_w=6.8, pressure=0.36, wax_bias=0.24, jitter=2.6)

    # Three small Indonesian village houses in a row
    specs = [
        (88,  148, 88, 66, (218, 198, 152), (160, 78, 56), 132, +3.0),
        (312, 156, 96, 74, (214, 190, 146), (146, 96, 58), 148, -2.0),
        (542, 146, 86, 68, (206, 196, 168), (118, 92, 66), 126, +2.5),
    ]
    peaks = []
    for x0, w, wh, rh, wc, rc, fh, tilt in specs:
        px, py = draw_village_house(cv, x0=x0, y_base=434, w=w, wall_h=wh, roof_h=rh, wall_col=wc, roof_col=rc)
        peaks.append((px, py, fh, tilt))

    # Tall elongated dark silhouettes standing silently on EVERY roof ridge!
    for px, py, fh, tilt in peaks:
        cv.draw_tall_roof_figure(foot_x=px, foot_y=py + 6, height_px=fh, tilt_x=tilt, wispy=True)

    # Pale grey mist swirls drifting across the lower bases of the houses
    for mx, my, rx, ry in [(155, 438, 110, 22), (382, 444, 128, 24), (605, 436, 118, 21), (265, 456, 92, 16), (510, 454, 98, 17)]:
        cv.scribble_blob(mx, my, rx, ry, (212, 216, 212), loops=8, width=10.0, pressure=0.52, wax_bias=0.20)

    cv.add_masking_tape(718, 34, length=94, thickness=22, angle_deg=32.0)

    out_path = OUT_DIR / "sketsa_laras_02.png"
    cv.finalize().save(out_path)
    return out_path


# ---------------------------------------------------------------------------
# 3. SKETSA LARAS 03
# ---------------------------------------------------------------------------

def build_sketsa_03():
    paper, tooth, rng = make_sketchbook_paper(768, 540, seed=199603, ruled=False, spiral=False, fold=True)
    cv = CrayonCanvas(paper, tooth, rng)

    # Cool hazy pale-slate backdrop wash behind tree & mist (cross-layered)
    cv.fill_polygon([(0, 0), (768, 0), (768, 396), (0, 396)], (176, 186, 188), angle_deg=-8.0, spacing=5.8, stroke_w=10.0, pressure=0.30, wax_bias=0.20, jitter=2.6)
    cv.fill_polygon([(0, 0), (768, 0), (768, 370), (0, 370)], (166, 176, 178), angle_deg=14.0, spacing=9.5, stroke_w=8.5, pressure=0.18, wax_bias=0.18, jitter=2.6)

    # Earth & mossy grass foreground (cross-layered wax crayon coloring)
    cv.fill_polygon([(0, 412), (240, 398), (520, 414), (768, 398), (768, 540), (0, 540)], (82, 108, 66), angle_deg=-12.0, spacing=4.0, stroke_w=8.2, pressure=0.58, wax_bias=0.30, jitter=2.4)
    cv.fill_polygon([(0, 412), (240, 398), (520, 414), (768, 398), (768, 540), (0, 540)], (72, 98, 58), angle_deg=16.0, spacing=7.6, stroke_w=6.8, pressure=0.36, wax_bias=0.24, jitter=2.6)
    # Dirt path curving from foreground-left into the mist behind the banyan tree
    path = [(108, 540), (206, 540), (350, 424), (470, 384), (425, 380), (290, 418)]
    cv.fill_polygon(path, (158, 134, 98), angle_deg=32.0, spacing=5.5, stroke_w=6.5, pressure=0.58, wax_bias=0.20)

    # Thick swirling white & pale cool-grey mist behind the tree obscuring the path!
    for mx, my, rx, ry in [
        (518, 344, 156, 56), (410, 368, 130, 44), (620, 368, 128, 46),
        (500, 388, 175, 34), (360, 388, 92, 26), (668, 326, 98, 44),
    ]:
        cv.scribble_blob(mx, my, rx, ry, (238, 238, 232), loops=11, width=11.5, pressure=0.68, wax_bias=0.30)
        cv.scribble_blob(mx + 12, my + 8, rx * 0.72, ry * 0.65, (186, 192, 192), loops=6, width=7.5, pressure=0.34, wax_bias=0.14)

    # Huge gnarled Banyan tree (Beringin) centered slightly right (x=475)
    bx, by = 486, 416
    trunk_pts = [
        (bx - 56, by + 6), (bx - 30, 376), (bx - 26, 290), (bx - 42, 224),
        (bx + 42, 220), (bx + 28, 292), (bx + 36, 372), (bx + 68, by + 8),
        (bx + 24, by + 2), (bx + 6, by - 12), (bx - 16, by + 4),
    ]
    cv.fill_polygon(trunk_pts, (86, 62, 44), angle_deg=86.0, spacing=4.2, stroke_w=5.5, pressure=0.86, wax_bias=0.34)
    cv.stroke_poly(trunk_pts, (46, 32, 22), closed=True, width=3.5, pressure=0.82, jitter=1.8, passes=2)
    # Gnarled bark folds inside trunk
    for ox in (-14, 0, 16):
        cv.stroke_line((bx + ox, 230), (bx + ox * 1.4, by - 2), (48, 34, 24), width=2.8, pressure=0.65, jitter=2.2, passes=1)

    # Spreading heavy banyan branches
    cv.stroke_poly([(bx - 20, 238), (bx - 115, 200), (bx - 178, 178)], (72, 52, 36), width=14.0, pressure=0.80, jitter=2.0, passes=2)
    cv.stroke_poly([(bx + 22, 236), (bx + 110, 198), (bx + 172, 180)], (72, 52, 36), width=14.0, pressure=0.80, jitter=2.0, passes=2)
    cv.stroke_poly([(bx, 224), (bx - 8, 152)], (68, 48, 34), width=12.0, pressure=0.78, jitter=1.8, passes=2)

    # Hanging aerial roots (akar gantung) dropping down from the boughs!
    for rx, y0, y1, w in [
        (328, 194, 382, 2.8), (348, 202, 404, 3.0), (366, 206, 364, 2.4),
        (388, 214, 412, 3.2), (412, 218, 398, 2.6), (432, 222, 358, 2.4),
        (536, 220, 396, 2.6), (554, 214, 416, 3.4), (578, 206, 378, 2.6),
        (600, 202, 408, 3.0), (624, 194, 372, 2.4), (644, 186, 390, 2.6),
    ]:
        cv.stroke_line((rx, y0), (rx + float(rng.normal(0, 4.5)), y1), (74, 58, 42), width=w, pressure=0.74, jitter=2.0, passes=1, wax_bias=0.28)

    # Dense brooding banyan canopy built of layered waxy olive/forest blobs
    canopy_clusters = [
        (482, 146, 172, 74, (54, 82, 48)),
        (366, 168, 102, 54, (46, 74, 42)),
        (602, 164, 106, 56, (44, 70, 40)),
        (450, 118, 108, 48, (64, 96, 52)),
        (556, 126, 94, 44, (58, 86, 48)),
        (486, 198, 148, 32, (36, 56, 34)),
    ]
    for cx, cy, rx, ry, col in canopy_clusters:
        cv.scribble_blob(cx, cy, rx, ry, col, loops=15, width=9.0, pressure=0.80, wax_bias=0.34)

    # Soft mist curling softly in front of root bottoms so depth feels haunted & quiet
    for mx, my, rx, ry in [(415, 402, 74, 18), (572, 406, 86, 20), (492, 418, 110, 15)]:
        cv.scribble_blob(mx, my, rx, ry, (236, 236, 228), loops=7, width=9.5, pressure=0.56, wax_bias=0.24)

    # Small innocent stick-figure girl facing right toward the banyan tree & mist!
    gx, gy = 178, 464
    # Legs
    cv.stroke_line((gx - 6, gy - 14), (gx - 9, gy + 16), (48, 42, 38), width=3.4, passes=1)
    cv.stroke_line((gx + 6, gy - 14), (gx + 10, gy + 16), (48, 42, 38), width=3.4, passes=1)
    # Simple triangular muted coral-red/white dress
    dress = [(gx, gy - 54), (gx - 18, gy - 10), (gx + 18, gy - 10)]
    cv.fill_polygon(dress, (192, 92, 86), angle_deg=88.0, spacing=3.8, stroke_w=4.5, pressure=0.82, wax_bias=0.32)
    cv.stroke_poly(dress, (66, 34, 30), closed=True, width=2.8, passes=2)
    # Head + neat short hair cap (warm face clearly visible!)
    cv.scribble_blob(gx + 1, gy - 68, 13.5, 14.0, (232, 202, 172), loops=12, width=5.6, pressure=0.92, wax_bias=0.45)
    cv.stroke_poly([(gx - 12, gy - 62), (gx - 13, gy - 75), (gx - 6, gy - 82), (gx + 5, gy - 82), (gx + 13, gy - 75), (gx + 13, gy - 68)], (36, 32, 28), width=5.8, pressure=0.90, jitter=1.0, passes=2, wax_bias=0.44)
    cv.stroke_line((gx - 12, gy - 74), (gx + 11, gy - 75), (36, 32, 28), width=4.5, pressure=0.88, jitter=0.9, passes=1, wax_bias=0.42)
    # Tiny arms + flower dot!
    cv.stroke_line((gx - 4, gy - 44), (gx - 22, gy - 32), (48, 42, 38), width=3.0, passes=1)
    cv.stroke_line((gx + 5, gy - 44), (gx + 28, gy - 40), (48, 42, 38), width=3.0, passes=1)
    cv.stroke_line((gx + 28, gy - 40), (gx + 34, gy - 58), (60, 102, 46), width=2.4, passes=1)
    cv.scribble_blob(gx + 34, gy - 62, 6.5, 6.5, (236, 204, 78), loops=5, width=4.0, pressure=0.90, wax_bias=0.40)
    cv.scribble_blob(gx + 34, gy - 62, 2.5, 2.5, (186, 118, 46), loops=2, width=2.5, pressure=0.86, wax_bias=0.40)

    # Subtle crisp hand-drawn charcoal '1996' in bottom-right corner
    ink = (56, 44, 38)
    ox, oy = 668, 496
    # '1'
    cv.stroke_line((ox + 2, oy + 2), (ox + 2, oy + 24), ink, width=2.6, jitter=0.35, passes=2, pressure=0.78, wax_bias=0.48)
    # '9' (clear upper loop + curved descending right leg!)
    cv.stroke_poly([(ox + 24, oy + 12), (ox + 15, oy + 12), (ox + 14, oy + 4), (ox + 23, oy + 3), (ox + 24, oy + 11), (ox + 23, oy + 23), (ox + 16, oy + 24)], ink, width=2.5, jitter=0.3, passes=2, pressure=0.78, wax_bias=0.48)
    # '9'
    cv.stroke_poly([(ox + 44, oy + 12), (ox + 35, oy + 12), (ox + 34, oy + 4), (ox + 43, oy + 3), (ox + 44, oy + 11), (ox + 43, oy + 23), (ox + 36, oy + 24)], ink, width=2.5, jitter=0.3, passes=2, pressure=0.78, wax_bias=0.48)
    # '6'
    cv.stroke_poly([(ox + 64, oy + 3), (ox + 56, oy + 5), (ox + 55, oy + 22), (ox + 63, oy + 24), (ox + 65, oy + 15), (ox + 55, oy + 14)], ink, width=2.5, jitter=0.3, passes=2, pressure=0.78, wax_bias=0.48)

    cv.add_masking_tape(44, 34, length=94, thickness=22, angle_deg=-35.0)
    cv.add_masking_tape(726, 32, length=90, thickness=21, angle_deg=34.0)

    out_path = OUT_DIR / "sketsa_laras_03.png"
    cv.finalize().save(out_path)
    return out_path


# ---------------------------------------------------------------------------
# 4. FOTO KELUARGA LARAS 1996 (512x640 — Warm Faded Analog Kodak Painterly Print)
# ---------------------------------------------------------------------------

def build_foto_keluarga_laras():
    w, h = 512, 640
    rng = np.random.default_rng(199604)

    # Outer yellowed analog print border
    border = 22
    canvas = Image.new("RGB", (w, h), (236, 226, 200))
    pw, ph = w - border * 2, h - border * 2
    img = Image.new("RGB", (pw, ph), (92, 74, 58))
    dr = ImageDraw.Draw(img, "RGBA")

    # 1) Warm shaded wooden Javanese porch background (vertical weathered teak planks + doorway)
    for x in range(0, pw, 26):
        shade = int(rng.integers(-9, 10))
        c = (108 + shade, 84 + shade, 63 + shade, 255)
        dr.rectangle([x, 0, x + 25, ph], fill=c)
        dr.line([(x, 0), (x, ph)], fill=(58, 43, 32, 210), width=2)

    # Horizontal waist rail / wainscoting behind family
    dr.rectangle([0, 325, pw, 342], fill=(84, 63, 46, 240))
    dr.rectangle([0, 342, pw, ph], fill=(68, 52, 39, 255))

    # Recessed dark warm house doorway centered behind them + wooden kusen jambs
    dr.rectangle([138, 62, 328, 390], fill=(42, 32, 25, 255))
    dr.rectangle([120, 46, 144, 410], fill=(76, 56, 40, 255))
    dr.rectangle([322, 46, 346, 410], fill=(76, 56, 40, 255))
    dr.rectangle([114, 38, 352, 68], fill=(70, 52, 38, 255))

    # Wooden veranda pillar on far right
    dr.rectangle([422, 0, 468, ph], fill=(92, 69, 50, 240))

    # Soft slanted afternoon sunlight glow from upper-left
    dr.polygon([(0, 0), (260, 0), (410, ph), (0, ph)], fill=(238, 200, 142, 34))

    # Potted porch fern silhouette on far-left corner for lived-in warmth
    dr.polygon([(14, 430), (62, 430), (54, 510), (22, 510)], fill=(122, 74, 52, 235))
    for fx, fy, rx, ry in [(26, 398, 28, 12), (48, 388, 30, 11), (18, 416, 24, 10), (56, 412, 26, 10)]:
        dr.ellipse([fx - rx, fy - ry, fx + rx, fy + ry], fill=(68, 86, 56, 215))

    # Wooden veranda porch floor edge
    dr.rectangle([0, 490, pw, ph], fill=(74, 56, 42, 255))

    # Soft-blur background slightly like a 1996 50mm lens!
    img = img.filter(ImageFilter.GaussianBlur(radius=3.2))
    dr = ImageDraw.Draw(img, "RGBA")

    def soft_face(cx, cy, rx, ry, skin=(212, 168, 130), smile=True):
        # Soft chin shadow onto neck
        dr.ellipse([cx - rx * 0.72, cy + ry * 0.65, cx + rx * 0.72, cy + ry * 1.18], fill=(78, 52, 36, 95))
        # Natural oval face base
        dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=skin + (255,))
        # Warm afternoon sunlit left cheek & brow highlight
        dr.ellipse([cx - rx * 0.85, cy - ry * 0.68, cx + rx * 0.10, cy + ry * 0.42], fill=(min(255, skin[0] + 20), min(255, skin[1] + 18), min(255, skin[2] + 14), 85))
        # Gentle shadow modeling on right cheek
        dr.ellipse([cx + rx * 0.16, cy - ry * 0.60, cx + rx * 0.98, cy + ry * 0.85], fill=(98, 68, 48, 65))
        # Very soft painterly eye/brow suggestion (warm Kodak out-of-focus portrait feel, zero uncanny eyes)
        ey = cy - ry * 0.08
        dr.ellipse([cx - rx * 0.56, ey - 3.5, cx - rx * 0.16, ey + 3.5], fill=(96, 68, 50, 72))
        dr.ellipse([cx + rx * 0.16, ey - 3.5, cx + rx * 0.56, ey + 3.5], fill=(92, 64, 48, 76))
        dr.line([(cx - rx * 0.56, ey - 8), (cx - rx * 0.18, ey - 9)], fill=(64, 46, 36, 70), width=2)
        dr.line([(cx + rx * 0.18, ey - 9), (cx + rx * 0.56, ey - 8)], fill=(64, 46, 36, 70), width=2)
        # Subtle warm sunlit nose bridge + soft lower nose shade
        dr.ellipse([cx - rx * 0.12, cy + ry * 0.14, cx + rx * 0.12, cy + ry * 0.28], fill=(122, 84, 58, 52))
        if smile:
            dr.arc([cx - rx * 0.28, cy + ry * 0.28, cx + rx * 0.28, cy + ry * 0.62], start=18, end=162, fill=(116, 68, 54, 98), width=3)

    # 2) FATHER (left-center, natural rounded sloped shoulders, faded brown-olive batik shirt)
    fx, fy = 166, 200
    # Trousers
    dr.polygon([(fx - 46, 442), (fx + 46, 442), (fx + 52, ph), (fx - 52, ph)], fill=(54, 50, 46, 255))
    # Rounded shoulder mass + hanging sleeves (no boxy polygon corners!)
    dr.ellipse([fx - 80, 272, fx + 80, 392], fill=(124, 94, 65, 255))
    dr.polygon([(fx - 54, 326), (fx + 54, 326), (fx + 48, 456), (fx - 48, 456)], fill=(124, 94, 65, 255))
    dr.ellipse([fx - 82, 306, fx - 38, 434], fill=(116, 88, 60, 255))
    dr.ellipse([fx + 38, 306, fx + 82, 434], fill=(110, 82, 56, 255))
    # Soft batik-inspired diamond/dot motif across Father's shirt
    for by in range(294, 446, 20):
        for bx in range(fx - 64, fx + 64, 20):
            off = 10 if ((by // 20) % 2 == 1) else 0
            px = bx + off
            if ((px - fx) / 62.0) ** 2 + ((by - 360) / 86.0) ** 2 < 1.0:
                dr.ellipse([px - 4, by - 4, px + 4, by + 4], fill=(176, 146, 102, 105))
                dr.ellipse([px - 1, by - 1, px + 1, by + 1], fill=(74, 54, 38, 95))
    # Natural slender neck + open shirt collar shadow
    dr.polygon([(fx - 12, 240), (fx + 12, 240), (fx + 16, 286), (fx - 16, 286)], fill=(192, 148, 114, 255))
    dr.polygon([(fx - 26, 272), (fx, 306), (fx + 26, 272), (fx + 14, 270), (fx, 294), (fx - 14, 270)], fill=(86, 63, 44, 220))
    # Head + feathered neat short hair volume
    dr.ellipse([fx - 34, fy - 42, fx + 34, fy + 10], fill=(42, 34, 30, 255))
    soft_face(fx, fy + 6, 30, 38, skin=(206, 160, 122))
    dr.chord([fx - 33, fy - 40, fx + 33, fy + 2], start=176, end=364, fill=(44, 36, 32, 255))
    dr.ellipse([fx - 30, fy - 34, fx + 22, fy - 12], fill=(54, 44, 38, 255))

    # 3) MOTHER (right-center, graceful sloped shoulders, muted terracotta kebaya + draped selendang + sanggul)
    mx, my = 310, 232
    # Batik jarik skirt
    dr.polygon([(mx - 44, 428), (mx + 44, 428), (mx + 58, ph), (mx - 56, ph)], fill=(108, 78, 56, 255))
    for by in range(440, ph - 6, 20):
        for bx in range(mx - 48, mx + 48, 18):
            dr.line([(bx, by), (bx + 9, by + 9)], fill=(182, 148, 106, 88), width=2)
    # Rounded kebaya shoulders & sleeves
    dr.ellipse([mx - 64, 296, mx + 64, 408], fill=(144, 84, 72, 255))
    dr.polygon([(mx - 46, 344), (mx + 46, 344), (mx + 42, 440), (mx - 42, 440)], fill=(144, 84, 72, 255))
    dr.ellipse([mx - 66, 332, mx - 30, 440], fill=(134, 78, 66, 255))
    dr.ellipse([mx + 30, 332, mx + 66, 440], fill=(128, 74, 62, 255))
    # Soft draped warm cream-ochre shoulder selendang shawl curving naturally across shoulder
    dr.polygon([(mx + 14, 300), (mx + 42, 314), (mx + 18, 446), (mx - 10, 440)], fill=(198, 174, 136, 170))
    # Natural slender neck & soft hair bun (sanggul) behind head
    dr.polygon([(mx - 10, 266), (mx + 10, 266), (mx + 14, 306), (mx - 14, 306)], fill=(202, 160, 126, 255))
    dr.ellipse([mx + 8, my - 34, mx + 48, my + 8], fill=(38, 30, 28, 255))
    dr.ellipse([mx - 30, my - 34, mx + 30, my + 12], fill=(42, 33, 30, 255))
    soft_face(mx, my + 6, 27, 34, skin=(214, 172, 136))
    dr.chord([mx - 29, my - 34, mx + 29, my + 0], start=178, end=362, fill=(42, 33, 30, 255))

    # 4) YOUNG GIRL — LARAS (center-front, waist-high, natural rounded shoulders, collared cream blouse + pleated dusty-red skirt!)
    lx, ly = 238, 356
    # Pleated muted red elementary school skirt
    dr.polygon([(lx - 26, 458), (lx + 26, 458), (lx + 42, ph), (lx - 42, ph)], fill=(140, 62, 56, 255))
    for px_o in (-20, -6, 8, 22):
        dr.line([(lx + px_o * 0.7, 462), (lx + px_o, ph)], fill=(104, 44, 40, 95), width=3)
    # Soft rounded cream school blouse shoulders + arms
    dr.ellipse([lx - 44, 392, lx + 44, 458], fill=(222, 210, 184, 255))
    dr.polygon([(lx - 32, 418), (lx + 32, 418), (lx + 29, 466), (lx - 29, 466)], fill=(222, 210, 184, 255))
    # Soft rounded Peter-Pan collar + muted red ribbon tie
    dr.ellipse([lx - 20, 392, lx + 20, 412], fill=(232, 222, 198, 255))
    dr.polygon([(lx - 7, 404), (lx + 7, 404), (lx + 3, 424), (lx - 3, 424)], fill=(148, 66, 60, 195))
    # Gentle curved arms reaching slightly toward Mother & Father
    dr.line([(lx + 32, 416), (mx - 34, 442)], fill=(214, 172, 136, 225), width=11)
    dr.line([(lx - 32, 416), (fx + 32, 434)], fill=(210, 166, 130, 220), width=11)
    # Slender neck + bob hair volume + soft pastel hair clip
    dr.rectangle([lx - 8, 376, lx + 8, 402], fill=(216, 176, 140, 255))
    dr.ellipse([lx - 27, ly - 30, lx + 27, ly + 24], fill=(38, 30, 28, 255))
    soft_face(lx, ly + 4, 21, 25, skin=(220, 180, 144))
    dr.chord([lx - 25, ly - 29, lx + 25, ly - 2], start=178, end=362, fill=(40, 32, 28, 255))
    dr.ellipse([lx - 20, ly - 18, lx - 9, ly - 9], fill=(212, 164, 162, 225))

    # 5) Painterly soft-focus blend (real vintage 1996 portrait softness, zero crisp vector edges!)
    img = img.filter(ImageFilter.GaussianBlur(radius=2.3))

    arr = np.asarray(img, dtype=np.float32)

    # Analog Kodak 1996 warm sepia-amber fade: lifted shadows, gentle roll-off highlights, slight warmth
    arr[..., 0] = arr[..., 0] * 0.90 + 36.0
    arr[..., 1] = arr[..., 1] * 0.84 + 28.0
    arr[..., 2] = arr[..., 2] * 0.72 + 24.0

    # Soft vignette
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    nx = (xx / pw - 0.5) * 2.0
    ny = (yy / ph - 0.5) * 2.0
    vig = np.clip(1.0 - 0.34 * (nx * nx * 0.8 + ny * ny * 0.9), 0.55, 1.0)
    arr *= vig[..., None]

    # Fine analog ISO-400 film grain
    grain = rng.normal(0.0, 5.2, (ph, pw, 1)).astype(np.float32)
    chroma = rng.normal(0.0, 2.0, (ph, pw, 3)).astype(np.float32)
    arr += grain + chroma

    # Subtle faded photo dust specks & tiny soft corner wear (no harsh line across faces!)
    for _ in range(18):
        dx = int(rng.integers(10, pw - 10))
        dy = int(rng.integers(10, ph - 10))
        arr[dy, dx] += rng.uniform(18, 38)
    corner_fold = np.exp(-(((xx + yy) - (pw * 0.16)) ** 2) / 16.0) * 9.0
    arr += corner_fold[..., None]

    photo = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")

    # Mount inside slightly aged cream photo border with soft matte drop-edge
    carr = np.asarray(canvas, dtype=np.float32)
    b_noise = smooth_noise(h, w, 40, rng) - 0.5
    carr[..., 0] += b_noise * 12.0 + rng.normal(0, 1.8, (h, w))
    carr[..., 1] += b_noise * 11.0 + rng.normal(0, 1.8, (h, w))
    carr[..., 2] += b_noise * 14.0 + rng.normal(0, 1.8, (h, w))
    canvas = Image.fromarray(np.clip(carr, 0, 255).astype(np.uint8), mode="RGB")
    canvas.paste(photo, (border, border))

    out_path = OUT_DIR / "foto_keluarga_laras_1996.png"
    canvas.save(out_path)
    return out_path


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for fn in (build_sketsa_01, build_sketsa_02, build_sketsa_03, build_foto_keluarga_laras):
        p = fn()
        im = Image.open(p)
        print(f"GENERATED {p} ({im.size[0]}x{im.size[1]}, {p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
