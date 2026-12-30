"""
Reusable 1996 Indonesian School Kit v2 (Steam-Quality Detail — Desa Jagad Liya)
===============================================================================
Builds 5 high-detail 1996 rural Javanese SD props with separated movable parts
(openable drawers & hinged locker doors) for Roblox Studio `InteriorPropService`:
  1. prop_meja_guru_sd_1996_high.glb   (beveled desktop, paneled sides, 2 openable drawers w/ brass pulls & keyholes)
  2. prop_meja_siswa_sd_1996_high.glb  (2-seater SD desk w/ pencil groove, side bag hooks, recessed panels & cubby)
  3. prop_kursi_siswa_sd_1996_high.glb (REAL single 1-person wooden SD chair w/ angled backrest & vertical spindles!)
  4. prop_loker_laras_sd_1996_high.glb (4-compartment locker w/ crown cornice, hinges, nameplates, hasps & 4 openable doors)
  5. prop_rak_buku_sd_1996_high.glb    (4-tier paneled bookcase w/ cornice, varied tilted/standing 1996 textbooks & folders)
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
TEX_DIR = os.path.join(BUILD_DIR, "textures", "prop_school_kit_1996")
PREV_DIR = os.path.join(BUILD_DIR, "previews", "prop_school_kit_1996")
MESH_DIR = os.path.join(BUILD_DIR, "meshes")
BLEND_OUT = os.path.join(BUILD_DIR, "prop_school_kit_1996_master.blend")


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


def add_rot_box(bm, cx, cy, cz, sx, sy, sz, rx_deg=0.0, ry_deg=0.0, rz_deg=0.0, mat_idx=0):
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    rot = Matrix.Rotation(math.radians(rz_deg), 4, "Z") @ Matrix.Rotation(math.radians(ry_deg), 4, "Y") @ Matrix.Rotation(math.radians(rx_deg), 4, "X")
    m = Matrix.Translation((cx * STUD, cy * STUD, cz * STUD)) @ rot @ Matrix.Diagonal((sx * STUD, sy * STUD, sz * STUD, 1.0))
    bmesh.ops.transform(bm, matrix=m, verts=verts)
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
    return verts


def finalize_mesh(name, bm, mats, loc_studs=(0.0, 0.0, 0.0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc_studs) * STUD
    bpy.context.collection.objects.link(obj)
    for m in mats:
        obj.data.materials.append(m)
    kl.select_only(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.03)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


# =============================================================================
# MATERIALS (1996 Aged School Teak, Varnish Grain, Brass, Steel, Textbooks)
# =============================================================================
def _clear_and_get_bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def make_wood_mat(name, c1_hex, c2_hex, rough=0.64, scale_z=30.0):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 0.22)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = scale_z
    n1.inputs["Detail"].default_value = 9.0
    n1.inputs["Roughness"].default_value = 0.68
    nt.links.new(mp.outputs["Vector"], n1.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = kl.hex_to_linear(c1_hex)
    mix.inputs[7].default_value = kl.hex_to_linear(c2_hex)
    nt.links.new(n1.outputs["Fac"], mix.inputs[0])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.20
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_flat_pbr(name, hex_c, rough=0.72, metallic=0.0):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 34.0
    n1.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    base = kl.hex_to_linear(hex_c)
    dark = (base[0] * 0.78, base[1] * 0.78, base[2] * 0.78, 1.0)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = dark
    mix.inputs[7].default_value = base
    nt.links.new(n1.outputs["Fac"], mix.inputs[0])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_materials():
    mats = [
        make_wood_mat("SD_TeakLight", "#8A603B", "#6F4A2B", rough=0.60),   # 0: worn varnished teak
        make_wood_mat("SD_TeakDark",  "#523620", "#3F2817", rough=0.72),   # 1: dark teak frame/legs
        make_wood_mat("SD_TeakMid",   "#6E4B2E", "#5A3C23", rough=0.68),   # 2: recessed panel wood
        make_flat_pbr("SD_Brass",     "#B5964B", rough=0.34, metallic=0.75), # 3: handles/keyholes
        make_flat_pbr("SD_Steel",     "#626A6D", rough=0.48, metallic=0.60), # 4: hinges/hooks/hasps
        make_flat_pbr("SD_BookRed",   "#8A342C", rough=0.80),              # 5
        make_flat_pbr("SD_BookBlue",  "#2E4F73", rough=0.80),              # 6
        make_flat_pbr("SD_BookGreen", "#326342", rough=0.80),              # 7
        make_flat_pbr("SD_Paper",     "#DDD6C2", rough=0.85),              # 8: paper/nameplates
    ]
    mi = {
        "light": 0, "dark": 1, "mid": 2, "brass": 3, "steel": 4,
        "red": 5, "blue": 6, "green": 7, "paper": 8,
    }
    return mats, mi


# =============================================================================
# 1. MEJA GURU SD (Beveled Top, Paneled Sides, 2 Openable Drawers w/ Keyholes)
# =============================================================================
def build_meja_guru(mats, mi, loc_x=0.0):
    bm = bmesh.new()
    # Stepped beveled overhanging desktop (5.4W x 2.9D x 2.78H)
    add_box(bm, -2.72, 2.72, -1.48, 1.48, 2.58, 2.78, mi["light"])
    add_box(bm, -2.62, 2.62, -1.38, 1.38, 2.46, 2.58, mi["dark"])
    # 4 corner legs with foot caps
    for lx in (-2.50, 2.26):
        for ly in (-1.26, 1.02):
            add_box(bm, lx, lx + 0.24, ly, ly + 0.24, 0.0, 2.46, mi["dark"])
            add_box(bm, lx - 0.02, lx + 0.26, ly - 0.02, ly + 0.26, 0.0, 0.16, mi["steel"])
    # Paneled back modesty board (framed stiles + recessed mid panel)
    add_box(bm, -2.40, 2.40, 1.06, 1.20, 0.55, 2.46, mi["mid"])
    add_box(bm, -2.40, 2.40, 1.04, 1.24, 0.55, 0.72, mi["dark"])
    add_box(bm, -2.40, 2.40, 1.04, 1.24, 2.28, 2.46, mi["dark"])
    add_box(bm, -0.10, 0.10, 1.04, 1.24, 0.72, 2.28, mi["dark"])
    # Paneled left side apron + bottom stretcher
    add_box(bm, -2.44, -2.30, -1.16, 1.16, 0.65, 2.46, mi["mid"])
    add_box(bm, -2.48, -2.28, -1.16, 1.16, 0.55, 0.72, mi["dark"])
    # Right-side drawer pedestal housing (X: +0.62 .. +2.44, open front -Y)
    add_box(bm,  0.62, 0.78, -1.22, 1.16, 0.45, 2.46, mi["dark"])
    add_box(bm,  2.28, 2.44, -1.22, 1.16, 0.45, 2.46, mi["mid"])
    add_box(bm,  0.62, 2.44, -1.22, 1.16, 0.45, 0.60, mi["dark"])
    add_box(bm,  0.62, 2.44, -1.22, 1.16, 1.46, 1.58, mi["dark"])
    # Kneehole front apron rail
    add_box(bm, -2.36, 0.66, -1.18, -1.04, 2.08, 2.46, mi["dark"])
    body = finalize_mesh("meja_guru_body", bm, mats, (loc_x, 0.0, 0.0))

    # 2 Separated Sliding Drawers with recessed panel molding, brass cup pull & keyhole!
    def make_drawer(name, z0, z1):
        dbm = bmesh.new()
        add_box(dbm, 0.78, 2.28, -1.26, -1.12, z0, z1, mi["light"])
        # Bevel trim border on drawer front
        add_box(dbm, 0.86, 2.20, -1.30, -1.25, z0 + 0.08, z1 - 0.08, mi["mid"])
        add_box(dbm, 0.94, 2.12, -1.32, -1.28, z0 + 0.14, z1 - 0.14, mi["light"])
        # Hollow drawer tray inside
        add_box(dbm, 0.84, 2.22, -1.12, 0.94, z0 + 0.04, z0 + 0.14, mi["dark"])
        add_box(dbm, 0.84, 0.94, -1.12, 0.94, z0 + 0.14, z1 - 0.08, mi["dark"])
        add_box(dbm, 2.12, 2.22, -1.12, 0.94, z0 + 0.14, z1 - 0.08, mi["dark"])
        add_box(dbm, 0.84, 2.22,  0.84, 0.94, z0 + 0.14, z1 - 0.08, mi["dark"])
        # Brass pull handle + keyhole escutcheon
        zm = (z0 + z1) * 0.5
        add_box(dbm, 1.24, 1.82, -1.40, -1.32, zm - 0.06, zm + 0.06, mi["brass"])
        add_box(dbm, 1.24, 1.32, -1.36, -1.28, zm - 0.06, zm + 0.06, mi["brass"])
        add_box(dbm, 1.74, 1.82, -1.36, -1.28, zm - 0.06, zm + 0.06, mi["brass"])
        add_box(dbm, 1.48, 1.58, -1.34, -1.30, z1 - 0.24, z1 - 0.12, mi["brass"])  # keyhole plate
        return finalize_mesh(name, dbm, mats, (loc_x, 0.0, 0.0))

    d_top = make_drawer("meja_guru_drawer_top", 1.60, 2.44)
    d_bot = make_drawer("meja_guru_drawer_bot", 0.62, 1.44)
    return "prop_meja_guru_sd_1996_high", [body, d_top, d_bot]


# =============================================================================
# 2. MEJA SISWA SD (2-Seater w/ Pencil Groove, Side Bag Hooks, Book Cubby)
# =============================================================================
def build_meja_siswa(mats, mi, loc_x=0.0):
    bm = bmesh.new()
    # Two-piece desktop with recessed pencil groove along front-top edge (+Y is front facing blackboard)
    add_box(bm, -2.15, 2.15, -1.02, 0.68, 2.48, 2.66, mi["light"])
    add_box(bm, -2.15, 2.15,  0.80, 1.02, 2.48, 2.66, mi["light"])
    add_box(bm, -2.15, 2.15,  0.68, 0.80, 2.48, 2.60, mi["mid"])   # carved pencil groove!
    # Under-top apron frame
    add_box(bm, -2.04, 2.04, -0.92, 0.92, 2.38, 2.48, mi["dark"])
    # Open book cubby (kolong meja) with center divider for 2 students!
    add_box(bm, -1.96, 1.96, -0.88, 0.88, 1.76, 1.88, mi["mid"])
    add_box(bm, -1.96, 1.96,  0.76, 0.88, 1.88, 2.44, mi["dark"])  # front modesty stop
    add_box(bm, -1.96, -1.84, -0.88, 0.88, 1.88, 2.44, mi["dark"]) # left cubby panel
    add_box(bm,  1.84,  1.96, -0.88, 0.88, 1.88, 2.44, mi["dark"]) # right cubby panel
    add_box(bm, -0.06,  0.06, -0.84, 0.78, 1.88, 2.44, mi["dark"]) # center student divider!
    # 4 sturdy square legs + H-stretcher footrest
    for lx in (-1.98, 1.76):
        for ly in (-0.88, 0.66):
            add_box(bm, lx, lx + 0.22, ly, ly + 0.22, 0.0, 2.44, mi["dark"])
        add_box(bm, lx + 0.04, lx + 0.18, -0.78, 0.78, 0.42, 0.58, mi["dark"])
    add_box(bm, -1.86, 1.86, 0.58, 0.74, 0.42, 0.58, mi["dark"])
    # Metal bag hooks (gantungan tas) on both left & right sides!
    for sx, dx in [(-2.06, -0.14), (1.98, 0.14)]:
        add_box(bm, min(sx, sx + dx), max(sx, sx + dx), -0.10, 0.10, 2.02, 2.12, mi["steel"])
        add_box(bm, sx + dx - 0.04, sx + dx + 0.04, -0.06, 0.06, 2.02, 2.26, mi["steel"])
    obj = finalize_mesh("meja_siswa_body", bm, mats, (loc_x, 0.0, 0.0))
    return "prop_meja_siswa_sd_1996_high", [obj]


# =============================================================================
# 3. KURSI SISWA SD (REAL 1-Person Classic 1996 Indonesian Wooden School Chair!)
# =============================================================================
def build_kursi_siswa(mats, mi, loc_x=0.0):
    """Authentic single wooden Indonesian SD chair (1.65W x 1.65D x 3.10H) with angled backrest & 3 vertical spindles!"""
    bm = bmesh.new()
    # Multi-plank wooden seat (3 beveled planks for realistic 1996 craftsmanship, Z: 1.46..1.60)
    for py0, py1 in [(-0.76, -0.28), (-0.25, 0.25), (0.28, 0.76)]:
        add_box(bm, -0.82, 0.82, py0, py1, 1.46, 1.60, mi["light"])
    # Under-seat apron rails (4 sides)
    add_box(bm, -0.76, 0.76,  0.58, 0.72, 1.24, 1.46, mi["dark"])
    add_box(bm, -0.76, 0.76, -0.72, -0.58, 1.24, 1.46, mi["dark"])
    add_box(bm, -0.76, -0.62, -0.64, 0.64, 1.24, 1.46, mi["dark"])
    add_box(bm,  0.62,  0.76, -0.64, 0.64, 1.24, 1.46, mi["dark"])
    # 2 Front legs (+Y faces desk)
    for lx in (-0.76, 0.58):
        add_box(bm, lx, lx + 0.18, 0.56, 0.74, 0.0, 1.46, mi["dark"])
    # 2 Back legs (lower half vertical, upper backrest stiles gently reclined -6 deg!)
    for lx in (-0.76, 0.58):
        add_box(bm, lx, lx + 0.18, -0.74, -0.56, 0.0, 1.56, mi["dark"])
        add_rot_box(bm, lx + 0.09, -0.74, 2.34, 0.17, 0.17, 1.62, rx_deg=7.0, mat_idx=mi["dark"])
    # 4-way lower box stretchers (classic sturdy school chair bracing)
    add_box(bm, -0.68, 0.68,  0.58, 0.70, 0.42, 0.56, mi["dark"])
    add_box(bm, -0.68, 0.68, -0.70, -0.58, 0.42, 0.56, mi["dark"])
    add_box(bm, -0.72, -0.60, -0.62, 0.62, 0.52, 0.66, mi["dark"])
    add_box(bm,  0.60,  0.72, -0.62, 0.62, 0.52, 0.66, mi["dark"])
    # Reclined Backrest: top curved-style rail + lower rail + 3 vertical wooden spindles (jeruji)!
    add_rot_box(bm, 0.0, -0.84, 2.94, 1.62, 0.14, 0.34, rx_deg=7.0, mat_idx=mi["light"])  # top crest rail
    add_rot_box(bm, 0.0, -0.73, 1.98, 1.44, 0.12, 0.18, rx_deg=7.0, mat_idx=mi["dark"])   # lower back rail
    for sx in (-0.36, 0.0, 0.36):
        add_rot_box(bm, sx, -0.79, 2.46, 0.14, 0.09, 0.90, rx_deg=7.0, mat_idx=mi["light"]) # 3 vertical spindles!
    obj = finalize_mesh("kursi_siswa_body", bm, mats, (loc_x, 0.0, 0.0))
    return "prop_kursi_siswa_sd_1996_high", [obj]


# =============================================================================
# 4. LOKER LARAS SD (Crown Cornice, Hinges, Nameplates, Padlock Hasps, 4 Doors)
# =============================================================================
def build_loker_laras(mats, mi, loc_x=0.0):
    bm = bmesh.new()
    # Stepped base plinth & crown cornice molding (4.6W x 2.0D x 6.95H)
    add_box(bm, -2.36,  2.36, -1.06,  1.06, 0.00, 0.34, mi["dark"])
    add_box(bm, -2.42,  2.42, -1.12,  1.08, 6.68, 6.95, mi["dark"])  # crown cornice
    add_box(bm, -2.32,  2.32, -1.02,  1.02, 6.52, 6.68, mi["mid"])
    add_box(bm, -2.30, -2.12, -1.00,  1.00, 0.34, 6.55, mi["dark"])
    add_box(bm,  2.12,  2.30, -1.00,  1.00, 0.34, 6.55, mi["dark"])
    add_box(bm, -2.12,  2.12,  0.84,  1.00, 0.34, 6.55, mi["dark"])
    # Interior dividers + extra mid-shelves inside each compartment
    add_box(bm, -0.09,  0.09, -0.92,  0.84, 0.34, 6.55, mi["dark"])
    add_box(bm, -2.12,  2.12, -0.92,  0.84, 3.36, 3.54, mi["dark"])
    add_box(bm, -2.12,  2.12, -0.75,  0.84, 1.85, 1.96, mi["mid"])   # inner shelf bottom
    add_box(bm, -2.12,  2.12, -0.75,  0.84, 4.95, 5.06, mi["mid"])   # inner shelf top
    body = finalize_mesh("loker_laras_body", bm, mats, (loc_x, 0.0, 0.0))

    def make_door(name, x0, x1, z0, z1, handle_side):
        dbm = bmesh.new()
        add_box(dbm, x0, x1, -1.06, -0.92, z0, z1, mi["light"])
        # Raised rail-and-stile frame molding
        add_box(dbm, x0 + 0.16, x1 - 0.16, -1.10, -1.04, z0 + 0.18, z1 - 0.18, mi["dark"])
        add_box(dbm, x0 + 0.26, x1 - 0.26, -1.12, -1.08, z0 + 0.28, z1 - 0.28, mi["mid"])
        # 5 crisp ventilation louvers near top
        for k in range(5):
            vz = z1 - 0.42 - k * 0.12
            add_box(dbm, x0 + 0.36, x1 - 0.36, -1.15, -1.06, vz, vz + 0.05, mi["steel"])
        # Student nameplate holder (kartu nama siswa!)
        xm = (x0 + x1) * 0.5
        add_box(dbm, xm - 0.42, xm + 0.42, -1.15, -1.10, z1 - 1.38, z1 - 1.06, mi["steel"])
        add_box(dbm, xm - 0.34, xm + 0.34, -1.17, -1.14, z1 - 1.32, z1 - 1.12, mi["paper"])
        # Padlock hasp + brass handle
        hx = (x1 - 0.26) if handle_side == "R" else (x0 + 0.12)
        zm = (z0 + z1) * 0.5
        add_box(dbm, hx, hx + 0.14, -1.22, -1.06, zm - 0.28, zm + 0.28, mi["steel"])
        add_box(dbm, hx + 0.03, hx + 0.11, -1.28, -1.20, zm - 0.08, zm + 0.08, mi["brass"])
        # 2 Metal barrel hinges on outer hinge edge
        hgx = (x0 - 0.04) if handle_side == "R" else (x1 - 0.04)
        for hz in (z0 + 0.45, z1 - 0.45):
            add_box(dbm, hgx, hgx + 0.08, -1.10, -0.96, hz - 0.14, hz + 0.14, mi["steel"])
        return finalize_mesh(name, dbm, mats, (loc_x, 0.0, 0.0))

    d_tl = make_door("loker_door_tl", -2.10, -0.11, 3.56, 6.52, "R")
    d_tr = make_door("loker_door_tr",  0.11,  2.10, 3.56, 6.52, "L")
    d_bl = make_door("loker_door_bl", -2.10, -0.11, 0.36, 3.34, "R")
    d_br = make_door("loker_door_br",  0.11,  2.10, 0.36, 3.34, "L")
    return "prop_loker_laras_sd_1996_high", [body, d_tl, d_tr, d_bl, d_br]


# =============================================================================
# 5. RAK BUKU PERPUSTAKAAN SD (Cornice, Paneled Sides, Tilted & Stacked Books)
# =============================================================================
def build_rak_buku(mats, mi, loc_x=0.0):
    bm = bmesh.new()
    # Stepped plinth + crown cornice + paneled sides (5.6W x 1.8D x 6.95H)
    add_box(bm, -2.86,  2.86, -0.96, 0.96, 0.00, 0.38, mi["dark"])
    add_box(bm, -2.94,  2.94, -1.04, 0.98, 6.68, 6.95, mi["dark"])
    add_box(bm, -2.82,  2.82, -0.92, 0.92, 6.54, 6.68, mi["mid"])
    add_box(bm, -2.80, -2.60, -0.90, 0.90, 0.38, 6.56, mi["dark"])
    add_box(bm,  2.60,  2.80, -0.90, 0.90, 0.38, 6.56, mi["dark"])
    add_box(bm, -2.60,  2.60,  0.74, 0.90, 0.38, 6.56, mi["mid"])
    for sz in (1.88, 3.42, 4.96):
        add_box(bm, -2.60, 2.60, -0.86, 0.74, sz, sz + 0.18, mi["light"])
        add_box(bm, -2.60, 2.60, -0.90, -0.84, sz - 0.04, sz + 0.18, mi["dark"])  # shelf lip molding

    colors = [mi["red"], mi["blue"], mi["green"], mi["paper"], mi["blue"], mi["red"], mi["green"]]
    for s_idx, z_base in enumerate([0.38, 2.06, 3.60, 5.14]):
        cur_x = -2.46
        for b in range(7 + (s_idx % 3)):
            bw = 0.20 + (b % 3) * 0.05
            bh = 0.92 + ((b + s_idx) % 4) * 0.13
            bd = 0.96 + (b % 2) * 0.16
            add_box(bm, cur_x, cur_x + bw, -0.68, -0.68 + bd, z_base, z_base + bh, colors[(b + s_idx) % len(colors)])
            # Paper page block peeking slightly on top/back
            add_box(bm, cur_x + 0.03, cur_x + bw - 0.03, -0.64, -0.66 + bd, z_base + 0.04, z_base + bh - 0.03, mi["paper"])
            cur_x += bw + 0.04
        # Leaning book at end of row!
        add_rot_box(bm, cur_x + 0.24, -0.18, z_base + 0.50, 0.20, 1.00, 1.02, ry_deg=-18.0, mat_idx=colors[(s_idx + 2) % len(colors)])
        # Horizontal stack on right side
        for st in range(3):
            add_box(bm, 1.00, 2.38, -0.60, 0.48, z_base + st * 0.24, z_base + st * 0.24 + 0.20, colors[(st + s_idx) % len(colors)])

    obj = finalize_mesh("rak_buku_body", bm, mats, (loc_x, 0.0, 0.0))
    return "prop_rak_buku_sd_1996_high", [obj]


# =============================================================================
# BAKE, RENDER QA & EXPORT ALL 5 REUSABLE GLBS
# =============================================================================
def bake_pbr_maps(obj, prefix, res=1024):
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


def render_qa_sheet():
    kl.ensure_dir(PREV_DIR)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("QACam")
    cam_obj = bpy.data.objects.new("QACam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def _snap(fname, eye_s, tgt_s, lens=38.0):
        cam_data.type = "PERSP"
        cam_data.lens = lens
        eye = Vector(eye_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam_obj.location = eye
        cam_obj.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, fname)
        bpy.ops.render.render(write_still=True)

    _snap("kit_lineup_front.png", (0.0, -32.0, 9.5),   (0.0, 0.0, 2.8), lens=35.0)
    _snap("kit_lineup_3q.png",    (22.0, -25.0, 12.0), (0.0, 0.0, 2.6), lens=36.0)
    bpy.data.objects.remove(cam_obj, do_unlink=True)


def build_all(do_bake=False):
    kl.reset_scene()
    mats, mi = make_materials()

    groups = [
        build_meja_guru(mats, mi,   loc_x=-13.5),
        build_meja_siswa(mats, mi,  loc_x= -6.8),
        build_kursi_siswa(mats, mi, loc_x= -1.5),
        build_loker_laras(mats, mi, loc_x=  5.5),
        build_rak_buku(mats, mi,    loc_x= 13.0),
    ]

    total_tris = 0
    for gname, objs in groups:
        for obj in objs:
            rep = kl.validate_piece(obj, max_tris=15000, require_closed=True)
            total_tris += rep["triangles"]
    print(f"[SCHOOL KIT 1996 v2 TOTAL TRIANGLES] {total_tris} across {sum(len(o) for _, o in groups)} MeshParts")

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
        kl.ensure_dir(MESH_DIR)
        for gname, objs in groups:
            for obj in objs:
                res = 1024 if "body" in obj.name else 512
                c_p, r_p, n_p = bake_pbr_maps(obj, obj.name, res=res)
                apply_baked_pbr_material(obj, f"{obj.name}_BakedMat", c_p, r_p, n_p)

            saved_locs = [obj.location.copy() for obj in objs]
            for obj in objs:
                obj.location = Vector((0.0, 0.0, 0.0))

            bpy.ops.object.select_all(action="DESELECT")
            for obj in objs:
                obj.select_set(True)
            bpy.context.view_layer.objects.active = objs[0]

            glb_out = os.path.join(MESH_DIR, f"{gname}.glb")
            bpy.ops.export_scene.gltf(
                filepath=glb_out,
                export_format="GLB",
                use_selection=True,
                export_apply=True,
                export_image_format="JPEG",
                export_jpeg_quality=85,
                export_materials="EXPORT",
            )
            size_kb = os.path.getsize(glb_out) / 1024.0
            print(f"[EXPORTED] {gname}.glb ({size_kb:.1f} KB)")

            for obj, loc in zip(objs, saved_locs):
                obj.location = loc

    render_qa_sheet()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[SCHOOL KIT v2 SAVED] {BLEND_OUT}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    build_all(do_bake=do_bake)
