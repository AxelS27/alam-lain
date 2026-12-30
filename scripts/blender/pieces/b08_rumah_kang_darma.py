r"""Desa Jagad Liya (1996) — B08 Rumah Kang Darma
1-Story Javanese Kampung Half-Plaster / Half-Wood House — Steam-Quality Procedural PBR (2048px)

References:
  - Sheet A (Exterior 2x2): docs/concept/ref_b08_rumah_kang_darma_ext.jpg
  - Sheet B (Interior Cutaway): docs/concept/ref_b08_rumah_kang_darma_int.jpg

Architecture & Constraints:
  - Footprint: 44W x 38D studs (~12.32m x 10.64m) — modest, compact 1-story, 4-player co-op friendly.
  - SINGLE EXTERIOR ENTRANCE ONLY: 1 single front door (5.10W x 8.25H). ZERO back/side exterior doors.
  - ZERO freestanding interior pillars (exposed overhead timber beams on plafon only).
  - Half-plaster lower wall (Z: 2.0..5.2) + aged horizontal teak plank upper wall (Z: 5.2..13.8).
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
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "b08_rumah_kang_darma")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "b08_rumah_kang_darma")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "b08_rumah_kang_darma_master.blend")

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (in Roblox Studs; 1 stud = 0.28 m)
# =============================================================================
DECK_Z = 2.00          # Plinth top / interior floor level
WALL_H = 11.80         # Clear interior ceiling height
WALL_TOP = DECK_Z + WALL_H  # 13.80
WAINSCOT_Z = 5.20      # Height where lower cream plaster transitions to upper aged teak planks
EXT_T = 1.00
INT_T = 0.70

# Main Rectangular Block: X [-22, +22] (44W), Y [-19, +19] (38D including 7-stud veranda)
X_MIN, X_MAX = -22.0, 22.0
Y_VERANDA = -19.0
Y_FRONT = -12.0
Y_BACK = 19.0

# Interior Partition Lines
X_BED_WALL = -9.0      # Left bedrooms (-22..-9) vs Right Ruang Tamu & Dapur (-9..+22)
Y_BED_SPLIT = 3.5      # Front-left Kamar Tamu (-12..+3.5) vs Back-left Kamar Darma (+3.5..+19)
Y_HALF_WALL = 4.0      # Low half-wall separating Ruang Tamu (-12..+4) & Dapur (+4..+19) on X [+4.5..+21.5]

# Doorway Cutouts (Exact Reusable Single Door Standard: 5.10W x 8.25H)
DOOR_W = 5.10
DOOR_H = 8.25
DOOR_FRONT_X = -5.5    # Left-of-center single front door (matching Sheet A)
DOOR_BED1_Y = -4.5     # Kamar Tamu / Raka
DOOR_BED2_Y = 11.5     # Kamar Kang Darma

# Windows (matching Sheet A & reusable 5.94W curtain)
WIN_SILL = WAINSCOT_Z  # Windows sit right on top of the lower plaster wainscot!
WIN_H = 5.20           # Top at 10.40
VENT_W = 3.60
VENT_H = 1.60
VENT_SILL = 10.60      # Top at 12.20

WINDOWS = [
    # Front wall (Y = -12.0, outward = -Y)
    ("Y", Y_FRONT, -15.5, 4.20, WIN_H, WIN_SILL, True, -1),
    ("Y", Y_FRONT,  12.0, 5.40, WIN_H, WIN_SILL, True, -1),
    # Left wall (X = -22.0, outward = -X)
    ("X", X_MIN,    -4.5, 5.40, WIN_H, WIN_SILL, True, -1),
    ("X", X_MIN,    11.5, 5.40, WIN_H, WIN_SILL, True, -1),
    # Right wall (X = +22.0, outward = +X)
    ("X", X_MAX,    -4.5, 5.40, WIN_H, WIN_SILL, True, +1),
    ("X", X_MAX,    11.5, 5.40, WIN_H, WIN_SILL, True, +1),
    # Back wall (Y = +19.0, outward = +Y) — 1 bedroom window + 2 high kitchen vents (ZERO back door!)
    ("Y", Y_BACK,  -15.5, 4.40, WIN_H, WIN_SILL, True, +1),
    ("Y", Y_BACK,    5.0, VENT_W, VENT_H, VENT_SILL, False, +1),
    ("Y", Y_BACK,   15.0, VENT_W, VENT_H, VENT_SILL, False, +1),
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
    mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    bmesh.ops.transform(bm, matrix=mat, verts=verts)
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


def add_half_plaster_wall(bm, axis, coord, t, a0, a1, openings, mat_plaster, mat_wood):
    """Build a half-plaster lower (DECK_Z..WAINSCOT_Z) + aged teak plank upper (WAINSCOT_Z..WALL_TOP) wall."""
    ops_sorted = sorted(openings, key=lambda o: o[0] - o[1] * 0.5)
    ht = t * 0.5

    def _seg(s0, s1, bz0, bz1):
        # Split cleanly at WAINSCOT_Z so lower is plaster and upper is horizontal wood planks!
        if bz0 < WAINSCOT_Z:
            top_p = min(bz1, WAINSCOT_Z)
            if axis == "Y":
                add_box(bm, s0, s1, coord - ht, coord + ht, bz0, top_p, mat_plaster)
            else:
                add_box(bm, coord - ht, coord + ht, s0, s1, bz0, top_p, mat_plaster)
        if bz1 > WAINSCOT_Z:
            bot_w = max(bz0, WAINSCOT_Z)
            if axis == "Y":
                add_box(bm, s0, s1, coord - ht, coord + ht, bot_w, bz1, mat_wood)
            else:
                add_box(bm, coord - ht, coord + ht, s0, s1, bot_w, bz1, mat_wood)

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


def add_sloped_slab(bm, x0, x1, y0, z0, y1, z1, thick, mat_idx):
    """Closed solid sloped roof plane from (y0, z0) to (y1, z1) spanning X in [x0, x1]."""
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
    """Closed triangular gable wall prism spanning X in [x0, x1]."""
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


def make_plaster_material(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 1.1; n1.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 9.0; n2.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    mix1 = nt.nodes.new("ShaderNodeMix"); mix1.data_type = "RGBA"
    mix1.inputs["A"].default_value = kl.hex_to_linear("#C9C2B3")
    mix1.inputs["B"].default_value = kl.hex_to_linear("#969080")
    nt.links.new(n1.outputs["Fac"], mix1.inputs["Factor"])

    map_z = nt.nodes.new("ShaderNodeMapRange")
    map_z.inputs["From Min"].default_value = DECK_Z * STUD
    map_z.inputs["From Max"].default_value = (DECK_Z + 2.4) * STUD
    map_z.inputs["To Min"].default_value = 0.65; map_z.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], map_z.inputs["Value"])

    mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = "RGBA"
    mix2.inputs["B"].default_value = kl.hex_to_linear("#5E634D")
    nt.links.new(map_z.outputs["Result"], mix2.inputs["Factor"])
    nt.links.new(mix1.outputs["Result"], mix2.inputs["A"])
    nt.links.new(mix2.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.88
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.18; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_plank_wood_material(name, base_hex="#684931", dark_hex="#3E291A", horizontal=True):
    """Weathered Javanese teak boards with realistic plank seams & wood grain."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.8, 0.8, 6.5) if horizontal else (6.5, 6.5, 0.8)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z" if horizontal else "X"
    wave.inputs["Scale"].default_value = 4.2
    wave.inputs["Distortion"].default_value = 1.2
    wave.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 3.5; n.inputs["Detail"].default_value = 10.0; n.inputs["Roughness"].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(base_hex)
    mix.inputs["B"].default_value = kl.hex_to_linear(dark_hex)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])

    # Plank groove darkening
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.2, 0.2, 0.2, 1.0)
    ramp.color_ramp.elements[1].position = 0.14; ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])

    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 0.45
    nt.links.new(mix.outputs["Result"], mul.inputs["A"])
    nt.links.new(ramp.outputs["Color"], mul.inputs["B"])
    nt.links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.82
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.28; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_material(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 4.5
    brick.inputs["Mortar Size"].default_value = 0.035
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#955639")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#6C3C27")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#3A2116")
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


def make_concrete_material(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.8; n.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#6A6D63")
    mix.inputs["B"].default_value = kl.hex_to_linear("#4A5040")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_glass_material():
    mat = bpy.data.materials.new("B08_Glass")
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#9DB0B5")
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["Alpha"].default_value = 0.30
    return mat


def make_materials():
    mats = [
        make_plaster_material("B08_Plaster"),                                       # 0
        make_plank_wood_material("B08_WoodPlanks", "#6E4D34", "#442C1B", True),     # 1
        make_plank_wood_material("B08_TeakDark",   "#4A311F", "#2B1B10", False),    # 2
        make_genteng_material("B08_Genteng"),                                       # 3
        make_tegel_material("B08_TegelFloor"),                                      # 4
        make_concrete_material("B08_Concrete"),                                     # 5
    ]
    mi = {"plaster": 0, "wood": 1, "teak": 2, "genteng": 3, "tegel": 4, "concrete": 5}
    return mats, mi


# =============================================================================
# PART BUILDERS (10 Convex-Friendly Separated MeshParts)
# =============================================================================
def build_plinth_floor(mats, mi):
    bm = bmesh.new()
    # Lower concrete apron (0.0..0.55)
    add_box(bm, X_MIN - 0.6, X_MAX + 0.6, Y_VERANDA - 0.6, Y_BACK + 0.6, 0.0, 0.55, mi["concrete"])
    # Plinth core (0.55..1.80)
    add_box(bm, X_MIN, X_MAX, Y_VERANDA, Y_BACK, 0.55, DECK_Z - 0.20, mi["concrete"])
    # Top tegel finish (1.80..2.00) — zero Z-fighting!
    add_box(bm, X_MIN, X_MAX, Y_VERANDA, Y_BACK, DECK_Z - 0.20, DECK_Z, mi["tegel"])
    # 2 Front Concrete Steps centered on Door_Front (X = -5.5)
    s0, s1 = DOOR_FRONT_X - 5.5, DOOR_FRONT_X + 5.5
    add_box(bm, s0, s1, Y_VERANDA - 1.3, Y_VERANDA, 0.0, 1.35, mi["concrete"])
    add_box(bm, s0, s1, Y_VERANDA - 2.6, Y_VERANDA - 1.3, 0.0, 0.68, mi["concrete"])
    return finalize_mesh("b08_plinth_floor1", bm, mats)


def build_porch(mats, mi):
    """3 dark teak veranda posts on concrete umpak bases (matching Sheet A)."""
    bm = bmesh.new()
    post_xs = [-20.5, 2.5, 20.5]
    py = Y_VERANDA + 1.0  # -18.0
    umpak_h = 1.25
    beam_z0 = 11.40
    beam_z1 = 12.20

    for px in post_xs:
        add_frustum(bm, px, py, DECK_Z, DECK_Z + umpak_h, 0.68, 0.68, 0.44, 0.44, mi["concrete"])
        add_box(bm, px - 0.36, px + 0.36, py - 0.36, py + 0.36, DECK_Z + umpak_h, beam_z0, mi["teak"])
        if px > X_MIN + 2.0:
            add_angled_beam(bm, (px - 0.3, py, beam_z0 - 1.8), (px - 2.0, py, beam_z0 + 0.1), 0.26, 0.30, mi["teak"])
        if px < X_MAX - 2.0:
            add_angled_beam(bm, (px + 0.3, py, beam_z0 - 1.8), (px + 2.0, py, beam_z0 + 0.1), 0.26, 0.30, mi["teak"])
        # Rafter tie back to main front wall + flush front-to-back knee brace into rafter
        add_angled_beam(bm, (px, py, beam_z1), (px, Y_FRONT - 0.4, WALL_TOP - 0.15), 0.32, 0.36, mi["teak"])
        add_angled_beam(bm, (px, py + 0.30, beam_z0 - 1.35), (px, py + 1.85, beam_z1 + 0.50), 0.26, 0.28, mi["teak"])

    add_box(bm, X_MIN - 0.4, X_MAX + 0.4, py - 0.40, py + 0.40, beam_z0, beam_z1, mi["teak"])
    return finalize_mesh("b08_porch", bm, mats)


def build_exterior_walls(mats, mi):
    # 1. Front wall (Y = Y_FRONT) — ONLY 1 exterior entrance door!
    bm_f = bmesh.new()
    front_ops = [
        (DOOR_FRONT_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
        (-15.5, 4.20, WIN_SILL, WIN_SILL + WIN_H),
        ( 12.0, 5.40, WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_half_plaster_wall(bm_f, "Y", Y_FRONT, EXT_T, X_MIN, X_MAX, front_ops, mi["plaster"], mi["wood"])
    add_kusen_frame(bm_f, "Y", Y_FRONT, EXT_T, DOOR_FRONT_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["teak"])
    # Subtle horizontal wood wainscot belt trim at WAINSCOT_Z
    for x0, x1 in [(X_MIN, DOOR_FRONT_X - DOOR_W * 0.5 - 0.45), (DOOR_FRONT_X + DOOR_W * 0.5 + 0.45, X_MAX)]:
        add_box(bm_f, x0, x1, Y_FRONT - EXT_T * 0.5 - 0.08, Y_FRONT + EXT_T * 0.5 + 0.08, WAINSCOT_Z - 0.14, WAINSCOT_Z + 0.14, mi["teak"])
    # Vertical structural corner/mid timber pilasters on upper wood half
    for px in (X_MIN + 0.35, -9.0, 2.5, X_MAX - 0.35):
        add_box(bm_f, px - 0.24, px + 0.24, Y_FRONT - EXT_T * 0.5 - 0.10, Y_FRONT - EXT_T * 0.5 + 0.05, WAINSCOT_Z, WALL_TOP, mi["teak"])
    obj_f = finalize_mesh("b08_wall_front_main", bm_f, mats)

    # 2. Left wall (X = X_MIN) + Back-left half (Y = Y_BACK, X: X_MIN..0)
    bm_lb = bmesh.new()
    left_ops = [(-4.5, 5.40, WIN_SILL, WIN_SILL + WIN_H), (11.5, 5.40, WIN_SILL, WIN_SILL + WIN_H)]
    add_half_plaster_wall(bm_lb, "X", X_MIN, EXT_T, Y_FRONT + EXT_T * 0.5, Y_BACK + EXT_T * 0.5, left_ops, mi["plaster"], mi["wood"])
    add_box(bm_lb, X_MIN - EXT_T * 0.5 - 0.08, X_MIN + EXT_T * 0.5 + 0.08, Y_FRONT + 0.5, Y_BACK + 0.5, WAINSCOT_Z - 0.14, WAINSCOT_Z + 0.14, mi["teak"])
    for py in (Y_BED_SPLIT, Y_BACK - 0.35):
        add_box(bm_lb, X_MIN - EXT_T * 0.5 - 0.10, X_MIN - EXT_T * 0.5 + 0.05, py - 0.24, py + 0.24, WAINSCOT_Z, WALL_TOP, mi["teak"])

    back_l_ops = [(-15.5, 4.40, WIN_SILL, WIN_SILL + WIN_H)]
    add_half_plaster_wall(bm_lb, "Y", Y_BACK, EXT_T, X_MIN + EXT_T * 0.5, 0.0, back_l_ops, mi["plaster"], mi["wood"])
    add_box(bm_lb, X_MIN + 0.5, 0.0, Y_BACK - EXT_T * 0.5 - 0.08, Y_BACK + EXT_T * 0.5 + 0.08, WAINSCOT_Z - 0.14, WAINSCOT_Z + 0.14, mi["teak"])
    obj_lb = finalize_mesh("b08_wall_left_back", bm_lb, mats)

    # 3. Right wall (X = X_MAX) + Back-right half (Y = Y_BACK, X: 0..X_MAX)
    bm_rb = bmesh.new()
    right_ops = [(-4.5, 5.40, WIN_SILL, WIN_SILL + WIN_H), (11.5, 5.40, WIN_SILL, WIN_SILL + WIN_H)]
    add_half_plaster_wall(bm_rb, "X", X_MAX, EXT_T, Y_FRONT + EXT_T * 0.5, Y_BACK + EXT_T * 0.5, right_ops, mi["plaster"], mi["wood"])
    add_box(bm_rb, X_MAX - EXT_T * 0.5 - 0.08, X_MAX + EXT_T * 0.5 + 0.08, Y_FRONT + 0.5, Y_BACK + 0.5, WAINSCOT_Z - 0.14, WAINSCOT_Z + 0.14, mi["teak"])
    for py in (Y_BED_SPLIT, Y_BACK - 0.35):
        add_box(bm_rb, X_MAX + EXT_T * 0.5 - 0.05, X_MAX + EXT_T * 0.5 + 0.10, py - 0.24, py + 0.24, WAINSCOT_Z, WALL_TOP, mi["teak"])

    back_r_ops = [(5.0, VENT_W, VENT_SILL, VENT_SILL + VENT_H), (15.0, VENT_W, VENT_SILL, VENT_SILL + VENT_H)]
    add_half_plaster_wall(bm_rb, "Y", Y_BACK, EXT_T, 0.0, X_MAX - EXT_T * 0.5, back_r_ops, mi["plaster"], mi["wood"])
    add_box(bm_rb, 0.0, X_MAX - 0.5, Y_BACK - EXT_T * 0.5 - 0.08, Y_BACK + EXT_T * 0.5 + 0.08, WAINSCOT_Z - 0.14, WAINSCOT_Z + 0.14, mi["teak"])
    obj_rb = finalize_mesh("b08_wall_right_back", bm_rb, mats)

    return [obj_f, obj_lb, obj_rb]


def build_interior_partitions(mats, mi):
    """Bedroom partition walls + low kitchen half-wall — ZERO freestanding interior pillars!"""
    bm = bmesh.new()
    bed_ops = [
        (DOOR_BED1_Y, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
        (DOOR_BED2_Y, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
    ]
    add_half_plaster_wall(bm, "X", X_BED_WALL, INT_T, Y_FRONT + EXT_T * 0.5, Y_BACK - EXT_T * 0.5, bed_ops, mi["plaster"], mi["wood"])
    add_kusen_frame(bm, "X", X_BED_WALL, INT_T, DOOR_BED1_Y, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["teak"])
    add_kusen_frame(bm, "X", X_BED_WALL, INT_T, DOOR_BED2_Y, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["teak"])

    # Divider between Kamar Tamu & Kamar Darma
    add_half_plaster_wall(bm, "Y", Y_BED_SPLIT, INT_T, X_MIN + EXT_T * 0.5, X_BED_WALL - INT_T * 0.5, [], mi["plaster"], mi["wood"])

    # Low half-wall separating Ruang Tamu & Dapur on right side (X: +5.0 .. +21.5, Z: 2.0 .. 5.4) — matching Sheet B!
    add_box(bm, 5.0, X_MAX - EXT_T * 0.5, Y_HALF_WALL - 0.35, Y_HALF_WALL + 0.35, DECK_Z, 5.20, mi["plaster"])
    add_box(bm, 4.9, X_MAX - EXT_T * 0.5, Y_HALF_WALL - 0.42, Y_HALF_WALL + 0.42, 5.20, 5.45, mi["teak"])

    return finalize_mesh("b08_int_partitions", bm, mats)


def build_plafon(mats, mi):
    bm = bmesh.new()
    # Main ceiling slab at Z=13.80..14.15
    add_box(bm, X_MIN + 0.4, X_MAX - 0.4, Y_FRONT + 0.4, Y_BACK - 0.4, WALL_TOP, WALL_TOP + 0.35, mi["wood"])
    # Exposed dark teak beams
    for bx in (-16.0, -9.0, -2.0, 5.0, 12.0, 18.0):
        add_box(bm, bx - 0.22, bx + 0.22, Y_FRONT + 0.5, Y_BACK - 0.5, WALL_TOP - 0.45, WALL_TOP, mi["teak"])
    for by in (-4.5, 3.5, 11.5):
        add_box(bm, X_MIN + 0.5, X_MAX - 0.5, by - 0.26, by + 0.26, WALL_TOP - 0.52, WALL_TOP, mi["teak"])
    return finalize_mesh("b08_plafon", bm, mats)


def build_roof(mats, mi):
    """Pitched terracotta Kampung gable roof + lower front porch slope + wooden gable triangles."""
    bm = bmesh.new()
    rx0, rx1 = X_MIN - 2.2, X_MAX + 2.2  # -24.2 .. +24.2
    y_peak = 3.5
    z_eave = WALL_TOP + 0.25  # 14.05 (> WALL_TOP=13.80 -> ZERO interior poke!)
    z_peak = 22.80

    # Main front & back roof slopes (Y_FRONT-0.6 .. y_peak and y_peak .. Y_BACK+2.2)
    add_sloped_slab(bm, rx0, rx1, Y_FRONT - 0.6, z_eave, y_peak, z_peak, 0.55, mi["genteng"])
    add_sloped_slab(bm, rx0, rx1, y_peak, z_peak, Y_BACK + 2.2, z_eave - 0.35, 0.55, mi["genteng"])

    # Lower veranda porch roof extending from front wall (Y_FRONT-0.6, z_eave) to veranda overhang (Y_VERANDA-1.8, 11.80)
    add_sloped_slab(bm, rx0, rx1, Y_VERANDA - 1.8, 11.80, Y_FRONT - 0.4, z_eave, 0.48, mi["genteng"])

    # Ridge cap (wuwungan)
    add_box(bm, rx0 - 0.2, rx1 + 0.2, y_peak - 0.45, y_peak + 0.45, z_peak - 0.2, z_peak + 0.55, mi["genteng"])

    # 3D horizontal genteng tile ribs on both main slopes + veranda slope
    for i in range(1, 9):
        t = i / 9.0
        # Front main slope
        fy = (Y_FRONT - 0.6) + (y_peak - (Y_FRONT - 0.6)) * t
        fz = z_eave + (z_peak - z_eave) * t
        add_box(bm, rx0, rx1, fy - 0.14, fy + 0.14, fz - 0.08, fz + 0.14, mi["genteng"])
        # Back main slope
        by = y_peak + ((Y_BACK + 2.2) - y_peak) * t
        bz = z_peak + ((z_eave - 0.70) - z_peak) * t
        add_box(bm, rx0, rx1, by - 0.14, by + 0.14, bz - 0.08, bz + 0.14, mi["genteng"])

    # Dark teak fascia along front veranda eave & back eave
    add_box(bm, rx0 - 0.15, rx1 + 0.15, Y_VERANDA - 1.95, Y_VERANDA - 1.65, 11.20, 11.85, mi["teak"])
    add_box(bm, rx0 - 0.15, rx1 + 0.15, Y_BACK + 2.05, Y_BACK + 2.35, z_eave - 1.30, z_eave - 0.65, mi["teak"])
    # Gable bargeboards on left & right ends
    for gx in (rx0 + 0.15, rx1 - 0.15):
        add_angled_beam(bm, (gx, Y_FRONT - 0.6, z_eave - 0.15), (gx, y_peak, z_peak - 0.10), 0.35, 0.55, mi["teak"])
        add_angled_beam(bm, (gx, Y_BACK + 2.2, z_eave - 0.85), (gx, y_peak, z_peak - 0.10), 0.35, 0.55, mi["teak"])
        add_angled_beam(bm, (gx, Y_VERANDA - 1.8, 11.65), (gx, Y_FRONT - 0.5, z_eave - 0.15), 0.32, 0.48, mi["teak"])

    # Solid wooden gable triangles at X_MIN and X_MAX (Z: WALL_TOP - 0.05 .. z_peak) + slatted gable vents
    add_gable_prism(bm, X_MIN - EXT_T * 0.5, X_MIN + EXT_T * 0.5, Y_FRONT - 0.5, Y_BACK + 0.5, WALL_TOP - 0.05, y_peak, z_peak - 0.15, mi["wood"])
    add_gable_prism(bm, X_MAX - EXT_T * 0.5, X_MAX + EXT_T * 0.5, Y_FRONT - 0.5, Y_BACK + 0.5, WALL_TOP - 0.05, y_peak, z_peak - 0.15, mi["wood"])
    # Decorative dark teak gable vent louvers on both ends
    for gx, sgn in [(X_MIN - EXT_T * 0.5, -1), (X_MAX + EXT_T * 0.5, 1)]:
        d0, d1 = min(gx, gx + sgn * 0.22), max(gx, gx + sgn * 0.22)
        for k in range(5):
            vz = WALL_TOP + 3.2 + k * 0.65
            hw = max(0.8, 3.8 - k * 0.65)
            add_box(bm, d0, d1, y_peak - hw, y_peak + hw, vz, vz + 0.22, mi["teak"])

    return finalize_mesh("b08_roof", bm, mats)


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
            _wbox(a0 + ft, a1 - ft, -0.32, 0.32, z_tr - 0.10, z_tr + 0.10)
            _wbox(c - 0.10, c + 0.10, -0.24, 0.24, z0 + ft, z1 - ft)
            z_mid = z0 + (z_tr - z0) * 0.5
            _wbox(a0 + ft, a1 - ft, -0.18, 0.18, z_mid - 0.08, z_mid + 0.08)
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)

            sh_w = min(1.75, w * 0.36)
            sh_d0 = out_s * (EXT_T * 0.5 + 0.06)
            sh_d1 = out_s * (EXT_T * 0.5 + 0.28)
            sd0, sd1 = min(sh_d0, sh_d1), max(sh_d0, sh_d1)
            for s0, s1 in [(a0 - sh_w - 0.05, a0 - 0.05), (a1 + 0.05, a1 + sh_w + 0.05)]:
                _wbox(s0, s0 + 0.20, sd0, sd1, z0 + 0.14, z_tr, mi["wood"])
                _wbox(s1 - 0.20, s1, sd0, sd1, z0 + 0.14, z_tr, mi["wood"])
                _wbox(s0, s1, sd0, sd1, z0 + 0.14, z0 + 0.38, mi["wood"])
                _wbox(s0, s1, sd0, sd1, z_tr - 0.24, z_tr, mi["wood"])
                for k in range(6):
                    sz = z0 + 0.50 + (z_tr - z0 - 0.90) * (k / 5.0)
                    _wbox(s0 + 0.18, s1 - 0.18, sd0 + 0.04, sd1 - 0.04, sz - 0.06, sz + 0.06, mi["teak"])
        else:
            for k in range(1, 5):
                vx = a0 + (a1 - a0) * (k / 5.0)
                _wbox(vx - 0.08, vx + 0.08, -0.20, 0.20, z0 + ft, z1 - ft, mi["wood"])
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)

    return finalize_mesh("b08_windows", bm_w, mats), finalize_mesh("b08_glass", bm_g, [glass_mat])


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

    _snap("ext_front_ortho.png", (0.0, -75.0, 11.0), (0.0, 0.0, 11.0), ortho=True, ortho_scale=58.0)
    _snap("ext_side_ortho.png",  (75.0,  0.0, 11.0), (0.0, 0.0, 11.0), ortho=True, ortho_scale=52.0)
    _snap("ext_3q_front.png",    (46.0, -52.0, 22.0), (0.0, 0.0, 9.0), lens=35.0)
    _snap("ext_3q_back.png",    (-48.0,  54.0, 22.0), (0.0, 0.0, 9.0), lens=35.0)

    lights = []
    for lx, ly, lz in [(6.0, -3.0, 11.0), (8.0, 11.0, 11.0), (-15.0, -4.0, 11.0), (-15.0, 11.0, 11.0)]:
        ld = bpy.data.lights.new("IntFill", type="POINT"); ld.energy = 260.0
        lo = bpy.data.objects.new("IntFill", ld); lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo); lights.append(lo)

    _snap("room_tamu.png",   (-6.0, -9.5, 7.5), (15.0, 4.0, 5.5), lens=24.0)
    _snap("room_dapur.png",  (2.0, 6.0, 7.5), (14.0, 18.0, 6.5), lens=24.0)
    _snap("room_kamar1.png", (-10.5, -4.5, 7.5), (-20.0, -4.5, 5.5), lens=24.0)
    _snap("room_kamar2.png", (-10.5, 11.5, 7.5), (-20.0, 11.5, 5.5), lens=24.0)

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
    print(f"[B08 STEAM-QUALITY TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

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

        glb_out = os.path.join(MESH_DIR, "b08_rumah_kang_darma_upload.glb")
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
        print(f"[B08 GLB EXPORTED] {glb_out} ({size_mb:.2f} MB)")

    render_qa_shots()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[B08 SAVED] {BLEND_OUT}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    build_all(do_bake=do_bake)
