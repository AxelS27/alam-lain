"""Desa Jagad Liya (1996) — 1990s Indonesian 5L Red Fuel Jerrycan (Jerigen Bensin Eceran) v2.

Realistic, unmistakable 5-liter weathered red jerrycan:
- Chamfered matte-red HDPE body (~0.135 x 0.230 x 0.315 m) with classic X-embossed side panels
- Sloped front shoulder + integrated contoured top carry handle (real cutout)
- Coaxial angled filler neck (+22 deg toward -Y) with flush dark-charcoal ribbed screw cap
  (strictly aligned along neck axis vector — zero crooked/floating cap!)
- Strictly ZERO text or logos (Roblox moderation safe)
- Closed solid (0 non-manifold, 0 inverted), baked 512x512 Cycles PBR -> GLB
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

try:
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    SCRIPT_DIR = r"d:\Coding\testing-gemini\scripts\blender\pieces"

BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")


def reset_scene_clean():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("JB_"):
            bpy.data.materials.remove(mat)
    for img in list(bpy.data.images):
        if img.name.startswith("JB_"):
            bpy.data.images.remove(img)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0


def box_m(bm, size_m, center_m, rot_euler=(0.0, 0.0, 0.0), bevel_m=0.0, mat_index=0):
    sx, sy, sz = size_m
    cx, cy, cz = center_m
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    for v in verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        v.co = (rot_m @ p) + Vector((cx, cy, cz))
    edges = list({e for v in verts for e in v.link_edges})
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index
    if bevel_m > 0.0:
        bmesh.ops.bevel(bm, geom=edges, offset=bevel_m, segments=1, affect="EDGES", clamp_overlap=True)


def cyl_m(bm, r1, r2, depth_m, center_m, segs=14, rot_euler=(0.0, 0.0, 0.0), mat_index=0):
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth_m
    )
    verts = ret["verts"]
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center_m)
    for v in verts:
        v.co = (rot_m @ v.co) + c
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index


def beam_m(bm, p1, p2, w_m, h_m, mat_index=0):
    v1, v2 = Vector(p1), Vector(p2)
    diff = v2 - v1
    if diff.length < 1e-5:
        return
    mid = (v1 + v2) * 0.5
    rot_m = diff.normalized().to_track_quat("Z", "Y").to_matrix()
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    for v in verts:
        p = Vector((v.co.x * w_m, v.co.y * h_m, v.co.z * diff.length))
        v.co = (rot_m @ p) + mid
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def make_plastic_mat(name, hi_hex, mid_hex, lo_hex, grime_hex="#362A20", rough=0.66):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 14.0
    ns.inputs["Detail"].default_value = 7.0
    ns.inputs["Roughness"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.20, kl.hex_to_linear(lo_hex)),
        (0.55, kl.hex_to_linear(mid_hex)),
        (0.85, kl.hex_to_linear(hi_hex)),
    ])
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 7.0
    n2.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    rm = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm.color_ramp, [(0.62, (0, 0, 0, 1)), (0.78, (1, 1, 1, 1))])
    nt.links.new(n2.outputs["Fac"], rm.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(rm.outputs["Color"], mx.inputs["Factor"])
    nt.links.new(rc.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear(grime_hex)

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = True
    ao.inputs["Distance"].default_value = 0.07
    rao = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rao.color_ramp, [(0.0, (0.45, 0.45, 0.45, 1.0)), (0.85, (1.0, 1.0, 1.0, 1.0))])
    nt.links.new(ao.outputs["AO"], rao.inputs["Fac"])

    mx_ao = nt.nodes.new("ShaderNodeMix")
    mx_ao.data_type = "RGBA"
    mx_ao.blend_type = "MULTIPLY"
    mx_ao.inputs["Factor"].default_value = 1.0
    nt.links.new(mx.outputs[2], mx_ao.inputs[6])
    nt.links.new(rao.outputs["Color"], mx_ao.inputs[7])
    nt.links.new(mx_ao.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.07
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_jerigen_bensin():
    reset_scene_clean()
    # 0=weathered muted crimson HDPE, 1=darker X-rib red, 2=charcoal-black ribbed cap, 3=worn metal/rubber ring
    mats = [
        make_plastic_mat("JB_RedHDPE", "#943428", "#7A291F", "#5D1E16", "#3D2E23", 0.64),
        make_plastic_mat("JB_RedRib", "#75251B", "#5E1D15", "#47150F", "#33251B", 0.72),
        make_plastic_mat("JB_BlackCap", "#2A2B2D", "#1E1F21", "#131416", "#3A2D22", 0.56),
        make_plastic_mat("JB_DarkRing", "#42403D", "#302E2C", "#201F1D", "#33271D", 0.74),
    ]

    bm = bmesh.new()

    # 1. Main contoured 5L jerrycan body (0.134m X, 0.224m Y, 0.236m Z)
    box_m(bm, (0.134, 0.224, 0.234), (0.0, 0.0, 0.119), bevel_m=0.020, mat_index=0)

    # Bottom molded base lip
    box_m(bm, (0.122, 0.210, 0.012), (0.0, 0.0, 0.006), bevel_m=0.004, mat_index=1)

    # 2. Classic Jerrycan X-Embossed Side Reinforcement Panels on both ±X sides!
    for sx in (-1.0, 1.0):
        px = sx * 0.068
        # Subtle recessed-look outer frame border
        box_m(bm, (0.006, 0.156, 0.012), (px, 0.0, 0.190), bevel_m=0.002, mat_index=1)
        box_m(bm, (0.006, 0.156, 0.012), (px, 0.0, 0.056), bevel_m=0.002, mat_index=1)
        box_m(bm, (0.006, 0.012, 0.138), (px, -0.074, 0.123), bevel_m=0.002, mat_index=1)
        box_m(bm, (0.006, 0.012, 0.138), (px, +0.074, 0.123), bevel_m=0.002, mat_index=1)
        # Signature X-diagonal cross ribs!
        beam_m(bm, (px, -0.064, 0.066), (px, +0.064, 0.180), 0.011, 0.014, mat_index=1)
        beam_m(bm, (px, -0.064, 0.180), (px, +0.064, 0.066), 0.011, 0.014, mat_index=1)

    # 3. Integrated Sloped Top Carry Handle (flush with rear top edge, clean low-profile cutout)
    box_m(bm, (0.044, 0.032, 0.064), (0.0, +0.086, 0.262), bevel_m=0.006, mat_index=0)
    box_m(bm, (0.044, 0.032, 0.060), (0.0, -0.018, 0.260), bevel_m=0.006, mat_index=0)
    box_m(bm, (0.040, 0.138, 0.026), (0.0, +0.034, 0.288), bevel_m=0.008, mat_index=0)

    # 4. Coaxial Angled Filler Neck + Flush Dark-Charcoal Ribbed Screw Cap!
    # Positive +neck_ang around +X tilts +Z toward -Y (front)!
    neck_ang = math.radians(24.0)
    neck_axis = Vector((0.0, -math.sin(neck_ang), math.cos(neck_ang)))
    neck_base = Vector((0.0, -0.068, 0.228))

    # Molded shoulder collar under neck
    cyl_m(bm, 0.029, 0.024, 0.022, tuple(neck_base + neck_axis * 0.006), segs=14, rot_euler=(neck_ang, 0.0, 0.0), mat_index=0)
    # Threaded neck cylinder
    cyl_m(bm, 0.019, 0.019, 0.032, tuple(neck_base + neck_axis * 0.028), segs=14, rot_euler=(neck_ang, 0.0, 0.0), mat_index=1)
    # Dark sealing collar ring
    cyl_m(bm, 0.022, 0.022, 0.008, tuple(neck_base + neck_axis * 0.042), segs=14, rot_euler=(neck_ang, 0.0, 0.0), mat_index=3)
    # Flush dark-charcoal screw cap (cleanly proportional, coaxial!)
    cyl_m(bm, 0.023, 0.022, 0.022, tuple(neck_base + neck_axis * 0.055), segs=14, rot_euler=(neck_ang, 0.0, 0.0), mat_index=2)

    obj = kl.finalize_mesh("jerigen_bensin_1996", bm, mats, island_margin=0.02)
    meta = kl.validate_piece(obj, max_tris=950, require_closed=True)
    print("VALIDATION JERIGEN V2:", meta)

    # Bake 512x512 Cycles PBR
    kl.ensure_dir(TEX_DIR)
    col_p = os.path.join(TEX_DIR, "jerigen_bensin_1996_color.png")
    rgh_p = os.path.join(TEX_DIR, "jerigen_bensin_1996_roughness.png")
    nrm_p = os.path.join(TEX_DIR, "jerigen_bensin_1996_normal.png")

    ic = bpy.data.images.new("JB_C", 512, 512, alpha=False); ic.colorspace_settings.name = "sRGB"
    ir = bpy.data.images.new("JB_R", 512, 512, alpha=False); ir.colorspace_settings.name = "Non-Color"
    inrm = bpy.data.images.new("JB_N", 512, 512, alpha=False); inrm.colorspace_settings.name = "Non-Color"

    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 16
    sc.cycles.use_denoising = True
    sc.render.bake.margin = 4
    sc.render.bake.use_clear = True
    sc.render.bake.use_pass_direct = False
    sc.render.bake.use_pass_indirect = False
    sc.render.bake.use_pass_color = True
    try:
        sc.cycles.device = "GPU"
    except Exception:
        sc.cycles.device = "CPU"

    nodes = []
    for m in obj.data.materials:
        tn = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodes.append((m.node_tree, tn))

    kl.select_only(obj)
    for btype, im, path in [("DIFFUSE", ic, col_p), ("ROUGHNESS", ir, rgh_p), ("NORMAL", inrm, nrm_p)]:
        for nt, tn in nodes:
            tn.image = im
            nt.nodes.active = tn
        bpy.ops.object.bake(type=btype)
        im.filepath_raw = path
        im.file_format = "PNG"
        im.save()
    for nt, tn in nodes:
        nt.nodes.remove(tn)

    bmat = bpy.data.materials.new("JB_Baked")
    bmat.use_nodes = True
    nt = bmat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    for p, cs, sl in [(col_p, "sRGB", "Base Color"), (rgh_p, "Non-Color", "Roughness")]:
        im = bpy.data.images.load(p, check_existing=True); im.colorspace_settings.name = cs
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im
        nt.links.new(tx.outputs["Color"], bsdf.inputs[sl])
    im_n = bpy.data.images.load(nrm_p, check_existing=True); im_n.colorspace_settings.name = "Non-Color"
    txn = nt.nodes.new("ShaderNodeTexImage"); txn.image = im_n
    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(txn.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])

    obj.data.materials.clear()
    obj.data.materials.append(bmat)

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "jerigen_bensin_1996_high.glb")
    kl.export_roblox_glb(obj, glb_path)
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")
    return obj


if __name__ == "__main__":
    build_jerigen_bensin()
