r"""Desa Jagad Liya (1996) — Reusable Grain-Barn Interior Prop Kit:
Lumbung Gabah & Timbangan Karung (1996).

For furnishing D03_LumbungPadi and reusing across B11, B22, B23.

Exports 7 distinct closed-solid MeshParts in a single Roblox-ready GLB
(`export_apply=False`, every MeshPart origin at bottom-center `(0, 0, 0)`):
  build/meshes/prop_lumbung_gabah_1996.glb
    1. karung_gabah_single    (~2.0W x 1.3H x 3.2D studs) — Tied burlap gunny rice sack
    2. karung_gabah_tumpuk    (~4.4W x 2.8H x 4.2D studs) — 5-sack stacked pile (GameplayCover)
    3. karung_gabah_terbuka   (~2.1W x 2.6H x 2.1D studs) — Open upright sack with gabah grains
    4. timbangan_karung_1996  (~2.6W x 4.2H x 3.2D studs) — Cast-iron platform sack scale (no text)
    5. tampah_bambu           (~2.8 dia x 0.35H studs)    — Round woven bamboo winnowing tray
    6. keranjang_bambu        (~2.2 dia x 1.8H studs)     — Round woven bamboo harvest basket w/ handles
    7. sekop_gabah_kayu       (~1.1W x 3.8L studs)        — Rustic weathered wooden grain scoop shovel

Shared 2048px PBR textures baked cleanly in Cycles (sRGB->Linear, zero cast shadows) to:
  build/textures/prop_lumbung_gabah_1996/
    prop_lumbung_gabah_1996_{color,roughness,metallic,normal}.png

Master blend saved to:
  build/prop_lumbung_gabah_1996_master.blend

Multi-angle Cycles preview renders saved to:
  build/previews/prop_lumbung_gabah_1996/
    01_hero_34.png
    02_back_34.png
    03_top_overview.png
    04_detail_sacks_and_scale.png
    05_detail_bamboo_and_shovel.png

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_lumbung_gabah_1996.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PIECES_DIR = os.path.dirname(SCRIPT_DIR)
BLENDER_DIR = os.path.dirname(PIECES_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD  # 0.28 m

ASSET_NAME = "prop_lumbung_gabah_1996"
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", ASSET_NAME)
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", ASSET_NAME)
BLEND_PATH = os.path.join(ROOT_DIR, "build", f"{ASSET_NAME}_master.blend")
GLB_PATH = os.path.join(MESH_DIR, f"{ASSET_NAME}.glb")


# =============================================================================
# GEOMETRY HELPERS (Closed Solids, Watertight, Outward Normals)
# =============================================================================
def fix_all_island_normals(bm):
    """Ensure every disconnected closed mesh island has positive signed volume."""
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


def box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.0025, segments=1, mat_idx=0):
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
        bmax = min(sx, sy, sz) * 0.35
        ret_b = bmesh.ops.bevel(
            bm, geom=edges, offset=min(bevel_m, bmax), segments=segments,
            affect="EDGES", clamp_overlap=True,
        )
        for bf in ret_b.get("faces", []):
            bf.material_index = mat_idx
        return ret_b.get("verts", verts)
    return verts


def cyl_m(bm, cx, cy, cz, r1, r2, depth, segs=12, axis="Z", mat_idx=0):
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=r1, radius2=r2, depth=depth,
    )
    verts = ret["verts"]
    for v in verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        if axis == "X":
            v.co = Vector((z + cx, y + cy, x + cz))
        elif axis == "Y":
            v.co = Vector((x + cx, z + cy, y + cz))
        else:
            v.co = Vector((x + cx, y + cy, z + cz))
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_idx
    return verts


def add_beam_m(bm, p1, p2, w, h, bevel_m=0.002, mat_idx=0):
    """Exact point-to-point closed rectangular beam in meters."""
    v1, v2 = Vector(p1), Vector(p2)
    diff = v2 - v1
    length = diff.length
    if length < 1e-5:
        return
    mid = (v1 + v2) * 0.5
    rot_m = diff.normalized().to_track_quat("Z", "Y").to_matrix()
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    for v in verts:
        p = Vector((v.co.x * w, v.co.y * h, v.co.z * length))
        v.co = (rot_m @ p) + mid
    edges = list({e for v in verts for e in v.link_edges})
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_idx
    if bevel_m > 0.0:
        bmax = min(w, h, length) * 0.30
        ret_b = bmesh.ops.bevel(
            bm, geom=edges, offset=min(bevel_m, bmax), segments=1,
            affect="EDGES", clamp_overlap=True,
        )
        for bf in ret_b.get("faces", []):
            bf.material_index = mat_idx


def add_lathe_solid(bm, profile_rz, segs=20, center_xy=(0.0, 0.0), mat_idx=0):
    """Watertight revolved closed solid from list of (radius, z) points."""
    cx, cy = center_xy
    rings = []
    for r, z in profile_rz:
        rr = max(0.002, r)
        ring = [
            bm.verts.new(Vector((
                cx + rr * math.cos(2.0 * math.pi * i / segs),
                cy + rr * math.sin(2.0 * math.pi * i / segs),
                z,
            )))
            for i in range(segs)
        ]
        rings.append(ring)
    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segs):
            inext = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = mat_idx
            created.append(f)
    fb = bm.faces.new(list(reversed(rings[0])))
    ft = bm.faces.new(rings[-1])
    fb.material_index = mat_idx
    ft.material_index = mat_idx
    created.extend([fb, ft])
    bmesh.ops.recalc_face_normals(bm, faces=created)
    return [v for r in rings for v in r]


def add_swept_tube(bm, points_radii, segs=6, closed_loop=False, mat_idx=0):
    """Closed watertight swept circular tube along 3D polyline."""
    rings = []
    n = len(points_radii)
    for idx, (pt, rad) in enumerate(points_radii):
        if closed_loop:
            p_prev = points_radii[(idx - 1) % n][0]
            p_next = points_radii[(idx + 1) % n][0]
            tan = (p_next - p_prev).normalized()
        elif idx == 0:
            tan = (points_radii[1][0] - pt).normalized()
        elif idx == n - 1:
            tan = (pt - points_radii[-2][0]).normalized()
        else:
            tan = (points_radii[idx + 1][0] - points_radii[idx - 1][0]).normalized()
        ref = Vector((0, 0, 1)) if abs(tan.z) < 0.85 else Vector((0, 1, 0))
        u = tan.cross(ref).normalized()
        v = tan.cross(u).normalized()
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            off = u * (rad * math.cos(ang)) + v * (rad * math.sin(ang))
            ring.append(bm.verts.new(pt + off))
        rings.append(ring)

    created = []
    count = n if closed_loop else n - 1
    for k in range(count):
        r0, r1 = rings[k], rings[(k + 1) % n]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_idx
            created.append(f)
    if not closed_loop:
        f0 = bm.faces.new(list(reversed(rings[0])))
        f1 = bm.faces.new(rings[-1])
        f0.material_index = mat_idx
        f1.material_index = mat_idx
        created.extend([f0, f1])
    bmesh.ops.recalc_face_normals(bm, faces=created)
    return [v for r in rings for v in r]


def shift_to_ground_center(bm, center_xy=True):
    """Ensure mesh sits cleanly at Z = 0.0 (and optionally centered in XY)."""
    xs = [v.co.x for v in bm.verts]
    ys = [v.co.y for v in bm.verts]
    zs = [v.co.z for v in bm.verts]
    dx = -0.5 * (min(xs) + max(xs)) if center_xy else 0.0
    dy = -0.5 * (min(ys) + max(ys)) if center_xy else 0.0
    dz = -min(zs)
    for v in bm.verts:
        v.co.x += dx
        v.co.y += dy
        v.co.z += dz


# =============================================================================
# ORGANIC BURLAP SACK GENERATOR (Reusable for single & 5-sack tumpuk)
# =============================================================================
def add_lying_burlap_sack(bm, width_m, height_m, depth_m, segs_u=12,
                          xform=None, seed=0.0, tied_end=True, twine_loops=2, twine_pts=10,
                          mat_burlap=0, mat_twine=1):
    """Create a plump, slumped horizontal burlap gunny sack lying along local Y axis.

    Bottom rests at local Z = 0.0. Tied neck collar & gathered tail sit at +Y end.
    """
    if xform is None:
        xform = Matrix.Identity(4)

    hw = width_m * 0.5
    hh = height_m * 0.5
    hd = depth_m * 0.5

    # Longitudinal stations t in [0..1] -> from -Y (stitched bottom edge) to +Y (tied neck)
    t_stations = [
        (0.00, 0.72, 0.24, 0.00),
        (0.14, 0.96, 0.80, 0.01),
        (0.36, 1.05, 1.02, 0.03),
        (0.62, 1.00, 0.97, 0.02),
        (0.81, 0.70, 0.68, 0.03),
        (0.89, 0.30, 0.34, 0.05),   # pinched neck collar
        (0.96, 0.39, 0.43, 0.06),   # gathered burlap flare
        (1.00, 0.26, 0.24, 0.06),
    ]
    if not tied_end:
        t_stations = t_stations[:6]

    rings = []
    verts_all = []
    for k, (t, sx, sz, slump_z) in enumerate(t_stations):
        y = -hd + t * depth_m
        ring = []
        for i in range(segs_u):
            ang = 2.0 * math.pi * i / segs_u
            ca, sa = math.cos(ang), math.sin(ang)
            px = math.copysign(abs(ca) ** 0.78, ca) * hw * sx
            pz_raw = math.copysign(abs(sa) ** 0.78, sa) * hh * sz
            if sa < 0.0:
                px *= 1.0 + 0.08 * (-sa) * (1.0 - max(0.0, t - 0.75) * 3.0)
                pz_raw *= 0.88
            ripple = 0.022 * math.sin(ang * 3.0 + t * 7.5 + seed) * (1.0 if t < 0.82 else 1.8)
            ripple += 0.015 * math.cos(ang * 5.0 - t * 4.2 + seed * 1.7)
            px *= (1.0 + ripple)
            pz = pz_raw * (1.0 + ripple * 0.6) + hh + slump_z * hh
            if t >= 0.84:
                fold = 1.0 + 0.14 * math.sin(ang * 5.0 + seed)
                px *= fold
                pz = (pz - (hh + slump_z * hh)) * fold + (hh + slump_z * hh)
            if pz < 0.008 and t < 0.82:
                pz = 0.0
            v = bm.verts.new(Vector((px, y, max(0.0, pz))))
            ring.append(v)
            verts_all.append(v)
        rings.append(ring)

    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segs_u):
            inext = (i + 1) % segs_u
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = mat_burlap
            created.append(f)

    fb = bm.faces.new(list(reversed(rings[0])))
    ft = bm.faces.new(rings[-1])
    fb.material_index = mat_burlap
    ft.material_index = mat_burlap
    created.extend([fb, ft])

    # Subtle pinched burlap corner ears tucked snugly at -Y stitched seam (soft fabric flaps, not pegs)
    for sx_ear in (-1.0, 1.0):
        ex = sx_ear * hw * 0.62
        ez = hh * 0.72
        e_pts = [
            (Vector((ex - sx_ear * 0.015, -hd + 0.032, ez)), 0.032),
            (Vector((ex + sx_ear * 0.018, -hd - 0.004, ez - 0.008)), 0.016),
        ]
        ear_v = add_swept_tube(bm, e_pts, segs=4, closed_loop=False, mat_idx=mat_burlap)
        verts_all.extend(ear_v)

    # Hemp twine rope wrapped snugly around pinched neck (t ~ 0.89)
    if tied_end:
        neck_y = -hd + 0.89 * depth_m
        neck_z = hh + 0.05 * hh
        rx = hw * 0.30 + 0.012
        rz = hh * 0.34 + 0.012
        dys = (-0.010, 0.010) if twine_loops >= 2 else (0.0,)
        rad_tw = 0.0085 if twine_loops >= 2 else 0.0125
        for dy in dys:
            pts = []
            for s in range(twine_pts):
                ang = 2.0 * math.pi * s / twine_pts
                pt = Vector((math.cos(ang) * rx, neck_y + dy, neck_z + math.sin(ang) * rz))
                pts.append((pt, rad_tw))
            rv = add_swept_tube(bm, pts, segs=4, closed_loop=True, mat_idx=mat_twine)
            verts_all.extend(rv)

    for v in verts_all:
        v.co = xform @ v.co


# =============================================================================
# 1. KARUNG GABAH SINGLE (~2.0W x 1.3H x 3.2D studs)
# =============================================================================
def build_karung_gabah_single(mats):
    bm = bmesh.new()
    W = 2.0 * STUD   # 0.560 m
    H = 1.3 * STUD   # 0.364 m
    D = 3.2 * STUD   # 0.896 m
    add_lying_burlap_sack(bm, W, H, D, segs_u=12, seed=0.4, tied_end=True, twine_loops=2, twine_pts=10, mat_burlap=0, mat_twine=1)
    shift_to_ground_center(bm, center_xy=True)
    return finalize_part("karung_gabah_single", bm, mats, smooth_deg=65.0)


# =============================================================================
# 2. KARUNG GABAH TUMPUK (~4.4W x 2.8H x 4.2D studs — 5-sack cover pile)
# =============================================================================
def build_karung_gabah_tumpuk(mats):
    bm = bmesh.new()
    # Bottom layer: 3 sacks aligned front-to-back (Y), snug side-by-side along X
    bottom_specs = [
        (Vector((-0.39, -0.02, 0.0)), Euler((0.0, 0.0, math.radians(4.0)), "XYZ"),   0.44, 0.41, 1.02, 1.2),
        (Vector(( 0.00,  0.04, 0.0)), Euler((0.0, 0.0, math.radians(176.0)), "XYZ"), 0.44, 0.43, 1.00, 2.5),
        (Vector(( 0.39, -0.03, 0.0)), Euler((0.0, 0.0, math.radians(-5.0)), "XYZ"),  0.44, 0.40, 1.02, 3.8),
    ]
    for loc, rot, w, h, d, seed in bottom_specs:
        xf = Matrix.Translation(loc) @ rot.to_matrix().to_4x4()
        add_lying_burlap_sack(bm, w, h, d, segs_u=10, seed=seed, tied_end=True, twine_loops=1, twine_pts=8, xform=xf, mat_burlap=0, mat_twine=1)

    # Top layer: 2 sacks cross-stacked perpendicular along X, resting firmly on bottom 3
    top_specs = [
        (Vector((-0.01, -0.22, 0.365)), Euler((math.radians(2.0), math.radians(-2.0), math.radians(87.0)), "XYZ"),  0.44, 0.41, 1.02, 4.9),
        (Vector(( 0.02,  0.22, 0.370)), Euler((math.radians(-2.0), math.radians(2.0), math.radians(-85.0)), "XYZ"), 0.44, 0.40, 1.00, 6.2),
    ]
    for loc, rot, w, h, d, seed in top_specs:
        xf = Matrix.Translation(loc) @ rot.to_matrix().to_4x4()
        add_lying_burlap_sack(bm, w, h, d, segs_u=10, seed=seed, tied_end=True, twine_loops=1, twine_pts=8, xform=xf, mat_burlap=0, mat_twine=1)

    shift_to_ground_center(bm, center_xy=True)
    return finalize_part("karung_gabah_tumpuk", bm, mats, smooth_deg=65.0)


# =============================================================================
# 3. KARUNG GABAH TERBUKA (~2.1W x 2.6H x 2.1D studs — open upright w/ paddy)
# =============================================================================
def build_karung_gabah_terbuka(mats):
    bm = bmesh.new()
    segs = 16

    outer_pts = [
        (0.220, 0.000),
        (0.275, 0.075),
        (0.292, 0.250),
        (0.280, 0.465),
        (0.246, 0.612),
        # Rolled-down burlap collar cuff
        (0.288, 0.630),
        (0.292, 0.688),
        (0.250, 0.726),
        (0.222, 0.706),
        # Inner wall down below paddy grain mound
        (0.206, 0.540),
    ]
    rings = []
    for r_idx, (rad, z) in enumerate(outer_pts):
        ring = []
        is_cuff = (5 <= r_idx <= 8)
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            wobble = 1.0 + 0.032 * math.sin(ang * 3.0 + z * 5.0) + 0.018 * math.cos(ang * 5.0 - z * 7.0)
            dz_cuff = 0.012 * math.sin(ang * 2.0 + 0.8) if (r_idx >= 4) else 0.0
            if is_cuff:
                wobble += 0.020 * math.sin(ang * 4.0)
            rr = rad * wobble
            zz = 0.0 if r_idx == 0 else z + dz_cuff
            ring.append(bm.verts.new(Vector((rr * math.cos(ang), rr * math.sin(ang), zz))))
        rings.append(ring)

    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segs):
            inext = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = 0
            created.append(f)
    fb = bm.faces.new(list(reversed(rings[0])))
    ft = bm.faces.new(rings[-1])
    fb.material_index = 0
    ft.material_index = 0
    created.extend([fb, ft])
    bmesh.ops.recalc_face_normals(bm, faces=created)

    # Watertight domed mound of golden-brown paddy grains (gabah) inside open mouth
    grain_profile = [
        (0.215, 0.560),
        (0.220, 0.630),
        (0.155, 0.688),
        (0.065, 0.720),
    ]
    g_rings = []
    for idx_g, (rad, z) in enumerate(grain_profile):
        ring = []
        for i in range(12):
            ang = 2.0 * math.pi * i / 12
            bump = 0.008 * math.sin(ang * 5.0 + idx_g * 1.4) + 0.005 * math.cos(ang * 7.0 - idx_g)
            rr = max(0.004, rad + (bump * 0.4 if idx_g > 0 else 0.0))
            zz = z + (bump * 0.55 if idx_g >= 2 else 0.0)
            ring.append(bm.verts.new(Vector((rr * math.cos(ang), rr * math.sin(ang), zz))))
        g_rings.append(ring)
    g_created = []
    for k in range(len(g_rings) - 1):
        r0, r1 = g_rings[k], g_rings[k + 1]
        for i in range(12):
            inext = (i + 1) % 12
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = 2
            g_created.append(f)
    gfb = bm.faces.new(list(reversed(g_rings[0])))
    gft = bm.faces.new(g_rings[-1])
    gfb.material_index = 2
    gft.material_index = 2
    g_created.extend([gfb, gft])
    bmesh.ops.recalc_face_normals(bm, faces=g_created)

    shift_to_ground_center(bm, center_xy=True)
    return finalize_part("karung_gabah_terbuka", bm, mats, smooth_deg=60.0)


# =============================================================================
# 4. TIMBANGAN KARUNG 1996 (~2.6W x 4.2H x 3.2D studs — classic iron scale)
# =============================================================================
def build_timbangan_karung(mats):
    bm = bmesh.new()
    # Target: ~0.728m W x 1.176m H x 0.896m D
    W = 0.68
    D_plat = 0.72
    hx = W * 0.5
    # Platform sits toward front (-Y); upright pillar & guard sit at rear (+Y)
    y_front = -0.44
    y_plat_back = y_front + D_plat   # +0.28
    y_col = 0.34
    H_top = 1.16

    # 1. Four short cast-iron corner feet + low wheeled/ribbed base frame
    for sx in (-1.0, 1.0):
        for sy in (y_front + 0.06, y_plat_back - 0.06):
            box_m(bm, sx * (hx - 0.06) - 0.045, sx * (hx - 0.06) + 0.045,
                  sy - 0.045, sy + 0.045, 0.000, 0.048, bevel_m=0.0, mat_idx=6)
    # Two small rear cast-iron roller wheels (classic Indonesian sack scale!)
    for sx in (-1.0, 1.0):
        cyl_m(bm, sx * (hx + 0.022), y_col - 0.02, 0.072, 0.072, 0.072, 0.036, segs=10, axis="X", mat_idx=6)
        cyl_m(bm, sx * (hx + 0.022), y_col - 0.02, 0.072, 0.018, 0.018, 0.056, segs=6, axis="X", mat_idx=7)

    # Outer base chassis skirt
    box_m(bm, -hx, hx, y_front, y_col + 0.07, 0.045, 0.130, bevel_m=0.005, mat_idx=6)
    # Slight recessed step collar between base chassis and weighing plate
    box_m(bm, -hx + 0.038, hx - 0.038, y_front + 0.038, y_plat_back - 0.028, 0.130, 0.158, bevel_m=0.0, mat_idx=6)

    # 2. Weighing Platform Plate (flat slightly beveled heavy iron deck)
    box_m(bm, -hx + 0.010, hx - 0.010, y_front + 0.008, y_plat_back, 0.156, 0.190, bevel_m=0.004, mat_idx=6)
    # Subtle raised anti-slip grip ribs across platform (4 crisp strips, proud by 6mm)
    for ry in (-0.30, -0.14, 0.02, 0.18):
        box_m(bm, -hx + 0.065, hx - 0.065, ry - 0.012, ry + 0.012, 0.190, 0.198, bevel_m=0.0, mat_idx=6)

    # 3. Vertical Rear Sack-Back Guard Rail (sandaran karung behind platform)
    for sx in (-1.0, 1.0):
        px = sx * (hx - 0.055)
        add_beam_m(bm, (px, y_plat_back + 0.01, 0.185), (px, y_plat_back + 0.01, 0.72), 0.030, 0.030, bevel_m=0.0, mat_idx=6)
    for gz in (0.34, 0.52, 0.70):
        add_beam_m(bm, (-hx + 0.055, y_plat_back + 0.01, gz), (hx - 0.055, y_plat_back + 0.01, gz), 0.026, 0.026, bevel_m=0.0, mat_idx=6)

    # 4. Upright Tapered Cast-Iron Pillar Column (center rear rising to weigh-beam housing)
    box_m(bm, -0.095, 0.095, y_col - 0.065, y_col + 0.085, 0.125, 0.215, bevel_m=0.0, mat_idx=6)
    col_pts = [
        (-0.068, 0.068, y_col - 0.042, y_col + 0.062, 0.215, 0.62),
        (-0.052, 0.052, y_col - 0.034, y_col + 0.052, 0.618, 1.00),
    ]
    for x0, x1, y0, y1, z0, z1 in col_pts:
        box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.0, mat_idx=6)
    box_m(bm, -0.078, 0.078, y_col - 0.050, y_col + 0.070, 0.595, 0.638, bevel_m=0.0, mat_idx=6)

    for sx in (-1.0, 1.0):
        add_beam_m(bm, (sx * 0.22, y_col + 0.01, 0.130), (sx * 0.055, y_col + 0.01, 0.42), 0.024, 0.028, bevel_m=0.0, mat_idx=6)

    # 5. Top Weigh-Beam Housing, Flat Graduated Beam Bar & Brass Sliding Poise (NO TEXT/NUMBERS!)
    box_m(bm, -0.095, 0.095, y_col - 0.058, y_col + 0.075, 0.995, 1.150, bevel_m=0.005, mat_idx=6)
    beam_z = 1.075
    box_m(bm, -0.018, 0.018, y_front + 0.18, y_col + 0.095, beam_z - 0.022, beam_z + 0.022, bevel_m=0.0, mat_idx=7)
    box_m(bm, -0.022, -0.016, y_front + 0.24, y_col - 0.06, beam_z - 0.014, beam_z + 0.014, bevel_m=0.0, mat_idx=7)
    box_m(bm, -0.036, 0.036, -0.06, 0.04, beam_z - 0.038, beam_z + 0.038, bevel_m=0.0, mat_idx=7)
    cyl_m(bm, 0.0, -0.01, beam_z + 0.048, 0.014, 0.010, 0.024, segs=8, axis="Z", mat_idx=7)

    fork_y = y_front + 0.17
    box_m(bm, -0.050, 0.050, fork_y - 0.018, fork_y + 0.018, beam_z - 0.065, beam_z + 0.065, bevel_m=0.0, mat_idx=6)
    rod_y = y_col + 0.105
    add_beam_m(bm, (0.0, y_col + 0.08, beam_z), (0.0, rod_y, beam_z), 0.016, 0.016, bevel_m=0.0, mat_idx=7)
    add_beam_m(bm, (0.0, rod_y, beam_z), (0.0, rod_y, beam_z - 0.16), 0.012, 0.012, bevel_m=0.0, mat_idx=7)
    cyl_m(bm, 0.0, rod_y, beam_z - 0.165, 0.052, 0.052, 0.016, segs=10, axis="Z", mat_idx=6)
    cyl_m(bm, 0.0, rod_y, beam_z - 0.140, 0.042, 0.040, 0.030, segs=10, axis="Z", mat_idx=7)
    cyl_m(bm, 0.0, rod_y, beam_z - 0.112, 0.030, 0.028, 0.024, segs=8, axis="Z", mat_idx=7)

    shift_to_ground_center(bm, center_xy=True)
    return finalize_part("timbangan_karung_1996", bm, mats)


# =============================================================================
# 5. TAMPAH BAMBU (~2.8 dia x 0.35H studs — round woven bamboo tray)
# =============================================================================
def build_tampah_bambu(mats):
    bm = bmesh.new()
    segs = 20

    # Watertight revolved dish profile (flat base -> subtle flared wall -> rim -> inner floor)
    profile = [
        (0.010, 0.000),
        (0.305, 0.000),
        (0.365, 0.032),
        (0.388, 0.088),
        (0.370, 0.092),
        (0.344, 0.036),
        (0.288, 0.014),
        (0.010, 0.012),
    ]
    add_lathe_solid(bm, profile, segs=segs, mat_idx=3)

    # Thick dark bent-bamboo rim hoop (wengku) encircling top lip
    rim_pts = []
    for s in range(segs):
        ang = 2.0 * math.pi * s / segs
        rim_pts.append((Vector((math.cos(ang) * 0.382, math.sin(ang) * 0.382, 0.088)), 0.0155))
    add_swept_tube(bm, rim_pts, segs=4, closed_loop=True, mat_idx=4)

    # 8 subtle dark bamboo lashing ties (low-tri rectangular wraps) around rim
    for s in range(8):
        ang = 2.0 * math.pi * s / 8.0
        ca, sa = math.cos(ang), math.sin(ang)
        add_beam_m(
            bm,
            (ca * 0.366, sa * 0.366, 0.086),
            (ca * 0.400, sa * 0.400, 0.086),
            0.016, 0.036, bevel_m=0.0, mat_idx=4,
        )

    shift_to_ground_center(bm, center_xy=True)
    return finalize_part("tampah_bambu", bm, mats)


# =============================================================================
# 6. KERANJANG BAMBU (~2.2 dia x 1.8H studs — round harvest basket w/ handles)
# =============================================================================
def build_keranjang_bambu(mats):
    bm = bmesh.new()
    segs = 18
    profile = [
        (0.010, 0.000),
        (0.185, 0.000),
        (0.205, 0.025),
        (0.252, 0.240),
        (0.304, 0.486),
        (0.278, 0.494),
        (0.232, 0.240),
        (0.178, 0.030),
        (0.010, 0.024),
    ]
    add_lathe_solid(bm, profile, segs=segs, mat_idx=3)

    bot_pts = [(Vector((math.cos(2 * math.pi * s / segs) * 0.202,
                        math.sin(2 * math.pi * s / segs) * 0.202, 0.022)), 0.012) for s in range(segs)]
    add_swept_tube(bm, bot_pts, segs=4, closed_loop=True, mat_idx=4)

    top_pts = [(Vector((math.cos(2 * math.pi * s / segs) * 0.294,
                        math.sin(2 * math.pi * s / segs) * 0.294, 0.486)), 0.018) for s in range(segs)]
    add_swept_tube(bm, top_pts, segs=4, closed_loop=True, mat_idx=4)

    mid_pts = [(Vector((math.cos(2 * math.pi * s / segs) * 0.258,
                        math.sin(2 * math.pi * s / segs) * 0.258, 0.255)), 0.0085) for s in range(segs)]
    add_swept_tube(bm, mid_pts, segs=4, closed_loop=True, mat_idx=4)

    for sx in (-1.0, 1.0):
        h_pts = [
            (Vector((sx * 0.290, -0.078, 0.432)), 0.013),
            (Vector((sx * 0.305, -0.068, 0.505)), 0.013),
            (Vector((sx * 0.312,  0.000, 0.542)), 0.014),
            (Vector((sx * 0.305,  0.068, 0.505)), 0.013),
            (Vector((sx * 0.290,  0.078, 0.432)), 0.013),
        ]
        add_swept_tube(bm, h_pts, segs=4, closed_loop=False, mat_idx=4)

    shift_to_ground_center(bm, center_xy=True)
    return finalize_part("keranjang_bambu", bm, mats)


# =============================================================================
# 7. SEKOP GABAH KAYU (~1.1W x 3.8L studs — rustic wooden grain scoop shovel)
# =============================================================================
def build_sekop_gabah_kayu(mats):
    bm = bmesh.new()
    W = 1.1 * STUD
    hx = W * 0.5
    y_tip = -0.53
    y_heel = -0.14
    t_base = 0.020

    box_m(bm, -hx, hx, y_tip + 0.028, y_heel, 0.000, t_base, bevel_m=0.0, mat_idx=5)
    add_beam_m(bm, (-hx + 0.004, y_tip, 0.007), (hx - 0.004, y_tip, 0.007), 0.014, 0.048, bevel_m=0.0, mat_idx=5)
    box_m(bm, -hx, hx, y_heel - 0.022, y_heel, t_base - 0.002, 0.105, bevel_m=0.0, mat_idx=5)
    for sx in (-1.0, 1.0):
        x0 = sx * (hx - 0.020) if sx > 0 else -hx
        x1 = hx if sx > 0 else -(hx - 0.020)
        box_m(bm, x0, x1, y_tip + 0.14, y_heel, t_base - 0.002, 0.088, bevel_m=0.0, mat_idx=5)
        add_beam_m(
            bm,
            (sx * (hx - 0.010), y_tip + 0.020, 0.018),
            (sx * (hx - 0.010), y_tip + 0.165, 0.078),
            0.020, 0.032, bevel_m=0.0, mat_idx=5,
        )

    box_m(bm, -0.042, 0.042, y_heel - 0.010, y_heel + 0.075, 0.022, 0.088, bevel_m=0.0, mat_idx=5)
    box_m(bm, -0.045, 0.045, y_heel + 0.018, y_heel + 0.052, 0.020, 0.090, bevel_m=0.0, mat_idx=6)

    shaft_pts = [
        (Vector((0.0, y_heel + 0.04, 0.056)), 0.020),
        (Vector((0.0, 0.12,          0.076)), 0.018),
        (Vector((0.0, 0.42,          0.106)), 0.017),
    ]
    add_swept_tube(bm, shaft_pts, segs=6, closed_loop=False, mat_idx=5)

    box_m(bm, -0.022, 0.022, 0.405, 0.465, 0.088, 0.126, bevel_m=0.0, mat_idx=5)
    cyl_m(bm, 0.0, 0.455, 0.107, 0.018, 0.018, 0.165, segs=6, axis="X", mat_idx=5)
    cyl_m(bm, 0.0, 0.408, 0.105, 0.020, 0.020, 0.022, segs=6, axis="Y", mat_idx=6)

    shift_to_ground_center(bm, center_xy=True)
    return finalize_part("sekop_gabah_kayu", bm, mats)


# =============================================================================
# PROCEDURAL PBR MATERIALS (Exact sRGB->Linear, Matte Natural + Weathered Metal)
# =============================================================================
def _new_mat(name, base_hex):
    m = bpy.data.materials.new(name)
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear(base_hex)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf


def make_burlap_material():
    """Muted hessian burlap (#8C7756), woven grid, Roughness 0.90-0.96, Metallic 0.0."""
    m, nt, bsdf = _new_mat("lumbung_burlap_1996", "#8C7756")
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    wx = nt.nodes.new("ShaderNodeTexWave")
    wx.wave_type = "BANDS"
    wx.bands_direction = "X"
    wx.inputs["Scale"].default_value = 240.0
    wx.inputs["Distortion"].default_value = 0.7
    wx.inputs["Detail"].default_value = 1.5

    wy = nt.nodes.new("ShaderNodeTexWave")
    wy.wave_type = "BANDS"
    wy.bands_direction = "Y"
    wy.inputs["Scale"].default_value = 240.0
    wy.inputs["Distortion"].default_value = 0.7
    wy.inputs["Detail"].default_value = 1.5

    weave_mix = nt.nodes.new("ShaderNodeMix")
    weave_mix.data_type = "FLOAT"
    weave_mix.inputs["Factor"].default_value = 0.50

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 12.0
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.65

    pat_mix = nt.nodes.new("ShaderNodeMix")
    pat_mix.data_type = "FLOAT"
    pat_mix.inputs["Factor"].default_value = 0.68

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.14
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#7A6748")
    el_m = ramp.color_ramp.elements.new(0.54)
    el_m.color = kl.hex_to_linear("#8C7756")
    ramp.color_ramp.elements[2].position = 0.90
    ramp.color_ramp.elements[2].color = kl.hex_to_linear("#9A8461")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
    ao.inputs["Distance"].default_value = 0.10
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.24  # Subtle crevice only, zero cast shadows

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.90
    rm.inputs["To Max"].default_value = 0.96

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.0025

    nt.links.new(tc.outputs["UV"], wx.inputs["Vector"])
    nt.links.new(tc.outputs["UV"], wy.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(wx.outputs["Fac"], weave_mix.inputs["A"])
    nt.links.new(wy.outputs["Fac"], weave_mix.inputs["B"])
    nt.links.new(weave_mix.outputs["Result"], pat_mix.inputs["A"])
    nt.links.new(noise.outputs["Fac"], pat_mix.inputs["B"])
    nt.links.new(pat_mix.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(weave_mix.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_twine_material():
    """Dry hemp twine rope (#A38B62), Roughness 0.94, Metallic 0.0."""
    m, nt, bsdf = _new_mat("lumbung_twine_1996", "#A38B62")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#A38B62")
    bsdf.inputs["Roughness"].default_value = 0.94
    bsdf.inputs["Metallic"].default_value = 0.0
    return m


def make_gabah_material():
    """Golden-brown unhusked paddy rice grains (#9B8048), Roughness 0.88-0.95, Metallic 0.0."""
    m, nt, bsdf = _new_mat("lumbung_gabah_1996", "#9B8048")
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 0.9, 1.4)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 68.0
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 26.0
    noise.inputs["Detail"].default_value = 6.0

    mix_f = nt.nodes.new("ShaderNodeMix")
    mix_f.data_type = "FLOAT"
    mix_f.inputs["Factor"].default_value = 0.45

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.14
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#765E32")
    el_m = ramp.color_ramp.elements.new(0.52)
    el_m.color = kl.hex_to_linear("#9B8048")
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = kl.hex_to_linear("#B3975B")

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.88
    rm.inputs["To Max"].default_value = 0.95
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.004

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], vor.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(vor.outputs["Color"], mix_f.inputs["A"])
    nt.links.new(noise.outputs["Fac"], mix_f.inputs["B"])
    nt.links.new(mix_f.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_bamboo_material(name="lumbung_bamboo_1996", c_dark="#78623C", c_mid="#8A7248", c_lit="#987F53", weave_scale=210.0):
    """Woven muted bamboo (#8A7248), basket-weave pattern, Roughness 0.86-0.94, Metallic 0.0."""
    m, nt, bsdf = _new_mat(name, c_mid)
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))

    wx = nt.nodes.new("ShaderNodeTexWave")
    wx.wave_type = "BANDS"
    wx.bands_direction = "X"
    wx.inputs["Scale"].default_value = weave_scale
    wx.inputs["Distortion"].default_value = 0.6

    wy = nt.nodes.new("ShaderNodeTexWave")
    wy.wave_type = "BANDS"
    wy.bands_direction = "Y"
    wy.inputs["Scale"].default_value = weave_scale
    wy.inputs["Distortion"].default_value = 0.6

    w_mix = nt.nodes.new("ShaderNodeMix")
    w_mix.data_type = "FLOAT"
    w_mix.inputs["Factor"].default_value = 0.50

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 5.0

    p_mix = nt.nodes.new("ShaderNodeMix")
    p_mix.data_type = "FLOAT"
    p_mix.inputs["Factor"].default_value = 0.62

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.16
    ramp.color_ramp.elements[0].color = kl.hex_to_linear(c_dark)
    el_m = ramp.color_ramp.elements.new(0.54)
    el_m.color = kl.hex_to_linear(c_mid)
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = kl.hex_to_linear(c_lit)

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
    ao.inputs["Distance"].default_value = 0.08
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.22

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.86
    rm.inputs["To Max"].default_value = 0.94

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.0028

    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wx.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wy.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(wx.outputs["Fac"], w_mix.inputs["A"])
    nt.links.new(wy.outputs["Fac"], w_mix.inputs["B"])
    nt.links.new(w_mix.outputs["Result"], p_mix.inputs["A"])
    nt.links.new(noise.outputs["Fac"], p_mix.inputs["B"])
    nt.links.new(p_mix.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(w_mix.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_wood_material():
    """Rustic weathered barn wood (#5E4A38), Roughness 0.86-0.95, Metallic 0.0."""
    m, nt, bsdf = _new_mat("lumbung_wood_1996", "#5E4A38")
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6.0, 1.5, 4.0)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 4.2
    wave.inputs["Distortion"].default_value = 4.5
    wave.inputs["Detail"].default_value = 3.5

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 11.0
    noise.inputs["Detail"].default_value = 7.0

    mix_g = nt.nodes.new("ShaderNodeMix")
    mix_g.data_type = "FLOAT"
    mix_g.inputs["Factor"].default_value = 0.45

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.16
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#433426")
    el_m = ramp.color_ramp.elements.new(0.54)
    el_m.color = kl.hex_to_linear("#5E4A38")
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = kl.hex_to_linear("#715A44")

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.86
    rm.inputs["To Max"].default_value = 0.95

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.002

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix_g.inputs["A"])
    nt.links.new(noise.outputs["Fac"], mix_g.inputs["B"])
    nt.links.new(mix_g.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(mix_g.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_cast_iron_material():
    """Weathered dark cast iron (#3B3F42), Roughness 0.62-0.70, Metallic 0.55."""
    m, nt, bsdf = _new_mat("lumbung_cast_iron_1996", "#3B3F42")
    bsdf.inputs["Metallic"].default_value = 0.55

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 26.0
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.65

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.22
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#2E3235")
    el_m = ramp.color_ramp.elements.new(0.58)
    el_m.color = kl.hex_to_linear("#3B3F42")
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = kl.hex_to_linear("#4E473F")  # subtle brown oxidation, non-red

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.62
    rm.inputs["To Max"].default_value = 0.70

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.002

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_worn_brass_material():
    """Small worn brass/bronze scale beam bar & poise (#8D7956), Roughness 0.48-0.58, Metallic 0.60."""
    m, nt, bsdf = _new_mat("lumbung_brass_worn_1996", "#8D7956")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#8D7956")
    bsdf.inputs["Roughness"].default_value = 0.52
    bsdf.inputs["Metallic"].default_value = 0.60
    return m


# =============================================================================
# FINALIZE, VALIDATE, SHARED 2048px PBR BAKE, EXPORT & MULTI-ANGLE PREVIEWS
# =============================================================================
def finalize_part(name, bm, mats, smooth_deg=40.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = Vector((0.0, 0.0, 0.0))
    for m in mats:
        obj.data.materials.append(m)
    kl.select_only(obj)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth_deg))
    return obj


def validate_parts(parts, max_total_tris=5800):
    print(f"\n=== {ASSET_NAME.upper()} VALIDATION ===")
    tot = 0
    for o in parts:
        bm_v = bmesh.new()
        bm_v.from_mesh(o.data)
        fix_all_island_normals(bm_v)
        bm_v.to_mesh(o.data)
        nm = sum(1 for e in bm_v.edges if not e.is_manifold)
        tr = sum(len(f.verts) - 2 for f in bm_v.faces)
        isl, inv = kl._count_inverted_islands(bm_v)
        bm_v.free()
        o.data.update()
        has_uv = len(o.data.uv_layers) > 0
        xs = [v.co.x for v in o.data.vertices]
        ys = [v.co.y for v in o.data.vertices]
        zs = [v.co.z for v in o.data.vertices]
        ws = (max(xs) - min(xs)) / STUD
        ds = (max(ys) - min(ys)) / STUD
        hs = (max(zs) - min(zs)) / STUD
        tot += tr
        print(
            f"  [PASS] {o.name:24s} | tris={tr:4d} | isl={isl:2d} | nm={nm} | inv={inv} | uv={has_uv} | "
            f"bbox(studs)={ws:.2f}W x {ds:.2f}D x {hs:.2f}H"
        )
        assert nm == 0, f"{o.name} has {nm} non-manifold edges"
        assert inv == 0, f"{o.name} has {inv} inverted islands"
        assert has_uv, f"{o.name} missing UVs"
    print(f"TOTAL TRIS across {len(parts)} MeshParts: {tot} (budget <= {max_total_tris})")
    assert tot <= max_total_tris, f"Total tris {tot} exceeds {max_total_tris}"
    return tot


def bake_shared_pbr(parts, res=2048, samples=12):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 10

    unique_mats = list({m for o in parts for m in o.data.materials if m})

    def _bake(suffix, btype, cs, pfilter=None):
        img_name = f"{ASSET_NAME}_{suffix}"
        img = bpy.data.images.new(img_name, width=res, height=res, alpha=False)
        img.colorspace_settings.name = cs
        tmp = []
        for mat in unique_mats:
            nt = mat.node_tree
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = img
            nt.nodes.active = node
            tmp.append((nt, node))
        for idx, o in enumerate(parts):
            scene.render.bake.use_clear = (idx == 0)
            kl.select_only(o)
            if pfilter:
                bpy.ops.object.bake(type=btype, pass_filter=pfilter)
            else:
                bpy.ops.object.bake(type=btype)
        out_p = os.path.join(TEX_DIR, f"{img_name}.png")
        img.filepath_raw = out_p
        img.file_format = "PNG"
        img.save()
        for nt, node in tmp:
            nt.nodes.remove(node)
        print(f"Baked shared {suffix} ({res}px) -> {out_p}")
        return out_p

    col_p = _bake("color", "DIFFUSE", "sRGB", pfilter={"COLOR"})
    rough_p = _bake("roughness", "ROUGHNESS", "Non-Color")
    norm_p = _bake("normal", "NORMAL", "Non-Color")

    # Bake Metallic map cleanly via temporary Emission node (Cycles has no native METALLIC bake type)
    saved_links = []
    temp_nodes = []
    for mat in unique_mats:
        nt = mat.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        orig_link = out.inputs["Surface"].links[0].from_socket
        saved_links.append((nt, out, orig_link))
        met_val = bsdf.inputs["Metallic"].default_value
        emit = nt.nodes.new("ShaderNodeEmission")
        emit.inputs["Color"].default_value = (met_val, met_val, met_val, 1.0)
        emit.inputs["Strength"].default_value = 1.0
        nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
        temp_nodes.append((nt, emit))

    met_p = _bake("metallic", "EMIT", "Non-Color")

    # Restore original Principled BSDF surface links
    for nt, out, orig_link in saved_links:
        nt.links.new(orig_link, out.inputs["Surface"])
    for nt, emit in temp_nodes:
        nt.nodes.remove(emit)

    return col_p, rough_p, met_p, norm_p


def build_baked_material(col_p, rough_p, met_p, norm_p):
    m = bpy.data.materials.new(f"{ASSET_NAME}_baked")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    def add_img(path, cs):
        n = nt.nodes.new("ShaderNodeTexImage")
        im = bpy.data.images.load(path, check_existing=True)
        im.colorspace_settings.name = cs
        n.image = im
        return n

    c_n = add_img(col_p, "sRGB")
    r_n = add_img(rough_p, "Non-Color")
    m_n = add_img(met_p, "Non-Color")
    n_n = add_img(norm_p, "Non-Color")
    nmap = nt.nodes.new("ShaderNodeNormalMap")

    nt.links.new(c_n.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(r_n.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(m_n.outputs["Color"], bsdf.inputs["Metallic"])
    nt.links.new(n_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def setup_studio_render(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    scene.view_settings.view_transform = "Standard"

    # Neutral matte studio floor plane (only for preview renders — NOT exported!)
    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0.0, 0.0, -0.001))
    floor = bpy.context.active_object
    floor.name = "_preview_floor"
    fm = bpy.data.materials.new("_preview_floor_mat")
    if bpy.app.version < (5, 0, 0):
        fm.use_nodes = True
    fbsdf = next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    fbsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#6E7370")
    fbsdf.inputs["Roughness"].default_value = 0.96
    floor.data.materials.append(fm)

    w = scene.world or bpy.data.worlds.new("StudioWorld")
    scene.world = w
    if bpy.app.version < (5, 0, 0):
        w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs[1].default_value = 1.05

    for name, loc, energy, size in [
        ("Key", (-2.6, -3.0, 3.6), 240.0, 2.8),
        ("Fill", (2.8, -1.8, 2.2), 110.0, 2.4),
        ("Rim", (0.0, 3.2, 2.6), 95.0, 2.6),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0.0, 0.0, 0.35)) - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)

    cam_d = bpy.data.cameras.new("VerifyCam")
    cam = bpy.data.objects.new("VerifyCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam, floor


def render_view(cam, scene, loc, target, lens, filename):
    cam.location = Vector(loc)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector(target) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = lens
    out_p = os.path.join(PREV_DIR, filename)
    scene.render.filepath = out_p
    bpy.ops.render.render(write_still=True)
    print(f"Rendered preview -> {out_p}")


def main():
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(PREV_DIR)
    kl.reset_scene()

    mats = [
        make_burlap_material(),          # 0: Burlap hessian #8C7756
        make_twine_material(),           # 1: Hemp twine #A38B62
        make_gabah_material(),           # 2: Paddy rice grains #9B8048
        make_bamboo_material(),          # 3: Woven bamboo #8A7248
        make_bamboo_material("lumbung_bamboo_dark_1996", "#554429", "#645032", "#725B39", weave_scale=230.0),  # 4: Dark bamboo rim/handles
        make_wood_material(),            # 5: Weathered barn wood #5E4A38
        make_cast_iron_material(),       # 6: Cast iron #3B3F42 (Metallic 0.55, Rough 0.62-0.70)
        make_worn_brass_material(),      # 7: Worn brass scale beam #8D7956 (Metallic 0.60, Rough 0.52)
    ]

    obj_single    = build_karung_gabah_single(mats)
    obj_tumpuk    = build_karung_gabah_tumpuk(mats)
    obj_terbuka   = build_karung_gabah_terbuka(mats)
    obj_timbangan = build_timbangan_karung(mats)
    obj_tampah    = build_tampah_bambu(mats)
    obj_keranjang = build_keranjang_bambu(mats)
    obj_sekop     = build_sekop_gabah_kayu(mats)

    parts = [
        obj_single,
        obj_tumpuk,
        obj_terbuka,
        obj_timbangan,
        obj_tampah,
        obj_keranjang,
        obj_sekop,
    ]

    # Shared non-overlapping Smart-UV pack across all 7 MeshParts
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_tumpuk
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.012)
    bpy.ops.object.mode_set(mode="OBJECT")

    validate_parts(parts, max_total_tris=5800)

    col_p, rough_p, met_p, norm_p = bake_shared_pbr(parts, res=2048, samples=12)
    baked_mat = build_baked_material(col_p, rough_p, met_p, norm_p)
    for o in parts:
        o.data.materials.clear()
        o.data.materials.append(baked_mat)

    # Export all 7 separate MeshParts at rest origin (0, 0, 0) with export_apply=False
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.location = Vector((0.0, 0.0, 0.0))
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_tumpuk
    bpy.ops.export_scene.gltf(
        filepath=GLB_PATH,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    glb_bytes = os.path.getsize(GLB_PATH)
    print(f"Exported 7-part Roblox-ready GLB -> {GLB_PATH} ({glb_bytes:,} bytes)")

    # Arrange cleanly in a studio gallery layout for master .blend & multi-angle renders
    obj_tumpuk.location    = Vector((-1.05,  0.40, 0.0))
    obj_timbangan.location = Vector(( 0.35,  0.45, 0.0))
    obj_terbuka.location   = Vector(( 1.25,  0.30, 0.0))
    obj_single.location    = Vector((-1.05, -0.78, 0.0))
    obj_single.rotation_euler = (0.0, 0.0, math.radians(78.0))
    obj_tampah.location    = Vector((-0.05, -0.78, 0.0))
    obj_keranjang.location = Vector(( 0.85, -0.78, 0.0))
    obj_sekop.location     = Vector(( 1.55, -0.58, 0.0))
    obj_sekop.rotation_euler = (0.0, 0.0, math.radians(-18.0))

    # Save master .blend
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"Saved master blend -> {BLEND_PATH}")

    # Render multi-angle Cycles previews
    scene = bpy.context.scene
    cam, _floor = setup_studio_render(scene)

    render_view(cam, scene, (0.35, -3.55, 1.85), (0.20, -0.10, 0.36), 38.0, "01_hero_34.png")
    render_view(cam, scene, (-0.25, 3.25, 1.95), (0.15, -0.10, 0.38), 38.0, "02_back_34.png")
    render_view(cam, scene, (0.20, -0.25, 4.45), (0.20, -0.12, 0.25), 35.0, "03_top_overview.png")
    render_view(cam, scene, (-0.18, -2.45, 1.32), (-0.18, 0.35, 0.50), 38.0, "04_detail_sacks_and_scale.png")
    render_view(cam, scene, (0.65, -2.35, 0.98), (0.68, -0.55, 0.24), 44.0, "05_detail_bamboo_and_shovel.png")


if __name__ == "__main__":
    main()
