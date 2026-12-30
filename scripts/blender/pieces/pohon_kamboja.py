"""Desa Wening — 19. Pohon Kamboja (Graveyard Frangipani / Plumeria Tree).

Reference: docs/concept/zone3_makam_tua_cungkup.jpg
- Height ~16-18 studs (~5m) crooked sculptural cemetery tree
- Part 1 (pohon_kamboja_bark): Gnarled leaning ash-grey-brown mossy trunk with dichotomous
  Y-fork branching (3 tiers of Y-forks, buried -0.5 stud soil flare).
- Part 2 (pohon_kamboja_leaves): Open-spray kamboja leaf + pale cream 5-petal blossom rosettes
  pinned cleanly to branch tips (kamboja_leaves_color.png).

Budget: <= 1,800 tris combined (Cemetery Prop / Tree tier, docs/budgets.md)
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


def make_kamboja_bark_mat(name: str):
    """Smooth-knobby pale ash-grey-brown Plumeria bark w/ damp cemetery moss streaks."""
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord"); geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])

    n_bk = nt.nodes.new("ShaderNodeTexNoise"); n_bk.inputs["Scale"].default_value = 4.2; n_bk.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n_bk.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.22, kl.hex_to_linear("#3E3B33")), (0.55, kl.hex_to_linear("#5B564A")), (0.86, kl.hex_to_linear("#767062"))])
    nt.links.new(n_bk.outputs["Fac"], rc.inputs["Fac"])

    n_ms = nt.nodes.new("ShaderNodeTexNoise"); n_ms.inputs["Scale"].default_value = 2.0; n_ms.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_ms.inputs["Vector"])
    mul_m = nt.nodes.new("ShaderNodeMath"); mul_m.operation = "MULTIPLY"
    nt.links.new(sep_n.outputs["Z"], mul_m.inputs[0]); nt.links.new(n_ms.outputs["Fac"], mul_m.inputs[1])
    rm_m = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(rm_m.color_ramp, [(0.22, (0, 0, 0, 1)), (0.46, (0.85, 0.85, 0.85, 1))])
    nt.links.new(mul_m.outputs["Value"], rm_m.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_m.outputs["Color"], mx.inputs["Factor"]); nt.links.new(rc.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear("#4B572E")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = 0.40
    r_ao = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(r_ao.color_ramp, [(0.0, (0.55, 0.55, 0.55, 1)), (0.85, (1, 1, 1, 1))])
    nt.links.new(ao.outputs["AO"], r_ao.inputs["Fac"])
    mx_ao = nt.nodes.new("ShaderNodeMix"); mx_ao.data_type = "RGBA"; mx_ao.blend_type = "MULTIPLY"; mx_ao.inputs["Factor"].default_value = 1.0
    nt.links.new(mx.outputs[2], mx_ao.inputs[6]); nt.links.new(r_ao.outputs["Color"], mx_ao.inputs[7])
    nt.links.new(mx_ao.outputs[2], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(n_bk.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.89
    return mat


def bake_bark_to_pbr(bark_obj, tex_prefix, tex_size=1024):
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
        if o.type == "MESH" and o != bark_obj:
            hidden.append((o, o.hide_render)); o.hide_render = True

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 16
    scene.cycles.use_denoising = False; scene.render.bake.margin = 4; scene.render.bake.use_clear = True
    kl.select_only(bark_obj)

    def attach_target(img):
        created = []
        for mat in bark_obj.data.materials:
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

    bark_obj.data.materials.clear(); bark_obj.data.materials.append(bmat)


KAMBOJA_VARIANTS = {
    "std": {
        "filename": "pohon_kamboja_high.glb",
        "tex_prefix": "kamboja_bark",
        "seed": 313,
        "trunks": [
            (
                [(0.0, 0.0, 0.0), (0.85, 0.35, 2.8), (2.20, 0.80, 5.8), (1.75, 0.45, 8.2)],
                [0.95, 0.72, 0.58, 0.48],
                [
                    (Vector((+0.45, +0.25, 0.85)).normalized(), 3.6, 4.4, 0.40),
                    (Vector((-0.65, -0.30, 0.72)).normalized(), 3.6, 4.4, 0.40),
                    (Vector((-0.15, +0.70, 0.70)).normalized(), 3.6, 4.4, 0.40),
                ],
            )
        ],
        "cards_per_tip": 3,
        "card_len": (3.4, 4.6),
        "crown_center": (1.2, 0.4, 13.5),
    },
    "twin": {
        "filename": "pohon_kamboja_twin_high.glb",
        "tex_prefix": "kamboja_twin_bark",
        "seed": 404,
        "trunks": [
            (
                [(0.0, 0.0, 0.0), (-0.35, 0.15, 2.1), (-1.45, 0.65, 5.2), (-2.10, 0.85, 7.6)],
                [1.02, 0.76, 0.56, 0.44],
                [
                    (Vector((-0.55, +0.35, 0.76)).normalized(), 3.4, 4.1, 0.38),
                    (Vector((-0.15, -0.65, 0.74)).normalized(), 3.3, 4.0, 0.38),
                ],
            ),
            (
                [(0.10, -0.05, 1.5), (0.95, -0.35, 4.0), (1.95, -0.60, 6.8), (2.35, -0.45, 9.0)],
                [0.70, 0.58, 0.48, 0.40],
                [
                    (Vector((+0.60, -0.25, 0.76)).normalized(), 3.5, 4.2, 0.36),
                    (Vector((+0.15, +0.62, 0.77)).normalized(), 3.4, 4.1, 0.36),
                ],
            ),
        ],
        "cards_per_tip": 3,
        "card_len": (3.2, 4.3),
        "crown_center": (0.1, 0.1, 13.2),
    },
    "gnarled": {
        "filename": "pohon_kamboja_gnarled_high.glb",
        "tex_prefix": "kamboja_gnarled_bark",
        "seed": 515,
        "trunks": [
            (
                [(0.0, 0.0, 0.0), (-0.75, 0.45, 2.0), (-1.55, 0.65, 4.1), (-0.95, 0.20, 5.8)],
                [1.12, 0.86, 0.68, 0.56],
                [
                    (Vector((-0.72, +0.30, 0.62)).normalized(), 4.2, 5.0, 0.46),
                    (Vector((+0.78, +0.20, 0.58)).normalized(), 4.2, 5.0, 0.46),
                    (Vector((+0.10, -0.78, 0.61)).normalized(), 4.0, 4.8, 0.44),
                    (Vector((-0.15, +0.75, 0.65)).normalized(), 3.8, 4.6, 0.42),
                ],
            )
        ],
        "cards_per_tip": 3,
        "card_len": (3.6, 4.8),
        "crown_center": (-0.6, 0.2, 10.8),
    },
    "tall": {
        "filename": "pohon_kamboja_tall_high.glb",
        "tex_prefix": "kamboja_tall_bark",
        "seed": 626,
        "trunks": [
            (
                [(0.0, 0.0, 0.0), (-0.30, -0.20, 3.6), (0.45, 0.35, 7.2), (0.20, 0.15, 10.2)],
                [0.90, 0.68, 0.52, 0.42],
                [
                    (Vector((+0.42, +0.32, 0.85)).normalized(), 3.4, 4.1, 0.38),
                    (Vector((-0.52, +0.18, 0.83)).normalized(), 3.4, 4.1, 0.38),
                    (Vector((+0.05, -0.56, 0.82)).normalized(), 3.4, 4.1, 0.38),
                    (Vector((+0.05, +0.08, 0.99)).normalized(), 3.0, 3.6, 0.34),
                ],
            )
        ],
        "cards_per_tip": 4,
        "card_len": (3.3, 4.4),
        "crown_center": (0.2, 0.1, 15.8),
    },
}


def build_pohon_kamboja(variant: str = "std"):
    cfg = KAMBOJA_VARIANTS[variant]
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("KMJ_") or mat.name.startswith("kamboja"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    rng = random.Random(cfg["seed"])
    bm_bark = bmesh.new()
    bm_leaf = bmesh.new()
    uv_leaf = bm_leaf.loops.layers.uv.new("UVMap")

    # Recursive Y-fork dichotomous branching (iconic Plumeria knuckle forks!)
    tips = []
    def grow_fork(p_start: Vector, dir_v: Vector, length: float, r_start: float, depth: int):
        p_mid = p_start + dir_v * (length * 0.52) + Vector((rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), 0.25))
        p_end = p_start + dir_v * length
        r_end = r_start * 0.72
        fl.add_tapered_tube(bm_bark, [tuple(p_start), tuple(p_mid), tuple(p_end)], [r_start, r_start * 0.84, r_end],
                            sides=4, flare_base=False, cap_top=True, bury_base=True)
        if depth >= 3:
            tips.append((p_end, dir_v))
            return
        n_kids = 3 if depth == 1 else 2
        ref = Vector((0, 0, 1)) if abs(dir_v.z) < 0.9 else Vector((1, 0, 0))
        u = dir_v.cross(ref).normalized()
        v = dir_v.cross(u).normalized()
        base_az = rng.uniform(0, 2.0 * math.pi)
        for k in range(n_kids):
            az = base_az + k * (2.0 * math.pi / n_kids) + rng.uniform(-0.3, 0.3)
            tilt = rng.uniform(0.42, 0.75)
            k_dir = (dir_v * math.cos(tilt) + (u * math.cos(az) + v * math.sin(az)) * math.sin(tilt) + Vector((0, 0, 0.22))).normalized()
            grow_fork(p_end - dir_v * 0.12, k_dir, length * rng.uniform(0.70, 0.85), r_end * 0.88, depth + 1)

    for idx_tr, (trunk_pts, trunk_rad, d0_specs) in enumerate(cfg["trunks"]):
        fl.add_tapered_tube(
            bm_bark, trunk_pts, trunk_rad, sides=6,
            flare_base=(idx_tr == 0), cap_top=True, bury_base=(idx_tr == 0),
        )
        p_top = Vector(trunk_pts[-1])
        for d0, l_min, l_max, r0 in d0_specs:
            grow_fork(p_top - Vector((0, 0, 0.25)), d0, rng.uniform(l_min, l_max), r0, 1)

    bmesh.ops.recalc_face_normals(bm_bark, faces=bm_bark.faces)
    m_bark = bpy.data.meshes.new("pohon_kamboja_bark"); bm_bark.to_mesh(m_bark); bm_bark.free()
    bark_obj = bpy.data.objects.new("pohon_kamboja_bark", m_bark); bpy.context.collection.objects.link(bark_obj)
    bark_obj.data.materials.append(make_kamboja_bark_mat("KMJ_Bark"))
    kl.select_only(bark_obj)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(42.0), island_margin=0.008); bpy.ops.object.mode_set(mode="OBJECT")

    # Terminal leaf + pale kamboja blossom spray rosettes at every branch end!
    n_cards = cfg["cards_per_tip"]
    len_lo, len_hi = cfg["card_len"]
    for idx_t, (pos_s, d_vec) in enumerate(tips):
        for k in range(n_cards):
            yaw_off = (k - (n_cards - 1) * 0.5) * (2.2 / max(1, n_cards - 1)) + rng.uniform(-0.22, 0.22)
            ca, sa = math.cos(yaw_off), math.sin(yaw_off)
            d_c = Vector((d_vec.x * ca - d_vec.y * sa, d_vec.x * sa + d_vec.y * ca, max(0.05, d_vec.z + rng.uniform(-0.1, 0.3)))).normalized()
            c_len = rng.uniform(len_lo, len_hi)
            fl.add_sprig_card(bm_leaf, uv_leaf, pos_s, d_c, c_len, c_len * 0.95, fold=0.18,
                              cell_idx=(idx_t + k) % 4, roll_rad=rng.uniform(-0.4, 0.4))

    cc = cfg["crown_center"]
    crown_center = Vector((cc[0] * STUD, cc[1] * STUD, cc[2] * STUD))
    m_leaf = bpy.data.meshes.new("pohon_kamboja_leaves"); bm_leaf.to_mesh(m_leaf); bm_leaf.free()
    for p in m_leaf.polygons:
        p.use_smooth = True
    leaf_obj = bpy.data.objects.new("pohon_kamboja_leaves", m_leaf); bpy.context.collection.objects.link(leaf_obj)
    leaf_tex = fl.generate_spray_atlas_pngs("kamboja", TEX_DIR, tex_size=1024)
    leaf_obj.data.materials.append(fl.make_cutout_leaf_material("KMJ_Leaves", leaf_tex))

    custom_nrms = []
    for l in m_leaf.loops:
        vco = m_leaf.vertices[l.vertex_index].co
        rad_n = (vco - crown_center)
        n = Vector((0, 0, 1)) if rad_n.length < 1e-5 else (rad_n.normalized() * 0.50 + Vector((0, 0, 1)) * 0.50).normalized()
        custom_nrms.append(n)
    m_leaf.normals_split_custom_set(custom_nrms)

    bc = bmesh.new(); bc.from_mesh(bark_obj.data)
    bark_tris = sum(len(f.verts) - 2 for f in bc.faces)
    nm = len([e for e in bc.edges if not e.is_manifold])
    isl, inv = kl._count_inverted_islands(bc); bc.free()
    assert nm == 0 and inv == 0, f"[{cfg['filename']}] bark nm={nm} inv={inv}"

    bl_c = bmesh.new(); bl_c.from_mesh(leaf_obj.data)
    leaf_tris = sum(len(f.verts) - 2 for f in bl_c.faces); bl_c.free()
    total_tris = bark_tris + leaf_tris
    print(f"KAMBOJA  [{cfg['filename']:30s}]: bark={bark_tris:4d} leaf={leaf_tris:4d} TOTAL={total_tris:4d}/1800 nm={nm} inv={inv}")
    assert total_tris <= 1800, f"[{cfg['filename']}] Combined tris {total_tris} > 1800!"

    kl.ensure_dir(TEX_DIR)
    bake_bark_to_pbr(bark_obj, cfg["tex_prefix"], tex_size=1024)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"; sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, cfg["filename"])
    bpy.ops.object.select_all(action="DESELECT")
    bark_obj.select_set(True); leaf_obj.select_set(True)
    bpy.context.view_layer.objects.active = bark_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")
    return glb_path


def build_all_kamboja(only=None):
    keys = [only] if only else list(KAMBOJA_VARIANTS.keys())
    for k in keys:
        build_pohon_kamboja(k)


if __name__ == "__main__":
    build_all_kamboja()
