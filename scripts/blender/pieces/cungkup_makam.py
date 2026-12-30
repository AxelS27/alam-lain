"""Desa Wening — 06. Cungkup Makam Keramat v2 (Empty Center, Exact Reference W:H).

Reference: docs/concept/ref_3d_musholla_cungkup.jpg (right side)
Measured Reference Proportions:
- Projected 3/4 W/H ratio: 1.104 (tall stately 59% post-to-eave / 41% roof-to-ridge)
- Widest eave / post span ratio: 1.355
- Crown base / eave width ratio: 0.418
- Empty open ground center (NO grave/tomb inside — user places custom graves!)

Budget: <= 4,500 tris (Hero Landmark tier, docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)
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
# Pixel-Calibrated Reference Dimensions (Roblox studs; symmetrical)
# ---------------------------------------------------------------------------
POST_X = 8.60              # 17.2 studs center-to-center X
POST_Y = 8.80              # 17.6 studs center-to-center Y
UMPAK_BASE_H = 1.60        # Tall tapered trapezoidal stone umpak bottom
UMPAK_COLLAR_H = 0.45      # Crisp stepped stone collar ring under post
UMPAK_TOP_Z = 2.05

BEAM_Z_BOT = 12.10         # Stately tall open clearance (12.10 studs!)
BEAM_Z_TOP = 13.15
EAVE_Z = 14.55             # Lower roof eave height (~56.5% of total height!)

# Lower Joglo Skirt (penanggap)
SKIRT_OUT_HX = 12.10       # 24.2 studs wide (Roof/Post = 24.2/17.8 = 1.36!)
SKIRT_OUT_HY = 12.35       # 24.7 studs deep
SKIRT_IN_HX = 4.90         # Crown/Roof ratio = 4.90/12.10 = 0.405 (Ref = 0.418!)
SKIRT_IN_HY = 5.05
SKIRT_TOP_Z = 18.25

# Upper Steep Sacred Crown (brunjung — tall steep trapezoid!)
CROWN_BOT_HX = 5.12
CROWN_BOT_HY = 5.26
CROWN_BOT_Z = 18.12
CROWN_TOP_HX = 1.42        # Compact sacred top ridge (~2.84 studs)
CROWN_TOP_HY = 0.48
CROWN_TOP_Z = 25.45        # Total height w/ ridge = ~25.8 studs (projected W/H ~ 1.11!)


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def add_tapered_frustum(bm, cx, cy, z0, z1, hxb, hyb, hxt, hyt, mat_index=0):
    b = [
        bm.verts.new(((cx - hxb) * STUD, (cy - hyb) * STUD, z0 * STUD)),
        bm.verts.new(((cx + hxb) * STUD, (cy - hyb) * STUD, z0 * STUD)),
        bm.verts.new(((cx + hxb) * STUD, (cy + hyb) * STUD, z0 * STUD)),
        bm.verts.new(((cx - hxb) * STUD, (cy + hyb) * STUD, z0 * STUD)),
    ]
    t = [
        bm.verts.new(((cx - hxt) * STUD, (cy - hyt) * STUD, z1 * STUD)),
        bm.verts.new(((cx + hxt) * STUD, (cy - hyt) * STUD, z1 * STUD)),
        bm.verts.new(((cx + hxt) * STUD, (cy + hyt) * STUD, z1 * STUD)),
        bm.verts.new(((cx - hxt) * STUD, (cy + hyt) * STUD, z1 * STUD)),
    ]
    faces = [
        bm.faces.new([b[3], b[2], b[1], b[0]]),
        bm.faces.new([t[0], t[1], t[2], t[3]]),
    ]
    for i in range(4):
        j = (i + 1) % 4
        faces.append(bm.faces.new([b[i], b[j], t[j], t[i]]))
    for f in faces:
        f.material_index = mat_index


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


def add_continuous_hip_ridge(bm, p_top, p_bot, w, h, mat_index):
    kl.add_beam(bm, p_top, p_bot, w * 0.92, h * 0.88, mat_index=mat_index)
    v0, v1 = Vector(p_top), Vector(p_bot)
    kl.add_beam(bm, tuple(v0 + Vector((0, 0, 0.08))), tuple(v1 + Vector((0, 0, 0.06))),
                w * 0.65, h * 0.55, mat_index=mat_index)


# ---------------------------------------------------------------------------
# Procedural Reference-Sampled Materials (Linear RGB + Crevice AO!)
# ---------------------------------------------------------------------------
def _wire_ao_tint(nt, color_socket, ao_dist_m=0.45, ao_strength=0.44):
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


def make_cungkup_tile_mat(name: str, is_ridge: bool = False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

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

    mix_uv = nt.nodes.new("ShaderNodeMix")
    mix_uv.data_type = "VECTOR"
    nt.links.new(is_side.outputs["Value"], mix_uv.inputs["Factor"])
    nt.links.new(cf.outputs["Vector"], mix_uv.inputs[4])
    nt.links.new(cs.outputs["Vector"], mix_uv.inputs[5])

    if is_ridge:
        n_r = nt.nodes.new("ShaderNodeTexNoise")
        n_r.inputs["Scale"].default_value = 3.2
        n_r.inputs["Detail"].default_value = 8.0
        n_r.inputs["Roughness"].default_value = 0.78
        nt.links.new(tc.outputs["Object"], n_r.inputs["Vector"])

        r_col = nt.nodes.new("ShaderNodeValToRGB")
        set_ramp_stops(r_col.color_ramp, [
            (0.20, kl.hex_to_linear("#555E2A")),
            (0.38, kl.hex_to_linear("#784E36")),
            (0.65, kl.hex_to_linear("#9C6C4F")),
            (0.86, kl.hex_to_linear("#AA7D62")),
        ])
        nt.links.new(n_r.outputs["Fac"], r_col.inputs["Fac"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.45
        bump.inputs["Distance"].default_value = 0.025
        nt.links.new(n_r.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

        bsdf.inputs["Roughness"].default_value = 0.91
        nt.links.new(_wire_ao_tint(nt, r_col.outputs["Color"], 0.35, 0.40), bsdf.inputs["Base Color"])
        return mat

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 4.4
    brick.inputs["Mortar Size"].default_value = 0.072
    brick.inputs["Mortar Smooth"].default_value = 0.28
    brick.inputs["Brick Width"].default_value = 0.56
    brick.inputs["Row Height"].default_value = 0.52
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#B4724D")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#8D5132")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#3E2315")
    nt.links.new(mix_uv.outputs[1], brick.inputs["Vector"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 7.8
    wave.inputs["Distortion"].default_value = 0.25
    nt.links.new(mix_uv.outputs[1], wave.inputs["Vector"])

    r_rib = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(r_rib.color_ramp, [
        (0.0, (0.68, 0.64, 0.60, 1.0)),
        (0.55, (1.02, 1.00, 0.98, 1.0)),
        (1.0, (1.10, 1.07, 1.03, 1.0)),
    ])
    nt.links.new(wave.outputs["Fac"], r_rib.inputs["Fac"])

    mix_rib = nt.nodes.new("ShaderNodeMix")
    mix_rib.data_type = "RGBA"
    mix_rib.blend_type = "MULTIPLY"
    mix_rib.inputs["Factor"].default_value = 0.85
    nt.links.new(brick.outputs["Color"], mix_rib.inputs[6])
    nt.links.new(r_rib.outputs["Color"], mix_rib.inputs[7])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 2.1
    n_moss.inputs["Detail"].default_value = 8.0
    n_moss.inputs["Roughness"].default_value = 0.78
    nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])

    rm_mask = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_mask.color_ramp, [
        (0.55, (0.0, 0.0, 0.0, 1.0)),
        (0.68, (0.88, 0.88, 0.88, 1.0)),
    ])
    nt.links.new(n_moss.outputs["Fac"], rm_mask.inputs["Fac"])

    rm_col = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_col.color_ramp, [
        (0.45, kl.hex_to_linear("#4B5525")),
        (0.85, kl.hex_to_linear("#6F7A3B")),
    ])
    nt.links.new(n_moss.outputs["Fac"], rm_col.inputs["Fac"])

    mix_moss = nt.nodes.new("ShaderNodeMix")
    mix_moss.data_type = "RGBA"
    nt.links.new(rm_mask.outputs["Color"], mix_moss.inputs["Factor"])
    nt.links.new(mix_rib.outputs[2], mix_moss.inputs[6])
    nt.links.new(rm_col.outputs["Color"], mix_moss.inputs[7])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 22.0
    n2.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    mb1 = nt.nodes.new("ShaderNodeMath"); mb1.operation = "MULTIPLY_ADD"
    mb1.inputs[1].default_value = 0.90
    nt.links.new(wave.outputs["Fac"], mb1.inputs[0])
    nt.links.new(n2.outputs["Fac"], mb1.inputs[2])

    mb2 = nt.nodes.new("ShaderNodeMath"); mb2.operation = "SUBTRACT"
    nt.links.new(mb1.outputs["Value"], mb2.inputs[0])
    nt.links.new(brick.outputs["Fac"], mb2.inputs[1])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.85
    bump.inputs["Distance"].default_value = 0.042
    nt.links.new(mb2.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.86
    mr.inputs["To Max"].default_value = 0.95
    nt.links.new(n_moss.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    nt.links.new(_wire_ao_tint(nt, mix_moss.outputs[2], 0.36, 0.45), bsdf.inputs["Base Color"])
    return mat


def make_mossy_teak_mat(name: str, is_pillar: bool = True):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (12.0, 12.0, 1.3) if is_pillar else (2.5, 2.5, 10.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    ng = nt.nodes.new("ShaderNodeTexNoise")
    ng.inputs["Scale"].default_value = 2.8
    ng.inputs["Detail"].default_value = 7.0
    ng.inputs["Roughness"].default_value = 0.72
    ng.inputs["Distortion"].default_value = 0.42
    nt.links.new(mp.outputs["Vector"], ng.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    if is_pillar:
        set_ramp_stops(ramp.color_ramp, [
            (0.24, kl.hex_to_linear("#3C322A")),
            (0.55, kl.hex_to_linear("#5B4E43")),
            (0.84, kl.hex_to_linear("#786B5E")),
        ])
    else:
        set_ramp_stops(ramp.color_ramp, [
            (0.24, kl.hex_to_linear("#2F261F")),
            (0.55, kl.hex_to_linear("#483B30")),
            (0.84, kl.hex_to_linear("#5E4E40")),
        ])
    nt.links.new(ng.outputs["Fac"], ramp.inputs["Fac"])
    col_sock = ramp.outputs["Color"]

    if is_pillar:
        z_mr = nt.nodes.new("ShaderNodeMapRange")
        z_mr.clamp = True
        z_mr.inputs["From Min"].default_value = UMPAK_TOP_Z * STUD
        z_mr.inputs["From Max"].default_value = (UMPAK_TOP_Z + 3.8) * STUD
        z_mr.inputs["To Min"].default_value = 1.0
        z_mr.inputs["To Max"].default_value = 0.0
        nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

        nm = nt.nodes.new("ShaderNodeTexNoise")
        nm.inputs["Scale"].default_value = 4.2
        nm.inputs["Detail"].default_value = 7.0
        nt.links.new(tc.outputs["Object"], nm.inputs["Vector"])

        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        nt.links.new(z_mr.outputs["Result"], mm.inputs[0])
        nt.links.new(nm.outputs["Fac"], mm.inputs[1])

        rm_k = nt.nodes.new("ShaderNodeValToRGB")
        set_ramp_stops(rm_k.color_ramp, [(0.16, (0, 0, 0, 1)), (0.45, (0.9, 0.9, 0.9, 1))])
        nt.links.new(mm.outputs["Value"], rm_k.inputs["Fac"])

        rm_c = nt.nodes.new("ShaderNodeValToRGB")
        set_ramp_stops(rm_c.color_ramp, [
            (0.25, kl.hex_to_linear("#465023")),
            (0.78, kl.hex_to_linear("#6A7437")),
        ])
        nt.links.new(nm.outputs["Fac"], rm_c.inputs["Fac"])

        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        nt.links.new(rm_k.outputs["Color"], mx.inputs["Factor"])
        nt.links.new(col_sock, mx.inputs[6])
        nt.links.new(rm_c.outputs["Color"], mx.inputs[7])
        col_sock = mx.outputs[2]

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.40
    bump.inputs["Distance"].default_value = 0.018
    nt.links.new(ng.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.90
    nt.links.new(_wire_ao_tint(nt, col_sock, 0.42, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_mossy_stone_mat(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 2.4
    n1.inputs["Detail"].default_value = 9.0
    n1.inputs["Roughness"].default_value = 0.78
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 20.0
    n2.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.24, kl.hex_to_linear("#5B5B53")),
        (0.54, kl.hex_to_linear("#78776D")),
        (0.84, kl.hex_to_linear("#939185")),
    ])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])

    z_mr = nt.nodes.new("ShaderNodeMapRange")
    z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = 0.0
    z_mr.inputs["From Max"].default_value = UMPAK_TOP_Z * STUD * 1.15
    z_mr.inputs["To Min"].default_value = 1.05
    z_mr.inputs["To Max"].default_value = 0.25
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

    nm = nt.nodes.new("ShaderNodeTexNoise")
    nm.inputs["Scale"].default_value = 2.8
    nm.inputs["Detail"].default_value = 9.0
    nm.inputs["Roughness"].default_value = 0.80
    nt.links.new(tc.outputs["Object"], nm.inputs["Vector"])

    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
    nt.links.new(z_mr.outputs["Result"], mm.inputs[0])
    nt.links.new(nm.outputs["Fac"], mm.inputs[1])

    rm_k = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_k.color_ramp, [(0.16, (0, 0, 0, 1)), (0.44, (0.94, 0.94, 0.94, 1))])
    nt.links.new(mm.outputs["Value"], rm_k.inputs["Fac"])

    rm_c = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_c.color_ramp, [
        (0.24, kl.hex_to_linear("#424C21")),
        (0.55, kl.hex_to_linear("#5B6532")),
        (0.84, kl.hex_to_linear("#757F41")),
    ])
    nt.links.new(nm.outputs["Fac"], rm_c.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_k.outputs["Color"], mx.inputs["Factor"])
    nt.links.new(rc.outputs["Color"], mx.inputs[6])
    nt.links.new(rm_c.outputs["Color"], mx.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.56
    bump.inputs["Distance"].default_value = 0.025
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.88
    mr.inputs["To Max"].default_value = 0.96
    nt.links.new(n1.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.45, 0.46), bsdf.inputs["Base Color"])
    return mat


# ---------------------------------------------------------------------------
# Geometry Assembly
# ---------------------------------------------------------------------------
def build_cungkup_makam():
    for obj in list(bpy.data.objects):
        if obj.type == "MESH":
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("CM_") or mat.name.startswith("cungkup"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    MAT_TILE = 0
    MAT_RIDGE = 1
    MAT_PILLAR = 2
    MAT_BEAM_DK = 3
    MAT_STONE = 4

    mats_main = [
        make_cungkup_tile_mat("CM_Tiles", is_ridge=False),
        make_cungkup_tile_mat("CM_RidgeMortar", is_ridge=True),
        make_mossy_teak_mat("CM_PillarTeak", is_pillar=True),
        make_mossy_teak_mat("CM_BeamTeak", is_pillar=False),
        make_mossy_stone_mat("CM_StoneUmpak"),
    ]

    bm = bmesh.new()

    # 1. 4 Tall Stepped Stone Umpaks + 4 Stately Weathered Teak Pillars (Empty Open Center!)
    post_w = 1.18
    post_h = EAVE_Z - UMPAK_TOP_Z - 0.15
    post_cz = (UMPAK_TOP_Z - 0.10) + post_h * 0.5
    for sx in (-POST_X, POST_X):
        for sy in (-POST_Y, POST_Y):
            add_tapered_frustum(bm, sx, sy, 0.0, UMPAK_BASE_H, 1.32, 1.32, 0.80, 0.80, mat_index=MAT_STONE)
            kl.add_box(bm, (1.50, 1.50, UMPAK_COLLAR_H),
                       (sx, sy, UMPAK_BASE_H + UMPAK_COLLAR_H * 0.5), mat_index=MAT_STONE)
            kl.add_box(bm, (post_w, post_w, post_h), (sx, sy, post_cz), mat_index=MAT_PILLAR)

    # 2. Horizontal Tie-Beams (Blandar) with Projecting Tenon Tail Ends outside posts!
    tail_x = POST_X + 1.40
    tail_y = POST_Y + 1.40
    beam_cz = (BEAM_Z_BOT + BEAM_Z_TOP) * 0.5
    beam_h = BEAM_Z_TOP - BEAM_Z_BOT
    for sy in (-POST_Y, POST_Y):
        kl.add_box(bm, (tail_x * 2.0, 0.84, beam_h), (0.0, sy, beam_cz), mat_index=MAT_BEAM_DK)
    for sx in (-POST_X, POST_X):
        kl.add_box(bm, (0.84, tail_y * 2.0, beam_h), (sx, 0.0, beam_cz), mat_index=MAT_BEAM_DK)
    for sx in (-POST_X, POST_X):
        for sy in (-POST_Y, POST_Y):
            kl.add_box(bm, (1.36, 1.36, 0.55), (sx, sy, EAVE_Z - 0.52), mat_index=MAT_BEAM_DK)

    # 3. Outer Fascia Frame (Lisplang), Exposed Rafters (Usuk) & Tumpang Sari Collar
    fas_h = 0.62
    kl.add_box(bm, (SKIRT_OUT_HX * 2.0 - 0.16, 0.34, fas_h), (0.0, -SKIRT_OUT_HY + 0.24, EAVE_Z - 0.22), mat_index=MAT_BEAM_DK)
    kl.add_box(bm, (SKIRT_OUT_HX * 2.0 - 0.16, 0.34, fas_h), (0.0, +SKIRT_OUT_HY - 0.24, EAVE_Z - 0.22), mat_index=MAT_BEAM_DK)
    kl.add_box(bm, (0.34, SKIRT_OUT_HY * 2.0 - 0.16, fas_h), (-SKIRT_OUT_HX + 0.24, 0.0, EAVE_Z - 0.22), mat_index=MAT_BEAM_DK)
    kl.add_box(bm, (0.34, SKIRT_OUT_HY * 2.0 - 0.16, fas_h), (+SKIRT_OUT_HX - 0.24, 0.0, EAVE_Z - 0.22), mat_index=MAT_BEAM_DK)

    for tier in range(3):
        tf = tier / 2.0
        hx = SKIRT_IN_HX + (1.0 - tf) * 0.88
        hy = SKIRT_IN_HY + (1.0 - tf) * 0.92
        tz = SKIRT_TOP_Z - 1.25 + tier * 0.44
        add_hip_frustum_ring(bm, hx + 0.44, hy + 0.44, tz, hx, hy, tz, 0.38, mat_index=MAT_BEAM_DK)

    for rx in (-8.4, -4.2, 0.0, 4.2, 8.4):
        tin_x = max(-SKIRT_IN_HX, min(SKIRT_IN_HX, rx * 0.55))
        kl.add_beam(bm, (tin_x, -SKIRT_IN_HY, SKIRT_TOP_Z - 0.24),
                    (rx, -SKIRT_OUT_HY + 0.36, EAVE_Z - 0.22), 0.25, 0.32, mat_index=MAT_BEAM_DK)
        kl.add_beam(bm, (tin_x, +SKIRT_IN_HY, SKIRT_TOP_Z - 0.24),
                    (rx, +SKIRT_OUT_HY - 0.36, EAVE_Z - 0.22), 0.25, 0.32, mat_index=MAT_BEAM_DK)
    for ry in (-8.4, -4.2, 0.0, 4.2, 8.4):
        tin_y = max(-SKIRT_IN_HY, min(SKIRT_IN_HY, ry * 0.55))
        kl.add_beam(bm, (-SKIRT_IN_HX, tin_y, SKIRT_TOP_Z - 0.24),
                    (-SKIRT_OUT_HX + 0.36, ry, EAVE_Z - 0.22), 0.25, 0.32, mat_index=MAT_BEAM_DK)
        kl.add_beam(bm, (+SKIRT_IN_HX, tin_y, SKIRT_TOP_Z - 0.24),
                    (+SKIRT_OUT_HX - 0.36, ry, EAVE_Z - 0.22), 0.25, 0.32, mat_index=MAT_BEAM_DK)

    # 4. Lower Joglo Skirt (Penanggap — 8 Stepped Courses)
    add_hip_frustum_ring(bm, SKIRT_OUT_HX - 0.20, SKIRT_OUT_HY - 0.20, EAVE_Z - 0.18,
                         SKIRT_IN_HX - 0.12, SKIRT_IN_HY - 0.12, SKIRT_TOP_Z - 0.20, 0.20, mat_index=MAT_BEAM_DK)
    n_skirt = 8
    for c in range(n_skirt):
        t0 = c / n_skirt
        t1 = min(1.0, (c + 1.15) / n_skirt)
        hx0 = SKIRT_OUT_HX + (SKIRT_IN_HX - SKIRT_OUT_HX) * t0
        hy0 = SKIRT_OUT_HY + (SKIRT_IN_HY - SKIRT_OUT_HY) * t0
        z0 = EAVE_Z + (SKIRT_TOP_Z - EAVE_Z) * t0
        hx1 = SKIRT_OUT_HX + (SKIRT_IN_HX - SKIRT_OUT_HX) * t1
        hy1 = SKIRT_OUT_HY + (SKIRT_IN_HY - SKIRT_OUT_HY) * t1
        z1 = EAVE_Z + (SKIRT_TOP_Z - EAVE_Z) * t1 - 0.12
        add_hip_frustum_ring(bm, hx0, hy0, z0, hx1, hy1, z1, 0.22, mat_index=MAT_TILE)

    for sx in (-1, 1):
        for sy in (-1, 1):
            p_top = (sx * (CROWN_BOT_HX - 0.18), sy * (CROWN_BOT_HY - 0.18), SKIRT_TOP_Z + 0.16)
            p_bot = (sx * (SKIRT_OUT_HX - 0.08), sy * (SKIRT_OUT_HY - 0.08), EAVE_Z + 0.20)
            add_continuous_hip_ridge(bm, p_top, p_bot, w=0.68, h=0.54, mat_index=MAT_RIDGE)

    # 5. Upper Steep Sacred Crown (Brunjung — 9 Stepped Courses, Tall Stately Pitch!)
    add_hip_frustum_ring(bm, CROWN_BOT_HX - 0.18, CROWN_BOT_HY - 0.18, CROWN_BOT_Z - 0.18,
                         CROWN_TOP_HX - 0.08, CROWN_TOP_HY, CROWN_TOP_Z - 0.20, 0.20, mat_index=MAT_BEAM_DK)
    n_crown = 9
    for c in range(n_crown):
        t0 = c / n_crown
        t1 = min(1.0, (c + 1.14) / n_crown)
        hx0 = CROWN_BOT_HX + (CROWN_TOP_HX - CROWN_BOT_HX) * t0
        hy0 = CROWN_BOT_HY + (CROWN_TOP_HY - CROWN_BOT_HY) * t0
        z0 = CROWN_BOT_Z + (CROWN_TOP_Z - CROWN_BOT_Z) * t0
        hx1 = CROWN_BOT_HX + (CROWN_TOP_HX - CROWN_BOT_HX) * t1
        hy1 = CROWN_BOT_HY + (CROWN_TOP_HY - CROWN_BOT_HY) * t1
        z1 = CROWN_BOT_Z + (CROWN_TOP_Z - CROWN_BOT_Z) * t1 - 0.10
        add_hip_frustum_ring(bm, hx0, hy0, z0, hx1, hy1, z1, 0.22, mat_index=MAT_TILE)

    for sx in (-1, 1):
        for sy in (-1, 1):
            p_top = (sx * CROWN_TOP_HX, sy * 0.20, CROWN_TOP_Z + 0.14)
            p_bot = (sx * (CROWN_BOT_HX - 0.05), sy * (CROWN_BOT_HY - 0.05), CROWN_BOT_Z + 0.20)
            add_continuous_hip_ridge(bm, p_top, p_bot, w=0.64, h=0.52, mat_index=MAT_RIDGE)

    # Compact Rounded Top Ridge Saddle
    n_molo = 5
    molo_span = CROWN_TOP_HX * 2.0 + 0.30
    mw = molo_span / n_molo
    for i in range(n_molo):
        mx = -molo_span * 0.5 + (i + 0.5) * mw
        kl.add_cyl(bm, 0.48, mw * 0.94, (mx, 0.0, CROWN_TOP_Z + 0.20),
                   segs=7, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=MAT_RIDGE)
    for sx in (-1, 1):
        kl.add_cyl(bm, 0.54, 0.48, (sx * (CROWN_TOP_HX - 0.04), 0.0, CROWN_TOP_Z + 0.26),
                   segs=7, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=MAT_RIDGE)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_main = bpy.data.meshes.new("cungkup_makam_high")
    bm.to_mesh(m_main); bm.free()
    main_obj = bpy.data.objects.new("cungkup_makam_high", m_main)
    bpy.context.collection.objects.link(main_obj)
    for mm in mats_main:
        main_obj.data.materials.append(mm)
    kl.select_only(main_obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(38.0), island_margin=0.005)
    bpy.ops.object.mode_set(mode="OBJECT")

    meta_main = kl.validate_piece(main_obj, max_tris=4500, require_closed=True)
    print("VALIDATION:", meta_main)

    # Bake 1024x1024 Matte PBR Maps
    kl.ensure_dir(TEX_DIR)
    col_path = os.path.join(TEX_DIR, "cungkup_pavilion_color.png")
    rgh_path = os.path.join(TEX_DIR, "cungkup_pavilion_roughness.png")
    nrm_path = os.path.join(TEX_DIR, "cungkup_pavilion_normal.png")

    def new_img(nm, cs):
        old = bpy.data.images.get(nm)
        if old:
            bpy.data.images.remove(old)
        im = bpy.data.images.new(nm, width=1024, height=1024, alpha=False)
        im.colorspace_settings.name = cs
        return im

    img_col = new_img("CM_Bake_C", "sRGB")
    img_rgh = new_img("CM_Bake_R", "Non-Color")
    img_nrm = new_img("CM_Bake_N", "Non-Color")

    scene = bpy.context.scene
    prev_engine = scene.render.engine
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 4
    scene.render.bake.use_clear = True
    kl.select_only(main_obj)

    def attach(img):
        cr = []
        for m in main_obj.data.materials:
            nt = m.node_tree
            tn = nt.nodes.new("ShaderNodeTexImage")
            tn.image = img
            for n in nt.nodes:
                n.select = False
            tn.select = True
            nt.nodes.active = tn
            cr.append((nt, tn))
        return cr

    ns = attach(img_col)
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE")
    img_col.filepath_raw = col_path; img_col.file_format = "PNG"; img_col.save()
    for nt, tn in ns:
        nt.nodes.remove(tn)

    ns = attach(img_rgh)
    bpy.ops.object.bake(type="ROUGHNESS")
    img_rgh.filepath_raw = rgh_path; img_rgh.file_format = "PNG"; img_rgh.save()
    for nt, tn in ns:
        nt.nodes.remove(tn)

    ns = attach(img_nrm)
    scene.render.bake.normal_space = "TANGENT"
    bpy.ops.object.bake(type="NORMAL")
    img_nrm.filepath_raw = nrm_path; img_nrm.file_format = "PNG"; img_nrm.save()
    for nt, tn in ns:
        nt.nodes.remove(tn)

    scene.render.engine = prev_engine

    bmat = bpy.data.materials.new("CungkupMakam_BakedPBR")
    bmat.use_nodes = True
    nt = bmat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    ic = bpy.data.images.load(col_path, check_existing=False); ic.colorspace_settings.name = "sRGB"
    t1 = nt.nodes.new("ShaderNodeTexImage"); t1.image = ic
    nt.links.new(t1.outputs["Color"], bsdf.inputs["Base Color"])

    ir = bpy.data.images.load(rgh_path, check_existing=False); ir.colorspace_settings.name = "Non-Color"
    t2 = nt.nodes.new("ShaderNodeTexImage"); t2.image = ir
    nt.links.new(t2.outputs["Color"], bsdf.inputs["Roughness"])

    inrm = bpy.data.images.load(nrm_path, check_existing=False); inrm.colorspace_settings.name = "Non-Color"
    t3 = nt.nodes.new("ShaderNodeTexImage"); t3.image = inrm
    nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.90
    nt.links.new(t3.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    main_obj.data.materials.clear()
    main_obj.data.materials.append(bmat)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"
                    sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "cungkup_makam_high.glb")
    kl.export_roblox_glb(main_obj, glb_path)
    kl.write_meta(
        {
            "asset": "cungkup_makam",
            "version": 2,
            "reference": "docs/concept/ref_3d_musholla_cungkup.jpg",
            "main": meta_main,
            "emptyInterior": True,
            "glb": glb_path,
            "textures": {"color": col_path, "roughness": rgh_path, "normal": nrm_path},
        },
        os.path.join(MESH_DIR, "cungkup_makam_high.meta.json"),
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_cungkup_makam()
