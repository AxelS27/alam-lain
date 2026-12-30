"""Desa Wening — 20. Pohon Pisang (Indonesian Banana Tree Clump).

Follows .agents/skills/lowpoly-tree-generation/SKILL.md (Banana Clump rosette rules):
- 4 clustered pseudostems (1 tall mother stem ~9.5 studs + 3 angled suckers ~5.5-7.8 studs)
  with fibrous green-tan sheathed pseudostem bark & buried -0.4 stud soil base.
- Arched 4-segment V-folded broad split-banana-leaf rosettes (7-9 fronds per stem on a
  golden-angle spiral, upright young shoots to drooping older outer fronds, <= 1,400 tris!).

Budget: <= 1,400 combined tris (Yard Foliage tier, docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)
"""

import math
import os
import random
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
import foliage_lib as fl

STUD = kl.STUD
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]; cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos); el.color = col


def make_banana_stem_mat(name: str):
    """Fibrous green-tan sheathed banana pseudostem transitioning to dried brown base sheaths."""
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4.0, 4.0, 1.2)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 3.5; n1.inputs["Detail"].default_value = 7.0
    nt.links.new(mp.outputs["Vector"], n1.inputs["Vector"])

    r_up = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(r_up.color_ramp, [(0.24, kl.hex_to_linear("#3A4F25")), (0.58, kl.hex_to_linear("#516834")), (0.88, kl.hex_to_linear("#6C7D46"))])
    nt.links.new(n1.outputs["Fac"], r_up.inputs["Fac"])

    z_mr = nt.nodes.new("ShaderNodeMapRange"); z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = 0.0; z_mr.inputs["From Max"].default_value = 4.2 * STUD
    z_mr.inputs["To Min"].default_value = 0.85; z_mr.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(z_mr.outputs["Result"], mx.inputs["Factor"]); nt.links.new(r_up.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear("#4B3F2E")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = 0.40
    r_ao = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(r_ao.color_ramp, [(0.0, (0.52, 0.52, 0.52, 1)), (0.85, (1, 1, 1, 1))])
    nt.links.new(ao.outputs["AO"], r_ao.inputs["Fac"])
    mx_ao = nt.nodes.new("ShaderNodeMix"); mx_ao.data_type = "RGBA"; mx_ao.blend_type = "MULTIPLY"; mx_ao.inputs["Factor"].default_value = 1.0
    nt.links.new(mx.outputs[2], mx_ao.inputs[6]); nt.links.new(r_ao.outputs["Color"], mx_ao.inputs[7])
    nt.links.new(mx_ao.outputs[2], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.89
    return mat


def bake_stems_to_pbr(stem_obj, tex_prefix, tex_size=1024):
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
    for o in bpy.data.objects:
        if o.type == "MESH" and o != stem_obj:
            hidden.append((o, o.hide_render)); o.hide_render = True

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 16
    scene.cycles.use_denoising = False; scene.render.bake.margin = 4; scene.render.bake.use_clear = True
    kl.select_only(stem_obj)

    def attach_target(img):
        created = []
        for mat in stem_obj.data.materials:
            nt = mat.node_tree; tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img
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

    stem_obj.data.materials.clear(); stem_obj.data.materials.append(bmat)


PISANG_VARIANTS = {
    "std": {
        "filename": "pohon_pisang_high.glb",
        "tex_prefix": "pisang_stems",
        "seed": 202,
        # (x0, y0, x_top, y_top, height, r_base, r_top, n_fronds, frond_len)
        "stems": [
            (0.00, 0.00, 0.25, -0.15, 9.60, 0.72, 0.42, 9, 8.8),
            (1.50, 0.85, 2.40, 1.35, 7.60, 0.56, 0.34, 8, 7.2),
            (-1.40, 0.75, -2.35, 1.25, 6.40, 0.48, 0.28, 7, 6.2),
            (-0.45, -1.55, -0.75, -2.30, 5.20, 0.42, 0.24, 6, 5.2),
        ],
        "width_ratio": 0.44,
        "droop_bias": 0.0,
        "crown_z": 9.0,
    },
    "single": {
        "filename": "pohon_pisang_single_high.glb",
        "tex_prefix": "pisang_single_stems",
        "seed": 305,
        "stems": [
            (0.00, 0.00, 0.45, 0.25, 10.60, 0.78, 0.44, 11, 9.4),
            (-1.05, -0.80, -1.60, -1.25, 4.20, 0.38, 0.22, 5, 4.5),
        ],
        "width_ratio": 0.45,
        "droop_bias": -4.0,
        "crown_z": 9.8,
    },
    "wide": {
        "filename": "pohon_pisang_wide_high.glb",
        "tex_prefix": "pisang_wide_stems",
        "seed": 408,
        "stems": [
            (0.00, 0.00, 0.15, 0.20, 9.20, 0.70, 0.40, 8, 8.6),
            (1.80, 0.65, 2.95, 1.15, 7.80, 0.58, 0.34, 7, 7.6),
            (-1.65, 1.05, -2.75, 1.75, 7.20, 0.54, 0.32, 7, 7.0),
            (-0.90, -1.75, -1.55, -2.85, 6.00, 0.46, 0.26, 6, 5.8),
            (0.95, -1.60, 1.65, -2.65, 5.40, 0.42, 0.24, 6, 5.4),
        ],
        "width_ratio": 0.46,
        "droop_bias": 2.0,
        "crown_z": 8.4,
    },
    "torn": {
        "filename": "pohon_pisang_torn_high.glb",
        "tex_prefix": "pisang_torn_stems",
        "seed": 512,
        "stems": [
            (0.00, 0.00, 1.35, -0.55, 8.60, 0.72, 0.40, 9, 8.4),
            (-1.25, 0.70, -2.45, 1.35, 6.80, 0.54, 0.30, 8, 6.8),
            (0.45, 1.45, 0.90, 2.35, 5.50, 0.44, 0.25, 6, 5.5),
        ],
        "width_ratio": 0.38,
        "droop_bias": 14.0,
        "crown_z": 7.8,
    },
}


def build_pohon_pisang(variant: str = "std"):
    cfg = PISANG_VARIANTS[variant]
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("PSG_") or mat.name.startswith("pisang"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    rng = random.Random(cfg["seed"])
    bm_stem = bmesh.new()
    bm_leaf = bmesh.new()
    uv_leaf = bm_leaf.loops.layers.uv.new("UVMap")

    golden_angle = math.radians(137.508)
    for idx_s, (x0, y0, xt, yt, h, r0, r1, n_f, f_len) in enumerate(cfg["stems"]):
        pts = [(x0, y0, 0.0), ((x0 + xt) * 0.45, (y0 + yt) * 0.45, h * 0.50), (xt, yt, h)]
        fl.add_tapered_tube(bm_stem, pts, [r0, (r0 + r1) * 0.52, r1], sides=5, flare_base=True, cap_top=True, bury_base=True)

        # Arched banana leaf rosette fanning around stem crown!
        for k in range(n_f):
            age = k / max(1, n_f - 1)   # 0 = young central upright, 1 = older lower drooping
            az = idx_s * 1.4 + k * golden_angle + rng.uniform(-0.18, 0.18)
            attach = (xt, yt, h - 0.15 - age * 1.15)
            tilt = 52.0 - age * 38.0 + rng.uniform(-4, 4)
            droop = 28.0 + age * 46.0 + cfg["droop_bias"] + rng.uniform(-5, 5)
            l_cur = f_len * (0.72 + 0.32 * math.sin(age * math.pi * 0.85 + 0.35))
            w_cur = l_cur * cfg["width_ratio"]
            fl.add_arched_frond_card(bm_leaf, uv_leaf, attach, (math.cos(az), math.sin(az)),
                                     tilt, droop, l_cur, w_cur, segs=4, fold=0.22, cell_idx=(idx_s + k) % 4)

    bmesh.ops.recalc_face_normals(bm_stem, faces=bm_stem.faces)
    m_stem = bpy.data.meshes.new("pohon_pisang_bark"); bm_stem.to_mesh(m_stem); bm_stem.free()
    stem_obj = bpy.data.objects.new("pohon_pisang_bark", m_stem); bpy.context.collection.objects.link(stem_obj)
    stem_obj.data.materials.append(make_banana_stem_mat("PSG_Stems"))
    kl.select_only(stem_obj)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(42.0), island_margin=0.008); bpy.ops.object.mode_set(mode="OBJECT")

    crown_center = Vector((0.0, 0.0, cfg["crown_z"] * STUD))
    m_leaf = bpy.data.meshes.new("pohon_pisang_leaves"); bm_leaf.to_mesh(m_leaf); bm_leaf.free()
    for p in m_leaf.polygons:
        p.use_smooth = True
    leaf_obj = bpy.data.objects.new("pohon_pisang_leaves", m_leaf); bpy.context.collection.objects.link(leaf_obj)
    leaf_tex = fl.generate_spray_atlas_pngs("banana", TEX_DIR, tex_size=1024)
    leaf_obj.data.materials.append(fl.make_cutout_leaf_material("PSG_Fronds", leaf_tex))

    custom_nrms = []
    for l in m_leaf.loops:
        vco = m_leaf.vertices[l.vertex_index].co
        rad_n = (vco - crown_center)
        n = Vector((0, 0, 1)) if rad_n.length < 1e-5 else (rad_n.normalized() * 0.45 + Vector((0, 0, 1)) * 0.55).normalized()
        custom_nrms.append(n)
    m_leaf.normals_split_custom_set(custom_nrms)

    bc = bmesh.new(); bc.from_mesh(stem_obj.data)
    stem_tris = sum(len(f.verts) - 2 for f in bc.faces)
    nm = len([e for e in bc.edges if not e.is_manifold])
    isl, inv = kl._count_inverted_islands(bc); bc.free()
    assert nm == 0 and inv == 0, f"[{cfg['filename']}] stem nm={nm} inv={inv}"

    bl_c = bmesh.new(); bl_c.from_mesh(leaf_obj.data)
    leaf_tris = sum(len(f.verts) - 2 for f in bl_c.faces); bl_c.free()
    total_tris = stem_tris + leaf_tris
    print(f"PISANG   [{cfg['filename']:30s}]: stem={stem_tris:4d} leaf={leaf_tris:4d} TOTAL={total_tris:4d}/1400 nm={nm} inv={inv}")
    assert total_tris <= 1400, f"[{cfg['filename']}] Combined tris {total_tris} > 1400!"

    kl.ensure_dir(TEX_DIR)
    bake_stems_to_pbr(stem_obj, cfg["tex_prefix"], tex_size=1024)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"; sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, cfg["filename"])
    bpy.ops.object.select_all(action="DESELECT")
    stem_obj.select_set(True); leaf_obj.select_set(True)
    bpy.context.view_layer.objects.active = stem_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")
    return glb_path


def build_all_pisang(only=None):
    keys = [only] if only else list(PISANG_VARIANTS.keys())
    for k in keys:
        build_pohon_pisang(k)


if __name__ == "__main__":
    build_all_pisang()
