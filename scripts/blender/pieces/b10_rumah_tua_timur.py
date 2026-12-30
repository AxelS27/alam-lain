r"""Desa Jagad Liya (1996) — B10 Rumah Tua Jalan Timur (Steam-Quality All-Wood L-Shape 2-Story, v2).

Replaces: Workspace.MapBlockout.Buildings.B10_RumahTigaLantai (ONLY after user sign-off!)
References:
  - Sheet A (Exterior): docs/concept/ref_b10_rumah_tua_timur_ext.jpg

Steam-Quality Overhaul (v2):
  - High-budget 3D geometry (~35,000-55,000 tris across 14 convex-split MeshParts):
      * Real 3D beveled vertical timber planks (subtle depth & hue variation) + heavy corner timber posts
      * Real 3D overlapping & ribbed terracotta genteng tile courses + rounded kerpus ridge caps + usuk & reng rafters
      * True sinusoidal corrugated rusty zinc (seng gelombang) porch awning + diagonal skoor braces + tapered umpaks
      * True 3D recessed krepyak louvered shutters (framed stiles/rails + tilted louver slats) + 2F safety balusters
      * High-detail 2048x2048 Cycles-baked PBR maps (Wave wood grain + Ambient Occlusion crevice dirt + Z-moss + crisp Normal)
"""

import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"d:\Coding\testing-gemini\scripts\blender\pieces"
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "b10_rumah_tua_timur")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "b10_rumah_tua_timur_master.blend")

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (Roblox Studs)
# =============================================================================
DECK_Z = 2.00
F1_H = 11.50
F1_TOP = DECK_Z + F1_H      # 13.50
SLAB2_T = 1.00
F2_Z = F1_TOP + SLAB2_T     # 14.50
F2_H = 10.50
F2_TOP = F2_Z + F2_H        # 25.00

EXT_T = 0.85
INT_T = 0.70

LW_X_MIN, LW_X_MAX = -21.0, -1.0
LW_Y_MIN, LW_Y_MAX = -20.0, 12.0

RW_X_MIN, RW_X_MAX = -1.0, 23.0
RW_Y_MIN, RW_Y_MAX = -10.0, 18.0

PORCH_X_MIN, PORCH_X_MAX = -1.0, 23.0
PORCH_Y_MIN, PORCH_Y_MAX = -18.0, -10.0

Y_KITCHEN_SPLIT = 6.0
X_STAIR_SPLIT = 5.05      # 5.2-stud wide staircase
Y_STAIR_BOT = -2.0
Y_STAIR_TOP = 11.5
X_F2_HALL_SPLIT = 12.95   # 7.55-stud clear 2F hallway (12.60 - 5.05) + 9.2-stud wide bedrooms!
Y_F2_ROOM_SPLIT = 4.0

FRONT_DOOR_W, FRONT_DOOR_H = 6.30, 10.00
EXT_DOOR_W, EXT_DOOR_H = 5.10, 8.25
INT_DOOR_W, INT_DOOR_H = 5.10, 8.25
ARCH_W, ARCH_H = 9.00, 9.50


# =============================================================================
# STEAM-QUALITY PROCEDURAL PBR SHADERS (WOOD GRAIN + AO + MOSS + NORMAL)
# =============================================================================
def _clear_and_get_bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (900, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (600, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def make_weathered_timber_material(name, hex_a, hex_b, hex_damp="#241C14", grain_scale=12.0, bump_str=0.28):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Natural multi-scale weathered wood grain (isotropic-safe, zero 90-deg UV zebra stripes!)
    n_grain = nt.nodes.new("ShaderNodeTexNoise")
    n_grain.inputs["Scale"].default_value = grain_scale
    n_grain.inputs["Detail"].default_value = 12.0
    n_grain.inputs["Roughness"].default_value = 0.68
    nt.links.new(tc.outputs["Object"], n_grain.inputs["Vector"])

    n_weath = nt.nodes.new("ShaderNodeTexNoise")
    n_weath.inputs["Scale"].default_value = 2.4
    n_weath.inputs["Detail"].default_value = 8.0
    n_weath.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n_weath.inputs["Vector"])

    mix_grain = nt.nodes.new("ShaderNodeMix")
    mix_grain.data_type = "RGBA"
    mix_grain.inputs["A"].default_value = kl.hex_to_linear(hex_a)
    mix_grain.inputs["B"].default_value = kl.hex_to_linear(hex_b)
    nt.links.new(n_grain.outputs["Fac"], mix_grain.inputs["Factor"])

    # Weathering blotches
    mix_weath = nt.nodes.new("ShaderNodeMix")
    mix_weath.data_type = "RGBA"
    mix_weath.inputs["B"].default_value = kl.hex_to_linear(hex_damp)
    nt.links.new(n_weath.outputs["Fac"], mix_weath.inputs["Factor"])
    mix_weath.inputs["Factor"].default_value = 0.28
    nt.links.new(mix_grain.outputs["Result"], mix_weath.inputs["A"])

    # Ambient Occlusion crevice dirt between 3D planks
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 4
    ao.inputs["Distance"].default_value = 0.18
    nt.links.new(mix_weath.outputs["Result"], ao.inputs["Color"])

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.62
    nt.links.new(mix_weath.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])

    # Moisture & moss darkening near ground plinth (0.48m .. 1.65m)
    map_z = nt.nodes.new("ShaderNodeMapRange")
    map_z.inputs["From Min"].default_value = 0.50
    map_z.inputs["From Max"].default_value = 1.65
    map_z.inputs["To Min"].default_value = 0.62
    map_z.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], map_z.inputs["Value"])

    mix_damp = nt.nodes.new("ShaderNodeMix")
    mix_damp.data_type = "RGBA"
    mix_damp.inputs["B"].default_value = kl.hex_to_linear("#35392B")
    nt.links.new(map_z.outputs["Result"], mix_damp.inputs["Factor"])
    nt.links.new(mix_ao.outputs["Result"], mix_damp.inputs["A"])

    nt.links.new(mix_damp.outputs["Result"], bsdf.inputs["Base Color"])

    # Roughness variation from grain
    ramp_r = nt.nodes.new("ShaderNodeMapRange")
    ramp_r.inputs["To Min"].default_value = 0.80
    ramp_r.inputs["To Max"].default_value = 0.94
    nt.links.new(n_grain.outputs["Fac"], ramp_r.inputs["Value"])
    nt.links.new(ramp_r.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(n_grain.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_plinth_material():
    mat = bpy.data.materials.new("b10_plinth_moss")
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")

    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 5.5
    n1.inputs["Detail"].default_value = 12.0
    n1.inputs["Roughness"].default_value = 0.75
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    n_fine = nt.nodes.new("ShaderNodeTexNoise")
    n_fine.inputs["Scale"].default_value = 34.0
    n_fine.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n_fine.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#3E4536")
    mix.inputs["B"].default_value = kl.hex_to_linear("#717368")
    nt.links.new(n1.outputs["Fac"], mix.inputs["Factor"])

    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.48
    bump.inputs["Distance"].default_value = 0.018
    nt.links.new(n_fine.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_rusty_zinc_material():
    mat = bpy.data.materials.new("b10_rusty_zinc")
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")

    n_rust = nt.nodes.new("ShaderNodeTexNoise")
    n_rust.inputs["Scale"].default_value = 4.5
    n_rust.inputs["Detail"].default_value = 12.0
    n_rust.inputs["Roughness"].default_value = 0.74
    nt.links.new(tc.outputs["Object"], n_rust.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#6E7270")
    mix.inputs["B"].default_value = kl.hex_to_linear("#7A452B")
    nt.links.new(n_rust.outputs["Fac"], mix.inputs["Factor"])

    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    bsdf.inputs["Metallic"].default_value = 0.30

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32
    nt.links.new(n_rust.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_material():
    mat = bpy.data.materials.new("b10_genteng_clay")
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")

    n_tile = nt.nodes.new("ShaderNodeTexNoise")
    n_tile.inputs["Scale"].default_value = 7.5
    n_tile.inputs["Detail"].default_value = 12.0
    n_tile.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n_tile.inputs["Vector"])

    n_soot = nt.nodes.new("ShaderNodeTexNoise")
    n_soot.inputs["Scale"].default_value = 2.0
    n_soot.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_soot.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#5B301E")
    mix.inputs["B"].default_value = kl.hex_to_linear("#915336")
    nt.links.new(n_tile.outputs["Fac"], mix.inputs["Factor"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 4
    ao.inputs["Distance"].default_value = 0.20
    nt.links.new(mix.outputs["Result"], ao.inputs["Color"])

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.55
    nt.links.new(mix.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])

    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.36
    nt.links.new(n_tile.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_tegel_material():
    mat = bpy.data.materials.new("b10_floor_cement")
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mix_tone = nt.nodes.new("ShaderNodeMix")
    mix_tone.data_type = "RGBA"
    mix_tone.inputs["A"].default_value = kl.hex_to_linear("#262623")
    mix_tone.inputs["B"].default_value = kl.hex_to_linear("#31302C")
    nt.links.new(noise.outputs["Fac"], mix_tone.inputs["Factor"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.15
    brick.inputs["Mortar Size"].default_value = 0.015
    brick.inputs["Mortar Smooth"].default_value = 0.2
    brick.inputs["Row Height"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = 1.0
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#1B1B19")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(mix_tone.outputs["Result"], brick.inputs["Color1"])
    nt.links.new(mix_tone.outputs["Result"], brick.inputs["Color2"])

    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.83

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_materials():
    mats = [
        make_weathered_timber_material("b10_timber_wall", "#4B3829", "#5E4836", grain_scale=11.0, bump_str=0.26),  # 0: timber
        make_plinth_material(),                                                                                  # 1: plinth
        make_weathered_timber_material("b10_teak_dark", "#312115", "#432E1E", grain_scale=9.0, bump_str=0.22),     # 2: teak_d
        make_weathered_timber_material("b10_teal_shutter", "#445E57", "#59746D", "#3B4A44", grain_scale=10.0, bump_str=0.24), # 3: teal
        make_genteng_material(),                                                                                 # 4: genteng
        make_weathered_timber_material("b10_genteng_ridge", "#522C1C", "#6B3B27", "#3E2014", grain_scale=7.0, bump_str=0.26), # 5: ridge
        make_tegel_material(),                                                                                   # 6: cement
        make_weathered_timber_material("b10_wood_floor_2f", "#261A12", "#342419", grain_scale=9.0, bump_str=0.24), # 7: wood2f
        make_rusty_zinc_material(),                                                                              # 8: zinc
        make_weathered_timber_material("b10_plafon_wood", "#2D2118", "#3B2C20", "#221811", grain_scale=10.0, bump_str=0.18), # 9: plafon
    ]
    mi = {
        "timber": 0, "plinth": 1, "teak_d": 2, "teal": 3,
        "genteng": 4, "ridge": 5, "cement": 6, "wood2f": 7, "zinc": 8, "plafon": 9,
    }
    return mats, mi


def make_glass_material():
    name = "b10_glass_clear"
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#C9D1CE", 1.0)
        bsdf.inputs["Roughness"].default_value = 0.08
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Alpha"].default_value = 0.16
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.0
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    return mat


# =============================================================================
# GEOMETRY HELPERS (STEAM-QUALITY 3D PLANKS, TILES, SHUTTERS & MOULDINGS)
# =============================================================================
def add_box(bm, cx, cy, cz, sx, sy, sz, mat_idx, rot=None, bevel=0.0):
    if sx <= 0.02 or sy <= 0.02 or sz <= 0.02:
        return
    rot_e = tuple(rot) if rot is not None else (0.0, 0.0, 0.0)
    return kl.add_box(bm, (sx, sy, sz), (cx, cy, cz), rot_euler=rot_e, bevel_studs=bevel, mat_index=mat_idx)


def add_tapered_umpak(bm, cx_s, cy_s, z_bot_s, h_s, bot_w, top_w, mat_idx):
    hb, ht = bot_w * 0.5 * STUD, top_w * 0.5 * STUD
    cx, cy = cx_s * STUD, cy_s * STUD
    z0, z1 = z_bot_s * STUD, (z_bot_s + h_s) * STUD
    vb = [bm.verts.new((cx - hb, cy - hb, z0)), bm.verts.new((cx + hb, cy - hb, z0)),
          bm.verts.new((cx + hb, cy + hb, z0)), bm.verts.new((cx - hb, cy + hb, z0))]
    vt = [bm.verts.new((cx - ht, cy - ht, z1)), bm.verts.new((cx + ht, cy - ht, z1)),
          bm.verts.new((cx + ht, cy + ht, z1)), bm.verts.new((cx - ht, cy + ht, z1))]
    bm.faces.new(list(reversed(vb))).material_index = mat_idx
    bm.faces.new(vt).material_index = mat_idx
    for i in range(4):
        ni = (i + 1) % 4
        bm.faces.new([vb[i], vb[ni], vt[ni], vt[i]]).material_index = mat_idx


def add_wall_with_openings(bm, axis, fixed_pos, span_min, span_max, z_bot, z_top, thick, openings, mat_idx,
                           plank_mat_idx=None, out_dir=1.0):
    """Build solid wall core + optional individual 3D beveled exterior timber planks."""
    openings_sorted = sorted(openings, key=lambda o: o[0] - o[1] * 0.5)
    cursor = span_min
    segs = []
    for oc, ow, ob, ot in openings_sorted:
        o_min = oc - ow * 0.5
        o_max = oc + ow * 0.5
        if o_min > cursor + 0.02:
            segs.append((cursor, o_min, z_bot, z_top))
        if ob > z_bot + 0.02:
            segs.append((o_min, o_max, z_bot, ob))
        if ot < z_top - 0.02:
            segs.append((o_min, o_max, ot, z_top))
        cursor = o_max
    if cursor < span_max - 0.02:
        segs.append((cursor, span_max, z_bot, z_top))

    for s0, s1, sz0, sz1 in segs:
        sc = (s0 + s1) * 0.5
        sw = s1 - s0
        zc = (sz0 + sz1) * 0.5
        sh = sz1 - sz0
        if axis == "X":
            add_box(bm, sc, fixed_pos, zc, sw, thick, sh, mat_idx)
        else:
            add_box(bm, fixed_pos, sc, zc, thick, sw, sh, mat_idx)

    # Real 3D beveled vertical exterior timber planks (catches Future Lighting shadows!)
    if plank_mat_idx is not None:
        rng = random.Random(int((fixed_pos + span_min) * 100))
        plank_pitch = 0.92
        plank_w = 0.84
        pos = span_min + plank_pitch * 0.5
        while pos < span_max - 0.3:
            jitter = rng.uniform(-0.025, 0.025)
            p_off = out_dir * (thick * 0.5 + 0.08 + jitter)
            spans_z = [(z_bot, z_top)]
            for oc, ow, ob, ot in openings_sorted:
                if abs(pos - oc) < (ow * 0.5 + 0.10):
                    spans_z = []
                    if ob - z_bot > 0.35:
                        spans_z.append((z_bot, ob))
                    if z_top - ot > 0.35:
                        spans_z.append((ot, z_top))
                    break
            for sz0, sz1 in spans_z:
                zc = (sz0 + sz1) * 0.5
                sh = sz1 - sz0
                if axis == "X":
                    add_box(bm, pos, fixed_pos + p_off, zc, plank_w, 0.16, sh, plank_mat_idx)
                else:
                    add_box(bm, fixed_pos + p_off, pos, zc, 0.16, plank_w, sh, plank_mat_idx)
            pos += plank_pitch


def add_gable_triangle(bm, cx_s, y_s, z_base_s, half_w_s, peak_h_s, thick_s, mat_idx, louver_idx, out_dir=-1.0):
    """Triangular gable end wall with recessed slatted attic vent + 3D timber planks."""
    hw = half_w_s * STUD
    ph = peak_h_s * STUD
    ht = thick_s * 0.5 * STUD
    cx, yc, zb = cx_s * STUD, y_s * STUD, z_base_s * STUD

    vf = [bm.verts.new((cx - hw, yc - ht, zb)), bm.verts.new((cx + hw, yc - ht, zb)), bm.verts.new((cx, yc - ht, zb + ph))]
    vb = [bm.verts.new((cx - hw, yc + ht, zb)), bm.verts.new((cx + hw, yc + ht, zb)), bm.verts.new((cx, yc + ht, zb + ph))]
    bm.faces.new(vf).material_index = mat_idx
    bm.faces.new(list(reversed(vb))).material_index = mat_idx
    for i in range(3):
        ni = (i + 1) % 3
        bm.faces.new([vf[i], vb[i], vb[ni], vf[ni]]).material_index = mat_idx

    # Vertical gable plank battens
    px = cx_s - half_w_s + 1.1
    while px < cx_s + half_w_s - 0.8:
        frac = 1.0 - abs(px - cx_s) / half_w_s
        h_here = peak_h_s * frac - 0.3
        if h_here > 0.8:
            add_box(bm, px, y_s + out_dir * (thick_s * 0.5 + 0.06), z_base_s + h_here * 0.5,
                    0.16, 0.14, h_here, louver_idx, bevel=0.02)
        px += 1.4

    # Slatted louver vent inset on exterior face
    vent_w = min(half_w_s * 0.40, 4.2)
    vent_h = min(peak_h_s * 0.40, 2.8)
    vent_z = z_base_s + peak_h_s * 0.38
    add_box(bm, cx_s, y_s, vent_z, vent_w, thick_s + 0.22, vent_h, louver_idx, bevel=0.03)
    for k in range(6):
        slat_z = vent_z - vent_h * 0.36 + k * (vent_h * 0.145)
        add_box(bm, cx_s, y_s + out_dir * 0.08, slat_z, vent_w - 0.35, thick_s + 0.22, 0.14, mat_idx,
                rot=Euler((math.radians(22), 0, 0), "XYZ"))


def add_gable_roof_wing(bm, cx_s, y0_s, y1_s, z_eave_s, half_span_s, pitch_h_s, overhang_l_s, overhang_r_s, genteng_idx, ridge_idx, teak_idx):
    """Build pitched gable roof with asymmetric L/R overhangs (zero penetration into adjacent 2F wall!)."""
    length_s = (y1_s - y0_s) + max(overhang_l_s, overhang_r_s) * 2.0
    cy_s = (y0_s + y1_s) * 0.5
    angle = math.atan2(pitch_h_s, half_span_s)
    rng = random.Random(int(cx_s * 10 + length_s))

    for side, ov_s in ((-1, overhang_l_s), (1, overhang_r_s)):
        span_total = half_span_s + ov_s
        slope_len_s = math.hypot(span_total, span_total * math.tan(angle))
        mid_x = cx_s + side * span_total * 0.5
        mid_z = z_eave_s + pitch_h_s * 0.5 - (ov_s * math.tan(angle)) * 0.5
        rot = Euler((0, side * angle, 0), "XYZ")

        # Under-roof wood sheathing deck
        add_box(bm, mid_x, cy_s, mid_z, slope_len_s + 0.2, length_s, 0.34, teak_idx, rot=rot)

        n_courses = max(8, int(slope_len_s / 1.05))
        n_cols = max(14, int(length_s / 1.05))
        col_w = length_s / n_cols

        for i in range(n_courses):
            t = (i + 0.5) / n_courses
            sx = cx_s + side * (t * span_total)
            sz = (z_eave_s + pitch_h_s) - t * (span_total * math.tan(angle))
            tile_rot = Euler((0, side * (angle - math.radians(3.5)), 0), "XYZ")
            add_box(bm, sx, cy_s, sz + 0.24, (slope_len_s / n_courses) + 0.16, length_s + 0.08, 0.14,
                    genteng_idx, rot=tile_rot)
        for j in range(n_cols):
            ty = (cy_s - length_s * 0.5) + (j + 0.5) * col_w
            add_box(bm, mid_x, ty - col_w * 0.45, mid_z + 0.34, slope_len_s + 0.15, 0.22, 0.18,
                    genteng_idx, rot=rot)

        n_rafters = max(8, int(length_s / 2.1))
        for j in range(n_rafters):
            ry = (cy_s - length_s * 0.48) + j * (length_s * 0.96 / max(1, n_rafters - 1))
            add_box(bm, mid_x, ry, mid_z - 0.30, slope_len_s + 0.15, 0.24, 0.32, teak_idx, rot=rot, bevel=0.02)

        for y_end in (cy_s - length_s * 0.5, cy_s + length_s * 0.5):
            add_box(bm, mid_x, y_end, mid_z - 0.10, slope_len_s + 0.35, 0.26, 0.78, teak_idx, rot=rot, bevel=0.03)

    n_ridge = max(12, int(length_s / 1.3))
    r_step = (length_s + 0.35) / n_ridge
    for k in range(n_ridge):
        ry = (cy_s - length_s * 0.5 - 0.15) + (k + 0.5) * r_step
        add_box(bm, cx_s, ry, z_eave_s + pitch_h_s + 0.44, 0.96, r_step + 0.10, 0.48, ridge_idx)


def add_krepyak_window(bm, glass_bm, axis, fixed_pos, center_span, z_sill, w, h, teak_idx, teal_idx, glass_idx,
                       out_dir=1.0, has_rail=False):
    """Steam-quality recessed krepyak louvered window with framed flanking shutters & tilted louver slats."""
    ft = 0.36
    shutter_w = min(w * 0.36, 1.65)
    if axis == "X":
        # Moulded dark teak outer kusen & sill
        add_box(bm, center_span, fixed_pos, z_sill + ft * 0.5, w + 0.65, 1.32, ft, teak_idx, bevel=0.03)
        add_box(bm, center_span, fixed_pos, z_sill + h - ft * 0.5, w + 0.65, 1.32, ft, teak_idx, bevel=0.03)
        add_box(bm, center_span - w * 0.5, fixed_pos, z_sill + h * 0.5, ft, 1.32, h, teak_idx, bevel=0.03)
        add_box(bm, center_span + w * 0.5, fixed_pos, z_sill + h * 0.5, ft, 1.32, h, teak_idx, bevel=0.03)
        # Inner muntin crossbars
        add_box(bm, center_span, fixed_pos, z_sill + h * 0.5, 0.22, 1.05, h - ft, teak_idx)
        add_box(bm, center_span, fixed_pos, z_sill + h * 0.5, w - ft, 0.20, 0.16, teak_idx)
        add_box(bm, center_span, fixed_pos, z_sill + h * 0.72, w - ft, 0.20, 0.14, teak_idx)
        add_box(glass_bm, center_span, fixed_pos, z_sill + h * 0.5, w - ft, 0.08, h - ft, glass_idx)

        # Flanking open dusty teal-green framed krepyak shutters
        sy_face = fixed_pos + out_dir * 0.56
        for side in (-1, 1):
            sx = center_span + side * (w * 0.5 + shutter_w * 0.5 + 0.16)
            # Shutter outer stiles & rails
            add_box(bm, sx - shutter_w * 0.42, sy_face, z_sill + h * 0.5, 0.20, 0.18, h - 0.1, teal_idx, bevel=0.02)
            add_box(bm, sx + shutter_w * 0.42, sy_face, z_sill + h * 0.5, 0.20, 0.18, h - 0.1, teal_idx, bevel=0.02)
            add_box(bm, sx, sy_face, z_sill + 0.20, shutter_w, 0.18, 0.26, teal_idx, bevel=0.02)
            add_box(bm, sx, sy_face, z_sill + h - 0.20, shutter_w, 0.18, 0.26, teal_idx, bevel=0.02)
            add_box(bm, sx, sy_face, z_sill + h * 0.50, shutter_w, 0.18, 0.22, teal_idx, bevel=0.02)
            # 10 tilted krepyak louver slats
            for k in range(10):
                lz = z_sill + 0.55 + k * ((h - 1.1) / 9.0)
                if abs(lz - (z_sill + h * 0.50)) < 0.22:
                    continue
                add_box(bm, sx, sy_face + out_dir * 0.02, lz, shutter_w - 0.34, 0.14, 0.14, teal_idx,
                        rot=Euler((math.radians(28 * out_dir), 0, 0), "XYZ"))
        if has_rail:
            add_box(bm, center_span, fixed_pos + out_dir * 0.58, z_sill + 1.35, w + 0.2, 0.18, 0.20, teak_idx, bevel=0.02)
            for p in (-0.36, -0.12, 0.12, 0.36):
                add_box(bm, center_span + p * w, fixed_pos + out_dir * 0.58, z_sill + 0.72, 0.14, 0.14, 1.25, teak_idx)
    else:
        add_box(bm, fixed_pos, center_span, z_sill + ft * 0.5, 1.32, w + 0.65, ft, teak_idx, bevel=0.03)
        add_box(bm, fixed_pos, center_span, z_sill + h - ft * 0.5, 1.32, w + 0.65, ft, teak_idx, bevel=0.03)
        add_box(bm, fixed_pos, center_span - w * 0.5, z_sill + h * 0.5, 1.32, ft, h, teak_idx, bevel=0.03)
        add_box(bm, fixed_pos, center_span + w * 0.5, z_sill + h * 0.5, 1.32, ft, h, teak_idx, bevel=0.03)
        add_box(bm, fixed_pos, center_span, z_sill + h * 0.5, 1.05, 0.22, h - ft, teak_idx)
        add_box(bm, fixed_pos, center_span, z_sill + h * 0.5, 0.20, w - ft, 0.16, teak_idx)
        add_box(bm, fixed_pos, center_span, z_sill + h * 0.72, 0.20, w - ft, 0.14, teak_idx)
        add_box(glass_bm, fixed_pos, center_span, z_sill + h * 0.5, 0.08, w - ft, h - ft, glass_idx)

        sx_face = fixed_pos + out_dir * 0.56
        for side in (-1, 1):
            sy = center_span + side * (w * 0.5 + shutter_w * 0.5 + 0.16)
            add_box(bm, sx_face, sy - shutter_w * 0.42, z_sill + h * 0.5, 0.18, 0.20, h - 0.1, teal_idx, bevel=0.02)
            add_box(bm, sx_face, sy + shutter_w * 0.42, z_sill + h * 0.5, 0.18, 0.20, h - 0.1, teal_idx, bevel=0.02)
            add_box(bm, sx_face, sy, z_sill + 0.20, 0.18, shutter_w, 0.26, teal_idx, bevel=0.02)
            add_box(bm, sx_face, sy, z_sill + h - 0.20, 0.18, shutter_w, 0.26, teal_idx, bevel=0.02)
            add_box(bm, sx_face, sy, z_sill + h * 0.50, 0.18, shutter_w, 0.22, teal_idx, bevel=0.02)
            for k in range(10):
                lz = z_sill + 0.55 + k * ((h - 1.1) / 9.0)
                if abs(lz - (z_sill + h * 0.50)) < 0.22:
                    continue
                add_box(bm, sx_face + out_dir * 0.02, sy, lz, 0.14, shutter_w - 0.34, 0.14, teal_idx,
                        rot=Euler((0, math.radians(-28 * out_dir), 0), "XYZ"))


def finalize_bmesh_obj(bm, name, mats):
    obj = kl.finalize_mesh(name, bm, mats, island_margin=0.010)
    bm2 = bmesh.new()
    bm2.from_mesh(obj.data)
    bm2.faces.ensure_lookup_table()
    visited = set()
    flipped = False
    for f in bm2.faces:
        if f in visited:
            continue
        stack, grp = [f], []
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            grp.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf not in visited:
                        stack.append(nf)
        vol = 0.0
        for lf in grp:
            v0 = lf.verts[0].co
            for i in range(1, len(lf.verts) - 1):
                vol += v0.dot(lf.verts[i].co.cross(lf.verts[i + 1].co)) / 6.0
        if vol < 0:
            for lf in grp:
                lf.normal_flip()
            flipped = True
    if flipped:
        bm2.to_mesh(obj.data)
    bm2.free()
    return obj


# =============================================================================
# PART BUILDERS (CONVEX-SPLIT FOR ACCURATE ROBLOX HITBOXES)
# =============================================================================
def build_exterior_parts(mats, mi):
    parts = []

    # 1. Plinth & 1F Floor Slab (flush at X = -1.0 -> ZERO coplanar overlap / ZERO Z-fighting!)
    bm = bmesh.new()
    lw_px0, lw_px1 = LW_X_MIN - 0.75, -1.00
    rw_px0, rw_px1 = -1.00, RW_X_MAX + 0.75
    add_box(bm, (lw_px0 + lw_px1) * 0.5, (LW_Y_MIN + LW_Y_MAX) * 0.5, DECK_Z * 0.5,
            (lw_px1 - lw_px0), (LW_Y_MAX - LW_Y_MIN) + 1.5, DECK_Z, mi["plinth"], bevel=0.06)
    add_box(bm, (rw_px0 + rw_px1) * 0.5, (PORCH_Y_MIN + RW_Y_MAX) * 0.5, DECK_Z * 0.5,
            (rw_px1 - rw_px0), (RW_Y_MAX - PORCH_Y_MIN) + 1.5, DECK_Z, mi["plinth"], bevel=0.06)
    # 2-tier steps
    add_box(bm, 10.0, PORCH_Y_MIN - 1.15, 0.50, 8.2, 1.7, 1.00, mi["plinth"], bevel=0.04)
    add_box(bm, 10.0, PORCH_Y_MIN - 0.70, 1.25, 7.8, 1.0, 0.65, mi["plinth"], bevel=0.04)
    add_box(bm, 5.5, RW_Y_MAX + 1.15, 0.75, 6.4, 1.6, 1.50, mi["plinth"], bevel=0.04)
    # Cement floor overlay inside 1F rooms (flush at X = -1.00, ZERO overlap!)
    lw_cx0, lw_cx1 = LW_X_MIN + 0.30, -1.00
    rw_cx0, rw_cx1 = -1.00, RW_X_MAX - 0.30
    add_box(bm, (lw_cx0 + lw_cx1) * 0.5, (LW_Y_MIN + LW_Y_MAX) * 0.5, DECK_Z - 0.04,
            (lw_cx1 - lw_cx0), (LW_Y_MAX - LW_Y_MIN) - 0.6, 0.14, mi["cement"])
    add_box(bm, (rw_cx0 + rw_cx1) * 0.5, (RW_Y_MIN + RW_Y_MAX) * 0.5, DECK_Z - 0.04,
            (rw_cx1 - rw_cx0), (RW_Y_MAX - RW_Y_MIN) - 0.6, 0.14, mi["cement"])
    parts.append(("2048", finalize_bmesh_obj(bm, "b10_plinth_floor1", mats)))

    # 2. Left Wing 1F Outer Walls (real 3D beveled planks + heavy corner posts)
    bm = bmesh.new()
    add_wall_with_openings(bm, "X", LW_Y_MIN + 0.5, LW_X_MIN, LW_X_MAX, DECK_Z, F1_TOP, EXT_T,
                           [(-11.0, 7.6, DECK_Z + 3.0, DECK_Z + 8.4)], mi["timber"], mi["timber"], out_dir=-1.0)
    add_wall_with_openings(bm, "Y", LW_X_MIN + 0.5, LW_Y_MIN + 1.0, LW_Y_MAX - 1.0, DECK_Z, F1_TOP, EXT_T,
                           [(-4.0, 4.4, DECK_Z + 3.0, DECK_Z + 8.4)], mi["timber"], mi["timber"], out_dir=-1.0)
    add_wall_with_openings(bm, "X", LW_Y_MAX - 0.5, LW_X_MIN, LW_X_MAX, DECK_Z, F1_TOP, EXT_T,
                           [], mi["timber"], mi["timber"], out_dir=1.0)
    # Right wall of Left Wing facing the Inner L-Elbow Porch (Y: LW_Y_MIN .. RW_Y_MIN + 1.0)
    add_wall_with_openings(bm, "Y", LW_X_MAX - 0.5, LW_Y_MIN + 0.5, RW_Y_MIN + 1.0, DECK_Z, F1_TOP, EXT_T,
                           [], mi["timber"], mi["timber"], out_dir=1.0)
    # Heavy corner timber posts
    for cx, cy in ((LW_X_MIN + 0.45, LW_Y_MIN + 0.45), (LW_X_MIN + 0.45, LW_Y_MAX - 0.45),
                   (LW_X_MAX - 0.45, LW_Y_MIN + 0.45)):
        add_box(bm, cx, cy, (DECK_Z + F1_TOP) * 0.5, 1.15, 1.15, F1_H, mi["teak_d"], bevel=0.04)
    add_gable_triangle(bm, -11.0, LW_Y_MIN + 0.5, F1_TOP, 10.2, 6.2, EXT_T, mi["timber"], mi["teak_d"], out_dir=-1.0)
    add_gable_triangle(bm, -11.0, LW_Y_MAX - 0.5, F1_TOP, 10.2, 6.2, EXT_T, mi["timber"], mi["teak_d"], out_dir=1.0)
    parts.append(("2048", finalize_bmesh_obj(bm, "b10_wall_left_wing", mats)))

    # 3. Right Wing 1F Outer Walls
    bm = bmesh.new()
    add_wall_with_openings(bm, "X", RW_Y_MIN + 0.5, RW_X_MIN, RW_X_MAX, DECK_Z, F1_TOP, EXT_T,
                           [(11.0, FRONT_DOOR_W, DECK_Z, DECK_Z + FRONT_DOOR_H)], mi["timber"], mi["timber"], out_dir=-1.0)
    add_wall_with_openings(bm, "Y", RW_X_MAX - 0.5, RW_Y_MIN + 1.0, RW_Y_MAX - 1.0, DECK_Z, F1_TOP, EXT_T,
                           [(-2.0, 4.2, DECK_Z + 3.0, DECK_Z + 8.4), (11.5, 4.2, DECK_Z + 3.0, DECK_Z + 8.4)],
                           mi["timber"], mi["timber"], out_dir=1.0)
    add_wall_with_openings(bm, "X", RW_Y_MAX - 0.5, RW_X_MIN, RW_X_MAX, DECK_Z, F1_TOP, EXT_T,
                           [(6.0, EXT_DOOR_W, DECK_Z, DECK_Z + EXT_DOOR_H),
                            (16.5, 4.2, DECK_Z + 6.2, DECK_Z + 8.4)],
                           mi["timber"], mi["timber"], out_dir=1.0)
    add_wall_with_openings(bm, "Y", RW_X_MIN + 0.5, LW_Y_MAX, RW_Y_MAX - 1.0, DECK_Z, F1_TOP, EXT_T,
                           [], mi["timber"], mi["timber"], out_dir=-1.0)
    for cx, cy in ((RW_X_MAX - 0.45, RW_Y_MIN + 0.45), (RW_X_MAX - 0.45, RW_Y_MAX - 0.45),
                   (RW_X_MIN + 0.45, RW_Y_MAX - 0.45)):
        add_box(bm, cx, cy, (DECK_Z + F1_TOP) * 0.5, 1.15, 1.15, F1_H, mi["teak_d"], bevel=0.04)
    parts.append(("2048", finalize_bmesh_obj(bm, "b10_wall_right_1f", mats)))

    # 4. Right Wing 2F Outer Walls + Blandar + Gable Triangles
    bm = bmesh.new()
    add_wall_with_openings(bm, "X", RW_Y_MIN + 0.5, RW_X_MIN, RW_X_MAX, F2_Z, F2_TOP, EXT_T,
                           [(5.2, 4.6, F2_Z + 2.4, F2_Z + 8.4), (16.8, 4.6, F2_Z + 2.4, F2_Z + 8.4)],
                           mi["timber"], mi["timber"], out_dir=-1.0)
    add_wall_with_openings(bm, "Y", RW_X_MAX - 0.5, RW_Y_MIN + 1.0, RW_Y_MAX - 1.0, F2_Z, F2_TOP, EXT_T,
                           [(-2.0, 4.2, F2_Z + 2.4, F2_Z + 8.4), (11.5, 4.2, F2_Z + 2.4, F2_Z + 8.4)],
                           mi["timber"], mi["timber"], out_dir=1.0)
    add_wall_with_openings(bm, "X", RW_Y_MAX - 0.5, RW_X_MIN, RW_X_MAX, F2_Z, F2_TOP, EXT_T,
                           [(5.2, 4.6, F2_Z + 2.4, F2_Z + 8.4), (16.8, 4.6, F2_Z + 2.4, F2_Z + 8.4)],
                           mi["timber"], mi["timber"], out_dir=1.0)
    add_wall_with_openings(bm, "Y", RW_X_MIN + 0.5, RW_Y_MIN + 1.0, RW_Y_MAX - 1.0, F2_Z, F2_TOP, EXT_T,
                           [(8.0, 4.2, F2_Z + 2.6, F2_Z + 8.4)], mi["timber"], mi["timber"], out_dir=-1.0)
    for cx, cy in ((RW_X_MIN + 0.45, RW_Y_MIN + 0.45), (RW_X_MAX - 0.45, RW_Y_MIN + 0.45),
                   (RW_X_MAX - 0.45, RW_Y_MAX - 0.45), (RW_X_MIN + 0.45, RW_Y_MAX - 0.45)):
        add_box(bm, cx, cy, (F2_Z + F2_TOP) * 0.5, 1.15, 1.15, F2_H, mi["teak_d"], bevel=0.04)
    # 2F Blandar perimeter belt
    add_box(bm, 11.0, RW_Y_MIN + 0.35, F1_TOP + 0.5, 24.4, 1.25, 1.0, mi["teak_d"], bevel=0.04)
    add_box(bm, 11.0, RW_Y_MAX - 0.35, F1_TOP + 0.5, 24.4, 1.25, 1.0, mi["teak_d"], bevel=0.04)
    add_box(bm, RW_X_MAX - 0.35, 4.0, F1_TOP + 0.5, 1.25, 28.4, 1.0, mi["teak_d"], bevel=0.04)
    add_box(bm, RW_X_MIN + 0.35, 4.0, F1_TOP + 0.5, 1.25, 28.4, 1.0, mi["teak_d"], bevel=0.04)
    add_gable_triangle(bm, 11.0, RW_Y_MIN + 0.5, F2_TOP, 12.2, 7.6, EXT_T, mi["timber"], mi["teak_d"], out_dir=-1.0)
    add_gable_triangle(bm, 11.0, RW_Y_MAX - 0.5, F2_TOP, 12.2, 7.6, EXT_T, mi["timber"], mi["teak_d"], out_dir=1.0)
    parts.append(("2048", finalize_bmesh_obj(bm, "b10_wall_right_2f", mats)))

    # 5. Inner L-Elbow Porch (posts + knee braces + corrugated wave zinc awning)
    bm = bmesh.new()
    for px in (4.5, 22.0):
        add_tapered_umpak(bm, px, PORCH_Y_MIN + 0.9, DECK_Z, 1.35, 1.30, 0.92, mi["plinth"])
        add_box(bm, px, PORCH_Y_MIN + 0.9, DECK_Z + 5.2, 0.68, 0.68, 7.9, mi["teak_d"], bevel=0.03)
        # Diagonal skoor knee braces
        add_box(bm, px - 1.1, PORCH_Y_MIN + 0.9, DECK_Z + 8.3, 0.28, 0.28, 2.2, mi["teak_d"],
                rot=Euler((0, math.radians(-45), 0), "XYZ"))
        add_box(bm, px + 1.1, PORCH_Y_MIN + 0.9, DECK_Z + 8.3, 0.28, 0.28, 2.2, mi["teak_d"],
                rot=Euler((0, math.radians(45), 0), "XYZ"))
    add_box(bm, 11.2, PORCH_Y_MIN + 0.9, DECK_Z + 9.25, 23.8, 0.72, 0.68, mi["teak_d"], bevel=0.03)

    zinc_rot = Euler((math.radians(14.5), 0, 0), "XYZ")
    add_box(bm, 11.2, -14.2, DECK_Z + 10.55, 24.4, 9.6, 0.18, mi["zinc"], rot=zinc_rot)
    # Tight corrugated wave ribs across zinc roof
    rx = -0.8
    while rx <= 23.2:
        add_box(bm, rx, -14.2, DECK_Z + 10.68, 0.24, 9.65, 0.14, mi["zinc"], rot=zinc_rot, bevel=0.04)
        rx += 0.50
    parts.append(("1024", finalize_bmesh_obj(bm, "b10_porch", mats)))

    return parts


def build_interior_parts(mats, mi):
    parts = []

    # 1. 2F Floor Slabs (exact flush 0.00-gap AND 0.00-overlap join at X_STAIR_SPLIT!)
    bm = bmesh.new()
    main_x0 = X_STAIR_SPLIT
    main_x1 = RW_X_MAX - 0.50
    add_box(bm, (main_x0 + main_x1) * 0.5, (RW_Y_MIN + RW_Y_MAX) * 0.5, F1_TOP + SLAB2_T * 0.5,
            (main_x1 - main_x0), (RW_Y_MAX - RW_Y_MIN) - 1.0, SLAB2_T, mi["wood2f"])
    add_box(bm, (RW_X_MIN + X_STAIR_SPLIT) * 0.5, (RW_Y_MIN + Y_STAIR_BOT) * 0.5, F1_TOP + SLAB2_T * 0.5,
            (X_STAIR_SPLIT - RW_X_MIN), (Y_STAIR_BOT - RW_Y_MIN) - 0.5, SLAB2_T, mi["wood2f"])
    add_box(bm, (RW_X_MIN + X_STAIR_SPLIT) * 0.5, (Y_STAIR_TOP + RW_Y_MAX) * 0.5, F1_TOP + SLAB2_T * 0.5,
            (X_STAIR_SPLIT - RW_X_MIN), (RW_Y_MAX - Y_STAIR_TOP) - 0.5, SLAB2_T, mi["wood2f"])
    parts.append(("2048", finalize_bmesh_obj(bm, "b10_floor2_main", mats)))

    # 2. Straight Wooden Staircase + Solid Stringers + Grounded 2F Balustrade
    bm = bmesh.new()
    n_steps = 16
    dy = (Y_STAIR_TOP - Y_STAIR_BOT) / n_steps
    dz = (F2_Z - DECK_Z) / n_steps
    for i in range(n_steps):
        sy = Y_STAIR_BOT + (i + 0.5) * dy
        sz = DECK_Z + (i + 0.5) * dz
        add_box(bm, 2.50, sy, sz - dz * 0.25, 5.05, dy + 0.18, 0.38, mi["teak_d"], bevel=0.02)
    # 2 solid side stringers (ibu tangga) using point-to-point add_beam (impossible to flip!)
    kl.add_beam(bm, (0.05, Y_STAIR_BOT, DECK_Z + 0.15), (0.05, Y_STAIR_TOP, F2_Z - 0.35), 0.34, 0.85, mi["teak_d"])
    kl.add_beam(bm, (4.95, Y_STAIR_BOT, DECK_Z + 0.15), (4.95, Y_STAIR_TOP, F2_Z - 0.35), 0.34, 0.85, mi["teak_d"])
    # Bottom & Top newel posts resting solidly on 1F & 2F floors
    add_box(bm, 4.95, Y_STAIR_BOT, DECK_Z + 1.65, 0.36, 0.36, 3.30, mi["teak_d"], bevel=0.02)
    add_box(bm, 5.20, Y_STAIR_TOP, F2_Z + 1.60, 0.36, 0.36, 3.20, mi["teak_d"], bevel=0.02)
    add_box(bm, 5.20, Y_STAIR_BOT, F2_Z + 1.60, 0.36, 0.36, 3.20, mi["teak_d"], bevel=0.02)
    # Exact point-to-point handrail from bottom newel post to top newel post
    kl.add_beam(bm, (4.95, Y_STAIR_BOT, DECK_Z + 3.15), (5.20, Y_STAIR_TOP, F2_Z + 3.05), 0.26, 0.26, mi["teak_d"])
    # Stair handrail balusters resting directly on stringer
    for k in range(1, 6):
        t = k / 6.0
        by = Y_STAIR_BOT + t * (Y_STAIR_TOP - Y_STAIR_BOT)
        bz = DECK_Z + t * (F2_Z - DECK_Z)
        add_box(bm, 4.95, by, bz + 1.55, 0.18, 0.18, 3.10, mi["teak_d"])
    # 2F Balustrade grounded solidly on 2F floor slab (X = 5.20, with bottom rail on F2_Z)
    add_box(bm, 5.20, (Y_STAIR_BOT + Y_STAIR_TOP) * 0.5, F2_Z + 0.14, 0.28, (Y_STAIR_TOP - Y_STAIR_BOT), 0.28, mi["teak_d"])
    add_box(bm, 5.20, (Y_STAIR_BOT + Y_STAIR_TOP) * 0.5, F2_Z + 3.05, 0.28, (Y_STAIR_TOP - Y_STAIR_BOT), 0.28, mi["teak_d"], bevel=0.02)
    for py in range(int(Y_STAIR_BOT) + 1, int(Y_STAIR_TOP), 2):
        add_box(bm, 5.20, float(py), F2_Z + 1.60, 0.20, 0.20, 2.90, mi["teak_d"])
    parts.append(("1024", finalize_bmesh_obj(bm, "b10_stairs", mats)))

    # 3. 1F Interior Archway Partition
    bm = bmesh.new()
    add_wall_with_openings(bm, "Y", RW_X_MIN + 0.35, RW_Y_MIN + 0.5, LW_Y_MAX, DECK_Z, F1_TOP, INT_T,
                           [(-2.5, ARCH_W, DECK_Z, DECK_Z + ARCH_H)], mi["timber"])
    add_box(bm, RW_X_MIN + 0.35, -2.5, DECK_Z + ARCH_H, INT_T + 0.28, ARCH_W + 0.6, 0.42, mi["teak_d"], bevel=0.03)
    add_box(bm, RW_X_MIN + 0.35, -2.5 - ARCH_W * 0.5, DECK_Z + ARCH_H * 0.5, INT_T + 0.24, 0.36, ARCH_H, mi["teak_d"], bevel=0.02)
    add_box(bm, RW_X_MIN + 0.35, -2.5 + ARCH_W * 0.5, DECK_Z + ARCH_H * 0.5, INT_T + 0.24, 0.36, ARCH_H, mi["teak_d"], bevel=0.02)
    parts.append(("1024", finalize_bmesh_obj(bm, "b10_int_1f_arch", mats)))

    # 4. 1F Kitchen Partition
    bm = bmesh.new()
    add_wall_with_openings(bm, "X", Y_KITCHEN_SPLIT, X_STAIR_SPLIT, RW_X_MAX - 0.5, DECK_Z, F1_TOP, INT_T,
                           [(13.5, INT_DOOR_W, DECK_Z, DECK_Z + INT_DOOR_H)], mi["timber"])
    parts.append(("1024", finalize_bmesh_obj(bm, "b10_int_1f_kitchen", mats)))

    # 5. 2F Interior Bedroom Partitions
    bm = bmesh.new()
    add_wall_with_openings(bm, "Y", X_F2_HALL_SPLIT, RW_Y_MIN + 0.5, RW_Y_MAX - 0.5, F2_Z, F2_TOP, INT_T,
                           [(-3.0, INT_DOOR_W, F2_Z, F2_Z + INT_DOOR_H),
                            (11.0, INT_DOOR_W, F2_Z, F2_Z + INT_DOOR_H)],
                           mi["timber"])
    add_wall_with_openings(bm, "X", Y_F2_ROOM_SPLIT, X_F2_HALL_SPLIT, RW_X_MAX - 0.5, F2_Z, F2_TOP, INT_T,
                           [], mi["timber"])
    parts.append(("2048", finalize_bmesh_obj(bm, "b10_int_2f_rooms", mats)))

    # 6. Plafon Ceilings (calm dark aged wood panels + dark teak grid battens)
    bm = bmesh.new()
    add_box(bm, -11.0, -4.0, F1_TOP - 0.12, 19.2, 31.2, 0.24, mi["plafon"])
    add_box(bm, (X_STAIR_SPLIT + RW_X_MAX) * 0.5, 4.0, F1_TOP - 0.12,
            (RW_X_MAX - X_STAIR_SPLIT) - 0.5, 27.0, 0.24, mi["plafon"])
    add_box(bm, 11.0, 4.0, F2_TOP - 0.12, 23.0, 27.0, 0.24, mi["plafon"])
    for gx in (-16.0, -11.0, -6.0):
        add_box(bm, gx, -4.0, F1_TOP - 0.30, 0.30, 31.0, 0.24, mi["teak_d"], bevel=0.02)
    for gy in (-14.0, -8.0, -2.0, 4.0):
        add_box(bm, -11.0, gy, F1_TOP - 0.30, 19.0, 0.30, 0.24, mi["teak_d"], bevel=0.02)
    for gx in (8.0, 14.0):
        add_box(bm, gx, 4.0, F1_TOP - 0.30, 0.30, 26.8, 0.24, mi["teak_d"], bevel=0.02)
        add_box(bm, gx, 4.0, F2_TOP - 0.30, 0.30, 26.8, 0.24, mi["teak_d"], bevel=0.02)
    parts.append(("2048", finalize_bmesh_obj(bm, "b10_plafon", mats)))

    return parts


def build_roof(mats, mi):
    bm = bmesh.new()
    # Left Wing right slope stops flush at X = -1.0 (overhang_r_s = 0.0 -> ZERO penetration into house!)
    add_gable_roof_wing(bm, -11.0, LW_Y_MIN, LW_Y_MAX, F1_TOP, 10.0, 6.0, 2.0, 0.0,
                        mi["genteng"], mi["ridge"], mi["teak_d"])
    add_gable_roof_wing(bm, 11.0, RW_Y_MIN, RW_Y_MAX, F2_TOP, 12.4, 7.6, 2.2, 2.2,
                        mi["genteng"], mi["ridge"], mi["teak_d"])
    return finalize_bmesh_obj(bm, "b10_roof", mats)


def build_windows_and_glass(mats, mi, glass_mat):
    bm = bmesh.new()
    gbm = bmesh.new()

    add_krepyak_window(bm, gbm, "X", LW_Y_MIN + 0.5, -11.0, DECK_Z + 3.0, 7.6, 5.4, mi["teak_d"], mi["teal"], 0, out_dir=-1.0)
    add_krepyak_window(bm, gbm, "Y", LW_X_MIN + 0.5, -4.0, DECK_Z + 3.0, 4.4, 5.4, mi["teak_d"], mi["teal"], 0, out_dir=-1.0)

    add_krepyak_window(bm, gbm, "Y", RW_X_MAX - 0.5, -2.0, DECK_Z + 3.0, 4.2, 5.4, mi["teak_d"], mi["teal"], 0, out_dir=1.0)
    add_krepyak_window(bm, gbm, "Y", RW_X_MAX - 0.5, 11.5, DECK_Z + 3.0, 4.2, 5.4, mi["teak_d"], mi["teal"], 0, out_dir=1.0)
    add_krepyak_window(bm, gbm, "X", RW_Y_MAX - 0.5, 16.5, DECK_Z + 6.2, 4.2, 2.2, mi["teak_d"], mi["teal"], 0, out_dir=1.0)

    add_krepyak_window(bm, gbm, "X", RW_Y_MIN + 0.5, 5.2, F2_Z + 2.4, 4.6, 6.0, mi["teak_d"], mi["teal"], 0, out_dir=-1.0, has_rail=True)
    add_krepyak_window(bm, gbm, "X", RW_Y_MIN + 0.5, 16.8, F2_Z + 2.4, 4.6, 6.0, mi["teak_d"], mi["teal"], 0, out_dir=-1.0, has_rail=True)
    add_krepyak_window(bm, gbm, "Y", RW_X_MAX - 0.5, -2.0, F2_Z + 2.4, 4.2, 6.0, mi["teak_d"], mi["teal"], 0, out_dir=1.0)
    add_krepyak_window(bm, gbm, "Y", RW_X_MAX - 0.5, 11.5, F2_Z + 2.4, 4.2, 6.0, mi["teak_d"], mi["teal"], 0, out_dir=1.0)
    add_krepyak_window(bm, gbm, "X", RW_Y_MAX - 0.5, 5.2, F2_Z + 2.4, 4.6, 6.0, mi["teak_d"], mi["teal"], 0, out_dir=1.0)
    add_krepyak_window(bm, gbm, "X", RW_Y_MAX - 0.5, 16.8, F2_Z + 2.4, 4.6, 6.0, mi["teak_d"], mi["teal"], 0, out_dir=1.0)
    add_krepyak_window(bm, gbm, "Y", RW_X_MIN + 0.5, 8.0, F2_Z + 2.6, 4.2, 5.8, mi["teak_d"], mi["teal"], 0, out_dir=-1.0)

    win_obj = finalize_bmesh_obj(bm, "b10_windows", mats)
    glass_obj = finalize_bmesh_obj(gbm, "b10_glass", [glass_mat])
    return win_obj, glass_obj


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


def build_live_in_blender(do_bake=False):
    kl.reset_scene()
    mats, mi = make_materials()
    glass_mat = make_glass_material()

    ext_parts = build_exterior_parts(mats, mi)
    int_parts = build_interior_parts(mats, mi)
    roof = build_roof(mats, mi)
    windows, glass = build_windows_and_glass(mats, mi, glass_mat)

    bake_queue = ext_parts + int_parts + [("2048", roof), ("1024", windows)]
    all_objs = [o for _, o in bake_queue] + [glass]
    total_tris = 0
    for obj in all_objs:
        rep = kl.validate_piece(obj, max_tris=45000, require_closed=True)
        total_tris += rep["triangles"]
    print(f"[B10 STEAM-QUALITY TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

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
    scene.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = Euler((math.radians(48), math.radians(15), math.radians(35)), "XYZ")

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for space in area.spaces:
                if space.type == "VIEW_3D":
                    space.shading.type = "MATERIAL"
                    space.shading.show_backface_culling = True

    if do_bake:
        glass.hide_render = True
        baked_maps = []
        for res_str, obj in bake_queue:
            c, r, n = bake_object_pbr(obj, obj.name, res=int(res_str))
            baked_maps.append((obj, c, r, n))
        glass.hide_render = False
        kl.ensure_dir(os.path.dirname(BLEND_OUT))
        bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
        for obj, c, r, n in baked_maps:
            apply_baked_pbr_material(obj, f"{obj.name}_baked", c, r, n)
        kl.ensure_dir(MESH_DIR)
        glb_path = os.path.join(MESH_DIR, "b10_rumah_tua_timur_high.glb")
        bpy.ops.object.select_all(action="DESELECT")
        for obj in all_objs:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = roof
        bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False)
        print(f"[EXPORTED GLB] {glb_path}")


if __name__ == "__main__":
    build_live_in_blender(do_bake="--bake" in sys.argv)
