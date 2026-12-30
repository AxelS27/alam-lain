r"""Desa Jagad Liya (1996) — D04 Rumah Warga Sawah (Enterable Jalur Tikus Barat Sawah)
Steam-Quality Enterable 1996 Rural Central Java Village House — Cycles PBR + GLB Export

Matches live gray-box footprint D04_RumahWargaSawah (rotY=-18.0° in Studio):
  - Scale: 1 Roblox stud = 0.28 m | Blender +Z up | Front = -Y (faces village lane +Z in Studio)
  - Main House: 40W x 32D studs (X: -20..+20, Y: -16..+16), WALL_H = 11.50 on DECK_Z = 2.00
    (Limasan ridge Z = 25.80, kerpus cap top ~26.52 studs).
  - East L-Wing (Dapur / Side Passage): 18W x 20D studs flush on East (+X) side
    (X: +20..+38, Y: -15..+5 -> center X=+29.0, Blender Y=-5.0 matching rotated gray-box offset),
    WALL_H = 9.50 (WING_WALL_TOP = 11.50), lower 3-slope hipped roof tucked cleanly below Main fascia.
  - Front Covered Veranda (Teras): 34W x 6D studs (X: -17..+17, Y: -22..-16) with signature
    brick half-pillars capped in concrete & topped by timber posts + knee braces (skoor) + concrete steps.
  - Distinct 1996 Village Look:
      * Exposed damp red-brick dado (#6B4435) + warm aged beige plaster (#A69D8D / #8D8679) w/ moss streaks (#56604E)
      * Muted vintage Javanese moss-sage shutters (#4A6646 blended w/ #4E3D2E teak) + teak frames
      * Real 3D terracotta ventilation lattice blocks (roster) high under eaves & flanking east exit
      * Warmer aged terracotta Limasan clay tile roof (#8F5945 / #7E4C3A) w/ dedicated kerpus/rib material
  - Standardized Reusable Kit Door Cutouts (NO doors or door kusen baked inside GLB!):
      * Front Main Door (-Y):     5.10W x 8.25H at (X =  0.0, Y = -16.0, Z = 2.00..10.25) -> Door_Wood_Plank_1996 / Door_Single_Panel_1996
      * East Wing Exit Door (+X): 5.10W x 8.25H at (X = +38.0, Y =  -5.0, Z = 2.00..10.25) -> Door_Wood_Plank_1996
      * Interior Wing Archway:    7.50W x 9.00H OPEN at (X = +20.0, Y = -5.0, Z = 2.00..11.00)
  - 12 Convex-split MeshParts (0 non-manifold edges, 0 inverted islands, ~9,000-13,000 tris):
      d04_plinth_floor, d04_veranda, d04_wall_front, d04_wall_back, d04_wall_left, d04_wall_right,
      d04_wing_walls, d04_int_partitions, d04_roof_trusses, d04_roof_main, d04_roof_wing,
      d04_windows_roster

Run headless (thread-capped for parallel builds):
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/d04_rumah_warga_sawah.py -- --bake
"""

import math
import os
import sys
import json
import bpy
import bmesh
from mathutils import Vector, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "d04_rumah_warga_sawah")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "d04_rumah_warga_sawah")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "d04_rumah_warga_sawah_master.blend")
GLB_OUT = os.path.join(MESH_DIR, "d04_rumah_warga_sawah.glb")
META_OUT = os.path.join(ROOT_DIR, "build", "d04_rumah_warga_sawah_meta.json")

# CPU/Thread hygiene for parallel Blender jobs
MAX_THREADS = 4
BAKE_SAMPLES = 4
PREVIEW_SAMPLES = 20

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (Roblox Studs; 1 stud = 0.28 m; +Z up; Front = -Y)
# =============================================================================
DECK_Z = 2.00
EXT_T = 1.00                          # Exact match to doors_1996_kit.py WALL_T = 1.00

# Main House: 40W x 32D
MX0, MX1 = -20.0, 20.0
MY0, MY1 = -16.0, 16.0
MAIN_WALL_H = 11.50
MAIN_WALL_TOP = DECK_Z + MAIN_WALL_H  # 13.50
MAIN_DADO_Z = 4.30                    # Damp exposed red-brick dado height

# East L-Wing (Dapur / Side Passage): 18W x 20D flush at X = +20.0, Y centered at -5.0
WX0, WX1 = 20.0, 38.0
WY0, WY1 = -15.0, 5.0
WING_WALL_H = 9.50
WING_WALL_TOP = DECK_Z + WING_WALL_H  # 11.50
WING_DADO_Z = 4.00

# Front Covered Veranda (Teras): 34W x 6D on -Y front of Main House
PX0, PX1 = -17.0, 17.0
PY0, PY1 = -22.0, -16.0

# Exact Reusable Door Kit Cutouts (NO doors or door kusen baked inside GLB!)
DOOR_W = 5.10
DOOR_H = 8.25
FRONT_DOOR_X = 0.0                    # Center on Y = -16.0 (X: -2.55..+2.55)
EAST_DOOR_Y = -5.0                    # Center on X = +38.0 (Y: -7.55..-2.45)

# Wide Open Interior Timber Archway connecting Ruang Tamu <-> East L-Wing (Dapur)
ARCH_Y = -5.0
ARCH_W = 7.50                         # Y: -8.75..-1.25
ARCH_H = 9.00                         # Z: 2.00..11.00

# Bedroom Alcove Partition (Kamar Samping inside NW quadrant of Main House)
BED_X = -5.50                         # East partition wall of alcove (X: -19.48..-5.50)
BED_Y = 1.00                          # South partition wall of alcove (Y: +1.00..+15.48)
BED_T = 0.64                          # Partition wall thickness
BED_ENTRY_Y = 8.25                    # Centered on bedroom east wall (+1.32..+15.48)
BED_ENTRY_W = 6.00                    # Y: +5.25..+11.25
BED_ENTRY_H = 8.80                    # Z: 2.00..10.80

# Main House Limasan 4-Slope Terracotta Roof
M_OH = 2.40
M_EX0, M_EX1 = MX0 - M_OH, MX1 + M_OH  # -22.4..+22.4
M_EY0, M_EY1 = MY0 - M_OH, MY1 + M_OH  # -18.4..+18.4
M_RX0, M_RX1 = -5.0, 5.0               # 10-stud classic Javanese ridge
M_RY = 0.0
M_EAVE_Z = 15.10                       # Thick 0.48 -> bottom 14.62; fascia bottom 14.50
M_RIDGE_Z = 25.80                      # Kerpus cap top ~26.52 studs (target ~25-27!)
M_ROOF_THICK = 0.48

# Porch Lean-to Terracotta Skirt Roof (tucked cleanly below Main front roster band Z=12.20!)
P_Y_TOP, P_Z_TOP = MY0 - 0.52, 11.88   # Meets front wall cleanly below roster band
P_Y_BOT, P_Z_BOT = PY0 - 1.35, 10.12   # 1.35 overhang past porch edge (Y=-23.35)
P_ROOF_THICK = 0.34

# East Wing 3-Slope Hipped Limasan Roof (flush at X = +20.54, ZERO poke into Main Hall!)
W_OH = 1.90
W_EX0 = MX1 + EXT_T * 0.5 + 0.04       # +20.54 (stops cleanly outside Main Hall East wall!)
W_EX1 = WX1 + W_OH                     # +39.90
W_EY0, W_EY1 = WY0 - W_OH, WY1 + W_OH  # -16.90..+6.90
W_RY = (WY0 + WY1) * 0.5               # -5.0
W_RX0 = W_EX0
W_RX1 = 29.80
W_EAVE_Z = 11.48                       # Thick 0.40 -> bottom 11.08; fascia bottom 10.96
W_RIDGE_Z = 14.12                      # Kerpus cap top 14.42 < Main fascia bottom 14.50!
W_ROOF_THICK = 0.40

# Windows: (axis, coord, center, width, z0, z1, has_shutters, out_sign, tag)
WINDOWS = [
    # Main Front (-Y = -16.0): framing front door symmetrically, unobstructed by veranda pillars!
    ("Y", MY0, -11.0, 5.00, 5.20, 9.60, True, -1, "main_s_w"),
    ("Y", MY0,  11.0, 5.00, 5.20, 9.60, True, -1, "main_s_e"),
    # Main Back (+Y = +16.0): bedroom + twin ruang tamu back windows
    ("Y", MY1, -12.5, 4.80, 5.40, 9.60, True, +1, "main_n_bed"),
    ("Y", MY1,   2.5, 4.80, 5.40, 9.60, True, +1, "main_n_mid"),
    ("Y", MY1,  12.5, 4.80, 5.40, 9.60, True, +1, "main_n_e"),
    # Main West (-X = -20.0): sitting nook + bedroom alcove
    ("X", MX0,  -7.5, 4.80, 5.40, 9.60, True, -1, "main_w_nook"),
    ("X", MX0,   8.5, 4.80, 5.40, 9.60, True, -1, "main_w_bed"),
    # Main East (+X = +20.0, north of East Wing): peeks out onto the sawah!
    ("X", MX1,  10.5, 4.60, 5.40, 9.60, True, +1, "main_e_sawah"),
    # East Wing (Dapur): South & North cross-ventilation windows overlooking sawah (lowered slightly for crisp roster band!)
    ("Y", WY0,  29.0, 4.80, 5.10, 9.00, True, -1, "wing_s"),
    ("Y", WY1,  29.0, 4.80, 5.10, 9.00, True, +1, "wing_n"),
]

# Terracotta Roster Ventilation Lattice Bays: (axis, coord, s0, s1, z0, z1, n_cells)
# Strictly above porch flashing (12.10 < 12.22), door architraves (10.64), fascia (10.96), and clear of pilasters!
MAIN_ROSTERS = [
    # Front (-Y = -16.0)
    ("Y", MY0, -13.3, -8.7, 12.22, 13.02, 4),
    ("Y", MY0,  -2.3,  2.3, 12.22, 13.02, 4),
    ("Y", MY0,   8.7, 13.3, 12.22, 13.02, 4),
    # Back (+Y = +16.0)
    ("Y", MY1, -14.8, -10.2, 12.12, 12.92, 4),
    ("Y", MY1,   0.2,   4.8, 12.12, 12.92, 4),
    ("Y", MY1,  10.2,  14.8, 12.12, 12.92, 4),
    # West (-X = -20.0)
    ("X", MX0,  -9.8,  -5.2, 12.12, 12.92, 4),
    ("X", MX0,   6.2,  10.8, 12.12, 12.92, 4),
    # East (+X = +20.0, north of East Wing)
    ("X", MX1,   8.2,  12.8, 12.12, 12.92, 4),
]

WING_ROSTERS = [
    # Wing South & North (lowered so fully visible beneath 10.96 fascia!)
    ("Y", WY0,  26.7,  31.3,  9.65, 10.37, 4),
    ("Y", WY1,  26.7,  31.3,  9.65, 10.37, 4),
    # Wing East flanking East Exit Door (-7.55..-2.45) -> avoids door architrave cleanly!
    ("X", WX1, -12.0,  -9.6,  9.20, 10.00, 2),
    ("X", WX1,  -0.4,   2.0,  9.20, 10.00, 2),
]


# =============================================================================
# MATHEMATICAL ROOF HELPERS (Zero drooping eaves, zero truss poking!)
# =============================================================================
def main_roof_z(x: float, y: float) -> float:
    """Exact top surface Z of the 4-slope Main Limasan roof."""
    ty = abs(y - M_RY) / (M_EY1 - M_RY)
    dx = max(0.0, abs(x) - M_RX1)
    tx = dx / (M_EX1 - M_RX1)
    t = max(tx, ty)
    return M_RIDGE_Z - (M_RIDGE_Z - M_EAVE_Z) * t


def wing_roof_z(x: float, y: float) -> float:
    """Exact top surface Z of the 3-slope East Wing hipped roof."""
    ty = abs(y - W_RY) / (W_EY1 - W_RY)
    dx = max(0.0, x - W_RX1)
    tx = dx / (W_EX1 - W_RX1)
    t = max(tx, ty)
    return W_RIDGE_Z - (W_RIDGE_Z - W_EAVE_Z) * t


# =============================================================================
# CLOSED-SOLID GEOMETRY PRIMITIVES (Zero Z-Fighting, Outward Normals)
# =============================================================================
def add_box(bm, x0, x1, y0, y1, z0, z1, mat_idx=0):
    if x1 <= x0 + 1e-4 or y1 <= y0 + 1e-4 or z1 <= z0 + 1e-4:
        return []
    cx = (x0 + x1) * 0.5 * STUD
    cy = (y0 + y1) * 0.5 * STUD
    cz = (z0 + z1) * 0.5 * STUD
    sx = (x1 - x0) * STUD
    sy = (y1 - y0) * STUD
    sz = (z1 - z0) * STUD
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    bmesh.ops.transform(
        bm,
        matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0)),
        verts=verts,
    )
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
    return verts


def add_beam(bm, p0, p1, thick, height, mat_idx=0):
    """Exact point-to-point closed-solid beam (cannot reverse or flip!)."""
    v0 = Vector(p0) * STUD
    v1 = Vector(p1) * STUD
    dv = v1 - v0
    length = dv.length
    if length < 1e-4:
        return
    z_axis = dv.normalized()
    up_ref = Vector((0, 0, 1)) if abs(z_axis.z) < 0.95 else Vector((1, 0, 0))
    x_axis = up_ref.cross(z_axis).normalized()
    y_axis = z_axis.cross(x_axis).normalized()
    rot = Matrix((
        (x_axis.x, y_axis.x, z_axis.x, 0),
        (x_axis.y, y_axis.y, z_axis.y, 0),
        (x_axis.z, y_axis.z, z_axis.z, 0),
        (0, 0, 0, 1),
    ))
    mid = (v0 + v1) * 0.5
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    bmesh.ops.transform(
        bm,
        matrix=Matrix.Translation(mid) @ rot @ Matrix.Diagonal((thick * STUD, height * STUD, length, 1.0)),
        verts=verts,
    )
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx


def add_quad_slab(bm, p0, p1, p2, p3, thick, mat_idx):
    """Closed-solid sloped roof plate from 4 top corner points in studs (CCW from +Z)."""
    bot = [bm.verts.new((p[0] * STUD, p[1] * STUD, (p[2] - thick) * STUD)) for p in (p0, p1, p2, p3)]
    top = [bm.verts.new((p[0] * STUD, p[1] * STUD, p[2] * STUD)) for p in (p0, p1, p2, p3)]
    for verts in [
        (bot[0], bot[3], bot[2], bot[1]),
        (top[0], top[1], top[2], top[3]),
        (bot[0], bot[1], top[1], top[0]),
        (bot[1], bot[2], top[2], top[1]),
        (bot[2], bot[3], top[3], top[2]),
        (bot[3], bot[0], top[0], top[3]),
    ]:
        f = bm.faces.new(verts)
        f.material_index = mat_idx


def add_tri_slab(bm, p0, p1, p2, thick, mat_idx):
    """Closed-solid sloped triangular hip plate from 3 top corner points in studs (CCW from +Z)."""
    bot = [bm.verts.new((p[0] * STUD, p[1] * STUD, (p[2] - thick) * STUD)) for p in (p0, p1, p2)]
    top = [bm.verts.new((p[0] * STUD, p[1] * STUD, p[2] * STUD)) for p in (p0, p1, p2)]
    for verts in [
        (bot[0], bot[2], bot[1]),
        (top[0], top[1], top[2]),
        (bot[0], bot[1], top[1], top[0]),
        (bot[1], bot[2], top[2], top[1]),
        (bot[2], bot[0], top[0], top[2]),
    ]:
        f = bm.faces.new(verts)
        f.material_index = mat_idx


def add_sloped_slab_y(bm, x0, x1, y0, z0, y1, z1, thick, mat_idx):
    add_quad_slab(bm, (x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1), thick, mat_idx)


def add_dado_plaster_wall(bm, axis, coord, t, a0, a1, z_bot, z_dado, z_top, openings, mi, upper_mat_key="plaster"):
    """Exact 2D rectangular decomposition around openings -> damp red-brick dado + aged beige plaster.
    Zero overlapping coplanar faces and zero non-manifold edges!"""
    ht = t * 0.5
    xs = sorted(
        {round(a0, 4), round(a1, 4)}
        | {round(max(a0, oc - ow * 0.5), 4) for (oc, ow, _, _) in openings}
        | {round(min(a1, oc + ow * 0.5), 4) for (oc, ow, _, _) in openings}
    )
    zs = sorted(
        {round(z_bot, 4), round(z_dado, 4), round(z_top, 4)}
        | {round(max(z_bot, oz0), 4) for (_, _, oz0, _) in openings}
        | {round(min(z_top, oz1), 4) for (_, _, _, oz1) in openings}
    )

    def _is_open(sm, zm):
        for (oc, ow, oz0, oz1) in openings:
            if (oc - ow * 0.5 + 1e-4) < sm < (oc + ow * 0.5 - 1e-4) and (oz0 + 1e-4) < zm < (oz1 - 1e-4):
                return True
        return False

    def _band_mat(zm):
        return mi["brick"] if zm < z_dado else mi[upper_mat_key]

    for i in range(len(xs) - 1):
        s0, s1 = xs[i], xs[i + 1]
        if s1 - s0 < 1e-3:
            continue
        sm = (s0 + s1) * 0.5
        run_z0, run_z1, run_m = None, None, None
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            if zb - za < 1e-3:
                continue
            zm = (za + zb) * 0.5
            if _is_open(sm, zm):
                if run_m is not None:
                    if axis == "Y":
                        add_box(bm, s0, s1, coord - ht, coord + ht, run_z0, run_z1, run_m)
                    else:
                        add_box(bm, coord - ht, coord + ht, s0, s1, run_z0, run_z1, run_m)
                    run_m = None
                continue
            m = _band_mat(zm)
            if run_m == m and abs(za - run_z1) < 1e-3:
                run_z1 = zb
            else:
                if run_m is not None:
                    if axis == "Y":
                        add_box(bm, s0, s1, coord - ht, coord + ht, run_z0, run_z1, run_m)
                    else:
                        add_box(bm, coord - ht, coord + ht, s0, s1, run_z0, run_z1, run_m)
                run_z0, run_z1, run_m = za, zb, m
        if run_m is not None:
            if axis == "Y":
                add_box(bm, s0, s1, coord - ht, coord + ht, run_z0, run_z1, run_m)
            else:
                add_box(bm, coord - ht, coord + ht, s0, s1, run_z0, run_z1, run_m)


def fix_all_island_normals(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    visited = set()
    for start_f in bm.faces:
        if start_f in visited:
            continue
        island = []
        stack = [start_f]
        visited.add(start_f)
        while stack:
            f = stack.pop()
            island.append(f)
            for e in f.edges:
                for lf in e.link_faces:
                    if lf not in visited:
                        visited.add(lf)
                        stack.append(lf)
        signed_vol = 0.0
        for f in island:
            v0 = f.verts[0].co
            for i in range(1, len(f.verts) - 1):
                v1 = f.verts[i].co
                v2 = f.verts[i + 1].co
                signed_vol += v0.dot(v1.cross(v2)) / 6.0
        if signed_vol < 0.0:
            bmesh.ops.reverse_faces(bm, faces=island)


def finalize_mesh(name, bm, mats, island_margin=0.008):
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for m in mats:
        obj.data.materials.append(m)
    kl.select_only(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=island_margin)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


# =============================================================================
# AUTOMATED COPLANAR Z-FIGHTING + ROOF TRUSS CLEARANCE AUDITS
# =============================================================================
def audit_coplanar_overlaps(objs, dist_tol=0.004, min_overlap=0.008):
    """Detect same-facing coplanar overlapping triangles across all objects (catches Z-fighting!)."""
    planes = {}
    for obj in objs:
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        for tri in me.loop_triangles:
            vs = [mw @ me.vertices[vi].co for vi in tri.vertices]
            n = (vs[1] - vs[0]).cross(vs[2] - vs[0])
            area = n.length * 0.5
            if area < 1e-6:
                continue
            n.normalize()
            d = n.dot(vs[0])
            ax = max((abs(n.x), 0), (abs(n.y), 1), (abs(n.z), 2))[1]
            pts2 = [(v[(ax + 1) % 3], v[(ax + 2) % 3]) for v in vs]
            u0, u1 = min(p[0] for p in pts2), max(p[0] for p in pts2)
            v0, v1 = min(p[1] for p in pts2), max(p[1] for p in pts2)
            if (u1 - u0) < min_overlap or (v1 - v0) < min_overlap:
                continue
            key = (round(n.x * 20), round(n.y * 20), round(n.z * 20), round(d / 0.01))
            planes.setdefault(key, []).append((obj.name, n, d, u0, u1, v0, v1, vs))

    hits = []
    seen_pairs = set()
    for key, items in planes.items():
        if len(items) < 2:
            continue
        for i in range(len(items)):
            n1, norm1, d1, u0a, u1a, v0a, v1a, vs1 = items[i]
            for j in range(i + 1, len(items)):
                n2, norm2, d2, u0b, u1b, v0b, v1b, vs2 = items[j]
                if abs(norm1.dot(norm2)) < 0.995 or norm1.dot(norm2) < 0:
                    continue
                if abs(d1 - d2) > dist_tol:
                    continue
                ou = min(u1a, u1b) - max(u0a, u0b)
                ov = min(v1a, v1b) - max(v0a, v0b)
                if ou > min_overlap and ov > min_overlap:
                    if n1 == n2:
                        shared = sum(1 for a in vs1 for b in vs2 if (a - b).length < 1e-4)
                        if shared >= 2:
                            continue
                    pair_key = (min(n1, n2), max(n1, n2), key)
                    if pair_key not in seen_pairs:
                        seen_pairs.add(pair_key)
                        hits.append((n1, n2, round(abs(d1 - d2), 4), round(ou, 3), round(ov, 3),
                                     (round(norm1.x, 2), round(norm1.y, 2), round(norm1.z, 2)), round(d1 / STUD, 2)))
    return hits


def verify_truss_roof_clearance(truss_obj):
    """Mathematically verify 0 truss vertices poke through Main or Wing roof slopes!"""
    violations = []
    min_margin_main = 999.0
    min_margin_wing = 999.0
    for v in truss_obj.data.vertices:
        wc = truss_obj.matrix_world @ v.co
        xs, ys, zs = wc.x / STUD, wc.y / STUD, wc.z / STUD
        if xs <= MX1 + 0.05:
            roof_bot = main_roof_z(xs, ys) - M_ROOF_THICK
            margin = roof_bot - zs
            if zs > MAIN_WALL_TOP - 1.0:
                min_margin_main = min(min_margin_main, margin)
            if margin < 0.0:
                violations.append(("MAIN", round(xs, 2), round(ys, 2), round(zs, 2), round(roof_bot, 2)))
        else:
            roof_bot = wing_roof_z(xs, ys) - W_ROOF_THICK
            margin = roof_bot - zs
            if zs > WING_WALL_TOP - 1.0:
                min_margin_wing = min(min_margin_wing, margin)
            if margin < 0.0:
                violations.append(("WING", round(xs, 2), round(ys, 2), round(zs, 2), round(roof_bot, 2)))
    print(
        f"[TRUSS CLEARANCE] violations={len(violations)}  "
        f"min_margin_main={min_margin_main:.3f} studs  min_margin_wing={min_margin_wing:.3f} studs"
    )
    if violations:
        for v in violations[:10]:
            print("  [POKE]", v)
        raise ValueError(f"Truss pokes through roof ({len(violations)} vertices)!")
    return {"violations": 0, "minMarginMainStuds": round(min_margin_main, 3), "minMarginWingStuds": round(min_margin_wing, 3)}


# =============================================================================
# GROUNDED 1996 CENTRAL JAVA MATTE PBR MATERIALS (docs/art-style-spec.md)
# =============================================================================
def _clear_and_get_bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def _wall_horiz_coord(nt, tc_obj):
    """Direction-aware horizontal coordinate from Object position + World Normal.
    Uses Y on X-facing walls and X on Y-facing walls — ZERO diagonal streaks on corners or pillars!"""
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    n_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], n_sep.inputs["Vector"])
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = "ABSOLUTE"
    nt.links.new(n_sep.outputs["X"], abs_nx.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    nt.links.new(abs_nx.outputs["Value"], gt.inputs[0])

    p_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc_obj, p_sep.inputs["Vector"])
    mix_h = nt.nodes.new("ShaderNodeMix"); mix_h.data_type = "FLOAT"
    nt.links.new(gt.outputs["Value"], mix_h.inputs["Factor"])
    nt.links.new(p_sep.outputs["X"], mix_h.inputs["A"])
    nt.links.new(p_sep.outputs["Y"], mix_h.inputs["B"])

    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mix_h.outputs["Result"], comb.inputs["X"])
    nt.links.new(p_sep.outputs["Z"], comb.inputs["Y"])
    return comb.outputs["Vector"], p_sep.outputs["Z"]


def _wire_ao_mul(nt, color_out, dist_m=0.45, strength=0.35):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = True
    ao.inputs["Distance"].default_value = dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    v = 1.0 - strength
    ramp.color_ramp.elements[0].color = (v, v, v, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(color_out, mul.inputs[6])
    nt.links.new(ramp.outputs["Color"], mul.inputs[7])
    return mul.outputs[2]


def _wire_base_moss(nt, color_out, z_out, z_low_stud=2.0, z_hi_stud=4.8, moss_hex="#56604E", max_fac=0.42):
    """Subtle vertical damp moss tint near plinth/ground base (docs/art-style-spec.md)."""
    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.clamp = True
    map_r.inputs["From Min"].default_value = z_low_stud * STUD
    map_r.inputs["From Max"].default_value = z_hi_stud * STUD
    map_r.inputs["To Min"].default_value = max_fac
    map_r.inputs["To Max"].default_value = 0.0
    nt.links.new(z_out, map_r.inputs["Value"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 0.45)  # Subtle vertical damp streaks!
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.4; n.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])

    mul_f = nt.nodes.new("ShaderNodeMath"); mul_f.operation = "MULTIPLY"
    nt.links.new(map_r.outputs["Result"], mul_f.inputs[0])
    nt.links.new(n.outputs["Fac"], mul_f.inputs[1])

    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = "RGBA"
    mix_m.inputs["B"].default_value = kl.hex_to_linear(moss_hex)
    nt.links.new(mul_f.outputs["Value"], mix_m.inputs["Factor"])
    nt.links.new(color_out, mix_m.inputs["A"])
    return mix_m.outputs["Result"]


def make_brick_mat(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    uv_wall, z_out = _wall_horiz_coord(nt, tc.outputs["Object"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 3.8
    brick.inputs["Mortar Size"].default_value = 0.032
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#6B4435")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#59382C")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#5C574E")
    nt.links.new(uv_wall, brick.inputs["Vector"])

    moss_col = _wire_base_moss(nt, brick.outputs["Color"], z_out, 2.0, 4.1, "#56604E", 0.44)
    ao_col = _wire_ao_mul(nt, moss_col, 0.42, 0.36)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.48; bump.inputs["Distance"].default_value = 0.020
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_plaster_mat(name):
    """Warm aged beige rural village plaster (#A69D8D / #8D8679) w/ subtle vertical damp moss streaks (#56604E)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    uv_wall, z_out = _wall_horiz_coord(nt, tc.outputs["Object"])

    # Gentle warm plaster grain
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.9; n.inputs["Detail"].default_value = 9.0; n.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#A69D8D")
    mix.inputs["B"].default_value = kl.hex_to_linear("#8D8679")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])

    # Subtle vertical rain-drip damp streaks (aged 1996 Central Java humidity, non-blotchy!)
    mp_st = nt.nodes.new("ShaderNodeMapping")
    mp_st.inputs["Scale"].default_value = (3.4, 0.30, 1.0)
    nt.links.new(uv_wall, mp_st.inputs["Vector"])
    n_st = nt.nodes.new("ShaderNodeTexNoise")
    n_st.inputs["Scale"].default_value = 1.9; n_st.inputs["Detail"].default_value = 7.0
    nt.links.new(mp_st.outputs["Vector"], n_st.inputs["Vector"])
    r_st = nt.nodes.new("ShaderNodeValToRGB")
    r_st.color_ramp.elements[0].position = 0.50; r_st.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_st.color_ramp.elements[1].position = 0.84; r_st.color_ramp.elements[1].color = (0.34, 0.34, 0.34, 1.0)
    nt.links.new(n_st.outputs["Fac"], r_st.inputs["Fac"])

    mix_st = nt.nodes.new("ShaderNodeMix"); mix_st.data_type = "RGBA"
    mix_st.inputs["B"].default_value = kl.hex_to_linear("#56604E")
    nt.links.new(r_st.outputs["Color"], mix_st.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], mix_st.inputs["A"])

    moss_col = _wire_base_moss(nt, mix_st.outputs["Result"], z_out, 4.0, 6.4, "#56604E", 0.38)
    ao_col = _wire_ao_mul(nt, moss_col, 0.52, 0.36)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.26; bump.inputs["Distance"].default_value = 0.014
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_wood_mat(name, hi="#4E3D2E", lo="#33271D", rough=0.88):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (5.0, 5.0, 2.2)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 4.6; n.inputs["Detail"].default_value = 9.0
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(hi)
    mix.inputs["B"].default_value = kl.hex_to_linear(lo)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.38, 0.32)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28; bump.inputs["Distance"].default_value = 0.014
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_sage_wood_mat(name):
    """Muted vintage Javanese moss-sage painted wooden shutters (#4A6646 blended w/ weathered #4E3D2E teak)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6.0, 6.0, 1.8)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 4.2; n.inputs["Detail"].default_value = 9.0
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])

    # Desaturated weathered vintage moss-sage base (muted 1996 rural village paint!)
    mix_s = nt.nodes.new("ShaderNodeMix"); mix_s.data_type = "RGBA"
    mix_s.inputs["A"].default_value = kl.hex_to_linear("#3F543D")
    mix_s.inputs["B"].default_value = kl.hex_to_linear("#324430")
    nt.links.new(n.outputs["Fac"], mix_s.inputs["Factor"])

    # Subtle weathered teak paint wear showing through edges/grain
    n_wear = nt.nodes.new("ShaderNodeTexNoise")
    n_wear.inputs["Scale"].default_value = 2.8; n_wear.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], n_wear.inputs["Vector"])
    r_w = nt.nodes.new("ShaderNodeValToRGB")
    r_w.color_ramp.elements[0].position = 0.56; r_w.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_w.color_ramp.elements[1].position = 0.82; r_w.color_ramp.elements[1].color = (0.54, 0.54, 0.54, 1.0)
    nt.links.new(n_wear.outputs["Fac"], r_w.inputs["Fac"])

    mix_w = nt.nodes.new("ShaderNodeMix"); mix_w.data_type = "RGBA"
    mix_w.inputs["B"].default_value = kl.hex_to_linear("#4E3D2E")
    nt.links.new(r_w.outputs["Color"], mix_w.inputs["Factor"])
    nt.links.new(mix_s.outputs["Result"], mix_w.inputs["A"])

    ao_col = _wire_ao_mul(nt, mix_w.outputs["Result"], 0.36, 0.34)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.89

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.30; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_roster_mat(name):
    """Fired terracotta ventilation lattice (roster) clay blocks (#855947 / #683D2F)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 6.5; n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#855947")
    mix.inputs["B"].default_value = kl.hex_to_linear("#683D2F")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.30, 0.36)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.93
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.016
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_concrete_mat(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    p_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], p_sep.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 3.8; n.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#7B7E79")
    mix.inputs["B"].default_value = kl.hex_to_linear("#5E645A")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    moss_col = _wire_base_moss(nt, mix.outputs["Result"], p_sep.outputs["Z"], 0.0, 1.5, "#505A47", 0.42)
    ao_col = _wire_ao_mul(nt, moss_col, 0.46, 0.38)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.38; bump.inputs["Distance"].default_value = 0.018
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_floor_tegel_mat(name):
    """Calm, large-format aged dusty 1996 Javanese cement tegel tiles (low contrast, non-distracting)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0  # Square grid tegel!
    brick.inputs["Scale"].default_value = 1.6
    brick.inputs["Brick Width"].default_value = 1.0
    brick.inputs["Row Height"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.022
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#787164")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#6A6357")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#514C44")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.8; n.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix_d = nt.nodes.new("ShaderNodeMix"); mix_d.data_type = "RGBA"
    mix_d.inputs["Factor"].default_value = 0.24
    mix_d.inputs["B"].default_value = kl.hex_to_linear("#5D574C")
    nt.links.new(brick.outputs["Color"], mix_d.inputs["A"])

    ao_col = _wire_ao_mul(nt, mix_d.outputs["Result"], 0.65, 0.34)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.20; bump.inputs["Distance"].default_value = 0.010
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_veranda_floor_mat(name):
    """Muted aged slate-beige porch concrete slab (subtle contrast against interior tegel)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.2; n.inputs["Detail"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#767268")
    mix.inputs["B"].default_value = kl.hex_to_linear("#615E55")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.55, 0.36)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.24; bump.inputs["Distance"].default_value = 0.012
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_mat(name):
    """Warmer aged Javanese terracotta Limasan clay roof tiles (#8F5945 / #7E4C3A) w/ mossy patches."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    n_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], n_sep.inputs["Vector"])
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = "ABSOLUTE"
    nt.links.new(n_sep.outputs["X"], abs_nx.inputs[0])
    abs_ny = nt.nodes.new("ShaderNodeMath"); abs_ny.operation = "ABSOLUTE"
    nt.links.new(n_sep.outputs["Y"], abs_ny.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    nt.links.new(abs_nx.outputs["Value"], gt.inputs[0])
    nt.links.new(abs_ny.outputs["Value"], gt.inputs[1])

    p_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], p_sep.inputs["Vector"])
    mix_u = nt.nodes.new("ShaderNodeMix"); mix_u.data_type = "FLOAT"
    nt.links.new(gt.outputs["Value"], mix_u.inputs["Factor"])
    nt.links.new(p_sep.outputs["X"], mix_u.inputs["A"])
    nt.links.new(p_sep.outputs["Y"], mix_u.inputs["B"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mix_u.outputs["Result"], comb.inputs["X"])
    nt.links.new(p_sep.outputs["Z"], comb.inputs["Y"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 4.6
    brick.inputs["Brick Width"].default_value = 0.36
    brick.inputs["Row Height"].default_value = 0.42
    brick.inputs["Mortar Size"].default_value = 0.030
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#8F5945")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#7E4C3A")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#432C22")
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 1.9; n_moss.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])
    r_m = nt.nodes.new("ShaderNodeValToRGB")
    r_m.color_ramp.elements[0].position = 0.58; r_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_m.color_ramp.elements[1].position = 0.82; r_m.color_ramp.elements[1].color = (0.46, 0.46, 0.46, 1.0)
    nt.links.new(n_moss.outputs["Fac"], r_m.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["B"].default_value = kl.hex_to_linear("#514A38")
    nt.links.new(r_m.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])

    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.45, 0.34)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.46; bump.inputs["Distance"].default_value = 0.022
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_rib_mat(name):
    """Dedicated terracotta tile-lip / kerpus ridge-cap material (NO horizontal Z mortar banding!)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")

    n_var = nt.nodes.new("ShaderNodeTexNoise")
    n_var.inputs["Scale"].default_value = 3.2; n_var.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_var.inputs["Vector"])
    mix_t = nt.nodes.new("ShaderNodeMix"); mix_t.data_type = "RGBA"
    mix_t.inputs["A"].default_value = kl.hex_to_linear("#8F5945")
    mix_t.inputs["B"].default_value = kl.hex_to_linear("#7E4C3A")
    nt.links.new(n_var.outputs["Fac"], mix_t.inputs["Factor"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 1.9; n_moss.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])
    r_m = nt.nodes.new("ShaderNodeValToRGB")
    r_m.color_ramp.elements[0].position = 0.60; r_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_m.color_ramp.elements[1].position = 0.84; r_m.color_ramp.elements[1].color = (0.40, 0.40, 0.40, 1.0)
    nt.links.new(n_moss.outputs["Fac"], r_m.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["B"].default_value = kl.hex_to_linear("#514A38")
    nt.links.new(r_m.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(mix_t.outputs["Result"], mix.inputs["A"])

    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.35, 0.28)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.89

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.30; bump.inputs["Distance"].default_value = 0.016
    nt.links.new(n_var.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_materials():
    defs = [
        ("brick",        lambda: make_brick_mat("D04_Brick")),
        ("plaster",      lambda: make_plaster_mat("D04_Plaster")),
        ("teak",         lambda: make_wood_mat("D04_DarkTeak", "#4E3D2E", "#33271D", 0.88)),
        ("warm_wood",    lambda: make_wood_mat("D04_WarmWood", "#6B5642", "#4E3D2E", 0.88)),
        ("sage_wood",    lambda: make_sage_wood_mat("D04_SageWood")),
        ("roster",       lambda: make_roster_mat("D04_RosterClay")),
        ("concrete",     lambda: make_concrete_mat("D04_Concrete")),
        ("floor_tegel",  lambda: make_floor_tegel_mat("D04_FloorTegel")),
        ("veranda_flr",  lambda: make_veranda_floor_mat("D04_VerandaFloor")),
        ("genteng",      lambda: make_genteng_mat("D04_Genteng")),
        ("genteng_rib",  lambda: make_genteng_rib_mat("D04_GentengRib")),
    ]
    mats = []
    mi = {}
    for idx, (k, fn) in enumerate(defs):
        mats.append(fn())
        mi[k] = idx
    return mats, mi


# =============================================================================
# 12 SEPARATED CONVEX-SPLIT ARCHITECTURAL MESHES
# =============================================================================
def build_plinth_floor(mats, mi):
    """Main house plinth + East L-wing plinth + front veranda plinth + concrete front & east exit steps.
    Every abutting box offset cleanly by >= 0.02 studs so ZERO coplanar Z-fighting exists!"""
    bm = bmesh.new()
    # 1. Main House plinth base + calm dusty tegel floor slab
    add_box(bm, MX0 - 0.55, MX1 + 0.55, MY0 - 0.55, MY1 + 0.55, 0.0, DECK_Z - 0.28, mi["concrete"])
    add_box(bm, MX0 - 0.45, MX1 + 0.45, MY0 - 0.45, MY1 + 0.45, DECK_Z - 0.28, DECK_Z, mi["floor_tegel"])

    # 2. Front Veranda plinth (starts strictly south of Main plinth at MY0 - 0.57, top inset -0.02 -> 1.98!)
    add_box(bm, PX0 - 0.40, PX1 + 0.40, PY0 - 0.40, MY0 - 0.57, 0.0, DECK_Z - 0.30, mi["concrete"])
    add_box(bm, PX0 - 0.30, PX1 + 0.30, PY0 - 0.30, MY0 - 0.57, DECK_Z - 0.30, DECK_Z - 0.02, mi["veranda_flr"])
    # Broad concrete front steps down to Z=0.00 (3 crisp treads centered on doorway X=0.0)
    add_box(bm, -5.0, 5.0, PY0 - 1.44, PY0 - 0.42, 0.0, 1.34, mi["concrete"])
    add_box(bm, -5.4, 5.4, PY0 - 2.48, PY0 - 1.46, 0.0, 0.68, mi["concrete"])

    # 3. East L-Wing (Dapur) plinth (starts strictly east of Main plinth at MX1 + 0.57, top inset -0.02 -> 1.98!)
    add_box(bm, MX1 + 0.57, WX1 + 0.52, WY0 - 0.52, WY1 + 0.52, 0.0, DECK_Z - 0.30, mi["concrete"])
    add_box(bm, MX1 + 0.57, WX1 + 0.42, WY0 - 0.42, WY1 + 0.42, DECK_Z - 0.30, DECK_Z - 0.02, mi["floor_tegel"])

    # 4. East Wing Exit stoop & concrete steps to sawah yard (starts at WX1 + 0.54, centered on Y=-5.0)
    add_box(bm, WX1 + 0.54, WX1 + 3.40, EAST_DOOR_Y - 3.6, EAST_DOOR_Y + 3.6, 0.0, DECK_Z - 0.32, mi["concrete"])
    add_box(bm, WX1 + 0.54, WX1 + 3.30, EAST_DOOR_Y - 3.5, EAST_DOOR_Y + 3.5, DECK_Z - 0.32, DECK_Z - 0.04, mi["veranda_flr"])
    add_box(bm, WX1 + 3.42, WX1 + 4.46, EAST_DOOR_Y - 3.4, EAST_DOOR_Y + 3.4, 0.0, 1.30, mi["concrete"])
    add_box(bm, WX1 + 4.48, WX1 + 5.52, EAST_DOOR_Y - 3.7, EAST_DOOR_Y + 3.7, 0.0, 0.65, mi["concrete"])

    return finalize_mesh("d04_plinth_floor", bm, mats)


def build_veranda(mats, mi):
    """Unique D04 Veranda silhouette: 4 brick half-pillars w/ chamfered concrete caps topped by
    slender weathered teak timber posts, knee braces (skoor), lintel beam, tie-beams, and low
    brick parapet wing walls on outer sides — frames front windows & doorway with ZERO blockage!"""
    bm = bmesh.new()
    py_post = PY0 + 0.85               # -21.15
    deck_p = DECK_Z - 0.02             # 1.98 (flush on veranda slab!)
    brick_top = deck_p + 3.20          # 5.18
    cap_top = brick_top + 0.34         # 5.52
    beam_z0, beam_z1 = 9.52, 10.14     # Clear headroom = 7.54 studs above porch deck!

    # 4 symmetrically spaced pillars: leaves front windows (±11.0) & center door (0.0) 100% open!
    posts_x = [-16.1, -5.4, 5.4, 16.1]
    for px in posts_x:
        # Low concrete plinth foot
        add_box(bm, px - 0.82, px + 0.82, py_post - 0.82, py_post + 0.82, deck_p, deck_p + 0.38, mi["concrete"])
        # Exposed damp red-brick half-pillar shaft
        add_box(bm, px - 0.72, px + 0.72, py_post - 0.72, py_post + 0.72, deck_p + 0.39, brick_top, mi["brick"])
        # Proud overhanging concrete cap slab
        add_box(bm, px - 0.86, px + 0.86, py_post - 0.86, py_post + 0.86, brick_top + 0.01, cap_top, mi["concrete"])
        # Subtle teak post base collar
        add_box(bm, px - 0.42, px + 0.42, py_post - 0.42, py_post + 0.42, cap_top + 0.01, cap_top + 0.24, mi["teak"])
        # Slender weathered teak upper post embedding solidly into lintel beam!
        add_box(bm, px - 0.32, px + 0.32, py_post - 0.32, py_post + 0.32, cap_top + 0.25, beam_z1 + 0.14, mi["teak"])
        # Diagonal knee braces (skoor) along X
        if px > -15.0:
            add_beam(bm, (px - 0.26, py_post, beam_z0 - 1.35), (px - 1.65, py_post, beam_z0 + 0.08), 0.22, 0.24, mi["teak"])
        if px < 15.0:
            add_beam(bm, (px + 0.26, py_post, beam_z0 - 1.35), (px + 1.65, py_post, beam_z0 + 0.08), 0.22, 0.24, mi["teak"])
        # Tie-beam back to front wall (stops 0.04 clear outside wall trim plane!)
        add_box(bm, px - 0.24, px + 0.24, py_post + 0.36, MY0 - 0.68, beam_z0 + 0.08, beam_z1 - 0.06, mi["teak"])
        # Upper rafter bracket stub (clamped strictly below sloped porch roof underside 10.35!)
        add_box(bm, px - 0.24, px + 0.24, py_post - 0.24, py_post + 0.24, beam_z1 + 0.15, 10.30, mi["teak"])

    # Continuous front lintel beam supporting porch skirt roof
    add_box(bm, -16.90, 16.90, py_post - 0.40, py_post + 0.40, beam_z0, beam_z1, mi["teak"])

    # Low Javanese red-brick parapet side wing walls w/ concrete coping caps (on outer bays only!)
    for (sx, px_edge) in [(-16.1, -16.1), (16.1, 16.1)]:
        # Side return parapet running back from pillar toward front wall (clean gap vs front wall pilaster!)
        add_box(bm, px_edge - 0.36, px_edge + 0.36, py_post + 0.84, MY0 - 0.66, deck_p, deck_p + 2.38, mi["brick"])
        add_box(bm, px_edge - 0.48, px_edge + 0.48, py_post + 0.88, MY0 - 0.62, deck_p + 2.39, deck_p + 2.66, mi["concrete"])

    # Low front corner brick/plaster balustrades extending short wing from outer pillars (wide open front!)
    for (rx0, rx1) in [(-15.26, -12.10), (12.10, 15.26)]:
        add_box(bm, rx0, rx1, py_post - 0.34, py_post + 0.34, deck_p, deck_p + 2.34, mi["brick"])
        add_box(bm, rx0 + 0.02, rx1 - 0.02, py_post - 0.44, py_post + 0.44, deck_p + 2.35, deck_p + 2.62, mi["concrete"])
    # Small sage-tinted wooden horizontal porch rail linking inner edge of low wall to inner pillars (-12.1..-6.24 & +6.24..+12.1)
    for (rx0, rx1) in [(-12.08, -6.24), (6.24, 12.08)]:
        add_box(bm, rx0, rx1, py_post - 0.14, py_post + 0.14, deck_p + 2.38, deck_p + 2.62, mi["sage_wood"])
        add_box(bm, rx0, rx1, py_post - 0.12, py_post + 0.12, deck_p + 0.60, deck_p + 0.82, mi["teak"])
        for ux in (rx0 + 1.45, (rx0 + rx1) * 0.5, rx1 - 1.45):
            add_box(bm, ux - 0.10, ux + 0.10, py_post - 0.10, py_post + 0.10, deck_p + 0.83, deck_p + 2.37, mi["warm_wood"])

    return finalize_mesh("d04_veranda", bm, mats)


def build_exterior_walls(mats, mi):
    """4 separated pure-convex Main House walls + East L-Wing walls.
    EXACT 5.10W x 8.25H frameless door cutouts (Front & East Wing Exit) — NO doors/kusen baked!
    Exposed damp red-brick dado + warm aged beige plaster + proud dark teak pilasters & dado cap trims."""
    ht = EXT_T * 0.5  # 0.50

    # --- 1. Main Front Wall (Y = -16.0, X: -19.34..+19.34 tucked cleanly inside corner pilasters!) ---
    bm_f = bmesh.new()
    f_ops = [(FRONT_DOOR_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H)]
    for (ax, c, s0, s1, z0, z1, _) in MAIN_ROSTERS:
        if ax == "Y" and abs(c - MY0) < 0.1:
            f_ops.append(((s0 + s1) * 0.5, s1 - s0, z0, z1))
    for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS:
        if ax == "Y" and abs(coord - MY0) < 0.1:
            f_ops.append((c, w, z0, z1))
    add_dado_plaster_wall(bm_f, "Y", MY0, EXT_T, MX0 + 0.66, MX1 - 0.66, DECK_Z, MAIN_DADO_Z, MAIN_WALL_TOP, f_ops, mi)
    # Proud horizontal teak dado cap belt (segmented cleanly around Front Door cutout ±2.55!)
    for (bx0, bx1) in [(MX0 + 0.68, -2.57), (2.57, MX1 - 0.68)]:
        add_box(bm_f, bx0, bx1, MY0 - ht - 0.13, MY0 - ht - 0.02, MAIN_DADO_Z - 0.16, MAIN_DADO_Z + 0.14, mi["teak"])
        add_box(bm_f, bx0, bx1, MY0 + ht + 0.02, MY0 + ht + 0.10, MAIN_DADO_Z - 0.14, MAIN_DADO_Z + 0.10, mi["teak"])
    # Upper wall-plate trim beams (outside & inside — inset ±0.02 clear of corner pilasters!)
    add_box(bm_f, MX0 + 0.70, MX1 - 0.70, MY0 - ht - 0.16, MY0 - ht - 0.02, MAIN_WALL_TOP - 0.44, MAIN_WALL_TOP - 0.02, mi["teak"])
    add_box(bm_f, MX0 + 0.70, MX1 - 0.70, MY0 + ht + 0.02, MY0 + ht + 0.22, MAIN_WALL_TOP - 0.48, MAIN_WALL_TOP - 0.02, mi["teak"])
    wall_front = finalize_mesh("d04_wall_front", bm_f, mats)

    # --- 2. Main Back Wall (Y = +16.0, X: -19.34..+19.34) ---
    bm_b = bmesh.new()
    b_ops = [((s0 + s1) * 0.5, s1 - s0, z0, z1) for (ax, c, s0, s1, z0, z1, _) in MAIN_ROSTERS if ax == "Y" and abs(c - MY1) < 0.1]
    b_ops += [(c, w, z0, z1) for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS if ax == "Y" and abs(coord - MY1) < 0.1]
    add_dado_plaster_wall(bm_b, "Y", MY1, EXT_T, MX0 + 0.66, MX1 - 0.66, DECK_Z, MAIN_DADO_Z, MAIN_WALL_TOP, b_ops, mi)
    # Vertical teak accent pilasters dividing bays cleanly (clear of windows & bedroom partition X=-5.50!)
    for px in (-6.0, 7.5):
        add_box(bm_b, px - 0.22, px + 0.22, MY1 + ht + 0.02, MY1 + ht + 0.15, DECK_Z + 0.02, MAIN_WALL_TOP - 0.46, mi["teak"])
    # Segmented dado cap belt (outside & continuous inside)
    for (bx0, bx1) in [(MX0 + 0.70, -6.24), (-5.76, 7.26), (7.74, MX1 - 0.70)]:
        add_box(bm_b, bx0, bx1, MY1 + ht + 0.02, MY1 + ht + 0.13, MAIN_DADO_Z - 0.16, MAIN_DADO_Z + 0.14, mi["teak"])
    add_box(bm_b, MX0 + 0.70, MX1 - 0.70, MY1 - ht - 0.10, MY1 - ht - 0.02, MAIN_DADO_Z - 0.14, MAIN_DADO_Z + 0.10, mi["teak"])
    add_box(bm_b, MX0 + 0.70, MX1 - 0.70, MY1 + ht + 0.02, MY1 + ht + 0.16, MAIN_WALL_TOP - 0.44, MAIN_WALL_TOP - 0.02, mi["teak"])
    add_box(bm_b, MX0 + 0.70, MX1 - 0.70, MY1 - ht - 0.22, MY1 - ht - 0.02, MAIN_WALL_TOP - 0.48, MAIN_WALL_TOP - 0.02, mi["teak"])
    wall_back = finalize_mesh("d04_wall_back", bm_b, mats)

    # --- 3. Main Left (West) Wall (X = -20.0, Y: -15.34..+15.34) ---
    bm_l = bmesh.new()
    l_ops = [((s0 + s1) * 0.5, s1 - s0, z0, z1) for (ax, c, s0, s1, z0, z1, _) in MAIN_ROSTERS if ax == "X" and abs(c - MX0) < 0.1]
    l_ops += [(c, w, z0, z1) for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS if ax == "X" and abs(coord - MX0) < 0.1]
    add_dado_plaster_wall(bm_l, "X", MX0, EXT_T, MY0 + 0.66, MY1 - 0.66, DECK_Z, MAIN_DADO_Z, MAIN_WALL_TOP, l_ops, mi)
    # West corner pilasters (step proudly outside walls, taller ±0.02 -> zero corner Z-fighting!)
    for py in (MY0, MY1):
        add_box(bm_l, MX0 - ht - 0.16, MX0 + ht + 0.16, py - ht - 0.16, py + ht + 0.16, DECK_Z - 0.01, MAIN_WALL_TOP + 0.02, mi["teak"])
    # Mid exterior pilaster aligned with bedroom partition Y = +1.00
    add_box(bm_l, MX0 - ht - 0.15, MX0 - ht - 0.02, BED_Y - 0.22, BED_Y + 0.22, DECK_Z + 0.02, MAIN_WALL_TOP - 0.46, mi["teak"])
    for (by0, by1) in [(MY0 + 0.70, BED_Y - 0.24), (BED_Y + 0.24, MY1 - 0.70)]:
        add_box(bm_l, MX0 - ht - 0.13, MX0 - ht - 0.02, by0, by1, MAIN_DADO_Z - 0.16, MAIN_DADO_Z + 0.14, mi["teak"])
    add_box(bm_l, MX0 + ht + 0.02, MX0 + ht + 0.10, MY0 + 0.70, MY1 - 0.70, MAIN_DADO_Z - 0.14, MAIN_DADO_Z + 0.10, mi["teak"])
    add_box(bm_l, MX0 - ht - 0.16, MX0 - ht - 0.02, MY0 + 0.70, MY1 - 0.70, MAIN_WALL_TOP - 0.44, MAIN_WALL_TOP - 0.02, mi["teak"])
    add_box(bm_l, MX0 + ht + 0.02, MX0 + ht + 0.22, MY0 + 0.70, MY1 - 0.70, MAIN_WALL_TOP - 0.48, MAIN_WALL_TOP - 0.02, mi["teak"])
    wall_left = finalize_mesh("d04_wall_left", bm_l, mats)

    # --- 4. Main Right (East) Wall (X = +20.0) with Wide 7.5W x 9.0H Archway into East L-Wing! ---
    bm_r = bmesh.new()
    r_ops = [(ARCH_Y, ARCH_W, DECK_Z, DECK_Z + ARCH_H)]
    r_ops += [((s0 + s1) * 0.5, s1 - s0, z0, z1) for (ax, c, s0, s1, z0, z1, _) in MAIN_ROSTERS if ax == "X" and abs(c - MX1) < 0.1]
    r_ops += [(c, w, z0, z1) for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS if ax == "X" and abs(coord - MX1) < 0.1]
    add_dado_plaster_wall(bm_r, "X", MX1, EXT_T, MY0 + 0.66, MY1 - 0.66, DECK_Z, MAIN_DADO_Z, MAIN_WALL_TOP, r_ops, mi)
    for py in (MY0, MY1):
        add_box(bm_r, MX1 - ht - 0.16, MX1 + ht + 0.16, py - ht - 0.16, py + ht + 0.16, DECK_Z - 0.01, MAIN_WALL_TOP + 0.02, mi["teak"])
    # Heavy moulded dark teak archway casing (inset ±0.02 clear of wall cutout -> zero coplanar overlap!)
    ay0, ay1 = ARCH_Y - ARCH_W * 0.5, ARCH_Y + ARCH_W * 0.5  # -8.75..-1.25
    for ay in (ay0 - 0.24, ay1 + 0.24):
        add_box(bm_r, MX1 - ht - 0.14, MX1 + ht + 0.14, ay - 0.22, ay + 0.22, DECK_Z + 0.02, DECK_Z + ARCH_H - 0.01, mi["teak"])
    add_box(bm_r, MX1 - ht - 0.16, MX1 + ht + 0.16, ay0 - 0.48, ay1 + 0.48, DECK_Z + ARCH_H + 0.02, DECK_Z + ARCH_H + 0.48, mi["teak"])
    add_beam(bm_r, (MX1, ay0 + 0.06, DECK_Z + ARCH_H - 1.38), (MX1, ay0 + 1.38, DECK_Z + ARCH_H - 0.04), 0.34, 0.28, mi["teak"])
    add_beam(bm_r, (MX1, ay1 - 0.06, DECK_Z + ARCH_H - 1.38), (MX1, ay1 - 1.38, DECK_Z + ARCH_H - 0.04), 0.34, 0.28, mi["teak"])
    # Dado cap segmented clearly around archway & wing join
    for (by0, by1) in [(MY0 + 0.70, ay0 - 0.48), (ay1 + 0.48, MY1 - 0.70)]:
        add_box(bm_r, MX1 - ht - 0.10, MX1 - ht - 0.02, by0, by1, MAIN_DADO_Z - 0.14, MAIN_DADO_Z + 0.10, mi["teak"])
    # Exterior dado cap only north of wing (WY1+0.56..MY1-0.70)
    add_box(bm_r, MX1 + ht + 0.02, MX1 + ht + 0.13, WY1 + 0.56, MY1 - 0.70, MAIN_DADO_Z - 0.16, MAIN_DADO_Z + 0.14, mi["teak"])
    add_box(bm_r, MX1 + ht + 0.02, MX1 + ht + 0.16, MY0 + 0.70, MY1 - 0.70, MAIN_WALL_TOP - 0.44, MAIN_WALL_TOP - 0.02, mi["teak"])
    add_box(bm_r, MX1 - ht - 0.22, MX1 - ht - 0.02, MY0 + 0.70, MY1 - 0.70, MAIN_WALL_TOP - 0.48, MAIN_WALL_TOP - 0.02, mi["teak"])
    wall_right = finalize_mesh("d04_wall_right", bm_r, mats)

    # --- 5. East L-Wing Walls (Dapur: South, North, East w/ EXACT 5.10x8.25 East Exit Door!) ---
    bm_w = bmesh.new()
    wx_join = MX1 + ht + 0.04  # +20.54 (stops cleanly outside Main East wall -> zero overlap!)
    # South wall (Y = -15.0)
    ws_ops = [((s0 + s1) * 0.5, s1 - s0, z0, z1) for (ax, c, s0, s1, z0, z1, _) in WING_ROSTERS if ax == "Y" and abs(c - WY0) < 0.1]
    ws_ops += [(c, w, z0, z1) for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS if ax == "Y" and abs(coord - WY0) < 0.1]
    add_dado_plaster_wall(bm_w, "Y", WY0, EXT_T, wx_join, WX1 - 0.64, DECK_Z, WING_DADO_Z, WING_WALL_TOP, ws_ops, mi)
    # North wall (Y = +5.0)
    wn_ops = [((s0 + s1) * 0.5, s1 - s0, z0, z1) for (ax, c, s0, s1, z0, z1, _) in WING_ROSTERS if ax == "Y" and abs(c - WY1) < 0.1]
    wn_ops += [(c, w, z0, z1) for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS if ax == "Y" and abs(coord - WY1) < 0.1]
    add_dado_plaster_wall(bm_w, "Y", WY1, EXT_T, wx_join, WX1 - 0.64, DECK_Z, WING_DADO_Z, WING_WALL_TOP, wn_ops, mi)
    # East outer wall (X = +38.0) with EXACT 5.10W x 8.25H exit doorway (sawah flanking loop!)
    we_ops = [(EAST_DOOR_Y, DOOR_W, DECK_Z, DECK_Z + DOOR_H)]
    we_ops += [((s0 + s1) * 0.5, s1 - s0, z0, z1) for (ax, c, s0, s1, z0, z1, _) in WING_ROSTERS if ax == "X" and abs(c - WX1) < 0.1]
    add_dado_plaster_wall(bm_w, "X", WX1, EXT_T, WY0 + 0.64, WY1 - 0.64, DECK_Z, WING_DADO_Z, WING_WALL_TOP, we_ops, mi)
    # Wing outer corner pilasters (step proudly ±0.01 taller -> zero Z-fighting!)
    for py in (WY0, WY1):
        add_box(bm_w, WX1 - ht - 0.15, WX1 + ht + 0.15, py - ht - 0.15, py + ht + 0.15, DECK_Z - 0.01, WING_WALL_TOP + 0.01, mi["teak"])
    # Dado cap belts (South, North, East segmented cleanly around East Exit Door ±2.55!)
    add_box(bm_w, wx_join + 0.02, WX1 - 0.68, WY0 - ht - 0.13, WY0 - ht - 0.02, WING_DADO_Z - 0.15, WING_DADO_Z + 0.13, mi["teak"])
    add_box(bm_w, wx_join + 0.02, WX1 - 0.68, WY1 + ht + 0.02, WY1 + ht + 0.13, WING_DADO_Z - 0.15, WING_DADO_Z + 0.13, mi["teak"])
    add_box(bm_w, wx_join + 0.02, WX1 - 0.68, WY0 + ht + 0.02, WY0 + ht + 0.10, WING_DADO_Z - 0.13, WING_DADO_Z + 0.10, mi["teak"])
    add_box(bm_w, wx_join + 0.02, WX1 - 0.68, WY1 - ht - 0.10, WY1 - ht - 0.02, WING_DADO_Z - 0.13, WING_DADO_Z + 0.10, mi["teak"])
    for (by0, by1) in [(WY0 + 0.68, EAST_DOOR_Y - 2.57), (EAST_DOOR_Y + 2.57, WY1 - 0.68)]:
        add_box(bm_w, WX1 + ht + 0.02, WX1 + ht + 0.13, by0, by1, WING_DADO_Z - 0.15, WING_DADO_Z + 0.13, mi["teak"])
        add_box(bm_w, WX1 - ht - 0.10, WX1 - ht - 0.02, by0, by1, WING_DADO_Z - 0.13, WING_DADO_Z + 0.10, mi["teak"])
    # Wing top plate trim beams
    add_box(bm_w, wx_join + 0.02, WX1 - 0.68, WY0 - ht - 0.14, WY0 - ht - 0.02, WING_WALL_TOP - 0.44, WING_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_w, wx_join + 0.02, WX1 - 0.68, WY1 + ht + 0.02, WY1 + ht + 0.14, WING_WALL_TOP - 0.44, WING_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_w, WX1 + ht + 0.02, WX1 + ht + 0.14, WY0 + 0.68, WY1 - 0.68, WING_WALL_TOP - 0.44, WING_WALL_TOP - 0.01, mi["teak"])
    wing_walls = finalize_mesh("d04_wing_walls", bm_w, mats)

    return [wall_front, wall_back, wall_left, wall_right, wing_walls]


def build_int_partitions(mats, mi):
    """Side Bedroom Alcove (Kamar Samping) L-partition in NW quadrant of Main House:
    - South privacy wall (Y = +1.00, X: -19.46..-5.84) + East wall (X = -5.50, Y: +0.68..+15.46)
    - Wide open 6.0W x 8.8H timber-cased alcove entry facing Ruang Tamu!
    - Exposed upper vertical teak transom slats cleanly up to ceiling tie-beam height (12.92)."""
    bm = bmesh.new()
    ht = BED_T * 0.5  # 0.32
    part_top = 11.20
    beam_bot = 12.94

    # 1. South wall of alcove (Y = +1.00, stops cleanly clear of West wall & East corner post!)
    add_dado_plaster_wall(bm, "Y", BED_Y, BED_T, MX0 + 0.54, BED_X - ht - 0.04, DECK_Z + 0.01, MAIN_DADO_Z, part_top, [], mi)
    # Teak dado cap & baseboard trim (both sides, non-coplanar!)
    for sgn in (-1, 1):
        add_box(bm, MX0 + 0.56, BED_X - ht - 0.06, BED_Y + sgn * (ht + 0.02) if sgn > 0 else BED_Y - ht - 0.10,
                BED_Y + ht + 0.10 if sgn > 0 else BED_Y - ht - 0.02, MAIN_DADO_Z - 0.13, MAIN_DADO_Z + 0.11, mi["teak"])
        add_box(bm, MX0 + 0.56, BED_X - ht - 0.06, BED_Y + sgn * (ht + 0.02) if sgn > 0 else BED_Y - ht - 0.08,
                BED_Y + ht + 0.08 if sgn > 0 else BED_Y - ht - 0.02, DECK_Z + 0.02, DECK_Z + 0.42, mi["teak"])
    # Upper timber transom rail + vertical sage-teak wooden breeze slats
    add_box(bm, MX0 + 0.54, BED_X - ht - 0.04, BED_Y - ht - 0.06, BED_Y + ht + 0.06, part_top + 0.01, part_top + 0.34, mi["teak"])
    add_box(bm, MX0 + 0.54, BED_X - ht - 0.04, BED_Y - ht - 0.06, BED_Y + ht + 0.06, beam_bot - 0.32, beam_bot, mi["teak"])
    for sx in (-17.5, -15.5, -13.5, -11.5, -9.5, -7.5):
        add_box(bm, sx - 0.12, sx + 0.12, BED_Y - 0.12, BED_Y + 0.12, part_top + 0.35, beam_bot - 0.33, mi["warm_wood"])

    # 2. East wall of alcove (X = -5.50) with wide 6.0W x 8.8H open bedroom alcove entry!
    e_ops = [(BED_ENTRY_Y, BED_ENTRY_W, DECK_Z + 0.02, DECK_Z + BED_ENTRY_H)]
    add_dado_plaster_wall(bm, "X", BED_X, BED_T, BED_Y + ht + 0.04, MY1 - 0.54, DECK_Z + 0.02, MAIN_DADO_Z, part_top, e_ops, mi)
    # Stout corner post joining South & East walls proudly (eliminates corner Z-fighting!)
    add_box(bm, BED_X - ht - 0.12, BED_X + ht + 0.12, BED_Y - ht - 0.12, BED_Y + ht + 0.12, DECK_Z + 0.02, beam_bot - 0.01, mi["teak"])
    # Moulded teak jambs + lintel framing the 6.0W x 8.8H open alcove entry (inset ±0.02 -> zero coplanar!)
    ey0, ey1 = BED_ENTRY_Y - BED_ENTRY_W * 0.5, BED_ENTRY_Y + BED_ENTRY_W * 0.5  # 5.25..11.25
    for ey in (ey0 - 0.20, ey1 + 0.20):
        add_box(bm, BED_X - ht - 0.12, BED_X + ht + 0.12, ey - 0.18, ey + 0.18, DECK_Z + 0.02, DECK_Z + BED_ENTRY_H - 0.01, mi["teak"])
    add_box(bm, BED_X - ht - 0.14, BED_X + ht + 0.14, ey0 - 0.40, ey1 + 0.40, DECK_Z + BED_ENTRY_H + 0.02, DECK_Z + BED_ENTRY_H + 0.38, mi["teak"])
    # Dado cap trim segmented cleanly around alcove opening
    for (by0, by1) in [(BED_Y + ht + 0.14, ey0 - 0.40), (ey1 + 0.40, MY1 - 0.56)]:
        for sgn in (-1, 1):
            add_box(bm, BED_X + 0.34 if sgn > 0 else BED_X - 0.42, BED_X + 0.42 if sgn > 0 else BED_X - 0.34,
                    by0, by1, MAIN_DADO_Z - 0.13, MAIN_DADO_Z + 0.11, mi["teak"])
    # Upper transom rails + slats on East partition wall
    add_box(bm, BED_X - ht - 0.06, BED_X + ht + 0.06, BED_Y + ht + 0.14, MY1 - 0.54, part_top + 0.02, part_top + 0.34, mi["teak"])
    add_box(bm, BED_X - ht - 0.06, BED_X + ht + 0.06, BED_Y + ht + 0.14, MY1 - 0.54, beam_bot - 0.32, beam_bot - 0.01, mi["teak"])
    for sy in (3.0, 5.2, 7.2, 9.2, 11.2, 13.4):
        add_box(bm, BED_X - 0.12, BED_X + 0.12, sy - 0.12, sy + 0.12, part_top + 0.35, beam_bot - 0.33, mi["warm_wood"])

    return finalize_mesh("d04_int_partitions", bm, mats)


def build_roof_trusses(mats, mi):
    """Exposed Javanese kuda-kuda roof trusses + molo ridge beam + purlins (gording) + jack rafters
    + perimeter plafon cornice trim. ZERO freestanding interior pillars blocking co-op movement!
    Every vertex mathematically verified >= 0.50 studs below roof underside!"""
    bm = bmesh.new()

    # 1. Engaged interior wall pilasters — STRICTLY clear of ALL windows, doors & partitions!
    for px in (-16.2, -5.5, 5.5, 16.2):
        add_box(bm, px - 0.28, px + 0.28, MY0 + 0.54, MY0 + 0.96, DECK_Z + 0.02, MAIN_WALL_TOP - 0.52, mi["teak"])
    for px in (-17.2, 7.5, 17.2):
        add_box(bm, px - 0.28, px + 0.28, MY1 - 0.96, MY1 - 0.54, DECK_Z + 0.02, MAIN_WALL_TOP - 0.52, mi["teak"])

    # 2. Four Main Hall Kuda-Kuda Timber Trusses (X = -12.5, -5.5, +5.5, +12.5)
    z_tie0, z_tie1 = MAIN_WALL_TOP - 0.54, MAIN_WALL_TOP + 0.14  # 12.96..13.64
    for tx in (-12.5, -5.5, 5.5, 12.5):
        z_peak_safe = main_roof_z(tx, 0.0) - M_ROOF_THICK - 0.72
        y_span = 15.20
        z_eave_s = min(z_tie1 + 0.22, main_roof_z(tx, -y_span) - M_ROOF_THICK - 0.62)
        add_box(bm, tx - 0.30, tx + 0.30, -y_span, y_span, z_tie0, z_tie1, mi["teak"])
        if z_peak_safe > z_tie1 + 1.0:
            add_box(bm, tx - 0.22, tx + 0.22, -0.24, 0.24, z_tie1 + 0.02, z_peak_safe, mi["teak"])
            add_beam(bm, (tx, -y_span + 0.30, z_eave_s), (tx, -0.26, z_peak_safe - 0.22), 0.36, 0.42, mi["teak"])
            add_beam(bm, (tx,  y_span - 0.30, z_eave_s), (tx,  0.26, z_peak_safe - 0.22), 0.36, 0.42, mi["teak"])
            mid_y = y_span * 0.44
            mid_z = z_eave_s + (z_peak_safe - 0.22 - z_eave_s) * 0.56 - 0.24
            add_beam(bm, (tx, -0.28, z_tie1 + 0.30), (tx, -mid_y, mid_z), 0.24, 0.28, mi["teak"])
            add_beam(bm, (tx,  0.28, z_tie1 + 0.30), (tx,  mid_y, mid_z), 0.24, 0.28, mi["teak"])
            if mid_z > z_tie1 + 1.9:
                cy_c = y_span * 0.38
                add_box(bm, tx - 0.14, tx + 0.14, -cy_c, cy_c, mid_z - 0.32, mid_z + 0.04, mi["teak"])

    # Heavy central ridge beam (molo) spanning the 2 middle trusses
    z_molo = M_RIDGE_Z - M_ROOF_THICK - 0.72
    add_box(bm, -5.24, 5.24, -0.28, 0.28, z_molo - 0.54, z_molo, mi["teak"])

    # Longitudinal purlins (gording) with exact hip-slope X clamp (ZERO poke past East/West hips!)
    for py_abs in (5.8, 11.4):
        y_out = py_abs + 0.22
        zp = main_roof_z(0.0, y_out) - M_ROOF_THICK - 0.66
        t_req = (M_RIDGE_Z - (zp + M_ROOF_THICK + 0.62)) / (M_RIDGE_Z - M_EAVE_Z)
        half_x = max(2.0, M_RX1 + t_req * (M_EX1 - M_RX1) - 1.15)
        for sgn in (-1, 1):
            add_box(bm, -half_x, half_x, sgn * py_abs - 0.20, sgn * py_abs + 0.20, zp - 0.38, zp, mi["teak"])

    # Vaulted interior jack rafters (Front/Back trapezoids + East/West hip triangles)
    sr_yx = (M_EY1 - M_RY) / (M_EX1 - M_RX1)
    for rx in range(-16, 18, 4):
        y_hip = max(0.0, (abs(rx) - M_RX1) * sr_yx)
        y_start = max(1.0, y_hip + 1.2)
        y_end = 15.10
        if y_end > y_start + 0.8:
            for sgn in (-1, 1):
                z_top_r = main_roof_z(rx, sgn * y_start) - M_ROOF_THICK - 0.62
                z_bot_r = main_roof_z(rx, sgn * y_end) - M_ROOF_THICK - 0.62
                if z_top_r > z_bot_r + 0.2:
                    add_beam(bm, (rx, sgn * y_end, z_bot_r), (rx, sgn * y_start, z_top_r), 0.18, 0.22, mi["warm_wood"])
    sr_xy = (M_EX1 - M_RX1) / (M_EY1 - M_RY)
    for ry in (-12, -8, -4, 0, 4, 8, 12):
        x_hip = M_RX1 + abs(ry) * sr_xy
        x_start = x_hip + 1.2
        x_end = 19.10
        if x_end > x_start + 0.8:
            for sgn in (-1, 1):
                z_top_r = main_roof_z(sgn * x_start, ry) - M_ROOF_THICK - 0.62
                z_bot_r = main_roof_z(sgn * x_end, ry) - M_ROOF_THICK - 0.62
                if z_top_r > z_bot_r + 0.2:
                    add_beam(bm, (sgn * x_end, ry, z_bot_r), (sgn * x_start, ry, z_top_r), 0.18, 0.22, mi["warm_wood"])

    # 3. East L-Wing (Dapur) exposed overhead tie-beams & rafters (clamped strictly east of X=20.6!)
    wz_tie0, wz_tie1 = WING_WALL_TOP - 0.72, WING_WALL_TOP - 0.28  # 10.78..11.22
    for tx in (24.0, 29.0, 34.0):
        add_box(bm, tx - 0.24, tx + 0.24, WY0 + 0.54, WY1 - 0.54, wz_tie0, wz_tie1, mi["teak"])
        wz_pk = wing_roof_z(tx, W_RY) - W_ROOF_THICK - 0.52
        if wz_pk > wz_tie1 + 0.65:
            add_box(bm, tx - 0.18, tx + 0.18, W_RY - 0.18, W_RY + 0.18, wz_tie1 + 0.02, wz_pk, mi["teak"])
            add_beam(bm, (tx, WY0 + 1.20, wz_tie1 + 0.04), (tx, W_RY - 0.20, wz_pk - 0.12), 0.20, 0.24, mi["teak"])
            add_beam(bm, (tx, WY1 - 1.20, wz_tie1 + 0.04), (tx, W_RY + 0.20, wz_pk - 0.12), 0.20, 0.24, mi["teak"])
    # Wing longitudinal ridge beam (molo) safely underneath wing hip cap
    wmolo_z = W_RIDGE_Z - W_ROOF_THICK - 0.52
    add_box(bm, 20.65, W_RX1 - 0.45, W_RY - 0.18, W_RY + 0.18, wmolo_z - 0.34, wmolo_z, mi["teak"])

    # Wing diagonal jack rafters for warm finished kitchen roof underside
    for rx in (22.5, 26.5, 31.5, 35.5):
        y_hip = max(0.0, (rx - W_RX1) * ((W_EY1 - W_RY) / (W_EX1 - W_RX1)))
        y_off0 = max(0.9, y_hip + 1.0)
        y_off1 = 9.10
        if y_off1 > y_off0 + 0.8:
            for sgn in (-1, 1):
                zt = wing_roof_z(rx, W_RY + sgn * y_off0) - W_ROOF_THICK - 0.48
                zb = wing_roof_z(rx, W_RY + sgn * y_off1) - W_ROOF_THICK - 0.48
                if zt > zb + 0.15:
                    add_beam(bm, (rx, W_RY + sgn * y_off1, zb), (rx, W_RY + sgn * y_off0, zt), 0.16, 0.20, mi["warm_wood"])

    return finalize_mesh("d04_roof_trusses", bm, mats)


def build_roof_main(mats, mi):
    """Warmer aged terracotta 4-slope Javanese Limasan clay roof + front veranda skirt roof:
    - Mitered hip plates (zero overlapping coplanar slopes)
    - Dedicated genteng_rib material on stepped 3D tile courses, molo ridge & diagonal hip caps
    - Exposed usuk rafter tails, dark teak fascia (lisplang), watertight eaves frieze box!"""
    bm = bmesh.new()

    # 1. Exact 4-slope Limasan Main Roof Plates
    add_quad_slab(bm, (M_EX0, M_EY0, M_EAVE_Z), (M_EX1, M_EY0, M_EAVE_Z), (M_RX1, M_RY, M_RIDGE_Z), (M_RX0, M_RY, M_RIDGE_Z), M_ROOF_THICK, mi["genteng"])
    add_quad_slab(bm, (M_EX1, M_EY1, M_EAVE_Z), (M_EX0, M_EY1, M_EAVE_Z), (M_RX0, M_RY, M_RIDGE_Z), (M_RX1, M_RY, M_RIDGE_Z), M_ROOF_THICK, mi["genteng"])
    add_tri_slab(bm, (M_EX0, M_EY1, M_EAVE_Z), (M_EX0, M_EY0, M_EAVE_Z), (M_RX0, M_RY, M_RIDGE_Z), M_ROOF_THICK, mi["genteng"])
    add_tri_slab(bm, (M_EX1, M_EY0, M_EAVE_Z), (M_EX1, M_EY1, M_EAVE_Z), (M_RX1, M_RY, M_RIDGE_Z), M_ROOF_THICK, mi["genteng"])

    # 2. Main Ridge Cap (Molo / Kerpus) & 4 Diagonal Hip Caps (dedicated genteng_rib!)
    add_box(bm, M_RX0 - 0.34, M_RX1 + 0.34, M_RY - 0.46, M_RY + 0.46, M_RIDGE_Z - 0.14, M_RIDGE_Z + 0.46, mi["genteng_rib"])
    add_box(bm, M_RX0 - 0.44, M_RX1 + 0.44, M_RY - 0.24, M_RY + 0.24, M_RIDGE_Z + 0.48, M_RIDGE_Z + 0.72, mi["genteng_rib"])
    for p_eave, p_ridge in [
        ((M_EX0, M_EY0, M_EAVE_Z + 0.15), (M_RX0, M_RY, M_RIDGE_Z + 0.13)),
        ((M_EX1, M_EY0, M_EAVE_Z + 0.15), (M_RX1, M_RY, M_RIDGE_Z + 0.13)),
        ((M_EX0, M_EY1, M_EAVE_Z + 0.15), (M_RX0, M_RY, M_RIDGE_Z + 0.13)),
        ((M_EX1, M_EY1, M_EAVE_Z + 0.15), (M_RX1, M_RY, M_RIDGE_Z + 0.13)),
    ]:
        add_beam(bm, p_eave, p_ridge, 0.54, 0.46, mi["genteng_rib"])

    # 3. 3D Stepped Horizontal Genteng Tile Courses
    n_courses = 10
    for i in range(1, n_courses):
        t = i / float(n_courses)
        cz = M_EAVE_Z + (M_RIDGE_Z - M_EAVE_Z) * t
        cx0 = M_EX0 + (M_RX0 - M_EX0) * t
        cx1 = M_EX1 + (M_RX1 - M_EX1) * t
        cy0 = M_EY0 + (M_RY - M_EY0) * t
        cy1 = M_EY1 + (M_RY - M_EY1) * t
        add_box(bm, cx0 + 0.26, cx1 - 0.26, cy0 - 0.14, cy0 + 0.14, cz - 0.09, cz + 0.14, mi["genteng_rib"])
        add_box(bm, cx0 + 0.26, cx1 - 0.26, cy1 - 0.14, cy1 + 0.14, cz - 0.09, cz + 0.14, mi["genteng_rib"])
        add_box(bm, cx0 - 0.14, cx0 + 0.14, cy0 + 0.26, cy1 - 0.26, cz - 0.09, cz + 0.14, mi["genteng_rib"])
        add_box(bm, cx1 - 0.14, cx1 + 0.14, cy0 + 0.26, cy1 - 0.26, cz - 0.09, cz + 0.14, mi["genteng_rib"])

    # 4. Dark Teak Fascia Boards (Lisplang; bottom Z = 14.50 > Wing cap top 14.42!)
    f_z0, f_z1 = M_EAVE_Z - 0.60, M_EAVE_Z + 0.04
    add_box(bm, M_EX0 - 0.14, M_EX1 + 0.14, M_EY0 - 0.16, M_EY0 + 0.12, f_z0, f_z1, mi["teak"])
    add_box(bm, M_EX0 - 0.14, M_EX1 + 0.14, M_EY1 - 0.12, M_EY1 + 0.16, f_z0, f_z1, mi["teak"])
    add_box(bm, M_EX0 - 0.16, M_EX0 + 0.12, M_EY0 + 0.14, M_EY1 - 0.14, f_z0, f_z1, mi["teak"])
    add_box(bm, M_EX1 - 0.12, M_EX1 + 0.16, M_EY0 + 0.14, M_EY1 - 0.14, f_z0, f_z1, mi["teak"])

    # Exposed Usuk Rafter Tails under all 4 Main Eaves
    for ux in range(-20, 21, 3):
        add_beam(bm, (ux, M_EY0 + 0.14, M_EAVE_Z - 0.44), (ux, MY0 - 0.48, M_EAVE_Z + 0.88), 0.18, 0.24, mi["teak"])
        add_beam(bm, (ux, M_EY1 - 0.14, M_EAVE_Z - 0.44), (ux, MY1 + 0.48, M_EAVE_Z + 0.88), 0.18, 0.24, mi["teak"])
    for uy in range(-15, 16, 3):
        add_beam(bm, (M_EX0 + 0.14, uy, M_EAVE_Z - 0.44), (MX0 - 0.48, uy, M_EAVE_Z + 0.90), 0.18, 0.24, mi["teak"])
        add_beam(bm, (M_EX1 - 0.14, uy, M_EAVE_Z - 0.44), (MX1 + 0.48, uy, M_EAVE_Z + 0.90), 0.18, 0.24, mi["teak"])

    # 5. Upper Eaves Frieze Enclosure (bridges MAIN_WALL_TOP=13.50 to roof underside ~16.10 -> ZERO sky leaks!)
    add_box(bm, MX0 - 0.48, MX1 + 0.48, MY0 - 0.48, MY0 + 0.48, MAIN_WALL_TOP + 0.01, 15.95, mi["plaster"])
    add_box(bm, MX0 - 0.48, MX1 + 0.48, MY1 - 0.48, MY1 + 0.48, MAIN_WALL_TOP + 0.01, 15.95, mi["plaster"])
    add_box(bm, MX0 - 0.48, MX0 + 0.48, MY0 + 0.50, MY1 - 0.50, MAIN_WALL_TOP + 0.01, 15.95, mi["plaster"])
    add_box(bm, MX1 - 0.48, MX1 + 0.48, MY0 + 0.50, MY1 - 0.50, MAIN_WALL_TOP + 0.01, 15.95, mi["plaster"])

    # 6. Lower Front Veranda Terracotta Skirt Roof (tucked cleanly below front roster band!)
    p_x0, p_x1 = PX0 - 1.50, PX1 + 1.50  # -18.5..+18.5 (clears East Wing cleanly!)
    add_sloped_slab_y(bm, p_x0, p_x1, P_Y_BOT, P_Z_BOT, P_Y_TOP, P_Z_TOP, P_ROOF_THICK, mi["genteng"])
    for i in range(1, 5):
        t = i / 5.0
        py = P_Y_BOT + (P_Y_TOP - P_Y_BOT) * t
        pz = P_Z_BOT + (P_Z_TOP - P_Z_BOT) * t
        add_box(bm, p_x0 + 0.08, p_x1 - 0.08, py - 0.12, py + 0.12, pz - 0.08, pz + 0.12, mi["genteng_rib"])
    add_box(bm, p_x0 - 0.14, p_x1 + 0.14, P_Y_BOT - 0.18, P_Y_BOT + 0.08, P_Z_BOT - 0.48, P_Z_BOT + 0.04, mi["teak"])
    for sx in (p_x0 + 0.14, p_x1 - 0.14):
        add_beam(bm, (sx, P_Y_BOT + 0.12, P_Z_BOT - 0.14), (sx, P_Y_TOP - 0.16, P_Z_TOP - 0.14), 0.20, 0.34, mi["teak"])
    # Wall ledger flashing strip (top 12.10 < front roster sill 12.22!)
    add_box(bm, p_x0 - 0.06, p_x1 + 0.06, P_Y_TOP - 0.14, P_Y_TOP - 0.02, P_Z_TOP - 0.02, P_Z_TOP + 0.22, mi["teak"])
    for ux in range(-17, 18, 3):
        add_beam(bm, (ux, P_Y_BOT + 0.12, P_Z_BOT - 0.32), (ux, P_Y_TOP - 0.16, P_Z_TOP - 0.36), 0.16, 0.20, mi["teak"])

    return finalize_mesh("d04_roof_main", bm, mats)


def build_roof_wing(mats, mi):
    """East L-Wing 3-slope hipped Limasan terracotta roof (flush at X = +20.54, ZERO poke into Main Hall!)."""
    bm = bmesh.new()

    # South (-Y) trapezoid
    add_quad_slab(bm, (W_EX0, W_EY0, W_EAVE_Z), (W_EX1, W_EY0, W_EAVE_Z), (W_RX1, W_RY, W_RIDGE_Z), (W_RX0, W_RY, W_RIDGE_Z), W_ROOF_THICK, mi["genteng"])
    # North (+Y) trapezoid
    add_quad_slab(bm, (W_EX1, W_EY1, W_EAVE_Z), (W_EX0, W_EY1, W_EAVE_Z), (W_RX0, W_RY, W_RIDGE_Z), (W_RX1, W_RY, W_RIDGE_Z), W_ROOF_THICK, mi["genteng"])
    # East (+X) hip triangle
    add_tri_slab(bm, (W_EX1, W_EY0, W_EAVE_Z), (W_EX1, W_EY1, W_EAVE_Z), (W_RX1, W_RY, W_RIDGE_Z), W_ROOF_THICK, mi["genteng"])

    # Ridge cap (stops cleanly at W_EX0 = +20.54, cap top 14.42 < Main fascia bottom 14.50!)
    add_box(bm, W_EX0 + 0.02, W_RX1 + 0.24, W_RY - 0.38, W_RY + 0.38, W_RIDGE_Z - 0.12, W_RIDGE_Z + 0.30, mi["genteng_rib"])
    # 2 East hip caps
    for p_eave in ((W_EX1, W_EY0, W_EAVE_Z + 0.14), (W_EX1, W_EY1, W_EAVE_Z + 0.14)):
        add_beam(bm, p_eave, (W_RX1, W_RY, W_RIDGE_Z + 0.10), 0.44, 0.38, mi["genteng_rib"])
    # Stepped 3D tile ribs
    for i in range(1, 6):
        t = i / 6.0
        cz = W_EAVE_Z + (W_RIDGE_Z - W_EAVE_Z) * t
        cx1 = W_EX1 + (W_RX1 - W_EX1) * t
        cy0 = W_EY0 + (W_RY - W_EY0) * t
        cy1 = W_EY1 + (W_RY - W_EY1) * t
        add_box(bm, W_EX0 + 0.06, cx1 - 0.22, cy0 - 0.12, cy0 + 0.12, cz - 0.08, cz + 0.11, mi["genteng_rib"])
        add_box(bm, W_EX0 + 0.06, cx1 - 0.22, cy1 - 0.12, cy1 + 0.12, cz - 0.08, cz + 0.11, mi["genteng_rib"])
        add_box(bm, cx1 - 0.12, cx1 + 0.12, cy0 + 0.22, cy1 - 0.22, cz - 0.08, cz + 0.11, mi["genteng_rib"])

    # Dark teak fascia (lisplang) around 3 outer edges
    wf0, wf1 = W_EAVE_Z - 0.52, W_EAVE_Z + 0.04
    add_box(bm, W_EX0 + 0.02, W_EX1 + 0.14, W_EY0 - 0.14, W_EY0 + 0.10, wf0, wf1, mi["teak"])
    add_box(bm, W_EX0 + 0.02, W_EX1 + 0.14, W_EY1 - 0.10, W_EY1 + 0.14, wf0, wf1, mi["teak"])
    add_box(bm, W_EX1 - 0.10, W_EX1 + 0.14, W_EY0 + 0.12, W_EY1 - 0.12, wf0, wf1, mi["teak"])
    # Wall ledger flashing strip against Main East wall (offset +0.04 clear of wing walls X=20.54!)
    add_box(bm, W_EX0 + 0.04, W_EX0 + 0.20, WY0 - 0.48, WY1 + 0.48, W_EAVE_Z + 0.28, W_EAVE_Z + 0.54, mi["teak"])
    # Exposed usuk rafter tails under wing eaves
    for ux in range(22, 38, 3):
        add_beam(bm, (ux, W_EY0 + 0.12, W_EAVE_Z - 0.36), (ux, WY0 - 0.46, W_EAVE_Z + 0.20), 0.16, 0.20, mi["teak"])
        add_beam(bm, (ux, W_EY1 - 0.12, W_EAVE_Z - 0.36), (ux, WY1 + 0.46, W_EAVE_Z + 0.20), 0.16, 0.20, mi["teak"])
    for uy in range(-14, 5, 3):
        add_beam(bm, (W_EX1 - 0.12, uy, W_EAVE_Z - 0.36), (WX1 + 0.46, uy, W_EAVE_Z + 0.22), 0.16, 0.20, mi["teak"])

    # Tight wing wall-top collar seal (11.52..11.86) — zero sky slits & zero wall-top Z-fighting!
    add_box(bm, W_EX0 + 0.04, WX1 + 0.46, WY0 - 0.46, WY0 + 0.46, WING_WALL_TOP + 0.02, WING_WALL_TOP + 0.34, mi["teak"])
    add_box(bm, W_EX0 + 0.04, WX1 + 0.46, WY1 - 0.46, WY1 + 0.46, WING_WALL_TOP + 0.02, WING_WALL_TOP + 0.34, mi["teak"])
    add_box(bm, WX1 - 0.46, WX1 + 0.46, WY0 + 0.48, WY1 - 0.48, WING_WALL_TOP + 0.02, WING_WALL_TOP + 0.34, mi["teak"])

    return finalize_mesh("d04_roof_wing", bm, mats)


def build_windows_roster(mats, mi):
    """Distinct 1996 village window & ventilation kit:
    - Real 3D terracotta ventilation lattice blocks (roster) w/ geometric diamond/cross apertures
    - Moulded teak window frames, security bars (tralis), and muted vintage moss-sage louvered shutters!"""
    bm = bmesh.new()
    ht = EXT_T * 0.5 + 0.11  # 0.61

    # 1. Classic Terracotta Roster Ventilation Lattice Blocks
    for (axis, coord, s0, s1, z0, z1, n_cells) in MAIN_ROSTERS + WING_ROSTERS:
        ft = 0.08
        depth = 0.42
        cw = (s1 - s0) / n_cells
        ch = z1 - z0

        def _rbox(u0, u1, d0, d1, bz0, bz1, m_idx):
            if axis == "Y":
                add_box(bm, u0, u1, coord + d0, coord + d1, bz0, bz1, m_idx)
            else:
                add_box(bm, coord + d0, coord + d1, u0, u1, bz0, bz1, m_idx)

        # Outer moulded perimeter frame in weathered teak
        _rbox(s0 - 0.06, s1 + 0.06, -ht, ht, z0 - 0.05, z0 + ft, mi["teak"])
        _rbox(s0 - 0.06, s1 + 0.06, -ht, ht, z1 - ft, z1 + 0.05, mi["teak"])
        _rbox(s0 - 0.04, s0 + ft, -ht + 0.03, ht - 0.03, z0 + ft + 0.01, z1 - ft - 0.01, mi["teak"])
        _rbox(s1 - ft, s1 + 0.04, -ht + 0.03, ht - 0.03, z0 + ft + 0.01, z1 - ft - 0.01, mi["teak"])

        # Continuous horizontal terracotta lattice rail + vertical cell muntins (crisp 3D roster, lean tris!)
        zm = (z0 + z1) * 0.5
        _rbox(s0 + ft + 0.01, s1 - ft - 0.01, -depth + 0.05, depth - 0.05, zm - 0.06, zm + 0.06, mi["roster"])
        for k in range(n_cells):
            ca = s0 + k * cw
            cm = ca + cw * 0.5
            if k > 0:
                _rbox(ca - 0.04, ca + 0.04, -depth, depth, z0 + ft + 0.01, z1 - ft - 0.01, mi["roster"])
            _rbox(cm - 0.04, cm + 0.04, -depth + 0.02, depth - 0.02, z0 + ft + 0.02, z1 - ft - 0.02, mi["roster"])

    # 2. Teak-Framed Barred Windows w/ Open Vintage Moss-Sage Shutters
    ft = 0.22
    for (axis, coord, c, w, z0, z1, has_shutters, out_s, _) in WINDOWS:
        a0, a1 = c - w * 0.5, c + w * 0.5

        def _wbox(u0, u1, d0, d1, bz0, bz1, m_idx=mi["teak"]):
            if axis == "Y":
                add_box(bm, u0, u1, coord + d0, coord + d1, bz0, bz1, m_idx)
            else:
                add_box(bm, coord + d0, coord + d1, u0, u1, bz0, bz1, m_idx)

        # Moulded window frame (sill, header, jambs inset ±0.03 -> zero Z-fighting!)
        _wbox(a0, a0 + ft, -ht + 0.03, ht - 0.03, z0 + ft, z1 - ft, mi["teak"])
        _wbox(a1 - ft, a1, -ht + 0.03, ht - 0.03, z0 + ft, z1 - ft, mi["teak"])
        _wbox(a0 - 0.22, a1 + 0.22, -ht - 0.14, ht + 0.14, z0 - 0.14, z0 + ft, mi["concrete"])  # Classic concrete window sill!
        _wbox(a0 - 0.16, a1 + 0.16, -ht - 0.08, ht + 0.08, z1 - ft, z1 + 0.14, mi["teak"])

        # Vertical teak security bars (tralis) + horizontal center rail
        n_bars = 5
        for k in range(1, n_bars):
            bx = a0 + ft + (w - 2 * ft) * (k / n_bars)
            _wbox(bx - 0.08, bx + 0.08, -0.12, 0.12, z0 + ft + 0.01, z1 - ft - 0.01, mi["warm_wood"])
        zm = (z0 + z1) * 0.5
        _wbox(a0 + ft + 0.01, a1 - ft - 0.01, -0.20, 0.20, zm - 0.08, zm + 0.08, mi["teak"])

        # Open hinged vintage moss-sage shutters w/ recessed krepyak slats & teak rail frames!
        if has_shutters:
            sh_w = (w - 0.20) * 0.48
            sh_d0 = out_s * (ht + 0.04)
            sh_d1 = out_s * (ht + 0.22)
            d_min, d_max = min(sh_d0, sh_d1), max(sh_d0, sh_d1)
            pd0 = out_s * (ht + 0.23)
            pd1 = out_s * (ht + 0.30)
            p_min, p_max = min(pd0, pd1), max(pd0, pd1)
            for s0, s1 in [(a0 - sh_w - 0.10, a0 - 0.10), (a1 + 0.10, a1 + sh_w + 0.10)]:
                # Outer shutter stile & rail perimeter in muted sage-olive
                _wbox(s0, s1, d_min, d_max, z0 + 0.14, z0 + 0.56, mi["sage_wood"])
                _wbox(s0, s1, d_min, d_max, z1 - 0.56, z1 - 0.14, mi["sage_wood"])
                _wbox(s0, s0 + 0.28, d_min, d_max, z0 + 0.57, z1 - 0.57, mi["sage_wood"])
                _wbox(s1 - 0.28, s1, d_min, d_max, z0 + 0.57, z1 - 0.57, mi["sage_wood"])
                # Inner horizontal louvered sage shutter slats (4 crisp wider slats -> lean tris & bold shadows!)
                n_sl = 4
                for ks in range(n_sl):
                    sz = z0 + 0.66 + (z1 - z0 - 1.32) * ((ks + 0.5) / n_sl)
                    sd_mid = (d_min + d_max) * 0.5
                    _wbox(s0 + 0.29, s1 - 0.29, sd_mid - 0.06, sd_mid + 0.06, sz - 0.22, sz + 0.22, mi["sage_wood"])
                # Weathered teak crossbar accent straps
                _wbox(s0 + 0.06, s1 - 0.06, p_min, p_max, z0 + 0.24, z0 + 0.48, mi["teak"])
                _wbox(s0 + 0.06, s1 - 0.06, p_min, p_max, z1 - 0.48, z1 - 0.24, mi["teak"])

    return finalize_mesh("d04_windows_roster", bm, mats)


# =============================================================================
# CYCLES PBR BAKING (Color, Roughness, Normal; 4 samples, thread-capped)
# =============================================================================
def _bake_pass_to_image(obj, img, bake_type, pass_filter=None, margin=6):
    tmp_nodes = []
    for slot in obj.material_slots:
        if slot.material and slot.material.use_nodes:
            nt = slot.material.node_tree
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = img
            nt.nodes.active = node
            tmp_nodes.append((nt, node))
    kl.select_only(obj)
    if pass_filter:
        bpy.ops.object.bake(type=bake_type, pass_filter=pass_filter, margin=margin)
    else:
        bpy.ops.object.bake(type=bake_type, margin=margin)
    for nt, n in tmp_nodes:
        nt.nodes.remove(n)


def bake_pbr_maps(obj, prefix, res=1024):
    kl.ensure_dir(TEX_DIR)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = MAX_THREADS
    scene.cycles.samples = BAKE_SAMPLES
    scene.cycles.use_denoising = False

    color_img = bpy.data.images.new(f"{prefix}_color", width=res, height=res)
    color_img.colorspace_settings.name = "sRGB"
    rough_img = bpy.data.images.new(f"{prefix}_roughness", width=res, height=res)
    rough_img.colorspace_settings.name = "Non-Color"
    norm_img = bpy.data.images.new(f"{prefix}_normal", width=res, height=res)
    norm_img.colorspace_settings.name = "Non-Color"

    _bake_pass_to_image(obj, color_img, "DIFFUSE", {"COLOR"}, margin=6)
    _bake_pass_to_image(obj, rough_img, "ROUGHNESS", None, margin=6)
    _bake_pass_to_image(obj, norm_img, "NORMAL", None, margin=6)

    c_p = os.path.join(TEX_DIR, f"{prefix}_color.png")
    r_p = os.path.join(TEX_DIR, f"{prefix}_roughness.png")
    n_p = os.path.join(TEX_DIR, f"{prefix}_normal.png")
    for img, p in [(color_img, c_p), (rough_img, r_p), (norm_img, n_p)]:
        img.filepath_raw = p
        img.file_format = "PNG"
        img.save()

    return c_p, r_p, n_p


def apply_baked_pbr_material(obj, mat_name, color_path, rough_path, norm_path):
    mat = bpy.data.materials.new(mat_name)
    nt, bsdf = _clear_and_get_bsdf(mat)

    def _load(path, cs):
        img = bpy.data.images.load(path, check_existing=True)
        img.colorspace_settings.name = cs
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        return tex

    t_col = _load(color_path, "sRGB")
    t_rgh = _load(rough_path, "Non-Color")
    t_nrm = _load(norm_path, "Non-Color")
    nrm_node = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(t_col.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(t_rgh.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(t_nrm.outputs["Color"], nrm_node.inputs["Color"])
    nt.links.new(nrm_node.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = 0.0

    obj.data.materials.clear()
    obj.data.materials.append(mat)


# =============================================================================
# CYCLES MULTI-ANGLE PREVIEW RENDERS (5 required views, thread-capped)
# =============================================================================
def render_cycles_previews():
    kl.ensure_dir(PREV_DIR)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = MAX_THREADS
    scene.cycles.samples = PREVIEW_SAMPLES
    try:
        scene.cycles.use_denoising = True
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        scene.cycles.use_denoising = False
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def _snap(fname, eye_s, tgt_s, lens=30.0):
        cam_data.type = "PERSP"
        cam_data.lens = lens
        eye = Vector(eye_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam_obj.location = eye
        cam_obj.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # 1. Front 3/4 (shows brick-half-pillar veranda, plaster/brick dado, sage shutters, roster, East L-Wing!)
    _snap("ext_front_3q.png", (56.0, -68.0, 23.0), (8.0, -2.0, 10.5), lens=32.0)
    # 2. East / Sawah Wing 3/4 (shows East L-Wing, East Exit Door cutout + steps, sawah window, wing roof tuck!)
    _snap("ext_east_wing_3q.png", (68.0, 32.0, 20.0), (14.0, -1.0, 9.5), lens=32.0)
    # 3. Top-Down Roof Overview (checks Limasan hips, stepped courses, porch skirt, East Wing seam!)
    _snap("ext_top_roof.png", (9.0, -16.0, 88.0), (9.0, -2.0, 10.0), lens=32.0)

    # Temporary warm interior practical lights so interior rooms & trusses read sharply!
    int_lights = []
    for lx, ly, lz, energy in [
        (4.0, -3.5, 10.5, 340.0),
        (-12.5, -7.5, 10.2, 220.0),
        (-12.5, 8.5, 10.2, 240.0),
        (29.0, -5.0, 7.6, 260.0),
        (0.0, 0.0, 18.5, 340.0),
    ]:
        ld = bpy.data.lights.new("IntQA", type="POINT")
        ld.energy = energy
        ld.color = (1.0, 0.86, 0.68)
        lo = bpy.data.objects.new("IntQA", ld)
        lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo)
        int_lights.append(lo)

    # 4. Interior Ruang Tamu (shows bedroom alcove partition, kuda-kuda trusses & wide archway into East L-Wing!)
    _snap("int_ruang_tamu.png", (-13.5, -13.0, 6.8), (12.0, 2.0, 7.6), lens=20.0)
    # 5. Interior East L-Wing (Dapur: shows archway back to Ruang Tamu, East Exit Door cutout & windows!)
    _snap("int_east_wing.png", (35.5, -12.8, 6.6), (22.0, -2.0, 6.4), lens=21.0)

    for lo in int_lights:
        bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)


# =============================================================================
# MAIN BUILD ENTRY POINT
# =============================================================================
def build_all(do_bake=False):
    kl.reset_scene()
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = MAX_THREADS

    mats, mi = make_materials()

    plinth = build_plinth_floor(mats, mi)
    veranda = build_veranda(mats, mi)
    wall_f, wall_b, wall_l, wall_r, wing_walls = build_exterior_walls(mats, mi)
    int_parts = build_int_partitions(mats, mi)
    trusses = build_roof_trusses(mats, mi)
    roof_main = build_roof_main(mats, mi)
    roof_wing = build_roof_wing(mats, mi)
    wins_roster = build_windows_roster(mats, mi)

    bake_queue = [
        (2048, plinth),
        (1024, veranda),
        (2048, wall_f),
        (1024, wall_b),
        (1024, wall_l),
        (1024, wall_r),
        (2048, wing_walls),
        (1024, int_parts),
        (1024, trusses),
        (2048, roof_main),
        (1024, roof_wing),
        (1024, wins_roster),
    ]
    all_objs = [o for _, o in bake_queue]

    # Validation: Closed Solids, Outward Normals, UVs, Budgets
    total_tris = 0
    stats = []
    for obj in all_objs:
        rep = kl.validate_piece(obj, max_tris=12000, require_closed=True)
        total_tris += rep["triangles"]
        stats.append(rep)
        print(
            f"[VALIDATED] {rep['name']:22s} tris={rep['triangles']:5d}  "
            f"islands={rep['islands']:3d}  inv={rep['invertedIslands']}  "
            f"nm={rep['nonManifoldEdges']}  dims={rep['dimensionsStuds']}"
        )
    print(f"[D04 TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

    # Mathematical roof-truss clearance verification (0 vertices poking through slopes!)
    truss_check = verify_truss_roof_clearance(trusses)

    # Automated Z-fighting / Coplanar Overlap Audit
    overlaps = audit_coplanar_overlaps(all_objs)
    print(f"[COPLANAR Z-FIGHT AUDIT] same-facing overlaps = {len(overlaps)}")
    for ov in overlaps[:20]:
        print("  [OVERLAP]", ov)

    # Combined Bounding Box (Blender studs)
    xs, ys, zs = [], [], []
    for obj in all_objs:
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            xs.append(wc.x / STUD)
            ys.append(wc.y / STUD)
            zs.append(wc.z / STUD)
    bbox_min = [round(min(xs), 2), round(min(ys), 2), round(min(zs), 2)]
    bbox_max = [round(max(xs), 2), round(max(ys), 2), round(max(zs), 2)]
    bbox_size = [round(bbox_max[i] - bbox_min[i], 2) for i in range(3)]
    bbox_ctr = [round((bbox_max[i] + bbox_min[i]) * 0.5, 2) for i in range(3)]
    print(f"[BBOX BLENDER STUDS] min={bbox_min} max={bbox_max} size={bbox_size} center={bbox_ctr}")

    # Doorway local coords: Blender (+X=East, -Y=Front, +Z=Up) -> Roblox glTF import (+X=East, +Y=Up, +Z=Front)
    def _b2r(pt):
        return [round(pt[0], 2), round(pt[2], 2), round(-pt[1], 2)]

    doorways = {
        "front_main_door": {
            "kit_match": "Door_Wood_Plank_1996",
            "cutout_studs": [DOOR_W, DOOR_H],
            "blender_center_studs": [FRONT_DOOR_X, MY0, DECK_Z + DOOR_H * 0.5],
            "roblox_center_studs": _b2r([FRONT_DOOR_X, MY0, DECK_Z + DOOR_H * 0.5]),
            "roblox_floor_center_studs": _b2r([FRONT_DOOR_X, MY0, DECK_Z]),
            "wall_thickness_studs": EXT_T,
            "normal_out_roblox": [0, 0, 1],
        },
        "east_wing_exit_door": {
            "kit_match": "Door_Wood_Plank_1996",
            "cutout_studs": [DOOR_W, DOOR_H],
            "blender_center_studs": [WX1, EAST_DOOR_Y, DECK_Z + DOOR_H * 0.5],
            "roblox_center_studs": _b2r([WX1, EAST_DOOR_Y, DECK_Z + DOOR_H * 0.5]),
            "roblox_floor_center_studs": _b2r([WX1, EAST_DOOR_Y, DECK_Z]),
            "wall_thickness_studs": EXT_T,
            "normal_out_roblox": [1, 0, 0],
        },
        "interior_wing_archway": {
            "kit_match": "OPEN_ARCHWAY_NO_DOOR",
            "cutout_studs": [ARCH_W, ARCH_H],
            "blender_center_studs": [MX1, ARCH_Y, DECK_Z + ARCH_H * 0.5],
            "roblox_center_studs": _b2r([MX1, ARCH_Y, DECK_Z + ARCH_H * 0.5]),
            "roblox_floor_center_studs": _b2r([MX1, ARCH_Y, DECK_Z]),
        },
        "interior_bedroom_alcove_entry": {
            "kit_match": "OPEN_ALCOVE_NO_DOOR",
            "cutout_studs": [BED_ENTRY_W, BED_ENTRY_H],
            "blender_center_studs": [BED_X, BED_ENTRY_Y, DECK_Z + BED_ENTRY_H * 0.5],
            "roblox_center_studs": _b2r([BED_X, BED_ENTRY_Y, DECK_Z + BED_ENTRY_H * 0.5]),
            "roblox_floor_center_studs": _b2r([BED_X, BED_ENTRY_Y, DECK_Z]),
        },
    }
    print("[DOORWAYS JSON]", json.dumps(doorways, indent=2))

    # Overcast Dusk-Matched Neutral QA Lighting
    world = bpy.data.worlds.new("D04PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#C8D2D8")
        bg.inputs["Strength"].default_value = 1.15
    sun_data = bpy.data.lights.new("Sun", type="SUN")
    sun_data.energy = 2.4
    sun_data.angle = math.radians(8.0)
    sun_obj = bpy.data.objects.new("Sun", sun_data)
    sun_obj.rotation_euler = (math.radians(48), math.radians(16), math.radians(-38))
    bpy.context.collection.objects.link(sun_obj)

    if do_bake:
        for res, obj in bake_queue:
            print(f"[BAKING] {obj.name} ({res}px)...")
            c_p, r_p, n_p = bake_pbr_maps(obj, obj.name, res=res)
            apply_baked_pbr_material(obj, f"{obj.name}_BakedMat", c_p, r_p, n_p)

        kl.ensure_dir(MESH_DIR)
        bpy.ops.object.select_all(action="DESELECT")
        for obj in all_objs:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = all_objs[0]

        bpy.ops.export_scene.gltf(
            filepath=GLB_OUT,
            export_format="GLB",
            use_selection=True,
            export_apply=True,
            export_image_format="JPEG",
            export_jpeg_quality=88,
            export_materials="EXPORT",
        )
        size_mb = os.path.getsize(GLB_OUT) / (1024 * 1024)
        print(f"[D04 GLB EXPORTED] {GLB_OUT} ({size_mb:.2f} MB)")

    render_cycles_previews()
    kl.ensure_dir(os.path.dirname(BLEND_OUT))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[D04 SAVED] {BLEND_OUT}")

    kl.write_meta({
        "asset": "d04_rumah_warga_sawah",
        "totalTriangles": total_tris,
        "parts": stats,
        "trussClearance": truss_check,
        "coplanarOverlaps": len(overlaps),
        "bboxBlenderStuds": {"min": bbox_min, "max": bbox_max, "size": bbox_size, "center": bbox_ctr},
        "doorways": doorways,
        "scaleStudToMeter": STUD,
        "blendPath": BLEND_OUT,
        "glbPath": GLB_OUT,
        "textureDir": TEX_DIR,
        "previewDir": PREV_DIR,
    }, META_OUT)
    print(f"[D04 META SAVED] {META_OUT}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    build_all(do_bake=do_bake)
