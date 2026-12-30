r"""Desa Jagad Liya (1996) — Act 1D 3D Prop Kit (Blender Procedural Recipe).

Builds, validates (closed solids, 0 non-manifold edges, 0 inverted islands, strict tri budgets),
Cycles-bakes matte PBR (roughness strictly 0.62–0.94, zero plastic shine), exports 9 GLBs to
build/meshes/, and renders studio preview PNGs to build/previews/act1d_props/:
  1. nisan_siklus_1951_1996.glb         (~1.8 W x 3.0 H x 0.6 D studs, front UV -> nisan_1951.png)
  2. nisan_siklus_1966_1996.glb         (~1.8 W x 2.95 H x 0.6 D studs, front UV -> nisan_1966.png)
  3. nisan_siklus_1981_1996.glb         (~1.8 W x 3.05 H x 0.6 D studs, front UV -> nisan_1981_r.png)
  4. kentongan_bambu_1996.glb           (~0.85 W x 3.2 H x 0.75 D studs, hollow slit + cord + kentongan_striker)
  5. papan_peringatan_beringin_1996.glb (~3.8 W x 5.4 H x 0.45 D studs, front UV -> papan_beringin_1996.png)
  6. papan_peta_desa_1996.glb           (~5.6 W x 4.0 H x 0.28 D studs, front UV -> peta_desa_1996.png)
  7. sajadah_1996.glb                   (~2.35 W x 4.1 L x 0.07 H studs, top UV -> sajadah_1996.png)
  8. roll_film_35mm_1996.glb            (~0.34 dia x 0.56 H studs, fictional "NUSA 400" matte canister)
  9. rumput_liar_nisan_1996.glb         (~2.0 W x 1.15 H x 1.1 D studs, tight curved olive/dry-grass clump)

Conventions (matching act1c_props_1996.py & docs/budgets.md):
  - 1 Roblox stud = 0.28 meters
  - Blender front = -Y, up = +Z
  - Matte PBR roughness strictly 0.62–0.94
  - Exact sRGB-to-linear hex_to_linear() palette matching docs/art-style-spec.md

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/act1d_props_1996.py
"""

import json
import math
import os
import random
import struct
import sys
import zlib
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "act1d_baked")
ACT1D_TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "act1d")
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "act1d_props")


# =============================================================================
# Scene, BMesh & Validation Helpers
# =============================================================================

def reset_scene_clean():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)
    for img in list(bpy.data.images):
        bpy.data.images.remove(img)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0


def box_s(bm, size_s, center_s, rot_euler=(0.0, 0.0, 0.0), bevel_s=0.0, segs=1, mat_index=0):
    """Create a closed-solid box in stud units (converted to meters)."""
    sx, sy, sz = (v * STUD for v in size_s)
    cx, cy, cz = (v * STUD for v in center_s)
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    for v in verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        v.co = (rot_m @ p) + Vector((cx, cy, cz))
    edges = list({e for v in verts for e in v.link_edges})
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index
    if bevel_s > 0.0:
        ret_b = bmesh.ops.bevel(
            bm, geom=edges, offset=bevel_s * STUD, segments=segs, affect="EDGES", clamp_overlap=True
        )
        for bf in ret_b.get("faces", []):
            bf.material_index = mat_index


def cyl_s(bm, r1_s, r2_s, depth_s, center_s, segs=16, rot_euler=(0.0, 0.0, 0.0), mat_index=0):
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r1_s * STUD,
        radius2=r2_s * STUD,
        depth=depth_s * STUD,
    )
    verts = ret["verts"]
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center_s) * STUD
    for v in verts:
        v.co = (rot_m @ v.co) + c
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index


def extrude_xz_s(bm, pts_xz_s, y_thick_s, y_center_s=0.0, rot_euler=(0.0, 0.0, 0.0), offset_s=(0.0, 0.0, 0.0), mat_index=0):
    """Extrude a closed 2D (x, z) profile along Y (front=-Y) in stud units into a watertight solid."""
    hy = y_thick_s * 0.5
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    off = Vector(offset_s) * STUD
    vf, vb = [], []
    for px, pz in pts_xz_s:
        pf = rot_m @ (Vector((px, y_center_s - hy, pz)) * STUD) + off
        pb = rot_m @ (Vector((px, y_center_s + hy, pz)) * STUD) + off
        vf.append(bm.verts.new(pf))
        vb.append(bm.verts.new(pb))
    n = len(pts_xz_s)
    f_front = bm.faces.new(vf)
    f_front.material_index = mat_index
    f_back = bm.faces.new(list(reversed(vb)))
    f_back.material_index = mat_index
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vf[j], vf[i], vb[i], vb[j])).material_index = mat_index


def lathe_solid_s(bm, profile_rz_s, center_s=(0, 0, 0), segs=24, rot_euler=(0, 0, 0), mat_index=0, band_mats=None):
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center_s) * STUD
    rings = []
    for r, z in profile_rz_s:
        ring = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            p = Vector((r * math.cos(ang), r * math.sin(ang), z)) * STUD
            ring.append(bm.verts.new((rot_m @ p) + c))
        rings.append(ring)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        mi = band_mats[k] if (band_mats and k < len(band_mats)) else mat_index
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i])).material_index = mi
    bm.faces.new(list(reversed(rings[0]))).material_index = band_mats[0] if band_mats else mat_index
    bm.faces.new(rings[-1]).material_index = band_mats[-1] if band_mats else mat_index


def sweep_tube_s(bm, pts_s, radii_s, segs=8, closed_loop=False, mat_index=0):
    """Build a watertight tube along a 3D polyline in stud units."""
    pts = [Vector(p) * STUD for p in pts_s]
    n = len(pts)
    rings = []
    prev_up = Vector((0.0, 0.0, 1.0))
    for i in range(n):
        if closed_loop:
            tang = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized()
        elif i == 0:
            tang = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            tang = (pts[-1] - pts[-2]).normalized()
        else:
            tang = (pts[i + 1] - pts[i - 1]).normalized()
        if abs(tang.dot(prev_up)) > 0.92:
            prev_up = Vector((1.0, 0.0, 0.0)) if abs(tang.x) < 0.8 else Vector((0.0, 1.0, 0.0))
        side = tang.cross(prev_up).normalized()
        up = side.cross(tang).normalized()
        prev_up = up
        r = radii_s[i] * STUD
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            p = pts[i] + side * (math.cos(a) * r) + up * (math.sin(a) * r)
            ring.append(bm.verts.new(p))
        rings.append(ring)

    count = n if closed_loop else n - 1
    for i in range(count):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for s in range(segs):
            ns = (s + 1) % segs
            bm.faces.new((r0[s], r0[ns], r1[ns], r1[s])).material_index = mat_index
    if not closed_loop:
        bm.faces.new(list(reversed(rings[0]))).material_index = mat_index
        bm.faces.new(rings[-1]).material_index = mat_index


def fix_all_island_normals(bm):
    """Guarantee strictly positive signed volume (outward normals) on every connected closed island."""
    bm.faces.ensure_lookup_table()
    visited = set()
    for f in bm.faces:
        if f in visited:
            continue
        stack = [f]
        group = []
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            group.append(cur)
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
            bmesh.ops.reverse_faces(bm, faces=group)


def finalize_prop_mesh(name, bm, mats, island_margin=0.02, auto_uv=True):
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for m in mats:
        obj.data.materials.append(m)
    if auto_uv:
        kl.select_only(obj)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=island_margin)
        bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def validate_prop(obj, max_tris: int = 2400, require_closed: bool = True) -> dict:
    kl.select_only(obj)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    non_manifold = [e for e in bm.edges if not e.is_manifold]
    tri_count = sum(len(f.verts) - 2 for f in bm.faces)
    has_uv = len(obj.data.uv_layers) > 0
    signed_vol = bm.calc_volume(signed=True)
    islands, inverted_islands = kl._count_inverted_islands(bm)
    has_neg_scale = any(s < 0 for s in obj.scale)
    bm.free()

    errors = []
    if require_closed and len(non_manifold) > 0:
        errors.append(f"Non-manifold edges: {len(non_manifold)}")
    if require_closed and (signed_vol <= 0 or inverted_islands > 0):
        errors.append(f"Inside-out normals (signed_vol={signed_vol:.6f}, inverted={inverted_islands})")
    if has_neg_scale:
        errors.append(f"Negative scale: {list(obj.scale)}")
    if tri_count > max_tris:
        errors.append(f"Triangles {tri_count} > budget {max_tris}")
    if not has_uv:
        errors.append("Missing UV layer")
    if errors:
        raise ValueError(f"[{obj.name}] Validation failed: " + "; ".join(errors))

    return {
        "name": obj.name,
        "triangles": tri_count,
        "islands": islands,
        "invertedIslands": inverted_islands,
        "nonManifoldEdges": len(non_manifold),
        "signedVolumeM3": round(signed_vol, 6),
        "hasUV": has_uv,
        "dimensionsStuds": [round(d / STUD, 2) for d in obj.dimensions],
    }


def export_multi_glb(objs, out_path):
    kl.ensure_dir(os.path.dirname(out_path))
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
    )


def combined_dims_studs(objs):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    return [round((max(p[i] for p in pts) - min(p[i] for p in pts)) / STUD, 2) for i in range(3)]


# =============================================================================
# Matte PBR Materials & Cycles Baker (strictly Roughness 0.62–0.94!)
# =============================================================================

def _set_ramp(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def make_pbr_mat(
    name: str,
    hi_hex: str,
    mid_hex: str,
    lo_hex: str,
    grime_hex: str = "#38342C",
    rough: float = 0.86,
    metallic: float = 0.0,
    noise_scale: float = 16.0,
    bump_strength: float = 0.08,
    stretch_vec=(1.0, 1.0, 1.0),
    ao_dist: float = 0.08,
    moss_z_max: float = 0.0,
    moss_hex: str = "#47573D",
):
    mat = bpy.data.materials.new(name)
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch_vec
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 7.0
    ns.inputs["Roughness"].default_value = 0.62
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    _set_ramp(rc.color_ramp, [
        (0.22, kl.hex_to_linear(lo_hex)),
        (0.55, kl.hex_to_linear(mid_hex)),
        (0.84, kl.hex_to_linear(hi_hex)),
    ])
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = max(4.0, noise_scale * 0.42)
    n2.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    rm = nt.nodes.new("ShaderNodeValToRGB")
    _set_ramp(rm.color_ramp, [(0.56, (0, 0, 0, 1)), (0.80, (0.58, 0.58, 0.58, 1))])
    nt.links.new(n2.outputs["Fac"], rm.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(rm.outputs["Color"], mx.inputs["Factor"])
    nt.links.new(rc.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear(grime_hex)
    col_sock = mx.outputs[2]

    if moss_z_max > 0.0:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        mz = nt.nodes.new("ShaderNodeMapRange")
        mz.clamp = True
        mz.inputs["From Min"].default_value = 0.0
        mz.inputs["From Max"].default_value = moss_z_max
        mz.inputs["To Min"].default_value = 0.72
        mz.inputs["To Max"].default_value = 0.0
        nt.links.new(sep.outputs["Z"], mz.inputs["Value"])

        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        nt.links.new(mz.outputs["Result"], mul.inputs[0])
        nt.links.new(n2.outputs["Fac"], mul.inputs[1])

        mx_m = nt.nodes.new("ShaderNodeMix")
        mx_m.data_type = "RGBA"
        mx_m.inputs[7].default_value = kl.hex_to_linear(moss_hex)
        nt.links.new(mul.outputs["Value"], mx_m.inputs["Factor"])
        nt.links.new(col_sock, mx_m.inputs[6])
        col_sock = mx_m.outputs[2]

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = True
    ao.inputs["Distance"].default_value = ao_dist
    rao = nt.nodes.new("ShaderNodeValToRGB")
    _set_ramp(rao.color_ramp, [(0.0, (0.56, 0.56, 0.56, 1.0)), (0.85, (1.0, 1.0, 1.0, 1.0))])
    nt.links.new(ao.outputs["AO"], rao.inputs["Fac"])

    mx_ao = nt.nodes.new("ShaderNodeMix")
    mx_ao.data_type = "RGBA"
    mx_ao.blend_type = "MULTIPLY"
    mx_ao.inputs["Factor"].default_value = 1.0
    nt.links.new(col_sock, mx_ao.inputs[6])
    nt.links.new(rao.outputs["Color"], mx_ao.inputs[7])
    nt.links.new(mx_ao.outputs[2], bsdf.inputs["Base Color"])

    # Strictly clamped matte roughness 0.62–0.94!
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.clamp = True
    rr.inputs["From Min"].default_value = 0.0
    rr.inputs["From Max"].default_value = 1.0
    rr.inputs["To Min"].default_value = max(0.62, rough - 0.06)
    rr.inputs["To Max"].default_value = min(0.94, rough + 0.06)
    nt.links.new(ns.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_strength
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_image_mat(name: str, img_path: str, roughness: float = 0.86, metallic: float = 0.0):
    mat = bpy.data.materials.new(name)
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = max(0.62, min(0.94, roughness))
    ti = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(img_path, check_existing=False)
    img.colorspace_settings.name = "sRGB"
    ti.image = img
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def bake_single_obj(obj, asset_name: str, metallic_val: float = 0.0, tex_size: int = 512):
    kl.ensure_dir(TEX_DIR)
    col_p = os.path.join(TEX_DIR, f"{asset_name}_color.png")
    rgh_p = os.path.join(TEX_DIR, f"{asset_name}_roughness.png")
    nrm_p = os.path.join(TEX_DIR, f"{asset_name}_normal.png")

    ic = bpy.data.images.new(f"{asset_name}_C", tex_size, tex_size, alpha=False)
    ic.colorspace_settings.name = "sRGB"
    ir = bpy.data.images.new(f"{asset_name}_R", tex_size, tex_size, alpha=False)
    ir.colorspace_settings.name = "Non-Color"
    inrm = bpy.data.images.new(f"{asset_name}_N", tex_size, tex_size, alpha=False)
    inrm.colorspace_settings.name = "Non-Color"

    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 16
    sc.cycles.use_denoising = False
    sc.render.bake.margin = 6
    sc.render.bake.use_clear = True
    sc.render.bake.use_pass_direct = False
    sc.render.bake.use_pass_indirect = False
    sc.render.bake.use_pass_color = True

    saved_metallics = []
    tex_nodes = []
    for m in obj.data.materials:
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            saved_metallics.append((bsdf, bsdf.inputs["Metallic"].default_value))
            bsdf.inputs["Metallic"].default_value = 0.0
        t = nt.nodes.new("ShaderNodeTexImage")
        nt.nodes.active = t
        tex_nodes.append((nt, t))

    kl.select_only(obj)

    for _, t in tex_nodes:
        t.image = ic
    bpy.ops.object.bake(type="DIFFUSE")
    ic.filepath_raw = col_p; ic.file_format = "PNG"; ic.save()

    for bsdf, mv in saved_metallics:
        bsdf.inputs["Metallic"].default_value = mv

    for _, t in tex_nodes:
        t.image = ir
    bpy.ops.object.bake(type="ROUGHNESS")
    ir.filepath_raw = rgh_p; ir.file_format = "PNG"; ir.save()

    for _, t in tex_nodes:
        t.image = inrm
    bpy.ops.object.bake(type="NORMAL")
    inrm.filepath_raw = nrm_p; inrm.file_format = "PNG"; inrm.save()

    bm_mat = bpy.data.materials.new(f"M_{asset_name}_Baked")
    if bpy.app.version < (5, 0, 0):
        bm_mat.use_nodes = True
    nt = bm_mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic_val
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    for p, cs, sock in [(col_p, "sRGB", "Base Color"), (rgh_p, "Non-Color", "Roughness")]:
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = bpy.data.images.load(p, check_existing=False)
        ti.image.colorspace_settings.name = cs
        nt.links.new(ti.outputs["Color"], bsdf.inputs[sock])

    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = bpy.data.images.load(nrm_p, check_existing=False)
    tn.image.colorspace_settings.name = "Non-Color"
    nrm_node = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tn.outputs["Color"], nrm_node.inputs["Color"])
    nt.links.new(nrm_node.outputs["Normal"], bsdf.inputs["Normal"])

    obj.data.materials.clear()
    obj.data.materials.append(bm_mat)
    return (col_p, rgh_p, nrm_p)


def make_front_canvas_s(name, img_path, x_half_s, z_bot_s, z_top_s, y_front_s, y_back_s, rot_euler=(0, 0, 0), offset_s=(0, 0, 0), roughness=0.88):
    """Watertight thin rectangular canvas whose -Y front face maps EXACTLY (0..1, 0..1)."""
    bm = bmesh.new()
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    off = Vector(offset_s) * STUD

    def pt(x, y, z):
        return rot_m @ (Vector((x, y, z)) * STUD) + off

    v0 = bm.verts.new(pt(-x_half_s, y_front_s, z_bot_s))
    v1 = bm.verts.new(pt(+x_half_s, y_front_s, z_bot_s))
    v2 = bm.verts.new(pt(+x_half_s, y_front_s, z_top_s))
    v3 = bm.verts.new(pt(-x_half_s, y_front_s, z_top_s))
    v4 = bm.verts.new(pt(-x_half_s, y_back_s, z_bot_s))
    v5 = bm.verts.new(pt(+x_half_s, y_back_s, z_bot_s))
    v6 = bm.verts.new(pt(+x_half_s, y_back_s, z_top_s))
    v7 = bm.verts.new(pt(-x_half_s, y_back_s, z_top_s))

    f_front = bm.faces.new((v0, v1, v2, v3))
    bm.faces.new((v5, v4, v7, v6))
    bm.faces.new((v4, v0, v3, v7))
    bm.faces.new((v1, v5, v6, v2))
    bm.faces.new((v4, v5, v1, v0))
    bm.faces.new((v3, v2, v6, v7))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    uv_layer = bm.loops.layers.uv.new("UVMap")
    uv_front_coords = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for f in bm.faces:
        if f == f_front:
            for loop, uv in zip(f.loops, uv_front_coords):
                loop[uv_layer].uv = uv
        else:
            for loop in f.loops:
                loop[uv_layer].uv = (0.03, 0.03)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(make_image_mat(f"M_{name}", img_path, roughness=roughness))
    return obj


# =============================================================================
# 1–3. NISAN SIKLUS 1951 / 1966 / 1981 (Stepped Javanese Maesan Headstones)
# =============================================================================

def _build_nisan(variant_name, png_name, total_h_s, tilt_y_deg=0.0, chipped=False, crisp_finial=False, stone_hi="#80847C", stone_mid="#62665F", stone_lo="#464A44", moss_z=0.35):
    reset_scene_clean()
    mats = [
        make_pbr_mat(f"{variant_name}_Stone", stone_hi, stone_mid, stone_lo, "#3B4236", rough=0.90, noise_scale=12.0, bump_strength=0.14, ao_dist=0.14, moss_z_max=moss_z),
        make_pbr_mat(f"{variant_name}_Trim",  "#6C7068", "#50544D", "#3A3E38", "#343B30", rough=0.92, noise_scale=18.0, bump_strength=0.16, ao_dist=0.10, moss_z_max=moss_z * 1.15),
    ]
    bm = bmesh.new()
    # Grounded stepped plinth base (1.80 W x 0.60 D studs, flat on Z=0!)
    box_s(bm, (1.80, 0.60, 0.34), (0.0, 0.0, 0.17), bevel_s=0.04, mat_index=1)
    # Second chamfered collar tier
    box_s(bm, (1.48, 0.50, 0.26), (0.0, 0.0, 0.47), bevel_s=0.035, mat_index=0)

    # Arched maesan upright body profile (from z=0.58 up to total_h_s - 0.16 finial!)
    slab_top = total_h_s - (0.20 if crisp_finial else 0.12)
    sh_z = slab_top * 0.72
    hw = 0.66
    pts = [(-hw, 0.58), (hw, 0.58), (hw, sh_z)]
    # Smooth stepped Javanese gunungan/arch crown
    arch_segs = 10
    for i in range(1, arch_segs):
        t = i / arch_segs
        ang = t * math.pi
        px = math.cos(ang) * hw
        s = math.sin(ang)
        pz = sh_z + (s ** 0.80) * (slab_top - sh_z)
        if chipped and i in (1, 2):
            px *= 0.82
            pz -= 0.10 * (3 - i)
        pts.append((px, pz))
    pts.append((-hw, sh_z))

    rot_rad = (0.0, math.radians(tilt_y_deg), 0.0)
    extrude_xz_s(bm, pts, y_thick_s=0.38, y_center_s=0.0, rot_euler=rot_rad, mat_index=0)

    # Molded side shoulder pilasters framing the carved plaque recess cleanly
    for sx in (-1.0, 1.0):
        box_s(bm, (0.14, 0.42, 1.48), (sx * 0.59, 0.0, 1.38), rot_euler=rot_rad, bevel_s=0.02, mat_index=1)
    # Crown stepped lotus finial cap seated deeply into arch crest (zero hovering gap!)
    fin_w = 0.46 if crisp_finial else 0.38
    fin_h = 0.24 if crisp_finial else 0.18
    box_s(bm, (fin_w, 0.34, fin_h * 0.85), (0.0, 0.0, slab_top + fin_h * 0.02 - 0.03), rot_euler=rot_rad, bevel_s=0.03, mat_index=1)
    if crisp_finial:
        box_s(bm, (0.28, 0.28, 0.16), (0.0, 0.0, slab_top + fin_h * 0.56 - 0.02), rot_euler=rot_rad, bevel_s=0.035, mat_index=0)
    # Small recessed horizontal plinth ledge right beneath plaque
    box_s(bm, (1.06, 0.44, 0.12), (0.0, 0.0, 0.66), rot_euler=rot_rad, bevel_s=0.02, mat_index=1)

    body_obj = finalize_prop_mesh(f"{variant_name}_body", bm, mats, island_margin=0.02)
    meta_body = validate_prop(body_obj, max_tris=900, require_closed=True)
    bake_single_obj(body_obj, f"{variant_name}_body", metallic_val=0.0, tex_size=512)

    # Front UV canvas plaque (exact 512:640 = 0.80 aspect ratio -> 1.00 W x 1.25 H studs!)
    img_path = os.path.join(ACT1D_TEX_DIR, png_name)
    canvas_obj = make_front_canvas_s(
        f"{variant_name}_canvas",
        img_path,
        x_half_s=0.50,
        z_bot_s=0.74,
        z_top_s=1.99,
        y_front_s=-0.205,
        y_back_s=-0.185,
        rot_euler=rot_rad,
        roughness=0.90,
    )
    meta_canvas = validate_prop(canvas_obj, max_tris=50, require_closed=True)

    glb = os.path.join(MESH_DIR, f"{variant_name}.glb")
    export_multi_glb([body_obj, canvas_obj], glb)
    return {
        "name": variant_name,
        "triangles": meta_body["triangles"] + meta_canvas["triangles"],
        "nonManifoldEdges": meta_body["nonManifoldEdges"] + meta_canvas["nonManifoldEdges"],
        "invertedIslands": meta_body["invertedIslands"] + meta_canvas["invertedIslands"],
        "separateParts": [body_obj.name, canvas_obj.name],
        "dimensionsStuds": combined_dims_studs([body_obj, canvas_obj]),
        "glb": glb,
    }


def build_nisan_1951():
    return _build_nisan(
        "nisan_siklus_1951_1996", "nisan_1951.png",
        total_h_s=3.00, tilt_y_deg=-1.8, chipped=False, crisp_finial=False,
        stone_hi="#787C73", stone_mid="#5B5F57", stone_lo="#42463F", moss_z=0.40,
    )


def build_nisan_1966():
    return _build_nisan(
        "nisan_siklus_1966_1996", "nisan_1966.png",
        total_h_s=2.95, tilt_y_deg=+2.4, chipped=True, crisp_finial=False,
        stone_hi="#7C8078", stone_mid="#5E625B", stone_lo="#444842", moss_z=0.34,
    )


def build_nisan_1981():
    return _build_nisan(
        "nisan_siklus_1981_1996", "nisan_1981_r.png",
        total_h_s=3.05, tilt_y_deg=0.0, chipped=False, crisp_finial=True,
        stone_hi="#868A82", stone_mid="#676B64", stone_lo="#4B4F48", moss_z=0.22,
    )


# =============================================================================
# 4. KENTONGAN BAMBU 1996 (~0.85 W x 3.2 H x 0.75 D studs, hollow + cord + striker)
# =============================================================================

def _make_hollow_slit_bamboo_bm(bm, r_out_s=0.32, r_in_s=0.24, z0_s=0.26, z1_s=2.42, slit_half_ang_deg=15.0, segs_arc=18, mat_outer=0, mat_inner=1, mat_node=2):
    """Build a 100% closed watertight hollowed bamboo drum with real front (-Y) slit cavity!"""
    # Center slit faces -Y (angle = -90 deg = 270 deg).
    # Arc runs from (-90 + slit_half) around back (+Y) to (270 - slit_half)
    a_start = math.radians(-90.0 + slit_half_ang_deg)
    a_end = math.radians(270.0 - slit_half_ang_deg)
    z_rings = [z0_s, z0_s + 0.14, 1.32, z1_s - 0.14, z1_s]
    bulges = [0.025, 0.0, 0.022, 0.0, 0.025]

    outer_rings = []
    inner_rings = []
    for zi, (z, bg) in enumerate(zip(z_rings, bulges)):
        ro = (r_out_s + bg) * STUD
        ri = r_in_s * STUD
        o_r, i_r = [], []
        for s in range(segs_arc + 1):
            a = a_start + (a_end - a_start) * (s / segs_arc)
            ca, sa = math.cos(a), math.sin(a)
            o_r.append(bm.verts.new(Vector((ca * ro, sa * ro, z * STUD))))
            i_r.append(bm.verts.new(Vector((ca * ri, sa * ri, z * STUD))))
        outer_rings.append(o_r)
        inner_rings.append(i_r)

    nz = len(z_rings)
    for k in range(nz - 1):
        mi_o = mat_node if k in (0, nz - 2) else mat_outer
        for s in range(segs_arc):
            bm.faces.new((outer_rings[k][s], outer_rings[k][s + 1], outer_rings[k + 1][s + 1], outer_rings[k + 1][s])).material_index = mi_o
            bm.faces.new((inner_rings[k][s + 1], inner_rings[k][s], inner_rings[k + 1][s], inner_rings[k + 1][s + 1])).material_index = mat_inner
        # Left & right vertical slit edge walls (watertight C-section bridge!)
        bm.faces.new((inner_rings[k][0], outer_rings[k][0], outer_rings[k + 1][0], inner_rings[k + 1][0])).material_index = mat_inner
        bm.faces.new((outer_rings[k][-1], inner_rings[k][-1], inner_rings[k + 1][-1], outer_rings[k + 1][-1])).material_index = mat_inner

    # Top & bottom annular C-ring end caps connecting outer <-> inner
    for s in range(segs_arc):
        bm.faces.new((outer_rings[0][s + 1], outer_rings[0][s], inner_rings[0][s], inner_rings[0][s + 1])).material_index = mat_node
        bm.faces.new((outer_rings[-1][s], outer_rings[-1][s + 1], inner_rings[-1][s + 1], inner_rings[-1][s])).material_index = mat_node

    # Watertight bottom & top solid bamboo septum end plugs (recessed slightly inside C-drum so slit stays deep & hollow!)
    cyl_s(bm, r_out_s + 0.015, r_out_s + 0.015, 0.28, (0.0, 0.0, 0.14), segs=18, mat_index=mat_node)
    cyl_s(bm, r_out_s + 0.015, r_out_s + 0.015, 0.24, (0.0, 0.0, 2.52), segs=18, mat_index=mat_node)
    # Tapered carved top hanger lug knob
    cyl_s(bm, 0.22, 0.13, 0.26, (0.0, 0.0, 2.75), segs=14, mat_index=mat_node)


def build_kentongan_bambu_1996():
    reset_scene_clean()
    # 0=aged golden-olive bamboo culm, 1=dark hollow cavity interior, 2=weathered dark bamboo node rings, 3=hemp rope cord
    mats_body = [
        make_pbr_mat("KT_Bamboo", "#968152", "#7B6840", "#5B4B2E", "#413726", rough=0.78, noise_scale=18.0, bump_strength=0.10, stretch_vec=(6.0, 6.0, 0.8), ao_dist=0.12),
        make_pbr_mat("KT_Cavity", "#2B2219", "#1E1711", "#140F0B", "#1A1510", rough=0.94, noise_scale=22.0, bump_strength=0.12),
        make_pbr_mat("KT_Node",   "#5C4A2F", "#473824", "#33281A", "#2C261A", rough=0.86, noise_scale=24.0, bump_strength=0.14),
        make_pbr_mat("KT_Cord",   "#9E8B67", "#806E4F", "#5F5139", "#423928", rough=0.94, noise_scale=42.0, bump_strength=0.16),
    ]
    bm = bmesh.new()
    _make_hollow_slit_bamboo_bm(bm, r_out_s=0.31, r_in_s=0.23, z0_s=0.26, z1_s=2.42, slit_half_ang_deg=18.0, segs_arc=18, mat_outer=0, mat_inner=1, mat_node=2)

    # Hemp cord collar wraps around neck lug + overhead hanging loop rising up to Z=3.20 studs!
    collar_pts = [(math.cos(a) * 0.195, math.sin(a) * 0.195, 2.74) for a in [2 * math.pi * i / 12 for i in range(12)]]
    sweep_tube_s(bm, collar_pts, [0.032] * 12, segs=6, closed_loop=True, mat_index=3)
    loop_pts = [
        (-0.18, 0.0, 2.74), (-0.17, 0.0, 2.94), (-0.11, 0.0, 3.12),
        (0.0, 0.0, 3.17), (0.11, 0.0, 3.12), (0.17, 0.0, 2.94), (0.18, 0.0, 2.74),
    ]
    sweep_tube_s(bm, loop_pts, [0.028] * len(loop_pts), segs=6, closed_loop=False, mat_index=3)

    body_obj = finalize_prop_mesh("kentongan_bambu_body", bm, mats_body, island_margin=0.02)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38.0))
    meta_body = validate_prop(body_obj, max_tris=1200, require_closed=True)
    bake_single_obj(body_obj, "kentongan_bambu_body", metallic_val=0.0, tex_size=512)

    # Separate paired wooden striker rod ("kentongan_striker") resting snugly against drum side (zero air gap!)
    mats_st = [
        make_pbr_mat("KT_Striker", "#6D5137", "#523C28", "#3B2B1C", "#291E14", rough=0.84, noise_scale=22.0, bump_strength=0.10, stretch_vec=(6.0, 6.0, 1.0)),
    ]
    bm_s = bmesh.new()
    # Turned wooden mallet profile (handle narrow -> rounded striking club head), total length ~1.48 studs
    st_profile = [
        (0.038, -0.74), (0.048, -0.68), (0.042, -0.45), (0.052, -0.15),
        (0.078, +0.25), (0.088, +0.52), (0.076, +0.68), (0.042, +0.74),
    ]
    lathe_solid_s(bm_s, st_profile, center_s=(0.355, -0.05, 0.90), segs=12, rot_euler=(math.radians(6.0), math.radians(-6.0), 0.0), mat_index=0)
    striker_obj = finalize_prop_mesh("kentongan_striker", bm_s, mats_st, island_margin=0.03)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(42.0))
    meta_striker = validate_prop(striker_obj, max_tris=350, require_closed=True)
    bake_single_obj(striker_obj, "kentongan_striker", metallic_val=0.0, tex_size=256)

    glb = os.path.join(MESH_DIR, "kentongan_bambu_1996.glb")
    export_multi_glb([body_obj, striker_obj], glb)
    return {
        "name": "kentongan_bambu_1996",
        "triangles": meta_body["triangles"] + meta_striker["triangles"],
        "nonManifoldEdges": meta_body["nonManifoldEdges"] + meta_striker["nonManifoldEdges"],
        "invertedIslands": meta_body["invertedIslands"] + meta_striker["invertedIslands"],
        "separateParts": [body_obj.name, striker_obj.name],
        "dimensionsStuds": combined_dims_studs([body_obj, striker_obj]),
        "glb": glb,
    }


# =============================================================================
# 5. PAPAN PERINGATAN BERINGIN (~3.8 W x 5.4 H x 0.45 D studs)
# =============================================================================

def build_papan_peringatan_beringin_1996():
    reset_scene_clean()
    mats = [
        make_pbr_mat("PP_Teak",  "#5C4634", "#473526", "#33251A", "#2A241A", rough=0.88, noise_scale=12.0, bump_strength=0.14, stretch_vec=(1.2, 1.2, 6.0), moss_z_max=0.35),
        make_pbr_mat("PP_Board", "#503C2C", "#3D2D21", "#2B2017", "#272419", rough=0.90, noise_scale=14.0, bump_strength=0.12, stretch_vec=(6.0, 1.0, 1.2)),
        make_pbr_mat("PP_Stone", "#767A72", "#595D56", "#42463F", "#3A4434", rough=0.93, noise_scale=16.0, bump_strength=0.16, moss_z_max=0.22),
        make_pbr_mat("PP_Rust",  "#6E4A36", "#503526", "#38241A", "#2A1B13", rough=0.78, metallic=0.32, noise_scale=28.0, bump_strength=0.08),
    ]
    bm = bmesh.new()
    # Twin sturdy dark-teak posts anchored cleanly at Z=0 with small mossy stone collars!
    for sx in (-1.38, +1.38):
        box_s(bm, (0.44, 0.44, 0.30), (sx, 0.0, 0.15), bevel_s=0.04, mat_index=2)
        box_s(bm, (0.30, 0.30, 5.10), (sx, 0.0, 2.75), bevel_s=0.025, mat_index=0)
        # Beveled weathered post cap
        box_s(bm, (0.36, 0.36, 0.10), (sx, 0.0, 5.35), bevel_s=0.025, mat_index=0)
    # Rear horizontal timber cross-braces spanning strictly between posts!
    for bz in (3.15, 4.45):
        box_s(bm, (3.20, 0.12, 0.22), (0.0, +0.08, bz), bevel_s=0.015, mat_index=0)
    # Subtle lower knee-brace rail for sturdiness
    box_s(bm, (2.46, 0.16, 0.18), (0.0, 0.0, 1.55), bevel_s=0.015, mat_index=0)

    # Slight downward/forward weathered board tilt (+4.5 deg around X? Wait: -Y face tilts slightly up/skyward -> -4 deg!)
    tilt_rad = (math.radians(-4.0), 0.0, 0.0)
    board_ctr = (0.0, -0.18, 3.82)
    # Backing dark-teak plank board (3.76 W x 2.50 H = exact 768:512 = 1.50 aspect!)
    box_s(bm, (3.76, 0.14, 2.50), board_ctr, rot_euler=tilt_rad, bevel_s=0.02, mat_index=1)
    # Sloped narrow weathered rain-hood cap trim crowning top of plank board
    box_s(bm, (3.88, 0.30, 0.10), (0.0, -0.22, 5.12), rot_euler=(math.radians(+10.0), 0.0, 0.0), bevel_s=0.015, mat_index=0)
    # 4 rusted mounting bolt plates on rear face where braces meet posts
    for sx in (-1.38, +1.38):
        for bz in (3.15, 4.45):
            box_s(bm, (0.12, 0.06, 0.12), (sx, +0.16, bz), bevel_s=0.01, mat_index=3)

    frame_obj = finalize_prop_mesh("papan_peringatan_frame", bm, mats, island_margin=0.02)
    meta_frame = validate_prop(frame_obj, max_tris=900, require_closed=True)
    bake_single_obj(frame_obj, "papan_peringatan_frame", metallic_val=0.05, tex_size=512)

    # Separate flat UV-mapped front sign canvas seated cleanly proud of plank face!
    sign_png = os.path.join(ACT1D_TEX_DIR, "papan_beringin_1996.png")
    canvas_obj = make_front_canvas_s(
        "papan_peringatan_canvas",
        sign_png,
        x_half_s=1.84,
        z_bot_s=-1.22,
        z_top_s=+1.22,
        y_front_s=-0.085,
        y_back_s=-0.068,
        rot_euler=tilt_rad,
        offset_s=board_ctr,
        roughness=0.88,
    )
    meta_canvas = validate_prop(canvas_obj, max_tris=50, require_closed=True)

    glb = os.path.join(MESH_DIR, "papan_peringatan_beringin_1996.glb")
    export_multi_glb([frame_obj, canvas_obj], glb)
    return {
        "name": "papan_peringatan_beringin_1996",
        "triangles": meta_frame["triangles"] + meta_canvas["triangles"],
        "nonManifoldEdges": meta_frame["nonManifoldEdges"] + meta_canvas["nonManifoldEdges"],
        "invertedIslands": meta_frame["invertedIslands"] + meta_canvas["invertedIslands"],
        "separateParts": [frame_obj.name, canvas_obj.name],
        "dimensionsStuds": combined_dims_studs([frame_obj, canvas_obj]),
        "glb": glb,
    }


# =============================================================================
# 6. PAPAN PETA DESA 1996 (~5.6 W x 4.0 H x 0.28 D studs)
# =============================================================================

def build_papan_peta_desa_1996():
    reset_scene_clean()
    mats = [
        make_pbr_mat("PM_Teak",  "#654632", "#4E3525", "#382519", "#281C13", rough=0.76, noise_scale=16.0, bump_strength=0.09, stretch_vec=(1.2, 1.0, 5.0)),
        make_pbr_mat("PM_Back",  "#554334", "#433428", "#31261D", "#251D16", rough=0.90, noise_scale=20.0, bump_strength=0.10),
        make_pbr_mat("PM_Brass", "#A88D52", "#88703D", "#66522C", "#42361F", rough=0.62, metallic=0.48, noise_scale=26.0, bump_strength=0.04),
    ]
    bm = bmesh.new()
    # Outer beveled teak frame: 5.60 W x 4.00 H x 0.28 D, resting solidly on Z=0, front = -Y!
    w, h, d = 5.60, 4.00, 0.28
    rail = 0.28
    hw = w * 0.5
    # Left & right vertical stiles
    for sx in (-1.0, 1.0):
        box_s(bm, (rail, d, h), (sx * (hw - rail * 0.5), 0.0, h * 0.5), bevel_s=0.025, mat_index=0)
    # Top & bottom horizontal rails tucked cleanly between stiles (zero Z-fighting!)
    inner_w = w - rail * 2.0 - 0.004
    box_s(bm, (inner_w, d, rail), (0.0, 0.0, h - rail * 0.5), bevel_s=0.025, mat_index=0)
    box_s(bm, (inner_w, d, rail), (0.0, 0.0, rail * 0.5), bevel_s=0.025, mat_index=0)
    # Inner stepped moulding lip framing the map canvas
    box_s(bm, (inner_w + 0.04, 0.08, 0.09), (0.0, -0.05, h - rail - 0.04), bevel_s=0.01, mat_index=0)
    box_s(bm, (inner_w + 0.04, 0.08, 0.09), (0.0, -0.05, rail + 0.04), bevel_s=0.01, mat_index=0)
    # Solid hardboard backing panel
    box_s(bm, (w - 0.20, 0.08, h - 0.20), (0.0, +0.08, h * 0.5), bevel_s=0.01, mat_index=1)
    # Corner matte-brass mounting brackets on frame front face
    for sx in (-1.0, 1.0):
        for sz in (0.14, h - 0.14):
            box_s(bm, (0.24, 0.04, 0.24), (sx * (hw - 0.14), -0.145, sz), bevel_s=0.008, mat_index=2)

    frame_obj = finalize_prop_mesh("papan_peta_desa_frame", bm, mats, island_margin=0.02)
    meta_frame = validate_prop(frame_obj, max_tris=700, require_closed=True)
    bake_single_obj(frame_obj, "papan_peta_desa_frame", metallic_val=0.06, tex_size=512)

    # Exact aspect canvas (5.00 W x 3.40 H -> ~1.47, very close to 1024/768=1.33 -> actually let's match 1.333 EXACTLY!)
    # Frame inner opening = 5.04 W x 3.44 H. Keep map 4.92 W x 3.40 H (clean minimal border mat) OR 4.58 x 3.44 centered?
    # Better: slight thin cream mat? Actually 5.00 x 3.40 stretches only 10%, barely noticeable — wait, let's fit exact 4.96 x 3.38 using slightly thicker inner top/bottom? No, keep aspect clean: inner width=5.00, height=3.44; match photo width=4.96, height=3.44 -> 1.44 vs 1.33 (only 8%!). Or 5.04 x 3.44 -> make outer width 5.60, rail_x=0.45 -> opening = 4.70 x 3.44 -> 4.70/3.44 = 1.366 (virtually 1:1 with 1.333!)
    # Actually frame opening already is 5.04 x 3.44; placing canvas 4.92 x 3.40 keeps aspect tidy; let's check visually in preview!
    map_png = os.path.join(ACT1D_TEX_DIR, "peta_desa_1996.png")
    canvas_obj = make_front_canvas_s(
        "papan_peta_desa_canvas",
        map_png,
        x_half_s=2.48,
        z_bot_s=0.31,
        z_top_s=3.69,
        y_front_s=-0.02,
        y_back_s=+0.05,
        roughness=0.84,
    )
    meta_canvas = validate_prop(canvas_obj, max_tris=50, require_closed=True)

    glb = os.path.join(MESH_DIR, "papan_peta_desa_1996.glb")
    export_multi_glb([frame_obj, canvas_obj], glb)
    return {
        "name": "papan_peta_desa_1996",
        "triangles": meta_frame["triangles"] + meta_canvas["triangles"],
        "nonManifoldEdges": meta_frame["nonManifoldEdges"] + meta_canvas["nonManifoldEdges"],
        "invertedIslands": meta_frame["invertedIslands"] + meta_canvas["invertedIslands"],
        "separateParts": [frame_obj.name, canvas_obj.name],
        "dimensionsStuds": combined_dims_studs([frame_obj, canvas_obj]),
        "glb": glb,
    }


# =============================================================================
# 7. SAJADAH 1996 (~2.35 W x 4.10 L x 0.07 H studs, flat on Z=0, mihrab -> -Y)
# =============================================================================

def build_sajadah_1996():
    reset_scene_clean()
    # Watertight beveled thin woven mat body + top exact UV mapped to sajadah_1996.png!
    # Main cloth body: 2.35 W (X) x 3.70 L (Y) x 0.07 H (Z), plus short cream woven fringe tassels (+0.20 on each end -> 4.10 L total!)
    w_s, l_s, h_s = 2.35, 3.70, 0.07
    bm = bmesh.new()
    # Slight subdivided beveled cloth grid so edges gently round downward onto floor (soft woven feel!)
    nx, ny = 6, 8
    top_v, bot_v = [], []
    for iy in range(ny + 1):
        ty = iy / ny
        y = (-0.5 + ty) * l_s * STUD
        row_t, row_b = [], []
        for ix in range(nx + 1):
            tx = ix / nx
            x = (-0.5 + tx) * w_s * STUD
            edge_x = 1.0 - abs(tx - 0.5) * 2.0
            edge_y = 1.0 - abs(ty - 0.5) * 2.0
            edge = min(edge_x, edge_y)
            # Soft rounded pillow edge lip + tiny natural woven ripple so it never looks like rigid plywood
            z_top = (0.042 + 0.028 * min(1.0, edge * 4.0) + 0.004 * math.sin(ty * math.pi * 3.0) * edge_x) * STUD
            z_bot = 0.0
            row_t.append(bm.verts.new(Vector((x, y, z_top))))
            row_b.append(bm.verts.new(Vector((x, y, z_bot))))
        top_v.append(row_t)
        bot_v.append(row_b)

    top_faces = []
    for iy in range(ny):
        for ix in range(nx):
            ft = bm.faces.new((top_v[iy][ix], top_v[iy][ix + 1], top_v[iy + 1][ix + 1], top_v[iy + 1][ix]))
            ft.material_index = 0
            top_faces.append(ft)
            fb = bm.faces.new((bot_v[iy][ix + 1], bot_v[iy][ix], bot_v[iy + 1][ix], bot_v[iy + 1][ix + 1]))
            fb.material_index = 0
    # Outer vertical hem edges
    for ix in range(nx):
        bm.faces.new((bot_v[0][ix], bot_v[0][ix + 1], top_v[0][ix + 1], top_v[0][ix])).material_index = 0
        bm.faces.new((bot_v[ny][ix + 1], bot_v[ny][ix], top_v[ny][ix], top_v[ny][ix + 1])).material_index = 0
    for iy in range(ny):
        bm.faces.new((bot_v[iy + 1][0], bot_v[iy][0], top_v[iy][0], top_v[iy + 1][0])).material_index = 0
        bm.faces.new((bot_v[iy][nx], bot_v[iy + 1][nx], top_v[iy + 1][nx], top_v[iy][nx])).material_index = 0

    fix_all_island_normals(bm)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    # Assign exact (0..1, 0..1) planar UVs so mihrab arch apex points toward -Y (Blender front)!
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co
            u = (co.x / (w_s * STUD)) + 0.5
            # Map -Y (arch top) -> v=1.0, +Y (bottom) -> v=0.0!
            v = 0.5 - (co.y / (l_s * STUD))
            loop[uv_layer].uv = (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))

    # Add short woven cotton fringe tassels along BOTH short ends (-Y and +Y), closed solids!
    rng = random.Random(199607)
    fringe_mat = make_image_mat("M_Sajadah_Fringe", os.path.join(ACT1D_TEX_DIR, "sajadah_1996.png"), roughness=0.94)
    # Note: Keep fringe as material_index 1 so it samples cream bone cleanly!
    bm_f = bmesh.new()
    for end_sign in (-1.0, 1.0):
        count = 18
        for i in range(count):
            fx = (-0.5 + (i + 0.5) / count) * (w_s - 0.08)
            flen = 0.19 + rng.uniform(-0.02, 0.02)
            yaw = rng.uniform(-0.08, 0.08)
            box_s(bm_f, (0.048, flen, 0.024), (fx, end_sign * (l_s * 0.5 + flen * 0.5 - 0.01), 0.015), rot_euler=(0.0, 0.0, yaw), bevel_s=0.0, mat_index=0)
    fix_all_island_normals(bm_f)
    uv_f = bm_f.loops.layers.uv.new("UVMap")
    for f in bm_f.faces:
        for loop in f.loops:
            loop[uv_f].uv = (0.04, 0.99)  # Clean cream-bone top border swatch of sajadah_1996.png!

    mesh_mat = bpy.data.meshes.new("sajadah_mat")
    bm.to_mesh(mesh_mat); bm.free()
    mat_obj = bpy.data.objects.new("sajadah_mat", mesh_mat)
    bpy.context.collection.objects.link(mat_obj)
    mat_obj.data.materials.append(make_image_mat("M_Sajadah_1996", os.path.join(ACT1D_TEX_DIR, "sajadah_1996.png"), roughness=0.93))

    mesh_fr = bpy.data.meshes.new("sajadah_fringe")
    bm_f.to_mesh(mesh_fr); bm_f.free()
    fr_obj = bpy.data.objects.new("sajadah_fringe", mesh_fr)
    bpy.context.collection.objects.link(fr_obj)
    fr_obj.data.materials.append(fringe_mat)

    m1 = validate_prop(mat_obj, max_tris=600, require_closed=True)
    m2 = validate_prop(fr_obj, max_tris=1400, require_closed=True)
    glb = os.path.join(MESH_DIR, "sajadah_1996.glb")
    export_multi_glb([mat_obj, fr_obj], glb)
    return {
        "name": "sajadah_1996",
        "triangles": m1["triangles"] + m2["triangles"],
        "nonManifoldEdges": m1["nonManifoldEdges"] + m2["nonManifoldEdges"],
        "invertedIslands": m1["invertedIslands"] + m2["invertedIslands"],
        "separateParts": [mat_obj.name, fr_obj.name],
        "dimensionsStuds": combined_dims_studs([mat_obj, fr_obj]),
        "glb": glb,
    }


# =============================================================================
# 8. ROLL FILM 35MM 1996 (~0.34 dia x 0.56 H studs, fictional "NUSA 400" matte)
# =============================================================================

def _make_nusa400_label_png(out_path):
    """Create a crisp unbranded matte 1996 'NUSA 400' 35mm film label wrap framed cleanly for front (-Y) readability."""
    import subprocess
    code = (
        "from PIL import Image, ImageDraw, ImageFont; "
        "import numpy as np; "
        "w,h=512,256; "
        "img=Image.new('RGB',(w,h),(46,44,42)); dr=ImageDraw.Draw(img); "
        "dr.rectangle([0,24,w,164], fill=(166,134,68)); "
        "dr.rectangle([0,164,w,182], fill=(42,38,34)); "
        "dr.rectangle([0,182,w,200], fill=(116,74,56)); "
        "f1=ImageFont.truetype(r'C:\\Windows\\Fonts\\bahnschrift.ttf',34); "
        "f2=ImageFont.truetype(r'C:\\Windows\\Fonts\\bahnschrift.ttf',19); "
        "dr.text((262,84),'NUSA 400',font=f1,fill=(34,30,26),anchor='mm'); "
        "dr.text((262,128),'35mm · 36 EXP',font=f2,fill=(48,40,30),anchor='mm'); "
        "dr.text((112,84),'400',font=f2,fill=(48,40,30),anchor='mm'); "
        "dr.text((112,128),'36',font=f2,fill=(48,40,30),anchor='mm'); "
        "rng=np.random.default_rng(1996); arr=np.clip(np.asarray(img,float)+rng.normal(0,3.8,(h,w,1)),0,255).astype('uint8'); "
        f"Image.fromarray(arr).save(r'{out_path}')"
    )
    subprocess.run(["python", "-c", code], check=True)
    return out_path


def build_roll_film_35mm_1996():
    reset_scene_clean()
    label_png = os.path.join(TEX_DIR, "roll_film_nusa400_wrap.png")
    kl.ensure_dir(TEX_DIR)
    _make_nusa400_label_png(label_png)

    mats_cap = [
        make_pbr_mat("RF_Metal", "#3B3C3D", "#2E2F30", "#222324", "#2E261E", rough=0.64, metallic=0.38, noise_scale=30.0, bump_strength=0.05),
        make_pbr_mat("RF_Ochre", "#B59148", "#977738", "#755B2B", "#473A24", rough=0.78, metallic=0.0, noise_scale=28.0, bump_strength=0.04),
        make_pbr_mat("RF_Film",  "#4D3A2D", "#3B2C21", "#2A1F17", "#1F1711", rough=0.66, metallic=0.05, noise_scale=24.0, bump_strength=0.03),
    ]

    bm = bmesh.new()
    # Closed-solid canister body (0.34 dia -> r=0.17 studs, crimped ends, top spool nub -> total H = 0.56 studs!)
    profile = [
        (0.145, 0.000),
        (0.168, 0.015),  # Lower crimped rim
        (0.170, 0.042),
        (0.158, 0.050),  # Lower neck groove
        (0.158, 0.415),  # Cylindrical wrap zone
        (0.170, 0.425),  # Upper crimped rim
        (0.168, 0.456),
        (0.142, 0.468),  # Top rim bevel
        (0.068, 0.470),  # Central spool collar
        (0.068, 0.548),  # Top protruding spool nub (total H = 0.56 with tip cap!)
        (0.058, 0.560),
    ]
    band_mats = [0, 0, 0, 1, 0, 0, 0, 0, 0, 0]
    lathe_solid_s(bm, profile, center_s=(0.0, 0.0, 0.0), segs=22, band_mats=band_mats)

    # Velvety light-trap slot lip emerging slightly on front-right (+X/-Y side)
    box_s(bm, (0.044, 0.036, 0.365), (+0.156, -0.052, 0.232), rot_euler=(0.0, 0.0, math.radians(-18.0)), bevel_s=0.005, mat_index=0)
    # Slight curled thin 35mm film leader tab (authentic tapered lower-height tongue emerging ~0.10 studs!)
    tab_pts = [
        (+0.162, -0.054, 0.232),
        (+0.194, -0.068, 0.232),
        (+0.220, -0.092, 0.232),
    ]
    for i in range(len(tab_pts) - 1):
        p0, p1 = Vector(tab_pts[i]), Vector(tab_pts[i + 1])
        dv = p1 - p0
        yaw = math.atan2(dv.y, dv.x)
        mid = (p0 + p1) * 0.5
        ht = 0.238 if i == 0 else 0.165  # Tapered leader tongue cut!
        zc = 0.232 if i == 0 else 0.196
        box_s(bm, (dv.length + 0.005, 0.006, ht), (mid.x, mid.y, zc), rot_euler=(0.0, 0.0, yaw), bevel_s=0.001, mat_index=2)

    body_obj = finalize_prop_mesh("roll_film_body", bm, mats_cap, island_margin=0.03)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38.0))
    meta_body = validate_prop(body_obj, max_tris=900, require_closed=True)
    bake_single_obj(body_obj, "roll_film_body", metallic_val=0.22, tex_size=512)

    # Separate thin cylindrical label wrap shell mapped cleanly to "NUSA 400" PNG facing -Y!
    bm_l = bmesh.new()
    segs = 22
    r_out, r_in = 0.1605 * STUD, 0.1585 * STUD
    z0, z1 = 0.052 * STUD, 0.413 * STUD
    vo_b, vo_t, vi_b, vi_t = [], [], [], []
    # Start angle at +Y (+90 deg) wrapping counter-clockwise so u=0.5 sits dead center at -Y (front camera)!
    for i in range(segs + 1):
        ang = math.pi * 0.5 + 2.0 * math.pi * (i / segs)
        ca, sa = math.cos(ang), math.sin(ang)
        vo_b.append(bm_l.verts.new(Vector((ca * r_out, sa * r_out, z0))))
        vo_t.append(bm_l.verts.new(Vector((ca * r_out, sa * r_out, z1))))
        vi_b.append(bm_l.verts.new(Vector((ca * r_in, sa * r_in, z0))))
        vi_t.append(bm_l.verts.new(Vector((ca * r_in, sa * r_in, z1))))
    # Stitch cleanly without duplicate seam verts: build closed annulus of segs quads
    bm_l.free()
    bm_l = bmesh.new()
    ro_b, ro_t, ri_b, ri_t = [], [], [], []
    for i in range(segs):
        ang = math.pi * 0.5 + 2.0 * math.pi * (i / segs)
        ca, sa = math.cos(ang), math.sin(ang)
        ro_b.append(bm_l.verts.new(Vector((ca * r_out, sa * r_out, z0))))
        ro_t.append(bm_l.verts.new(Vector((ca * r_out, sa * r_out, z1))))
        ri_b.append(bm_l.verts.new(Vector((ca * r_in, sa * r_in, z0))))
        ri_t.append(bm_l.verts.new(Vector((ca * r_in, sa * r_in, z1))))
    uv_l = bm_l.loops.layers.uv.new("UVMap")
    for i in range(segs):
        ni = (i + 1) % segs
        u0 = i / segs
        u1 = (i + 1) / segs
        fo = bm_l.faces.new((ro_b[i], ro_b[ni], ro_t[ni], ro_t[i]))
        for lp, uv in zip(fo.loops, [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)]):
            lp[uv_l].uv = uv
        fi = bm_l.faces.new((ri_b[ni], ri_b[i], ri_t[i], ri_t[ni]))
        ft = bm_l.faces.new((ro_t[i], ro_t[ni], ri_t[ni], ri_t[i]))
        fb = bm_l.faces.new((ri_b[i], ri_b[ni], ro_b[ni], ro_b[i]))
        for fx in (fi, ft, fb):
            for lp in fx.loops:
                lp[uv_l].uv = (0.04, 0.04)

    fix_all_island_normals(bm_l)
    m_lbl = bpy.data.meshes.new("roll_film_label")
    bm_l.to_mesh(m_lbl); bm_l.free()
    lbl_obj = bpy.data.objects.new("roll_film_label", m_lbl)
    bpy.context.collection.objects.link(lbl_obj)
    lbl_obj.data.materials.append(make_image_mat("M_Nusa400_Label", label_png, roughness=0.76))
    kl.select_only(lbl_obj)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(45.0))
    meta_lbl = validate_prop(lbl_obj, max_tris=220, require_closed=True)

    glb = os.path.join(MESH_DIR, "roll_film_35mm_1996.glb")
    export_multi_glb([body_obj, lbl_obj], glb)
    return {
        "name": "roll_film_35mm_1996",
        "triangles": meta_body["triangles"] + meta_lbl["triangles"],
        "nonManifoldEdges": meta_body["nonManifoldEdges"] + meta_lbl["nonManifoldEdges"],
        "invertedIslands": meta_body["invertedIslands"] + meta_lbl["invertedIslands"],
        "separateParts": [body_obj.name, lbl_obj.name],
        "dimensionsStuds": combined_dims_studs([body_obj, lbl_obj]),
        "glb": glb,
    }


# =============================================================================
# 9. RUMPUT LIAR NISAN 1996 (~2.0 W x 1.15 H x 1.1 D studs, closed-solid blades!)
# =============================================================================

def _add_grass_blade_solid(bm, base_s, height_s, width_s, thick_s, yaw_rad, bend_s, twist_rad=0.0, segs=4, mat_index=0):
    """Build a closed watertight tapered 3D curved grass blade prism (0 non-manifold edges!)."""
    bx, by, bz = (v * STUD for v in base_s)
    rings = []
    for k in range(segs):
        t = k / segs
        w = width_s * (1.0 - t * 0.72) * 0.5 * STUD
        th = thick_s * (1.0 - t * 0.55) * 0.5 * STUD
        reach = bend_s * (t ** 1.75) * STUD
        z = bz + height_s * t * STUD
        ang = yaw_rad + twist_rad * t
        ca, sa = math.cos(ang), math.sin(ang)
        cx, cy = bx + ca * reach, by + sa * reach
        # Local cross-section axes: tangent along reach (ca, sa), lateral (-sa, ca)
        lx, ly = -sa, ca
        v0 = bm.verts.new(Vector((cx - lx * w - ca * th, cy - ly * w - sa * th, z)))
        v1 = bm.verts.new(Vector((cx + lx * w - ca * th, cy + ly * w - sa * th, z)))
        v2 = bm.verts.new(Vector((cx + lx * w + ca * th, cy + ly * w + sa * th, z)))
        v3 = bm.verts.new(Vector((cx - lx * w + ca * th, cy - ly * w + sa * th, z)))
        rings.append((v0, v1, v2, v3))

    # Apex tip vertex capping blade cleanly into a sharp triangular-tipped closed prism!
    t_end = 1.0
    reach_e = bend_s * (t_end ** 1.75) * STUD
    ca_e, sa_e = math.cos(yaw_rad + twist_rad), math.sin(yaw_rad + twist_rad)
    tip = bm.verts.new(Vector((bx + ca_e * reach_e, by + sa_e * reach_e, bz + height_s * STUD)))

    for k in range(segs - 1):
        r0, r1 = rings[k], rings[k + 1]
        for s in range(4):
            ns = (s + 1) % 4
            bm.faces.new((r0[s], r0[ns], r1[ns], r1[s])).material_index = mat_index
    # Bottom cap
    r0 = rings[0]
    bm.faces.new((r0[3], r0[2], r0[1], r0[0])).material_index = mat_index
    # Converging pointed tip faces
    rt = rings[-1]
    for s in range(4):
        ns = (s + 1) % 4
        bm.faces.new((rt[s], rt[ns], tip)).material_index = mat_index


def build_rumput_liar_nisan_1996():
    reset_scene_clean()
    # 0=deep humid olive grass, 1=dry straw-olive blade, 2=mossy dark earth root base
    mats = [
        make_pbr_mat("RL_Olive", "#55683E", "#425230", "#2F3C22", "#3A3E28", rough=0.88, noise_scale=20.0, bump_strength=0.10),
        make_pbr_mat("RL_Dry",   "#7B7349", "#635C39", "#4A4429", "#383420", rough=0.92, noise_scale=24.0, bump_strength=0.10),
        make_pbr_mat("RL_Soil",  "#4A3D2F", "#382E23", "#292119", "#36402A", rough=0.94, noise_scale=18.0, bump_strength=0.14),
    ]
    bm = bmesh.new()
    rng = random.Random(199609)

    # Very low irregular dark earth root base tucked softly underneath dense blades (zero brick-bar silhouette!)
    for cx, cy, rx, ry, h in [
        (0.0, 0.0, 0.56, 0.24, 0.08),
        (-0.46, 0.03, 0.32, 0.19, 0.07),
        (+0.46, -0.03, 0.32, 0.19, 0.07),
    ]:
        box_s(bm, (rx * 1.8, ry * 1.8, h), (cx, cy, h * 0.48), rot_euler=(0.0, 0.0, rng.uniform(-0.18, 0.18)), bevel_s=0.032, mat_index=2)

    # Dense lush 46-blade curtain staggered in 2 rows (segs=2 tapered closed prisms) so it genuinely obscures a gravestone year!
    for i in range(46):
        fx = -0.82 + (i / 45.0) * 1.64 + rng.uniform(-0.06, 0.06)
        fy = (-0.10 if (i % 2 == 0) else +0.10) + rng.uniform(-0.07, 0.07)
        h = rng.uniform(0.72, 1.15)
        w = rng.uniform(0.11, 0.18)
        bend = rng.uniform(0.16, 0.36)
        # Bias outer blades outward and inner blades slightly crossing horizontally to screen the stone plaque
        if abs(fx) > 0.52:
            yaw = math.atan2(rng.uniform(-0.65, 0.65), math.copysign(0.75, fx))
        else:
            yaw = rng.uniform(-math.pi * 0.88, +math.pi * 0.88)
        mi = 1 if rng.random() < 0.30 else 0
        _add_grass_blade_solid(
            bm, (fx, fy, 0.01), height_s=h, width_s=w, thick_s=0.024,
            yaw_rad=yaw, bend_s=bend, twist_rad=rng.uniform(-0.35, 0.35), segs=2, mat_index=mi,
        )

    obj = finalize_prop_mesh("rumput_liar_nisan_1996", bm, mats, island_margin=0.02)
    meta = validate_prop(obj, max_tris=1200, require_closed=True)
    bake_single_obj(obj, "rumput_liar_nisan_1996", metallic_val=0.0, tex_size=512)
    glb = os.path.join(MESH_DIR, "rumput_liar_nisan_1996.glb")
    kl.export_roblox_glb(obj, glb)
    return {**meta, "glb": glb}


# =============================================================================
# Studio Render Previews (CYCLES CPU — Inspect Every Prop + Rear/Close-up + Lineup)
# =============================================================================

def setup_studio_world_and_lights(scene, target=(0, 0, 0), dist=1.2):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 800
    scene.render.resolution_y = 600
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"

    w = bpy.data.worlds.new("StudioWorld")
    scene.world = w
    if bpy.app.version < (5, 0, 0):
        w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs[1].default_value = 0.95

    t = Vector(target)
    for name, off, energy, size in [
        ("Key",  (-1.0, -1.4, 1.2), 20.0 * (dist / 0.55) ** 2, 0.90 * dist),
        ("Fill", ( 1.3, -0.9, 0.9), 11.0 * (dist / 0.55) ** 2, 0.95 * dist),
        ("Rim",  ( 0.2,  1.4, 1.2), 12.0 * (dist / 0.55) ** 2, 0.85 * dist),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = t + Vector(off) * dist
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (t - lo.location).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)

    cam_d = bpy.data.cameras.new("PrevCam")
    cam_d.lens = 50.0
    cam = bpy.data.objects.new("PrevCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def render_view(cam, eye, tgt, out_path):
    cam.location = Vector(eye)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y")
    bpy.context.scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)


def render_prop_previews():
    kl.ensure_dir(PREV_DIR)
    shots = [
        ("nisan_siklus_1951_1996",         (0.32, -1.65, 0.62), (0.0, 0.0, 0.42), 1.45, None),
        ("nisan_siklus_1966_1996",         (0.32, -1.65, 0.62), (0.0, 0.0, 0.42), 1.45, None),
        ("nisan_siklus_1981_1996",         (0.32, -1.65, 0.62), (0.0, 0.0, 0.42), 1.45, None),
        ("kentongan_bambu_1996",           (0.44, -1.62, 0.68), (0.04, 0.0, 0.45), 1.35, None),
        ("papan_peringatan_beringin_1996", (0.55, -3.15, 1.05), (0.0, 0.0, 0.80), 2.55, (0.75, +3.10, 1.05)),
        ("papan_peta_desa_1996",           (0.45, -2.95, 0.68), (0.0, 0.0, 0.56), 2.35, None),
        ("sajadah_1996",                   (0.62, -1.75, 1.65), (0.0, 0.0, 0.01), 1.80, None),
        ("roll_film_35mm_1996",            (0.14, -0.34, 0.14), (0.01, 0.0, 0.08), 0.36, None),
        ("rumput_liar_nisan_1996",         (0.42, -1.18, 0.48), (0.0, 0.0, 0.15), 1.05, None),
    ]
    for name, eye, tgt, dist, rear_eye in shots:
        reset_scene_clean()
        bpy.ops.import_scene.gltf(filepath=os.path.join(MESH_DIR, f"{name}.glb"))
        cam = setup_studio_world_and_lights(bpy.context.scene, target=tgt, dist=dist)
        render_view(cam, eye, tgt, os.path.join(PREV_DIR, f"{name}_preview.png"))
        if rear_eye is not None:
            render_view(cam, rear_eye, tgt, os.path.join(PREV_DIR, f"{name}_rear.png"))

    # Full 9-prop lineup shot for scale & palette cohesion check!
    reset_scene_clean()
    placements = [
        ("nisan_siklus_1951_1996",         (-2.15, +0.25, 0.0), (0.0, 0.0, math.radians(-10))),
        ("nisan_siklus_1966_1996",         (-1.55, +0.25, 0.0), (0.0, 0.0, math.radians(+6))),
        ("nisan_siklus_1981_1996",         (-0.95, +0.25, 0.0), (0.0, 0.0, math.radians(-4))),
        ("rumput_liar_nisan_1996",         (-1.55, -0.15, 0.0), (0.0, 0.0, 0.0)),
        ("kentongan_bambu_1996",           (-0.35, +0.10, 0.0), (0.0, 0.0, math.radians(-12))),
        ("sajadah_1996",                   (+0.38, -0.20, 0.0), (0.0, 0.0, 0.0)),
        ("roll_film_35mm_1996",            (+0.92, -0.35, 0.0), (0.0, 0.0, math.radians(15))),
        ("papan_peringatan_beringin_1996", (+1.55, +0.35, 0.0), (0.0, 0.0, math.radians(-12))),
        ("papan_peta_desa_1996",           (+3.05, +0.40, 0.0), (0.0, 0.0, math.radians(-16))),
    ]
    for name, loc, rot in placements:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(MESH_DIR, f"{name}.glb"))
        for o in set(bpy.data.objects) - before:
            if o.parent is None:
                o.location = Vector(loc)
                o.rotation_euler = Euler(rot, "XYZ")
    cam = setup_studio_world_and_lights(bpy.context.scene, target=(0.45, 0.10, 0.60), dist=6.4)
    bpy.context.scene.render.resolution_x = 1440
    bpy.context.scene.render.resolution_y = 680
    render_view(cam, (0.45, -9.25, 2.05), (0.45, 0.10, 0.58), os.path.join(PREV_DIR, "all_9_act1d_lineup.png"))


def main():
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(PREV_DIR)
    manifest = {}
    builders = [
        ("nisan_siklus_1951_1996", build_nisan_1951),
        ("nisan_siklus_1966_1996", build_nisan_1966),
        ("nisan_siklus_1981_1996", build_nisan_1981),
        ("kentongan_bambu_1996", build_kentongan_bambu_1996),
        ("papan_peringatan_beringin_1996", build_papan_peringatan_beringin_1996),
        ("papan_peta_desa_1996", build_papan_peta_desa_1996),
        ("sajadah_1996", build_sajadah_1996),
        ("roll_film_35mm_1996", build_roll_film_35mm_1996),
        ("rumput_liar_nisan_1996", build_rumput_liar_nisan_1996),
    ]
    for name, fn in builders:
        meta = fn()
        print(f"[BUILT] {name}: tris={meta['triangles']}, nonManifold={meta['nonManifoldEdges']}, inverted={meta['invertedIslands']}, dimsStuds={meta['dimensionsStuds']} -> {meta['glb']}")
        manifest[name] = meta

    render_prop_previews()
    out_json = os.path.join(PREV_DIR, "manifest.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"[ACT1D PROPS COMPLETE] Manifest -> {out_json}")


if __name__ == "__main__":
    main()
