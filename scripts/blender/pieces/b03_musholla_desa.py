r"""Desa Jagad Liya (1996) — B03 Musholla Desa
1-Story Traditional Javanese Whitewashed-Brick Musholla with 2-Tier Tajug Roof, Mustaka Finial & Tempat Wudhu — Steam-Quality PBR (2048px)

Reference: docs/concept/ref_3d_musholla_cungkup.jpg (left building)

Architecture & Constraints:
  - Footprint: 34W x 36D studs (~9.52m x 10.08m) — compact, authentic 4-player co-op village Musholla.
  - Weathered whitewashed brick walls (bata kapur putih) with mossy base patina + muted mosque-green wood trim.
  - Iconic 2-tier Javanese Tajug (atap tumpang) mossy olive-green clay tile roof + tin/silver mustaka finial spire!
  - Front Serambi porch with tiled Tempat Wudhu basin & 2 brass faucets on the right side.
  - SINGLE EXTERIOR ENTRANCE ONLY: 1 centered double front door (6.30W x 10.00H). ZERO back/side exterior doors.
  - ZERO freestanding interior pillars (open Ruang Sholat Utama + recessed Mihrab niche + back-right Ruang Toa/Gudang).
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
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "b03_musholla_desa")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "b03_musholla_desa")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "b03_musholla_desa_master.blend")

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (in Roblox Studs; 1 stud = 0.28 m)
# =============================================================================
DECK_Z = 2.00
WALL_H = 12.00
WALL_TOP = DECK_Z + WALL_H  # 14.00
EXT_T = 1.00
INT_T = 0.70

# Main Footprint: X [-17, +17] (34W), Y [-18, +18] (36D including 10-stud serambi)
X_MIN, X_MAX = -17.0, 17.0
Y_SERAMBI = -18.0
Y_FRONT = -8.0
Y_BACK = 18.0

# Back-Right Ruang Toa / Gudang Sajadah: X [+6.5 .. +17.0], Y [+7.0 .. +18.0]
X_TOA = 6.5
Y_TOA = 7.0

# Doorway Cutouts (Exact Reusable Standards)
DOOR_FRONT_X = 0.0
DOOR_FRONT_W = 6.30
DOOR_FRONT_H = 10.00   # Double front door
DOOR_TOA_Y = 12.5
DOOR_INT_W = 5.10
DOOR_INT_H = 8.25

# Windows & High Vents (matching ref_3d_musholla_cungkup.jpg!)
WIN_SILL = 5.00
WIN_H = 5.20
VENT_W = 3.40
VENT_H = 1.60
VENT_SILL = 10.60

WINDOWS = [
    # Front wall flanking double front door (high green vents + windows)
    ("Y", Y_FRONT, -10.5, 4.40, WIN_H, WIN_SILL, True, -1),
    ("Y", Y_FRONT,  10.5, 4.40, WIN_H, WIN_SILL, True, -1),
    # Left wall (2 louvered windows + 2 high vents)
    ("X", X_MIN,    -1.0, 5.20, WIN_H, WIN_SILL, True, -1),
    ("X", X_MIN,    10.0, 5.20, WIN_H, WIN_SILL, True, -1),
    # Right wall (1 main prayer window + 1 high vent for Ruang Toa)
    ("X", X_MAX,    -1.0, 5.20, WIN_H, WIN_SILL, True, +1),
    ("X", X_MAX,    12.5, VENT_W, VENT_H, VENT_SILL, False, +1),
    # Back wall (2 high vents flanking central Mihrab niche — ZERO back door!)
    ("Y", Y_BACK,  -10.5, VENT_W, VENT_H, VENT_SILL, False, +1),
    ("Y", Y_BACK,   11.5, VENT_W, VENT_H, VENT_SILL, False, +1),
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
        f = bm.faces.new([vs_b[i], vs_b[j], vs_t[j], vs_t[i]])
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


def add_sloped_slab(bm, x0, x1, y0, z0, y1, z1, thick, mat_idx):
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
        f = bm.faces.new([vs[i] for i in fi])
        f.material_index = mat_idx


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


def make_whitewash_brick_material(name):
    """Weathered whitewashed brick (bata kapur putih) with mossy green base patina."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0]); nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 3.2; brick.inputs["Brick Width"].default_value = 0.55; brick.inputs["Row Height"].default_value = 0.22
    brick.inputs["Mortar Size"].default_value = 0.022
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#D6D6CE")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#C4C5BC")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#9EA097")
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    map_z = nt.nodes.new("ShaderNodeMapRange")
    map_z.inputs["From Min"].default_value = DECK_Z * STUD; map_z.inputs["From Max"].default_value = (DECK_Z + 3.0) * STUD
    map_z.inputs["To Min"].default_value = 0.72; map_z.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], map_z.inputs["Value"])

    mul_m = nt.nodes.new("ShaderNodeMath"); mul_m.operation = "MULTIPLY"
    nt.links.new(map_z.outputs["Result"], mul_m.inputs[0]); nt.links.new(n.outputs["Fac"], mul_m.inputs[1])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["B"].default_value = kl.hex_to_linear("#5B6B47")  # damp moss patina
    nt.links.new(mul_m.outputs["Value"], mix.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.88
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.24; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_mosque_green_wood(name):
    """Muted weathered mosque-green painted wood (frames, fascia, shutters)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.5; n.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#4F7552")
    mix.inputs["B"].default_value = kl.hex_to_linear("#355038")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.80
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.18; bump.inputs["Distance"].default_value = 0.01
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_mossy_olive_genteng(name):
    """Iconic weathered olive-moss clay roof tiles (matching ref_3d_musholla_cungkup.jpg!)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 4.6; brick.inputs["Mortar Size"].default_value = 0.035
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#788156")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#5E6642")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#3A402A")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.30; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_ceramic_tile_material(name, c1="#5A695E", c2="#4E5C52"):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0; brick.inputs["Scale"].default_value = 1.65
    brick.inputs["Brick Width"].default_value = 0.5; brick.inputs["Row Height"].default_value = 0.5
    brick.inputs["Mortar Size"].default_value = 0.025
    brick.inputs["Color1"].default_value = kl.hex_to_linear(c1)
    brick.inputs["Color2"].default_value = kl.hex_to_linear(c2)
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#353D37")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.65
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.14; bump.inputs["Distance"].default_value = 0.008
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_concrete_material(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.6; n.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#878A81")
    mix.inputs["B"].default_value = kl.hex_to_linear("#5B634F")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    return mat


def make_tin_metal_material(name, hex_c="#A5ACB0"):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear(hex_c)
    bsdf.inputs["Metallic"].default_value = 0.45
    bsdf.inputs["Roughness"].default_value = 0.48
    return mat


def make_glass_material():
    mat = bpy.data.materials.new("B03_Glass")
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#9DB0B5")
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["Alpha"].default_value = 0.30
    return mat


def make_simple_pbr(name, hex_c, rough=0.78, bump_scale=28.0, bump_str=0.08):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = bump_scale
    n1.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    base = kl.hex_to_linear(hex_c)
    dark = (base[0] * 0.78, base[1] * 0.78, base[2] * 0.78, 1.0)
    mix.inputs[6].default_value = dark
    mix.inputs[7].default_value = base
    nt.links.new(n1.outputs["Fac"], mix.inputs[0])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_materials():
    mats = [
        make_whitewash_brick_material("B03_WhiteBrick"),                             # 0
        make_mosque_green_wood("B03_GreenWood"),                                     # 1
        make_mossy_olive_genteng("B03_OliveGenteng"),                                # 2
        make_ceramic_tile_material("B03_PrayerFloor", "#556459", "#4B594F"),         # 3
        make_concrete_material("B03_Concrete"),                                      # 4
        make_ceramic_tile_material("B03_WudhuTile", "#C8CCC4", "#B5B9B0"),           # 5
        make_tin_metal_material("B03_MustakaTin", "#A9B0B4"),                        # 6
        make_tin_metal_material("B03_BrassFaucet", "#A58845"),                       # 7
        make_simple_pbr("B03_TeakWood", "#5A3821", rough=0.58, bump_scale=36.0, bump_str=0.14),   # 8
        make_simple_pbr("B03_ClothWhite", "#D6D4CC", rough=0.88, bump_scale=55.0, bump_str=0.06), # 9
        make_simple_pbr("B03_CarpetGreen", "#225B3B", rough=0.92, bump_scale=65.0, bump_str=0.10),# 10
        make_simple_pbr("B03_BookGold", "#9A7A3A", rough=0.55, bump_scale=40.0, bump_str=0.05),   # 11
        make_simple_pbr("B03_SarungMaroon", "#6B2B2B", rough=0.86, bump_scale=50.0, bump_str=0.08),# 12
    ]
    mi = {
        "brick": 0, "green": 1, "genteng": 2, "floor": 3, "concrete": 4,
        "wudhu": 5, "tin": 6, "brass": 7, "teak": 8, "cloth": 9,
        "carpet": 10, "gold": 11, "maroon": 12,
    }
    return mats, mi


# =============================================================================
# PART BUILDERS (10 Convex-Friendly Separated MeshParts)
# =============================================================================
def build_plinth_floor(mats, mi):
    bm = bmesh.new()
    add_box(bm, X_MIN - 0.6, X_MAX + 0.6, Y_SERAMBI - 0.6, Y_BACK + 0.6, 0.0, 0.55, mi["concrete"])
    add_box(bm, X_MIN, X_MAX, Y_SERAMBI, Y_BACK, 0.55, DECK_Z - 0.20, mi["concrete"])
    add_box(bm, X_MIN, X_MAX, Y_SERAMBI, Y_BACK, DECK_Z - 0.20, DECK_Z, mi["floor"])
    # 2 Centered Front Concrete Steps
    add_box(bm, -5.5, 5.5, Y_SERAMBI - 1.3, Y_SERAMBI, 0.0, 1.35, mi["concrete"])
    add_box(bm, -5.5, 5.5, Y_SERAMBI - 2.6, Y_SERAMBI - 1.3, 0.0, 0.68, mi["concrete"])
    # Right-Side Extended Tempat Wudhu Concrete Slab (X: +17.0 .. +23.8, Y: -6.0 .. +15.0)
    add_box(bm, X_MAX, X_MAX + 7.2, -6.4, 15.4, 0.0, 0.55, mi["concrete"])
    add_box(bm, X_MAX, X_MAX + 6.8, -6.0, 15.0, 0.55, 1.25, mi["concrete"])
    add_box(bm, X_MAX, X_MAX + 6.8, -6.0, 15.0, 1.25, 1.45, mi["wudhu"])
    # Low transition step connecting Front Serambi -> Side Wudhu
    add_box(bm, X_MAX, X_MAX + 3.2, -8.4, -6.0, 0.0, 0.85, mi["concrete"])
    return finalize_mesh("b03_plinth_floor1", bm, mats)


def build_serambi_and_wudhu(mats, mi):
    """Open front serambi columns + long right-side Tempat Wudhu (4 brass faucets, tiled splashback & trough)!"""
    bm = bmesh.new()
    py = Y_SERAMBI + 1.0  # -17.0
    beam_z0 = 11.20
    beam_z1 = 12.00

    # Symmetrical 4-column front serambi (completely clear walkway into double front door!)
    for px in (-16.0, -5.5, 5.5, 16.0):
        add_box(bm, px - 0.50, px + 0.50, py - 0.50, py + 0.50, DECK_Z, beam_z0, mi["concrete"])
        add_angled_beam(bm, (px, py, beam_z1), (px, Y_FRONT - 0.3, WALL_TOP - 0.15), 0.35, 0.40, mi["green"])
    add_box(bm, X_MIN - 0.3, X_MAX + 0.3, py - 0.45, py + 0.45, beam_z0, beam_z1, mi["green"])

    # Long Side Tempat Wudhu along Right Exterior Wall (X: +17.45 .. +23.5, Y: -5.2 .. +14.2)
    wz0 = 1.45
    # 3 Slender concrete support posts for side wudhu lean-to roof
    w_post_x = X_MAX + 6.1
    w_beam_z0, w_beam_z1 = 10.75, 11.45
    for wy in (-5.0, 4.5, 14.0):
        add_box(bm, w_post_x - 0.42, w_post_x + 0.42, wy - 0.42, wy + 0.42, wz0, w_beam_z0, mi["concrete"])
        add_angled_beam(bm, (w_post_x, wy, w_beam_z1), (X_MAX + 0.3, wy, 13.55), 0.32, 0.36, mi["green"])
    add_box(bm, w_post_x - 0.38, w_post_x + 0.38, -5.6, 14.6, w_beam_z0, w_beam_z1, mi["green"])

    # Long Tiled Splashback Wall against Right Exterior Wall (Z: 1.45..5.15 -> cleanly below WIN_SILL=5.40!)
    wy0, wy1 = -4.8, 13.8
    add_box(bm, X_MAX + 0.45, X_MAX + 1.15, wy0, wy1, wz0, 5.15, mi["wudhu"])
    # Top cap ledge on splashback wall
    add_box(bm, X_MAX + 0.45, X_MAX + 1.25, wy0 - 0.1, wy1 + 0.1, 5.05, 5.25, mi["concrete"])

    # Long Drainage Trough & Low Standing Curb (X: +18.15 .. +20.85, Y: -4.8 .. +13.8)
    add_box(bm, X_MAX + 3.25, X_MAX + 3.85, wy0, wy1, wz0, wz0 + 1.15, mi["concrete"])          # outer curb
    add_box(bm, X_MAX + 1.15, X_MAX + 3.85, wy0, wy0 + 0.55, wz0, wz0 + 1.15, mi["concrete"])   # front end curb
    add_box(bm, X_MAX + 1.15, X_MAX + 3.85, wy1 - 0.55, wy1, wz0, wz0 + 1.15, mi["concrete"])   # back end curb
    add_box(bm, X_MAX + 1.15, X_MAX + 3.25, wy0 + 0.55, wy1 - 0.55, wz0, wz0 + 0.35, mi["floor"]) # wet drain trough

    # 4 Brass Faucets (Keran Wudhu) evenly spaced along the long splashback wall!
    for fy in (-2.4, 2.2, 6.8, 11.4):
        # Horizontal brass pipe sticking out (+X)
        add_box(bm, X_MAX + 1.10, X_MAX + 2.05, fy - 0.14, fy + 0.14, wz0 + 2.45, wz0 + 2.72, mi["brass"])
        # Downward spout nozzle
        add_box(bm, X_MAX + 1.80, X_MAX + 2.05, fy - 0.12, fy + 0.12, wz0 + 2.12, wz0 + 2.50, mi["brass"])
        # Top T-handle valve
        add_box(bm, X_MAX + 1.48, X_MAX + 1.72, fy - 0.28, fy + 0.28, wz0 + 2.72, wz0 + 2.94, mi["brass"])

    return finalize_mesh("b03_porch_wudhu", bm, mats)


def build_exterior_walls(mats, mi):
    # 1. Front wall (Y = -8.0) — ONLY 1 centered double front door!
    bm_f = bmesh.new()
    front_ops = [
        (DOOR_FRONT_X, DOOR_FRONT_W, DECK_Z, DECK_Z + DOOR_FRONT_H),
        (-10.5, 4.40, WIN_SILL, WIN_SILL + WIN_H),
        ( 10.5, 4.40, WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_wall_openings(bm_f, "Y", Y_FRONT, EXT_T, X_MIN, X_MAX, front_ops, mi["brick"])
    add_kusen_frame(bm_f, "Y", Y_FRONT, EXT_T, DOOR_FRONT_X, DOOR_FRONT_W, DECK_Z, DECK_Z + DOOR_FRONT_H, mi["green"])
    # Corner pilasters
    for px in (X_MIN, X_MAX):
        add_box(bm_f, px - 0.65, px + 0.65, Y_FRONT - 0.65, Y_FRONT + 0.65, DECK_Z, WALL_TOP, mi["concrete"])
    obj_f = finalize_mesh("b03_wall_front_main", bm_f, mats)

    # 2. Left wall (X = -17.0) + Back-left wall (Y = +18.0, X: -17..0)
    bm_lb = bmesh.new()
    left_ops = [(-1.0, 5.20, WIN_SILL, WIN_SILL + WIN_H), (10.0, 5.20, WIN_SILL, WIN_SILL + WIN_H)]
    add_wall_openings(bm_lb, "X", X_MIN, EXT_T, Y_FRONT + 0.5, Y_BACK + 0.5, left_ops, mi["brick"])
    back_l_ops = [(-10.5, VENT_W, VENT_SILL, VENT_SILL + VENT_H)]
    add_wall_openings(bm_lb, "Y", Y_BACK, EXT_T, X_MIN + 0.5, 0.0, back_l_ops, mi["brick"])
    add_box(bm_lb, X_MIN - 0.65, X_MIN + 0.65, Y_BACK - 0.65, Y_BACK + 0.65, DECK_Z, WALL_TOP, mi["concrete"])
    obj_lb = finalize_mesh("b03_wall_left_back", bm_lb, mats)

    # 3. Right wall (X = +17.0) + Back-right wall (Y = +18.0, X: 0..+17)
    bm_rb = bmesh.new()
    right_ops = [(-1.0, 5.20, WIN_SILL, WIN_SILL + WIN_H), (12.5, VENT_W, VENT_SILL, VENT_SILL + VENT_H)]
    add_wall_openings(bm_rb, "X", X_MAX, EXT_T, Y_FRONT + 0.5, Y_BACK + 0.5, right_ops, mi["brick"])
    back_r_ops = [(11.5, VENT_W, VENT_SILL, VENT_SILL + VENT_H)]
    add_wall_openings(bm_rb, "Y", Y_BACK, EXT_T, 0.0, X_MAX - 0.5, back_r_ops, mi["brick"])
    add_box(bm_rb, X_MAX - 0.65, X_MAX + 0.65, Y_BACK - 0.65, Y_BACK + 0.65, DECK_Z, WALL_TOP, mi["concrete"])
    obj_rb = finalize_mesh("b03_wall_right_back", bm_rb, mats)

    return [obj_f, obj_lb, obj_rb]


def build_interior_partitions(mats, mi):
    """Back-right Ruang Toa/Gudang partition + ornamental Mihrab arch frame on Qibla back wall!"""
    bm = bmesh.new()
    # Ruang Toa left wall on X = +6.5 (Y: +7.0 .. +18.0) with single doorway at Y = +12.5
    add_wall_openings(bm, "X", X_TOA, INT_T, Y_TOA - 0.35, Y_BACK - 0.5, [(DOOR_TOA_Y, DOOR_INT_W, DECK_Z, DECK_Z + DOOR_INT_H)], mi["brick"])
    add_kusen_frame(bm, "X", X_TOA, INT_T, DOOR_TOA_Y, DOOR_INT_W, DECK_Z, DECK_Z + DOOR_INT_H, mi["green"])
    # Ruang Toa front wall on Y = +7.0 (X: +6.5 .. +17.0)
    add_box(bm, X_TOA + 0.35, X_MAX - 0.5, Y_TOA - INT_T * 0.5, Y_TOA + INT_T * 0.5, DECK_Z, WALL_TOP, mi["brick"])

    # Mihrab decorative frame centered at X = -1.5, Y = +17.35 (on Qibla wall, clear of Ruang Toa!)
    mx = -1.5
    add_box(bm, mx - 3.6, mx - 3.0, Y_BACK - 1.15, Y_BACK - 0.45, DECK_Z, DECK_Z + 8.6, mi["green"])
    add_box(bm, mx + 3.0, mx + 3.6, Y_BACK - 1.15, Y_BACK - 0.45, DECK_Z, DECK_Z + 8.6, mi["green"])
    add_box(bm, mx - 3.8, mx + 3.8, Y_BACK - 1.25, Y_BACK - 0.45, DECK_Z + 8.4, DECK_Z + 9.2, mi["green"])
    add_angled_beam(bm, (mx - 3.0, Y_BACK - 0.85, DECK_Z + 8.4), (mx, Y_BACK - 0.85, DECK_Z + 10.6), 0.55, 0.55, mi["green"])
    add_angled_beam(bm, (mx + 3.0, Y_BACK - 0.85, DECK_Z + 8.4), (mx, Y_BACK - 0.85, DECK_Z + 10.6), 0.55, 0.55, mi["green"])

    return finalize_mesh("b03_int_partitions", bm, mats)


def build_prayer_fixtures(mats, mi):
    """Mimbar Kayu Jati inside Mihrab + Rak Alat Sholat (Mukena, Sarung, Al-Quran) + Karpet Shaf + Bedug Serambi!"""
    bm = bmesh.new()

    # 1. MIMBAR KAYU JATI (Right side of Mihrab at X = +3.9, Y: +13.8 .. +16.9 — leaves center Mihrab open for Imam!)
    mx = -1.5        # Mihrab & Sajadah Imam center
    mbx = 3.9        # Mimbar tucked neatly to the right of Mihrab (clear of Ruang Toa wall X=+6.5 & Door_Toa Y=+12.5)
    # Stepped wooden base platform
    add_box(bm, mbx - 1.55, mbx + 1.55, 14.3, 16.9, DECK_Z, DECK_Z + 0.85, mi["teak"])
    add_box(bm, mbx - 1.35, mbx + 1.35, 15.1, 16.9, DECK_Z + 0.85, DECK_Z + 1.60, mi["teak"])
    # Front pulpit panel (carved frame + gold accent trim)
    add_box(bm, mbx - 1.45, mbx + 1.45, 13.75, 14.35, DECK_Z, DECK_Z + 4.35, mi["teak"])
    add_box(bm, mbx - 1.10, mbx + 1.10, 13.65, 13.80, DECK_Z + 0.65, DECK_Z + 3.85, mi["gold"])
    add_box(bm, mbx - 0.92, mbx + 0.92, 13.60, 13.72, DECK_Z + 0.90, DECK_Z + 3.60, mi["teak"])
    # Sloped reading lectern top + open Al-Quran on mimbar
    add_sloped_slab(bm, mbx - 1.55, mbx + 1.55, 13.55, DECK_Z + 4.35, 14.65, DECK_Z + 4.85, 0.22, mi["teak"])
    add_box(bm, mbx - 0.55, mbx + 0.55, 13.85, 14.45, DECK_Z + 4.60, DECK_Z + 4.78, mi["cloth"])
    # Side armrests & 4 corner finial posts
    for sx in (-1.45, 1.25):
        add_box(bm, mbx + sx, mbx + sx + 0.22, 14.3, 16.9, DECK_Z + 0.85, DECK_Z + 3.55, mi["teak"])
    for px, py in [(mbx - 1.45, 13.85), (mbx + 1.25, 13.85), (mbx - 1.45, 16.70), (mbx + 1.25, 16.70)]:
        add_box(bm, px, px + 0.22, py, py + 0.22, DECK_Z, DECK_Z + 5.20, mi["teak"])
        add_box(bm, px - 0.04, px + 0.26, py - 0.04, py + 0.26, DECK_Z + 5.20, DECK_Z + 5.45, mi["gold"])
    # Small preacher seat inside mimbar
    add_box(bm, mbx - 1.20, mbx + 1.20, 15.85, 16.75, DECK_Z + 1.60, DECK_Z + 3.05, mi["teak"])

    # 2. RAK ALAT SHOLAT (Back-left corner: X: -16.4 .. -14.5, Y: +12.2 .. +17.0 — clear of windows!)
    rx0, rx1, ry0, ry1 = -16.4, -14.5, 12.2, 17.0
    add_box(bm, rx0, rx0 + 0.18, ry0, ry1, DECK_Z, DECK_Z + 6.8, mi["teak"])       # back board
    add_box(bm, rx0, rx1, ry0, ry0 + 0.22, DECK_Z, DECK_Z + 6.8, mi["teak"])       # front side
    add_box(bm, rx0, rx1, ry1 - 0.22, ry1, DECK_Z, DECK_Z + 6.8, mi["teak"])       # back side
    for sz in (DECK_Z + 0.35, DECK_Z + 2.0, DECK_Z + 3.65, DECK_Z + 5.20, DECK_Z + 6.65):
        add_box(bm, rx0, rx1, ry0, ry1, sz, sz + 0.18, mi["teak"])
    # Shelf 1 (bottom): Rolled Sajadah tubes
    for sy in (12.85, 13.55, 14.25, 15.40, 16.15):
        add_box(bm, rx0 + 0.3, rx1 - 0.15, sy - 0.24, sy + 0.24, DECK_Z + 0.55, DECK_Z + 1.05, mi["carpet"])
    # Shelf 2: Folded Sarung (maroon & green) stacks
    for sy, m_i in [(13.1, mi["maroon"]), (14.4, mi["carpet"]), (15.8, mi["maroon"])]:
        add_box(bm, rx0 + 0.3, rx1 - 0.15, sy - 0.50, sy + 0.50, DECK_Z + 2.20, DECK_Z + 2.65, m_i)
        add_box(bm, rx0 + 0.35, rx1 - 0.20, sy - 0.45, sy + 0.45, DECK_Z + 2.68, DECK_Z + 3.10, mi["cloth"])
    # Shelf 3: Folded White Mukena bundles
    for sy in (13.0, 14.45, 15.9):
        add_box(bm, rx0 + 0.28, rx1 - 0.12, sy - 0.55, sy + 0.55, DECK_Z + 3.85, DECK_Z + 4.35, mi["cloth"])
        add_box(bm, rx0 + 0.34, rx1 - 0.18, sy - 0.48, sy + 0.48, DECK_Z + 4.38, DECK_Z + 4.78, mi["cloth"])
    # Shelf 4 (top): Standing & stacked Al-Quran books (emerald green + gold spines)
    for k in range(8):
        by = 12.60 + k * 0.30
        add_box(bm, rx0 + 0.35, rx1 - 0.20, by, by + 0.20, DECK_Z + 5.40, DECK_Z + 6.35, mi["carpet"] if k % 2 == 0 else mi["gold"])
    for st in range(3):
        add_box(bm, rx0 + 0.35, rx1 - 0.20, 15.25, 16.55, DECK_Z + 5.40 + st * 0.24, DECK_Z + 5.60 + st * 0.24, mi["gold"] if st == 2 else mi["maroon"])

    # 3. SAJADAH IMAM + 2 BARIS KARPET SHAF (clean low-profile woven prayer mats, Z: 2.00..2.09)
    # Sajadah Imam centered cleanly inside the open Mihrab arch!
    add_box(bm, mx - 1.65, mx + 1.65, 13.0, 16.4, DECK_Z, DECK_Z + 0.08, mi["carpet"])
    add_box(bm, mx - 1.50, mx + 1.50, 13.15, 13.32, DECK_Z + 0.05, DECK_Z + 0.09, mi["gold"])
    add_box(bm, mx - 1.50, mx + 1.50, 16.08, 16.25, DECK_Z + 0.05, DECK_Z + 0.09, mi["gold"])
    # 2 Long Shaf Carpet Runners across Ruang Sholat (leaving wide front landing & Ruang Toa aisle!)
    for cy0, cy1 in [(5.4, 8.6), (0.8, 4.0)]:
        add_box(bm, -14.0, 5.2, cy0, cy1, DECK_Z, DECK_Z + 0.08, mi["carpet"])
        add_box(bm, -13.8, 5.0, cy0 + 0.15, cy0 + 0.30, DECK_Z + 0.05, DECK_Z + 0.09, mi["gold"])
        add_box(bm, -13.8, 5.0, cy1 - 0.30, cy1 - 0.15, DECK_Z + 0.05, DECK_Z + 0.09, mi["gold"])

    # 4. BEDUG KECIL DI SERAMBI DEPAN KIRI (X: -14.6 .. -10.4, Y: -15.2 .. -12.6, clear of door!)
    bx, by = -12.5, -13.9
    # Wooden trestle legs
    for sx in (-1.55, 1.55):
        add_box(bm, bx + sx - 0.20, bx + sx + 0.20, by - 1.15, by - 0.85, DECK_Z, DECK_Z + 3.4, mi["teak"])
        add_box(bm, bx + sx - 0.20, bx + sx + 0.20, by + 0.85, by + 1.15, DECK_Z, DECK_Z + 3.4, mi["teak"])
        add_box(bm, bx + sx - 0.20, bx + sx + 0.20, by - 1.15, by + 1.15, DECK_Z + 1.0, DECK_Z + 1.30, mi["teak"])
    # Horizontal timber drum body + cream drumhead ends
    add_box(bm, bx - 1.75, bx + 1.75, by - 0.85, by + 0.85, DECK_Z + 1.55, DECK_Z + 3.25, mi["teak"])
    add_box(bm, bx - 1.82, bx - 1.74, by - 0.72, by + 0.72, DECK_Z + 1.68, DECK_Z + 3.12, mi["cloth"])
    add_box(bm, bx + 1.74, bx + 1.82, by - 0.72, by + 0.72, DECK_Z + 1.68, DECK_Z + 3.12, mi["cloth"])
    # Wooden beater mallet resting on top
    add_box(bm, bx - 0.85, bx + 0.85, by - 0.12, by + 0.12, DECK_Z + 3.25, DECK_Z + 3.45, mi["gold"])

    return finalize_mesh("b03_prayer_fixtures", bm, mats)


def build_plafon(mats, mi):
    bm = bmesh.new()
    add_box(bm, X_MIN + 0.4, X_MAX - 0.4, Y_FRONT + 0.4, Y_BACK - 0.4, WALL_TOP, WALL_TOP + 0.35, mi["brick"])
    for bx in (-11.0, -4.0, 4.0, 11.0):
        add_box(bm, bx - 0.22, bx + 0.22, Y_FRONT + 0.5, Y_BACK - 0.5, WALL_TOP - 0.45, WALL_TOP, mi["green"])
    for by in (-1.0, 7.0, 13.0):
        add_box(bm, X_MIN + 0.5, X_MAX - 0.5, by - 0.24, by + 0.24, WALL_TOP - 0.50, WALL_TOP, mi["green"])
    return finalize_mesh("b03_plafon", bm, mats)


def build_roof(mats, mi):
    """Iconic 2-tier Javanese Tajug (Atap Tumpang) olive-green clay tile roof + silver Mustaka finial + serambi roof!"""
    bm = bmesh.new()
    z_eave = WALL_TOP + 0.25  # 14.25 (> WALL_TOP=14.00 -> ZERO interior poke!)
    cy = 5.0  # center of main prayer hall (Y: -8..+18)

    # Lower Tajug tier (Z: 14.25 .. 20.60)
    e_x0, e_x1 = X_MIN - 2.6, X_MAX + 2.6       # -19.6 .. +19.6
    e_y0, e_y1 = Y_FRONT - 2.2, Y_BACK + 2.6    # -10.2 .. +20.6
    t1_x0, t1_x1 = -9.5, 9.5
    t1_y0, t1_y1 = cy - 8.0, cy + 8.0
    add_hipped_prism(bm, e_x0, e_x1, e_y0, e_y1, z_eave, t1_x0, t1_x1, t1_y0, t1_y1, 20.40, mi["genteng"])

    # Dark slatted clerestory neck between Tier 1 & Tier 2 (Z: 20.2 .. 21.8)
    add_box(bm, -8.5, 8.5, cy - 7.0, cy + 7.0, 20.20, 21.85, mi["green"])

    # Upper Tajug pyramid tier (Z: 21.60 .. 30.80)
    add_hipped_prism(bm, -11.2, 11.2, cy - 9.8, cy + 9.8, 21.60, -0.8, 0.8, cy - 0.8, cy + 0.8, 30.60, mi["genteng"])

    # Iconic Tin/Silver Mustaka Crown Spire Finial (Z: 30.6 .. 35.8)
    add_cylinder(bm, 0.0, cy, 30.4, 31.3, 1.55, 1.05, 12, mi["tin"])
    add_cylinder(bm, 0.0, cy, 31.3, 32.6, 1.05, 0.55, 12, mi["tin"])
    add_cylinder(bm, 0.0, cy, 32.6, 33.4, 0.70, 0.30, 12, mi["tin"])
    add_cylinder(bm, 0.0, cy, 33.4, 35.6, 0.14, 0.06, 8,  mi["tin"])

    # Hip ridge caps on both Tajug tiers
    for p0, p1 in [
        ((e_x0, e_y0, z_eave + 0.15), (t1_x0, t1_y0, 20.45)),
        ((e_x1, e_y0, z_eave + 0.15), (t1_x1, t1_y0, 20.45)),
        ((e_x0, e_y1, z_eave + 0.15), (t1_x0, t1_y1, 20.45)),
        ((e_x1, e_y1, z_eave + 0.15), (t1_x1, t1_y1, 20.45)),
        ((-11.2, cy - 9.8, 21.70), (-0.6, cy - 0.6, 30.65)),
        (( 11.2, cy - 9.8, 21.70), ( 0.6, cy - 0.6, 30.65)),
        ((-11.2, cy + 9.8, 21.70), (-0.6, cy + 0.6, 30.65)),
        (( 11.2, cy + 9.8, 21.70), ( 0.6, cy + 0.6, 30.65)),
    ]:
        add_angled_beam(bm, p0, p1, 0.50, 0.50, mi["genteng"])

    # Sloped Serambi front porch roof (Y_SERAMBI - 1.8 .. Y_FRONT - 0.4, Z: 11.80 -> 14.05)
    add_sloped_slab(bm, X_MIN - 1.6, X_MAX + 1.6, Y_SERAMBI - 1.8, 11.80, Y_FRONT - 0.4, z_eave - 0.20, 0.45, mi["genteng"])
    add_box(bm, X_MIN - 1.7, X_MAX + 1.7, Y_SERAMBI - 1.95, Y_SERAMBI - 1.65, 11.25, 11.85, mi["green"])

    # Sloped Side Tempat Wudhu lean-to roof (X: +17.4 -> +24.8, Y: -6.4 .. +15.4, Z: 13.75 -> 11.35)
    add_sloped_slab_x(bm, X_MAX + 0.4, 13.75, X_MAX + 7.8, 11.35, -6.4, 15.4, 0.42, mi["genteng"])
    add_box(bm, X_MAX + 7.65, X_MAX + 7.95, -6.5, 15.5, 10.85, 11.40, mi["green"])

    # Mosque-green fascia around main Tajug eave
    add_box(bm, e_x0 - 0.15, e_x1 + 0.15, e_y0 - 0.15, e_y0 + 0.22, z_eave - 0.60, z_eave + 0.10, mi["green"])
    add_box(bm, e_x0 - 0.15, e_x1 + 0.15, e_y1 - 0.22, e_y1 + 0.15, z_eave - 0.60, z_eave + 0.10, mi["green"])
    add_box(bm, e_x0 - 0.15, e_x0 + 0.22, e_y0, e_y1, z_eave - 0.60, z_eave + 0.10, mi["green"])
    add_box(bm, e_x1 - 0.22, e_x1 + 0.15, e_y0, e_y1, z_eave - 0.60, z_eave + 0.10, mi["green"])

    return finalize_mesh("b03_roof", bm, mats)


def build_windows_and_glass(mats, mi, glass_mat):
    bm_w = bmesh.new()
    bm_g = bmesh.new()
    ft = 0.24
    ht = EXT_T * 0.5 + 0.12

    for (axis, coord, c, w, h, z0, has_shutters, out_s) in WINDOWS:
        z1 = z0 + h
        a0, a1 = c - w * 0.5, c + w * 0.5

        def _wbox(s0, s1, d0, d1, bz0, bz1, m_idx=mi["green"]):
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
        _wbox(a0 - 0.16, a1 + 0.16, -ht - 0.08, ht + 0.08, z0 - 0.10, z0 + ft)
        _wbox(a0 - 0.14, a1 + 0.14, -ht - 0.05, ht + 0.05, z1 - ft, z1 + 0.12)

        if has_shutters:
            z_tr = z1 - h * 0.22
            _wbox(a0 + ft, a1 - ft, -0.30, 0.30, z_tr - 0.10, z_tr + 0.10)
            _wbox(c - 0.10, c + 0.10, -0.22, 0.22, z0 + ft, z1 - ft)
            z_mid = z0 + (z_tr - z0) * 0.5
            _wbox(a0 + ft, a1 - ft, -0.18, 0.18, z_mid - 0.08, z_mid + 0.08)
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)
        else:
            for k in range(1, 5):
                vz = z0 + (z1 - z0) * (k / 5.0)
                _wbox(a0 + ft, a1 - ft, -0.20, 0.20, vz - 0.07, vz + 0.07, mi["green"])
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)

    return finalize_mesh("b03_windows", bm_w, mats), finalize_mesh("b03_glass", bm_g, [glass_mat])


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

    def _snap(fname, eye_s, tgt_s, ortho=False, ortho_scale=56.0, lens=28.0):
        cam_data.type = "ORTHO" if ortho else "PERSP"
        cam_data.ortho_scale = ortho_scale * STUD
        cam_data.lens = lens
        eye = Vector(eye_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam_obj.location = eye
        cam_obj.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, fname)
        bpy.ops.render.render(write_still=True)

    _snap("ext_front_ortho.png", (3.0, -82.0, 17.0), (3.0, 0.0, 17.0), ortho=True, ortho_scale=58.0)
    _snap("ext_side_ortho.png",  (84.0,  0.0, 17.0), (0.0, 0.0, 17.0), ortho=True, ortho_scale=56.0)
    _snap("ext_3q_front.png",    (54.0, -58.0, 24.0), (3.0, 0.0, 12.0), lens=34.0)
    _snap("ext_3q_back.png",    (-52.0,  58.0, 24.0), (2.0, 0.0, 12.0), lens=34.0)

    lights = []
    for lx, ly, lz in [(-2.0, 4.0, 11.5), (-10.0, 12.0, 11.5), (11.5, 12.5, 11.5)]:
        ld = bpy.data.lights.new("IntFill", type="POINT"); ld.energy = 320.0
        lo = bpy.data.objects.new("IntFill", ld); lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo); lights.append(lo)

    _snap("room_sholat.png", ( 3.0, -5.5, 7.5), (-5.5, 15.5, 5.2), lens=23.0)
    _snap("room_toa.png",    ( 8.0, 12.5, 7.5), (16.0, 14.0, 6.0), lens=24.0)

    for lo in lights:
        bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)


def build_all(do_bake=False):
    kl.reset_scene()
    mats, mi = make_materials()
    glass_mat = make_glass_material()

    plinth = build_plinth_floor(mats, mi)
    porch = build_serambi_and_wudhu(mats, mi)
    ext_walls = build_exterior_walls(mats, mi)
    int_part = build_interior_partitions(mats, mi)
    fixtures = build_prayer_fixtures(mats, mi)
    plafon = build_plafon(mats, mi)
    roof = build_roof(mats, mi)
    windows, glass = build_windows_and_glass(mats, mi, glass_mat)

    bake_queue = [
        (2048, plinth),
        (2048, porch),
        (2048, ext_walls[0]),
        (2048, ext_walls[1]),
        (2048, ext_walls[2]),
        (2048, int_part),
        (2048, fixtures),
        (1024, plafon),
        (2048, roof),
        (1024, windows),
    ]
    all_objs = [o for _, o in bake_queue] + [glass]

    total_tris = 0
    for obj in all_objs:
        rep = kl.validate_piece(obj, max_tris=45000, require_closed=True)
        total_tris += rep["triangles"]
    print(f"[B03 MUSHOLLA TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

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

        glb_out = os.path.join(MESH_DIR, "b03_musholla_desa_upload.glb")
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
        print(f"[B03 GLB EXPORTED] {glb_out} ({size_mb:.2f} MB)")

    render_qa_shots()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[B03 SAVED] {BLEND_OUT}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    build_all(do_bake=do_bake)
