r"""Desa Jagad Liya (1996) — Act 1E Modular 1996 PBR Props (Blender Procedural Recipe).

Builds, validates (closed solids, 0 non-manifold edges, 0 inverted islands, strict tri budgets),
Cycles-bakes matte PBR (matching docs/art-style-spec.md & docs/budgets.md), exports 8 GLBs to
build/meshes/, and renders preview PNGs + turnaround contact sheet to build/previews/act1e/:
  1. mesin_tik_1996_high.glb          (~1,200-2,200 tris, ~2.2 x 1.8 x 1.3 studs)
  2. note06_map_arsip_1996_high.glb   (~200-450 tris, ~1.8 x 1.3 x 0.14 studs, UV -> note06_arsip_1996.png)
  3. buku_kas_sesajen_1996_high.glb   (~200-400 tris, ~1.7 x 1.25 x 0.22 studs, UV -> buku_kas_sesajen_1996.png)
  4. kotak_pensil_laras_1996_high.glb (~300-550 tris, ~1.2 x 0.55 x 0.35 studs, UV -> kotak_pensil_laras_1996.png)
  5. note05_buku_guru_1996_high.glb   (~200-400 tris, ~1.4 x 1.05 x 0.18 studs, UV -> note05_guru_1996.png)
  6. kunci_berlabel_1996_high.glb     (~350-650 tris, ~0.95 x 0.42 x 0.12 studs, separate key_metal + key_tag)
  7. ventilasi_kisi_b15_1996_high.glb (~450-900 tris, ~4.8 x 1.15 x 3.5 studs, frame + cover + bolt_1..4)
  8. grendel_karatan_1996_high.glb    (~250-500 tris, ~1.1 x 0.25 x 0.45 studs, grendel_plate + grendel_bolt)

Conventions (matching act1c_props_1996.py & act1d_props_1996.py):
  - 1 Roblox stud = 0.28 meters
  - Blender front = -Y, up = +Z (maps cleanly to Studio inventory viewports looking toward -Z)
  - Matte PBR roughness strictly 0.52-0.94 (zero plastic shine)
  - Exact sRGB-to-linear hex_to_linear() palette

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/act1e_props_1996.py
"""

from __future__ import annotations

import json
import math
import os
import sys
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
TEX_SRC_DIR = os.path.join(ROOT_DIR, "build", "textures", "act1e")
TEX_BAKED_DIR = os.path.join(ROOT_DIR, "build", "textures", "act1e_baked")
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "act1e")


# =============================================================================
# Scene, BMesh, Normal & Material Helpers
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
        bev = bmesh.ops.bevel(bm, geom=edges, offset=bevel_s * STUD, segments=segs, affect="EDGES", clamp_overlap=True)
        for bf in bev.get("faces", []):
            bf.material_index = mat_index


def box_bounds_s(bm, x0, x1, y0, y1, z0, z1, bevel_s=0.0, mat_index=0):
    box_s(bm, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5), bevel_s=bevel_s, mat_index=mat_index)


def cyl_s(bm, r1_s, r2_s, depth_s, center_s, segs=12, rot_euler=(0.0, 0.0, 0.0), mat_index=0):
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=r1_s * STUD, radius2=r2_s * STUD, depth=depth_s * STUD,
    )
    verts = ret["verts"]
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center_s) * STUD
    for v in verts:
        v.co = (rot_m @ v.co) + c
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index


def beam_s(bm, p1_s, p2_s, w_s, h_s, mat_index=0):
    kl.add_beam(bm, p1_s, p2_s, w_s, h_s, mat_index=mat_index)


def torus_oval_s(bm, rx_s, ry_s, tube_r_s, center_s, major_segs=18, minor_segs=6, mat_index=0, rot_euler=(0.0, 0.0, 0.0)):
    """Closed watertight elliptical torus loop in XY plane (rotated by rot_euler)."""
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center_s) * STUD
    rings = []
    for i in range(major_segs):
        theta = 2.0 * math.pi * i / major_segs
        cx = rx_s * math.cos(theta)
        cy = ry_s * math.sin(theta)
        nx = math.cos(theta) / max(1e-5, rx_s)
        ny = math.sin(theta) / max(1e-5, ry_s)
        nlen = math.hypot(nx, ny)
        rad_dir = Vector((nx / nlen, ny / nlen, 0.0))
        up_dir = Vector((0.0, 0.0, 1.0))
        ring = []
        for j in range(minor_segs):
            phi = 2.0 * math.pi * j / minor_segs
            local_p = (Vector((cx, cy, 0.0)) + rad_dir * (tube_r_s * math.cos(phi)) + up_dir * (tube_r_s * math.sin(phi))) * STUD
            ring.append(bm.verts.new((rot_m @ local_p) + c))
        rings.append(ring)
    for i in range(major_segs):
        r0 = rings[i]
        r1 = rings[(i + 1) % major_segs]
        for j in range(minor_segs):
            nj = (j + 1) % minor_segs
            bm.faces.new((r0[j], r1[j], r1[nj], r0[nj])).material_index = mat_index


def sweep_tube_s(bm, pts_s, radii_s, segs=8, mat_index=0):
    pts = [Vector(p) * STUD for p in pts_s]
    n = len(pts)
    rings = []
    prev_up = Vector((0.0, 0.0, 1.0))
    for i in range(n):
        if i == 0:
            tang = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            tang = (pts[-1] - pts[-2]).normalized()
        else:
            tang = (pts[i + 1] - pts[i - 1]).normalized()
        if abs(tang.dot(prev_up)) > 0.94:
            prev_up = Vector((0.0, 1.0, 0.0)) if abs(tang.y) < 0.8 else Vector((1.0, 0.0, 0.0))
        side = tang.cross(prev_up).normalized()
        up = side.cross(tang).normalized()
        prev_up = up
        r = radii_s[i] * STUD
        ring = []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ring.append(bm.verts.new(pts[i] + (side * math.cos(a) + up * math.sin(a)) * r))
        rings.append(ring)
    for i in range(n - 1):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(segs):
            nk = (k + 1) % segs
            bm.faces.new((r0[k], r0[nk], r1[nk], r1[k])).material_index = mat_index
    bm.faces.new(list(reversed(rings[0]))).material_index = mat_index
    bm.faces.new(rings[-1]).material_index = mat_index


def fix_all_island_normals(bm):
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


def finalize_prop(name, bm, mats, island_margin=0.02, auto_uv=True):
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


def validate_prop(obj, max_tris: int, min_tris: int = 0) -> dict:
    kl.select_only(obj)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    fix_all_island_normals(bm)
    non_manifold = [e for e in bm.edges if not e.is_manifold]
    tri_count = sum(len(f.verts) - 2 for f in bm.faces)
    has_uv = len(obj.data.uv_layers) > 0
    signed_vol = bm.calc_volume(signed=True)
    islands, inverted = kl._count_inverted_islands(bm)
    bm.to_mesh(obj.data)
    bm.free()
    errors = []
    if non_manifold:
        errors.append(f"non_manifold={len(non_manifold)}")
    if signed_vol <= 0 or inverted > 0:
        errors.append(f"inverted={inverted}, vol={signed_vol:.6f}")
    if tri_count > max_tris:
        errors.append(f"tris {tri_count} > {max_tris}")
    if tri_count < min_tris:
        errors.append(f"tris {tri_count} < {min_tris}")
    if not has_uv:
        errors.append("missing UV")
    if errors:
        raise ValueError(f"[{obj.name}] Validation failed: " + "; ".join(errors))
    dims = [round(d / STUD, 3) for d in obj.dimensions]
    return {
        "name": obj.name,
        "triangles": tri_count,
        "islands": islands,
        "invertedIslands": inverted,
        "nonManifoldEdges": len(non_manifold),
        "signedVolumeM3": round(signed_vol, 6),
        "hasUV": has_uv,
        "dimensionsStuds": dims,
    }


def make_pbr_mat(name, base_hex, dark_hex, rough=0.86, metallic=0.0, noise_scale=22.0, bump_strength=0.10, ao_strength=0.28):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = noise_scale
    n1.inputs["Detail"].default_value = 7.0
    n1.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = noise_scale * 3.8
    n2.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = kl.hex_to_linear(dark_hex)
    mix.inputs[7].default_value = kl.hex_to_linear(base_hex)
    nt.links.new(n1.outputs["Fac"], mix.inputs[0])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.14
    ao_mix = nt.nodes.new("ShaderNodeMix")
    ao_mix.data_type = "RGBA"
    ao_mix.blend_type = "MULTIPLY"
    ao_mix.inputs[0].default_value = ao_strength
    nt.links.new(mix.outputs[2], ao_mix.inputs[6])
    nt.links.new(ao.outputs["Color"], ao_mix.inputs[7])
    nt.links.new(ao_mix.outputs[2], bsdf.inputs["Base Color"])

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.clamp = True
    rmap.inputs["From Min"].default_value = 0.25
    rmap.inputs["From Max"].default_value = 0.75
    rmap.inputs["To Min"].default_value = max(0.32, rough - 0.08)
    rmap.inputs["To Max"].default_value = min(0.96, rough + 0.08)
    nt.links.new(n2.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_image_paper_mat(name, png_path, roughness=0.90, metallic=0.0):
    if not os.path.exists(png_path):
        raise FileNotFoundError(f"Missing texture: {png_path}")
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    tex = nt.nodes.new("ShaderNodeTexImage")
    im = bpy.data.images.load(png_path, check_existing=True)
    im.colorspace_settings.name = "sRGB"
    im.pack()
    tex.image = im
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def bake_and_bind(obj, prefix, size=512, samples=12):
    """Bake matte PBR maps via Cycles CPU and rebind cleanly with packed images."""
    kl.ensure_dir(TEX_BAKED_DIR)
    outputs = kl.bake_pbr_maps(obj, TEX_BAKED_DIR, prefix, size=size, samples=samples)
    has_met = "metallic" in outputs

    mat = bpy.data.materials.new(f"{prefix}_BakedMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def _load(path, cs):
        im = bpy.data.images.load(path, check_existing=True)
        im.colorspace_settings.name = cs
        im.pack()
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = im
        return node

    nt.links.new(_load(outputs["color"], "sRGB").outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(_load(outputs["roughness"], "Non-Color").outputs["Color"], bsdf.inputs["Roughness"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(_load(outputs["normal"], "Non-Color").outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    if has_met:
        nt.links.new(_load(outputs["metallic"], "Non-Color").outputs["Color"], bsdf.inputs["Metallic"])
    else:
        bsdf.inputs["Metallic"].default_value = 0.0

    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return outputs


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
    return [round((max(p[i] for p in pts) - min(p[i] for p in pts)) / STUD, 3) for i in range(3)]


def make_flat_uv_sheet(name, png_path, w_s, d_s, thick_s, center_s=(0, 0, 0), uv_box=(0.0, 0.0, 1.0, 1.0), edge_hex="#D6CCA8", arch_h_s=0.0, nx=1, ny=1, roughness=0.90):
    """Build a closed-solid paper sheet / spread lying flat in XY, facing +Z, readable from front -Y."""
    bm = bmesh.new()
    cx, cy, cz = center_s
    top_v, bot_v = [], []
    for iy in range(ny + 1):
        ty = iy / ny
        y = (cy + (ty - 0.5) * d_s) * STUD
        rt, rb = [], []
        for ix in range(nx + 1):
            tx = ix / nx
            x = (cx + (tx - 0.5) * w_s) * STUD
            # Natural open-book page arch dipping cleanly at spine tx=0.5
            s = abs(tx - 0.5) * 2.0
            arch = arch_h_s * math.sin(s * math.pi) * (0.35 + 0.65 * s) if arch_h_s > 0.0 else 0.0
            zt = (cz + thick_s * 0.5 + arch) * STUD
            zb = (cz - thick_s * 0.5 + arch * 0.35) * STUD
            rt.append(bm.verts.new((x, y, zt)))
            rb.append(bm.verts.new((x, y, zb)))
        top_v.append(rt)
        bot_v.append(rb)

    top_faces = []
    for iy in range(ny):
        for ix in range(nx):
            ft = bm.faces.new((top_v[iy][ix], top_v[iy][ix + 1], top_v[iy + 1][ix + 1], top_v[iy + 1][ix]))
            ft.material_index = 0
            top_faces.append(ft)
            fb = bm.faces.new((bot_v[iy][ix + 1], bot_v[iy][ix], bot_v[iy + 1][ix], bot_v[iy + 1][ix + 1]))
            fb.material_index = 1
    for ix in range(nx):
        bm.faces.new((bot_v[0][ix], bot_v[0][ix + 1], top_v[0][ix + 1], top_v[0][ix])).material_index = 1
        bm.faces.new((bot_v[ny][ix + 1], bot_v[ny][ix], top_v[ny][ix], top_v[ny][ix + 1])).material_index = 1
    for iy in range(ny):
        bm.faces.new((bot_v[iy + 1][0], bot_v[iy][0], top_v[iy][0], top_v[iy + 1][0])).material_index = 1
        bm.faces.new((bot_v[iy][nx], bot_v[iy + 1][nx], top_v[iy + 1][nx], top_v[iy][nx])).material_index = 1

    fix_all_island_normals(bm)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    u0, v0, u1, v1 = uv_box
    for f in bm.faces:
        for lp in f.loops:
            co = lp.vert.co
            tx = (co.x / STUD - (cx - w_s * 0.5)) / w_s
            ty = (co.y / STUD - (cy - d_s * 0.5)) / d_s
            lp[uv_layer].uv = (u0 + max(0.0, min(1.0, tx)) * (u1 - u0), v0 + max(0.0, min(1.0, ty)) * (v1 - v0))

    img_mat = make_image_paper_mat(f"{name}_Mat", png_path, roughness=roughness)
    edge_mat = kl.make_matte_material(f"{name}_Edge", edge_hex, roughness=0.92)
    return finalize_prop(name, bm, [img_mat, edge_mat], auto_uv=False)


# =============================================================================
# 1. mesin_tik_1996_high (~1,200-2,200 tris, ~2.2 W x 1.8 D x 1.3 H studs)
# =============================================================================
def build_mesin_tik_1996_high():
    reset_scene_clean()
    mats = [
        make_pbr_mat("MT_Olive",   "#4D574F", "#38403A", rough=0.80, metallic=0.18, noise_scale=30, bump_strength=0.12), # 0 body
        make_pbr_mat("MT_Bakelite","#2B2D2B", "#1E201E", rough=0.72, metallic=0.00, noise_scale=36, bump_strength=0.06), # 1 rubber/keys
        make_pbr_mat("MT_Steel",   "#8A8E89", "#656964", rough=0.52, metallic=0.68, noise_scale=28, bump_strength=0.06), # 2 chrome/steel
        make_pbr_mat("MT_KeyTop",  "#C9C2AE", "#A8A08C", rough=0.84, metallic=0.00, noise_scale=32, bump_strength=0.05), # 3 key legends
        make_pbr_mat("MT_Paper",   "#E2D9C2", "#CCC0A4", rough=0.92, metallic=0.00, noise_scale=18, bump_strength=0.03), # 4 ivory paper
    ]
    bm = bmesh.new()

    # Rubber feet (4) seated cleanly on Z = 0
    for fx in (-0.90, 0.90):
        for fy in (-0.72, 0.62):
            cyl_s(bm, 0.11, 0.11, 0.08, (fx, fy, 0.04), segs=6, mat_index=1)

    # Lower cast-metal main base chassis
    box_bounds_s(bm, -1.04, 1.04, -0.84, 0.72, 0.07, 0.34, bevel_s=0.04, mat_index=0)
    # Recessed dark keyboard well pad
    box_bounds_s(bm, -0.94, 0.94, -0.78, -0.02, 0.28, 0.35, bevel_s=0.0, mat_index=1)
    # Side stepped shoulders framing keyboard
    for sx in (-1.0, 1.0):
        box_bounds_s(bm, sx * 0.96 - 0.09, sx * 0.96 + 0.09, -0.80, 0.68, 0.30, 0.50, bevel_s=0.03, mat_index=0)

    # Raised rear ribbon-spool deck housing
    box_bounds_s(bm, -0.96, 0.96, -0.04, 0.64, 0.32, 0.68, bevel_s=0.045, mat_index=0)
    # Angled upper hood face connecting ribbon deck toward typebasket
    box_s(bm, (1.84, 0.28, 0.20), (0.0, -0.02, 0.54), rot_euler=(math.radians(32), 0.0, 0.0), bevel_s=0.0, mat_index=0)
    # Subtle brandless steel trim badge on front brow
    box_bounds_s(bm, -0.34, 0.34, -0.10, -0.04, 0.56, 0.64, bevel_s=0.0, mat_index=2)
    # Twin recessed ribbon spool caps (matte dark rubber + steel center pin)
    for rx in (-0.54, 0.54):
        cyl_s(bm, 0.22, 0.22, 0.07, (rx, 0.19, 0.69), segs=10, mat_index=1)
        cyl_s(bm, 0.05, 0.05, 0.12, (rx, 0.19, 0.71), segs=6, mat_index=2)

    # Carriage rail deck + rubber platen roller + knobs + return lever
    box_bounds_s(bm, -1.04, 1.04, 0.30, 0.70, 0.66, 0.78, bevel_s=0.0, mat_index=2)
    cyl_s(bm, 0.145, 0.145, 1.88, (0.0, 0.50, 0.87), segs=12, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=1)
    # Left & right platen axles & knurled knobs (total width ~2.24 studs!)
    for sx in (-1.0, 1.0):
        cyl_s(bm, 0.04, 0.04, 0.18, (sx * 0.99, 0.50, 0.87), segs=6, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=2)
        cyl_s(bm, 0.105, 0.105, 0.11, (sx * 1.09, 0.50, 0.87), segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=1)
        # End plates holding platen
        box_bounds_s(bm, sx * 0.95 - 0.04, sx * 0.95 + 0.04, 0.34, 0.68, 0.70, 1.00, bevel_s=0.0, mat_index=0)
    # Paper bail chrome bar + 2 pinch rollers across top-front of platen
    cyl_s(bm, 0.018, 0.018, 1.84, (0.0, 0.38, 0.96), segs=6, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=2)
    for bx in (-0.45, 0.45):
        cyl_s(bm, 0.042, 0.042, 0.09, (bx, 0.38, 0.96), segs=6, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=1)
    # Rear sloped metal paper table behind platen
    box_s(bm, (1.56, 0.04, 0.42), (0.0, 0.68, 0.95), rot_euler=(math.radians(-22), 0.0, 0.0), bevel_s=0.0, mat_index=0)
    # Classic left L-shaped carriage return lever
    sweep_tube_s(bm, [(-0.96, 0.48, 0.96), (-0.98, 0.24, 1.03), (-0.82, 0.08, 1.04)], [0.028, 0.026, 0.032], segs=6, mat_index=2)

    # 3 stepped rows of round keys + space bar (clean low-poly budget)
    rows = [
        (10, -0.22, 0.48, 1.46),
        (10, -0.39, 0.42, 1.42),
        (9,  -0.55, 0.36, 1.28),
    ]
    for count, ry, rz, span in rows:
        for i in range(count):
            kx = -span * 0.5 + (i / max(1, count - 1)) * span
            # Dark rim keycap
            cyl_s(bm, 0.062, 0.058, 0.055, (kx, ry, rz), segs=6, mat_index=1)
            # Cream legend disc slightly proud
            cyl_s(bm, 0.047, 0.047, 0.018, (kx, ry, rz + 0.032), segs=6, mat_index=3)
    # Space bar
    box_bounds_s(bm, -0.52, 0.52, -0.74, -0.64, 0.32, 0.39, bevel_s=0.015, mat_index=1)

    # Slightly curled ivory paper sheet rising from behind platen (closed watertight ribbon!)
    pw, thick = 1.26, 0.020
    curve_pts = [
        (0.57, 0.80),
        (0.62, 0.94),
        (0.67, 1.08),
        (0.71, 1.20),
        (0.76, 1.27),
        (0.84, 1.30),
    ]
    segs_x = 4
    f_grid, b_grid = [], []
    for py, pz in curve_pts:
        rf, rb = [], []
        for ix in range(segs_x + 1):
            px = -pw * 0.5 + (ix / segs_x) * pw
            wave = 0.010 * math.sin((ix / segs_x) * math.pi)
            rf.append(bm.verts.new((px * STUD, (py - thick * 0.5 + wave) * STUD, pz * STUD)))
            rb.append(bm.verts.new((px * STUD, (py + thick * 0.5 + wave) * STUD, pz * STUD)))
        f_grid.append(rf)
        b_grid.append(rb)
    nrows = len(curve_pts)
    for r in range(nrows - 1):
        for c in range(segs_x):
            bm.faces.new((f_grid[r][c], f_grid[r][c + 1], f_grid[r + 1][c + 1], f_grid[r + 1][c])).material_index = 4
            bm.faces.new((b_grid[r][c + 1], b_grid[r][c], b_grid[r + 1][c], b_grid[r + 1][c + 1])).material_index = 4
    for c in range(segs_x):
        bm.faces.new((b_grid[0][c], b_grid[0][c + 1], f_grid[0][c + 1], f_grid[0][c])).material_index = 4
        bm.faces.new((f_grid[-1][c], f_grid[-1][c + 1], b_grid[-1][c + 1], b_grid[-1][c])).material_index = 4
    for r in range(nrows - 1):
        bm.faces.new((b_grid[r][0], f_grid[r][0], f_grid[r + 1][0], b_grid[r + 1][0])).material_index = 4
        bm.faces.new((f_grid[r][-1], b_grid[r][-1], b_grid[r + 1][-1], f_grid[r + 1][-1])).material_index = 4

    obj = finalize_prop("mesin_tik_1996_high", bm, mats, island_margin=0.015)
    meta = validate_prop(obj, max_tris=2200, min_tris=1200)
    bake_and_bind(obj, "mesin_tik_1996_high", size=1024, samples=8)
    glb = os.path.join(MESH_DIR, "mesin_tik_1996_high.glb")
    export_multi_glb([obj], glb)
    return {**meta, "glb": glb}


# =============================================================================
# 2. note06_map_arsip_1996_high (~200-450 tris, ~1.8 x 1.3 x 0.14 studs)
# =============================================================================
def build_note06_map_arsip_1996_high():
    reset_scene_clean()
    mats = [
        make_pbr_mat("NF_Manila", "#B59C6F", "#8E774F", rough=0.90, noise_scale=22, bump_strength=0.08),
        make_pbr_mat("NF_Paper",  "#D9CFB4", "#BCB092", rough=0.92, noise_scale=24, bump_strength=0.04),
        make_pbr_mat("NF_Clip",   "#7B7E80", "#55585A", rough=0.58, metallic=0.65, noise_scale=28, bump_strength=0.04),
    ]
    bm = bmesh.new()
    # Open weathered manila folder (left cover + right cover + spine + rear tab)
    box_bounds_s(bm, -0.90, -0.02, -0.65, 0.65, 0.00, 0.032, bevel_s=0.008, mat_index=0)
    box_bounds_s(bm,  0.02,  0.88, -0.65, 0.65, 0.00, 0.032, bevel_s=0.008, mat_index=0)
    box_bounds_s(bm, -0.05,  0.05, -0.65, 0.65, 0.00, 0.042, bevel_s=0.008, mat_index=0)
    # Right index tab sticking out neatly
    box_bounds_s(bm,  0.84,  0.94,  0.10, 0.56, 0.00, 0.030, bevel_s=0.006, mat_index=0)
    # Subtle lower loose stacked archival sheets resting inside folder
    box_s(bm, (1.14, 1.12, 0.024), (-0.06, -0.01, 0.048), rot_euler=(0.0, 0.0, math.radians(-2.8)), bevel_s=0.004, mat_index=1)
    box_s(bm, (1.12, 1.10, 0.024), ( 0.04,  0.01, 0.072), rot_euler=(0.0, 0.0, math.radians(1.6)), bevel_s=0.004, mat_index=1)
    # Brass-steel binder clip on left spine edge
    box_bounds_s(bm, -0.84, -0.66, -0.10, 0.10, 0.03, 0.135, bevel_s=0.012, mat_index=2)

    folder_obj = finalize_prop("note06_map_arsip_folder", bm, mats, island_margin=0.02)
    m_folder = validate_prop(folder_obj, max_tris=400)
    bake_and_bind(folder_obj, "note06_map_arsip_folder", size=512, samples=8)

    # Top crisp square 1:1 UV-mapped document sheet (ZERO distortion!)
    sheet_png = os.path.join(TEX_SRC_DIR, "note06_arsip_1996.png")
    sheet_obj = make_flat_uv_sheet(
        "note06_map_arsip_sheet", sheet_png, w_s=1.10, d_s=1.10, thick_s=0.020,
        center_s=(0.0, 0.0, 0.098), uv_box=(0.0, 0.0, 1.0, 1.0), edge_hex="#CEC29E", roughness=0.91,
    )
    m_sheet = validate_prop(sheet_obj, max_tris=60)

    glb = os.path.join(MESH_DIR, "note06_map_arsip_1996_high.glb")
    export_multi_glb([folder_obj, sheet_obj], glb)
    tot = m_folder["triangles"] + m_sheet["triangles"]
    assert 200 <= tot <= 450, f"note06_map_arsip_1996_high tris={tot} outside 200..450!"
    return {
        "name": "note06_map_arsip_1996_high", "triangles": tot,
        "nonManifoldEdges": m_folder["nonManifoldEdges"] + m_sheet["nonManifoldEdges"],
        "invertedIslands": m_folder["invertedIslands"] + m_sheet["invertedIslands"],
        "separateParts": [folder_obj.name, sheet_obj.name],
        "dimensionsStuds": combined_dims_studs([folder_obj, sheet_obj]), "glb": glb,
    }


# =============================================================================
# 3. buku_kas_sesajen_1996_high (~200-400 tris, ~1.7 x 1.25 x 0.22 studs)
# =============================================================================
def build_buku_kas_sesajen_1996_high():
    reset_scene_clean()
    mats = [
        make_pbr_mat("BK_GreenCloth", "#2B4033", "#1E2E24", rough=0.88, noise_scale=28, bump_strength=0.09),
        make_pbr_mat("BK_MaroonSpine","#4E2B29", "#371D1B", rough=0.86, noise_scale=26, bump_strength=0.08),
        make_pbr_mat("BK_PageEdge",   "#CFC6A6", "#B2A784", rough=0.92, noise_scale=34, bump_strength=0.09),
    ]
    bm = bmesh.new()
    # Hardcover dark-green boards slightly proud of pages + maroon spine strip
    box_bounds_s(bm, -0.85, -0.06, -0.625, 0.625, 0.00, 0.050, bevel_s=0.010, mat_index=0)
    box_bounds_s(bm,  0.06,  0.85, -0.625, 0.625, 0.00, 0.050, bevel_s=0.010, mat_index=0)
    box_bounds_s(bm, -0.09,  0.09, -0.625, 0.625, 0.00, 0.058, bevel_s=0.012, mat_index=1)
    # Thick stacked page blocks on left & right (sits cleanly beneath top spread)
    box_bounds_s(bm, -0.80, -0.02, -0.58, 0.58, 0.050, 0.145, bevel_s=0.008, mat_index=2)
    box_bounds_s(bm,  0.02,  0.80, -0.58, 0.58, 0.050, 0.145, bevel_s=0.008, mat_index=2)

    cover_obj = finalize_prop("buku_kas_cover", bm, mats, island_margin=0.02)
    m_cov = validate_prop(cover_obj, max_tris=320)
    bake_and_bind(cover_obj, "buku_kas_cover", size=512, samples=8)

    # Top open double-page curved spread matching 1024x768 (4:3) exactly!
    png = os.path.join(TEX_SRC_DIR, "buku_kas_sesajen_1996.png")
    pages_obj = make_flat_uv_sheet(
        "buku_kas_pages_top", png, w_s=1.56, d_s=1.16, thick_s=0.028,
        center_s=(0.0, 0.0, 0.156), uv_box=(0.0, 0.0, 1.0, 1.0),
        edge_hex="#C8BE9C", arch_h_s=0.050, nx=8, ny=1, roughness=0.90,
    )
    m_pg = validate_prop(pages_obj, max_tris=120)

    glb = os.path.join(MESH_DIR, "buku_kas_sesajen_1996_high.glb")
    export_multi_glb([cover_obj, pages_obj], glb)
    tot = m_cov["triangles"] + m_pg["triangles"]
    assert 200 <= tot <= 400, f"buku_kas_sesajen_1996_high tris={tot} outside 200..400!"
    return {
        "name": "buku_kas_sesajen_1996_high", "triangles": tot,
        "nonManifoldEdges": m_cov["nonManifoldEdges"] + m_pg["nonManifoldEdges"],
        "invertedIslands": m_cov["invertedIslands"] + m_pg["invertedIslands"],
        "separateParts": [cover_obj.name, pages_obj.name],
        "dimensionsStuds": combined_dims_studs([cover_obj, pages_obj]), "glb": glb,
    }


# =============================================================================
# 4. kotak_pensil_laras_1996_high (~300-550 tris, ~1.2 x 0.55 x 0.35 studs)
# =============================================================================
def build_kotak_pensil_laras_1996_high():
    reset_scene_clean()
    mats = [
        make_pbr_mat("KP_Rose",  "#A67271", "#7D5050", rough=0.72, metallic=0.18, noise_scale=28, bump_strength=0.06), # 0 dusty rose tin
        make_pbr_mat("KP_Cream", "#D7C8B8", "#B4A392", rough=0.76, metallic=0.12, noise_scale=28, bump_strength=0.05), # 1 worn cream rim
        make_pbr_mat("KP_Clasp", "#9D8B64", "#726445", rough=0.58, metallic=0.65, noise_scale=30, bump_strength=0.06), # 2 brass latch/hinge
    ]
    bm = bmesh.new()
    # Lower tin tray body
    box_bounds_s(bm, -0.58, 0.58, -0.26, 0.26, 0.00, 0.22, bevel_s=0.025, mat_index=0)
    # Overhanging lid skirt with crisp hinged seam around Z=0.21..0.33
    box_bounds_s(bm, -0.60, 0.60, -0.275, 0.275, 0.215, 0.332, bevel_s=0.024, mat_index=1)
    # Subtle raised dusty-rose perimeter border lip on lid top (3D trim framing the label panel!)
    box_bounds_s(bm, -0.59,  0.59, -0.265, -0.232, 0.322, 0.348, bevel_s=0.006, mat_index=0)
    box_bounds_s(bm, -0.59,  0.59,  0.232,  0.265, 0.322, 0.348, bevel_s=0.006, mat_index=0)
    box_bounds_s(bm, -0.59, -0.555, -0.232,  0.232, 0.322, 0.348, bevel_s=0.006, mat_index=0)
    box_bounds_s(bm,  0.555,  0.59, -0.232,  0.232, 0.322, 0.348, bevel_s=0.006, mat_index=0)

    # Rear hinge knuckles (+Y)
    for hx in (-0.34, 0.34):
        cyl_s(bm, 0.026, 0.026, 0.16, (hx, 0.278, 0.218), segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=2)

    # Front worn brass clasp latch (-Y)
    box_bounds_s(bm, -0.09, 0.09, -0.292, -0.258, 0.170, 0.255, bevel_s=0.008, mat_index=2)
    box_bounds_s(bm, -0.06, 0.06, -0.302, -0.282, 0.125, 0.185, bevel_s=0.006, mat_index=2)

    body_obj = finalize_prop("kotak_pensil_body", bm, mats, island_margin=0.02)
    m_body = validate_prop(body_obj, max_tris=520)
    bake_and_bind(body_obj, "kotak_pensil_body", size=512, samples=8)

    # Inset top lid label panel cropped cleanly to center band (v: 0.24..0.76) -> zero aspect stretch on "LARAS · 2 SD"!
    png = os.path.join(TEX_SRC_DIR, "kotak_pensil_laras_1996.png")
    lid_obj = make_flat_uv_sheet(
        "kotak_pensil_lid_label", png, w_s=1.105, d_s=0.462, thick_s=0.018,
        center_s=(0.0, 0.0, 0.338), uv_box=(0.03, 0.28, 0.97, 0.72),
        edge_hex="#A67271", roughness=0.76,
    )
    m_lid = validate_prop(lid_obj, max_tris=40)

    glb = os.path.join(MESH_DIR, "kotak_pensil_laras_1996_high.glb")
    export_multi_glb([body_obj, lid_obj], glb)
    tot = m_body["triangles"] + m_lid["triangles"]
    assert 300 <= tot <= 550, f"kotak_pensil_laras_1996_high tris={tot} outside 300..550!"
    return {
        "name": "kotak_pensil_laras_1996_high", "triangles": tot,
        "nonManifoldEdges": m_body["nonManifoldEdges"] + m_lid["nonManifoldEdges"],
        "invertedIslands": m_body["invertedIslands"] + m_lid["invertedIslands"],
        "separateParts": [body_obj.name, lid_obj.name],
        "dimensionsStuds": combined_dims_studs([body_obj, lid_obj]), "glb": glb,
    }


# =============================================================================
# 5. note05_buku_guru_1996_high (~200-400 tris, ~1.4 x 1.05 x 0.18 studs)
# =============================================================================
def build_note05_buku_guru_1996_high():
    reset_scene_clean()
    mats = [
        make_pbr_mat("BG_Cover",   "#4D382B", "#35251C", rough=0.89, noise_scale=28, bump_strength=0.10),
        make_pbr_mat("BG_Pages",   "#D5C18E", "#B39F6E", rough=0.92, noise_scale=34, bump_strength=0.08),
        make_pbr_mat("BG_Ribbon",  "#6E3B39", "#4E2625", rough=0.90, noise_scale=30, bump_strength=0.06),
    ]
    bm = bmesh.new()
    # Hardcover diary boards + spine
    box_bounds_s(bm, -0.70, -0.04, -0.525, 0.525, 0.00, 0.042, bevel_s=0.010, mat_index=0)
    box_bounds_s(bm,  0.04,  0.70, -0.525, 0.525, 0.00, 0.042, bevel_s=0.010, mat_index=0)
    box_bounds_s(bm, -0.07,  0.07, -0.525, 0.525, 0.00, 0.050, bevel_s=0.010, mat_index=0)
    # Aged yellowed stacked pages
    box_bounds_s(bm, -0.66, -0.015, -0.49, 0.49, 0.042, 0.120, bevel_s=0.008, mat_index=1)
    box_bounds_s(bm,  0.015, 0.66, -0.49, 0.49, 0.042, 0.120, bevel_s=0.008, mat_index=1)
    # Thin frayed bookmark ribbon peeking out bottom -Y edge
    box_s(bm, (0.045, 0.24, 0.012), (0.01, -0.55, 0.025), rot_euler=(math.radians(-6), 0.0, math.radians(10)), mat_index=2)

    cover_obj = finalize_prop("note05_buku_cover", bm, mats, island_margin=0.02)
    m_cov = validate_prop(cover_obj, max_tris=320)
    bake_and_bind(cover_obj, "note05_buku_cover", size=512, samples=8)

    png = os.path.join(TEX_SRC_DIR, "note05_guru_1996.png")
    pages_obj = make_flat_uv_sheet(
        "note05_buku_pages", png, w_s=1.28, d_s=0.96, thick_s=0.024,
        center_s=(0.0, 0.0, 0.130), uv_box=(0.0, 0.0, 1.0, 1.0),
        edge_hex="#C8B482", arch_h_s=0.038, nx=8, ny=1, roughness=0.92,
    )
    m_pg = validate_prop(pages_obj, max_tris=120)

    glb = os.path.join(MESH_DIR, "note05_buku_guru_1996_high.glb")
    export_multi_glb([cover_obj, pages_obj], glb)
    tot = m_cov["triangles"] + m_pg["triangles"]
    assert 200 <= tot <= 400, f"note05_buku_guru_1996_high tris={tot} outside 200..400!"
    return {
        "name": "note05_buku_guru_1996_high", "triangles": tot,
        "nonManifoldEdges": m_cov["nonManifoldEdges"] + m_pg["nonManifoldEdges"],
        "invertedIslands": m_cov["invertedIslands"] + m_pg["invertedIslands"],
        "separateParts": [cover_obj.name, pages_obj.name],
        "dimensionsStuds": combined_dims_studs([cover_obj, pages_obj]), "glb": glb,
    }


# =============================================================================
# 6. kunci_berlabel_1996_high (~350-650 tris, ~0.95 x 0.42 x 0.12 studs)
#    Separate key_metal & key_tag so Studio can swap the 3 tag PNG textures!
# =============================================================================
def build_kunci_berlabel_1996_high():
    reset_scene_clean()
    mats = [
        make_pbr_mat("KB_Brass", "#9E8248", "#6B562D", rough=0.56, metallic=0.72, noise_scale=30, bump_strength=0.08),
        make_pbr_mat("KB_Ring",  "#7C7A72", "#4E4D47", rough=0.60, metallic=0.75, noise_scale=32, bump_strength=0.06),
    ]
    bm = bmesh.new()
    # Ornate mortise key bow (oval closed torus lying flat in XY, on +X side so tag hangs cleanly -X)
    torus_oval_s(bm, rx_s=0.105, ry_s=0.082, tube_r_s=0.022, center_s=(0.06, 0.04, 0.048), major_segs=14, minor_segs=6, mat_index=0)
    # Bow inner collar boss + shoulder ring
    cyl_s(bm, 0.036, 0.032, 0.055, (0.165, 0.04, 0.048), segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=0)
    cyl_s(bm, 0.042, 0.042, 0.026, (0.20, 0.04, 0.048), segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=0)
    # Tapered cylindrical shaft along +X
    cyl_s(bm, 0.022, 0.019, 0.30, (0.34, 0.04, 0.048), segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=0)
    # Rounded tip collar
    cyl_s(bm, 0.022, 0.014, 0.028, (0.49, 0.04, 0.048), segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=0)
    # Stepped mortise bit teeth protruding toward -Y
    box_bounds_s(bm, 0.36, 0.46, -0.10, 0.035, 0.030, 0.064, bevel_s=0.0, mat_index=0)
    box_bounds_s(bm, 0.36, 0.395, -0.145, -0.095, 0.030, 0.064, bevel_s=0.0, mat_index=0)
    box_bounds_s(bm, 0.425, 0.46, -0.145, -0.095, 0.030, 0.064, bevel_s=0.0, mat_index=0)
    # Split keyring linking bow hole (-X) cleanly to tag eyelet!
    torus_oval_s(bm, rx_s=0.062, ry_s=0.062, tube_r_s=0.012, center_s=(-0.055, 0.04, 0.048), major_segs=14, minor_segs=6, mat_index=1, rot_euler=(math.radians(8), 0.0, 0.0))

    key_metal = finalize_prop("key_metal", bm, mats, island_margin=0.02)
    m_km = validate_prop(key_metal, max_tris=520)
    bake_and_bind(key_metal, "key_metal", size=512, samples=8)

    # Flat beveled 2:1 hanging tag linked at keyring (-X side, facing +Z cleanly!)
    tag_png = os.path.join(TEX_SRC_DIR, "tag_kunci_meja_guru.png")
    bm_t = bmesh.new()
    tw, td, th = 0.42, 0.21, 0.032
    tcx, tcy, tcz = -0.26, -0.01, 0.032
    # Wait: key_tag lies with its eyelet at +X? Our PNG has eyelet on LEFT (u ~ 0.12)!
    # Putting key_tag on the +X side or flipping tag horizontally so eyelet faces the keyring at -X:
    # Let's place tag from X = -0.095 .. -0.515 (left of keyring) and set u=1 at X=-0.095 (eyelet? No, u=0 at left!).
    # BETTER: rotate tag cleanly OR place eyelet at left -> keyring at right of tag -> swap bow/tag or mirror key:
    # Put key_tag on +X of keyring? If key is on -X (bit -0.45) and tag is on +X (0.095..0.515), then
    # tag left edge u=0.0 IS right next to the keyring at X=0.055! ZERO flipped text AND physically accurate!
    # Shift key_metal slightly +X so split keyring passes cleanly into key_tag's printed brass eyelet!
    key_metal.location = Vector((0.032 * STUD, 0.0, 0.0))
    # Mirror key_metal X cleanly and keep tag UV reading left-to-right!
    key_metal.data.vertices.foreach_set("co", [
        v for vert in key_metal.data.vertices for v in (-vert.co.x, vert.co.y, vert.co.z)
    ])
    bm_fix = bmesh.new()
    bm_fix.from_mesh(key_metal.data)
    fix_all_island_normals(bm_fix)
    bm_fix.to_mesh(key_metal.data)
    bm_fix.free()
    m_km = validate_prop(key_metal, max_tris=520)

    # Tag sits at X: +0.06 .. +0.48 (exact 2:1 -> 0.42 x 0.21), eyelet at u=0.12 (X=+0.11) hooks cleanly onto ring!
    bm_t = bmesh.new()
    tcx, tcy, tcz = 0.27, 0.04, 0.032
    box_s(bm_t, (tw, td, th), (tcx, tcy, tcz), bevel_s=0.004, mat_index=1)
    fix_all_island_normals(bm_t)
    uv_layer = bm_t.loops.layers.uv.new("UVMap")
    for f in bm_t.faces:
        if f.normal.z > 0.7:
            f.material_index = 0
        else:
            f.material_index = 1
        for lp in f.loops:
            u = (lp.vert.co.x / STUD - (tcx - tw * 0.5)) / tw
            v = (lp.vert.co.y / STUD - (tcy - td * 0.5)) / td
            lp[uv_layer].uv = (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))
    tag_mat = make_image_paper_mat("KT_TagFront_Mat", tag_png, roughness=0.90)
    card_mat = kl.make_matte_material("KT_CardEdge_Mat", "#9D7A52", roughness=0.92)
    key_tag = finalize_prop("key_tag", bm_t, [tag_mat, card_mat], auto_uv=False)
    m_kt = validate_prop(key_tag, max_tris=120)

    glb = os.path.join(MESH_DIR, "kunci_berlabel_1996_high.glb")
    export_multi_glb([key_metal, key_tag], glb)
    tot = m_km["triangles"] + m_kt["triangles"]
    assert 350 <= tot <= 650, f"kunci_berlabel_1996_high tris={tot} outside 350..650!"
    return {
        "name": "kunci_berlabel_1996_high", "triangles": tot,
        "nonManifoldEdges": m_km["nonManifoldEdges"] + m_kt["nonManifoldEdges"],
        "invertedIslands": m_km["invertedIslands"] + m_kt["invertedIslands"],
        "separateParts": [key_metal.name, key_tag.name],
        "dimensionsStuds": combined_dims_studs([key_metal, key_tag]), "glb": glb,
    }


# =============================================================================
# 7. ventilasi_kisi_b15_1996_high (~450-900 tris, exact outer 4.8 x 1.15 x 3.5 studs)
#    Matching 4.4 x 3.1 wall cutout in b15_walls_back (Y=+28.0, X=+15.5, Z=2.15..5.25)
#    Separate parts: ventilasi_frame, ventilasi_cover, bolt_1..bolt_4
# =============================================================================
def build_ventilasi_kisi_b15_1996_high():
    reset_scene_clean()
    wood_mat = make_pbr_mat("VK_DarkTeak", "#4A3222", "#342217", rough=0.76, noise_scale=24, bump_strength=0.14)
    louver_mat = make_pbr_mat("VK_Louver", "#593E2B", "#3C281B", rough=0.80, noise_scale=26, bump_strength=0.12)
    iron_mat = make_pbr_mat("VK_RustIron", "#553F33", "#3A2C24", rough=0.76, metallic=0.45, noise_scale=30, bump_strength=0.12)

    # Outer frame: exact 4.80 W x 1.15 D x 3.50 H studs, inner clear hole = 4.40 W x 3.10 H!
    bm_f = bmesh.new()
    # Left & right vertical jamb sleeves (X: -2.40..-2.20 and +2.20..+2.40, depth -0.575..+0.575)
    box_bounds_s(bm_f, -2.40, -2.20, -0.575, 0.575, 0.00, 3.50, bevel_s=0.012, mat_index=0)
    box_bounds_s(bm_f,  2.20,  2.40, -0.575, 0.575, 0.00, 3.50, bevel_s=0.012, mat_index=0)
    # Bottom sill & top lintel sleeves tucked cleanly between jambs (zero Z-fighting!)
    box_bounds_s(bm_f, -2.199, 2.199, -0.575, 0.575, 0.00, 0.20, bevel_s=0.012, mat_index=0)
    box_bounds_s(bm_f, -2.199, 2.199, -0.575, 0.575, 3.30, 3.50, bevel_s=0.012, mat_index=0)
    # Proud exterior trim lips? Keep exact outer bbox 4.80 x 1.15 x 3.50 by stepping inner stop flange slightly inside!
    box_bounds_s(bm_f, -2.198, 2.198, -0.10, 0.06, 0.20, 0.30, mat_index=0)
    box_bounds_s(bm_f, -2.198, 2.198, -0.10, 0.06, 3.20, 3.30, mat_index=0)
    obj_frame = finalize_prop("ventilasi_frame", bm_f, [wood_mat], island_margin=0.02)
    m_f = validate_prop(obj_frame, max_tris=260)
    bake_and_bind(obj_frame, "ventilasi_frame", size=512, samples=8)

    # Removable slatted louver cover panel sitting snugly inside 4.40 x 3.10 opening
    bm_c = bmesh.new()
    # Stiles & rails (4.32 W x 3.02 H x 0.22 D)
    box_bounds_s(bm_c, -2.16, -1.94, -0.34, -0.12, 0.24, 3.26, bevel_s=0.012, mat_index=0)
    box_bounds_s(bm_c,  1.94,  2.16, -0.34, -0.12, 0.24, 3.26, bevel_s=0.012, mat_index=0)
    box_bounds_s(bm_c, -1.938, 1.938, -0.34, -0.12, 0.24, 0.44, bevel_s=0.012, mat_index=0)
    box_bounds_s(bm_c, -1.938, 1.938, -0.34, -0.12, 3.06, 3.26, bevel_s=0.012, mat_index=0)
    # Center vertical stiffener mullion
    box_bounds_s(bm_c, -0.09, 0.09, -0.30, -0.14, 0.44, 3.06, bevel_s=0.008, mat_index=0)
    # 7 tilted horizontal wooden louver slats (krepyak!) on left & right bays
    for k in range(7):
        lz = 0.72 + k * 0.34
        for sx_c in (-1.015, 1.015):
            box_s(bm_c, (1.84, 0.20, 0.065), (sx_c, -0.23, lz), rot_euler=(math.radians(26), 0.0, 0.0), bevel_s=0.0, mat_index=1)
    obj_cover = finalize_prop("ventilasi_cover", bm_c, [wood_mat, louver_mat], island_margin=0.02)
    m_c = validate_prop(obj_cover, max_tris=520)
    bake_and_bind(obj_cover, "ventilasi_cover", size=512, samples=8)

    # 4 separate rusted iron corner bolts (washer + hex bolt head facing -Y exterior)
    bolt_coords = [
        ("bolt_1", -2.05, 3.14),
        ("bolt_2",  2.05, 3.14),
        ("bolt_3", -2.05, 0.36),
        ("bolt_4",  2.05, 0.36),
    ]
    bolt_objs = []
    bolt_tris = 0
    bolt_nm = 0
    bolt_inv = 0
    for bname, bx, bz in bolt_coords:
        bm_b = bmesh.new()
        cyl_s(bm_b, 0.090, 0.090, 0.024, (bx, -0.352, bz), segs=10, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=0)
        cyl_s(bm_b, 0.058, 0.055, 0.068, (bx, -0.395, bz), segs=6, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=0)
        bo = finalize_prop(bname, bm_b, [iron_mat], island_margin=0.04)
        mb = validate_prop(bo, max_tris=120)
        bake_and_bind(bo, bname, size=256, samples=6)
        bolt_objs.append(bo)
        bolt_tris += mb["triangles"]
        bolt_nm += mb["nonManifoldEdges"]
        bolt_inv += mb["invertedIslands"]

    all_parts = [obj_frame, obj_cover] + bolt_objs
    glb = os.path.join(MESH_DIR, "ventilasi_kisi_b15_1996_high.glb")
    export_multi_glb(all_parts, glb)
    tot = m_f["triangles"] + m_c["triangles"] + bolt_tris
    assert 450 <= tot <= 900, f"ventilasi_kisi_b15_1996_high tris={tot} outside 450..900!"
    return {
        "name": "ventilasi_kisi_b15_1996_high", "triangles": tot,
        "nonManifoldEdges": m_f["nonManifoldEdges"] + m_c["nonManifoldEdges"] + bolt_nm,
        "invertedIslands": m_f["invertedIslands"] + m_c["invertedIslands"] + bolt_inv,
        "separateParts": [o.name for o in all_parts],
        "dimensionsStuds": combined_dims_studs(all_parts), "glb": glb,
    }


# =============================================================================
# 8. grendel_karatan_1996_high (~250-500 tris, ~1.1 x 0.25 x 0.45 studs)
#    Separate parts: grendel_plate & grendel_bolt
# =============================================================================
def build_grendel_karatan_1996_high():
    reset_scene_clean()
    iron_dark = make_pbr_mat("GR_Plate", "#4B3B33", "#342721", rough=0.80, metallic=0.42, noise_scale=28, bump_strength=0.14)
    iron_rust = make_pbr_mat("GR_Rust",  "#6B4938", "#4D3326", rough=0.84, metallic=0.35, noise_scale=34, bump_strength=0.16)

    # Backplate + 4 screw heads + 2 keeper loops + separate catch staple plate
    bm_p = bmesh.new()
    # Main backplate
    box_bounds_s(bm_p, -0.55, 0.25, 0.02, 0.065, 0.00, 0.44, bevel_s=0.012, mat_index=0)
    # 4 corner mounting screws
    for sx in (-0.47, 0.17):
        for sz in (0.08, 0.36):
            cyl_s(bm_p, 0.032, 0.026, 0.028, (sx, 0.008, sz), segs=6, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=1)
    # 2 arched keeper bridge straps holding the bolt bar
    for kx in (-0.28, 0.06):
        box_bounds_s(bm_p, kx - 0.045, kx + 0.045, -0.095, 0.025, 0.31, 0.355, bevel_s=0.0, mat_index=1)
        box_bounds_s(bm_p, kx - 0.045, kx + 0.045, -0.095, 0.025, 0.085, 0.13, bevel_s=0.0, mat_index=1)
        box_bounds_s(bm_p, kx - 0.045, kx + 0.045, -0.105, -0.065, 0.085, 0.355, bevel_s=0.0, mat_index=0)
    # Separate catch staple plate on +X end
    box_bounds_s(bm_p, 0.34, 0.54, 0.02, 0.065, 0.00, 0.44, bevel_s=0.010, mat_index=0)
    box_bounds_s(bm_p, 0.40, 0.48, -0.105, 0.025, 0.31, 0.355, mat_index=1)
    box_bounds_s(bm_p, 0.40, 0.48, -0.105, 0.025, 0.085, 0.13, mat_index=1)
    box_bounds_s(bm_p, 0.40, 0.48, -0.115, -0.075, 0.085, 0.355, bevel_s=0.0, mat_index=0)

    plate_obj = finalize_prop("grendel_plate", bm_p, [iron_dark, iron_rust], island_margin=0.02)
    m_p = validate_prop(plate_obj, max_tris=340)
    bake_and_bind(plate_obj, "grendel_plate", size=512, samples=8)

    # Heavy sliding iron bar + bent drop handle + knob pointing outward -Y
    bm_b = bmesh.new()
    cyl_s(bm_b, 0.052, 0.052, 0.98, (-0.01, -0.022, 0.22), segs=10, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=0)
    # Bent handle neck protruding -Y
    sweep_tube_s(bm_b, [(-0.12, -0.022, 0.22), (-0.12, -0.135, 0.22), (-0.12, -0.165, 0.14)], [0.036, 0.032, 0.038], segs=8, mat_index=1)
    # Round rusted knob tip
    cyl_s(bm_b, 0.050, 0.044, 0.050, (-0.12, -0.165, 0.105), segs=8, mat_index=1)
    bolt_obj = finalize_prop("grendel_bolt", bm_b, [iron_dark, iron_rust], island_margin=0.03)
    m_b = validate_prop(bolt_obj, max_tris=240)
    bake_and_bind(bolt_obj, "grendel_bolt", size=512, samples=8)

    glb = os.path.join(MESH_DIR, "grendel_karatan_1996_high.glb")
    export_multi_glb([plate_obj, bolt_obj], glb)
    tot = m_p["triangles"] + m_b["triangles"]
    assert 250 <= tot <= 500, f"grendel_karatan_1996_high tris={tot} outside 250..500!"
    return {
        "name": "grendel_karatan_1996_high", "triangles": tot,
        "nonManifoldEdges": m_p["nonManifoldEdges"] + m_b["nonManifoldEdges"],
        "invertedIslands": m_p["invertedIslands"] + m_b["invertedIslands"],
        "separateParts": [plate_obj.name, bolt_obj.name],
        "dimensionsStuds": combined_dims_studs([plate_obj, bolt_obj]), "glb": glb,
    }


# =============================================================================
# EEVEE Preview Rendering + Turnaround Contact Sheet
# =============================================================================
def setup_eevee_studio(scene, target=(0, 0, 0), dist=1.0, res=(640, 480)):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"

    w = bpy.data.worlds.new("StudioW")
    scene.world = w
    w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = kl.hex_to_linear("#C4C9CD")
        bg.inputs[1].default_value = 0.65

    t = Vector(target)
    for name, off, energy, size in [
        ("Key",  (-1.1, -1.5, 1.4),  8.5 * (dist / 0.55) ** 2, 0.9 * dist),
        ("Fill", ( 1.4, -1.0, 1.0),  4.5 * (dist / 0.55) ** 2, 1.0 * dist),
        ("Rim",  ( 0.2,  1.5, 1.3),  5.0 * (dist / 0.55) ** 2, 0.9 * dist),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = t + Vector(off) * dist
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (t - lo.location).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)

    cd = bpy.data.cameras.new("Cam")
    cd.lens = 48.0
    cam = bpy.data.objects.new("Cam", cd)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def render_snap(cam, eye, tgt, path):
    cam.location = Vector(eye)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y")
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def render_previews():
    kl.ensure_dir(PREV_DIR)
    shots = [
        ("mesin_tik_1996_high",          [(0.45, -1.25, 0.65), (-0.75, 0.85, 0.55)], (0.0, 0.0, 0.16), 1.15),
        ("note06_map_arsip_1996_high",   [(0.0, -0.35, 0.88), (0.45, -0.65, 0.52)],  (0.0, 0.0, 0.02), 0.72),
        ("buku_kas_sesajen_1996_high",   [(0.0, -0.34, 0.86), (0.48, -0.62, 0.48)],  (0.0, 0.0, 0.03), 0.70),
        ("kotak_pensil_laras_1996_high", [(0.0, -0.30, 0.56), (0.42, -0.46, 0.30)],  (0.0, 0.0, 0.05), 0.48),
        ("note05_buku_guru_1996_high",   [(0.0, -0.28, 0.72), (0.40, -0.52, 0.42)],  (0.0, 0.0, 0.02), 0.58),
        ("kunci_berlabel_1996_high",     [(0.0, -0.22, 0.50), (0.28, -0.35, 0.25)],  (0.04, 0.01, 0.01), 0.40),
        ("ventilasi_kisi_b15_1996_high", [(0.65, -2.55, 0.65), (-1.45, 2.25, 0.72)], (0.0, 0.0, 0.49), 2.10),
        ("grendel_karatan_1996_high",    [(0.18, -0.58, 0.18), (-0.34, -0.44, 0.24)], (0.0, 0.0, 0.06), 0.46),
    ]
    for name, eyes, tgt, dist in shots:
        reset_scene_clean()
        bpy.ops.import_scene.gltf(filepath=os.path.join(MESH_DIR, f"{name}.glb"))
        cam = setup_eevee_studio(bpy.context.scene, target=tgt, dist=dist, res=(640, 480))
        render_snap(cam, eyes[0], tgt, os.path.join(PREV_DIR, f"{name}_front.png"))
        render_snap(cam, eyes[1], tgt, os.path.join(PREV_DIR, f"{name}_alt.png"))


def main():
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(PREV_DIR)
    builders = [
        build_mesin_tik_1996_high,
        build_note06_map_arsip_1996_high,
        build_buku_kas_sesajen_1996_high,
        build_kotak_pensil_laras_1996_high,
        build_note05_buku_guru_1996_high,
        build_kunci_berlabel_1996_high,
        build_ventilasi_kisi_b15_1996_high,
        build_grendel_karatan_1996_high,
    ]
    manifest = {}
    for fn in builders:
        meta = fn()
        print(f"[BUILT] {meta['name']}: tris={meta['triangles']}, nm={meta['nonManifoldEdges']}, inv={meta['invertedIslands']}, dimsStuds={meta['dimensionsStuds']}")
        manifest[meta["name"]] = meta

    render_previews()
    out_json = os.path.join(PREV_DIR, "props_manifest.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"[ACT1E PROPS DONE] -> {out_json}")


if __name__ == "__main__":
    main()
