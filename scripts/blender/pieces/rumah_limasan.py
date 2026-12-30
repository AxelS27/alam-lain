"""Desa Wening — 11. Rumah Limasan (Traditional Central Java Double-Pitch Hip House).

Reference: docs/concept/ref_3d_rumah_limasan.jpg (Orthographic Front + Side elevations)
Measured Reference Proportions:
- Front Elevation W/H: 1.354 | Side Elevation D/H: 1.341 (~50W x 49D x 37H studs!)
- Mossy dark concrete stepped plinth (DECK_Z = 3.20) w/ 2-tread centered front stairs
- Front veranda w/ 4 timber posts seated on 4 trapezoidal concrete umpak footings
- Authentic Javanese Limasan two-pitch roof (steep upper truncated-hip Brunjung crown
  transitioning at knee line into shallower flared Penanggap/Emper skirt extending over
  front veranda), aged honey-brown genteng clay tiles, exposed rafters & eave brackets
- Cream-off-white weathered plaster walls w/ climbing bottom moss & dark walnut posts
- Centered double Javanese front door (0.00 closed gap + flush threshold!) + 8 louvered
  double windows w/ true cutouts & interior clear glass strips between louver slats

Budget: <= 4,500 tris combined (docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)

Editable Separated MeshParts (in build/meshes/rumah_limasan_high.glb):
1. rumah_limasan_high  — Plinth, stairs, 4 umpaks, veranda floor, cutout plaster walls,
                         timber posts/brackets/rafters, authentic 2-pitch Limasan roof.
2. limasan_door_L      — Left front double door leaf (hinge pivot; 0.00 closed seam!).
3. limasan_door_R      — Right front double door leaf (hinge pivot; 0.00 closed seam!).
4. limasan_windows     — Door frame/transom + 8 framed double-louvered window assemblies.
5. limasan_props       — Interior traditional Javanese guest table, 2 benches & cabinet.
6. limasan_glass       — Clear glass backing panes inside all 8 true window cutouts.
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
# Reference-Calibrated Dimensions (studs; Front = -Y)
# Target Front W/H ~ 1.35, Side D/H ~ 1.34
# ---------------------------------------------------------------------------
BODY_HX = 20.40            # 40.8 studs main enclosed house X width
BODY_Y0 = -3.80            # Front main wall outer face (-Y)
BODY_Y1 = +19.80           # Back main wall outer face (+Y -> 23.6D enclosed)
BODY_CY = (BODY_Y0 + BODY_Y1) * 0.5   # +8.00
Y_APEX = BODY_CY            # +8.00: EXACT centerline of main house (aligns w/ side middle post!)
WALL_T = 0.85

PORCH_Y0 = -15.40          # Front veranda edge (-Y -> 11.6D spacious veranda!)
PLINTH_HX = BODY_HX + 1.10 # 21.50
PLINTH_Y1 = BODY_Y1 + 1.00 # +20.80
DECK_Z = 3.40              # Tall mossy plinth matching ref (stepped 2-tread entry!)
WALL_TOP_Z = 22.40         # Tall side walls matching ref

# Authentic 100% SYMMETRIC Limasan + Smooth Collinear Emperan Veranda (0.5435 slope!)
RIDGE_HX = 6.80            # 13.6 studs horizontal ridge length
RIDGE_Z = 37.20            # Total roof apex height
# Symmetric Upper Brunjung Peak (Y_APEX +- 6.80 = [+1.20 .. +14.80] -> 13.6D centered!):
KNEE_HX = 13.60
KNEE_Y0 = Y_APEX - 6.80    # +1.20
KNEE_Y1 = Y_APEX + 6.80    # +14.80
KNEE_Z = 27.60
# Symmetric Level Side & Back Penanggap Skirt (Y_APEX +- 16.00 = [-8.00 .. +24.00], Z = 22.60!):
EAVE_HX = BODY_HX + 4.40   # 24.80 -> 49.60 total width!
SKIRT_MAIN_Y0 = Y_APEX - 16.00  # -8.00 (symmetric w/ back!)
EAVE_BACK_Y = Y_APEX + 16.00    # +24.00
EAVE_SIDE_Z = 22.60
# Front Veranda Emperan continues cleanly at EXACT SAME 0.54348 slope out to -17.40!
EAVE_FRONT_Y = PORCH_Y0 - 2.00  # -17.40
EAVE_FRONT_Z = EAVE_SIDE_Z - (SKIRT_MAIN_Y0 - EAVE_FRONT_Y) * ((KNEE_Z - EAVE_SIDE_Z) / (KNEE_Y0 - SKIRT_MAIN_Y0))  # = 17.49!

# Front Porch Post X positions (4 evenly spaced posts framing window | door | window!)
POST_XS = (-BODY_HX + 0.65, -7.20, +7.20, +BODY_HX - 0.65)

# Openings (R15 Enterable Double Door + 8 Real Cutout Windows!)
DOOR_W = 5.40              # Frame outer -> clear 4.80W (2 x 2.40 leaves!)
DOOR_H = 8.80              # Clear dh = 8.42H >= 7.0H R15!
TRANSOM_Z1 = DECK_Z + DOOR_H + 2.10  # 14.30
FRM_T = 0.30

WIN_W = 5.60
WIN_Z0 = 6.00
WIN_Z1 = 14.30             # Top aligns cleanly flush with door transom!


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.50, ao_strength=0.42):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = ao_dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [(0.0, (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength, 1.0)), (0.84, (1.0, 1.0, 1.0, 1.0))])
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
    nt.links.new(color_socket, mix.inputs[6]); nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    return mix.outputs[2]


def add_wall_with_cutouts(bm, axis: str, pos: float, span_min: float, span_max: float,
                          z_bot: float, z_top: float, thick: float, openings: list, mat_index: int):
    u_cuts = sorted({span_min, span_max} | {op[0] for op in openings} | {op[1] for op in openings})
    for i in range(len(u_cuts) - 1):
        u0, u1 = u_cuts[i], u_cuts[i + 1]
        if u1 - u0 < 0.02:
            continue
        uc, uw = (u0 + u1) * 0.5, u1 - u0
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
            sz, zc = zb - za, (za + zb) * 0.5
            if axis == "X":
                kl.add_box(bm, (uw, thick, sz), (uc, pos, zc), mat_index=mat_index)
            else:
                kl.add_box(bm, (thick, uw, sz), (pos, uc, zc), mat_index=mat_index)


def add_trapezoid_roof_strip(bm, x0_bot, x1_bot, y_bot, z_bot, x0_top, x1_top, y_top, z_top, thick_z, mat_index: int):
    """Watertight 6-face trapezoidal roof sheet bridging smoothly between main eave and veranda."""
    v = [
        bm.verts.new((x0_top * STUD, y_top * STUD, z_top * STUD)),
        bm.verts.new((x1_top * STUD, y_top * STUD, z_top * STUD)),
        bm.verts.new((x1_bot * STUD, y_bot * STUD, z_bot * STUD)),
        bm.verts.new((x0_bot * STUD, y_bot * STUD, z_bot * STUD)),
        bm.verts.new((x0_top * STUD, y_top * STUD, (z_top + thick_z) * STUD)),
        bm.verts.new((x1_top * STUD, y_top * STUD, (z_top + thick_z) * STUD)),
        bm.verts.new((x1_bot * STUD, y_bot * STUD, (z_bot + thick_z) * STUD)),
        bm.verts.new((x0_bot * STUD, y_bot * STUD, (z_bot + thick_z) * STUD)),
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


def add_limasan_frustum_ring(bm, out_rect, out_zs, in_rect, in_zs, thick_z, mat_index: int):
    """Watertight 4-sided asymmetric hip frustum ring supporting independent front/back eave heights!

    rect = (x0, x1, y0, y1) | zs = (z_front_edge, z_back_edge) -> linearly blends or per corner.
    Corners ordered CCW: (x0,y0), (x1,y0), (x1,y1), (x0,y1).
    """
    def q_verts(rect, zs, dz):
        x0, x1, y0, y1 = rect
        zf, zb = zs
        return [
            bm.verts.new((x0 * STUD, y0 * STUD, (zf + dz) * STUD)),
            bm.verts.new((x1 * STUD, y0 * STUD, (zf + dz) * STUD)),
            bm.verts.new((x1 * STUD, y1 * STUD, (zb + dz) * STUD)),
            bm.verts.new((x0 * STUD, y1 * STUD, (zb + dz) * STUD)),
        ]
    ol, ou = q_verts(out_rect, out_zs, 0.0), q_verts(out_rect, out_zs, thick_z)
    il, iu = q_verts(in_rect, in_zs, 0.0), q_verts(in_rect, in_zs, thick_z)
    faces = []
    for i in range(4):
        j = (i + 1) % 4
        faces.append(bm.faces.new([ou[i], ou[j], iu[j], iu[i]]))
        faces.append(bm.faces.new([il[i], il[j], ol[j], ol[i]]))
        faces.append(bm.faces.new([ol[i], ol[j], ou[j], ou[i]]))
        faces.append(bm.faces.new([iu[i], iu[j], il[j], il[i]]))
    for f in faces:
        f.material_index = mat_index


# ---------------------------------------------------------------------------
# Procedural Reference-Sampled Materials (Honey-Brown Tiles + Mossy Plaster)
# ---------------------------------------------------------------------------
def make_mossy_plaster_mat(name: str):
    """Weathered cream-off-white plaster with strong damp green-olive moss climbing from plinth."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.6; n1.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.24, kl.hex_to_linear("#9C988A")), (0.56, kl.hex_to_linear("#C4C0B2")), (0.86, kl.hex_to_linear("#DCD8C9"))])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])

    z_mr = nt.nodes.new("ShaderNodeMapRange"); z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = DECK_Z * STUD; z_mr.inputs["From Max"].default_value = (DECK_Z + 5.8) * STUD
    z_mr.inputs["To Min"].default_value = 1.10; z_mr.inputs["To Max"].default_value = 0.05
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
    nt.links.new(z_mr.outputs["Result"], mm.inputs[0]); nt.links.new(n1.outputs["Fac"], mm.inputs[1])
    rm_k = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_k.color_ramp, [(0.18, (0, 0, 0, 1)), (0.50, (0.90, 0.90, 0.90, 1))])
    nt.links.new(mm.outputs["Value"], rm_k.inputs["Fac"])
    rm_c = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_c.color_ramp, [(0.22, kl.hex_to_linear("#4B532B")), (0.76, kl.hex_to_linear("#6F7744"))])
    nt.links.new(n1.outputs["Fac"], rm_c.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_k.outputs["Color"], mx.inputs["Factor"]); nt.links.new(rc.outputs["Color"], mx.inputs[6]); nt.links.new(rm_c.outputs["Color"], mx.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.34; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.50, 0.44), bsdf.inputs["Base Color"])
    return mat


def make_honey_brown_tile_mat(name: str, is_cap: bool = False):
    """Warm aged honey-ochre-brown Javanese clay roof tiles matching Limasan ref sheet."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_uv = nt.nodes.new("ShaderNodeMath"); add_uv.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_uv.inputs[0]); nt.links.new(sep.outputs["Y"], add_uv.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(add_uv.outputs["Value"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.inputs["Scale"].default_value = 2.0 if is_cap else 5.2; br.inputs["Mortar Size"].default_value = 0.035
    br.inputs["Brick Width"].default_value = 0.40; br.inputs["Row Height"].default_value = 0.38
    br.inputs["Color1"].default_value = kl.hex_to_linear("#9E7F5B" if is_cap else "#947451")
    br.inputs["Color2"].default_value = kl.hex_to_linear("#826546" if is_cap else "#74593C")
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#4B3724")
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.48; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.90
    nt.links.new(_wire_ao_tint(nt, br.outputs["Color"], 0.42, 0.40), bsdf.inputs["Base Color"])
    return mat


def make_mossy_concrete_mat(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.6; n1.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.24, kl.hex_to_linear("#565650")), (0.56, kl.hex_to_linear("#78766E")), (0.85, kl.hex_to_linear("#96938B"))])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])

    z_mr = nt.nodes.new("ShaderNodeMapRange"); z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = 0.0; z_mr.inputs["From Max"].default_value = DECK_Z * STUD
    z_mr.inputs["To Min"].default_value = 0.90; z_mr.inputs["To Max"].default_value = 0.15
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
    nt.links.new(z_mr.outputs["Result"], mm.inputs[0]); nt.links.new(n1.outputs["Fac"], mm.inputs[1])
    rm_k = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_k.color_ramp, [(0.20, (0, 0, 0, 1)), (0.55, (0.80, 0.80, 0.80, 1))])
    nt.links.new(mm.outputs["Value"], rm_k.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_k.outputs["Color"], mx.inputs["Factor"]); nt.links.new(rc.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear("#4B532A")
    bsdf.inputs["Roughness"].default_value = 0.93
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.45, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_walnut_wood_mat(name: str, hi="#6B4D35", mid="#523925", lo="#3A2617"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (12.0, 12.0, 1.4)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ng = nt.nodes.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 2.6; ng.inputs["Detail"].default_value = 7.0
    nt.links.new(mp.outputs["Vector"], ng.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.22, kl.hex_to_linear(lo)), (0.55, kl.hex_to_linear(mid)), (0.86, kl.hex_to_linear(hi))])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])
    bsdf.inputs["Roughness"].default_value = 0.87
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.35, 0.40), bsdf.inputs["Base Color"])
    return mat


def bake_objects_to_pbr(objs, tex_prefix, tex_size=1024):
    col_path = os.path.join(TEX_DIR, f"{tex_prefix}_color.png")
    rgh_path = os.path.join(TEX_DIR, f"{tex_prefix}_roughness.png")
    nrm_path = os.path.join(TEX_DIR, f"{tex_prefix}_normal.png")

    def new_img(nm, cs):
        old = bpy.data.images.get(nm)
        if old: bpy.data.images.remove(old)
        im = bpy.data.images.new(nm, width=tex_size, height=tex_size, alpha=False)
        im.colorspace_settings.name = cs; return im

    img_col, img_rgh, img_nrm = new_img(f"{tex_prefix}_C", "sRGB"), new_img(f"{tex_prefix}_R", "Non-Color"), new_img(f"{tex_prefix}_N", "Non-Color")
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

    def add_tex(path, cs):
        im = bpy.data.images.load(path); im.colorspace_settings.name = cs
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; return tx

    tc, tr, tn = add_tex(col_path, "sRGB"), add_tex(rgh_path, "Non-Color"), add_tex(nrm_path, "Non-Color")
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"]); nt.links.new(tn.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])

    for o in objs:
        o.data.materials.clear(); o.data.materials.append(bmat)
    return {"color": col_path, "roughness": rgh_path, "normal": nrm_path}


def build_rumah_limasan():
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("LM_") or mat.name.startswith("limasan"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    MAT_WALL = 0
    MAT_CONC = 1
    MAT_WOOD = 2
    MAT_TILE = 3
    MAT_CAP = 4
    MAT_IN_FLOOR = 5

    mats_shell = [
        make_mossy_plaster_mat("LM_CreamWall"),
        make_mossy_concrete_mat("LM_MossConcrete"),
        make_walnut_wood_mat("LM_WalnutTimber"),
        make_honey_brown_tile_mat("LM_HoneyTile", is_cap=False),
        make_honey_brown_tile_mat("LM_TileCap", is_cap=True),
        kl.make_matte_material("LM_FloorTile", "#877E72", roughness=0.88),
    ]

    # =======================================================================
    # PART 1: rumah_limasan_high (ZERO Z-Fighting butt-joints!)
    # =======================================================================
    bm = bmesh.new()

    # 1a. Stepped Concrete Plinth, Cap Ledge & 2-Tread Centered Front Stairs!
    pl_h = DECK_Z - 0.55
    kl.add_box(bm, (PLINTH_HX * 2.0, PLINTH_Y1 - PORCH_Y0, pl_h),
               (0.0, (PORCH_Y0 + PLINTH_Y1) * 0.5, pl_h * 0.5), mat_index=MAT_CONC)
    # Slightly overhanging upper plinth coping slab (Z = pl_h .. DECK_Z)
    kl.add_box(bm, (PLINTH_HX * 2.0 + 0.50, (PLINTH_Y1 - PORCH_Y0) + 0.50, 0.55),
               (0.0, (PORCH_Y0 + PLINTH_Y1) * 0.5, pl_h + 0.275), mat_index=MAT_CONC)
    # 2-Tread Concrete Front Stairs centered outside front porch (starts cleanly at PORCH_Y0 - 0.25!)
    step_w = 10.60
    kl.add_box(bm, (step_w, 1.80, DECK_Z * 0.68), (0.0, PORCH_Y0 - 1.15, DECK_Z * 0.34), mat_index=MAT_CONC)
    kl.add_box(bm, (step_w, 1.80, DECK_Z * 0.34), (0.0, PORCH_Y0 - 2.95, DECK_Z * 0.17), mat_index=MAT_CONC)

    # Clean interior floor pad + flush doorway threshold sill under double door (0.00 door bottom gap!)
    FLOOR_Z = DECK_Z + 0.08
    kl.add_box(bm, ((BODY_HX - WALL_T - 0.20) * 2.0, (BODY_Y1 - BODY_Y0) - WALL_T * 2.0 - 0.30, 0.08),
               (0.0, BODY_CY, DECK_Z + 0.04), mat_index=MAT_IN_FLOOR)
    kl.add_box(bm, (DOOR_W - FRM_T * 2.0, WALL_T + 0.08, 0.08),
               (0.0, BODY_Y0 + WALL_T * 0.5, DECK_Z + 0.04), mat_index=MAT_IN_FLOOR)

    # 1b. 4 Trapezoidal Concrete Umpaks + 4 Front Veranda Timber Posts + Tie Beam + Knee Braces!
    p_y = PORCH_Y0 + 0.85
    p_top_z = EAVE_FRONT_Z + 0.05  # Meets underside of porch header beam directly under rafters
    for px in POST_XS:
        # Lower & upper concrete umpak footing blocks
        kl.add_box(bm, (1.50, 1.50, 0.50), (px, p_y, DECK_Z + 0.25), mat_index=MAT_CONC)
        kl.add_box(bm, (1.16, 1.16, 0.72), (px, p_y, DECK_Z + 0.50 + 0.36), mat_index=MAT_CONC)
        # Main square timber column shaft cleanly above umpak
        col_z0 = DECK_Z + 1.22
        kl.add_box(bm, (0.76, 0.76, p_top_z - col_z0), (px, p_y, (col_z0 + p_top_z) * 0.5), mat_index=MAT_WOOD)
    # Front veranda header tie beam ON TOP of the 4 columns (cleanly under veranda rafters!)
    kl.add_box(bm, (BODY_HX * 2.0 + 0.60, 0.76, 0.64), (0.0, p_y, p_top_z + 0.32), mat_index=MAT_WOOD)
    # Side porch diagonal corner knee braces anchoring neatly onto the overhanging corner rafters!
    z_brace_top = EAVE_FRONT_Z + ((p_y + 2.60) - EAVE_FRONT_Y) * ((EAVE_SIDE_Z - EAVE_FRONT_Z) / (SKIRT_MAIN_Y0 - EAVE_FRONT_Y)) - 0.42
    for sx in (-BODY_HX + 0.65, +BODY_HX - 0.65):
        kl.add_beam(bm, (sx, p_y + 0.15, p_top_z - 2.30), (sx, p_y + 2.60, z_brace_top), 0.34, 0.34, mat_index=MAT_WOOD)

    # 1c. Corner & Bay Walnut Timber Wall Posts + Cream Plaster Walls WITH TRUE CUTOUTS!
    w_post_z0 = DECK_Z - 0.02
    w_post_h = WALL_TOP_Z - w_post_z0
    # 4 corner posts + center front/back/side mullions (step proudly past WALL_T -> 0 Z-fight!)
    for px in (-BODY_HX + 0.45, +BODY_HX - 0.45):
        for py in (BODY_Y0 + 0.45, BODY_Y1 - 0.45):
            kl.add_box(bm, (1.02, 1.02, w_post_h), (px, py, w_post_z0 + w_post_h * 0.5), mat_index=MAT_WOOD)
    for px in (-7.20, +7.20):
        kl.add_box(bm, (0.86, WALL_T + 0.20, w_post_h), (px, BODY_Y0 + WALL_T * 0.5, w_post_z0 + w_post_h * 0.5), mat_index=MAT_WOOD)
    kl.add_box(bm, (0.86, WALL_T + 0.20, w_post_h), (0.0, BODY_Y1 - WALL_T * 0.5, w_post_z0 + w_post_h * 0.5), mat_index=MAT_WOOD)
    for sx in (-BODY_HX + WALL_T * 0.5, +BODY_HX - WALL_T * 0.5):
        kl.add_box(bm, (WALL_T + 0.20, 0.86, w_post_h), (sx, BODY_CY, w_post_z0 + w_post_h * 0.5), mat_index=MAT_WOOD)

    # Plaster walls divided cleanly strictly BETWEEN posts!
    w_z0 = DECK_Z - 0.03
    # Front Wall (-Y): Left window bay, Center Double Door bay, Right window bay
    add_wall_with_cutouts(bm, "X", BODY_Y0 + WALL_T * 0.5, -BODY_HX + 0.96, -7.63, w_z0, WALL_TOP_Z, WALL_T,
                          [(-13.8 - WIN_W * 0.5, -13.8 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_WALL)
    add_wall_with_cutouts(bm, "X", BODY_Y0 + WALL_T * 0.5, -6.77, +6.77, w_z0, WALL_TOP_Z, WALL_T,
                          [(-DOOR_W * 0.5, +DOOR_W * 0.5, w_z0, TRANSOM_Z1)], MAT_WALL)
    add_wall_with_cutouts(bm, "X", BODY_Y0 + WALL_T * 0.5, +7.63, BODY_HX - 0.96, w_z0, WALL_TOP_Z, WALL_T,
                          [(+13.8 - WIN_W * 0.5, +13.8 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_WALL)

    # Back Wall (+Y): Left & Right bays w/ 1 window cutout each
    add_wall_with_cutouts(bm, "X", BODY_Y1 - WALL_T * 0.5, -BODY_HX + 0.96, -0.43, w_z0, WALL_TOP_Z, WALL_T,
                          [(-10.6 - WIN_W * 0.5, -10.6 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_WALL)
    add_wall_with_cutouts(bm, "X", BODY_Y1 - WALL_T * 0.5, +0.43, BODY_HX - 0.96, w_z0, WALL_TOP_Z, WALL_T,
                          [(+10.6 - WIN_W * 0.5, +10.6 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_WALL)

    # Left (-X) & Right (+X) Side Walls: 2 bays each (Y = +0.5 and Y = +11.1) matching Side elevation!
    side_y1 = (BODY_Y0 + 0.96 + BODY_CY - 0.43) * 0.5   # ~ +0.46
    side_y2 = (BODY_CY + 0.43 + BODY_Y1 - 0.96) * 0.5   # ~ +11.14
    for sx in (-BODY_HX + WALL_T * 0.5, +BODY_HX - WALL_T * 0.5):
        add_wall_with_cutouts(bm, "Y", sx, BODY_Y0 + 0.96, BODY_CY - 0.43, w_z0, WALL_TOP_Z, WALL_T,
                              [(side_y1 - WIN_W * 0.5, side_y1 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_WALL)
        add_wall_with_cutouts(bm, "Y", sx, BODY_CY + 0.43, BODY_Y1 - 0.96, w_z0, WALL_TOP_Z, WALL_T,
                              [(side_y2 - WIN_W * 0.5, side_y2 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_WALL)

    # Eave support knee brackets along side/back corners (matching SIDE view ref!)
    for sx in (-BODY_HX + 0.45, +BODY_HX - 0.45):
        for sy, dy in ((BODY_Y0 + 0.45, -1.0), (BODY_CY, 0.0), (BODY_Y1 - 0.45, +1.0)):
            if dy != 0.0:
                kl.add_beam(bm, (sx, sy, WALL_TOP_Z - 2.2), (sx, sy + dy * 2.5, WALL_TOP_Z - 0.35), 0.32, 0.34, mat_index=MAT_WOOD)
        kl.add_beam(bm, (sx, BODY_CY, WALL_TOP_Z - 2.1), (sx + (1.8 if sx > 0 else -1.8), BODY_CY, WALL_TOP_Z - 0.25), 0.32, 0.34, mat_index=MAT_WOOD)

    # Exposed front veranda sloped rafters (cleanly below roof underside from front wall to veranda header!)
    for rx in (-21.0, -14.0, -7.2, 0.0, +7.2, +14.0, +21.0):
        kl.add_beam(bm, (rx, SKIRT_MAIN_Y0 - 0.10, EAVE_SIDE_Z - 0.58), (rx, EAVE_FRONT_Y + 0.25, EAVE_FRONT_Z - 0.56), 0.30, 0.30, mat_index=MAT_WOOD)

    # 1d. Authentic Level-Side Penanggap + Projecting Front Emperan Veranda + Steep Brunjung Crown!
    # 1d-1: Level 4-sided Penanggap Hip Skirt (CONSTANT horizontal EAVE_SIDE_Z = 18.40 around sides & back!)
    add_limasan_frustum_ring(bm, (-EAVE_HX + 0.20, EAVE_HX - 0.20, SKIRT_MAIN_Y0 + 0.10, EAVE_BACK_Y - 0.16),
                             (EAVE_SIDE_Z - 0.48, EAVE_SIDE_Z - 0.48),
                             (-KNEE_HX, KNEE_HX, KNEE_Y0, KNEE_Y1), (KNEE_Z - 0.48, KNEE_Z - 0.48), 0.14, MAT_WOOD)
    n_sk = 5
    for c in range(n_sk):
        t0, t1 = c / n_sk, (c + 1.0) / n_sk
        ox0 = EAVE_HX + (KNEE_HX - EAVE_HX) * t0 - (c % 2) * 0.025
        oy0_f = SKIRT_MAIN_Y0 + (KNEE_Y0 - SKIRT_MAIN_Y0) * t0
        oy0_b = EAVE_BACK_Y + (KNEE_Y1 - EAVE_BACK_Y) * t0
        z0 = EAVE_SIDE_Z + (KNEE_Z - EAVE_SIDE_Z) * t0 + 0.08
        ox1 = EAVE_HX + (KNEE_HX - EAVE_HX) * t1 - (c % 2) * 0.025
        oy1_f = SKIRT_MAIN_Y0 + (KNEE_Y0 - SKIRT_MAIN_Y0) * t1
        oy1_b = EAVE_BACK_Y + (KNEE_Y1 - EAVE_BACK_Y) * t1
        z1 = EAVE_SIDE_Z + (KNEE_Z - EAVE_SIDE_Z) * t1 - 0.02
        add_limasan_frustum_ring(bm, (-ox0, ox0, oy0_f, oy0_b), (z0, z0),
                                 (-ox1, ox1, oy1_f, oy1_b), (z1, z1), 0.20, MAT_TILE)

    # 1d-2: Front Emperan Veranda Slope continuing forward cleanly from (SKIRT_MAIN_Y0, EAVE_SIDE_Z) to (EAVE_FRONT_Y, EAVE_FRONT_Z)!
    add_trapezoid_roof_strip(bm, -EAVE_HX + 0.25, EAVE_HX - 0.25, EAVE_FRONT_Y + 0.20, EAVE_FRONT_Z - 0.38,
                             -EAVE_HX + 0.25, EAVE_HX - 0.25, SKIRT_MAIN_Y0 + 0.15, EAVE_SIDE_Z - 0.38, 0.14, MAT_WOOD)
    n_ver = 4
    for c in range(n_ver):
        t0, t1 = c / n_ver, (c + 1.0) / n_ver
        yt = SKIRT_MAIN_Y0 + (EAVE_FRONT_Y - SKIRT_MAIN_Y0) * t0
        yb = SKIRT_MAIN_Y0 + (EAVE_FRONT_Y - SKIRT_MAIN_Y0) * t1
        zt = EAVE_SIDE_Z + (EAVE_FRONT_Z - EAVE_SIDE_Z) * t0 + 0.02
        zb = EAVE_SIDE_Z + (EAVE_FRONT_Z - EAVE_SIDE_Z) * t1 + 0.12
        dx_m = (c % 2) * 0.025
        add_trapezoid_roof_strip(bm, -EAVE_HX + dx_m, EAVE_HX - dx_m, yb, zb,
                                 -EAVE_HX + dx_m, EAVE_HX - dx_m, yt, zt, 0.20, MAT_TILE)

    # 1d-3: Steep Upper Brunjung Truncated-Hip Crown (6 stepped clay tile courses up to Y_APEX ridge!)
    r_y0, r_y1 = Y_APEX - 0.32, Y_APEX + 0.32
    add_limasan_frustum_ring(bm, (-KNEE_HX + 0.16, KNEE_HX - 0.16, KNEE_Y0 + 0.16, KNEE_Y1 - 0.16),
                             (KNEE_Z - 0.36, KNEE_Z - 0.36),
                             (-RIDGE_HX, RIDGE_HX, r_y0, r_y1), (RIDGE_Z - 0.36, RIDGE_Z - 0.36), 0.14, MAT_WOOD)
    n_up = 6
    for c in range(n_up):
        t0, t1 = c / n_up, (c + 1.0) / n_up
        ix0 = KNEE_HX + (RIDGE_HX - KNEE_HX) * t0 - ((c + 1) % 2) * 0.025
        iy0_f = KNEE_Y0 + (r_y0 - KNEE_Y0) * t0
        iy0_b = KNEE_Y1 + (r_y1 - KNEE_Y1) * t0
        z0 = KNEE_Z + (RIDGE_Z - KNEE_Z) * t0 + 0.10
        ix1 = KNEE_HX + (RIDGE_HX - KNEE_HX) * t1 - ((c + 1) % 2) * 0.025
        iy1_f = KNEE_Y0 + (r_y0 - KNEE_Y0) * t1
        iy1_b = KNEE_Y1 + (r_y1 - KNEE_Y1) * t1
        z1 = KNEE_Z + (RIDGE_Z - KNEE_Z) * t1 - 0.05
        add_limasan_frustum_ring(bm, (-ix0, ix0, iy0_f, iy0_b), (z0, z0),
                                 (-ix1, ix1, iy1_f, iy1_b), (z1, z1), 0.22, MAT_TILE)

    # Crisp terracotta hip ridge caps (jurai) strictly hugging the 2-pitch bends + horizontal nok ridge at Y_APEX!
    for sx in (-1, 1):
        kl.add_beam(bm, (sx * RIDGE_HX, Y_APEX, RIDGE_Z + 0.38), (sx * KNEE_HX, KNEE_Y0, KNEE_Z + 0.42), 0.60, 0.32, mat_index=MAT_CAP)
        kl.add_beam(bm, (sx * RIDGE_HX, Y_APEX, RIDGE_Z + 0.38), (sx * KNEE_HX, KNEE_Y1, KNEE_Z + 0.42), 0.60, 0.32, mat_index=MAT_CAP)
        kl.add_beam(bm, (sx * (KNEE_HX + 0.15), KNEE_Y0 - 0.15, KNEE_Z + 0.34), (sx * EAVE_HX, SKIRT_MAIN_Y0, EAVE_SIDE_Z + 0.42), 0.58, 0.32, mat_index=MAT_CAP)
        kl.add_beam(bm, (sx * (KNEE_HX + 0.15), KNEE_Y1 + 0.15, KNEE_Z + 0.34), (sx * EAVE_HX, EAVE_BACK_Y, EAVE_SIDE_Z + 0.42), 0.58, 0.32, mat_index=MAT_CAP)
    kl.add_cyl(bm, 0.54, RIDGE_HX * 2.0 + 0.30, (0.0, Y_APEX, RIDGE_Z + 0.44),
               segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=MAT_CAP)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_shell = bpy.data.meshes.new("rumah_limasan_high")
    bm.to_mesh(m_shell); bm.free()
    shell_obj = bpy.data.objects.new("rumah_limasan_high", m_shell)
    bpy.context.collection.objects.link(shell_obj)
    for ms in mats_shell: shell_obj.data.materials.append(ms)
    kl.select_only(shell_obj)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(40.0), island_margin=0.005); bpy.ops.object.mode_set(mode="OBJECT")

    # =======================================================================
    # PART 2-3: limasan_door_L & limasan_door_R (0.00 Closed Seam & ZERO Slit!)
    # =======================================================================
    mat_door = make_walnut_wood_mat("LM_DoorWood", "#5C4029", "#47301D", "#301F12")
    mat_knob = kl.make_matte_material("LM_BrassKnob", "#B69B5C", roughness=0.45)

    def make_double_leaf(name, dir_sign, astragal=False):
        bmd = bmesh.new()
        w_cl = (DOOR_W - FRM_T * 2.0) * 0.5   # Exact 2.40 per leaf -> 0.00 gap closed!
        dh = DOOR_H - FRM_T - 0.08
        dt = 0.24
        st = 0.36
        iw = w_cl - st * 2.0
        mc = dir_sign * w_cl * 0.5
        kl.add_box(bmd, (st, dt, dh), (dir_sign * st * 0.5, 0.0, dh * 0.5), mat_index=0)
        kl.add_box(bmd, (st, dt, dh), (dir_sign * (w_cl - st * 0.5), 0.0, dh * 0.5), mat_index=0)
        for rz, rh in ((0.30, 0.60), (3.45, 0.44), (dh - 0.28, 0.56)):
            kl.add_box(bmd, (iw, dt * 0.92, rh), (mc, 0.0, rz), mat_index=0)
        # Flush infill panels (0.60..3.23 & 3.67..dh-0.56 -> ZERO horizontal slit gap!)
        kl.add_box(bmd, (iw, dt * 0.50, 2.63), (mc, 0.0, 1.915), mat_index=0)
        kl.add_box(bmd, (iw, dt * 0.50, dh - 4.23), (mc, 0.0, 3.67 + (dh - 4.23) * 0.5), mat_index=0)
        if astragal:
            kl.add_box(bmd, (0.16, 0.06, dh - 0.04), (dir_sign * w_cl, -(dt * 0.5 + 0.04), dh * 0.5), mat_index=0)
        hx = dir_sign * (w_cl - 0.32)
        for sy in (-1, 1):
            kl.add_cyl(bmd, 0.13, 0.14, (hx, sy * (dt * 0.5 + 0.08), 3.65), segs=7, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=1)
        bmesh.ops.recalc_face_normals(bmd, faces=bmd.faces)
        md = bpy.data.meshes.new(name); bmd.to_mesh(md); bmd.free()
        od = bpy.data.objects.new(name, md); bpy.context.collection.objects.link(od)
        od.data.materials.append(mat_door); od.data.materials.append(mat_knob)
        return od

    door_l = make_double_leaf("limasan_door_L", +1.0, astragal=True)
    door_l.location = ((-DOOR_W * 0.5 + FRM_T) * STUD, (BODY_Y0 + WALL_T * 0.5) * STUD, FLOOR_Z * STUD)
    door_l.rotation_euler = (0.0, 0.0, math.radians(66.0))

    door_r = make_double_leaf("limasan_door_R", -1.0, astragal=False)
    door_r.location = ((+DOOR_W * 0.5 - FRM_T) * STUD, (BODY_Y0 + WALL_T * 0.5) * STUD, FLOOR_Z * STUD)
    door_r.rotation_euler = (0.0, 0.0, math.radians(-58.0))

    # =======================================================================
    # PART 4: limasan_windows — Door Frame + 8 Twin-Bay Louvered Windows
    # =======================================================================
    bmw = bmesh.new()
    # Front double door jambs + 3-slat jalusi transom
    kl.add_box(bmw, (FRM_T, WALL_T + 0.20, TRANSOM_Z1 - (DECK_Z - 0.02)), (-DOOR_W * 0.5 + FRM_T * 0.5, BODY_Y0 + WALL_T * 0.5, (DECK_Z - 0.02 + TRANSOM_Z1) * 0.5), mat_index=0)
    kl.add_box(bmw, (FRM_T, WALL_T + 0.20, TRANSOM_Z1 - (DECK_Z - 0.02)), (+DOOR_W * 0.5 - FRM_T * 0.5, BODY_Y0 + WALL_T * 0.5, (DECK_Z - 0.02 + TRANSOM_Z1) * 0.5), mat_index=0)
    d_in = DOOR_W - FRM_T * 2.0
    for rz in (DECK_Z + DOOR_H - FRM_T * 0.5, TRANSOM_Z1 - FRM_T * 0.5):
        kl.add_box(bmw, (d_in, WALL_T + 0.12, FRM_T), (0.0, BODY_Y0 + WALL_T * 0.5, rz), mat_index=0)
    for b in range(3):
        kl.add_box(bmw, (d_in - 0.08, 0.36, 0.08), (0.0, BODY_Y0 + WALL_T * 0.5, DECK_Z + DOOR_H + 0.38 + b * 0.42), rot_euler=(-0.35, 0, 0), mat_index=0)

    def add_twin_louver_window(axis, pos, uc):
        st_thk = WALL_T + 0.20
        rl_thk = WALL_T + 0.12
        ft = 0.20
        vh = WIN_Z1 - WIN_Z0
        zc = (WIN_Z0 + WIN_Z1) * 0.5
        rail_w = WIN_W - ft * 2.0
        sh_top = WIN_Z1 - 1.55
        bay_w = (rail_w - ft) * 0.5
        if axis == "X":
            kl.add_box(bmw, (ft, st_thk, vh), (uc - WIN_W * 0.5 + ft * 0.5, pos, zc), mat_index=0)
            kl.add_box(bmw, (ft, st_thk, vh), (uc + WIN_W * 0.5 - ft * 0.5, pos, zc), mat_index=0)
            kl.add_box(bmw, (ft, st_thk * 0.94, sh_top - ft * 0.5 - (WIN_Z0 + ft)), (uc, pos, (WIN_Z0 + ft + sh_top - ft * 0.5) * 0.5), mat_index=0)
            for rz in (WIN_Z0 + ft * 0.5, sh_top, WIN_Z1 - ft * 0.5):
                kl.add_box(bmw, (rail_w, rl_thk, ft), (uc, pos, rz), mat_index=0)
            for b in range(2):
                kl.add_box(bmw, (rail_w - 0.08, 0.36, 0.08), (uc, pos, sh_top + 0.44 + b * 0.48), rot_euler=(-0.35, 0, 0), mat_index=0)
            # Lower double louvered sash slats (6 denser walnut blades w/ clear peek slots!)
            for bx in (uc - bay_w * 0.5 - ft * 0.5, uc + bay_w * 0.5 + ft * 0.5):
                for b in range(6):
                    kl.add_box(bmw, (bay_w - 0.08, 0.28, 0.11), (bx, pos, WIN_Z0 + 0.72 + b * 0.78), rot_euler=(-0.38, 0, 0), mat_index=0)
        else:
            kl.add_box(bmw, (st_thk, ft, vh), (pos, uc - WIN_W * 0.5 + ft * 0.5, zc), mat_index=0)
            kl.add_box(bmw, (st_thk, ft, vh), (pos, uc + WIN_W * 0.5 - ft * 0.5, zc), mat_index=0)
            kl.add_box(bmw, (st_thk * 0.94, ft, sh_top - ft * 0.5 - (WIN_Z0 + ft)), (pos, uc, (WIN_Z0 + ft + sh_top - ft * 0.5) * 0.5), mat_index=0)
            for rz in (WIN_Z0 + ft * 0.5, sh_top, WIN_Z1 - ft * 0.5):
                kl.add_box(bmw, (rl_thk, rail_w, ft), (pos, uc, rz), mat_index=0)
            for b in range(2):
                kl.add_box(bmw, (0.36, rail_w - 0.08, 0.08), (pos, uc, sh_top + 0.44 + b * 0.48), rot_euler=(0, 0.35, 0), mat_index=0)
            for by in (uc - bay_w * 0.5 - ft * 0.5, uc + bay_w * 0.5 + ft * 0.5):
                for b in range(6):
                    kl.add_box(bmw, (0.28, bay_w - 0.08, 0.11), (pos, by, WIN_Z0 + 0.72 + b * 0.78), rot_euler=(0, 0.38, 0), mat_index=0)

    for bx in (-13.8, +13.8): add_twin_louver_window("X", BODY_Y0 + WALL_T * 0.5, bx)
    for bx in (-10.6, +10.6): add_twin_louver_window("X", BODY_Y1 - WALL_T * 0.5, bx)
    for sx in (-BODY_HX + WALL_T * 0.5, +BODY_HX - WALL_T * 0.5):
        for wy in (side_y1, side_y2): add_twin_louver_window("Y", sx, wy)

    bmesh.ops.recalc_face_normals(bmw, faces=bmw.faces)
    mw = bpy.data.meshes.new("limasan_windows"); bmw.to_mesh(mw); bmw.free()
    win_obj = bpy.data.objects.new("limasan_windows", mw)
    bpy.context.collection.objects.link(win_obj)
    win_obj.data.materials.append(mat_door)

    # =======================================================================
    # PART 5: limasan_props — Interior Guest Table, 2 Benches & Cabinet
    # =======================================================================
    bmp = bmesh.new()
    # Javanese living room guest table + 2 long wooden benches on right half (clear path!)
    tx, ty = +6.5, BODY_CY + 1.5
    kl.add_box(bmp, (5.2, 3.0, 0.22), (tx, ty, FLOOR_Z + 2.45), mat_index=0)
    for ly in (ty - 1.2, ty + 1.2):
        kl.add_box(bmp, (4.6, 0.24, 2.34), (tx, ly, FLOOR_Z + 1.17), mat_index=0)
    for by in (ty - 3.2, ty + 3.2):
        kl.add_box(bmp, (5.4, 1.5, 0.18), (tx, by, FLOOR_Z + 1.55), mat_index=0)
        for lx in (tx - 2.3, tx + 2.3):
            kl.add_box(bmp, (0.22, 1.3, 1.46), (lx, by, FLOOR_Z + 0.73), mat_index=0)
    # Tall antique teak cabinet (lemari jati) tucked along back-left wall!
    kl.add_box(bmp, (6.2, 2.2, 7.6), (-12.5, BODY_Y1 - 2.4, FLOOR_Z + 3.80), mat_index=0)

    bmesh.ops.recalc_face_normals(bmp, faces=bmp.faces)
    mp_mesh = bpy.data.meshes.new("limasan_props"); bmp.to_mesh(mp_mesh); bmp.free()
    props_obj = bpy.data.objects.new("limasan_props", mp_mesh)
    bpy.context.collection.objects.link(props_obj)
    props_obj.data.materials.append(mat_door)

    # =======================================================================
    # PART 6: limasan_glass — Clear Glass Panes Inside All 8 Window Cutouts
    # =======================================================================
    glass_mat = bpy.data.materials.new("LM_WindowGlass"); glass_mat.use_nodes = True
    gb = glass_mat.node_tree.nodes.get("Principled BSDF")
    gb.inputs["Base Color"].default_value = kl.hex_to_linear("#CFD8D6")
    gb.inputs["Roughness"].default_value = 0.06; gb.inputs["Metallic"].default_value = 0.0; gb.inputs["Alpha"].default_value = 0.09
    if "Transmission Weight" in gb.inputs: gb.inputs["Transmission Weight"].default_value = 0.0
    if hasattr(glass_mat, "surface_render_method"): glass_mat.surface_render_method = "BLENDED"
    glass_mat.use_backface_culling = False

    bmg = bmesh.new()
    gh_cl = (WIN_Z1 - 1.70) - (WIN_Z0 + 0.24)
    gzc_cl = (WIN_Z0 + 0.24 + WIN_Z1 - 1.70) * 0.5
    for bx in (-13.8, +13.8): kl.add_box(bmg, (WIN_W - 0.56, 0.04, gh_cl), (bx, BODY_Y0 + WALL_T * 0.5, gzc_cl), mat_index=0)
    for bx in (-10.6, +10.6): kl.add_box(bmg, (WIN_W - 0.56, 0.04, gh_cl), (bx, BODY_Y1 - WALL_T * 0.5, gzc_cl), mat_index=0)
    for sx in (-BODY_HX + WALL_T * 0.5, +BODY_HX - WALL_T * 0.5):
        for wy in (side_y1, side_y2): kl.add_box(bmg, (0.04, WIN_W - 0.56, gh_cl), (sx, wy, gzc_cl), mat_index=0)
    glass_obj = kl.finalize_mesh("limasan_glass", bmg, [glass_mat], island_margin=0.02)

    # -----------------------------------------------------------------------
    # Validation, ZERO Z-Fighting Audit & R15 Enterability
    # -----------------------------------------------------------------------
    parts_bake = [door_l, door_r, win_obj, props_obj]
    all_objs = [shell_obj] + parts_bake + [glass_obj]

    bpy.ops.object.select_all(action="DESELECT")
    for po in parts_bake: po.select_set(True)
    bpy.context.view_layer.objects.active = win_obj
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(46.0), island_margin=0.008); bpy.ops.object.mode_set(mode="OBJECT")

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

    run_zfight_audit("OPEN_DOORS")
    _saved = (tuple(door_l.rotation_euler), tuple(door_r.rotation_euler))
    door_l.rotation_euler = (0.0, 0.0, 0.0)
    door_r.rotation_euler = (0.0, 0.0, 0.0)
    run_zfight_audit("CLOSED_DOORS")
    door_l.rotation_euler, door_r.rotation_euler = _saved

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
        f"R15 ENTERABILITY: doubleDoor={DOOR_W-FRM_T*2:.2f}W x {DOOR_H-FRM_T-0.08:.2f}H | porchDepth={BODY_Y0-PORCH_Y0:.2f} | "
        f"hallFloor={(BODY_HX-WALL_T)*2:.1f}W x {BODY_Y1-BODY_Y0-WALL_T*2:.1f}D studs"
    )

    kl.ensure_dir(TEX_DIR)
    tex_shell = bake_objects_to_pbr([shell_obj], "limasan_shell", tex_size=1024)
    door_l.rotation_euler = (0.0, 0.0, 0.0); door_r.rotation_euler = (0.0, 0.0, 0.0)
    tex_parts = bake_objects_to_pbr(parts_bake, "limasan_parts", tex_size=1024)
    door_l.rotation_euler, door_r.rotation_euler = _saved

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"; sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "rumah_limasan_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs: o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False)

    kl.write_meta(
        {
            "asset": "rumah_limasan",
            "version": 1,
            "reference": "docs/concept/ref_3d_rumah_limasan.jpg",
            "totalTriangles": total_tris,
            "budgetMaxTris": 4500,
            "dimensionsStuds": meta_main["dimensionsStuds"],
            "separateParts": [o.name for o in all_objs],
            "glb": glb_path,
            "shellTextures": tex_shell,
            "partsTextures": tex_parts,
        },
        os.path.join(MESH_DIR, "rumah_limasan_high.meta.json"),
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_rumah_limasan()
