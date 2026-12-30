r"""Desa Jagad Liya (1996) — B09 Rumah Bata Tepi Bambu
1-Story Exposed Weathered Red-Brick Village House with Recessed Front-Left Veranda — Steam-Quality PBR (2048px)

References:
  - Sheet A (Exterior 2x2): docs/concept/ref_b09_rumah_bata_ext.jpg
  - Sheet B (Interior Cutaway): docs/concept/ref_b09_rumah_bata_int.jpg

Architecture & Constraints:
  - Footprint: 40W x 36D studs (~11.2m x 10.1m) — compact 1-story, spacious 4-player co-op flow.
  - Exposed weathered red-clay brick exterior + grey concrete pilasters; warm cream lime-plaster interior!
  - SINGLE EXTERIOR ENTRANCE ONLY: 1 single front door (5.10W x 8.25H) in front-left veranda nook. ZERO back/side doors.
  - ZERO freestanding interior pillars (exposed overhead dark teak ceiling beams on plafon only).
  - 10 convex-friendly separated MeshParts for 100% accurate Roblox PreciseConvexDecomposition hitboxes.
"""

import math
import os
import sys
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
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "b09_rumah_bata")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "b09_rumah_bata")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "b09_rumah_bata_master.blend")

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (in Roblox Studs; 1 stud = 0.28 m)
# =============================================================================
DECK_Z = 2.00
WALL_H = 11.80
WALL_TOP = DECK_Z + WALL_H  # 13.80
EXT_T = 1.00
INT_T = 0.70

# Overall Footprint: X [-20, +20] (40W), Y [-18, +18] (36D)
X_MIN, X_MAX = -20.0, 20.0
Y_VERANDA = -18.0      # Front edge of plinth AND front wall of protruding right bay
Y_FRONT_L = -11.0      # Recessed front-left veranda back wall (X: -20 .. +4)
Y_BACK = 18.0

# Room Grid Lines
X_BAY_WALL = 4.0       # Separates Left Veranda/Tamu (-20..+4) from Protruding Front-Right Bay (+4..+20)
X_REAR_SPLIT = -4.0    # Separates Back-Left Kamar Belakang (-20..-4) from Back-Right Dapur (-4..+20)
Y_SPLIT = 1.0          # Separates Front rooms (-18/-11 .. +1) from Rear rooms (+1 .. +18)

# Doorway Cutouts (Exact Reusable Single Door Standard: 5.10W x 8.25H)
DOOR_W = 5.10
DOOR_H = 8.25
DOOR_FRONT_X = -1.5    # On Y = Y_FRONT_L (-11.0) inside recessed veranda nook
DOOR_KDEPAN_Y = -5.0   # On X = X_BAY_WALL (+4.0) into Kamar Depan
DOOR_KBEL_X = -12.0    # On Y = Y_SPLIT (+1.0) into Kamar Belakang

# Open Archway from Ruang Tamu into Dapur on Y = Y_SPLIT (+1.0)
ARCH_X = 0.0
ARCH_W = 7.0
ARCH_H = 9.5

# Windows (matching Sheet A & reusable 6.40x6.15 curtain!)
WIN_SILL = 5.00
WIN_H = 5.20           # Top at 10.20
VENT_W = 3.60
VENT_H = 1.60
VENT_SILL = 10.60

WINDOWS = [
    # Front-left veranda wall (Y = -11.0, outward = -Y)
    ("Y", Y_FRONT_L, -12.0, 5.40, WIN_H, WIN_SILL, True, -1),
    # Protruding front-right bay front wall (Y = -18.0, outward = -Y)
    ("Y", Y_VERANDA,  12.0, 5.00, WIN_H, WIN_SILL, True, -1),
    # Left wall (X = -20.0, outward = -X)
    ("X", X_MIN,      -5.0, 5.40, WIN_H, WIN_SILL, True, -1),
    ("X", X_MIN,       9.5, 5.40, WIN_H, WIN_SILL, True, -1),
    # Right wall (X = +20.0, outward = +X)
    ("X", X_MAX,      -8.5, 5.40, WIN_H, WIN_SILL, True, +1),
    ("X", X_MAX,       9.5, 5.40, WIN_H, WIN_SILL, True, +1),
    # Back wall (Y = +18.0, outward = +Y) — 1 bedroom window + 2 high kitchen vents (ZERO back door!)
    ("Y", Y_BACK,    -12.0, 5.00, WIN_H, WIN_SILL, True, +1),
    ("Y", Y_BACK,      4.0, VENT_W, VENT_H, VENT_SILL, False, +1),
    ("Y", Y_BACK,     14.0, VENT_W, VENT_H, VENT_SILL, False, +1),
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


def add_angled_beam(bm, p0, p1, thick, height, mat_idx=0):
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
    bmesh.ops.transform(bm, matrix=Matrix.Translation(mid) @ rot @ Matrix.Diagonal((thick * STUD, height * STUD, length, 1.0)), verts=verts)
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx


def add_dual_wall(bm, axis, coord, t, a0, a1, openings, mat_ext, mat_int, out_sign):
    """Exterior brick layer (0.65t) + interior cream plaster layer (0.35t) with exact openings."""
    ops_sorted = sorted(openings, key=lambda o: o[0] - o[1] * 0.5)
    ht = t * 0.5
    split = out_sign * (ht - t * 0.65)  # boundary between brick (outer) and plaster (inner)

    def _seg(s0, s1, bz0, bz1):
        # Outer brick range & inner plaster range along normal
        if out_sign > 0:
            ext_d0, ext_d1 = split, ht
            int_d0, int_d1 = -ht, split
        else:
            ext_d0, ext_d1 = -ht, split
            int_d0, int_d1 = split, ht
        if axis == "Y":
            add_box(bm, s0, s1, coord + ext_d0, coord + ext_d1, bz0, bz1, mat_ext)
            add_box(bm, s0, s1, coord + int_d0, coord + int_d1, bz0, bz1, mat_int)
        else:
            add_box(bm, coord + ext_d0, coord + ext_d1, s0, s1, bz0, bz1, mat_ext)
            add_box(bm, coord + int_d0, coord + int_d1, s0, s1, bz0, bz1, mat_int)

    cur = a0
    for (oc, ow, oz0, oz1) in ops_sorted:
        o0 = max(a0, oc - ow * 0.5)
        o1 = min(a1, oc + ow * 0.5)
        if o0 > cur + 1e-3:
            _seg(cur, o0, DECK_Z, WALL_TOP)
        if oz0 > DECK_Z + 1e-3:
            _seg(o0, o1, DECK_Z, oz0)
        if WALL_TOP > oz1 + 1e-3:
            _seg(o0, o1, oz1, WALL_TOP)
        cur = max(cur, o1)
    if a1 > cur + 1e-3:
        _seg(cur, a1, DECK_Z, WALL_TOP)


def add_wall_openings(bm, axis, coord, t, a0, a1, openings, mat_idx):
    ops_sorted = sorted(openings, key=lambda o: o[0] - o[1] * 0.5)
    ht = t * 0.5

    def _box(s0, s1, bz0, bz1):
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


def add_kusen_frame(bm, axis, coord, wall_t, c, w, z0, z1, mat_idx, frame_w=0.45, proud=0.14):
    ht = wall_t * 0.5 + proud
    for side in (-1, 1):
        if side == -1:
            s0, s1 = c - w * 0.5 - frame_w, c - w * 0.5 + 0.05
        else:
            s0, s1 = c + w * 0.5 - 0.05, c + w * 0.5 + frame_w
        if axis == "Y":
            add_box(bm, s0, s1, coord - ht, coord + ht, z0, z1 + frame_w, mat_idx)
        else:
            add_box(bm, coord - ht, coord + ht, s0, s1, z0, z1 + frame_w, mat_idx)
    s0 = c - w * 0.5 - frame_w - 0.12
    s1 = c + w * 0.5 + frame_w + 0.12
    if axis == "Y":
        add_box(bm, s0, s1, coord - ht - 0.05, coord + ht + 0.05, z1 - 0.04, z1 + frame_w + 0.12, mat_idx)
    else:
        add_box(bm, coord - ht - 0.05, coord + ht + 0.05, s0, s1, z1 - 0.04, z1 + frame_w + 0.12, mat_idx)


def add_hipped_prism(bm, x0, x1, y0, y1, z_bot, rx0, rx1, ry0, ry1, z_top, mat_idx):
    pts = [
        (x0 * STUD, y0 * STUD, z_bot * STUD),
        (x1 * STUD, y0 * STUD, z_bot * STUD),
        (x1 * STUD, y1 * STUD, z_bot * STUD),
        (x0 * STUD, y1 * STUD, z_bot * STUD),
        (rx0 * STUD, ry0 * STUD, z_top * STUD),
        (rx1 * STUD, ry0 * STUD, z_top * STUD),
        (rx1 * STUD, ry1 * STUD, z_top * STUD),
        (rx0 * STUD, ry1 * STUD, z_top * STUD),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        f = bm.faces.new([vs[i] for i in fi])
        f.material_index = mat_idx


def add_gable_prism_y(bm, y0, y1, x0, x1, z_base, x_peak, z_peak, mat_idx):
    """Closed triangular gable prism spanning Y in [y0, y1] (front-facing gable)."""
    pts = [
        (x0 * STUD, y0 * STUD, z_base * STUD),
        (x1 * STUD, y0 * STUD, z_base * STUD),
        (x_peak * STUD, y0 * STUD, z_peak * STUD),
        (x0 * STUD, y1 * STUD, z_base * STUD),
        (x1 * STUD, y1 * STUD, z_base * STUD),
        (x_peak * STUD, y1 * STUD, z_peak * STUD),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for fi in [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]:
        f = bm.faces.new([vs[i] for i in fi])
        f.material_index = mat_idx


def add_sloped_slab_x(bm, y0, y1, x0, z0, x1, z1, thick, mat_idx):
    """Closed sloped roof plane from (x0, z0) to (x1, z1) spanning Y in [y0, y1]."""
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
        f = bm.faces.new([vs[i] for i in fi])
        f.material_index = mat_idx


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
# STEAM-QUALITY PROCEDURAL PBR MATERIALS
# =============================================================================
def _clear_and_get_bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def make_brick_material(name):
    """Weathered 1996 rural Javanese exposed red-clay brick with lime mortar & base moss."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Use X+Y combined with Z so bricks wrap cleanly on BOTH X-facing and Y-facing walls!
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 3.2
    brick.inputs["Brick Width"].default_value = 0.55
    brick.inputs["Row Height"].default_value = 0.22
    brick.inputs["Mortar Size"].default_value = 0.025
    brick.inputs["Mortar Smooth"].default_value = 0.20
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#96533D")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#6E3B2B")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#9A9589")
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.5; n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    # Base dampness/moss
    map_z = nt.nodes.new("ShaderNodeMapRange")
    map_z.inputs["From Min"].default_value = DECK_Z * STUD
    map_z.inputs["From Max"].default_value = (DECK_Z + 2.5) * STUD
    map_z.inputs["To Min"].default_value = 0.55; map_z.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], map_z.inputs["Value"])

    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = "RGBA"
    mix_m.inputs["B"].default_value = kl.hex_to_linear("#545B46")
    nt.links.new(map_z.outputs["Result"], mix_m.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mix_m.inputs["A"])
    nt.links.new(mix_m.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.88
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.32; bump.inputs["Distance"].default_value = 0.018
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_plaster_material(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.1; n1.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#D6CEBC")
    mix.inputs["B"].default_value = kl.hex_to_linear("#ABA18C")
    nt.links.new(n1.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.14; bump.inputs["Distance"].default_value = 0.012
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_wood_material(name, base_hex="#5A3C26", dark_hex="#332013"):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.0, 2.0, 8.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.5; n.inputs["Detail"].default_value = 10.0
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(base_hex)
    mix.inputs["B"].default_value = kl.hex_to_linear(dark_hex)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.82
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.22; bump.inputs["Distance"].default_value = 0.012
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_material(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 4.4; brick.inputs["Mortar Size"].default_value = 0.035
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#955639")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#6E3E29")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#3B2217")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.30; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_tegel_material(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0; brick.inputs["Scale"].default_value = 1.65
    brick.inputs["Brick Width"].default_value = 0.5; brick.inputs["Row Height"].default_value = 0.5
    brick.inputs["Mortar Size"].default_value = 0.025
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#4E514F")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#434644")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#2C2E2C")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.14; bump.inputs["Distance"].default_value = 0.008
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_concrete_material(name, base_hex="#7B7E76", dark_hex="#595E52"):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.8; n.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(base_hex)
    mix.inputs["B"].default_value = kl.hex_to_linear(dark_hex)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_glass_material():
    mat = bpy.data.materials.new("B09_Glass")
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#9DB0B5")
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["Alpha"].default_value = 0.30
    return mat


def make_materials():
    mats = [
        make_brick_material("B09_BrickExt"),                                        # 0
        make_plaster_material("B09_PlasterInt"),                                    # 1
        make_wood_material("B09_TeakDark", "#4B3220", "#2B1B10"),                   # 2
        make_wood_material("B09_TeakWarm", "#6B4A31", "#452D1C"),                   # 3
        make_genteng_material("B09_Genteng"),                                       # 4
        make_tegel_material("B09_TegelFloor"),                                      # 5
        make_concrete_material("B09_Concrete", "#787B72", "#52584A"),               # 6
    ]
    mi = {"brick": 0, "plaster": 1, "teak": 2, "wood": 3, "genteng": 4, "tegel": 5, "concrete": 6}
    return mats, mi


# =============================================================================
# PART BUILDERS (10 Convex-Friendly Separated MeshParts)
# =============================================================================
def build_plinth_floor(mats, mi):
    bm = bmesh.new()
    add_box(bm, X_MIN - 0.6, X_MAX + 0.6, Y_VERANDA - 0.6, Y_BACK + 0.6, 0.0, 0.55, mi["concrete"])
    add_box(bm, X_MIN, X_MAX, Y_VERANDA, Y_BACK, 0.55, DECK_Z - 0.20, mi["concrete"])
    add_box(bm, X_MIN, X_MAX, Y_VERANDA, Y_BACK, DECK_Z - 0.20, DECK_Z, mi["tegel"])
    # 2 front steps leading into recessed veranda nook (centered on Door_Front X=-1.5)
    s0, s1 = -6.5, 3.5
    add_box(bm, s0, s1, Y_VERANDA - 1.3, Y_VERANDA, 0.0, 1.35, mi["concrete"])
    add_box(bm, s0, s1, Y_VERANDA - 2.6, Y_VERANDA - 1.3, 0.0, 0.68, mi["concrete"])
    return finalize_mesh("b09_plinth_floor1", bm, mats)


def build_porch(mats, mi):
    """2 dark teak veranda posts on tapered concrete umpak bases in front-left nook."""
    bm = bmesh.new()
    py = Y_VERANDA + 1.0  # -17.0
    umpak_h = 1.30
    beam_z0 = WALL_TOP - 0.90  # 12.90
    beam_z1 = WALL_TOP         # 13.80

    for px in (-18.8, -7.0):
        add_frustum(bm, px, py, DECK_Z, DECK_Z + umpak_h, 0.70, 0.70, 0.45, 0.45, mi["concrete"])
        add_box(bm, px - 0.36, px + 0.36, py - 0.36, py + 0.36, DECK_Z + umpak_h, beam_z0, mi["teak"])
        if px > X_MIN + 2.0:
            add_angled_beam(bm, (px - 0.3, py, beam_z0 - 1.7), (px - 1.9, py, beam_z0 + 0.1), 0.26, 0.28, mi["teak"])
        add_angled_beam(bm, (px + 0.3, py, beam_z0 - 1.7), (px + 1.9, py, beam_z0 + 0.1), 0.26, 0.28, mi["teak"])
        add_box(bm, px - 0.30, px + 0.30, py + 0.36, Y_FRONT_L - 0.4, beam_z0 + 0.1, beam_z1 - 0.05, mi["teak"])
        add_angled_beam(bm, (px, py + 0.3, beam_z0 - 1.4), (px, py + 1.8, beam_z0 + 0.15), 0.26, 0.28, mi["teak"])

    # Header beam spanning veranda nook from X_MIN to protruding bay X_BAY_WALL
    add_box(bm, X_MIN - 0.3, X_BAY_WALL + 0.2, py - 0.40, py + 0.40, beam_z0, beam_z1, mi["teak"])
    return finalize_mesh("b09_porch", bm, mats)


def build_exterior_walls(mats, mi):
    # 1. Front recessed wall (Y = -11.0, X: -20..+4) + Protruding front-right bay (Y = -18.0, X: +4..+20; X = +4, Y: -18..-11)
    bm_f = bmesh.new()
    front_l_ops = [
        (DOOR_FRONT_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
        (-12.0, 5.40, WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_dual_wall(bm_f, "Y", Y_FRONT_L, EXT_T, X_MIN, X_BAY_WALL + 0.5, front_l_ops, mi["brick"], mi["plaster"], -1)
    add_kusen_frame(bm_f, "Y", Y_FRONT_L, EXT_T, DOOR_FRONT_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["teak"])

    # Protruding front-right bay front wall (Y = -18.0, X: +4..+20)
    bay_f_ops = [(12.0, 5.00, WIN_SILL, WIN_SILL + WIN_H)]
    add_dual_wall(bm_f, "Y", Y_VERANDA, EXT_T, X_BAY_WALL - 0.5, X_MAX + 0.5, bay_f_ops, mi["brick"], mi["plaster"], -1)
    # Bay return wall (X = +4.0, Y: -18..-11, outward = -X into veranda nook)
    add_dual_wall(bm_f, "X", X_BAY_WALL, EXT_T, Y_VERANDA + 0.5, Y_FRONT_L - 0.5, [], mi["brick"], mi["plaster"], -1)

    # Grey concrete corner pilasters & top ring beam on front facade (wrapping corners cleanly!)
    for px, py in [(X_MIN, Y_FRONT_L), (X_BAY_WALL, Y_VERANDA), (X_MAX, Y_VERANDA)]:
        add_box(bm_f, px - 0.68, px + 0.68, py - 0.68, py + 0.68, DECK_Z, WALL_TOP, mi["concrete"])
    add_box(bm_f, X_BAY_WALL - 0.68, X_MAX + 0.68, Y_VERANDA - 0.68, Y_VERANDA - 0.35, WALL_TOP - 0.65, WALL_TOP, mi["concrete"])
    obj_f = finalize_mesh("b09_wall_front_main", bm_f, mats)

    # 2. Left wall (X = -20.0, Y: -11..+18) + Back-left wall (Y = +18.0, X: -20..0)
    bm_lb = bmesh.new()
    left_ops = [(-5.0, 5.40, WIN_SILL, WIN_SILL + WIN_H), (9.5, 5.40, WIN_SILL, WIN_SILL + WIN_H)]
    add_dual_wall(bm_lb, "X", X_MIN, EXT_T, Y_FRONT_L + 0.5, Y_BACK + 0.5, left_ops, mi["brick"], mi["plaster"], -1)
    back_l_ops = [(-12.0, 5.00, WIN_SILL, WIN_SILL + WIN_H)]
    add_dual_wall(bm_lb, "Y", Y_BACK, EXT_T, X_MIN + 0.5, 0.0, back_l_ops, mi["brick"], mi["plaster"], +1)
    # Concrete pilasters (full corner wrap at X_MIN, Y_BACK)
    add_box(bm_lb, X_MIN - 0.68, X_MIN + 0.68, Y_BACK - 0.68, Y_BACK + 0.68, DECK_Z, WALL_TOP, mi["concrete"])
    add_box(bm_lb, X_MIN - 0.68, X_MIN + 0.25, Y_SPLIT - 0.45, Y_SPLIT + 0.45, DECK_Z, WALL_TOP, mi["concrete"])
    add_box(bm_lb, X_REAR_SPLIT - 0.45, X_REAR_SPLIT + 0.45, Y_BACK - 0.25, Y_BACK + 0.68, DECK_Z, WALL_TOP, mi["concrete"])
    obj_lb = finalize_mesh("b09_wall_left_back", bm_lb, mats)

    # 3. Right wall (X = +20.0, Y: -18..+18) + Back-right wall (Y = +18.0, X: 0..+20)
    bm_rb = bmesh.new()
    right_ops = [(-8.5, 5.40, WIN_SILL, WIN_SILL + WIN_H), (9.5, 5.40, WIN_SILL, WIN_SILL + WIN_H)]
    add_dual_wall(bm_rb, "X", X_MAX, EXT_T, Y_VERANDA + 0.5, Y_BACK + 0.5, right_ops, mi["brick"], mi["plaster"], +1)
    back_r_ops = [(4.0, VENT_W, VENT_SILL, VENT_SILL + VENT_H), (14.0, VENT_W, VENT_SILL, VENT_SILL + VENT_H)]
    add_dual_wall(bm_rb, "Y", Y_BACK, EXT_T, 0.0, X_MAX - 0.5, back_r_ops, mi["brick"], mi["plaster"], +1)
    add_box(bm_rb, X_MAX - 0.68, X_MAX + 0.68, Y_BACK - 0.68, Y_BACK + 0.68, DECK_Z, WALL_TOP, mi["concrete"])
    add_box(bm_rb, X_MAX - 0.25, X_MAX + 0.68, Y_SPLIT - 0.45, Y_SPLIT + 0.45, DECK_Z, WALL_TOP, mi["concrete"])
    obj_rb = finalize_mesh("b09_wall_right_back", bm_rb, mats)

    return [obj_f, obj_lb, obj_rb]


def build_interior_partitions(mats, mi):
    """Interior plastered partition walls with 2 bedroom doors + wide Dapur archway (ZERO freestanding pillars!)."""
    bm = bmesh.new()
    # 1. Kamar Depan wall on X = +4.0 (Y: -11.0 .. +1.0) with Door_KamarDepan at Y = -5.0
    add_wall_openings(bm, "X", X_BAY_WALL, INT_T, Y_FRONT_L + 0.5, Y_SPLIT + 0.35, [(DOOR_KDEPAN_Y, DOOR_W, DECK_Z, DECK_Z + DOOR_H)], mi["plaster"])
    add_kusen_frame(bm, "X", X_BAY_WALL, INT_T, DOOR_KDEPAN_Y, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["teak"])

    # 2. Main East-West divider on Y = +1.0 (X: -20..+20) with Door_KamarBelakang at X=-12.0 and wide Dapur Archway at X=0.0
    y_ops = [
        (DOOR_KBEL_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
        (ARCH_X, ARCH_W, DECK_Z, DECK_Z + ARCH_H),
    ]
    add_wall_openings(bm, "Y", Y_SPLIT, INT_T, X_MIN + 0.5, X_MAX - 0.5, y_ops, mi["plaster"])
    add_kusen_frame(bm, "Y", Y_SPLIT, INT_T, DOOR_KBEL_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["teak"])
    add_kusen_frame(bm, "Y", Y_SPLIT, INT_T, ARCH_X, ARCH_W, DECK_Z, DECK_Z + ARCH_H, mi["teak"])

    # 3. Solid divider between Kamar Belakang & Dapur on X = -4.0 (Y: +1.0 .. +18.0)
    add_box(bm, X_REAR_SPLIT - INT_T * 0.5, X_REAR_SPLIT + INT_T * 0.5, Y_SPLIT + 0.35, Y_BACK - 0.5, DECK_Z, WALL_TOP, mi["plaster"])
    return finalize_mesh("b09_int_partitions", bm, mats)


def build_plafon(mats, mi):
    bm = bmesh.new()
    add_box(bm, X_MIN + 0.4, X_MAX - 0.4, Y_VERANDA + 0.4, Y_BACK - 0.4, WALL_TOP, WALL_TOP + 0.35, mi["wood"])
    for bx in (-14.0, -7.0, 0.0, 7.0, 14.0):
        add_box(bm, bx - 0.22, bx + 0.22, Y_VERANDA + 0.5, Y_BACK - 0.5, WALL_TOP - 0.45, WALL_TOP, mi["teak"])
    for by in (-11.0, -4.5, 1.0, 9.5):
        add_box(bm, X_MIN + 0.5, X_MAX - 0.5, by - 0.24, by + 0.24, WALL_TOP - 0.50, WALL_TOP, mi["teak"])
    return finalize_mesh("b09_plafon", bm, mats)


def build_roof(mats, mi):
    """Main hipped terracotta roof + protruding front-right brick gable bay roof (matching Sheet A!)."""
    bm = bmesh.new()
    z_eave = WALL_TOP + 0.25  # 14.05 (> WALL_TOP=13.80 -> ZERO interior penetration!)
    z_ridge = 22.80

    # 1. Main hipped terracotta roof (front stops cleanly behind protruding brick gable face at Y=-17.5!)
    e_x0, e_x1 = X_MIN - 2.2, X_MAX + 2.2       # -22.2 .. +22.2
    e_y0, e_y1 = Y_VERANDA + 0.6, Y_BACK + 2.2  # -17.4 .. +20.2 (no protrusion across right brick gable!)
    r_x0, r_x1 = -6.5, 6.5
    r_y0, r_y1 = -1.5, 0.5
    add_hipped_prism(bm, e_x0, e_x1, e_y0, e_y1, z_eave, r_x0, r_x1, r_y0, r_y1, z_ridge, mi["genteng"])
    add_box(bm, r_x0 - 0.4, r_x1 + 0.4, r_y0 - 0.25, r_y1 + 0.25, z_ridge - 0.15, z_ridge + 0.55, mi["genteng"])
    # Veranda front-left eave overhang (X: -22.2 .. +3.2, Y: -20.2 .. -16.5) seamlessly continuing front slope
    pts_v = [
        (e_x0 * STUD, (Y_VERANDA - 2.2) * STUD, (z_eave - 0.85) * STUD),
        (3.2 * STUD,  (Y_VERANDA - 2.2) * STUD, (z_eave - 0.85) * STUD),
        (3.2 * STUD,  (Y_VERANDA + 1.5) * STUD, (z_eave + 0.90) * STUD),
        (e_x0 * STUD, (Y_VERANDA + 1.5) * STUD, (z_eave + 0.90) * STUD),
        (e_x0 * STUD, (Y_VERANDA - 2.2) * STUD, (z_eave - 0.35) * STUD),
        (3.2 * STUD,  (Y_VERANDA - 2.2) * STUD, (z_eave - 0.35) * STUD),
        (3.2 * STUD,  (Y_VERANDA + 1.5) * STUD, (z_eave + 1.40) * STUD),
        (e_x0 * STUD, (Y_VERANDA + 1.5) * STUD, (z_eave + 1.40) * STUD),
    ]
    vs_v = [bm.verts.new(p) for p in pts_v]
    for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        f = bm.faces.new([vs_v[i] for i in fi]); f.material_index = mi["genteng"]

    # 4 main hip caps
    for p0, p1 in [
        ((e_x0, e_y0, z_eave + 0.15), (r_x0, r_y0, z_ridge + 0.1)),
        ((e_x1, e_y0, z_eave + 0.15), (r_x1, r_y0, z_ridge + 0.1)),
        ((e_x0, e_y1, z_eave + 0.15), (r_x0, r_y1, z_ridge + 0.1)),
        ((e_x1, e_y1, z_eave + 0.15), (r_x1, r_y1, z_ridge + 0.1)),
    ]:
        add_angled_beam(bm, p0, p1, 0.50, 0.50, mi["genteng"])

    # 3D tile ribs on main hipped roof
    for i in range(1, 9):
        t = i / 9.0
        cz = z_eave + (z_ridge - z_eave) * t
        cx0 = e_x0 + (r_x0 - e_x0) * t; cx1 = e_x1 + (r_x1 - e_x1) * t
        cy0 = e_y0 + (r_y0 - e_y0) * t; cy1 = e_y1 + (r_y1 - e_y1) * t
        add_box(bm, cx0, cx1, cy0 - 0.14, cy0 + 0.14, cz - 0.10, cz + 0.12, mi["genteng"])
        add_box(bm, cx0, cx1, cy1 - 0.14, cy1 + 0.14, cz - 0.10, cz + 0.12, mi["genteng"])
        add_box(bm, cx0 - 0.14, cx0 + 0.14, cy0, cy1, cz - 0.10, cz + 0.12, mi["genteng"])
        add_box(bm, cx1 - 0.14, cx1 + 0.14, cy0, cy1, cz - 0.10, cz + 0.12, mi["genteng"])

    # 2. Protruding Front-Right Brick Gable Bay Roof (X: +2.0..+22.2, Y: -20.5..-1.5, peak X=+12.0, Z=20.6)
    gx_peak = 12.0
    gz_peak = 20.60
    gy0, gy1 = Y_VERANDA - 2.2, -1.5
    add_sloped_slab_x(bm, gy0, gy1, 2.0, z_eave - 0.2, gx_peak, gz_peak, 0.50, mi["genteng"])
    add_sloped_slab_x(bm, gy0, gy1, gx_peak, gz_peak, X_MAX + 2.4, z_eave - 0.2, 0.50, mi["genteng"])
    add_box(bm, gx_peak - 0.35, gx_peak + 0.35, gy0 - 0.15, gy1, gz_peak - 0.15, gz_peak + 0.45, mi["genteng"])
    # Brick gable triangle on front face of bay (Y = Y_VERANDA) + vertical concrete center pilaster
    add_gable_prism_y(bm, Y_VERANDA - 0.5, Y_VERANDA + 0.5, X_BAY_WALL - 0.4, X_MAX + 0.4, WALL_TOP - 0.05, gx_peak, gz_peak - 0.25, mi["brick"])
    add_box(bm, gx_peak - 0.40, gx_peak + 0.40, Y_VERANDA - 0.62, Y_VERANDA - 0.35, WALL_TOP, gz_peak - 0.55, mi["concrete"])
    # Front gable bargeboards
    add_angled_beam(bm, (2.0, gy0 + 0.15, z_eave - 0.35), (gx_peak, gy0 + 0.15, gz_peak - 0.15), 0.35, 0.52, mi["teak"])
    add_angled_beam(bm, (X_MAX + 2.4, gy0 + 0.15, z_eave - 0.35), (gx_peak, gy0 + 0.15, gz_peak - 0.15), 0.35, 0.52, mi["teak"])

    # Perimeter fascia
    add_box(bm, e_x0 - 0.15, 2.0, e_y0 - 0.15, e_y0 + 0.20, z_eave - 0.58, z_eave + 0.10, mi["teak"])
    add_box(bm, e_x0 - 0.15, e_x1 + 0.15, e_y1 - 0.20, e_y1 + 0.15, z_eave - 0.58, z_eave + 0.10, mi["teak"])
    add_box(bm, e_x0 - 0.15, e_x0 + 0.20, e_y0, e_y1, z_eave - 0.58, z_eave + 0.10, mi["teak"])
    add_box(bm, e_x1 - 0.20, e_x1 + 0.15, e_y0, e_y1, z_eave - 0.58, z_eave + 0.10, mi["teak"])

    return finalize_mesh("b09_roof", bm, mats)


def build_windows_and_glass(mats, mi, glass_mat):
    bm_w = bmesh.new()
    bm_g = bmesh.new()
    ft = 0.24
    ht = EXT_T * 0.5 + 0.12

    for (axis, coord, c, w, h, z0, has_shutters, out_s) in WINDOWS:
        z1 = z0 + h
        a0, a1 = c - w * 0.5, c + w * 0.5

        def _wbox(s0, s1, d0, d1, bz0, bz1, m_idx=mi["teak"]):
            if axis == "Y":
                add_box(bm_w, s0, s1, coord + d0, coord + d1, bz0, bz1, m_idx)
            else:
                add_box(bm_w, coord + d0, coord + d1, s0, s1, bz0, bz1, m_idx)

        def _gbox(s0, s1, bz0, bz1):
            if axis == "Y":
                add_box(bm_g, s0, s1, coord - 0.05, coord + 0.05, bz0, bz1, 0)
            else:
                add_box(bm_g, coord - 0.05, coord + 0.05, s0, s1, bz0, bz1, 0)

        _wbox(a0, a0 + ft, -ht, ht, z0, z1)
        _wbox(a1 - ft, a1, -ht, ht, z0, z1)
        # Concrete window sill on exterior (matching Sheet A!)
        _wbox(a0 - 0.22, a1 + 0.22, -ht - 0.10, ht + 0.10, z0 - 0.16, z0 + ft, mi["concrete"])
        _wbox(a0 - 0.14, a1 + 0.14, -ht - 0.05, ht + 0.05, z1 - ft, z1 + 0.12)

        if has_shutters:
            z_tr = z1 - h * 0.22
            _wbox(a0 + ft, a1 - ft, -0.32, 0.32, z_tr - 0.10, z_tr + 0.10)
            _wbox(c - 0.10, c + 0.10, -0.24, 0.24, z0 + ft, z1 - ft)
            z_mid = z0 + (z_tr - z0) * 0.5
            _wbox(a0 + ft, a1 - ft, -0.18, 0.18, z_mid - 0.08, z_mid + 0.08)
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)
        else:
            for k in range(1, 5):
                vx = a0 + (a1 - a0) * (k / 5.0)
                _wbox(vx - 0.08, vx + 0.08, -0.20, 0.20, z0 + ft, z1 - ft, mi["wood"])
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)

    return finalize_mesh("b09_windows", bm_w, mats), finalize_mesh("b09_glass", bm_g, [glass_mat])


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

    color_img = bpy.data.images.new(f"{prefix}_color", width=res, height=res); color_img.colorspace_settings.name = "sRGB"
    rough_img = bpy.data.images.new(f"{prefix}_roughness", width=res, height=res); rough_img.colorspace_settings.name = "Non-Color"
    norm_img = bpy.data.images.new(f"{prefix}_normal", width=res, height=res); norm_img.colorspace_settings.name = "Non-Color"

    def _add_img_node(mat, img):
        nt = mat.node_tree
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = img
        nt.nodes.active = node
        return node

    kl.select_only(obj)
    for bake_type, img, pass_f, fname in [
        ("DIFFUSE", color_img, {"COLOR"}, f"{prefix}_color.png"),
        ("ROUGHNESS", rough_img, set(), f"{prefix}_roughness.png"),
        ("NORMAL", norm_img, set(), f"{prefix}_normal.png"),
    ]:
        tmp_nodes = []
        for slot in obj.material_slots:
            if slot.material and slot.material.use_nodes:
                tmp_nodes.append((slot.material.node_tree, _add_img_node(slot.material, img)))
        if pass_f:
            bpy.ops.object.bake(type=bake_type, pass_filter=pass_f, margin=16)
        else:
            bpy.ops.object.bake(type=bake_type, margin=16)
        out_p = os.path.join(TEX_DIR, fname)
        img.filepath_raw = out_p
        img.file_format = "PNG"
        img.save()
        for nt, n in tmp_nodes:
            nt.nodes.remove(n)

    return (
        os.path.join(TEX_DIR, f"{prefix}_color.png"),
        os.path.join(TEX_DIR, f"{prefix}_roughness.png"),
        os.path.join(TEX_DIR, f"{prefix}_normal.png"),
    )


def apply_baked_pbr_material(obj, mat_name, color_path, rough_path, norm_path):
    mat = bpy.data.materials.new(mat_name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0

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

    def _snap(fname, eye_s, tgt_s, ortho=False, ortho_scale=54.0, lens=28.0):
        cam_data.type = "ORTHO" if ortho else "PERSP"
        cam_data.ortho_scale = ortho_scale * STUD
        cam_data.lens = lens
        eye = Vector(eye_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam_obj.location = eye
        cam_obj.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, fname)
        bpy.ops.render.render(write_still=True)

    _snap("ext_front_ortho.png", (0.0, -72.0, 11.0), (0.0, 0.0, 11.0), ortho=True, ortho_scale=54.0)
    _snap("ext_side_ortho.png",  (72.0,  0.0, 11.0), (0.0, 0.0, 11.0), ortho=True, ortho_scale=50.0)
    _snap("ext_3q_front.png",    (44.0, -48.0, 21.0), (0.0, 0.0, 9.0), lens=35.0)
    _snap("ext_3q_back.png",    (-46.0,  50.0, 21.0), (0.0, 0.0, 9.0), lens=35.0)

    lights = []
    for lx, ly, lz in [(-8.0, -5.0, 11.0), (12.0, -8.0, 11.0), (-12.0, 9.5, 11.0), (8.0, 9.5, 11.0)]:
        ld = bpy.data.lights.new("IntFill", type="POINT"); ld.energy = 260.0
        lo = bpy.data.objects.new("IntFill", ld); lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo); lights.append(lo)

    _snap("room_tamu.png",   (2.0, -9.0, 7.5), (-15.0, -3.0, 5.5), lens=24.0)
    _snap("room_dapur.png",  (0.0,  3.0, 7.5), (12.0, 16.0, 6.0), lens=24.0)
    _snap("room_kdepan.png", (6.0, -5.0, 7.5), (17.0, -14.0, 5.5), lens=24.0)
    _snap("room_kbel.png",  (-12.0, 3.0, 7.5), (-14.0, 16.0, 5.5), lens=24.0)

    for lo in lights:
        bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)


def build_all(do_bake=False):
    kl.reset_scene()
    mats, mi = make_materials()
    glass_mat = make_glass_material()

    plinth = build_plinth_floor(mats, mi)
    porch = build_porch(mats, mi)
    ext_walls = build_exterior_walls(mats, mi)
    int_part = build_interior_partitions(mats, mi)
    plafon = build_plafon(mats, mi)
    roof = build_roof(mats, mi)
    windows, glass = build_windows_and_glass(mats, mi, glass_mat)

    bake_queue = [
        (2048, plinth),
        (1024, porch),
        (2048, ext_walls[0]),
        (2048, ext_walls[1]),
        (2048, ext_walls[2]),
        (2048, int_part),
        (1024, plafon),
        (2048, roof),
        (1024, windows),
    ]
    all_objs = [o for _, o in bake_queue] + [glass]

    total_tris = 0
    for obj in all_objs:
        rep = kl.validate_piece(obj, max_tris=45000, require_closed=True)
        total_tris += rep["triangles"]
    print(f"[B09 STEAM-QUALITY TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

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

        glb_out = os.path.join(MESH_DIR, "b09_rumah_bata_upload.glb")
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
        print(f"[B09 GLB EXPORTED] {glb_out} ({size_mb:.2f} MB)")

    render_qa_shots()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[B09 SAVED] {BLEND_OUT}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    build_all(do_bake=do_bake)
