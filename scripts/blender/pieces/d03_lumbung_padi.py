r"""Desa Jagad Liya (1996) — D03 Lumbung Padi (Gudang Padi & Ruang Timbang)
Steam-Quality Enterable 1996 Rural Central Java Rice Barn — Cycles PBR + GLB Export

Matches approved gray-box footprint D03_LumbungPadi_HERO at (1488, groundY=2.79, 256), rotY=5.0°:
  - Scale: 1 Roblox stud = 0.28 m | Blender +Z up | Front = -Y (faces village road +Z in Studio)
  - Main Barn Hall (Gudang Gabah): 42W x 34D studs (X: -21..+21, Y: -17..+17), WALL_H = 14.50 on DECK_Z = 2.00
    (Limasan ridge Z = 29.20, kerpus cap top ~29.82 studs).
  - West Attached Wing (Ruang Timbang / Gudang Karung): 18W x 20D studs flush on West (-X) side
    (X: -39..-21, Y: -12..+8), WALL_H = 11.00 (WING_WALL_TOP = 13.00), connected inside by an 8.0W x 9.5H open timber archway.
  - Front Covered Porch (Teras Bongkar Muat): 36W x 6D studs (X: -18..+18, Y: -23..-17) on carved stone umpak bases,
    chamfered teak posts, skoor knee braces, wide center loading bay clear of posts, stone/timber steps to Z = 0.
  - East Loading Bay (+X): faces Pelataran rice-drying dirt yard — 5.10W x 8.25H doorway with weathered corrugated
    tin (seng) rain awning overhead supported by angled timber wall brackets.
  - Standardized Reusable Kit Door Cutouts (NO doors or overlapping door kusen baked inside GLB!):
      * Front Main Entrance (-Y): 5.10W x 8.25H at (X = 0.0, Y = -17.0, Z = 2.00..10.25) -> Door_Wood_Plank_1996
      * East Loading Door   (+X): 5.10W x 8.25H at (X = +21.0, Y = -2.0, Z = 2.00..10.25) -> Door_Wood_Plank_1996
  - Convex-split MeshParts (13 objects) for accurate Roblox PreciseConvexDecomposition hitboxes:
      d03_plinth_floor, d03_veranda, d03_wall_front, d03_wall_back, d03_wall_left, d03_wall_right,
      d03_wing_walls, d03_int_platform_racks, d03_roof_trusses, d03_roof_main, d03_roof_wing,
      d03_vent_slats_windows, d03_east_awning

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/d03_lumbung_padi.py -- --bake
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
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "d03_lumbung_padi")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "d03_lumbung_padi")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "d03_lumbung_padi_master.blend")
GLB_OUT = os.path.join(MESH_DIR, "d03_lumbung_padi.glb")

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (Roblox Studs; 1 stud = 0.28 m; +Z up; Front = -Y)
# =============================================================================
DECK_Z = 2.00
EXT_T = 1.00           # Exact match to doors_1996_kit.py WALL_T = 1.00!

# Main Barn Hall (Gudang Gabah): 42W x 34D
MX0, MX1 = -21.0, 21.0
MY0, MY1 = -17.0, 17.0
MAIN_WALL_H = 14.50
MAIN_WALL_TOP = DECK_Z + MAIN_WALL_H  # 16.50
MAIN_DADO_Z = 4.00                    # Exposed damp red-brick base
MAIN_PLASTER_Z = 7.60                 # Aged weathered lime plaster top
MAIN_VENT_Z0, MAIN_VENT_Z1 = 14.30, 15.70  # Slatted krepyak vent band high under eaves

# West Attached Wing (Ruang Timbang / Gudang Karung): 18W x 20D flush at X = -21.0
WX0, WX1 = -39.0, -21.0
WY0, WY1 = -12.0, 8.0
WING_WALL_H = 11.00
WING_WALL_TOP = DECK_Z + WING_WALL_H  # 13.00
WING_DADO_Z = 3.80
WING_PLASTER_Z = 6.90
WING_VENT_Z0, WING_VENT_Z1 = 11.20, 12.15

# Front Covered Porch (Teras Bongkar Muat): 36W x 6D on -Y front of Main Hall
PX0, PX1 = -18.0, 18.0
PY0, PY1 = -23.0, -17.0

# Exact Reusable Door Kit Cutouts (Door_Wood_Plank_1996: 5.10W x 8.25H — NO doors/kusen baked!)
DOOR_W = 5.10
DOOR_H = 8.25
FRONT_DOOR_X = 0.0                    # Center on Y = -17.0 (X: -2.55..+2.55)
EAST_DOOR_Y = -2.0                    # Center on X = +21.0 (Y: -4.55..+0.55)

# Interior Wide Open Timber Archway connecting Main Hall <-> West Wing at X = -21.0
ARCH_Y = -2.0
ARCH_W = 8.00                         # Y: -6.00..+2.00
ARCH_H = 9.50                         # Z: 2.00..11.50

# Main Hall Limasan 4-Slope Terracotta Roof
M_OH = 2.60
M_EX0, M_EX1 = MX0 - M_OH, MX1 + M_OH   # -23.6 .. +23.6
M_EY0, M_EY1 = MY0 - M_OH, MY1 + M_OH   # -19.6 .. +19.6
M_RX0, M_RX1 = -6.0, 6.0                # 12-stud ridge (classic Javanese Limasan proportion)
M_RY = 0.0
M_EAVE_Z = 17.80                        # Thick 0.50 -> bottom 17.30, fascia bottom 17.15
M_RIDGE_Z = 29.20                       # Cap top ~29.82 studs total landmark height!
M_ROOF_THICK = 0.50

# Porch Lean-to Terracotta Skirt Roof (steps cleanly below Main krepyak band Z=14.30!)
P_Y_TOP, P_Z_TOP = MY0 - 0.42, 13.75    # Tucked cleanly against front wall below vent band
P_Y_BOT, P_Z_BOT = PY0 - 1.50, 11.10    # Overhang 1.5 past porch edge (Y=-24.5)
P_ROOF_THICK = 0.36

# West Wing 3-Slope Hipped Limasan Roof (flush at X = -21.52, ZERO poke into Main Hall!)
W_OH = 2.00
W_EX0 = WX0 - W_OH                      # -41.0
W_EX1 = MX0 - EXT_T * 0.5 - 0.06        # -21.56 (stops cleanly outside Main Hall West wall & wing join!)
W_EY0, W_EY1 = WY0 - W_OH, WY1 + W_OH   # -14.0 .. +10.0
W_RY = (WY0 + WY1) * 0.5                # -2.0
W_RX0 = -30.0
W_RX1 = W_EX1                           # -21.52
W_EAVE_Z = 12.90                        # Thick 0.42 -> bottom 12.48, fascia bottom 12.35
W_RIDGE_Z = 16.60                       # Cap top 16.92 < 17.15 Main fascia bottom! Zero collision!
W_ROOF_THICK = 0.42

# Windows: (axis, coord, center, width, z0, z1, has_shutters, out_sign, room_tag)
# Zero rear/side doors — only 2 exterior doors (Front & East loading bay).
WINDOWS = [
    # Main Hall Back/North (+Y = +17.0, looking toward forest/lane) — 2 barred barn shutter windows
    # Centered cleanly inside bays between truss columns at ±6.0 and ±12.5!
    ("Y", MY1, -9.25, 4.80, 6.20, 10.80, True, +1, "main_n_w"),
    ("Y", MY1,  9.25, 4.80, 6.20, 10.80, True, +1, "main_n_e"),
    # Main Hall East (+X = +21.0, north of loading bay)
    ("X", MX1,  9.5, 4.80, 6.40, 10.80, True, +1, "main_e"),
    # West Wing Front (-Y = -12.0), West (-X = -39.0), North (+Y = +8.0)
    ("Y", WY0, -30.0, 5.00, 6.20, 10.60, True, -1, "wing_s"),
    ("X", WX0,  -2.0, 5.00, 6.20, 10.60, True, -1, "wing_w"),
    ("Y", WY1, -30.0, 4.60, 6.40, 10.50, True, +1, "wing_n"),
]

# Krepyak Slatted Ventilation Band Openings: (axis, coord, s0, s1, z0, z1)
# Aligned strictly BETWEEN structural posts & interior truss soko columns!
MAIN_VENTS = [
    # Front wall (Y = -17.0): 5 bays strictly between corner pilasters & truss columns (±12.5, ±6.0)
    ("Y", MY0, -19.2, -13.2, MAIN_VENT_Z0, MAIN_VENT_Z1),
    ("Y", MY0, -11.8,  -6.7, MAIN_VENT_Z0, MAIN_VENT_Z1),
    ("Y", MY0,  -5.2,   5.2, MAIN_VENT_Z0, MAIN_VENT_Z1),
    ("Y", MY0,   6.7,  11.8, MAIN_VENT_Z0, MAIN_VENT_Z1),
    ("Y", MY0,  13.2,  19.2, MAIN_VENT_Z0, MAIN_VENT_Z1),
    # Back wall (Y = +17.0): matching 5 bays strictly between truss columns (±12.5, ±6.0)
    ("Y", MY1, -19.2, -13.2, MAIN_VENT_Z0, MAIN_VENT_Z1),
    ("Y", MY1, -11.8,  -6.7, MAIN_VENT_Z0, MAIN_VENT_Z1),
    ("Y", MY1,  -5.2,   5.2, MAIN_VENT_Z0, MAIN_VENT_Z1),
    ("Y", MY1,   6.7,  11.8, MAIN_VENT_Z0, MAIN_VENT_Z1),
    ("Y", MY1,  13.2,  19.2, MAIN_VENT_Z0, MAIN_VENT_Z1),
    # East wall (X = +21.0): 3 bays strictly between vertical framing posts (-12.5, -5.6, +1.6, +12.6)
    ("X", MX1, -11.8,  -6.3, MAIN_VENT_Z0, MAIN_VENT_Z1),
    ("X", MX1,  -4.9,   0.9, MAIN_VENT_Z0, MAIN_VENT_Z1),
    ("X", MX1,   2.3,  11.9, MAIN_VENT_Z0, MAIN_VENT_Z1),
    # West wall (X = -21.0): strictly outside the Wing Y span (-12..+8) -> no vents hit wing roof!
    ("X", MX0, -15.6, -12.8, MAIN_VENT_Z0, MAIN_VENT_Z1),
    ("X", MX0,   9.2,  15.6, MAIN_VENT_Z0, MAIN_VENT_Z1),
]

WING_VENTS = [
    ("Y", WY0, -36.5, -24.0, WING_VENT_Z0, WING_VENT_Z1),
    ("Y", WY1, -36.5, -24.0, WING_VENT_Z0, WING_VENT_Z1),
    ("X", WX0,  -9.5,   5.5, WING_VENT_Z0, WING_VENT_Z1),
]


# =============================================================================
# MATHEMATICAL ROOF HELPERS (Zero drooping eaves, zero truss poking!)
# =============================================================================
def main_roof_z(x: float, y: float) -> float:
    """Exact top surface Z of the 4-slope Main Limasan roof."""
    # Y slope from ridge Y=0 to eaves Y=±19.6
    ty = abs(y - M_RY) / (M_EY1 - M_RY)
    # X slope from ridge ends X=±6.0 to eaves X=±23.6
    dx = max(0.0, abs(x) - M_RX1)
    tx = dx / (M_EX1 - M_RX1)
    t = max(tx, ty)
    return M_RIDGE_Z - (M_RIDGE_Z - M_EAVE_Z) * t


def wing_roof_z(x: float, y: float) -> float:
    """Exact top surface Z of the 3-slope West Wing hipped roof."""
    ty = abs(y - W_RY) / (W_EY1 - W_RY)
    dx = max(0.0, W_RX0 - x)
    tx = dx / (W_RX0 - W_EX0)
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


def add_frustum(bm, cx, cy, z0, z1, r0x, r0y, r1x, r1y, mat_idx=0):
    pts = [
        ((cx - r0x) * STUD, (cy - r0y) * STUD, z0 * STUD),
        ((cx + r0x) * STUD, (cy - r0y) * STUD, z0 * STUD),
        ((cx + r0x) * STUD, (cy + r0y) * STUD, z0 * STUD),
        ((cx - r0x) * STUD, (cy + r0y) * STUD, z0 * STUD),
        ((cx - r1x) * STUD, (cy - r1y) * STUD, z1 * STUD),
        ((cx + r1x) * STUD, (cy - r1y) * STUD, z1 * STUD),
        ((cx + r1x) * STUD, (cy + r1y) * STUD, z1 * STUD),
        ((cx - r1x) * STUD, (cy + r1y) * STUD, z1 * STUD),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        f = bm.faces.new([vs[i] for i in fi])
        f.material_index = mat_idx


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
    """Closed-solid sloped roof plate from 4 top corner points in studs (CCW looking from +Z)."""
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


def add_sloped_slab_x(bm, y0, y1, x0, z0, x1, z1, thick, mat_idx):
    add_quad_slab(bm, (x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0), thick, mat_idx)


def add_slat_tilted(bm, axis, coord, s0, s1, zc, depth, thick, tilt_deg, mat_idx):
    """Closed-solid tilted krepyak louver slat aligned strictly inside vent bay."""
    ang = math.radians(tilt_deg)
    length = (s1 - s0) * STUD
    if length < 1e-4:
        return
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    if axis == "Y":
        cx = (s0 + s1) * 0.5 * STUD
        rot = Matrix.Rotation(ang, 4, "X")
        mat = Matrix.Translation((cx, coord * STUD, zc * STUD)) @ rot @ Matrix.Diagonal((length, depth * STUD, thick * STUD, 1.0))
    else:
        cy = (s0 + s1) * 0.5 * STUD
        rot = Matrix.Rotation(ang, 4, "Y")
        mat = Matrix.Translation((coord * STUD, cy, zc * STUD)) @ rot @ Matrix.Diagonal((depth * STUD, length, thick * STUD, 1.0))
    bmesh.ops.transform(bm, matrix=mat, verts=verts)
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx


def add_banded_wall(bm, axis, coord, t, a0, a1, z_bot, z_dado, z_plaster, z_top, openings, mi):
    """Exact 2D rectangular decomposition around openings -> brick dado + lime plaster + vertical teak boards.
    Guarantees ZERO overlapping coplanar faces and ZERO non-manifold edges."""
    ht = t * 0.5
    xs = sorted({round(a0, 4), round(a1, 4)} | {round(max(a0, oc - ow * 0.5), 4) for (oc, ow, _, _) in openings} | {round(min(a1, oc + ow * 0.5), 4) for (oc, ow, _, _) in openings})
    zs = sorted({round(z_bot, 4), round(z_dado, 4), round(z_plaster, 4), round(z_top, 4)} | {round(max(z_bot, oz0), 4) for (_, _, oz0, _) in openings} | {round(min(z_top, oz1), 4) for (_, _, _, oz1) in openings})

    def _is_open(sm, zm):
        for (oc, ow, oz0, oz1) in openings:
            if (oc - ow * 0.5 + 1e-4) < sm < (oc + ow * 0.5 - 1e-4) and (oz0 + 1e-4) < zm < (oz1 - 1e-4):
                return True
        return False

    def _band_mat(zm):
        if zm < z_dado:
            return mi["brick"]
        if zm < z_plaster:
            return mi["plaster"]
        return mi["siding"]

    # Merge contiguous solid vertical runs per column to keep triangles super crisp & minimal!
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
# AUTOMATED COPLANAR Z-FIGHTING AUDIT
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
            # Determine canonical 2D projection axis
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
        # Only compare triangles across same bucket (neighboring bucket edge cases checked below)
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
                    # Skip non-coplanar diagonal hits on same object sharing exact vertices (triangulated quads)
                    if n1 == n2:
                        shared = sum(1 for a in vs1 for b in vs2 if (a - b).length < 1e-4)
                        if shared >= 2:
                            continue
                    # Quick barycentric/centroid check inside other box only if boxes truly overlap in 2D
                    pair_key = (min(n1, n2), max(n1, n2), key)
                    if pair_key not in seen_pairs:
                        seen_pairs.add(pair_key)
                        hits.append((n1, n2, round(abs(d1 - d2), 4), round(ou, 3), round(ov, 3), (round(norm1.x, 2), round(norm1.y, 2), round(norm1.z, 2)), round(d1 / STUD, 2)))
    return hits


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
    Uses Y on X-facing walls and X on Y-facing walls — ZERO diagonal streaks on corners or sills!"""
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


def _wire_base_moss(nt, color_out, z_out, z_low_stud=2.0, z_hi_stud=4.4, moss_hex="#56604E", max_fac=0.38):
    """Subtle damp rural moss tint near plinth/ground base (matches docs/art-style-spec.md)."""
    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.clamp = True
    map_r.inputs["From Min"].default_value = z_low_stud * STUD
    map_r.inputs["From Max"].default_value = z_hi_stud * STUD
    map_r.inputs["To Min"].default_value = max_fac
    map_r.inputs["To Max"].default_value = 0.0
    nt.links.new(z_out, map_r.inputs["Value"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.6; n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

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
    brick.inputs["Scale"].default_value = 3.6
    brick.inputs["Mortar Size"].default_value = 0.032
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#6B4435")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#59382C")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#5B5850")
    nt.links.new(uv_wall, brick.inputs["Vector"])

    moss_col = _wire_base_moss(nt, brick.outputs["Color"], z_out, 2.0, 3.6, "#56604E", 0.42)
    ao_col = _wire_ao_mul(nt, moss_col, 0.40, 0.36)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_plaster_mat(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    _, z_out = _wall_horiz_coord(nt, tc.outputs["Object"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.4; n.inputs["Detail"].default_value = 10.0; n.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#9A9284")
    mix.inputs["B"].default_value = kl.hex_to_linear("#7C766B")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])

    moss_col = _wire_base_moss(nt, mix.outputs["Result"], z_out, 3.8, 5.8, "#56604E", 0.34)
    ao_col = _wire_ao_mul(nt, moss_col, 0.50, 0.38)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28; bump.inputs["Distance"].default_value = 0.014
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_barn_siding_mat(name):
    """Aged dark vertical weathered teak/timber barn boards (#4E3D2E / #5E4A38 / #3E3024)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    uv_wall, _ = _wall_horiz_coord(nt, tc.outputs["Object"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"; wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 4.6
    wave.inputs["Distortion"].default_value = 0.9
    nt.links.new(uv_wall, wave.inputs["Vector"])

    # Wood grain noise stretched vertically
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (12.0, 1.8, 12.0)
    nt.links.new(uv_wall, mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 3.2; n.inputs["Detail"].default_value = 9.0
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#5E4A38")
    mix.inputs["B"].default_value = kl.hex_to_linear("#3E3024")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])

    plank_seam = nt.nodes.new("ShaderNodeValToRGB")
    plank_seam.color_ramp.elements[0].position = 0.0; plank_seam.color_ramp.elements[0].color = (0.30, 0.30, 0.30, 1.0)
    plank_seam.color_ramp.elements[1].position = 0.14; plank_seam.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(wave.outputs["Fac"], plank_seam.inputs["Fac"])

    mul_seam = nt.nodes.new("ShaderNodeMix"); mul_seam.data_type = "RGBA"; mul_seam.blend_type = "MULTIPLY"
    mul_seam.inputs["Factor"].default_value = 0.58
    nt.links.new(mix.outputs["Result"], mul_seam.inputs["A"])
    nt.links.new(plank_seam.outputs["Color"], mul_seam.inputs["B"])

    ao_col = _wire_ao_mul(nt, mul_seam.outputs["Result"], 0.42, 0.34)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.40; bump.inputs["Distance"].default_value = 0.018
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_wood_mat(name, hi="#4E3D2E", lo="#33271D", rough=0.88):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6.0, 6.0, 2.2)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 5.0; n.inputs["Detail"].default_value = 9.0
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


def make_stone_mat(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    p_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], p_sep.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 4.2; n.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#7B7E79")
    mix.inputs["B"].default_value = kl.hex_to_linear("#5E645A")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    moss_col = _wire_base_moss(nt, mix.outputs["Result"], p_sep.outputs["Z"], 0.0, 1.4, "#505A47", 0.40)
    ao_col = _wire_ao_mul(nt, moss_col, 0.45, 0.38)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.42; bump.inputs["Distance"].default_value = 0.022
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_barn_floor_mat(name):
    """Calm aged dusty compacted concrete barn floor (low contrast, non-distracting)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.0; n.inputs["Detail"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#7B7870")
    mix.inputs["B"].default_value = kl.hex_to_linear("#636058")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.65, 0.34)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22; bump.inputs["Distance"].default_value = 0.012
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_mat(name):
    """Aged Javanese Limasan terracotta clay roof tiles (#7E4C3A / #683D2F) with mossy patches."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Drive tile grid by slope-friendly horizontal + Z coordinate so hips don't stretch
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
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#7E4C3A")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#683D2F")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#3C281E")
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 1.8; n_moss.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])
    r_m = nt.nodes.new("ShaderNodeValToRGB")
    r_m.color_ramp.elements[0].position = 0.56; r_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_m.color_ramp.elements[1].position = 0.80; r_m.color_ramp.elements[1].color = (0.50, 0.50, 0.50, 1.0)
    nt.links.new(n_moss.outputs["Fac"], r_m.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["B"].default_value = kl.hex_to_linear("#514A38")
    nt.links.new(r_m.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])

    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.45, 0.34)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.89

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45; bump.inputs["Distance"].default_value = 0.022
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_rib_mat(name):
    """Terracotta tile-lip / kerpus ridge-cap material (NO Z-constant dark mortar banding on horizontal tops!)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")

    n_var = nt.nodes.new("ShaderNodeTexNoise")
    n_var.inputs["Scale"].default_value = 3.2; n_var.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_var.inputs["Vector"])
    mix_t = nt.nodes.new("ShaderNodeMix"); mix_t.data_type = "RGBA"
    mix_t.inputs["A"].default_value = kl.hex_to_linear("#7E4C3A")
    mix_t.inputs["B"].default_value = kl.hex_to_linear("#683D2F")
    nt.links.new(n_var.outputs["Fac"], mix_t.inputs["Factor"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 1.8; n_moss.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])
    r_m = nt.nodes.new("ShaderNodeValToRGB")
    r_m.color_ramp.elements[0].position = 0.58; r_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_m.color_ramp.elements[1].position = 0.82; r_m.color_ramp.elements[1].color = (0.42, 0.42, 0.42, 1.0)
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


def make_seng_mat(name):
    """Weathered corrugated tin (seng #767A7C, rust #6D5443 flowing down-slope along +X!).
    Roughness = 0.65, Metalness = 0.35 (ONLY used on d03_east_awning!)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Directional rust streaks along slope X
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 8.5, 4.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n_rust = nt.nodes.new("ShaderNodeTexNoise")
    n_rust.inputs["Scale"].default_value = 2.6; n_rust.inputs["Detail"].default_value = 9.0
    nt.links.new(mp.outputs["Vector"], n_rust.inputs["Vector"])

    r_fac = nt.nodes.new("ShaderNodeValToRGB")
    r_fac.color_ramp.elements[0].position = 0.52; r_fac.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_fac.color_ramp.elements[1].position = 0.74; r_fac.color_ramp.elements[1].color = (0.72, 0.72, 0.72, 1.0)
    nt.links.new(n_rust.outputs["Fac"], r_fac.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#767A7C")
    mix.inputs["B"].default_value = kl.hex_to_linear("#6D5443")
    nt.links.new(r_fac.outputs["Color"], mix.inputs["Factor"])

    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.35, 0.28)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])

    # Slight roughness rise on rust patches (0.65 tin -> 0.80 rust)
    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = "FLOAT"
    mix_r.inputs["A"].default_value = 0.65
    mix_r.inputs["B"].default_value = 0.80
    nt.links.new(r_fac.outputs["Color"], mix_r.inputs["Factor"])
    nt.links.new(mix_r.outputs["Result"], bsdf.inputs["Roughness"])

    # Metalness: 0.35 tin -> 0.12 rust
    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = "FLOAT"
    mix_m.inputs["A"].default_value = 0.35
    mix_m.inputs["B"].default_value = 0.12
    nt.links.new(r_fac.outputs["Color"], mix_m.inputs["Factor"])
    nt.links.new(mix_m.outputs["Result"], bsdf.inputs["Metallic"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22; bump.inputs["Distance"].default_value = 0.01
    nt.links.new(n_rust.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_materials():
    defs = [
        ("brick",      lambda: make_brick_mat("D03_Brick")),
        ("plaster",    lambda: make_plaster_mat("D03_Plaster")),
        ("siding",     lambda: make_barn_siding_mat("D03_BarnSiding")),
        ("teak",       lambda: make_wood_mat("D03_DarkTeak", "#4E3D2E", "#33271D", 0.88)),
        ("warm_wood",  lambda: make_wood_mat("D03_WarmWood", "#6B5642", "#4E3D2E", 0.88)),
        ("stone",      lambda: make_stone_mat("D03_MossyStone")),
        ("floor_conc",  lambda: make_barn_floor_mat("D03_BarnFloor")),
        ("genteng",     lambda: make_genteng_mat("D03_Genteng")),
        ("genteng_rib", lambda: make_genteng_rib_mat("D03_GentengRib")),
        ("seng",        lambda: make_seng_mat("D03_SengTin")),
    ]
    mats = []
    mi = {}
    for idx, (k, fn) in enumerate(defs):
        mats.append(fn())
        mi[k] = idx
    return mats, mi


# =============================================================================
# 13 SEPARATED CONVEX-SPLIT ARCHITECTURAL MESHES
# =============================================================================
def build_plinth_floor(mats, mi):
    """Main barn plinth + porch plinth + west wing plinth + front & east loading bay steps.
    Every abutting box offset cleanly so ZERO coplanar Z-fighting exists!"""
    bm = bmesh.new()
    # 1. Main Hall plinth base + compacted floor slab
    add_box(bm, MX0 - 0.55, MX1 + 0.55, MY0 - 0.55, MY1 + 0.55, 0.0, DECK_Z - 0.28, mi["stone"])
    add_box(bm, MX0 - 0.45, MX1 + 0.45, MY0 - 0.45, MY1 + 0.45, DECK_Z - 0.28, DECK_Z, mi["floor_conc"])

    # 2. Front Covered Porch plinth (starts strictly south of Main plinth at MY0 - 0.57, top inset -0.02 -> 1.98!)
    add_box(bm, PX0 - 0.40, PX1 + 0.40, PY0 - 0.40, MY0 - 0.57, 0.0, DECK_Z - 0.30, mi["stone"])
    add_box(bm, PX0 - 0.30, PX1 + 0.30, PY0 - 0.30, MY0 - 0.57, DECK_Z - 0.30, DECK_Z - 0.02, mi["warm_wood"])
    # Wide Front Loading Steps (3 sturdy stone/timber treads centered on doorway X=0)
    add_box(bm, -6.0, 6.0, PY0 - 1.42, PY0 - 0.42, 0.0, 1.36, mi["stone"])
    add_box(bm, -6.4, 6.4, PY0 - 2.44, PY0 - 1.44, 0.0, 0.72, mi["stone"])

    # 3. West Wing plinth (starts strictly west of Main plinth at MX0 - 0.57, top inset -0.02 -> 1.98!)
    add_box(bm, WX0 - 0.50, MX0 - 0.57, WY0 - 0.50, WY1 + 0.50, 0.0, DECK_Z - 0.30, mi["stone"])
    add_box(bm, WX0 - 0.40, MX0 - 0.57, WY0 - 0.40, WY1 + 0.40, DECK_Z - 0.30, DECK_Z - 0.02, mi["floor_conc"])

    # 4. East Loading Bay deck & broad unloading steps (starts at MX1 + 0.57, faces Pelataran!)
    add_box(bm, MX1 + 0.57, MX1 + 4.00, EAST_DOOR_Y - 4.2, EAST_DOOR_Y + 4.2, 0.0, DECK_Z - 0.30, mi["stone"])
    add_box(bm, MX1 + 0.57, MX1 + 3.90, EAST_DOOR_Y - 4.1, EAST_DOOR_Y + 4.1, DECK_Z - 0.30, DECK_Z - 0.02, mi["floor_conc"])
    add_box(bm, MX1 + 4.02, MX1 + 5.10, EAST_DOOR_Y - 3.9, EAST_DOOR_Y + 3.9, 0.0, 1.30, mi["stone"])
    add_box(bm, MX1 + 5.12, MX1 + 6.20, EAST_DOOR_Y - 4.2, EAST_DOOR_Y + 4.2, 0.0, 0.66, mi["stone"])

    return finalize_mesh("d03_plinth_floor", bm, mats)


def build_veranda(mats, mi):
    """Front Covered Porch: 6 chamfered teak posts on carved river-stone umpak bases,
    diagonal knee braces (skoor), heavy lintel beam, tie-beams, and low corner timber rails."""
    bm = bmesh.new()
    py_post = PY0 + 0.72         # -22.28
    deck_p = DECK_Z - 0.02       # 1.98 (sits flush on porch slab!)
    beam_z0, beam_z1 = 10.62, 11.30  # Clear headroom 8.64 studs above porch deck!

    posts_x = [-17.2, -10.5, -3.8, 3.8, 10.5, 17.2]
    for px in posts_x:
        # Carved trapezoidal river-stone umpak base
        add_frustum(bm, px, py_post, deck_p, deck_p + 1.05, 0.66, 0.66, 0.46, 0.46, mi["stone"])
        # Main vertical teak post (embeds cleanly into lintel beam!)
        add_box(bm, px - 0.38, px + 0.38, py_post - 0.38, py_post + 0.38, deck_p + 1.05, beam_z1 + 0.16, mi["teak"])
        # Diagonal knee braces (skoor) along X
        if px > -16.0:
            add_beam(bm, (px - 0.30, py_post, beam_z0 - 1.55), (px - 1.75, py_post, beam_z0 + 0.10), 0.24, 0.28, mi["teak"])
        if px < 16.0:
            add_beam(bm, (px + 0.30, py_post, beam_z0 - 1.55), (px + 1.75, py_post, beam_z0 + 0.10), 0.24, 0.28, mi["teak"])
        # Tie-beam back to front wall (stops 0.04 clear outside wall trim plane -> zero coplanar overlap!)
        add_box(bm, px - 0.28, px + 0.28, py_post + 0.40, MY0 - 0.56, beam_z0 + 0.08, beam_z1 - 0.06, mi["teak"])
        # Stub bracket under porch rafters
        add_box(bm, px - 0.26, px + 0.26, py_post - 0.26, py_post + 0.26, beam_z1 + 0.16, 11.72, mi["teak"])

    # Continuous front lintel beam
    add_box(bm, -17.90, 17.90, py_post - 0.44, py_post + 0.44, beam_z0, beam_z1, mi["teak"])

    # Low rustic timber porch side-end rails on outer bays (leaves huge central loading bay wide open!)
    for (rx0, rx1) in [(-16.8, -10.9), (10.9, 16.8)]:
        add_box(bm, rx0, rx1, py_post - 0.16, py_post + 0.16, deck_p + 2.85, deck_p + 3.16, mi["teak"])
        add_box(bm, rx0, rx1, py_post - 0.14, py_post + 0.14, deck_p + 0.55, deck_p + 0.80, mi["teak"])
        for sx in (rx0 + 1.15, (rx0 + rx1) * 0.5, rx1 - 1.15):
            add_box(bm, sx - 0.13, sx + 0.13, py_post - 0.12, py_post + 0.12, deck_p + 0.80, deck_p + 2.85, mi["warm_wood"])

    return finalize_mesh("d03_veranda", bm, mats)


def build_exterior_walls(mats, mi):
    """4 separated pure-convex Main Hall exterior walls + West Wing walls.
    EXACT 5.10W x 8.25H frameless cutouts on Front (-Y) and East (+X) doors so Door_Wood_Plank_1996 fits with zero Z-fighting!
    All framing posts, belts, corner pilasters & top plates cleanly butt-jointed -> ZERO coplanar overlaps & ZERO black notches!"""
    ht = EXT_T * 0.5  # 0.50

    # --- 1. Main Front Wall (Y = -17.0, X: -20.34..+20.34 tucked cleanly inside corner pilasters!) ---
    bm_f = bmesh.new()
    f_ops = [(FRONT_DOOR_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H)]
    for (ax, c, s0, s1, z0, z1) in MAIN_VENTS:
        if ax == "Y" and abs(c - MY0) < 0.1:
            f_ops.append(((s0 + s1) * 0.5, s1 - s0, z0, z1))
    add_banded_wall(bm_f, "Y", MY0, EXT_T, MX0 + 0.66, MX1 - 0.66, DECK_Z, MAIN_DADO_Z, MAIN_PLASTER_Z, MAIN_WALL_TOP, f_ops, mi)
    # Full-height exterior bay framing posts aligned with interior truss columns (±12.5, ±6.0); stop cleanly BELOW top wall plate!
    for px in (-12.5, -6.0, 6.0, 12.5):
        add_box(bm_f, px - 0.24, px + 0.24, MY0 - ht - 0.16, MY0 - ht - 0.02, DECK_Z + 0.01, MAIN_WALL_TOP - 0.60, mi["teak"])
    # Porch door-flanking posts stop cleanly underneath the porch skirt roof (never cut across center vent!)
    for px in (-3.55, 3.55):
        add_box(bm_f, px - 0.22, px + 0.22, MY0 - ht - 0.15, MY0 - ht - 0.02, DECK_Z + 0.01, P_Z_TOP - 0.08, mi["teak"])
    # Proud horizontal teak blandar belt segmented cleanly BETWEEN vertical posts (zero Z-fighting!)
    for (bx0, bx1) in [(MX0 + 0.70, -12.76), (-12.24, -6.26), (-5.74, -3.79), (3.79, 5.74), (6.26, 12.24), (12.76, MX1 - 0.70)]:
        add_box(bm_f, bx0, bx1, MY0 - ht - 0.14, MY0 - ht - 0.02, MAIN_PLASTER_Z - 0.22, MAIN_PLASTER_Z + 0.16, mi["teak"])
    # Top wall plate trim beam (outside & inside — cleanly bounded between corner pilasters!)
    add_box(bm_f, MX0 + 0.70, MX1 - 0.70, MY0 - ht - 0.18, MY0 - ht - 0.02, MAIN_WALL_TOP - 0.58, MAIN_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_f, MX0 + 0.70, MX1 - 0.70, MY0 + ht + 0.02, MY0 + ht + 0.24, MAIN_WALL_TOP - 0.60, MAIN_WALL_TOP - 0.01, mi["teak"])
    wall_front = finalize_mesh("d03_wall_front", bm_f, mats)

    # --- 2. Main Back Wall (Y = +17.0, X: -20.34..+20.34) ---
    bm_b = bmesh.new()
    b_ops = []
    for (ax, c, s0, s1, z0, z1) in MAIN_VENTS:
        if ax == "Y" and abs(c - MY1) < 0.1:
            b_ops.append(((s0 + s1) * 0.5, s1 - s0, z0, z1))
    for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS:
        if ax == "Y" and abs(coord - MY1) < 0.1:
            b_ops.append((c, w, z0, z1))
    add_banded_wall(bm_b, "Y", MY1, EXT_T, MX0 + 0.66, MX1 - 0.66, DECK_Z, MAIN_DADO_Z, MAIN_PLASTER_Z, MAIN_WALL_TOP, b_ops, mi)
    # Vertical posts aligned with truss columns (±12.5, ±6.0, center 0.0) — stop cleanly below top wall plate!
    for px in (-12.5, -6.0, 0.0, 6.0, 12.5):
        add_box(bm_b, px - 0.24, px + 0.24, MY1 + ht + 0.02, MY1 + ht + 0.16, DECK_Z + 0.01, MAIN_WALL_TOP - 0.60, mi["teak"])
    # Proud horizontal blandar belt segmented cleanly BETWEEN posts & windows (±9.25 ± 2.40 = ±6.85..±11.65)!
    for (bx0, bx1) in [(MX0 + 0.70, -12.76), (-5.74, -0.26), (0.26, 5.74), (12.76, MX1 - 0.70)]:
        add_box(bm_b, bx0, bx1, MY1 + ht + 0.02, MY1 + ht + 0.14, MAIN_PLASTER_Z - 0.22, MAIN_PLASTER_Z + 0.16, mi["teak"])
    add_box(bm_b, MX0 + 0.70, MX1 - 0.70, MY1 + ht + 0.02, MY1 + ht + 0.18, MAIN_WALL_TOP - 0.58, MAIN_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_b, MX0 + 0.70, MX1 - 0.70, MY1 - ht - 0.24, MY1 - ht - 0.02, MAIN_WALL_TOP - 0.60, MAIN_WALL_TOP - 0.01, mi["teak"])
    wall_back = finalize_mesh("d03_wall_back", bm_b, mats)

    # --- 3. Main Left (West) Wall (X = -21.0, Y: -16.34..+16.34) with wide 8.0x9.5 Archway into West Wing ---
    bm_l = bmesh.new()
    l_ops = [(ARCH_Y, ARCH_W, DECK_Z, DECK_Z + ARCH_H)]
    for (ax, c, s0, s1, z0, z1) in MAIN_VENTS:
        if ax == "X" and abs(c - MX0) < 0.1:
            l_ops.append(((s0 + s1) * 0.5, s1 - s0, z0, z1))
    add_banded_wall(bm_l, "X", MX0, EXT_T, MY0 + 0.66, MY1 - 0.66, DECK_Z, MAIN_DADO_Z, MAIN_PLASTER_Z, MAIN_WALL_TOP, l_ops, mi)
    # Corner teak pilasters stepping proudly outside walls (taller ±0.02 vs walls -> zero corner Z-fighting!)
    for py in (MY0, MY1):
        add_box(bm_l, MX0 - ht - 0.18, MX0 + ht + 0.18, py - ht - 0.18, py + ht + 0.18, DECK_Z - 0.01, MAIN_WALL_TOP + 0.01, mi["teak"])
    # Heavy moulded dark teak archway casing (both sides!) + knee braces framing the 8.0W x 9.5H opening
    ay0, ay1 = ARCH_Y - ARCH_W * 0.5, ARCH_Y + ARCH_W * 0.5  # -6.0 .. +2.0
    for ay in (ay0 - 0.22, ay1 + 0.22):
        add_box(bm_l, MX0 - ht - 0.16, MX0 + ht + 0.16, ay - 0.24, ay + 0.24, DECK_Z + 0.01, DECK_Z + ARCH_H - 0.04, mi["teak"])
    add_box(bm_l, MX0 - ht - 0.18, MX0 + ht + 0.18, ay0 - 0.52, ay1 + 0.52, DECK_Z + ARCH_H - 0.02, DECK_Z + ARCH_H + 0.56, mi["teak"])
    # Diagonal archway corner skoor braces (decorative, high above player heads!)
    add_beam(bm_l, (MX0, ay0 + 0.06, DECK_Z + ARCH_H - 1.55), (MX0, ay0 + 1.55, DECK_Z + ARCH_H - 0.08), 0.36, 0.30, mi["teak"])
    add_beam(bm_l, (MX0, ay1 - 0.06, DECK_Z + ARCH_H - 1.55), (MX0, ay1 - 1.55, DECK_Z + ARCH_H - 0.08), 0.36, 0.30, mi["teak"])
    # Top wall plate trim beam (cleanly between corner pilasters!)
    add_box(bm_l, MX0 - ht - 0.18, MX0 - ht - 0.02, MY0 + 0.70, MY1 - 0.70, MAIN_WALL_TOP - 0.58, MAIN_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_l, MX0 + ht + 0.02, MX0 + ht + 0.24, MY0 + 0.70, MY1 - 0.70, MAIN_WALL_TOP - 0.60, MAIN_WALL_TOP - 0.01, mi["teak"])
    wall_left = finalize_mesh("d03_wall_left", bm_l, mats)

    # --- 4. Main Right (East) Wall (X = +21.0, Y: -16.34..+16.34) with EXACT 5.10x8.25 Loading Door ---
    bm_r = bmesh.new()
    r_ops = [(EAST_DOOR_Y, DOOR_W, DECK_Z, DECK_Z + DOOR_H)]
    for (ax, c, s0, s1, z0, z1) in MAIN_VENTS:
        if ax == "X" and abs(c - MX1) < 0.1:
            r_ops.append(((s0 + s1) * 0.5, s1 - s0, z0, z1))
    for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS:
        if ax == "X" and abs(coord - MX1) < 0.1:
            r_ops.append((c, w, z0, z1))
    add_banded_wall(bm_r, "X", MX1, EXT_T, MY0 + 0.66, MY1 - 0.66, DECK_Z, MAIN_DADO_Z, MAIN_PLASTER_Z, MAIN_WALL_TOP, r_ops, mi)
    for py in (MY0, MY1):
        add_box(bm_r, MX1 - ht - 0.18, MX1 + ht + 0.18, py - ht - 0.18, py + ht + 0.18, DECK_Z - 0.01, MAIN_WALL_TOP + 0.01, mi["teak"])
    # Vertical bay framing posts (kept well clear of East door architrave; stop cleanly below top wall plate!)
    for py in (-12.5, EAST_DOOR_Y - 3.60, EAST_DOOR_Y + 3.60, 12.6):
        add_box(bm_r, MX1 + ht + 0.02, MX1 + ht + 0.16, py - 0.24, py + 0.24, DECK_Z + 0.01, MAIN_WALL_TOP - 0.60, mi["teak"])
    # Proud horizontal blandar belt segmented cleanly BETWEEN posts, door & window!
    for (by0, by1) in [(MY0 + 0.70, -12.76), (-12.24, EAST_DOOR_Y - 3.86), (EAST_DOOR_Y + 3.86, 6.80), (12.86, MY1 - 0.70)]:
        add_box(bm_r, MX1 + ht + 0.02, MX1 + ht + 0.14, by0, by1, MAIN_PLASTER_Z - 0.22, MAIN_PLASTER_Z + 0.16, mi["teak"])
    add_box(bm_r, MX1 + ht + 0.02, MX1 + ht + 0.18, MY0 + 0.70, MY1 - 0.70, MAIN_WALL_TOP - 0.58, MAIN_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_r, MX1 - ht - 0.24, MX1 - ht - 0.02, MY0 + 0.70, MY1 - 0.70, MAIN_WALL_TOP - 0.60, MAIN_WALL_TOP - 0.01, mi["teak"])
    wall_right = finalize_mesh("d03_wall_right", bm_r, mats)

    # --- 5. West Wing Walls (Ruang Timbang: South, West, North — abuts flush to Main Hall X = -21.54!) ---
    bm_w = bmesh.new()
    wx_join = MX0 - ht - 0.04  # -21.54 (stops cleanly outside Main Hall West wall -> zero overlap!)
    # South wall (Y = -12.0)
    ws_ops = [((s0 + s1) * 0.5, s1 - s0, z0, z1) for (ax, c, s0, s1, z0, z1) in WING_VENTS if ax == "Y" and abs(c - WY0) < 0.1]
    ws_ops += [(c, w, z0, z1) for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS if ax == "Y" and abs(coord - WY0) < 0.1]
    add_banded_wall(bm_w, "Y", WY0, EXT_T, WX0 + 0.64, wx_join, DECK_Z, WING_DADO_Z, WING_PLASTER_Z, WING_WALL_TOP, ws_ops, mi)
    # North wall (Y = +8.0)
    wn_ops = [((s0 + s1) * 0.5, s1 - s0, z0, z1) for (ax, c, s0, s1, z0, z1) in WING_VENTS if ax == "Y" and abs(c - WY1) < 0.1]
    wn_ops += [(c, w, z0, z1) for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS if ax == "Y" and abs(coord - WY1) < 0.1]
    add_banded_wall(bm_w, "Y", WY1, EXT_T, WX0 + 0.64, wx_join, DECK_Z, WING_DADO_Z, WING_PLASTER_Z, WING_WALL_TOP, wn_ops, mi)
    # West outer wall (X = -39.0)
    ww_ops = [((s0 + s1) * 0.5, s1 - s0, z0, z1) for (ax, c, s0, s1, z0, z1) in WING_VENTS if ax == "X" and abs(c - WX0) < 0.1]
    ww_ops += [(c, w, z0, z1) for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS if ax == "X" and abs(coord - WX0) < 0.1]
    add_banded_wall(bm_w, "X", WX0, EXT_T, WY0 + 0.64, WY1 - 0.64, DECK_Z, WING_DADO_Z, WING_PLASTER_Z, WING_WALL_TOP, ww_ops, mi)
    # Wing outer corner teak pilasters (taller ±0.02 vs walls -> zero corner Z-fighting!)
    for py in (WY0, WY1):
        add_box(bm_w, WX0 - ht - 0.16, WX0 + ht + 0.16, py - ht - 0.16, py + ht + 0.16, DECK_Z - 0.01, WING_WALL_TOP + 0.01, mi["teak"])
    # Belt trims (skipping pilasters & windows)
    for (bx0, bx1) in [(WX0 + 0.68, -32.75), (-27.25, wx_join - 0.02)]:
        add_box(bm_w, bx0, bx1, WY0 - ht - 0.14, WY0 - ht - 0.02, WING_PLASTER_Z - 0.20, WING_PLASTER_Z + 0.14, mi["teak"])
        add_box(bm_w, bx0, bx1, WY1 + ht + 0.02, WY1 + ht + 0.14, WING_PLASTER_Z - 0.20, WING_PLASTER_Z + 0.14, mi["teak"])
    for (by0, by1) in [(WY0 + 0.68, -4.75), (0.75, WY1 - 0.68)]:
        add_box(bm_w, WX0 - ht - 0.14, WX0 - ht - 0.02, by0, by1, WING_PLASTER_Z - 0.20, WING_PLASTER_Z + 0.14, mi["teak"])
    # Wing top plate beams
    add_box(bm_w, WX0 + 0.68, wx_join - 0.02, WY0 - ht - 0.14, WY0 - ht - 0.02, WING_WALL_TOP - 0.48, WING_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_w, WX0 + 0.68, wx_join - 0.02, WY1 + ht + 0.02, WY1 + ht + 0.14, WING_WALL_TOP - 0.48, WING_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_w, WX0 - ht - 0.14, WX0 - ht - 0.02, WY0 + 0.68, WY1 - 0.68, WING_WALL_TOP - 0.48, WING_WALL_TOP - 0.01, mi["teak"])
    wing_walls = finalize_mesh("d03_wing_walls", bm_w, mats)

    return [wall_front, wall_back, wall_left, wall_right, wing_walls]


def build_int_platform_racks(mats, mi):
    """Built-in authentic rice barn interior carpentry (leaves >=18 stud wide open center floor!):
      1. Main Hall Back-East: Raised Wooden Pallet Platform (panggung karung gabah) for keeping sacks dry
      2. Main Hall Back-West: Built-in Timber Corner Grain Bin (kotak kayu gabah)
      3. West Wing (Ruang Timbang): 3-Tier Timber Shelf Rack + Low Timber Weighing Bench"""
    bm = bmesh.new()

    # 1. Panggung Karung Gabah (Main Hall Back-East: X: +2.0..+20.2, Y: +7.0..+16.2, top Z = 2.94)
    px0, px1, py0, py1 = 2.0, 20.2, 7.0, 16.2
    # Stout floor sleepers (balok ganjal) keeping planks raised off damp concrete
    for sx in (2.5, 6.8, 11.1, 15.4, 19.6):
        add_box(bm, sx - 0.30, sx + 0.30, py0 + 0.12, py1 - 0.12, DECK_Z + 0.02, DECK_Z + 0.62, mi["teak"])
    # Individual thick pallet planks running along X with clean 0.12 stud ventilation gaps!
    n_planks = 8
    pw = (py1 - py0) / n_planks
    for i in range(n_planks):
        ya = py0 + i * pw + 0.06
        yb = py0 + (i + 1) * pw - 0.06
        add_box(bm, px0, px1, ya, yb, DECK_Z + 0.63, DECK_Z + 0.94, mi["warm_wood"])
    # Low front toe-kick edge trim
    add_box(bm, px0, px1, py0 - 0.16, py0 - 0.02, DECK_Z + 0.56, DECK_Z + 1.00, mi["teak"])

    # 2. Kotak Kayu Gabah (Main Hall Back-West Corner: X: -20.2..-8.5, Y: +7.5..+16.2, open-topped grain bin)
    gx0, gx1, gy0, gy1 = -20.2, -8.5, 7.5, 16.2
    gz_front, gz_back = DECK_Z + 2.85, DECK_Z + 3.60  # Front slightly lower for easy peeking/scooping!
    # Floor bed
    add_box(bm, gx0 + 0.10, gx1 - 0.10, gy0 + 0.10, gy1 - 0.10, DECK_Z + 0.02, DECK_Z + 0.36, mi["warm_wood"])
    # Stout corner & mid posts
    for cx in (gx0 + 0.22, (gx0 + gx1) * 0.5, gx1 - 0.22):
        add_box(bm, cx - 0.22, cx + 0.22, gy0, gy0 + 0.44, DECK_Z + 0.02, gz_front + 0.12, mi["teak"])
    for cx in (gx0 + 0.22, gx1 - 0.22):
        add_box(bm, cx - 0.22, cx + 0.22, gy1 - 0.44, gy1, DECK_Z + 0.02, gz_back + 0.12, mi["teak"])
    # Front horizontal bin boards (3 stacked beveled-gap boards)
    for k in range(3):
        za = DECK_Z + 0.38 + k * 0.80
        zb = za + 0.72
        add_box(bm, gx0 + 0.46, (gx0 + gx1) * 0.5 - 0.24, gy0 + 0.10, gy0 + 0.34, za, zb, mi["warm_wood"])
        add_box(bm, (gx0 + gx1) * 0.5 + 0.24, gx1 - 0.46, gy0 + 0.10, gy0 + 0.34, za, zb, mi["warm_wood"])
    # East side bin boards
    for k in range(3):
        za = DECK_Z + 0.38 + k * 0.80
        zb = za + 0.72
        add_box(bm, gx1 - 0.34, gx1 - 0.10, gy0 + 0.46, gy1 - 0.46, za, zb, mi["warm_wood"])
    # Back side higher boards (offset clear of north wall X=-20.2..-8.5, Y=16.2 vs MY1-0.5=16.5)
    for k in range(4):
        za = DECK_Z + 0.38 + k * 0.78
        zb = za + 0.70
        add_box(bm, gx0 + 0.46, gx1 - 0.46, gy1 - 0.34, gy1 - 0.10, za, zb, mi["warm_wood"])
    # Top cap rails around bin mouth
    add_box(bm, gx0, gx1, gy0 - 0.06, gy0 + 0.50, gz_front + 0.13, gz_front + 0.32, mi["teak"])
    add_box(bm, gx1 - 0.50, gx1 + 0.06, gy0 + 0.52, gy1 - 0.52, gz_front + 0.13, gz_front + 0.32, mi["teak"])
    # Internal center divider board (separating Gabah Kering / Gabah Basah!)
    add_box(bm, (gx0 + gx1) * 0.5 - 0.12, (gx0 + gx1) * 0.5 + 0.12, gy0 + 0.46, gy1 - 0.36, DECK_Z + 0.37, gz_front - 0.10, mi["siding"])

    # 3. West Wing Twin 3-Tier Timber Shelf Racks flanking North Window (-32.50..-27.50) — ZERO window overlap!
    ry0, ry1 = 5.40, 7.36
    for (rx0, rx1) in [(-38.05, -33.10), (-26.90, -21.95)]:
        posts_x = (rx0 + 0.18, rx1 - 0.18)
        for sx in posts_x:
            add_box(bm, sx - 0.16, sx + 0.16, ry0, ry0 + 0.32, DECK_Z + 0.02, 9.60, mi["teak"])
            add_box(bm, sx - 0.16, sx + 0.16, ry1 - 0.32, ry1, DECK_Z + 0.02, 9.60, mi["teak"])
        for sz in (3.70, 6.10, 8.50):
            # Inset shelf plank Y by ±0.03 relative to posts -> zero coplanar face overlap!
            add_box(bm, rx0, rx1, ry0 + 0.03, ry1 - 0.03, sz, sz + 0.24, mi["warm_wood"])
            for sx in posts_x:
                add_beam(bm, (sx, ry1 - 0.22, sz - 0.90), (sx, ry0 + 0.26, sz - 0.02), 0.16, 0.18, mi["teak"])

    # 4. West Wing Low Timber Weighing Counter / Bench (South-West corner: X: -38.0..-30.5, Y: -11.35..-8.35)
    bx0, bx1, by0, by1 = -38.0, -30.5, -11.35, -8.35
    add_box(bm, bx0, bx1, by0, by1, DECK_Z + 2.38, DECK_Z + 2.72, mi["warm_wood"])
    for lx in (bx0 + 0.45, bx1 - 0.45):
        for ly in (by0 + 0.45, by1 - 0.45):
            add_box(bm, lx - 0.22, lx + 0.22, ly - 0.22, ly + 0.22, DECK_Z + 0.02, DECK_Z + 2.37, mi["teak"])
        add_box(bm, lx - 0.16, lx + 0.16, by0 + 0.68, by1 - 0.68, DECK_Z + 0.72, DECK_Z + 0.98, mi["teak"])
    add_box(bm, bx0 + 0.68, bx1 - 0.68, (by0 + by1) * 0.5 - 0.16, (by0 + by1) * 0.5 + 0.16, DECK_Z + 0.72, DECK_Z + 0.98, mi["teak"])

    return finalize_mesh("d03_int_platform_racks", bm, mats)


def build_roof_trusses(mats, mi):
    """Heavy exposed Javanese timber soko wall-pilasters + kuda-kuda roof trusses + ridge beam (molo)
    + purlins (gording) + interior slatted wooden plafon lining safely BELOW roof planes!
    ZERO freestanding center pillars blocking 4-player co-op movement!"""
    bm = bmesh.new()

    # 1. Main Hall engaged interior perimeter soko posts (hugging walls cleanly, clear of top plate!)
    for px in (-12.5, -6.0, 6.0, 12.5):
        add_box(bm, px - 0.34, px + 0.34, MY0 + 0.54, MY0 + 1.06, DECK_Z + 0.02, MAIN_WALL_TOP - 0.64, mi["teak"])
        add_box(bm, px - 0.34, px + 0.34, MY1 - 1.06, MY1 - 0.54, DECK_Z + 0.02, MAIN_WALL_TOP - 0.64, mi["teak"])
    # Engaged interior posts framing corners of Main Hall
    for px in (MX0 + 0.78, MX1 - 0.78):
        for py in (MY0 + 0.78, MY1 - 0.78):
            add_box(bm, px - 0.30, px + 0.30, py - 0.30, py + 0.30, DECK_Z + 0.02, MAIN_WALL_TOP - 0.64, mi["teak"])

    # 2. Four Main Hall Kuda-Kuda Timber Trusses (at X = -12.5, -6.0, +6.0, +12.5)
    # Clamp EVERY member strictly >= 0.45 studs below main_roof_z(x, y) - M_ROOF_THICK (ZERO roof poke!)
    z_tie0, z_tie1 = MAIN_WALL_TOP - 0.50, MAIN_WALL_TOP + 0.25  # 16.00 .. 16.75
    for tx in (-12.5, -6.0, 6.0, 12.5):
        z_peak_safe = main_roof_z(tx, 0.0) - M_ROOF_THICK - 0.62
        y_span = 16.30
        z_eave_s = min(z_tie1 + 0.20, main_roof_z(tx, -y_span) - M_ROOF_THICK - 0.55)
        # Main horizontal tie-beam (blandar tarik, thickness 0.68)
        add_box(bm, tx - 0.34, tx + 0.34, -y_span, y_span, z_tie0, z_tie1, mi["teak"])
        # Central king post (ander, thickness 0.52 -> stepped inside tie-beam for zero coplanar overlap!)
        if z_peak_safe > z_tie1 + 1.0:
            add_box(bm, tx - 0.26, tx + 0.26, -0.28, 0.28, z_tie1 + 0.02, z_peak_safe, mi["teak"])
            # Principal rafters (kaki kuda-kuda, thickness 0.40)
            add_beam(bm, (tx, -y_span + 0.30, z_eave_s), (tx, -0.28, z_peak_safe - 0.20), 0.40, 0.46, mi["teak"])
            add_beam(bm, (tx,  y_span - 0.30, z_eave_s), (tx,  0.28, z_peak_safe - 0.20), 0.40, 0.46, mi["teak"])
            # Diagonal queen struts (skoor kuda-kuda, thickness 0.26)
            mid_y = y_span * 0.44
            mid_z = z_eave_s + (z_peak_safe - 0.20 - z_eave_s) * 0.56 - 0.22
            add_beam(bm, (tx, -0.30, z_tie1 + 0.35), (tx, -mid_y, mid_z), 0.26, 0.30, mi["teak"])
            add_beam(bm, (tx,  0.30, z_tie1 + 0.35), (tx,  mid_y, mid_z), 0.26, 0.30, mi["teak"])
            # Short collar beam midway up (thickness 0.32 -> stepped cleanly!)
            cy_c = y_span * 0.40
            if mid_z > z_tie1 + 2.2:
                add_box(bm, tx - 0.16, tx + 0.16, -cy_c, cy_c, mid_z - 0.34, mid_z + 0.04, mi["teak"])

    # Heavy central ridge beam (molo) spanning the 2 middle trusses (clamped safely below roof ridge!)
    z_molo = M_RIDGE_Z - M_ROOF_THICK - 0.62
    add_box(bm, -5.72, 5.72, -0.32, 0.32, z_molo - 0.60, z_molo, mi["teak"])

    # Longitudinal purlins (gording) supporting sloped roof underside
    # Exact hip-slope X clamp: M_RX1 + t * (M_EX1 - M_RX1) - margin (ZERO poke past East/West hip slopes!)
    for py_abs in (6.2, 12.2):
        y_out = py_abs + 0.24
        zp = main_roof_z(0.0, y_out) - M_ROOF_THICK - 0.56
        t_req = (M_RIDGE_Z - (zp + M_ROOF_THICK + 0.52)) / (M_RIDGE_Z - M_EAVE_Z)
        half_x = max(2.0, M_RX1 + t_req * (M_EX1 - M_RX1) - 0.90)
        for sgn in (-1, 1):
            add_box(bm, -half_x, half_x, sgn * py_abs - 0.22, sgn * py_abs + 0.22, zp - 0.42, zp, mi["teak"])

    # Upper interior jack rafters lining Main Hall underside (clamped cleanly inside each hip triangle/trapezoid!)
    # Front/Back trapezoid rafters stop cleanly short of diagonal hip lines
    slope_ratio_y_over_x = (M_EY1 - M_RY) / (M_EX1 - M_RX1)
    for rx in range(-18, 20, 4):
        y_hip = max(0.0, (abs(rx) - M_RX1) * slope_ratio_y_over_x)
        y_start = max(1.0, y_hip + 1.0)
        y_end = 16.20
        if y_end > y_start + 0.8:
            for sgn in (-1, 1):
                z_top_r = main_roof_z(rx, sgn * y_start) - M_ROOF_THICK - 0.52
                z_bot_r = main_roof_z(rx, sgn * y_end) - M_ROOF_THICK - 0.52
                if z_top_r > z_bot_r + 0.2:
                    add_beam(bm, (rx, sgn * y_end, z_bot_r), (rx, sgn * y_start, z_top_r), 0.20, 0.24, mi["warm_wood"])
    # Matching East/West hip triangle jack rafters for balanced vaulted interior
    slope_ratio_x_over_y = (M_EX1 - M_RX1) / (M_EY1 - M_RY)
    for ry in (-12, -8, -4, 0, 4, 8, 12):
        x_hip = M_RX1 + abs(ry) * slope_ratio_x_over_y
        x_start = x_hip + 1.0
        x_end = 20.10
        if x_end > x_start + 0.8:
            for sgn in (-1, 1):
                z_top_r = main_roof_z(sgn * x_start, ry) - M_ROOF_THICK - 0.52
                z_bot_r = main_roof_z(sgn * x_end, ry) - M_ROOF_THICK - 0.52
                if z_top_r > z_bot_r + 0.2:
                    add_beam(bm, (sgn * x_end, ry, z_bot_r), (sgn * x_start, ry, z_top_r), 0.20, 0.24, mi["warm_wood"])

    # 3. West Wing exposed overhead tie-beams & rafters (Ruang Timbang — cleanly above vents & below roof!)
    wz_tie0, wz_tie1 = WING_WALL_TOP - 0.72, WING_WALL_TOP - 0.24  # 12.28 .. 12.76
    for tx in (-34.5, -29.5, -24.5):
        add_box(bm, tx - 0.26, tx + 0.26, WY0 + 0.54, WY1 - 0.54, wz_tie0, wz_tie1, mi["teak"])
        wz_pk = wing_roof_z(tx, W_RY) - W_ROOF_THICK - 0.44
        if wz_pk > wz_tie1 + 0.8:
            add_box(bm, tx - 0.20, tx + 0.20, W_RY - 0.20, W_RY + 0.20, wz_tie1 + 0.02, wz_pk, mi["teak"])
            add_beam(bm, (tx, WY0 + 0.85, wz_tie1 + 0.04), (tx, W_RY - 0.22, wz_pk - 0.14), 0.22, 0.28, mi["teak"])
            add_beam(bm, (tx, WY1 - 0.85, wz_tie1 + 0.04), (tx, W_RY + 0.22, wz_pk - 0.14), 0.22, 0.28, mi["teak"])

    return finalize_mesh("d03_roof_trusses", bm, mats)


def build_roof_main(mats, mi):
    """Authentic 4-slope Javanese Limasan terracotta clay roof + lower porch skirt roof:
      - Mitered hip triangles & trapezoids (ZERO overlapping coplanar slopes!)
      - Stepped 3D genteng tile courses, chamfered kerpus ridge & hip caps
      - Exposed usuk rafter tails, dark teak fascia (lisplang)
      - Solid dark timber eaves frieze box closing wall-top (16.50) to roof underside (~18.70) so ZERO sky leaks!"""
    bm = bmesh.new()

    # 1. Exact 4-slope Limasan Main Roof Plates (zero coplanar intersections!)
    # Front (-Y) trapezoid
    add_quad_slab(
        bm,
        (M_EX0, M_EY0, M_EAVE_Z),
        (M_EX1, M_EY0, M_EAVE_Z),
        (M_RX1, M_RY,  M_RIDGE_Z),
        (M_RX0, M_RY,  M_RIDGE_Z),
        M_ROOF_THICK, mi["genteng"],
    )
    # Back (+Y) trapezoid
    add_quad_slab(
        bm,
        (M_EX1, M_EY1, M_EAVE_Z),
        (M_EX0, M_EY1, M_EAVE_Z),
        (M_RX0, M_RY,  M_RIDGE_Z),
        (M_RX1, M_RY,  M_RIDGE_Z),
        M_ROOF_THICK, mi["genteng"],
    )
    # West (-X) hip triangle
    add_tri_slab(
        bm,
        (M_EX0, M_EY1, M_EAVE_Z),
        (M_EX0, M_EY0, M_EAVE_Z),
        (M_RX0, M_RY,  M_RIDGE_Z),
        M_ROOF_THICK, mi["genteng"],
    )
    # East (+X) hip triangle
    add_tri_slab(
        bm,
        (M_EX1, M_EY0, M_EAVE_Z),
        (M_EX1, M_EY1, M_EAVE_Z),
        (M_RX1, M_RY,  M_RIDGE_Z),
        M_ROOF_THICK, mi["genteng"],
    )

    # 2. Main Ridge Cap (Molo / Kerpus) & 4 Diagonal Hip Caps (genteng_rib avoids horizontal Z mortar stripes!)
    add_box(bm, M_RX0 - 0.35, M_RX1 + 0.35, M_RY - 0.48, M_RY + 0.48, M_RIDGE_Z - 0.16, M_RIDGE_Z + 0.48, mi["genteng_rib"])
    add_box(bm, M_RX0 - 0.46, M_RX1 + 0.46, M_RY - 0.26, M_RY + 0.26, M_RIDGE_Z + 0.49, M_RIDGE_Z + 0.72, mi["genteng_rib"])
    for p_eave, p_ridge in [
        ((M_EX0, M_EY0, M_EAVE_Z + 0.16), (M_RX0, M_RY, M_RIDGE_Z + 0.14)),
        ((M_EX1, M_EY0, M_EAVE_Z + 0.16), (M_RX1, M_RY, M_RIDGE_Z + 0.14)),
        ((M_EX0, M_EY1, M_EAVE_Z + 0.16), (M_RX0, M_RY, M_RIDGE_Z + 0.14)),
        ((M_EX1, M_EY1, M_EAVE_Z + 0.16), (M_RX1, M_RY, M_RIDGE_Z + 0.14)),
    ]:
        add_beam(bm, p_eave, p_ridge, 0.56, 0.48, mi["genteng_rib"])

    # 3. 3D Stepped Horizontal Genteng Tile Courses (genteng_rib -> clean warm terracotta lips, zero dark stripes!)
    n_courses = 10
    for i in range(1, n_courses):
        t = i / float(n_courses)
        cz = M_EAVE_Z + (M_RIDGE_Z - M_EAVE_Z) * t
        cx0 = M_EX0 + (M_RX0 - M_EX0) * t
        cx1 = M_EX1 + (M_RX1 - M_EX1) * t
        cy0 = M_EY0 + (M_RY - M_EY0) * t
        cy1 = M_EY1 + (M_RY - M_EY1) * t
        # Front & Back ribs (pulled inward from hip beams so zero mess!)
        add_box(bm, cx0 + 0.22, cx1 - 0.22, cy0 - 0.14, cy0 + 0.14, cz - 0.10, cz + 0.14, mi["genteng_rib"])
        add_box(bm, cx0 + 0.22, cx1 - 0.22, cy1 - 0.14, cy1 + 0.14, cz - 0.10, cz + 0.14, mi["genteng_rib"])
        # West & East hip ribs
        add_box(bm, cx0 - 0.14, cx0 + 0.14, cy0 + 0.22, cy1 - 0.22, cz - 0.10, cz + 0.14, mi["genteng_rib"])
        add_box(bm, cx1 - 0.14, cx1 + 0.14, cy0 + 0.22, cy1 - 0.22, cz - 0.10, cz + 0.14, mi["genteng_rib"])

    # 4. Dark Teak Fascia Boards (Lisplang) around Main Eaves (soffit down to 17.15 > Wing cap 16.92!)
    f_z0, f_z1 = M_EAVE_Z - 0.65, M_EAVE_Z + 0.04
    add_box(bm, M_EX0 - 0.14, M_EX1 + 0.14, M_EY0 - 0.16, M_EY0 + 0.12, f_z0, f_z1, mi["teak"])
    add_box(bm, M_EX0 - 0.14, M_EX1 + 0.14, M_EY1 - 0.12, M_EY1 + 0.16, f_z0, f_z1, mi["teak"])
    add_box(bm, M_EX0 - 0.16, M_EX0 + 0.12, M_EY0 + 0.13, M_EY1 - 0.13, f_z0, f_z1, mi["teak"])
    add_box(bm, M_EX1 - 0.12, M_EX1 + 0.16, M_EY0 + 0.13, M_EY1 - 0.13, f_z0, f_z1, mi["teak"])

    # Exposed Usuk Rafter Tails under all 4 Main Eaves!
    for ux in range(-21, 22, 3):
        add_beam(bm, (ux, M_EY0 + 0.14, M_EAVE_Z - 0.48), (ux, MY0 - 0.48, M_EAVE_Z + 0.85), 0.20, 0.26, mi["teak"])
        add_beam(bm, (ux, M_EY1 - 0.14, M_EAVE_Z - 0.48), (ux, MY1 + 0.48, M_EAVE_Z + 0.85), 0.20, 0.26, mi["teak"])
    for uy in range(-16, 17, 3):
        add_beam(bm, (M_EX0 + 0.14, uy, M_EAVE_Z - 0.48), (MX0 - 0.48, uy, M_EAVE_Z + 0.96), 0.20, 0.26, mi["teak"])
        add_beam(bm, (M_EX1 - 0.14, uy, M_EAVE_Z - 0.48), (MX1 + 0.48, uy, M_EAVE_Z + 0.96), 0.20, 0.26, mi["teak"])

    # 5. Upper Eaves Frieze Enclosure (bridges MAIN_WALL_TOP=16.50 up to roof underside 18.60 -> ZERO sky gap!)
    add_box(bm, MX0 - 0.48, MX1 + 0.48, MY0 - 0.48, MY0 + 0.48, MAIN_WALL_TOP + 0.01, 18.55, mi["siding"])
    add_box(bm, MX0 - 0.48, MX1 + 0.48, MY1 - 0.48, MY1 + 0.48, MAIN_WALL_TOP + 0.01, 18.55, mi["siding"])
    add_box(bm, MX0 - 0.48, MX0 + 0.48, MY0 + 0.49, MY1 - 0.49, MAIN_WALL_TOP + 0.01, 18.55, mi["siding"])
    add_box(bm, MX1 - 0.48, MX1 + 0.48, MY0 + 0.49, MY1 - 0.49, MAIN_WALL_TOP + 0.01, 18.55, mi["siding"])

    # 6. Lower Covered Porch Terracotta Skirt Roof (steps cleanly below Main vent band!)
    p_x0, p_x1 = PX0 - 1.50, PX1 + 1.50  # -19.5 .. +19.5
    add_sloped_slab_y(bm, p_x0, p_x1, P_Y_BOT, P_Z_BOT, P_Y_TOP, P_Z_TOP, P_ROOF_THICK, mi["genteng"])
    # Stepped tile courses on porch skirt
    for i in range(1, 5):
        t = i / 5.0
        py = P_Y_BOT + (P_Y_TOP - P_Y_BOT) * t
        pz = P_Z_BOT + (P_Z_TOP - P_Z_BOT) * t
        add_box(bm, p_x0 + 0.08, p_x1 - 0.08, py - 0.12, py + 0.12, pz - 0.08, pz + 0.12, mi["genteng_rib"])
    # Porch fascia (lisplang) + side bargeboards (inset slightly -> zero coplanar overlap!) + flashing ledger on front wall
    add_box(bm, p_x0 - 0.14, p_x1 + 0.14, P_Y_BOT - 0.18, P_Y_BOT + 0.08, P_Z_BOT - 0.50, P_Z_BOT + 0.04, mi["teak"])
    for sx in (p_x0 + 0.14, p_x1 - 0.14):
        add_beam(bm, (sx, P_Y_BOT + 0.12, P_Z_BOT - 0.14), (sx, P_Y_TOP - 0.18, P_Z_TOP - 0.16), 0.22, 0.38, mi["teak"])
    add_box(bm, p_x0 - 0.08, p_x1 + 0.08, P_Y_TOP - 0.16, P_Y_TOP - 0.02, P_Z_TOP - 0.02, P_Z_TOP + 0.28, mi["teak"])
    # Porch exposed usuk rafter tails
    for ux in range(-18, 19, 3):
        add_beam(bm, (ux, P_Y_BOT + 0.12, P_Z_BOT - 0.34), (ux, P_Y_TOP - 0.18, P_Z_TOP - 0.38), 0.18, 0.22, mi["teak"])

    return finalize_mesh("d03_roof_main", bm, mats)


def build_roof_wing(mats, mi):
    """West Wing 3-slope hipped Limasan terracotta roof (flush at X = -21.52, ZERO poke into Main Hall!)."""
    bm = bmesh.new()

    # South (-Y) trapezoid
    add_quad_slab(
        bm,
        (W_EX0, W_EY0, W_EAVE_Z),
        (W_EX1, W_EY0, W_EAVE_Z),
        (W_RX1, W_RY,  W_RIDGE_Z),
        (W_RX0, W_RY,  W_RIDGE_Z),
        W_ROOF_THICK, mi["genteng"],
    )
    # North (+Y) trapezoid
    add_quad_slab(
        bm,
        (W_EX1, W_EY1, W_EAVE_Z),
        (W_EX0, W_EY1, W_EAVE_Z),
        (W_RX0, W_RY,  W_RIDGE_Z),
        (W_RX1, W_RY,  W_RIDGE_Z),
        W_ROOF_THICK, mi["genteng"],
    )
    # West (-X) hip triangle
    add_tri_slab(
        bm,
        (W_EX0, W_EY1, W_EAVE_Z),
        (W_EX0, W_EY0, W_EAVE_Z),
        (W_RX0, W_RY,  W_RIDGE_Z),
        W_ROOF_THICK, mi["genteng"],
    )

    # Ridge cap (stops cleanly at W_EX1 = -21.56, cap top 16.92 < Main fascia 17.15!)
    add_box(bm, W_RX0 - 0.25, W_EX1 - 0.02, W_RY - 0.40, W_RY + 0.40, W_RIDGE_Z - 0.14, W_RIDGE_Z + 0.32, mi["genteng_rib"])
    # 2 West hip caps
    for p_eave in ((W_EX0, W_EY0, W_EAVE_Z + 0.14), (W_EX0, W_EY1, W_EAVE_Z + 0.14)):
        add_beam(bm, p_eave, (W_RX0, W_RY, W_RIDGE_Z + 0.10), 0.46, 0.40, mi["genteng_rib"])
    # Stepped 3D tile ribs
    for i in range(1, 6):
        t = i / 6.0
        cz = W_EAVE_Z + (W_RIDGE_Z - W_EAVE_Z) * t
        cx0 = W_EX0 + (W_RX0 - W_EX0) * t
        cy0 = W_EY0 + (W_RY - W_EY0) * t
        cy1 = W_EY1 + (W_RY - W_EY1) * t
        add_box(bm, cx0 + 0.20, W_EX1 - 0.06, cy0 - 0.12, cy0 + 0.12, cz - 0.08, cz + 0.12, mi["genteng_rib"])
        add_box(bm, cx0 + 0.20, W_EX1 - 0.06, cy1 - 0.12, cy1 + 0.12, cz - 0.08, cz + 0.12, mi["genteng_rib"])
        add_box(bm, cx0 - 0.12, cx0 + 0.12, cy0 + 0.20, cy1 - 0.20, cz - 0.08, cz + 0.12, mi["genteng_rib"])

    # Dark teak fascia (lisplang) around 3 outer edges
    wf0, wf1 = W_EAVE_Z - 0.55, W_EAVE_Z + 0.04
    add_box(bm, W_EX0 - 0.14, W_EX1 - 0.02, W_EY0 - 0.14, W_EY0 + 0.10, wf0, wf1, mi["teak"])
    add_box(bm, W_EX0 - 0.14, W_EX1 - 0.02, W_EY1 - 0.10, W_EY1 + 0.14, wf0, wf1, mi["teak"])
    add_box(bm, W_EX0 - 0.14, W_EX0 + 0.10, W_EY0 + 0.12, W_EY1 - 0.12, wf0, wf1, mi["teak"])
    # Wall ledger flashing strip against Main Hall west wall
    add_box(bm, W_EX1 - 0.18, W_EX1 - 0.02, WY0 - 0.5, WY1 + 0.5, W_EAVE_Z + 0.30, W_EAVE_Z + 0.58, mi["teak"])
    # Exposed usuk rafter tails under wing eaves
    for ux in range(-38, -22, 3):
        add_beam(bm, (ux, W_EY0 + 0.12, W_EAVE_Z - 0.38), (ux, WY0 - 0.45, W_EAVE_Z + 0.25), 0.18, 0.22, mi["teak"])
        add_beam(bm, (ux, W_EY1 - 0.12, W_EAVE_Z - 0.38), (ux, WY1 + 0.45, W_EAVE_Z + 0.25), 0.18, 0.22, mi["teak"])
    for uy in range(-11, 8, 3):
        add_beam(bm, (W_EX0 + 0.12, uy, W_EAVE_Z - 0.38), (WX0 - 0.45, uy, W_EAVE_Z + 0.30), 0.18, 0.22, mi["teak"])

    # Slight wing wall-top collar seal (13.00..13.16) — zero daylight slits!
    add_box(bm, WX0 - 0.46, W_EX1 - 0.02, WY0 - 0.46, WY0 + 0.46, WING_WALL_TOP + 0.01, WING_WALL_TOP + 0.16, mi["teak"])
    add_box(bm, WX0 - 0.46, W_EX1 - 0.02, WY1 - 0.46, WY1 + 0.46, WING_WALL_TOP + 0.01, WING_WALL_TOP + 0.16, mi["teak"])
    add_box(bm, WX0 - 0.46, WX0 + 0.46, WY0 + 0.48, WY1 - 0.48, WING_WALL_TOP + 0.01, WING_WALL_TOP + 0.16, mi["teak"])

    return finalize_mesh("d03_roof_wing", bm, mats)


def build_vent_slats_windows(mats, mi):
    """True 3D tilted louvered krepyak ventilation slats (light slices right through!) +
    timber-barred rustic barn windows with open weathered wooden shutters."""
    bm = bmesh.new()
    ht = EXT_T * 0.5 + 0.12  # 0.62

    # 1. Krepyak Louvered Ventilation Bands (Main Hall + West Wing)
    for (axis, coord, s0, s1, z0, z1) in MAIN_VENTS + WING_VENTS:
        # Outer teak frame enclosing the vent opening cleanly (jambs inset ±0.03 vs sill/header -> zero Z-fighting!)
        ft = 0.14
        if axis == "Y":
            add_box(bm, s0, s0 + ft, coord - ht + 0.03, coord + ht - 0.03, z0 + ft, z1 - ft, mi["teak"])
            add_box(bm, s1 - ft, s1, coord - ht + 0.03, coord + ht - 0.03, z0 + ft, z1 - ft, mi["teak"])
            add_box(bm, s0 - 0.08, s1 + 0.08, coord - ht - 0.04, coord + ht + 0.04, z0 - 0.06, z0 + ft, mi["teak"])
            add_box(bm, s0 - 0.08, s1 + 0.08, coord - ht - 0.04, coord + ht + 0.04, z1 - ft, z1 + 0.06, mi["teak"])
            # Vertical mid-stiles for wide spans
            span = s1 - s0
            if span > 6.0:
                for k in (1, 2):
                    xm = s0 + span * (k / 3.0)
                    add_box(bm, xm - 0.09, xm + 0.09, coord - 0.34, coord + 0.34, z0 + ft + 0.01, z1 - ft - 0.01, mi["teak"])
        else:
            add_box(bm, coord - ht + 0.03, coord + ht - 0.03, s0, s0 + ft, z0 + ft, z1 - ft, mi["teak"])
            add_box(bm, coord - ht + 0.03, coord + ht - 0.03, s1 - ft, s1, z0 + ft, z1 - ft, mi["teak"])
            add_box(bm, coord - ht - 0.04, coord + ht + 0.04, s0 - 0.08, s1 + 0.08, z0 - 0.06, z0 + ft, mi["teak"])
            add_box(bm, coord - ht - 0.04, coord + ht + 0.04, s0 - 0.08, s1 + 0.08, z1 - ft, z1 + 0.06, mi["teak"])
            span = s1 - s0
            if span > 6.0:
                for k in (1, 2):
                    ym = s0 + span * (k / 3.0)
                    add_box(bm, coord - 0.34, coord + 0.34, ym - 0.09, ym + 0.09, z0 + ft + 0.01, z1 - ft - 0.01, mi["teak"])

        # Tilted wooden krepyak slats (gap lets moon/flashlight beams pass atmospherically!)
        n_slats = 4 if (z1 - z0) > 1.2 else 3
        for k in range(n_slats):
            zc = z0 + ft + (z1 - z0 - 2 * ft) * ((k + 0.5) / n_slats)
            tilt = 32.0 if (coord < 0) else -32.0
            add_slat_tilted(bm, axis, coord, s0 + ft + 0.02, s1 - ft - 0.02, zc, 0.58, 0.09, tilt, mi["warm_wood"])

    # 2. Rustic Timber-Barred Barn Windows + Open Weathered Wooden Shutters
    ft = 0.24
    for (axis, coord, c, w, z0, z1, has_shutters, out_s, _) in WINDOWS:
        a0, a1 = c - w * 0.5, c + w * 0.5

        def _wbox(s0, s1, d0, d1, bz0, bz1, m_idx=mi["teak"]):
            if axis == "Y":
                add_box(bm, s0, s1, coord + d0, coord + d1, bz0, bz1, m_idx)
            else:
                add_box(bm, coord + d0, coord + d1, s0, s1, bz0, bz1, m_idx)

        # Moulded window frame (sill, header, jambs — jambs inset ±0.03 vs sill/header -> zero Z-fighting!)
        _wbox(a0, a0 + ft, -ht + 0.03, ht - 0.03, z0 + ft, z1 - ft)
        _wbox(a1 - ft, a1, -ht + 0.03, ht - 0.03, z0 + ft, z1 - ft)
        _wbox(a0 - 0.20, a1 + 0.20, -ht - 0.12, ht + 0.12, z0 - 0.12, z0 + ft)
        _wbox(a0 - 0.16, a1 + 0.16, -ht - 0.08, ht + 0.08, z1 - ft, z1 + 0.14)

        # Stout vertical wooden security bars (tralis kayu) + center cross rail
        n_bars = 5
        for k in range(1, n_bars):
            bx = a0 + ft + (w - 2 * ft) * (k / n_bars)
            _wbox(bx - 0.09, bx + 0.09, -0.14, 0.14, z0 + ft + 0.01, z1 - ft - 0.01, mi["warm_wood"])
        z_mid = (z0 + z1) * 0.5
        _wbox(a0 + ft + 0.01, a1 - ft - 0.01, -0.22, 0.22, z_mid - 0.09, z_mid + 0.09, mi["teak"])

        # Open hinged wooden shutters flanking left/right outside wall!
        if has_shutters:
            sh_w = (w - 0.20) * 0.48
            sh_d0 = out_s * (ht + 0.04)
            sh_d1 = out_s * (ht + 0.24)
            d_min, d_max = min(sh_d0, sh_d1), max(sh_d0, sh_d1)
            for s0, s1 in [(a0 - sh_w - 0.10, a0 - 0.10), (a1 + 0.10, a1 + sh_w + 0.10)]:
                _wbox(s0, s1, d_min, d_max, z0 + 0.14, z1 - 0.14, mi["siding"])
                # Top/bottom horizontal shutter battens proud outward
                bd0 = out_s * (ht + 0.25)
                bd1 = out_s * (ht + 0.34)
                bd_min, bd_max = min(bd0, bd1), max(bd0, bd1)
                _wbox(s0 + 0.08, s1 - 0.08, bd_min, bd_max, z0 + 0.34, z0 + 0.72, mi["teak"])
                _wbox(s0 + 0.08, s1 - 0.08, bd_min, bd_max, z1 - 0.72, z1 - 0.34, mi["teak"])

    return finalize_mesh("d03_vent_slats_windows", bm, mats)


def build_east_awning(mats, mi):
    """Weathered corrugated tin (seng) rain awning over East Loading Bay (X=+21.52..+27.20, Y=-8.5..+4.5).
    Real 3D corrugated ribs + angled timber wall brackets (konsol skoor) leaving unloading floor 100% open!"""
    bm = bmesh.new()
    ax0, ax1 = MX1 + 0.54, MX1 + 6.20       # 21.54 .. 27.20
    ay0, ay1 = EAST_DOOR_Y - 6.2, EAST_DOOR_Y + 6.2  # -8.2 .. +4.2 (12.4W)
    az0, az1 = 12.25, 10.45                 # Slopes downward toward Pelataran drying yard!

    # Base sloped tin sheet (0.10 thick)
    add_sloped_slab_x(bm, ay0, ay1, ax0, az0, ax1, az1, 0.10, mi["seng"])

    # Real 3D Corrugation Ribs running down-slope along X (subtle low-poly crispness!)
    n_ribs = 18
    dy = (ay1 - ay0) / n_ribs
    for i in range(n_ribs):
        ry = ay0 + (i + 0.5) * dy
        add_beam(bm, (ax0, ry, az0 + 0.06), (ax1, ry, az1 + 0.06), 0.24, 0.11, mi["seng"])

    # Timber wall ledger, underside cross purlins & flanking angled wall support brackets (konsol skoor)
    # Ledger starts outside East wall pilasters (MX1 + 0.68) so ZERO Z-fighting with wall trim!
    add_box(bm, MX1 + 0.68, MX1 + 0.92, ay0 - 0.08, ay1 + 0.08, az0 - 0.58, az0 - 0.08, mi["teak"])
    for px, pz in [(ax0 + 1.6, az0 - 0.65), (ax1 - 0.9, az1 - 0.02)]:
        add_box(bm, px - 0.14, px + 0.14, ay0 + 0.08, ay1 - 0.08, pz - 0.28, pz - 0.04, mi["teak"])
    # 2 heavy cantilevered timber brackets FLANKING the 5.10W doorway (aligned on East wall posts at Y=-5.60, +1.60 — 1.05 studs outside jambs!)
    for by in (EAST_DOOR_Y - 3.60, EAST_DOOR_Y + 3.60):
        add_beam(bm, (MX1 + 0.94, by, az0 - 0.36), (ax1 - 0.50, by, az1 - 0.20), 0.24, 0.26, mi["teak"])
        add_beam(bm, (MX1 + 0.94, by, 8.65), (ax0 + 3.60, by, az0 - 1.32), 0.20, 0.22, mi["teak"])
        add_box(bm, MX1 + 0.68, MX1 + 0.92, by - 0.16, by + 0.16, 8.40, az0 - 0.60, mi["teak"])

    return finalize_mesh("d03_east_awning", bm, mats)


# =============================================================================
# CYCLES PBR BAKING (Color, Roughness, Normal + optional Metallic for Seng!)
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


def bake_pbr_maps(obj, prefix, res=1024, bake_metallic=False):
    kl.ensure_dir(TEX_DIR)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4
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

    m_p = None
    if bake_metallic:
        # Temporarily re-route Metallic input into Emission so Cycles bakes exact Metallic map!
        metal_img = bpy.data.images.new(f"{prefix}_metallic", width=res, height=res)
        metal_img.colorspace_settings.name = "Non-Color"
        saved_links = []
        tmp_emit = []
        for slot in obj.material_slots:
            mat = slot.material
            if not (mat and mat.use_nodes):
                continue
            nt = mat.node_tree
            out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not (out and bsdf):
                continue
            emit = nt.nodes.new("ShaderNodeEmission")
            m_in = bsdf.inputs["Metallic"]
            if m_in.is_linked:
                src_sock = m_in.links[0].from_socket
                nt.links.new(src_sock, emit.inputs["Color"])
            else:
                v = m_in.default_value
                emit.inputs["Color"].default_value = (v, v, v, 1.0)
            old_surf = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].is_linked else None
            nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
            saved_links.append((nt, out, old_surf))
            tmp_emit.append((nt, emit))
        _bake_pass_to_image(obj, metal_img, "EMIT", None, margin=6)
        for nt, out, old_surf in saved_links:
            if old_surf:
                nt.links.new(old_surf, out.inputs["Surface"])
        for nt, emit in tmp_emit:
            nt.nodes.remove(emit)
        m_p = os.path.join(TEX_DIR, f"{prefix}_metallic.png")
        metal_img.filepath_raw = m_p
        metal_img.file_format = "PNG"
        metal_img.save()

    return c_p, r_p, n_p, m_p


def apply_baked_pbr_material(obj, mat_name, color_path, rough_path, norm_path, metal_path=None):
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

    if metal_path:
        t_met = _load(metal_path, "Non-Color")
        nt.links.new(t_met.outputs["Color"], bsdf.inputs["Metallic"])
    else:
        bsdf.inputs["Metallic"].default_value = 0.0

    obj.data.materials.clear()
    obj.data.materials.append(mat)


# =============================================================================
# CYCLES MULTI-ANGLE PREVIEW RENDERS
# =============================================================================
def render_cycles_previews():
    kl.ensure_dir(PREV_DIR)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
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

    # 1. Front 3/4 (shows Front Porch, Main Limasan, West Wing L-silhouette!)
    _snap("ext_front_3q.png", (-58.0, -70.0, 26.0), (-9.0, -2.0, 11.5), lens=32.0)
    # 2. Front-East 3/4 (shows Porch + East Loading Bay seng awning!)
    _snap("ext_front_east_3q.png", (56.0, -60.0, 24.0), (2.0, -1.0, 11.0), lens=32.0)
    # 3. Rear / East Sawah 3/4 (shows North shutter windows, East loading bay & tin awning, back eaves!)
    _snap("ext_rear_east_3q.png", (56.0, 56.0, 25.0), (-2.0, 0.0, 11.0), lens=32.0)
    # 4. Top-Down Roof Overview (inspects Limasan hips, wing seam, awning, porch skirt!)
    _snap("ext_top_roof.png", (-10.0, -18.0, 92.0), (-9.0, -2.0, 10.0), lens=32.0)
    # 5. Close-up Porch Posts, Umpak Bases, Door Cutout & Krepyak Vent Slats
    _snap("closeup_porch_vents.png", (16.0, -34.0, 11.0), (0.0, -17.0, 10.5), lens=34.0)

    # Temporary warm interior practical lights so interior architecture, trusses, bin & shelves read clearly!
    int_lights = []
    for lx, ly, lz, energy in [
        (0.0, -3.0, 13.8, 380.0),
        (10.0, 8.0, 13.5, 280.0),
        (-12.0, 8.0, 13.5, 280.0),
        (-30.0, -2.0, 11.0, 320.0),
        (0.0, 0.0, 21.0, 420.0),  # Illuminates vaulted kuda-kuda roof trusses!
    ]:
        ld = bpy.data.lights.new("IntQA", type="POINT")
        ld.energy = energy
        ld.color = (1.0, 0.86, 0.68)
        lo = bpy.data.objects.new("IntQA", ld)
        lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo)
        int_lights.append(lo)

    # 6. Interior Main Hall looking across to Archway & West Wing + Grain Bin + Pallet Platform
    _snap("int_main_to_wing.png", (17.5, -13.0, 7.6), (-26.0, -1.0, 8.5), lens=22.0)
    # 7. Interior Main Hall looking up/back toward Kuda-Kuda Trusses, Grain Bin & Pallet Platform
    _snap("int_main_trusses_bins.png", (-14.0, -13.5, 6.8), (6.0, 11.0, 14.5), lens=21.0)
    # 8. Interior West Wing (Ruang Timbang) looking at shelves, weigh counter & archway back to Main Hall
    _snap("int_west_wing.png", (-36.5, -8.0, 7.2), (-23.0, 2.0, 6.5), lens=22.0)

    for lo in int_lights:
        bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)


# =============================================================================
# MAIN BUILD ENTRY POINT
# =============================================================================
def build_all(do_bake=False):
    kl.reset_scene()
    mats, mi = make_materials()

    plinth = build_plinth_floor(mats, mi)
    veranda = build_veranda(mats, mi)
    wall_f, wall_b, wall_l, wall_r, wing_walls = build_exterior_walls(mats, mi)
    int_racks = build_int_platform_racks(mats, mi)
    trusses = build_roof_trusses(mats, mi)
    roof_main = build_roof_main(mats, mi)
    roof_wing = build_roof_wing(mats, mi)
    vents_wins = build_vent_slats_windows(mats, mi)
    east_awning = build_east_awning(mats, mi)

    bake_queue = [
        (2048, plinth,      False),
        (1024, veranda,     False),
        (2048, wall_f,      False),
        (1024, wall_b,      False),
        (1024, wall_l,      False),
        (1024, wall_r,      False),
        (2048, wing_walls,  False),
        (1024, int_racks,   False),
        (1024, trusses,     False),
        (2048, roof_main,   False),
        (1024, roof_wing,   False),
        (1024, vents_wins,  False),
        (1024, east_awning, True),   # Preserves seng Metalness=0.35, Roughness=0.65!
    ]
    all_objs = [o for _, o, _ in bake_queue]

    # Validation: Closed Solids, Outward Normals, UVs, Budgets
    total_tris = 0
    stats = []
    for obj in all_objs:
        rep = kl.validate_piece(obj, max_tris=12000, require_closed=True)
        total_tris += rep["triangles"]
        stats.append(rep)
        print(
            f"[VALIDATED] {rep['name']:24s} tris={rep['triangles']:5d}  "
            f"islands={rep['islands']:3d}  inv={rep['invertedIslands']}  "
            f"nm={rep['nonManifoldEdges']}  dims={rep['dimensionsStuds']}"
        )
    print(f"[D03 TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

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
        "east_loading_door": {
            "kit_match": "Door_Wood_Plank_1996",
            "cutout_studs": [DOOR_W, DOOR_H],
            "blender_center_studs": [MX1, EAST_DOOR_Y, DECK_Z + DOOR_H * 0.5],
            "roblox_center_studs": _b2r([MX1, EAST_DOOR_Y, DECK_Z + DOOR_H * 0.5]),
            "roblox_floor_center_studs": _b2r([MX1, EAST_DOOR_Y, DECK_Z]),
            "wall_thickness_studs": EXT_T,
            "normal_out_roblox": [1, 0, 0],
        },
        "interior_wing_archway": {
            "kit_match": "OPEN_ARCHWAY_NO_DOOR",
            "cutout_studs": [ARCH_W, ARCH_H],
            "blender_center_studs": [MX0, ARCH_Y, DECK_Z + ARCH_H * 0.5],
            "roblox_center_studs": _b2r([MX0, ARCH_Y, DECK_Z + ARCH_H * 0.5]),
            "roblox_floor_center_studs": _b2r([MX0, ARCH_Y, DECK_Z]),
        },
    }
    print("[DOORWAYS JSON]", json.dumps(doorways, indent=2))

    # Overcast Dusk-Matched Neutral QA Lighting (reveals true matte PBR albedo & zero shine!)
    scene = bpy.context.scene
    world = bpy.data.worlds.new("D03PreviewWorld")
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
        for res, obj, bake_met in bake_queue:
            print(f"[BAKING] {obj.name} ({res}px, metallic={bake_met})...")
            c_p, r_p, n_p, m_p = bake_pbr_maps(obj, obj.name, res=res, bake_metallic=bake_met)
            apply_baked_pbr_material(obj, f"{obj.name}_BakedMat", c_p, r_p, n_p, m_p)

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
        print(f"[D03 GLB EXPORTED] {GLB_OUT} ({size_mb:.2f} MB)")

    render_cycles_previews()
    kl.ensure_dir(os.path.dirname(BLEND_OUT))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[D03 SAVED] {BLEND_OUT}")

    meta_out = os.path.join(ROOT_DIR, "build", "d03_lumbung_padi_meta.json")
    kl.write_meta({
        "asset": "d03_lumbung_padi",
        "totalTriangles": total_tris,
        "parts": stats,
        "coplanarOverlaps": len(overlaps),
        "bboxBlenderStuds": {"min": bbox_min, "max": bbox_max, "size": bbox_size, "center": bbox_ctr},
        "doorways": doorways,
        "scaleStudToMeter": STUD,
        "blendPath": BLEND_OUT,
        "glbPath": GLB_OUT,
        "textureDir": TEX_DIR,
        "previewDir": PREV_DIR,
    }, meta_out)
    print(f"[D03 META SAVED] {meta_out}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    build_all(do_bake=do_bake)
