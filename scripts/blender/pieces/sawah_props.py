"""Desa Wening — 22. Sawah Props & Crop Cluster Kit (Zone 4 Rice Field Upgrades).

Reference: docs/concept/zone4_sungai_jembatan_sawah.jpg (left side terraced paddies)
Builds 5 lightweight, game-ready GLB assets in build/meshes/:
1. padi_rumpun_high.glb        — 4x3 cluster patch (~15x12.5x3.8 studs) of 12 flooded young-emerald
                                 rice tufts using an open botanical RGBA spray atlas (144 tris).
2. padi_rumpun_golden_high.glb — 4x3 cluster patch of maturing olive-gold harvest rice tufts w/
                                 nodding rice grain panicles (144 tris).
3. orang_sawah_high.glb        — Traditional Javanese scarecrow w/ bamboo cross-post, faded
                                 ragged kain tunic, straw wrist bundles & woven conical caping hat.
4. jerami_tumpuk_high.glb      — Sculpted conical rice straw stack (Tumpukan Jerami) around
                                 central bamboo stake w/ -0.45 stud buried skirt.
5. pancuran_bambu_high.glb     — Tied bamboo X-frame irrigation spout (Pancuran Bambu) carrying
                                 water across terraced paddy bunds.
"""

import math
import os
import random
import sys
import numpy as np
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


def reset_working_scene():
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("SWP_"):
            bpy.data.materials.remove(mat)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def make_padi_atlas(variant: str = "green", tex_size: int = 1024):
    """Generate crisp 2x2 botanical open-spray flooded rice tuft RGBA atlas + roughness + normal."""
    os.makedirs(TEX_DIR, exist_ok=True)
    half = tex_size // 2
    atlas_rgba = np.zeros((tex_size, tex_size, 4), dtype=np.float32)
    atlas_nrm = np.zeros((tex_size, tex_size, 3), dtype=np.float32)
    atlas_nrm[..., 0] = 0.5; atlas_nrm[..., 1] = 0.5; atlas_nrm[..., 2] = 1.0
    atlas_rgh = np.full((tex_size, tex_size), 0.88, dtype=np.float32)

    gy_c, gx_c = np.mgrid[0:half, 0:half].astype(np.float32)

    if variant == "gold":
        c_base = np.array(fl.hex_rgb01("#374A2B"), dtype=np.float32)
        c_mid = np.array(fl.hex_rgb01("#667638"), dtype=np.float32)
        c_tip = np.array(fl.hex_rgb01("#9D8B49"), dtype=np.float32)
        c_grain = np.array(fl.hex_rgb01("#BA9F55"), dtype=np.float32)
    else:
        c_base = np.array(fl.hex_rgb01("#243C22"), dtype=np.float32)
        c_mid = np.array(fl.hex_rgb01("#3D5B32"), dtype=np.float32)
        c_tip = np.array(fl.hex_rgb01("#5D7D44"), dtype=np.float32)
        c_grain = np.array(fl.hex_rgb01("#7E8E4C"), dtype=np.float32)

    for cell_idx in range(4):
        rng = random.Random(710 + cell_idx * 97 + (111 if variant == "gold" else 0))
        cell_rgb = np.zeros((half, half, 3), dtype=np.float32)
        cell_a = np.zeros((half, half), dtype=np.float32)
        cell_nx = np.zeros((half, half), dtype=np.float32)
        cell_ny = np.zeros((half, half), dtype=np.float32)

        def paint_arch_blade(x0, y0, angle, length, curve_dir, width0, draw_panicle=False):
            # Parameterize arching slender curved grass blade over 14 segments
            pts = []
            for s in range(15):
                t = s / 14.0
                a_t = angle + curve_dir * (t ** 1.45) * 0.92
                if s == 0:
                    pts.append((x0, y0))
                else:
                    step = length / 14.0
                    px, py = pts[-1]
                    pts.append((min(half - 24.0, max(24.0, px + math.cos(a_t) * step)),
                                min(half - 24.0, max(6.0, py + math.sin(a_t) * step))))
            for s in range(len(pts) - 1):
                t0 = s / 14.0
                r0 = width0 * (1.0 - 0.86 * (t0 ** 1.15))
                r1 = width0 * (1.0 - 0.86 * (((s + 1) / 14.0) ** 1.15))
                sdf, tl = fl._draw_capsule_sdf(gx_c, gy_c, pts[s], pts[s + 1], r0, r1)
                m = np.clip(1.0 - sdf * 1.4, 0.0, 1.0)
                tf = np.clip(t0 + tl / 14.0, 0.0, 1.0)
                col = np.where(tf[..., None] < 0.45,
                               c_base[None, None, :] * (1.0 - tf[..., None] / 0.45) + c_mid[None, None, :] * (tf[..., None] / 0.45),
                               c_mid[None, None, :] * (1.0 - (tf[..., None] - 0.45) / 0.55) + c_tip[None, None, :] * ((tf[..., None] - 0.45) / 0.55))
                col = col * (0.86 + 0.14 * rng.random())
                vis = m > 0.08
                cell_rgb[vis] = col[vis]
                cell_a[vis] = np.maximum(cell_a[vis], m[vis])
                cell_nx[vis] = curve_dir * 0.18
                cell_ny[vis] = 0.22
            if draw_panicle:
                # Tiny golden rice seed beads nodding near tip of blade!
                for g_i in range(6):
                    frac = 0.65 + 0.34 * (g_i / 5.0)
                    pi = min(len(pts) - 1, int(frac * (len(pts) - 1)))
                    px, py = pts[pi]
                    sdf_g = np.sqrt((gx_c - (px + curve_dir * 4.0)) ** 2 + (gy_c - (py - 3.0)) ** 2) - 4.2
                    mg = np.clip(1.0 - sdf_g * 1.3, 0.0, 1.0)
                    vg = mg > 0.1
                    cell_rgb[vg] = c_grain * (0.9 + 0.12 * rng.random())
                    cell_a[vg] = np.maximum(cell_a[vg], mg[vg])

        cx0 = half * 0.5
        # Paint 14 lush arching rice blades fanning out smoothly without hitting quadrant borders!
        for b_i in range(14):
            spread = (b_i - 6.5) / 6.5
            x_root = cx0 + spread * rng.uniform(7, 14)
            base_ang = math.pi * 0.5 - spread * rng.uniform(0.22, 0.36) + rng.uniform(-0.06, 0.06)
            curve = -spread * rng.uniform(0.32, 0.52)
            bl_len = half * rng.uniform(0.62, 0.86)
            draw_g = (variant == "gold" and b_i % 2 == 0) or (variant == "green" and b_i % 5 == 0)
            paint_arch_blade(x_root, 8.0, base_ang, bl_len, curve, rng.uniform(4.8, 7.2), draw_panicle=draw_g)

        row, col_i = cell_idx // 2, cell_idx % 2
        y0, x0 = row * half, col_i * half
        cell_rgba = fl._dilate_rgba_edges(np.dstack([cell_rgb, cell_a]), iters=8)
        atlas_rgba[y0:y0 + half, x0:x0 + half] = cell_rgba
        atlas_nrm[y0:y0 + half, x0:x0 + half, 0] = 0.5 + cell_nx * 0.5
        atlas_nrm[y0:y0 + half, x0:x0 + half, 1] = 0.5 + cell_ny * 0.5
        atlas_rgh[y0:y0 + half, x0:x0 + half] = 0.84

    def save_im(nm, flat, cs, alpha):
        old = bpy.data.images.get(nm)
        if old: bpy.data.images.remove(old)
        im = bpy.data.images.new(nm, width=tex_size, height=tex_size, alpha=alpha)
        im.colorspace_settings.name = cs
        im.pixels.foreach_set(flat)
        p = os.path.join(TEX_DIR, f"{nm}.png")
        im.filepath_raw = p; im.file_format = "PNG"; im.save()
        return p

    return {
        "color": save_im(f"padi_{variant}_leaves_color", atlas_rgba.ravel(), "sRGB", True),
        "roughness": save_im(f"padi_{variant}_leaves_roughness", np.dstack([atlas_rgh, atlas_rgh, atlas_rgh, np.ones_like(atlas_rgh)]).ravel(), "Non-Color", False),
        "normal": save_im(f"padi_{variant}_leaves_normal", np.dstack([atlas_nrm[..., 0], atlas_nrm[..., 1], atlas_nrm[..., 2], np.ones_like(atlas_rgh)]).ravel(), "Non-Color", False),
    }


def add_padi_tuft_card(bm, uv_layer, base_pt_s, yaw_rad, w_s, h_s, cell_idx=0):
    """Vertical V-folded slightly leaned botanical rice tuft card grounded at base_pt_s."""
    col = cell_idx % 2
    row = cell_idx // 2
    u0, u1 = col * 0.5 + 0.008, (col + 1) * 0.5 - 0.008
    v0, v1 = 1.0 - (row + 1) * 0.5 + 0.008, 1.0 - row * 0.5 - 0.008
    um = (u0 + u1) * 0.5

    p0 = Vector(base_pt_s) * STUD
    right = Vector((math.cos(yaw_rad), math.sin(yaw_rad), 0.0))
    fwd = Vector((-math.sin(yaw_rad), math.cos(yaw_rad), 0.0))
    up = Vector((0.0, 0.0, 1.0))

    hw = w_s * 0.5 * STUD
    hh = h_s * STUD
    fold = hw * 0.24
    # 6 vertices (base L, M, R + top L, M, R leaned slightly forward by fold)
    v_bl = bm.verts.new(p0 - right * hw - fwd * fold)
    v_bm = bm.verts.new(p0 + fwd * (fold * 0.4))
    v_br = bm.verts.new(p0 + right * hw - fwd * fold)
    v_tl = bm.verts.new(p0 - right * (hw * 1.15) - fwd * (fold * 1.2) + up * hh)
    v_tm = bm.verts.new(p0 + fwd * (fold * 0.7) + up * hh)
    v_tr = bm.verts.new(p0 + right * (hw * 1.15) - fwd * (fold * 1.2) + up * hh)

    f1 = bm.faces.new([v_bl, v_bm, v_tm, v_tl])
    f2 = bm.faces.new([v_bm, v_br, v_tr, v_tm])
    for loop, uv in zip(f1.loops, [(u0, v0), (um, v0), (um, v1), (u0, v1)]):
        loop[uv_layer].uv = uv
    for loop, uv in zip(f2.loops, [(um, v0), (u1, v0), (u1, v1), (um, v1)]):
        loop[uv_layer].uv = uv


def build_padi_cluster(variant: str = "green"):
    reset_working_scene()
    fname = "padi_rumpun_high.glb" if variant == "green" else "padi_rumpun_golden_high.glb"
    rng = random.Random(440 if variant == "green" else 550)

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    # 4x3 staggered planted rice rows (~14.5 x 11.5 stud footprint!)
    row_x = [-5.4, -1.8, +1.8, +5.4]
    row_y = [-4.0, 0.0, +4.0]
    idx = 0
    for iy, ry in enumerate(row_y):
        for ix, rx in enumerate(row_x):
            idx += 1
            jx = rx + (0.6 if iy % 2 == 1 else -0.3) + rng.uniform(-0.45, 0.45)
            jy = ry + rng.uniform(-0.45, 0.45)
            h_s = rng.uniform(3.4, 4.3) if variant == "green" else rng.uniform(3.8, 4.8)
            w_s = h_s * rng.uniform(0.95, 1.12)
            base_yaw = rng.uniform(0, math.pi)
            # 2 crossed V-folded spray cards (90° offset) per rice tuft -> lush 3D volume at 8 tris/tuft!
            for c_i in range(2):
                add_padi_tuft_card(
                    bm, uv_layer,
                    (jx, jy, -0.35),
                    base_yaw + c_i * (math.pi * 0.5) + rng.uniform(-0.2, 0.2),
                    w_s, h_s, cell_idx=(idx + c_i) % 4,
                )

    m = bpy.data.meshes.new(f"padi_{variant}_leaves")
    bm.to_mesh(m); bm.free()
    for p in m.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(f"padi_{variant}_leaves", m)
    bpy.context.collection.objects.link(obj)
    tex = make_padi_atlas(variant, tex_size=1024)
    obj.data.materials.append(fl.make_cutout_leaf_material(f"SWP_Padi_{variant}", tex))

    # Upward+outward soft proxy normals for velvet soft paddy shading
    center = Vector((0.0, 0.0, 0.4))
    nrms = []
    for l in m.loops:
        vco = m.vertices[l.vertex_index].co
        d = (vco - center)
        nrms.append((d.normalized() * 0.30 + Vector((0, 0, 1)) * 0.70).normalized())
    m.normals_split_custom_set(nrms)

    bc = bmesh.new(); bc.from_mesh(obj.data)
    tris = sum(len(f.verts) - 2 for f in bc.faces); bc.free()
    print(f"SAWAH [{fname:28s}]: tris={tris:4d}/400")
    assert tris <= 400

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, fname)
    kl.select_only(obj)
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")
    return glb_path


# ---------------------------------------------------------------------------
# Procedural Baking Helpers for Solid Sawah Props
# ---------------------------------------------------------------------------
def bake_prop_pbr(obj, tex_prefix, tex_size=512):
    kl.ensure_dir(TEX_DIR)
    col_p = os.path.join(TEX_DIR, f"{tex_prefix}_color.png")
    rgh_p = os.path.join(TEX_DIR, f"{tex_prefix}_roughness.png")
    nrm_p = os.path.join(TEX_DIR, f"{tex_prefix}_normal.png")

    def nimg(nm, cs):
        old = bpy.data.images.get(nm)
        if old: bpy.data.images.remove(old)
        im = bpy.data.images.new(nm, width=tex_size, height=tex_size, alpha=False)
        im.colorspace_settings.name = cs
        return im

    ic, ir, inrm = nimg(f"{tex_prefix}_C", "sRGB"), nimg(f"{tex_prefix}_R", "Non-Color"), nimg(f"{tex_prefix}_N", "Non-Color")
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.use_denoising = True
    try: sc.cycles.device = "GPU"
    except Exception: sc.cycles.device = "CPU"
    sc.render.bake.use_pass_direct = False; sc.render.bake.use_pass_indirect = False; sc.render.bake.use_pass_color = True
    sc.render.bake.margin = 6

    for mat in obj.data.materials:
        if mat and mat.use_nodes:
            nt = mat.node_tree
            if not any(n.type == "TEX_IMAGE" for n in nt.nodes):
                n = nt.nodes.new("ShaderNodeTexImage"); n.name = "BakeTarget"

    kl.select_only(obj)
    for btype, im, path in [("DIFFUSE", ic, col_p), ("ROUGHNESS", ir, rgh_p), ("NORMAL", inrm, nrm_p)]:
        for mat in obj.data.materials:
            for n in mat.node_tree.nodes:
                if n.name == "BakeTarget":
                    n.image = im; mat.node_tree.nodes.active = n
        bpy.ops.object.bake(type=btype)
        im.filepath_raw = path; im.file_format = "PNG"; im.save()

    bmat = bpy.data.materials.new(f"SWP_{tex_prefix}_Baked")
    bmat.use_nodes = True; nt = bmat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    for p, cs, slot in [(col_p, "sRGB", "Base Color"), (rgh_p, "Non-Color", "Roughness")]:
        im = bpy.data.images.load(p, check_existing=True); im.colorspace_settings.name = cs
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; nt.links.new(tx.outputs["Color"], bsdf.inputs[slot])
    im_n = bpy.data.images.load(nrm_p, check_existing=True); im_n.colorspace_settings.name = "Non-Color"
    txn = nt.nodes.new("ShaderNodeTexImage"); txn.image = im_n
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(txn.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])
    obj.data.materials.clear(); obj.data.materials.append(bmat)


def make_noise_mat(name, hi, mid, lo, scale=(8.0, 8.0, 8.0), rough=0.92, bump_str=0.35):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough; bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 2.6; ns.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.2, kl.hex_rgb_linear(lo) if hasattr(kl, "hex_rgb_linear") else kl.hex_to_linear(lo)),
                                   (0.55, kl.hex_to_linear(mid)), (0.88, kl.hex_to_linear(hi))])
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = 0.35
    ramp_ao = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(ramp_ao.color_ramp, [(0.0, (0.58, 0.58, 0.58, 1)), (0.85, (1, 1, 1, 1))])
    nt.links.new(ao.outputs["AO"], ramp_ao.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    nt.links.new(rc.outputs["Color"], mx.inputs[6]); nt.links.new(ramp_ao.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
    bm_n = nt.nodes.new("ShaderNodeBump"); bm_n.inputs["Strength"].default_value = bump_str; bm_n.inputs["Distance"].default_value = 0.02
    nt.links.new(ns.outputs["Fac"], bm_n.inputs["Height"]); nt.links.new(bm_n.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_noise_mat_clean(name, hi, mid, lo, scale=(8.0, 8.0, 8.0), rough=0.92, bump_str=0.35):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough; bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 2.6; ns.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.2, kl.hex_to_linear(lo)), (0.55, kl.hex_to_linear(mid)), (0.88, kl.hex_to_linear(hi))])
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = 0.35
    ramp_ao = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(ramp_ao.color_ramp, [(0.0, (0.58, 0.58, 0.58, 1)), (0.85, (1, 1, 1, 1))])
    nt.links.new(ao.outputs["AO"], ramp_ao.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    nt.links.new(rc.outputs["Color"], mx.inputs[6]); nt.links.new(ramp_ao.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
    bm_n = nt.nodes.new("ShaderNodeBump"); bm_n.inputs["Strength"].default_value = bump_str; bm_n.inputs["Distance"].default_value = 0.02
    nt.links.new(ns.outputs["Fac"], bm_n.inputs["Height"]); nt.links.new(bm_n.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_orang_sawah():
    """Traditional Central Java Scarecrow (Orang-Orangan Sawah) w/ caping hat & faded tunic."""
    reset_working_scene()
    mats = [
        make_noise_mat_clean("SWP_ScareBamboo", "#786949", "#5C4E34", "#3E3422", (6, 6, 1.5), 0.88, 0.35),
        make_noise_mat_clean("SWP_ScareCloth", "#535C63", "#3D454B", "#2B3136", (4, 4, 4), 0.94, 0.45),
        make_noise_mat_clean("SWP_ScareCaping", "#A68F5E", "#8A7449", "#695634", (14, 14, 4), 0.92, 0.48),
        make_noise_mat_clean("SWP_ScareStraw", "#BAA366", "#9A834D", "#756135", (5, 5, 16), 0.94, 0.50),
        make_noise_mat_clean("SWP_ScareIjuk", "#2E2720", "#1F1A15", "#14100D", (8, 8, 8), 0.96, 0.40),
    ]
    bm = bmesh.new()
    # Slightly leaning vertical bamboo pole w/ buried skirt
    fl.add_tapered_tube(bm, [(0.0, 0.0, 0.0), (0.15, 0.05, 4.5), (-0.1, 0.0, 9.2)], [0.24, 0.21, 0.16], sides=6, flare_base=True, mat_index=0)
    # Cross-bar shoulder pole tilted jauntily
    fl.add_tapered_tube(bm, [(-3.4, 0.0, 6.25), (0.0, 0.05, 6.45), (3.4, -0.05, 6.05)], [0.13, 0.17, 0.13], sides=6, flare_base=False, mat_index=0)
    # Ragged tattered cloth tunic torso & draped sleeves
    kl.add_box(bm, (2.2, 1.15, 3.3), (0.0, 0.0, 5.10), rot_euler=(0.0, math.radians(3), 0.0), mat_index=1)
    kl.add_box(bm, (2.4, 0.88, 1.05), (-1.9, 0.0, 6.20), rot_euler=(0.0, math.radians(-5), 0.0), mat_index=1)
    kl.add_box(bm, (2.4, 0.88, 1.05), (1.9, 0.0, 6.02), rot_euler=(0.0, math.radians(6), 0.0), mat_index=1)
    # Burlap stuffed straw head + ijuk waist/neck lashings
    kl.add_box(bm, (1.25, 1.25, 1.35), (-0.05, 0.0, 7.60), rot_euler=(math.radians(5), math.radians(-8), 0.0), mat_index=3)
    kl.add_box(bm, (2.30, 1.25, 0.35), (0.0, 0.0, 4.05), mat_index=4)
    kl.add_box(bm, (0.95, 0.95, 0.32), (0.0, 0.0, 6.90), mat_index=4)
    # Straw fringe tufts poking out from left/right sleeves & waist hem
    for sx, sz in [(-3.1, 5.85), (3.1, 5.65), (-0.55, 3.25), (0.55, 3.25)]:
        fl.add_tapered_tube(bm, [(sx, 0.0, sz), (sx * 1.04, 0.05, sz - 0.95)], [0.34, 0.52], sides=6, flare_base=False, mat_index=3)
    # Iconic conical Javanese bamboo Caping farmer's hat atop head!
    layers = 8
    top_p = Vector((-0.05 * STUD, -0.05 * STUD, 9.65 * STUD))
    mid_ring = []
    rim_ring = []
    in_ring = []
    for i in range(layers):
        a = 2.0 * math.pi * i / layers
        rx = math.cos(a) * 2.45 * STUD
        ry = math.sin(a) * 2.45 * STUD
        wob = 0.08 * math.sin(a * 3.0) * STUD
        rim_ring.append(bm.verts.new((rx - 0.05 * STUD, ry, 8.05 * STUD + wob)))
        mid_ring.append(bm.verts.new((rx * 0.48 - 0.05 * STUD, ry * 0.48, 8.85 * STUD + wob * 0.4)))
        in_ring.append(bm.verts.new((rx * 0.86 - 0.05 * STUD, ry * 0.86, 7.95 * STUD + wob)))
    v_top = bm.verts.new(top_p)
    v_in = bm.verts.new((-0.05 * STUD, 0.0, 8.35 * STUD))
    hat_faces = []
    for i in range(layers):
        j = (i + 1) % layers
        hat_faces.append(bm.faces.new([mid_ring[i], mid_ring[j], v_top]))
        hat_faces.append(bm.faces.new([rim_ring[i], rim_ring[j], mid_ring[j], mid_ring[i]]))
        hat_faces.append(bm.faces.new([in_ring[i], rim_ring[i], rim_ring[j], in_ring[j]]))
        hat_faces.append(bm.faces.new([v_in, in_ring[i], in_ring[j]]))
    for f in hat_faces:
        f.material_index = 2

    obj = kl.finalize_mesh("orang_sawah_high", bm, mats, island_margin=0.015)
    meta = kl.validate_piece(obj, max_tris=1100, require_closed=True)
    print(f"SAWAH [orang_sawah_high.glb        ]: tris={meta['triangles']:4d}/1100 nm={meta['nonManifoldEdges']} inv={meta['invertedIslands']}")
    bake_prop_pbr(obj, "orang_sawah", tex_size=512)
    glb_path = os.path.join(MESH_DIR, "orang_sawah_high.glb")
    kl.select_only(obj)
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")
    return glb_path


def build_jerami_tumpuk():
    """Organic conical golden-tan Rice Straw Stack (Tumpukan Jerami) w/ center pole."""
    reset_working_scene()
    mats = [
        make_noise_mat_clean("SWP_JeramiStraw", "#AD9658", "#8C7640", "#68552A", (12, 12, 2.5), 0.94, 0.55),
        make_noise_mat_clean("SWP_JeramiPole", "#5C4D34", "#473B27", "#33291B", (6, 6, 1.5), 0.90, 0.35),
    ]
    bm = bmesh.new()
    fl.add_tapered_tube(bm, [(0.0, 0.0, 0.0), (0.08, -0.05, 5.8)], [0.22, 0.14], sides=6, flare_base=True, mat_index=1)

    # Organic sculpted straw dome with fluted straw bundle ridges & -0.45 stud skirt
    sides = 10
    z_rings = [(-0.45, 4.10), (0.45, 4.35), (1.85, 3.70), (3.30, 2.45), (4.45, 1.15), (4.95, 0.32)]
    rings = []
    for ri, (zs, rad_s) in enumerate(z_rings):
        ring = []
        for s in range(sides):
            a = 2.0 * math.pi * s / sides + ri * 0.14
            flute = 1.0 + 0.10 * math.sin(a * 5.0 + ri * 1.1)
            ring.append(bm.verts.new((math.cos(a) * rad_s * flute * STUD, math.sin(a) * rad_s * flute * STUD, zs * STUD)))
        rings.append(ring)
    faces = [bm.faces.new(rings[0][::-1]), bm.faces.new(rings[-1])]
    for ri in range(len(rings) - 1):
        for s in range(sides):
            sn = (s + 1) % sides
            faces.append(bm.faces.new([rings[ri][s], rings[ri][sn], rings[ri + 1][sn], rings[ri + 1][s]]))
    for f in faces:
        f.material_index = 0

    obj = kl.finalize_mesh("jerami_tumpuk_high", bm, mats, island_margin=0.015)
    meta = kl.validate_piece(obj, max_tris=700, require_closed=True)
    print(f"SAWAH [jerami_tumpuk_high.glb      ]: tris={meta['triangles']:4d}/700 nm={meta['nonManifoldEdges']} inv={meta['invertedIslands']}")
    bake_prop_pbr(obj, "jerami_tumpuk", tex_size=512)
    glb_path = os.path.join(MESH_DIR, "jerami_tumpuk_high.glb")
    kl.select_only(obj)
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")
    return glb_path


def build_pancuran_bambu():
    """Terraced Bamboo Irrigation Spout (Pancuran Air Bambu) crossing paddy steps."""
    reset_working_scene()
    mats = [
        make_noise_mat_clean("SWP_PancuranBamboo", "#687347", "#4F5A34", "#384124", (10, 2, 2), 0.87, 0.35),
        make_noise_mat_clean("SWP_PancuranIjuk", "#28221B", "#1C1712", "#120F0B", (8, 8, 8), 0.96, 0.40),
    ]
    bm = bmesh.new()
    # Two X-frame bamboo tripod support legs
    fl.add_tapered_tube(bm, [(-1.25, -1.6, 0.0), (0.15, -1.6, 3.25)], [0.22, 0.16], sides=6, flare_base=True, mat_index=0)
    fl.add_tapered_tube(bm, [(+1.25, -1.6, 0.0), (-0.15, -1.6, 3.25)], [0.22, 0.16], sides=6, flare_base=True, mat_index=0)
    fl.add_tapered_tube(bm, [(-1.15, +2.4, 0.0), (0.12, +2.4, 2.55)], [0.20, 0.15], sides=6, flare_base=True, mat_index=0)
    fl.add_tapered_tube(bm, [(+1.15, +2.4, 0.0), (-0.12, +2.4, 2.55)], [0.20, 0.15], sides=6, flare_base=True, mat_index=0)
    # Ijuk rope wraps at cross joints
    kl.add_box(bm, (0.58, 0.52, 0.44), (0.0, -1.6, 2.75), mat_index=1)
    kl.add_box(bm, (0.54, 0.50, 0.40), (0.0, +2.4, 2.15), mat_index=1)

    # Sloped hollow split-bamboo trough (closed solid U-channel: outer & inner half-arcs along Y=-5.2..+5.0)
    y0, z0 = -5.2, 3.45
    y1, z1 = +5.0, 1.95
    r_out, r_in = 0.52 * STUD, 0.38 * STUD
    angles = [math.radians(a) for a in (-165, -135, -90, -45, -15)]
    def make_ring(y_s, z_s):
        cy, cz = y_s * STUD, z_s * STUD
        outer = [bm.verts.new((r_out * math.cos(a), cy, cz + r_out * math.sin(a))) for a in angles]
        inner = [bm.verts.new((r_in * math.cos(a), cy, cz + r_in * math.sin(a))) for a in angles]
        return outer, inner
    o0, i0 = make_ring(y0, z0)
    o1, i1 = make_ring(y1, z1)
    n_a = len(angles)
    faces = []
    for k in range(n_a - 1):
        faces.append(bm.faces.new([o0[k], o1[k], o1[k + 1], o0[k + 1]])) # outer bottom
        faces.append(bm.faces.new([i1[k], i0[k], i0[k + 1], i1[k + 1]])) # inner trough
        # end cross-sections
        faces.append(bm.faces.new([o0[k + 1], i0[k + 1], i0[k], o0[k]]))
        faces.append(bm.faces.new([o1[k], i1[k], i1[k + 1], o1[k + 1]]))
    # Top rim rails along U-edges
    faces.append(bm.faces.new([o0[0], i0[0], i1[0], o1[0]]))
    faces.append(bm.faces.new([o1[-1], i1[-1], i0[-1], o0[-1]]))
    for f in faces:
        f.material_index = 0

    obj = kl.finalize_mesh("pancuran_bambu_high", bm, mats, island_margin=0.015)
    meta = kl.validate_piece(obj, max_tris=700, require_closed=True)
    print(f"SAWAH [pancuran_bambu_high.glb     ]: tris={meta['triangles']:4d}/700 nm={meta['nonManifoldEdges']} inv={meta['invertedIslands']}")
    bake_prop_pbr(obj, "pancuran_bambu", tex_size=512)
    glb_path = os.path.join(MESH_DIR, "pancuran_bambu_high.glb")
    kl.select_only(obj)
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")
    return glb_path


def build_all_sawah():
    build_padi_cluster("green")
    build_padi_cluster("gold")
    build_orang_sawah()
    build_jerami_tumpuk()
    build_pancuran_bambu()


if __name__ == "__main__":
    build_all_sawah()
