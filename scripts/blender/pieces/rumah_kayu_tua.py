"""Desa Wening — 08. Rumah Kayu Tua (Rural Javanese Timber & Woven-Bamboo House).

Reference: docs/concept/ref_3d_rumah_kayu_bengkel.jpg (left)
Measured Reference Proportions:
- Projected 3/4 W/H ratio: ~1.54
- Riverstone (batu kali) plinth + chamfered concrete corner piers on main house;
  front raised plank porch supported by 3 concrete umpak footings
- Vertical weathered teak plank lower walls, upper woven-bamboo (gedek) frieze
  and gable triangles with central king post
- Exact brace count: 2 front diagonal corner knee braces (left & right only!)
- Signature flared/swept Javanese Kampung terracotta clay-tile gable roof with
  patchy olive-green moss streaks, ridge cap, exposed rafters & purlin stubs

Budget: <= 4,500 tris combined (Hero Landmark / Residential tier, docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)

Editable Separated MeshParts (in build/meshes/rumah_kayu_tua_high.glb):
1. rumah_kayu_tua_high  — Rubble plinth, piers, umpak, plank porch, cutout plank walls,
                          woven gedek gable/frieze, posts, 2 braces, rafters, moss roof.
2. rumah_kayu_door      — Front plank door leaf + knob (hinge origin; 0.00 closed!).
3. rumah_kayu_shutters  — Shuttered window frames, jalusi vents & hinged shutters.
4. rumah_kayu_props     — Interior wooden amben bench & table tucked by back wall.
5. rumah_kayu_glass     — Clear transparent panes inside all true window cutouts.
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")

# ---------------------------------------------------------------------------
# Reference-Calibrated Dimensions (studs; Front = -Y, Gable Ridge runs along X)
# ---------------------------------------------------------------------------
BODY_HX = 12.60            # 25.2 studs X width (matches Ref W/H ~1.54!)
BODY_Y0 = -4.20            # Front main wall outer face (-Y)
BODY_Y1 = +9.80            # Back main wall outer face (+Y) -> 14.0D main interior!
WALL_T = 0.65

PORCH_Y0 = -10.80          # Front porch edge (-Y -> 6.6 studs deep front veranda!)
DECK_Z = 2.00              # Floor / porch deck top height
PLINTH_OUT = 0.45

BEAM_Z = 9.95              # Horizontal wall mid-beam separating lower planks & upper gedek
WALL_TOP_Z = 12.15         # Eave wall-plate top height
RIDGE_Z = 20.15            # Gable apex height (crisp Javanese Kampung proportion!)

# Asymmetric / Flared Kampung Gable Roof (steeper main pitch, gentler porch flare!)
ROOF_HX = BODY_HX + 2.40   # 15.00 gable eave overhang along X
BACK_KNEE_Y = BODY_Y1 + 1.05
BACK_KNEE_Z = 12.40
BACK_EAVE_Y = BODY_Y1 + 3.05
BACK_EAVE_Z = 10.95

FRONT_KNEE_Y = BODY_Y0 - 2.30
FRONT_KNEE_Z = 12.25
FRONT_EAVE_Y = PORCH_Y0 - 2.15
FRONT_EAVE_Z = 10.15
APEX_Y = (BODY_Y0 + BODY_Y1) * 0.5 - 0.15  # ~2.65

# Openings (R15 Enterable Door >= 4.0W x 7.0H + Real Window Cutouts!)
F_DOOR_W = 4.50            # Clear = 4.00 studs!
DOOR_H = 7.48              # Clear dh = 7.11H >= 7.0H R15 threshold!
FRM_T = 0.25
WIN_W = 3.20
WIN_Z0 = 4.70
WIN_Z1 = 8.80


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.45, ao_strength=0.40):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = True
    ao.inputs["Distance"].default_value = ao_dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [
        (0.0, (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength, 1.0)),
        (0.84, (1.0, 1.0, 1.0, 1.0)),
    ])
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(color_socket, mix.inputs[6])
    nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    return mix.outputs[2]


def front_roof_z(y_val: float) -> float:
    """Piecewise Kampung roof height along front slope (y <= APEX_Y)."""
    if y_val >= FRONT_KNEE_Y:
        t = (APEX_Y - y_val) / (APEX_Y - FRONT_KNEE_Y)
        return RIDGE_Z + (FRONT_KNEE_Z - RIDGE_Z) * t
    t = (FRONT_KNEE_Y - y_val) / (FRONT_KNEE_Y - FRONT_EAVE_Y)
    return FRONT_KNEE_Z + (FRONT_EAVE_Z - FRONT_KNEE_Z) * t


def back_roof_z(y_val: float) -> float:
    """Piecewise Kampung roof height along back slope (y >= APEX_Y)."""
    if y_val <= BACK_KNEE_Y:
        t = (y_val - APEX_Y) / (BACK_KNEE_Y - APEX_Y)
        return RIDGE_Z + (BACK_KNEE_Z - RIDGE_Z) * t
    t = (y_val - BACK_KNEE_Y) / (BACK_EAVE_Y - BACK_KNEE_Y)
    return BACK_KNEE_Z + (BACK_EAVE_Z - BACK_KNEE_Z) * t


def add_wall_with_cutouts(bm, axis: str, pos: float, span_min: float, span_max: float,
                          z_bot: float, z_top: float, thick: float, openings: list, mat_index: int):
    u_cuts = sorted({span_min, span_max} | {op[0] for op in openings} | {op[1] for op in openings})
    for i in range(len(u_cuts) - 1):
        u0, u1 = u_cuts[i], u_cuts[i + 1]
        if u1 - u0 < 0.02:
            continue
        uc = (u0 + u1) * 0.5
        uw = u1 - u0
        voids = sorted([(op[2], op[3]) for op in openings if op[0] <= u0 + 1e-4 and op[1] >= u1 - 1e-4])
        z_cur = z_bot
        solid_spans = []
        for vz0, vz1 in voids:
            if vz0 > z_cur + 0.02:
                solid_spans.append((z_cur, vz0))
            z_cur = max(z_cur, vz1)
        if z_top > z_cur + 0.02:
            solid_spans.append((z_cur, z_top))
        for za, zb in solid_spans:
            sz = zb - za
            zc = (za + zb) * 0.5
            if axis == "X":
                kl.add_box(bm, (uw, thick, sz), (uc, pos, zc), mat_index=mat_index)
            else:
                kl.add_box(bm, (thick, uw, sz), (pos, uc, zc), mat_index=mat_index)


def add_sloped_roof_strip(bm, hx: float, y_top: float, z_top: float, y_bot: float, z_bot: float,
                          thick_z: float, mat_index: int):
    """Closed 6-face roof board running across X = [-hx .. +hx] from (y_top,z_top) to (y_bot,z_bot)."""
    x0, x1 = -hx * STUD, +hx * STUD
    v = [
        bm.verts.new((x0, y_top * STUD, z_top * STUD)),
        bm.verts.new((x1, y_top * STUD, z_top * STUD)),
        bm.verts.new((x1, y_bot * STUD, z_bot * STUD)),
        bm.verts.new((x0, y_bot * STUD, z_bot * STUD)),
        bm.verts.new((x0, y_top * STUD, (z_top + thick_z) * STUD)),
        bm.verts.new((x1, y_top * STUD, (z_top + thick_z) * STUD)),
        bm.verts.new((x1, y_bot * STUD, (z_bot + thick_z) * STUD)),
        bm.verts.new((x0, y_bot * STUD, (z_bot + thick_z) * STUD)),
    ]
    faces = [
        bm.faces.new([v[3], v[2], v[1], v[0]]),
        bm.faces.new([v[4], v[5], v[6], v[7]]),
        bm.faces.new([v[0], v[1], v[5], v[4]]),
        bm.faces.new([v[2], v[3], v[7], v[6]]),
        bm.faces.new([v[3], v[0], v[4], v[7]]),
        bm.faces.new([v[1], v[2], v[6], v[5]]),
    ]
    for f in faces:
        f.material_index = mat_index


def add_gable_triangle_fill(bm, x_center: float, thick: float, y_left: float, y_apex: float,
                            y_right: float, z_base: float, z_apex: float, mat_index: int):
    """Closed 5-face gable triangular prism cleanly fitted above horizontal tie beam."""
    xa, xb = (x_center - thick * 0.5) * STUD, (x_center + thick * 0.5) * STUD
    yl, ya, yr = y_left * STUD, y_apex * STUD, y_right * STUD
    zb, za = z_base * STUD, z_apex * STUD
    v = [
        bm.verts.new((xa, yl, zb)),
        bm.verts.new((xa, yr, zb)),
        bm.verts.new((xa, ya, za)),
        bm.verts.new((xb, yl, zb)),
        bm.verts.new((xb, yr, zb)),
        bm.verts.new((xb, ya, za)),
    ]
    faces = [
        bm.faces.new([v[0], v[1], v[2]]),
        bm.faces.new([v[5], v[4], v[3]]),
        bm.faces.new([v[0], v[3], v[4], v[1]]),
        bm.faces.new([v[1], v[4], v[5], v[2]]),
        bm.faces.new([v[2], v[5], v[3], v[0]]),
    ]
    for f in faces:
        f.material_index = mat_index


# ---------------------------------------------------------------------------
# Procedural Reference-Sampled Materials (Linear RGB + Directional Wear!)
# ---------------------------------------------------------------------------
def make_mossy_terracotta_roof_mat(name: str, is_ridge: bool = False):
    """Terracotta Kampung clay tiles with vertical tile grooves + patchy olive-green moss."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs["X"], comb.inputs["X"]); nt.links.new(sep.outputs["Y"], comb.inputs["Y"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 1.6 if is_ridge else 5.2
    br.inputs["Mortar Size"].default_value = 0.03
    br.inputs["Brick Width"].default_value = 0.42
    br.inputs["Row Height"].default_value = 0.36
    br.inputs["Color1"].default_value = kl.hex_to_linear("#AE7352" if is_ridge else "#9E6444")
    br.inputs["Color2"].default_value = kl.hex_to_linear("#935C3F" if is_ridge else "#804C32")
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#4B2F21")
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    # Down-slope dappled dark olive-lichen moss streaks matching ref tile weathering!
    mp_m = nt.nodes.new("ShaderNodeMapping"); mp_m.inputs["Scale"].default_value = (2.1, 0.75, 0.9)
    nt.links.new(tc.outputs["Object"], mp_m.inputs["Vector"])
    n_moss = nt.nodes.new("ShaderNodeTexNoise"); n_moss.inputs["Scale"].default_value = 2.3; n_moss.inputs["Detail"].default_value = 8.0
    nt.links.new(mp_m.outputs["Vector"], n_moss.inputs["Vector"])

    # Slightly stronger moss toward left X matching ref photo
    x_mr = nt.nodes.new("ShaderNodeMapRange"); x_mr.clamp = True
    x_mr.inputs["From Min"].default_value = -ROOF_HX * STUD; x_mr.inputs["From Max"].default_value = +ROOF_HX * STUD
    x_mr.inputs["To Min"].default_value = 1.12; x_mr.inputs["To Max"].default_value = 0.65
    nt.links.new(sep.outputs["X"], x_mr.inputs["Value"])

    mul_m = nt.nodes.new("ShaderNodeMath"); mul_m.operation = "MULTIPLY"
    nt.links.new(n_moss.outputs["Fac"], mul_m.inputs[0]); nt.links.new(x_mr.outputs["Result"], mul_m.inputs[1])

    rm_k = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_k.color_ramp, [(0.54, (0, 0, 0, 1)), (0.70, (0.85, 0.85, 0.85, 1))])
    nt.links.new(mul_m.outputs["Value"], rm_k.inputs["Fac"])

    rm_c = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_c.color_ramp, [(0.25, kl.hex_to_linear("#434A22")), (0.76, kl.hex_to_linear("#5B632E"))])
    nt.links.new(n_moss.outputs["Fac"], rm_c.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_k.outputs["Color"], mx.inputs["Factor"]); nt.links.new(br.outputs["Color"], mx.inputs[6]); nt.links.new(rm_c.outputs["Color"], mx.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.45; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.91
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.40, 0.40), bsdf.inputs["Base Color"])
    return mat


def make_weathered_timber_mat(name: str, hi="#726455", mid="#594C3F", lo="#3E352B", vertical_plank=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (14.0, 14.0, 1.2)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ng = nt.nodes.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 2.6; ng.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], ng.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.22, kl.hex_to_linear(lo)), (0.54, kl.hex_to_linear(mid)), (0.86, kl.hex_to_linear(hi))])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])

    base_out = rc.outputs["Color"]
    bump_src = ng.outputs["Fac"]
    if vertical_plank:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        add_u = nt.nodes.new("ShaderNodeMath"); add_u.operation = "ADD"
        nt.links.new(sep.outputs["X"], add_u.inputs[0]); nt.links.new(sep.outputs["Y"], add_u.inputs[1])
        comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(add_u.outputs["Value"], comb.inputs["X"])
        wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"
        wv.wave_profile = "SAW"; wv.inputs["Scale"].default_value = 2.2
        nt.links.new(comb.outputs["Vector"], wv.inputs["Vector"])
        rm_s = nt.nodes.new("ShaderNodeValToRGB")
        set_ramp_stops(rm_s.color_ramp, [(0.0, (0.58, 0.58, 0.58, 1)), (0.14, (1, 1, 1, 1))])
        nt.links.new(wv.outputs["Fac"], rm_s.inputs["Fac"])
        mxp = nt.nodes.new("ShaderNodeMix"); mxp.data_type = "RGBA"; mxp.blend_type = "MULTIPLY"; mxp.inputs["Factor"].default_value = 1.0
        nt.links.new(rc.outputs["Color"], mxp.inputs[6]); nt.links.new(rm_s.outputs["Color"], mxp.inputs[7])
        base_out = mxp.outputs[2]
        bump_src = wv.outputs["Fac"]

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.42; bump.inputs["Distance"].default_value = 0.018
    nt.links.new(bump_src, bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.90
    nt.links.new(_wire_ao_tint(nt, base_out, 0.38, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_gedek_bamboo_mat(name: str):
    """Criss-cross woven tan bamboo gedek pattern matching gable & frieze panels."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_u = nt.nodes.new("ShaderNodeMath"); add_u.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_u.inputs[0]); nt.links.new(sep.outputs["Y"], add_u.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(add_u.outputs["Value"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.inputs["Scale"].default_value = 9.5; br.inputs["Mortar Size"].default_value = 0.05
    br.inputs["Brick Width"].default_value = 0.50; br.inputs["Row Height"].default_value = 0.25
    br.inputs["Color1"].default_value = kl.hex_to_linear("#9E8B6C")
    br.inputs["Color2"].default_value = kl.hex_to_linear("#837155")
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#564835")
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.50; bump.inputs["Distance"].default_value = 0.018
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, br.outputs["Color"], 0.35, 0.38), bsdf.inputs["Base Color"])
    return mat


def make_riverstone_rubble_mat(name: str):
    """Multi-tone batu kali cobble stone rubble plinth base."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo_col = nt.nodes.new("ShaderNodeTexVoronoi"); vo_col.feature = "F1"; vo_col.inputs["Scale"].default_value = 7.5
    nt.links.new(tc.outputs["Object"], vo_col.inputs["Vector"])
    vo_ed = nt.nodes.new("ShaderNodeTexVoronoi"); vo_ed.feature = "DISTANCE_TO_EDGE"; vo_ed.inputs["Scale"].default_value = 7.5
    nt.links.new(tc.outputs["Object"], vo_ed.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.15, kl.hex_to_linear("#534D45")),
        (0.50, kl.hex_to_linear("#787066")),
        (0.85, kl.hex_to_linear("#948B7E")),
    ])
    nt.links.new(vo_col.outputs["Color"], rc.inputs["Fac"])

    rm_m = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_m.color_ramp, [(0.0, (0, 0, 0, 1)), (0.12, (1, 1, 1, 1))])
    nt.links.new(vo_ed.outputs["Distance"], rm_m.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_m.outputs["Color"], mx.inputs["Factor"])
    mx.inputs[6].default_value = kl.hex_to_linear("#433F39")
    nt.links.new(rc.outputs["Color"], mx.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.55; bump.inputs["Distance"].default_value = 0.025
    nt.links.new(vo_ed.outputs["Distance"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.94
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.35, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_concrete_pier_mat(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.4; n1.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.25, kl.hex_to_linear("#6C6963")), (0.58, kl.hex_to_linear("#8D8A82")), (0.86, kl.hex_to_linear("#A29E95"))])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.35, 0.38), bsdf.inputs["Base Color"])
    return mat


def bake_objects_to_pbr(objs, tex_prefix, tex_size=1024):
    col_path = os.path.join(TEX_DIR, f"{tex_prefix}_color.png")
    rgh_path = os.path.join(TEX_DIR, f"{tex_prefix}_roughness.png")
    nrm_path = os.path.join(TEX_DIR, f"{tex_prefix}_normal.png")

    def new_img(nm, cs):
        old = bpy.data.images.get(nm)
        if old: bpy.data.images.remove(old)
        im = bpy.data.images.new(nm, width=tex_size, height=tex_size, alpha=False)
        im.colorspace_settings.name = cs
        return im

    img_col = new_img(f"{tex_prefix}_C", "sRGB")
    img_rgh = new_img(f"{tex_prefix}_R", "Non-Color")
    img_nrm = new_img(f"{tex_prefix}_N", "Non-Color")

    hidden = []
    target_set = set(objs)
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in target_set:
            hidden.append((o, o.hide_render)); o.hide_render = True

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 16
    scene.cycles.use_denoising = False; scene.render.bake.margin = 4; scene.render.bake.use_clear = True

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

    def attach_target(img):
        created, seen = [], set()
        for o in objs:
            for mat in o.data.materials:
                if mat in seen: continue
                seen.add(mat); nt = mat.node_tree; tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img
                for n in nt.nodes: n.select = False
                tn.select = True; nt.nodes.active = tn; created.append((nt, tn))
        return created

    def remove_nodes(created):
        for nt, tn in created: nt.nodes.remove(tn)

    ns = attach_target(img_col)
    scene.render.bake.use_pass_direct = False; scene.render.bake.use_pass_indirect = False; scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE"); img_col.filepath_raw = col_path; img_col.file_format = "PNG"; img_col.save(); remove_nodes(ns)

    ns = attach_target(img_rgh)
    bpy.ops.object.bake(type="ROUGHNESS"); img_rgh.filepath_raw = rgh_path; img_rgh.file_format = "PNG"; img_rgh.save(); remove_nodes(ns)

    ns = attach_target(img_nrm)
    bpy.ops.object.bake(type="NORMAL"); img_nrm.filepath_raw = nrm_path; img_nrm.file_format = "PNG"; img_nrm.save(); remove_nodes(ns)

    for o, hr in hidden: o.hide_render = hr

    bmat = bpy.data.materials.new(f"{tex_prefix}_BakedPBR")
    bmat.use_nodes = True; nt = bmat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0; nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def add_tex(path, cs, col_space_out):
        im = bpy.data.images.load(path); im.colorspace_settings.name = cs
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; return tx

    tc = add_tex(col_path, "sRGB", True); tr = add_tex(rgh_path, "Non-Color", False); tn = add_tex(nrm_path, "Non-Color", False)
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"]); nt.links.new(tn.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])

    for o in objs:
        o.data.materials.clear(); o.data.materials.append(bmat)
    return {"color": col_path, "roughness": rgh_path, "normal": nrm_path}


def build_rumah_kayu_tua():
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("RK_") or mat.name.startswith("rumah_kayu"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    MAT_PLANK = 0
    MAT_TIMBER = 1
    MAT_GEDEK = 2
    MAT_STONE = 3
    MAT_CONC = 4
    MAT_TILE = 5
    MAT_RIDGE = 6
    MAT_PORCH = 7

    mats_shell = [
        make_weathered_timber_mat("RK_WallPlank", "#685A4B", "#52463A", "#3A3128", vertical_plank=True),
        make_weathered_timber_mat("RK_FrameTimber", "#756758", "#5E5144", "#453B31", vertical_plank=False),
        make_gedek_bamboo_mat("RK_GedekBamboo"),
        make_riverstone_rubble_mat("RK_StoneRubble"),
        make_concrete_pier_mat("RK_ConcretePier"),
        make_mossy_terracotta_roof_mat("RK_ClayTile", is_ridge=False),
        make_mossy_terracotta_roof_mat("RK_ClayRidge", is_ridge=True),
        make_weathered_timber_mat("RK_PorchDeck", "#746453", "#5F5041", "#473B2F", vertical_plank=False),
    ]

    # =======================================================================
    # PART 1: rumah_kayu_tua_high (ZERO Z-Fighting butt-joints!)
    # =======================================================================
    bm = bmesh.new()

    # 1a. Riverstone Batu Kali Plinth & Corner Concrete Piers (main hall footprint)
    pl_x0, pl_x1 = -BODY_HX - PLINTH_OUT, +BODY_HX + PLINTH_OUT
    pl_y0, pl_y1 = BODY_Y0 - PLINTH_OUT, BODY_Y1 + PLINTH_OUT
    pl_cy = (pl_y0 + pl_y1) * 0.5
    pl_hx = (pl_x1 - pl_x0) * 0.5
    pl_hy = (pl_y1 - pl_y0) * 0.5
    # Four concrete corner pier blocks stepping proudly past stone plinth!
    cp_w = 1.35
    cp_cx = pl_hx - cp_w * 0.42
    for cx in (-cp_cx, cp_cx):
        for cy in (pl_y0 + cp_w * 0.42, pl_y1 - cp_w * 0.42):
            kl.add_box(bm, (cp_w, cp_w, DECK_Z - 0.14), (cx, cy, (DECK_Z - 0.14) * 0.5), mat_index=MAT_CONC)
    # Stone plinth body strictly NON-OVERLAPPING between corner piers!
    in_stone_hx = cp_cx - cp_w * 0.5
    kl.add_box(bm, (in_stone_hx * 2.0, (pl_hy - 0.10) * 2.0, DECK_Z - 0.22),
               (0.0, pl_cy, (DECK_Z - 0.22) * 0.5), mat_index=MAT_STONE)
    wing_w = (pl_hx - 0.08) - in_stone_hx
    wing_cx = in_stone_hx + wing_w * 0.5
    wing_len_y = (pl_y1 - pl_y0) - cp_w * 1.9
    for sx in (-wing_cx, wing_cx):
        kl.add_box(bm, (wing_w, wing_len_y, DECK_Z - 0.22),
                   (sx, pl_cy, (DECK_Z - 0.22) * 0.5), mat_index=MAT_STONE)
    # Stone top timber sill band
    kl.add_box(bm, (BODY_HX * 2.0 + 0.12, (BODY_Y1 - BODY_Y0) + 0.12, 0.22),
               (0.0, (BODY_Y0 + BODY_Y1) * 0.5, DECK_Z - 0.11), mat_index=MAT_TIMBER)

    # Interior plank floor top strictly above stone plinth + flush threshold sill under front door!
    FLOOR_Z = DECK_Z + 0.12
    kl.add_box(bm, ((BODY_HX - WALL_T - 0.15) * 2.0, (BODY_Y1 - BODY_Y0 - WALL_T * 2.0 - 0.25), 0.12),
               (0.0, (BODY_Y0 + BODY_Y1) * 0.5, DECK_Z + 0.06), mat_index=MAT_PORCH)
    kl.add_box(bm, (F_DOOR_W - FRM_T * 2.0, WALL_T + 0.08, 0.12),
               (0.0, BODY_Y0 + WALL_T * 0.5, DECK_Z + 0.06), mat_index=MAT_PORCH)

    # 1b. Front Raised Plank Porch & 3 Concrete Umpak Piers (exact ref count: 3 umpaks & 3 posts!)
    porch_len_x = BODY_HX * 2.0 + 0.20
    porch_dep_y = BODY_Y0 - PLINTH_OUT - PORCH_Y0
    porch_cy = (PORCH_Y0 + BODY_Y0 - PLINTH_OUT) * 0.5
    # Porch timber joists + plank deck (Y joists stop strictly behind front header beam -> 0 Z-fight!)
    kl.add_box(bm, (porch_len_x, porch_dep_y, 0.26), (0.0, porch_cy, DECK_Z - 0.25), mat_index=MAT_PORCH)
    kl.add_box(bm, (porch_len_x - 0.30, 0.45, 0.44), (0.0, PORCH_Y0 + 0.38, DECK_Z - 0.60), mat_index=MAT_TIMBER)
    joist_y0 = PORCH_Y0 + 0.62
    joist_y1 = BODY_Y0 - PLINTH_OUT - 0.04
    for jx in (-BODY_HX + 0.55, 0.0, BODY_HX - 0.55):
        kl.add_box(bm, (0.48, joist_y1 - joist_y0, 0.40), (jx, (joist_y0 + joist_y1) * 0.5, DECK_Z - 0.58), mat_index=MAT_TIMBER)

    # 3 Trapezoidal Concrete Umpak Footings along porch front!
    ump_y = PORCH_Y0 + 0.45
    for ux in (-BODY_HX + 0.55, 0.0, BODY_HX - 0.55):
        uh = DECK_Z - 0.78
        kl.add_box(bm, (1.18, 1.18, 0.48), (ux, ump_y, 0.24), mat_index=MAT_CONC)
        kl.add_box(bm, (0.94, 0.94, uh - 0.44), (ux, ump_y, 0.48 + (uh - 0.44) * 0.5), mat_index=MAT_CONC)

    # 3 Front Porch Timber Posts + EXACT 2 Corner Knee Braces (left & right only!)
    p_top_z = FRONT_EAVE_Z - 0.45
    p_bot_z = DECK_Z - 0.12
    for px in (-BODY_HX + 0.55, 0.0, BODY_HX - 0.55):
        kl.add_box(bm, (0.58, 0.58, p_top_z - p_bot_z), (px, ump_y, (p_bot_z + p_top_z) * 0.5), mat_index=MAT_TIMBER)
    # Porch front header beam sitting strictly ON TOP of the 3 posts
    kl.add_box(bm, (BODY_HX * 2.0 + 0.30, 0.54, 0.48), (0.0, ump_y, p_top_z + 0.24), mat_index=MAT_TIMBER)
    # 2 Diagonal Knee Braces (Left corner post -> inward +X; Right corner post -> inward -X!)
    kl.add_beam(bm, (-BODY_HX + 0.55, ump_y, p_top_z - 2.35), (-BODY_HX + 2.85, ump_y, p_top_z), 0.36, 0.36, mat_index=MAT_TIMBER)
    kl.add_beam(bm, (+BODY_HX - 0.55, ump_y, p_top_z - 2.35), (+BODY_HX - 2.85, ump_y, p_top_z), 0.36, 0.36, mat_index=MAT_TIMBER)

    # 1c. Four Main Lower Plank Walls WITH TRUE CUTOUTS (Door + 8 Window Cutouts!)
    # Posts at main corners & bay mullions (step proudly 0.10 studs outside wall thickness, span DECK_Z .. WALL_TOP_Z!)
    wall_post_z0 = DECK_Z
    wall_post_h = WALL_TOP_Z - wall_post_z0
    # Corner + middle posts on -X & +X gables & Front/Back walls
    for px in (-BODY_HX + 0.35, 0.0, BODY_HX - 0.35):
        kl.add_box(bm, (0.68, 0.72, wall_post_h), (px, BODY_Y1 - WALL_T * 0.5, wall_post_z0 + wall_post_h * 0.5), mat_index=MAT_TIMBER)
    for px in (-BODY_HX + 0.35, -3.55, +3.55, BODY_HX - 0.35):
        kl.add_box(bm, (0.62, 0.72, wall_post_h), (px, BODY_Y0 + WALL_T * 0.5, wall_post_z0 + wall_post_h * 0.5), mat_index=MAT_TIMBER)
    side_mid_y = (BODY_Y0 + BODY_Y1) * 0.5
    for sx in (-BODY_HX + 0.35, BODY_HX - 0.35):
        # Side center king-post goes ALL the way from DECK_Z up into RIDGE_Z!
        kl.add_box(bm, (0.72, 0.68, RIDGE_Z - 0.25 - wall_post_z0),
                   (sx, side_mid_y, (wall_post_z0 + RIDGE_Z - 0.25) * 0.5), mat_index=MAT_TIMBER)

    # Front Wall (-Y): divided into 3 bays strictly BETWEEN vertical posts!
    f_door_ops = [(-F_DOOR_W * 0.5, +F_DOOR_W * 0.5, DECK_Z, DECK_Z + DOOR_H + 1.0)]
    add_wall_with_cutouts(bm, "X", BODY_Y0 + WALL_T * 0.5, -3.24, +3.24, DECK_Z, BEAM_Z, WALL_T, f_door_ops, MAT_PLANK)
    for bx in (-7.95, +7.95):
        uw0, uw1 = (-BODY_HX + 0.69, -3.86) if bx < 0 else (3.86, BODY_HX - 0.69)
        add_wall_with_cutouts(bm, "X", BODY_Y0 + WALL_T * 0.5, uw0, uw1, DECK_Z, BEAM_Z, WALL_T,
                              [(bx - WIN_W * 0.5, bx + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_PLANK)

    # Back Wall (+Y): 2 rear cutout windows symmetrical!
    add_wall_with_cutouts(bm, "X", BODY_Y1 - WALL_T * 0.5, -BODY_HX + 0.69, -0.34, DECK_Z, BEAM_Z, WALL_T,
                          [(-6.4 - WIN_W * 0.5, -6.4 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_PLANK)
    add_wall_with_cutouts(bm, "X", BODY_Y1 - WALL_T * 0.5, +0.34, BODY_HX - 0.69, DECK_Z, BEAM_Z, WALL_T,
                          [(+6.4 - WIN_W * 0.5, +6.4 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_PLANK)

    # Left (-X) & Right (+X) Side Lower Plank Walls: 2 bays each, each bay has 1 window cutout!
    y_win_l = (BODY_Y0 + 0.72 + side_mid_y - 0.34) * 0.5   # front-side bay ~ -0.7
    y_win_r = (side_mid_y + 0.34 + BODY_Y1 - 0.72) * 0.5   # back-side bay ~ +6.1
    for sx in (-BODY_HX + WALL_T * 0.5, BODY_HX - WALL_T * 0.5):
        add_wall_with_cutouts(bm, "Y", sx, BODY_Y0 + 0.72, side_mid_y - 0.34, DECK_Z, BEAM_Z, WALL_T,
                              [(y_win_l - WIN_W * 0.5, y_win_l + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_PLANK)
        add_wall_with_cutouts(bm, "Y", sx, side_mid_y + 0.34, BODY_Y1 - 0.72, DECK_Z, BEAM_Z, WALL_T,
                              [(y_win_r - WIN_W * 0.5, y_win_r + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_PLANK)

    # Horizontal Mid-Beam Band split strictly between bay posts (0 overlap!)
    for ua, ub in ((-BODY_HX + 0.69, -3.86), (-3.24, +3.24), (+3.86, BODY_HX - 0.69)):
        kl.add_box(bm, (ub - ua, WALL_T + 0.14, 0.42), ((ua + ub) * 0.5, BODY_Y0 + WALL_T * 0.5, BEAM_Z + 0.21), mat_index=MAT_TIMBER)
    for ua, ub in ((-BODY_HX + 0.69, -0.34), (+0.34, BODY_HX - 0.69)):
        kl.add_box(bm, (ub - ua, WALL_T + 0.14, 0.42), ((ua + ub) * 0.5, BODY_Y1 - WALL_T * 0.5, BEAM_Z + 0.21), mat_index=MAT_TIMBER)
    for sx in (-BODY_HX + WALL_T * 0.5, BODY_HX - WALL_T * 0.5):
        for ya, yb in ((BODY_Y0 + 0.72, side_mid_y - 0.34), (side_mid_y + 0.34, BODY_Y1 - 0.72)):
            kl.add_box(bm, (WALL_T + 0.14, yb - ya, 0.42), (sx, (ya + yb) * 0.5, BEAM_Z + 0.21), mat_index=MAT_TIMBER)

    # 1d. Upper Woven Bamboo GEDEK Frieze & Gable Triangles strictly between bay posts!
    g_z0 = BEAM_Z + 0.42
    g_h = WALL_TOP_Z - g_z0 - 0.04
    for ua, ub in ((-BODY_HX + 0.69, -3.86), (-3.24, +3.24), (+3.86, BODY_HX - 0.69)):
        kl.add_box(bm, (ub - ua, WALL_T * 0.85, g_h), ((ua + ub) * 0.5, BODY_Y0 + WALL_T * 0.5, g_z0 + g_h * 0.5), mat_index=MAT_GEDEK)
    for ua, ub in ((-BODY_HX + 0.69, -0.34), (+0.34, BODY_HX - 0.69)):
        kl.add_box(bm, (ub - ua, WALL_T * 0.85, g_h), ((ua + ub) * 0.5, BODY_Y1 - WALL_T * 0.5, g_z0 + g_h * 0.5), mat_index=MAT_GEDEK)
    for sx in (-BODY_HX + WALL_T * 0.5, BODY_HX - WALL_T * 0.5):
        kl.add_box(bm, (WALL_T * 0.85, side_mid_y - 0.34 - (BODY_Y0 + 0.72), g_h),
                   (sx, (BODY_Y0 + 0.72 + side_mid_y - 0.34) * 0.5, g_z0 + g_h * 0.5), mat_index=MAT_GEDEK)
        kl.add_box(bm, (WALL_T * 0.85, BODY_Y1 - 0.72 - (side_mid_y + 0.34), g_h),
                   (sx, (side_mid_y + 0.34 + BODY_Y1 - 0.72) * 0.5, g_z0 + g_h * 0.5), mat_index=MAT_GEDEK)
        # Upper gable horizontal timber tie beam + triangular gedek fill!
        kl.add_box(bm, (WALL_T + 0.14, BODY_Y1 - BODY_Y0 - 1.44, 0.44), (sx, side_mid_y, WALL_TOP_Z + 0.22), mat_index=MAT_TIMBER)
        add_gable_triangle_fill(bm, sx, WALL_T * 0.80, BODY_Y0 + 0.72, APEX_Y, BODY_Y1 - 0.72,
                                WALL_TOP_Z + 0.44, RIDGE_Z - 0.25, mat_index=MAT_GEDEK)

    # 1e. Exposed Roof Rafters, Purlin Stubs & Gable Verge Boards (lowered cleanly below roof soffit!)
    for rx in (-BODY_HX - 1.9, -6.8, 0.0, +6.8, BODY_HX + 1.9):
        kl.add_beam(bm, (rx, APEX_Y - 0.12, RIDGE_Z - 0.56), (rx, FRONT_KNEE_Y + 0.05, FRONT_KNEE_Z - 0.52), 0.32, 0.32, mat_index=MAT_TIMBER)
        kl.add_beam(bm, (rx, FRONT_KNEE_Y - 0.05, FRONT_KNEE_Z - 0.52), (rx, FRONT_EAVE_Y + 0.15, FRONT_EAVE_Z - 0.38), 0.30, 0.30, mat_index=MAT_TIMBER)
        kl.add_beam(bm, (rx, APEX_Y + 0.12, RIDGE_Z - 0.56), (rx, BACK_KNEE_Y - 0.05, BACK_KNEE_Z - 0.52), 0.32, 0.32, mat_index=MAT_TIMBER)
        kl.add_beam(bm, (rx, BACK_KNEE_Y + 0.05, BACK_KNEE_Z - 0.52), (rx, BACK_EAVE_Y - 0.15, BACK_EAVE_Z - 0.38), 0.30, 0.30, mat_index=MAT_TIMBER)
    # 8 Exposed front & back intermediate rafter tails under flared eaves (strictly below soffit!)
    for ix in (-10.8, -8.1, -5.4, -2.7, 2.7, 5.4, 8.1, 10.8):
        kl.add_beam(bm, (ix, PORCH_Y0 + 0.30, front_roof_z(PORCH_Y0 + 0.30) - 0.48),
                    (ix, FRONT_EAVE_Y + 0.20, FRONT_EAVE_Z - 0.42), 0.24, 0.24, mat_index=MAT_TIMBER)
        kl.add_beam(bm, (ix, BACK_KNEE_Y + 0.08, back_roof_z(BACK_KNEE_Y + 0.08) - 0.48),
                    (ix, BACK_EAVE_Y - 0.20, BACK_EAVE_Z - 0.42), 0.24, 0.24, mat_index=MAT_TIMBER)
    # Purlin stubs projecting past -X & +X gable faces!
    for py, pz in ((APEX_Y, RIDGE_Z - 0.72), (-0.8, 16.1), (+6.2, 16.1), (FRONT_KNEE_Y, FRONT_KNEE_Z - 0.70), (BACK_KNEE_Y, BACK_KNEE_Z - 0.70)):
        kl.add_box(bm, (ROOF_HX * 2.0 - 0.4, 0.36, 0.36), (0.0, py, pz), mat_index=MAT_TIMBER)

    # 1f. Stepped Flared Kampung Clay-Tile Roof (7 upper steep + 4 lower flared courses per side -> 0 slope overlap!)
    add_sloped_roof_strip(bm, ROOF_HX - 0.15, APEX_Y, RIDGE_Z - 0.20, FRONT_KNEE_Y, FRONT_KNEE_Z - 0.20, 0.14, MAT_TIMBER)
    add_sloped_roof_strip(bm, ROOF_HX - 0.15, FRONT_KNEE_Y, FRONT_KNEE_Z - 0.20, FRONT_EAVE_Y + 0.12, FRONT_EAVE_Z - 0.16, 0.14, MAT_TIMBER)
    add_sloped_roof_strip(bm, ROOF_HX - 0.15, APEX_Y, RIDGE_Z - 0.20, BACK_KNEE_Y, BACK_KNEE_Z - 0.20, 0.14, MAT_TIMBER)
    add_sloped_roof_strip(bm, ROOF_HX - 0.15, BACK_KNEE_Y, BACK_KNEE_Z - 0.20, BACK_EAVE_Y - 0.12, BACK_EAVE_Z - 0.16, 0.14, MAT_TIMBER)

    def add_stepped_slope(segs_spec, y_fn):
        for seg_idx, (y_hi, y_lo, n_steps) in enumerate(segs_spec):
            for c in range(n_steps):
                t0, t1 = c / n_steps, (c + 1.0) / n_steps
                yt = y_hi + (y_lo - y_hi) * t0
                yb = y_hi + (y_lo - y_hi) * t1
                zt = y_fn(yt) - 0.06
                zb = y_fn(yb) + 0.06
                # Micro-offset X width slightly per course (0.02 studs) so side X end-caps NEVER Z-fight!
                hx_step = ROOF_HX - ((c + seg_idx * 7) % 2) * 0.025
                add_sloped_roof_strip(bm, hx_step, yt, zt, yb, zb, 0.16, MAT_TILE)

    add_stepped_slope([(APEX_Y, FRONT_KNEE_Y, 7), (FRONT_KNEE_Y, FRONT_EAVE_Y, 4)], front_roof_z)
    add_stepped_slope([(APEX_Y, BACK_KNEE_Y, 7), (BACK_KNEE_Y, BACK_EAVE_Y, 3)], back_roof_z)

    # Half-round terracotta ridge cap along roof peak!
    kl.add_cyl(bm, 0.42, ROOF_HX * 2.0 + 0.25, (0.0, APEX_Y, RIDGE_Z + 0.24),
               segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=MAT_RIDGE)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_shell = bpy.data.meshes.new("rumah_kayu_tua_high")
    bm.to_mesh(m_shell); bm.free()
    shell_obj = bpy.data.objects.new("rumah_kayu_tua_high", m_shell)
    bpy.context.collection.objects.link(shell_obj)
    for ms in mats_shell:
        shell_obj.data.materials.append(ms)
    kl.select_only(shell_obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(40.0), island_margin=0.005)
    bpy.ops.object.mode_set(mode="OBJECT")

    # =======================================================================
    # PART 2: rumah_kayu_door — Hinged Plank Front Door (0.00 gap closed!)
    # =======================================================================
    mat_shut = make_weathered_timber_mat("RK_ShutterWalnut", "#7A5D46", "#614734", "#473223", vertical_plank=False)
    mat_knob = kl.make_matte_material("RK_DoorKnob", "#B5995D", roughness=0.48)

    bmd = bmesh.new()
    f_clear = F_DOOR_W - FRM_T * 2.0
    dh = DOOR_H - FRM_T - 0.12
    dt = 0.22
    st = 0.36
    iw = f_clear - st * 2.0
    kl.add_box(bmd, (st, dt, dh), (st * 0.5, 0.0, dh * 0.5), mat_index=0)
    kl.add_box(bmd, (st, dt, dh), (f_clear - st * 0.5, 0.0, dh * 0.5), mat_index=0)
    for rz, rh in ((0.28, 0.56), (3.15, 0.38), (dh - 0.26, 0.52)):
        kl.add_box(bmd, (iw, dt * 0.92, rh), (f_clear * 0.5, 0.0, rz), mat_index=0)
    # Tightly meeting panels (0.56..2.96 & 3.34..dh-0.52 -> ZERO slit gap!)
    kl.add_box(bmd, (iw, dt * 0.50, 2.40), (f_clear * 0.5, 0.0, 1.76), mat_index=0)
    kl.add_box(bmd, (iw, dt * 0.50, dh - 3.86), (f_clear * 0.5, 0.0, 3.34 + (dh - 3.86) * 0.5), mat_index=0)
    for sy in (-1, 1):
        kl.add_cyl(bmd, 0.12, 0.14, (f_clear - 0.34, sy * (dt * 0.5 + 0.07), 3.30),
                   segs=7, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=1)
    bmesh.ops.recalc_face_normals(bmd, faces=bmd.faces)
    md = bpy.data.meshes.new("rumah_kayu_door")
    bmd.to_mesh(md); bmd.free()
    door_obj = bpy.data.objects.new("rumah_kayu_door", md)
    bpy.context.collection.objects.link(door_obj)
    door_obj.data.materials.append(mat_shut)
    door_obj.data.materials.append(mat_knob)
    door_obj.location = ((-F_DOOR_W * 0.5 + FRM_T) * STUD, (BODY_Y0 + WALL_T * 0.5) * STUD, FLOOR_Z * STUD)
    door_obj.rotation_euler = (0.0, 0.0, math.radians(64.0))

    # =======================================================================
    # PART 3: rumah_kayu_shutters — Door Jamb + 8 Window Frames & Shutters
    # =======================================================================
    bms = bmesh.new()
    # Door frame + horizontal slotted transom
    jamb_top = DECK_Z + DOOR_H + 1.0
    for sx in (-F_DOOR_W * 0.5 + FRM_T * 0.5, +F_DOOR_W * 0.5 - FRM_T * 0.5):
        kl.add_box(bms, (FRM_T, WALL_T + 0.16, jamb_top - DECK_Z), (sx, BODY_Y0 + WALL_T * 0.5, (DECK_Z + jamb_top) * 0.5), mat_index=0)
    kl.add_box(bms, (f_clear, WALL_T + 0.10, FRM_T), (0.0, BODY_Y0 + WALL_T * 0.5, DECK_Z + DOOR_H - FRM_T * 0.5), mat_index=0)
    kl.add_box(bms, (f_clear, WALL_T + 0.10, FRM_T), (0.0, BODY_Y0 + WALL_T * 0.5, jamb_top - FRM_T * 0.5), mat_index=0)
    for b in range(2):
        bz = DECK_Z + DOOR_H + 0.25 + b * 0.35
        kl.add_box(bms, (f_clear - 0.06, 0.36, 0.08), (0.0, BODY_Y0 + WALL_T * 0.5, bz), rot_euler=(-0.35, 0, 0), mat_index=0)

    def add_window_shutter_unit(axis, pos, uc):
        st_thk = WALL_T + 0.16
        rl_thk = WALL_T + 0.10
        ft = 0.18
        vh = WIN_Z1 - WIN_Z0
        zc = (WIN_Z0 + WIN_Z1) * 0.5
        rail_w = WIN_W - ft * 2.0
        sh_top = WIN_Z1 - 0.78  # Upper 0.78 is 3-slat jalusi transom above double shutters!
        sh_h = sh_top - WIN_Z0 - ft * 1.4
        sh_zc = (WIN_Z0 + ft + sh_top - ft * 0.5) * 0.5
        leaf_w = (rail_w - 0.04) * 0.5
        if axis == "X":
            kl.add_box(bms, (ft, st_thk, vh), (uc - WIN_W * 0.5 + ft * 0.5, pos, zc), mat_index=0)
            kl.add_box(bms, (ft, st_thk, vh), (uc + WIN_W * 0.5 - ft * 0.5, pos, zc), mat_index=0)
            for rz in (WIN_Z0 + ft * 0.5, sh_top - ft * 0.5, WIN_Z1 - ft * 0.5):
                kl.add_box(bms, (rail_w, rl_thk, ft), (uc, pos, rz), mat_index=0)
            for b in range(2):
                kl.add_box(bms, (rail_w - 0.06, 0.34, 0.08), (uc, pos, sh_top + 0.22 + b * 0.25), rot_euler=(-0.35, 0, 0), mat_index=0)
            # Paired outward-cracked double wood shutters WITH recessed center rail relief!
            out_dir = -1.0 if pos < 0 else +1.0
            for side in (-1.0, 1.0):
                hinge_x = uc + side * (rail_w * 0.5 - 0.02)
                ang = side * out_dir * math.radians(22.0)
                cx_rel = -side * leaf_w * 0.48
                wx = hinge_x + math.cos(ang) * cx_rel
                wy = pos + out_dir * (WALL_T * 0.45) + math.sin(ang) * cx_rel
                kl.add_box(bms, (leaf_w, 0.14, sh_h), (wx, wy, sh_zc), rot_euler=(0, 0, ang), mat_index=1)
                # Horizontal middle muntin & top/bottom proud trim strip (0 overlap!)
                kl.add_box(bms, (leaf_w - 0.14, 0.20, 0.18), (wx, wy, sh_zc), rot_euler=(0, 0, ang), mat_index=0)
        else:
            kl.add_box(bms, (st_thk, ft, vh), (pos, uc - WIN_W * 0.5 + ft * 0.5, zc), mat_index=0)
            kl.add_box(bms, (st_thk, ft, vh), (pos, uc + WIN_W * 0.5 - ft * 0.5, zc), mat_index=0)
            for rz in (WIN_Z0 + ft * 0.5, sh_top - ft * 0.5, WIN_Z1 - ft * 0.5):
                kl.add_box(bms, (rl_thk, rail_w, ft), (pos, uc, rz), mat_index=0)
            for b in range(2):
                kl.add_box(bms, (0.34, rail_w - 0.06, 0.08), (pos, uc, sh_top + 0.22 + b * 0.25), rot_euler=(0, 0.35, 0), mat_index=0)
            out_dir = -1.0 if pos < 0 else +1.0
            for side in (-1.0, 1.0):
                hinge_y = uc + side * (rail_w * 0.5 - 0.02)
                ang = -side * out_dir * math.radians(22.0)
                cy_rel = -side * leaf_w * 0.48
                wy = hinge_y + math.cos(ang) * cy_rel
                wx = pos + out_dir * (WALL_T * 0.45) - math.sin(ang) * cy_rel
                kl.add_box(bms, (0.14, leaf_w, sh_h), (wx, wy, sh_zc), rot_euler=(0, 0, ang), mat_index=1)
                kl.add_box(bms, (0.20, leaf_w - 0.14, 0.18), (wx, wy, sh_zc), rot_euler=(0, 0, ang), mat_index=0)

    for bx in (-7.95, +7.95):
        add_window_shutter_unit("X", BODY_Y0 + WALL_T * 0.5, bx)
    for bx in (-6.4, +6.4):
        add_window_shutter_unit("X", BODY_Y1 - WALL_T * 0.5, bx)
    for sx in (-BODY_HX + WALL_T * 0.5, BODY_HX - WALL_T * 0.5):
        for wy in (y_win_l, y_win_r):
            add_window_shutter_unit("Y", sx, wy)

    bmesh.ops.recalc_face_normals(bms, faces=bms.faces)
    ms_mesh = bpy.data.meshes.new("rumah_kayu_shutters")
    bms.to_mesh(ms_mesh); bms.free()
    shut_obj = bpy.data.objects.new("rumah_kayu_shutters", ms_mesh)
    bpy.context.collection.objects.link(shut_obj)
    shut_obj.data.materials.append(mats_shell[MAT_TIMBER])
    shut_obj.data.materials.append(mat_shut)

    # =======================================================================
    # PART 4: rumah_kayu_props — Interior Amben Bench & Table (spacious R15!)
    # =======================================================================
    bmp = bmesh.new()
    # Woven wooden amben platform tucked in back-left interior corner
    kl.add_box(bmp, (7.4, 3.8, 0.22), (-6.4, BODY_Y1 - 2.6, FLOOR_Z + 1.25), mat_index=0)
    for lx in (-9.6, -3.2):
        for ly in (BODY_Y1 - 4.1, BODY_Y1 - 1.1):
            kl.add_box(bmp, (0.34, 0.34, 1.14), (lx, ly, FLOOR_Z + 0.57), mat_index=0)
    # Small wooden table tucked in back-right corner
    kl.add_box(bmp, (4.4, 2.8, 0.20), (6.8, BODY_Y1 - 2.3, FLOOR_Z + 2.25), mat_index=0)
    for lx in (4.9, 8.7):
        for ly in (BODY_Y1 - 3.4, BODY_Y1 - 1.2):
            kl.add_box(bmp, (0.30, 0.30, 2.15), (lx, ly, FLOOR_Z + 1.075), mat_index=0)
    bmesh.ops.recalc_face_normals(bmp, faces=bmp.faces)
    mp_mesh = bpy.data.meshes.new("rumah_kayu_props")
    bmp.to_mesh(mp_mesh); bmp.free()
    props_obj = bpy.data.objects.new("rumah_kayu_props", mp_mesh)
    bpy.context.collection.objects.link(props_obj)
    props_obj.data.materials.append(mat_shut)

    # =======================================================================
    # PART 5: rumah_kayu_glass — Clear Glass Panes in True Cutout Windows
    # =======================================================================
    glass_mat = bpy.data.materials.new("RK_WindowGlass")
    glass_mat.use_nodes = True
    gb = glass_mat.node_tree.nodes.get("Principled BSDF")
    gb.inputs["Base Color"].default_value = kl.hex_to_linear("#CFD8D6")
    gb.inputs["Roughness"].default_value = 0.06; gb.inputs["Metallic"].default_value = 0.0; gb.inputs["Alpha"].default_value = 0.09
    if "Transmission Weight" in gb.inputs:
        gb.inputs["Transmission Weight"].default_value = 0.0
    if hasattr(glass_mat, "surface_render_method"):
        glass_mat.surface_render_method = "BLENDED"
    glass_mat.use_backface_culling = False

    bmg = bmesh.new()
    gw, gh = WIN_W - 0.52, (WIN_Z1 - 0.85) - (WIN_Z0 + 0.24)
    gzc = (WIN_Z0 + 0.24 + WIN_Z1 - 0.85) * 0.5
    for bx in (-7.95, +7.95):
        kl.add_box(bmg, (gw, 0.04, gh), (bx, BODY_Y0 + WALL_T * 0.5, gzc), mat_index=0)
    for bx in (-6.4, +6.4):
        kl.add_box(bmg, (gw, 0.04, gh), (bx, BODY_Y1 - WALL_T * 0.5, gzc), mat_index=0)
    for sx in (-BODY_HX + WALL_T * 0.5, BODY_HX - WALL_T * 0.5):
        for wy in (y_win_l, y_win_r):
            kl.add_box(bmg, (0.04, gw, gh), (sx, wy, gzc), mat_index=0)
    glass_obj = kl.finalize_mesh("rumah_kayu_glass", bmg, [glass_mat], island_margin=0.02)

    # -----------------------------------------------------------------------
    # Validation, ZERO Z-Fighting Audit & R15 Check
    # -----------------------------------------------------------------------
    parts_bake = [door_obj, shut_obj, props_obj]
    all_objs = [shell_obj] + parts_bake + [glass_obj]

    bpy.ops.object.select_all(action="DESELECT")
    for po in parts_bake:
        po.select_set(True)
    bpy.context.view_layer.objects.active = shut_obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(46.0), island_margin=0.008)
    bpy.ops.object.mode_set(mode="OBJECT")

    def _poly_clip_2d(subj, clip):
        def inside(p, a, b): return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-7
        def inter(p1, p2, a, b):
            dc = (a[0] - b[0], a[1] - b[1]); dp = (p1[0] - p2[0], p1[1] - p2[1])
            n1 = a[0] * b[1] - a[1] * b[0]; n2 = p1[0] * p2[1] - p1[1] * p2[0]
            den = dc[0] * dp[1] - dc[1] * dp[0]
            return p1 if abs(den) < 1e-12 else ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)
        out = list(subj)
        for ii in range(len(clip)):
            a, b = clip[ii - 1], clip[ii]; inp, out = out, []
            if not inp: break
            s = inp[-1]
            for e in inp:
                if inside(e, a, b):
                    if not inside(s, a, b): out.append(inter(s, e, a, b))
                    out.append(e)
                elif inside(s, a, b): out.append(inter(s, e, a, b))
                s = e
        return out

    def _poly_area_2d(pts):
        return 0.0 if len(pts) < 3 else 0.5 * abs(sum(pts[ii][0] * pts[(ii + 1) % len(pts)][1] - pts[(ii + 1) % len(pts)][0] * pts[ii][1] for ii in range(len(pts))))

    def run_zfight_audit(tag):
        bpy.context.view_layer.update()
        faces = []
        for o in all_objs:
            bc_z = bmesh.new(); bc_z.from_mesh(o.data); bc_z.transform(o.matrix_world); bc_z.normal_update()
            for f in bc_z.faces:
                pts = [v.co.copy() for v in f.verts]; n = f.normal.normalized(); c = f.calc_center_median()
                faces.append((o.name, pts, n, c, c.dot(n),
                              Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
                              Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))))
            bc_z.free()
        same_hits = 0
        for i in range(len(faces)):
            o1, pts1, n1, c1, d1, bmin1, bmax1 = faces[i]
            ref = Vector((1, 0, 0)) if abs(n1.x) < 0.8 else Vector((0, 1, 0))
            u = n1.cross(ref).normalized(); v = n1.cross(u).normalized()
            p2_1 = [((p - c1).dot(u), (p - c1).dot(v)) for p in pts1]
            if sum(p2_1[k][0] * p2_1[(k + 1) % len(p2_1)][1] - p2_1[(k + 1) % len(p2_1)][0] * p2_1[k][1] for k in range(len(p2_1))) < 0:
                p2_1 = list(reversed(p2_1))
            for j in range(i + 1, len(faces)):
                o2, pts2, n2, c2, d2, bmin2, bmax2 = faces[j]
                if n1.dot(n2) < 0.995 or abs(d1 - d2) > 0.005: continue
                if (bmax1.x + 1e-4 < bmin2.x or bmax2.x + 1e-4 < bmin1.x or
                    bmax1.y + 1e-4 < bmin2.y or bmax2.y + 1e-4 < bmin1.y or
                    bmax1.z + 1e-4 < bmin2.z or bmax2.z + 1e-4 < bmin1.z):
                    continue
                p2_2 = [((p - c1).dot(u), (p - c1).dot(v)) for p in pts2]
                if sum(p2_2[k][0] * p2_2[(k + 1) % len(p2_2)][1] - p2_2[(k + 1) % len(p2_2)][0] * p2_2[k][1] for k in range(len(p2_2))) < 0:
                    p2_2 = list(reversed(p2_2))
                area = _poly_area_2d(_poly_clip_2d(p2_1, p2_2))
                if area > 1e-4:
                    same_hits += 1
                    print(f"Z-FIGHT [{tag}]: {o1} vs {o2} area={area:.5f}m2 c1={tuple(round(x/STUD,2) for x in c1)} c2={tuple(round(x/STUD,2) for x in c2)}")
        print(f"Z-FIGHT AUDIT [{tag}]: real_same_facing_polygon_overlaps = {same_hits}")
        assert same_hits == 0, f"[{tag}] Found {same_hits} same-facing coplanar overlaps!"

    run_zfight_audit("OPEN_DOOR")
    _sr = tuple(door_obj.rotation_euler)
    door_obj.rotation_euler = (0.0, 0.0, 0.0)
    run_zfight_audit("CLOSED_DOOR")
    door_obj.rotation_euler = _sr

    total_tris = 0
    for o in all_objs:
        bc = bmesh.new(); bc.from_mesh(o.data)
        t = sum(len(f.verts) - 2 for f in bc.faces)
        nm = len([e for e in bc.edges if not e.is_manifold])
        isl, inv = kl._count_inverted_islands(bc); bc.free()
        assert nm == 0 and inv == 0, f"[{o.name}] nm={nm} inv={inv}"
        total_tris += t
        print(f"VALIDATION PART {o.name:20s}: tris={t:4d}, islands={isl:3d}, inv={inv}, nm={nm}")

    meta_main = kl.validate_piece(shell_obj, max_tris=4500, require_closed=True)
    assert total_tris <= 4500, f"Combined tris {total_tris} > 4500!"
    print(f"TOTAL COMBINED TRIS: {total_tris} / 4500 budget ({len(all_objs)} separate parts)")
    print(
        f"R15 ENTERABILITY: frontDoor={f_clear:.2f}W x {dh:.2f}H | porchDepth={porch_dep_y:.2f} | "
        f"porchHead={p_top_z - DECK_Z:.2f} | interiorFloor={(BODY_HX-WALL_T)*2:.1f}W x {BODY_Y1-BODY_Y0-WALL_T*2:.1f}D studs"
    )

    kl.ensure_dir(TEX_DIR)
    tex_shell = bake_objects_to_pbr([shell_obj], "rumah_kayu_shell", tex_size=1024)
    _sr = tuple(door_obj.rotation_euler); door_obj.rotation_euler = (0.0, 0.0, 0.0)
    tex_parts = bake_objects_to_pbr(parts_bake, "rumah_kayu_parts", tex_size=1024)
    door_obj.rotation_euler = _sr

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"; sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "rumah_kayu_tua_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs: o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False)

    kl.write_meta(
        {
            "asset": "rumah_kayu_tua",
            "version": 1,
            "reference": "docs/concept/ref_3d_rumah_kayu_bengkel.jpg",
            "totalTriangles": total_tris,
            "budgetMaxTris": 4500,
            "dimensionsStuds": meta_main["dimensionsStuds"],
            "separateParts": [o.name for o in all_objs],
            "glb": glb_path,
            "shellTextures": tex_shell,
            "partsTextures": tex_parts,
        },
        os.path.join(MESH_DIR, "rumah_kayu_tua_high.meta.json"),
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_rumah_kayu_tua()
