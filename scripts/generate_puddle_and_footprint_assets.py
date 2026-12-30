"""Generate ultra-realistic organic RainPuddle meshes (GLB) + soaked wet-rim decal
+ realistic alternating Left/Right boot & eerie bare human footprint decals for
Desa Jagad Liya (1996).

Outputs:
  - build/meshes/rain_puddles_organic_1996.glb  (3 closed-solid organic flat MeshParts)
  - build/textures/puddles_footprints/decal_puddle_wetrim_1996.png
  - build/textures/puddles_footprints/decal_footprint_boot_L_1996.png
  - build/textures/puddles_footprints/decal_footprint_boot_R_1996.png
  - build/textures/puddles_footprints/decal_footprint_bare_L_1996.png
  - build/textures/puddles_footprints/decal_footprint_bare_R_1996.png
  - build/textures/puddles_footprints/contact_sheet.png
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

TEX_OUT = ROOT_DIR / "build" / "textures" / "puddles_footprints"
MESH_OUT = ROOT_DIR / "build" / "meshes" / "rain_puddles_organic_1996.glb"


# =============================================================================
# 1. PURE-PYTHON CLOSED-SOLID ORGANIC PUDDLE GLB BUILDER (glTF 2.0)
# =============================================================================
def build_organic_puddle_mesh(harmonics: list[tuple[int, float, float]], aspect_x: float, aspect_z: float, n_segs: int = 48, thickness: float = 0.025):
    """Build a closed-solid outward-normal extruded amorphous polygon centered at origin."""
    angles = np.linspace(0.0, 2.0 * math.pi, n_segs, endpoint=False)
    radii = np.ones(n_segs, dtype=np.float32) * 0.42
    for freq, amp, phase in harmonics:
        radii += amp * np.sin(freq * angles + phase)
    radii = np.clip(radii, 0.16, 0.56)

    px = np.cos(angles) * radii * aspect_x
    pz = np.sin(angles) * radii * aspect_z
    # Normalize max extent to ~1.0m diameter so Studio scales cleanly
    max_ext = max(float(np.abs(px).max()), float(np.abs(pz).max())) * 2.0
    px /= max_ext
    pz /= max_ext

    y_top = thickness * 0.5
    y_bot = -thickness * 0.5

    # Separate top/bottom/side verts for crisp flat shading normals
    positions = []
    normals = []
    uvs = []
    indices = []

    def add_v(x, y, z, nx, ny, nz, u, v):
        idx = len(positions)
        positions.append((float(x), float(y), float(z)))
        normals.append((float(nx), float(ny), float(nz)))
        uvs.append((float(u), float(v)))
        return idx

    # Top face fan (CCW when viewed from +Y => normal +Y)
    tc = add_v(0.0, y_top, 0.0, 0.0, 1.0, 0.0, 0.5, 0.5)
    t_ring = [add_v(px[i], y_top, pz[i], 0.0, 1.0, 0.0, px[i] + 0.5, pz[i] + 0.5) for i in range(n_segs)]
    for i in range(n_segs):
        j = (i + 1) % n_segs
        # (tc, t_ring[j], t_ring[i]) gives +Y cross product for XZ right-handed coords
        indices.extend([tc, t_ring[j], t_ring[i]])

    # Bottom face fan (normal -Y)
    bc = add_v(0.0, y_bot, 0.0, 0.0, -1.0, 0.0, 0.5, 0.5)
    b_ring = [add_v(px[i], y_bot, pz[i], 0.0, -1.0, 0.0, px[i] + 0.5, pz[i] + 0.5) for i in range(n_segs)]
    for i in range(n_segs):
        j = (i + 1) % n_segs
        indices.extend([bc, b_ring[i], b_ring[j]])

    # Side skirt (outward normals)
    for i in range(n_segs):
        j = (i + 1) % n_segs
        dx = float(px[j] - px[i])
        dz = float(pz[j] - pz[i])
        # Outward normal for CCW ring in XZ (angle increasing from +X toward +Z)
        nx, nz = dz, -dx
        ln = math.sqrt(nx * nx + nz * nz) or 1.0
        nx, nz = nx / ln, nz / ln
        # Ensure outward from center
        mx, mz = (px[i] + px[j]) * 0.5, (pz[i] + pz[j]) * 0.5
        if nx * mx + nz * mz < 0:
            nx, nz = -nx, -nz

        v0 = add_v(px[i], y_top, pz[i], nx, 0.0, nz, i / n_segs, 1.0)
        v1 = add_v(px[j], y_top, pz[j], nx, 0.0, nz, (i + 1) / n_segs, 1.0)
        v2 = add_v(px[j], y_bot, pz[j], nx, 0.0, nz, (i + 1) / n_segs, 0.0)
        v3 = add_v(px[i], y_bot, pz[i], nx, 0.0, nz, i / n_segs, 0.0)
        indices.extend([v0, v1, v2, v0, v2, v3])

    pos_arr = np.array(positions, dtype=np.float32)
    norm_arr = np.array(normals, dtype=np.float32)
    uv_arr = np.array(uvs, dtype=np.float32)
    idx_arr = np.array(indices, dtype=np.uint16)
    return pos_arr, norm_arr, uv_arr, idx_arr, (px, pz)


def write_glb(meshes: list[tuple[str, tuple]], out_path: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    blob = bytearray()
    buffer_views = []
    accessors = []
    gltf_meshes = []
    gltf_nodes = []

    def append_bytes(data: bytes, target: int) -> int:
        while len(blob) % 4 != 0:
            blob.append(0)
        offset = len(blob)
        blob.extend(data)
        bv_idx = len(buffer_views)
        buffer_views.append({
            "buffer": 0,
            "byteOffset": offset,
            "byteLength": len(data),
            "target": target,
        })
        return bv_idx

    for m_idx, (name, (pos, norm, uv, idx, _)) in enumerate(meshes):
        bv_pos = append_bytes(pos.tobytes(), 34962)
        bv_norm = append_bytes(norm.tobytes(), 34962)
        bv_uv = append_bytes(uv.tobytes(), 34962)
        bv_idx = append_bytes(idx.tobytes(), 34963)

        a_pos = len(accessors)
        accessors.append({
            "bufferView": bv_pos,
            "componentType": 5126,
            "count": len(pos),
            "type": "VEC3",
            "min": [float(v) for v in pos.min(axis=0)],
            "max": [float(v) for v in pos.max(axis=0)],
        })
        a_norm = len(accessors)
        accessors.append({
            "bufferView": bv_norm,
            "componentType": 5126,
            "count": len(norm),
            "type": "VEC3",
        })
        a_uv = len(accessors)
        accessors.append({
            "bufferView": bv_uv,
            "componentType": 5126,
            "count": len(uv),
            "type": "VEC2",
        })
        a_idx = len(accessors)
        accessors.append({
            "bufferView": bv_idx,
            "componentType": 5123,
            "count": len(idx),
            "type": "SCALAR",
            "min": [int(idx.min())],
            "max": [int(idx.max())],
        })

        gltf_meshes.append({
            "name": name,
            "primitives": [{
                "attributes": {"POSITION": a_pos, "NORMAL": a_norm, "TEXCOORD_0": a_uv},
                "indices": a_idx,
                "material": 0,
            }],
        })
        # Spread horizontally slightly inside template so they don't overlap when imported
        gltf_nodes.append({
            "name": name,
            "mesh": m_idx,
            "translation": [(m_idx - 1) * 1.5, 0.0, 0.0],
        })

    gltf = {
        "asset": {"version": "2.0", "generator": "DesaJagadLiya_OrganicPuddles"},
        "scene": 0,
        "scenes": [{"nodes": list(range(len(gltf_nodes)))}],
        "nodes": gltf_nodes,
        "meshes": gltf_meshes,
        "materials": [{
            "name": "PuddleWater",
            "pbrMetallicRoughness": {
                "baseColorFactor": [0.08, 0.11, 0.14, 1.0],
                "metallicFactor": 0.0,
                "roughnessFactor": 0.06,
            },
        }],
        "buffers": [{"byteLength": len(blob)}],
        "bufferViews": buffer_views,
        "accessors": accessors,
    }

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "
    while len(blob) % 4 != 0:
        blob.append(0)

    total_len = 12 + 8 + len(json_bytes) + 8 + len(blob)
    with open(out_path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total_len))
        f.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))
        f.write(json_bytes)
        f.write(struct.pack("<II", len(blob), 0x004E4942))
        f.write(blob)


# =============================================================================
# 2. FEATHERED SOAKED-GROUND WET RIM DECAL (512x512 RGBA)
# =============================================================================
def make_wet_rim_decal(rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    s = 512
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    nx = (xx / s - 0.5) * 2.0
    ny = (yy / s - 0.5) * 2.0

    warp_x = (fbm(s, [(3, 0.55), (6, 0.30), (12, 0.15)], rng) - 0.5) * 0.44
    warp_y = (fbm(s, [(3, 0.55), (6, 0.30), (12, 0.15)], rng) - 0.5) * 0.44
    edge_n = fbm(s, [(6, 0.50), (16, 0.35), (32, 0.15)], rng)

    dist = np.sqrt((nx + warp_x) ** 2 + (ny + warp_y) ** 2)
    raw_r = np.sqrt(nx * nx + ny * ny)
    safety = np.clip((0.95 - raw_r) / 0.22, 0.0, 1.0)
    safety = safety * safety * (3.0 - 2.0 * safety)

    alpha = np.clip((0.76 - dist + (edge_n - 0.5) * 0.30) / 0.34, 0.0, 1.0)
    alpha = (alpha ** 1.3) * safety

    # Dark soaked asphalt/soil absorption halo
    col = lerp_rgb(hex_to_rgb("#16191D"), hex_to_rgb("#24282C"), edge_n)
    return col, np.clip(alpha, 0.0, 1.0)


# =============================================================================
# 3. REALISTIC BOOT PRINT & EERIE BARE HUMAN FOOTPRINT DECALS (256x256 RGBA)
# =============================================================================
def _add_organic_edge_noise(mask_img: Image.Image, rng: np.random.Generator, blur_r: float = 1.6, grain: float = 0.22) -> np.ndarray:
    blurred = mask_img.filter(ImageFilter.GaussianBlur(radius=blur_r))
    arr = np.array(blurred, dtype=np.float32) / 255.0
    noise = fbm(arr.shape[0], [(12, 0.45), (28, 0.35), (64, 0.20)], rng)
    arr = np.clip(arr * (1.0 - grain + grain * 1.45 * noise), 0.0, 1.0)
    return arr


def make_boot_footprint(rng: np.random.Generator, mirror_right: bool = False) -> Image.Image:
    """1996 rugged rubber-lug boot print (Left by default; mirrored horizontally for Right)."""
    s = 256
    img = Image.new("L", (s, s), 0)
    d = ImageDraw.Draw(img)

    # Outer sole silhouette (facing UP: -Y is toes/front, +Y is heel/back)
    d.rounded_rectangle([88, 28, 168, 146], radius=34, fill=235)
    # Slightly narrower midfoot arch recess (left-foot curve)
    d.ellipse([138, 128, 186, 174], fill=0)
    # Heavy rubber heel block
    d.rounded_rectangle([94, 164, 162, 228], radius=22, fill=240)

    # Cut realistic recessed lug tread grooves across sole & heel
    for y in (58, 76, 94, 112, 130):
        d.rectangle([90, y, 166, y + 6], fill=35)
    # Center vertical tread channel
    d.rectangle([125, 42, 131, 136], fill=45)
    # Heel tread cross-grooves
    for y in (184, 202):
        d.rectangle([96, y, 160, y + 6], fill=38)

    if mirror_right:
        img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    alpha = _add_organic_edge_noise(img, rng, blur_r=1.8, grain=0.25)
    rgb = np.full((s, s, 3), 240, dtype=np.uint8)
    rgba = np.dstack([rgb, (alpha * 255).astype(np.uint8)])
    return Image.fromarray(rgba, "RGBA")


def make_bare_footprint(rng: np.random.Generator, mirror_right: bool = False) -> Image.Image:
    """Eerie wet/muddy bare human footprint (kaki telanjang basah) for horror scares."""
    s = 256
    img = Image.new("L", (s, s), 0)
    d = ImageDraw.Draw(img)

    # Ball of foot (forefoot, Left foot anatomical shape: big toe on RIGHT inner side)
    d.ellipse([86, 72, 172, 142], fill=230)
    # Outer midfoot bridge (left edge) connecting ball to heel
    d.polygon([(89, 116), (120, 118), (118, 186), (96, 188)], fill=205)
    # Heel pad
    d.ellipse([96, 168, 154, 228], fill=235)
    # Soft inner arch cutout
    d.ellipse([118, 128, 178, 178], fill=0)

    # 5 Distinct anatomical toes (left foot: big toe rightmost -> pinky leftmost)
    toes = [
        (144, 26, 174, 62),  # Big toe
        (124, 30, 144, 58),  # 2nd toe
        (106, 36, 124, 62),  # 3rd toe
        (90,  46, 107, 70),  # 4th toe
        (76,  60, 91,  80),  # Pinky toe
    ]
    for box in toes:
        d.ellipse(box, fill=240)

    if mirror_right:
        img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    alpha = _add_organic_edge_noise(img, rng, blur_r=2.0, grain=0.28)
    rgb = np.full((s, s, 3), 238, dtype=np.uint8)
    rgba = np.dstack([rgb, (alpha * 255).astype(np.uint8)])
    return Image.fromarray(rgba, "RGBA")


def main():
    TEX_OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(199604)

    # 1) Build & export 3 organic closed-solid puddle meshes in one GLB
    puddle_specs = [
        ("PuddleOrganic_A", [(2, 0.08, 0.2), (3, 0.07, 1.1), (5, 0.04, 2.4)], 1.25, 0.90),
        ("PuddleOrganic_B", [(2, -0.09, 0.8), (3, 0.06, 2.0), (4, 0.05, 0.5), (6, 0.03, 1.9)], 1.05, 1.18),
        ("PuddleOrganic_C", [(2, 0.11, 1.4), (3, -0.05, 0.4), (5, 0.045, 3.1)], 1.42, 0.82),
    ]
    meshes = [(name, build_organic_puddle_mesh(h, ax, az)) for name, h, ax, az in puddle_specs]
    write_glb(meshes, MESH_OUT)
    print(f"OK {MESH_OUT.name} ({MESH_OUT.stat().st_size} bytes, 3 organic variants)")

    # 2) Build wet-rim decal
    rim_rgb, rim_a = make_wet_rim_decal(rng)
    rim_img = Image.fromarray((np.dstack([rim_rgb, rim_a]) * 255).astype(np.uint8), "RGBA")
    rim_img.save(TEX_OUT / "decal_puddle_wetrim_1996.png")

    # 3) Build 4 footprint decals (L & R)
    boot_L = make_boot_footprint(rng, False)
    boot_R = make_boot_footprint(rng, True)
    bare_L = make_bare_footprint(rng, False)
    bare_R = make_bare_footprint(rng, True)
    boot_L.save(TEX_OUT / "decal_footprint_boot_L_1996.png")
    boot_R.save(TEX_OUT / "decal_footprint_boot_R_1996.png")
    bare_L.save(TEX_OUT / "decal_footprint_bare_L_1996.png")
    bare_R.save(TEX_OUT / "decal_footprint_bare_R_1996.png")
    print("OK 5 RGBA decals saved")

    # 4) Contact sheet for moderation & quality pre-check
    tw = 256
    sheet = Image.new("RGB", (tw * 4, tw * 2), (24, 28, 32))
    draw = ImageDraw.Draw(sheet)

    def paste_tinted(img_rgba: Image.Image, col_xy: tuple[int, int], bg_rgb: tuple[int, int, int], tint_rgb: tuple[int, int, int], label: str):
        arr = np.array(img_rgba.resize((tw, tw)), dtype=np.float32) / 255.0
        a = arr[..., 3:4]
        bg = np.array(bg_rgb, dtype=np.float32) / 255.0
        fg = np.array(tint_rgb, dtype=np.float32) / 255.0
        comp = np.clip(bg * (1.0 - a) + fg * a, 0.0, 1.0)
        sheet.paste(Image.fromarray((comp * 255).astype(np.uint8), "RGB"), (col_xy[0] * tw, col_xy[1] * tw))
        draw.rectangle([col_xy[0] * tw + 4, col_xy[1] * tw + 4, col_xy[0] * tw + 220, col_xy[1] * tw + 22], fill=(12, 14, 18))
        draw.text((col_xy[0] * tw + 8, col_xy[1] * tw + 7), label, fill=(240, 236, 224))

    paste_tinted(boot_L, (0, 0), (145, 118, 92), (34, 28, 24), "BOOT_L (wet wood)")
    paste_tinted(boot_R, (1, 0), (145, 118, 92), (34, 28, 24), "BOOT_R (wet wood)")
    paste_tinted(bare_L, (2, 0), (145, 118, 92), (26, 24, 22), "BARE_L (ghost wet)")
    paste_tinted(bare_R, (3, 0), (145, 118, 92), (26, 24, 22), "BARE_R (ghost wet)")

    # Bottom row: wet rim + top-down silhouettes of PuddleOrganic A/B/C
    paste_tinted(rim_img, (0, 1), (95, 96, 98), (22, 26, 30), "WET_RIM_DECAL")
    for idx, (mname, (_, _, _, _, (px, pz))) in enumerate(meshes):
        p_img = Image.new("RGB", (tw, tw), (58, 60, 62))
        pd = ImageDraw.Draw(p_img)
        pts = [(int((x + 0.5) * (tw * 0.82) + tw * 0.09), int((z + 0.5) * (tw * 0.82) + tw * 0.09)) for x, z in zip(px, pz)]
        pd.polygon(pts, fill=(20, 28, 36), outline=(120, 148, 172))
        pd.text((8, 7), mname, fill=(235, 238, 242))
        sheet.paste(p_img, ((idx + 1) * tw, tw))

    sheet_p = TEX_OUT / "contact_sheet.png"
    sheet.save(sheet_p)
    print(f"Contact sheet: {sheet_p}")


if __name__ == "__main__":
    main()
