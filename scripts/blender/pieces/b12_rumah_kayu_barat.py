r"""Desa Jagad Liya (1996) — B12 Rumah Kayu Lereng Barat
1-Story Traditional Javanese Aged Timber & Woven Bamboo (Gedek) House on River-Stone Plinth — Steam-Quality PBR (2048px)

Reference: docs/concept/ref_3d_rumah_kayu_bengkel.jpg (left house)

Architecture & Constraints:
  - Footprint: 38W x 34D studs (~10.64m x 9.52m) — compact, cozy 1-story, 4-player co-op friendly.
  - River-stone (batu kali) foundation plinth + raised wooden plank veranda deck (panggung) on concrete umpak bases!
  - Aged weathered vertical teak planks (Z: 2.0..10.8) + woven bamboo 'gedek' frieze & gable triangles (Z: 10.8..21.5)!
  - Mossy terracotta clay genteng pitched gable roof sweeping down cleanly over the wooden veranda.
  - SINGLE FRONT + KITCHEN BACK DOORWAY: 1 centered single front door (5.10W x 8.25H) + 1 north kitchen back door (5.10W x 8.25H at X=9.8, cleanly below gedek vents!).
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
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "b12_rumah_kayu_barat")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "b12_rumah_kayu_barat")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "b12_rumah_kayu_barat_master.blend")

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (in Roblox Studs; 1 stud = 0.28 m)
# =============================================================================
DECK_Z = 2.00          # Interior floor & raised wooden veranda top level
WALL_H = 11.80         # Clear ceiling height
WALL_TOP = DECK_Z + WALL_H  # 13.80
GEDEK_Z = 10.80        # Transition height from vertical aged timber planks -> woven bamboo gedek frieze
EXT_T = 0.90
INT_T = 0.70

# Main Footprint: X [-19, +19] (38W), Y [-17, +17] (34D including 7-stud raised wooden veranda)
X_MIN, X_MAX = -19.0, 19.0
Y_VERANDA = -17.0
Y_FRONT = -10.0
Y_BACK = 17.0

# Interior Partition Lines (3 Rooms: Front Ruang Utama, Back-Left Kamar Tidur, Back-Right Dapur)
Y_SPLIT = 3.0          # Front Ruang Utama (-10..+3) vs Back Kamar & Dapur (+3..+17)
X_REAR_SPLIT = -1.0    # Back-Left Kamar (-19..-1) vs Back-Right Dapur (-1..+19)

# Doorway Cutouts (Exact Reusable Single Door Standard: 5.10W x 8.25H)
DOOR_W = 5.10
DOOR_H = 8.25
DOOR_FRONT_X = 0.0     # Centered single front door on Y = -10.0
DOOR_KAMAR_X = -10.0   # Single interior door on Y = +3.0 into Kamar Tidur
DOOR_BACK_X = 9.8      # Centered kitchen back door on Y = +17.0 (clears TungkuPawon & RakDapur + below GEDEK_Z)

# Wide Open Dapur Archway on Y = +3.0
ARCH_X = 9.0
ARCH_W = 8.0
ARCH_H = 9.5

# Windows (matching ref_3d_rumah_kayu_bengkel.jpg & full-coverage 6.40x6.15 curtains!)
WIN_SILL = 4.80
WIN_H = 5.20           # Top at 10.00 (cleanly below GEDEK_Z = 10.80!)
VENT_W = 3.60
VENT_H = 1.60
VENT_SILL = 10.80      # In the upper gedek frieze band!

WINDOWS = [
    # Front wall (Y = -10.0, outward = -Y) — 2 flanking windows around centered front door
    ("Y", Y_FRONT, -11.5, 5.20, WIN_H, WIN_SILL, True, -1),
    ("Y", Y_FRONT,  11.5, 5.20, WIN_H, WIN_SILL, True, -1),
    # Left wall (X = -19.0, outward = -X) — 2 windows
    ("X", X_MIN,    -3.5, 5.20, WIN_H, WIN_SILL, True, -1),
    ("X", X_MIN,    10.0, 5.20, WIN_H, WIN_SILL, True, -1),
    # Right wall (X = +19.0, outward = +X) — 2 windows
    ("X", X_MAX,    -3.5, 5.20, WIN_H, WIN_SILL, True, +1),
    ("X", X_MAX,    10.0, 5.20, WIN_H, WIN_SILL, True, +1),
    # Back wall (Y = +17.0, outward = +Y) — 1 bedroom window on left + 2 high kitchen vents on right (above back doorway at X=9.8)
    ("Y", Y_BACK,  -10.0, 5.00, WIN_H, WIN_SILL, True, +1),
    ("Y", Y_BACK,    4.5, VENT_W, VENT_H, VENT_SILL, False, +1),
    ("Y", Y_BACK,   13.5, VENT_W, VENT_H, VENT_SILL, False, +1),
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


def add_timber_gedek_wall(bm, axis, coord, t, a0, a1, openings, mat_wood, mat_gedek):
    """Vertical aged timber planks (DECK_Z..GEDEK_Z) + woven bamboo gedek frieze (GEDEK_Z..WALL_TOP).
    Splits openings independently per Z-band so vertically stacked openings (e.g., doorway + upper vents)
    never overlap or block one another horizontally."""
    ht = t * 0.5

    def _box(s0, s1, bz0, bz1, mat_idx):
        if axis == "Y":
            add_box(bm, s0, s1, coord - ht, coord + ht, bz0, bz1, mat_idx)
        else:
            add_box(bm, coord - ht, coord + ht, s0, s1, bz0, bz1, mat_idx)

    def _band(bz0, bz1, mat_idx):
        band_ops = []
        for (oc, ow, oz0, oz1) in openings:
            c0 = max(bz0, oz0)
            c1 = min(bz1, oz1)
            if c1 > c0 + 1e-3:
                band_ops.append((oc, ow, c0, c1))
        band_ops.sort(key=lambda o: o[0] - o[1] * 0.5)
        cur = a0
        for (oc, ow, c0, c1) in band_ops:
            o0 = max(a0, oc - ow * 0.5)
            o1 = min(a1, oc + ow * 0.5)
            if o0 > cur + 1e-3:
                _box(cur, o0, bz0, bz1, mat_idx)
            if c0 > bz0 + 1e-3:
                _box(o0, o1, bz0, c0, mat_idx)
            if bz1 > c1 + 1e-3:
                _box(o0, o1, c1, bz1, mat_idx)
            cur = max(cur, o1)
        if a1 > cur + 1e-3:
            _box(cur, a1, bz0, bz1, mat_idx)

    _band(DECK_Z, GEDEK_Z, mat_wood)
    _band(GEDEK_Z, WALL_TOP, mat_gedek)


def add_kusen_frame(bm, axis, coord, wall_t, c, w, z0, z1, mat_idx, frame_w=0.45, proud=0.14, header_h=None, cap_pad=0.12):
    ht = wall_t * 0.5 + proud
    hh = frame_w if header_h is None else header_h
    for side in (-1, 1):
        if side == -1:
            s0, s1 = c - w * 0.5 - frame_w, c - w * 0.5 + 0.05
        else:
            s0, s1 = c + w * 0.5 - 0.05, c + w * 0.5 + frame_w
        if axis == "Y":
            add_box(bm, s0, s1, coord - ht, coord + ht, z0, z1 + hh, mat_idx)
        else:
            add_box(bm, coord - ht, coord + ht, s0, s1, z0, z1 + hh, mat_idx)
    s0 = c - w * 0.5 - frame_w - 0.12
    s1 = c + w * 0.5 + frame_w + 0.12
    if axis == "Y":
        add_box(bm, s0, s1, coord - ht - 0.05, coord + ht + 0.05, z1 - 0.04, z1 + hh + cap_pad, mat_idx)
    else:
        add_box(bm, coord - ht - 0.05, coord + ht + 0.05, s0, s1, z1 - 0.04, z1 + hh + cap_pad, mat_idx)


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


def add_gable_prism(bm, x0, x1, y0, y1, z_base, y_peak, z_peak, mat_idx):
    pts = [
        (x0 * STUD, y0 * STUD, z_base * STUD),
        (x0 * STUD, y1 * STUD, z_base * STUD),
        (x0 * STUD, y_peak * STUD, z_peak * STUD),
        (x1 * STUD, y0 * STUD, z_base * STUD),
        (x1 * STUD, y1 * STUD, z_base * STUD),
        (x1 * STUD, y_peak * STUD, z_peak * STUD),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for fi in [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]:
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


def make_aged_vertical_timber(name, base_hex="#5E5245", dark_hex="#362C23"):
    """Weathered silvered-brown vertical teak wall planks (matching ref_3d_rumah_kayu_bengkel.jpg!)."""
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
    wave.inputs["Scale"].default_value = 4.6; wave.inputs["Distortion"].default_value = 1.0
    nt.links.new(comb.outputs["Vector"], wave.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.5; n.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(base_hex)
    mix.inputs["B"].default_value = kl.hex_to_linear(dark_hex)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.2, 0.2, 0.2, 1.0)
    ramp.color_ramp.elements[1].position = 0.14; ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])

    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 0.50
    nt.links.new(mix.outputs["Result"], mul.inputs["A"]); nt.links.new(ramp.outputs["Color"], mul.inputs["B"])
    nt.links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.85
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.28; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_gedek_bamboo_material(name):
    """Woven Javanese bamboo 'gedek' mat pattern (tan/straw weathered weave)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0]); nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 26.0
    chk.inputs["Color1"].default_value = kl.hex_to_linear("#9E8A6A")
    chk.inputs["Color2"].default_value = kl.hex_to_linear("#76654B")
    nt.links.new(comb.outputs["Vector"], chk.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.0; n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.25; mix.inputs["B"].default_value = kl.hex_to_linear("#5B4E3B")
    nt.links.new(chk.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.88
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.30; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(chk.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_river_stone_material(name):
    """Cobblestone / river-stone (batu kali) foundation plinth with grey mortar."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = 5.5
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.05; ramp.color_ramp.elements[0].color = kl.hex_to_linear("#83857C")
    ramp.color_ramp.elements[1].position = 0.18; ramp.color_ramp.elements[1].color = kl.hex_to_linear("#5A5952")
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.38; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_mossy_genteng_material(name):
    """Weathered terracotta clay genteng with authentic green moss patches (matching ref!)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 4.4; brick.inputs["Mortar Size"].default_value = 0.035
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#9C5B3B")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#734029")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#3C2317")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.4; n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.56; ramp.color_ramp.elements[1].position = 0.78
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["B"].default_value = kl.hex_to_linear("#556338")  # earthy moss green
    nt.links.new(ramp.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.87
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.30; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_wood_deck_material(name):
    """Dark weathered wooden plank floor & veranda deck."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"; wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 3.8; wave.inputs["Distortion"].default_value = 1.2
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#564638")
    mix.inputs["B"].default_value = kl.hex_to_linear("#3A2E24")
    nt.links.new(wave.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.82
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.20; bump.inputs["Distance"].default_value = 0.012
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_concrete_material(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.8; n.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#787B73")
    mix.inputs["B"].default_value = kl.hex_to_linear("#52574A")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    return mat


def make_glass_material():
    mat = bpy.data.materials.new("B12_Glass")
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#9DB0B5")
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["Alpha"].default_value = 0.30
    return mat


def make_materials():
    mats = [
        make_aged_vertical_timber("B12_TimberWall", "#5E5245", "#362C23"),  # 0
        make_gedek_bamboo_material("B12_Gedek"),                            # 1
        make_aged_vertical_timber("B12_TeakDark",   "#423326", "#251B13"),  # 2
        make_mossy_genteng_material("B12_Genteng"),                         # 3
        make_wood_deck_material("B12_WoodFloor"),                           # 4
        make_river_stone_material("B12_RiverStone"),                        # 5
        make_concrete_material("B12_Concrete"),                             # 6
    ]
    mi = {"timber": 0, "gedek": 1, "teak": 2, "genteng": 3, "floor": 4, "stone": 5, "concrete": 6}
    return mats, mi


# =============================================================================
# PART BUILDERS (10 Convex-Friendly Separated MeshParts)
# =============================================================================
def build_plinth_floor(mats, mi):
    """River-stone plinth under house + raised wooden veranda deck (panggung) on concrete umpaks!"""
    bm = bmesh.new()
    # River-stone plinth under enclosed house (Y: Y_FRONT .. Y_BACK)
    add_box(bm, X_MIN - 0.5, X_MAX + 0.5, Y_FRONT - 0.3, Y_BACK + 0.5, 0.0, DECK_Z - 0.40, mi["stone"])
    # Concrete cap sill on top of river-stone plinth (Z: 1.60..1.80)
    add_box(bm, X_MIN - 0.6, X_MAX + 0.6, Y_FRONT - 0.4, Y_BACK + 0.6, DECK_Z - 0.40, DECK_Z - 0.20, mi["concrete"])
    # Interior wooden plank floor (Z: 1.80..2.00)
    add_box(bm, X_MIN, X_MAX, Y_FRONT, Y_BACK, DECK_Z - 0.20, DECK_Z, mi["floor"])

    # Raised wooden veranda deck (panggung) spanning Y: Y_VERANDA .. Y_FRONT (Z: 1.45 .. 2.00)
    add_box(bm, X_MIN, X_MAX, Y_VERANDA, Y_FRONT, DECK_Z - 0.40, DECK_Z, mi["floor"])
    # Support joists under veranda deck + 4 concrete umpak piers under front veranda edge!
    for px in (-18.0, -6.0, 6.0, 18.0):
        add_frustum(bm, px, Y_VERANDA + 0.8, 0.0, DECK_Z - 0.40, 0.72, 0.72, 0.48, 0.48, mi["concrete"])
        add_box(bm, px - 0.28, px + 0.28, Y_VERANDA + 0.6, Y_FRONT, DECK_Z - 0.72, DECK_Z - 0.40, mi["teak"])
    # Front wooden beam girder under veranda edge
    add_box(bm, X_MIN + 0.2, X_MAX - 0.2, Y_VERANDA + 0.4, Y_VERANDA + 1.1, DECK_Z - 0.75, DECK_Z - 0.40, mi["teak"])

    # 2 Centered wooden front steps leading onto raised veranda (X: -4.5 .. +4.5)
    add_box(bm, -4.5, 4.5, Y_VERANDA - 1.3, Y_VERANDA, 0.0, 1.35, mi["teak"])
    add_box(bm, -4.5, 4.5, Y_VERANDA - 2.6, Y_VERANDA - 1.3, 0.0, 0.68, mi["teak"])
    return finalize_mesh("b12_plinth_floor1", bm, mats)


def build_porch(mats, mi):
    """4 aged teak veranda posts with diagonal knee braces & header beam."""
    bm = bmesh.new()
    py = Y_VERANDA + 0.8  # -16.2
    beam_z0 = 11.40
    beam_z1 = 12.15

    for px in (-18.0, -6.0, 6.0, 18.0):
        add_box(bm, px - 0.34, px + 0.34, py - 0.34, py + 0.34, DECK_Z, beam_z0, mi["teak"])
        if px > X_MIN + 2.0:
            add_angled_beam(bm, (px - 0.3, py, beam_z0 - 1.7), (px - 1.8, py, beam_z0 + 0.1), 0.24, 0.26, mi["teak"])
        if px < X_MAX - 2.0:
            add_angled_beam(bm, (px + 0.3, py, beam_z0 - 1.7), (px + 1.8, py, beam_z0 + 0.1), 0.24, 0.26, mi["teak"])
        add_angled_beam(bm, (px, py, beam_z1), (px, Y_FRONT - 0.3, WALL_TOP - 0.15), 0.30, 0.34, mi["teak"])
        add_angled_beam(bm, (px, py + 0.28, beam_z0 - 1.3), (px, py + 1.8, beam_z1 + 0.50), 0.24, 0.26, mi["teak"])

    add_box(bm, X_MIN - 0.3, X_MAX + 0.3, py - 0.38, py + 0.38, beam_z0, beam_z1, mi["teak"])
    return finalize_mesh("b12_porch", bm, mats)


def build_exterior_walls(mats, mi):
    # 1. Front wall (Y = -10.0) — ONLY 1 centered front door!
    bm_f = bmesh.new()
    front_ops = [
        (DOOR_FRONT_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
        (-11.5, 5.20, WIN_SILL, WIN_SILL + WIN_H),
        ( 11.5, 5.20, WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_timber_gedek_wall(bm_f, "Y", Y_FRONT, EXT_T, X_MIN, X_MAX, front_ops, mi["timber"], mi["gedek"])
    add_kusen_frame(bm_f, "Y", Y_FRONT, EXT_T, DOOR_FRONT_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["teak"])
    # Horizontal timber belt beam at GEDEK_Z + vertical structural posts
    add_box(bm_f, X_MIN - 0.1, X_MAX + 0.1, Y_FRONT - EXT_T * 0.5 - 0.10, Y_FRONT + EXT_T * 0.5 + 0.10, GEDEK_Z - 0.22, GEDEK_Z + 0.22, mi["teak"])
    for px in (X_MIN + 0.2, -6.0, 6.0, X_MAX - 0.2):
        add_box(bm_f, px - 0.30, px + 0.30, Y_FRONT - EXT_T * 0.5 - 0.12, Y_FRONT + EXT_T * 0.5 + 0.08, DECK_Z, WALL_TOP, mi["teak"])
    obj_f = finalize_mesh("b12_wall_front_main", bm_f, mats)

    # 2. Left wall (X = -19.0) + Back-left wall (Y = +17.0, X: -19..0)
    bm_lb = bmesh.new()
    left_ops = [(-3.5, 5.20, WIN_SILL, WIN_SILL + WIN_H), (10.0, 5.20, WIN_SILL, WIN_SILL + WIN_H)]
    add_timber_gedek_wall(bm_lb, "X", X_MIN, EXT_T, Y_FRONT + 0.45, Y_BACK + 0.45, left_ops, mi["timber"], mi["gedek"])
    add_box(bm_lb, X_MIN - EXT_T * 0.5 - 0.10, X_MIN + EXT_T * 0.5 + 0.10, Y_FRONT + 0.4, Y_BACK + 0.5, GEDEK_Z - 0.22, GEDEK_Z + 0.22, mi["teak"])
    for py in (Y_SPLIT, Y_BACK - 0.2):
        add_box(bm_lb, X_MIN - EXT_T * 0.5 - 0.14, X_MIN + EXT_T * 0.5 + 0.10, py - 0.32, py + 0.32, DECK_Z, WALL_TOP, mi["teak"])

    back_l_ops = [(-10.0, 5.00, WIN_SILL, WIN_SILL + WIN_H)]
    add_timber_gedek_wall(bm_lb, "Y", Y_BACK, EXT_T, X_MIN + 0.45, 0.0, back_l_ops, mi["timber"], mi["gedek"])
    add_box(bm_lb, X_MIN + 0.4, 0.0, Y_BACK - EXT_T * 0.5 - 0.10, Y_BACK + EXT_T * 0.5 + 0.10, GEDEK_Z - 0.22, GEDEK_Z + 0.22, mi["teak"])
    obj_lb = finalize_mesh("b12_wall_left_back", bm_lb, mats)

    # 3. Right wall (X = +19.0) + Back-right wall (Y = +17.0, X: 0..+19)
    bm_rb = bmesh.new()
    right_ops = [(-3.5, 5.20, WIN_SILL, WIN_SILL + WIN_H), (10.0, 5.20, WIN_SILL, WIN_SILL + WIN_H)]
    add_timber_gedek_wall(bm_rb, "X", X_MAX, EXT_T, Y_FRONT + 0.45, Y_BACK + 0.45, right_ops, mi["timber"], mi["gedek"])
    add_box(bm_rb, X_MAX - EXT_T * 0.5 - 0.10, X_MAX + EXT_T * 0.5 + 0.10, Y_FRONT + 0.4, Y_BACK + 0.5, GEDEK_Z - 0.22, GEDEK_Z + 0.22, mi["teak"])
    for py in (Y_SPLIT, Y_BACK - 0.2):
        add_box(bm_rb, X_MAX - EXT_T * 0.5 - 0.10, X_MAX + EXT_T * 0.5 + 0.14, py - 0.32, py + 0.32, DECK_Z, WALL_TOP, mi["teak"])

    back_r_ops = [
        (DOOR_BACK_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
        (4.5, VENT_W, VENT_SILL, VENT_SILL + VENT_H),
        (13.5, VENT_W, VENT_SILL, VENT_SILL + VENT_H),
    ]
    add_timber_gedek_wall(bm_rb, "Y", Y_BACK, EXT_T, 0.0, X_MAX - 0.45, back_r_ops, mi["timber"], mi["gedek"])
    # Matching teak kusen frame (trimmed header stops cleanly at Z=10.68, 0.02 studs below Vent 2 sill at 10.70!)
    add_kusen_frame(bm_rb, "Y", Y_BACK, EXT_T, DOOR_BACK_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["teak"], frame_w=0.45, proud=0.14, header_h=0.33, cap_pad=0.10)
    add_box(bm_rb, 0.0, X_MAX - 0.4, Y_BACK - EXT_T * 0.5 - 0.10, Y_BACK + EXT_T * 0.5 + 0.10, GEDEK_Z - 0.22, GEDEK_Z + 0.22, mi["teak"])
    obj_rb = finalize_mesh("b12_wall_right_back", bm_rb, mats)

    return [obj_f, obj_lb, obj_rb]


def build_interior_partitions(mats, mi):
    """Interior timber/gedek partitions: Kamar Tidur door + wide Dapur archway — ZERO freestanding pillars!"""
    bm = bmesh.new()
    y_ops = [
        (DOOR_KAMAR_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
        (ARCH_X, ARCH_W, DECK_Z, DECK_Z + ARCH_H),
    ]
    add_timber_gedek_wall(bm, "Y", Y_SPLIT, INT_T, X_MIN + 0.45, X_MAX - 0.45, y_ops, mi["timber"], mi["gedek"])
    add_kusen_frame(bm, "Y", Y_SPLIT, INT_T, DOOR_KAMAR_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["teak"])
    add_kusen_frame(bm, "Y", Y_SPLIT, INT_T, ARCH_X, ARCH_W, DECK_Z, DECK_Z + ARCH_H, mi["teak"])

    # Divider between Kamar Tidur & Dapur on X = -1.0 (Y: +3..+17)
    add_timber_gedek_wall(bm, "X", X_REAR_SPLIT, INT_T, Y_SPLIT + 0.35, Y_BACK - 0.45, [], mi["timber"], mi["gedek"])
    return finalize_mesh("b12_int_partitions", bm, mats)


def build_plafon(mats, mi):
    bm = bmesh.new()
    add_box(bm, X_MIN + 0.4, X_MAX - 0.4, Y_FRONT + 0.4, Y_BACK - 0.4, WALL_TOP, WALL_TOP + 0.35, mi["timber"])
    for bx in (-12.0, -6.0, 0.0, 6.0, 12.0):
        add_box(bm, bx - 0.22, bx + 0.22, Y_FRONT + 0.5, Y_BACK - 0.5, WALL_TOP - 0.45, WALL_TOP, mi["teak"])
    for by in (-3.5, 3.0, 10.0):
        add_box(bm, X_MIN + 0.5, X_MAX - 0.5, by - 0.26, by + 0.26, WALL_TOP - 0.52, WALL_TOP, mi["teak"])
    return finalize_mesh("b12_plafon", bm, mats)


def build_roof(mats, mi):
    """Mossy terracotta pitched Kampung gable roof + veranda sweep + woven gedek gable triangles!"""
    bm = bmesh.new()
    rx0, rx1 = X_MIN - 2.2, X_MAX + 2.2  # -21.2 .. +21.2
    y_peak = 3.5
    z_eave = WALL_TOP + 0.25  # 14.05 (> WALL_TOP=13.80 -> ZERO interior poke!)
    z_peak = 22.40

    add_sloped_slab(bm, rx0, rx1, Y_FRONT - 0.5, z_eave, y_peak, z_peak, 0.55, mi["genteng"])
    add_sloped_slab(bm, rx0, rx1, y_peak, z_peak, Y_BACK + 2.2, z_eave - 0.35, 0.55, mi["genteng"])
    add_sloped_slab(bm, rx0, rx1, Y_VERANDA - 1.8, 11.75, Y_FRONT - 0.3, z_eave, 0.48, mi["genteng"])

    add_box(bm, rx0 - 0.2, rx1 + 0.2, y_peak - 0.45, y_peak + 0.45, z_peak - 0.2, z_peak + 0.55, mi["genteng"])

    for i in range(1, 9):
        t = i / 9.0
        fy = (Y_FRONT - 0.5) + (y_peak - (Y_FRONT - 0.5)) * t
        fz = z_eave + (z_peak - z_eave) * t
        add_box(bm, rx0, rx1, fy - 0.14, fy + 0.14, fz - 0.08, fz + 0.14, mi["genteng"])
        by = y_peak + ((Y_BACK + 2.2) - y_peak) * t
        bz = z_peak + ((z_eave - 0.35) - z_peak) * t
        add_box(bm, rx0, rx1, by - 0.14, by + 0.14, bz - 0.08, bz + 0.14, mi["genteng"])

    # Fascia & bargeboards
    add_box(bm, rx0 - 0.15, rx1 + 0.15, Y_VERANDA - 1.95, Y_VERANDA - 1.65, 11.15, 11.80, mi["teak"])
    add_box(bm, rx0 - 0.15, rx1 + 0.15, Y_BACK + 2.05, Y_BACK + 2.35, z_eave - 0.95, z_eave - 0.30, mi["teak"])
    for gx in (rx0 + 0.15, rx1 - 0.15):
        add_angled_beam(bm, (gx, Y_FRONT - 0.5, z_eave - 0.15), (gx, y_peak, z_peak - 0.10), 0.35, 0.55, mi["teak"])
        add_angled_beam(bm, (gx, Y_BACK + 2.2, z_eave - 0.50), (gx, y_peak, z_peak - 0.10), 0.35, 0.55, mi["teak"])
        add_angled_beam(bm, (gx, Y_VERANDA - 1.8, 11.60), (gx, Y_FRONT - 0.4, z_eave - 0.15), 0.32, 0.48, mi["teak"])

    # Woven bamboo gedek gable triangles + center vertical timber post (matching ref_3d_rumah_kayu_bengkel.jpg!)
    add_gable_prism(bm, X_MIN - EXT_T * 0.5, X_MIN + EXT_T * 0.5, Y_FRONT - 0.4, Y_BACK + 0.4, WALL_TOP - 0.05, y_peak, z_peak - 0.15, mi["gedek"])
    add_gable_prism(bm, X_MAX - EXT_T * 0.5, X_MAX + EXT_T * 0.5, Y_FRONT - 0.4, Y_BACK + 0.4, WALL_TOP - 0.05, y_peak, z_peak - 0.15, mi["gedek"])
    for gx, sgn in [(X_MIN - EXT_T * 0.5, -1), (X_MAX + EXT_T * 0.5, 1)]:
        d0, d1 = min(gx, gx + sgn * 0.20), max(gx, gx + sgn * 0.20)
        add_box(bm, d0, d1, y_peak - 0.28, y_peak + 0.28, WALL_TOP, z_peak - 0.4, mi["teak"])
        add_box(bm, d0, d1, Y_FRONT, Y_BACK, WALL_TOP - 0.22, WALL_TOP + 0.22, mi["teak"])

    return finalize_mesh("b12_roof", bm, mats)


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
                vx = a0 + (a1 - a0) * (k / 5.0)
                _wbox(vx - 0.08, vx + 0.08, -0.20, 0.20, z0 + ft, z1 - ft, mi["timber"])
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)

    return finalize_mesh("b12_windows", bm_w, mats), finalize_mesh("b12_glass", bm_g, [glass_mat])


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

    def _snap(fname, eye_s, tgt_s, ortho=False, ortho_scale=52.0, lens=28.0):
        cam_data.type = "ORTHO" if ortho else "PERSP"
        cam_data.ortho_scale = ortho_scale * STUD
        cam_data.lens = lens
        eye = Vector(eye_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam_obj.location = eye
        cam_obj.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, fname)
        bpy.ops.render.render(write_still=True)

    _snap("ext_front_ortho.png", (0.0, -70.0, 11.0), (0.0, 0.0, 11.0), ortho=True, ortho_scale=52.0)
    _snap("ext_side_ortho.png",  (70.0,  0.0, 11.0), (0.0, 0.0, 11.0), ortho=True, ortho_scale=48.0)
    _snap("ext_3q_front.png",    (42.0, -46.0, 20.0), (0.0, 0.0, 8.5), lens=35.0)
    _snap("ext_3q_back.png",    (-44.0,  48.0, 20.0), (0.0, 0.0, 8.5), lens=35.0)

    lights = []
    for lx, ly, lz in [(0.0, -3.5, 11.0), (-10.0, 10.0, 11.0), (9.0, 10.0, 11.0)]:
        ld = bpy.data.lights.new("IntFill", type="POINT"); ld.energy = 260.0
        lo = bpy.data.objects.new("IntFill", ld); lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo); lights.append(lo)

    _snap("room_utama.png", (-14.0, -8.0, 7.5), (12.0, 2.0, 5.5), lens=24.0)
    _snap("room_kamar.png", (-10.0,  4.5, 7.5), (-14.0, 15.0, 5.5), lens=24.0)
    _snap("room_dapur.png", (  9.0,  4.5, 7.5), ( 10.2, 17.0, 6.0), lens=24.0)

    # Brighter north-side fill strictly for back-door cutout inspection renders (removed afterward)
    nd = bpy.data.lights.new("NorthCheckSun", type="SUN"); nd.energy = 2.0
    no = bpy.data.objects.new("NorthCheckSun", nd)
    no.rotation_euler = (math.radians(-50), math.radians(15), math.radians(155))
    bpy.context.collection.objects.link(no)
    _snap("back_door_check.png",    (28.0, 44.0, 16.0), ( 8.5, 16.5, 7.5), lens=35.0)
    _snap("back_door_ortho.png",    ( 9.5, 42.0,  8.5), ( 9.5, 17.0, 8.5), ortho=True, ortho_scale=28.0)
    _snap("back_door_interior.png", ( 9.8,  5.0,  6.2), ( 9.8, 19.0, 6.0), lens=24.0)
    bpy.data.objects.remove(no, do_unlink=True)

    for lo in lights:
        bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)


def verify_back_door_opening(obj_rb):
    """Raycast grid across the kitchen back doorway to guarantee 0 blocked faces."""
    deps = bpy.context.evaluated_depsgraph_get()
    blocked = 0
    total = 0
    for fx in (7.8, 8.8, 9.8, 10.8, 11.8):
        for fz in (2.5, 4.0, 6.0, 8.0, 9.7):
            total += 1
            origin = Vector((fx * STUD, (Y_BACK + 4.0) * STUD, fz * STUD))
            direction = Vector((0.0, -1.0, 0.0))
            hit, loc, nrm, idx = obj_rb.ray_cast(origin, direction, distance=8.0 * STUD, depsgraph=deps)
            if hit:
                blocked += 1
                print(f"  [BLOCKED!] x={fx} z={fz} hit={loc}")
    print(f"[B12 BACK DOOR CLEARANCE] {total - blocked}/{total} rays clear (DOOR_W={DOOR_W}, DOOR_H={DOOR_H}, X={DOOR_BACK_X})")
    if blocked > 0:
        raise ValueError(f"Back doorway blocked at {blocked}/{total} sample rays!")


def load_existing_or_bake(res, obj, force_bake_names=None):
    c_p = os.path.join(TEX_DIR, f"{obj.name}_color.png")
    r_p = os.path.join(TEX_DIR, f"{obj.name}_roughness.png")
    n_p = os.path.join(TEX_DIR, f"{obj.name}_normal.png")
    must_bake = (force_bake_names is None) or (obj.name in force_bake_names) or not (
        os.path.exists(c_p) and os.path.exists(r_p) and os.path.exists(n_p)
    )
    if must_bake:
        print(f"  [BAKE {res}px] {obj.name}")
        return bake_pbr_maps(obj, obj.name, res=res)
    print(f"  [REUSE EXISTING TEX] {obj.name}")
    return c_p, r_p, n_p


def build_all(do_bake=False, bake_back_only=False):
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
        if obj.name == "b12_wall_right_back":
            print(f"[B12 WALL RIGHT BACK] {rep}")
    print(f"[B12 STEAM-QUALITY TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")
    verify_back_door_opening(ext_walls[2])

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

    if do_bake or bake_back_only:
        force_set = {"b12_wall_right_back"} if bake_back_only else None
        for res, obj in bake_queue:
            c_p, r_p, n_p = load_existing_or_bake(res, obj, force_bake_names=force_set)
            apply_baked_pbr_material(obj, f"{obj.name}_BakedMat", c_p, r_p, n_p)

        kl.ensure_dir(MESH_DIR)

        # Standalone export of updated b12_wall_right_back with exact matching origin & scale
        rb = ext_walls[2]
        kl.select_only(rb)
        rb_glb = os.path.join(MESH_DIR, "b12_wall_right_back_door_high.glb")
        bpy.ops.export_scene.gltf(
            filepath=rb_glb,
            export_format="GLB",
            use_selection=True,
            export_apply=True,
            export_image_format="JPEG",
            export_jpeg_quality=85,
            export_materials="EXPORT",
        )
        rb_mb = os.path.getsize(rb_glb) / (1024 * 1024)
        print(f"[B12 STANDALONE WALL GLB EXPORTED] {rb_glb} ({rb_mb:.2f} MB)")

        bpy.ops.object.select_all(action="DESELECT")
        for obj in all_objs:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = all_objs[0]

        glb_out = os.path.join(MESH_DIR, "b12_rumah_kayu_barat_upload.glb")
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
        print(f"[B12 GLB EXPORTED] {glb_out} ({size_mb:.2f} MB)")

    render_qa_shots()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[B12 SAVED] {BLEND_OUT}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    bake_back_only = "--bake-back-only" in sys.argv
    build_all(do_bake=do_bake, bake_back_only=bake_back_only)
