"""
B16 — Balai Desa (1996 Rural Central Java Kantor Kepala Desa)
=============================================================
Authoritative Recipe for Desa Jagad Liya (1996) — Steam-quality 2048px PBR.
Built to fit the exact B16_BalaiDesa village slot (48W x 42D studs) & Act 1 Beats 3-4:
  - Distinct 1996 Indonesian Kantor Kelurahan architecture:
      * Pale sage-cream institutional plaster + dark-grey cement plinth skirt
      * Grand 4-column front portico porch + wooden 'BALAI DESA' fascia signboard
      * Terracotta Javanese Limasan main roof + lower portico hipped overhang
  - STRICT SINGLE FRONT ENTRANCE ONLY (6.30W x 10.00H double door cutout, ZERO back/side doors!)
  - ZERO freestanding interior pillars!
  - 3 Spacious 4-Player Co-op Rooms:
      1. Ruang Pelayanan / Lobi Warga (Front: X[-24..+24], Y[-10..+5]) w/ Papan Struktur Desa
      2. Ruang Kepala Desa / Pak Lurah (Back-Left: X[-24..0], Y[+5..+21])
      3. Ruang Arsip Terlarang (Back-Right: X[0..+24], Y[+5..+21]) w/ lower-sill stealth side window (Act 1 DOC-03!)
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
TEX_DIR = os.path.join(BUILD_DIR, "textures", "b16_balai_desa")
PREV_DIR = os.path.join(BUILD_DIR, "previews", "b16_balai_desa")
MESH_DIR = os.path.join(BUILD_DIR, "meshes")
BLEND_OUT = os.path.join(BUILD_DIR, "b16_balai_desa_master.blend")

# =============================================================================
# DIMENSIONS (IN STUDS)
# =============================================================================
X_MIN, X_MAX = -24.0, 24.0   # 48W
Y_PORCH      = -20.0         # Front edge of covered portico porch (10D porch)
Y_FRONT      = -10.0         # Main front exterior wall
Y_MID        =   5.0         # Interior partition between Lobi & Kantor Lurah / Ruang Arsip
Y_BACK       =  21.0         # Rear exterior wall (total depth = 41 studs)

DECK_Z   = 2.20
WALL_TOP = 14.20             # 12.0 studs interior headroom
EXT_T    = 1.10
INT_T    = 0.80

# Standardized Reusable Cutouts
DOOR_FRONT_W, DOOR_FRONT_H = 6.30, 10.00
DOOR_INT_W,   DOOR_INT_H   = 5.10,  8.25

WIN_W, WIN_H, WIN_SILL = 5.40, 5.60, 5.40
STEALTH_WIN_SILL = 4.40      # Slightly lower sill on Ruang Arsip side window for Act 1 stealth entry!

WINDOWS = [
    # Front wall flanking double front door
    ("Y", Y_FRONT, -14.5, WIN_W, WIN_H, WIN_SILL),
    ("Y", Y_FRONT,  14.5, WIN_W, WIN_H, WIN_SILL),
    # Left wall (Lobi + Ruang Lurah)
    ("X", X_MIN,    -2.5, WIN_W, WIN_H, WIN_SILL),
    ("X", X_MIN,    13.0, WIN_W, WIN_H, WIN_SILL),
    # Right wall (Lobi + Ruang Arsip stealth window!)
    ("X", X_MAX,    -2.5, WIN_W, WIN_H, WIN_SILL),
    ("X", X_MAX,    13.0, WIN_W, WIN_H, STEALTH_WIN_SILL),
    # Back wall (Ruang Lurah + Ruang Arsip — ZERO back door!)
    ("Y", Y_BACK,  -12.5, WIN_W, WIN_H, WIN_SILL),
    ("Y", Y_BACK,   12.5, WIN_W, WIN_H, WIN_SILL),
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


def add_angled_beam(bm, p0, p1, w, h, mat_idx=0):
    v0, v1 = Vector(p0) * STUD, Vector(p1) * STUD
    diff = v1 - v0
    length = diff.length
    if length < 1e-4:
        return
    mid = (v0 + v1) * 0.5
    quat = diff.normalized().to_track_quat("X", "Z")
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    m = Matrix.Translation(mid) @ quat.to_matrix().to_4x4() @ Matrix.Diagonal((length, w * STUD, h * STUD, 1.0))
    bmesh.ops.transform(bm, matrix=m, verts=verts)
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx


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
        bm.faces.new([vs[i] for i in fi]).material_index = mat_idx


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


def add_kusen_frame(bm, axis, coord, wall_t, c, w, z0, z1, mat_idx, frame_w=0.45, proud=0.14):
    ht = wall_t * 0.5 + proud
    for side in (-1, 1):
        s0, s1 = (c - w * 0.5 - frame_w, c - w * 0.5 + 0.05) if side == -1 else (c + w * 0.5 - 0.05, c + w * 0.5 + frame_w)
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
# MATERIALS (1996 Institutional Javanese Balai Desa Palette)
# =============================================================================
def _clear_and_get_bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def make_plaster_mat(name, base_hex="#C8CEC2", stain_hex="#92998A"):
    """Weathered 1996 Indonesian Kelurahan pale sage-cream plaster."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 3.0; n1.inputs["Detail"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 24.0; n2.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = kl.hex_to_linear(stain_hex)
    mix.inputs[7].default_value = kl.hex_to_linear(base_hex)
    nt.links.new(n1.outputs["Fac"], mix.inputs[0])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.14
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_terracotta_genteng(name):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.8, 3.6, 2.8)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.0
    br.inputs["Scale"].default_value = 1.65; br.inputs["Mortar Size"].default_value = 0.055
    br.inputs["Color1"].default_value = kl.hex_to_linear("#954B32")
    br.inputs["Color2"].default_value = kl.hex_to_linear("#7A3A24")
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#4A2416")
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.84
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.40
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_tile_floor(name, c1="#858E84", c2="#778076"):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.0
    br.inputs["Scale"].default_value = 1.20; br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.5
    br.inputs["Mortar Size"].default_value = 0.025
    br.inputs["Color1"].default_value = kl.hex_to_linear(c1)
    br.inputs["Color2"].default_value = kl.hex_to_linear(c2)
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#4B514A")
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.70
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.12
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_simple_pbr(name, hex_c, rough=0.76, bump_scale=28.0, bump_str=0.12):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = bump_scale; n1.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    base = kl.hex_to_linear(hex_c)
    dark = (base[0] * 0.78, base[1] * 0.78, base[2] * 0.78, 1.0)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = dark; mix.inputs[7].default_value = base
    nt.links.new(n1.outputs["Fac"], mix.inputs[0])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = bump_str
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_glass_material():
    mat = bpy.data.materials.new("B16_Glass")
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#9EB0B5")
    bsdf.inputs["Roughness"].default_value = 0.14
    bsdf.inputs["Alpha"].default_value = 0.30
    return mat


def make_materials():
    mats = [
        make_plaster_mat("B16_SageCreamPlaster", "#C8CEC2", "#92998A"),           # 0
        make_simple_pbr("B16_DarkTeak", "#4A3120", rough=0.70, bump_str=0.16),    # 1
        make_terracotta_genteng("B16_Genteng"),                                   # 2
        make_tile_floor("B16_TileFloor", "#858E84", "#778076"),                   # 3
        make_simple_pbr("B16_Concrete", "#787B75", rough=0.88, bump_str=0.18),    # 4
        make_simple_pbr("B16_SignGreen", "#264A35", rough=0.68, bump_str=0.06),   # 5: official Kelurahan dark-green board
        make_simple_pbr("B16_SignGold", "#C5A85C", rough=0.50, bump_str=0.05),    # 6: gold border trim
        make_simple_pbr("B16_BoardWhite", "#D6D3C6", rough=0.84, bump_str=0.06),  # 7: Papan Struktur Desa whiteboard
    ]
    mi = {"plaster": 0, "wood": 1, "genteng": 2, "floor": 3, "concrete": 4, "sign": 5, "gold": 6, "board": 7}
    return mats, mi


# =============================================================================
# PART BUILDERS (10 Convex-Friendly Separated MeshParts)
# =============================================================================
def build_plinth_floor(mats, mi):
    """Generous stepped foundation skirt (+1.4/+0.85) so walls & pilasters NEVER overhang!"""
    bm = bmesh.new()
    add_box(bm, X_MIN - 1.40, X_MAX + 1.40, Y_PORCH - 1.20, Y_BACK + 1.40, 0.0, 0.65, mi["concrete"])
    add_box(bm, X_MIN - 0.85, X_MAX + 0.85, Y_PORCH - 0.60, Y_BACK + 0.85, 0.65, DECK_Z - 0.20, mi["concrete"])
    add_box(bm, X_MIN - 0.85, X_MAX + 0.85, Y_PORCH - 0.60, Y_BACK + 0.85, DECK_Z - 0.20, DECK_Z, mi["floor"])
    # 3 Wide Grand Front Steps into Balai Desa portico
    add_box(bm, -8.5, 8.5, Y_PORCH - 1.6, Y_PORCH - 0.5, 0.0, 1.50, mi["concrete"])
    add_box(bm, -8.5, 8.5, Y_PORCH - 2.9, Y_PORCH - 1.6, 0.0, 0.78, mi["concrete"])
    return finalize_mesh("b16_plinth_floor", bm, mats)


def build_front_portico(mats, mi):
    """4 Formal Whitewashed Concrete Columns + Official Dark-Green/Gold Signboard Frame!"""
    bm = bmesh.new()
    py = Y_PORCH + 1.0  # -19.0
    beam_z0, beam_z1 = 11.40, 12.25

    for px in (-22.5, -8.0, 8.0, 22.5):
        # Stepped formal concrete column base + shaft + capital
        add_box(bm, px - 0.72, px + 0.72, py - 0.72, py + 0.72, DECK_Z, DECK_Z + 3.4, mi["concrete"])
        add_box(bm, px - 0.55, px + 0.55, py - 0.55, py + 0.55, DECK_Z + 3.4, beam_z0, mi["plaster"])
        add_box(bm, px - 0.70, px + 0.70, py - 0.70, py + 0.70, beam_z0 - 0.45, beam_z0, mi["concrete"])
        add_angled_beam(bm, (px, py, beam_z1), (px, Y_FRONT - 0.3, WALL_TOP - 0.15), 0.38, 0.44, mi["wood"])
    # Continuous portico fascia beam
    add_box(bm, X_MIN - 0.5, X_MAX + 0.5, py - 0.50, py + 0.50, beam_z0, beam_z1, mi["wood"])

    # Official 'BALAI DESA' Signboard hanging cleanly beneath portico beam (X: -7.2..+7.2, Z: 9.85..11.45 — ZERO roof poke!)
    add_box(bm, -7.2, 7.2, py - 0.62, py - 0.38, 9.85, 11.45, mi["gold"])
    add_box(bm, -6.9, 6.9, py - 0.68, py - 0.58, 10.05, 11.25, mi["sign"])

    return finalize_mesh("b16_front_portico", bm, mats)


def build_exterior_walls(mats, mi):
    # 1. Front wall (Y = -10.0) — ONLY 1 centered double front door!
    bm_f = bmesh.new()
    f_ops = [
        (0.0,   DOOR_FRONT_W, DECK_Z, DECK_Z + DOOR_FRONT_H),
        (-14.5, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
        ( 14.5, WIN_W, WIN_SILL, WIN_SILL + WIN_H),
    ]
    add_wall_openings(bm_f, "Y", Y_FRONT, EXT_T, X_MIN, X_MAX, f_ops, mi["plaster"])
    add_kusen_frame(bm_f, "Y", Y_FRONT, EXT_T, 0.0, DOOR_FRONT_W, DECK_Z, DECK_Z + DOOR_FRONT_H, mi["wood"])
    for px in (X_MIN, X_MAX):
        add_box(bm_f, px - 0.70, px + 0.70, Y_FRONT - 0.70, Y_FRONT + 0.70, DECK_Z, WALL_TOP, mi["concrete"])
    obj_f = finalize_mesh("b16_wall_front_main", bm_f, mats)

    # 2. Left wall (X = -24) + Back-left wall (Y = +21, X: -24..0)
    bm_lb = bmesh.new()
    l_ops = [(-2.5, WIN_W, WIN_SILL, WIN_SILL + WIN_H), (13.0, WIN_W, WIN_SILL, WIN_SILL + WIN_H)]
    add_wall_openings(bm_lb, "X", X_MIN, EXT_T, Y_FRONT + 0.5, Y_BACK + 0.5, l_ops, mi["plaster"])
    bl_ops = [(-12.5, WIN_W, WIN_SILL, WIN_SILL + WIN_H)]
    add_wall_openings(bm_lb, "Y", Y_BACK, EXT_T, X_MIN + 0.5, 0.0, bl_ops, mi["plaster"])
    add_box(bm_lb, X_MIN - 0.70, X_MIN + 0.70, Y_BACK - 0.70, Y_BACK + 0.70, DECK_Z, WALL_TOP, mi["concrete"])
    obj_lb = finalize_mesh("b16_wall_left_back", bm_lb, mats)

    # 3. Right wall (X = +24, w/ lower-sill Ruang Arsip stealth window!) + Back-right wall (Y = +21, X: 0..+24)
    bm_rb = bmesh.new()
    r_ops = [(-2.5, WIN_W, WIN_SILL, WIN_SILL + WIN_H), (13.0, WIN_W, STEALTH_WIN_SILL, STEALTH_WIN_SILL + WIN_H)]
    add_wall_openings(bm_rb, "X", X_MAX, EXT_T, Y_FRONT + 0.5, Y_BACK + 0.5, r_ops, mi["plaster"])
    br_ops = [(12.5, WIN_W, WIN_SILL, WIN_SILL + WIN_H)]
    add_wall_openings(bm_rb, "Y", Y_BACK, EXT_T, 0.0, X_MAX - 0.5, br_ops, mi["plaster"])
    add_box(bm_rb, X_MAX - 0.70, X_MAX + 0.70, Y_BACK - 0.70, Y_BACK + 0.70, DECK_Z, WALL_TOP, mi["concrete"])
    obj_rb = finalize_mesh("b16_wall_right_back", bm_rb, mats)

    return [obj_f, obj_lb, obj_rb]


def build_interior_partitions(mats, mi):
    """T-shaped partition creating Ruang Lobi (front), Ruang Lurah (back-left), & Ruang Arsip (back-right) + Wall Boards!"""
    bm = bmesh.new()
    # Main east-west partition at Y = +5.0 with 2 standard doorways: Door_Lurah (-12.5) & Door_Arsip (+12.5)!
    mid_ops = [
        (-12.5, DOOR_INT_W, DECK_Z, DECK_Z + DOOR_INT_H),
        ( 12.5, DOOR_INT_W, DECK_Z, DECK_Z + DOOR_INT_H),
    ]
    add_wall_openings(bm, "Y", Y_MID, INT_T, X_MIN + 0.5, X_MAX - 0.5, mid_ops, mi["plaster"])
    add_kusen_frame(bm, "Y", Y_MID, INT_T, -12.5, DOOR_INT_W, DECK_Z, DECK_Z + DOOR_INT_H, mi["wood"])
    add_kusen_frame(bm, "Y", Y_MID, INT_T,  12.5, DOOR_INT_W, DECK_Z, DECK_Z + DOOR_INT_H, mi["wood"])

    # Center north-south divider at X = 0.0 (Y: +5..+21) separating Ruang Lurah & Ruang Arsip
    add_box(bm, -INT_T * 0.5, INT_T * 0.5, Y_MID + 0.4, Y_BACK - 0.5, DECK_Z, WALL_TOP, mi["plaster"])

    # Official 'Papan Struktur Desa / Peta Wilayah' mounted on center Lobi wall (X: -5.5..+5.5, Y = +4.4)
    add_box(bm, -5.6, 5.6, Y_MID - 0.62, Y_MID - 0.40, DECK_Z + 3.6, DECK_Z + 8.4, mi["wood"])
    add_box(bm, -5.2, 5.2, Y_MID - 0.68, Y_MID - 0.58, DECK_Z + 3.9, DECK_Z + 8.1, mi["board"])
    add_box(bm, -5.2, 5.2, Y_MID - 0.72, Y_MID - 0.66, DECK_Z + 7.3, DECK_Z + 8.1, mi["sign"])

    return finalize_mesh("b16_int_partitions", bm, mats)


def build_plafon(mats, mi):
    bm = bmesh.new()
    add_box(bm, X_MIN + 0.4, X_MAX - 0.4, Y_FRONT + 0.4, Y_BACK - 0.4, WALL_TOP, WALL_TOP + 0.35, mi["plaster"])
    for bx in (-16.0, -8.0, 0.0, 8.0, 16.0):
        add_box(bm, bx - 0.22, bx + 0.22, Y_FRONT + 0.5, Y_BACK - 0.5, WALL_TOP - 0.44, WALL_TOP, mi["wood"])
    for by in (-2.5, 5.0, 13.0):
        add_box(bm, X_MIN + 0.5, X_MAX - 0.5, by - 0.24, by + 0.24, WALL_TOP - 0.48, WALL_TOP, mi["wood"])
    return finalize_mesh("b16_plafon", bm, mats)


def build_roof(mats, mi):
    """Dignified 2-Tier Javanese Limasan Terracotta Roof + Sloped Portico Overhang (z_eave > WALL_TOP)!"""
    bm = bmesh.new()
    z_eave = WALL_TOP + 0.55   # 14.75 -> ZERO ceiling poke!
    cy = 5.5

    # Lower Limasan skirt (Z: 14.75 .. 20.80)
    add_hipped_prism(bm, X_MIN - 2.6, X_MAX + 2.6, Y_FRONT - 2.4, Y_BACK + 2.6, z_eave, -16.5, 16.5, cy - 8.5, cy + 8.5, 20.80, mi["genteng"])
    # Dark teak crown neck
    add_box(bm, -15.6, 15.6, cy - 7.8, cy + 7.8, 20.60, 21.85, mi["wood"])
    # Upper Limasan ridge tier (Z: 21.65 .. 27.60)
    add_hipped_prism(bm, -18.0, 18.0, cy - 9.8, cy + 9.8, 21.65, -9.5, 9.5, cy - 0.6, cy + 0.6, 27.50, mi["genteng"])
    add_box(bm, -9.8, 9.8, cy - 0.65, cy + 0.65, 27.20, 28.05, mi["genteng"])

    # Sloped Front Portico Roof (Y: -22.0 .. -10.2, Z: 11.95 -> 14.40)
    add_sloped_slab_y(bm, X_MIN - 2.0, X_MAX + 2.0, Y_PORCH - 2.0, 11.95, Y_FRONT - 0.2, z_eave - 0.25, 0.46, mi["genteng"])
    add_box(bm, X_MIN - 2.1, X_MAX + 2.1, Y_PORCH - 2.15, Y_PORCH - 1.85, 11.40, 12.00, mi["wood"])

    # Dark teak fascia around main Limasan eave
    e_x0, e_x1, e_y0, e_y1 = X_MIN - 2.6, X_MAX + 2.6, Y_FRONT - 2.4, Y_BACK + 2.6
    add_box(bm, e_x0 - 0.15, e_x1 + 0.15, e_y0 - 0.15, e_y0 + 0.22, z_eave - 0.55, z_eave + 0.10, mi["wood"])
    add_box(bm, e_x0 - 0.15, e_x1 + 0.15, e_y1 - 0.22, e_y1 + 0.15, z_eave - 0.55, z_eave + 0.10, mi["wood"])
    add_box(bm, e_x0 - 0.15, e_x0 + 0.22, e_y0, e_y1, z_eave - 0.55, z_eave + 0.10, mi["wood"])
    add_box(bm, e_x1 - 0.22, e_x1 + 0.15, e_y0, e_y1, z_eave - 0.55, z_eave + 0.10, mi["wood"])

    return finalize_mesh("b16_roof", bm, mats)


def build_windows_and_glass(mats, mi, glass_mat):
    bm_w = bmesh.new()
    bm_g = bmesh.new()
    ft = 0.24
    ht = EXT_T * 0.5 + 0.12

    for (axis, coord, c, w, h, z0) in WINDOWS:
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

        _wbox(a0, a0 + ft, -ht, ht, z0, z1)
        _wbox(a1 - ft, a1, -ht, ht, z0, z1)
        _wbox(a0 - 0.16, a1 + 0.16, -ht - 0.06, ht + 0.06, z0 - 0.08, z0 + ft)
        _wbox(a0 - 0.16, a1 + 0.16, -ht - 0.06, ht + 0.06, z1 - ft, z1 + 0.10)

        z_tr = z1 - h * 0.24
        _wbox(a0 + ft, a1 - ft, -0.26, 0.26, z_tr - 0.09, z_tr + 0.09)
        m1, m2 = a0 + w / 3.0, a0 + 2.0 * w / 3.0
        _wbox(m1 - 0.09, m1 + 0.09, -0.22, 0.22, z0 + ft, z1 - ft)
        _wbox(m2 - 0.09, m2 + 0.09, -0.22, 0.22, z0 + ft, z1 - ft)
        for k in (1, 2):
            vz = z_tr + (z1 - ft - z_tr) * (k / 3.0)
            _wbox(a0 + ft, a1 - ft, -0.18, 0.18, vz - 0.05, vz + 0.05)
        _gbox(a0 + ft, a1 - ft, z0 + ft, z1 - ft)

    return finalize_mesh("b16_windows", bm_w, mats), finalize_mesh("b16_glass", bm_g, [glass_mat])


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

    _snap("ext_front_ortho.png", (0.0, -90.0, 14.0), (0.0, 0.0, 14.0), ortho=True, ortho_scale=66.0)
    _snap("ext_side_ortho.png",  (90.0,  0.0, 14.0), (0.0, 0.0, 14.0), ortho=True, ortho_scale=62.0)
    _snap("ext_3q_front.png",    (56.0, -64.0, 24.0), (0.0, 0.0, 11.0), lens=34.0)
    _snap("ext_3q_back.png",     (-56.0, 64.0, 24.0), (0.0, 0.0, 11.0), lens=34.0)

    lights = []
    for lx, ly, lz in [(0.0, -2.5, 11.8), (-12.0, 13.0, 11.8), (12.0, 13.0, 11.8)]:
        ld = bpy.data.lights.new("IntFill", type="POINT"); ld.energy = 360.0
        lo = bpy.data.objects.new("IntFill", ld); lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo); lights.append(lo)

    _snap("room_lobi.png",  (-16.0, -8.0, 7.6), (4.0,  4.5, 6.2), lens=22.0)
    _snap("room_arsip.png", (  4.0,  8.0, 7.6), (22.0, 16.0, 5.8), lens=22.0)

    for lo in lights:
        bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)


def build_all(do_bake=False):
    kl.reset_scene()
    mats, mi = make_materials()
    glass_mat = make_glass_material()

    plinth = build_plinth_floor(mats, mi)
    portico = build_front_portico(mats, mi)
    walls = build_exterior_walls(mats, mi)
    int_part = build_interior_partitions(mats, mi)
    plafon = build_plafon(mats, mi)
    roof = build_roof(mats, mi)
    windows, glass = build_windows_and_glass(mats, mi, glass_mat)

    bake_queue = [
        (2048, plinth),
        (2048, portico),
        (2048, walls[0]),
        (2048, walls[1]),
        (2048, walls[2]),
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
    print(f"[B16 BALAI DESA TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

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

        glb_out = os.path.join(MESH_DIR, "b16_balai_desa_upload.glb")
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
        print(f"[B16 GLB EXPORTED] {glb_out} ({size_mb:.2f} MB)")

    render_qa_shots()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[B16 SAVED] {BLEND_OUT}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    build_all(do_bake=do_bake)
