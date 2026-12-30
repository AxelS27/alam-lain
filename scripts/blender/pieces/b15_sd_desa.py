"""
B15 — SD Desa (1996 Rural Central Java Courtyard Elementary School / SD Inpres)
==============================================================================
Authoritative Recipe for Desa Jagad Liya (1996) — Steam-quality 2048px PBR.
Matches docs/concept/ref_3d_sd_desa.jpg architectural style:
  - U-Shape rectangular courtyard layout (70W x 56D studs) with an open
    Halaman Tengah / Lapangan Upacara + Tiang Bendera pedestal in the center!
  - Continuous covered inner walkway (Selasar) with cream concrete columns &
    lower lean-to terracotta tiled roof wrapping all 3 wings.
  - 3 Connected Wings (ZERO exterior back/side doors, ZERO interior pillars):
      * Left Wing  (X: -35..-17, Y: -22..+10): Ruang Guru (front) + Toilet/WC (back-left)
      * Back Wing  (X: -23..+23, Y: +10..+28): Kelas 1 (left) + Kelas 2 (right, Loker Laras)
      * Right Wing (X: +17..+35, Y: -22..+10): Kelas 3 / Perpustakaan
  - Every doorway cutout is standardized 5.10W x 8.25H for reusable Studio doors.
  - Baked-in 1996 school fixtures: Papan Tulis Kapur, Meja & Bangku Kayu SD,
    Meja Guru, Rak Buku, Loker Laras, WC Bak Air & Sekat, Tiang Bendera.
"""

import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = 0.28  # 1 stud = 0.28m

ROOT_DIR = os.path.abspath(os.path.join(BLENDER_DIR, "..", ".."))
BUILD_DIR = os.path.join(ROOT_DIR, "build")
TEX_DIR = os.path.join(BUILD_DIR, "textures", "b15_sd_desa")
PREV_DIR = os.path.join(BUILD_DIR, "previews", "b15_sd_desa")
MESH_DIR = os.path.join(BUILD_DIR, "meshes")
BLEND_OUT = os.path.join(BUILD_DIR, "b15_sd_desa_master.blend")

# =============================================================================
# DIMENSIONS (IN STUDS) — U-SHAPE COURTYARD SD INPRES 1996
# =============================================================================
# Overall Footprint: X[-35..+35] (70W), Y[-24..+28] (52D)
# Front opening faces -Y (mapped to +X in Studio).
X_OUT_L, X_OUT_R = -35.0, 35.0
X_IN_L,  X_IN_R  = -17.0, 17.0    # Inner wing walls facing courtyard (34W courtyard)
X_SEL_L, X_SEL_R = -12.0, 12.0    # Inner selasar edge (5-stud covered walkway, 24W open yard)

Y_FRONT_WING = -22.0              # Front face of Left & Right wings
Y_BACK_IN    =  10.0              # Courtyard-facing wall of Back wing
Y_BACK_SEL   =   5.0              # Selasar edge in front of Back wing
Y_BACK_OUT   =  28.0              # Rear exterior wall of Back wing (18D back wing)

DECK_Z   = 1.80                   # Plinth floor height (low rural school foundation)
WALL_TOP = 13.80                  # Ceiling height (12.0 studs clear headroom)
EXT_T    = 1.00
INT_T    = 0.75

# Standardized Single Classroom Door Cutouts (5.10W x 8.25H) — ALL facing inner selasar!
DOOR_W, DOOR_H = 5.10, 8.25
WIN_W, WIN_H, WIN_SILL = 5.40, 5.50, 5.20
VENT_W, VENT_H, VENT_SILL = 4.60, 2.00, 9.80

# Wing Partitions:
# Left Wing (X: -35..-17, Y: -22..+28):
#   - Ruang Guru: Y[-22 .. -2] (20D x 18W), door on X=-17 at Y=-14.5
#   - Toilet/WC:  Y[-2  .. +10] (12D x 18W), door on X=-17 at Y=+3.5
#   - Corner connecting into Kelas 1 or partition at X=-17, Y[+10..+28]:
# Back Wing (X: -35..+35, Y: +10..+28):
#   - Kelas 1: X[-35 .. 0], Y[+10 .. +28] (35W x 18D? Too huge! Better: X[-17..+17] split into 2 classrooms? No, 17W each is tight;
#     Let's put partitions at X = -12 and X = +12? Wait: X[-35..-17] is 18W, so:
#     * Ruang Guru: Left Wing Front  X[-35..-17], Y[-22..-2]  (18x20) — Door at X=-17, Y=-14.0
#     * Toilet/WC:  Left Wing Back   X[-35..-17], Y[-2..+10]  (18x12) — Door at X=-17, Y=+4.0
#     * Kelas 1:    Back-Left Wing   X[-35..0],   Y[+10..+28] (35x18? Let's make Back-Left X[-26..0] + Gudang/UKS X[-35..-26]?
#       Even cleaner: Back Wing X[-35..+35] = 3 bays!
#       - Kelas 1 (Left-Back):   X[-35..-12], Y[+10..+28] (23W x 18D) — Door on Y=+10 at X=-14.5? Wait, X=-17 is the left inner wall!
#       So the courtyard-facing back wall spans X[-17..+17] (34 studs wide)!
#       Let's place:
#       - Kelas 1: X[-35..0], Y[+10..+28] (Door on Y=+10 at X=-11.0, Window at X=-4.0!)
#       - Kelas 2: X[0..+35], Y[+10..+28] (Door on Y=+10 at X=+11.0, Window at X=+4.0!)
#       - Kelas 3: Right Wing X[+17..+35], Y[-22..+10] (18W x 32D — Door on X=+17 at Y=-14.0 + Windows at Y=-5.0 & Y=+3.0!)
#     Look how clean that is! Every single room has its door opening straight onto the covered courtyard selasar!

Y_GURU_WC = -2.0   # Partition between Ruang Guru (Y:-22..-2) & Toilet/WC (Y:-2..+10)
X_K1_K2   =  0.0   # Partition between Kelas 1 (X:-35..0) & Kelas 2 (X:0..+35)

WINDOWS = [
    # Left Wing inner wall (X = -17, facing +X courtyard)
    ("X", X_IN_L,   -7.0, WIN_W,  WIN_H,  WIN_SILL,  True),   # Ruang Guru courtyard window
    # Right Wing inner wall (X = +17, facing -X courtyard)
    ("X", X_IN_R,   -5.5, WIN_W,  WIN_H,  WIN_SILL,  True),   # Kelas 3 courtyard window 1
    ("X", X_IN_R,    3.0, WIN_W,  WIN_H,  WIN_SILL,  True),   # Kelas 3 courtyard window 2
    # Back Wing inner wall (Y = +10, facing -Y courtyard)
    ("Y", Y_BACK_IN, -4.5, WIN_W, WIN_H,  WIN_SILL,  True),   # Kelas 1 courtyard window
    ("Y", Y_BACK_IN,  4.5, WIN_W, WIN_H,  WIN_SILL,  True),   # Kelas 2 courtyard window
    # Exterior gable/side high louvered vents (matching ref_3d_sd_desa.jpg side view!)
    ("Y", Y_FRONT_WING, -26.0, VENT_W, VENT_H, VENT_SILL, False),  # Left wing front gable vent
    ("Y", Y_FRONT_WING,  26.0, VENT_W, VENT_H, VENT_SILL, False),  # Right wing front gable vent
    ("X", X_OUT_L,  -12.0, WIN_W,  WIN_H,  WIN_SILL,  True),       # Ruang Guru outer window
    ("X", X_OUT_L,    4.0, VENT_W, VENT_H, VENT_SILL, False),      # Toilet outer vent
    ("X", X_OUT_L,   19.0, WIN_W,  WIN_H,  WIN_SILL,  True),       # Kelas 1 outer side window
    ("X", X_OUT_R,  -12.0, WIN_W,  WIN_H,  WIN_SILL,  True),       # Kelas 3 outer window 1
    ("X", X_OUT_R,    1.0, WIN_W,  WIN_H,  WIN_SILL,  True),       # Kelas 3 outer window 2
    ("X", X_OUT_R,   19.0, WIN_W,  WIN_H,  WIN_SILL,  True),       # Kelas 2 outer side window
    ("Y", Y_BACK_OUT, -22.0, WIN_W, WIN_H, WIN_SILL,  True),       # Kelas 1 rear window
    ("Y", Y_BACK_OUT,  -9.0, WIN_W, WIN_H, WIN_SILL,  True),       # Kelas 1 rear window 2
    ("Y", Y_BACK_OUT,   9.0, WIN_W, WIN_H, WIN_SILL,  True),       # Kelas 2 rear window 1
    ("Y", Y_BACK_OUT,  22.0, WIN_W, WIN_H, WIN_SILL,  True),       # Kelas 2 rear window 2
]


# =============================================================================
# GEOMETRY PRIMITIVES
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
    bmesh.ops.transform(bm, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0)), verts=verts)
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
    return verts


def add_cylinder(bm, cx, cy, z0, z1, r_bot, r_top, segs=12, mat_idx=0):
    vs_b, vs_t = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        vs_b.append(bm.verts.new(((cx + r_bot * math.cos(a)) * STUD, (cy + r_bot * math.sin(a)) * STUD, z0 * STUD)))
        vs_t.append(bm.verts.new(((cx + r_top * math.cos(a)) * STUD, (cy + r_top * math.sin(a)) * STUD, z1 * STUD)))
    bm.faces.new(list(reversed(vs_b))).material_index = mat_idx
    bm.faces.new(vs_t).material_index = mat_idx
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new([vs_b[i], vs_b[j], vs_t[j], vs_t[i]]).material_index = mat_idx


def add_wall_openings(bm, axis, coord, thick, a0, a1, openings, mat_idx):
    ops_sorted = sorted(openings, key=lambda o: o[0])
    ht = thick * 0.5

    def _box(s0, s1, bz0, bz1):
        if s1 <= s0 + 1e-3 or bz1 <= bz0 + 1e-3:
            return
        if axis == "Y":
            add_box(bm, s0, s1, coord - ht, coord + ht, bz0, bz1, mat_idx)
        else:
            add_box(bm, coord - ht, coord + ht, s0, s1, bz0, bz1, mat_idx)

    cur = a0
    for (oc, ow, oz0, oz1) in ops_sorted:
        o0 = max(a0, oc - ow * 0.5)
        o1 = min(a1, oc + ow * 0.5)
        if o0 > cur + 1e-3:
            _box(cur, o0, DECK_Z, WALL_TOP)
        if oz0 > DECK_Z + 1e-3:
            _box(o0, o1, DECK_Z, oz0)
        if WALL_TOP > oz1 + 1e-3:
            _box(o0, o1, oz1, WALL_TOP)
        cur = max(cur, o1)
    if a1 > cur + 1e-3:
        _box(cur, a1, DECK_Z, WALL_TOP)


def add_kusen_frame(bm, axis, coord, wall_t, c, w, z0, z1, mat_idx, frame_w=0.42, proud=0.14):
    ht = wall_t * 0.5 + proud
    for side in (-1, 1):
        s0, s1 = (c - w * 0.5 - frame_w, c - w * 0.5 + 0.05) if side == -1 else (c + w * 0.5 - 0.05, c + w * 0.5 + frame_w)
        if axis == "Y":
            add_box(bm, s0, s1, coord - ht, coord + ht, z0, z1 + frame_w, mat_idx)
        else:
            add_box(bm, coord - ht, coord + ht, s0, s1, z0, z1 + frame_w, mat_idx)
    s0 = c - w * 0.5 - frame_w - 0.10
    s1 = c + w * 0.5 + frame_w + 0.10
    if axis == "Y":
        add_box(bm, s0, s1, coord - ht - 0.04, coord + ht + 0.04, z1 - 0.04, z1 + frame_w + 0.10, mat_idx)
    else:
        add_box(bm, coord - ht - 0.04, coord + ht + 0.04, s0, s1, z1 - 0.04, z1 + frame_w + 0.10, mat_idx)


def add_gable_roof_x(bm, x0, x1, y0, y1, z_eave, z_ridge, mat_tile, mat_gable):
    """Pitched gable roof with ridge running along X (from x0 to x1), sloping in Y."""
    ym = (y0 + y1) * 0.5
    thick = 0.45
    # Two sloped roof slabs
    for side in (-1, 1):
        ye = y0 if side == -1 else y1
        pts = [
            (x0 * STUD, ye * STUD, (z_eave - thick) * STUD),
            (x1 * STUD, ye * STUD, (z_eave - thick) * STUD),
            (x1 * STUD, ym * STUD, (z_ridge - thick) * STUD),
            (x0 * STUD, ym * STUD, (z_ridge - thick) * STUD),
            (x0 * STUD, ye * STUD, z_eave * STUD),
            (x1 * STUD, ye * STUD, z_eave * STUD),
            (x1 * STUD, ym * STUD, z_ridge * STUD),
            (x0 * STUD, ym * STUD, z_ridge * STUD),
        ]
        vs = [bm.verts.new(p) for p in pts]
        for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            bm.faces.new([vs[i] for i in fi]).material_index = mat_tile
    # Gable triangles at x0 and x1 (in plaster)
    for gx, dx in [(x0 + 1.2, 0.8), (x1 - 2.0, 0.8)]:
        pts = [
            (gx * STUD, (y0 + 1.4) * STUD, (z_eave - 0.2) * STUD),
            (gx * STUD, (y1 - 1.4) * STUD, (z_eave - 0.2) * STUD),
            (gx * STUD, ym * STUD, (z_ridge - 0.3) * STUD),
            ((gx + dx) * STUD, (y0 + 1.4) * STUD, (z_eave - 0.2) * STUD),
            ((gx + dx) * STUD, (y1 - 1.4) * STUD, (z_eave - 0.2) * STUD),
            ((gx + dx) * STUD, ym * STUD, (z_ridge - 0.3) * STUD),
        ]
        vs = [bm.verts.new(p) for p in pts]
        for fi in [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]:
            bm.faces.new([vs[i] for i in fi]).material_index = mat_gable
    # Ridge cap
    add_box(bm, x0 - 0.2, x1 + 0.2, ym - 0.55, ym + 0.55, z_ridge - 0.1, z_ridge + 0.55, mat_tile)


def add_gable_roof_y(bm, x0, x1, y0, y1, z_eave, z_ridge, mat_tile, mat_gable):
    """Pitched gable roof with ridge running along Y (from y0 to y1), sloping in X."""
    xm = (x0 + x1) * 0.5
    thick = 0.45
    for side in (-1, 1):
        xe = x0 if side == -1 else x1
        pts = [
            (xe * STUD, y0 * STUD, (z_eave - thick) * STUD),
            (xe * STUD, y1 * STUD, (z_eave - thick) * STUD),
            (xm * STUD, y1 * STUD, (z_ridge - thick) * STUD),
            (xm * STUD, y0 * STUD, (z_ridge - thick) * STUD),
            (xe * STUD, y0 * STUD, z_eave * STUD),
            (xe * STUD, y1 * STUD, z_eave * STUD),
            (xm * STUD, y1 * STUD, z_ridge * STUD),
            (xm * STUD, y0 * STUD, z_ridge * STUD),
        ]
        vs = [bm.verts.new(p) for p in pts]
        for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            bm.faces.new([vs[i] for i in fi]).material_index = mat_tile
    # Front gable triangle at y0 (facing street -Y)
    gy, dy = y0 + 1.2, 0.8
    pts = [
        ((x0 + 1.4) * STUD, gy * STUD, (z_eave - 0.2) * STUD),
        ((x1 - 1.4) * STUD, gy * STUD, (z_eave - 0.2) * STUD),
        (xm * STUD, gy * STUD, (z_ridge - 0.3) * STUD),
        ((x0 + 1.4) * STUD, (gy + dy) * STUD, (z_eave - 0.2) * STUD),
        ((x1 - 1.4) * STUD, (gy + dy) * STUD, (z_eave - 0.2) * STUD),
        (xm * STUD, (gy + dy) * STUD, (z_ridge - 0.3) * STUD),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for fi in [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]:
        bm.faces.new([vs[i] for i in fi]).material_index = mat_gable
    add_box(bm, xm - 0.55, xm + 0.55, y0 - 0.2, y1 + 0.2, z_ridge - 0.1, z_ridge + 0.55, mat_tile)


def add_sloped_slab_y(bm, x0, x1, y0, z0, y1, z1, thick, mat_idx):
    pts = [
        (x0 * STUD, y0 * STUD, (z0 - thick) * STUD),
        (x1 * STUD, y0 * STUD, (z0 - thick) * STUD),
        (x1 * STUD, y1 * STUD, (z1 - thick) * STUD),
        (x0 * STUD, y1 * STUD, (z1 - thick) * STUD),
        (x0 * STUD, y0 * STUD, z0 * STUD),
        (x1 * STUD, y0 * STUD, z0 * STUD),
        (x1 * STUD, y1 * STUD, z1 * STUD),
        (x0 * STUD, y1 * STUD, z1 * STUD),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm.faces.new([vs[i] for i in fi]).material_index = mat_idx


def add_sloped_slab_x(bm, x0, z0, x1, z1, y0, y1, thick, mat_idx):
    pts = [
        (x0 * STUD, y0 * STUD, (z0 - thick) * STUD),
        (x1 * STUD, y0 * STUD, (z1 - thick) * STUD),
        (x1 * STUD, y1 * STUD, (z1 - thick) * STUD),
        (x0 * STUD, y1 * STUD, (z0 - thick) * STUD),
        (x0 * STUD, y0 * STUD, z0 * STUD),
        (x1 * STUD, y0 * STUD, z1 * STUD),
        (x1 * STUD, y1 * STUD, z1 * STUD),
        (x0 * STUD, y1 * STUD, z0 * STUD),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm.faces.new([vs[i] for i in fi]).material_index = mat_idx


def finalize_mesh(name, bm, mats):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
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
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.025)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


# =============================================================================
# STEAM-QUALITY PROCEDURAL MATERIALS (Matching ref_3d_sd_desa.jpg!)
# =============================================================================
def _clear_and_get_bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def make_weathered_plaster(name, base_hex="#CFCBBF", stain_hex="#9B9686"):
    """Weathered 1996 rural Indonesian cream school plaster with subtle damp stains near base."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 3.2
    n1.inputs["Detail"].default_value = 9.0
    n1.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 26.0
    n2.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = kl.hex_to_linear(stain_hex)
    mix.inputs[7].default_value = kl.hex_to_linear(base_hex)
    nt.links.new(n1.outputs["Fac"], mix.inputs[0])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_terracotta_genteng(name):
    """Authentic terracotta red-orange Javanese clay roof tiles (genteng) matching ref_3d_sd_desa.jpg."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.8, 3.6, 2.8)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.65
    br.inputs["Mortar Size"].default_value = 0.055
    br.inputs["Mortar Smooth"].default_value = 0.30
    br.inputs["Color1"].default_value = kl.hex_to_linear("#9C5035")
    br.inputs["Color2"].default_value = kl.hex_to_linear("#813E27")
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#4E2618")
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 1.8
    n_moss.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[0].default_value = 0.18
    nt.links.new(br.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = kl.hex_to_linear("#5B4A38")
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.84

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.40
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_ceramic_tile(name, c1="#9EA098", c2="#8E9088", scale=1.15):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = scale
    br.inputs["Brick Width"].default_value = 0.5
    br.inputs["Row Height"].default_value = 0.5
    br.inputs["Mortar Size"].default_value = 0.025
    br.inputs["Color1"].default_value = kl.hex_to_linear(c1)
    br.inputs["Color2"].default_value = kl.hex_to_linear(c2)
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#52544E")
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.72
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_simple_pbr(name, hex_c, rough=0.76, bump_scale=28.0, bump_str=0.10, metallic=0.0):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = bump_scale
    n1.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    base = kl.hex_to_linear(hex_c)
    dark = (base[0] * 0.78, base[1] * 0.78, base[2] * 0.78, 1.0)
    mix.inputs[6].default_value = dark
    mix.inputs[7].default_value = base
    nt.links.new(n1.outputs["Fac"], mix.inputs[0])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_glass_material():
    mat = bpy.data.materials.new("B15_Glass")
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#9EB0B5")
    bsdf.inputs["Roughness"].default_value = 0.14
    bsdf.inputs["Alpha"].default_value = 0.30
    return mat


def make_materials():
    mats = [
        make_weathered_plaster("B15_CreamPlaster", "#CFCBBF", "#9E9A8C"),            # 0
        make_simple_pbr("B15_DarkTimber", "#4A3222", rough=0.74, bump_scale=34.0, bump_str=0.16), # 1
        make_terracotta_genteng("B15_Genteng"),                                      # 2
        make_ceramic_tile("B15_ClassFloor", "#9EA098", "#8F9189", scale=1.15),       # 3
        make_simple_pbr("B15_Concrete", "#8C8D86", rough=0.88, bump_scale=18.0, bump_str=0.18),   # 4
        make_simple_pbr("B15_YardPaving", "#7B7A72", rough=0.92, bump_scale=14.0, bump_str=0.22), # 5
        make_ceramic_tile("B15_WcTile", "#B8C7C4", "#A4B6B2", scale=1.8),            # 6
        make_simple_pbr("B15_DeskWood", "#7A5434", rough=0.68, bump_scale=30.0, bump_str=0.12),   # 7
        make_simple_pbr("B15_Blackboard", "#24352B", rough=0.86, bump_scale=40.0, bump_str=0.06), # 8
        make_simple_pbr("B15_MetalPole", "#B8BDC0", rough=0.42, bump_scale=20.0, bump_str=0.05, metallic=0.6), # 9
        make_simple_pbr("B15_RedFlag", "#9E2A2A", rough=0.85, bump_scale=40.0, bump_str=0.06),    # 10
        make_simple_pbr("B15_WhiteCloth", "#DCDAD2", rough=0.85, bump_scale=40.0, bump_str=0.05), # 11
    ]
    mi = {
        "plaster": 0, "wood": 1, "genteng": 2, "floor": 3, "concrete": 4,
        "yard": 5, "wctile": 6, "desk": 7, "board": 8, "metal": 9, "red": 10, "white": 11,
    }
    return mats, mi


# =============================================================================
# PART BUILDERS (Convex-Friendly Separated MeshParts)
# =============================================================================
def build_plinth_and_courtyard(mats, mi):
    """U-Shape raised plinth (generous +0.85/+1.40 exterior skirt so walls & pilasters NEVER overhang!) + courtyard!"""
    bm = bmesh.new()
    # Left Wing + Left Selasar (X: -35..-12, Y: -22..+28)
    add_box(bm, X_OUT_L - 1.40, X_SEL_L + 0.50, Y_FRONT_WING - 1.40, Y_BACK_OUT + 1.40, 0.0, 0.55, mi["concrete"])
    add_box(bm, X_OUT_L - 0.85, X_SEL_L,        Y_FRONT_WING - 0.85, Y_BACK_OUT + 0.85, 0.55, DECK_Z - 0.18, mi["concrete"])
    add_box(bm, X_OUT_L - 0.85, X_SEL_L,        Y_FRONT_WING - 0.85, Y_BACK_OUT + 0.85, DECK_Z - 0.18, DECK_Z, mi["floor"])

    # Right Wing + Right Selasar (X: +12..+35, Y: -22..+28)
    add_box(bm, X_SEL_R - 0.50, X_OUT_R + 1.40, Y_FRONT_WING - 1.40, Y_BACK_OUT + 1.40, 0.0, 0.55, mi["concrete"])
    add_box(bm, X_SEL_R,        X_OUT_R + 0.85, Y_FRONT_WING - 0.85, Y_BACK_OUT + 0.85, 0.55, DECK_Z - 0.18, mi["concrete"])
    add_box(bm, X_SEL_R,        X_OUT_R + 0.85, Y_FRONT_WING - 0.85, Y_BACK_OUT + 0.85, DECK_Z - 0.18, DECK_Z, mi["floor"])

    # Back Wing + Back Selasar (X: -12..+12, Y: +5..+28)
    add_box(bm, X_SEL_L, X_SEL_R, Y_BACK_SEL - 0.50, Y_BACK_OUT + 1.40, 0.0, 0.55, mi["concrete"])
    add_box(bm, X_SEL_L, X_SEL_R, Y_BACK_SEL,        Y_BACK_OUT + 0.85, 0.55, DECK_Z - 0.18, mi["concrete"])
    add_box(bm, X_SEL_L, X_SEL_R, Y_BACK_SEL,        Y_BACK_OUT + 0.85, DECK_Z - 0.18, DECK_Z, mi["floor"])

    # Open Central Courtyard (Halaman Tengah / Lapangan Upacara: X: -12..+12, Y: -22.85..+5, Z: 0..0.40)
    add_box(bm, X_SEL_L, X_SEL_R, Y_FRONT_WING - 0.85, Y_BACK_SEL, 0.0, 0.40, mi["yard"])

    # Wide Concrete Steps from Courtyard up onto the Selasar on all 3 sides!
    add_box(bm, -6.0, 6.0, Y_BACK_SEL - 1.6, Y_BACK_SEL, 0.40, 1.10, mi["concrete"])       # Back steps
    add_box(bm, X_SEL_L, X_SEL_L + 1.6, -15.5, -9.5, 0.40, 1.10, mi["concrete"])           # Left steps (Ruang Guru)
    add_box(bm, X_SEL_R - 1.6, X_SEL_R, -15.5, -9.5, 0.40, 1.10, mi["concrete"])           # Right steps (Kelas 3)

    # Low front concrete curb flanking the courtyard entrance (open 14-stud wide entry!)
    add_box(bm, X_SEL_L, -7.0, Y_FRONT_WING - 0.4, Y_FRONT_WING + 0.6, 0.40, 2.20, mi["plaster"])
    add_box(bm,  7.0, X_SEL_R, Y_FRONT_WING - 0.4, Y_FRONT_WING + 0.6, 0.40, 2.20, mi["plaster"])
    add_box(bm, -7.8, -6.4, Y_FRONT_WING - 0.7, Y_FRONT_WING + 0.9, 0.40, 4.60, mi["concrete"])  # Gate pier L
    add_box(bm,  6.4,  7.8, Y_FRONT_WING - 0.7, Y_FRONT_WING + 0.9, 0.40, 4.60, mi["concrete"])  # Gate pier R

    # Central Tiang Bendera (Flagpole) stepped concrete pedestal + tall metal pole + Merah Putih flag!
    add_box(bm, -2.2, 2.2, -10.2, -5.8, 0.40, 1.15, mi["concrete"])
    add_box(bm, -1.3, 1.3, -9.3,  -6.7, 1.15, 2.15, mi["plaster"])
    add_cylinder(bm, 0.0, -8.0, 2.15, 24.5, 0.24, 0.14, 10, mi["metal"])
    # Small Merah Putih flag at top
    add_box(bm, 0.15, 4.2, -8.08, -7.92, 22.8, 24.1, mi["red"])
    add_box(bm, 0.15, 4.2, -8.08, -7.92, 21.5, 22.8, mi["white"])

    return finalize_mesh("b15_plinth_courtyard", bm, mats)


def build_selasar_columns(mats, mi):
    """Cream concrete selasar pillars with squared plinth bases matching ref_3d_sd_desa.jpg!"""
    bm = bmesh.new()
    beam_z0, beam_z1 = 10.60, 11.35

    # Left Selasar columns along X = -12.6
    for cy in (-21.0, -12.0, -3.0, 5.6):
        add_box(bm, X_SEL_L + 0.15, X_SEL_L + 1.15, cy - 0.50, cy + 0.50, DECK_Z, DECK_Z + 3.2, mi["plaster"])
        add_box(bm, X_SEL_L + 0.25, X_SEL_L + 1.05, cy - 0.40, cy + 0.40, DECK_Z + 3.2, beam_z0, mi["plaster"])
    add_box(bm, X_SEL_L + 0.20, X_SEL_L + 1.10, Y_FRONT_WING, Y_BACK_SEL + 1.1, beam_z0, beam_z1, mi["wood"])

    # Right Selasar columns along X = +12.6
    for cy in (-21.0, -12.0, -3.0, 5.6):
        add_box(bm, X_SEL_R - 1.15, X_SEL_R - 0.15, cy - 0.50, cy + 0.50, DECK_Z, DECK_Z + 3.2, mi["plaster"])
        add_box(bm, X_SEL_R - 1.05, X_SEL_R - 0.25, cy - 0.40, cy + 0.40, DECK_Z + 3.2, beam_z0, mi["plaster"])
    add_box(bm, X_SEL_R - 1.10, X_SEL_R - 0.20, Y_FRONT_WING, Y_BACK_SEL + 1.1, beam_z0, beam_z1, mi["wood"])

    # Back Selasar columns along Y = +5.6
    for cx in (-4.0, 4.0):
        add_box(bm, cx - 0.50, cx + 0.50, Y_BACK_SEL + 0.15, Y_BACK_SEL + 1.15, DECK_Z, DECK_Z + 3.2, mi["plaster"])
        add_box(bm, cx - 0.40, cx + 0.40, Y_BACK_SEL + 0.25, Y_BACK_SEL + 1.05, DECK_Z + 3.2, beam_z0, mi["plaster"])
    add_box(bm, X_SEL_L + 0.2, X_SEL_R - 0.2, Y_BACK_SEL + 0.20, Y_BACK_SEL + 1.10, beam_z0, beam_z1, mi["wood"])

    return finalize_mesh("b15_selasar_columns", bm, mats)


def build_walls(mats, mi):
    """Separated convex-friendly wall shells for Left, Back, and Right wings + interior partitions!"""
    # 1. Left Wing Walls (Ruang Guru + Toilet/WC)
    bm_l = bmesh.new()
    # Inner courtyard wall (X = -17.0, Y: -22..+10): Door Guru (-14.5), Window Guru (-7.0), Door Toilet (+4.0)
    l_in_ops = [
        (-14.5, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
        ( -7.0, WIN_W,  WIN_SILL, WIN_SILL + WIN_H),
        (  4.0, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
    ]
    add_wall_openings(bm_l, "X", X_IN_L, EXT_T, Y_FRONT_WING, Y_BACK_IN + 0.5, l_in_ops, mi["plaster"])
    add_kusen_frame(bm_l, "X", X_IN_L, EXT_T, -14.5, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["wood"])
    add_kusen_frame(bm_l, "X", X_IN_L, EXT_T,   4.0, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["wood"])
    # Front end wall of Left Wing (Y = -22, X: -35..-17) with high vent
    add_wall_openings(bm_l, "Y", Y_FRONT_WING, EXT_T, X_OUT_L, X_IN_L + 0.5, [(-26.0, VENT_W, VENT_SILL, VENT_SILL + VENT_H)], mi["plaster"])
    # Outer left wall (X = -35, Y: -22..+28)
    l_out_ops = [
        (-12.0, WIN_W,  WIN_SILL, WIN_SILL + WIN_H),
        (  4.0, VENT_W, VENT_SILL, VENT_SILL + VENT_H),
        ( 19.0, WIN_W,  WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_wall_openings(bm_l, "X", X_OUT_L, EXT_T, Y_FRONT_WING, Y_BACK_OUT, l_out_ops, mi["plaster"])
    # Corner pilasters
    for px, py in [(X_OUT_L, Y_FRONT_WING), (X_IN_L, Y_FRONT_WING), (X_OUT_L, Y_BACK_OUT)]:
        add_box(bm_l, px - 0.65, px + 0.65, py - 0.65, py + 0.65, DECK_Z, WALL_TOP, mi["concrete"])
    obj_l = finalize_mesh("b15_walls_left", bm_l, mats)

    # 2. Back Wing Walls (Kelas 1 + Kelas 2)
    bm_b = bmesh.new()
    # Inner courtyard wall (Y = +10, X: -17..+17): Door Kelas 1 (-11.5), Win K1 (-4.5), Win K2 (+4.5), Door Kelas 2 (+11.5)
    b_in_ops = [
        (-11.5, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
        ( -4.5, WIN_W,  WIN_SILL, WIN_SILL + WIN_H),
        (  4.5, WIN_W,  WIN_SILL, WIN_SILL + WIN_H),
        ( 11.5, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
    ]
    add_wall_openings(bm_b, "Y", Y_BACK_IN, EXT_T, X_IN_L - 0.5, X_IN_R + 0.5, b_in_ops, mi["plaster"])
    add_kusen_frame(bm_b, "Y", Y_BACK_IN, EXT_T, -11.5, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["wood"])
    add_kusen_frame(bm_b, "Y", Y_BACK_IN, EXT_T,  11.5, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["wood"])
    # Rear exterior wall (Y = +28, X: -35..+35) — 4 classroom windows, ZERO back door!
    b_out_ops = [
        (-22.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
        ( -9.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
        (  9.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
        ( 22.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_wall_openings(bm_b, "Y", Y_BACK_OUT, EXT_T, X_OUT_L + 0.5, X_OUT_R - 0.5, b_out_ops, mi["plaster"])
    obj_b = finalize_mesh("b15_walls_back", bm_b, mats)

    # 3. Right Wing Walls (Kelas 3 / Perpustakaan)
    bm_r = bmesh.new()
    # Inner courtyard wall (X = +17, Y: -22..+10): Door Kelas 3 (-14.5), Win 1 (-5.5), Win 2 (+3.0)
    r_in_ops = [
        (-14.5, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
        ( -5.5, WIN_W,  WIN_SILL, WIN_SILL + WIN_H),
        (  3.0, WIN_W,  WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_wall_openings(bm_r, "X", X_IN_R, EXT_T, Y_FRONT_WING, Y_BACK_IN + 0.5, r_in_ops, mi["plaster"])
    add_kusen_frame(bm_r, "X", X_IN_R, EXT_T, -14.5, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["wood"])
    # Front end wall of Right Wing (Y = -22, X: +17..+35) with high vent
    add_wall_openings(bm_r, "Y", Y_FRONT_WING, EXT_T, X_IN_R - 0.5, X_OUT_R, [(26.0, VENT_W, VENT_SILL, VENT_SILL + VENT_H)], mi["plaster"])
    # Outer right wall (X = +35, Y: -22..+28)
    r_out_ops = [
        (-12.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
        (  1.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
        ( 19.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_wall_openings(bm_r, "X", X_OUT_R, EXT_T, Y_FRONT_WING, Y_BACK_OUT, r_out_ops, mi["plaster"])
    for px, py in [(X_OUT_R, Y_FRONT_WING), (X_IN_R, Y_FRONT_WING), (X_OUT_R, Y_BACK_OUT)]:
        add_box(bm_r, px - 0.65, px + 0.65, py - 0.65, py + 0.65, DECK_Z, WALL_TOP, mi["concrete"])
    obj_r = finalize_mesh("b15_walls_right", bm_r, mats)

    # 4. Interior Partitions (separating Ruang Guru / Toilet / Kelas 1 / Kelas 2 / Kelas 3)
    bm_i = bmesh.new()
    # Ruang Guru <-> Toilet solid wall at Y = -2.0 (X: -35..-17)
    add_box(bm_i, X_OUT_L + 0.4, X_IN_L - 0.4, Y_GURU_WC - INT_T * 0.5, Y_GURU_WC + INT_T * 0.5, DECK_Z, WALL_TOP, mi["plaster"])
    # Toilet <-> Kelas 1 solid wall at Y = +10.0 (X: -35..-17)
    add_box(bm_i, X_OUT_L + 0.4, X_IN_L - 0.4, Y_BACK_IN - INT_T * 0.5, Y_BACK_IN + INT_T * 0.5, DECK_Z, WALL_TOP, mi["plaster"])
    # Kelas 1 <-> Kelas 2 partition at X = 0.0 (Y: +10..+28) with connecting interior doorway at Y = +14.5!
    add_wall_openings(bm_i, "X", X_K1_K2, INT_T, Y_BACK_IN + 0.4, Y_BACK_OUT - 0.4, [(14.5, DOOR_W, DECK_Z, DECK_Z + DOOR_H)], mi["plaster"])
    add_kusen_frame(bm_i, "X", X_K1_K2, INT_T, 14.5, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["wood"])
    # Kelas 2 <-> Kelas 3 partition at Y = +10.0 (X: +17..+35) with connecting doorway at X = +26.0!
    add_wall_openings(bm_i, "Y", Y_BACK_IN, INT_T, X_IN_R + 0.4, X_OUT_R - 0.4, [(26.0, DOOR_W, DECK_Z, DECK_Z + DOOR_H)], mi["plaster"])
    add_kusen_frame(bm_i, "Y", Y_BACK_IN, INT_T, 26.0, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["wood"])
    obj_i = finalize_mesh("b15_int_partitions", bm_i, mats)

    return [obj_l, obj_b, obj_r, obj_i]


def build_plafon(mats, mi):
    """Clean white/cream ceiling slabs + exposed dark-wood overhead beams (ZERO interior pillars!)."""
    bm = bmesh.new()
    # Left Wing ceiling
    add_box(bm, X_OUT_L + 0.4, X_IN_L - 0.4, Y_FRONT_WING + 0.4, Y_BACK_IN - 0.4, WALL_TOP, WALL_TOP + 0.35, mi["plaster"])
    # Right Wing ceiling
    add_box(bm, X_IN_R + 0.4, X_OUT_R - 0.4, Y_FRONT_WING + 0.4, Y_BACK_IN - 0.4, WALL_TOP, WALL_TOP + 0.35, mi["plaster"])
    # Back Wing full ceiling
    add_box(bm, X_OUT_L + 0.4, X_OUT_R - 0.4, Y_BACK_IN - 0.4, Y_BACK_OUT - 0.4, WALL_TOP, WALL_TOP + 0.35, mi["plaster"])
    # Overhead timber beams across classrooms
    for bx in (-26.0, -14.0, 14.0, 26.0):
        add_box(bm, bx - 0.22, bx + 0.22, Y_BACK_IN + 0.4, Y_BACK_OUT - 0.4, WALL_TOP - 0.42, WALL_TOP, mi["wood"])
    for by in (-14.0, -6.0, 4.0):
        add_box(bm, X_OUT_L + 0.4, X_IN_L - 0.4, by - 0.22, by + 0.22, WALL_TOP - 0.42, WALL_TOP, mi["wood"])
        add_box(bm, X_IN_R + 0.4, X_OUT_R - 0.4, by - 0.22, by + 0.22, WALL_TOP - 0.42, WALL_TOP, mi["wood"])
    return finalize_mesh("b15_plafon", bm, mats)


def build_roof(mats, mi):
    """3 Connected Terracotta Gable Roofs + Continuous Lower Selasar Lean-To Roofs (z_eave > WALL_TOP)!"""
    bm = bmesh.new()
    z_eave = WALL_TOP + 0.60   # 14.40 -> ZERO ceiling poke anywhere!
    z_ridge = 23.00

    # Back Wing main gable roof running along X (-37.4 .. +37.4, Y: +7.8 .. +30.4)
    add_gable_roof_x(bm, X_OUT_L - 2.4, X_OUT_R + 2.4, Y_BACK_IN - 2.2, Y_BACK_OUT + 2.4, z_eave, z_ridge, mi["genteng"], mi["plaster"])

    # Left Wing gable roof running along Y (-37.4 .. -14.8, Y: -24.4 .. +19.0)
    add_gable_roof_y(bm, X_OUT_L - 2.4, X_IN_L + 2.2, Y_FRONT_WING - 2.4, 19.0, z_eave, z_ridge, mi["genteng"], mi["plaster"])

    # Right Wing gable roof running along Y (+14.8 .. +37.4, Y: -24.4 .. +19.0)
    add_gable_roof_y(bm, X_IN_R - 2.2, X_OUT_R + 2.4, Y_FRONT_WING - 2.4, 19.0, z_eave, z_ridge, mi["genteng"], mi["plaster"])

    # Continuous Lower Selasar Lean-To Roofs wrapping the 3 inner courtyard sides (Z: 13.55 -> 11.20)
    # Extended all the way to X_IN_L/X_IN_R and Y_BACK_IN so both inner corners are 100% watertight!
    # Left Selasar roof (sloping +X into courtyard)
    add_sloped_slab_x(bm, X_IN_L - 0.2, 13.65, X_SEL_L + 1.6, 11.20, Y_FRONT_WING - 1.2, Y_BACK_IN + 0.2, 0.42, mi["genteng"])
    add_box(bm, X_SEL_L + 1.45, X_SEL_L + 1.75, Y_FRONT_WING - 1.3, Y_BACK_SEL - 1.25, 10.75, 11.25, mi["wood"])
    # Right Selasar roof (sloping -X into courtyard)
    add_sloped_slab_x(bm, X_SEL_R - 1.6, 11.20, X_IN_R + 0.2, 13.65, Y_FRONT_WING - 1.2, Y_BACK_IN + 0.2, 0.42, mi["genteng"])
    add_box(bm, X_SEL_R - 1.75, X_SEL_R - 1.45, Y_FRONT_WING - 1.3, Y_BACK_SEL - 1.25, 10.75, 11.25, mi["wood"])
    # Back Selasar roof (sloping -Y into courtyard, spanning full X_IN_L..X_IN_R to seal both inner corners!)
    add_sloped_slab_y(bm, X_IN_L - 0.2, X_IN_R + 0.2, Y_BACK_SEL - 1.4, 11.20, Y_BACK_IN + 0.2, 13.65, 0.42, mi["genteng"])
    add_box(bm, X_SEL_L + 1.45, X_SEL_R - 1.45, Y_BACK_SEL - 1.55, Y_BACK_SEL - 1.25, 10.75, 11.25, mi["wood"])

    return finalize_mesh("b15_roof", bm, mats)


def build_windows_and_glass(mats, mi, glass_mat):
    """3-pane dark-wood louvered classroom windows matching ref_3d_sd_desa.jpg!"""
    bm_w = bmesh.new()
    bm_g = bmesh.new()
    ft = 0.22
    ht = EXT_T * 0.5 + 0.12

    for (axis, coord, c, w, h, z0, is_main) in WINDOWS:
        z1 = z0 + h
        a0, a1 = c - w * 0.5, c + w * 0.5

        def _wbox(s0, s1, d0, d1, bz0, bz1):
            if axis == "Y":
                add_box(bm_w, s0, s1, coord + d0, coord + d1, bz0, bz1, mi["wood"])
            else:
                add_box(bm_w, coord + d0, coord + d1, s0, s1, bz0, bz1, mi["wood"])

        def _gbox(s0, s1, bz0, bz1):
            if axis == "Y":
                add_box(bm_g, s0, s1, coord - 0.05, coord + 0.05, bz0, bz1, 0)
            else:
                add_box(bm_g, coord - 0.05, coord + 0.05, s0, s1, bz0, bz1, 0)

        # Outer frame
        _wbox(a0, a0 + ft, -ht, ht, z0, z1)
        _wbox(a1 - ft, a1, -ht, ht, z0, z1)
        _wbox(a0 - 0.14, a1 + 0.14, -ht - 0.06, ht + 0.06, z0 - 0.08, z0 + ft)
        _wbox(a0 - 0.14, a1 + 0.14, -ht - 0.06, ht + 0.06, z1 - ft, z1 + 0.10)

        if is_main:
            # Classic 3-bay SD window with top transom louver strip!
            z_tr = z1 - h * 0.26
            _wbox(a0 + ft, a1 - ft, -0.26, 0.26, z_tr - 0.09, z_tr + 0.09)
            # 2 vertical mullions dividing into 3 panes
            m1 = a0 + w / 3.0
            m2 = a0 + 2.0 * w / 3.0
            _wbox(m1 - 0.09, m1 + 0.09, -0.22, 0.22, z0 + ft, z1 - ft)
            _wbox(m2 - 0.09, m2 + 0.09, -0.22, 0.22, z0 + ft, z1 - ft)
            # Horizontal louvers in top transom
            for k in (1, 2):
                vz = z_tr + (z1 - ft - z_tr) * (k / 3.0)
                _wbox(a0 + ft, a1 - ft, -0.18, 0.18, vz - 0.05, vz + 0.05)
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)
        else:
            for k in range(1, 5):
                vz = z0 + (z1 - z0) * (k / 5.0)
                _wbox(a0 + ft, a1 - ft, -0.18, 0.18, vz - 0.06, vz + 0.06)
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)

    return finalize_mesh("b15_windows", bm_w, mats), finalize_mesh("b15_glass", bm_g, [glass_mat])


def build_school_fixtures(mats, mi):
    """Permanent architectural fixtures ONLY (3 Wall Blackboards, Ruang Guru Fuse Box, WC tiled floor & divider).
    Desks, chairs, lockers, bookshelves, and toilets will be placed as reusable interactive Studio kits!"""
    bm = bmesh.new()

    # 1. KELAS 1 Wall Blackboard (X = -0.6, Y: 18.4..26.4 — cleanly clear of Kelas 1<->2 doorway!)
    add_box(bm, -0.75, -0.45, 18.4, 26.4, DECK_Z + 3.4, DECK_Z + 8.0, mi["board"])
    add_box(bm, -0.92, -0.45, 18.2, 26.6, DECK_Z + 3.2, DECK_Z + 3.5, mi["wood"])

    # 2. KELAS 2 Wall Blackboard (X = +0.6, Y: 18.4..26.4)
    add_box(bm, 0.45, 0.75, 18.4, 26.4, DECK_Z + 3.4, DECK_Z + 8.0, mi["board"])
    add_box(bm, 0.45, 0.92, 18.2, 26.6, DECK_Z + 3.2, DECK_Z + 3.5, mi["wood"])

    # 3. KELAS 3 Wall Blackboard (Y = -21.2, X: 21.5..30.5)
    add_box(bm, 21.5, 30.5, -21.35, -21.05, DECK_Z + 3.4, DECK_Z + 8.0, mi["board"])
    add_box(bm, 21.3, 30.7, -21.35, -20.90, DECK_Z + 3.2, DECK_Z + 3.5, mi["wood"])

    # 4. RUANG GURU Wall Fuse Box (Panel Sekring — Act 1 story beat!)
    add_box(bm, -24.6, -22.4, -2.95, -2.45, DECK_Z + 4.4, DECK_Z + 6.6, mi["metal"])
    add_box(bm, -24.3, -22.7, -3.05, -2.92, DECK_Z + 4.7, DECK_Z + 6.3, mi["concrete"])
    add_box(bm, -23.7, -23.3, -3.14, -3.02, DECK_Z + 5.2, DECK_Z + 5.7, mi["red"])

    # 5. TOILET / WC SEKOLAH (Left Wing Back: X: -35..-17, Y: -2..+10) — Clean tiled floor & center stall divider
    # (Reusable prop_kloset_rak_mandi_1996_high will be placed inside both stalls in Roblox Studio!)
    add_box(bm, -34.4, -17.6, -1.5, 9.5, DECK_Z, DECK_Z + 0.08, mi["wctile"])
    add_box(bm, -34.4, -25.5, 3.7, 4.3, DECK_Z, DECK_Z + 7.2, mi["wctile"])

    return finalize_mesh("b15_school_fixtures", bm, mats)


# =============================================================================
# BAKE, RENDER QA & EXPORT
# =============================================================================
def bake_pbr_maps(obj, prefix, res=2048):
    kl.ensure_dir(TEX_DIR)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 4

    c_path = os.path.join(TEX_DIR, f"{prefix}_color.png")
    r_path = os.path.join(TEX_DIR, f"{prefix}_rough.png")
    n_path = os.path.join(TEX_DIR, f"{prefix}_normal.png")

    def _run_bake(btype, path, cs):
        img = bpy.data.images.new(f"{prefix}_{btype}", width=res, height=res, alpha=False)
        img.colorspace_settings.name = cs
        tmp_nodes = []
        for slot in obj.material_slots:
            if slot.material and slot.material.use_nodes:
                nt = slot.material.node_tree
                node = nt.nodes.new("ShaderNodeTexImage")
                node.image = img
                nt.nodes.active = node
                tmp_nodes.append((nt, node))
        kl.select_only(obj)
        bpy.ops.object.bake(type=btype, pass_filter={"COLOR"} if btype == "DIFFUSE" else set(), use_clear=True)
        img.filepath_raw = path
        img.file_format = "PNG"
        img.save()
        for nt, node in tmp_nodes:
            nt.nodes.remove(node)
        bpy.data.images.remove(img)

    _run_bake("DIFFUSE",   c_path, "sRGB")
    _run_bake("ROUGHNESS", r_path, "Non-Color")
    _run_bake("NORMAL",    n_path, "Non-Color")
    return c_path, r_path, n_path


def apply_baked_pbr_material(obj, mat_name, c_path, r_path, n_path):
    mat = bpy.data.materials.new(mat_name)
    nt, bsdf = _clear_and_get_bsdf(mat)

    def _img(path, cs):
        im = bpy.data.images.load(path, check_existing=True)
        im.colorspace_settings.name = cs
        im.pack()
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = im
        return node

    tc = _img(c_path, "sRGB")
    tr = _img(r_path, "Non-Color")
    tn = _img(n_path, "Non-Color")
    nmap = nt.nodes.new("ShaderNodeNormalMap")

    nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(tn.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    obj.data.materials.clear()
    obj.data.materials.append(mat)


def render_qa_shots():
    kl.ensure_dir(PREV_DIR)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("QACam")
    cam_obj = bpy.data.objects.new("QACam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def _snap(fname, eye_s, tgt_s, ortho=False, ortho_scale=95.0, lens=28.0):
        cam_data.type = "ORTHO" if ortho else "PERSP"
        cam_data.ortho_scale = ortho_scale * STUD
        cam_data.lens = lens
        eye = Vector(eye_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam_obj.location = eye
        cam_obj.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, fname)
        bpy.ops.render.render(write_still=True)

    _snap("ext_front_ortho.png", (0.0, -110.0, 14.0), (0.0, 4.0, 12.0), ortho=True, ortho_scale=88.0)
    _snap("ext_top_3q.png",      (52.0, -76.0, 56.0), (0.0, 2.0,  6.0), lens=32.0)
    _snap("ext_courtyard.png",   (0.0,  -30.0, 11.0), (0.0, 10.0, 9.0), lens=24.0)
    _snap("ext_3q_back.png",     (-68.0, 74.0, 36.0), (0.0,  4.0, 10.0), lens=34.0)

    lights = []
    for lx, ly, lz in [(-26.0, -12.0, 11.5), (-26.0, 4.0, 11.5), (-16.0, 19.0, 11.5), (16.0, 19.0, 11.5), (26.0, -6.0, 11.5)]:
        ld = bpy.data.lights.new("IntFill", type="POINT"); ld.energy = 360.0
        lo = bpy.data.objects.new("IntFill", ld); lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo); lights.append(lo)

    _snap("room_guru.png",   (-19.5, -19.0, 7.2), (-32.0, -5.0,  5.0), lens=22.0)
    _snap("room_toilet.png", (-19.5,   4.0, 7.2), (-33.0,  4.0,  4.5), lens=22.0)
    _snap("room_kelas1.png", (-31.0,  13.0, 7.5), ( -2.0, 22.0,  5.2), lens=22.0)

    for lo in lights:
        bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)


def build_all(do_bake=False):
    kl.reset_scene()
    mats, mi = make_materials()
    glass_mat = make_glass_material()

    plinth = build_plinth_and_courtyard(mats, mi)
    selasar = build_selasar_columns(mats, mi)
    walls = build_walls(mats, mi)
    plafon = build_plafon(mats, mi)
    roof = build_roof(mats, mi)
    windows, glass = build_windows_and_glass(mats, mi, glass_mat)
    fixtures = build_school_fixtures(mats, mi)

    bake_queue = [
        (2048, plinth),
        (1024, selasar),
        (2048, walls[0]),
        (2048, walls[1]),
        (2048, walls[2]),
        (1024, walls[3]),
        (1024, plafon),
        (2048, roof),
        (1024, windows),
        (2048, fixtures),
    ]
    all_objs = [o for _, o in bake_queue] + [glass]

    total_tris = 0
    for obj in all_objs:
        rep = kl.validate_piece(obj, max_tris=45000, require_closed=True)
        total_tris += rep["triangles"]
    print(f"[B15 SD DESA TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

    scene = bpy.context.scene
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs["Strength"].default_value = 1.25
    sun_data = bpy.data.lights.new("Sun", type="SUN"); sun_data.energy = 2.4
    sun_obj = bpy.data.objects.new("Sun", sun_data)
    sun_obj.rotation_euler = (math.radians(48), math.radians(15), math.radians(-38))
    bpy.context.collection.objects.link(sun_obj)

    if do_bake:
        for res, obj in bake_queue:
            c_p, r_p, n_p = bake_pbr_maps(obj, obj.name, res=res)
            apply_baked_pbr_material(obj, f"{obj.name}_BakedMat", c_p, r_p, n_p)

        kl.ensure_dir(MESH_DIR)
        bpy.ops.object.select_all(action="DESELECT")
        for obj in all_objs:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = all_objs[0]

        glb_out = os.path.join(MESH_DIR, "b15_sd_desa_upload.glb")
        bpy.ops.export_scene.gltf(
            filepath=glb_out,
            export_format="GLB",
            use_selection=True,
            export_apply=True,
            export_image_format="JPEG",
            export_jpeg_quality=85,
            export_materials="EXPORT",
        )
        size_mb = os.path.getsize(glb_out) / (1024 * 1024)
        print(f"[B15 GLB EXPORTED] {glb_out} ({size_mb:.2f} MB)")

    render_qa_shots()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[B15 SAVED] {BLEND_OUT}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    build_all(do_bake=do_bake)
