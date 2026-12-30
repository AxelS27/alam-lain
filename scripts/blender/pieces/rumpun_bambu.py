"""Desa Wening — 18. Rumpun Bambu Family (4 Unique Clustered Bamboo Variants).

Each variant is exported as its own standalone clump GLB so Zone 2 Bamboo Forest,
riverbanks, and cemetery edges never look cloned/identical:
- rumpun_bambu_high.glb        — 11-culm balanced clump (28-38 studs)
- rumpun_bambu_tall_high.glb   — 13-culm high arching tunnel clump (34-46 studs)
- rumpun_bambu_sparse_high.glb — 7-culm windblown leaning clump (riverbank/field)
- rumpun_bambu_young_high.glb  — 9-culm compact lower hedge clump (18-26 studs)

Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD) | Max tris <= 2,200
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


def make_bamboo_culm_mat(name: str):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs["Z"], comb.inputs["X"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"; wv.wave_profile = "SAW"; wv.inputs["Scale"].default_value = 0.45
    nt.links.new(comb.outputs["Vector"], wv.inputs["Vector"])

    ng = nt.nodes.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 2.4; ng.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ng.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.22, kl.hex_to_linear("#354423")), (0.55, kl.hex_to_linear("#4B5E34")), (0.86, kl.hex_to_linear("#627544"))])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])

    rm_n = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(rm_n.color_ramp, [(0.0, (0.48, 0.48, 0.48, 1)), (0.12, (1.0, 1.0, 1.0, 1))])
    nt.links.new(wv.outputs["Fac"], rm_n.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    nt.links.new(rc.outputs["Color"], mx.inputs[6]); nt.links.new(rm_n.outputs["Color"], mx.inputs[7])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = 0.45
    r_ao = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(r_ao.color_ramp, [(0.0, (0.55, 0.55, 0.55, 1)), (0.85, (1, 1, 1, 1))])
    nt.links.new(ao.outputs["AO"], r_ao.inputs["Fac"])
    mx_ao = nt.nodes.new("ShaderNodeMix"); mx_ao.data_type = "RGBA"; mx_ao.blend_type = "MULTIPLY"; mx_ao.inputs["Factor"].default_value = 1.0
    nt.links.new(mx.outputs[2], mx_ao.inputs[6]); nt.links.new(r_ao.outputs["Color"], mx_ao.inputs[7])
    nt.links.new(mx_ao.outputs[2], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.40; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(wv.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.86
    return mat


def bake_culms_to_pbr(culm_obj, tex_prefix, tex_size=1024):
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
        if o.type == "MESH" and o != culm_obj:
            hidden.append((o, o.hide_render)); o.hide_render = True

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 16
    scene.cycles.use_denoising = False; scene.render.bake.margin = 4; scene.render.bake.use_clear = True
    kl.select_only(culm_obj)

    def attach_target(img):
        created = []
        for mat in culm_obj.data.materials:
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

    culm_obj.data.materials.clear(); culm_obj.data.materials.append(bmat)


VARIANTS = {
    "std": {"out": "rumpun_bambu_high.glb", "tex": "bamboo_culms", "seed": 77, "n": 11, "h": (28.0, 38.0), "rad": (1.6, 4.6), "lean": (0.08, 0.22), "wind_bias": (0.0, 0.0), "card": (5.2, 7.6)},
    "tall": {"out": "rumpun_bambu_tall_high.glb", "tex": "bamboo_tall_culms", "seed": 144, "n": 13, "h": (34.0, 46.0), "rad": (1.4, 4.2), "lean": (0.10, 0.30), "wind_bias": (0.08, 0.03), "card": (5.6, 8.2)},
    "sparse": {"out": "rumpun_bambu_sparse_high.glb", "tex": "bamboo_sparse_culms", "seed": 288, "n": 7, "h": (26.0, 36.0), "rad": (1.8, 5.0), "lean": (0.16, 0.36), "wind_bias": (0.14, -0.06), "card": (5.4, 7.8)},
    "young": {"out": "rumpun_bambu_young_high.glb", "tex": "bamboo_young_culms", "seed": 412, "n": 9, "h": (18.0, 26.0), "rad": (1.0, 3.2), "lean": (0.08, 0.24), "wind_bias": (0.0, 0.0), "card": (4.2, 5.8)},
}


def build_bamboo_variant(cfg: dict, leaf_tex: dict):
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("BMB_") or mat.name.startswith("bamboo"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    rng = random.Random(cfg["seed"])
    bm_culm = bmesh.new()
    bm_leaf = bmesh.new()
    uv_leaf = bm_leaf.loops.layers.uv.new("UVMap")

    h_lo, h_hi = cfg["h"]
    r_lo, r_hi = cfg["rad"]
    l_lo, l_hi = cfg["lean"]
    wbx, wby = cfg["wind_bias"]

    bases = [(0.0, 0.0, h_hi, l_lo * 0.5)]
    for k in range(cfg["n"] - 1):
        az = k * (2.0 * math.pi / (cfg["n"] - 1)) + rng.uniform(-0.25, 0.25)
        dist = rng.uniform(r_lo, r_hi)
        h = rng.uniform(h_lo, h_hi)
        lean = l_lo + (l_hi - l_lo) * ((dist - r_lo) / max(0.5, r_hi - r_lo))
        bases.append((math.cos(az) * dist, math.sin(az) * dist, h, lean))

    leaf_nodes = []
    n_seg = 6
    for idx_c, (bx, by, height, lean) in enumerate(bases):
        az_lean = math.atan2(by, bx) if (bx != 0.0 or by != 0.0) else rng.uniform(0, 2 * math.pi)
        dx_l = math.cos(az_lean) + wbx
        dy_l = math.sin(az_lean) + wby
        pts, rads = [], []
        r0 = rng.uniform(0.30, 0.42)
        for s in range(n_seg + 1):
            t = s / n_seg
            bend = lean * height * (t + 0.90 * max(0.0, t - 0.42) ** 1.6)
            px = bx + dx_l * bend
            py = by + dy_l * bend
            pz = height * t
            pts.append((px, py, pz))
            rads.append(r0 * (1.0 - 0.72 * (t ** 1.3)))
            if t >= 0.36:
                leaf_nodes.append((Vector((px, py, pz)), Vector((dx_l, dy_l, 0.0)), idx_c, t))
        fl.add_tapered_tube(bm_culm, pts, rads, sides=4, flare_base=True, cap_top=True, bury_base=True)

    bmesh.ops.recalc_face_normals(bm_culm, faces=bm_culm.faces)
    m_culm = bpy.data.meshes.new("rumpun_bambu_bark"); bm_culm.to_mesh(m_culm); bm_culm.free()
    culm_obj = bpy.data.objects.new("rumpun_bambu_bark", m_culm); bpy.context.collection.objects.link(culm_obj)
    culm_obj.data.materials.append(make_bamboo_culm_mat("BMB_Culms"))
    kl.select_only(culm_obj)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(42.0), island_margin=0.008); bpy.ops.object.mode_set(mode="OBJECT")

    c_lo, c_hi = cfg["card"]
    for idx_n, (pos_s, lean_v, c_idx, t_h) in enumerate(leaf_nodes):
        n_spr = 4 if t_h >= 0.75 else 3
        phase = c_idx * 1.15 + idx_n * 0.72
        for k in range(n_spr):
            az = phase + k * (2.0 * math.pi / n_spr) + rng.uniform(-0.25, 0.25)
            d_z = rng.uniform(+0.16, +0.48) if t_h > 0.90 else rng.uniform(-0.55, -0.12)
            d_card = Vector((math.cos(az), math.sin(az), d_z)).normalized()
            c_len = rng.uniform(c_lo, c_hi) * (0.80 if t_h > 0.90 else 1.0)
            fl.add_sprig_card(bm_leaf, uv_leaf, pos_s, d_card, c_len, c_len * 0.85, fold=0.16,
                              cell_idx=(idx_n + k) % 4, roll_rad=rng.uniform(-0.45, 0.45))

    crown_center = Vector((0.0, 0.0, (h_lo + h_hi) * 0.36 * STUD))
    m_leaf = bpy.data.meshes.new("rumpun_bambu_leaves"); bm_leaf.to_mesh(m_leaf); bm_leaf.free()
    for p in m_leaf.polygons:
        p.use_smooth = True
    leaf_obj = bpy.data.objects.new("rumpun_bambu_leaves", m_leaf); bpy.context.collection.objects.link(leaf_obj)
    leaf_obj.data.materials.append(fl.make_cutout_leaf_material("BMB_Leaves", leaf_tex))

    custom_nrms = []
    for l in m_leaf.loops:
        vco = m_leaf.vertices[l.vertex_index].co
        rad_n = (vco - crown_center)
        rad_n.x /= 10.0 * STUD; rad_n.y /= 10.0 * STUD; rad_n.z /= 12.0 * STUD
        n = Vector((0, 0, 1)) if rad_n.length < 1e-5 else (rad_n.normalized() * 0.45 + Vector((0, 0, 1)) * 0.55).normalized()
        custom_nrms.append(n)
    m_leaf.normals_split_custom_set(custom_nrms)

    bc = bmesh.new(); bc.from_mesh(culm_obj.data)
    culm_tris = sum(len(f.verts) - 2 for f in bc.faces)
    nm = len([e for e in bc.edges if not e.is_manifold])
    isl, inv = kl._count_inverted_islands(bc); bc.free()
    assert nm == 0 and inv == 0, f"[{cfg['out']}] nm={nm} inv={inv}"

    bl_c = bmesh.new(); bl_c.from_mesh(leaf_obj.data)
    leaf_tris = sum(len(f.verts) - 2 for f in bl_c.faces); bl_c.free()
    total_tris = culm_tris + leaf_tris
    print(f"BAMBOO   [{cfg['out']:30s}]: culms={culm_tris:4d} leaf={leaf_tris:4d} TOTAL={total_tris:4d}/2200 nm={nm} inv={inv}")
    assert total_tris <= 2200

    kl.ensure_dir(TEX_DIR)
    bake_culms_to_pbr(culm_obj, cfg["tex"], tex_size=1024)

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, cfg["out"])
    bpy.ops.object.select_all(action="DESELECT")
    culm_obj.select_set(True); leaf_obj.select_set(True)
    bpy.context.view_layer.objects.active = culm_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")


def build_all_bamboo(only=None):
    leaf_tex = fl.generate_spray_atlas_pngs("bamboo", TEX_DIR, tex_size=1024)
    keys = [only] if only else list(VARIANTS.keys())
    for k in keys:
        build_bamboo_variant(VARIANTS[k], leaf_tex)


if __name__ == "__main__":
    build_all_bamboo()
