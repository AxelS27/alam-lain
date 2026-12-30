"""Desa Wening — 07. Musholla Desa (Rural Central Java Village Prayer Hall).

Reference: docs/concept/ref_3d_musholla_cungkup.jpg (left side) & zone1_alun_alun_pendopo_musholla.jpg
Measured Reference Proportions:
- Projected 3/4 W/H ratio: ~1.20
- Whitewashed painted brick walls with mossy concrete plinth & corner pilasters
- Signature 2-tier olive-green clay-tile Tajug roof separated by clerestory
  louver gap, topped by silver-pewter onion mustoko/finial
- Right-side wudhu porch with sloped olive-tile awning, 2 concrete columns,
  cream ceramic-tiled splash wall, 2 brass faucets, & mossy water trough

Budget: <= 4,500 tris combined (Hero Landmark tier, docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)

Editable Separated MeshParts (in build/meshes/musholla_desa_high.glb):
1. musholla_desa_high     — Main brick hall (true door, vent & window cutouts!),
                            plinth, doorstep, corner pilasters, 2-tier tajug roof,
                            silver mustoko spire, porch floor/columns/awning.
2. musholla_door_front    — Sage-green wooden front door (hinged open 74 deg;
                            0.00 gap flush when closed!).
3. musholla_door_side_L   — Left leaf of porch double door (open 78 deg; 0.00 closed).
4. musholla_door_side_R   — Right leaf of porch double door (open 72 deg; 0.00 closed).
5. musholla_vents         — Green jalusi louver blades, transoms & window frames.
6. musholla_wudhu         — Tiled wudhu station, 2 brass taps, trough & water plane.
7. musholla_props         — Interior woven green prayer mats & wooden rekal stand.
8. musholla_glass         — Clear transparent glass panes for back cutout windows.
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
# Reference-Calibrated Dimensions (Roblox studs; Front = -Y, Porch = +X)
# Total extent centered nicely near X = +5.2 (shift X slightly or build cleanly)
# ---------------------------------------------------------------------------
HALL_HX = 11.40            # 22.8 studs main prayer hall X width (interior ~20.8W!)
HALL_HY = 11.40            # 22.8 studs main prayer hall Y depth (interior ~20.8D!)
WALL_T = 1.00              # Substantial brick wall thickness
DECK_Z = 2.00              # Raised mossy concrete plinth height
WALL_TOP_Z = 14.50         # Top of brick walls & corner pilasters

# Side Wudhu Porch on +X
PORCH_X0 = HALL_HX
PORCH_X1 = HALL_HX + 11.40 # Extends +11.4 studs to X = 22.80!
PORCH_COL_X = PORCH_X1 - 0.90
PORCH_COL_Y = HALL_HY - 0.90

# Main Door (-Y front) & Side Double Door (+X porch)
F_DOOR_W = 4.60            # Frame outer width (clear = 4.00 >= R15 min!)
S_DOOR_W = 5.40            # Double frame outer width (clear = 4.80 >= R15 min!)
DOOR_H = 8.40              # Walkable door height above DECK_Z
DOOR_TOP_Z = DECK_Z + DOOR_H  # 10.40
TRANSOM_TOP_Z = 12.10      # Green jalusi transom above doors
FRM_T = 0.30

# Upper Wall Vents (real cutouts flanking doors!)
VENT_W = 3.00
VENT_H = 1.95
VENT_Z0 = 10.15
VENT_Z1 = 12.10

# Lower Tajug Roof Skirt (over main hall only, centered at (0,0))
L_OUT_HX = 14.30           # 28.6 studs square lower eave overhang
L_OUT_HY = 14.30
L_EAVE_Z = 14.55
L_IN_HX = 7.15
L_IN_HY = 7.15
L_TOP_Z = 20.15

# Upper Tajug Crown (sits over bold 1.50-stud slatted clerestory shadow gap Z=20.15..21.65)
U_BOT_HX = 7.80
U_BOT_HY = 7.80
U_BOT_Z = 21.65
U_TOP_HX = 0.55            # Sharp traditional Javanese tajug pyramid apex!
U_TOP_HY = 0.55
U_TOP_Z = 30.25

# Silver Mustoko Finial (Z = 30.15 -> 35.10; brings ref W/H right to ~1.20!)
FINIAL_TOP_Z = 35.10

# Side Porch Sloped Roof (sloping from +X wall out to porch columns)
AWN_X_TOP = HALL_HX - 0.25
AWN_Z_TOP = 14.35
AWN_X_BOT = PORCH_X1 + 1.45
AWN_Z_BOT = 12.00


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def add_hip_frustum_ring(bm, hx_out, hy_out, z_out, hx_in, hy_in, z_in, thick_z, mat_index=0):
    def qv(hx, hy, z):
        return [
            bm.verts.new((-hx * STUD, -hy * STUD, z * STUD)),
            bm.verts.new((+hx * STUD, -hy * STUD, z * STUD)),
            bm.verts.new((+hx * STUD, +hy * STUD, z * STUD)),
            bm.verts.new((-hx * STUD, +hy * STUD, z * STUD)),
        ]
    ou, ol = qv(hx_out, hy_out, z_out + thick_z), qv(hx_out, hy_out, z_out)
    iu, il = qv(hx_in, hy_in, z_in + thick_z), qv(hx_in, hy_in, z_in)
    faces = []
    for i in range(4):
        j = (i + 1) % 4
        faces.append(bm.faces.new([ou[i], ou[j], iu[j], iu[i]]))
        faces.append(bm.faces.new([il[i], il[j], ol[j], ol[i]]))
        faces.append(bm.faces.new([ol[i], ol[j], ou[j], ou[i]]))
        faces.append(bm.faces.new([iu[i], iu[j], il[j], il[i]]))
    for f in faces:
        f.material_index = mat_index


def add_sloped_slab_y(bm, x_top, z_top, x_bot, z_bot, hy, thick_z, mat_index):
    """Closed 6-face sloped roof step running along Y (porch awning on +X)."""
    xt, xb = x_top * STUD, x_bot * STUD
    y0, y1 = -hy * STUD, hy * STUD
    v = [
        bm.verts.new((xt, y0, z_top * STUD)),
        bm.verts.new((xt, y1, z_top * STUD)),
        bm.verts.new((xb, y1, z_bot * STUD)),
        bm.verts.new((xb, y0, z_bot * STUD)),
        bm.verts.new((xt, y0, (z_top + thick_z) * STUD)),
        bm.verts.new((xt, y1, (z_top + thick_z) * STUD)),
        bm.verts.new((xb, y1, (z_bot + thick_z) * STUD)),
        bm.verts.new((xb, y0, (z_bot + thick_z) * STUD)),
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


def add_wall_with_cutouts(bm, axis: str, pos: float, span_min: float, span_max: float,
                          z_bot: float, z_top: float, thick: float, openings: list, mat_index: int):
    """Build a watertight brick wall with TRUE rectangular cutouts for doors, vents, & windows!

    openings: list of (u0, u1, z0, z1) non-overlapping rectangles along span axis.
    Splits span vertically by every opening's X/Y interval and builds non-opening bands.
    """
    u_cuts = sorted({span_min, span_max} | {op[0] for op in openings} | {op[1] for op in openings})
    for i in range(len(u_cuts) - 1):
        u0, u1 = u_cuts[i], u_cuts[i + 1]
        if u1 - u0 < 0.02:
            continue
        uc = (u0 + u1) * 0.5
        uw = u1 - u0
        # Collect vertical voids inside [u0, u1]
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
            if axis == "X":  # wall runs along X at Y = pos
                kl.add_box(bm, (uw, thick, sz), (uc, pos, zc), mat_index=mat_index)
            else:            # wall runs along Y at X = pos
                kl.add_box(bm, (thick, uw, sz), (pos, uc, zc), mat_index=mat_index)


# ---------------------------------------------------------------------------
# Procedural Reference-Sampled Materials (Linear RGB + Crevice AO!)
# ---------------------------------------------------------------------------
def _wire_ao_tint(nt, color_socket, ao_dist_m=0.45, ao_strength=0.42):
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


def make_olive_tile_mat(name: str, is_ridge: bool = False):
    """Distinctive rural Javanese mossy sage-olive clay roof tiles (musholla_crop.png)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = "ABSOLUTE"
    abs_ny = nt.nodes.new("ShaderNodeMath"); abs_ny.operation = "ABSOLUTE"
    nt.links.new(sep_n.outputs["X"], abs_nx.inputs[0])
    nt.links.new(sep_n.outputs["Y"], abs_ny.inputs[0])
    is_side = nt.nodes.new("ShaderNodeMath"); is_side.operation = "GREATER_THAN"
    nt.links.new(abs_nx.outputs["Value"], is_side.inputs[0])
    nt.links.new(abs_ny.outputs["Value"], is_side.inputs[1])

    cf = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], cf.inputs["X"])
    nt.links.new(sep.outputs["Z"], cf.inputs["Y"])
    cs = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["Y"], cs.inputs["X"])
    nt.links.new(sep.outputs["Z"], cs.inputs["Y"])

    mix_uv = nt.nodes.new("ShaderNodeMix"); mix_uv.data_type = "VECTOR"
    nt.links.new(is_side.outputs["Value"], mix_uv.inputs["Factor"])
    nt.links.new(cf.outputs["Vector"], mix_uv.inputs[4])
    nt.links.new(cs.outputs["Vector"], mix_uv.inputs[5])

    if is_ridge:
        n_r = nt.nodes.new("ShaderNodeTexNoise")
        n_r.inputs["Scale"].default_value = 3.0; n_r.inputs["Detail"].default_value = 7.0
        nt.links.new(tc.outputs["Object"], n_r.inputs["Vector"])
        rc = nt.nodes.new("ShaderNodeValToRGB")
        set_ramp_stops(rc.color_ramp, [
            (0.25, kl.hex_to_linear("#62664B")),
            (0.58, kl.hex_to_linear("#82856C")),
            (0.85, kl.hex_to_linear("#989984")),
        ])
        nt.links.new(n_r.outputs["Fac"], rc.inputs["Fac"])
        bsdf.inputs["Roughness"].default_value = 0.90
        nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.35, 0.38), bsdf.inputs["Base Color"])
        return mat

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 4.2
    brick.inputs["Mortar Size"].default_value = 0.068
    brick.inputs["Mortar Smooth"].default_value = 0.28
    brick.inputs["Brick Width"].default_value = 0.58
    brick.inputs["Row Height"].default_value = 0.50
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#8D8B62")  # sage-olive glaze!
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#757450")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#3A3B28")
    nt.links.new(mix_uv.outputs[1], brick.inputs["Vector"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"; wave.bands_direction = "X"; wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 7.2; wave.inputs["Distortion"].default_value = 0.25
    nt.links.new(mix_uv.outputs[1], wave.inputs["Vector"])

    r_rib = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(r_rib.color_ramp, [
        (0.0, (0.72, 0.72, 0.68, 1.0)),
        (0.55, (1.02, 1.02, 1.00, 1.0)),
        (1.0, (1.10, 1.10, 1.06, 1.0)),
    ])
    nt.links.new(wave.outputs["Fac"], r_rib.inputs["Fac"])

    mix_rib = nt.nodes.new("ShaderNodeMix"); mix_rib.data_type = "RGBA"; mix_rib.blend_type = "MULTIPLY"
    mix_rib.inputs["Factor"].default_value = 0.80
    nt.links.new(brick.outputs["Color"], mix_rib.inputs[6])
    nt.links.new(r_rib.outputs["Color"], mix_rib.inputs[7])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 2.0; n_moss.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])
    rw = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rw.color_ramp, [
        (0.24, kl.hex_to_linear("#5B633A")),
        (0.55, kl.hex_to_linear("#AEB098")),
        (0.84, kl.hex_to_linear("#CFD0BE")),
    ])
    nt.links.new(n_moss.outputs["Fac"], rw.inputs["Fac"])

    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = "RGBA"; mix_c.blend_type = "MULTIPLY"
    mix_c.inputs["Factor"].default_value = 0.42
    nt.links.new(mix_rib.outputs[2], mix_c.inputs[6])
    nt.links.new(rw.outputs["Color"], mix_c.inputs[7])

    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 22.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    mb1 = nt.nodes.new("ShaderNodeMath"); mb1.operation = "MULTIPLY_ADD"; mb1.inputs[1].default_value = 0.85
    nt.links.new(wave.outputs["Fac"], mb1.inputs[0]); nt.links.new(n2.outputs["Fac"], mb1.inputs[2])
    mb2 = nt.nodes.new("ShaderNodeMath"); mb2.operation = "SUBTRACT"
    nt.links.new(mb1.outputs["Value"], mb2.inputs[0]); nt.links.new(brick.outputs["Fac"], mb2.inputs[1])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.82; bump.inputs["Distance"].default_value = 0.04
    nt.links.new(mb2.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.88
    nt.links.new(_wire_ao_tint(nt, mix_c.outputs[2], 0.36, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_whitewashed_brick_mat(name: str):
    """Chalky whitewashed exposed brick walls with mossy damp climbing from plinth!"""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = "ABSOLUTE"
    abs_ny = nt.nodes.new("ShaderNodeMath"); abs_ny.operation = "ABSOLUTE"
    nt.links.new(sep_n.outputs["X"], abs_nx.inputs[0])
    nt.links.new(sep_n.outputs["Y"], abs_ny.inputs[0])
    is_side = nt.nodes.new("ShaderNodeMath"); is_side.operation = "GREATER_THAN"
    nt.links.new(abs_nx.outputs["Value"], is_side.inputs[0])
    nt.links.new(abs_ny.outputs["Value"], is_side.inputs[1])

    cf = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], cf.inputs["X"]); nt.links.new(sep.outputs["Z"], cf.inputs["Y"])
    cs = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["Y"], cs.inputs["X"]); nt.links.new(sep.outputs["Z"], cs.inputs["Y"])
    mix_uv = nt.nodes.new("ShaderNodeMix"); mix_uv.data_type = "VECTOR"
    nt.links.new(is_side.outputs["Value"], mix_uv.inputs["Factor"])
    nt.links.new(cf.outputs["Vector"], mix_uv.inputs[4]); nt.links.new(cs.outputs["Vector"], mix_uv.inputs[5])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 5.4
    brick.inputs["Mortar Size"].default_value = 0.042
    brick.inputs["Mortar Smooth"].default_value = 0.25
    brick.inputs["Brick Width"].default_value = 1.15
    brick.inputs["Row Height"].default_value = 0.42
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#C9C7C0")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#B7B4AC")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#939087")
    nt.links.new(mix_uv.outputs[1], brick.inputs["Vector"])

    # Damp grime & climbing green moss along bottom 4 studs of whitewashed walls!
    mp_st = nt.nodes.new("ShaderNodeMapping"); mp_st.inputs["Scale"].default_value = (1.6, 1.6, 0.55)
    nt.links.new(tc.outputs["Object"], mp_st.inputs["Vector"])
    n_m = nt.nodes.new("ShaderNodeTexNoise")
    n_m.inputs["Scale"].default_value = 2.2; n_m.inputs["Detail"].default_value = 9.0; n_m.inputs["Roughness"].default_value = 0.80
    nt.links.new(mp_st.outputs["Vector"], n_m.inputs["Vector"])

    z_mr = nt.nodes.new("ShaderNodeMapRange"); z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = DECK_Z * STUD
    z_mr.inputs["From Max"].default_value = (DECK_Z + 4.4) * STUD
    z_mr.inputs["To Min"].default_value = 1.05; z_mr.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
    nt.links.new(z_mr.outputs["Result"], mm.inputs[0]); nt.links.new(n_m.outputs["Fac"], mm.inputs[1])

    rm_k = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_k.color_ramp, [(0.18, (0, 0, 0, 1)), (0.48, (0.88, 0.88, 0.88, 1))])
    nt.links.new(mm.outputs["Value"], rm_k.inputs["Fac"])

    rm_c = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_c.color_ramp, [
        (0.24, kl.hex_to_linear("#565D34")),
        (0.68, kl.hex_to_linear("#787D55")),
    ])
    nt.links.new(n_m.outputs["Fac"], rm_c.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_k.outputs["Color"], mx.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mx.inputs[6])
    nt.links.new(rm_c.outputs["Color"], mx.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.56; bump.inputs["Distance"].default_value = 0.025
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.45, 0.40), bsdf.inputs["Base Color"])
    return mat


def make_mossy_concrete_mat(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.8; n1.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.24, kl.hex_to_linear("#686862")),
        (0.55, kl.hex_to_linear("#8D8C85")),
        (0.84, kl.hex_to_linear("#A6A49C")),
    ])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])

    z_mr = nt.nodes.new("ShaderNodeMapRange"); z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = 0.0; z_mr.inputs["From Max"].default_value = DECK_Z * STUD * 1.1
    z_mr.inputs["To Min"].default_value = 0.92; z_mr.inputs["To Max"].default_value = 0.14
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
    nt.links.new(z_mr.outputs["Result"], mm.inputs[0]); nt.links.new(n1.outputs["Fac"], mm.inputs[1])
    rm_k = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_k.color_ramp, [(0.16, (0, 0, 0, 1)), (0.46, (0.85, 0.85, 0.85, 1))])
    nt.links.new(mm.outputs["Value"], rm_k.inputs["Fac"])
    rm_c = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_c.color_ramp, [(0.25, kl.hex_to_linear("#4B532C")), (0.78, kl.hex_to_linear("#6D7448"))])
    nt.links.new(n1.outputs["Fac"], rm_c.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_k.outputs["Color"], mx.inputs["Factor"]); nt.links.new(rc.outputs["Color"], mx.inputs[6]); nt.links.new(rm_c.outputs["Color"], mx.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.36; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.50, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_sage_green_wood_mat(name: str, hex_hi="#6E8E6B", hex_mid="#597756", hex_lo="#42593F"):
    """Weathered painted sage-green wooden doors, frames & jalusi louvers with lower mud wear."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (12.0, 12.0, 1.5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ng = nt.nodes.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 2.8; ng.inputs["Detail"].default_value = 7.0
    nt.links.new(mp.outputs["Vector"], ng.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.24, kl.hex_to_linear(hex_lo)),
        (0.55, kl.hex_to_linear(hex_mid)),
        (0.84, kl.hex_to_linear(hex_hi)),
    ])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.32; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(ng.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.87
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.25, 0.36), bsdf.inputs["Base Color"])
    return mat


def make_wudhu_tile_mat(name: str):
    """Pale ceramic square grid tiles on wudhu splash wall."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs["Y"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0; br.inputs["Scale"].default_value = 3.2; br.inputs["Mortar Size"].default_value = 0.04
    br.inputs["Brick Width"].default_value = 0.85; br.inputs["Row Height"].default_value = 0.85
    br.inputs["Color1"].default_value = kl.hex_to_linear("#C4C3BB")
    br.inputs["Color2"].default_value = kl.hex_to_linear("#B4B3AA")
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#78776F")
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])
    bsdf.inputs["Roughness"].default_value = 0.62
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(_wire_ao_tint(nt, br.outputs["Color"], 0.25, 0.35), bsdf.inputs["Base Color"])
    return mat


def bake_objects_to_pbr(objs, tex_prefix, tex_size=1024):
    col_path = os.path.join(TEX_DIR, f"{tex_prefix}_color.png")
    rgh_path = os.path.join(TEX_DIR, f"{tex_prefix}_roughness.png")
    nrm_path = os.path.join(TEX_DIR, f"{tex_prefix}_normal.png")

    def new_img(nm, cs):
        old = bpy.data.images.get(nm)
        if old:
            bpy.data.images.remove(old)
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
            hidden.append((o, o.hide_render))
            o.hide_render = True

    scene = bpy.context.scene
    prev_engine = scene.render.engine
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 4
    scene.render.bake.use_clear = True

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

    def attach_target(img):
        created, seen = [], set()
        for o in objs:
            for mat in o.data.materials:
                if mat in seen:
                    continue
                seen.add(mat)
                nt = mat.node_tree
                tn = nt.nodes.new("ShaderNodeTexImage")
                tn.image = img
                for n in nt.nodes:
                    n.select = False
                tn.select = True
                nt.nodes.active = tn
                created.append((nt, tn))
        return created

    def remove_nodes(created):
        for nt, tn in created:
            nt.nodes.remove(tn)

    ns = attach_target(img_col)
    scene.render.bake.use_pass_direct = False; scene.render.bake.use_pass_indirect = False; scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE")
    img_col.filepath_raw = col_path; img_col.file_format = "PNG"; img_col.save()
    remove_nodes(ns)

    ns = attach_target(img_rgh)
    bpy.ops.object.bake(type="ROUGHNESS")
    img_rgh.filepath_raw = rgh_path; img_rgh.file_format = "PNG"; img_rgh.save()
    remove_nodes(ns)

    ns = attach_target(img_nrm)
    scene.render.bake.normal_space = "TANGENT"
    bpy.ops.object.bake(type="NORMAL")
    img_nrm.filepath_raw = nrm_path; img_nrm.file_format = "PNG"; img_nrm.save()
    remove_nodes(ns)

    for o, prev_h in hidden:
        o.hide_render = prev_h
    scene.render.engine = prev_engine

    bmat = bpy.data.materials.new(f"{tex_prefix}_BakedPBR")
    bmat.use_nodes = True; nt = bmat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    ic = bpy.data.images.load(col_path, check_existing=False); ic.colorspace_settings.name = "sRGB"
    t1 = nt.nodes.new("ShaderNodeTexImage"); t1.image = ic; nt.links.new(t1.outputs["Color"], bsdf.inputs["Base Color"])
    ir = bpy.data.images.load(rgh_path, check_existing=False); ir.colorspace_settings.name = "Non-Color"
    t2 = nt.nodes.new("ShaderNodeTexImage"); t2.image = ir; nt.links.new(t2.outputs["Color"], bsdf.inputs["Roughness"])
    inrm = bpy.data.images.load(nrm_path, check_existing=False); inrm.colorspace_settings.name = "Non-Color"
    t3 = nt.nodes.new("ShaderNodeTexImage"); t3.image = inrm
    nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.90
    nt.links.new(t3.outputs["Color"], nmap.inputs["Color"]); nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(bmat)

    return {"color": col_path, "roughness": rgh_path, "normal": nrm_path}


# ---------------------------------------------------------------------------
# Geometry Assembly
# ---------------------------------------------------------------------------
def build_musholla_desa():
    for obj in list(bpy.data.objects):
        if obj.type == "MESH":
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("MS_") or mat.name.startswith("musholla"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    # Shell materials
    MAT_BRICK = 0
    MAT_CONC = 1
    MAT_TILE = 2
    MAT_RIDGE = 3
    MAT_EAVE_TRIM = 4
    MAT_SILVER = 5
    MAT_IN_FLOOR = 6

    mats_shell = [
        make_whitewashed_brick_mat("MS_WhiteBrick"),
        make_mossy_concrete_mat("MS_Concrete"),
        make_olive_tile_mat("MS_OliveTile", is_ridge=False),
        make_olive_tile_mat("MS_OliveRidge", is_ridge=True),
        make_sage_green_wood_mat("MS_EaveGreen", "#506D4D", "#3F593D", "#2E422C"),
        kl.make_matte_material("MS_SilverMustoko", "#A5A8A5", roughness=0.52),
        kl.make_matte_material("MS_PrayerFloor", "#A39B8B", roughness=0.88),
    ]

    # =======================================================================
    # PART 1: musholla_desa_high — Static Shell with TRUE Cutouts + Tajug Roof
    # =======================================================================
    bm = bmesh.new()

    # 1a. Raised Mossy Concrete Plinth + Porch Floor + Front Doorstep (ZERO coplanar overlaps!)
    FLOOR_Z = DECK_Z + 0.08
    PL_HX = HALL_HX + 0.45
    PL_HY = HALL_HY + 0.45
    kl.add_box(bm, (PL_HX * 2.0, PL_HY * 2.0, DECK_Z), (0.0, 0.0, DECK_Z * 0.5), mat_index=MAT_CONC)
    # Interior clean cream-stone floor top strictly inside walls + flush doorway threshold sills!
    in_hx = HALL_HX - 1.22
    in_hy = HALL_HY - 1.22
    kl.add_box(bm, (in_hx * 2.0, in_hy * 2.0, 0.10), (0.0, 0.0, DECK_Z + 0.03), mat_index=MAT_IN_FLOOR)
    kl.add_box(bm, (F_DOOR_W - FRM_T * 2.0, WALL_T + 0.08, 0.08), (0.0, -HALL_HY + WALL_T * 0.5, DECK_Z + 0.04), mat_index=MAT_IN_FLOOR)
    kl.add_box(bm, (WALL_T + 0.08, S_DOOR_W - FRM_T * 2.0, 0.08), (+HALL_HX - WALL_T * 0.5, 0.0, DECK_Z + 0.04), mat_index=MAT_IN_FLOOR)
    # Front concrete step starts cleanly at -PL_HY (zero plinth overlap!)
    kl.add_box(bm, (F_DOOR_W + 1.6, 2.30, DECK_Z * 0.52), (0.0, -PL_HY - 1.15, DECK_Z * 0.26), mat_index=MAT_CONC)
    # Continuous right-side wudhu porch concrete slab starting cleanly at +PL_HX!
    porch_w = PORCH_X1 - PL_HX + 0.30
    porch_cx = PL_HX + porch_w * 0.5
    kl.add_box(bm, (porch_w, PL_HY * 2.0 - 0.06, DECK_Z * 0.86), (porch_cx, 0.0, DECK_Z * 0.43), mat_index=MAT_CONC)

    # 1b. Corner Concrete Pilasters (seated 0.02 inside plinth -> 0 coplanar Z=2.0 faces!)
    pil_w = 1.29
    pil_bot = DECK_Z - 0.02
    pil_h = WALL_TOP_Z - pil_bot
    pil_cz = pil_bot + pil_h * 0.5
    pil_c = HALL_HX - 1.15 + pil_w * 0.5  # [10.25 .. 11.54], 0.14 prouder than wall!
    for sx in (-pil_c, pil_c):
        for sy in (-pil_c, pil_c):
            kl.add_box(bm, (pil_w, pil_w, pil_h), (sx, sy, pil_cz), mat_index=MAT_CONC)
    # Front & Back right-porch outer columns supporting concrete tie beam strictly UNDER awning soffit!
    t_col = (PORCH_COL_X - AWN_X_TOP) / (AWN_X_BOT - AWN_X_TOP)
    awn_z_at_col = AWN_Z_TOP + (AWN_Z_BOT - AWN_Z_TOP) * t_col
    beam_top_z = awn_z_at_col - 0.20   # sits flush under awning soffit (never pokes through tiles!)
    pcol_bot = DECK_Z * 0.86 - 0.02
    pcol_top = beam_top_z - 0.54
    pcol_h = pcol_top - pcol_bot
    for sy in (-PORCH_COL_Y, PORCH_COL_Y):
        kl.add_box(bm, (1.12, 1.12, pcol_h), (PORCH_COL_X, sy, pcol_bot + pcol_h * 0.5), mat_index=MAT_CONC)
    # Porch outer concrete tie beam sitting ON TOP of porch columns, strictly under tiles!
    kl.add_box(bm, (1.02, PORCH_COL_Y * 2.0 + 1.08, 0.54), (PORCH_COL_X, 0.0, pcol_top + 0.27), mat_index=MAT_CONC)

    # 1c. Four Whitewashed Brick Walls WITH TRUE CUTOUTS (walls seated 0.03 inside plinth -> 0 Z=2.0 overlap!)
    w_span_lim = HALL_HX - 1.15  # 10.25 exact butt to pilaster inner face -> 0 corner overlap!
    wall_z_bot = DECK_Z - 0.03
    # Front Wall (-Y): Single door + transom + 2 symmetrical upper vents!
    f_openings = [
        (-7.35 - VENT_W * 0.5, -7.35 + VENT_W * 0.5, VENT_Z0, VENT_Z1),
        (-F_DOOR_W * 0.5, +F_DOOR_W * 0.5, wall_z_bot, TRANSOM_TOP_Z),
        (+7.35 - VENT_W * 0.5, +7.35 + VENT_W * 0.5, VENT_Z0, VENT_Z1),
    ]
    add_wall_with_cutouts(bm, "X", -HALL_HY + WALL_T * 0.5, -w_span_lim, w_span_lim,
                          wall_z_bot, WALL_TOP_Z, WALL_T, f_openings, MAT_BRICK)

    # Right Porch Wall (+X): Double door + transom + 2 upper vents (exact musholla_crop.png!)
    s_openings = [
        (-7.35 - VENT_W * 0.5, -7.35 + VENT_W * 0.5, VENT_Z0, VENT_Z1),
        (-S_DOOR_W * 0.5, +S_DOOR_W * 0.5, wall_z_bot, TRANSOM_TOP_Z),
        (+7.35 - VENT_W * 0.5, +7.35 + VENT_W * 0.5, VENT_Z0, VENT_Z1),
    ]
    add_wall_with_cutouts(bm, "Y", +HALL_HX - WALL_T * 0.5, -w_span_lim, w_span_lim,
                          wall_z_bot, WALL_TOP_Z, WALL_T, s_openings, MAT_BRICK)

    # Left Wall (-X): 2 large true cutout windows + 2 upper vents (symmetric calm look!)
    w_z0, w_z1 = DECK_Z + 3.0, DOOR_TOP_Z - 0.4
    w_openings = [
        (-6.2 - 1.9, -6.2 + 1.9, w_z0, w_z1),
        (+6.2 - 1.9, +6.2 + 1.9, w_z0, w_z1),
        (-6.2 - VENT_W * 0.5, -6.2 + VENT_W * 0.5, VENT_Z0 + 0.6, VENT_Z1 + 0.6),
        (+6.2 - VENT_W * 0.5, +6.2 + VENT_W * 0.5, VENT_Z0 + 0.6, VENT_Z1 + 0.6),
    ]
    add_wall_with_cutouts(bm, "Y", -HALL_HX + WALL_T * 0.5, -w_span_lim, w_span_lim,
                          wall_z_bot, WALL_TOP_Z, WALL_T, w_openings, MAT_BRICK)

    # Back Wall (+Y): 2 large true cutout windows + 2 upper vents matching musholla_crop!
    add_wall_with_cutouts(bm, "X", +HALL_HY - WALL_T * 0.5, -w_span_lim, w_span_lim,
                          wall_z_bot, WALL_TOP_Z, WALL_T, w_openings, MAT_BRICK)

    # 1d. Interior Exposed Roof Beams & Green Eave Fascia (Lisplang — butt-jointed X/Y!)
    for bpos in (-4.5, 4.5):
        kl.add_box(bm, ((HALL_HX - WALL_T) * 2.0, 0.52, 0.56), (0.0, bpos, WALL_TOP_Z - 0.30), mat_index=MAT_EAVE_TRIM)
    # Green perimeter fascia under lower Tajug skirt (short X bars strictly between Y bars -> 0 overlap!)
    kl.add_box(bm, (L_OUT_HX * 2.0 - 0.92, 0.34, 0.58), (0.0, -L_OUT_HY + 0.28, L_EAVE_Z - 0.28), mat_index=MAT_EAVE_TRIM)
    kl.add_box(bm, (L_OUT_HX * 2.0 - 0.92, 0.34, 0.58), (0.0, +L_OUT_HY - 0.28, L_EAVE_Z - 0.28), mat_index=MAT_EAVE_TRIM)
    kl.add_box(bm, (0.34, L_OUT_HY * 2.0 - 0.20, 0.58), (-L_OUT_HX + 0.28, 0.0, L_EAVE_Z - 0.28), mat_index=MAT_EAVE_TRIM)
    kl.add_box(bm, (0.34, L_OUT_HY * 2.0 - 0.20, 0.58), (+L_OUT_HX - 0.28, 0.0, L_EAVE_Z - 0.28), mat_index=MAT_EAVE_TRIM)

    # 1e. Lower 2-Tier Tajug Roof Skirt (7 distinct stepped courses — ZERO slope overlap!)
    add_hip_frustum_ring(bm, L_OUT_HX - 0.22, L_OUT_HY - 0.22, L_EAVE_Z - 0.20,
                         L_IN_HX - 0.10, L_IN_HY - 0.10, L_TOP_Z - 0.20, 0.16, mat_index=MAT_EAVE_TRIM)
    n_low = 7
    for c in range(n_low):
        t0, t1 = c / n_low, (c + 1.0) / n_low
        hx0 = L_OUT_HX + (L_IN_HX - L_OUT_HX) * t0 + 0.04
        hy0 = L_OUT_HY + (L_IN_HY - L_OUT_HY) * t0 + 0.04
        z0 = L_EAVE_Z + (L_TOP_Z - L_EAVE_Z) * t0 + 0.04
        hx1 = L_OUT_HX + (L_IN_HX - L_OUT_HX) * t1
        hy1 = L_OUT_HY + (L_IN_HY - L_OUT_HY) * t1
        z1 = L_EAVE_Z + (L_TOP_Z - L_EAVE_Z) * t1 - 0.10
        add_hip_frustum_ring(bm, hx0, hy0, z0, hx1, hy1, z1, 0.18, mat_index=MAT_TILE)
    for sx in (-1, 1):
        for sy in (-1, 1):
            kl.add_beam(bm, (sx * (L_IN_HX - 0.05), sy * (L_IN_HY - 0.05), L_TOP_Z + 0.22),
                        (sx * (L_OUT_HX - 0.02), sy * (L_OUT_HY - 0.02), L_EAVE_Z + 0.26),
                        0.68, 0.44, mat_index=MAT_RIDGE)

    # Clerestory recessed neck & visible horizontal louver band (bold dark gap!)
    neck_hx = L_IN_HX - 0.85
    kl.add_box(bm, (neck_hx * 2.0, neck_hx * 2.0, 1.55), (0.0, 0.0, L_TOP_Z + 0.72), mat_index=MAT_EAVE_TRIM)
    for sx in (-neck_hx - 0.06, neck_hx + 0.06):
        for sy in (-neck_hx - 0.06, neck_hx + 0.06):
            kl.add_box(bm, (0.45, 0.45, 1.50), (sx, sy, L_TOP_Z + 0.72), mat_index=MAT_EAVE_TRIM)
    for slat_z in (L_TOP_Z + 0.35, L_TOP_Z + 0.85, L_TOP_Z + 1.30):
        kl.add_box(bm, (neck_hx * 2.08, neck_hx * 2.08, 0.14), (0.0, 0.0, slat_z), mat_index=MAT_EAVE_TRIM)

    # 1f. Upper Steep Tajug Pyramid Crown (7 stepped courses — ZERO slope overlap!)
    add_hip_frustum_ring(bm, U_BOT_HX - 0.20, U_BOT_HY - 0.20, U_BOT_Z - 0.18,
                         U_TOP_HX - 0.04, U_TOP_HY - 0.04, U_TOP_Z - 0.20, 0.16, mat_index=MAT_EAVE_TRIM)
    n_up = 7
    for c in range(n_up):
        t0, t1 = c / n_up, (c + 1.0) / n_up
        hx0 = U_BOT_HX + (U_TOP_HX - U_BOT_HX) * t0 + 0.04
        hy0 = U_BOT_HY + (U_TOP_HY - U_BOT_HY) * t0 + 0.04
        z0 = U_BOT_Z + (U_TOP_Z - U_BOT_Z) * t0 + 0.04
        hx1 = U_BOT_HX + (U_TOP_HX - U_BOT_HX) * t1
        hy1 = U_BOT_HY + (U_TOP_HY - U_BOT_HY) * t1
        z1 = U_BOT_Z + (U_TOP_Z - U_BOT_Z) * t1 - 0.10
        add_hip_frustum_ring(bm, hx0, hy0, z0, hx1, hy1, z1, 0.18, mat_index=MAT_TILE)
    for sx in (-1, 1):
        for sy in (-1, 1):
            kl.add_beam(bm, (sx * (U_TOP_HX - 0.04), sy * (U_TOP_HY - 0.04), U_TOP_Z + 0.20),
                        (sx * (U_BOT_HX - 0.02), sy * (U_BOT_HY - 0.02), U_BOT_Z + 0.24),
                        0.64, 0.42, mat_index=MAT_RIDGE)

    # 1g. Silver Metal Mustoko Mosque Finial (conical base skirt + onion dome + spire!)
    ret_skirt = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10,
                                      radius1=1.40 * STUD, radius2=0.72 * STUD, depth=0.90 * STUD)
    for v in ret_skirt["verts"]:
        v.co += Vector((0.0, 0.0, (U_TOP_Z + 0.42) * STUD))
    for f in {f for v in ret_skirt["verts"] for f in v.link_faces}:
        f.material_index = MAT_SILVER
    kl.add_cyl(bm, 0.66, 0.78, (0.0, 0.0, U_TOP_Z + 1.24), segs=10, mat_index=MAT_SILVER)
    ret_top = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8,
                                    radius1=0.64 * STUD, radius2=0.14 * STUD, depth=1.05 * STUD)
    for v in ret_top["verts"]:
        v.co += Vector((0.0, 0.0, (U_TOP_Z + 2.15) * STUD))
    for f in {f for v in ret_top["verts"] for f in v.link_faces}:
        f.material_index = MAT_SILVER
    kl.add_cyl(bm, 0.34, 0.24, (0.0, 0.0, U_TOP_Z + 2.78), segs=8, mat_index=MAT_SILVER)
    kl.add_cyl(bm, 0.10, FINIAL_TOP_Z - (U_TOP_Z + 2.88), (0.0, 0.0, (U_TOP_Z + 2.88 + FINIAL_TOP_Z) * 0.5), segs=6, mat_index=MAT_SILVER)

    # 1h. Side Porch Sloped Olive-Tile Awning Roof (8 stepped courses — ZERO X or Y overlap!)
    awn_hy = HALL_HY + 1.10
    add_sloped_slab_y(bm, AWN_X_TOP, AWN_Z_TOP - 0.18, AWN_X_BOT - 0.12, AWN_Z_BOT - 0.18, awn_hy - 0.14, 0.16, MAT_EAVE_TRIM)
    n_awn = 8
    for c in range(n_awn):
        t0, t1 = c / n_awn, (c + 1.0) / n_awn
        xt0 = AWN_X_TOP + (AWN_X_BOT - AWN_X_TOP) * t0 + 0.02
        zt0 = AWN_Z_TOP + (AWN_Z_BOT - AWN_Z_TOP) * t0 + 0.04
        xt1 = AWN_X_TOP + (AWN_X_BOT - AWN_X_TOP) * t1
        zt1 = AWN_Z_TOP + (AWN_Z_BOT - AWN_Z_TOP) * t1 - 0.06
        add_sloped_slab_y(bm, xt0, zt0, xt1, zt1, awn_hy, 0.16, MAT_TILE)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_shell = bpy.data.meshes.new("musholla_desa_high")
    bm.to_mesh(m_shell); bm.free()
    shell_obj = bpy.data.objects.new("musholla_desa_high", m_shell)
    bpy.context.collection.objects.link(shell_obj)
    for ms in mats_shell:
        shell_obj.data.materials.append(ms)
    kl.select_only(shell_obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(38.0), island_margin=0.005)
    bpy.ops.object.mode_set(mode="OBJECT")

    # =======================================================================
    # PART 2-4: Editable Hinged Doors (0.00 Flush Gap When Closed!)
    # =======================================================================
    mat_g_hi = make_sage_green_wood_mat("MS_DoorHi", "#6E8E6B", "#5B7A58", "#445E41")
    mat_g_lo = make_sage_green_wood_mat("MS_DoorLo", "#587555", "#476145", "#354933")
    mat_brass = kl.make_matte_material("MS_BrassTap", "#B59452", roughness=0.45)

    def build_panel_door(name: str, leaf_w: float, dir_sign: float, astragal: bool = False):
        bmd = bmesh.new()
        dh = DOOR_H - FRM_T - 0.08
        dt = 0.24
        mc = dir_sign * (leaf_w * 0.5)
        st = 0.38
        iw = leaf_w - st * 2.0
        # Outer left/right stiles (span full door height)
        kl.add_box(bmd, (st, dt, dh), (dir_sign * st * 0.5, 0.0, dh * 0.5), mat_index=0)
        kl.add_box(bmd, (st, dt, dh), (dir_sign * (leaf_w - st * 0.5), 0.0, dh * 0.5), mat_index=0)
        # Top, middle & bottom rails strictly BETWEEN stiles (iw width -> 0 coplanar!)
        for rz, rh in ((0.30, 0.60), (3.35, 0.42), (dh - 0.28, 0.56)):
            kl.add_box(bmd, (iw, dt * 0.94, rh), (mc, 0.0, rz), mat_index=0)
        # Two recessed panel slats strictly inside each opening bay (0 coplanar with rails!)
        kl.add_box(bmd, (iw, dt * 0.52, 2.54), (mc, 0.0, 1.87), mat_index=1)
        kl.add_box(bmd, (iw, dt * 0.52, dh - 4.12), (mc, 0.0, 3.56 + (dh - 4.12) * 0.5), mat_index=1)
        for pz, ph in ((1.87, 2.05), (3.56 + (dh - 4.12) * 0.5, dh - 4.65)):
            kl.add_box(bmd, (iw - 0.22, dt * 0.78, ph), (mc, 0.0, pz), mat_index=1)
        if astragal:
            kl.add_box(bmd, (0.18, 0.06, dh - 0.04), (dir_sign * leaf_w, -(dt * 0.5 + 0.04), dh * 0.5), mat_index=0)
        hx = dir_sign * (leaf_w - 0.34)
        for sy in (-1, 1):
            kl.add_cyl(bmd, 0.13, 0.14, (hx, sy * (dt * 0.5 + 0.08), 3.60),
                       segs=7, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=2)
        bmesh.ops.recalc_face_normals(bmd, faces=bmd.faces)
        md = bpy.data.meshes.new(name)
        bmd.to_mesh(md); bmd.free()
        od = bpy.data.objects.new(name, md)
        bpy.context.collection.objects.link(od)
        for mm in (mat_g_hi, mat_g_lo, mat_brass):
            od.data.materials.append(mm)
        return od

    # Front single door (-Y wall, sits at FLOOR_Z = 2.08 -> leaf_w = 4.00, 0.00 gap when closed!)
    f_clear = F_DOOR_W - FRM_T * 2.0
    door_f = build_panel_door("musholla_door_front", f_clear, +1.0, astragal=False)
    door_f.location = ((-F_DOOR_W * 0.5 + FRM_T) * STUD, (-HALL_HY + WALL_T * 0.5) * STUD, FLOOR_Z * STUD)
    door_f.rotation_euler = (0.0, 0.0, math.radians(74.0))

    # Porch side double door (+X wall, clear = 4.80 -> 2 x 2.40 leaves, hinged around +X wall!)
    s_clear = S_DOOR_W - FRM_T * 2.0
    s_leaf = s_clear * 0.5
    door_sl = build_panel_door("musholla_door_side_L", s_leaf, +1.0, astragal=True)
    door_sl.location = ((+HALL_HX - WALL_T * 0.5) * STUD, (-S_DOOR_W * 0.5 + FRM_T) * STUD, FLOOR_Z * STUD)
    door_sl.rotation_euler = (0.0, 0.0, math.radians(90.0 + 76.0))

    door_sr = build_panel_door("musholla_door_side_R", s_leaf, -1.0, astragal=False)
    door_sr.location = ((+HALL_HX - WALL_T * 0.5) * STUD, (+S_DOOR_W * 0.5 - FRM_T) * STUD, FLOOR_Z * STUD)
    door_sr.rotation_euler = (0.0, 0.0, math.radians(90.0 - 70.0))

    # =======================================================================
    # PART 5: musholla_vents — Frames, Green Jalusi Louvers & Window Mullions
    # (Zero coplanar faces between rails, stiles, jambs & blades!)
    # =======================================================================
    bmv = bmesh.new()

    def add_louver_unit(axis, pos, u_c, z0, z1, uw, n_blades, include_stiles=True):
        """Crisp outer frame + recessed horizontal rails + angled louver blades (ZERO overlap!)."""
        vh = z1 - z0
        zc = (z0 + z1) * 0.5
        ft = 0.18
        st_thick = WALL_T + 0.22
        rl_thick = WALL_T + 0.14   # 0.08 thinner than stiles so corners never Z-fight!
        rail_span = uw - ft * 2.0 if include_stiles else uw
        blade_span = rail_span - 0.06
        if axis == "X":
            if include_stiles:
                kl.add_box(bmv, (ft, st_thick, vh), (u_c - uw * 0.5 + ft * 0.5, pos, zc), mat_index=0)
                kl.add_box(bmv, (ft, st_thick, vh), (u_c + uw * 0.5 - ft * 0.5, pos, zc), mat_index=0)
            kl.add_box(bmv, (rail_span, rl_thick, ft), (u_c, pos, z0 + ft * 0.5), mat_index=0)
            kl.add_box(bmv, (rail_span, rl_thick, ft), (u_c, pos, z1 - ft * 0.5), mat_index=0)
            for b in range(n_blades):
                bz = z0 + 0.26 + (b + 0.5) * ((vh - 0.52) / n_blades)
                kl.add_box(bmv, (blade_span, 0.44, 0.10), (u_c, pos, bz), rot_euler=(-0.38, 0, 0), mat_index=1)
        else:
            if include_stiles:
                kl.add_box(bmv, (st_thick, ft, vh), (pos, u_c - uw * 0.5 + ft * 0.5, zc), mat_index=0)
                kl.add_box(bmv, (st_thick, ft, vh), (pos, u_c + uw * 0.5 - ft * 0.5, zc), mat_index=0)
            kl.add_box(bmv, (rl_thick, rail_span, ft), (pos, u_c, z0 + ft * 0.5), mat_index=0)
            kl.add_box(bmv, (rl_thick, rail_span, ft), (pos, u_c, z1 - ft * 0.5), mat_index=0)
            for b in range(n_blades):
                bz = z0 + 0.26 + (b + 0.5) * ((vh - 0.52) / n_blades)
                kl.add_box(bmv, (0.44, blade_span, 0.10), (pos, u_c, bz), rot_euler=(0, 0.38, 0), mat_index=1)

    # Door outer jambs (DECK_Z-0.02 .. TRANSOM_TOP_Z) + transom louver strictly BETWEEN jambs (include_stiles=False!)
    jamb_z0 = DECK_Z - 0.02
    kl.add_box(bmv, (FRM_T, WALL_T + 0.22, TRANSOM_TOP_Z - jamb_z0), (-F_DOOR_W * 0.5 + FRM_T * 0.5, -HALL_HY + WALL_T * 0.5, (jamb_z0 + TRANSOM_TOP_Z) * 0.5), mat_index=0)
    kl.add_box(bmv, (FRM_T, WALL_T + 0.22, TRANSOM_TOP_Z - jamb_z0), (+F_DOOR_W * 0.5 - FRM_T * 0.5, -HALL_HY + WALL_T * 0.5, (jamb_z0 + TRANSOM_TOP_Z) * 0.5), mat_index=0)
    add_louver_unit("X", -HALL_HY + WALL_T * 0.5, 0.0, DOOR_TOP_Z - FRM_T, TRANSOM_TOP_Z, F_DOOR_W - FRM_T * 2.0, 4, include_stiles=False)

    kl.add_box(bmv, (WALL_T + 0.22, FRM_T, TRANSOM_TOP_Z - jamb_z0), (+HALL_HX - WALL_T * 0.5, -S_DOOR_W * 0.5 + FRM_T * 0.5, (jamb_z0 + TRANSOM_TOP_Z) * 0.5), mat_index=0)
    kl.add_box(bmv, (WALL_T + 0.22, FRM_T, TRANSOM_TOP_Z - jamb_z0), (+HALL_HX - WALL_T * 0.5, +S_DOOR_W * 0.5 - FRM_T * 0.5, (jamb_z0 + TRANSOM_TOP_Z) * 0.5), mat_index=0)
    add_louver_unit("Y", +HALL_HX - WALL_T * 0.5, 0.0, DOOR_TOP_Z - FRM_T, TRANSOM_TOP_Z, S_DOOR_W - FRM_T * 2.0, 4, include_stiles=False)

    # Flanking square wall vents on Front (-Y), Right (+X), Left (-X), Back (+Y)
    for uc in (-7.35, 7.35):
        add_louver_unit("X", -HALL_HY + WALL_T * 0.5, uc, VENT_Z0, VENT_Z1, VENT_W, 4)
        add_louver_unit("Y", +HALL_HX - WALL_T * 0.5, uc, VENT_Z0, VENT_Z1, VENT_W, 4)
    for uc in (-6.2, 6.2):
        add_louver_unit("Y", -HALL_HX + WALL_T * 0.5, uc, VENT_Z0 + 0.6, VENT_Z1 + 0.6, VENT_W, 4)
        add_louver_unit("X", +HALL_HY - WALL_T * 0.5, uc, VENT_Z0 + 0.6, VENT_Z1 + 0.6, VENT_W, 4)

    # Cutout window frames + central horizontal wood mullion on Left (-X) & Back (+Y) walls!
    for uc in (-6.2, 6.2):
        add_louver_unit("Y", -HALL_HX + WALL_T * 0.5, uc, w_z0, w_z1, 3.8, 0)
        kl.add_box(bmv, (0.28, 3.38, 0.18), (-HALL_HX + WALL_T * 0.5, uc, (w_z0 + w_z1) * 0.5), mat_index=0)
        add_louver_unit("X", +HALL_HY - WALL_T * 0.5, uc, w_z0, w_z1, 3.8, 0)
        kl.add_box(bmv, (3.38, 0.28, 0.18), (uc, +HALL_HY - WALL_T * 0.5, (w_z0 + w_z1) * 0.5), mat_index=0)

    bmesh.ops.recalc_face_normals(bmv, faces=bmv.faces)
    mv = bpy.data.meshes.new("musholla_vents")
    bmv.to_mesh(mv); bmv.free()
    vents_obj = bpy.data.objects.new("musholla_vents", mv)
    bpy.context.collection.objects.link(vents_obj)
    vents_obj.data.materials.append(mat_g_hi)
    vents_obj.data.materials.append(mat_g_lo)

    # =======================================================================
    # PART 6: musholla_wudhu — Tiled Ablution Station, Brass Taps & Trough
    # Cleanly butt-jointed with ZERO coplanar overlaps!
    # =======================================================================
    mat_wtile = make_wudhu_tile_mat("MS_WudhuTile")
    mat_water = kl.make_matte_material("MS_WudhuWater", "#567070", roughness=0.18)
    bmw = bmesh.new()
    porch_z = DECK_Z * 0.86
    wx_back = PORCH_X0 + 3.25
    wy_c = -PORCH_COL_Y + 2.85
    w_len = 6.80
    # Tiled splash backing wall (X = [wx_back - 0.34, wx_back + 0.34])
    kl.add_box(bmw, (0.68, w_len, 4.95), (wx_back, wy_c, porch_z + 2.475), mat_index=0)
    # Trough basin starts strictly at wx_back + 0.34 -> 0 wall overlap!
    side_t = 0.34
    in_len = w_len - side_t * 2.0
    front_x0 = wx_back + 0.34
    front_x1 = wx_back + 2.54
    tr_depth = front_x1 - front_x0
    tr_cx = (front_x0 + front_x1) * 0.5
    # Cheek end walls span full depth [front_x0..front_x1] at outer Y ends, slightly proud (+0.04 height)
    for sy in (-1, 1):
        kl.add_box(bmw, (tr_depth, side_t, 1.88), (tr_cx, wy_c + sy * (w_len * 0.5 - side_t * 0.5), porch_z + 0.94), mat_index=1)
    # Trough floor & front rim run strictly BETWEEN cheek end walls (in_len)!
    kl.add_box(bmw, (tr_depth - side_t, in_len, 0.36), (tr_cx - side_t * 0.5, wy_c, porch_z + 0.18), mat_index=1)
    kl.add_box(bmw, (side_t, in_len, 1.82), (front_x1 - side_t * 0.5, wy_c, porch_z + 0.91), mat_index=1)
    # Calm water slab strictly inside trough!
    kl.add_box(bmw, (tr_depth - side_t - 0.08, in_len - 0.08, 0.16), (tr_cx - side_t * 0.5, wy_c, porch_z + 1.24), mat_index=2)
    # 2 Brass Wudhu Faucets (keran air) mounted onto tiled splash wall!
    for fy in (wy_c - 1.55, wy_c + 1.55):
        fz = porch_z + 3.35
        kl.add_cyl(bmw, 0.14, 0.72, (wx_back + 0.70, fy, fz), segs=6, rot_euler=(0, math.pi * 0.5, 0), mat_index=3)
        kl.add_cyl(bmw, 0.11, 0.42, (wx_back + 0.98, fy, fz - 0.18), segs=6, mat_index=3)
        kl.add_box(bmw, (0.14, 0.45, 0.12), (wx_back + 0.72, fy, fz + 0.22), mat_index=3)

    bmesh.ops.recalc_face_normals(bmw, faces=bmw.faces)
    mw = bpy.data.meshes.new("musholla_wudhu")
    bmw.to_mesh(mw); bmw.free()
    wudhu_obj = bpy.data.objects.new("musholla_wudhu", mw)
    bpy.context.collection.objects.link(wudhu_obj)
    for mm in (mat_wtile, mats_shell[MAT_CONC], mat_water, mat_brass):
        wudhu_obj.data.materials.append(mm)

    # =======================================================================
    # PART 7: musholla_props — Interior Green Prayer Carpets & Wood Lectern
    # =======================================================================
    mat_rug = kl.make_matte_material("MS_SajadahGreen", "#3D5C43", roughness=0.92)
    mat_wood = kl.make_matte_material("MS_LecternWood", "#4E3C2D", roughness=0.88)
    bmp = bmesh.new()
    for ry in (-3.2, 4.2):
        kl.add_box(bmp, (14.2, 3.6, 0.10), (0.0, ry, FLOOR_Z + 0.05), mat_index=0)
    kl.add_box(bmp, (2.2, 1.4, 2.2), (0.0, HALL_HY - 2.6, FLOOR_Z + 1.10), mat_index=1)
    kl.add_box(bmp, (2.4, 1.6, 0.18), (0.0, HALL_HY - 2.6, FLOOR_Z + 2.28), rot_euler=(-0.32, 0, 0), mat_index=1)

    bmesh.ops.recalc_face_normals(bmp, faces=bmp.faces)
    mp_mesh = bpy.data.meshes.new("musholla_props")
    bmp.to_mesh(mp_mesh); bmp.free()
    props_obj = bpy.data.objects.new("musholla_props", mp_mesh)
    bpy.context.collection.objects.link(props_obj)
    props_obj.data.materials.append(mat_rug)
    props_obj.data.materials.append(mat_wood)

    # =======================================================================
    # PART 8: musholla_glass — Crystal-Clear Glass Panes for Back/Left Cutouts
    # =======================================================================
    glass_mat = bpy.data.materials.new("Musholla_WindowGlass")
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
    for uc in (-6.2, 6.2):
        kl.add_box(bmg, (0.04, 3.32, w_z1 - w_z0 - 0.56), (-HALL_HX + WALL_T * 0.5, uc, (w_z0 + w_z1) * 0.5), mat_index=0)
        kl.add_box(bmg, (3.32, 0.04, w_z1 - w_z0 - 0.56), (uc, +HALL_HY - WALL_T * 0.5, (w_z0 + w_z1) * 0.5), mat_index=0)
    glass_obj = kl.finalize_mesh("musholla_glass", bmg, [glass_mat], island_margin=0.02)

    # -----------------------------------------------------------------------
    # Validation, ZERO Z-Fighting Audit & R15 Enterability Check
    # -----------------------------------------------------------------------
    parts_bake = [door_f, door_sl, door_sr, vents_obj, wudhu_obj, props_obj]
    all_objs = [shell_obj] + parts_bake + [glass_obj]

    # Automated EXACT 2D polygon Z-fighting audit (ignores diagonal tris of same quad; catches real overlapping surfaces!)
    def _poly_clip_2d(subj, clip):
        def inside(p, a, b):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-7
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
                elif inside(s, a, b):
                    out.append(inter(s, e, a, b))
                s = e
        return out

    def _poly_area_2d(pts):
        return 0.0 if len(pts) < 3 else 0.5 * abs(sum(pts[ii][0] * pts[(ii + 1) % len(pts)][1] - pts[(ii + 1) % len(pts)][0] * pts[ii][1] for ii in range(len(pts))))

    def run_zfight_audit(tag):
        bpy.context.view_layer.update()
        faces = []
        for o in all_objs:
            bc_z = bmesh.new(); bc_z.from_mesh(o.data); bc_z.transform(o.matrix_world)
            bc_z.normal_update()
            for f in bc_z.faces:
                pts = [v.co.copy() for v in f.verts]
                n = f.normal.normalized(); c = f.calc_center_median()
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
        assert same_hits == 0, f"[{tag}] Found {same_hits} same-facing coplanar polygon overlaps!"

    run_zfight_audit("OPEN_DOORS")
    # Also audit CLOSED door pose (0.00 seam & zero Z-fighting when doors shut!)
    _saved_r = (tuple(door_f.rotation_euler), tuple(door_sl.rotation_euler), tuple(door_sr.rotation_euler))
    door_f.rotation_euler = (0.0, 0.0, 0.0)
    door_sl.rotation_euler = (0.0, 0.0, math.radians(90.0))
    door_sr.rotation_euler = (0.0, 0.0, math.radians(90.0))
    run_zfight_audit("CLOSED_DOORS")
    door_f.rotation_euler, door_sl.rotation_euler, door_sr.rotation_euler = _saved_r

    # Joint multi-object UV unwrap across parts_bake so they share one crisp 1024 atlas!
    bpy.ops.object.select_all(action="DESELECT")
    for po in parts_bake:
        po.select_set(True)
    bpy.context.view_layer.objects.active = wudhu_obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(46.0), island_margin=0.008)
    bpy.ops.object.mode_set(mode="OBJECT")

    total_tris = 0
    for o in all_objs:
        bc = bmesh.new(); bc.from_mesh(o.data)
        t = sum(len(f.verts) - 2 for f in bc.faces)
        nm = len([e for e in bc.edges if not e.is_manifold])
        isl, inv = kl._count_inverted_islands(bc)
        bc.free()
        assert nm == 0 and inv == 0, f"[{o.name}] nm={nm} inv={inv}"
        total_tris += t
        print(f"VALIDATION PART {o.name:20s}: tris={t:4d}, islands={isl:3d}, inv={inv}, nm={nm}")

    meta_main = kl.validate_piece(shell_obj, max_tris=4500, require_closed=True)
    assert total_tris <= 4500, f"Combined tris {total_tris} > 4500!"
    print(f"TOTAL COMBINED TRIS: {total_tris} / 4500 budget (8 separate editable MeshParts!)")
    print(
        f"R15 ENTERABILITY: frontDoor={f_clear:.2f}W x {DOOR_H-FRM_T:.2f}H | "
        f"sideDoubleDoor={s_clear:.2f}W x {DOOR_H-FRM_T:.2f}H | "
        f"hallFloor={(HALL_HX-WALL_T)*2:.1f}W x {(HALL_HY-WALL_T)*2:.1f}D studs | dims={meta_main['dimensionsStuds']}"
    )

    # Bake TWO clean 1024x1024 PBR atlases (shell + modular parts)
    kl.ensure_dir(TEX_DIR)
    tex_shell = bake_objects_to_pbr([shell_obj], "musholla_shell", tex_size=1024)

    # Temporarily close doors during parts bake for symmetric AO
    saved_rots = (tuple(door_f.rotation_euler), tuple(door_sl.rotation_euler), tuple(door_sr.rotation_euler))
    door_f.rotation_euler = (0.0, 0.0, 0.0)
    door_sl.rotation_euler = (0.0, 0.0, math.radians(90.0))
    door_sr.rotation_euler = (0.0, 0.0, math.radians(90.0))
    tex_parts = bake_objects_to_pbr(parts_bake, "musholla_parts", tex_size=1024)
    door_f.rotation_euler, door_sl.rotation_euler, door_sr.rotation_euler = saved_rots

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"
                    sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "musholla_desa_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
    )

    kl.write_meta(
        {
            "asset": "musholla_desa",
            "version": 1,
            "reference": "docs/concept/ref_3d_musholla_cungkup.jpg",
            "totalTriangles": total_tris,
            "budgetMaxTris": 4500,
            "dimensionsStuds": meta_main["dimensionsStuds"],
            "separateParts": [o.name for o in all_objs],
            "glb": glb_path,
            "shellTextures": tex_shell,
            "partsTextures": tex_parts,
        },
        os.path.join(MESH_DIR, "musholla_desa_high.meta.json"),
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_musholla_desa()
