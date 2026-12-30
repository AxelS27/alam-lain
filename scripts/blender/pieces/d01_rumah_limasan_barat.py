r"""Desa Jagad Liya (1996) — D01 Rumah Limasan Barat (Rumah Limasan Tua Keluarga)
Steam-Quality Enterable 1996 Rural Central Java Family Home — Cycles PBR + GLB Export

Matches live gray-box footprint D01_RumahLimasanBarat (rotY=16° in Studio):
  - Scale: 1 Roblox stud = 0.28 m | Blender +Z up | Front = -Y (faces village road +Z in Studio)
  - Main House (Ruang Tamu & Kamar Belakang): 40W x 34D studs (X: -20..+20, Y: -17..+17),
    DECK_Z = 2.00, WALL_H = 11.50 (MAIN_WALL_TOP = 13.50), Limasan ridge Z = 26.20 (cap top ~26.90 studs).
  - West L-Wing (Dapur / Kamar Belakang): 20W x 22D studs flush to -X side & rear Y = +17.0
    (X: -40..-20, Y: -5..+17, center Blender Y = +6.0), WALL_H = 9.50 (WING_WALL_TOP = 11.50),
    lower 3-slope hipped roof tucked cleanly below Main Hall eaves fascia (cap top 14.65 < 14.80).
  - Front Covered Veranda (Teras): 34W x 6D studs (X: -17..+17, Y: -23..-17) on carved river-stone
    umpak bases, 4 chamfered teak posts + knee braces (skoor) leaving BOTH front windows unobstructed,
    simple airy vertical-picket timber railing, concrete steps with brick cheek walls down to Z = 0.
  - Distinct Traditional Javanese Limasan Tua Identity (NOT a clone of D03 Lumbung!):
      * Exposed damp red-brick dado (#6B4435) + weathered stone water-table dado cap ledge
      * Generous aged warm cream-ochre lime plaster (#9A9284 / #8D8679) ALL THE WAY UP to eaves
      * Slim weathered teak framing pilasters (#4E3D2E), classic horizontal-louvered krepyak
        double-shutter residential windows with slender wooden mullions (NO glass baked!)
      * Classic 4-slope Limasan terracotta clay roof (#7E4C3A + mossy patina + clay ridge finials)
  - Standardized Reusable Kit Door Cutouts (NO doors or overlapping door kusen baked inside GLB!):
      * Front Main Door    (-Y): 5.10W x 8.25H at (X =   0.0, Y = -17.0, Z = 2.00..10.25)
      * Rear Kitchen Door  (+Y): 5.10W x 8.25H at (X = -30.0, Y = +17.0, Z = 2.00..10.25)
      * Bedroom Doorway   (int): 5.10W x 8.25H at (X = +10.0, Y =  +4.0, Z = 2.00..10.25)
      * Wing Archway      (int): 7.50W x 9.00H open timber archway at (X = -20.0, Y = +6.0, Z = 2.00..11.00)
  - Convex-split MeshParts (12 objects):
      d01_plinth_floor, d01_veranda, d01_wall_front, d01_wall_back, d01_wall_left, d01_wall_right,
      d01_wing_walls, d01_int_partitions, d01_roof_trusses, d01_roof_main, d01_roof_wing,
      d01_windows_trim

CPU/Thread Hygiene (parallel headless builds):
  scene.render.threads_mode = 'FIXED'; scene.render.threads = 4
  cycles.samples = 4 (PBR bakes), 20 (previews)

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/d01_rumah_limasan_barat.py -- --bake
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
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "d01_rumah_limasan_barat")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "d01_rumah_limasan_barat")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "d01_rumah_limasan_barat_master.blend")
GLB_OUT = os.path.join(MESH_DIR, "d01_rumah_limasan_barat.glb")
META_OUT = os.path.join(ROOT_DIR, "build", "d01_rumah_limasan_barat_meta.json")

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (Roblox Studs; 1 stud = 0.28 m; +Z up; Front = -Y)
# =============================================================================
DECK_Z = 2.00
EXT_T = 1.00                    # Exact match to doors_1996_kit.py WALL_T = 1.00!

# Main House (Ruang Tamu & Kamar Belakang): 40W x 34D
MX0, MX1 = -20.0, 20.0
MY0, MY1 = -17.0, 17.0
MAIN_WALL_H = 11.50
MAIN_WALL_TOP = DECK_Z + MAIN_WALL_H  # 13.50
MAIN_DADO_Z = 4.45                    # Exposed damp red-brick dado top (capped by stone ledge 4.45..4.65)
MAIN_CAP_Z1 = 4.65

# West L-Wing (Dapur / Kamar Belakang): 20W x 22D flush to -X = -20.0 & rear Y = +17.0 (center Y = +6.0!)
WX0, WX1 = -40.0, -20.0
WY0, WY1 = -5.0, 17.0
WING_WALL_H = 9.50
WING_WALL_TOP = DECK_Z + WING_WALL_H  # 11.50
WING_DADO_Z = 4.25
WING_CAP_Z1 = 4.43
WING_JOIN_X = MX0 - EXT_T * 0.5 - 0.04  # -20.54 (cleanly clear of Main West wall -> zero coplanar overlap!)

# Front Covered Veranda (Teras): 34W x 6D on -Y front
PX0, PX1 = -17.0, 17.0
PY0, PY1 = -23.0, -17.0
VERANDA_Z = DECK_Z - 0.03             # 1.97 (offset -0.03 vs Main floor 2.00 -> zero Z-fighting!)

# Exact Reusable Door Kit Cutouts (NO doors or door kusen baked!)
DOOR_W = 5.10
DOOR_H = 8.25
FRONT_DOOR_X = 0.0                    # On Y = -17.0 (X: -2.55..+2.55)
REAR_DOOR_X = -30.0                   # On Y = +17.0 back of West Wing (X: -32.55..-27.45)

# Interior Bedroom Alcove Partition (Back-East quadrant of Main House)
INT_X = 0.50                          # N-S partition wall center
INT_Y = 4.00                          # E-W partition wall center
INT_T = 0.80                          # Interior partition wall thickness (fits Door_Single_Panel_1996 cleanly)
BED_DOOR_X = 10.0                     # On Y = +4.0 (X: +7.45..+12.55)

# Interior Wide Open Timber Archway connecting Main Hall <-> West Wing Dapur
ARCH_Y = 6.00                         # Centered cleanly on West Wing Y span (-5..+17)!
ARCH_W = 7.50                         # Y: +2.25..+9.75
ARCH_H = 9.00                         # Z: 2.00..11.00

# Main House 4-Slope Javanese Limasan Terracotta Roof
M_OH = 2.70
M_EX0, M_EX1 = MX0 - M_OH, MX1 + M_OH   # -22.70 .. +22.70
M_EY0, M_EY1 = MY0 - M_OH, MY1 + M_OH   # -19.70 .. +19.70
M_RX0, M_RX1 = -7.00, 7.00              # Classic 14-stud Javanese Limasan ridge
M_RY = 0.0
M_EAVE_Z = 15.40                        # Thick 0.48 -> underside 14.92, fascia bottom 14.80
M_RIDGE_Z = 26.20                       # Cap top ~26.88, finials ~27.32 (matches ~25-27 stud target!)
M_ROOF_THICK = 0.48

# Veranda Lean-to Skirt Roof (emper Limasan — tucked cleanly below Main fascia & above front bovenlicht!)
P_X0, P_X1 = PX0 - 1.50, PX1 + 1.50     # -18.50 .. +18.50
P_Y_TOP, P_Z_TOP = MY0 - 0.52, 12.68    # Flashing tucked cleanly onto front wall above bovenlicht (11.55)
P_Y_BOT, P_Z_BOT = PY0 - 1.45, 10.48    # Overhang 1.45 past porch slab (Y = -24.45)
P_ROOF_THICK = 0.36

# West Wing 3-Slope Hipped Terracotta Roof (tucked cleanly BELOW Main fascia bottom 14.80!)
W_OH = 2.00
W_EX0 = WX0 - W_OH                      # -42.00
W_EX1 = MX0 - EXT_T * 0.5 - 0.06        # -20.56 (stops cleanly outside Main West wall!)
W_EY0, W_EY1 = WY0 - W_OH, WY1 + W_OH   # -7.00 .. +19.00 (26D)
W_RY = (WY0 + WY1) * 0.5                # +6.00
W_RX0 = -31.00
W_RX1 = W_EX1                           # -20.56
W_EAVE_Z = 11.68                        # Thick 0.40 -> underside 11.28, fascia bottom 11.16 (> door kusen 10.89!)
W_RIDGE_Z = 14.34                       # Cap top 14.64 < 14.80 Main fascia bottom! ZERO collision!
W_ROOF_THICK = 0.40

# Windows: (axis, coord, center, width, z0, z1, out_sign, tag)
# NO glass baked! Classic residential open mullions + open double horizontal-louvered krepyak shutters.
WINDOWS = [
    # Main Front (-Y = -17.0): 2 tall parlor windows centered inside outer veranda bays (posts at ±16.2, ±4.2!)
    ("Y", MY0, -10.2, 5.60, 5.20, 9.80, -1, "main_f_w"),
    ("Y", MY0,  10.2, 5.60, 5.20, 9.80, -1, "main_f_e"),
    # Main Back (+Y = +17.0): Ruang Keluarga (W) & Kamar Belakang (E) — zero partition split!
    ("Y", MY1,  -9.5, 5.60, 5.20, 9.80, +1, "main_b_w"),
    ("Y", MY1,  10.5, 5.60, 5.20, 9.80, +1, "main_b_e"),
    # Main East (+X = +20.0): Ruang Tamu (front) & Kamar Belakang (back) — zero partition split!
    ("X", MX1,  -6.5, 5.60, 5.20, 9.80, +1, "main_e_f"),
    ("X", MX1,  10.5, 5.20, 5.20, 9.80, +1, "main_e_b"),
    # Main West (-X = -20.0): front exposed wall south of West Wing (-5.0)
    ("X", MX0, -11.3, 4.80, 5.20, 9.80, -1, "main_w_f"),
    # West Wing (Dapur): West outer cross-light opposite archway + South counter-height kitchen window
    ("X", WX0,   6.0, 5.20, 5.40, 9.60, -1, "wing_w"),
    ("Y", WY0, -30.0, 4.40, 6.20, 9.60, -1, "wing_s"),
]

# High Residential Bovenlicht / Lubang Angin Vents: (axis, coord, s0, s1, z0, z1)
VENTS = [
    # Above front door (strictly clear of Doors_1996_kit architrave cap 10.89!)
    ("Y", MY0, -2.55, 2.55, 11.12, 11.88),
    # Rear kitchen flanking smoke-vent louvers (West Wing +Y = +17.0)
    ("Y", WY1, -37.2, -34.5, 8.20, 9.50),
    ("Y", WY1, -25.5, -22.8, 8.20, 9.50),
]


# =============================================================================
# MATHEMATICAL ROOF HELPERS (Zero truss clipping, zero drooping eaves!)
# =============================================================================
def main_roof_z(x: float, y: float) -> float:
    """Exact top surface Z of the 4-slope Main Limasan roof."""
    ty = abs(y - M_RY) / (M_EY1 - M_RY)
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


def porch_roof_z(y: float) -> float:
    """Exact top surface Z of the front veranda skirt roof."""
    t = (y - P_Y_BOT) / (P_Y_TOP - P_Y_BOT)
    return P_Z_BOT + (P_Z_TOP - P_Z_BOT) * t


# =============================================================================
# CLOSED-SOLID GEOMETRY PRIMITIVES (Outward Normals, Zero Z-Fighting)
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


def add_chamfered_post(bm, cx, cy, z0, z1, half_w, cham=0.11, mat_idx=0):
    """8-sided chamfered teak column (traditional Javanese veranda post silhouette)."""
    c = half_w - cham
    ring_2d = [
        (-c, -half_w), (c, -half_w),
        (half_w, -c), (half_w, c),
        (c, half_w), (-c, half_w),
        (-half_w, c), (-half_w, -c),
    ]
    bot = [bm.verts.new(((cx + dx) * STUD, (cy + dy) * STUD, z0 * STUD)) for dx, dy in ring_2d]
    top = [bm.verts.new(((cx + dx) * STUD, (cy + dy) * STUD, z1 * STUD)) for dx, dy in ring_2d]
    bm.faces.new(list(reversed(bot))).material_index = mat_idx
    bm.faces.new(top).material_index = mat_idx
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new((bot[i], bot[j], top[j], top[i])).material_index = mat_idx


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
    """Closed-solid sloped roof plate from 4 top corners in studs (CCW looking from +Z)."""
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
    """Closed-solid sloped triangular hip plate from 3 top corners in studs (CCW from +Z)."""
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


def add_slat_tilted(bm, axis, coord, s0, s1, zc, depth, thick, tilt_deg, mat_idx):
    """Closed-solid tilted krepyak louver slat."""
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


def add_banded_wall(bm, axis, coord, t, a0, a1, z_bot, z_dado, z_top, openings, mi, upper_mat="plaster"):
    """Exact 2D rectangular decomposition around openings -> brick dado + aged cream-ochre lime plaster!
    Guarantees ZERO overlapping coplanar faces and ZERO non-manifold edges."""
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
        return mi["brick"] if zm < z_dado else mi[upper_mat]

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


def add_segmented_strip(bm, axis, coord, d0, d1, a0, a1, z0, z1, cuts, mat_idx):
    """Add horizontal trim strip (e.g., dado cap ledge or baseboard) broken cleanly around gaps/doors."""
    segs = [(a0, a1)]
    for (c0, c1) in sorted(cuts):
        new_segs = []
        for (sa, sb) in segs:
            if c1 <= sa or c0 >= sb:
                new_segs.append((sa, sb))
            else:
                if c0 > sa + 0.05:
                    new_segs.append((sa, c0))
                if c1 < sb - 0.05:
                    new_segs.append((c1, sb))
        segs = new_segs
    for (sa, sb) in segs:
        if sb - sa < 0.08:
            continue
        if axis == "Y":
            add_box(bm, sa, sb, coord + d0, coord + d1, z0, z1, mat_idx)
        else:
            add_box(bm, coord + d0, coord + d1, sa, sb, z0, z1, mat_idx)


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
# AUTOMATED AUDITS: COPLANAR Z-FIGHTING + ROOF-POKE CHECK
# =============================================================================
def audit_coplanar_overlaps(objs, dist_tol=0.004, min_overlap=0.008):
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
                if norm1.dot(norm2) < 0.995:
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
                        hits.append((
                            n1, n2, round(abs(d1 - d2), 4), round(ou, 3), round(ov, 3),
                            (round(norm1.x, 2), round(norm1.y, 2), round(norm1.z, 2)),
                            round(d1 / STUD, 2),
                        ))
    return hits


def audit_roof_clearance(truss_obj, part_obj):
    """Mathematically verify ZERO interior truss or partition vertices poke above roof undersides!"""
    violations = []
    for obj in (truss_obj, part_obj):
        mw = obj.matrix_world
        for v in obj.data.vertices:
            wc = mw @ v.co
            x, y, z = wc.x / STUD, wc.y / STUD, wc.z / STUD
            if x >= MX0 - 0.50:
                lim = main_roof_z(x, y) - M_ROOF_THICK - 0.04
                if z > lim:
                    violations.append((obj.name, "main", round(x, 2), round(y, 2), round(z, 2), round(lim, 2)))
            else:
                lim = wing_roof_z(x, y) - W_ROOF_THICK - 0.04
                if z > lim:
                    violations.append((obj.name, "wing", round(x, 2), round(y, 2), round(z, 2), round(lim, 2)))
    return violations


# =============================================================================
# GROUNDED 1996 CENTRAL JAVA RESIDENTIAL MATTE PBR MATERIALS
# (docs/art-style-spec.md — ALL Roughness >= 0.85, ALL Metallic = 0.0!)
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
    """Direction-aware horizontal coordinate from Object position + World Normal."""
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


def _wire_ao_mul(nt, color_out, dist_m=0.45, strength=0.34):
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


def _wire_base_moss(nt, color_out, z_out, z_low_stud=2.0, z_hi_stud=4.2, moss_hex="#56604E", max_fac=0.36):
    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.clamp = True
    map_r.inputs["From Min"].default_value = z_low_stud * STUD
    map_r.inputs["From Max"].default_value = z_hi_stud * STUD
    map_r.inputs["To Min"].default_value = max_fac
    map_r.inputs["To Max"].default_value = 0.0
    nt.links.new(z_out, map_r.inputs["Value"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.4; n.inputs["Detail"].default_value = 8.0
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
    """Exposed damp old red-brick dado (#6B4435 / #59382C / moss #56604E), matte 0.94."""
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
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#5C5850")
    nt.links.new(uv_wall, brick.inputs["Vector"])

    moss_col = _wire_base_moss(nt, brick.outputs["Color"], z_out, 2.0, 3.6, "#56604E", 0.40)
    ao_col = _wire_ao_mul(nt, moss_col, 0.42, 0.34)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.44; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_plaster_mat(name):
    """Aged warm cream-ochre Javanese lime plaster (#9A9284 / #8D8679 / #7C766B), damp moss near dado."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    _, z_out = _wall_horiz_coord(nt, tc.outputs["Object"])

    n_lg = nt.nodes.new("ShaderNodeTexNoise")
    n_lg.inputs["Scale"].default_value = 1.6; n_lg.inputs["Detail"].default_value = 9.0; n_lg.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], n_lg.inputs["Vector"])

    n_sm = nt.nodes.new("ShaderNodeTexNoise")
    n_sm.inputs["Scale"].default_value = 6.0; n_sm.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_sm.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#9A9284")
    mix.inputs["B"].default_value = kl.hex_to_linear("#857D70")
    nt.links.new(n_lg.outputs["Fac"], mix.inputs["Factor"])

    # Gentle damp moss creeping just above the stone dado cap
    moss_col = _wire_base_moss(nt, mix.outputs["Result"], z_out, 4.4, 6.2, "#56604E", 0.30)
    ao_col = _wire_ao_mul(nt, moss_col, 0.55, 0.34)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])

    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = "FLOAT"
    mix_r.inputs["A"].default_value = 0.89
    mix_r.inputs["B"].default_value = 0.95
    nt.links.new(n_sm.outputs["Fac"], mix_r.inputs["Factor"])
    nt.links.new(mix_r.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.24; bump.inputs["Distance"].default_value = 0.012
    nt.links.new(n_sm.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_int_plaster_mat(name):
    """Slightly warmer muted aged lime plaster for cozy residential interiors."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    _, z_out = _wall_horiz_coord(nt, tc.outputs["Object"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.2; n.inputs["Detail"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#968E7F")
    mix.inputs["B"].default_value = kl.hex_to_linear("#7E776B")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    moss_col = _wire_base_moss(nt, mix.outputs["Result"], z_out, 2.0, 3.3, "#5A5A4D", 0.22)
    ao_col = _wire_ao_mul(nt, moss_col, 0.50, 0.34)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22; bump.inputs["Distance"].default_value = 0.012
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_wood_mat(name, hi="#4E3D2E", lo="#33271D", rough=0.88):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Drive grain from UV (never single-axis Object bands causing side-wall speckles!)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (10.0, 2.4, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 4.6; n.inputs["Detail"].default_value = 9.0
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(hi)
    mix.inputs["B"].default_value = kl.hex_to_linear(lo)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.36, 0.30)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.26; bump.inputs["Distance"].default_value = 0.012
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_stone_mat(name):
    """Weathered mossy concrete/stone plinth, umpak, steps & dado cap (#7B7E79 / #646861)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    p_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], p_sep.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 4.0; n.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#7B7E79")
    mix.inputs["B"].default_value = kl.hex_to_linear("#626660")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    moss_col = _wire_base_moss(nt, mix.outputs["Result"], p_sep.outputs["Z"], 0.0, 1.45, "#545F4B", 0.38)
    ao_col = _wire_ao_mul(nt, moss_col, 0.44, 0.36)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.38; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_tegel_floor_mat(name):
    """Calm large-format muted 1996 Javanese tegel floor tiles (low contrast, non-fatiguing)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    p_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], p_sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(p_sep.outputs["X"], comb.inputs["X"])
    nt.links.new(p_sep.outputs["Y"], comb.inputs["Y"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.65
    brick.inputs["Brick Width"].default_value = 1.0
    brick.inputs["Row Height"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.022
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#877D6E")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#7B7163")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#5B544A")
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.0; n.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.14
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(n.outputs["Color"], mix.inputs["B"])

    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.60, 0.34)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18; bump.inputs["Distance"].default_value = 0.01
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_kitchen_floor_mat(name):
    """Worn matte cement floor for West Wing Dapur & rear landing."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.2; n.inputs["Detail"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#747169")
    mix.inputs["B"].default_value = kl.hex_to_linear("#5E5B53")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.60, 0.34)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.93
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.24; bump.inputs["Distance"].default_value = 0.012
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_plafon_cream_mat(name):
    """Aged warm cream ceiling board panel (matte 0.92)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.4; n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#A2998A")
    mix.inputs["B"].default_value = kl.hex_to_linear("#8D8576")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.55, 0.30)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14; bump.inputs["Distance"].default_value = 0.008
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_mat(name):
    """Aged Javanese Limasan terracotta clay roof tiles (#7E4C3A / #8F5945 / #683D2F) + mossy patina."""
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
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#85503C")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#6A3F30")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#3E291F")
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 1.7; n_moss.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])
    r_m = nt.nodes.new("ShaderNodeValToRGB")
    r_m.color_ramp.elements[0].position = 0.56; r_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_m.color_ramp.elements[1].position = 0.80; r_m.color_ramp.elements[1].color = (0.48, 0.48, 0.48, 1.0)
    nt.links.new(n_moss.outputs["Fac"], r_m.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["B"].default_value = kl.hex_to_linear("#514A38")
    nt.links.new(r_m.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])

    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.45, 0.32)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.89

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.44; bump.inputs["Distance"].default_value = 0.022
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_rib_mat(name):
    """Dedicated rib / kerpus / finial terracotta material (NO Z-constant mortar stripes!)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n_var = nt.nodes.new("ShaderNodeTexNoise")
    n_var.inputs["Scale"].default_value = 3.0; n_var.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_var.inputs["Vector"])
    mix_t = nt.nodes.new("ShaderNodeMix"); mix_t.data_type = "RGBA"
    mix_t.inputs["A"].default_value = kl.hex_to_linear("#824E3B")
    mix_t.inputs["B"].default_value = kl.hex_to_linear("#683D2F")
    nt.links.new(n_var.outputs["Fac"], mix_t.inputs["Factor"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 1.8; n_moss.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])
    r_m = nt.nodes.new("ShaderNodeValToRGB")
    r_m.color_ramp.elements[0].position = 0.58; r_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_m.color_ramp.elements[1].position = 0.82; r_m.color_ramp.elements[1].color = (0.40, 0.40, 0.40, 1.0)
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
        ("brick",         lambda: make_brick_mat("D01_Brick")),
        ("plaster",       lambda: make_plaster_mat("D01_Plaster")),
        ("int_plaster",   lambda: make_int_plaster_mat("D01_IntPlaster")),
        ("teak",          lambda: make_wood_mat("D01_DarkTeak", "#4E3D2E", "#34281E", 0.88)),
        ("warm_wood",     lambda: make_wood_mat("D01_WarmWood", "#6B5642", "#4E3D2E", 0.88)),
        ("stone",         lambda: make_stone_mat("D01_MossyStone")),
        ("tegel_floor",   lambda: make_tegel_floor_mat("D01_TegelFloor")),
        ("kitchen_floor", lambda: make_kitchen_floor_mat("D01_KitchenFloor")),
        ("plafon_cream",  lambda: make_plafon_cream_mat("D01_PlafonCream")),
        ("genteng",       lambda: make_genteng_mat("D01_Genteng")),
        ("genteng_rib",   lambda: make_genteng_rib_mat("D01_GentengRib")),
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
    """Main stone plinth + warm tegel floor, veranda deck, concrete front steps with brick cheek walls,
    West Wing plinth + worn cement kitchen floor, and rear kitchen service landing + steps.
    Every abutting slab offset >= 0.02 studs -> ZERO coplanar Z-fighting!"""
    bm = bmesh.new()

    # 1. Main House stone plinth (Z: 0..1.72) + calm tegel interior floor (Z: 1.72..2.00)
    add_box(bm, MX0 - 0.56, MX1 + 0.56, MY0 - 0.56, MY1 + 0.56, 0.0, DECK_Z - 0.28, mi["stone"])
    add_box(bm, MX0 - 0.44, MX1 + 0.44, MY0 - 0.44, MY1 + 0.44, DECK_Z - 0.28, DECK_Z, mi["tegel_floor"])

    # 2. Front Covered Veranda plinth (starts strictly south at MY0 - 0.58; top 1.97 = DECK_Z - 0.03!)
    add_box(bm, PX0 - 0.42, PX1 + 0.42, PY0 - 0.42, MY0 - 0.58, 0.0, VERANDA_Z - 0.26, mi["stone"])
    add_box(bm, PX0 - 0.30, PX1 + 0.30, PY0 - 0.30, MY0 - 0.58, VERANDA_Z - 0.26, VERANDA_Z, mi["tegel_floor"])

    # Front Concrete Steps (3 smooth treads descending to Z=0) flanked by low brick cheek walls
    add_box(bm, -4.15, 4.15, PY0 - 1.44, PY0 - 0.44, 0.0, 1.32, mi["stone"])
    add_box(bm, -4.15, 4.15, PY0 - 2.46, PY0 - 1.46, 0.0, 0.66, mi["stone"])
    # Low red-brick cheek walls flanking front steps (proud caps in stone)
    for sx0, sx1 in [(-4.72, -4.17), (4.17, 4.72)]:
        add_box(bm, sx0, sx1, PY0 - 2.48, PY0 - 0.44, 0.0, 1.62, mi["brick"])
        add_box(bm, sx0 - 0.08, sx1 + 0.08, PY0 - 2.54, PY0 - 0.44, 1.63, 1.85, mi["stone"])

    # 3. West Wing plinth (starts strictly west at MX0 - 0.58; top 1.97 = DECK_Z - 0.03!)
    add_box(bm, WX0 - 0.52, MX0 - 0.58, WY0 - 0.52, WY1 + 0.52, 0.0, VERANDA_Z - 0.26, mi["stone"])
    add_box(bm, WX0 - 0.40, MX0 - 0.58, WY0 - 0.40, WY1 + 0.40, VERANDA_Z - 0.26, VERANDA_Z, mi["kitchen_floor"])

    # 4. Rear Kitchen Concrete Landing & 2 Service Steps (+Y back of West Wing, centered on X = -30.0)
    add_box(bm, REAR_DOOR_X - 3.60, REAR_DOOR_X + 3.60, WY1 + 0.54, WY1 + 3.30, 0.0, VERANDA_Z - 0.28, mi["stone"])
    add_box(bm, REAR_DOOR_X - 3.48, REAR_DOOR_X + 3.48, WY1 + 0.54, WY1 + 3.18, VERANDA_Z - 0.28, VERANDA_Z - 0.02, mi["kitchen_floor"])
    add_box(bm, REAR_DOOR_X - 3.30, REAR_DOOR_X + 3.30, WY1 + 3.32, WY1 + 4.38, 0.0, 1.18, mi["stone"])
    add_box(bm, REAR_DOOR_X - 3.50, REAR_DOOR_X + 3.50, WY1 + 4.40, WY1 + 5.46, 0.0, 0.58, mi["stone"])

    return finalize_mesh("d01_plinth_floor", bm, mats)


def build_veranda(mats, mi):
    """Traditional Javanese front veranda: 4 octagonal chamfered teak posts on carved stepped river-stone
    umpak bases (leaving BOTH front windows 100% unobstructed!), graceful skoor knee braces,
    heavy front lintel beam, tie-beams, and airy vertical-picket timber railing."""
    bm = bmesh.new()
    py_post = PY0 + 0.72                  # -22.28
    beam_z0, beam_z1 = 9.55, 10.20        # 7.58 studs clear headroom above veranda deck!

    posts_x = [-16.2, -4.2, 4.2, 16.2]
    for px in posts_x:
        # Carved stepped river-stone umpak base (plinth block + tapered frustum + stone collar)
        add_box(bm, px - 0.68, px + 0.68, py_post - 0.68, py_post + 0.68, VERANDA_Z + 0.01, VERANDA_Z + 0.28, mi["stone"])
        add_frustum(bm, px, py_post, VERANDA_Z + 0.29, VERANDA_Z + 1.18, 0.60, 0.60, 0.44, 0.44, mi["stone"])
        add_box(bm, px - 0.46, px + 0.46, py_post - 0.46, py_post + 0.46, VERANDA_Z + 1.19, VERANDA_Z + 1.32, mi["stone"])
        # Chamfered 8-sided weathered teak post (embeds cleanly inside lintel!)
        add_chamfered_post(bm, px, py_post, VERANDA_Z + 1.33, beam_z1 + 0.04, 0.36, 0.11, mi["teak"])
        # Graceful diagonal knee braces (skoor) along X
        if px > -15.0:
            add_beam(bm, (px - 0.32, py_post, beam_z0 - 1.75), (px - 1.95, py_post, beam_z0 + 0.08), 0.22, 0.26, mi["teak"])
        if px < 15.0:
            add_beam(bm, (px + 0.32, py_post, beam_z0 - 1.75), (px + 1.95, py_post, beam_z0 + 0.08), 0.22, 0.26, mi["teak"])
        # Side tie-beam back to Main front wall (stops cleanly outside wall trim -> zero Z-fighting!)
        add_box(bm, px - 0.26, px + 0.26, py_post + 0.44, MY0 - 0.56, beam_z0 + 0.06, beam_z1 - 0.06, mi["teak"])
        # Stub post rising cleanly under porch rafters
        add_box(bm, px - 0.24, px + 0.24, py_post - 0.24, py_post + 0.24, beam_z1 + 0.05, 10.62, mi["teak"])

    # Continuous front lintel beam (bottom clears front windows + steps proudly past posts!)
    add_box(bm, -16.90, 16.90, py_post - 0.42, py_post + 0.42, beam_z0, beam_z1, mi["teak"])

    # Airy residential vertical-picket timber railing on BOTH outer veranda bays (central 8.4W wide open!)
    for (rx0, rx1) in [(-15.72, -4.68), (4.68, 15.72)]:
        # Top cap handrail + upper rail + lower rail (stops at Z = 4.92 < window sill 5.20!)
        add_box(bm, rx0, rx1, py_post - 0.20, py_post + 0.20, VERANDA_Z + 2.66, VERANDA_Z + 2.94, mi["teak"])
        add_box(bm, rx0, rx1, py_post - 0.14, py_post + 0.14, VERANDA_Z + 2.38, VERANDA_Z + 2.64, mi["teak"])
        add_box(bm, rx0, rx1, py_post - 0.14, py_post + 0.14, VERANDA_Z + 0.50, VERANDA_Z + 0.74, mi["teak"])
        # Subtle mid stanchion post rising only to railing cap
        xm = (rx0 + rx1) * 0.5
        add_box(bm, xm - 0.18, xm + 0.18, py_post - 0.18, py_post + 0.18, VERANDA_Z + 0.01, VERANDA_Z + 2.65, mi["teak"])
        # Vertical slim teak pickets evenly spaced on either half
        for half_a, half_b in [(rx0 + 0.30, xm - 0.24), (xm + 0.24, rx1 - 0.30)]:
            n_pick = 5
            step = (half_b - half_a) / (n_pick + 1)
            for k in range(1, n_pick + 1):
                sx = half_a + k * step
                add_box(bm, sx - 0.08, sx + 0.08, py_post - 0.08, py_post + 0.08, VERANDA_Z + 0.75, VERANDA_Z + 2.37, mi["warm_wood"])

    # Side-end short rails on veranda West & East ends (back to Main front wall)
    for sx in (-16.2, 16.2):
        add_box(bm, sx - 0.18, sx + 0.18, py_post + 0.44, MY0 - 0.60, VERANDA_Z + 2.66, VERANDA_Z + 2.94, mi["teak"])
        add_box(bm, sx - 0.14, sx + 0.14, py_post + 0.44, MY0 - 0.60, VERANDA_Z + 0.50, VERANDA_Z + 0.74, mi["teak"])
        for sy in (-20.8, -19.5, -18.2):
            add_box(bm, sx - 0.08, sx + 0.08, sy - 0.08, sy + 0.08, VERANDA_Z + 0.75, VERANDA_Z + 2.65, mi["warm_wood"])

    return finalize_mesh("d01_veranda", bm, mats)


def build_exterior_walls(mats, mi):
    """4 separated pure-convex Main House exterior walls + West Wing walls.
    EXACT 5.10W x 8.25H frameless door cutouts (NO doors or door kusen baked!).
    Warm cream-ochre lime plaster dominates above red-brick dado + stone water-table dado cap!"""
    ht = EXT_T * 0.5  # 0.50

    # --- 1. Main Front Wall (Y = -17.0, X: -19.34..+19.34 tucked cleanly inside corner pilasters!) ---
    bm_f = bmesh.new()
    f_ops = [(FRONT_DOOR_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H)]
    for (ax, coord, c, w, z0, z1, _, _) in WINDOWS:
        if ax == "Y" and abs(coord - MY0) < 0.1:
            f_ops.append((c, w, z0, z1))
    for (ax, coord, s0, s1, z0, z1) in VENTS:
        if ax == "Y" and abs(coord - MY0) < 0.1:
            f_ops.append(((s0 + s1) * 0.5, s1 - s0, z0, z1))
    add_banded_wall(bm_f, "Y", MY0, EXT_T, MX0 + 0.66, MX1 - 0.66, DECK_Z, MAIN_DADO_Z, MAIN_WALL_TOP, f_ops, mi)
    # Stone water-table dado cap ledge (breaks cleanly at Front Door!)
    add_segmented_strip(
        bm_f, "Y", MY0, -ht - 0.12, -ht - 0.02, MX0 + 0.70, MX1 - 0.70,
        MAIN_DADO_Z - 0.02, MAIN_CAP_Z1,
        [(FRONT_DOOR_X - DOOR_W * 0.5 - 0.44, FRONT_DOOR_X + DOOR_W * 0.5 + 0.44)], mi["stone"],
    )
    # Flanking bay teak pilasters separating porch shoulders (±16.2 aligned with veranda posts!)
    for px in (-16.2, 16.2):
        add_box(bm_f, px - 0.22, px + 0.22, MY0 - ht - 0.14, MY0 - ht - 0.02, MAIN_CAP_Z1 + 0.02, MAIN_WALL_TOP - 0.52, mi["teak"])
    # Slim outer & inner top wall plates (stopped cleanly between corner pilasters!)
    add_box(bm_f, MX0 + 0.70, MX1 - 0.70, MY0 - ht - 0.16, MY0 - ht - 0.02, MAIN_WALL_TOP - 0.50, MAIN_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_f, MX0 + 0.70, MX1 - 0.70, MY0 + ht + 0.02, MY0 + ht + 0.22, MAIN_WALL_TOP - 0.52, MAIN_WALL_TOP - 0.01, mi["teak"])
    # Interior subtle teak baseboard (breaks at Front Door!)
    add_segmented_strip(
        bm_f, "Y", MY0, ht + 0.02, ht + 0.12, MX0 + 0.70, MX1 - 0.70,
        DECK_Z + 0.02, DECK_Z + 0.42,
        [(FRONT_DOOR_X - DOOR_W * 0.5 - 0.44, FRONT_DOOR_X + DOOR_W * 0.5 + 0.44)], mi["teak"],
    )
    wall_front = finalize_mesh("d01_wall_front", bm_f, mats)

    # --- 2. Main Back Wall (Y = +17.0) ---
    bm_b = bmesh.new()
    b_ops = [(c, w, z0, z1) for (ax, coord, c, w, z0, z1, _, _) in WINDOWS if ax == "Y" and abs(coord - MY1) < 0.1]
    add_banded_wall(bm_b, "Y", MY1, EXT_T, MX0 + 0.66, MX1 - 0.66, DECK_Z, MAIN_DADO_Z, MAIN_WALL_TOP, b_ops, mi)
    add_segmented_strip(bm_b, "Y", MY1, ht + 0.02, ht + 0.12, MX0 + 0.70, MX1 - 0.70, MAIN_DADO_Z - 0.02, MAIN_CAP_Z1, [], mi["stone"])
    # Center residential pilaster aligning with interior partition X = +0.50!
    add_box(bm_b, INT_X - 0.22, INT_X + 0.22, MY1 + ht + 0.02, MY1 + ht + 0.14, MAIN_CAP_Z1 + 0.02, MAIN_WALL_TOP - 0.52, mi["teak"])
    add_box(bm_b, MX0 + 0.70, MX1 - 0.70, MY1 + ht + 0.02, MY1 + ht + 0.16, MAIN_WALL_TOP - 0.50, MAIN_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_b, MX0 + 0.70, MX1 - 0.70, MY1 - ht - 0.22, MY1 - ht - 0.02, MAIN_WALL_TOP - 0.52, MAIN_WALL_TOP - 0.01, mi["teak"])
    add_segmented_strip(
        bm_b, "Y", MY1, -ht - 0.12, -ht - 0.02, MX0 + 0.70, MX1 - 0.70,
        DECK_Z + 0.02, DECK_Z + 0.42, [(INT_X - INT_T * 0.5 - 0.04, INT_X + INT_T * 0.5 + 0.04)], mi["teak"],
    )
    wall_back = finalize_mesh("d01_wall_back", bm_b, mats)

    # --- 3. Main Left (West) Wall (X = -20.0) with wide 7.5W x 9.0H Archway into West Wing Dapur ---
    bm_l = bmesh.new()
    l_ops = [(ARCH_Y, ARCH_W, DECK_Z, DECK_Z + ARCH_H)]
    l_ops += [(c, w, z0, z1) for (ax, coord, c, w, z0, z1, _, _) in WINDOWS if ax == "X" and abs(coord - MX0) < 0.1]
    add_banded_wall(bm_l, "X", MX0, EXT_T, MY0 + 0.66, MY1 - 0.66, DECK_Z, MAIN_DADO_Z, MAIN_WALL_TOP, l_ops, mi)
    # Corner teak pilasters stepping proudly outside walls (taller ±0.01 -> zero corner Z-fighting!)
    for py in (MY0, MY1):
        add_box(bm_l, MX0 - ht - 0.16, MX0 + ht + 0.16, py - ht - 0.16, py + ht + 0.16, DECK_Z + 0.01, MAIN_WALL_TOP + 0.01, mi["teak"])
    # Exposed front-west exterior stone dado cap (south of Wing join!)
    add_segmented_strip(bm_l, "X", MX0, -ht - 0.12, -ht - 0.02, MY0 + 0.70, WY0 - 0.56, MAIN_DADO_Z - 0.02, MAIN_CAP_Z1, [], mi["stone"])
    # Top wall plate trim (outside exposed & full interior)
    add_box(bm_l, MX0 - ht - 0.16, MX0 - ht - 0.02, MY0 + 0.70, MY1 - 0.70, MAIN_WALL_TOP - 0.50, MAIN_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_l, MX0 + ht + 0.02, MX0 + ht + 0.22, MY0 + 0.70, MY1 - 0.70, MAIN_WALL_TOP - 0.52, MAIN_WALL_TOP - 0.01, mi["teak"])
    # Interior baseboard breaking cleanly at Archway!
    add_segmented_strip(
        bm_l, "X", MX0, ht + 0.02, ht + 0.12, MY0 + 0.70, MY1 - 0.70,
        DECK_Z + 0.02, DECK_Z + 0.42,
        [(ARCH_Y - ARCH_W * 0.5 - 0.48, ARCH_Y + ARCH_W * 0.5 + 0.48)], mi["teak"],
    )
    wall_left = finalize_mesh("d01_wall_left", bm_l, mats)

    # --- 4. Main Right (East) Wall (X = +20.0) ---
    bm_r = bmesh.new()
    r_ops = [(c, w, z0, z1) for (ax, coord, c, w, z0, z1, _, _) in WINDOWS if ax == "X" and abs(coord - MX1) < 0.1]
    add_banded_wall(bm_r, "X", MX1, EXT_T, MY0 + 0.66, MY1 - 0.66, DECK_Z, MAIN_DADO_Z, MAIN_WALL_TOP, r_ops, mi)
    for py in (MY0, MY1):
        add_box(bm_r, MX1 - ht - 0.16, MX1 + ht + 0.16, py - ht - 0.16, py + ht + 0.16, DECK_Z + 0.01, MAIN_WALL_TOP + 0.01, mi["teak"])
    add_segmented_strip(bm_r, "X", MX1, ht + 0.02, ht + 0.12, MY0 + 0.70, MY1 - 0.70, MAIN_DADO_Z - 0.02, MAIN_CAP_Z1, [], mi["stone"])
    # Exterior vertical teak pilaster aligned cleanly with interior partition Y = +4.0!
    add_box(bm_r, MX1 + ht + 0.02, MX1 + ht + 0.14, INT_Y - 0.22, INT_Y + 0.22, MAIN_CAP_Z1 + 0.02, MAIN_WALL_TOP - 0.52, mi["teak"])
    add_box(bm_r, MX1 + ht + 0.02, MX1 + ht + 0.16, MY0 + 0.70, MY1 - 0.70, MAIN_WALL_TOP - 0.50, MAIN_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_r, MX1 - ht - 0.22, MX1 - ht - 0.02, MY0 + 0.70, MY1 - 0.70, MAIN_WALL_TOP - 0.52, MAIN_WALL_TOP - 0.01, mi["teak"])
    add_segmented_strip(
        bm_r, "X", MX1, -ht - 0.12, -ht - 0.02, MY0 + 0.70, MY1 - 0.70,
        DECK_Z + 0.02, DECK_Z + 0.42, [(INT_Y - INT_T * 0.5 - 0.04, INT_Y + INT_T * 0.5 + 0.04)], mi["teak"],
    )
    wall_right = finalize_mesh("d01_wall_right", bm_r, mats)

    # --- 5. West Wing Walls (Dapur: South, West, North — rear kitchen door cutout 5.10x8.25!) ---
    bm_w = bmesh.new()
    # South (Y = -5.0)
    ws_ops = [(c, w, z0, z1) for (ax, coord, c, w, z0, z1, _, _) in WINDOWS if ax == "Y" and abs(coord - WY0) < 0.1]
    add_banded_wall(bm_w, "Y", WY0, EXT_T, WX0 + 0.66, WING_JOIN_X, DECK_Z, WING_DADO_Z, WING_WALL_TOP, ws_ops, mi)
    # North (Y = +17.0) with EXACT 5.10W x 8.25H rear kitchen door + 2 flanking lubang angin vents!
    wn_ops = [(REAR_DOOR_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H)]
    wn_ops += [((s0 + s1) * 0.5, s1 - s0, z0, z1) for (ax, coord, s0, s1, z0, z1) in VENTS if ax == "Y" and abs(coord - WY1) < 0.1]
    add_banded_wall(bm_w, "Y", WY1, EXT_T, WX0 + 0.66, WING_JOIN_X, DECK_Z, WING_DADO_Z, WING_WALL_TOP, wn_ops, mi)
    # West Outer (X = -40.0)
    ww_ops = [(c, w, z0, z1) for (ax, coord, c, w, z0, z1, _, _) in WINDOWS if ax == "X" and abs(coord - WX0) < 0.1]
    add_banded_wall(bm_w, "X", WX0, EXT_T, WY0 + 0.66, WY1 - 0.66, DECK_Z, WING_DADO_Z, WING_WALL_TOP, ww_ops, mi)
    # Outer corner pilasters (proud ±0.01 vertically -> zero corner Z-fighting!)
    for py in (WY0, WY1):
        add_box(bm_w, WX0 - ht - 0.16, WX0 + ht + 0.16, py - ht - 0.16, py + ht + 0.16, DECK_Z + 0.01, WING_WALL_TOP + 0.01, mi["teak"])
    # Stone water-table dado cap around all 3 Wing walls (breaks cleanly at Rear Kitchen Door!)
    add_segmented_strip(bm_w, "Y", WY0, -ht - 0.12, -ht - 0.02, WX0 + 0.70, WING_JOIN_X - 0.02, WING_DADO_Z - 0.02, WING_CAP_Z1, [], mi["stone"])
    add_segmented_strip(
        bm_w, "Y", WY1, ht + 0.02, ht + 0.12, WX0 + 0.70, WING_JOIN_X - 0.02,
        WING_DADO_Z - 0.02, WING_CAP_Z1,
        [(REAR_DOOR_X - DOOR_W * 0.5 - 0.44, REAR_DOOR_X + DOOR_W * 0.5 + 0.44)], mi["stone"],
    )
    add_segmented_strip(bm_w, "X", WX0, -ht - 0.12, -ht - 0.02, WY0 + 0.70, WY1 - 0.70, WING_DADO_Z - 0.02, WING_CAP_Z1, [], mi["stone"])
    # Wing top wall plates
    add_box(bm_w, WX0 + 0.70, WING_JOIN_X - 0.02, WY0 - ht - 0.14, WY0 - ht - 0.02, WING_WALL_TOP - 0.44, WING_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_w, WX0 + 0.70, WING_JOIN_X - 0.02, WY1 + ht + 0.02, WY1 + ht + 0.14, WING_WALL_TOP - 0.44, WING_WALL_TOP - 0.01, mi["teak"])
    add_box(bm_w, WX0 - ht - 0.14, WX0 - ht - 0.02, WY0 + 0.70, WY1 - 0.70, WING_WALL_TOP - 0.44, WING_WALL_TOP - 0.01, mi["teak"])
    # Built-in traditional Javanese kitchen hearth/counter masonry base along South-West wall (leaves 15+ studs open!)
    add_box(bm_w, -39.42, -30.50, -4.44, -1.75, DECK_Z - 0.02, DECK_Z + 2.55, mi["brick"])
    add_box(bm_w, -39.42, -30.38, -4.44, -1.62, DECK_Z + 2.56, DECK_Z + 2.86, mi["stone"])
    # Subtle timber wall shelf (ambalan dapur) mounted above counter on South wall (below window sill 6.20!)
    add_box(bm_w, -38.80, -33.20, -4.44, -3.35, 5.55, 5.78, mi["warm_wood"])
    for bx in (-38.2, -35.8, -33.6):
        add_beam(bm_w, (bx, -4.42, 4.92), (bx, -3.50, 5.54), 0.16, 0.18, mi["teak"])

    wing_walls = finalize_mesh("d01_wing_walls", bm_w, mats)
    return [wall_front, wall_back, wall_left, wall_right, wing_walls]


def build_int_partitions(mats, mi):
    """Rear bedroom alcove partition splitting Kamar Belakang (NE quadrant: X:+0.9..+19.5, Y:+4.4..+16.5)
    with EXACT 5.10W x 8.25H doorway cutout (NO door baked!). Stops safely under plafon ceiling!"""
    bm = bmesh.new()
    ht = INT_T * 0.5  # 0.40
    z_top = MAIN_WALL_TOP - 0.46  # 13.04 (cleanly below ceiling beams & roof underside!)

    # 1. East-West wall (Y = +4.0, X: +0.92 .. +19.46 — clear of perpendicular wall & East wall!)
    ew_ops = [(BED_DOOR_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H)]
    add_banded_wall(bm, "Y", INT_Y, INT_T, INT_X + ht + 0.02, MX1 - 0.54, DECK_Z + 0.02, DECK_Z + 1.0, z_top, ew_ops, mi, upper_mat="int_plaster")
    # Dark teak baseboard & crown rail (both sides, breaking at Bedroom Door!)
    for sgn in (-1, 1):
        d0, d1 = (sgn * (ht + 0.02), sgn * (ht + 0.10))
        d_lo, d_hi = min(d0, d1), max(d0, d1)
        add_segmented_strip(
            bm, "Y", INT_Y, d_lo, d_hi, INT_X + ht + 0.04, MX1 - 0.56,
            DECK_Z + 0.02, DECK_Z + 0.42, [(BED_DOOR_X - DOOR_W * 0.5 - 0.42, BED_DOOR_X + DOOR_W * 0.5 + 0.42)], mi["teak"],
        )
        add_box(bm, INT_X + ht + 0.04, MX1 - 0.56, INT_Y + d_lo, INT_Y + d_hi, z_top - 0.34, z_top - 0.01, mi["teak"])

    # 2. North-South wall (X = +0.50, Y: +3.52 .. +16.46 — wraps corner neatly, zero overlap!)
    add_banded_wall(bm, "X", INT_X, INT_T, INT_Y - ht - 0.02, MY1 - 0.54, DECK_Z + 0.02, DECK_Z + 1.0, z_top, [], mi, upper_mat="int_plaster")
    # Corner teak pilaster at junction (X=+0.50, Y=+4.00) -> zero corner Z-fighting!
    add_box(bm, INT_X - ht - 0.10, INT_X + ht + 0.10, INT_Y - ht - 0.10, INT_Y + ht + 0.10, DECK_Z + 0.02, z_top + 0.02, mi["teak"])
    for sgn in (-1, 1):
        d0, d1 = (sgn * (ht + 0.02), sgn * (ht + 0.10))
        d_lo, d_hi = min(d0, d1), max(d0, d1)
        add_box(bm, INT_X + d_lo, INT_X + d_hi, INT_Y + ht + 0.04, MY1 - 0.56, DECK_Z + 0.02, DECK_Z + 0.42, mi["teak"])
        add_box(bm, INT_X + d_lo, INT_X + d_hi, INT_Y + ht + 0.04, MY1 - 0.56, z_top - 0.34, z_top - 0.01, mi["teak"])

    return finalize_mesh("d01_int_partitions", bm, mats)


def build_roof_trusses(mats, mi):
    """Exposed residential Javanese timber kuda-kuda trusses over Ruang Tamu (dramatic vaulted ceiling!)
    + framed warm cream plafon ceiling grid (lis plafon battens) over Kamar Belakang & West Wing Dapur!
    ZERO freestanding interior center pillars blocking 4-player co-op movement!
    Every single vertex verified mathematically BELOW roof undersides."""
    bm = bmesh.new()

    # 1. Main House Kuda-Kuda Timber Trusses (at X = -12.0, -5.5, +0.5, +7.0, +13.0)
    # Wait: keep tie-beams slightly above MAIN_WALL_TOP - 0.36 (13.14..13.78) so zero hit on bedroom partitions (13.04)!
    z_tie0, z_tie1 = MAIN_WALL_TOP - 0.32, MAIN_WALL_TOP + 0.34  # 13.18 .. 13.84
    for tx in (-12.0, -5.5, 0.5, 7.0, 13.0):
        z_peak_safe = main_roof_z(tx, 0.0) - M_ROOF_THICK - 0.58
        y_span = 16.30
        z_eave_s = min(z_tie1 + 0.24, main_roof_z(tx, -y_span) - M_ROOF_THICK - 0.54)
        add_box(bm, tx - 0.30, tx + 0.30, -y_span, y_span, z_tie0, z_tie1, mi["teak"])
        if z_peak_safe > z_tie1 + 1.0:
            add_box(bm, tx - 0.24, tx + 0.24, -0.26, 0.26, z_tie1 + 0.02, z_peak_safe, mi["teak"])
            add_beam(bm, (tx, -y_span + 0.30, z_eave_s), (tx, -0.28, z_peak_safe - 0.18), 0.34, 0.40, mi["teak"])
            add_beam(bm, (tx,  y_span - 0.30, z_eave_s), (tx,  0.28, z_peak_safe - 0.18), 0.34, 0.40, mi["teak"])
            mid_y = y_span * 0.42
            mid_z = z_eave_s + (z_peak_safe - 0.18 - z_eave_s) * 0.55 - 0.20
            add_beam(bm, (tx, -0.28, z_tie1 + 0.32), (tx, -mid_y, mid_z), 0.22, 0.26, mi["teak"])
            add_beam(bm, (tx,  0.28, z_tie1 + 0.32), (tx,  mid_y, mid_z), 0.22, 0.26, mi["teak"])
            cy_c = y_span * 0.38
            if mid_z > z_tie1 + 2.0:
                add_box(bm, tx - 0.15, tx + 0.15, -cy_c, cy_c, mid_z - 0.32, mid_z + 0.02, mi["teak"])

    # Heavy ridge beam (molo) spanning central trusses (clamped safely below roof ridge!)
    z_molo = M_RIDGE_Z - M_ROOF_THICK - 0.58
    add_box(bm, -6.70, 6.70, -0.30, 0.30, z_molo - 0.56, z_molo, mi["teak"])

    # Longitudinal purlins (gording) safely clamped short of East/West hip slopes!
    for py_abs in (6.4, 12.2):
        y_out = py_abs + 0.24
        zp = main_roof_z(0.0, y_out) - M_ROOF_THICK - 0.52
        t_req = (M_RIDGE_Z - (zp + M_ROOF_THICK + 0.50)) / (M_RIDGE_Z - M_EAVE_Z)
        half_x = max(2.0, M_RX1 + t_req * (M_EX1 - M_RX1) - 1.00)
        for sgn in (-1, 1):
            add_box(bm, -half_x, half_x, sgn * py_abs - 0.20, sgn * py_abs + 0.20, zp - 0.38, zp, mi["teak"])

    # Exposed jack rafters lining Main Hall vaulted ceiling (Ruang Tamu drama!)
    slope_y_over_x = (M_EY1 - M_RY) / (M_EX1 - M_RX1)
    for rx in range(-16, 18, 4):
        y_hip = max(0.0, (abs(rx) - M_RX1) * slope_y_over_x)
        y_start = max(1.0, y_hip + 1.0)
        y_end = 16.00
        if y_end > y_start + 0.8:
            for sgn in (-1, 1):
                z_top_r = main_roof_z(rx, sgn * y_start) - M_ROOF_THICK - 0.48
                z_bot_r = main_roof_z(rx, sgn * y_end) - M_ROOF_THICK - 0.48
                if z_top_r > z_bot_r + 0.2:
                    add_beam(bm, (rx, sgn * y_end, z_bot_r), (rx, sgn * y_start, z_top_r), 0.18, 0.22, mi["warm_wood"])
    slope_x_over_y = (M_EX1 - M_RX1) / (M_EY1 - M_RY)
    for ry in (-12, -8, -4, 0, 4, 8, 12):
        x_hip = M_RX1 + abs(ry) * slope_x_over_y
        x_start = x_hip + 1.0
        x_end = 19.00
        if x_end > x_start + 0.8:
            for sgn in (-1, 1):
                z_top_r = main_roof_z(sgn * x_start, ry) - M_ROOF_THICK - 0.48
                z_bot_r = main_roof_z(sgn * x_end, ry) - M_ROOF_THICK - 0.48
                if z_top_r > z_bot_r + 0.2:
                    add_beam(bm, (sgn * x_end, ry, z_bot_r), (sgn * x_start, ry, z_top_r), 0.18, 0.22, mi["warm_wood"])

    # 2. Framed Residential Plafon Ceiling over Kamar Belakang (X:+0.9..+19.4, Y:+4.4..+16.4, Z=13.06..13.24)
    # Gives cozy bedroom enclosure + crisp teak lis plafon grid battens!
    add_box(bm, INT_X + 0.42, MX1 - 0.56, INT_Y + 0.42, MY1 - 0.56, 13.07, 13.25, mi["plafon_cream"])
    for gx in (5.0, 9.8, 14.6):
        add_box(bm, gx - 0.10, gx + 0.10, INT_Y + 0.44, MY1 - 0.58, 12.97, 13.06, mi["teak"])
    for gy in (8.3, 12.3):
        add_box(bm, INT_X + 0.44, MX1 - 0.58, gy - 0.10, gy + 0.10, 12.96, 13.05, mi["teak"])

    # 3. West Wing (Dapur) exposed overhead tie-beams & rafters (clamped strictly BELOW wing_roof_z!)
    wz_tie0, wz_tie1 = WING_WALL_TOP - 0.62, WING_WALL_TOP - 0.18  # 10.88 .. 11.32
    for tx in (-35.0, -30.0, -25.0):
        add_box(bm, tx - 0.24, tx + 0.24, WY0 + 0.54, WY1 - 0.54, wz_tie0, wz_tie1, mi["teak"])
        wz_pk = wing_roof_z(tx, W_RY) - W_ROOF_THICK - 0.42
        if wz_pk > wz_tie1 + 0.6:
            add_box(bm, tx - 0.18, tx + 0.18, W_RY - 0.18, W_RY + 0.18, wz_tie1 + 0.02, wz_pk, mi["teak"])
            add_beam(bm, (tx, WY0 + 0.90, wz_tie1 + 0.04), (tx, W_RY - 0.20, wz_pk - 0.12), 0.20, 0.24, mi["teak"])
            add_beam(bm, (tx, WY1 - 0.90, wz_tie1 + 0.04), (tx, W_RY + 0.20, wz_pk - 0.12), 0.20, 0.24, mi["teak"])
    # Subtle longitudinal timber tie rail in Dapur
    wz_molo = W_RIDGE_Z - W_ROOF_THICK - 0.44
    add_box(bm, -30.80, -21.00, W_RY - 0.20, W_RY + 0.20, wz_molo - 0.36, wz_molo, mi["teak"])

    return finalize_mesh("d01_roof_trusses", bm, mats)


def build_roof_main(mats, mi):
    """Classic 4-slope Javanese Limasan terracotta clay roof + lower front veranda skirt roof:
    - Stepped 3D genteng tile courses & chamfered kerpus caps (dedicated genteng_rib material!)
    - Subtle traditional Javanese clay kemuncak finials at ridge ends
    - Exposed usuk rafter tails, dark teak fascia (lisplang), eaves frieze closing wall-top to roof underside."""
    bm = bmesh.new()

    # 1. Exact 4-slope Limasan Main Roof Plates (zero coplanar intersections!)
    add_quad_slab(bm, (M_EX0, M_EY0, M_EAVE_Z), (M_EX1, M_EY0, M_EAVE_Z), (M_RX1, M_RY, M_RIDGE_Z), (M_RX0, M_RY, M_RIDGE_Z), M_ROOF_THICK, mi["genteng"])
    add_quad_slab(bm, (M_EX1, M_EY1, M_EAVE_Z), (M_EX0, M_EY1, M_EAVE_Z), (M_RX0, M_RY, M_RIDGE_Z), (M_RX1, M_RY, M_RIDGE_Z), M_ROOF_THICK, mi["genteng"])
    add_tri_slab(bm, (M_EX0, M_EY1, M_EAVE_Z), (M_EX0, M_EY0, M_EAVE_Z), (M_RX0, M_RY, M_RIDGE_Z), M_ROOF_THICK, mi["genteng"])
    add_tri_slab(bm, (M_EX1, M_EY0, M_EAVE_Z), (M_EX1, M_EY1, M_EAVE_Z), (M_RX1, M_RY, M_RIDGE_Z), M_ROOF_THICK, mi["genteng"])

    # 2. Ridge Cap (Molo / Kerpus) + 4 Diagonal Hip Caps + Traditional Clay End Finials (Kemuncak)!
    add_box(bm, M_RX0 - 0.36, M_RX1 + 0.36, M_RY - 0.46, M_RY + 0.46, M_RIDGE_Z - 0.14, M_RIDGE_Z + 0.46, mi["genteng_rib"])
    add_box(bm, M_RX0 - 0.46, M_RX1 + 0.46, M_RY - 0.24, M_RY + 0.24, M_RIDGE_Z + 0.47, M_RIDGE_Z + 0.70, mi["genteng_rib"])
    for fx in (M_RX0 - 0.20, M_RX1 + 0.20):
        add_frustum(bm, fx, M_RY, M_RIDGE_Z + 0.71, M_RIDGE_Z + 1.06, 0.32, 0.32, 0.16, 0.16, mi["genteng_rib"])
        add_box(bm, fx - 0.22, fx + 0.22, M_RY - 0.22, M_RY + 0.22, M_RIDGE_Z + 1.07, M_RIDGE_Z + 1.24, mi["genteng_rib"])
    for p_eave, p_ridge in [
        ((M_EX0, M_EY0, M_EAVE_Z + 0.16), (M_RX0, M_RY, M_RIDGE_Z + 0.14)),
        ((M_EX1, M_EY0, M_EAVE_Z + 0.16), (M_RX1, M_RY, M_RIDGE_Z + 0.14)),
        ((M_EX0, M_EY1, M_EAVE_Z + 0.16), (M_RX0, M_RY, M_RIDGE_Z + 0.14)),
        ((M_EX1, M_EY1, M_EAVE_Z + 0.16), (M_RX1, M_RY, M_RIDGE_Z + 0.14)),
    ]:
        add_beam(bm, p_eave, p_ridge, 0.56, 0.48, mi["genteng_rib"])

    # 3. 3D Stepped Horizontal Genteng Tile Courses (pulled 0.28 inward from hip beams -> zero overlap!)
    n_courses = 10
    for i in range(1, n_courses):
        t = i / float(n_courses)
        cz = M_EAVE_Z + (M_RIDGE_Z - M_EAVE_Z) * t
        cx0 = M_EX0 + (M_RX0 - M_EX0) * t
        cx1 = M_EX1 + (M_RX1 - M_EX1) * t
        cy0 = M_EY0 + (M_RY - M_EY0) * t
        cy1 = M_EY1 + (M_RY - M_EY1) * t
        add_box(bm, cx0 + 0.30, cx1 - 0.30, cy0 - 0.13, cy0 + 0.13, cz - 0.10, cz + 0.14, mi["genteng_rib"])
        add_box(bm, cx0 + 0.30, cx1 - 0.30, cy1 - 0.13, cy1 + 0.13, cz - 0.10, cz + 0.14, mi["genteng_rib"])
        add_box(bm, cx0 - 0.13, cx0 + 0.13, cy0 + 0.30, cy1 - 0.30, cz - 0.10, cz + 0.14, mi["genteng_rib"])
        add_box(bm, cx1 - 0.13, cx1 + 0.13, cy0 + 0.30, cy1 - 0.30, cz - 0.10, cz + 0.14, mi["genteng_rib"])

    # 4. Dark Teak Fascia Boards (Lisplang — bottom Z = 14.80 > Wing cap 14.64!)
    f_z0, f_z1 = M_EAVE_Z - 0.60, M_EAVE_Z + 0.04
    add_box(bm, M_EX0 - 0.14, M_EX1 + 0.14, M_EY0 - 0.16, M_EY0 + 0.12, f_z0, f_z1, mi["teak"])
    add_box(bm, M_EX0 - 0.14, M_EX1 + 0.14, M_EY1 - 0.12, M_EY1 + 0.16, f_z0, f_z1, mi["teak"])
    add_box(bm, M_EX0 - 0.16, M_EX0 + 0.12, M_EY0 + 0.14, M_EY1 - 0.14, f_z0, f_z1, mi["teak"])
    add_box(bm, M_EX1 - 0.12, M_EX1 + 0.16, M_EY0 + 0.14, M_EY1 - 0.14, f_z0, f_z1, mi["teak"])

    # Exposed Usuk Rafter Tails under all 4 Main Eaves!
    for ux in range(-20, 21, 3):
        add_beam(bm, (ux, M_EY0 + 0.14, M_EAVE_Z - 0.44), (ux, MY0 - 0.50, M_EAVE_Z + 0.72), 0.18, 0.24, mi["teak"])
        add_beam(bm, (ux, M_EY1 - 0.14, M_EAVE_Z - 0.44), (ux, MY1 + 0.50, M_EAVE_Z + 0.72), 0.18, 0.24, mi["teak"])
    for uy in range(-16, 17, 3):
        add_beam(bm, (M_EX0 + 0.14, uy, M_EAVE_Z - 0.44), (MX0 - 0.50, uy, M_EAVE_Z + 0.80), 0.18, 0.24, mi["teak"])
        add_beam(bm, (M_EX1 - 0.14, uy, M_EAVE_Z - 0.44), (MX1 + 0.50, uy, M_EAVE_Z + 0.80), 0.18, 0.24, mi["teak"])

    # 5. Upper Eaves Frieze Box sealing Main wall top (13.50) to roof underside (~16.05) -> ZERO sky leaks!
    add_box(bm, MX0 - 0.48, MX1 + 0.48, MY0 - 0.48, MY0 + 0.48, MAIN_WALL_TOP + 0.01, 15.96, mi["plaster"])
    add_box(bm, MX0 - 0.48, MX1 + 0.48, MY1 - 0.48, MY1 + 0.48, MAIN_WALL_TOP + 0.01, 15.96, mi["plaster"])
    add_box(bm, MX0 - 0.48, MX0 + 0.48, MY0 + 0.50, MY1 - 0.50, MAIN_WALL_TOP + 0.01, 15.96, mi["plaster"])
    add_box(bm, MX1 - 0.48, MX1 + 0.48, MY0 + 0.50, MY1 - 0.50, MAIN_WALL_TOP + 0.01, 15.96, mi["plaster"])
    # Decorative slim teak eaves belt band right around top of frieze!
    add_box(bm, MX0 - 0.56, MX1 + 0.56, MY0 - 0.56, MY0 - 0.49, 13.52, 13.86, mi["teak"])
    add_box(bm, MX0 - 0.56, MX1 + 0.56, MY1 + 0.49, MY1 + 0.56, 13.52, 13.86, mi["teak"])
    add_box(bm, MX0 - 0.56, MX0 - 0.49, MY0 - 0.48, MY1 + 0.48, 13.52, 13.86, mi["teak"])
    add_box(bm, MX1 + 0.49, MX1 + 0.56, MY0 - 0.48, MY1 + 0.48, 13.52, 13.86, mi["teak"])

    # 6. Lower Covered Front Veranda Terracotta Skirt Roof (emper Limasan!)
    add_sloped_slab_y(bm, P_X0, P_X1, P_Y_BOT, P_Z_BOT, P_Y_TOP, P_Z_TOP, P_ROOF_THICK, mi["genteng"])
    for i in range(1, 5):
        t = i / 5.0
        py = P_Y_BOT + (P_Y_TOP - P_Y_BOT) * t
        pz = P_Z_BOT + (P_Z_TOP - P_Z_BOT) * t
        add_box(bm, P_X0 + 0.08, P_X1 - 0.08, py - 0.12, py + 0.12, pz - 0.08, pz + 0.12, mi["genteng_rib"])
    # Porch fascia (lisplang), side bargeboards & wall flashing ledger
    add_box(bm, P_X0 - 0.14, P_X1 + 0.14, P_Y_BOT - 0.18, P_Y_BOT + 0.08, P_Z_BOT - 0.48, P_Z_BOT + 0.04, mi["teak"])
    for sx in (P_X0 + 0.14, P_X1 - 0.14):
        add_beam(bm, (sx, P_Y_BOT + 0.12, P_Z_BOT - 0.14), (sx, P_Y_TOP - 0.14, P_Z_TOP - 0.14), 0.22, 0.36, mi["teak"])
    add_box(bm, P_X0 - 0.08, P_X1 + 0.08, P_Y_TOP - 0.16, P_Y_TOP - 0.02, P_Z_TOP - 0.02, P_Z_TOP + 0.26, mi["teak"])
    for ux in range(-17, 18, 3):
        add_beam(bm, (ux, P_Y_BOT + 0.12, P_Z_BOT - 0.32), (ux, P_Y_TOP - 0.16, P_Z_TOP - 0.36), 0.16, 0.20, mi["teak"])

    return finalize_mesh("d01_roof_main", bm, mats)


def build_roof_wing(mats, mi):
    """West Wing 3-slope hipped terracotta roof (flush at X = -20.56, cap top 14.64 < 14.80 Main fascia!)."""
    bm = bmesh.new()

    add_quad_slab(bm, (W_EX0, W_EY0, W_EAVE_Z), (W_EX1, W_EY0, W_EAVE_Z), (W_RX1, W_RY, W_RIDGE_Z), (W_RX0, W_RY, W_RIDGE_Z), W_ROOF_THICK, mi["genteng"])
    add_quad_slab(bm, (W_EX1, W_EY1, W_EAVE_Z), (W_EX0, W_EY1, W_EAVE_Z), (W_RX0, W_RY, W_RIDGE_Z), (W_RX1, W_RY, W_RIDGE_Z), W_ROOF_THICK, mi["genteng"])
    add_tri_slab(bm, (W_EX0, W_EY1, W_EAVE_Z), (W_EX0, W_EY0, W_EAVE_Z), (W_RX0, W_RY, W_RIDGE_Z), W_ROOF_THICK, mi["genteng"])

    # Ridge cap + 2 West hip caps (dedicated genteng_rib!)
    add_box(bm, W_RX0 - 0.24, W_EX1 - 0.02, W_RY - 0.38, W_RY + 0.38, W_RIDGE_Z - 0.12, W_RIDGE_Z + 0.30, mi["genteng_rib"])
    for p_eave in ((W_EX0, W_EY0, W_EAVE_Z + 0.14), (W_EX0, W_EY1, W_EAVE_Z + 0.14)):
        add_beam(bm, p_eave, (W_RX0, W_RY, W_RIDGE_Z + 0.10), 0.44, 0.38, mi["genteng_rib"])
    # Stepped 3D tile courses
    for i in range(1, 6):
        t = i / 6.0
        cz = W_EAVE_Z + (W_RIDGE_Z - W_EAVE_Z) * t
        cx0 = W_EX0 + (W_RX0 - W_EX0) * t
        cy0 = W_EY0 + (W_RY - W_EY0) * t
        cy1 = W_EY1 + (W_RY - W_EY1) * t
        add_box(bm, cx0 + 0.26, W_EX1 - 0.06, cy0 - 0.11, cy0 + 0.11, cz - 0.08, cz + 0.12, mi["genteng_rib"])
        add_box(bm, cx0 + 0.26, W_EX1 - 0.06, cy1 - 0.11, cy1 + 0.11, cz - 0.08, cz + 0.12, mi["genteng_rib"])
        add_box(bm, cx0 - 0.11, cx0 + 0.11, cy0 + 0.26, cy1 - 0.26, cz - 0.08, cz + 0.12, mi["genteng_rib"])

    # Dark teak fascia (lisplang)
    wf0, wf1 = W_EAVE_Z - 0.52, W_EAVE_Z + 0.04
    add_box(bm, W_EX0 - 0.14, W_EX1 - 0.02, W_EY0 - 0.14, W_EY0 + 0.10, wf0, wf1, mi["teak"])
    add_box(bm, W_EX0 - 0.14, W_EX1 - 0.02, W_EY1 - 0.10, W_EY1 + 0.14, wf0, wf1, mi["teak"])
    add_box(bm, W_EX0 - 0.14, W_EX0 + 0.10, W_EY0 + 0.12, W_EY1 - 0.12, wf0, wf1, mi["teak"])
    # Wall flashing ledger against Main Hall West wall
    add_box(bm, W_EX1 - 0.16, W_EX1 - 0.02, WY0 - 0.50, WY1 + 0.50, W_EAVE_Z + 0.28, W_EAVE_Z + 0.56, mi["teak"])
    # Exposed usuk rafter tails
    for ux in range(-39, -21, 3):
        add_beam(bm, (ux, W_EY0 + 0.12, W_EAVE_Z - 0.36), (ux, WY0 - 0.45, W_EAVE_Z + 0.22), 0.16, 0.20, mi["teak"])
        add_beam(bm, (ux, W_EY1 - 0.12, W_EAVE_Z - 0.36), (ux, WY1 + 0.45, W_EAVE_Z + 0.22), 0.16, 0.20, mi["teak"])
    for uy in range(-4, 17, 3):
        add_beam(bm, (W_EX0 + 0.12, uy, W_EAVE_Z - 0.36), (WX0 - 0.45, uy, W_EAVE_Z + 0.24), 0.16, 0.20, mi["teak"])

    # Slim wall-top collar seal (11.50..11.62) — closes any tiny daylight slit!
    add_box(bm, WX0 - 0.46, W_EX1 - 0.02, WY0 - 0.46, WY0 + 0.46, WING_WALL_TOP + 0.01, WING_WALL_TOP + 0.11, mi["teak"])
    add_box(bm, WX0 - 0.46, W_EX1 - 0.02, WY1 - 0.46, WY1 + 0.46, WING_WALL_TOP + 0.01, WING_WALL_TOP + 0.11, mi["teak"])
    add_box(bm, WX0 - 0.46, WX0 + 0.46, WY0 + 0.48, WY1 - 0.48, WING_WALL_TOP + 0.01, WING_WALL_TOP + 0.11, mi["teak"])

    return finalize_mesh("d01_roof_wing", bm, mats)


def build_windows_trim(mats, mi):
    """9 Classic Javanese residential horizontal-louvered krepyak double-shutter windows
    with slender wooden mullions & transom bars (NO glass baked!), front door bovenlicht grille,
    2 rear kitchen lubang angin vents, and moulded interior archway casing + knee braces!"""
    bm = bmesh.new()
    ht = EXT_T * 0.5 + 0.10  # 0.60

    # 1. Residential Krepyak Windows (open double shutters with REAL horizontal louver slats!)
    ft = 0.22
    for (axis, coord, c, w, z0, z1, out_s, _) in WINDOWS:
        a0, a1 = c - w * 0.5, c + w * 0.5

        def _wbox(s0, s1, d0, d1, bz0, bz1, m_idx=mi["teak"]):
            if axis == "Y":
                add_box(bm, s0, s1, coord + d0, coord + d1, bz0, bz1, m_idx)
            else:
                add_box(bm, coord + d0, coord + d1, s0, s1, bz0, bz1, m_idx)

        # Moulded window casing (jambs inset vs sill/header -> zero Z-fighting!)
        _wbox(a0, a0 + ft, -ht + 0.03, ht - 0.03, z0 + ft + 0.01, z1 - ft - 0.01)
        _wbox(a1 - ft, a1, -ht + 0.03, ht - 0.03, z0 + ft + 0.01, z1 - ft - 0.01)
        _wbox(a0 - 0.22, a1 + 0.22, -ht - 0.14, ht + 0.14, z0 - 0.14, z0 + ft)
        _wbox(a0 - 0.18, a1 + 0.18, -ht - 0.10, ht + 0.10, z1 - ft, z1 + 0.14)

        # Slender wooden center mullion + upper transom + thin horizontal muntins (open — NO glass!)
        _wbox(c - 0.08, c + 0.08, -0.16, 0.16, z0 + ft + 0.01, z1 - ft - 0.01, mi["teak"])
        z_tr = z1 - 0.92
        _wbox(a0 + ft + 0.01, c - 0.09, -0.12, 0.12, z_tr - 0.07, z_tr + 0.07, mi["teak"])
        _wbox(c + 0.09, a1 - ft - 0.01, -0.12, 0.12, z_tr - 0.07, z_tr + 0.07, mi["teak"])
        # Single slender mid-pane horizontal muntin
        zm = (z0 + ft + z_tr - 0.07) * 0.5
        _wbox(a0 + ft + 0.01, c - 0.09, -0.07, 0.07, zm - 0.045, zm + 0.045, mi["warm_wood"])
        _wbox(c + 0.09, a1 - ft - 0.01, -0.07, 0.07, zm - 0.045, zm + 0.045, mi["warm_wood"])

        # Open double-leaf horizontal-louvered KREPYAK shutters flanking left & right outside wall!
        sh_w = (w - 0.16) * 0.48
        sh_d0 = out_s * (ht + 0.03)
        sh_d1 = out_s * (ht + 0.21)
        d_lo, d_hi = min(sh_d0, sh_d1), max(sh_d0, sh_d1)
        d_mid = (d_lo + d_hi) * 0.5
        st_w = 0.22
        for (sa, sb) in [(a0 - sh_w - 0.08, a0 - 0.08), (a1 + 0.08, a1 + sh_w + 0.08)]:
            # Outer stiles
            _wbox(sa, sa + st_w, d_lo, d_hi, z0 + 0.10, z1 - 0.10, mi["teak"])
            _wbox(sb - st_w, sb, d_lo, d_hi, z0 + 0.10, z1 - 0.10, mi["teak"])
            # Top & bottom rails (inset slightly between stiles!)
            _wbox(sa + st_w + 0.01, sb - st_w - 0.01, d_lo + 0.01, d_hi - 0.01, z0 + 0.12, z0 + 0.44, mi["teak"])
            _wbox(sa + st_w + 0.01, sb - st_w - 0.01, d_lo + 0.01, d_hi - 0.01, z1 - 0.44, z1 - 0.12, mi["teak"])
            # Real tilted horizontal krepyak louver slats inside shutter frame (6 slats per leaf!)
            n_louver = 6
            lz_bot, lz_top = z0 + 0.52, z1 - 0.52
            for k in range(n_louver):
                zc = lz_bot + (lz_top - lz_bot) * ((k + 0.5) / n_louver)
                tilt = 32.0 if out_s < 0 else -32.0
                add_slat_tilted(bm, axis, coord + d_mid, sa + st_w + 0.02, sb - st_w - 0.02, zc, 0.20, 0.065, tilt, mi["warm_wood"])

    # 2. High Bovenlicht / Lubang Angin Vents (Front door transom + 2 Rear Kitchen vents)
    vft = 0.14
    for (axis, coord, s0, s1, z0, z1) in VENTS:
        add_box(bm, s0, s0 + vft, coord - ht + 0.04, coord + ht - 0.04, z0 + vft + 0.01, z1 - vft - 0.01, mi["teak"])
        add_box(bm, s1 - vft, s1, coord - ht + 0.04, coord + ht - 0.04, z0 + vft + 0.01, z1 - vft - 0.01, mi["teak"])
        add_box(bm, s0 - 0.08, s1 + 0.08, coord - ht - 0.04, coord + ht + 0.04, z0 - 0.05, z0 + vft, mi["teak"])
        add_box(bm, s0 - 0.08, s1 + 0.08, coord - ht - 0.04, coord + ht + 0.04, z1 - vft, z1 + 0.05, mi["teak"])
        # Classic residential vertical slim bars (bovenlicht) or horizontal louvers (kitchen)
        if abs(coord - MY0) < 0.1:
            n_bars = 7
            for k in range(1, n_bars):
                bx = s0 + (s1 - s0) * (k / n_bars)
                add_box(bm, bx - 0.055, bx + 0.055, coord - 0.16, coord + 0.16, z0 + vft + 0.01, z1 - vft - 0.01, mi["warm_wood"])
        else:
            for k in range(3):
                zc = z0 + vft + (z1 - z0 - 2 * vft) * ((k + 0.5) / 3.0)
                add_slat_tilted(bm, axis, coord, s0 + vft + 0.02, s1 - vft - 0.02, zc, 0.56, 0.08, -30.0, mi["warm_wood"])

    # 3. Heavy Moulded Dark Teak Interior Archway Casing + Knee Braces (X = -20.0, Y = +6.0, 7.5W x 9.0H)
    # Inset inner jamb faces by 0.04 inside cutout so zero coplanar overlap with wall edge!
    ay0, ay1 = ARCH_Y - ARCH_W * 0.5, ARCH_Y + ARCH_W * 0.5
    w_ht = EXT_T * 0.5
    add_box(bm, MX0 - w_ht - 0.16, MX0 + w_ht + 0.16, ay0 - 0.40, ay0 + 0.04, DECK_Z + 0.01, DECK_Z + ARCH_H - 0.03, mi["teak"])
    add_box(bm, MX0 - w_ht - 0.16, MX0 + w_ht + 0.16, ay1 - 0.04, ay1 + 0.40, DECK_Z + 0.01, DECK_Z + ARCH_H - 0.03, mi["teak"])
    add_box(bm, MX0 - w_ht - 0.18, MX0 + w_ht + 0.18, ay0 - 0.48, ay1 + 0.48, DECK_Z + ARCH_H - 0.04, DECK_Z + ARCH_H + 0.44, mi["teak"])
    add_beam(bm, (MX0, ay0 + 0.04, DECK_Z + ARCH_H - 1.45), (MX0, ay0 + 1.45, DECK_Z + ARCH_H - 0.06), 0.34, 0.26, mi["teak"])
    add_beam(bm, (MX0, ay1 - 0.04, DECK_Z + ARCH_H - 1.45), (MX0, ay1 - 1.45, DECK_Z + ARCH_H - 0.06), 0.34, 0.26, mi["teak"])

    return finalize_mesh("d01_windows_trim", bm, mats)


# =============================================================================
# CYCLES PBR BAKING (Color, Roughness, Normal — ALL Metallic = 0.0 Matte!)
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
    scene.render.threads = 4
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
# CYCLES MULTI-ANGLE PREVIEW RENDERS (threads=4, samples=20)
# =============================================================================
def render_cycles_previews():
    kl.ensure_dir(PREV_DIR)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    scene.cycles.samples = 20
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

    # 1. Front 3/4 (veranda, Main Limasan roof, West Wing L-silhouette, brick dado + cream plaster!)
    _snap("ext_front_3q.png", (-58.0, -68.0, 24.0), (-9.0, -1.0, 10.5), lens=32.0)
    # 2. Rear 3/4 (North/East windows, West Wing rear kitchen door + concrete steps!)
    _snap("ext_rear_3q.png", (52.0, 62.0, 23.0), (-9.0, 2.0, 10.0), lens=32.0)
    # 3. Top-Down Roof Overview (Limasan hips, clay finials, wing-to-main seam, veranda skirt!)
    _snap("ext_top_roof.png", (-10.0, -18.0, 92.0), (-10.0, 1.0, 10.0), lens=32.0)
    # 4. Close-up Porch / Umpak / Krepyak Horizontal Shutters / Door Cutout
    _snap("closeup_porch_shutter.png", (-16.0, -34.0, 9.2), (-4.0, -17.0, 7.2), lens=34.0)

    # Temporary warm interior practical lights so trusses, rooms & archway read clearly
    int_lights = []
    for lx, ly, lz, energy in [
        (-8.0, -5.0, 11.8, 360.0),
        (10.0, -6.0, 11.5, 280.0),
        (10.0, 10.5, 11.0, 260.0),
        (-30.0, 6.0, 9.8, 340.0),
        (-4.0, 0.0, 18.8, 440.0),   # Illuminates vaulted kuda-kuda roof trusses!
    ]:
        ld = bpy.data.lights.new("IntQA", type="POINT")
        ld.energy = energy
        ld.color = (1.0, 0.87, 0.70)
        lo = bpy.data.objects.new("IntQA", ld)
        lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo)
        int_lights.append(lo)

    # 5. Interior Ruang Tamu (looking toward bedroom alcove doorway, archway into Dapur, & kuda-kuda trusses!)
    _snap("int_ruang_tamu.png", (15.5, -13.5, 7.4), (-14.0, 7.0, 8.8), lens=20.0)
    # 6. Interior West Wing Dapur (rear kitchen door, hearth bench, West window & archway back to Ruang Tamu!)
    _snap("int_wing_dapur.png", (-37.0, -2.5, 6.8), (-25.0, 10.5, 6.4), lens=21.0)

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
    scene.render.threads = 4

    mats, mi = make_materials()

    plinth = build_plinth_floor(mats, mi)
    veranda = build_veranda(mats, mi)
    wall_f, wall_b, wall_l, wall_r, wing_walls = build_exterior_walls(mats, mi)
    int_parts = build_int_partitions(mats, mi)
    trusses = build_roof_trusses(mats, mi)
    roof_main = build_roof_main(mats, mi)
    roof_wing = build_roof_wing(mats, mi)
    windows_trim = build_windows_trim(mats, mi)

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
        (1024, windows_trim),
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
    print(f"[D01 TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

    # Automated Roof-Clearance Check (0 beams/partitions poking above roof undersides!)
    roof_viols = audit_roof_clearance(trusses, int_parts)
    print(f"[ROOF CLEARANCE AUDIT] violations = {len(roof_viols)}")
    for rv in roof_viols[:20]:
        print("  [ROOF CLIP]", rv)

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
            "kit_match": "Door_Single_Panel_1996",
            "cutout_studs": [DOOR_W, DOOR_H],
            "blender_center_studs": [FRONT_DOOR_X, MY0, DECK_Z + DOOR_H * 0.5],
            "roblox_center_studs": _b2r([FRONT_DOOR_X, MY0, DECK_Z + DOOR_H * 0.5]),
            "roblox_floor_center_studs": _b2r([FRONT_DOOR_X, MY0, DECK_Z]),
            "wall_thickness_studs": EXT_T,
            "normal_out_roblox": [0, 0, 1],
        },
        "rear_kitchen_door": {
            "kit_match": "Door_Wood_Plank_1996",
            "cutout_studs": [DOOR_W, DOOR_H],
            "blender_center_studs": [REAR_DOOR_X, WY1, DECK_Z + DOOR_H * 0.5],
            "roblox_center_studs": _b2r([REAR_DOOR_X, WY1, DECK_Z + DOOR_H * 0.5]),
            "roblox_floor_center_studs": _b2r([REAR_DOOR_X, WY1, DECK_Z]),
            "wall_thickness_studs": EXT_T,
            "normal_out_roblox": [0, 0, -1],
        },
        "interior_bedroom_door": {
            "kit_match": "Door_Single_Panel_1996",
            "cutout_studs": [DOOR_W, DOOR_H],
            "blender_center_studs": [BED_DOOR_X, INT_Y, DECK_Z + DOOR_H * 0.5],
            "roblox_center_studs": _b2r([BED_DOOR_X, INT_Y, DECK_Z + DOOR_H * 0.5]),
            "roblox_floor_center_studs": _b2r([BED_DOOR_X, INT_Y, DECK_Z]),
            "wall_thickness_studs": INT_T,
            "normal_out_roblox": [0, 0, 1],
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

    # Overcast Neutral Dusk-Matched QA Lighting
    world = bpy.data.worlds.new("D01PreviewWorld")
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
            print(f"[BAKING] {obj.name} ({res}px, matte metallic=0.0)...")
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
        print(f"[D01 GLB EXPORTED] {GLB_OUT} ({size_mb:.2f} MB)")

    render_cycles_previews()
    kl.ensure_dir(os.path.dirname(BLEND_OUT))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[D01 SAVED] {BLEND_OUT}")

    kl.write_meta({
        "asset": "d01_rumah_limasan_barat",
        "totalTriangles": total_tris,
        "parts": stats,
        "roofClearanceViolations": len(roof_viols),
        "coplanarOverlaps": len(overlaps),
        "bboxBlenderStuds": {"min": bbox_min, "max": bbox_max, "size": bbox_size, "center": bbox_ctr},
        "footprintBlenderStuds": {
            "mainHouse": {"x": [MX0, MX1], "y": [MY0, MY1], "deckZ": DECK_Z, "wallTopZ": MAIN_WALL_TOP},
            "westWing": {"x": [WX0, WX1], "y": [WY0, WY1], "deckZ": VERANDA_Z, "wallTopZ": WING_WALL_TOP},
            "veranda": {"x": [PX0, PX1], "y": [PY0, PY1], "deckZ": VERANDA_Z},
        },
        "doorways": doorways,
        "scaleStudToMeter": STUD,
        "blendPath": BLEND_OUT,
        "glbPath": GLB_OUT,
        "textureDir": TEX_DIR,
        "previewDir": PREV_DIR,
    }, META_OUT)
    print(f"[D01 META SAVED] {META_OUT}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    build_all(do_bake=do_bake)
