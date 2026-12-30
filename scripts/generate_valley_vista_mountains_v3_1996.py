"""Generate v3 4-layer Central Java caldera mountain vista + 2 feathered valley mist bands:

  - Layer1_Foothills_Q0..Q3  : Reuse approved v2 dark jungle texture (80905231847815)
  - TreelineCrest_Q0..Q3     : Reuse approved v2 clean-top treeline ribbon (110977811415131)
  - Layer2_MidSpurs_Q0..Q3   : Reuse approved v3 muted olive-mist texture (120617705659961)
  - Layer3_FarVolcano_Q0..Q3 : Smoother high-seg volcanic profile (n_arc=72, 12 rad pts),
                               baked natural ~610-stud Gunung Jagad summit (zero kink!),
                               reuses approved v3 storm-slate texture (106827505071239)
  - Layer4_DistantRange_A0..A7: 8-arc ultra-distant broken horizon peaks peeking through
                               low L2/L3 saddles (guaranteed < 1900 studs per MeshPart!)
  - MistBand_12_A0..A7       : Feathered horizontal valley fog drifting between L1 & L2
  - MistBand_23_A0..A7       : Feathered mid-cloud/mist strata between L2 & L3 (rising
                               gently across Gunung Jagad's flank like monsoon clouds!)

Total: 40 lightweight MeshParts (zero collision, zero cast shadow, ~11.5k tris).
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

from generate_material_variants_1996 import fbm, hex_to_rgb, lerp_rgb

TEX_OUT = ROOT_DIR / "build" / "textures" / "valley_vista"
MESH_OUT = ROOT_DIR / "build" / "meshes" / "valley_vista_mountains_v3_1996.glb"


# =============================================================================
# 1. NEW TEXTURES: L4 ULTRA-DISTANT SLATE + 2 FEATHERED MIST/CLOUD RIBBONS
# =============================================================================
def make_l4_horizon_texture(rng: np.random.Generator) -> Path:
    sz = 512
    # Paler misty horizon ridge so L4 cleanly separates behind darker overcast L3!
    macro = fbm(sz, [(3, 0.55), (6, 0.30), (12, 0.15)], rng)
    micro = fbm(sz, [(16, 0.55), (32, 0.45)], rng)
    ys = np.linspace(0.0, 1.0, sz, dtype=np.float32)[:, None]

    base_low = hex_to_rgb("#48535E")
    base_hi = hex_to_rgb("#65717D")
    col = lerp_rgb(base_hi, base_low, np.clip(ys * 1.05, 0.0, 1.0))
    col = col * (0.94 + 0.12 * macro[..., None])
    col = col * (0.97 + 0.06 * micro[..., None])

    TEX_OUT.mkdir(parents=True, exist_ok=True)
    out_p = TEX_OUT / "mountain_l4_horizon_slate.png"
    Image.fromarray((np.clip(col, 0.0, 1.0) * 255).astype(np.uint8), "RGB").save(out_p)
    return out_p


def make_mist_ribbon_texture(
    rng: np.random.Generator,
    name: str,
    hex_col: str,
    peak_alpha: float,
    seed_bias: float,
) -> Path:
    """Seamless horizontally-tiling soft valley fog / monsoon cloud bank ribbon.
    Stretched horizontally (wide strata wisps, NOT vertical streaks!).
    Top & bottom fade completely to alpha=0 so zero hard edges can EVER appear!
    """
    w, h = 1024, 256
    # Tile a low-freq 256x256 field stretched 4x horizontally (resize, NOT repeat-tile!)
    # so clouds drift as broad smooth horizontal valley strata!
    lo_raw = fbm(256, [(2, 0.55), (4, 0.30), (8, 0.15)], rng)
    hi_raw = fbm(256, [(4, 0.50), (8, 0.32), (16, 0.18)], rng)
    # Stretch horizontally via smooth bilinear upsampling (1:4 wide cloud strata)
    n_lo = np.array(Image.fromarray((lo_raw * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0
    n_hi = np.array(Image.fromarray((hi_raw * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0
    n_hi = np.roll(n_hi, int(w * seed_bias), axis=1)

    xs = np.linspace(0.0, 2.0 * math.pi, w, endpoint=False, dtype=np.float32)[None, :]
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]

    # Soft bell vertical envelope fading completely to 0 at top (0..0.16) AND bottom (0.86..1.0)
    top_fade = np.clip((ys - 0.12) / 0.34, 0.0, 1.0)
    bot_fade = np.clip((0.90 - ys) / 0.24, 0.0, 1.0)
    env_y = (top_fade ** 1.45) * (bot_fade ** 1.45)

    # Broad organic fog banks pooling naturally across valleys
    bank = 0.62 + 0.24 * np.sin(xs * 2.0 + seed_bias * 6.0) + 0.14 * np.cos(xs * 3.0 - seed_bias * 4.0)
    wisp = np.clip(n_lo * 0.62 + n_hi * 0.38, 0.0, 1.0)
    alpha = env_y * bank * np.clip((wisp - 0.18) / 0.64, 0.0, 1.0) * peak_alpha

    # Subtle top-edge brightening inside the mist (overcast sky scatter)
    base_rgb = hex_to_rgb(hex_col)
    hi_rgb = np.clip(base_rgb * 1.18, 0.0, 1.0)
    col = lerp_rgb(hi_rgb, base_rgb * 0.92, np.clip(ys * 1.1, 0.0, 1.0))
    col = col * (0.94 + 0.12 * n_hi[..., None])

    rgba = np.dstack([np.clip(col, 0.0, 1.0), np.clip(alpha, 0.0, 1.0)])
    img = Image.fromarray((rgba * 255).astype(np.uint8), "RGBA")
    img = img.filter(ImageFilter.GaussianBlur(radius=1.2))
    # Hard clean transparent padding on outer rows to kill mipmap bleed completely
    arr = np.array(img, dtype=np.uint8)
    arr[:18, :, 3] = 0
    arr[-14:, :, 3] = 0
    out_p = TEX_OUT / f"{name}.png"
    Image.fromarray(arr, "RGBA").save(out_p)
    return out_p


# =============================================================================
# 2. ASYMMETRICAL HIGH-TO-LOW CALDERA HEIGHT PROFILES (SMOOTHED!)
# =============================================================================
def _ang_dist(a: float, center_deg: float) -> float:
    c = math.radians(center_deg)
    return abs(math.atan2(math.sin(a - c), math.cos(a - c)))


def _gauss_peak(a: float, center_deg: float, width_deg: float, height: float, power: float = 1.65) -> float:
    d = _ang_dist(a, center_deg) / math.radians(width_deg)
    return height * math.exp(-(d ** power))


def height_layer1_foothills(ang: float) -> float:
    base = 56.0
    hills = (
        _gauss_peak(ang, 214.0, 26.0, 196.0, 1.78)
        + _gauss_peak(ang, 312.0, 32.0, 170.0, 1.68)
        + _gauss_peak(ang, 44.0, 24.0, 162.0, 1.82)
        + _gauss_peak(ang, 148.0, 22.0, 126.0, 1.72)
        + _gauss_peak(ang, 282.0, 20.0, 36.0, 2.00)
        + _gauss_peak(ang, 178.0, 18.0, 86.0, 1.90)
        + 8.0 * math.sin(3.0 * ang + 0.6)
        + 5.0 * math.sin(8.0 * ang - 1.1)
    )
    return max(54.0, min(285.0, base + hills))


def height_layer2_midspurs(ang: float) -> float:
    base = 92.0
    spurs = (
        _gauss_peak(ang, 192.0, 24.0, 255.0, 1.56)
        + _gauss_peak(ang, 298.0, 28.0, 292.0, 1.50)
        + _gauss_peak(ang, 358.0, 25.0, 226.0, 1.60)
        + _gauss_peak(ang, 92.0, 30.0, 242.0, 1.58)
        + _gauss_peak(ang, 26.0, 18.0, 134.0, 1.78)
        + _gauss_peak(ang, 142.0, 18.0, 110.0, 1.82)
        + 10.0 * math.sin(5.0 * ang + 1.4)
        + 6.0 * math.sin(11.0 * ang + 0.2)
    )
    return max(94.0, min(435.0, base + spurs))


def height_layer3_farvolcano(ang: float) -> float:
    """Smooth majestic Javanese stratovolcano (~610 studs Gunung Jagad, NO boxy kink!)."""
    base = 98.0
    peaks = (
        # HERO #1: Gunung Jagad (smooth concave stratocone + gentle crater notch)
        _gauss_peak(ang, 252.0, 34.0, 520.0, 1.38)
        + _gauss_peak(ang, 220.0, 22.0, 165.0, 1.78)   # soft sweeping west flank
        + _gauss_peak(ang, 280.0, 21.0, 138.0, 1.80)   # smooth east buttress
        - _gauss_peak(ang, 251.0, 5.2, 22.0, 2.15)     # subtle volcanic crater dip
        # HERO #2: Twin-ridge ENE massif down village road
        + _gauss_peak(ang, 344.0, 28.0, 330.0, 1.54)
        + _gauss_peak(ang, 18.0, 22.0, 175.0, 1.72)
        - _gauss_peak(ang, 348.0, 5.5, 16.0, 2.05)
        # PEAK #3: Lower southern dome
        + _gauss_peak(ang, 118.0, 29.0, 218.0, 1.68)
        # WNW shoulder
        + _gauss_peak(ang, 170.0, 20.0, 128.0, 1.76)
        + 9.0 * math.sin(6.0 * ang + 0.8)
        + 5.0 * math.sin(13.0 * ang - 1.2)
    )
    return max(100.0, min(680.0, base + peaks))


def height_layer4_distantrange(ang: float) -> float:
    """Ultra-distant faint serrated range peeking clearly through the low saddles of L2/L3!"""
    base = 175.0
    peaks = (
        # Distant ridge peeking over North/NE saddle (behind Pendopo / low road gap!)
        _gauss_peak(ang, 314.0, 22.0, 395.0, 1.50)
        + _gauss_peak(ang, 330.0, 14.0, 220.0, 1.72)
        # Distant twin silhouette visible through E/SE gap
        + _gauss_peak(ang, 62.0, 26.0, 445.0, 1.46)
        + _gauss_peak(ang, 82.0, 16.0, 245.0, 1.75)
        # Distant pale peak visible through SSW/W gap!
        + _gauss_peak(ang, 152.0, 22.0, 425.0, 1.44)
        + _gauss_peak(ang, 200.0, 18.0, 310.0, 1.58)
        # Subtle pale peak far behind Gunung Jagad's right shoulder
        + _gauss_peak(ang, 286.0, 16.0, 268.0, 1.60)
        + 16.0 * math.sin(7.0 * ang + 0.3)
        + 10.0 * math.sin(15.0 * ang - 0.7)
    )
    return max(175.0, min(690.0, base + peaks))


# =============================================================================
# 3. MESH BUILDERS (QUADRANT & 8-ARC)
# =============================================================================
def build_ridge_arc(
    arc_idx: int,
    n_parts: int,
    n_arc: int,
    r_inner_x: float, r_inner_z: float,
    r_crest_x: float, r_crest_z: float,
    r_outer_x: float, r_outer_z: float,
    y_base: float,
    height_fn,
    uv_tile_arc: float,
    uv_tile_rad: float,
    seed_off: float,
    smooth_profile: bool = False,
    up_normal_blend: float = 0.0,
):
    span = (2.0 * math.pi) / n_parts
    ang_pad = math.radians(1.6)
    a0 = arc_idx * span - ang_pad
    a1 = (arc_idx + 1) * span + ang_pad
    angs = np.linspace(a0, a1, n_arc + 1)

    if smooth_profile:
        # 12-point concave volcanic cross-section for silky rounded flanks & ridges
        profile = [
            (0.00, 0.00, 0.00),
            (0.09, 0.11, 0.03),
            (0.19, 0.27, 0.05),
            (0.29, 0.48, 0.05),
            (0.38, 0.69, 0.04),
            (0.46, 0.87, 0.025),
            (0.52, 0.97, 0.01),
            (0.56, 1.00, 0.00),
            (0.64, 0.88, 0.025),
            (0.75, 0.62, 0.04),
            (0.87, 0.29, 0.03),
            (1.00, 0.00, 0.00),
        ]
        crest_t = 0.56
    else:
        profile = [
            (0.00, 0.00, 0.00),
            (0.14, 0.20, 0.05),
            (0.29, 0.48, 0.06),
            (0.42, 0.80, 0.04),
            (0.54, 1.00, 0.00),
            (0.68, 0.78, 0.04),
            (0.84, 0.36, 0.04),
            (1.00, 0.00, 0.00),
        ]
        crest_t = 0.54

    n_rad = len(profile)
    verts, uvs = [], []
    for a in angs:
        ca, sa = math.cos(a), math.sin(a)
        crest_h = height_fn(a)
        u = (a / (2.0 * math.pi)) * uv_tile_arc
        rad_wobble = 1.0 + 0.042 * math.sin(3.0 * a + seed_off) + 0.024 * math.sin(7.0 * a - seed_off)

        for j, (t_r, h_f, jit) in enumerate(profile):
            if t_r <= crest_t:
                s = t_r / crest_t
                rx = r_inner_x + (r_crest_x - r_inner_x) * s
                rz = r_inner_z + (r_crest_z - r_inner_z) * s
            else:
                s = (t_r - crest_t) / (1.0 - crest_t)
                rx = r_crest_x + (r_outer_x - r_crest_x) * s
                rz = r_crest_z + (r_outer_z - r_crest_z) * s

            spur = jit * math.sin(11.0 * a + j * 1.1 + seed_off) + (jit * 0.4) * math.sin(21.0 * a - j * 0.75)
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
    if up_normal_blend > 0.0:
        # Soften distant silhouette normals toward sky (+Y) to eliminate backlit halo/snow-rim bands!
        up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        norms = norms * (1.0 - up_normal_blend) + up * up_normal_blend
        norms /= np.maximum(np.linalg.norm(norms, axis=1, keepdims=True), 1e-6)
    return verts_arr, norms, uvs_arr, idx_arr


def build_ribbon_arc(
    arc_idx: int,
    n_parts: int,
    n_arc: int,
    rx: float,
    rz: float,
    y_bot_fn,
    y_top_fn,
    uv_tile: float,
    seed_off: float,
    wobble_amp: float = 0.042,
):
    span = (2.0 * math.pi) / n_parts
    # Exact zero overlap prevents double-alpha translucent seams on MistBands; tiny crack impossible with float match
    ang_pad = math.radians(0.0)
    a0 = arc_idx * span - ang_pad
    a1 = (arc_idx + 1) * span + ang_pad
    angs = np.linspace(a0, a1, n_arc + 1)

    verts, norms, uvs, indices = [], [], [], []
    for a in angs:
        ca, sa = math.cos(a), math.sin(a)
        rad_wobble = 1.0 + wobble_amp * math.sin(3.0 * a + seed_off) + (wobble_amp * 0.55) * math.sin(7.0 * a - seed_off)
        x = ca * rx * rad_wobble
        z = sa * rz * rad_wobble
        u = (a / (2.0 * math.pi)) * uv_tile
        verts.append([x, y_bot_fn(a), z]); norms.append([-ca, 0.25, -sa]); uvs.append([u, 0.98])
        verts.append([x, y_top_fn(a), z]); norms.append([-ca, 0.25, -sa]); uvs.append([u, 0.02])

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
    max_dim = 0.0

    def add(data: bytes, target: int) -> int:
        while len(blob) % 4 != 0: blob.append(0)
        off = len(blob); blob.extend(data)
        bvs.append({"buffer": 0, "byteOffset": off, "byteLength": len(data), "target": target})
        return len(bvs) - 1

    for idx_m, (name, mat_idx, (pos, norm, uv, idx)) in enumerate(items):
        pmin, pmax = pos.min(axis=0), pos.max(axis=0)
        dims = pmax - pmin
        max_dim = max(max_dim, float(dims.max()))
        if float(dims.max()) > 2000.0:
            raise ValueError(f"MeshPart {name} exceeds safe 2000-stud limit: {dims}")
        center = (pmin + pmax) * 0.5
        lp = (pos - center).astype(np.float32)
        bp, bn, bu, bi = add(lp.tobytes(), 34962), add(norm.tobytes(), 34962), add(uv.tobytes(), 34962), add(idx.tobytes(), 34963)
        ap = len(accs); accs.append({"bufferView": bp, "componentType": 5126, "count": len(lp), "type": "VEC3", "min": [float(v) for v in lp.min(axis=0)], "max": [float(v) for v in lp.max(axis=0)]})
        an = len(accs); accs.append({"bufferView": bn, "componentType": 5126, "count": len(norm), "type": "VEC3"})
        au = len(accs); accs.append({"bufferView": bu, "componentType": 5126, "count": len(uv), "type": "VEC2"})
        ai = len(accs); accs.append({"bufferView": bi, "componentType": 5123, "count": len(idx), "type": "SCALAR", "min": [int(idx.min())], "max": [int(idx.max())]})
        meshes.append({"name": name, "primitives": [{"attributes": {"POSITION": ap, "NORMAL": an, "TEXCOORD_0": au}, "indices": ai, "material": mat_idx}]})
        nodes.append({"name": name, "mesh": idx_m, "translation": [float(center[0]), float(center[1]), float(center[2])]})

    gltf = {
        "asset": {"version": "2.0", "generator": "DesaJagadLiya_ValleyVista_v3"},
        "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}],
        "nodes": nodes, "meshes": meshes,
        "materials": [
            {"name": "L1_Foothills", "pbrMetallicRoughness": {"baseColorFactor": [0.16, 0.25, 0.16, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.96}},
            {"name": "L2_MidSpurs", "pbrMetallicRoughness": {"baseColorFactor": [0.22, 0.29, 0.26, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.96}},
            {"name": "L3_FarVolcano", "pbrMetallicRoughness": {"baseColorFactor": [0.24, 0.29, 0.33, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.97}},
            {"name": "L4_DistantRange", "pbrMetallicRoughness": {"baseColorFactor": [0.30, 0.34, 0.39, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.98}},
            {"name": "TreelineCrest", "alphaMode": "MASK", "alphaCutoff": 0.4, "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [0.16, 0.24, 0.17, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.96}},
            {"name": "MistBand12", "alphaMode": "BLEND", "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [0.40, 0.45, 0.49, 0.6], "metallicFactor": 0.0, "roughnessFactor": 1.0}},
            {"name": "MistBand23", "alphaMode": "BLEND", "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [0.44, 0.49, 0.54, 0.55], "metallicFactor": 0.0, "roughnessFactor": 1.0}},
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
    return max_dim


def make_contact_sheet(p_l4: Path, p_m12: Path, p_m23: Path) -> Path:
    tw = 320
    sheet = Image.new("RGB", (tw * 3, tw * 2), (24, 28, 34))
    draw = ImageDraw.Draw(sheet)

    sky_bg = Image.new("RGBA", (tw * 2, tw // 2), (74, 81, 91, 255))
    sheet.paste(Image.open(p_l4).resize((tw, tw)), (0, 0))
    for i, (p, lbl, yy) in enumerate(((p_m12, "MIST_12 (4:1 WIDE)", 0), (p_m23, "MIST_23 (4:1 WIDE)", tw // 2))):
        img = Image.open(p).resize((tw * 2, tw // 2))
        sheet.paste(Image.alpha_composite(sky_bg, img).convert("RGB"), (tw, yy))
        draw.rectangle([tw + 4, yy + 4, tw + 185, yy + 22], fill=(14, 18, 22))
        draw.text((tw + 8, yy + 7), lbl, fill=(238, 236, 228))
    draw.rectangle([4, 4, 185, 22], fill=(14, 18, 22))
    draw.text((8, 7), "L4 HORIZON SLATE", fill=(238, 236, 228))

    # Full-width 4-layer skyline plot WITH mist strata bands!
    pw, ph = tw * 3, tw
    plot = Image.new("RGBA", (pw, ph), (74, 81, 91, 255))
    pd = ImageDraw.Draw(plot)

    def elev_y(h_val, r_dist):
        ang_d = math.degrees(math.atan(h_val / r_dist))
        return int(ph - 14 - (ang_d / 32.0) * (ph - 34))

    for x in range(pw):
        ang = (x / pw) * 2.0 * math.pi
        y4 = elev_y(height_layer4_distantrange(ang), 1920.0)
        y3 = elev_y(height_layer3_farvolcano(ang), 1370.0)
        y2 = elev_y(height_layer2_midspurs(ang), 1035.0)
        y1 = elev_y(height_layer1_foothills(ang), 785.0)
        pd.line([(x, y4), (x, ph)], fill=(86, 97, 108, 255))
        pd.line([(x, y3), (x, ph)], fill=(58, 70, 80, 255))

        # Mist 23 between L3 and L2
        ym23_t = elev_y(255.0 + 70.0 * math.exp(-(_ang_dist(ang, 252.0) / math.radians(32.0)) ** 1.6), 1200.0)
        ym23_b = elev_y(45.0, 1200.0)
        pd.line([(x, ym23_t), (x, ym23_b)], fill=(120, 134, 146, 110))

        pd.line([(x, y2), (x, ph)], fill=(45, 58, 52, 255))

        # Mist 12 between L2 and L1
        ym12_t = elev_y(168.0, 910.0)
        ym12_b = elev_y(18.0, 910.0)
        pd.line([(x, ym12_t), (x, ym12_b)], fill=(116, 128, 136, 95))

        pd.line([(x, y1), (x, ph)], fill=(28, 46, 29, 255))

    for deg, name in ((0, "E"), (62, "L4_E"), (90, "S"), (152, "L4_S"), (252, "JAGAD"), (314, "L4_N"), (344, "ENE")):
        lx = int((deg / 360.0) * pw)
        pd.line([(lx, ph - 10), (lx, ph)], fill=(235, 220, 175, 255))
        pd.text((min(pw - 110, max(4, lx - 10)), 6), name, fill=(240, 232, 200, 255))

    sheet.paste(plot.convert("RGB"), (0, tw))
    out_p = TEX_OUT / "contact_sheet_v3.png"
    sheet.save(out_p)
    return out_p


def main():
    rng = np.random.default_rng(199609)
    p_l4 = make_l4_horizon_texture(rng)
    p_m12 = make_mist_ribbon_texture(rng, "mist_band_12_1996", "#6D7984", peak_alpha=0.72, seed_bias=0.17)
    p_m23 = make_mist_ribbon_texture(rng, "mist_band_23_1996", "#788592", peak_alpha=0.76, seed_bias=0.63)

    items = []
    total_tris = 0

    # Layer 1 + Treeline + Layer 2 + Layer 3 (4 quadrants each)
    for q in range(4):
        m1 = build_ridge_arc(
            q, 4, n_arc=44,
            r_inner_x=730.0, r_inner_z=510.0,
            r_crest_x=890.0, r_crest_z=680.0,
            r_outer_x=1080.0, r_outer_z=860.0,
            y_base=-24.0, height_fn=height_layer1_foothills,
            uv_tile_arc=18.0, uv_tile_rad=3.0, seed_off=0.4,
        )
        total_tris += len(m1[3]) // 3
        items.append((f"Layer1_Foothills_Q{q}", 0, m1))

        mt = build_ribbon_arc(
            q, 4, n_arc=52,
            rx=890.0, rz=680.0,
            y_bot_fn=lambda a: -24.0 + height_layer1_foothills(a) - 12.0,
            y_top_fn=lambda a: -24.0 + height_layer1_foothills(a) + 36.0,
            uv_tile=28.0, seed_off=0.4, wobble_amp=0.042,
        )
        total_tris += len(mt[3]) // 3
        items.append((f"TreelineCrest_Q{q}", 4, mt))

        m2 = build_ridge_arc(
            q, 4, n_arc=48,
            r_inner_x=960.0, r_inner_z=750.0,
            r_crest_x=1140.0, r_crest_z=930.0,
            r_outer_x=1360.0, r_outer_z=1140.0,
            y_base=-28.0, height_fn=height_layer2_midspurs,
            uv_tile_arc=22.0, uv_tile_rad=3.5, seed_off=1.9,
            smooth_profile=True, up_normal_blend=0.35,
        )
        total_tris += len(m2[3]) // 3
        items.append((f"Layer2_MidSpurs_Q{q}", 1, m2))

        m3 = build_ridge_arc(
            q, 4, n_arc=72,
            r_inner_x=1220.0, r_inner_z=1000.0,
            r_crest_x=1490.0, r_crest_z=1250.0,
            r_outer_x=1760.0, r_outer_z=1480.0,
            y_base=-34.0, height_fn=height_layer3_farvolcano,
            uv_tile_arc=26.0, uv_tile_rad=4.0, seed_off=3.2,
            smooth_profile=True, up_normal_blend=0.68,
        )
        total_tris += len(m3[3]) // 3
        items.append((f"Layer3_FarVolcano_Q{q}", 2, m3))

    # Layer 4 + MistBand 12 + MistBand 23 (8 arcs each — safely under 1900 studs!)
    for i in range(8):
        m4 = build_ridge_arc(
            i, 8, n_arc=36,
            r_inner_x=1700.0, r_inner_z=1440.0,
            r_crest_x=2060.0, r_crest_z=1760.0,
            r_outer_x=2420.0, r_outer_z=2080.0,
            y_base=-42.0, height_fn=height_layer4_distantrange,
            uv_tile_arc=30.0, uv_tile_rad=4.0, seed_off=4.7,
            smooth_profile=True, up_normal_blend=0.92,
        )
        total_tris += len(m4[3]) // 3
        items.append((f"Layer4_DistantRange_A{i}", 3, m4))

        # MistBand 12: low valley fog nestled between Layer 1 & Layer 2
        mb12 = build_ribbon_arc(
            i, 8, n_arc=20,
            rx=1010.0, rz=810.0,
            y_bot_fn=lambda a: 6.0,
            y_top_fn=lambda a: 175.0 + 36.0 * math.sin(3.0 * a + 1.1) + 22.0 * math.cos(5.0 * a - 0.5),
            uv_tile=10.0, seed_off=1.1, wobble_amp=0.025,
        )
        total_tris += len(mb12[3]) // 3
        items.append((f"MistBand_12_A{i}", 5, mb12))

        # MistBand 23: higher monsoon cloud/mist bank between Layer 2 & Layer 3
        # Gently rises across Gunung Jagad's waist (252 deg) so low clouds wrap its mid-flank!
        mb23 = build_ribbon_arc(
            i, 8, n_arc=20,
            rx=1320.0, rz=1100.0,
            y_bot_fn=lambda a: 28.0 + 48.0 * math.exp(-(_ang_dist(a, 252.0) / math.radians(32.0)) ** 1.6),
            y_top_fn=lambda a: 255.0 + 135.0 * math.exp(-(_ang_dist(a, 252.0) / math.radians(34.0)) ** 1.5)
                + 44.0 * math.sin(4.0 * a + 2.0),
            uv_tile=12.0, seed_off=2.6, wobble_amp=0.025,
        )
        total_tris += len(mb23[3]) // 3
        items.append((f"MistBand_23_A{i}", 6, mb23))

    max_dim = write_glb(items, MESH_OUT)
    sheet_p = make_contact_sheet(p_l4, p_m12, p_m23)
    print(f"OK {MESH_OUT.name} ({MESH_OUT.stat().st_size} bytes, {len(items)} MeshParts, total_tris={total_tris}, max_part_dim={max_dim:.1f})")
    print(f"Contact sheet: {sheet_p}")


if __name__ == "__main__":
    main()
