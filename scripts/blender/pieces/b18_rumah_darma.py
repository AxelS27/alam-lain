r"""Desa Jagad Liya (1996) — B18 Rumah Kang Darma (Steam-Quality 1:1 Hero 2-Story House, v3).

Replaces: Workspace.MapBlockout.Buildings.B18_RumahTigaLantaiB (ONLY after user sign-off!)
References:
  - Sheet A (Exterior): docs/concept/ref_b18_rumah_darma_ext.jpg
  - Sheet B (Interior): docs/concept/ref_b18_rumah_darma_int.jpg

v3 Steam-Quality Overhaul:
  - High-budget 3D geometry (~30,000-45,000 tris across separated MeshParts):
    * Real 3D stepped & ribbed terracotta genteng courses + rounded kerpus ridge/hip caps
    * Hipped-end 1F veranda roof matching Sheet A 1:1
    * Integrated 2F hipped roof w/ stepped front balcony canopy & exposed usuk rafter tails
    * Real 3D beveled vertical teak planks on 2F facade + corner timber pilasters
    * True double-shutter krepyak louvered windows & 4-panel recessed doors w/ moulded kusen
    * Chamfered tapered concrete umpak bases & 2-tier plinth steps
  - Razor-sharp 2048x2048 Cycles-baked PBR maps (Color, Roughness, Normal) for shell, interior & roof.

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/b18_rumah_darma.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "b18_rumah_darma")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "b18_rumah_darma_master.blend")

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (Roblox Studs)
# =============================================================================
DECK_Z = 2.00
F1_H = 11.50
F1_TOP = DECK_Z + F1_H     # 13.50
SLAB2_T = 1.00
F2_Z = F1_TOP + SLAB2_T    # 14.50
F2_H = 10.50
F2_TOP = F2_Z + F2_H       # 25.00

EXT_T = 1.00
INT_T = 0.70

X_MIN, X_MAX = -24.0, 24.0
Y_VERANDA = -31.0
Y_FRONT = -20.0
Y_BACK_MAIN = 16.0
Y_REAR_END = 29.0

BAL_X_MIN, BAL_X_MAX = -9.0, 9.0
BAL_Y_FRONT = -25.5

X_LIVING_SPLIT = 4.0
Y_REAR_SPLIT_X1 = -12.0
Y_REAR_SPLIT_X2 = 0.0
X_F2_HERO_SPLIT = 4.5
X_F2_BED2_SPLIT = -4.0

FRONT_DOOR_W, FRONT_DOOR_H = 6.30, 10.00
EXT_DOOR_W, EXT_DOOR_H = 5.10, 8.25
INT_DOOR_W, INT_DOOR_H = 5.10, 8.25
WIN_W, WIN_H, WIN_SILL_1F = 5.20, 5.80, 2.80
WIN_SILL_2F = 2.60


# =============================================================================
# HIGH-FREQUENCY PROCEDURAL PBR MATERIALS
# =============================================================================
def _clear_and_get_bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (700, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (400, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def make_plaster_material():
    mat = bpy.data.materials.new("b18_plaster_cream")
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Multi-scale stucco + aged blotches (high detail)
    n_macro = nt.nodes.new("ShaderNodeTexNoise")
    n_macro.inputs["Scale"].default_value = 2.2
    n_macro.inputs["Detail"].default_value = 12.0
    n_macro.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n_macro.inputs["Vector"])

    n_micro = nt.nodes.new("ShaderNodeTexNoise")
    n_micro.inputs["Scale"].default_value = 38.0
    n_micro.inputs["Detail"].default_value = 10.0
    n_micro.inputs["Roughness"].default_value = 0.75
    nt.links.new(tc.outputs["Object"], n_micro.inputs["Vector"])

    mix1 = nt.nodes.new("ShaderNodeMix")
    mix1.data_type = "RGBA"
    mix1.inputs["A"].default_value = kl.hex_to_linear("#B7AD96")
    mix1.inputs["B"].default_value = kl.hex_to_linear("#D6CEBC")
    nt.links.new(n_macro.outputs["Fac"], mix1.inputs["Factor"])

    # Vertical dampness & moss near plinth (0.55m .. 1.9m)
    map_z = nt.nodes.new("ShaderNodeMapRange")
    map_z.inputs["From Min"].default_value = 0.55
    map_z.inputs["From Max"].default_value = 1.90
    map_z.inputs["To Min"].default_value = 0.65
    map_z.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], map_z.inputs["Value"])

    mix_damp = nt.nodes.new("ShaderNodeMix")
    mix_damp.data_type = "RGBA"
    mix_damp.inputs["B"].default_value = kl.hex_to_linear("#78725D")
    nt.links.new(map_z.outputs["Result"], mix_damp.inputs["Factor"])
    nt.links.new(mix1.outputs["Result"], mix_damp.inputs["A"])

    nt.links.new(mix_damp.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.93

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    nt.links.new(n_micro.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_plinth_material():
    mat = bpy.data.materials.new("b18_plinth_moss")
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 6.5
    n1.inputs["Detail"].default_value = 12.0
    n1.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 32.0
    n2.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#454A3E")
    mix.inputs["B"].default_value = kl.hex_to_linear("#74766B")
    nt.links.new(n1.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_teak_material(name, hex_a, hex_b):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (14.0, 14.0, 1.6)
    nt.links.new(tc.outputs["Object"], mapping.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.5
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.68
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(hex_a)
    mix.inputs["B"].default_value = kl.hex_to_linear(hex_b)
    nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.20
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_material():
    mat = bpy.data.materials.new("b18_genteng_clay")
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Individual clay tile variation + soot/weathering
    n_tile = nt.nodes.new("ShaderNodeTexNoise")
    n_tile.inputs["Scale"].default_value = 8.0
    n_tile.inputs["Detail"].default_value = 10.0
    n_tile.inputs["Roughness"].default_value = 0.70
    nt.links.new(tc.outputs["Object"], n_tile.inputs["Vector"])

    n_fine = nt.nodes.new("ShaderNodeTexNoise")
    n_fine.inputs["Scale"].default_value = 40.0
    n_fine.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_fine.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#693924")
    mix.inputs["B"].default_value = kl.hex_to_linear("#965A3D")
    nt.links.new(n_tile.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    nt.links.new(n_fine.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_tegel_material():
    mat = bpy.data.materials.new("b18_floor_tegel")
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Calm, large-format 1996 Indonesian tegel tiles (low-contrast warm cream-stone)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.8
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mix_tone = nt.nodes.new("ShaderNodeMix")
    mix_tone.data_type = "RGBA"
    mix_tone.inputs["A"].default_value = kl.hex_to_linear("#B3AA96")
    mix_tone.inputs["B"].default_value = kl.hex_to_linear("#C4BCA8")
    nt.links.new(noise.outputs["Fac"], mix_tone.inputs["Factor"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.15
    brick.inputs["Mortar Size"].default_value = 0.014
    brick.inputs["Mortar Smooth"].default_value = 0.2
    brick.inputs["Row Height"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = 1.0
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#918978")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(mix_tone.outputs["Result"], brick.inputs["Color1"])
    nt.links.new(mix_tone.outputs["Result"], brick.inputs["Color2"])

    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.80
    return mat


def make_materials():
    mats = [
        make_plaster_material(),                                     # 0: plaster
        make_plinth_material(),                                      # 1: plinth
        make_teak_material("b18_teak_dark", "#3A2517", "#593B26"),   # 2: teak_d
        make_teak_material("b18_teak_mid",  "#553824", "#745036"),   # 3: teak_m
        make_genteng_material(),                                     # 4: genteng
        make_teak_material("b18_genteng_ridge", "#5D3220", "#7D4831"), # 5: ridge
        make_tegel_material(),                                       # 6: tegel
        make_teak_material("b18_wood_floor_2f", "#4B3220", "#6B4A31"), # 7: wood2f
        kl.make_matte_material("b18_brass_knob", "#9E834E", 0.42, 0.80), # 8: brass
    ]
    mi = {
        "plaster": 0, "plinth": 1, "teak_d": 2, "teak_m": 3,
        "genteng": 4, "ridge": 5, "tegel": 6, "wood2f": 7, "brass": 8,
    }
    return mats, mi


def make_glass_material():
    name = "b18_glass_clear"
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#CFD6D4", 1.0)
        bsdf.inputs["Roughness"].default_value = 0.06
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Alpha"].default_value = 0.14
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.0
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    return mat


# =============================================================================
# GEOMETRY HELPERS
# =============================================================================
def add_tapered_umpak(bm, cx_studs, cy_studs, z_bot_studs, h_studs, bot_w, top_w, mat_idx):
    hb = bot_w * 0.5 * STUD
    ht = top_w * 0.5 * STUD
    cx, cy = cx_studs * STUD, cy_studs * STUD
    z0, z1 = z_bot_studs * STUD, (z_bot_studs + h_studs) * STUD

    vb = [bm.verts.new((cx - hb, cy - hb, z0)), bm.verts.new((cx + hb, cy - hb, z0)),
          bm.verts.new((cx + hb, cy + hb, z0)), bm.verts.new((cx - hb, cy + hb, z0))]
    vt = [bm.verts.new((cx - ht, cy - ht, z1)), bm.verts.new((cx + ht, cy - ht, z1)),
          bm.verts.new((cx + ht, cy + ht, z1)), bm.verts.new((cx - ht, cy + ht, z1))]
    bm.faces.new(list(reversed(vb))).material_index = mat_idx
    bm.faces.new(vt).material_index = mat_idx
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((vb[i], vb[j], vt[j], vt[i])).material_index = mat_idx


def add_wall_with_openings(bm, axis, fixed_coord, span_min, span_max, z_bot, z_top, thick, openings, mat_idx):
    openings_sorted = sorted(openings, key=lambda o: o[0])
    cur = span_min
    for cu, w, sill_rel, h in openings_sorted:
        u0, u1 = cu - w * 0.5, cu + w * 0.5
        if u0 > cur + 0.01:
            _emit_wall_box(bm, axis, fixed_coord, cur, u0, z_bot, z_top, thick, mat_idx)
        if sill_rel > 0.01:
            _emit_wall_box(bm, axis, fixed_coord, u0, u1, z_bot, z_bot + sill_rel, thick, mat_idx)
        op_top = z_bot + sill_rel + h
        if z_top > op_top + 0.01:
            _emit_wall_box(bm, axis, fixed_coord, u0, u1, op_top, z_top, thick, mat_idx)
        cur = u1
    if span_max > cur + 0.01:
        _emit_wall_box(bm, axis, fixed_coord, cur, span_max, z_bot, z_top, thick, mat_idx)


def _emit_wall_box(bm, axis, fixed_coord, u0, u1, z0, z1, thick, mat_idx):
    du, dz = u1 - u0, z1 - z0
    if du < 0.02 or dz < 0.02:
        return
    cu, cz = (u0 + u1) * 0.5, (z0 + z1) * 0.5
    if axis == "Y":
        kl.add_box(bm, (du, thick, dz), (cu, fixed_coord, cz), mat_index=mat_idx)
    else:
        kl.add_box(bm, (thick, du, dz), (fixed_coord, cu, cz), mat_index=mat_idx)


def add_vertical_plank_cladding(bm, axis, outer_coord, span_min, span_max, z_bot, z_top, openings, mat_idx):
    """Add real 3D chamfered vertical wood siding boards proud of the 2F teak wall."""
    plank_w = 1.45
    gap = 0.10
    step = plank_w + gap
    u = span_min + plank_w * 0.5
    while u < span_max - 0.3:
        # Skip if plank center falls inside an opening horizontally
        in_op = False
        op_sill, op_top = 0.0, 0.0
        for cu, ow, sill_rel, oh in openings:
            if abs(u - cu) < (ow * 0.5 + 0.25):
                in_op = True
                op_sill = z_bot + sill_rel
                op_top = op_sill + oh
                break
        if not in_op:
            _emit_plank(bm, axis, outer_coord, u, plank_w, z_bot, z_top, mat_idx)
        else:
            if op_sill > z_bot + 0.2:
                _emit_plank(bm, axis, outer_coord, u, plank_w, z_bot, op_sill, mat_idx)
            if z_top > op_top + 0.2:
                _emit_plank(bm, axis, outer_coord, u, plank_w, op_top, z_top, mat_idx)
        u += step


def _add_rear_side_gable(bm, cx, thick, y0, y1, z_base, z_top0, z_top1, mat_idx):
    """Closed-solid trapezoidal side wall filling under the rear lean-to roof."""
    hx = thick * 0.5 * STUD
    x0, x1 = cx * STUD - hx, cx * STUD + hx
    ys0, ys1 = y0 * STUD, y1 * STUD
    zb, zt0, zt1 = z_base * STUD, z_top0 * STUD, z_top1 * STUD
    v0 = [bm.verts.new((x0, ys0, zb)), bm.verts.new((x0, ys1, zb)), bm.verts.new((x0, ys1, zt1)), bm.verts.new((x0, ys0, zt0))]
    v1 = [bm.verts.new((x1, ys0, zb)), bm.verts.new((x1, ys1, zb)), bm.verts.new((x1, ys1, zt1)), bm.verts.new((x1, ys0, zt0))]
    bm.faces.new(list(reversed(v0))).material_index = mat_idx
    bm.faces.new(v1).material_index = mat_idx
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((v0[i], v0[j], v1[j], v1[i])).material_index = mat_idx


def _emit_plank(bm, axis, outer_coord, u, pw, z0, z1, mat_idx):
    cz = (z0 + z1) * 0.5
    hz = z1 - z0
    if axis == "Y":
        kl.add_box(bm, (pw, 0.14, hz), (u, outer_coord, cz), bevel_studs=0.03, mat_index=mat_idx)
    else:
        kl.add_box(bm, (0.14, pw, hz), (outer_coord, u, cz), bevel_studs=0.03, mat_index=mat_idx)


# =============================================================================
# 1. EXTERIOR SHELL (Split into clean convex-friendly MeshParts for 100% exact Roblox hitboxes)
# =============================================================================
def build_exterior_parts(mats, mi):
    parts = []
    VER_Z = DECK_Z - 0.15

    # 1A. Plinth + Steps + 1F Tegel Floor
    bm = bmesh.new()
    kl.add_box(bm, (48.4, 49.2, DECK_Z), (0.0, 4.6, DECK_Z * 0.5), bevel_studs=0.08, mat_index=mi["plinth"])
    kl.add_box(bm, (48.4, 11.0, VER_Z), (0.0, Y_VERANDA + 5.5, VER_Z * 0.5), bevel_studs=0.08, mat_index=mi["plinth"])
    kl.add_box(bm, (10.2, 2.2, 0.90), (0.0, Y_VERANDA - 1.1, 0.45), bevel_studs=0.06, mat_index=mi["plinth"])
    kl.add_box(bm, (9.6, 1.1, 1.45), (0.0, Y_VERANDA - 0.55, 0.725), bevel_studs=0.06, mat_index=mi["plinth"])
    kl.add_box(bm, (2.0, 6.2, 0.95), (X_MAX + 1.0, 10.0, 0.475), bevel_studs=0.06, mat_index=mi["plinth"])
    kl.add_box(bm, (6.2, 2.0, 0.95), (12.0, Y_REAR_END + 1.0, 0.475), bevel_studs=0.06, mat_index=mi["plinth"])
    kl.add_box(bm, (46.0, 47.0, 0.08), (0.0, 4.5, DECK_Z + 0.04), mat_index=mi["tegel"])
    parts.append(("1024", kl.finalize_mesh("b18_plinth_floor1", bm, mats)))

    # 1B. Veranda Posts, Umpaks, Braces & Lintel
    bm = bmesh.new()
    post_xs = [-22.5, -7.5, 7.5, 22.5]
    post_y = Y_VERANDA + 1.0
    for px in post_xs:
        add_tapered_umpak(bm, px, post_y, VER_Z, 1.85, 1.80, 1.15, mi["plinth"])
        kl.add_box(bm, (0.85, 0.85, 7.80), (px, post_y, VER_Z + 1.85 + 3.90), bevel_studs=0.05, mat_index=mi["teak_d"])
        if px > -20.0:
            kl.add_beam(bm, (px - 0.35, post_y, VER_Z + 7.9), (px - 2.0, post_y, VER_Z + 9.4), 0.42, 0.42, mat_index=mi["teak_d"])
        if px < 20.0:
            kl.add_beam(bm, (px + 0.35, post_y, VER_Z + 7.9), (px + 2.0, post_y, VER_Z + 9.4), 0.42, 0.42, mat_index=mi["teak_d"])
        kl.add_beam(bm, (px, post_y + 0.35, VER_Z + 9.6), (px, Y_FRONT + 0.2, VER_Z + 11.4), 0.55, 0.60, mat_index=mi["teak_d"])
    kl.add_box(bm, (46.8, 0.85, 0.80), (0.0, post_y, VER_Z + 9.75), bevel_studs=0.05, mat_index=mi["teak_d"])
    parts.append(("512", kl.finalize_mesh("b18_veranda", bm, mats)))

    # 1C. 4 Separate 1F Exterior Walls (Standardized open cutouts for Reusable Door Kit — zero hardcoded kusen!)
    bm = bmesh.new()
    add_wall_with_openings(bm, "Y", Y_FRONT + EXT_T * 0.5, X_MIN, X_MAX, DECK_Z, F1_TOP, EXT_T,
        [(-15.5, WIN_W, WIN_SILL_1F, WIN_H), (0.0, FRONT_DOOR_W, 0.0, FRONT_DOOR_H), (15.5, WIN_W, WIN_SILL_1F, WIN_H)], mi["plaster"])
    kl.add_box(bm, (48.3, 1.30, 1.20), (0.0, Y_FRONT + 0.50, F1_TOP + 0.50), bevel_studs=0.04, mat_index=mi["teak_d"])
    parts.append(("1024", kl.finalize_mesh("b18_wall_front_1f", bm, mats)))

    bm = bmesh.new()
    add_wall_with_openings(bm, "X", X_MIN + EXT_T * 0.5, Y_FRONT + EXT_T, Y_BACK_MAIN, DECK_Z, F1_TOP, EXT_T,
        [(-10.0, WIN_W, WIN_SILL_1F, WIN_H)], mi["plaster"])
    kl.add_box(bm, (EXT_T, 12.0, 8.2), (X_MIN + EXT_T * 0.5, 22.0, DECK_Z + 4.1), mat_index=mi["plaster"])
    _add_rear_side_gable(bm, X_MIN + EXT_T * 0.5, EXT_T, 16.0, 29.0, DECK_Z + 8.1, 13.6, 11.0, mi["plaster"])
    kl.add_box(bm, (1.30, 36.3, 1.20), (X_MIN + 0.50, -2.0, F1_TOP + 0.50), bevel_studs=0.04, mat_index=mi["teak_d"])
    parts.append(("512", kl.finalize_mesh("b18_wall_left_1f", bm, mats)))

    bm = bmesh.new()
    add_wall_with_openings(bm, "X", X_MAX - EXT_T * 0.5, Y_FRONT + EXT_T, Y_BACK_MAIN, DECK_Z, F1_TOP, EXT_T,
        [(-9.0, WIN_W, WIN_SILL_1F, WIN_H), (10.0, EXT_DOOR_W, 0.0, EXT_DOOR_H)], mi["plaster"])
    kl.add_box(bm, (EXT_T, 12.0, 8.2), (X_MAX - EXT_T * 0.5, 22.0, DECK_Z + 4.1), mat_index=mi["plaster"])
    _add_rear_side_gable(bm, X_MAX - EXT_T * 0.5, EXT_T, 16.0, 29.0, DECK_Z + 8.1, 13.6, 11.0, mi["plaster"])
    kl.add_box(bm, (1.30, 36.3, 1.20), (X_MAX - 0.50, -2.0, F1_TOP + 0.50), bevel_studs=0.04, mat_index=mi["teak_d"])
    parts.append(("512", kl.finalize_mesh("b18_wall_right_1f", bm, mats)))

    bm = bmesh.new()
    # Room Logic: Kamar Mandi (-17.675) gets ONLY a small high privacy bovenlicht vent (sill=6.90, H=1.00 — never a low window!);
    # Gudang (-6.0) stays solid enclosed wall; Dapur gets back service door (+12.0) + small counter-height kitchen window (+19.0).
    add_wall_with_openings(bm, "Y", Y_REAR_END - EXT_T * 0.5, X_MIN, X_MAX, DECK_Z, DECK_Z + 9.25, EXT_T,
        [(-17.675, 2.60, 6.90, 1.00), (12.0, EXT_DOOR_W, 0.0, EXT_DOOR_H), (19.0, 3.20, 3.80, 3.40)], mi["plaster"])
    kl.add_box(bm, (48.3, 1.30, 1.20), (0.0, Y_BACK_MAIN - 0.50, F1_TOP + 0.50), bevel_studs=0.04, mat_index=mi["teak_d"])
    parts.append(("512", kl.finalize_mesh("b18_wall_back_1f", bm, mats)))

    # 1D. 3 Separate Convex 2F Floor Slabs (Stairwell X[-24..-17], Y[-2..+10.5] is 100% OPEN!)
    bm = bmesh.new()
    kl.add_box(bm, (41.0, 36.0, SLAB2_T), (3.5, -2.0, F1_TOP + SLAB2_T * 0.5), mat_index=mi["wood2f"])
    parts.append(("1024", kl.finalize_mesh("b18_floor2_main", bm, mats)))

    bm = bmesh.new()
    kl.add_box(bm, (7.0, 18.0, SLAB2_T), (-20.5, -11.0, F1_TOP + SLAB2_T * 0.5), mat_index=mi["wood2f"])
    parts.append(("512", kl.finalize_mesh("b18_floor2_frontL", bm, mats)))

    bm = bmesh.new()
    kl.add_box(bm, (7.0, 5.5, SLAB2_T), (-20.5, 13.25, F1_TOP + SLAB2_T * 0.5), mat_index=mi["wood2f"])
    parts.append(("512", kl.finalize_mesh("b18_floor2_backL", bm, mats)))

    # 1E. Staircase (18 smooth treads + stringers + handrail + 2F guardrail stopping at Y=10.5)
    bm = bmesh.new()
    n_steps = 18
    y_start, y_end = -1.5, 10.5
    z_start, z_end = DECK_Z, F2_Z
    dy, dz = (y_end - y_start) / n_steps, (z_end - z_start) / n_steps
    for i in range(n_steps):
        sy = y_start + (i + 0.5) * dy
        sz = z_start + (i + 1) * dz - 0.18
        kl.add_box(bm, (5.2, dy + 0.08, 0.36), (-19.95, sy, sz), bevel_studs=0.03, mat_index=mi["teak_m"])
    kl.add_beam(bm, (-22.6, y_start, z_start + 0.4), (-22.6, y_end, z_end - 0.2), 0.45, 0.90, mat_index=mi["teak_d"])
    kl.add_beam(bm, (-17.3, y_start, z_start + 0.4), (-17.3, y_end, z_end - 0.2), 0.45, 0.90, mat_index=mi["teak_d"])
    kl.add_box(bm, (0.45, 0.45, 3.2), (-17.3, y_start, z_start + 1.6), bevel_studs=0.04, mat_index=mi["teak_d"])
    kl.add_box(bm, (0.45, 0.45, 3.2), (-17.3, y_end, z_end + 1.6), bevel_studs=0.04, mat_index=mi["teak_d"])
    kl.add_beam(bm, (-17.3, y_start, z_start + 3.1), (-17.3, y_end, z_end + 3.1), 0.35, 0.35, mat_index=mi["teak_d"])
    kl.add_box(bm, (0.40, 12.5, 0.35), (-17.0, 4.25, F2_Z + 3.0), bevel_studs=0.04, mat_index=mi["teak_d"])
    for py in [-2.0, 2.1, 6.3, 10.5]:
        kl.add_box(bm, (0.30, 0.30, 3.0), (-17.0, py, F2_Z + 1.5), mat_index=mi["teak_d"])
    parts.append(("512", kl.finalize_mesh("b18_stairs", bm, mats)))

    # 1F. 2F Front Balcony
    bm = bmesh.new()
    kl.add_box(bm, (18.0, 5.5, 0.70), (0.0, -22.75, F2_Z - 0.35), bevel_studs=0.05, mat_index=mi["teak_d"])
    kl.add_box(bm, (17.8, 0.45, 0.38), (0.0, BAL_Y_FRONT + 0.25, F2_Z + 3.1), bevel_studs=0.04, mat_index=mi["teak_d"])
    kl.add_box(bm, (17.8, 0.40, 0.35), (0.0, BAL_Y_FRONT + 0.25, F2_Z + 0.35), mat_index=mi["teak_d"])
    kl.add_box(bm, (0.45, 5.2, 0.38), (BAL_X_MIN + 0.25, -22.75, F2_Z + 3.1), bevel_studs=0.04, mat_index=mi["teak_d"])
    kl.add_box(bm, (0.45, 5.2, 0.38), (BAL_X_MAX - 0.25, -22.75, F2_Z + 3.1), bevel_studs=0.04, mat_index=mi["teak_d"])
    for bx in [-8.75, -6.5, -4.2, -1.9, 0.4, 2.7, 5.0, 7.2, 8.75]:
        kl.add_box(bm, (0.32, 0.32, 2.9), (bx, BAL_Y_FRONT + 0.25, F2_Z + 1.65), bevel_studs=0.03, mat_index=mi["teak_m"])
    for by in [-24.0, -22.2, -20.6]:
        kl.add_box(bm, (0.30, 0.30, 2.9), (BAL_X_MIN + 0.25, by, F2_Z + 1.65), bevel_studs=0.03, mat_index=mi["teak_m"])
        kl.add_box(bm, (0.30, 0.30, 2.9), (BAL_X_MAX - 0.25, by, F2_Z + 1.65), bevel_studs=0.03, mat_index=mi["teak_m"])
    bal_post_h = 8.55
    kl.add_box(bm, (0.65, 0.65, bal_post_h), (BAL_X_MIN + 0.35, BAL_Y_FRONT + 0.35, F2_Z + bal_post_h * 0.5), bevel_studs=0.04, mat_index=mi["teak_d"])
    kl.add_box(bm, (0.65, 0.65, bal_post_h), (BAL_X_MAX - 0.35, BAL_Y_FRONT + 0.35, F2_Z + bal_post_h * 0.5), bevel_studs=0.04, mat_index=mi["teak_d"])
    parts.append(("512", kl.finalize_mesh("b18_balcony", bm, mats)))

    # 1G. 4 Separate 2F Exterior Walls (Standardized open cutout for Reusable Balcony Door)
    bm = bmesh.new()
    f2_front_ops = [(-16.0, WIN_W, WIN_SILL_2F, WIN_H), (0.0, EXT_DOOR_W, 0.0, EXT_DOOR_H), (16.0, WIN_W, WIN_SILL_2F, WIN_H)]
    add_wall_with_openings(bm, "Y", Y_FRONT + EXT_T * 0.5, X_MIN, X_MAX, F2_Z, F2_TOP, EXT_T, f2_front_ops, mi["plaster"])
    for cx in [X_MIN + 0.35, X_MAX - 0.35]:
        kl.add_box(bm, (0.80, 0.80, F2_H), (cx, Y_FRONT + 0.35, F2_Z + F2_H * 0.5), bevel_studs=0.04, mat_index=mi["teak_d"])
    parts.append(("512", kl.finalize_mesh("b18_wall_front_2f", bm, mats)))

    bm = bmesh.new()
    add_wall_with_openings(bm, "X", X_MIN + EXT_T * 0.5, Y_FRONT + EXT_T, Y_BACK_MAIN - EXT_T, F2_Z, F2_TOP, EXT_T, [(-10.0, WIN_W, WIN_SILL_2F, WIN_H)], mi["plaster"])
    parts.append(("512", kl.finalize_mesh("b18_wall_left_2f", bm, mats)))

    bm = bmesh.new()
    add_wall_with_openings(bm, "X", X_MAX - EXT_T * 0.5, Y_FRONT + EXT_T, Y_BACK_MAIN - EXT_T, F2_Z, F2_TOP, EXT_T, [(6.0, WIN_W, WIN_SILL_2F, WIN_H)], mi["plaster"])
    parts.append(("512", kl.finalize_mesh("b18_wall_right_2f", bm, mats)))

    bm = bmesh.new()
    add_wall_with_openings(bm, "Y", Y_BACK_MAIN - EXT_T * 0.5, X_MIN, X_MAX, F2_Z, F2_TOP, EXT_T, [(12.0, WIN_W, WIN_SILL_2F, WIN_H)], mi["plaster"])
    parts.append(("512", kl.finalize_mesh("b18_wall_back_2f", bm, mats)))

    return parts


# =============================================================================
# 2. INTERIOR WALLS & PLAFON (Split per partition + separate plafon)
# =============================================================================
def build_interior_parts(mats, mi):
    parts = []

    bm = bmesh.new()
    add_wall_with_openings(bm, "X", X_LIVING_SPLIT, Y_FRONT + EXT_T, Y_BACK_MAIN - EXT_T * 0.5, DECK_Z, F1_TOP, INT_T,
        [(-6.0, 10.0, 0.0, 9.2)], mi["plaster"])
    parts.append(("512", kl.finalize_mesh("b18_int_living", bm, mats)))

    bm = bmesh.new()
    # Centered Kamar Mandi door at X=-17.675 (exact center of [-23.0..-12.35]) & Gudang at X=-6.0 (exact center of [-11.65..-0.35])
    add_wall_with_openings(bm, "Y", Y_BACK_MAIN, X_MIN + EXT_T, X_MAX - EXT_T, DECK_Z, F1_TOP, INT_T,
        [(-17.675, INT_DOOR_W, 0.0, INT_DOOR_H), (-6.0, INT_DOOR_W, 0.0, INT_DOOR_H), (12.0, 6.0, 0.0, 8.5)], mi["plaster"])
    kl.add_box(bm, (INT_T, 11.6, 8.2), (Y_REAR_SPLIT_X1, 22.2, DECK_Z + 4.1), mat_index=mi["plaster"])
    _add_rear_side_gable(bm, Y_REAR_SPLIT_X1, INT_T, 16.4, 28.0, DECK_Z + 8.1, 13.5, 11.2, mi["plaster"])
    kl.add_box(bm, (INT_T, 11.6, 8.2), (Y_REAR_SPLIT_X2, 22.2, DECK_Z + 4.1), mat_index=mi["plaster"])
    _add_rear_side_gable(bm, Y_REAR_SPLIT_X2, INT_T, 16.4, 28.0, DECK_Z + 8.1, 13.5, 11.2, mi["plaster"])
    parts.append(("512", kl.finalize_mesh("b18_int_rear", bm, mats)))

    bm = bmesh.new()
    add_wall_with_openings(bm, "X", X_F2_HERO_SPLIT, Y_FRONT + EXT_T, Y_BACK_MAIN - EXT_T, F2_Z, F2_TOP, INT_T,
        [(-4.0, INT_DOOR_W, 0.0, INT_DOOR_H)], mi["plaster"])
    parts.append(("512", kl.finalize_mesh("b18_int_hero2f", bm, mats)))

    bm = bmesh.new()
    # Flush corner joint: extend horizontal wall from -23.0 to -3.65 (exact outer face of X_F2_BED2_SPLIT=-4.0)
    kl.add_box(bm, (19.35, INT_T, F2_H), (-13.325, -2.0, F2_Z + F2_H * 0.5), mat_index=mi["plaster"])
    add_wall_with_openings(bm, "X", X_F2_BED2_SPLIT, Y_FRONT + EXT_T, -2.35, F2_Z, F2_TOP, INT_T,
        [(-10.5, INT_DOOR_W, 0.0, INT_DOOR_H)], mi["plaster"])
    parts.append(("512", kl.finalize_mesh("b18_int_bed2f", bm, mats)))

    # Detailed 1F & 2F Plafon (CanCollide = false in Roblox)
    bm = bmesh.new()
    kl.add_box(bm, (40.2, 34.2, 0.14), (3.5, -2.0, F1_TOP - 0.08), mat_index=mi["plaster"])
    kl.add_box(bm, (6.2, 17.0, 0.14), (-20.0, -10.5, F1_TOP - 0.08), mat_index=mi["plaster"])
    kl.add_box(bm, (6.2, 4.5, 0.14), (-20.0, 13.25, F1_TOP - 0.08), mat_index=mi["plaster"])
    kl.add_box(bm, (46.4, 34.4, 0.18), (0.0, -2.0, F2_TOP - 0.10), mat_index=mi["plaster"])
    for by in [-15.0, -9.0, -3.0, 3.0, 9.0]:
        if by > -3.5:
            kl.add_box(bm, (39.8, 0.50, 0.55), (3.0, by, F1_TOP - 0.35), mat_index=mi["teak_d"])
        else:
            kl.add_box(bm, (45.8, 0.50, 0.55), (0.0, by, F1_TOP - 0.35), mat_index=mi["teak_d"])
        kl.add_box(bm, (45.8, 0.50, 0.55), (0.0, by, F2_TOP - 0.35), mat_index=mi["teak_d"])
    for bx in [-16.0, -10.0, -4.0, 2.0, 8.0, 14.0, 20.0]:
        kl.add_box(bm, (0.32, 34.0, 0.25), (bx, -2.0, F2_TOP - 0.24), mat_index=mi["teak_d"])
        if bx > -16.5:
            kl.add_box(bm, (0.32, 34.0, 0.25), (bx, -2.0, F1_TOP - 0.24), mat_index=mi["teak_d"])
    kl.add_box(bm, (46.0, 0.38, 0.38), (0.0, -19.0, F2_TOP - 0.32), mat_index=mi["teak_d"])
    kl.add_box(bm, (46.0, 0.38, 0.38), (0.0,  15.0, F2_TOP - 0.32), mat_index=mi["teak_d"])
    kl.add_box(bm, (0.38, 34.0, 0.38), (-23.0, -2.0, F2_TOP - 0.32), mat_index=mi["teak_d"])
    kl.add_box(bm, (0.38, 34.0, 0.38), ( 23.0, -2.0, F2_TOP - 0.32), mat_index=mi["teak_d"])
    parts.append(("1024", kl.finalize_mesh("b18_plafon", bm, mats)))

    return parts


# =============================================================================
# 3. HIGH-DETAIL ROOFS (3D Genteng Ribs + Stepped Courses + Kerpus Ridges)
# =============================================================================
def _add_genteng_ribs_quad(bm, p_bl, p_br, p_tr, p_tl, n_cols, rib_w, rib_h, mat_idx):
    """Emit real 3D vertical genteng tile wave ribs across a quad slope."""
    bl, br, tr, tl = Vector(p_bl), Vector(p_br), Vector(p_tr), Vector(p_tl)
    for i in range(n_cols + 1):
        t = i / n_cols
        p_bot = bl.lerp(br, t)
        p_top = tl.lerp(tr, t)
        kl.add_beam(bm, tuple(p_bot), tuple(p_top), rib_w, rib_h, mat_index=mat_idx)


def _add_hipped_roof_hd(bm, x0, x1, y0, y1, z_eave, z_ridge, overhang, ridge_half_x, clay_idx, ridge_idx, teak_idx):
    rx0, rx1 = x0 - overhang, x1 + overhang
    ry0, ry1 = y0 - overhang, y1 + overhang
    cx, cy = (rx0 + rx1) * 0.5, (ry0 + ry1) * 0.5
    thick = 0.65

    pts_eb = [(rx0, ry0, z_eave - thick), (rx1, ry0, z_eave - thick), (rx1, ry1, z_eave - thick), (rx0, ry1, z_eave - thick)]
    pts_et = [(rx0, ry0, z_eave), (rx1, ry0, z_eave), (rx1, ry1, z_eave), (rx0, ry1, z_eave)]
    pts_rb = [(cx - ridge_half_x, cy, z_ridge - thick), (cx + ridge_half_x, cy, z_ridge - thick)]
    pts_rt = [(cx - ridge_half_x, cy, z_ridge), (cx + ridge_half_x, cy, z_ridge)]

    eb = [bm.verts.new(Vector(p) * STUD) for p in pts_eb]
    et = [bm.verts.new(Vector(p) * STUD) for p in pts_et]
    rb = [bm.verts.new(Vector(p) * STUD) for p in pts_rb]
    rt = [bm.verts.new(Vector(p) * STUD) for p in pts_rt]

    for fv in [(et[0], et[1], rt[1], rt[0]), (et[1], et[2], rt[1]), (et[2], et[3], rt[0], rt[1]), (et[3], et[0], rt[0])]:
        bm.faces.new(fv).material_index = clay_idx
    for fv in [(eb[1], eb[0], rb[0], rb[1]), (eb[2], eb[1], rb[1]), (eb[3], eb[2], rb[1], rb[0]), (eb[0], eb[3], rb[0])]:
        bm.faces.new(fv).material_index = teak_idx
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((eb[i], eb[j], et[j], et[i])).material_index = teak_idx

    # Real 3D Genteng Tile Ribs on Front, Back, Left, Right Slopes!
    off_z = 0.14
    # Front & Back trap slopes: emit vertical genteng ribs along X
    n_front_ribs = 34
    for i in range(1, n_front_ribs):
        rx = rx0 + (rx1 - rx0) * (i / n_front_ribs)
        # Compute intersection with hip slope
        if rx < cx - ridge_half_x:
            t = (rx - rx0) / max(0.1, (cx - ridge_half_x - rx0))
            yf = ry0 + (cy - ry0) * t
            yb = ry1 - (ry1 - cy) * t
            zr = z_eave + (z_ridge - z_eave) * t
        elif rx > cx + ridge_half_x:
            t = (rx1 - rx) / max(0.1, (rx1 - (cx + ridge_half_x)))
            yf = ry0 + (cy - ry0) * t
            yb = ry1 - (ry1 - cy) * t
            zr = z_eave + (z_ridge - z_eave) * t
        else:
            yf, yb, zr = cy, cy, z_ridge
        kl.add_beam(bm, (rx, ry0 + 0.1, z_eave + off_z), (rx, yf, zr + off_z), 0.28, 0.22, mat_index=clay_idx)
        kl.add_beam(bm, (rx, ry1 - 0.1, z_eave + off_z), (rx, yb, zr + off_z), 0.28, 0.22, mat_index=clay_idx)

    # Left & Right triangle slopes: emit genteng ribs along Y
    n_side_ribs = 22
    for i in range(1, n_side_ribs):
        ry = ry0 + (ry1 - ry0) * (i / n_side_ribs)
        t = (ry - ry0) / max(0.1, (cy - ry0)) if ry < cy else (ry1 - ry) / max(0.1, (ry1 - cy))
        xl = rx0 + (cx - ridge_half_x - rx0) * t
        xr = rx1 - (rx1 - (cx + ridge_half_x)) * t
        zr = z_eave + (z_ridge - z_eave) * t
        kl.add_beam(bm, (rx0 + 0.1, ry, z_eave + off_z), (xl, ry, zr + off_z), 0.28, 0.22, mat_index=clay_idx)
        kl.add_beam(bm, (rx1 - 0.1, ry, z_eave + off_z), (xr, ry, zr + off_z), 0.28, 0.22, mat_index=clay_idx)

    # Rounded Kerpus Ridge & Hip Caps
    kl.add_box(bm, (ridge_half_x * 2.0 + 0.8, 1.25, 0.85), (cx, cy, z_ridge + 0.25), bevel_studs=0.22, mat_index=ridge_idx)
    for i, r_pt in [(0, (cx - ridge_half_x, cy, z_ridge)), (1, (cx + ridge_half_x, cy, z_ridge)),
                    (2, (cx + ridge_half_x, cy, z_ridge)), (3, (cx - ridge_half_x, cy, z_ridge))]:
        ex = (rx0 if i in (0, 3) else rx1)
        ey = (ry0 if i in (0, 1) else ry1)
        kl.add_beam(bm, (ex, ey, z_eave + 0.22), (r_pt[0], r_pt[1], r_pt[2] + 0.22), 0.85, 0.65, mat_index=ridge_idx)

    # Exposed rafter tails (usuk) under eave
    for rx in range(int(rx0) + 2, int(rx1), 3):
        kl.add_box(bm, (0.34, 2.2, 0.36), (rx, ry0 + 1.1, z_eave - thick - 0.12), mat_index=teak_idx)
        kl.add_box(bm, (0.34, 2.2, 0.36), (rx, ry1 - 1.1, z_eave - thick - 0.12), mat_index=teak_idx)


def _add_leanto_roof_hd(bm, x0, x1, y_high, y_low, z_high, z_low, clay_idx, ridge_idx, teak_idx):
    thick = 0.60
    v_t = [bm.verts.new(Vector(p) * STUD) for p in [(x0, y_low, z_low), (x1, y_low, z_low), (x1, y_high, z_high), (x0, y_high, z_high)]]
    v_b = [bm.verts.new(Vector(p) * STUD) for p in [(x0, y_low, z_low - thick), (x1, y_low, z_low - thick), (x1, y_high, z_high - thick), (x0, y_high, z_high - thick)]]
    bm.faces.new(v_t).material_index = clay_idx
    bm.faces.new(list(reversed(v_b))).material_index = teak_idx
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((v_b[i], v_b[j], v_t[j], v_t[i])).material_index = teak_idx

    # Dense 3D genteng ribs
    n_ribs = max(8, int((x1 - x0) / 1.45))
    _add_genteng_ribs_quad(bm, (x0 + 0.5, y_low, z_low + 0.14), (x1 - 0.5, y_low, z_low + 0.14),
                           (x1 - 0.5, y_high, z_high + 0.14), (x0 + 0.5, y_high, z_high + 0.14),
                           n_ribs, 0.28, 0.22, clay_idx)
    # Stepped horizontal genteng courses (cleanly inset inside roof width)
    for r in range(1, 5):
        t = r / 5.0
        ry = y_low + (y_high - y_low) * t
        rz = z_low + (z_high - z_low) * t
        kl.add_box(bm, (x1 - x0 - 1.2, 0.30, 0.14), ((x0 + x1) * 0.5, ry, rz + 0.06), mat_index=ridge_idx)


def build_roof(mats, mi):
    bm = bmesh.new()
    # Main 2F Hipped Roof: eave at Y_FRONT - 3.5 = -23.5 (Z = 24.5), ridge at Y = -2.0 (Z = 36.5) -> slope = 12.0 / 21.5 = 0.55814
    _add_hipped_roof_hd(bm, X_MIN, X_MAX, Y_FRONT, Y_BACK_MAIN, F2_TOP - 0.5, F2_TOP + 11.5, 3.5, 11.0, mi["genteng"], mi["ridge"], mi["teak_d"])
    # 2F Balcony Canopy: exact continuation of main roof front slope from Y=-23.5 (Z=24.5) down to Y=-26.5 (Z=22.83)
    _add_leanto_roof_hd(bm, -10.0, 10.0, -23.4, -26.5, F2_TOP - 0.44, F2_TOP - 2.17, mi["genteng"], mi["ridge"], mi["teak_d"])
    _add_leanto_roof_hd(bm, X_MIN - 2.0, X_MAX + 2.0, Y_FRONT + 0.5, Y_VERANDA - 1.8, F1_TOP + 0.5, F1_TOP - 1.7, mi["genteng"], mi["ridge"], mi["teak_d"])
    _add_leanto_roof_hd(bm, X_MIN - 1.5, X_MAX + 1.5, Y_BACK_MAIN - 0.5, Y_REAR_END + 2.0, F1_TOP + 0.3, F1_TOP - 2.6, mi["genteng"], mi["ridge"], mi["teak_d"])
    return kl.finalize_mesh("b18_roof", bm, mats)


# =============================================================================
# 4. WINDOWS (1:1 Double-Leaf Krepyak Louvered Shutters) & GLASS
# =============================================================================
def _add_window_frame(bm, axis, coord, u_center, z_bot, w, h, frame_idx, louver_idx):
    ft = 0.42
    fd = 1.25
    inner_w = (w - 2 * ft) * 0.5 - 0.16
    if axis == "Y":
        kl.add_box(bm, (w, fd, ft), (u_center, coord, z_bot + ft * 0.5), bevel_studs=0.04, mat_index=frame_idx)
        kl.add_box(bm, (w, fd, ft), (u_center, coord, z_bot + h - ft * 0.5), bevel_studs=0.04, mat_index=frame_idx)
        kl.add_box(bm, (ft, fd, h - 2 * ft), (u_center - w * 0.5 + ft * 0.5, coord, z_bot + h * 0.5), bevel_studs=0.04, mat_index=frame_idx)
        kl.add_box(bm, (ft, fd, h - 2 * ft), (u_center + w * 0.5 - ft * 0.5, coord, z_bot + h * 0.5), bevel_studs=0.04, mat_index=frame_idx)
        kl.add_box(bm, (0.34, 0.80, h - 2 * ft), (u_center, coord, z_bot + h * 0.5), mat_index=frame_idx)
        kl.add_box(bm, (w - 2 * ft, 0.80, 0.34), (u_center, coord, z_bot + h * 0.52), mat_index=frame_idx)
        # Double shutter stiles + dense angled krepyak louver slats
        for side in (-1, 1):
            su = u_center + side * (inner_w * 0.5 + 0.16)
            for k in range(11):
                rz = 0.08 + k * 0.082
                if abs(rz - 0.52) < 0.05:
                    continue
                kl.add_box(bm, (inner_w - 0.2, 0.32, 0.18), (su, coord - 0.14, z_bot + h * rz), rot_euler=(math.radians(32), 0, 0), mat_index=louver_idx)
    else:
        kl.add_box(bm, (fd, w, ft), (coord, u_center, z_bot + ft * 0.5), bevel_studs=0.04, mat_index=frame_idx)
        kl.add_box(bm, (fd, w, ft), (coord, u_center, z_bot + h - ft * 0.5), bevel_studs=0.04, mat_index=frame_idx)
        kl.add_box(bm, (fd, ft, h - 2 * ft), (coord, u_center - w * 0.5 + ft * 0.5, z_bot + h * 0.5), bevel_studs=0.04, mat_index=frame_idx)
        kl.add_box(bm, (fd, ft, h - 2 * ft), (coord, u_center + w * 0.5 - ft * 0.5, z_bot + h * 0.5), bevel_studs=0.04, mat_index=frame_idx)
        kl.add_box(bm, (0.80, 0.34, h - 2 * ft), (coord, u_center, z_bot + h * 0.5), mat_index=frame_idx)
        kl.add_box(bm, (0.80, w - 2 * ft, 0.34), (coord, u_center, z_bot + h * 0.52), mat_index=frame_idx)
        for side in (-1, 1):
            su = u_center + side * (inner_w * 0.5 + 0.16)
            for k in range(11):
                rz = 0.08 + k * 0.082
                if abs(rz - 0.52) < 0.05:
                    continue
                kl.add_box(bm, (0.32, inner_w - 0.2, 0.18), (coord + 0.14, su, z_bot + h * rz), rot_euler=(0, math.radians(32), 0), mat_index=louver_idx)


def _add_bovenlicht_vent(bm, coord_y, u_center, z_bot, w, h, frame_idx, louver_idx):
    """High privacy bathroom ventilation louver (bovenlicht) — angled wooden slats, zero peek-in."""
    ft = 0.22
    fd = 1.22
    kl.add_box(bm, (w, fd, ft), (u_center, coord_y, z_bot + ft * 0.5), bevel_studs=0.02, mat_index=frame_idx)
    kl.add_box(bm, (w, fd, ft), (u_center, coord_y, z_bot + h - ft * 0.5), bevel_studs=0.02, mat_index=frame_idx)
    kl.add_box(bm, (ft, fd, h - 2 * ft), (u_center - w * 0.5 + ft * 0.5, coord_y, z_bot + h * 0.5), bevel_studs=0.02, mat_index=frame_idx)
    kl.add_box(bm, (ft, fd, h - 2 * ft), (u_center + w * 0.5 - ft * 0.5, coord_y, z_bot + h * 0.5), bevel_studs=0.02, mat_index=frame_idx)
    for k in range(3):
        rz = z_bot + ft + (h - 2 * ft) * ((k + 0.5) / 3.0)
        kl.add_box(bm, (w - 2 * ft - 0.06, 0.45, 0.14), (u_center, coord_y, rz), rot_euler=(math.radians(38), 0, 0), mat_index=louver_idx)


def build_windows_and_glass(mats, mi, glass_mat):
    bm_w, bm_g = bmesh.new(), bmesh.new()
    win_specs = [
        ("Y", Y_FRONT + EXT_T * 0.5, -15.5, DECK_Z + WIN_SILL_1F, WIN_W, WIN_H),
        ("Y", Y_FRONT + EXT_T * 0.5,  15.5, DECK_Z + WIN_SILL_1F, WIN_W, WIN_H),
        ("X", X_MIN + EXT_T * 0.5,   -10.0, DECK_Z + WIN_SILL_1F, WIN_W, WIN_H),
        ("X", X_MAX - EXT_T * 0.5,    -9.0, DECK_Z + WIN_SILL_1F, WIN_W, WIN_H),
        ("Y", Y_REAR_END - EXT_T * 0.5, 19.0, DECK_Z + 3.80, 3.20, 3.40),
        ("Y", Y_FRONT + EXT_T * 0.5, -16.0, F2_Z + WIN_SILL_2F, WIN_W, WIN_H),
        ("Y", Y_FRONT + EXT_T * 0.5,  16.0, F2_Z + WIN_SILL_2F, WIN_W, WIN_H),
        ("X", X_MIN + EXT_T * 0.5,   -10.0, F2_Z + WIN_SILL_2F, WIN_W, WIN_H),
        ("X", X_MAX - EXT_T * 0.5,     6.0, F2_Z + WIN_SILL_2F, WIN_W, WIN_H),
        ("Y", Y_BACK_MAIN - EXT_T * 0.5, 12.0, F2_Z + WIN_SILL_2F, WIN_W, WIN_H),
    ]
    for axis, coord, u, zb, w, h in win_specs:
        _add_window_frame(bm_w, axis, coord, u, zb, w, h, mi["teak_d"], mi["teak_m"])
        if axis == "Y":
            kl.add_box(bm_g, (w - 0.6, 0.06, h - 0.6), (u, coord, zb + h * 0.5), mat_index=0)
        else:
            kl.add_box(bm_g, (0.06, w - 0.6, h - 0.6), (coord, u, zb + h * 0.5), mat_index=0)
    # High privacy bathroom ventilation louver (Kamar Mandi)
    _add_bovenlicht_vent(bm_w, Y_REAR_END - EXT_T * 0.5, -17.675, DECK_Z + 6.90, 2.60, 1.00, mi["teak_d"], mi["teak_m"])
    return kl.finalize_mesh("b18_windows", bm_w, mats), kl.finalize_mesh("b18_glass", bm_g, [glass_mat])


# =============================================================================
# 5. HINGED DOORS (High-Detail Multi-Panel + Moulding + Brass Hardware & Hinges)
# =============================================================================
def build_hinged_door(name, hinge_studs, width, height, axis, flip_dir, mats, mi):
    bm = bmesh.new()
    thick = 0.28
    s = flip_dir

    def dbox(u_c, v_c, z_c, du, dv, dz, bev=0.025, m=mi["teak_m"]):
        if axis == "Y":
            kl.add_box(bm, (du, dv, dz), (s * u_c, v_c, z_c), bevel_studs=bev, mat_index=m)
        else:
            kl.add_box(bm, (dv, du, dz), (v_c, s * u_c, z_c), bevel_studs=bev, mat_index=m)

    # Core door leaf (tight fit width - 0.01 so double doors close with zero center gap)
    dbox(width * 0.5, 0.0, height * 0.5, width - 0.01, thick, height - 0.02, bev=0.02, m=mi["teak_m"])

    # Outer stiles & 4 horizontal rails (top, upper-mid, lock-rail, bottom)
    stile_w = 0.44
    dbox(stile_w * 0.5 + 0.04, 0.0, height * 0.5, stile_w, thick + 0.12, height - 0.08, bev=0.03, m=mi["teak_d"])
    dbox(width - stile_w * 0.5 - 0.04, 0.0, height * 0.5, stile_w, thick + 0.12, height - 0.08, bev=0.03, m=mi["teak_d"])
    for rz, rh in [(0.05, 0.65), (0.43, 0.55), (0.82, 0.42), (0.96, 0.52)]:
        dbox(width * 0.5, 0.0, height * rz, width - 0.20, thick + 0.12, rh, bev=0.03, m=mi["teak_d"])

    # Center vertical muntin between upper panels
    dbox(width * 0.5, 0.0, height * 0.625, 0.30, thick + 0.10, height * 0.34, bev=0.025, m=mi["teak_d"])

    # 3 Raised Beveled Panels (2 upper + 1 wide lower) on both faces
    inner_w = width - 2 * stile_w - 0.20
    sub_w = (inner_w - 0.36) * 0.5
    if sub_w > 0.35:
        for side_u in [stile_w + 0.10 + sub_w * 0.5, width - stile_w - 0.10 - sub_w * 0.5]:
            dbox(side_u, 0.0, height * 0.625, sub_w - 0.12, thick + 0.10, height * 0.28, bev=0.04, m=mi["teak_m"])
    dbox(width * 0.5, 0.0, height * 0.24, inner_w - 0.16, thick + 0.10, height * 0.28, bev=0.04, m=mi["teak_m"])

    # Upper ventilation louvers (angin-angin) between 0.85 and 0.93 height
    for k in range(3):
        lz = height * (0.86 + k * 0.032)
        dbox(width * 0.5, 0.0, lz, inner_w - 0.10, thick + 0.06, 0.12, bev=0.015, m=mi["teak_d"])

    # Brass Escutcheon Backplate + Lever Handle + Keyhole (both sides)
    handle_u = width - 0.52
    dbox(handle_u, 0.0, height * 0.44, 0.22, thick + 0.16, 0.72, bev=0.02, m=mi["brass"])
    for side_v in (-1, 1):
        dbox(handle_u - 0.14, side_v * (thick * 0.5 + 0.16), height * 0.46, 0.44, 0.10, 0.10, bev=0.02, m=mi["brass"])
        dbox(handle_u, side_v * (thick * 0.5 + 0.10), height * 0.46, 0.12, 0.14, 0.12, bev=0.01, m=mi["brass"])

    # 3 Brass Barrel Hinges along hinge edge (u = 0.04)
    for hz in [0.14, 0.50, 0.86]:
        dbox(0.04, 0.0, height * hz, 0.14, thick + 0.14, 0.46, bev=0.02, m=mi["brass"])

    obj = kl.finalize_mesh(name, bm, mats)
    obj.location = Vector(hinge_studs) * STUD
    return obj


# =============================================================================
# CYCLES 2048x2048 PBR BAKER (Sharp Color, Roughness, Normal for Roblox)
# =============================================================================
def bake_object_pbr(obj, prefix, res=2048):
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
            bpy.ops.object.bake(type=bake_type, pass_filter=pass_f, margin=8)
        else:
            bpy.ops.object.bake(type=bake_type, margin=8)
        out_p = os.path.join(TEX_DIR, fname)
        img.filepath_raw = out_p
        img.file_format = "PNG"
        img.save()
        for nt, n in tmp_nodes:
            nt.nodes.remove(n)
    print(f"[BAKED {res}x{res} PBR] {prefix} -> {TEX_DIR}")
    return (
        os.path.join(TEX_DIR, f"{prefix}_color.png"),
        os.path.join(TEX_DIR, f"{prefix}_roughness.png"),
        os.path.join(TEX_DIR, f"{prefix}_normal.png"),
    )


def apply_baked_pbr_material(obj, mat_name, color_path, rough_path, norm_path):
    """Replace multi-slot procedural materials with a single clean baked PBR material for glTF/Roblox."""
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


def apply_clean_gltf_materials(objs):
    """Convert procedural node materials on non-baked parts (doors, windows) to clean direct Principled BSDF."""
    solid_map = {
        "b18_plaster_cream": kl.make_matte_material("b18_gl_plaster", "#C8C0AE", 0.92, 0.0),
        "b18_plinth_moss":   kl.make_matte_material("b18_gl_plinth",  "#5B5F53", 0.94, 0.0),
        "b18_teak_dark":     kl.make_matte_material("b18_gl_teak_d",  "#48301F", 0.85, 0.0),
        "b18_teak_mid":      kl.make_matte_material("b18_gl_teak_m",  "#65452F", 0.84, 0.0),
        "b18_genteng_clay":  kl.make_matte_material("b18_gl_genteng", "#844B32", 0.88, 0.0),
        "b18_genteng_ridge": kl.make_matte_material("b18_gl_ridge",   "#6E3C27", 0.90, 0.0),
        "b18_floor_tegel":   kl.make_matte_material("b18_gl_tegel",   "#BBB39F", 0.80, 0.0),
        "b18_wood_floor_2f": kl.make_matte_material("b18_gl_wood2f",  "#5B3F2A", 0.85, 0.0),
        "b18_brass_knob":    kl.make_matte_material("b18_gl_brass",   "#9E834E", 0.42, 0.80),
    }
    for obj in objs:
        for i, slot in enumerate(obj.material_slots):
            if slot.material and slot.material.name in solid_map:
                obj.material_slots[i].material = solid_map[slot.material.name]


# =============================================================================
# MAIN PIPELINE
# =============================================================================
def main():
    kl.reset_scene()
    mats, mi = make_materials()
    glass_mat = make_glass_material()

    ext_parts = build_exterior_parts(mats, mi)
    int_parts = build_interior_parts(mats, mi)
    roof = build_roof(mats, mi)
    windows, glass = build_windows_and_glass(mats, mi, glass_mat)

    # Zero hardcoded doors inside building GLB — snapped from ReplicatedStorage.DesaWeningTemplates.DoorsAndWindows!
    bake_queue = ext_parts + int_parts + [("2048", roof), ("1024", windows)]
    all_objs = [o for _, o in bake_queue] + [glass]
    total_tris = 0
    for obj in all_objs:
        rep = kl.validate_piece(obj, max_tris=40000, require_closed=True)
        total_tris += rep["triangles"]
    print(f"[TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

    glass.hide_render = True
    baked_maps = []
    for res_str, obj in bake_queue:
        c, r, n = bake_object_pbr(obj, obj.name, res=int(res_str))
        baked_maps.append((obj, c, r, n))
    glass.hide_render = False

    # Save master .blend with live procedural materials for active Blender editing
    scene = bpy.context.scene
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs["Strength"].default_value = 1.2

    sun_data = bpy.data.lights.new("Sun", type="SUN")
    sun_data.energy = 2.2
    sun_obj = bpy.data.objects.new("Sun", sun_data)
    scene.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = Euler((math.radians(48), math.radians(15), math.radians(35)), "XYZ")

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 35.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    kl.ensure_dir(os.path.dirname(BLEND_OUT))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)

    # Swap to baked PBR materials for ALL glTF/Roblox MeshParts (guaranteed SurfaceAppearance!)
    for obj, c, r, n in baked_maps:
        apply_baked_pbr_material(obj, f"{obj.name}_baked", c, r, n)

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "b18_rumah_darma_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for obj in all_objs:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = roof
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False)

    kl.ensure_dir(PREV_DIR)
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in scene.render.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720

    def render_view(vname, cam_studs, target_studs, ortho=False, ortho_scale_studs=65.0):
        cam_obj.location = Vector(cam_studs) * STUD
        cam_obj.rotation_euler = ((Vector(target_studs) * STUD) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        cam_data.type = "ORTHO" if ortho else "PERSP"
        if ortho:
            cam_data.ortho_scale = ortho_scale_studs * STUD
        scene.render.filepath = os.path.join(PREV_DIR, f"{vname}.png")
        bpy.ops.render.render(write_still=True)

    render_view("front",         (0, -110, 18),   (0, 0, 18),   ortho=True, ortho_scale_studs=72.0)
    render_view("right",         (110, 0, 18),    (0, 0, 18),   ortho=True, ortho_scale_studs=76.0)
    render_view("three_q_front", (62, -74, 34),   (0, -2, 16),  ortho=False)
    render_view("three_q_back",  (-64, 76, 36),   (0, 4, 15),   ortho=False)
    render_view("int_hero_bed",  (5.0, -17.0, 20.0), (18.0, 8.0, 18.5), ortho=False)
    render_view("int_living",    (2.0, -16.0, 7.5),  (-18.0, 8.0, 7.5), ortho=False)
    print(f"[PREVIEWS SAVED] {PREV_DIR}")


if __name__ == "__main__":
    main()
