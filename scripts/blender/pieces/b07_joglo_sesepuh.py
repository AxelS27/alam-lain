r"""Desa Jagad Liya (1996) — B07 Joglo Sesepuh Utara (Mbah Kromo)
1-Story Traditional Javanese Carved-Teak Gebyok Joglo House — Steam-Quality PBR (2048px)

Reference: docs/concept/ref_3d_rumah_joglo.jpg

Architecture & Constraints:
  - Footprint: 46W x 42D studs (~12.88m x 11.76m) — iconic 1-story Joglo, smaller than B06, spacious for 4 players.
  - Steep 2-tier Javanese Joglo terracotta roof (tritisan + towering brunjung pyramid + wuwungan crown & corner finials).
  - Carved dark weathered teak 'gebyok' paneled walls on a raised mossy concrete plinth with 4 wide front steps.
  - SINGLE EXTERIOR ENTRANCE ONLY: 1 centered double front door (6.30W x 10.00H). ZERO back/side exterior doors.
  - ZERO freestanding interior pillars (stepped overhead 'Tumpang Sari' coffered wooden ceiling instead!).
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
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "b07_joglo_sesepuh")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "b07_joglo_sesepuh")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "b07_joglo_sesepuh_master.blend")

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (in Roblox Studs; 1 stud = 0.28 m)
# =============================================================================
DECK_Z = 2.60          # Raised stately Joglo concrete plinth top
WALL_H = 11.40         # Clear interior height -> WALL_TOP = 14.00
WALL_TOP = DECK_Z + WALL_H  # 14.00
EXT_T = 1.00
INT_T = 0.70

# Main Footprint: X [-23, +23] (46W), Y [-21, +21] (42D including 9-stud veranda)
X_MIN, X_MAX = -23.0, 23.0
Y_VERANDA = -21.0
Y_FRONT = -12.0
Y_BACK = 21.0

# Interior Grid Lines (Dalem Ageng front + Senthong Kamar back-left + Dapur back-right)
Y_SPLIT = 5.0
X_REAR_SPLIT = -1.0

# Doorways (Exact Reusable Standards)
DOOR_FRONT_X = 0.0
DOOR_FRONT_W = 6.30
DOOR_FRONT_H = 10.00   # Double front door

DOOR_INT_W = 5.10
DOOR_INT_H = 8.25
DOOR_KAMAR_X = -11.5   # Single interior door on Y = +5.0

ARCH_X = 11.0
ARCH_W = 8.50
ARCH_H = 9.50          # Wide open archway into Dapur on Y = +5.0

# Windows (matching ref_3d_rumah_joglo.jpg & full-coverage 6.40x6.15 curtains!)
WIN_SILL = DECK_Z + 2.80  # 5.40 -> top at 10.80
WIN_H = 5.40
VENT_W = 3.60
VENT_H = 1.60
VENT_SILL = 11.00

WINDOWS = [
    ("Y", Y_FRONT, -15.0, 5.20, WIN_H, WIN_SILL, True, -1),
    ("Y", Y_FRONT,  15.0, 5.20, WIN_H, WIN_SILL, True, -1),
    ("X", X_MIN,    -3.5, 5.20, WIN_H, WIN_SILL, True, -1),
    ("X", X_MIN,    13.0, 5.20, WIN_H, WIN_SILL, True, -1),
    ("X", X_MAX,    -3.5, 5.20, WIN_H, WIN_SILL, True, +1),
    ("X", X_MAX,    13.0, 5.20, WIN_H, WIN_SILL, True, +1),
    ("Y", Y_BACK,  -12.0, 5.00, WIN_H, WIN_SILL, True, +1),
    ("Y", Y_BACK,    5.5, VENT_W, VENT_H, VENT_SILL, False, +1),
    ("Y", Y_BACK,   16.5, VENT_W, VENT_H, VENT_SILL, False, +1),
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


def add_kusen_frame(bm, axis, coord, wall_t, c, w, z0, z1, mat_idx, frame_w=0.48, proud=0.16):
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
    s0 = c - w * 0.5 - frame_w - 0.15
    s1 = c + w * 0.5 + frame_w + 0.15
    if axis == "Y":
        add_box(bm, s0, s1, coord - ht - 0.06, coord + ht + 0.06, z1 - 0.04, z1 + frame_w + 0.15, mat_idx)
    else:
        add_box(bm, coord - ht - 0.06, coord + ht + 0.06, s0, s1, z1 - 0.04, z1 + frame_w + 0.15, mat_idx)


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


def make_gebyok_teak_material(name, base_hex="#4D3523", dark_hex="#2B1C11"):
    """Rich aged dark Javanese carved teak wood with vertical plank grain."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0]); nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"; wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 4.2; wave.inputs["Distortion"].default_value = 1.4
    nt.links.new(comb.outputs["Vector"], wave.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.8; n.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(base_hex)
    mix.inputs["B"].default_value = kl.hex_to_linear(dark_hex)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.25, 0.25, 0.25, 1.0)
    ramp.color_ramp.elements[1].position = 0.12; ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])

    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 0.45
    nt.links.new(mix.outputs["Result"], mul.inputs["A"]); nt.links.new(ramp.outputs["Color"], mul.inputs["B"])
    nt.links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.80
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.26; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_mossy_genteng_material(name):
    """Weathered warm terracotta Joglo clay tiles with subtle lichen/moss."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 4.6; brick.inputs["Mortar Size"].default_value = 0.035
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#965638")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#6E3C26")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#3A2116")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.5; n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.58; ramp.color_ramp.elements[1].position = 0.82
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["B"].default_value = kl.hex_to_linear("#56613A")
    nt.links.new(ramp.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.86
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.30; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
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
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#535450")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#474844")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#2E2F2C")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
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
    mix.inputs["A"].default_value = kl.hex_to_linear("#767972")
    mix.inputs["B"].default_value = kl.hex_to_linear("#4E5348")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.24; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_glass_material():
    mat = bpy.data.materials.new("B07_Glass")
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#9DB0B5")
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["Alpha"].default_value = 0.30
    return mat


def make_materials():
    mats = [
        make_gebyok_teak_material("B07_GebyokPanel", "#533A27", "#312014"),  # 0
        make_gebyok_teak_material("B07_TeakTrim",    "#3A2618", "#1F130B"),  # 1
        make_mossy_genteng_material("B07_Genteng"),                          # 2
        make_tegel_material("B07_TegelFloor"),                               # 3
        make_concrete_material("B07_ConcretePlinth"),                        # 4
    ]
    mi = {"gebyok": 0, "teak": 1, "genteng": 2, "tegel": 3, "concrete": 4}
    return mats, mi


# =============================================================================
# PART BUILDERS (10 Convex-Friendly Separated MeshParts)
# =============================================================================
def build_plinth_floor(mats, mi):
    bm = bmesh.new()
    # Stately raised concrete plinth (Z: 0.0 .. 2.40) + top tegel floor (2.40 .. 2.60)
    add_box(bm, X_MIN - 0.7, X_MAX + 0.7, Y_VERANDA - 0.7, Y_BACK + 0.7, 0.0, 0.55, mi["concrete"])
    add_box(bm, X_MIN, X_MAX, Y_VERANDA, Y_BACK, 0.55, DECK_Z - 0.20, mi["concrete"])
    add_box(bm, X_MIN, X_MAX, Y_VERANDA, Y_BACK, DECK_Z - 0.20, DECK_Z, mi["tegel"])
    # Upper concrete plinth cornice lip
    add_box(bm, X_MIN - 0.35, X_MAX + 0.35, Y_VERANDA - 0.35, Y_BACK + 0.35, DECK_Z - 0.50, DECK_Z - 0.20, mi["concrete"])

    # 4 Wide Centered Front Concrete Steps + cheek walls (matching ref_3d_rumah_joglo.jpg!)
    sw = 15.0
    s0, s1 = -sw * 0.5, sw * 0.5
    for i in range(4):
        z_top = DECK_Z * (4 - i) / 4.2
        y_f = Y_VERANDA - (i + 1) * 1.15
        y_b = Y_VERANDA - i * 1.15
        add_box(bm, s0, s1, y_f, y_b, 0.0, z_top, mi["concrete"])
    # Side step cheek curbs
    for cx0, cx1 in [(s0 - 0.8, s0), (s1, s1 + 0.8)]:
        add_box(bm, cx0, cx1, Y_VERANDA - 4.6, Y_VERANDA, 0.0, 1.35, mi["concrete"])
        add_box(bm, cx0, cx1, Y_VERANDA - 2.3, Y_VERANDA, 1.35, DECK_Z, mi["concrete"])
    return finalize_mesh("b07_plinth_floor1", bm, mats)


def build_porch(mats, mi):
    """4 stately dark teak Joglo veranda posts on stepped stone umpaks + ornate brackets."""
    bm = bmesh.new()
    py = Y_VERANDA + 1.1  # -19.9
    umpak_h = 1.25
    beam_z0 = WALL_TOP - 1.00  # 13.00
    beam_z1 = WALL_TOP         # 14.00

    for px in (-21.4, -7.8, 7.8, 21.4):
        # Stepped stone umpak pedestal
        add_box(bm, px - 0.82, px + 0.82, py - 0.82, py + 0.82, DECK_Z, DECK_Z + 0.45, mi["concrete"])
        add_frustum(bm, px, py, DECK_Z + 0.45, DECK_Z + umpak_h, 0.72, 0.72, 0.48, 0.48, mi["concrete"])
        # Dark teak post
        add_box(bm, px - 0.42, px + 0.42, py - 0.42, py + 0.42, DECK_Z + umpak_h, beam_z0, mi["teak"])
        # Ornate carved bracket corbels (konsol)
        if px > X_MIN + 2.5:
            add_angled_beam(bm, (px - 0.4, py, beam_z0 - 1.8), (px - 2.2, py, beam_z0 + 0.1), 0.30, 0.34, mi["teak"])
        if px < X_MAX - 2.5:
            add_angled_beam(bm, (px + 0.4, py, beam_z0 - 1.8), (px + 2.2, py, beam_z0 + 0.1), 0.30, 0.34, mi["teak"])
        add_box(bm, px - 0.34, px + 0.34, py + 0.42, Y_FRONT - 0.4, beam_z0 + 0.1, beam_z1 - 0.05, mi["teak"])
        add_angled_beam(bm, (px, py + 0.35, beam_z0 - 1.6), (px, py + 2.0, beam_z0 + 0.15), 0.30, 0.32, mi["teak"])

    add_box(bm, X_MIN - 0.5, X_MAX + 0.5, py - 0.48, py + 0.48, beam_z0, beam_z1, mi["teak"])
    return finalize_mesh("b07_porch", bm, mats)


def build_exterior_walls(mats, mi):
    # 1. Front Gebyok wall (Y = -12.0) — ONLY 1 centered double front door!
    bm_f = bmesh.new()
    front_ops = [
        (DOOR_FRONT_X, DOOR_FRONT_W, DECK_Z, DECK_Z + DOOR_FRONT_H),
        (-15.0, 5.20, WIN_SILL, WIN_SILL + WIN_H),
        ( 15.0, 5.20, WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_wall_openings(bm_f, "Y", Y_FRONT, EXT_T, X_MIN, X_MAX, front_ops, mi["gebyok"])
    add_kusen_frame(bm_f, "Y", Y_FRONT, EXT_T, DOOR_FRONT_X, DOOR_FRONT_W, DECK_Z, DECK_Z + DOOR_FRONT_H, mi["teak"])
    # Gebyok decorative horizontal wainscot rail + top frieze beam + vertical stiles
    for x0, x1 in [(X_MIN, -DOOR_FRONT_W * 0.5 - 0.5), (DOOR_FRONT_W * 0.5 + 0.5, X_MAX)]:
        add_box(bm_f, x0, x1, Y_FRONT - 0.62, Y_FRONT + 0.62, DECK_Z + 2.6, DECK_Z + 2.95, mi["teak"])
    add_box(bm_f, X_MIN, X_MAX, Y_FRONT - 0.62, Y_FRONT + 0.62, WALL_TOP - 1.1, WALL_TOP - 0.7, mi["teak"])
    for px in (X_MIN + 0.3, -7.8, 7.8, X_MAX - 0.3):
        add_box(bm_f, px - 0.35, px + 0.35, Y_FRONT - 0.64, Y_FRONT + 0.64, DECK_Z, WALL_TOP, mi["teak"])
    obj_f = finalize_mesh("b07_wall_front_main", bm_f, mats)

    # 2. Left wall (X = -23.0) + Back-left wall (Y = +21.0, X: -23..0)
    bm_lb = bmesh.new()
    left_ops = [(-3.5, 5.20, WIN_SILL, WIN_SILL + WIN_H), (13.0, 5.20, WIN_SILL, WIN_SILL + WIN_H)]
    add_wall_openings(bm_lb, "X", X_MIN, EXT_T, Y_FRONT + 0.5, Y_BACK + 0.5, left_ops, mi["gebyok"])
    add_box(bm_lb, X_MIN - 0.62, X_MIN + 0.62, Y_FRONT + 0.5, Y_BACK + 0.5, DECK_Z + 2.6, DECK_Z + 2.95, mi["teak"])
    add_box(bm_lb, X_MIN - 0.62, X_MIN + 0.62, Y_FRONT + 0.5, Y_BACK + 0.5, WALL_TOP - 1.1, WALL_TOP - 0.7, mi["teak"])
    for py in (Y_SPLIT, Y_BACK - 0.3):
        add_box(bm_lb, X_MIN - 0.64, X_MIN + 0.64, py - 0.35, py + 0.35, DECK_Z, WALL_TOP, mi["teak"])

    back_l_ops = [(-12.0, 5.00, WIN_SILL, WIN_SILL + WIN_H)]
    add_wall_openings(bm_lb, "Y", Y_BACK, EXT_T, X_MIN + 0.5, 0.0, back_l_ops, mi["gebyok"])
    add_box(bm_lb, X_MIN + 0.5, 0.0, Y_BACK - 0.62, Y_BACK + 0.62, DECK_Z + 2.6, DECK_Z + 2.95, mi["teak"])
    obj_lb = finalize_mesh("b07_wall_left_back", bm_lb, mats)

    # 3. Right wall (X = +23.0) + Back-right wall (Y = +21.0, X: 0..+23)
    bm_rb = bmesh.new()
    right_ops = [(-3.5, 5.20, WIN_SILL, WIN_SILL + WIN_H), (13.0, 5.20, WIN_SILL, WIN_SILL + WIN_H)]
    add_wall_openings(bm_rb, "X", X_MAX, EXT_T, Y_FRONT + 0.5, Y_BACK + 0.5, right_ops, mi["gebyok"])
    add_box(bm_rb, X_MAX - 0.62, X_MAX + 0.62, Y_FRONT + 0.5, Y_BACK + 0.5, DECK_Z + 2.6, DECK_Z + 2.95, mi["teak"])
    add_box(bm_rb, X_MAX - 0.62, X_MAX + 0.62, Y_FRONT + 0.5, Y_BACK + 0.5, WALL_TOP - 1.1, WALL_TOP - 0.7, mi["teak"])
    for py in (Y_SPLIT, Y_BACK - 0.3):
        add_box(bm_rb, X_MAX - 0.64, X_MAX + 0.64, py - 0.35, py + 0.35, DECK_Z, WALL_TOP, mi["teak"])

    back_r_ops = [(5.5, VENT_W, VENT_SILL, VENT_SILL + VENT_H), (16.5, VENT_W, VENT_SILL, VENT_SILL + VENT_H)]
    add_wall_openings(bm_rb, "Y", Y_BACK, EXT_T, 0.0, X_MAX - 0.5, back_r_ops, mi["gebyok"])
    add_box(bm_rb, 0.0, X_MAX - 0.5, Y_BACK - 0.62, Y_BACK + 0.62, DECK_Z + 2.6, DECK_Z + 2.95, mi["teak"])
    obj_rb = finalize_mesh("b07_wall_right_back", bm_rb, mats)

    return [obj_f, obj_lb, obj_rb]


def build_interior_partitions(mats, mi):
    """Carved Gebyok interior partitions (Kamar Mbah Kromo + Dapur Archway) — ZERO freestanding pillars!"""
    bm = bmesh.new()
    y_ops = [
        (DOOR_KAMAR_X, DOOR_INT_W, DECK_Z, DECK_Z + DOOR_INT_H),
        (ARCH_X, ARCH_W, DECK_Z, DECK_Z + ARCH_H),
    ]
    add_wall_openings(bm, "Y", Y_SPLIT, INT_T, X_MIN + 0.5, X_MAX - 0.5, y_ops, mi["gebyok"])
    add_kusen_frame(bm, "Y", Y_SPLIT, INT_T, DOOR_KAMAR_X, DOOR_INT_W, DECK_Z, DECK_Z + DOOR_INT_H, mi["teak"])
    add_kusen_frame(bm, "Y", Y_SPLIT, INT_T, ARCH_X, ARCH_W, DECK_Z, DECK_Z + ARCH_H, mi["teak"])
    add_box(bm, X_REAR_SPLIT - INT_T * 0.5, X_REAR_SPLIT + INT_T * 0.5, Y_SPLIT + 0.35, Y_BACK - 0.5, DECK_Z, WALL_TOP, mi["gebyok"])
    return finalize_mesh("b07_int_partitions", bm, mats)


def build_plafon(mats, mi):
    """Iconic stepped overhead 'Tumpang Sari' Joglo coffered ceiling (no floor pillars!)."""
    bm = bmesh.new()
    # Main ceiling slab at WALL_TOP..WALL_TOP+0.35
    add_box(bm, X_MIN + 0.4, X_MAX - 0.4, Y_VERANDA + 0.5, Y_BACK - 0.4, WALL_TOP, WALL_TOP + 0.35, mi["gebyok"])
    # Exposed cross beams
    for bx in (-16.0, -8.0, 0.0, 8.0, 16.0):
        add_box(bm, bx - 0.24, bx + 0.24, Y_FRONT + 0.5, Y_BACK - 0.5, WALL_TOP - 0.48, WALL_TOP, mi["teak"])
    for by in (-3.5, 5.0, 13.0):
        add_box(bm, X_MIN + 0.5, X_MAX - 0.5, by - 0.26, by + 0.26, WALL_TOP - 0.54, WALL_TOP, mi["teak"])
    # Stepped Tumpang Sari ornamental overhead ring frames centered over Dalem Ageng (0, -3.5)
    for tier, (hw, hd, dz) in enumerate([(9.0, 6.0, 0.70), (7.2, 4.6, 0.45), (5.4, 3.2, 0.22)]):
        z0 = WALL_TOP - dz
        z1 = z0 + 0.26
        add_box(bm, -hw, hw, -3.5 - hd, -3.5 - hd + 0.45, z0, z1, mi["teak"])
        add_box(bm, -hw, hw, -3.5 + hd - 0.45, -3.5 + hd, z0, z1, mi["teak"])
        add_box(bm, -hw, -hw + 0.45, -3.5 - hd, -3.5 + hd, z0, z1, mi["teak"])
        add_box(bm, hw - 0.45, hw, -3.5 - hd, -3.5 + hd, z0, z1, mi["teak"])
    return finalize_mesh("b07_plafon", bm, mats)


def build_roof(mats, mi):
    """Iconic 2-tier Javanese Joglo Roof: broad lower tritisan + towering steep brunjung pyramid + crown finials!"""
    bm = bmesh.new()
    z_eave = WALL_TOP + 0.25  # 14.25 (> WALL_TOP=14.00 -> ZERO interior poke!)
    z_break = 19.20
    z_ridge = 31.20

    # Tier 1: Lower broad hipped skirt (tritisan / penanggap)
    e_x0, e_x1 = X_MIN - 2.6, X_MAX + 2.6        # -25.6 .. +25.6
    e_y0, e_y1 = Y_VERANDA - 2.6, Y_BACK + 2.6   # -23.6 .. +23.6
    b_x0, b_x1 = -10.8, 10.8
    b_y0, b_y1 = -9.5, 9.5
    add_hipped_prism(bm, e_x0, e_x1, e_y0, e_y1, z_eave, b_x0, b_x1, b_y0, b_y1, z_break, mi["genteng"])

    # Tier 2: Steep towering central Joglo pyramid (brunjung)
    r_x0, r_x1 = -4.2, 4.2
    r_y0, r_y1 = -0.6, 0.6
    add_hipped_prism(bm, b_x0, b_x1, b_y0, b_y1, z_break, r_x0, r_x1, r_y0, r_y1, z_ridge, mi["genteng"])

    # Ornate Javanese Wuwungan crown ridge + center Makutha finial + corner upturned finials!
    add_box(bm, r_x0 - 0.5, r_x1 + 0.5, r_y0 - 0.25, r_y1 + 0.25, z_ridge - 0.15, z_ridge + 0.70, mi["genteng"])
    add_box(bm, -0.55, 0.55, -0.45, 0.45, z_ridge + 0.65, z_ridge + 2.15, mi["genteng"])  # center crown spire
    add_box(bm, -1.50, 1.50, -0.38, 0.38, z_ridge + 0.65, z_ridge + 1.45, mi["genteng"])
    for fx in (r_x0 - 0.4, r_x1 + 0.4):
        add_box(bm, fx - 0.35, fx + 0.35, -0.35, 0.35, z_ridge + 0.55, z_ridge + 1.45, mi["genteng"])

    # Upper & lower hip ridge caps + upturned corner knee finials
    for p0, p1 in [
        ((b_x0, b_y0, z_break + 0.15), (r_x0, r_y0, z_ridge + 0.1)),
        ((b_x1, b_y0, z_break + 0.15), (r_x1, r_y0, z_ridge + 0.1)),
        ((b_x0, b_y1, z_break + 0.15), (r_x0, r_y1, z_ridge + 0.1)),
        ((b_x1, b_y1, z_break + 0.15), (r_x1, r_y1, z_ridge + 0.1)),
    ]:
        add_angled_beam(bm, p0, p1, 0.55, 0.55, mi["genteng"])
        add_box(bm, p0[0] - 0.45, p0[0] + 0.45, p0[1] - 0.45, p0[1] + 0.45, z_break, z_break + 1.15, mi["genteng"])

    for p0, p1 in [
        ((e_x0, e_y0, z_eave + 0.15), (b_x0, b_y0, z_break + 0.1)),
        ((e_x1, e_y0, z_eave + 0.15), (b_x1, b_y0, z_break + 0.1)),
        ((e_x0, e_y1, z_eave + 0.15), (b_x0, b_y1, z_break + 0.1)),
        ((e_x1, e_y1, z_eave + 0.15), (b_x1, b_y1, z_break + 0.1)),
    ]:
        add_angled_beam(bm, p0, p1, 0.50, 0.50, mi["genteng"])
        add_box(bm, p0[0] - 0.40, p0[0] + 0.40, p0[1] - 0.40, p0[1] + 0.40, z_eave, z_eave + 0.95, mi["genteng"])

    # 3D horizontal genteng tile courses on steep brunjung pyramid
    for i in range(1, 10):
        t = i / 10.0
        cz = z_break + (z_ridge - z_break) * t
        cx0 = b_x0 + (r_x0 - b_x0) * t; cx1 = b_x1 + (r_x1 - b_x1) * t
        cy0 = b_y0 + (r_y0 - b_y0) * t; cy1 = b_y1 + (r_y1 - b_y1) * t
        add_box(bm, cx0, cx1, cy0 - 0.16, cy0 + 0.12, cz - 0.10, cz + 0.12, mi["genteng"])
        add_box(bm, cx0, cx1, cy1 - 0.12, cy1 + 0.16, cz - 0.10, cz + 0.12, mi["genteng"])
        add_box(bm, cx0 - 0.16, cx0 + 0.12, cy0, cy1, cz - 0.10, cz + 0.12, mi["genteng"])
        add_box(bm, cx1 - 0.12, cx1 + 0.16, cy0, cy1, cz - 0.10, cz + 0.12, mi["genteng"])

    # Dark teak fascia (lisplang) around lower skirt perimeter
    add_box(bm, e_x0 - 0.15, e_x1 + 0.15, e_y0 - 0.15, e_y0 + 0.25, z_eave - 0.72, z_eave + 0.12, mi["teak"])
    add_box(bm, e_x0 - 0.15, e_x1 + 0.15, e_y1 - 0.25, e_y1 + 0.15, z_eave - 0.72, z_eave + 0.12, mi["teak"])
    add_box(bm, e_x0 - 0.15, e_x0 + 0.25, e_y0, e_y1, z_eave - 0.72, z_eave + 0.12, mi["teak"])
    add_box(bm, e_x1 - 0.25, e_x1 + 0.15, e_y0, e_y1, z_eave - 0.72, z_eave + 0.12, mi["teak"])

    return finalize_mesh("b07_roof", bm, mats)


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
        _wbox(a0 - 0.18, a1 + 0.18, -ht - 0.08, ht + 0.08, z0 - 0.12, z0 + ft)
        _wbox(a0 - 0.15, a1 + 0.15, -ht - 0.05, ht + 0.05, z1 - ft, z1 + 0.14)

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
                _wbox(vx - 0.08, vx + 0.08, -0.20, 0.20, z0 + ft, z1 - ft, mi["gebyok"])
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)

    return finalize_mesh("b07_windows", bm_w, mats), finalize_mesh("b07_glass", bm_g, [glass_mat])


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

    def _snap(fname, eye_s, tgt_s, ortho=False, ortho_scale=64.0, lens=28.0):
        cam_data.type = "ORTHO" if ortho else "PERSP"
        cam_data.ortho_scale = ortho_scale * STUD
        cam_data.lens = lens
        eye = Vector(eye_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam_obj.location = eye
        cam_obj.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, fname)
        bpy.ops.render.render(write_still=True)

    _snap("ext_front_ortho.png", (0.0, -85.0, 16.0), (0.0, 0.0, 16.0), ortho=True, ortho_scale=64.0)
    _snap("ext_side_ortho.png",  (85.0,  0.0, 16.0), (0.0, 0.0, 16.0), ortho=True, ortho_scale=62.0)
    _snap("ext_3q_front.png",    (54.0, -60.0, 26.0), (0.0, 0.0, 12.0), lens=35.0)
    _snap("ext_3q_back.png",    (-56.0,  62.0, 26.0), (0.0, 0.0, 12.0), lens=35.0)

    lights = []
    for lx, ly, lz in [(0.0, -3.5, 11.5), (-12.0, 13.0, 11.5), (11.0, 13.0, 11.5)]:
        ld = bpy.data.lights.new("IntFill", type="POINT"); ld.energy = 320.0
        lo = bpy.data.objects.new("IntFill", ld); lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo); lights.append(lo)

    _snap("room_dalem.png", (-16.0, -9.5, 8.0), (14.0, 3.0, 6.5), lens=24.0)
    _snap("room_kamar.png", (-11.5,  6.5, 8.0), (-15.0, 19.0, 6.0), lens=24.0)
    _snap("room_dapur.png", ( 11.0,  6.5, 8.0), ( 12.0, 19.0, 6.5), lens=24.0)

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
    print(f"[B07 STEAM-QUALITY TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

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

        glb_out = os.path.join(MESH_DIR, "b07_joglo_sesepuh_upload.glb")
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
        print(f"[B07 GLB EXPORTED] {glb_out} ({size_mb:.2f} MB)")

    render_qa_shots()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[B07 SAVED] {BLEND_OUT}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    build_all(do_bake=do_bake)
