"""Desa Jagad Liya (1996) — Monolithic Dam Abutments & Security Gate (abutment_bendungan_1978).

Exact Studio Coordinate Space:
- Blender (0, 0, 0) maps to Studio (1918.0, 0.0, -196.85) — centered on PintuAirTua_Model upper catwalk.
- West face of PintuAirTua_Model: X = -22.9 studs (Studio 1895.1)
- East face of PintuAirTua_Model: X = +22.9 studs (Studio 1940.9)
- Upper catwalk depth Y: [-7.85, +7.85] = 15.7 studs (Studio Z = [-204.7, -189.0])
- Upper catwalk top deck Z: 8.89 studs (Studio Y = 8.89)

5 Separate Watertight Closed-Solid MeshParts (<= 5,500 tris total):
1. dam_west_abutment_concrete — Solid earth-retaining West concrete wing (X=-44.5..-22.2)
                                with recessed 12-step maintenance staircase, solid sloped
                                cheek-walls, 2 monumental Gapura gate pillars, & flared bank wings
2. dam_east_abutment_concrete — Solid earth-retaining East concrete block (X=+22.2..+43.5)
                                with sealed East catwalk end-parapet wall (NO ramp to East Island!)
3. dam_abutment_ironwork      — West gate overhead riveted steel header beam + spear crest,
                                cheek-wall & wing guardrails, & East parapet permanent spiked fence
                                (strictly inside Y=[-7.3..+7.3], ZERO overhang over the river!)
4. dam_west_gate_leaf_N       — Hinged North rusted iron gate leaf (origin on hinge axis)
5. dam_west_gate_leaf_S       — Hinged South rusted iron gate leaf + 3D padlock (origin on hinge axis)

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/abutment_bendungan_1978.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews")

DECK_Z = 8.89
GROUND_Z = 1.60
GATE_X = -43.2
CAT_HY = 7.85   # 15.7 studs deep matching PintuAirTua_Model upper catwalk!


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.45, ao_strength=0.45):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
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


def make_dam_concrete_mat(name: str):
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

    n_base = nt.nodes.new("ShaderNodeTexNoise")
    n_base.inputs["Scale"].default_value = 1.4
    n_base.inputs["Detail"].default_value = 8.0
    n_base.inputs["Roughness"].default_value = 0.74
    nt.links.new(tc.outputs["Object"], n_base.inputs["Vector"])

    n_grit = nt.nodes.new("ShaderNodeTexNoise")
    n_grit.inputs["Scale"].default_value = 18.0
    n_grit.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_grit.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.22, kl.hex_to_linear("#68675F")),
        (0.54, kl.hex_to_linear("#8D8A81")),
        (0.84, kl.hex_to_linear("#A29E94")),
    ])
    nt.links.new(n_base.outputs["Fac"], rc.inputs["Fac"])

    mp_st = nt.nodes.new("ShaderNodeMapping")
    mp_st.inputs["Scale"].default_value = (1.8, 1.8, 0.42)
    nt.links.new(tc.outputs["Object"], mp_st.inputs["Vector"])

    n_streak = nt.nodes.new("ShaderNodeTexNoise")
    n_streak.inputs["Scale"].default_value = 2.0
    n_streak.inputs["Detail"].default_value = 10.0
    n_streak.inputs["Roughness"].default_value = 0.80
    n_streak.inputs["Distortion"].default_value = 0.44
    nt.links.new(mp_st.outputs["Vector"], n_streak.inputs["Vector"])

    z_mr = nt.nodes.new("ShaderNodeMapRange")
    z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = -2.0 * STUD
    z_mr.inputs["From Max"].default_value = 10.6 * STUD
    z_mr.inputs["To Min"].default_value = 1.05
    z_mr.inputs["To Max"].default_value = 0.28
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

    is_vert = nt.nodes.new("ShaderNodeMapRange")
    is_vert.clamp = True
    is_vert.inputs["From Min"].default_value = 0.4
    is_vert.inputs["From Max"].default_value = 0.8
    is_vert.inputs["To Min"].default_value = 0.96
    is_vert.inputs["To Max"].default_value = 0.52
    nt.links.new(sep_n.outputs["Z"], is_vert.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    nt.links.new(z_mr.outputs["Result"], m1.inputs[0])
    nt.links.new(is_vert.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(n_streak.outputs["Fac"], m2.inputs[1])

    rm_mask = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_mask.color_ramp, [
        (0.24, (0.0, 0.0, 0.0, 1.0)),
        (0.39, (0.74, 0.74, 0.74, 1.0)),
        (0.56, (0.94, 0.94, 0.94, 1.0)),
    ])
    nt.links.new(m2.outputs["Value"], rm_mask.inputs["Fac"])

    rm_col = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_col.color_ramp, [
        (0.24, kl.hex_to_linear("#3B4225")),
        (0.52, kl.hex_to_linear("#555E38")),
        (0.82, kl.hex_to_linear("#636B3F")),
    ])
    nt.links.new(n_streak.outputs["Fac"], rm_col.inputs["Fac"])

    mix_m = nt.nodes.new("ShaderNodeMix")
    mix_m.data_type = "RGBA"
    nt.links.new(rm_mask.outputs["Color"], mix_m.inputs["Factor"])
    nt.links.new(rc.outputs["Color"], mix_m.inputs[6])
    nt.links.new(rm_col.outputs["Color"], mix_m.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.50
    bump.inputs["Distance"].default_value = 0.025
    nt.links.new(n_grit.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.88
    mr.inputs["To Max"].default_value = 0.96
    nt.links.new(n_base.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    nt.links.new(_wire_ao_tint(nt, mix_m.outputs[2], 0.55, 0.45), bsdf.inputs["Base Color"])
    return mat


def make_dam_iron_mat(name: str, heavy_rust: bool = False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n_rust = nt.nodes.new("ShaderNodeTexNoise")
    n_rust.inputs["Scale"].default_value = 3.5
    n_rust.inputs["Detail"].default_value = 8.0
    n_rust.inputs["Roughness"].default_value = 0.78
    n_rust.inputs["Distortion"].default_value = 0.35
    nt.links.new(tc.outputs["Object"], n_rust.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    if heavy_rust:
        set_ramp_stops(ramp.color_ramp, [
            (0.20, kl.hex_to_linear("#63311A")),
            (0.36, kl.hex_to_linear("#8C4826")),
            (0.54, kl.hex_to_linear("#55443A")),
            (0.76, kl.hex_to_linear("#3A3532")),
        ])
    else:
        set_ramp_stops(ramp.color_ramp, [
            (0.26, kl.hex_to_linear("#6E4027")),
            (0.42, kl.hex_to_linear("#55443A")),
            (0.58, kl.hex_to_linear("#433C38")),
            (0.78, kl.hex_to_linear("#353230")),
        ])
    nt.links.new(n_rust.outputs["Fac"], ramp.inputs["Fac"])

    n_pit = nt.nodes.new("ShaderNodeTexNoise")
    n_pit.inputs["Scale"].default_value = 24.0
    n_pit.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_pit.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.42
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n_pit.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.80
    mr.inputs["To Max"].default_value = 0.94
    nt.links.new(n_rust.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    nt.links.new(_wire_ao_tint(nt, ramp.outputs["Color"], 0.25, 0.42), bsdf.inputs["Base Color"])
    return mat


def add_spear(bm, base_pt, w_studs=0.26, h_studs=0.68, mat_index=0):
    cx, cy, cz = (v * STUD for v in base_pt)
    r = w_studs * 0.5 * STUD
    h = h_studs * STUD
    pts = [
        Vector((cx, cy, cz)),
        Vector((cx + r, cy, cz + h * 0.30)),
        Vector((cx, cy + r, cz + h * 0.30)),
        Vector((cx - r, cy, cz + h * 0.30)),
        Vector((cx, cy - r, cz + h * 0.30)),
        Vector((cx, cy, cz + h)),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for t in [
        (vs[0], vs[2], vs[1]), (vs[0], vs[3], vs[2]), (vs[0], vs[4], vs[3]), (vs[0], vs[1], vs[4]),
        (vs[5], vs[1], vs[2]), (vs[5], vs[2], vs[3]), (vs[5], vs[3], vs[4]), (vs[5], vs[4], vs[1]),
    ]:
        f = bm.faces.new(t)
        f.material_index = mat_index


def add_pyramid_cap(bm, bw, bd, h, base_ctr, mat_index=0):
    cx, cy, cz = (v * STUD for v in base_ctr)
    hx, hy, hz = bw * 0.5 * STUD, bd * 0.5 * STUD, h * STUD
    v0 = bm.verts.new((cx - hx, cy - hy, cz))
    v1 = bm.verts.new((cx + hx, cy - hy, cz))
    v2 = bm.verts.new((cx + hx, cy + hy, cz))
    v3 = bm.verts.new((cx - hx, cy + hy, cz))
    vt = bm.verts.new((cx, cy, cz + hz))
    for verts in [(v0, v3, v2, v1), (v0, v1, vt), (v1, v2, vt), (v2, v3, vt), (v3, v0, vt)]:
        f = bm.faces.new(verts)
        f.material_index = mat_index


def build_gate_leaf(name, sign_y, mat_rust):
    """Gate leaf with origin on inner pillar hinge axis (GATE_X, sign_y*4.55, GROUND_Z)."""
    bm = bmesh.new()
    lw = 4.46  # 4.55 -> 0.09
    bot_z = 0.20
    top_z = 6.75
    mid_y = -sign_y * (lw * 0.5)
    tip_y = -sign_y * lw

    kl.add_box(bm, (0.34, 0.34, top_z - bot_z), (0.0, -sign_y * 0.17, (bot_z + top_z) * 0.5), mat_index=0)
    kl.add_box(bm, (0.36, 0.34, top_z - bot_z), (0.0, tip_y + sign_y * 0.17, (bot_z + top_z) * 0.5), mat_index=0)
    for hz in (1.2, 3.6, 5.9):
        kl.add_cyl(bm, 0.20, 0.52, (0.0, sign_y * 0.12, hz), segs=8, mat_index=0)
    for rz in (bot_z + 0.18, 3.25, top_z - 0.18):
        kl.add_box(bm, (0.28, lw - 0.64, 0.32), (0.0, mid_y, rz), mat_index=0)
    kl.add_beam(bm, (0.12, -sign_y * 0.36, bot_z + 0.36), (0.12, tip_y + sign_y * 0.36, 3.10), 0.15, 0.15, mat_index=0)
    for i in range(1, 5):
        by = -sign_y * (0.34 + (lw - 0.68) * (i / 5.0))
        kl.add_box(bm, (0.16, 0.16, top_z - bot_z + 0.24), (0.0, by, (bot_z + top_z) * 0.5 + 0.12), mat_index=0)
        add_spear(bm, (0.0, by, top_z + 0.22), 0.24, 0.58, mat_index=0)

    # Heavy 3D lockbox & rusted padlock on South leaf center stile
    if sign_y < 0:
        kl.add_box(bm, (0.44, 0.68, 0.88), (-0.18, tip_y - 0.10, 3.25), mat_index=0)
        kl.add_box(bm, (0.28, 0.48, 0.58), (-0.44, tip_y - 0.04, 2.72), bevel_studs=0.04, mat_index=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_rust)
    obj.location = (GATE_X * STUD, sign_y * 4.55 * STUD, GROUND_Z * STUD)
    return obj


def bake_objects_to_pbr(objs, tex_prefix, tex_size=1024):
    col_path = os.path.join(TEX_DIR, f"{tex_prefix}_color.png")
    rgh_path = os.path.join(TEX_DIR, f"{tex_prefix}_roughness.png")
    nrm_path = os.path.join(TEX_DIR, f"{tex_prefix}_normal.png")

    def new_img(nm, cs):
        im = bpy.data.images.new(nm, width=tex_size, height=tex_size, alpha=False)
        im.colorspace_settings.name = cs
        return im

    img_col, img_rgh, img_nrm = new_img(f"{tex_prefix}_C", "sRGB"), new_img(f"{tex_prefix}_R", "Non-Color"), new_img(f"{tex_prefix}_N", "Non-Color")
    hidden = []
    target_set = set(objs)
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in target_set:
            hidden.append((o, o.hide_render)); o.hide_render = True

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 8
    scene.cycles.use_denoising = False; scene.render.bake.margin = 4; scene.render.bake.use_clear = True

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

    def attach(img):
        created, seen = [], set()
        for o in objs:
            for mat in o.data.materials:
                if mat in seen: continue
                seen.add(mat); nt = mat.node_tree
                tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img
                for n in nt.nodes: n.select = False
                tn.select = True; nt.nodes.active = tn; created.append((nt, tn))
        return created

    def remove(lst):
        for nt, tn in lst: nt.nodes.remove(tn)

    ns = attach(img_col)
    scene.render.bake.use_pass_direct = False; scene.render.bake.use_pass_indirect = False; scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE"); img_col.filepath_raw = col_path; img_col.file_format = "PNG"; img_col.save(); remove(ns)
    ns = attach(img_rgh)
    bpy.ops.object.bake(type="ROUGHNESS"); img_rgh.filepath_raw = rgh_path; img_rgh.file_format = "PNG"; img_rgh.save(); remove(ns)
    ns = attach(img_nrm)
    scene.render.bake.normal_space = "TANGENT"
    bpy.ops.object.bake(type="NORMAL"); img_nrm.filepath_raw = nrm_path; img_nrm.file_format = "PNG"; img_nrm.save(); remove(ns)

    for o, hr in hidden: o.hide_render = hr

    bmat = bpy.data.materials.new(f"{tex_prefix}_BakedPBR")
    bmat.use_nodes = True; nt = bmat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0; nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def tx(path, cs):
        im = bpy.data.images.load(path, check_existing=False); im.colorspace_settings.name = cs
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; return n

    tc, tr, tn = tx(col_path, "sRGB"), tx(rgh_path, "Non-Color"), tx(nrm_path, "Non-Color")
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.90
    nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    for o in objs:
        o.data.materials.clear(); o.data.materials.append(bmat)


def render_preview(views):
    kl.ensure_dir(PREV_DIR)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 24
    scene.cycles.use_denoising = False; scene.render.resolution_x = 1024; scene.render.resolution_y = 640
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.get("PrevWorld") or bpy.data.worlds.new("PrevWorld")
    scene.world = world; world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#4B5054")
        bg.inputs["Strength"].default_value = 1.25

    sun_d = bpy.data.lights.new("SunKey", type="SUN"); sun_d.energy = 2.6
    sun = bpy.data.objects.new("SunKey", sun_d)
    sun.rotation_euler = (math.radians(52), math.radians(15), math.radians(-42))
    bpy.context.collection.objects.link(sun)

    cam_d = bpy.data.cameras.new("PrevCam")
    cam = bpy.data.objects.new("PrevCam", cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    for out_name, pos_s, tgt_s, lens in views:
        cam_d.lens = lens
        pos = Vector(pos_s) * STUD; tgt = Vector(tgt_s) * STUD
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, out_name)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED PREVIEW: {scene.render.filepath}")

    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(sun, do_unlink=True)


def build_abutment_bendungan_1978():
    kl.reset_scene()
    mat_conc = make_dam_concrete_mat("AB_MossyConcrete")
    mat_iron = make_dam_iron_mat("AB_IronFrame", heavy_rust=False)
    mat_rust = make_dam_iron_mat("AB_IronRust", heavy_rust=True)

    # =======================================================================
    # 1. dam_west_abutment_concrete — Solid Retaining Wing + 12-Step Staircase
    #    + Monumental West Gate Pillars + Flared Retaining Wings
    # =======================================================================
    bm_w = bmesh.new()
    # Recessed 12-step solid concrete staircase from X=-42.6 (Z=1.6) to X=-22.2 (Z=8.89)
    n_steps = 12
    x0, x1 = -42.6, -22.2
    step_dx = (x1 - x0) / n_steps
    for i in range(n_steps):
        sx = x0 + (i + 0.5) * step_dx
        top_z = GROUND_Z + ((i + 1) / n_steps) * (DECK_Z - GROUND_Z)
        # Solid block from Z=-7.0 all the way up to tread top -> ZERO hollow gap!
        h = top_z + 7.0
        kl.add_box(bm_w, (step_dx + 0.14, 10.6, h), (sx, 0.0, -7.0 + h * 0.5), mat_index=0)

    # Entrance threshold landing slab under West gate pillars (X: -44.8..-42.5, Z: -7.0..1.6)
    kl.add_box(bm_w, (2.4, 14.8, 8.6), (-43.65, 0.0, -2.70), mat_index=0)

    # Solid stepped North & South concrete cheek-walls (thickness 2.4 studs, Y = ±6.65)
    # 4 rising monolithic bays hugging the staircase tightly and merging into PintuAirTua!
    bay_defs = [
        (-42.0, -37.2, 5.20),
        (-37.2, -32.2, 7.15),
        (-32.2, -27.2, 9.10),
        (-27.2, -22.2, 11.15),
    ]
    for sy in (-1.0, 1.0):
        cy = sy * 6.65
        for bx0, bx1, top_z in bay_defs:
            bh = top_z + 7.4
            kl.add_box(bm_w, (bx1 - bx0, 2.40, bh), ((bx0 + bx1) * 0.5, cy, -7.4 + bh * 0.5), mat_index=0)
            # Overhanging sloped coping cap
            kl.add_box(bm_w, (bx1 - bx0 - 0.12, 2.86, 0.48), ((bx0 + bx1) * 0.5, cy, top_z + 0.20), bevel_studs=0.05, mat_index=0)

        # Monumental West Gate Pillar monolithically fused to cheek-wall!
        py = sy * 6.05
        kl.add_box(bm_w, (3.40, 3.40, 7.20), (GATE_X, py, -3.60), bevel_studs=0.06, mat_index=0)
        kl.add_box(bm_w, (2.95, 2.95, 11.20), (GATE_X, py, 5.50), bevel_studs=0.07, mat_index=0)
        kl.add_box(bm_w, (3.45, 3.45, 0.65), (GATE_X, py, 6.20), bevel_studs=0.05, mat_index=0)
        kl.add_box(bm_w, (3.65, 3.65, 0.78), (GATE_X, py, 11.35), bevel_studs=0.06, mat_index=0)
        add_pyramid_cap(bm_w, 3.40, 3.40, 1.35, (GATE_X, py, 11.72), mat_index=0)

        # Flared concrete retaining wing walls extending into muddy West bank (Y: ±7.5..±11.4)
        wy = sy * 9.55
        kl.add_box(bm_w, (2.20, 4.10, 11.8), (GATE_X - 0.25, wy, -0.55), bevel_studs=0.05, mat_index=0)
        kl.add_box(bm_w, (2.68, 4.35, 0.52), (GATE_X - 0.25, wy, 5.58), bevel_studs=0.05, mat_index=0)
        kl.add_box(bm_w, (2.75, 1.85, 12.2), (GATE_X - 0.25, sy * 11.6, -0.35), bevel_studs=0.05, mat_index=0)
        add_pyramid_cap(bm_w, 2.95, 2.05, 0.95, (GATE_X - 0.25, sy * 11.6, 5.72), mat_index=0)

    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    m_w = bpy.data.meshes.new("dam_west_abutment_concrete")
    bm_w.to_mesh(m_w); bm_w.free()
    west_obj = bpy.data.objects.new("dam_west_abutment_concrete", m_w)
    bpy.context.collection.objects.link(west_obj)
    west_obj.data.materials.append(mat_conc)

    # =======================================================================
    # 2. dam_east_abutment_concrete — Solid Sealed East Retaining Embankment
    #    (NO ramp to East Island — tall sealed catwalk end-parapet wall!)
    # =======================================================================
    bm_e = bmesh.new()
    # Tall sealed end-parapet wall flush against PintuAirTua East catwalk (X=+22.2..+24.8)
    kl.add_box(bm_e, (2.60, CAT_HY * 2.0, 19.8), (23.50, 0.0, 2.50), mat_index=0)
    kl.add_box(bm_e, (3.10, CAT_HY * 2.0 + 0.36, 0.58), (23.50, 0.0, 12.65), bevel_studs=0.06, mat_index=0)

    # Stepped solid retaining buttress descending seamlessly into East grassy riverbank
    for bx0, bx1, top_z in ((24.7, 30.8, 8.85), (30.7, 37.2, 6.20), (37.1, 43.4, 3.60)):
        bh = top_z + 7.4
        kl.add_box(bm_e, (bx1 - bx0, CAT_HY * 2.0 - 0.16, bh), ((bx0 + bx1) * 0.5, 0.0, -7.4 + bh * 0.5), mat_index=0)
        kl.add_box(bm_e, (bx1 - bx0 - 0.10, CAT_HY * 2.0 + 0.24, 0.46), ((bx0 + bx1) * 0.5, 0.0, top_z + 0.18), bevel_studs=0.05, mat_index=0)

    bmesh.ops.recalc_face_normals(bm_e, faces=bm_e.faces)
    m_e = bpy.data.meshes.new("dam_east_abutment_concrete")
    bm_e.to_mesh(m_e); bm_e.free()
    east_obj = bpy.data.objects.new("dam_east_abutment_concrete", m_e)
    bpy.context.collection.objects.link(east_obj)
    east_obj.data.materials.append(mat_conc)

    # =======================================================================
    # 3. dam_abutment_ironwork — West Header, Cheek Guardrails & East End-Fence
    #    (Strictly inside concrete bounds — ZERO floating / ZERO overhang!)
    # =======================================================================
    bm_i = bmesh.new()

    # West Gate overhead steel header beam spanning cleanly between concrete pillars (Y=±4.65)
    kl.add_box(bm_i, (0.85, 9.60, 0.48), (GATE_X, 0.0, 8.82), mat_index=0)
    kl.add_box(bm_i, (0.85, 9.60, 0.48), (GATE_X, 0.0, 10.12), mat_index=0)
    for wy in (-4.0, -2.0, 0.0, 2.0, 4.0):
        kl.add_beam(bm_i, (GATE_X, wy, 9.00), (GATE_X, wy + 1.0, 9.94), 0.14, 0.14, mat_index=0)
        if wy < 4.0:
            kl.add_beam(bm_i, (GATE_X, wy + 2.0, 9.00), (GATE_X, wy + 1.0, 9.94), 0.14, 0.14, mat_index=0)
    sy_s = -4.0
    while sy_s <= 4.01:
        add_spear(bm_i, (GATE_X, sy_s, 10.34), 0.24, 0.62, mat_index=1)
        sy_s += 1.0

    # Rusted iron anti-climb fences bolted directly ON TOP of each West cheek-wall bay + wing walls
    for sy in (-1.0, 1.0):
        cy = sy * 6.65
        for bx0, bx1, top_z in bay_defs:
            bz = top_z + 0.42
            blen = bx1 - bx0 - 0.50
            bcx = (bx0 + bx1) * 0.5
            kl.add_box(bm_i, (blen, 0.22, 0.20), (bcx, cy, bz + 0.35), mat_index=0)
            kl.add_box(bm_i, (blen, 0.22, 0.20), (bcx, cy, bz + 2.35), mat_index=0)
            for k in range(4):
                px = bx0 + 0.65 + k * ((bx1 - bx0 - 1.30) / 3.0)
                kl.add_box(bm_i, (0.14, 0.14, 2.85), (px, cy, bz + 1.40), mat_index=1)
                add_spear(bm_i, (px, cy, bz + 2.80), 0.22, 0.56, mat_index=1)

        # Wing wall spiked fence (Y: ±7.8 .. ±11.2, Z: 5.8..8.8)
        kl.add_box(bm_i, (0.24, 3.20, 0.22), (GATE_X - 0.25, sy * 9.5, 6.20), mat_index=0)
        kl.add_box(bm_i, (0.24, 3.20, 0.22), (GATE_X - 0.25, sy * 9.5, 8.35), mat_index=0)
        for k in range(4):
            fy = sy * (8.1 + k * 0.90)
            kl.add_box(bm_i, (0.16, 0.16, 3.00), (GATE_X - 0.25, fy, 7.25), mat_index=1)
            add_spear(bm_i, (GATE_X - 0.25, fy, 8.70), 0.24, 0.58, mat_index=1)

    # Permanent East catwalk spiked fence bolted STRICTLY INSIDE East parapet top (Y=[-7.2..+7.2], X=+23.5)
    ex = 23.50
    ez = 12.90
    for py in (-7.2, -3.6, 0.0, 3.6, 7.2):
        kl.add_box(bm_i, (0.36, 0.36, 3.40), (ex, py, ez + 1.70), mat_index=0)
    kl.add_box(bm_i, (0.22, 14.4, 0.22), (ex, 0.0, ez + 0.45), mat_index=0)
    kl.add_box(bm_i, (0.22, 14.4, 0.22), (ex, 0.0, ez + 2.95), mat_index=0)
    ey = -6.4
    while ey <= 6.41:
        kl.add_box(bm_i, (0.14, 0.14, 3.20), (ex, ey, ez + 1.65), mat_index=1)
        kl.add_beam(bm_i, (ex, ey, ez + 2.95), (ex - 0.95, ey, ez + 3.95), 0.11, 0.11, mat_index=1)
        ey += 1.28

    bmesh.ops.recalc_face_normals(bm_i, faces=bm_i.faces)
    m_i = bpy.data.meshes.new("dam_abutment_ironwork")
    bm_i.to_mesh(m_i); bm_i.free()
    iron_obj = bpy.data.objects.new("dam_abutment_ironwork", m_i)
    bpy.context.collection.objects.link(iron_obj)
    iron_obj.data.materials.append(mat_iron)
    iron_obj.data.materials.append(mat_rust)

    # =======================================================================
    # 4 & 5. Hinged West Double Gate Leaves (exact pillar fit!)
    # =======================================================================
    leaf_n = build_gate_leaf("dam_west_gate_leaf_N", +1.0, mat_rust)
    leaf_s = build_gate_leaf("dam_west_gate_leaf_S", -1.0, mat_rust)

    conc_objs = [west_obj, east_obj]
    iron_objs = [iron_obj, leaf_n, leaf_s]
    all_objs = conc_objs + iron_objs

    for grp, active_o in ((conc_objs, west_obj), (iron_objs, iron_obj)):
        bpy.ops.object.select_all(action="DESELECT")
        for o in grp: o.select_set(True)
        bpy.context.view_layer.objects.active = active_o
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(48.0), island_margin=0.008)
        bpy.ops.object.mode_set(mode="OBJECT")

    total_tris = 0
    for o in all_objs:
        bc = bmesh.new(); bc.from_mesh(o.data)
        t = sum(len(f.verts) - 2 for f in bc.faces)
        nm = len([e for e in bc.edges if not e.is_manifold])
        isl, inv = kl._count_inverted_islands(bc); bc.free()
        assert nm == 0 and inv == 0, f"[{o.name}] nm={nm} inv={inv}"
        total_tris += t
        print(f"VALIDATION [{o.name:28s}]: tris={t:5d}, islands={isl:3d}, inv={inv}, nm={nm}")
    assert total_tris <= 5500, f"Combined tris {total_tris} > 5500!"
    print(f"TOTAL COMBINED TRIS: {total_tris} / 5500 budget")

    kl.ensure_dir(TEX_DIR)
    bake_objects_to_pbr(conc_objs, "abutment_bendungan_conc", tex_size=1024)
    bake_objects_to_pbr(iron_objs, "abutment_bendungan_iron", tex_size=1024)

    render_preview([
        ("abutment_bendungan_1978_west_34.png", (-62.0, -24.0, 12.0), (-26.0, 0.0, 5.5), 32.0),
        ("abutment_bendungan_1978_side_profile.png", (-24.0, -34.0, 9.0), (-28.0, 0.0, 5.5), 32.0),
        ("abutment_bendungan_1978_east_34.png", (52.0, -26.0, 15.0), (26.0, 0.0, 7.0), 32.0),
    ])

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "abutment_bendungan_1978_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs: o.select_set(True)
    bpy.context.view_layer.objects.active = west_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_materials="EXPORT",
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_abutment_bendungan_1978()
