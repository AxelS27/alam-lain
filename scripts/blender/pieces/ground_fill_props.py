"""Desa Wening — 23. Eye-Level Village & Forest Ground-Fill Kit.

Fills the empty 2-8 stud human eye-level layer between lawn grass and tree canopies:
1. semak_tropis_high.glb — Lush tropical fern & taro shrub clump (~7.5x7.5x5.2 studs, 96 tris).
2. ilalang_tepi_high.glb — Tall wild sawah/roadside ilalang reed strip (~11x4.5x7.2 studs, 96 tris).
3. pagar_bambu_high.glb  — Weathered split-bamboo yard fence module (12x0.8x4.4 studs, closed solid).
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


def reset_scene_clean():
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("GFP_"):
            bpy.data.materials.remove(mat)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]; cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos); el.color = col


def _save_atlas(prefix, rgba, rgh, nrm, tex_size=1024):
    os.makedirs(TEX_DIR, exist_ok=True)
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
        "color": save_im(f"{prefix}_color", rgba.ravel(), "sRGB", True),
        "roughness": save_im(f"{prefix}_roughness", np.dstack([rgh, rgh, rgh, np.ones_like(rgh)]).ravel(), "Non-Color", False),
        "normal": save_im(f"{prefix}_normal", np.dstack([nrm[..., 0], nrm[..., 1], nrm[..., 2], np.ones_like(rgh)]).ravel(), "Non-Color", False),
    }


def make_shrub_atlas(tex_size=1024):
    """2x2 Open tropical fern & broad understory shrub leaf atlas."""
    half = tex_size // 2
    atlas_rgba = np.zeros((tex_size, tex_size, 4), dtype=np.float32)
    atlas_nrm = np.zeros((tex_size, tex_size, 3), dtype=np.float32)
    atlas_nrm[..., 0] = 0.5; atlas_nrm[..., 1] = 0.5; atlas_nrm[..., 2] = 1.0
    atlas_rgh = np.full((tex_size, tex_size), 0.87, dtype=np.float32)
    gy_c, gx_c = np.mgrid[0:half, 0:half].astype(np.float32)

    c_dark = np.array(fl.hex_rgb01("#233920"), dtype=np.float32)
    c_mid = np.array(fl.hex_rgb01("#37552C"), dtype=np.float32)
    c_tip = np.array(fl.hex_rgb01("#4D6E3B"), dtype=np.float32)
    c_stem = np.array(fl.hex_rgb01("#344026"), dtype=np.float32)

    for cell_idx in range(4):
        rng = random.Random(810 + cell_idx * 73)
        cell_rgb = np.zeros((half, half, 3), dtype=np.float32)
        cell_a = np.zeros((half, half), dtype=np.float32)
        cell_nx = np.zeros((half, half), dtype=np.float32)
        cell_ny = np.zeros((half, half), dtype=np.float32)

        def paint_stem(p0, p1, r0, r1):
            sdf, _ = fl._draw_capsule_sdf(gx_c, gy_c, p0, p1, r0, r1)
            m = np.clip(1.0 - sdf * 1.3, 0.0, 1.0)
            vis = m > 0.1
            cell_rgb[vis] = c_stem
            cell_a[vis] = np.maximum(cell_a[vis], m[vis])

        def paint_frond_leaf(lx, ly, ang, length, width, shade_v):
            sdf, un, vn = fl._draw_leaf(gx_c, gy_c, lx, ly, ang, length, width)
            m = np.clip(1.0 - sdf * 1.4, 0.0, 1.0)
            base_c = c_dark * (1.0 - shade_v) + c_mid * shade_v
            col = base_c[None, None, :] * (1.0 - 0.35 * un[..., None]) + c_tip[None, None, :] * (0.35 * un[..., None])
            vein = (np.abs(vn) < 0.09) & (un < 0.86)
            col[vein] = c_tip * 1.05
            vis = m > 0.08
            cell_rgb[vis] = np.clip(col[vis], 0.0, 1.0)
            cell_a[vis] = np.maximum(cell_a[vis], m[vis])
            cell_nx[vis] = -vn[vis] * 0.25
            cell_ny[vis] = 0.2

        cx0 = half * 0.5
        # 5 radiating arching fern/shrub branches inside quadrant
        for st_i in range(5):
            sp = (st_i - 2.0) / 2.0
            ang = math.pi * 0.5 - sp * rng.uniform(0.38, 0.58)
            slen = half * rng.uniform(0.60, 0.78)
            tx = min(half - 44.0, max(44.0, cx0 + math.cos(ang) * slen))
            ty = min(half - 44.0, 8.0 + math.sin(ang) * slen)
            paint_stem((cx0, 8.0), (tx, ty), 3.2, 1.2)
            for k in range(11):
                frac = 0.20 + 0.78 * (k / 10.0)
                bx = cx0 + (tx - cx0) * frac
                by = 8.0 + (ty - 8.0) * frac
                side = -1.0 if (k % 2 == 0) else 1.0
                lang = ang + side * rng.uniform(0.65, 1.05)
                ll = rng.uniform(42, 66) * (1.0 - 0.45 * abs(frac - 0.55))
                lw = ll * rng.uniform(0.36, 0.48)
                paint_frond_leaf(bx, by, lang, ll, lw, rng.random())
            paint_frond_leaf(tx, ty, ang, rng.uniform(44, 58), 22.0, rng.random())

        row, col_i = cell_idx // 2, cell_idx % 2
        y0, x0 = row * half, col_i * half
        atlas_rgba[y0:y0 + half, x0:x0 + half] = fl._dilate_rgba_edges(np.dstack([cell_rgb, cell_a]), iters=8)
        atlas_nrm[y0:y0 + half, x0:x0 + half, 0] = 0.5 + cell_nx * 0.5
        atlas_nrm[y0:y0 + half, x0:x0 + half, 1] = 0.5 + cell_ny * 0.5
        atlas_rgh[y0:y0 + half, x0:x0 + half] = 0.86

    return _save_atlas("semak_tropis_leaves", atlas_rgba, atlas_rgh, atlas_nrm, tex_size)


def make_ilalang_atlas(tex_size=1024):
    """2x2 Open tall wild ilalang reeds w/ silver-cream feathery plumes."""
    half = tex_size // 2
    atlas_rgba = np.zeros((tex_size, tex_size, 4), dtype=np.float32)
    atlas_nrm = np.zeros((tex_size, tex_size, 3), dtype=np.float32)
    atlas_nrm[..., 0] = 0.5; atlas_nrm[..., 1] = 0.5; atlas_nrm[..., 2] = 1.0
    atlas_rgh = np.full((tex_size, tex_size), 0.90, dtype=np.float32)
    gy_c, gx_c = np.mgrid[0:half, 0:half].astype(np.float32)

    c_dark = np.array(fl.hex_rgb01("#2A4123"), dtype=np.float32)
    c_mid = np.array(fl.hex_rgb01("#496336"), dtype=np.float32)
    c_dry = np.array(fl.hex_rgb01("#7E7A52"), dtype=np.float32)
    c_plume = np.array(fl.hex_rgb01("#B8B194"), dtype=np.float32)

    for cell_idx in range(4):
        rng = random.Random(920 + cell_idx * 59)
        cell_rgb = np.zeros((half, half, 3), dtype=np.float32)
        cell_a = np.zeros((half, half), dtype=np.float32)
        cx0 = half * 0.5

        for b_i in range(16):
            sp = (b_i - 7.5) / 7.5
            x0 = cx0 + sp * rng.uniform(10, 18)
            ang = math.pi * 0.5 - sp * rng.uniform(0.20, 0.34)
            curv = -sp * rng.uniform(0.28, 0.45)
            bl_len = half * rng.uniform(0.58, 0.88)
            pts = [(x0, 8.0)]
            for s in range(1, 13):
                t = s / 12.0
                a_t = ang + curv * (t ** 1.4)
                px, py = pts[-1]
                pts.append((min(half - 24.0, max(24.0, px + math.cos(a_t) * (bl_len / 12.0))),
                            min(half - 24.0, py + math.sin(a_t) * (bl_len / 12.0))))
            is_plume = (b_i % 3 == 1)
            for s in range(len(pts) - 1):
                t0 = s / 12.0
                r_w = (5.0 if not is_plume else 3.2) * (1.0 - 0.82 * t0)
                if is_plume and t0 > 0.68:
                    r_w = 6.5 * math.sin(((t0 - 0.68) / 0.32) * math.pi) + 1.8
                sdf, tl = fl._draw_capsule_sdf(gx_c, gy_c, pts[s], pts[s + 1], r_w, r_w * 0.9)
                m = np.clip(1.0 - sdf * 1.4, 0.0, 1.0)
                if is_plume and t0 > 0.68:
                    col = c_plume * (0.85 + 0.15 * rng.random())
                else:
                    col = (c_dark * (1.0 - t0) + (c_dry if b_i % 4 == 0 else c_mid) * t0) * (0.88 + 0.12 * rng.random())
                vis = m > 0.08
                cell_rgb[vis] = np.clip(col, 0.0, 1.0)
                cell_a[vis] = np.maximum(cell_a[vis], m[vis])

        row, col_i = cell_idx // 2, cell_idx % 2
        y0, x0 = row * half, col_i * half
        atlas_rgba[y0:y0 + half, x0:x0 + half] = fl._dilate_rgba_edges(np.dstack([cell_rgb, cell_a]), iters=8)

    return _save_atlas("ilalang_tepi_leaves", atlas_rgba, atlas_rgh, atlas_nrm, tex_size)


def add_tuft_card(bm, uv_layer, base_pt_s, yaw_rad, w_s, h_s, cell_idx=0):
    col = cell_idx % 2; row = cell_idx // 2
    u0, u1 = col * 0.5 + 0.008, (col + 1) * 0.5 - 0.008
    v0, v1 = 1.0 - (row + 1) * 0.5 + 0.008, 1.0 - row * 0.5 - 0.008
    um = (u0 + u1) * 0.5
    p0 = Vector(base_pt_s) * STUD
    right = Vector((math.cos(yaw_rad), math.sin(yaw_rad), 0.0))
    fwd = Vector((-math.sin(yaw_rad), math.cos(yaw_rad), 0.0))
    up = Vector((0.0, 0.0, 1.0))
    hw, hh = w_s * 0.5 * STUD, h_s * STUD
    fold = hw * 0.25
    v_bl = bm.verts.new(p0 - right * hw - fwd * fold)
    v_bm = bm.verts.new(p0 + fwd * (fold * 0.4))
    v_br = bm.verts.new(p0 + right * hw - fwd * fold)
    v_tl = bm.verts.new(p0 - right * (hw * 1.15) - fwd * (fold * 1.2) + up * hh)
    v_tm = bm.verts.new(p0 + fwd * (fold * 0.7) + up * hh)
    v_tr = bm.verts.new(p0 + right * (hw * 1.15) - fwd * (fold * 1.2) + up * hh)
    f1 = bm.faces.new([v_bl, v_bm, v_tm, v_tl])
    f2 = bm.faces.new([v_bm, v_br, v_tr, v_tm])
    for loop, uv in zip(f1.loops, [(u0, v0), (um, v0), (um, v1), (u0, v1)]): loop[uv_layer].uv = uv
    for loop, uv in zip(f2.loops, [(um, v0), (u1, v0), (u1, v1), (um, v1)]): loop[uv_layer].uv = uv


def build_semak_tropis():
    reset_scene_clean()
    rng = random.Random(303)
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
    # Clustered dense understory shrub (5 crossed sub-clumps in ~7x7x5.2 stud footprint)
    pts = [(0.0, 0.0, 1.0), (-2.1, -1.4, 0.78), (2.2, -1.1, 0.82), (-1.5, 2.0, 0.85), (1.9, 1.8, 0.75)]
    for i, (px, py, sc) in enumerate(pts):
        yaw = rng.uniform(0, math.pi)
        for k in range(2):
            add_tuft_card(bm, uv, (px, py, -0.40), yaw + k * math.pi * 0.5, 5.2 * sc, 5.0 * sc, cell_idx=(i + k) % 4)
    m = bpy.data.meshes.new("semak_tropis_leaves"); bm.to_mesh(m); bm.free()
    for p in m.polygons: p.use_smooth = True
    obj = bpy.data.objects.new("semak_tropis_leaves", m); bpy.context.collection.objects.link(obj)
    obj.data.materials.append(fl.make_cutout_leaf_material("GFP_Semak", make_shrub_atlas()))
    center = Vector((0, 0, 0.4))
    m.normals_split_custom_set([((m.vertices[l.vertex_index].co - center).normalized() * 0.45 + Vector((0, 0, 0.55))).normalized() for l in m.loops])
    bc = bmesh.new(); bc.from_mesh(m); tris = sum(len(f.verts) - 2 for f in bc.faces); bc.free()
    print(f"GROUND [semak_tropis_high.glb ]: tris={tris}/300")
    kl.ensure_dir(MESH_DIR); p = os.path.join(MESH_DIR, "semak_tropis_high.glb")
    kl.select_only(obj)
    bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")


def build_ilalang_tepi():
    reset_scene_clean()
    rng = random.Random(409)
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
    # 11-stud linear reed cluster strip (~5 tufts staggered along X=-4.5..+4.5)
    for i, rx in enumerate([-4.2, -2.0, 0.0, 2.1, 4.3]):
        ry = rng.uniform(-0.8, 0.8)
        sc = rng.uniform(0.85, 1.15)
        yaw = rng.uniform(-0.4, 0.4)
        for k in range(2):
            add_tuft_card(bm, uv, (rx, ry, -0.45), yaw + k * math.pi * 0.48, 4.6 * sc, 7.0 * sc, cell_idx=(i + k) % 4)
    m = bpy.data.meshes.new("ilalang_tepi_leaves"); bm.to_mesh(m); bm.free()
    for p in m.polygons: p.use_smooth = True
    obj = bpy.data.objects.new("ilalang_tepi_leaves", m); bpy.context.collection.objects.link(obj)
    obj.data.materials.append(fl.make_cutout_leaf_material("GFP_Ilalang", make_ilalang_atlas()))
    center = Vector((0, 0, 0.5))
    m.normals_split_custom_set([((m.vertices[l.vertex_index].co - center).normalized() * 0.35 + Vector((0, 0, 0.65))).normalized() for l in m.loops])
    bc = bmesh.new(); bc.from_mesh(m); tris = sum(len(f.verts) - 2 for f in bc.faces); bc.free()
    print(f"GROUND [ilalang_tepi_high.glb ]: tris={tris}/300")
    kl.ensure_dir(MESH_DIR); p = os.path.join(MESH_DIR, "ilalang_tepi_high.glb")
    kl.select_only(obj)
    bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")


def make_fence_mat(name, hi, mid, lo, scale=(8, 8, 2)):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.91; bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 2.4; ns.inputs["Detail"].default_value = 7.0
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.2, kl.hex_to_linear(lo)), (0.55, kl.hex_to_linear(mid)), (0.88, kl.hex_to_linear(hi))])
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = 0.30
    rao = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(rao.color_ramp, [(0.0, (0.55, 0.55, 0.55, 1)), (0.85, (1, 1, 1, 1))])
    nt.links.new(ao.outputs["AO"], rao.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    nt.links.new(rc.outputs["Color"], mx.inputs[6]); nt.links.new(rao.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.38; bmp.inputs["Distance"].default_value = 0.02
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"]); nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_pagar_bambu():
    reset_scene_clean()
    rng = random.Random(612)
    mats = [
        make_fence_mat("GFP_PostWood", "#544434", "#3E3124", "#2C2218", (6, 6, 1.5)),
        make_fence_mat("GFP_BambooSlat", "#756847", "#594F35", "#403824", (10, 10, 1.5)),
        make_fence_mat("GFP_IjukCord", "#241F1A", "#191511", "#100D0A", (12, 12, 12)),
    ]
    bm = bmesh.new()
    # 3 weathered timber/bamboo posts buried -0.5 into ground across 12-stud span
    for px in (-5.7, 0.0, +5.7):
        kl.add_box(bm, (0.44, 0.44, 5.1), (px, 0.0, 2.05), rot_euler=(0, rng.uniform(-0.03, 0.03), 0), mat_index=0)
    # 2 horizontal bamboo rails & ijuk lashing wraps
    for rz in (1.35, 3.15):
        kl.add_box(bm, (12.0, 0.22, 0.28), (0.0, 0.16, rz), mat_index=1)
        for px in (-5.7, 0.0, +5.7):
            kl.add_box(bm, (0.52, 0.56, 0.34), (px, 0.06, rz), mat_index=2)
    # 10 rustic weathered hand-split bamboo vertical pickets (uneven heights!)
    for i in range(10):
        sx = -4.95 + i * 1.10
        if abs(sx) < 0.35:
            continue
        sh = 3.85 + rng.uniform(-0.32, 0.38)
        kl.add_box(bm, (0.52, 0.14, sh + 0.35), (sx, 0.32, (sh - 0.35) * 0.5),
                   rot_euler=(0, rng.uniform(-0.04, 0.04), 0), mat_index=1)

    obj = kl.finalize_mesh("pagar_bambu_high", bm, mats, island_margin=0.015)
    meta = kl.validate_piece(obj, max_tris=400, require_closed=True)
    print(f"GROUND [pagar_bambu_high.glb  ]: tris={meta['triangles']}/400 nm={meta['nonManifoldEdges']} inv={meta['invertedIslands']}")

    # Cycles bake 512x512
    kl.ensure_dir(TEX_DIR)
    col_p = os.path.join(TEX_DIR, "pagar_bambu_color.png")
    rgh_p = os.path.join(TEX_DIR, "pagar_bambu_roughness.png")
    nrm_p = os.path.join(TEX_DIR, "pagar_bambu_normal.png")
    def nimg(nm, cs):
        old = bpy.data.images.get(nm)
        if old: bpy.data.images.remove(old)
        im = bpy.data.images.new(nm, width=512, height=512, alpha=False); im.colorspace_settings.name = cs; return im
    ic, ir, inrm = nimg("PB_C", "sRGB"), nimg("PB_R", "Non-Color"), nimg("PB_N", "Non-Color")
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.use_denoising = True
    try: sc.cycles.device = "GPU"
    except Exception: sc.cycles.device = "CPU"
    sc.render.bake.use_pass_direct = False; sc.render.bake.use_pass_indirect = False; sc.render.bake.use_pass_color = True
    for mat in obj.data.materials:
        n = mat.node_tree.nodes.new("ShaderNodeTexImage"); n.name = "BakeTarget"
    kl.select_only(obj)
    for btype, im, path in [("DIFFUSE", ic, col_p), ("ROUGHNESS", ir, rgh_p), ("NORMAL", inrm, nrm_p)]:
        for mat in obj.data.materials:
            for n in mat.node_tree.nodes:
                if n.name == "BakeTarget": n.image = im; mat.node_tree.nodes.active = n
        bpy.ops.object.bake(type=btype); im.filepath_raw = path; im.file_format = "PNG"; im.save()

    bmat = bpy.data.materials.new("GFP_Pagar_Baked"); bmat.use_nodes = True
    nt = bmat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    for p, cs, sl in [(col_p, "sRGB", "Base Color"), (rgh_p, "Non-Color", "Roughness")]:
        im = bpy.data.images.load(p, check_existing=True); im.colorspace_settings.name = cs
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; nt.links.new(tx.outputs["Color"], bsdf.inputs[sl])
    im_n = bpy.data.images.load(nrm_p, check_existing=True); im_n.colorspace_settings.name = "Non-Color"
    txn = nt.nodes.new("ShaderNodeTexImage"); txn.image = im_n
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(txn.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])
    obj.data.materials.clear(); obj.data.materials.append(bmat)

    kl.ensure_dir(MESH_DIR); glb_p = os.path.join(MESH_DIR, "pagar_bambu_high.glb")
    kl.select_only(obj)
    bpy.ops.export_scene.gltf(filepath=glb_p, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")


if __name__ == "__main__":
    build_semak_tropis()
    build_ilalang_tepi()
    build_pagar_bambu()
