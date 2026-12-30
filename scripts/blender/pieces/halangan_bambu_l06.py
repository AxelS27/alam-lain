"""Desa Jagad Liya (1996) — Halangan Bambu Tumbang L06 (Organic Fallen Bamboo & Vine Barricade).

Matches existing jembatan_bambu_high palette & scale:
- Studio placement center: (1935.2, 0.1, 255.0)
- Width along Y: [-6.8, +6.8] = 13.6 studs (extends firmly past WestRamp_Post_L/R ±3.25!)
- Depth along X: [-3.2, +3.2] = 6.4 studs
- Height along Z: [-0.8, +9.2] = 10.0 studs (buried cleanly into muddy bank, zero floating!)
- Single watertight closed-solid MeshPart: halangan_bambu_l06_high (<= 3,000 tris)

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/halangan_bambu_l06.py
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

STUD = kl.STUD
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews")


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.40, ao_strength=0.44):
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


def make_bamboo_mat(name: str, green_tint: bool = False):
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

    ng = nt.nodes.new("ShaderNodeTexNoise")
    ng.inputs["Scale"].default_value = 3.5
    ng.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], ng.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    if green_tint:
        set_ramp_stops(rc.color_ramp, [
            (0.22, kl.hex_to_linear("#353F23")),
            (0.54, kl.hex_to_linear("#495734")),
            (0.86, kl.hex_to_linear("#68704A")),
        ])
    else:
        set_ramp_stops(rc.color_ramp, [
            (0.22, kl.hex_to_linear("#4A432F")),
            (0.55, kl.hex_to_linear("#685E43")),
            (0.86, kl.hex_to_linear("#8A7E5E")),
        ])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])

    # Damp mud/moss gradient near ground (Z < 2.2 studs)
    z_mr = nt.nodes.new("ShaderNodeMapRange")
    z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = -0.6 * STUD
    z_mr.inputs["From Max"].default_value = 2.6 * STUD
    z_mr.inputs["To Min"].default_value = 0.68
    z_mr.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(z_mr.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(rc.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear("#2D331E")

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.44
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(ng.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.89
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.35, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_vine_bark_mat(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ng = nt.nodes.new("ShaderNodeTexNoise")
    ng.inputs["Scale"].default_value = 8.0
    ng.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ng.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.24, kl.hex_to_linear("#1E1813")),
        (0.60, kl.hex_to_linear("#2A221A")),
        (0.88, kl.hex_to_linear("#3C3024")),
    ])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])
    bsdf.inputs["Roughness"].default_value = 0.94
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.28, 0.42), bsdf.inputs["Base Color"])
    return mat


def add_tapered_seg(bm, p1, p2, r1, r2, segs=6, mat_index=0):
    v1 = Vector(p1) * STUD
    v2 = Vector(p2) * STUD
    diff = v2 - v1
    length = diff.length
    if length < 1e-5:
        return
    mid = (v1 + v2) * 0.5
    rot_m = diff.normalized().to_track_quat("Z", "Y").to_matrix()
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=r1 * STUD, radius2=r2 * STUD, depth=length,
    )
    for v in ret["verts"]:
        v.co = (rot_m @ v.co) + mid
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = mat_index


def add_bamboo_culm(bm, p_start, p_end, r_base, bow_vec, n_segs=4, mat_index=0):
    """Multi-segment slightly curved bamboo culm with raised node collar rings!"""
    ps = Vector(p_start)
    pe = Vector(p_end)
    bv = Vector(bow_vec)
    pts = []
    for i in range(n_segs + 1):
        t = i / n_segs
        p = ps.lerp(pe, t) + bv * math.sin(math.pi * t)
        pts.append(p)
    for i in range(n_segs):
        t0 = i / n_segs
        t1 = (i + 1) / n_segs
        r0 = r_base * (1.0 - 0.24 * t0)
        r1 = r_base * (1.0 - 0.24 * t1)
        add_tapered_seg(bm, tuple(pts[i]), tuple(pts[i + 1]), r0, r1, segs=6, mat_index=mat_index)
        # Raised bamboo node collar ring at joint
        if i > 0:
            dir_v = (pts[i + 1] - pts[i - 1]).normalized()
            add_tapered_seg(
                bm,
                tuple(pts[i] - dir_v * 0.08),
                tuple(pts[i] + dir_v * 0.08),
                r0 * 1.18, r0 * 1.18, segs=6, mat_index=mat_index,
            )


def bake_pbr(obj, tex_prefix, tex_size=1024):
    col_path = os.path.join(TEX_DIR, f"{tex_prefix}_color.png")
    rgh_path = os.path.join(TEX_DIR, f"{tex_prefix}_roughness.png")
    nrm_path = os.path.join(TEX_DIR, f"{tex_prefix}_normal.png")

    def new_img(nm, cs):
        im = bpy.data.images.new(nm, width=tex_size, height=tex_size, alpha=False)
        im.colorspace_settings.name = cs
        return im

    img_col, img_rgh, img_nrm = new_img(f"{tex_prefix}_C", "sRGB"), new_img(f"{tex_prefix}_R", "Non-Color"), new_img(f"{tex_prefix}_N", "Non-Color")
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 4
    scene.render.bake.use_clear = True

    kl.select_only(obj)

    def attach(img):
        out = []
        for mat in obj.data.materials:
            nt = mat.node_tree
            tn = nt.nodes.new("ShaderNodeTexImage")
            tn.image = img
            for n in nt.nodes:
                n.select = False
            tn.select = True
            nt.nodes.active = tn
            out.append((nt, tn))
        return out

    def remove(lst):
        for nt, tn in lst:
            nt.nodes.remove(tn)

    ns = attach(img_col)
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE")
    img_col.filepath_raw = col_path; img_col.file_format = "PNG"; img_col.save(); remove(ns)

    ns = attach(img_rgh)
    bpy.ops.object.bake(type="ROUGHNESS")
    img_rgh.filepath_raw = rgh_path; img_rgh.file_format = "PNG"; img_rgh.save(); remove(ns)

    ns = attach(img_nrm)
    scene.render.bake.normal_space = "TANGENT"
    bpy.ops.object.bake(type="NORMAL")
    img_nrm.filepath_raw = nrm_path; img_nrm.file_format = "PNG"; img_nrm.save(); remove(ns)

    bmat = bpy.data.materials.new(f"{tex_prefix}_BakedPBR")
    bmat.use_nodes = True
    nt = bmat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def tx(path, cs):
        im = bpy.data.images.load(path, check_existing=False); im.colorspace_settings.name = cs
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; return n

    tc, tr, tn = tx(col_path, "sRGB"), tx(rgh_path, "Non-Color"), tx(nrm_path, "Non-Color")
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.90
    nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    obj.data.materials.clear()
    obj.data.materials.append(bmat)


def render_preview(views):
    kl.ensure_dir(PREV_DIR)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 640
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.get("PrevWorld") or bpy.data.worlds.new("PrevWorld")
    scene.world = world; world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#4D5254")
        bg.inputs["Strength"].default_value = 1.25

    sun_d = bpy.data.lights.new("SunKey", type="SUN")
    sun_d.energy = 2.5
    sun = bpy.data.objects.new("SunKey", sun_d)
    sun.rotation_euler = (math.radians(52), math.radians(10), math.radians(-38))
    bpy.context.collection.objects.link(sun)

    cam_d = bpy.data.cameras.new("PrevCam")
    cam = bpy.data.objects.new("PrevCam", cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    for out_name, pos_s, tgt_s, lens in views:
        cam_d.lens = lens
        pos = Vector(pos_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, out_name)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED PREVIEW: {scene.render.filepath}")

    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(sun, do_unlink=True)


def build_halangan_bambu_l06():
    kl.reset_scene()
    rng = random.Random(199606)

    mat_dry = make_bamboo_mat("HB_BambooDry", green_tint=False)
    mat_green = make_bamboo_mat("HB_BambooOlive", green_tint=True)
    mat_vine = make_vine_bark_mat("HB_VineBark")

    bm = bmesh.new()

    # 18 organic curved fallen bamboo culms jammed densely across [-6.8..+6.8] x [-3.0..+3.0] x [-0.7..+8.9]
    culm_defs = [
        # Heavy lower cross-logs sealing the bottom completely
        ((-1.4, -6.6, 0.4), (1.1, 6.5, 2.2), 0.38, (0.3, 0.0, 0.6), 0),
        ((1.2, -6.4, 1.3), (-1.2, 6.6, 0.3), 0.36, (-0.4, 0.0, 0.5), 1),
        ((-0.4, -6.2, 2.4), (0.9, 6.2, 3.8), 0.34, (0.5, 0.0, 0.5), 0),
        ((0.8, -5.8, 3.2), (-1.0, 5.9, 1.8), 0.34, (-0.3, 0.0, 0.7), 1),
        # Mid-height tangled diagonal fallen trunks
        ((-2.2, -6.5, 4.9), (1.8, 5.8, 1.1), 0.35, (0.4, 0.2, 0.6), 0),
        ((2.0, -5.9, 5.6), (-1.6, 6.4, 2.5), 0.34, (-0.4, -0.2, 0.7), 1),
        ((-1.1, -6.3, 4.0), (1.4, 6.1, 5.8), 0.32, (0.5, 0.0, 0.5), 0),
        ((0.2, -5.5, 6.8), (-0.8, 6.3, 3.9), 0.32, (-0.5, 0.0, 0.6), 1),
        # Upper arching impassable screen (up to ~8.8 studs!)
        ((-2.0, -5.6, 7.6), (1.5, 5.9, 5.1), 0.30, (0.3, 0.0, 0.8), 0),
        ((1.4, -6.0, 6.2), (-1.5, 5.4, 8.6), 0.29, (-0.4, 0.0, 0.6), 1),
        ((-0.6, -4.8, 8.3), (0.9, 4.9, 6.6), 0.28, (0.2, 0.0, 0.6), 0),
        # Steeply snapped upright stakes anchoring the barricade into the riverbanks
        ((-1.5, -5.1, -0.7), (0.6, -3.1, 8.2), 0.33, (-0.4, 0.3, 0.0), 1),
        ((1.3, 5.2, -0.7), (-0.4, 2.9, 8.5), 0.33, (0.4, -0.3, 0.0), 0),
        ((-1.2, 3.8, -0.7), (1.2, 1.2, 7.8), 0.30, (0.3, 0.4, 0.0), 1),
        ((1.1, -3.7, -0.7), (-0.9, -0.9, 7.4), 0.30, (-0.3, -0.4, 0.0), 0),
        # Shorter snapped jagged foreground spears jutting slightly west (-X)
        ((1.6, -2.1, 0.8), (-2.9, -1.0, 4.4), 0.26, (0.0, 0.3, 0.4), 0),
        ((1.4, 2.4, 1.1), (-2.8, 1.2, 4.9), 0.25, (0.0, -0.3, 0.4), 1),
        ((1.2, 0.2, 2.2), (-2.7, -0.4, 6.1), 0.24, (0.1, 0.2, 0.3), 0),
    ]
    for p1, p2, rb, bv, mi in culm_defs:
        add_bamboo_culm(bm, p1, p2, rb, bv, n_segs=3, mat_index=mi)

    # 8 gnarled dark tropical vines/roots weaving through the bamboo pile
    for _ in range(8):
        y0 = rng.uniform(-5.4, -1.8)
        y1 = rng.uniform(1.8, 5.4)
        z0 = rng.uniform(0.2, 2.8)
        z1 = rng.uniform(4.2, 7.6)
        x0 = rng.uniform(-1.8, 1.6)
        x1 = rng.uniform(-1.8, 1.6)
        bow = (rng.uniform(-1.2, 1.2), rng.uniform(-0.8, 0.8), rng.uniform(0.4, 1.4))
        add_bamboo_culm(bm, (x0, y0, z0), (x1, y1, z1), 0.14, bow, n_segs=3, mat_index=2)

    obj = kl.finalize_mesh("halangan_bambu_l06_high", bm, [mat_dry, mat_green, mat_vine], island_margin=0.008)

    # Fix any per-island inverted normals deterministically
    bm_fix = bmesh.new(); bm_fix.from_mesh(obj.data)
    visited = set()
    for f in bm_fix.faces:
        if f in visited:
            continue
        stack = [f]; group = []
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur); group.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf not in visited:
                        stack.append(nf)
        vol = 0.0
        for lf in group:
            v0 = lf.verts[0].co
            for i in range(1, len(lf.verts) - 1):
                vol += v0.dot(lf.verts[i].co.cross(lf.verts[i + 1].co)) / 6.0
        if vol < 0.0:
            bmesh.ops.reverse_faces(bm_fix, faces=group)
    bm_fix.to_mesh(obj.data); bm_fix.free()

    bc = bmesh.new(); bc.from_mesh(obj.data)
    tris = sum(len(f.verts) - 2 for f in bc.faces)
    nm = len([e for e in bc.edges if not e.is_manifold])
    isl, inv = kl._count_inverted_islands(bc); bc.free()
    assert nm == 0 and inv == 0, f"Validation failed: nm={nm} inv={inv}"
    assert tris <= 3000, f"Tris {tris} > 3000!"
    print(f"VALIDATION [halangan_bambu_l06_high]: tris={tris}, islands={isl}, inv={inv}, nm={nm}")

    kl.ensure_dir(TEX_DIR)
    bake_pbr(obj, "halangan_bambu_l06", tex_size=1024)

    render_preview([
        ("halangan_bambu_l06_front.png", (-18.0, 0.0, 5.2), (0.0, 0.0, 4.0), 34.0),
        ("halangan_bambu_l06_three_quarter.png", (-15.0, -11.0, 7.5), (0.0, 0.0, 3.8), 34.0),
    ])

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "halangan_bambu_l06_high.glb")
    kl.export_roblox_glb(obj, glb_path)
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_halangan_bambu_l06()
