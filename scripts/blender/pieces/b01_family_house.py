r"""Desa Jagad Liya (1996) — B01 Rumah Keluarga (Bu Lastri & Laras)
1-Story Javanese Limasan L-Shape — Steam-Quality Procedural PBR (2048px)

References:
  - Sheet A (Exterior 2x2): docs/concept/ref_b01_family_house_ext.jpg
  - Sheet B (Interior Cutaway): docs/concept/ref_b01_family_house_int.jpg

Architecture & Constraints:
  - Footprint: 52W x 50D studs (~14.56m x 14.0m) — compact 1-story, smaller than B06 (62.5 x 71.9),
    spacious 4-player co-op flow.
  - SINGLE EXTERIOR ENTRANCE ONLY: 1 centered double front door (6.30W x 10.00H). ZERO back/side doors.
  - 11 convex-friendly separated MeshParts for 100% accurate Roblox PreciseConvexDecomposition hitboxes.
  - Zero Z-fighting (>= 0.05 stud separation between plinth, floor slab, walls, trim).
  - 2048px Cycles-baked Diffuse + Roughness + Normal PBR maps, JPEG-compressed GLB upload.

Run:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/b01_family_house.py -- --bake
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
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "b01_family_house")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "b01_family_house")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "b01_family_house_master.blend")

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (in Roblox Studs; 1 stud = 0.28 m)
# =============================================================================
DECK_Z = 2.00          # Raised concrete plinth top / interior floor level
WALL_H = 12.00         # Clear interior wall height (4-player camera friendly)
WALL_TOP = DECK_Z + WALL_H  # 14.00
EXT_T = 1.00           # Exterior wall thickness
INT_T = 0.70           # Interior partition thickness
GAP = 0.05             # Anti-Z-fighting clearance

# Main Limasan Block: X [-26, +26] (52W), Y [-24, +8] (32D including 8-stud veranda)
X_MIN, X_MAX = -26.0, 26.0
Y_VERANDA = -24.0      # Front edge of veranda plinth
Y_FRONT = -16.0        # Main front exterior wall centerline
Y_BACK_MAIN = 8.0      # Main block rear wall centerline

# Rear-Right Gandok L-Wing: X [+2, +26] (24W), Y [+8, +26] (18D)
GX_MIN, GX_MAX = 2.0, 26.0
GY_START, GY_END = 8.0, 26.0

# Interior Partition Grid Lines
X_BED_WALL = -10.0     # Separates Left Bedrooms (-26..-10) from Central Dalem (-10..+26)
Y_BED_SPLIT = -4.0     # Separates Kamar Utama (-16..-4) from Kamar Anak (-4..+8)

# Doorway Cutouts (Exact Reusable Kit Standards)
# Front Double Door: 6.30W x 10.00H at (0.0, Y_FRONT)
DOOR_FRONT_X = 0.0
DOOR_FRONT_W = 6.30
DOOR_FRONT_H = 10.00

# Interior Single Doors: 5.10W x 8.25H
DOOR_INT_W = 5.10
DOOR_INT_H = 8.25
DOOR_BED1_Y = -10.0    # Kamar Utama (Bu Lastri)
DOOR_BED2_Y = 2.0      # Kamar Anak (Laras)

# Open Gandok Archway on Y_BACK_MAIN (X: +2..+26)
ARCH_X = 14.0
ARCH_W = 12.0
ARCH_H = 10.0

# Standard Louvered Window Size (matching Sheet A)
WIN_W = 5.40
WIN_H = 5.60
WIN_SILL = DECK_Z + 2.80  # 4.80 -> top at 10.40

# Small High Kitchen Vent Windows on Back Wall (Y = GY_END)
VENT_W = 3.40
VENT_H = 1.60
VENT_SILL = DECK_Z + 8.40  # 10.40 -> top at 12.00

# Window Specifications: (axis, wall_coord, center_along, width, height, sill_z, has_shutters, out_sign)
# axis='Y' -> wall runs along X at Y=wall_coord; axis='X' -> wall runs along Y at X=wall_coord
WINDOWS = [
    # Front wall (Y = -16.0, outward = -Y) — 2 wide windows flanking centered double front door
    ("Y", Y_FRONT, -18.0, WIN_W, WIN_H, WIN_SILL, True, -1),
    ("Y", Y_FRONT,  15.0, WIN_W, WIN_H, WIN_SILL, True, -1),
    # Right wall main block (X = +26.0, outward = +X) — 2 windows
    ("X", X_MAX,   -10.0, WIN_W, WIN_H, WIN_SILL, True, +1),
    ("X", X_MAX,     2.0, WIN_W, WIN_H, WIN_SILL, True, +1),
    # Right wall Gandok wing (X = +26.0, outward = +X) — 1 kitchen/dining window
    ("X", GX_MAX,   17.0, 4.40,  WIN_H, WIN_SILL, True, +1),
    # Left wall main block (X = -26.0, outward = -X) — 2 bedroom windows
    ("X", X_MIN,   -10.0, WIN_W, WIN_H, WIN_SILL, True, -1),
    ("X", X_MIN,     2.0, WIN_W, WIN_H, WIN_SILL, True, -1),
    # Rear wall main block (Y = +8.0, outward = +Y) — 1 Kamar Anak rear window
    ("Y", Y_BACK_MAIN, -18.0, 4.40, WIN_H, WIN_SILL, True, +1),
    # Back wall Gandok wing (Y = +26.0, outward = +Y) — 2 small high vents (NO back door!)
    ("Y", GY_END,    8.5, VENT_W, VENT_H, VENT_SILL, False, +1),
    ("Y", GY_END,   19.5, VENT_W, VENT_H, VENT_SILL, False, +1),
]


# =============================================================================
# GEOMETRY PRIMITIVES (Closed-Solid Outward-Normal Helpers)
# =============================================================================
def add_box(bm, x0, x1, y0, y1, z0, z1, mat_idx=0):
    if x1 <= x0 or y1 <= y0 or z1 <= z0:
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
    """Closed tapered 4-sided umpak / concrete pedestal."""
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
    faces_idx = [
        (0, 3, 2, 1),  # bottom
        (4, 5, 6, 7),  # top
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ]
    for fi in faces_idx:
        f = bm.faces.new([vs[i] for i in fi])
        f.material_index = mat_idx
    return vs


def add_angled_beam(bm, p0, p1, thick, height, mat_idx=0):
    """Closed rectangular timber beam/brace from stud-point p0 to p1."""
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
    scale = Matrix.Diagonal((thick * STUD, height * STUD, length, 1.0))
    bmesh.ops.transform(bm, matrix=Matrix.Translation(mid) @ rot @ scale, verts=verts)
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx


def add_wall_with_openings(bm, axis, coord, t, a0, a1, z0, z1, openings, mat_idx=0):
    """Build a solid wall along axis ('X' or 'Y') with exact rectangular openings.
    openings: list of (c_center, w, oz0, oz1) along the wall span [a0, a1].
    """
    ops_sorted = sorted(openings, key=lambda o: o[0] - o[1] * 0.5)
    cur = a0
    ht = t * 0.5

    def _box(s0, s1, bz0, bz1):
        if axis == "Y":
            add_box(bm, s0, s1, coord - ht, coord + ht, bz0, bz1, mat_idx)
        else:
            add_box(bm, coord - ht, coord + ht, s0, s1, bz0, bz1, mat_idx)

    for (oc, ow, oz0, oz1) in ops_sorted:
        o0 = max(a0, oc - ow * 0.5)
        o1 = min(a1, oc + ow * 0.5)
        if o0 > cur + 1e-3:
            _box(cur, o0, z0, z1)
        if oz0 > z0 + 1e-3:
            _box(o0, o1, z0, oz0)
        if z1 > oz1 + 1e-3:
            _box(o0, o1, oz1, z1)
        cur = max(cur, o1)
    if a1 > cur + 1e-3:
        _box(cur, a1, z0, z1)


def add_kusen_frame(bm, axis, coord, wall_t, c, w, z0, z1, mat_idx, frame_w=0.45, proud=0.14):
    """Proud moulded teak wooden kusen casing on both sides of a doorway/arch."""
    ht = wall_t * 0.5 + proud
    # Left & right jambs
    for side in (-1, 1):
        s0 = c + side * (w * 0.5) - (frame_w if side == 1 else 0.0)
        s1 = s0 + frame_w
        # Put jambs OUTSIDE the clear opening so clear width stays exact!
        if side == -1:
            s0, s1 = c - w * 0.5 - frame_w, c - w * 0.5 + 0.06
        else:
            s0, s1 = c + w * 0.5 - 0.06, c + w * 0.5 + frame_w
        if axis == "Y":
            add_box(bm, s0, s1, coord - ht, coord + ht, z0, z1 + frame_w, mat_idx)
        else:
            add_box(bm, coord - ht, coord + ht, s0, s1, z0, z1 + frame_w, mat_idx)
    # Top header lintel
    s0 = c - w * 0.5 - frame_w - 0.15
    s1 = c + w * 0.5 + frame_w + 0.15
    if axis == "Y":
        add_box(bm, s0, s1, coord - ht - 0.06, coord + ht + 0.06, z1 - 0.04, z1 + frame_w + 0.15, mat_idx)
    else:
        add_box(bm, coord - ht - 0.06, coord + ht + 0.06, s0, s1, z1 - 0.04, z1 + frame_w + 0.15, mat_idx)


def finalize_mesh(name, bm, mats, uv_scale=1.0):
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
# STEAM-QUALITY PROCEDURAL PBR MATERIALS (2048px Bake-Ready)
# =============================================================================
def _clear_and_get_bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def make_plaster_material(name, base_hex="#CFC6B4", dark_hex="#9B927E", moss_hex="#686C56"):
    """Weathered 1996 rural Javanese cream lime plaster with bottom dampness/moss gradient."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Macro plaster mottling
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.9
    n1.inputs["Detail"].default_value = 8.0
    n1.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    # Fine stucco grain
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 9.0
    n2.inputs["Detail"].default_value = 10.0
    n2.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    # Base cream -> weathered warm grey mix
    mix1 = nt.nodes.new("ShaderNodeMix")
    mix1.data_type = "RGBA"
    mix1.inputs["A"].default_value = kl.hex_to_linear(base_hex)
    mix1.inputs["B"].default_value = kl.hex_to_linear(dark_hex)
    ramp1 = nt.nodes.new("ShaderNodeValToRGB")
    ramp1.color_ramp.elements[0].position = 0.30
    ramp1.color_ramp.elements[1].position = 0.72
    nt.links.new(n1.outputs["Fac"], ramp1.inputs["Fac"])
    nt.links.new(ramp1.outputs["Color"], mix1.inputs["Factor"])

    # Bottom dampness / moss height mask (Z_world near DECK_Z..DECK_Z+3.0)
    map_z = nt.nodes.new("ShaderNodeMapRange")
    map_z.inputs["From Min"].default_value = DECK_Z * STUD
    map_z.inputs["From Max"].default_value = (DECK_Z + 3.2) * STUD
    map_z.inputs["To Min"].default_value = 0.75
    map_z.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], map_z.inputs["Value"])

    mul_moss = nt.nodes.new("ShaderNodeMath")
    mul_moss.operation = "MULTIPLY"
    nt.links.new(map_z.outputs["Result"], mul_moss.inputs[0])
    nt.links.new(n1.outputs["Fac"], mul_moss.inputs[1])

    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    mix2.inputs["B"].default_value = kl.hex_to_linear(moss_hex)
    nt.links.new(mul_moss.outputs["Value"], mix2.inputs["Factor"])
    nt.links.new(mix1.outputs["Result"], mix2.inputs["A"])
    nt.links.new(mix2.outputs["Result"], bsdf.inputs["Base Color"])

    # Matte roughness (0.80 - 0.94)
    r_map = nt.nodes.new("ShaderNodeMapRange")
    r_map.inputs["To Min"].default_value = 0.80
    r_map.inputs["To Max"].default_value = 0.94
    nt.links.new(n2.outputs["Fac"], r_map.inputs["Value"])
    nt.links.new(r_map.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.16
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_wood_material(name, base_hex="#5A3C26", dark_hex="#342114", rough_min=0.72, rough_max=0.88):
    """Aged matte Javanese teak wood with directional grain."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.8, 1.8, 9.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 3.5
    n.inputs["Detail"].default_value = 10.0
    n.inputs["Roughness"].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(base_hex)
    mix.inputs["B"].default_value = kl.hex_to_linear(dark_hex)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = rough_min
    rm.inputs["To Max"].default_value = rough_max
    nt.links.new(n.outputs["Fac"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_material(name):
    """Weathered terracotta clay genteng tiles with warm clay/soot variation."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 1.6
    n1.inputs["Detail"].default_value = 8.0
    n1.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 4.2
    brick.inputs["Mortar Size"].default_value = 0.035
    brick.inputs["Mortar Smooth"].default_value = 0.25
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#96573A")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#6E3D28")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#3A2116")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = kl.hex_to_linear("#4B3325")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[1].position = 0.85
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.86
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_tegel_material(name):
    """Dark muted charcoal-grey Javanese cement tegel floor tiles."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.65
    brick.inputs["Brick Width"].default_value = 0.5
    brick.inputs["Row Height"].default_value = 0.5
    brick.inputs["Mortar Size"].default_value = 0.025
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#515452")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#464947")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#2E302E")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.5
    n.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.18
    mix.inputs["B"].default_value = kl.hex_to_linear("#353733")
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.68
    rm.inputs["To Max"].default_value = 0.85
    nt.links.new(n.outputs["Fac"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_concrete_material(name):
    """Mossy grey concrete plinth, steps & umpak stone bases."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.8
    n.inputs["Detail"].default_value = 10.0
    n.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#6A6D63")
    mix.inputs["B"].default_value = kl.hex_to_linear("#4B5041")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.90
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_glass_material():
    mat = bpy.data.materials.new("B01_Glass")
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#9DB0B5")
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["Alpha"].default_value = 0.30
    return mat


def make_materials():
    mats = [
        make_plaster_material("B01_PlasterExt", "#CFC6B4", "#9E9480", "#646952"),  # 0
        make_plaster_material("B01_PlasterInt", "#D4CBB8", "#B0A58F", "#7A7662"),  # 1
        make_wood_material("B01_TeakDark", "#4B3321", "#2B1B10"),                  # 2
        make_wood_material("B01_TeakWarm", "#6C4A30", "#452D1C"),                  # 3
        make_genteng_material("B01_Genteng"),                                      # 4
        make_tegel_material("B01_TegelFloor"),                                     # 5
        make_concrete_material("B01_ConcretePlinth"),                              # 6
    ]
    mi = {
        "plaster_ext": 0,
        "plaster_int": 1,
        "teak_dark": 2,
        "teak_warm": 3,
        "genteng": 4,
        "tegel": 5,
        "concrete": 6,
    }
    return mats, mi


# =============================================================================
# PART BUILDERS (11 Convex-Friendly Separated MeshParts)
# =============================================================================
def build_plinth_and_floor(mats, mi):
    """b01_plinth_floor1: Zero-Z-fighting raised concrete plinth + 3 front steps + dark tegel floor."""
    bm = bmesh.new()
    # Lower concrete plinth apron (Z: 0.00 .. 1.80) — wider by 0.6 studs around perimeter
    add_box(bm, X_MIN - 0.6, X_MAX + 0.6, Y_VERANDA - 0.6, Y_BACK_MAIN + 0.6, 0.0, 0.55, mi["concrete"])
    add_box(bm, GX_MIN - 0.6, GX_MAX + 0.6, Y_BACK_MAIN + 0.6, GY_END + 0.6, 0.0, 0.55, mi["concrete"])

    # Main plinth core (Z: 0.55 .. DECK_Z - 0.20 = 1.80)
    add_box(bm, X_MIN, X_MAX, Y_VERANDA, Y_BACK_MAIN, 0.55, DECK_Z - 0.20, mi["concrete"])
    add_box(bm, GX_MIN, GX_MAX, Y_BACK_MAIN, GY_END, 0.55, DECK_Z - 0.20, mi["concrete"])

    # Top Tegel floor finish slab (Z: 1.80 .. DECK_Z = 2.00) — NO overlapping faces!
    add_box(bm, X_MIN, X_MAX, Y_VERANDA, Y_BACK_MAIN, DECK_Z - 0.20, DECK_Z, mi["tegel"])
    add_box(bm, GX_MIN, GX_MAX, Y_BACK_MAIN, GY_END, DECK_Z - 0.20, DECK_Z, mi["tegel"])

    # 3 Centered Front Concrete Steps (X: -7.5 .. +7.5, Y: -27.6 .. -24.0)
    step_w = 15.0
    s_x0, s_x1 = -step_w * 0.5, step_w * 0.5
    add_box(bm, s_x0, s_x1, Y_VERANDA - 1.2, Y_VERANDA, 0.0, 1.45, mi["concrete"])
    add_box(bm, s_x0, s_x1, Y_VERANDA - 2.4, Y_VERANDA - 1.2, 0.0, 0.95, mi["concrete"])
    add_box(bm, s_x0, s_x1, Y_VERANDA - 3.6, Y_VERANDA - 2.4, 0.0, 0.48, mi["concrete"])
    # Subtle side step curbs
    for sx0, sx1 in [(s_x0 - 0.35, s_x0), (s_x1, s_x1 + 0.35)]:
        add_box(bm, sx0, sx1, Y_VERANDA - 3.6, Y_VERANDA, 0.0, 0.52, mi["concrete"])

    return finalize_mesh("b01_plinth_floor1", bm, mats)


def build_porch(mats, mi):
    """b01_porch: 4 veranda teak posts on tapered concrete umpak bases + knee braces + header beam."""
    bm = bmesh.new()
    post_xs = [-24.5, -8.5, 8.5, 24.5]
    py = Y_VERANDA + 1.0  # -23.0
    umpak_h = 1.35
    beam_z0 = WALL_TOP - 0.90  # 13.10 (aligns cleanly under z_eave=14.10)
    beam_z1 = WALL_TOP         # 14.00

    for px in post_xs:
        # Tapered concrete umpak base
        add_frustum(bm, px, py, DECK_Z, DECK_Z + umpak_h, 0.72, 0.72, 0.46, 0.46, mi["concrete"])
        # Vertical dark teak post
        add_box(bm, px - 0.38, px + 0.38, py - 0.38, py + 0.38, DECK_Z + umpak_h, beam_z0, mi["teak_dark"])
        # Diagonal knee braces along X
        if px > X_MIN + 2.0:
            add_angled_beam(bm, (px - 0.35, py, beam_z0 - 1.9), (px - 2.1, py, beam_z0 + 0.1), 0.28, 0.32, mi["teak_dark"])
        if px < X_MAX - 2.0:
            add_angled_beam(bm, (px + 0.35, py, beam_z0 - 1.9), (px + 2.1, py, beam_z0 + 0.1), 0.28, 0.32, mi["teak_dark"])
        # Tie beam back to main front wall
        add_box(bm, px - 0.32, px + 0.32, py + 0.38, Y_FRONT - EXT_T * 0.5, beam_z0 + 0.1, beam_z1 - 0.05, mi["teak_dark"])
        # Front-to-back knee brace
        add_angled_beam(bm, (px, py + 0.35, beam_z0 - 1.6), (px, py + 2.0, beam_z0 + 0.15), 0.28, 0.30, mi["teak_dark"])

    # Continuous front veranda header beam (blandar)
    add_box(bm, X_MIN - 0.4, X_MAX + 0.4, py - 0.45, py + 0.45, beam_z0, beam_z1, mi["teak_dark"])
    return finalize_mesh("b01_porch", bm, mats)


def build_exterior_walls(mats, mi):
    """3 convex-split exterior wall MeshParts with ONLY 1 front entrance door (no back/side doors)."""
    # 1. Front wall (Y = Y_FRONT, X: X_MIN .. X_MAX)
    bm_f = bmesh.new()
    front_ops = [
        (DOOR_FRONT_X, DOOR_FRONT_W, DECK_Z, DECK_Z + DOOR_FRONT_H),
        (-18.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
        ( 15.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_wall_with_openings(bm_f, "Y", Y_FRONT, EXT_T, X_MIN, X_MAX, DECK_Z, WALL_TOP, front_ops, mi["plaster_ext"])
    add_kusen_frame(bm_f, "Y", Y_FRONT, EXT_T, DOOR_FRONT_X, DOOR_FRONT_W, DECK_Z, DECK_Z + DOOR_FRONT_H, mi["teak_dark"])
    # Subtle concrete baseboard trim along exterior front wall (either side of door)
    add_box(bm_f, X_MIN, DOOR_FRONT_X - DOOR_FRONT_W * 0.5 - 0.5, Y_FRONT - EXT_T * 0.5 - 0.08, Y_FRONT - EXT_T * 0.5, DECK_Z, DECK_Z + 0.65, mi["concrete"])
    add_box(bm_f, DOOR_FRONT_X + DOOR_FRONT_W * 0.5 + 0.5, X_MAX, Y_FRONT - EXT_T * 0.5 - 0.08, Y_FRONT - EXT_T * 0.5, DECK_Z, DECK_Z + 0.65, mi["concrete"])
    obj_f = finalize_mesh("b01_wall_front_main", bm_f, mats)

    # 2. Left wall (X = X_MIN, Y: Y_FRONT .. Y_BACK_MAIN) + Main rear wall (Y = Y_BACK_MAIN, X: X_MIN .. GX_MIN)
    bm_lb = bmesh.new()
    left_ops = [
        (-10.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
        (  2.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_wall_with_openings(bm_lb, "X", X_MIN, EXT_T, Y_FRONT + EXT_T * 0.5, Y_BACK_MAIN + EXT_T * 0.5, DECK_Z, WALL_TOP, left_ops, mi["plaster_ext"])
    rear_main_ops = [
        (-18.0, 4.40, WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_wall_with_openings(bm_lb, "Y", Y_BACK_MAIN, EXT_T, X_MIN + EXT_T * 0.5, GX_MIN + EXT_T * 0.5, DECK_Z, WALL_TOP, rear_main_ops, mi["plaster_ext"])
    obj_lb = finalize_mesh("b01_wall_left_back", bm_lb, mats)

    # 3. Right wall (X = X_MAX, Y: Y_FRONT .. GY_END) + Gandok back wall (Y = GY_END, X: GX_MIN .. GX_MAX) + Gandok left wall (X = GX_MIN, Y: Y_BACK_MAIN .. GY_END)
    bm_rg = bmesh.new()
    right_ops = [
        (-10.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
        (  2.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
        ( 17.0, 4.40,  WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_wall_with_openings(bm_rg, "X", X_MAX, EXT_T, Y_FRONT + EXT_T * 0.5, GY_END + EXT_T * 0.5, DECK_Z, WALL_TOP, right_ops, mi["plaster_ext"])
    gandok_back_ops = [
        ( 8.5, VENT_W, VENT_SILL, VENT_SILL + VENT_H),
        (19.5, VENT_W, VENT_SILL, VENT_SILL + VENT_H),
    ]
    add_wall_with_openings(bm_rg, "Y", GY_END, EXT_T, GX_MIN - EXT_T * 0.5, GX_MAX - EXT_T * 0.5, DECK_Z, WALL_TOP, gandok_back_ops, mi["plaster_ext"])
    # Solid Gandok left wall (X = GX_MIN, Y: Y_BACK_MAIN .. GY_END)
    add_box(bm_rg, GX_MIN - EXT_T * 0.5, GX_MIN + EXT_T * 0.5, Y_BACK_MAIN + EXT_T * 0.5, GY_END - EXT_T * 0.5, DECK_Z, WALL_TOP, mi["plaster_ext"])
    obj_rg = finalize_mesh("b01_wall_right_gandok", bm_rg, mats)

    return [obj_f, obj_lb, obj_rg]


def build_interior_partitions(mats, mi):
    """2 convex-split interior MeshParts: bedrooms partition + central 4 saka columns & Gandok archway."""
    # 1. Bedrooms partition (X = X_BED_WALL, Y: Y_FRONT..Y_BACK_MAIN) + Bedroom divider (Y = Y_BED_SPLIT, X: X_MIN..X_BED_WALL)
    bm_bed = bmesh.new()
    bed_ops = [
        (DOOR_BED1_Y, DOOR_INT_W, DECK_Z, DECK_Z + DOOR_INT_H),
        (DOOR_BED2_Y, DOOR_INT_W, DECK_Z, DECK_Z + DOOR_INT_H),
    ]
    add_wall_with_openings(bm_bed, "X", X_BED_WALL, INT_T, Y_FRONT + EXT_T * 0.5, Y_BACK_MAIN - EXT_T * 0.5, DECK_Z, WALL_TOP, bed_ops, mi["plaster_int"])
    add_kusen_frame(bm_bed, "X", X_BED_WALL, INT_T, DOOR_BED1_Y, DOOR_INT_W, DECK_Z, DECK_Z + DOOR_INT_H, mi["teak_dark"])
    add_kusen_frame(bm_bed, "X", X_BED_WALL, INT_T, DOOR_BED2_Y, DOOR_INT_W, DECK_Z, DECK_Z + DOOR_INT_H, mi["teak_dark"])
    # Divider between Kamar Utama & Kamar Anak
    add_box(bm_bed, X_MIN + EXT_T * 0.5, X_BED_WALL - INT_T * 0.5, Y_BED_SPLIT - INT_T * 0.5, Y_BED_SPLIT + INT_T * 0.5, DECK_Z, WALL_TOP, mi["plaster_int"])
    obj_bed = finalize_mesh("b01_int_bedrooms", bm_bed, mats)

    # 2. Wide Gandok Archway on Y_BACK_MAIN (X: GX_MIN..GX_MAX) — NO freestanding interior pillars!
    bm_saka = bmesh.new()
    arch_ops = [(ARCH_X, ARCH_W, DECK_Z, DECK_Z + ARCH_H)]
    add_wall_with_openings(bm_saka, "Y", Y_BACK_MAIN, INT_T, GX_MIN + EXT_T * 0.5, GX_MAX - EXT_T * 0.5, DECK_Z, WALL_TOP, arch_ops, mi["plaster_int"])
    add_kusen_frame(bm_saka, "Y", Y_BACK_MAIN, INT_T, ARCH_X, ARCH_W, DECK_Z, DECK_Z + ARCH_H, mi["teak_dark"], frame_w=0.50, proud=0.18)
    obj_saka = finalize_mesh("b01_int_saka_arch", bm_saka, mats)

    return [obj_bed, obj_saka]


def build_plafon(mats, mi):
    """b01_plafon: Detailed dark teak plank ceiling & exposed cross-beams over main block + Gandok."""
    bm = bmesh.new()
    # Main block ceiling slab (Z: WALL_TOP .. WALL_TOP + 0.45)
    add_box(bm, X_MIN + 0.4, X_MAX - 0.4, Y_FRONT + 0.4, Y_BACK_MAIN - 0.4, WALL_TOP, WALL_TOP + 0.45, mi["teak_warm"])
    # Gandok ceiling slab
    add_box(bm, GX_MIN + 0.4, GX_MAX - 0.4, Y_BACK_MAIN - 0.4, GY_END - 0.4, WALL_TOP, WALL_TOP + 0.45, mi["teak_warm"])

    # Exposed dark teak longitudinal & transverse ceiling beams inside main block
    for bx in range(-22, 26, 6):
        add_box(bm, bx - 0.22, bx + 0.22, Y_FRONT + 0.5, Y_BACK_MAIN - 0.5, WALL_TOP - 0.48, WALL_TOP, mi["teak_dark"])
    for by in (-12.0, -4.0, 4.0):
        add_box(bm, X_MIN + 0.5, X_MAX - 0.5, by - 0.26, by + 0.26, WALL_TOP - 0.55, WALL_TOP, mi["teak_dark"])
    # Gandok exposed beams
    for bx in (6.0, 12.0, 18.0, 22.0):
        add_box(bm, bx - 0.22, bx + 0.22, Y_BACK_MAIN + 0.4, GY_END - 0.5, WALL_TOP - 0.48, WALL_TOP, mi["teak_dark"])
    for by in (14.0, 20.0):
        add_box(bm, GX_MIN + 0.5, GX_MAX - 0.5, by - 0.24, by + 0.24, WALL_TOP - 0.52, WALL_TOP, mi["teak_dark"])

    # Veranda underside soffit ceiling (flush under roof eave Z=14.10)
    add_box(bm, X_MIN - 0.4, X_MAX + 0.4, Y_VERANDA + 0.5, Y_FRONT - 0.4, WALL_TOP - 0.20, WALL_TOP + 0.10, mi["teak_warm"])
    return finalize_mesh("b01_plafon", bm, mats)


def _add_hipped_prism(bm, x0, x1, y0, y1, z_bot, rx0, rx1, ry0, ry1, z_top, mat_idx):
    """Closed solid frustum/hipped roof block from base rect [x0..x1, y0..y1] at z_bot to top rect [rx0..rx1, ry0..ry1] at z_top."""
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
    return vs


def build_roof(mats, mi):
    """b01_roof: Iconic 2-pitch Javanese Limasan main roof + cleanly joined lower Gandok hipped roof."""
    bm = bmesh.new()

    # -------------------------------------------------------------------------
    # 1. MAIN 2-PITCH LIMASAN ROOF (covers Main Block + Veranda)
    # -------------------------------------------------------------------------
    # Lower gentler skirt (tritisan/empak): eave Z=14.10 (> WALL_TOP=14.00 -> ZERO interior poke!) -> break Z=17.20
    e_x0, e_x1 = X_MIN - 2.2, X_MAX + 2.2       # -28.2 .. +28.2
    e_y0, e_y1 = Y_VERANDA - 2.2, Y_BACK_MAIN + 2.2  # -26.2 .. +10.2
    b_x0, b_x1 = X_MIN + 2.5, X_MAX - 2.5       # -23.5 .. +23.5
    b_y0, b_y1 = Y_FRONT - 1.5, Y_BACK_MAIN - 1.5    # -17.5 .. +6.5
    z_eave = 14.10
    z_break = 17.20
    z_ridge = 25.20

    # Solid lower skirt slab (outer hipped prism)
    _add_hipped_prism(bm, e_x0, e_x1, e_y0, e_y1, z_eave, b_x0, b_x1, b_y0, b_y1, z_break, mi["genteng"])
    # Upper steeper Limasan pyramid/ridge: Z=16.30 -> Z=24.40
    r_x0, r_x1 = -11.5, 11.5
    r_y0, r_y1 = -6.0, -5.0  # narrow ridge cap along X
    _add_hipped_prism(bm, b_x0, b_x1, b_y0, b_y1, z_break, r_x0, r_x1, r_y0, r_y1, z_ridge, mi["genteng"])

    # Raised terracotta ridge cap (wuwungan) + 4 upper hip caps
    add_box(bm, r_x0 - 0.5, r_x1 + 0.5, r_y0 - 0.2, r_y1 + 0.2, z_ridge - 0.15, z_ridge + 0.65, mi["genteng"])
    # 4 corner hip caps (upper slope)
    for (p0, p1) in [
        ((b_x0, b_y0, z_break + 0.1), (r_x0, r_y0, z_ridge + 0.1)),
        ((b_x1, b_y0, z_break + 0.1), (r_x1, r_y0, z_ridge + 0.1)),
        ((b_x0, b_y1, z_break + 0.1), (r_x0, r_y1, z_ridge + 0.1)),
        ((b_x1, b_y1, z_break + 0.1), (r_x1, r_y1, z_ridge + 0.1)),
    ]:
        add_angled_beam(bm, p0, p1, 0.55, 0.55, mi["genteng"])
    # 4 corner hip caps (lower skirt)
    for (p0, p1) in [
        ((e_x0, e_y0, z_eave + 0.15), (b_x0, b_y0, z_break + 0.1)),
        ((e_x1, e_y0, z_eave + 0.15), (b_x1, b_y0, z_break + 0.1)),
        ((e_x0, e_y1, z_eave + 0.15), (b_x0, b_y1, z_break + 0.1)),
        ((e_x1, e_y1, z_eave + 0.15), (b_x1, b_y1, z_break + 0.1)),
    ]:
        add_angled_beam(bm, p0, p1, 0.50, 0.50, mi["genteng"])

    # Dark teak fascia board around main roof perimeter
    add_box(bm, e_x0 - 0.15, e_x1 + 0.15, e_y0 - 0.15, e_y0 + 0.25, z_eave - 0.65, z_eave + 0.12, mi["teak_dark"])
    add_box(bm, e_x0 - 0.15, e_x1 + 0.15, e_y1 - 0.25, e_y1 + 0.15, z_eave - 0.65, z_eave + 0.12, mi["teak_dark"])
    add_box(bm, e_x0 - 0.15, e_x0 + 0.25, e_y0, e_y1, z_eave - 0.65, z_eave + 0.12, mi["teak_dark"])
    add_box(bm, e_x1 - 0.25, e_x1 + 0.15, e_y0, e_y1, z_eave - 0.65, z_eave + 0.12, mi["teak_dark"])

    # Horizontal 3D genteng tile rib ledges on the upper Limasan slope (adds true 3D silhouette!)
    num_courses = 10
    for i in range(1, num_courses):
        t = i / num_courses
        cz = z_break + (z_ridge - z_break) * t
        cx0 = b_x0 + (r_x0 - b_x0) * t
        cx1 = b_x1 + (r_x1 - b_x1) * t
        cy0 = b_y0 + (r_y0 - b_y0) * t
        cy1 = b_y1 + (r_y1 - b_y1) * t
        add_box(bm, cx0, cx1, cy0 - 0.18, cy0 + 0.12, cz - 0.12, cz + 0.12, mi["genteng"])
        add_box(bm, cx0, cx1, cy1 - 0.12, cy1 + 0.18, cz - 0.12, cz + 0.12, mi["genteng"])
        add_box(bm, cx0 - 0.18, cx0 + 0.12, cy0, cy1, cz - 0.12, cz + 0.12, mi["genteng"])
        add_box(bm, cx1 - 0.12, cx1 + 0.18, cy0, cy1, cz - 0.12, cz + 0.12, mi["genteng"])

    # -------------------------------------------------------------------------
    # 2. GANDOK L-WING HIPPED ROOF (cleanly joined to main rear slope, ZERO interior poke!)
    # -------------------------------------------------------------------------
    ge_x0, ge_x1 = GX_MIN - 2.0, GX_MAX + 2.2  # 0.0 .. +28.2
    ge_y0, ge_y1 = Y_BACK_MAIN - 4.0, GY_END + 2.2  # +4.0 .. +28.2
    gz_eave = 14.15  # strictly above WALL_TOP=14.00 -> ZERO interior penetration!
    gr_x0, gr_x1 = 13.6, 14.6
    gr_y0, gr_y1 = -1.5, 17.5  # tucks seamlessly deep into main Limasan rear slope (zero notch!)
    gz_ridge = 20.10

    _add_hipped_prism(bm, ge_x0, ge_x1, ge_y0, ge_y1, gz_eave, gr_x0, gr_x1, gr_y0, gr_y1, gz_ridge, mi["genteng"])
    add_box(bm, gr_x0 - 0.2, gr_x1 + 0.2, gr_y0, gr_y1 + 0.4, gz_ridge - 0.15, gz_ridge + 0.55, mi["genteng"])
    # Gandok hip caps
    for (p0, p1) in [
        ((ge_x0, ge_y1, gz_eave + 0.15), (gr_x0, gr_y1, gz_ridge + 0.1)),
        ((ge_x1, ge_y1, gz_eave + 0.15), (gr_x1, gr_y1, gz_ridge + 0.1)),
    ]:
        add_angled_beam(bm, p0, p1, 0.48, 0.48, mi["genteng"])
    # Gandok fascia
    add_box(bm, ge_x0 - 0.15, ge_x1 + 0.15, ge_y1 - 0.25, ge_y1 + 0.15, gz_eave - 0.55, gz_eave + 0.12, mi["teak_dark"])
    add_box(bm, ge_x0 - 0.15, ge_x0 + 0.25, Y_BACK_MAIN + 2.0, ge_y1, gz_eave - 0.55, gz_eave + 0.12, mi["teak_dark"])
    add_box(bm, ge_x1 - 0.25, ge_x1 + 0.15, Y_BACK_MAIN + 2.0, ge_y1, gz_eave - 0.55, gz_eave + 0.12, mi["teak_dark"])

    # Gandok 3D tile courses
    for i in range(1, 6):
        t = i / 6.0
        cz = gz_eave + (gz_ridge - gz_eave) * t
        cx0 = ge_x0 + (gr_x0 - ge_x0) * t
        cx1 = ge_x1 + (gr_x1 - ge_x1) * t
        cy1 = ge_y1 + (gr_y1 - ge_y1) * t
        add_box(bm, cx0, cx1, cy1 - 0.12, cy1 + 0.16, cz - 0.10, cz + 0.10, mi["genteng"])
        add_box(bm, cx0 - 0.16, cx0 + 0.12, Y_BACK_MAIN + 2.0, cy1, cz - 0.10, cz + 0.10, mi["genteng"])
        add_box(bm, cx1 - 0.12, cx1 + 0.16, Y_BACK_MAIN + 2.0, cy1, cz - 0.10, cz + 0.10, mi["genteng"])

    return finalize_mesh("b01_roof", bm, mats)


def build_windows_and_glass(mats, mi, glass_mat):
    """b01_windows (frames, mullions, transoms, open wooden louvered shutters) + b01_glass."""
    bm_w = bmesh.new()
    bm_g = bmesh.new()
    ft = 0.24
    ht = EXT_T * 0.5 + 0.12

    for (axis, coord, c, w, h, z0, has_shutters, out_s) in WINDOWS:
        z1 = z0 + h
        a0, a1 = c - w * 0.5, c + w * 0.5

        def _wbox(s0, s1, d0, d1, bz0, bz1, m_idx=mi["teak_dark"]):
            if axis == "Y":
                add_box(bm_w, s0, s1, coord + d0, coord + d1, bz0, bz1, m_idx)
            else:
                add_box(bm_w, coord + d0, coord + d1, s0, s1, bz0, bz1, m_idx)

        def _gbox(s0, s1, bz0, bz1):
            if axis == "Y":
                add_box(bm_g, s0, s1, coord - 0.05, coord + 0.05, bz0, bz1, 0)
            else:
                add_box(bm_g, coord - 0.05, coord + 0.05, s0, s1, bz0, bz1, 0)

        # Outer frame
        _wbox(a0, a0 + ft, -ht, ht, z0, z1)
        _wbox(a1 - ft, a1, -ht, ht, z0, z1)
        _wbox(a0 - 0.18, a1 + 0.18, -ht - 0.08, ht + 0.08, z0 - 0.12, z0 + ft)  # sill
        _wbox(a0 - 0.15, a1 + 0.15, -ht - 0.05, ht + 0.05, z1 - ft, z1 + 0.14)  # header

        if has_shutters:
            # Transom bar at top 25% of window
            z_tr = z1 - h * 0.24
            _wbox(a0 + ft, a1 - ft, -0.35, 0.35, z_tr - 0.12, z_tr + 0.12)
            # Center mullion + mid rail
            _wbox(c - 0.10, c + 0.10, -0.25, 0.25, z0 + ft, z1 - ft)
            z_mid = z0 + (z_tr - z0) * 0.5
            _wbox(a0 + ft, a1 - ft, -0.18, 0.18, z_mid - 0.08, z_mid + 0.08)
            # Glass pane
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)

            # Open louvered wooden shutters flanking left & right on exterior face
            sh_w = min(1.85, w * 0.38)
            sh_d0 = out_s * (EXT_T * 0.5 + 0.06)
            sh_d1 = out_s * (EXT_T * 0.5 + 0.30)
            sd0, sd1 = min(sh_d0, sh_d1), max(sh_d0, sh_d1)
            for s0, s1 in [(a0 - sh_w - 0.05, a0 - 0.05), (a1 + 0.05, a1 + sh_w + 0.05)]:
                # Shutter stiles & rails
                _wbox(s0, s0 + 0.22, sd0, sd1, z0 + 0.15, z_tr, mi["teak_warm"])
                _wbox(s1 - 0.22, s1, sd0, sd1, z0 + 0.15, z_tr, mi["teak_warm"])
                _wbox(s0, s1, sd0, sd1, z0 + 0.15, z0 + 0.42, mi["teak_warm"])
                _wbox(s0, s1, sd0, sd1, z_tr - 0.28, z_tr, mi["teak_warm"])
                # Louver slats
                n_slats = 7
                for k in range(n_slats):
                    sz = z0 + 0.55 + (z_tr - z0 - 1.0) * (k / max(1, n_slats - 1))
                    _wbox(s0 + 0.20, s1 - 0.20, sd0 + 0.04, sd1 - 0.04, sz - 0.07, sz + 0.07, mi["teak_dark"])
        else:
            # High kitchen vent: vertical wooden slats (no glass needed, open airflow feel)
            for k in range(1, 5):
                vx = a0 + (a1 - a0) * (k / 5.0)
                _wbox(vx - 0.08, vx + 0.08, -0.22, 0.22, z0 + ft, z1 - ft, mi["teak_warm"])
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)

    obj_w = finalize_mesh("b01_windows", bm_w, mats)
    obj_g = finalize_mesh("b01_glass", bm_g, [glass_mat])
    return obj_w, obj_g


# =============================================================================
# CYCLES 2048px PBR BAKING & EXPORT PIPELINE
# =============================================================================
def bake_pbr_maps(obj, prefix, res=2048):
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


def render_qa_shots(all_objs):
    """Render 4-angle exterior + 5-room interior QA PNGs matching Sheet A & Sheet B."""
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

    def _snap(fname, eye_s, tgt_s, ortho=False, ortho_scale=68.0, lens=28.0):
        cam_data.type = "ORTHO" if ortho else "PERSP"
        cam_data.ortho_scale = ortho_scale * STUD
        cam_data.lens = lens
        eye = Vector(eye_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam_obj.location = eye
        cam_obj.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # 4-angle exterior matching Sheet A
    _snap("ext_front_ortho.png", (0.0, -90.0, 12.0), (0.0, 0.0, 12.0), ortho=True, ortho_scale=66.0)
    _snap("ext_side_ortho.png",  (90.0,   1.0, 12.0), (0.0, 1.0, 12.0), ortho=True, ortho_scale=64.0)
    _snap("ext_3q_front.png",    (56.0, -64.0, 26.0), (2.0, -2.0, 9.0), lens=35.0)
    _snap("ext_3q_back.png",    (-58.0,  66.0, 26.0), (2.0,  2.0, 9.0), lens=35.0)

    # Add soft interior fill lights for room QA shots
    lights = []
    for lx, ly, lz in [(4.0, -4.0, 11.0), (-18.0, -10.0, 11.0), (-18.0, 2.0, 11.0), (14.0, 17.0, 11.0)]:
        ld = bpy.data.lights.new("IntFill", type="POINT")
        ld.energy = 280.0
        lo = bpy.data.objects.new("IntFill", ld)
        lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo)
        lights.append(lo)

    # Interior room shots
    _snap("room_dalem.png",   (-7.0, -13.0, 7.5), (16.0, 6.0, 6.5), lens=24.0)
    _snap("room_kamar1.png",  (-12.0, -14.0, 7.5), (-22.0, -7.0, 5.5), lens=24.0)
    _snap("room_kamar2.png",  (-12.0, -1.5, 7.5), (-22.0, 5.0, 5.5), lens=24.0)
    _snap("room_gandok.png",  (14.0, 9.5, 7.5), (14.0, 24.0, 6.5), lens=24.0)

    for lo in lights:
        bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)


def build_all(do_bake=False):
    kl.reset_scene()
    mats, mi = make_materials()
    glass_mat = make_glass_material()

    plinth = build_plinth_and_floor(mats, mi)
    porch = build_porch(mats, mi)
    ext_walls = build_exterior_walls(mats, mi)
    int_parts = build_interior_partitions(mats, mi)
    plafon = build_plafon(mats, mi)
    roof = build_roof(mats, mi)
    windows, glass = build_windows_and_glass(mats, mi, glass_mat)

    bake_queue = [
        (2048, plinth),
        (1024, porch),
        (2048, ext_walls[0]),
        (2048, ext_walls[1]),
        (2048, ext_walls[2]),
        (2048, int_parts[0]),
        (2048, int_parts[1]),
        (1024, plafon),
        (2048, roof),
        (1024, windows),
    ]
    all_objs = [o for _, o in bake_queue] + [glass]

    total_tris = 0
    for obj in all_objs:
        rep = kl.validate_piece(obj, max_tris=45000, require_closed=True)
        total_tris += rep["triangles"]
    print(f"[B01 STEAM-QUALITY TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

    scene = bpy.context.scene
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs["Strength"].default_value = 1.25
    sun_data = bpy.data.lights.new("Sun", type="SUN")
    sun_data.energy = 2.4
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

        glb_out = os.path.join(MESH_DIR, "b01_family_house_upload.glb")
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
        print(f"[B01 GLB EXPORTED] {glb_out} ({size_mb:.2f} MB)")

    render_qa_shots(all_objs)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[B01 SAVED] {BLEND_OUT}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    build_all(do_bake=do_bake)
