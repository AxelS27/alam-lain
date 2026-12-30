"""Desa Wening — 14. Gubuk Sawah (Rustic Rice-Field Stilt Hut).

Reference: docs/concept/ref_3d_gubuk_jembatan.jpg (Top Row: Front + Side orthographic)
- Footprint: ~18W x 18D studs (roof eave 22.0W x 20.8D, ridge height 16.2 studs)
- 4 mossy stone footings ('umpak') + 4 weathered timber/bamboo corner stilts
- Raised deck at Z=3.20 studs with 3 wide front wooden steps (sloped stringers, <= 0.80 rise/step)
- Asymmetric rustic walls: back-left vertical timber plank wall + half-height woven bamboo
  'gedek' panels on back-right & left/right sides, open upper rice-field views
- Exposed A-frame roof trusses (king-post + collar tie) + mixed weathered nipah thatch &
  patchy mossy terracotta tile gable roof

Budget: <= 2,500 tris combined (Compact Prop / Building tier, docs/budgets.md)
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

HX = 8.80                  # 17.6W post span (~18x18 grid!)
HY = 8.40                  # 16.8D post span
DECK_Z = 3.20
EAVE_Z = 10.40
RIDGE_Z = 16.00
ROOF_HX = 11.10            # 22.2W eave span
ROOF_HY = 10.60            # 21.2D eave span
ROOF_EAVE_Z = 9.45


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]; cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos); el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.45, ao_strength=0.45):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = ao_dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [(0.0, (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength, 1.0)), (0.85, (1.0, 1.0, 1.0, 1.0))])
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
    nt.links.new(color_socket, mix.inputs[6]); nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    return mix.outputs[2]


def make_moss_stone_mat(name: str):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 2.8; ns.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.24, kl.hex_to_linear("#5B5D53")), (0.54, kl.hex_to_linear("#7C7D70")), (0.84, kl.hex_to_linear("#929384"))])
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])
    # Moss tint on upper/damp corners
    rm = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(rm.color_ramp, [(0.45, (0, 0, 0, 1)), (0.66, (0.88, 0.88, 0.88, 1))])
    nt.links.new(ns.outputs["Fac"], rm.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm.outputs["Color"], mx.inputs["Factor"]); nt.links.new(rc.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear("#4E5B31")
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.45; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(ns.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.35, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_aged_wood_mat(name: str, hi="#6B5845", mid="#4F4032", lo="#362B21", scale_vec=(1.8, 1.8, 10.0)):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale_vec
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ng = nt.nodes.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 2.4; ng.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], ng.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.20, kl.hex_to_linear(lo)), (0.55, kl.hex_to_linear(mid)), (0.86, kl.hex_to_linear(hi))])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])
    # Subtle moss near bottom Z < 1.5 studs
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    z_mr = nt.nodes.new("ShaderNodeMapRange"); z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = 0.0; z_mr.inputs["From Max"].default_value = 1.8 * STUD
    z_mr.inputs["To Min"].default_value = 0.72; z_mr.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(z_mr.outputs["Result"], mx.inputs["Factor"]); nt.links.new(rc.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear("#4B5530")
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.38; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(ng.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.90
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.40, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_woven_gedek_mat(name: str):
    """Woven bamboo 'gedek' diamond/checker weave matching ref side/back panels."""
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_u = nt.nodes.new("ShaderNodeMath"); add_u.operation = "ADD"; nt.links.new(sep.outputs["X"], add_u.inputs[0]); nt.links.new(sep.outputs["Y"], add_u.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(add_u.outputs["Value"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    chk = nt.nodes.new("ShaderNodeTexChecker"); chk.inputs["Scale"].default_value = 14.0
    chk.inputs["Color1"].default_value = kl.hex_to_linear("#786A4F"); chk.inputs["Color2"].default_value = kl.hex_to_linear("#574C38")
    nt.links.new(comb.outputs["Vector"], chk.inputs["Vector"])
    ng = nt.nodes.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 3.2; ng.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ng.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 0.35
    nt.links.new(chk.outputs["Color"], mx.inputs[6]); nt.links.new(ng.outputs["Color"], mx.inputs[7])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.50; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(chk.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.91
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.35, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_thatch_roof_mat(name: str):
    """Cohesive weathered nipah/jerami thatch across the whole roof w/ subtle damp moss patches."""
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Dense vertical straw / palm-frond fiber streaks along roof slope (Y)
    mp_t = nt.nodes.new("ShaderNodeMapping"); mp_t.inputs["Scale"].default_value = (16.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Object"], mp_t.inputs["Vector"])
    n_th = nt.nodes.new("ShaderNodeTexNoise"); n_th.inputs["Scale"].default_value = 3.8; n_th.inputs["Detail"].default_value = 9.0
    nt.links.new(mp_t.outputs["Vector"], n_th.inputs["Vector"])
    r_th = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(r_th.color_ramp, [(0.22, kl.hex_to_linear("#352C21")), (0.54, kl.hex_to_linear("#524535")), (0.86, kl.hex_to_linear("#6F5E48"))])
    nt.links.new(n_th.outputs["Fac"], r_th.inputs["Fac"])

    # Subtle weathered moss patches near eaves & shaded spots
    n_m = nt.nodes.new("ShaderNodeTexNoise"); n_m.inputs["Scale"].default_value = 1.4; n_m.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_m.inputs["Vector"])
    rm_m = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(rm_m.color_ramp, [(0.56, (0, 0, 0, 1)), (0.72, (0.65, 0.65, 0.65, 1))])
    nt.links.new(n_m.outputs["Fac"], rm_m.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_m.outputs["Color"], mx.inputs["Factor"]); nt.links.new(r_th.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear("#434C2B")

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.55; bump.inputs["Distance"].default_value = 0.025
    nt.links.new(n_th.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.93
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.42, 0.42), bsdf.inputs["Base Color"])
    return mat


def add_sloped_roof_strip(bm, x0_s, x1_s, y_top, z_top, y_bot, z_bot, thick_z, mat_index):
    if y_bot > y_top:
        y_top, z_top, y_bot, z_bot = y_bot, z_bot, y_top, z_top
    x0, x1 = x0_s * STUD, x1_s * STUD
    v = [
        bm.verts.new((x0, y_top * STUD, z_top * STUD)), bm.verts.new((x1, y_top * STUD, z_top * STUD)),
        bm.verts.new((x1, y_bot * STUD, z_bot * STUD)), bm.verts.new((x0, y_bot * STUD, z_bot * STUD)),
        bm.verts.new((x0, y_top * STUD, (z_top + thick_z) * STUD)), bm.verts.new((x1, y_top * STUD, (z_top + thick_z) * STUD)),
        bm.verts.new((x1, y_bot * STUD, (z_bot + thick_z) * STUD)), bm.verts.new((x0, y_bot * STUD, (z_bot + thick_z) * STUD)),
    ]
    faces = [
        bm.faces.new([v[3], v[2], v[1], v[0]]), bm.faces.new([v[4], v[5], v[6], v[7]]),
        bm.faces.new([v[0], v[1], v[5], v[4]]), bm.faces.new([v[2], v[3], v[7], v[6]]),
        bm.faces.new([v[3], v[0], v[4], v[7]]), bm.faces.new([v[1], v[2], v[6], v[5]]),
    ]
    for f in faces: f.material_index = mat_index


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


def build_gubuk_sawah():
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("GBK_") or mat.name.startswith("gubuk"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    MAT_STONE, MAT_WOOD, MAT_DECK, MAT_GEDEK, MAT_ROOF = 0, 1, 2, 3, 4
    mats = [
        make_moss_stone_mat("GBK_MossStone"),
        make_aged_wood_mat("GBK_AgedTimber", "#6B5845", "#4E3F31", "#352A20"),
        make_aged_wood_mat("GBK_BambooDeck", "#7D6B52", "#62523E", "#483B2C", scale_vec=(3.5, 1.4, 2.0)),
        make_woven_gedek_mat("GBK_WovenGedek"),
        make_thatch_roof_mat("GBK_ThatchRoof"),
    ]

    # =======================================================================
    # PART 1: gubuk_sawah_high — Stilts, Footings, Deck, Steps, Plank Wall & Roof
    # =======================================================================
    bm = bmesh.new()

    # 1a. 4 Mossy Stone Umpak Footings + 4 Weathered Timber Corner Stilts
    stone_h = 0.85
    for px in (-HX + 0.40, +HX - 0.40):
        for py in (-HY + 0.40, +HY - 0.40):
            kl.add_cyl(bm, 0.92, stone_h, (px, py, stone_h * 0.5), segs=7, mat_index=MAT_STONE)
            ph = EAVE_Z - stone_h
            kl.add_cyl(bm, 0.36, ph, (px, py, stone_h + ph * 0.5), segs=7, mat_index=MAT_WOOD)

    # 1b. Raised Deck Frame & Solid Walkable Bamboo-Slat Deck (DECK_Z = 3.20)
    kl.add_box(bm, (HX * 2.0 - 0.20, HY * 2.0 - 0.20, 0.36), (0.0, 0.0, DECK_Z - 0.18), mat_index=MAT_DECK)
    # Perimeter rim joists slightly beneath deck
    for ry in (-HY + 0.40, +HY - 0.40):
        kl.add_box(bm, ((HX - 0.78) * 2.0, 0.44, 0.52), (0.0, ry, DECK_Z - 0.62), mat_index=MAT_WOOD)
    for rx in (-HX + 0.40, +HX - 0.40):
        kl.add_box(bm, (0.44, (HY - 0.78) * 2.0, 0.52), (rx, 0.0, DECK_Z - 0.62), mat_index=MAT_WOOD)
    # Intermediate floor bearer joists
    for jy in (-4.0, 0.0, +4.0):
        kl.add_box(bm, ((HX - 0.65) * 2.0, 0.34, 0.38), (0.0, jy, DECK_Z - 0.55), mat_index=MAT_WOOD)

    # 1c. Front Wide Open Wooden Entry Stairs (3 treads @ 0.80 rise -> 6.4W R15 super easy!)
    st_w = 6.20
    st_y_top = -HY + 0.08
    st_y_bot = -HY - 3.60
    n_st = 3
    dz_st = DECK_Z / (n_st + 1.0)  # 0.80 studs rise per step!
    dy_st = (st_y_top - st_y_bot) / n_st
    for k in range(n_st):
        tz = (k + 1) * dz_st
        yc = st_y_bot + (k + 0.5) * dy_st
        kl.add_box(bm, (st_w - 0.56, dy_st * 0.96, 0.26), (0.0, yc, tz - 0.13), mat_index=MAT_DECK)
    # Sloped stair stringer rails flanking the 3 treads
    for sx in (-st_w * 0.5 + 0.14, +st_w * 0.5 - 0.14):
        kl.add_beam(bm, (sx, st_y_bot - 0.15, 0.18), (sx, st_y_top, DECK_Z - 0.26), 0.28, 0.42, mat_index=MAT_WOOD)

    # 1d. Back-Left Asymmetric Plank Wall (matching ref dark vertical planks on left back half!)
    kl.add_box(bm, (0.46, 0.46, EAVE_Z - DECK_Z - 0.20), (0.0, HY - 0.40, (DECK_Z + EAVE_Z - 0.20) * 0.5), mat_index=MAT_WOOD)
    kl.add_box(bm, (HX - 1.05, 0.32, EAVE_Z - DECK_Z - 0.20),
               ((-HX + 0.78 + (-0.23)) * 0.5, HY - 0.40, (DECK_Z + EAVE_Z - 0.20) * 0.5), mat_index=MAT_WOOD)

    # 1e. Top Wall Plates & Exposed A-Frame Gable Trusses (Left, Center, Right)
    for ry in (-HY + 0.40, +HY - 0.40):
        kl.add_box(bm, ((HX - 0.78) * 2.0, 0.44, 0.42), (0.0, ry, EAVE_Z - 0.21), mat_index=MAT_WOOD)
    for rx in (-HX + 0.40, +HX - 0.40):
        kl.add_box(bm, (0.44, (HY - 0.78) * 2.0, 0.42), (rx, 0.0, EAVE_Z - 0.21), mat_index=MAT_WOOD)
    for kx in (-HX + 0.40, 0.0, +HX - 0.40):
        # Collar tie + king post + rafters meeting cleanly under ridge!
        kl.add_box(bm, (0.36, 0.36, RIDGE_Z - EAVE_Z - 0.50), (kx, 0.0, (EAVE_Z + RIDGE_Z - 0.50) * 0.5), mat_index=MAT_WOOD)
        kl.add_box(bm, (0.30, 8.60, 0.30), (kx, 0.0, EAVE_Z + 1.85), mat_index=MAT_WOOD)
        kl.add_beam(bm, (kx, -HY + 0.45, EAVE_Z - 0.08), (kx, -0.22, RIDGE_Z - 0.50), 0.32, 0.28, mat_index=MAT_WOOD)
        kl.add_beam(bm, (kx, +HY - 0.45, EAVE_Z - 0.08), (kx, +0.22, RIDGE_Z - 0.50), 0.32, 0.28, mat_index=MAT_WOOD)

    # 1f. Gable Roof Backing + 4 Stepped Thatch/Tile Courses + Ridge Cap
    add_sloped_roof_strip(bm, -ROOF_HX + 0.16, +ROOF_HX - 0.16, 0.0, RIDGE_Z - 0.34, -ROOF_HY + 0.18, ROOF_EAVE_Z - 0.34, 0.12, MAT_WOOD)
    add_sloped_roof_strip(bm, -ROOF_HX + 0.16, +ROOF_HX - 0.16, 0.0, RIDGE_Z - 0.34, +ROOF_HY - 0.18, ROOF_EAVE_Z - 0.34, 0.12, MAT_WOOD)
    for ss, ye in ((-1.0, -ROOF_HY), (+1.0, +ROOF_HY)):
        for c in range(4):
            t0, t1 = c / 4.0, (c + 1.0) / 4.0
            yt = ye * t0
            yb = ye * t1
            zt = RIDGE_Z + (ROOF_EAVE_Z - RIDGE_Z) * t0 + 0.02
            zb = RIDGE_Z + (ROOF_EAVE_Z - RIDGE_Z) * t1 + 0.14
            dx_m = ((c + (1 if ss > 0 else 0)) % 2) * 0.02
            add_sloped_roof_strip(bm, -ROOF_HX + dx_m, +ROOF_HX - dx_m, yt, zt, yb, zb, 0.22, MAT_ROOF)
    kl.add_beam(bm, (-ROOF_HX - 0.10, 0.0, RIDGE_Z + 0.42), (+ROOF_HX + 0.10, 0.0, RIDGE_Z + 0.42), 0.74, 0.56, mat_index=MAT_WOOD)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_shell = bpy.data.meshes.new("gubuk_sawah_high"); bm.to_mesh(m_shell); bm.free()
    shell_obj = bpy.data.objects.new("gubuk_sawah_high", m_shell); bpy.context.collection.objects.link(shell_obj)
    for mt in mats: shell_obj.data.materials.append(mt)

    # =======================================================================
    # PART 2: gubuk_gedek_rails — Half-Height Woven Bamboo Panels & Railings
    # =======================================================================
    bmg = bmesh.new()
    rail_z = DECK_Z + 3.45
    # Back-right gedek panel (X: +0.25 .. +HX - 0.78)
    kl.add_box(bmg, (HX - 1.05, 0.22, rail_z - DECK_Z - 0.24),
               ((0.25 + HX - 0.78) * 0.5, HY - 0.40, (DECK_Z + rail_z - 0.24) * 0.5), mat_index=MAT_GEDEK)
    kl.add_box(bmg, (HX - 1.05, 0.34, 0.24), ((0.25 + HX - 0.78) * 0.5, HY - 0.40, rail_z - 0.12), mat_index=MAT_WOOD)
    # Left & Right side half-height woven bamboo gedek panels + vertical stiffener battens
    for sx in (-HX + 0.40, +HX - 0.40):
        kl.add_box(bmg, (0.22, (HY - 0.78) * 2.0, rail_z - DECK_Z - 0.24),
                   (sx, 0.0, (DECK_Z + rail_z - 0.24) * 0.5), mat_index=MAT_GEDEK)
        kl.add_box(bmg, (0.34, (HY - 0.78) * 2.0, 0.24), (sx, 0.0, rail_z - 0.12), mat_index=MAT_WOOD)
        for by in (-3.6, +3.6):
            kl.add_box(bmg, (0.28, 0.22, rail_z - DECK_Z - 0.28),
                       (sx, by, (DECK_Z + rail_z - 0.24) * 0.5), mat_index=MAT_WOOD)

    bmesh.ops.recalc_face_normals(bmg, faces=bmg.faces)
    m_gedek = bpy.data.meshes.new("gubuk_gedek_rails"); bmg.to_mesh(m_gedek); bmg.free()
    gedek_obj = bpy.data.objects.new("gubuk_gedek_rails", m_gedek); bpy.context.collection.objects.link(gedek_obj)
    for mt in mats: gedek_obj.data.materials.append(mt)

    all_objs = [shell_obj, gedek_obj]
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs: o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(42.0), island_margin=0.008); bpy.ops.object.mode_set(mode="OBJECT")

    # ZERO Z-Fighting Audit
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

    bpy.context.view_layer.update()
    faces = []
    for o in all_objs:
        bc_z = bmesh.new(); bc_z.from_mesh(o.data); bc_z.transform(o.matrix_world); bc_z.normal_update()
        for f in bc_z.faces:
            pts = [v.co.copy() for v in f.verts]; n = f.normal.normalized(); c = f.calc_center_median()
            faces.append((o.name, pts, n, c,
                          Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
                          Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))))
        bc_z.free()
    same_hits = 0
    for i in range(len(faces)):
        o1, pts1, n1, c1, bmin1, bmax1 = faces[i]
        ref = Vector((1, 0, 0)) if abs(n1.x) < 0.8 else Vector((0, 1, 0))
        u = n1.cross(ref).normalized(); v = n1.cross(u).normalized()
        p2_1 = [((p - c1).dot(u), (p - c1).dot(v)) for p in pts1]
        if sum(p2_1[k][0] * p2_1[(k + 1) % len(p2_1)][1] - p2_1[(k + 1) % len(p2_1)][0] * p2_1[k][1] for k in range(len(p2_1))) < 0:
            p2_1 = list(reversed(p2_1))
        for j in range(i + 1, len(faces)):
            o2, pts2, n2, c2, bmin2, bmax2 = faces[j]
            if n1.dot(n2) < 0.995 or abs((c2 - c1).dot(n1)) > 0.005 or abs((c1 - c2).dot(n2)) > 0.005: continue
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
                print(f"Z-FIGHT: {o1} vs {o2} c1={tuple(round(x/STUD,2) for x in c1)} c2={tuple(round(x/STUD,2) for x in c2)}")
    print(f"Z-FIGHT AUDIT [GUBUK_SAWAH]: real_same_facing_polygon_overlaps = {same_hits}")
    assert same_hits == 0, f"Found {same_hits} coplanar overlaps!"

    total_tris = 0
    for o in all_objs:
        bc = bmesh.new(); bc.from_mesh(o.data)
        t = sum(len(f.verts) - 2 for f in bc.faces)
        nm = len([e for e in bc.edges if not e.is_manifold])
        isl, inv = kl._count_inverted_islands(bc); bc.free()
        assert nm == 0 and inv == 0, f"[{o.name}] nm={nm} inv={inv}"
        total_tris += t
        print(f"VALIDATION PART {o.name:20s}: tris={t:4d}, islands={isl:3d}, inv={inv}, nm={nm}")
    assert total_tris <= 2500, f"Combined tris {total_tris} > 2500!"
    print(f"TOTAL COMBINED TRIS: {total_tris} / 2500 budget ({len(all_objs)} separate parts)")

    kl.ensure_dir(TEX_DIR)
    bake_objects_to_pbr(all_objs, "gubuk_sawah", tex_size=1024)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"; sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "gubuk_sawah_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs: o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")
    print(f"\nDONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_gubuk_sawah()
