r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #17:
Tikar Pandan Anyaman & Karpet Ruang Tamu (1996).

Exports 2 separate floor MeshParts in a single GLB:
  build/meshes/prop_tikar_karpet_1996_high.glb (export_apply=False, each origin at bottom-center (0,0,0)):
    1. floor_tikar_pandan    (~1.85m W x 1.25m D x 0.012m H) — Classic rural Javanese woven pandan-leaf
       floor mat with dark cloth border binding (#5A3327) and herringbone pandan weave (#B8A06E / #9A8152).
    2. floor_karpet_permadani (~2.20m W x 1.50m D x 0.014m H) — Classic 1996 Indonesian living-room
       patterned rug (#5D2322 deep burgundy center + #A98146 ochre & #252D38 navy traditional border
       motif) with subtle short fringe strips on both short ends.

Shared 1024px PBR textures baked to build/textures/:
  - prop_tikar_karpet_1996_color.png
  - prop_tikar_karpet_1996_roughness.png
  - prop_tikar_karpet_1996_normal.png

Preview render:
  - build/previews/prop_tikar_karpet_1996/01_hero_34.png

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_tikar_karpet_1996.py
"""

import math
import os
import sys
import bpy
import bmesh
import numpy as np
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PIECES_DIR = os.path.dirname(SCRIPT_DIR)
BLENDER_DIR = os.path.dirname(PIECES_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_tikar_karpet_1996")


# =============================================================================
# GEOMETRY HELPERS
# =============================================================================
def box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.0, mat_idx=0):
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    if sx <= 1e-5 or sy <= 1e-5 or sz <= 1e-5:
        return []
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
    for v in verts:
        v.co = Vector((v.co.x * sx + cx, v.co.y * sy + cy, v.co.z * sz + cz))
    edges = list({e for v in verts for e in v.link_edges})
    faces = list({f for v in verts for f in v.link_faces})
    for f in faces:
        f.material_index = mat_idx
    if bevel_m > 0.0:
        ret_b = bmesh.ops.bevel(bm, geom=edges, offset=bevel_m, segments=1, affect="EDGES", clamp_overlap=True)
        for bf in ret_b.get("faces", []):
            bf.material_index = mat_idx
        faces = list(set(faces) | set(ret_b.get("faces", [])))
    return faces


def fix_all_island_normals(bm):
    bm.faces.ensure_lookup_table()
    visited = set()
    for f in bm.faces:
        if f in visited:
            continue
        stack = [f]
        group = []
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            group.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf not in visited:
                        stack.append(nf)
        vol = 0.0
        for lf in group:
            v0 = lf.verts[0].co
            for i in range(1, len(lf.verts) - 1):
                vol += v0.dot(lf.verts[i].co.cross(lf.verts[i + 1].co)) / 6.0
        if vol < 0.0:
            bmesh.ops.reverse_faces(bm, faces=group)


def assign_planar_atlas_uvs(obj, w, d, top_uv_rect, side_uv_rect, fringe_x_thresh=None, fringe_uv_rect=None):
    """Assign clean non-overlapping UVs into the shared 1024px atlas."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv_layer = bm.loops.layers.uv.verify()

    u0, v0, u1, v1 = top_uv_rect
    su0, sv0, su1, sv1 = side_uv_rect
    hw, hd = w * 0.5, d * 0.5

    for f in bm.faces:
        cx = sum(v.co.x for v in f.verts) / len(f.verts)
        is_fringe = (fringe_x_thresh is not None) and (abs(cx) > fringe_x_thresh)
        is_top = f.normal.z > 0.55

        for loop in f.loops:
            co = loop.vert.co
            if is_fringe and fringe_uv_rect is not None:
                fu0, fv0, fu1, fv1 = fringe_uv_rect
                nu = (co.x + hw) / max(w, 1e-5)
                nv = (co.y + hd) / max(d, 1e-5)
                loop[uv_layer].uv = (fu0 + nu * (fu1 - fu0), fv0 + nv * (fv1 - fv0))
            elif is_top:
                nu = max(0.0, min(1.0, (co.x + hw) / max(w, 1e-5)))
                nv = max(0.0, min(1.0, (co.y + hd) / max(d, 1e-5)))
                loop[uv_layer].uv = (u0 + nu * (u1 - u0), v0 + nv * (v1 - v0))
            else:
                nu = max(0.0, min(1.0, (co.x + hw) / max(w, 1e-5)))
                nv = max(0.0, min(1.0, (co.y + hd) / max(d, 1e-5)))
                loop[uv_layer].uv = (su0 + nu * (su1 - su0), sv0 + nv * (sv1 - sv0))

    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def validate_obj(obj, max_tris=2000):
    bm_v = bmesh.new()
    bm_v.from_mesh(obj.data)
    fix_all_island_normals(bm_v)
    bm_v.to_mesh(obj.data)
    nm = sum(1 for e in bm_v.edges if not e.is_manifold)
    tr = sum(len(f.verts) - 2 for f in bm_v.faces)
    isl, inv = kl._count_inverted_islands(bm_v)
    bm_v.free()
    obj.data.update()
    has_uv = len(obj.data.uv_layers) > 0
    print(f"  [PASS] {obj.name:24s} | tris={tr:4d} | non_man={nm} | inv_isl={inv} | uv={has_uv}")
    assert nm == 0 and inv == 0 and has_uv and tr <= max_tris
    return tr


# =============================================================================
# BUILD MESHES (Both Origins at Bottom-Center (0, 0, 0))
# =============================================================================
def build_tikar_pandan(mat):
    """1.85m W x 1.25m D x 0.012m H woven pandan mat with raised cloth border binding."""
    w, d = 1.85, 1.25
    hw, hd = w * 0.5, d * 0.5
    bind_w = 0.036

    bm = bmesh.new()
    # Main pandan body (0.000 .. 0.010m)
    box_m(bm, -hw + 0.004, hw - 0.004, -hd + 0.004, hd - 0.004, 0.000, 0.010, bevel_m=0.002, mat_idx=0)
    # 4 raised cloth border binding strips (0.000 .. 0.012m)
    box_m(bm, -hw, hw, -hd, -hd + bind_w, 0.000, 0.012, bevel_m=0.002, mat_idx=0)
    box_m(bm, -hw, hw, hd - bind_w, hd, 0.000, 0.012, bevel_m=0.002, mat_idx=0)
    box_m(bm, -hw, -hw + bind_w, -hd + bind_w * 0.5, hd - bind_w * 0.5, 0.000, 0.012, bevel_m=0.002, mat_idx=0)
    box_m(bm, hw - bind_w, hw, -hd + bind_w * 0.5, hd - bind_w * 0.5, 0.000, 0.012, bevel_m=0.002, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new("floor_tikar_pandan")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("floor_tikar_pandan", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)

    kl.select_only(obj)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40.0))
    assign_planar_atlas_uvs(
        obj, w, d,
        top_uv_rect=(0.02, 0.56, 0.98, 0.98),
        side_uv_rect=(0.02, 0.51, 0.98, 0.545),
    )
    return obj


def build_karpet_permadani(mat):
    """2.20m W x 1.50m D x 0.014m H classic 1996 Indonesian living-room rug w/ short end fringe."""
    w_total, d = 2.20, 1.50
    rug_hw = 1.065  # 2.13m main rug body, 0.035m fringe each short end
    hd = d * 0.5

    bm = bmesh.new()
    # Main rug body (0.000 .. 0.014m)
    box_m(bm, -rug_hw, rug_hw, -hd, hd, 0.000, 0.014, bevel_m=0.004, mat_idx=0)

    # Subtle short fringe strips on both short ends (-X and +X)
    num_tufts = 22
    span_y = d - 0.06
    for i in range(num_tufts):
        cy = -span_y * 0.5 + (i + 0.5) * (span_y / num_tufts)
        tuft_w = 0.020
        # Slight organic length alternation
        len_var = 0.030 + 0.005 * ((i * 7) % 3) / 2.0
        # Left (-X) fringe
        box_m(bm, -rug_hw - len_var, -rug_hw + 0.004, cy - tuft_w * 0.5, cy + tuft_w * 0.5, 0.0005, 0.0045, bevel_m=0.0, mat_idx=0)
        # Right (+X) fringe
        box_m(bm, rug_hw - 0.004, rug_hw + len_var, cy - tuft_w * 0.5, cy + tuft_w * 0.5, 0.0005, 0.0045, bevel_m=0.0, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new("floor_karpet_permadani")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("floor_karpet_permadani", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)

    kl.select_only(obj)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40.0))
    assign_planar_atlas_uvs(
        obj, w_total, d,
        top_uv_rect=(0.02, 0.07, 0.98, 0.49),
        side_uv_rect=(0.02, 0.01, 0.48, 0.05),
        fringe_x_thresh=rug_hw + 0.001,
        fringe_uv_rect=(0.52, 0.01, 0.98, 0.05),
    )
    return obj


# =============================================================================
# SHARED 1024px PROCEDURAL ATLAS GENERATION (NumPy -> Blender Image -> Cycles Bake)
# =============================================================================
def _hex_to_srgb_f(h):
    h = h.lstrip("#")
    return np.array([int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0], dtype=np.float32)


def _srgb_to_linear(arr):
    return np.where(arr <= 0.04045, arr / 12.92, ((arr + 0.055) / 1.055) ** 2.4)


def generate_atlas_source_images(res=2048):
    """Synthesize crisp 2048px supersampled Color, Roughness, and Height maps for both mats."""
    rng = np.random.default_rng(1996)

    col = np.zeros((res, res, 4), dtype=np.float32)
    col[..., 3] = 1.0
    rough = np.full((res, res), 0.85, dtype=np.float32)
    height = np.full((res, res), 0.50, dtype=np.float32)

    # Grid coordinates in [0, 1]
    ys = (np.arange(res, dtype=np.float32) + 0.5) / res
    xs = (np.arange(res, dtype=np.float32) + 0.5) / res
    uu, vv = np.meshgrid(xs, ys)  # (res, res), v=0 bottom, v=1 top

    # -------------------------------------------------------------------------
    # 1. TIKAR PANDAN (Top half: v in [0.50, 1.00])
    # -------------------------------------------------------------------------
    c_bind = _srgb_to_linear(_hex_to_srgb_f("#5A3327"))
    c_pandan_a = _srgb_to_linear(_hex_to_srgb_f("#B8A06E"))
    c_pandan_b = _srgb_to_linear(_hex_to_srgb_f("#9A8152"))
    c_stitch = _srgb_to_linear(_hex_to_srgb_f("#3D2118"))

    # Default tikar half to cloth binding color (covers side_uv_rect cleanly)
    mask_tikar_half = vv >= 0.50
    col[mask_tikar_half, :3] = c_bind
    rough[mask_tikar_half] = 0.88

    # Top face region: u in [0.02, 0.98], v in [0.56, 0.98]
    nu = (uu - 0.02) / 0.96
    nv = (vv - 0.56) / 0.42
    in_tikar = (uu >= 0.015) & (uu <= 0.985) & (vv >= 0.555) & (vv <= 0.985)

    # Physical meters on tikar (1.85m x 1.25m)
    xm = np.clip(nu, 0.0, 1.0) * 1.85
    ym = np.clip(nv, 0.0, 1.0) * 1.25

    # Cloth border binding (outer 3.6cm)
    dx_edge = np.minimum(xm, 1.85 - xm)
    dy_edge = np.minimum(ym, 1.25 - ym)
    d_edge = np.minimum(dx_edge, dy_edge)
    is_cloth = d_edge < 0.038

    # Herringbone pandan weave (strip width ~1.15cm)
    sw = 0.0115
    ix = np.floor(xm / sw).astype(np.int32)
    iy = np.floor(ym / sw).astype(np.int32)
    fx = (xm / sw) - ix
    fy = (ym / sw) - iy

    zig = (ix // 8) % 2
    phase = np.where(zig == 0, (ix + iy) % 4, (ix - iy) % 4)
    is_warp = phase < 2

    # Per-strip natural straw variation
    strip_hash_x = ((ix * 73856093) ^ 19349663) & 255
    strip_hash_y = ((iy * 83492791) ^ 29712150) & 255
    var_x = (strip_hash_x.astype(np.float32) / 255.0) * 0.45
    var_y = (strip_hash_y.astype(np.float32) / 255.0) * 0.45
    t_mix = np.where(is_warp, 0.25 + var_x, 0.55 + var_y)
    t_mix = np.clip(t_mix, 0.0, 1.0)

    # Crevice darkening at strip boundaries
    edge_x = np.sin(fx * np.pi)
    edge_y = np.sin(fy * np.pi)
    profile = np.where(is_warp, edge_x ** 0.45, edge_y ** 0.45)
    shade = 0.72 + 0.28 * profile

    pandan_col = (c_pandan_a[None, None, :] * (1.0 - t_mix[..., None]) +
                  c_pandan_b[None, None, :] * t_mix[..., None]) * shade[..., None]

    # Cloth binding micro-weave + stitched seam line
    cloth_weave = 0.90 + 0.10 * np.sin(xm * 420.0) * np.sin(ym * 420.0)
    cloth_col = c_bind[None, None, :] * cloth_weave[..., None]
    is_stitch = (d_edge >= 0.030) & (d_edge <= 0.034) & (
        ((np.floor((xm + ym) * 60.0).astype(np.int32)) % 2) == 0
    )

    tikar_col = np.where(is_cloth[..., None], cloth_col, pandan_col)
    tikar_col = np.where(is_stitch[..., None], c_stitch[None, None, :], tikar_col)
    tikar_h = np.where(is_cloth, 0.65 + 0.08 * cloth_weave, 0.25 + 0.65 * profile)
    tikar_r = np.where(is_cloth, 0.88, 0.76 + 0.10 * (1.0 - profile))

    col[in_tikar, :3] = tikar_col[in_tikar]
    height[in_tikar] = tikar_h[in_tikar]
    rough[in_tikar] = tikar_r[in_tikar]

    # -------------------------------------------------------------------------
    # 2. KARPET PERMADANI (Bottom half: v in [0.00, 0.50])
    # -------------------------------------------------------------------------
    c_burgundy = _srgb_to_linear(_hex_to_srgb_f("#5D2322"))
    c_burg_dark = _srgb_to_linear(_hex_to_srgb_f("#451817"))
    c_burg_lite = _srgb_to_linear(_hex_to_srgb_f("#783230"))
    c_ochre = _srgb_to_linear(_hex_to_srgb_f("#A98146"))
    c_ochre_dk = _srgb_to_linear(_hex_to_srgb_f("#825F30"))
    c_navy = _srgb_to_linear(_hex_to_srgb_f("#252D38"))
    c_fringe = _srgb_to_linear(_hex_to_srgb_f("#D4C8B4"))

    # Default bottom half: backing & fringe regions
    mask_rug_side = (vv < 0.50) & (uu <= 0.50)
    mask_rug_fringe = (vv < 0.50) & (uu > 0.50)
    col[mask_rug_side, :3] = c_burg_dark
    rough[mask_rug_side] = 0.92
    col[mask_rug_fringe, :3] = c_fringe
    rough[mask_rug_fringe] = 0.90

    # Top face region: u in [0.02, 0.98], v in [0.07, 0.49]
    ru = (uu - 0.02) / 0.96
    rv = (vv - 0.07) / 0.42
    in_rug = (uu >= 0.015) & (uu <= 0.985) & (vv >= 0.065) & (vv <= 0.495)

    # Physical meters on rug (2.13m x 1.50m)
    rx = (np.clip(ru, 0.0, 1.0) - 0.5) * 2.13
    ry = (np.clip(rv, 0.0, 1.0) - 0.5) * 1.50
    ax = np.abs(rx)
    ay = np.abs(ry)
    dx_b = 1.065 - ax
    dy_b = 0.750 - ay
    d_b = np.minimum(dx_b, dy_b)

    # Woven carpet pile micro-texture
    pile = 0.93 + 0.07 * np.sin(rx * 520.0) * np.cos(ry * 520.0)
    pile_noise = rng.normal(0.0, 0.018, size=(res, res)).astype(np.float32)

    rug_col = np.broadcast_to(c_burgundy[None, None, :], (res, res, 3)).copy()
    rug_h = np.full((res, res), 0.50, dtype=np.float32)

    # Subtle diamond lattice trellis inside burgundy center
    lat_a = np.abs(((rx + ry) * 6.5) % 1.0 - 0.5)
    lat_b = np.abs(((rx - ry) * 6.5) % 1.0 - 0.5)
    trellis = (lat_a < 0.045) | (lat_b < 0.045)
    c_burg_trellis = _srgb_to_linear(_hex_to_srgb_f("#4F1C1B"))
    rug_col = np.where(trellis[..., None], c_burg_trellis[None, None, :], rug_col)

    # Outer navy guard band (0 .. 3.5cm)
    b_outer = d_b < 0.036
    rug_col = np.where(b_outer[..., None], c_navy[None, None, :], rug_col)

    # Main traditional ochre & navy border (3.6cm .. 17.5cm)
    b_main = (d_b >= 0.036) & (d_b < 0.175)
    # Repeating geometric diamond + lotus motif along border, with clean corner rosettes
    b_coord = np.where(dx_b < dy_b, ry, rx)
    mot_u = np.abs(((b_coord * 14.0) % 1.0) - 0.5) * 2.0
    mot_v = np.abs(((d_b - 0.036) / (0.175 - 0.036)) - 0.5) * 2.0
    diamond_b = (mot_u + mot_v) < 0.75
    inner_dia_b = (mot_u + mot_v) < 0.38
    is_corner_box = (dx_b >= 0.036) & (dx_b < 0.175) & (dy_b >= 0.036) & (dy_b < 0.175)
    cu = np.abs(((dx_b - 0.036) / (0.175 - 0.036)) - 0.5) * 2.0
    cv = np.abs(((dy_b - 0.036) / (0.175 - 0.036)) - 0.5) * 2.0
    corner_dia = (cu + cv) < 0.85
    corner_in = (cu + cv) < 0.42
    border_col = np.where(diamond_b[..., None], c_ochre[None, None, :], c_navy[None, None, :])
    border_col = np.where(inner_dia_b[..., None], c_burgundy[None, None, :], border_col)
    corner_col = np.where(corner_dia[..., None], c_ochre[None, None, :], c_navy[None, None, :])
    corner_col = np.where(corner_in[..., None], c_burgundy[None, None, :], corner_col)
    border_col = np.where(is_corner_box[..., None], corner_col, border_col)
    rug_col = np.where(b_main[..., None], border_col, rug_col)
    rug_h = np.where(b_main & (diamond_b | (is_corner_box & corner_dia)), 0.62, rug_h)

    # Inner ochre + navy pinstripe (17.5cm .. 20.5cm)
    b_pin1 = (d_b >= 0.175) & (d_b < 0.190)
    b_pin2 = (d_b >= 0.190) & (d_b < 0.205)
    rug_col = np.where(b_pin1[..., None], c_ochre[None, None, :], rug_col)
    rug_col = np.where(b_pin2[..., None], c_navy[None, None, :], rug_col)

    # 4 Corner spandrels inside the burgundy field
    cx_s = np.maximum(0.0, (0.86 - ax)) + np.maximum(0.0, (0.545 - ay))
    in_field = d_b >= 0.205
    spandrel = in_field & ((ax > 0.58) & (ay > 0.30)) & (((ax - 0.58) / 0.28 + (ay - 0.30) / 0.245) > 0.75)
    spandrel_in = in_field & ((ax > 0.64) & (ay > 0.34)) & (((ax - 0.64) / 0.22 + (ay - 0.34) / 0.205) > 0.85)
    rug_col = np.where(spandrel[..., None], c_navy[None, None, :], rug_col)
    rug_col = np.where(spandrel_in[..., None], c_ochre_dk[None, None, :], rug_col)

    # Central octagonal/diamond medallion
    med_d = (ax / 0.42) + (ay / 0.28)
    med_outer = med_d < 1.00
    med_mid = med_d < 0.82
    med_inner = med_d < 0.52
    med_core = med_d < 0.25
    # Scalloped edge detail
    scallop = (np.abs(np.sin(np.arctan2(ay, ax + 1e-4) * 8.0)) * 0.08)
    med_outer_s = med_d < (0.98 + scallop)

    rug_col = np.where(med_outer_s[..., None], c_ochre[None, None, :], rug_col)
    rug_col = np.where(med_mid[..., None], c_navy[None, None, :], rug_col)
    rug_col = np.where(med_inner[..., None], c_burg_lite[None, None, :], rug_col)
    rug_col = np.where(med_core[..., None], c_ochre[None, None, :], rug_col)
    rug_h = np.where(med_outer_s, 0.60, rug_h)

    # Apply pile micro-texture
    rug_col = np.clip(rug_col * (pile[..., None] + pile_noise[..., None]), 0.0, 1.0)
    rug_h = np.clip(rug_h + 0.14 * (pile - 0.93) + pile_noise * 0.5, 0.0, 1.0)

    col[in_rug, :3] = rug_col[in_rug]
    height[in_rug] = rug_h[in_rug]
    rough[in_rug] = 0.89

    # Create Blender images from numpy buffers
    img_c = bpy.data.images.new("src_tikar_karpet_color", width=res, height=res, alpha=False)
    img_c.colorspace_settings.name = "sRGB"
    # Convert linear -> sRGB for sRGB image storage so Cycles reads exact linear values
    srgb_rgb = np.where(col[..., :3] <= 0.0031308, col[..., :3] * 12.92, 1.055 * (col[..., :3] ** (1.0 / 2.4)) - 0.055)
    col_srgb = col.copy()
    col_srgb[..., :3] = np.clip(srgb_rgb, 0.0, 1.0)
    img_c.pixels.foreach_set(col_srgb.ravel())

    img_r = bpy.data.images.new("src_tikar_karpet_rough", width=res, height=res, alpha=False)
    img_r.colorspace_settings.name = "Non-Color"
    r_rgba = np.ones((res, res, 4), dtype=np.float32)
    r_rgba[..., 0] = rough
    r_rgba[..., 1] = rough
    r_rgba[..., 2] = rough
    img_r.pixels.foreach_set(r_rgba.ravel())

    img_h = bpy.data.images.new("src_tikar_karpet_height", width=res, height=res, alpha=False)
    img_h.colorspace_settings.name = "Non-Color"
    h_rgba = np.ones((res, res, 4), dtype=np.float32)
    h_rgba[..., 0] = height
    h_rgba[..., 1] = height
    h_rgba[..., 2] = height
    img_h.pixels.foreach_set(h_rgba.ravel())

    return img_c, img_r, img_h


def make_source_material(img_c, img_r, img_h):
    m = bpy.data.materials.new("tikar_karpet_source")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")

    nc = nt.nodes.new("ShaderNodeTexImage")
    nc.image = img_c
    nt.links.new(tc.outputs["UV"], nc.inputs["Vector"])
    nt.links.new(nc.outputs["Color"], bsdf.inputs["Base Color"])

    nr = nt.nodes.new("ShaderNodeTexImage")
    nr.image = img_r
    nt.links.new(tc.outputs["UV"], nr.inputs["Vector"])
    nt.links.new(nr.outputs["Color"], bsdf.inputs["Roughness"])

    nh = nt.nodes.new("ShaderNodeTexImage")
    nh.image = img_h
    nt.links.new(tc.outputs["UV"], nh.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(nh.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def bake_shared_pbr(objs, prefix, res=1024, samples=16):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 4

    def _b(suf, bt, cs, pf=None):
        img = bpy.data.images.new(f"{prefix}_{suf}", width=res, height=res, alpha=False)
        img.colorspace_settings.name = cs
        for idx, obj in enumerate(objs):
            kl.select_only(obj)
            scene.render.bake.use_clear = (idx == 0)
            tmp = []
            for mat in obj.data.materials:
                nt = mat.node_tree
                node = nt.nodes.new("ShaderNodeTexImage")
                node.image = img
                nt.nodes.active = node
                tmp.append((nt, node))
            if pf:
                bpy.ops.object.bake(type=bt, pass_filter=pf)
            else:
                bpy.ops.object.bake(type=bt)
            for nt, node in tmp:
                nt.nodes.remove(node)
        p = os.path.join(TEX_DIR, f"{prefix}_{suf}.png")
        img.filepath_raw = p
        img.file_format = "PNG"
        img.save()
        return p

    cp = _b("color", "DIFFUSE", "sRGB", {"COLOR"})
    rp = _b("roughness", "ROUGHNESS", "Non-Color")
    np_ = _b("normal", "NORMAL", "Non-Color")

    m = bpy.data.materials.new(f"{prefix}_baked")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    for path, cs, target in [(cp, "sRGB", "Base Color"), (rp, "Non-Color", "Roughness")]:
        n = nt.nodes.new("ShaderNodeTexImage")
        im = bpy.data.images.load(path, check_existing=True)
        im.colorspace_settings.name = cs
        n.image = im
        nt.links.new(n.outputs["Color"], bsdf.inputs[target])
    nn = nt.nodes.new("ShaderNodeTexImage")
    imn = bpy.data.images.load(np_, check_existing=True)
    imn.colorspace_settings.name = "Non-Color"
    nn.image = imn
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nn.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    for obj in objs:
        obj.data.materials.clear()
        obj.data.materials.append(m)


# =============================================================================
# STUDIO RENDER & MAIN
# =============================================================================
def setup_studio_render(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 28
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 768
    scene.view_settings.view_transform = "Standard"
    w = scene.world or bpy.data.worlds.new("StudioWorld")
    scene.world = w
    if bpy.app.version < (5, 0, 0):
        w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs[1].default_value = 1.05
    for name, loc, energy in [("Key", (-2.6, -2.8, 3.6), 190.0), ("Fill", (2.8, -1.8, 2.4), 85.0)]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 2.6
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.0)) - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)
    cam_d = bpy.data.cameras.new("VerifyCam")
    cam = bpy.data.objects.new("VerifyCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def main():
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(PREV_DIR)

    kl.reset_scene()
    img_c, img_r, img_h = generate_atlas_source_images(res=2048)
    src_mat = make_source_material(img_c, img_r, img_h)

    tikar = build_tikar_pandan(src_mat)
    karpet = build_karpet_permadani(src_mat)

    print("\n=== PROP TIKAR PANDAN & KARPET PERMADANI 1996 VALIDATION ===")
    t_tikar = validate_obj(tikar, max_tris=2000)
    t_karpet = validate_obj(karpet, max_tris=2000)
    total_tris = t_tikar + t_karpet
    print(f"TOTAL TRIS across 2 separate floor MeshParts: {total_tris}")
    assert total_tris <= 2000

    # Position side-by-side for bake/export (each origin remains at bottom-center (0,0,0))
    tikar.location = Vector((-1.15, 0.0, 0.0))
    karpet.location = Vector((1.20, 0.0, 0.0))

    bake_shared_pbr([tikar, karpet], "prop_tikar_karpet_1996", res=1024, samples=16)

    bpy.ops.object.select_all(action="DESELECT")
    tikar.select_set(True)
    karpet.select_set(True)
    bpy.context.view_layer.objects.active = tikar
    glb_path = os.path.join(MESH_DIR, "prop_tikar_karpet_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    print(f"Exported GLB -> {glb_path}")

    # Elevated 3/4 preview showing both mats side-by-side with full fringe framing
    cam = setup_studio_render(bpy.context.scene)
    cam.location = Vector((0.10, -3.90, 2.85))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((0.08, 0.0, 0.0)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 35.0
    prev_path = os.path.join(PREV_DIR, "01_hero_34.png")
    bpy.context.scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered preview -> {prev_path}")


if __name__ == "__main__":
    main()
