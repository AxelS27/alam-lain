"""Desa Wening — 17. Pohon Beringin Family (4 Unique Sacred Banyan Variants).

Follows .agents/skills/lowpoly-tree-generation/SKILL.md:
- At least 4 distinct silhouettes per species, each exported as its own standalone GLB
  (never merged into multi-tree rows so MapBlockout placement stays natural per ground slope!).
- Variants:
  1) pohon_beringin_high.glb         — Hero Sacred Banyan (broad umbrella, 7 prop roots)
  2) pohon_beringin_leaning_high.glb — Arching/Leaning Roadside Banyan (swept one-sided canopy)
  3) pohon_beringin_tall_high.glb    — Tall Forest Canopy Giant (high fork, deep rim forest)
  4) pohon_beringin_young_high.glb   — Young Compact Village Banyan (no prop roots, yard-scale)

Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD) | Max tris <= 3,500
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


def make_banyan_bark_mat(name: str):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord"); geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep_p.inputs["Vector"])

    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4.5, 4.5, 1.2)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n_bk = nt.nodes.new("ShaderNodeTexNoise"); n_bk.inputs["Scale"].default_value = 3.2; n_bk.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], n_bk.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.20, kl.hex_to_linear("#2B251E")), (0.55, kl.hex_to_linear("#43392E")), (0.86, kl.hex_to_linear("#5B4E3F"))])
    nt.links.new(n_bk.outputs["Fac"], rc.inputs["Fac"])

    n_ms = nt.nodes.new("ShaderNodeTexNoise"); n_ms.inputs["Scale"].default_value = 1.6; n_ms.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_ms.inputs["Vector"])
    z_mr = nt.nodes.new("ShaderNodeMapRange"); z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = 0.0; z_mr.inputs["From Max"].default_value = 4.5 * STUD
    z_mr.inputs["To Min"].default_value = 0.85; z_mr.inputs["To Max"].default_value = 0.25
    nt.links.new(sep_p.outputs["Z"], z_mr.inputs["Value"])

    mul_m = nt.nodes.new("ShaderNodeMath"); mul_m.operation = "MULTIPLY"
    nt.links.new(sep_n.outputs["Z"], mul_m.inputs[0]); nt.links.new(z_mr.outputs["Result"], mul_m.inputs[1])
    mul_m2 = nt.nodes.new("ShaderNodeMath"); mul_m2.operation = "MULTIPLY"
    nt.links.new(mul_m.outputs["Value"], mul_m2.inputs[0]); nt.links.new(n_ms.outputs["Fac"], mul_m2.inputs[1])
    rm_m = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(rm_m.color_ramp, [(0.16, (0, 0, 0, 1)), (0.38, (0.85, 0.85, 0.85, 1))])
    nt.links.new(mul_m2.outputs["Value"], rm_m.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_m.outputs["Color"], mx.inputs["Factor"]); nt.links.new(rc.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear("#445229")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = 0.55
    r_ao = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(r_ao.color_ramp, [(0.0, (0.52, 0.52, 0.52, 1)), (0.85, (1, 1, 1, 1))])
    nt.links.new(ao.outputs["AO"], r_ao.inputs["Fac"])
    mx_ao = nt.nodes.new("ShaderNodeMix"); mx_ao.data_type = "RGBA"; mx_ao.blend_type = "MULTIPLY"; mx_ao.inputs["Factor"].default_value = 1.0
    nt.links.new(mx.outputs[2], mx_ao.inputs[6]); nt.links.new(r_ao.outputs["Color"], mx_ao.inputs[7])
    nt.links.new(mx_ao.outputs[2], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.50; bump.inputs["Distance"].default_value = 0.025
    nt.links.new(n_bk.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.91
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


VARIANTS = {
    "hero": {
        "out": "pohon_beringin_high.glb", "tex": "beringin_bark", "seed": 42,
        "trunk_h": 14.0, "trunk_r": 3.10, "lean_xy": (0.20, 0.25),
        "buttresses": 5, "n_scaff": 5, "reach": 15.6, "z_top": 22.8,
        "prop_roots": True, "aerial": True, "card_len": (7.0, 9.6), "crown_z": 23.0,
    },
    "leaning": {
        "out": "pohon_beringin_leaning_high.glb", "tex": "beringin_leaning_bark", "seed": 118,
        "trunk_h": 14.8, "trunk_r": 2.45, "lean_xy": (4.20, 1.10),
        "buttresses": 4, "n_scaff": 5, "reach": 15.2, "z_top": 23.8,
        "prop_roots": True, "aerial": True, "card_len": (6.6, 8.8), "crown_z": 24.0,
    },
    "tall": {
        "out": "pohon_beringin_tall_high.glb", "tex": "beringin_tall_bark", "seed": 256,
        "trunk_h": 21.5, "trunk_r": 2.35, "lean_xy": (-1.10, 0.70),
        "buttresses": 4, "n_scaff": 5, "reach": 13.5, "z_top": 32.5,
        "prop_roots": False, "aerial": True, "card_len": (6.8, 9.2), "crown_z": 31.5,
    },
    "young": {
        "out": "pohon_beringin_young_high.glb", "tex": "beringin_young_bark", "seed": 509,
        "trunk_h": 9.8, "trunk_r": 1.35, "lean_xy": (0.85, -0.55),
        "buttresses": 3, "n_scaff": 4, "reach": 9.2, "z_top": 17.5,
        "prop_roots": False, "aerial": False, "card_len": (4.8, 6.6), "crown_z": 16.5,
    },
}


def build_beringin_variant(cfg: dict, leaf_tex: dict):
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("BRG_") or mat.name.startswith("beringin"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    rng = random.Random(cfg["seed"])
    bm_bark = bmesh.new()
    bm_leaf = bmesh.new()
    uv_leaf = bm_leaf.loops.layers.uv.new("UVMap")

    th, tr = cfg["trunk_h"], cfg["trunk_r"]
    lx, ly = cfg["lean_xy"]
    trunk_pts = [
        (0.0, 0.0, 0.0),
        (lx * 0.25 + rng.uniform(-0.2, 0.2), ly * 0.25, th * 0.26),
        (lx * 0.62, ly * 0.62 + rng.uniform(-0.2, 0.2), th * 0.56),
        (lx * 0.88, ly * 0.88, th * 0.82),
        (lx, ly, th),
    ]
    trunk_rad = [tr, tr * 0.76, tr * 0.64, tr * 0.56, tr * 0.44]
    fl.add_tapered_tube(bm_bark, trunk_pts, trunk_rad, sides=6, flare_base=True, cap_top=True, bury_base=True)

    # Spreading buttress roots
    n_but = cfg["buttresses"]
    for r_i in range(n_but):
        az = r_i * (2.0 * math.pi / n_but) + rng.uniform(0.15, 0.55)
        ca, sa = math.cos(az), math.sin(az)
        sc_r = tr / 3.10
        r_pts = [
            (ca * 1.4 * sc_r, sa * 1.4 * sc_r, 3.0 * sc_r),
            (ca * 4.2 * sc_r, sa * 4.2 * sc_r, 1.2 * sc_r),
            (ca * 7.6 * sc_r, sa * 7.6 * sc_r, 0.35),
            (ca * 10.2 * sc_r, sa * 10.2 * sc_r, -0.75),
        ]
        fl.add_tapered_tube(bm_bark, r_pts, [0.95 * sc_r, 0.72 * sc_r, 0.50 * sc_r, 0.30 * sc_r],
                            sides=4, flare_base=False, cap_top=False, bury_base=True)

    crown_anchors = []
    n_sc = cfg["n_scaff"]
    p_top = Vector((lx, ly, th))
    for idx_sc in range(n_sc):
        az_sc = idx_sc * (2.0 * math.pi / n_sc) + rng.uniform(-0.18, 0.18)
        # Lean variant pushes scaffold reach stronger along lean direction
        bias_r = 1.0 + (0.28 * (math.cos(az_sc) * lx + math.sin(az_sc) * ly) / max(1.0, math.hypot(lx, ly))) if math.hypot(lx, ly) > 1.5 else 1.0
        ca, sa = math.cos(az_sc), math.sin(az_sc)
        reach = cfg["reach"] * rng.uniform(0.90, 1.10) * bias_r
        z_start = th * rng.uniform(0.76, 0.90)
        z_top = cfg["z_top"] + rng.uniform(-1.4, 1.6)
        r_start = tr * 0.40

        p0 = Vector((lx * 0.8 + ca * 0.5, ly * 0.8 + sa * 0.5, z_start - 0.8))
        p1 = p0 + Vector((ca * (reach * 0.38), sa * (reach * 0.38), (z_top - z_start) * 0.35))
        p2 = p0 + Vector((ca * (reach * 0.76), sa * (reach * 0.76), (z_top - z_start) * 0.82))
        p3 = p0 + Vector((ca * reach, sa * reach, (z_top - z_start)))
        fl.add_tapered_tube(bm_bark, [tuple(p0), tuple(p1), tuple(p2), tuple(p3)],
                            [r_start, r_start * 0.72, r_start * 0.48, 0.20], sides=4, flare_base=False, cap_top=True, bury_base=True)
        crown_anchors.append((p3, (p3 - p2).normalized(), 1))

        for k_sub in range(3):
            t_fork = 0.42 + k_sub * 0.24
            fk_pt = p0.lerp(p3, t_fork)
            sub_az = az_sc + (-0.60 if k_sub == 0 else (+0.60 if k_sub == 1 else rng.uniform(-0.18, 0.18)))
            c2, s2 = math.cos(sub_az), math.sin(sub_az)
            sub_len = (cfg["reach"] * 0.56) * rng.uniform(0.85, 1.15)
            z_up = rng.uniform(2.5, 5.5)
            sp1 = fk_pt + Vector((c2 * sub_len * 0.52, s2 * sub_len * 0.52, z_up * 0.6))
            sp2 = fk_pt + Vector((c2 * sub_len, s2 * sub_len, z_up))
            fl.add_tapered_tube(bm_bark, [tuple(fk_pt), tuple(sp1), tuple(sp2)], [0.44, 0.28, 0.12],
                                sides=4, flare_base=False, cap_top=True, bury_base=True)
            crown_anchors.append((sp2, (sp2 - sp1).normalized(), 2))
            crown_anchors.append((sp1, (sp1 - fk_pt).normalized(), 2))

            for tw in (-1, 1):
                tw_az = sub_az + tw * rng.uniform(0.45, 0.82)
                tw_dir = Vector((math.cos(tw_az), math.sin(tw_az), rng.uniform(0.18, 0.46))).normalized()
                tw_root = sp1.lerp(sp2, 0.55)
                tw_tip = tw_root + tw_dir * (cfg["reach"] * 0.30)
                fl.add_tapered_tube(bm_bark, [tuple(tw_root), tuple(tw_tip)], [0.15, 0.06],
                                    sides=4, flare_base=False, cap_top=True, bury_base=True)
                crown_anchors.append((tw_tip, tw_dir, 3))
                crown_anchors.append((tw_root.lerp(tw_tip, 0.55), tw_dir, 3))

        if cfg["prop_roots"] and idx_sc in (0, 2, 4):
            pr_start = p1.lerp(p2, 0.62)
            for p_i in range(2 if idx_sc in (0, 2) else 1):
                ox, oy = rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9)
                fl.add_tapered_tube(bm_bark, [
                    (pr_start.x + ox, pr_start.y + oy, pr_start.z),
                    (pr_start.x + ox * 1.3 + rng.uniform(-0.4, 0.4), pr_start.y + oy * 1.3, pr_start.z * 0.48),
                    (pr_start.x + ox * 1.5, pr_start.y + oy * 1.5, -0.85),
                ], [0.32, 0.28, 0.34], sides=4, flare_base=False, cap_top=True, bury_base=True)

        if cfg["aerial"]:
            for _ in range(2):
                hx, hy = p2.x + rng.uniform(-1.3, 1.3), p2.y + rng.uniform(-1.3, 1.3)
                hz_bot = max(12.2, p2.z - rng.uniform(6.5, 9.5))
                fl.add_tapered_tube(bm_bark, [(hx, hy, p2.z), (hx + rng.uniform(-0.25, 0.25), hy + rng.uniform(-0.25, 0.25), hz_bot)],
                                    [0.14, 0.06], sides=4, flare_base=False, cap_top=True, bury_base=True)

    # Central upper crown leader boughs
    n_top = 4 if n_sc >= 5 else 3
    for c_i in range(n_top):
        c_az = c_i * (2.0 * math.pi / n_top) + 0.4
        c_p0 = p_top - Vector((0, 0, 0.5))
        c_p1 = p_top + Vector((math.cos(c_az) * (cfg["reach"] * 0.28), math.sin(c_az) * (cfg["reach"] * 0.28), 7.5))
        c_p2 = p_top + Vector((math.cos(c_az) * (cfg["reach"] * 0.50), math.sin(c_az) * (cfg["reach"] * 0.50), 13.5))
        c_p3 = p_top + Vector((math.cos(c_az) * (cfg["reach"] * 0.24), math.sin(c_az) * (cfg["reach"] * 0.24), 16.5))
        fl.add_tapered_tube(bm_bark, [tuple(c_p0), tuple(c_p1), tuple(c_p2)], [tr * 0.28, 0.46, 0.14],
                            sides=4, flare_base=False, cap_top=True, bury_base=True)
        fl.add_tapered_tube(bm_bark, [tuple(c_p1), tuple(c_p3)], [0.38, 0.12], sides=4, flare_base=False, cap_top=True, bury_base=True)
        crown_anchors.append((c_p2, (c_p2 - c_p1).normalized(), 2))
        crown_anchors.append((c_p3, (c_p3 - c_p1).normalized(), 2))
        crown_anchors.append((c_p1, Vector((math.cos(c_az), math.sin(c_az), 0.7)).normalized(), 2))

    bmesh.ops.recalc_face_normals(bm_bark, faces=bm_bark.faces)
    m_bark = bpy.data.meshes.new("pohon_beringin_bark"); bm_bark.to_mesh(m_bark); bm_bark.free()
    bark_obj = bpy.data.objects.new("pohon_beringin_bark", m_bark); bpy.context.collection.objects.link(bark_obj)
    bark_obj.data.materials.append(make_banyan_bark_mat("BRG_Bark"))
    kl.select_only(bark_obj)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(42.0), island_margin=0.008); bpy.ops.object.mode_set(mode="OBJECT")

    c_lo, c_hi = cfg["card_len"]
    for idx_a, (pos_s, d_vec, depth) in enumerate(crown_anchors):
        n_c = 4 if depth >= 2 else 3
        for k in range(n_c):
            yaw_off = (k - (n_c - 1) * 0.5) * 0.75 + rng.uniform(-0.22, 0.22)
            ca, sa = math.cos(yaw_off), math.sin(yaw_off)
            dx_rot = Vector((d_vec.x * ca - d_vec.y * sa, d_vec.x * sa + d_vec.y * ca, max(-0.25, d_vec.z + rng.uniform(-0.25, 0.35)))).normalized()
            c_len = rng.uniform(c_lo, c_hi)
            fl.add_sprig_card(bm_leaf, uv_leaf, pos_s, dx_rot, c_len, c_len * rng.uniform(0.92, 1.08), fold=0.18,
                              cell_idx=(idx_a + k) % 4, roll_rad=rng.uniform(-0.55, 0.55))

    crown_center = Vector((lx * STUD, ly * STUD, cfg["crown_z"] * STUD))
    m_leaf = bpy.data.meshes.new("pohon_beringin_leaves"); bm_leaf.to_mesh(m_leaf); bm_leaf.free()
    for p in m_leaf.polygons:
        p.use_smooth = True
    leaf_obj = bpy.data.objects.new("pohon_beringin_leaves", m_leaf); bpy.context.collection.objects.link(leaf_obj)
    leaf_obj.data.materials.append(fl.make_cutout_leaf_material("BRG_Leaves", leaf_tex))

    custom_nrms = []
    for l in m_leaf.loops:
        vco = m_leaf.vertices[l.vertex_index].co
        rad_n = (vco - crown_center)
        n = Vector((0, 0, 1)) if rad_n.length < 1e-5 else (rad_n.normalized() * 0.55 + Vector((0, 0, 1)) * 0.45).normalized()
        custom_nrms.append(n)
    m_leaf.normals_split_custom_set(custom_nrms)

    bc = bmesh.new(); bc.from_mesh(bark_obj.data)
    bark_tris = sum(len(f.verts) - 2 for f in bc.faces)
    nm = len([e for e in bc.edges if not e.is_manifold])
    isl, inv = kl._count_inverted_islands(bc); bc.free()
    assert nm == 0 and inv == 0, f"[{cfg['out']}] nm={nm} inv={inv}"

    bl_c = bmesh.new(); bl_c.from_mesh(leaf_obj.data)
    leaf_tris = sum(len(f.verts) - 2 for f in bl_c.faces); bl_c.free()
    total_tris = bark_tris + leaf_tris
    print(f"BERINGIN [{cfg['out']:30s}]: bark={bark_tris:4d} leaf={leaf_tris:4d} TOTAL={total_tris:4d}/3500 nm={nm} inv={inv}")
    assert total_tris <= 3500

    kl.ensure_dir(TEX_DIR)
    bake_bark_to_pbr(bark_obj, cfg["tex"], tex_size=1024)

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, cfg["out"])
    bpy.ops.object.select_all(action="DESELECT")
    bark_obj.select_set(True); leaf_obj.select_set(True)
    bpy.context.view_layer.objects.active = bark_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")


def build_all_beringin(only=None):
    leaf_tex = fl.generate_spray_atlas_pngs("banyan", TEX_DIR, tex_size=1024)
    keys = [only] if only else list(VARIANTS.keys())
    for k in keys:
        build_beringin_variant(VARIANTS[k], leaf_tex)


if __name__ == "__main__":
    build_all_beringin()
