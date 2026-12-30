"""Generate 3-layer asymmetrical Central Java caldera mountain vista rings (v2)
with dramatic high-to-low natural drama (soaring stratovolcano massif vs broad
deep valley saddles) and distinct aerial-perspective color/haze separation:

  - Layer1_Foothills_Q0..Q3 : Dark lush rainforest foothills (Y = 85..245)
  - TreelineCrest_Q0..Q3    : Seamless jagged rainforest + cemara crest ribbon (clean alpha top!)
  - Layer2_MidSpurs_Q0..Q3  : Misty olive-pine overlapping mountain spurs (Y = 145..410)
  - Layer3_FarVolcano_Q0..Q3: Towering hazy slate-blue stratovolcano massif (Y = 175..780)

All 16 MeshParts stay well under Roblox's 2048-stud limit (~6,900 tris total).
"""

from __future__ import annotations

import json
import math
import struct
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from generate_material_variants_1996 import fbm, hex_to_rgb, lerp_rgb, tileable_voronoi

TEX_OUT = ROOT_DIR / "build" / "textures" / "valley_vista"
MESH_OUT = ROOT_DIR / "build" / "meshes" / "valley_vista_mountains_v2_1996.glb"


# =============================================================================
# 1. THREE CLEARLY SEPARATED AERIAL-PERSPECTIVE FOREST TEXTURES (1024x1024)
# =============================================================================
def make_3layer_textures(rng: np.random.Generator):
    sz = 1024
    f1, _, cid = tileable_voronoi(sz, 30, rng, jitter=0.90)
    f1_fine, _, _ = tileable_voronoi(sz, 64, rng, jitter=0.92)
    macro = fbm(sz, [(3, 0.45), (6, 0.35), (12, 0.20)], rng)
    mid = fbm(sz, [(14, 0.45), (28, 0.35), (56, 0.20)], rng)
    # Break regular canopy cells with irregular dark patch clusters & volcanic rain gullies
    clump = fbm(sz, [(8, 0.50), (18, 0.32), (36, 0.18)], rng)
    # Organic rain gullies: warped by multi-scale fBm so slopes never read like regular vertical stripes!
    xs = np.linspace(0.0, 2.0 * math.pi, sz, endpoint=False, dtype=np.float32)[None, :]
    ys = np.linspace(0.0, 2.0 * math.pi, sz, endpoint=False, dtype=np.float32)[:, None]
    warp_n = fbm(sz, [(4, 0.50), (8, 0.30), (16, 0.20)], rng)
    gully_n = fbm(sz, [(6, 0.45), (12, 0.35), (24, 0.20)], rng)
    gully_s = (
        0.5
        + 0.22 * np.sin(xs * 9.0 + warp_n * 5.2 + np.sin(ys * 2.0) * 1.1)
        + 0.14 * np.sin(xs * 19.0 - warp_n * 3.8 + 1.3)
    )
    gully = np.clip(gully_s * 0.42 + gully_n * 0.58, 0.0, 1.0)
    gully_shade = np.clip((0.50 - gully) * 1.65, 0.0, 0.58)
    gully_rock = np.clip((gully - 0.72) * 2.6, 0.0, 0.48) * np.clip((macro - 0.45) * 2.2, 0.0, 1.0)

    crown_big = np.clip(1.0 - f1 * 1.38, 0.0, 1.0) ** 0.85
    crown_small = np.clip(1.0 - f1_fine * 1.35, 0.0, 1.0) ** 0.88
    canopy_h = np.clip(crown_big * 0.34 + crown_small * 0.22 + clump * 0.28 + mid * 0.16, 0.0, 1.0)

    # Layer 1 base: Rich dark humid Central Java rainforest (highest contrast & organic breakup)
    c_deep = hex_to_rgb("#142116")
    c_base = hex_to_rgb("#223823")
    c_mid = hex_to_rgb("#314C2F")
    c_sun = hex_to_rgb("#45613D")
    c_rock = hex_to_rgb("#3B413E")

    l1 = lerp_rgb(c_deep, c_base, np.clip(canopy_h * 1.18, 0.0, 1.0))
    l1 = lerp_rgb(l1, c_mid, np.clip((clump * 0.55 + crown_big * 0.25 + cid * 0.20 - 0.30) * 1.5, 0.0, 0.90))
    l1 = lerp_rgb(l1, c_sun, np.clip((crown_small * 0.42 + macro * 0.38 + clump * 0.20 - 0.58) * 2.1, 0.0, 0.58))
    l1 = l1 * (1.0 - gully_shade[..., None] * 0.24)
    l1 = l1 * (0.80 + 0.36 * macro[..., None])
    cliff_mask = np.clip((macro - 0.68) * 3.4, 0.0, 0.52) * np.clip((clump - 0.42) * 2.1, 0.0, 1.0)
    l1 = lerp_rgb(l1, c_rock, np.clip(cliff_mask + gully_rock * 0.32, 0.0, 0.55))

    # Layer 2: Misty mid-distance olive-slate forest (distinct mid value + soft organic shadows)
    mist_l2 = hex_to_rgb("#486061")
    l2 = lerp_rgb(l1, mist_l2, 0.52)
    l2 = l2 * (1.0 - gully_shade[..., None] * 0.12)
    l2 = np.clip(l2 * 1.05, 0.0, 1.0)

    # Layer 3: Far monumental volcano massif (cool slate-blue aerial haze, subtle volcanic ribs!)
    mist_l3 = hex_to_rgb("#607782")
    l3_ridge_col = hex_to_rgb("#495D68")
    l3 = lerp_rgb(l1, mist_l3, 0.80)
    l3 = lerp_rgb(l3, l3_ridge_col, gully_shade * 0.26)
    l3 = lerp_rgb(l3, hex_to_rgb("#788E99"), np.clip((1.0 - ys / (2.0 * math.pi)) * 0.26, 0.0, 0.26))
    l3 = np.clip(l3 * 1.08, 0.0, 1.0)

    TEX_OUT.mkdir(parents=True, exist_ok=True)
    p1 = TEX_OUT / "mountain_l1_dark_green.png"
    p2 = TEX_OUT / "mountain_l2_mid_mist.png"
    p3 = TEX_OUT / "mountain_l3_far_slate.png"
    Image.fromarray((np.clip(l1, 0.0, 1.0) * 255).astype(np.uint8), "RGB").save(p1)
    Image.fromarray((l2 * 255).astype(np.uint8), "RGB").save(p2)
    Image.fromarray((l3 * 255).astype(np.uint8), "RGB").save(p3)
    return p1, p2, p3


# =============================================================================
# 2. CLEAN TREELINE CREST RIBBON v2 (ZERO TOP-EDGE WRAP LINE!)
# =============================================================================
def make_treeline_ribbon_v2(rng: np.random.Generator) -> Path:
    w, h = 1024, 256
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)

    for x in range(0, w, 4):
        base_top = int(h * 0.68 + math.sin(x * 0.032) * 10 + math.sin(x * 0.10 + 1.2) * 5)
        d.rectangle([x, base_top, x + 4, h], fill=255)

    def draw_wrapped_circle(cx, cy, rx, ry):
        for ox in (-w, 0, w):
            d.ellipse([cx + ox - rx, cy - ry, cx + ox + rx, cy + ry], fill=255)

    def draw_wrapped_poly(pts):
        for ox in (-w, 0, w):
            d.polygon([(px + ox, py) for px, py in pts], fill=255)

    for _ in range(150):
        cx = float(rng.integers(0, w))
        if rng.random() < 0.30:
            top_y = float(rng.integers(66, 126))
            base_y = float(h * 0.86)
            tiers = int(rng.integers(5, 8))
            for t in range(tiers):
                ty = top_y + (base_y - top_y) * (t / tiers)
                tw = 10 + t * float(rng.uniform(4.2, 6.2))
                th = (base_y - top_y) / tiers * 1.55
                draw_wrapped_poly([
                    (cx, ty - th * 0.20),
                    (cx - tw * 0.55, ty + th * 0.45),
                    (cx - tw, ty + th * 0.95),
                    (cx + tw, ty + th * 0.95),
                    (cx + tw * 0.55, ty + th * 0.45),
                ])
            draw_wrapped_poly([(cx - 8, base_y - 18), (cx + 8, base_y - 18), (cx + 12, h), (cx - 12, h)])
        else:
            cy = float(rng.integers(104, 158))
            main_r = float(rng.uniform(17, 29))
            for _ in range(int(rng.integers(6, 11))):
                ox = float(rng.uniform(-main_r * 0.95, main_r * 0.95))
                oy = float(rng.uniform(-main_r * 0.52, main_r * 0.36))
                sr = main_r * float(rng.uniform(0.32, 0.56))
                draw_wrapped_circle(cx + ox, cy + oy, sr * 1.15, sr * 0.86)
            draw_wrapped_poly([(cx - main_r * 0.65, cy), (cx + main_r * 0.65, cy), (cx + main_r * 0.95, h), (cx - main_r * 0.95, h)])

    n_break = np.tile(fbm(256, [(16, 0.45), (32, 0.35), (64, 0.20)], rng), (1, 4))
    alpha = np.array(mask.filter(ImageFilter.GaussianBlur(radius=1.8)), dtype=np.float32) / 255.0
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    solid_floor = np.clip((yy - 0.58) / 0.14, 0.0, 1.0)
    alpha = np.maximum(alpha, solid_floor)
    alpha = np.clip(alpha + (n_break - 0.48) * 0.42 * (1.0 - solid_floor), 0.0, 1.0)
    alpha = np.clip((alpha - 0.34) / 0.26, 0.0, 1.0)
    # Hard clean sky margin on top 24 rows so mipmaps/bilinear filtering NEVER wrap bottom pixels!
    alpha[:24, :] = 0.0

    n_tex = np.tile(fbm(256, [(8, 0.55), (24, 0.45)], rng), (1, 4))
    col = lerp_rgb(hex_to_rgb("#2C422B"), hex_to_rgb("#162317"), np.clip(yy * 1.15, 0.0, 1.0))
    col = col * (0.86 + 0.28 * n_tex[..., None])

    rgba = np.dstack([np.clip(col, 0.0, 1.0), alpha])
    out_p = TEX_OUT / "treeline_crest_1996_v2.png"
    Image.fromarray((rgba * 255).astype(np.uint8), "RGBA").save(out_p)
    return out_p


# =============================================================================
# 3. ASYMMETRICAL HIGH-TO-LOW VOLCANIC CALDERA PROFILES (NATURAL!)
# =============================================================================
def _ang_dist(a: float, center_deg: float) -> float:
    c = math.radians(center_deg)
    d = math.atan2(math.sin(a - c), math.cos(a - c))
    return abs(d)


def _gauss_peak(a: float, center_deg: float, width_deg: float, height: float, power: float = 1.65) -> float:
    d = _ang_dist(a, center_deg) / math.radians(width_deg)
    # Concave stratovolcano shoulder shaping (sweeping gentle base -> strong peak!)
    return height * math.exp(-(d ** power))


def height_layer1_foothills(ang: float) -> float:
    """Near dark forested foothills (Y = 58..265): wide low saddles exposing Layers 2 & 3 vs asymmetric knolls."""
    base = 56.0
    hills = (
        _gauss_peak(ang, 214.0, 26.0, 198.0, 1.75)   # WSW high dark jungle shoulder
        + _gauss_peak(ang, 312.0, 32.0, 172.0, 1.65) # NE ridge flank
        + _gauss_peak(ang, 44.0, 24.0, 165.0, 1.80)  # SE knoll
        + _gauss_peak(ang, 148.0, 22.0, 128.0, 1.70) # SSW low spur
        + _gauss_peak(ang, 282.0, 20.0, 36.0, 2.0)   # Tiny framing rise next to low N gap
        + _gauss_peak(ang, 178.0, 18.0, 88.0, 1.9)   # West edge bump
        + 9.0 * math.sin(3.0 * ang + 0.6)
        + 6.0 * math.sin(8.0 * ang - 1.1)
    )
    return max(54.0, min(285.0, base + hills))


def height_layer2_midspurs(ang: float) -> float:
    """Mid-distance misty mountain spurs (Y = 102..455): tall staggered ridges cutting across Layer 1 gaps."""
    base = 98.0
    spurs = (
        _gauss_peak(ang, 192.0, 24.0, 282.0, 1.50)   # West towering mid-spur
        + _gauss_peak(ang, 298.0, 28.0, 326.0, 1.45) # NNE sweeping flank beside Gunung Jagad
        + _gauss_peak(ang, 358.0, 25.0, 248.0, 1.55) # East headland stepping under ENE Massif
        + _gauss_peak(ang, 92.0, 30.0, 268.0, 1.55)  # South broad ridge filling L1 gap!
        + _gauss_peak(ang, 26.0, 18.0, 148.0, 1.75)  # ESE overlapping shoulder
        + _gauss_peak(ang, 142.0, 18.0, 122.0, 1.80) # SSW ridge
        + 12.0 * math.sin(5.0 * ang + 1.4)
        + 7.0 * math.sin(11.0 * ang + 0.2)
    )
    return max(100.0, min(490.0, base + spurs))


def height_layer3_farvolcano(ang: float) -> float:
    """Far monumental volcanic caldera (Y = 132..885):
    Dramatic asymmetrical skyline: 1 giant towering Javanese stratovolcano ("Gunung Jagad")
    with a natural notched volcanic summit (NO flat clamping!), 1 rugged twin-ridge massif,
    1 distant southern dome, and wide deep open saddles between them!
    Angle convention: 0=+X(East), 90=+Z(South), 180=-X(West), 270=-Z(North).
    """
    base = 128.0
    peaks = (
        # HERO PEAK #1: Giant soaring stratovolcano ("Gunung Jagad") at 252 deg NNW (~885 studs!)
        _gauss_peak(ang, 252.0, 29.0, 790.0, 1.24)
        + _gauss_peak(ang, 224.0, 17.0, 275.0, 1.55)  # asymmetric parasitic cone shoulder
        + _gauss_peak(ang, 274.0, 16.0, 195.0, 1.60)  # eastern volcanic buttress
        - _gauss_peak(ang, 251.5, 4.8, 38.0, 2.10)    # subtle volcanic crater notch at summit!
        # HERO PEAK #2: Secondary rugged twin-ridged massif down the village road (344 deg ENE, ~615 studs)
        + _gauss_peak(ang, 344.0, 27.0, 485.0, 1.44)
        + _gauss_peak(ang, 18.0, 20.0, 255.0, 1.65)   # sweeping east flank
        - _gauss_peak(ang, 348.0, 5.5, 24.0, 2.0)     # ridge notch
        # PEAK #3: Distant lower dome to the SSW (118 deg, ~430 studs)
        + _gauss_peak(ang, 118.0, 28.0, 305.0, 1.60)
        # Subtle secondary distant hump WNW (172 deg)
        + _gauss_peak(ang, 170.0, 19.0, 185.0, 1.70)
        # Organic craggy ridge breakup (subtle, NOT uniform sawtooth!)
        + 15.0 * math.sin(6.0 * ang + 0.8)
        + 9.0 * math.sin(13.0 * ang - 1.2)
    )
    return max(130.0, min(1060.0, base + peaks))


def build_ridge_quadrant(
    q_idx: int,
    n_arc: int,
    r_inner_x: float, r_inner_z: float,
    r_crest_x: float, r_crest_z: float,
    r_outer_x: float, r_outer_z: float,
    y_base: float,
    height_fn,
    uv_tile_arc: float,
    uv_tile_rad: float,
    seed_off: float,
):
    ang_pad = math.radians(1.5)
    a0 = q_idx * (math.pi * 0.5) - ang_pad
    a1 = (q_idx + 1) * (math.pi * 0.5) + ang_pad
    angs = np.linspace(a0, a1, n_arc + 1)

    profile = [
        (0.00, 0.00, 0.00),
        (0.14, 0.20, 0.05),
        (0.29, 0.48, 0.07),
        (0.42, 0.80, 0.05),
        (0.54, 1.00, 0.00),
        (0.68, 0.78, 0.04),
        (0.84, 0.36, 0.04),
        (1.00, 0.00, 0.00),
    ]
    n_rad = len(profile)

    verts = []
    uvs = []
    for a in angs:
        ca, sa = math.cos(a), math.sin(a)
        crest_h = height_fn(a)
        u = (a / (2.0 * math.pi)) * uv_tile_arc
        rad_wobble = 1.0 + 0.048 * math.sin(3.0 * a + seed_off) + 0.028 * math.sin(7.0 * a - seed_off)

        for j, (t_r, h_f, jit) in enumerate(profile):
            if t_r <= 0.54:
                s = t_r / 0.54
                rx = r_inner_x + (r_crest_x - r_inner_x) * s
                rz = r_inner_z + (r_crest_z - r_inner_z) * s
            else:
                s = (t_r - 0.54) / 0.46
                rx = r_crest_x + (r_outer_x - r_crest_x) * s
                rz = r_crest_z + (r_outer_z - r_crest_z) * s

            spur = jit * math.sin(13.0 * a + j * 1.15 + seed_off) + (jit * 0.45) * math.sin(23.0 * a - j * 0.8)
            x = ca * rx * rad_wobble
            z = sa * rz * rad_wobble
            y = y_base if (j == 0 or j == n_rad - 1) else y_base + crest_h * max(0.0, h_f + spur)
            verts.append([x, y, z])
            uvs.append([u, t_r * uv_tile_rad])

    verts_arr = np.array(verts, dtype=np.float32)
    uvs_arr = np.array(uvs, dtype=np.float32)
    indices = []
    for i in range(n_arc):
        for j in range(n_rad - 1):
            v00 = i * n_rad + j
            v10 = (i + 1) * n_rad + j
            v01 = i * n_rad + (j + 1)
            v11 = (i + 1) * n_rad + (j + 1)
            indices.extend([v00, v01, v10, v10, v01, v11])

    idx_arr = np.array(indices, dtype=np.uint16)
    norms = np.zeros_like(verts_arr)
    for k in range(0, len(idx_arr), 3):
        ia, ib, ic = idx_arr[k], idx_arr[k + 1], idx_arr[k + 2]
        fn = np.cross(verts_arr[ib] - verts_arr[ia], verts_arr[ic] - verts_arr[ia])
        norms[ia] += fn; norms[ib] += fn; norms[ic] += fn

    if norms[:, 1].mean() < 0:
        for k in range(0, len(idx_arr), 3):
            idx_arr[k + 1], idx_arr[k + 2] = idx_arr[k + 2], idx_arr[k + 1]
        norms = -norms

    norms /= np.maximum(np.linalg.norm(norms, axis=1, keepdims=True), 1e-6)
    return verts_arr, norms, uvs_arr, idx_arr


def build_treeline_quadrant(q_idx: int, n_arc: int, r_crest_x: float, r_crest_z: float, y_base: float, height_fn, ribbon_h: float, seed_off: float):
    ang_pad = math.radians(1.5)
    a0 = q_idx * (math.pi * 0.5) - ang_pad
    a1 = (q_idx + 1) * (math.pi * 0.5) + ang_pad
    angs = np.linspace(a0, a1, n_arc + 1)

    verts, norms, uvs, indices = [], [], [], []
    for a in angs:
        ca, sa = math.cos(a), math.sin(a)
        rad_wobble = 1.0 + 0.048 * math.sin(3.0 * a + seed_off) + 0.028 * math.sin(7.0 * a - seed_off)
        x = ca * r_crest_x * rad_wobble
        z = sa * r_crest_z * rad_wobble
        crest_y = y_base + height_fn(a)
        # Keep v cleanly inset from [0..1] extremes (0.04..0.98) for zero wrap artifacts
        u = (a / (2.0 * math.pi)) * 28.0
        verts.append([x, crest_y - 12.0, z]); norms.append([-ca, 0.25, -sa]); uvs.append([u, 0.98])
        verts.append([x, crest_y + ribbon_h - 12.0, z]); norms.append([-ca, 0.25, -sa]); uvs.append([u, 0.02])

    for i in range(n_arc):
        b0 = i * 2
        indices.extend([b0, b0 + 1, b0 + 2, b0 + 2, b0 + 1, b0 + 3])

    va = np.array(verts, dtype=np.float32)
    na = np.array(norms, dtype=np.float32)
    na /= np.maximum(np.linalg.norm(na, axis=1, keepdims=True), 1e-6)
    return va, na, np.array(uvs, dtype=np.float32), np.array(indices, dtype=np.uint16)


def write_glb(items: list[tuple[str, int, tuple]], out_path: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    blob = bytearray()
    bvs, accs, meshes, nodes = [], [], [], []

    def add(data: bytes, target: int) -> int:
        while len(blob) % 4 != 0: blob.append(0)
        off = len(blob); blob.extend(data)
        bvs.append({"buffer": 0, "byteOffset": off, "byteLength": len(data), "target": target})
        return len(bvs) - 1

    for idx_m, (name, mat_idx, (pos, norm, uv, idx)) in enumerate(items):
        center = (pos.min(axis=0) + pos.max(axis=0)) * 0.5
        lp = (pos - center).astype(np.float32)
        bp, bn, bu, bi = add(lp.tobytes(), 34962), add(norm.tobytes(), 34962), add(uv.tobytes(), 34962), add(idx.tobytes(), 34963)
        ap = len(accs); accs.append({"bufferView": bp, "componentType": 5126, "count": len(lp), "type": "VEC3", "min": [float(v) for v in lp.min(axis=0)], "max": [float(v) for v in lp.max(axis=0)]})
        an = len(accs); accs.append({"bufferView": bn, "componentType": 5126, "count": len(norm), "type": "VEC3"})
        au = len(accs); accs.append({"bufferView": bu, "componentType": 5126, "count": len(uv), "type": "VEC2"})
        ai = len(accs); accs.append({"bufferView": bi, "componentType": 5123, "count": len(idx), "type": "SCALAR", "min": [int(idx.min())], "max": [int(idx.max())]})
        meshes.append({"name": name, "primitives": [{"attributes": {"POSITION": ap, "NORMAL": an, "TEXCOORD_0": au}, "indices": ai, "material": mat_idx}]})
        nodes.append({"name": name, "mesh": idx_m, "translation": [float(center[0]), float(center[1]), float(center[2])]})

    gltf = {
        "asset": {"version": "2.0", "generator": "DesaJagadLiya_ValleyVista_v2"},
        "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}],
        "nodes": nodes, "meshes": meshes,
        "materials": [
            {"name": "L1_Foothills", "pbrMetallicRoughness": {"baseColorFactor": [0.16, 0.25, 0.16, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.94}},
            {"name": "L2_MidSpurs", "pbrMetallicRoughness": {"baseColorFactor": [0.24, 0.34, 0.33, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.95}},
            {"name": "L3_FarVolcano", "pbrMetallicRoughness": {"baseColorFactor": [0.34, 0.43, 0.47, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.96}},
            {"name": "TreelineCrest", "alphaMode": "MASK", "alphaCutoff": 0.4, "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [0.16, 0.24, 0.17, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.94}},
        ],
        "buffers": [{"byteLength": len(blob)}], "bufferViews": bvs, "accessors": accs,
    }
    jb = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(jb) % 4 != 0: jb += b" "
    while len(blob) % 4 != 0: blob.append(0)
    total = 12 + 8 + len(jb) + 8 + len(blob)
    with open(out_path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(jb), 0x4E4F534A)); f.write(jb)
        f.write(struct.pack("<II", len(blob), 0x004E4942)); f.write(blob)


def make_contact_sheet(p1: Path, p2: Path, p3: Path, pt: Path) -> Path:
    tw = 256
    sheet = Image.new("RGB", (tw * 4, tw * 2), (24, 30, 36))
    draw = ImageDraw.Draw(sheet)

    for ci, (p, lbl) in enumerate(((p1, "L1 DARK JUNGLE"), (p2, "L2 MISTY SPURS"), (p3, "L3 FAR VOLCANO"))):
        sheet.paste(Image.open(p).resize((tw, tw)), (ci * tw, 0))
        draw.rectangle([ci * tw + 4, 4, ci * tw + 165, 22], fill=(12, 16, 20))
        draw.text((ci * tw + 8, 7), lbl, fill=(240, 238, 228))

    # Full-width natural skyline horizon plot (360° -> 1024px wide, MUCH truer aspect ratio!)
    pw, ph = tw * 4, tw
    plot = Image.new("RGB", (pw, ph), (66, 76, 86))  # overcast sky
    pd = ImageDraw.Draw(plot)
    for x in range(pw):
        ang = (x / pw) * 2.0 * math.pi
        # Convert to angular elevation from center so plot matches real camera view!
        e3 = math.degrees(math.atan(height_layer3_farvolcano(ang) / 1450.0))
        e2 = math.degrees(math.atan(height_layer2_midspurs(ang) / 1080.0))
        e1 = math.degrees(math.atan(height_layer1_foothills(ang) / 810.0))
        y3 = int(ph - 12 - (e3 / 44.0) * (ph - 32))
        y2 = int(ph - 12 - (e2 / 44.0) * (ph - 32))
        y1 = int(ph - 12 - (e1 / 44.0) * (ph - 32))
        pd.line([(x, y3), (x, ph)], fill=(96, 119, 130))
        pd.line([(x, y2), (x, ph)], fill=(62, 89, 86))
        pd.line([(x, y1), (x, ph)], fill=(34, 56, 35))

    # Label compass directions
    for deg, name in ((0, "E"), (90, "S"), (180, "W"), (252, "GUNUNG JAGAD (NNW)"), (344, "ENE MASSIF")):
        lx = int((deg / 360.0) * pw)
        pd.line([(lx, ph - 10), (lx, ph)], fill=(235, 220, 175))
        pd.text((min(pw - 130, max(4, lx - 8)), 6), name, fill=(240, 232, 200))

    sheet.paste(plot, (0, tw))

    # Treeline v2 preview tile (top-right corner)
    tree_rgba = Image.open(pt).resize((tw, tw))
    sky_sq = Image.new("RGBA", (tw, tw), (86, 98, 110, 255))
    sheet.paste(Image.alpha_composite(sky_sq, tree_rgba).convert("RGB"), (tw * 3, 0))
    draw.rectangle([tw * 3 + 4, 4, tw * 3 + 175, 22], fill=(12, 16, 20))
    draw.text((tw * 3 + 8, 7), "TREELINE_V2 (CLEAN TOP)", fill=(240, 238, 228))

    out_p = TEX_OUT / "contact_sheet_v2.png"
    sheet.save(out_p)
    return out_p


def main():
    rng = np.random.default_rng(199607)
    p1, p2, p3 = make_3layer_textures(rng)
    pt = make_treeline_ribbon_v2(rng)

    items = []
    total_tris = 0
    for q in range(4):
        m1 = build_ridge_quadrant(
            q, n_arc=40,
            r_inner_x=730.0, r_inner_z=510.0,
            r_crest_x=890.0, r_crest_z=680.0,
            r_outer_x=1080.0, r_outer_z=860.0,
            y_base=-24.0, height_fn=height_layer1_foothills,
            uv_tile_arc=18.0, uv_tile_rad=3.0, seed_off=0.4,
        )
        total_tris += len(m1[3]) // 3
        items.append((f"Layer1_Foothills_Q{q}", 0, m1))

        mt = build_treeline_quadrant(
            q, n_arc=48,
            r_crest_x=890.0, r_crest_z=680.0,
            y_base=-24.0, height_fn=height_layer1_foothills,
            ribbon_h=48.0, seed_off=0.4,
        )
        total_tris += len(mt[3]) // 3
        items.append((f"TreelineCrest_Q{q}", 3, mt))

        m2 = build_ridge_quadrant(
            q, n_arc=40,
            r_inner_x=960.0, r_inner_z=750.0,
            r_crest_x=1140.0, r_crest_z=930.0,
            r_outer_x=1360.0, r_outer_z=1140.0,
            y_base=-28.0, height_fn=height_layer2_midspurs,
            uv_tile_arc=22.0, uv_tile_rad=3.5, seed_off=1.9,
        )
        total_tris += len(m2[3]) // 3
        items.append((f"Layer2_MidSpurs_Q{q}", 1, m2))

        m3 = build_ridge_quadrant(
            q, n_arc=44,
            r_inner_x=1220.0, r_inner_z=1000.0,
            r_crest_x=1490.0, r_crest_z=1250.0,
            r_outer_x=1760.0, r_outer_z=1480.0,
            y_base=-34.0, height_fn=height_layer3_farvolcano,
            uv_tile_arc=26.0, uv_tile_rad=4.0, seed_off=3.2,
        )
        total_tris += len(m3[3]) // 3
        items.append((f"Layer3_FarVolcano_Q{q}", 2, m3))

    write_glb(items, MESH_OUT)
    sheet_p = make_contact_sheet(p1, p2, p3, pt)
    print(f"OK {MESH_OUT.name} ({MESH_OUT.stat().st_size} bytes, 16 MeshParts, total_tris={total_tris})")
    print(f"Contact sheet: {sheet_p}")


if __name__ == "__main__":
    main()
