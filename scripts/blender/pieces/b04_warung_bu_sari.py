r"""Desa Jagad Liya (1996) — B04 Warung Bu Sari (Steam-Quality Unique Village Warung Kopi & Kelontong)
1-Story Semi-Permanent Javanese Brick-Plaster & Vintage Sage-Green Timber Warung — 2048px Cycles PBR

Completely distinct architecture from Map 1's rustic shack (Warung Mbah Ningsih):
  - Footprint: 36W x 30D studs (X: -18..+18, Y: -15..+15, height ~22.8 studs).
  - Raised river-stone/concrete plinth + warm vintage tegel floor (DECK_Z = 2.0).
  - L-shaped covered customer veranda (front + east village-square side) on chamfered teak posts,
    carved river-stone umpak bases, diagonal knee braces (skoor), built-in eating counter ledge,
    and heavy veranda teak benches.
  - Exposed damp red-brick dado + cream aged lime plaster lower walls + faded vintage Javanese
    sage-green vertical timber upper shopfront + propped-up hinged wooden awning shutters
    (jendela bukaan warung) on BOTH front and east serving bays!
  - Classic slanted-front clear-glass Etalase Warung (2 interior display shelves) ready for
    high-detail 1996 Indonesian food & drink props (prop_warung_makanan_1996).
  - Enterable Ruang Warung & Kasir (built-in 3-tier rak sembako wall shelves) + wide open archway
    into Dapur Belakang (rear kitchen with exact 5.10W x 8.25H Door_Back cutout for SQ-02 / Act 2A).
  - Exact reusable door kit cutouts (NO doors baked inside GLB!):
      * Front Shop Door: 5.10W x 8.25H at (X=+6.8, Y=-7.0)
      * Back Service Door (SQ-02): 5.10W x 8.25H at (X=+6.5, Y=+14.0)
  - Convex-split MeshParts for 100% accurate Roblox PreciseConvexDecomposition hitboxes:
      b04_plinth_floor, b04_veranda, b04_wall_front, b04_wall_back, b04_wall_left, b04_wall_right,
      b04_int_partitions, b04_etalase, b04_plafon, b04_roof, b04_windows, b04_glass

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/b04_warung_bu_sari.py -- --bake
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
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "b04_warung_bu_sari")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "b04_warung_bu_sari")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "b04_warung_bu_sari_master.blend")

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (Roblox Studs; 1 stud = 0.28 m; +Z up; Front = -Y)
# =============================================================================
DECK_Z = 2.00          # Veranda & interior floor height
WALL_H = 11.60         # Interior clear ceiling height
WALL_TOP = DECK_Z + WALL_H  # 13.60
DADO_BRICK_Z = 3.50    # Exposed red brick base band
PLASTER_TOP_Z = 5.30   # Cream lime plaster wall top (counter sill level!)
LATTICE_Z = 11.80      # Top ventilation band transition
EXT_T = 0.90
INT_T = 0.70

# Main Enclosed Building Footprint: X [-15.0, +12.0] (27W), Y [-7.0, +14.0] (21D)
X_MIN, X_MAX = -15.0, 12.0
Y_FRONT, Y_BACK = -7.0, 14.0

# L-Shaped Covered Customer Veranda:
# Front porch: X [-15.2, +18.2], Y [-15.0, -7.0]
# East side porch: X [+12.0, +18.2], Y [-7.0, +7.5]
Y_VER_FRONT = -15.0
X_VER_EAST = 18.2
Y_VER_EAST_END = 7.5

# Interior Shop / Kitchen Split
Y_KITCHEN_SPLIT = 4.5  # Front Warung (-7..+4.5 = 11.5D), Rear Dapur (+4.5..+14.0 = 9.5D)

# Standardized Doorway Cutouts (Exact Door_Wood_Plank_1996 / Door_Single_Panel_1996: 5.10W x 8.25H)
DOOR_W = 5.10
DOOR_H = 8.25
DOOR_FRONT_X = 6.8     # Front shop door on Y = -7.0 (X: 4.25..9.35)
DOOR_BACK_X = 6.5      # Rear kitchen door on Y = +14.0 (X: 3.95..9.05) — SQ-02 / Act 2A!

# Interior Kitchen Archway on Y = +4.5
ARCH_X = 5.5
ARCH_W = 7.6
ARCH_H = 9.2

# Serving Bays (Open cutouts with propped-up hinged shutters!)
# Front Serving Bay (Etalase sits right here!): Y = -7.0, X [-11.4, +1.4] (12.8W), Z [5.30, 10.60]
SERVE_F_X0, SERVE_F_X1 = -11.4, 1.4
SERVE_F_Z0, SERVE_F_Z1 = PLASTER_TOP_Z, 10.60

# East Side Serving Window (faces East Veranda Eating Counter): X = +12.0, Y [-3.8, +2.6] (6.4W), Z [5.30, 10.20]
SERVE_E_Y0, SERVE_E_Y1 = -3.8, 2.6
SERVE_E_Z0, SERVE_E_Z1 = PLASTER_TOP_Z, 10.20

# Standard Windows & High Kitchen Vents: (axis, coord, center, width, height, z_sill, has_bars, out_sign)
WINDOWS = [
    # West wall (X = -15.0, outward = -1): 1 shop window + 1 kitchen high smoke vent
    ("X", X_MIN, -1.5, 4.60, 4.40, 5.60, True, -1),
    ("X", X_MIN,  9.2, 4.40, 2.20, 9.20, False, -1),
    # East wall rear kitchen high vent (X = +12.0, outward = +1)
    ("X", X_MAX, 10.0, 4.20, 2.20, 9.20, False, +1),
    # Back wall (Y = +14.0, outward = +1): kitchen window left of back door + high vent
    ("Y", Y_BACK, -7.8, 4.80, 3.80, 6.20, True, +1),
]


# =============================================================================
# GEOMETRY PRIMITIVES (Closed Solids, Zero Z-Fighting)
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
    bmesh.ops.transform(
        bm,
        matrix=Matrix.Translation(mid) @ rot @ Matrix.Diagonal((thick * STUD, height * STUD, length, 1.0)),
        verts=verts,
    )
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx


def add_sloped_slab_y(bm, x0, x1, y0, z0, y1, z1, thick, mat_idx):
    """Roof slope varying along Y."""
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


def add_sloped_slab_x(bm, y0, y1, x0, z0, x1, z1, thick, mat_idx):
    """Roof slope varying along X (for east veranda lean-to skirt)."""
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


def add_warung_banded_wall(bm, axis, coord, t, a0, a1, openings, mi):
    """Brick dado (2.0..3.5) -> Cream aged plaster (3.5..5.3) -> Vintage sage-green timber planks (5.3..13.6)."""
    ops_sorted = sorted(openings, key=lambda o: o[0] - o[1] * 0.5)
    ht = t * 0.5

    def _emit(s0, s1, za, zb, m_idx):
        if zb <= za + 1e-3 or s1 <= s0 + 1e-3:
            return
        if axis == "Y":
            add_box(bm, s0, s1, coord - ht, coord + ht, za, zb, m_idx)
        else:
            add_box(bm, coord - ht, coord + ht, s0, s1, za, zb, m_idx)

    def _seg(s0, s1, bz0, bz1):
        bands = [
            (DECK_Z, DADO_BRICK_Z, mi["brick"]),
            (DADO_BRICK_Z, PLASTER_TOP_Z, mi["plaster"]),
            (PLASTER_TOP_Z, WALL_TOP, mi["sage_wood"]),
        ]
        for ba, bb, m_idx in bands:
            lo = max(bz0, ba)
            hi = min(bz1, bb)
            if hi > lo + 1e-3:
                _emit(s0, s1, lo, hi, m_idx)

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


def add_kusen_frame(bm, axis, coord, wall_t, c, w, z0, z1, mat_idx, frame_w=0.42, proud=0.14):
    ht = wall_t * 0.5 + proud
    for side in (-1, 1):
        if side == -1:
            s0, s1 = c - w * 0.5 - frame_w, c - w * 0.5 + 0.04
        else:
            s0, s1 = c + w * 0.5 - 0.04, c + w * 0.5 + frame_w
        if axis == "Y":
            add_box(bm, s0, s1, coord - ht, coord + ht, z0, z1 + frame_w, mat_idx)
        else:
            add_box(bm, coord - ht, coord + ht, s0, s1, z0, z1 + frame_w, mat_idx)
    s0 = c - w * 0.5 - frame_w - 0.14
    s1 = c + w * 0.5 + frame_w + 0.14
    if axis == "Y":
        add_box(bm, s0, s1, coord - ht - 0.05, coord + ht + 0.05, z1 - 0.03, z1 + frame_w + 0.14, mat_idx)
    else:
        add_box(bm, coord - ht - 0.05, coord + ht + 0.05, s0, s1, z1 - 0.03, z1 + frame_w + 0.14, mat_idx)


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


def finalize_mesh(name, bm, mats):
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
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.025)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


# =============================================================================
# STEAM-QUALITY PROCEDURAL PBR MATERIALS (1996 Central Java Warung Palette)
# =============================================================================
def _clear_and_get_bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def _wire_ao_mul(nt, color_out, dist_m=0.45, strength=0.38):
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


def make_vintage_sage_planks(name):
    """Iconic 1996 faded Javanese warung sage-green painted vertical planks with wood wear."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"; wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 4.2
    wave.inputs["Distortion"].default_value = 0.8
    nt.links.new(comb.outputs["Vector"], wave.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 3.2; n.inputs["Detail"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    # Faded sage green painted timber (#58705F -> #3D4E42) with warm wood wear patches
    mix_g = nt.nodes.new("ShaderNodeMix"); mix_g.data_type = "RGBA"
    mix_g.inputs["A"].default_value = kl.hex_to_linear("#5B7462")
    mix_g.inputs["B"].default_value = kl.hex_to_linear("#3C4E42")
    nt.links.new(n.outputs["Fac"], mix_g.inputs["Factor"])

    n_peel = nt.nodes.new("ShaderNodeTexNoise")
    n_peel.inputs["Scale"].default_value = 5.5; n_peel.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_peel.inputs["Vector"])
    r_peel = nt.nodes.new("ShaderNodeValToRGB")
    r_peel.color_ramp.elements[0].position = 0.68; r_peel.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_peel.color_ramp.elements[1].position = 0.78; r_peel.color_ramp.elements[1].color = (0.45, 0.45, 0.45, 1.0)
    nt.links.new(n_peel.outputs["Fac"], r_peel.inputs["Fac"])

    mix_w = nt.nodes.new("ShaderNodeMix"); mix_w.data_type = "RGBA"
    mix_w.inputs["B"].default_value = kl.hex_to_linear("#5B4A38")
    nt.links.new(r_peel.outputs["Color"], mix_w.inputs["Factor"])
    nt.links.new(mix_g.outputs["Result"], mix_w.inputs["A"])

    plank_seam = nt.nodes.new("ShaderNodeValToRGB")
    plank_seam.color_ramp.elements[0].position = 0.0; plank_seam.color_ramp.elements[0].color = (0.35, 0.35, 0.35, 1.0)
    plank_seam.color_ramp.elements[1].position = 0.13; plank_seam.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(wave.outputs["Fac"], plank_seam.inputs["Fac"])

    mul_seam = nt.nodes.new("ShaderNodeMix"); mul_seam.data_type = "RGBA"; mul_seam.blend_type = "MULTIPLY"
    mul_seam.inputs["Factor"].default_value = 0.55
    nt.links.new(mix_w.outputs["Result"], mul_seam.inputs["A"])
    nt.links.new(plank_seam.outputs["Color"], mul_seam.inputs["B"])

    ao_col = _wire_ao_mul(nt, mul_seam.outputs["Result"], 0.42, 0.35)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.018
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_teak_wood(name, hi="#4A3525", lo="#2B1D14"):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 8.0; n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(hi)
    mix.inputs["B"].default_value = kl.hex_to_linear(lo)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.35, 0.32)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.82
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25; bump.inputs["Distance"].default_value = 0.012
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_aged_plaster(name, hi="#DDD2BC", lo="#B4A68D"):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.8; n.inputs["Detail"].default_value = 10.0; n.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(hi)
    mix.inputs["B"].default_value = kl.hex_to_linear(lo)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.50, 0.42)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_weathered_brick(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0]); nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 3.2
    brick.inputs["Mortar Size"].default_value = 0.035
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#8D4A34")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#6F3827")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#6B6458")
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    ao_col = _wire_ao_mul(nt, brick.outputs["Color"], 0.40, 0.38)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.48; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_tegel_floor(name):
    """Calm warm muted terracotta-ochre vintage tegel floor (low contrast, non-distracting)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.65
    brick.inputs["Brick Width"].default_value = 0.5
    brick.inputs["Row Height"].default_value = 0.5
    brick.inputs["Mortar Size"].default_value = 0.015
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#9E8D74")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#8F7E66")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#6A5E4D")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])

    ao_col = _wire_ao_mul(nt, brick.outputs["Color"], 0.55, 0.35)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.84
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18; bump.inputs["Distance"].default_value = 0.01
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_mossy_stone(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 4.5; n.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#6F6C64")
    mix.inputs["B"].default_value = kl.hex_to_linear("#4B5142")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.45, 0.40)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.93
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45; bump.inputs["Distance"].default_value = 0.025
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_roof(name):
    """Aged Javanese terracotta clay roof tiles with soot/moss variation."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 4.0
    brick.inputs["Mortar Size"].default_value = 0.025
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#9C4D2E")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#76371F")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#3D2418")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.0; n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["B"].default_value = kl.hex_to_linear("#4E3C2A")
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    r_m = nt.nodes.new("ShaderNodeValToRGB")
    r_m.color_ramp.elements[0].position = 0.55; r_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_m.color_ramp.elements[1].position = 0.80; r_m.color_ramp.elements[1].color = (0.55, 0.55, 0.55, 1.0)
    nt.links.new(n.outputs["Fac"], r_m.inputs["Fac"])
    nt.links.new(r_m.outputs["Color"], mix.inputs["Factor"])

    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.45, 0.35)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_gedek_bamboo(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 18.0
    chk.inputs["Color1"].default_value = kl.hex_to_linear("#8D7350")
    chk.inputs["Color2"].default_value = kl.hex_to_linear("#6B5437")
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
    ao_col = _wire_ao_mul(nt, chk.outputs["Color"], 0.35, 0.32)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(chk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_weathered_metal(name):
    """Aluminum/tin trim for classic warung glass etalase frame."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#9FA3A0")
    mix.inputs["B"].default_value = kl.hex_to_linear("#6F726E")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.52
    return mat


def make_glass_material():
    mat = bpy.data.materials.new("B04_ClearGlass")
    mat.use_nodes = True
    try:
        mat.surface_render_method = "BLENDED"
    except Exception:
        pass
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#D2DFDC")
        bsdf.inputs["Roughness"].default_value = 0.05
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Alpha"].default_value = 0.14
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.0
    return mat


def make_materials():
    names_funcs = [
        ("plaster",    lambda: make_aged_plaster("B04_Plaster")),
        ("brick",      lambda: make_weathered_brick("B04_Brick")),
        ("sage_wood",  lambda: make_vintage_sage_planks("B04_SageWood")),
        ("teak",       lambda: make_teak_wood("B04_DarkTeak")),
        ("warm_wood",  lambda: make_teak_wood("B04_WarmWood", "#7A5738", "#593E26")),
        ("tegel",      lambda: make_tegel_floor("B04_TegelFloor")),
        ("stone",      lambda: make_mossy_stone("B04_MossyStone")),
        ("genteng",    lambda: make_genteng_roof("B04_Genteng")),
        ("gedek",      lambda: make_gedek_bamboo("B04_Gedek")),
        ("metal",      lambda: make_weathered_metal("B04_MetalTrim")),
    ]
    mats = []
    mi = {}
    for idx, (key, fn) in enumerate(names_funcs):
        mats.append(fn())
        mi[key] = idx
    return mats, mi


# =============================================================================
# SEPARATED CONVEX-FRIENDLY ARCHITECTURAL MESHES
# =============================================================================
def build_plinth_floor(mats, mi):
    bm = bmesh.new()
    # Main building plinth base (X: -15.3..+12.3, Y: -7.0..+14.3, Z: 0..1.70)
    add_box(bm, X_MIN - 0.35, X_MAX + 0.35, Y_FRONT, Y_BACK + 0.35, 0.0, DECK_Z - 0.25, mi["stone"])
    # Interior warm tegel floor slab (X: -15.0..+12.0, Y: -7.0..+14.0, Z: 1.75..2.00)
    add_box(bm, X_MIN, X_MAX, Y_FRONT, Y_BACK, DECK_Z - 0.25, DECK_Z, mi["tegel"])

    # Front veranda plinth (X: -15.35..+18.4, Y: -15.2..-7.02, slightly inset in Y to avoid coplanar seam!)
    add_box(bm, X_MIN - 0.35, X_VER_EAST + 0.20, Y_VER_FRONT - 0.20, Y_FRONT - 0.02, 0.0, DECK_Z - 0.25, mi["stone"])
    add_box(bm, X_MIN - 0.25, X_VER_EAST + 0.12, Y_VER_FRONT - 0.10, Y_FRONT - 0.02, DECK_Z - 0.25, DECK_Z - 0.04, mi["tegel"])

    # East side veranda plinth (X: +12.37..+18.4, Y: -7.0..+7.7) — zero coplanar overlap with front veranda!
    add_box(bm, X_MAX + 0.37, X_VER_EAST + 0.20, Y_FRONT, Y_VER_EAST_END + 0.20, 0.0, DECK_Z - 0.25, mi["stone"])
    add_box(bm, X_MAX + 0.37, X_VER_EAST + 0.12, Y_FRONT, Y_VER_EAST_END + 0.12, DECK_Z - 0.25, DECK_Z - 0.04, mi["tegel"])

    # Front entry steps (wide welcoming front-right steps leading up to shop door + bench terrace)
    add_box(bm, 3.0, 11.2, Y_VER_FRONT - 1.35, Y_VER_FRONT - 0.22, 0.0, 1.30, mi["stone"])
    add_box(bm, 2.6, 11.6, Y_VER_FRONT - 2.45, Y_VER_FRONT - 1.37, 0.0, 0.65, mi["stone"])

    # Front-left wide step for customers approaching the counter bench
    add_box(bm, -11.5, -1.5, Y_VER_FRONT - 1.30, Y_VER_FRONT - 0.22, 0.0, 1.25, mi["stone"])
    add_box(bm, -11.9, -1.1, Y_VER_FRONT - 2.35, Y_VER_FRONT - 1.32, 0.0, 0.62, mi["stone"])

    # East veranda steps facing Village Square
    add_box(bm, X_VER_EAST + 0.22, X_VER_EAST + 1.35, -3.5, 3.5, 0.0, 1.28, mi["stone"])
    add_box(bm, X_VER_EAST + 1.37, X_VER_EAST + 2.45, -3.9, 3.9, 0.0, 0.64, mi["stone"])

    # Rear back-door concrete landing step (SQ-02 / Act 2A)
    add_box(bm, DOOR_BACK_X - 3.2, DOOR_BACK_X + 3.2, Y_BACK + 0.37, Y_BACK + 2.30, 0.0, 1.28, mi["stone"])
    add_box(bm, DOOR_BACK_X - 3.5, DOOR_BACK_X + 3.5, Y_BACK + 2.32, Y_BACK + 3.60, 0.0, 0.64, mi["stone"])

    return finalize_mesh("b04_plinth_floor", bm, mats)


def build_veranda(mats, mi):
    """Chamfered teak posts on carved umpak bases, diagonal knee braces, fascia signboard frame,
    built-in east eating ledge, and sturdy customer veranda benches."""
    bm = bmesh.new()

    # Roof soffit contact heights:
    # Front veranda eave beam at Y = -14.6, Z = 10.6..11.25
    # East veranda eave beam at X = +17.8, Z = 10.6..11.25
    beam_z0, beam_z1 = 10.60, 11.25

    front_posts_x = [-14.6, -5.8, 2.2, 11.4, 17.6]
    for px in front_posts_x:
        # Carved trapezoidal stone umpak base
        add_frustum(bm, px, Y_VER_FRONT + 0.55, DECK_Z - 0.04, DECK_Z + 1.05, 0.62, 0.62, 0.44, 0.44, mi["stone"])
        # Vertical dark teak post embedding cleanly into beam
        add_box(bm, px - 0.36, px + 0.36, Y_VER_FRONT + 0.19, Y_VER_FRONT + 0.91, DECK_Z + 1.05, beam_z1 + 0.35, mi["teak"])
        # Diagonal knee braces along X
        if px > -14.0:
            add_angled_beam(bm, (px - 0.25, Y_VER_FRONT + 0.55, beam_z0 - 1.55), (px - 1.75, Y_VER_FRONT + 0.55, beam_z0 + 0.08), 0.24, 0.28, mi["teak"])
        if px < 17.0:
            add_angled_beam(bm, (px + 0.25, Y_VER_FRONT + 0.55, beam_z0 - 1.55), (px + 1.75, Y_VER_FRONT + 0.55, beam_z0 + 0.08), 0.24, 0.28, mi["teak"])
        # Tie-beam back to main front wall (embedded cleanly)
        if px <= 12.0:
            add_box(bm, px - 0.26, px + 0.26, Y_VER_FRONT + 0.92, Y_FRONT - 0.35, beam_z0 + 0.10, beam_z1 - 0.05, mi["teak"])

    # Continuous front veranda lintel beam
    add_box(bm, -15.1, 18.1, Y_VER_FRONT + 0.14, Y_VER_FRONT + 0.96, beam_z0, beam_z1, mi["teak"])

    # East side veranda posts (X = +17.6, Y = -6.8, +0.2, +7.0)
    east_posts_y = [-6.8, 0.2, 7.0]
    for py in east_posts_y:
        add_frustum(bm, 17.6, py, DECK_Z - 0.04, DECK_Z + 1.05, 0.62, 0.62, 0.44, 0.44, mi["stone"])
        add_box(bm, 17.24, 17.96, py - 0.36, py + 0.36, DECK_Z + 1.05, beam_z1 + 0.35, mi["teak"])
        add_box(bm, X_MAX + 0.35, 17.22, py - 0.26, py + 0.26, beam_z0 + 0.10, beam_z1 - 0.05, mi["teak"])
        if py > -6.0:
            add_angled_beam(bm, (17.6, py - 0.25, beam_z0 - 1.55), (17.6, py - 1.65, beam_z0 + 0.08), 0.24, 0.28, mi["teak"])
        if py < 6.5:
            add_angled_beam(bm, (17.6, py + 0.25, beam_z0 - 1.55), (17.6, py + 1.65, beam_z0 + 0.08), 0.24, 0.28, mi["teak"])

    # Continuous east veranda lintel beam (starts at Y_VER_FRONT + 0.98 so zero overlap with front lintel!)
    add_box(bm, 17.18, 18.02, Y_VER_FRONT + 0.98, Y_VER_EAST_END + 0.10, beam_z0, beam_z1, mi["teak"])

    # Blank 3D wooden signboard backing frame hanging cleanly BELOW front veranda lintel beam (zero roof poke!)
    # Clear headroom = 8.90 - 2.00 = 6.90 studs above veranda deck (R15 = 5.5 studs!)
    add_box(bm, -11.4, 1.4, Y_VER_FRONT + 0.16, Y_VER_FRONT + 0.44, 8.90, 10.62, mi["teak"])
    add_box(bm, -11.0, 1.0, Y_VER_FRONT + 0.06, Y_VER_FRONT + 0.16, 9.12, 10.42, mi["warm_wood"])

    # Built-in Front Customer Eating Counter Ledge below Etalase (X: -11.6..+1.6, Y: -8.9..-7.48, Z: 4.95..5.28)
    add_box(bm, SERVE_F_X0 - 0.3, SERVE_F_X1 + 0.3, Y_FRONT - 1.95, Y_FRONT - 0.46, 4.92, 5.26, mi["warm_wood"])
    for bx in (-10.8, -6.4, -2.0, 1.0):
        add_angled_beam(bm, (bx, Y_FRONT - 0.55, 3.65), (bx, Y_FRONT - 1.75, 4.92), 0.24, 0.28, mi["teak"])

    # Built-in East Side Veranda Eating Counter Ledge (X: +12.46..+14.15, Y: -4.1..+2.9, Z: 4.92..5.26)
    add_box(bm, X_MAX + 0.46, X_MAX + 2.15, SERVE_E_Y0 - 0.3, SERVE_E_Y1 + 0.3, 4.92, 5.26, mi["warm_wood"])
    for by in (-3.4, -0.6, 2.2):
        add_angled_beam(bm, (X_MAX + 0.55, by, 3.65), (X_MAX + 1.95, by, 4.92), 0.24, 0.28, mi["teak"])

    # Heavy Craft Javanese Teak Veranda Benches (2 front benches + 1 east side bench)
    def add_bench(x0, x1, y0, y1, axis="X"):
        z_seat0, z_seat1 = DECK_Z + 1.52, DECK_Z + 1.76
        # Slatted twin plank bench top (slight 0.08 gap between planks!)
        if axis == "X":
            ym = (y0 + y1) * 0.5
            add_box(bm, x0, x1, y0, ym - 0.04, z_seat0, z_seat1, mi["warm_wood"])
            add_box(bm, x0, x1, ym + 0.04, y1, z_seat0, z_seat1, mi["warm_wood"])
            for lx in (x0 + 0.85, x1 - 0.85):
                add_box(bm, lx - 0.18, lx + 0.18, y0 + 0.14, y0 + 0.46, DECK_Z - 0.04, z_seat0, mi["teak"])
                add_box(bm, lx - 0.18, lx + 0.18, y1 - 0.46, y1 - 0.14, DECK_Z - 0.04, z_seat0, mi["teak"])
                add_box(bm, lx - 0.16, lx + 0.16, y0 + 0.46, y1 - 0.46, DECK_Z + 0.55, DECK_Z + 0.80, mi["teak"])
            add_box(bm, x0 + 1.03, x1 - 1.03, ym - 0.14, ym + 0.14, DECK_Z + 0.58, DECK_Z + 0.82, mi["teak"])
        else:
            xm = (x0 + x1) * 0.5
            add_box(bm, x0, xm - 0.04, y0, y1, z_seat0, z_seat1, mi["warm_wood"])
            add_box(bm, xm + 0.04, x1, y0, y1, z_seat0, z_seat1, mi["warm_wood"])
            for ly in (y0 + 0.85, y1 - 0.85):
                add_box(bm, x0 + 0.14, x0 + 0.46, ly - 0.18, ly + 0.18, DECK_Z - 0.04, z_seat0, mi["teak"])
                add_box(bm, x1 - 0.46, x1 - 0.14, ly - 0.18, ly + 0.18, DECK_Z - 0.04, z_seat0, mi["teak"])
                add_box(bm, x0 + 0.46, x1 - 0.46, ly - 0.16, ly + 0.16, DECK_Z + 0.55, DECK_Z + 0.80, mi["teak"])
            add_box(bm, xm - 0.14, xm + 0.14, y0 + 1.03, y1 - 1.03, DECK_Z + 0.58, DECK_Z + 0.82, mi["teak"])

    # Long front customer bench facing the front serving counter & etalase
    add_bench(-11.2, 0.8, Y_FRONT - 4.3, Y_FRONT - 2.6, "X")
    # East side porch customer bench facing the east serving window
    add_bench(X_MAX + 2.8, X_MAX + 4.5, -3.6, 2.6, "Y")

    # Rustic low bamboo-railing balustrade on the outer-left corner of front porch (adds distinctive character!)
    add_box(bm, -14.2, -12.0, Y_VER_FRONT + 0.42, Y_VER_FRONT + 0.68, DECK_Z + 2.75, DECK_Z + 3.05, mi["teak"])
    add_box(bm, -14.2, -12.0, Y_VER_FRONT + 0.46, Y_VER_FRONT + 0.64, DECK_Z + 0.55, DECK_Z + 0.80, mi["teak"])
    for rx in (-13.8, -13.1, -12.4):
        add_box(bm, rx - 0.12, rx + 0.12, Y_VER_FRONT + 0.46, Y_VER_FRONT + 0.64, DECK_Z + 0.80, DECK_Z + 2.75, mi["warm_wood"])

    return finalize_mesh("b04_veranda", bm, mats)


def build_exterior_walls(mats, mi):
    """4 separated pure-convex exterior walls with proud corner pilasters, sill belts,
    exact door cutouts, and propped-up hinged wooden warung shutters!"""
    # 1. Front Wall (Y = -7.0, X: -15.0..+12.0)
    bm_f = bmesh.new()
    f_ops = [
        ((SERVE_F_X0 + SERVE_F_X1) * 0.5, SERVE_F_X1 - SERVE_F_X0, SERVE_F_Z0, SERVE_F_Z1),
        (DOOR_FRONT_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H),
    ]
    add_warung_banded_wall(bm_f, "Y", Y_FRONT, EXT_T, X_MIN + 0.45, X_MAX - 0.45, f_ops, mi)
    # Moulded teak door kusen + serving bay frame
    add_kusen_frame(bm_f, "Y", Y_FRONT, EXT_T, DOOR_FRONT_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["teak"])
    add_kusen_frame(bm_f, "Y", Y_FRONT, EXT_T, (SERVE_F_X0 + SERVE_F_X1) * 0.5, SERVE_F_X1 - SERVE_F_X0, SERVE_F_Z0, SERVE_F_Z1, mi["teak"], frame_w=0.38, proud=0.14)
    # Proud horizontal timber sill belt at PLASTER_TOP_Z on solid sections
    add_box(bm_f, X_MIN - 0.55, SERVE_F_X0 - 0.40, Y_FRONT - EXT_T * 0.5 - 0.14, Y_FRONT - EXT_T * 0.5 - 0.01, PLASTER_TOP_Z - 0.22, PLASTER_TOP_Z + 0.14, mi["teak"])
    add_box(bm_f, SERVE_F_X1 + 0.40, DOOR_FRONT_X - DOOR_W * 0.5 - 0.44, Y_FRONT - EXT_T * 0.5 - 0.14, Y_FRONT - EXT_T * 0.5 - 0.01, PLASTER_TOP_Z - 0.22, PLASTER_TOP_Z + 0.14, mi["teak"])
    add_box(bm_f, DOOR_FRONT_X + DOOR_W * 0.5 + 0.44, X_MAX + 0.55, Y_FRONT - EXT_T * 0.5 - 0.14, Y_FRONT - EXT_T * 0.5 - 0.01, PLASTER_TOP_Z - 0.22, PLASTER_TOP_Z + 0.14, mi["teak"])
    # Upper teak transom ventilation bars above serving bay (Z: 11.4..12.8)
    for vx in range(-10, 2, 2):
        add_box(bm_f, vx - 0.12, vx + 0.12, Y_FRONT - EXT_T * 0.5 - 0.10, Y_FRONT - EXT_T * 0.5 - 0.02, 11.2, 12.8, mi["teak"])
    # Propped-up hinged wooden warung shutter awning over front serving bay!
    # Hinged at top header (Y = -7.55, Z = 10.65), swinging outward/up to (Y = -10.8, Z = 9.05) — stays high >= 8.8 studs (zero head bump!)
    shutter_y0, shutter_z0 = Y_FRONT - 0.62, SERVE_F_Z1 + 0.10
    shutter_y1, shutter_z1 = Y_FRONT - 3.65, SERVE_F_Z1 - 1.35
    add_sloped_slab_y(bm_f, SERVE_F_X0 - 0.20, SERVE_F_X1 + 0.20, shutter_y1, shutter_z1, shutter_y0, shutter_z0, 0.28, mi["sage_wood"])
    # Teak border rails around propped shutter
    add_angled_beam(bm_f, (SERVE_F_X0 - 0.12, shutter_y0, shutter_z0 - 0.12), (SERVE_F_X0 - 0.12, shutter_y1, shutter_z1 - 0.12), 0.30, 0.34, mi["teak"])
    add_angled_beam(bm_f, (SERVE_F_X1 + 0.12, shutter_y0, shutter_z0 - 0.12), (SERVE_F_X1 + 0.12, shutter_y1, shutter_z1 - 0.12), 0.30, 0.34, mi["teak"])
    add_box(bm_f, SERVE_F_X0 - 0.25, SERVE_F_X1 + 0.25, shutter_y1 - 0.14, shutter_y1 + 0.14, shutter_z1 - 0.32, shutter_z1 + 0.04, mi["teak"])
    # Diagonal wooden support props (penyangga bambu/kayu) holding up shutter from jambs!
    for sx in (SERVE_F_X0 + 0.40, SERVE_F_X1 - 0.40):
        add_angled_beam(bm_f, (sx, Y_FRONT - 0.56, 7.60), (sx, shutter_y1 + 0.45, shutter_z1 - 0.15), 0.18, 0.18, mi["warm_wood"])
    wall_front = finalize_mesh("b04_wall_front", bm_f, mats)

    # 2. Back Wall (Y = +14.0, X: -15.0..+12.0) — includes SQ-02 Door_Back cutout & kitchen window
    bm_b = bmesh.new()
    b_ops = [(DOOR_BACK_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H)]
    for (ax, coord, c, w, h, z0, _, _) in WINDOWS:
        if ax == "Y" and abs(coord - Y_BACK) < 0.1:
            b_ops.append((c, w, z0, z0 + h))
    add_warung_banded_wall(bm_b, "Y", Y_BACK, EXT_T, X_MIN + 0.45, X_MAX - 0.45, b_ops, mi)
    add_kusen_frame(bm_b, "Y", Y_BACK, EXT_T, DOOR_BACK_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H, mi["teak"])
    wall_back = finalize_mesh("b04_wall_back", bm_b, mats)

    # 3. Left (West) Wall (X = -15.0, Y: -7.0..+14.0) — includes corner pilasters
    bm_l = bmesh.new()
    l_ops = []
    for (ax, coord, c, w, h, z0, _, _) in WINDOWS:
        if ax == "X" and abs(coord - X_MIN) < 0.1:
            l_ops.append((c, w, z0, z0 + h))
    add_warung_banded_wall(bm_l, "X", X_MIN, EXT_T, Y_FRONT - 0.45, Y_BACK + 0.45, l_ops, mi)
    # Corner teak pilasters stepping proudly outside walls (zero Z-fighting!)
    for py in (Y_FRONT, Y_BACK):
        add_box(bm_l, X_MIN - 0.56, X_MIN + 0.56, py - 0.56, py + 0.56, DECK_Z, WALL_TOP + 0.10, mi["teak"])
    wall_left = finalize_mesh("b04_wall_left", bm_l, mats)

    # 4. Right (East) Wall (X = +12.0, Y: -7.0..+14.0) — East Serving Window + Propped Shutter + Kitchen Vent
    bm_r = bmesh.new()
    r_ops = [((SERVE_E_Y0 + SERVE_E_Y1) * 0.5, SERVE_E_Y1 - SERVE_E_Y0, SERVE_E_Z0, SERVE_E_Z1)]
    for (ax, coord, c, w, h, z0, _, _) in WINDOWS:
        if ax == "X" and abs(coord - X_MAX) < 0.1:
            r_ops.append((c, w, z0, z0 + h))
    add_warung_banded_wall(bm_r, "X", X_MAX, EXT_T, Y_FRONT - 0.45, Y_BACK + 0.45, r_ops, mi)
    add_kusen_frame(bm_r, "X", X_MAX, EXT_T, (SERVE_E_Y0 + SERVE_E_Y1) * 0.5, SERVE_E_Y1 - SERVE_E_Y0, SERVE_E_Z0, SERVE_E_Z1, mi["teak"], frame_w=0.36, proud=0.14)
    for py in (Y_FRONT, Y_BACK):
        add_box(bm_r, X_MAX - 0.56, X_MAX + 0.56, py - 0.56, py + 0.56, DECK_Z, WALL_TOP + 0.10, mi["teak"])
    # Propped-up wooden shutter over East Serving Window (hinged at X=+12.60, Z=10.25 -> out to X=+15.20, Z=8.95)
    ex0, ez0 = X_MAX + 0.60, SERVE_E_Z1 + 0.08
    ex1, ez1 = X_MAX + 3.15, SERVE_E_Z1 - 1.25
    add_sloped_slab_x(bm_r, SERVE_E_Y0 - 0.18, SERVE_E_Y1 + 0.18, ex0, ez0, ex1, ez1, 0.26, mi["sage_wood"])
    add_box(bm_r, ex1 - 0.14, ex1 + 0.14, SERVE_E_Y0 - 0.22, SERVE_E_Y1 + 0.22, ez1 - 0.30, ez1 + 0.04, mi["teak"])
    for sy in (SERVE_E_Y0 + 0.35, SERVE_E_Y1 - 0.35):
        add_angled_beam(bm_r, (X_MAX + 0.56, sy, 7.50), (ex1 - 0.35, sy, ez1 - 0.14), 0.18, 0.18, mi["warm_wood"])
    wall_right = finalize_mesh("b04_wall_right", bm_r, mats)

    return [wall_front, wall_back, wall_left, wall_right]


def build_interior_partitions(mats, mi):
    """Interior partition separating Ruang Warung (-7..+4.5) from Dapur Belakang (+4.5..+14.0)
    with wide framed open archway + built-in 3-tier Rak Sembako merchandise shelves on west wall."""
    bm = bmesh.new()
    ops = [(ARCH_X, ARCH_W, DECK_Z, DECK_Z + ARCH_H)]
    add_warung_banded_wall(bm, "Y", Y_KITCHEN_SPLIT, INT_T, X_MIN + 0.46, X_MAX - 0.46, ops, mi)
    add_kusen_frame(bm, "Y", Y_KITCHEN_SPLIT, INT_T, ARCH_X, ARCH_W, DECK_Z, DECK_Z + ARCH_H, mi["teak"], frame_w=0.38, proud=0.10)

    # Built-in 3-Tier Kelontong / Sembako Shelves mounted cleanly on SOLID interior partition wall
    # (Y = +4.5, X: -14.2..-1.2, facing -Y toward shopfront — keeps West window 100% unobstructed!)
    sy_back = Y_KITCHEN_SPLIT - INT_T * 0.5 - 0.02   # +4.13
    sy_front = sy_back - 1.85                       # +2.28
    for sz in (4.5, 6.8, 9.1):
        add_box(bm, -14.2, -1.2, sy_front, sy_back, sz, sz + 0.22, mi["warm_wood"])
        for bx in (-13.6, -9.8, -5.8, -1.8):
            add_angled_beam(bm, (bx, sy_back - 0.10, sz - 0.95), (bx, sy_front + 0.15, sz), 0.16, 0.20, mi["teak"])
    # Vertical shelf stiles
    for bx in (-14.15, -7.7, -1.25):
        add_box(bm, bx - 0.14, bx + 0.14, sy_back - 0.26, sy_back, DECK_Z, 10.3, mi["teak"])

    return finalize_mesh("b04_int_partitions", bm, mats)


def build_etalase(mats, mi, glass_mat):
    """Authentic 1996 Indonesian Slanted-Front Glass Warung Etalase (X: -11.2..+1.2, Y: -7.1..-4.1)
    with solid wooden counter base, aluminum/teak frame, 2 interior display shelves, and crystal-clear glass."""
    bm_e = bmesh.new()
    bm_g = bmesh.new()

    ex0, ex1 = SERVE_F_X0 + 0.22, SERVE_F_X1 - 0.22  # -11.18 .. +1.18 (12.36W!)
    ey_front = Y_FRONT - 0.42   # -7.42 (flush with front serving wall outer face)
    ey_back = Y_FRONT + 2.55    # -4.45 (extends inside warung for Bu Sari's counter!)
    z_cnt = PLASTER_TOP_Z       # 5.30 counter deck top
    z_top = 8.95                # Etalase glass showcase roof (leaves 1.65 clear serving pass-through above!)

    # 1. Interior solid wooden counter cabinet under etalase (sits inside wall: Y = -6.54..-4.45)
    add_box(bm_e, ex0, ex1, Y_FRONT + 0.46, ey_back, DECK_Z, z_cnt - 0.22, mi["warm_wood"])
    # Thick overhanging wooden serving countertop slab spanning from front wall to rear edge
    add_box(bm_e, ex0 - 0.15, ex1 + 0.15, ey_front - 0.08, ey_back + 0.18, z_cnt - 0.22, z_cnt + 0.04, mi["teak"])

    # 2. Slanted-front Etalase Display Case Frame (aluminum/metal trim + teak corners)
    # Front base at Y = -7.30, Z = 5.34 -> tilts slightly backward to top front at Y = -6.60, Z = 8.95!
    gf_y0, gf_y1 = ey_front + 0.14, ey_front + 0.85
    gb_y = ey_back - 0.22

    # Base frame rail
    add_box(bm_e, ex0, ex1, gf_y0 - 0.10, gf_y0 + 0.14, z_cnt + 0.04, z_cnt + 0.26, mi["metal"])
    # Top roof panel of etalase (solid timber + metal rim so jars/kaleng krupuk can sit ON TOP too!)
    add_box(bm_e, ex0 - 0.08, ex1 + 0.08, gf_y1 - 0.12, gb_y + 0.12, z_top - 0.20, z_top + 0.06, mi["teak"])
    add_box(bm_e, ex0 - 0.10, ex1 + 0.10, gf_y1 - 0.16, gf_y1 + 0.04, z_top - 0.22, z_top + 0.08, mi["metal"])

    # Slanted front stiles (left, center divider, right)
    for sx in (ex0 + 0.08, (ex0 + ex1) * 0.5, ex1 - 0.08):
        add_angled_beam(bm_e, (sx, gf_y0, z_cnt + 0.12), (sx, gf_y1, z_top - 0.08), 0.18, 0.20, mi["metal"])
    # Vertical rear corner posts (open back for serving food!)
    for sx in (ex0 + 0.08, (ex0 + ex1) * 0.5, ex1 - 0.08):
        add_box(bm_e, sx - 0.11, sx + 0.11, gb_y - 0.11, gb_y + 0.11, z_cnt + 0.04, z_top - 0.20, mi["metal"])

    # 2 Interior Display Shelves (Z = 5.42 lower tray deck + Z = 7.15 mid glass-case shelf!)
    add_box(bm_e, ex0 + 0.16, ex1 - 0.16, gf_y0 + 0.20, gb_y - 0.14, z_cnt + 0.06, z_cnt + 0.20, mi["warm_wood"])
    add_box(bm_e, ex0 + 0.18, ex1 - 0.18, (gf_y0 + gf_y1) * 0.5 + 0.14, gb_y - 0.14, 7.05, 7.22, mi["warm_wood"])
    # Shelf edge metal trims
    add_box(bm_e, ex0 + 0.18, ex1 - 0.18, (gf_y0 + gf_y1) * 0.5 + 0.04, (gf_y0 + gf_y1) * 0.5 + 0.16, 7.04, 7.24, mi["metal"])

    # Side horizontal tie bars
    for sx in (ex0 + 0.08, ex1 - 0.08):
        add_box(bm_e, sx - 0.09, sx + 0.09, gf_y0 + 0.10, gb_y, z_cnt + 0.04, z_cnt + 0.22, mi["metal"])
        add_box(bm_e, sx - 0.09, sx + 0.09, gf_y1, gb_y, z_top - 0.24, z_top - 0.06, mi["metal"])

    # 3. Slanted Front Clear Glass Panes + Side Glass Panes (closed solids in bm_g!)
    # Slanted front glass (split cleanly into left & right bays around center mullion)
    xm = (ex0 + ex1) * 0.5
    for gx0, gx1 in [(ex0 + 0.18, xm - 0.10), (xm + 0.10, ex1 - 0.18)]:
        add_sloped_slab_y(bm_g, gx0, gx1, gf_y0 + 0.03, z_cnt + 0.24, gf_y1 + 0.03, z_top - 0.20, 0.06, 0)
    # Left & right glass end panels
    for sx in (ex0 + 0.08, ex1 - 0.08):
        add_box(bm_g, sx - 0.03, sx + 0.03, gf_y1 + 0.06, gb_y - 0.12, z_cnt + 0.24, z_top - 0.22, 0)

    return finalize_mesh("b04_etalase", bm_e, mats), bm_g


def build_plafon(mats, mi):
    """Detailed interior plafon ceiling with recessed cream panels and dark teak grid battens."""
    bm = bmesh.new()
    # Recessed cream ceiling slab at WALL_TOP = 13.60
    add_box(bm, X_MIN + 0.42, X_MAX - 0.42, Y_FRONT + 0.42, Y_BACK - 0.42, WALL_TOP, WALL_TOP + 0.34, mi["plaster"])
    # Longitudinal & cross teak ceiling battens (lis plafon)
    for bx in (-10.5, -5.5, -0.5, 4.5, 9.5):
        add_box(bm, bx - 0.20, bx + 0.20, Y_FRONT + 0.45, Y_BACK - 0.45, WALL_TOP - 0.42, WALL_TOP, mi["teak"])
    for by in (-3.0, 1.0, 4.5, 9.2):
        add_box(bm, X_MIN + 0.45, X_MAX - 0.45, by - 0.24, by + 0.24, WALL_TOP - 0.48, WALL_TOP, mi["teak"])
    return finalize_mesh("b04_plafon", bm, mats)


def build_roof(mats, mi):
    """Two-tier Javanese Kampung/Limasan aged terracotta clay tile roof:
    - Main pitched gable roof over building (X: -17.4..+14.4, Y: -7.6..+16.6, ridge at Y=+3.8, Z=22.4)
    - Lower swept veranda skirt roof covering BOTH front porch (Y: -16.8..-7.2) AND east porch (X: +12.0..+20.0)!
    - 3D stepped genteng courses, chamfered kerpus ridge cap, exposed usuk rafter tails, woven gedek gables."""
    bm = bmesh.new()

    rx0, rx1 = X_MIN - 2.3, X_MAX + 2.3  # -17.3 .. +14.3
    y_peak = 3.8
    z_eave = WALL_TOP + 0.25             # 13.85 (safely above WALL_TOP=13.60 -> ZERO interior poke!)
    z_peak = 22.40

    # Main Front Slope (Y: -7.5 -> +3.8) & Main Back Slope (Y: +3.8 -> +16.4)
    add_sloped_slab_y(bm, rx0, rx1, Y_FRONT - 0.5, z_eave, y_peak, z_peak, 0.55, mi["genteng"])
    add_sloped_slab_y(bm, rx0, rx1, y_peak, z_peak, Y_BACK + 2.4, z_eave - 0.40, 0.55, mi["genteng"])

    # Mitered Front & East Veranda Skirt Roofs meeting cleanly on the exact 45-deg diagonal hip!
    # Corner inner point: (X_MAX, Y_FRONT) = (12.0, -7.0) at z_eave + 0.08
    # Corner outer eave:  (X_VER_EAST + 1.8, Y_VER_FRONT - 1.8) = (20.0, -16.8) at z_ver_eave
    z_ver_eave = 11.20
    z_ver_top = z_eave + 0.08
    vx_in, vy_in = X_MAX, Y_FRONT - 0.2
    vx_out, vy_out = X_VER_EAST + 1.8, Y_VER_FRONT - 1.8

    def add_quad_roof_prism(p0, p1, p2, p3, thick, mat_idx):
        """Closed-solid sloped roof plate from 4 top corner points (studs)."""
        bot = [bm.verts.new((p[0] * STUD, p[1] * STUD, (p[2] - thick) * STUD)) for p in (p0, p1, p2, p3)]
        top = [bm.verts.new((p[0] * STUD, p[1] * STUD, p[2] * STUD)) for p in (p0, p1, p2, p3)]
        for fi in [
            (bot[0], bot[3], bot[2], bot[1]),
            (top[0], top[1], top[2], top[3]),
            (bot[0], bot[1], top[1], top[0]),
            (bot[1], bot[2], top[2], top[1]),
            (bot[2], bot[3], top[3], top[2]),
            (bot[3], bot[0], top[0], top[3]),
        ]:
            f = bm.faces.new(fi)
            f.material_index = mat_idx

    # Front veranda trapezoidal slope (mitered at front-east diagonal hip!)
    add_quad_roof_prism(
        (rx0, vy_out, z_ver_eave),
        (vx_out, vy_out, z_ver_eave),
        (vx_in, vy_in, z_ver_top),
        (rx0, vy_in, z_ver_top),
        0.48, mi["genteng"],
    )
    # East veranda trapezoidal slope (mitered cleanly against the same diagonal hip!)
    add_quad_roof_prism(
        (vx_in, vy_in, z_ver_top),
        (vx_out, vy_out, z_ver_eave),
        (vx_out, Y_VER_EAST_END + 1.7, z_ver_eave),
        (vx_in, Y_VER_EAST_END + 1.7, z_ver_top),
        0.48, mi["genteng"],
    )
    # Diagonal Hip Kerpus Ridge Cap along the front-east veranda miter!
    add_angled_beam(bm, (vx_in, vy_in, z_ver_top + 0.14), (vx_out, vy_out, z_ver_eave + 0.14), 0.65, 0.42, mi["genteng"])

    # Heavy Chamfered Kerpus Ridge Cap along Y = y_peak
    add_box(bm, rx0 - 0.25, rx1 + 0.25, y_peak - 0.48, y_peak + 0.48, z_peak - 0.15, z_peak + 0.62, mi["genteng"])
    add_box(bm, rx0 - 0.35, rx1 + 0.35, y_peak - 0.26, y_peak + 0.26, z_peak + 0.52, z_peak + 0.78, mi["genteng"])

    # 3D Stepped Genteng Horizontal Tile Courses (respecting the front-east hip miter!)
    for i in range(1, 9):
        t = i / 9.0
        fy = (Y_FRONT - 0.5) + (y_peak - (Y_FRONT - 0.5)) * t
        fz = z_eave + (z_peak - z_eave) * t
        add_box(bm, rx0, rx1, fy - 0.15, fy + 0.15, fz - 0.08, fz + 0.16, mi["genteng"])
        by = y_peak + ((Y_BACK + 2.4) - y_peak) * t
        bz = z_peak + ((z_eave - 0.40) - z_peak) * t
        add_box(bm, rx0, rx1, by - 0.15, by + 0.15, bz - 0.08, bz + 0.16, mi["genteng"])
    for i in range(1, 6):
        t = i / 6.0
        vy = vy_out + (vy_in - vy_out) * t
        vz = z_ver_eave + (z_ver_top - z_ver_eave) * t
        vx_edge = vx_out + (vx_in - vx_out) * t
        add_box(bm, rx0, vx_edge, vy - 0.14, vy + 0.14, vz - 0.08, vz + 0.14, mi["genteng"])
    for i in range(1, 5):
        t = i / 5.0
        ex = vx_in + (vx_out - vx_in) * t
        ez = z_ver_top + (z_ver_eave - z_ver_top) * t
        vy_edge = vy_in + (vy_out - vy_in) * t
        add_box(bm, ex - 0.14, ex + 0.14, vy_edge, Y_VER_EAST_END + 1.7, ez - 0.08, ez + 0.14, mi["genteng"])

    # Exposed Usuk Rafter Tails under Front & Back Eaves (clamped strictly inside front hip miter!)
    for ux in range(-16, 12, 3):
        add_angled_beam(bm, (ux, Y_VER_FRONT - 1.65, z_ver_eave - 0.42), (ux, Y_FRONT - 0.4, z_eave - 0.35), 0.20, 0.28, mi["teak"])
    for ux in range(-16, 14, 3):
        add_angled_beam(bm, (ux, Y_BACK + 2.25, z_eave - 0.85), (ux, Y_BACK - 0.4, z_eave + 0.45), 0.20, 0.28, mi["teak"])

    # Dark Teak Fascia Boards (Lisplang) & Bargeboards
    add_box(bm, rx0 - 0.15, X_VER_EAST + 1.95, Y_VER_FRONT - 1.98, Y_VER_FRONT - 1.68, z_ver_eave - 0.72, z_ver_eave + 0.02, mi["teak"])
    add_box(bm, rx0 - 0.15, rx1 + 0.15, Y_BACK + 2.25, Y_BACK + 2.55, z_eave - 1.05, z_eave - 0.32, mi["teak"])
    add_box(bm, X_VER_EAST + 1.68, X_VER_EAST + 1.98, Y_VER_FRONT - 1.66, Y_VER_EAST_END + 1.85, z_ver_eave - 0.72, z_ver_eave + 0.02, mi["teak"])
    for gx in (rx0 + 0.15, rx1 - 0.15):
        add_angled_beam(bm, (gx, Y_FRONT - 0.5, z_eave - 0.15), (gx, y_peak, z_peak - 0.08), 0.34, 0.56, mi["teak"])
        add_angled_beam(bm, (gx, Y_BACK + 2.4, z_eave - 0.55), (gx, y_peak, z_peak - 0.08), 0.34, 0.56, mi["teak"])

    # Woven Bamboo Gedek Gable Triangles on West & East Ends + Center Timber King-Post Trim
    add_gable_prism(bm, X_MIN - EXT_T * 0.5, X_MIN + EXT_T * 0.5, Y_FRONT - 0.4, Y_BACK + 0.4, WALL_TOP - 0.05, y_peak, z_peak - 0.15, mi["gedek"])
    add_gable_prism(bm, X_MAX - EXT_T * 0.5, X_MAX + EXT_T * 0.5, Y_FRONT - 0.4, Y_BACK + 0.4, WALL_TOP - 0.05, y_peak, z_peak - 0.15, mi["gedek"])
    for gx, sgn in [(X_MIN - EXT_T * 0.5, -1), (X_MAX + EXT_T * 0.5, 1)]:
        d0, d1 = min(gx, gx + sgn * 0.22), max(gx, gx + sgn * 0.22)
        add_box(bm, d0, d1, y_peak - 0.28, y_peak + 0.28, WALL_TOP, z_peak - 0.4, mi["teak"])
        add_box(bm, d0, d1, Y_FRONT, Y_BACK, WALL_TOP - 0.22, WALL_TOP + 0.22, mi["teak"])

    return finalize_mesh("b04_roof", bm, mats)


def build_windows_and_glass(mats, mi, glass_mat, bm_etalase_glass):
    bm_w = bmesh.new()
    bm_g = bm_etalase_glass
    ft = 0.24
    ht = EXT_T * 0.5 + 0.12

    for (axis, coord, c, w, h, z0, has_bars, out_s) in WINDOWS:
        z1 = z0 + h
        a0, a1 = c - w * 0.5, c + w * 0.5

        def _wbox(s0, s1, d0, d1, bz0, bz1, m_idx=mi["teak"]):
            if axis == "Y":
                add_box(bm_w, s0, s1, coord + d0, coord + d1, bz0, bz1, m_idx)
            else:
                add_box(bm_w, coord + d0, coord + d1, s0, s1, bz0, bz1, m_idx)

        def _gbox(s0, s1, bz0, bz1):
            if axis == "Y":
                add_box(bm_g, s0, s1, coord - 0.04, coord + 0.04, bz0, bz1, 0)
            else:
                add_box(bm_g, coord - 0.04, coord + 0.04, s0, s1, bz0, bz1, 0)

        _wbox(a0, a0 + ft, -ht, ht, z0, z1)
        _wbox(a1 - ft, a1, -ht, ht, z0, z1)
        _wbox(a0 - 0.16, a1 + 0.16, -ht - 0.08, ht + 0.08, z0 - 0.10, z0 + ft)
        _wbox(a0 - 0.14, a1 + 0.14, -ht - 0.05, ht + 0.05, z1 - ft, z1 + 0.12)

        if has_bars:
            # Vintage Indonesian vertical security wooden bars (tralis kayu) + mullion
            _wbox(c - 0.10, c + 0.10, -0.22, 0.22, z0 + ft, z1 - ft)
            z_mid = (z0 + z1) * 0.5
            _wbox(a0 + ft, a1 - ft, -0.18, 0.18, z_mid - 0.08, z_mid + 0.08)
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)
        else:
            # High kitchen wooden louver slats (bovenlicht)
            for k in range(1, 5):
                vx = a0 + (a1 - a0) * (k / 5.0)
                _wbox(vx - 0.08, vx + 0.08, -0.18, 0.18, z0 + ft, z1 - ft, mi["warm_wood"])
            _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)

    return finalize_mesh("b04_windows", bm_w, mats), finalize_mesh("b04_glass", bm_g, [glass_mat])


# =============================================================================
# BAKE, RENDER QA & GLB EXPORT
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

    def _snap(fname, eye_s, tgt_s, ortho=False, ortho_scale=52.0, lens=32.0):
        cam_data.type = "ORTHO" if ortho else "PERSP"
        cam_data.ortho_scale = ortho_scale * STUD
        cam_data.lens = lens
        eye = Vector(eye_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam_obj.location = eye
        cam_obj.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, fname)
        bpy.ops.render.render(write_still=True)

    _snap("ext_front_ortho.png", (0.0, -68.0, 10.5), (0.0, 0.0, 10.5), ortho=True, ortho_scale=50.0)
    _snap("ext_3q_front_east.png", (38.0, -42.0, 17.5), (0.0, -1.0, 8.0), lens=34.0)
    _snap("ext_3q_front_west.png", (-38.0, -40.0, 16.0), (0.0, -1.0, 8.0), lens=34.0)
    _snap("ext_3q_back.png", (34.0, 44.0, 18.0), (0.0, 2.0, 8.0), lens=34.0)

    # Interior fill lights for clean room QA renders
    lights = []
    for lx, ly, lz in [(-3.0, -1.0, 11.2), (6.0, 9.5, 11.2), (-6.0, 9.5, 11.2)]:
        ld = bpy.data.lights.new("IntFill", type="POINT")
        ld.energy = 260.0
        ld.color = (1.0, 0.85, 0.65)
        lo = bpy.data.objects.new("IntFill", ld)
        lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo)
        lights.append(lo)

    _snap("int_warung_shop.png", (9.5, 3.2, 7.2), (-9.0, -5.0, 5.8), lens=24.0)
    _snap("int_dapur_belakang.png", (-12.5, 6.2, 7.2), (9.5, 12.5, 5.5), lens=24.0)
    _snap("closeup_etalase.png", (-2.0, -15.5, 7.6), (-5.0, -6.2, 6.8), lens=36.0)

    for lo in lights:
        bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)


def build_all(do_bake=False):
    kl.reset_scene()
    mats, mi = make_materials()
    glass_mat = make_glass_material()

    plinth = build_plinth_floor(mats, mi)
    veranda = build_veranda(mats, mi)
    ext_walls = build_exterior_walls(mats, mi)
    int_part = build_interior_partitions(mats, mi)
    etalase, bm_etalase_glass = build_etalase(mats, mi, glass_mat)
    plafon = build_plafon(mats, mi)
    roof = build_roof(mats, mi)
    windows, glass = build_windows_and_glass(mats, mi, glass_mat, bm_etalase_glass)

    bake_queue = [
        (2048, plinth),
        (2048, veranda),
        (2048, ext_walls[0]),
        (1024, ext_walls[1]),
        (1024, ext_walls[2]),
        (1024, ext_walls[3]),
        (1024, int_part),
        (1024, etalase),
        (1024, plafon),
        (2048, roof),
        (1024, windows),
    ]
    all_objs = [o for _, o in bake_queue] + [glass]

    total_tris = 0
    for obj in all_objs:
        rep = kl.validate_piece(obj, max_tris=45000, require_closed=True)
        total_tris += rep["triangles"]
    print(f"[B04 WARUNG BU SARI TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

    # Lighting for preview renders
    scene = bpy.context.scene
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#D6DDE2")
        bg.inputs["Strength"].default_value = 1.25
    sun_data = bpy.data.lights.new("Sun", type="SUN")
    sun_data.energy = 2.6
    sun_obj = bpy.data.objects.new("Sun", sun_data)
    sun_obj.rotation_euler = (math.radians(46), math.radians(18), math.radians(-35))
    bpy.context.collection.objects.link(sun_obj)

    if do_bake:
        # Hide clear glass during bake so it never darkens etalase or windows!
        glass.hide_render = True
        for res, obj in bake_queue:
            c_p, r_p, n_p = bake_pbr_maps(obj, obj.name, res=res)
            apply_baked_pbr_material(obj, f"{obj.name}_BakedMat", c_p, r_p, n_p)
        glass.hide_render = False

        kl.ensure_dir(MESH_DIR)
        bpy.ops.object.select_all(action="DESELECT")
        for obj in all_objs:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = all_objs[0]

        glb_out = os.path.join(MESH_DIR, "b04_warung_bu_sari_upload.glb")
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
        print(f"[B04 GLB EXPORTED] {glb_out} ({size_mb:.2f} MB)")

    render_qa_shots()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[B04 SAVED] {BLEND_OUT}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    build_all(do_bake=do_bake)
