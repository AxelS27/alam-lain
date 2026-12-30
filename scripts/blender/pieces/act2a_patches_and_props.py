r"""Desa Jagad Liya (1996) — Act 2A Surgical Window Patches & Hero PBR Props.

Builds, validates (closed solids, 0 non-manifold edges, 0 inverted islands, strict tri budgets),
Cycles-bakes matte PBR (matching docs/art-style-spec.md & docs/budgets.md), exports 4 GLBs to
build/meshes/, and renders QA preview PNGs to build/previews/act2a/:

  1. build/meshes/b19_dapur_window_patch.glb
     - b19_windows (all 9 outer frames from b12_rumah_kayu_barat.py; mullions removed ONLY on east kitchen window X=+19, Y=+10)
     - b19_glass (8 openings; east kitchen window glass moved to hinged sash)
     - b19_dapur_win_sash (hinge-origin casement wood sash at X=+19.26, Y=+7.64, Z=+7.40 studs)
     - b19_dapur_win_sash_glass (child of b19_dapur_win_sash sharing exact hinge pivot)

  2. build/meshes/b08_side_window_patch.glb
     - b08_windows (all 9 outer frames + shutters from b08_rumah_kang_darma.py; mullions removed ONLY on west side window X=-22, Y=-4.5)
     - b08_glass (8 openings; west side window glass moved to hinged sash)
     - b08_side_win_sash (hinge-origin casement wood sash at X=-22.26, Y=-6.96, Z=+7.80 studs)
     - b08_side_win_sash_glass (child of b08_side_win_sash sharing exact hinge pivot)
     - b08_win_security_bar (screwed exterior wooden security bar across X=-22.74, Y=-4.5, Z=+7.55 for Screwdriver interaction)

  3. build/meshes/brankas_lurah_1978_high.glb
     - brankas_body (hollow cast-steel 1978 floor safe 2.50W x 1.95D x 2.75H studs with inner shelf)
     - brankas_door (hinge-origin heavy steel door at X=+1.10, Y=-0.92, Z=+1.42 studs with combination dial, T-handle & 3 locking bolts)

  4. build/meshes/gerobak_warung_roboh_1996_high.glb
     - gerobak_warung_roboh_1996_high (overturned 1996 wooden vendor pushcart + 2 spoked wheels + 2 spilled wooden crates)

Run headless (only when active Blender MCP is disconnected):
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/act2a_patches_and_props.py
"""

from __future__ import annotations

import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
for p in (BLENDER_DIR, SCRIPT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import kit_lib as kl
import b12_rumah_kayu_barat as b12
import b08_rumah_kang_darma as b08

STUD = kl.STUD
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "act2a")
TEX_B19_PATCH = os.path.join(ROOT_DIR, "build", "textures", "act2a_b19_patch")
TEX_B08_PATCH = os.path.join(ROOT_DIR, "build", "textures", "act2a_b08_patch")
TEX_ACT2A_BAKED = os.path.join(ROOT_DIR, "build", "textures", "act2a_baked")


# =============================================================================
# Shared Geometry, Normal, Material & QA Render Helpers
# =============================================================================

def reset_clean():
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
    if x1 <= x0 + 1e-4 or y1 <= y0 + 1e-4 or z1 <= z0 + 1e-4:
        return
    box_s(
        bm,
        (x1 - x0, y1 - y0, z1 - z0),
        ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
        bevel_s=bevel_s,
        mat_index=mat_index,
    )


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


def torus_ring_s(bm, r_major_s, r_minor_s, center_s, major_segs=18, minor_segs=8, rot_euler=(0.0, 0.0, 0.0), mat_index=0):
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center_s) * STUD
    rings = []
    for i in range(major_segs):
        th = 2.0 * math.pi * i / major_segs
        rad_dir = Vector((math.cos(th), math.sin(th), 0.0))
        up_dir = Vector((0.0, 0.0, 1.0))
        ring = []
        for j in range(minor_segs):
            ph = 2.0 * math.pi * j / minor_segs
            lp = (rad_dir * (r_major_s + r_minor_s * math.cos(ph)) + up_dir * (r_minor_s * math.sin(ph))) * STUD
            ring.append(bm.verts.new((rot_m @ lp) + c))
        rings.append(ring)
    for i in range(major_segs):
        r0, r1 = rings[i], rings[(i + 1) % major_segs]
        for j in range(minor_segs):
            nj = (j + 1) % minor_segs
            bm.faces.new((r0[j], r1[j], r1[nj], r0[nj])).material_index = mat_index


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


def finalize_prop(name, bm, mats, island_margin=0.018):
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for m in mats:
        obj.data.materials.append(m)
    kl.select_only(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=island_margin)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def make_pbr_mat(name, base_hex, dark_hex, rough=0.86, metallic=0.0, noise_scale=20.0, bump_strength=0.12, ao_strength=0.30):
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
    nt.links.new(tc.outputs["UV"], n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = noise_scale * 3.4
    n2.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["UV"], n2.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = kl.hex_to_linear(dark_hex)
    mix.inputs[7].default_value = kl.hex_to_linear(base_hex)
    nt.links.new(n1.outputs["Fac"], mix.inputs[0])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.16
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
    rmap.inputs["To Min"].default_value = max(0.45, rough - 0.07)
    rmap.inputs["To Max"].default_value = min(0.95, rough + 0.07)
    nt.links.new(n2.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def bake_and_bind(obj, prefix, size=1024, samples=8):
    kl.ensure_dir(TEX_ACT2A_BAKED)
    outputs = kl.bake_pbr_maps(obj, TEX_ACT2A_BAKED, prefix, size=size, samples=samples)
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
    if "metallic" in outputs:
        nt.links.new(_load(outputs["metallic"], "Non-Color").outputs["Color"], bsdf.inputs["Metallic"])
    else:
        bsdf.inputs["Metallic"].default_value = 0.0

    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return outputs


def setup_preview_lighting(scene):
    world = bpy.data.worlds.new("Act2APreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs["Strength"].default_value = 1.25
    s1 = bpy.data.lights.new("SunKey", type="SUN")
    s1.energy = 2.5
    o1 = bpy.data.objects.new("SunKey", s1)
    o1.rotation_euler = (math.radians(52), math.radians(16), math.radians(-125))
    bpy.context.collection.objects.link(o1)
    s2 = bpy.data.lights.new("SunFill", type="SUN")
    s2.energy = 1.4
    o2 = bpy.data.objects.new("SunFill", s2)
    o2.rotation_euler = (math.radians(58), math.radians(-12), math.radians(55))
    bpy.context.collection.objects.link(o2)
    return [o1, o2]


def snap_eevee(fname, eye_s, tgt_s, lens=32.0, res=(960, 640)):
    kl.ensure_dir(PREV_DIR)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    cd = bpy.data.cameras.new("QACam")
    cd.lens = lens
    co = bpy.data.objects.new("QACam", cd)
    bpy.context.collection.objects.link(co)
    sc.camera = co
    eye = Vector(eye_s) * STUD
    tgt = Vector(tgt_s) * STUD
    co.location = eye
    co.rotation_mode = "QUATERNION"
    co.rotation_quaternion = (tgt - eye).to_track_quat("-Z", "Y")
    sc.render.filepath = os.path.join(PREV_DIR, fname)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.cameras.remove(cd)


# =============================================================================
# 1. B19 East Kitchen Window Patch (from b12_rumah_kayu_barat.py)
# =============================================================================
def build_b19_dapur_window_patch():
    kl.reset_scene()
    b12.TEX_DIR = TEX_B19_PATCH
    kl.ensure_dir(TEX_B19_PATCH)
    mats, mi = b12.make_materials()
    glass_mat = b12.make_glass_material()

    bm_w = bmesh.new()
    bm_g = bmesh.new()
    bm_sash = bmesh.new()
    bm_sash_g = bmesh.new()

    ft = 0.24
    ht = b12.EXT_T * 0.5 + 0.12
    target_win = ("X", b12.X_MAX, 10.0, 5.20, b12.WIN_H, b12.WIN_SILL, True, +1)
    found_target = False
    hinge_s = None

    for win in b12.WINDOWS:
        axis, coord, c, w, h, z0, has_shutters, out_s = win
        z1 = z0 + h
        a0, a1 = c - w * 0.5, c + w * 0.5

        def _wbox(bm_t, s0, s1, d0, d1, bz0, bz1, m_idx=mi["teak"]):
            if axis == "Y":
                b12.add_box(bm_t, s0, s1, coord + d0, coord + d1, bz0, bz1, m_idx)
            else:
                b12.add_box(bm_t, coord + d0, coord + d1, s0, s1, bz0, bz1, m_idx)

        def _gbox(bm_t, s0, s1, bz0, bz1):
            if axis == "Y":
                b12.add_box(bm_t, s0, s1, coord - 0.05, coord + 0.05, bz0, bz1, 0)
            else:
                b12.add_box(bm_t, coord - 0.05, coord + 0.05, s0, s1, bz0, bz1, 0)

        # Outer window frame stays in b19_windows for ALL 9 openings
        _wbox(bm_w, a0, a0 + ft, -ht, ht, z0, z1)
        _wbox(bm_w, a1 - ft, a1, -ht, ht, z0, z1)
        _wbox(bm_w, a0 - 0.16, a1 + 0.16, -ht - 0.08, ht + 0.08, z0 - 0.10, z0 + ft)
        _wbox(bm_w, a0 - 0.14, a1 + 0.14, -ht - 0.05, ht + 0.05, z1 - ft, z1 + 0.12)

        if win == target_win:
            found_target = True
            hinge_s = (coord + 0.26, a0 + ft, (z0 + z1) * 0.5)
            st = 0.18
            s_a0, s_a1 = a0 + ft + 0.02, a1 - ft - 0.02
            s_z0, s_z1 = z0 + ft + 0.02, z1 - ft - 0.02
            z_tr = z1 - h * 0.22
            z_mid = z0 + (z_tr - z0) * 0.5
            _wbox(bm_sash, s_a0, s_a0 + st, -0.24, 0.24, s_z0, s_z1)
            _wbox(bm_sash, s_a1 - st, s_a1, -0.24, 0.24, s_z0, s_z1)
            _wbox(bm_sash, s_a0 + st, s_a1 - st, -0.24, 0.24, s_z0, s_z0 + st)
            _wbox(bm_sash, s_a0 + st, s_a1 - st, -0.24, 0.24, s_z1 - st, s_z1)
            _wbox(bm_sash, s_a0 + st, s_a1 - st, -0.22, 0.22, z_tr - 0.09, z_tr + 0.09)
            _wbox(bm_sash, c - 0.09, c + 0.09, -0.18, 0.18, s_z0 + st, z_tr - 0.09)
            _wbox(bm_sash, c - 0.09, c + 0.09, -0.18, 0.18, z_tr + 0.09, s_z1 - st)
            _wbox(bm_sash, s_a0 + st, c - 0.09, -0.15, 0.15, z_mid - 0.07, z_mid + 0.07)
            _wbox(bm_sash, c + 0.09, s_a1 - st, -0.15, 0.15, z_mid - 0.07, z_mid + 0.07)
            _gbox(bm_sash_g, s_a0 + st, s_a1 - st, s_z0 + st, s_z1 - st)
        elif has_shutters:
            z_tr = z1 - h * 0.22
            _wbox(bm_w, a0 + ft, a1 - ft, -0.30, 0.30, z_tr - 0.10, z_tr + 0.10)
            _wbox(bm_w, c - 0.10, c + 0.10, -0.22, 0.22, z0 + ft, z1 - ft)
            z_mid = z0 + (z_tr - z0) * 0.5
            _wbox(bm_w, a0 + ft, a1 - ft, -0.18, 0.18, z_mid - 0.08, z_mid + 0.08)
            _gbox(bm_g, a0 + ft, a1 - ft, z0 + ft, z1 - ft)
        else:
            for k in range(1, 5):
                vx = a0 + (a1 - a0) * (k / 5.0)
                _wbox(bm_w, vx - 0.08, vx + 0.08, -0.20, 0.20, z0 + ft, z1 - ft, mi["timber"])
            _gbox(bm_g, a0 + ft, a1 - ft, z0 + ft, z1 - ft)

    assert found_target and hinge_s is not None, "B19 east kitchen window not found!"
    hinge_m = Vector(hinge_s) * STUD
    for bm_tmp in (bm_sash, bm_sash_g):
        fix_all_island_normals(bm_tmp)
        for v in bm_tmp.verts:
            v.co -= hinge_m
    fix_all_island_normals(bm_w)
    fix_all_island_normals(bm_g)

    obj_win = b12.finalize_mesh("b19_windows", bm_w, mats)
    obj_glass = b12.finalize_mesh("b19_glass", bm_g, [glass_mat])
    obj_sash = b12.finalize_mesh("b19_dapur_win_sash", bm_sash, mats)
    obj_sash_g = b12.finalize_mesh("b19_dapur_win_sash_glass", bm_sash_g, [glass_mat])

    obj_sash.location = hinge_m
    obj_sash_g.parent = obj_sash
    obj_sash_g.location = Vector((0.0, 0.0, 0.0))

    reps = {}
    for o in (obj_win, obj_glass, obj_sash, obj_sash_g):
        reps[o.name] = kl.validate_piece(o, max_tris=20000, require_closed=True)
        print(f"[B19 PATCH VALID] {o.name}: tris={reps[o.name]['triangles']} nm={reps[o.name]['nonManifoldEdges']} inv={reps[o.name]['invertedIslands']}")

    c_w, r_w, n_w = b12.bake_pbr_maps(obj_win, "b19_windows", res=1024)
    b12.apply_baked_pbr_material(obj_win, "b19_windows_BakedMat", c_w, r_w, n_w)

    c_s, r_s, n_s = b12.bake_pbr_maps(obj_sash, "b19_dapur_win_sash", res=512)
    b12.apply_baked_pbr_material(obj_sash, "b19_dapur_win_sash_BakedMat", c_s, r_s, n_s)

    kl.ensure_dir(MESH_DIR)
    bpy.ops.object.select_all(action="DESELECT")
    for o in (obj_win, obj_glass, obj_sash, obj_sash_g):
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_win
    glb_out = os.path.join(MESH_DIR, "b19_dapur_window_patch.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_out,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_image_format="JPEG",
        export_jpeg_quality=85,
        export_materials="EXPORT",
    )

    tmp_walls = b12.build_exterior_walls(mats, mi)
    lights = setup_preview_lighting(bpy.context.scene)
    obj_sash.rotation_euler.z = math.radians(-38.0)
    snap_eevee("b19_dapur_win_ajar38.png", (33.0, 3.0, 8.2), (19.0, 10.0, 7.4), lens=32.0)
    obj_sash.rotation_euler.z = 0.0
    for tw in tmp_walls + lights:
        bpy.data.objects.remove(tw, do_unlink=True)

    return {
        "glb": glb_out,
        "hingePivotStuds": [round(v, 3) for v in hinge_s],
        "parts": reps,
        "totalTriangles": sum(r["triangles"] for r in reps.values()),
    }


# =============================================================================
# 2. B08 West Side Window Patch + Screwed Security Bar (from b08_rumah_kang_darma.py)
# =============================================================================
def build_b08_side_window_patch():
    kl.reset_scene()
    b08.TEX_DIR = TEX_B08_PATCH
    kl.ensure_dir(TEX_B08_PATCH)
    mats, mi = b08.make_materials()
    glass_mat = b08.make_glass_material()

    bm_w = bmesh.new()
    bm_g = bmesh.new()
    bm_sash = bmesh.new()
    bm_sash_g = bmesh.new()

    ft = 0.24
    ht = b08.EXT_T * 0.5 + 0.12
    target_win = ("X", b08.X_MIN, -4.5, 5.40, b08.WIN_H, b08.WIN_SILL, True, -1)
    found_target = False
    hinge_s = None

    for win in b08.WINDOWS:
        axis, coord, c, w, h, z0, has_shutters, out_s = win
        z1 = z0 + h
        a0, a1 = c - w * 0.5, c + w * 0.5

        def _wbox(bm_t, s0, s1, d0, d1, bz0, bz1, m_idx=mi["teak"]):
            if axis == "Y":
                b08.add_box(bm_t, s0, s1, coord + d0, coord + d1, bz0, bz1, m_idx)
            else:
                b08.add_box(bm_t, coord + d0, coord + d1, s0, s1, bz0, bz1, m_idx)

        def _gbox(bm_t, s0, s1, bz0, bz1):
            if axis == "Y":
                b08.add_box(bm_t, s0, s1, coord - 0.05, coord + 0.05, bz0, bz1, 0)
            else:
                b08.add_box(bm_t, coord - 0.05, coord + 0.05, s0, s1, bz0, bz1, 0)

        _wbox(bm_w, a0, a0 + ft, -ht, ht, z0, z1)
        _wbox(bm_w, a1 - ft, a1, -ht, ht, z0, z1)
        _wbox(bm_w, a0 - 0.16, a1 + 0.16, -ht - 0.08, ht + 0.08, z0 - 0.10, z0 + ft)
        _wbox(bm_w, a0 - 0.14, a1 + 0.14, -ht - 0.05, ht + 0.05, z1 - ft, z1 + 0.12)

        if has_shutters:
            z_tr = z1 - h * 0.22
            # Flanking exterior shutters stay on b08_windows for ALL windows
            sh_w = min(1.75, w * 0.36)
            sh_d0 = out_s * (b08.EXT_T * 0.5 + 0.06)
            sh_d1 = out_s * (b08.EXT_T * 0.5 + 0.28)
            sd0, sd1 = min(sh_d0, sh_d1), max(sh_d0, sh_d1)
            for s0, s1 in [(a0 - sh_w - 0.05, a0 - 0.05), (a1 + 0.05, a1 + sh_w + 0.05)]:
                _wbox(bm_w, s0, s0 + 0.20, sd0, sd1, z0 + 0.14, z_tr, mi["wood"])
                _wbox(bm_w, s1 - 0.20, s1, sd0, sd1, z0 + 0.14, z_tr, mi["wood"])
                _wbox(bm_w, s0 + 0.20, s1 - 0.20, sd0, sd1, z0 + 0.14, z0 + 0.38, mi["wood"])
                _wbox(bm_w, s0 + 0.20, s1 - 0.20, sd0, sd1, z_tr - 0.24, z_tr, mi["wood"])
                for k in range(6):
                    sz = z0 + 0.50 + (z_tr - z0 - 0.90) * (k / 5.0)
                    _wbox(bm_w, s0 + 0.20, s1 - 0.20, sd0 + 0.04, sd1 - 0.04, sz - 0.06, sz + 0.06, mi["teak"])

            if win == target_win:
                found_target = True
                hinge_s = (coord - 0.28, a0 + ft, (z0 + z1) * 0.5)
                st = 0.18
                s_a0, s_a1 = a0 + ft + 0.02, a1 - ft - 0.02
                s_z0, s_z1 = z0 + ft + 0.02, z1 - ft - 0.02
                z_mid = z0 + (z_tr - z0) * 0.5
                _wbox(bm_sash, s_a0, s_a0 + st, -0.24, 0.24, s_z0, s_z1)
                _wbox(bm_sash, s_a1 - st, s_a1, -0.24, 0.24, s_z0, s_z1)
                _wbox(bm_sash, s_a0 + st, s_a1 - st, -0.24, 0.24, s_z0, s_z0 + st)
                _wbox(bm_sash, s_a0 + st, s_a1 - st, -0.24, 0.24, s_z1 - st, s_z1)
                _wbox(bm_sash, s_a0 + st, s_a1 - st, -0.22, 0.22, z_tr - 0.09, z_tr + 0.09)
                _wbox(bm_sash, c - 0.09, c + 0.09, -0.18, 0.18, s_z0 + st, z_tr - 0.09)
                _wbox(bm_sash, c - 0.09, c + 0.09, -0.18, 0.18, z_tr + 0.09, s_z1 - st)
                _wbox(bm_sash, s_a0 + st, c - 0.09, -0.15, 0.15, z_mid - 0.07, z_mid + 0.07)
                _wbox(bm_sash, c + 0.09, s_a1 - st, -0.15, 0.15, z_mid - 0.07, z_mid + 0.07)
                _gbox(bm_sash_g, s_a0 + st, s_a1 - st, s_z0 + st, s_z1 - st)
            else:
                _wbox(bm_w, a0 + ft, a1 - ft, -0.32, 0.32, z_tr - 0.10, z_tr + 0.10)
                _wbox(bm_w, c - 0.10, c + 0.10, -0.24, 0.24, z0 + ft, z1 - ft)
                z_mid = z0 + (z_tr - z0) * 0.5
                _wbox(bm_w, a0 + ft, a1 - ft, -0.18, 0.18, z_mid - 0.08, z_mid + 0.08)
                _gbox(bm_g, a0 + ft, a1 - ft, z0 + ft, z1 - ft)
        else:
            for k in range(1, 5):
                vx = a0 + (a1 - a0) * (k / 5.0)
                _wbox(bm_w, vx - 0.08, vx + 0.08, -0.20, 0.20, z0 + ft, z1 - ft, mi["wood"])
            _gbox(bm_g, a0 + ft, a1 - ft, z0 + ft, z1 - ft)

    assert found_target and hinge_s is not None, "B08 west side window not found!"
    hinge_m = Vector(hinge_s) * STUD
    for bm_tmp in (bm_sash, bm_sash_g):
        fix_all_island_normals(bm_tmp)
        for v in bm_tmp.verts:
            v.co -= hinge_m
    fix_all_island_normals(bm_w)
    fix_all_island_normals(bm_g)

    # Screwed wooden security bar across exterior frame (-X face)
    bar_mats = [
        make_pbr_mat("B08Bar_Wood", "#65472F", "#3D2819", rough=0.88, noise_scale=22, bump_strength=0.14),
        make_pbr_mat("B08Bar_Iron", "#6F6A62", "#47433D", rough=0.58, metallic=0.68, noise_scale=28, bump_strength=0.08),
    ]
    bm_bar = bmesh.new()
    bar_center = (b08.X_MIN - ht - 0.13, -4.5, 7.35)
    box_s(bm_bar, (0.22, 5.56, 0.62), (0.0, 0.0, 0.0), bevel_s=0.02, mat_index=0)
    # Iron end brackets + slotted screw heads protruding -X
    for sy in (-2.52, 2.52):
        box_s(bm_bar, (0.06, 0.42, 0.56), (-0.12, sy, 0.0), bevel_s=0.01, mat_index=1)
        cyl_s(bm_bar, 0.11, 0.11, 0.08, (-0.17, sy, 0.0), segs=10, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=1)

    obj_win = b08.finalize_mesh("b08_windows", bm_w, mats)
    obj_glass = b08.finalize_mesh("b08_glass", bm_g, [glass_mat])
    obj_sash = b08.finalize_mesh("b08_side_win_sash", bm_sash, mats)
    obj_sash_g = b08.finalize_mesh("b08_side_win_sash_glass", bm_sash_g, [glass_mat])
    obj_bar = finalize_prop("b08_win_security_bar", bm_bar, bar_mats)

    obj_sash.location = hinge_m
    obj_sash_g.parent = obj_sash
    obj_sash_g.location = Vector((0.0, 0.0, 0.0))
    obj_bar.location = Vector(bar_center) * STUD

    reps = {}
    for o in (obj_win, obj_glass, obj_sash, obj_sash_g, obj_bar):
        reps[o.name] = kl.validate_piece(o, max_tris=25000, require_closed=True)
        print(f"[B08 PATCH VALID] {o.name}: tris={reps[o.name]['triangles']} nm={reps[o.name]['nonManifoldEdges']} inv={reps[o.name]['invertedIslands']}")

    c_w, r_w, n_w = b08.bake_pbr_maps(obj_win, "b08_windows", res=1024)
    b08.apply_baked_pbr_material(obj_win, "b08_windows_BakedMat", c_w, r_w, n_w)

    c_s, r_s, n_s = b08.bake_pbr_maps(obj_sash, "b08_side_win_sash", res=512)
    b08.apply_baked_pbr_material(obj_sash, "b08_side_win_sash_BakedMat", c_s, r_s, n_s)

    bake_and_bind(obj_bar, "b08_win_security_bar", size=512, samples=8)

    kl.ensure_dir(MESH_DIR)
    bpy.ops.object.select_all(action="DESELECT")
    for o in (obj_win, obj_glass, obj_sash, obj_sash_g, obj_bar):
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_win
    glb_out = os.path.join(MESH_DIR, "b08_side_window_patch.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_out,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_image_format="JPEG",
        export_jpeg_quality=85,
        export_materials="EXPORT",
    )

    tmp_walls = b08.build_exterior_walls(mats, mi)
    lights = setup_preview_lighting(bpy.context.scene)
    snap_eevee("b08_side_win_screwed.png", (-35.0, -11.0, 8.5), (-22.0, -4.5, 7.8), lens=32.0)
    obj_bar.hide_render = True
    obj_sash.rotation_euler.z = math.radians(38.0)
    snap_eevee("b08_side_win_ajar38.png", (-35.0, -11.0, 8.5), (-22.0, -4.5, 7.8), lens=32.0)
    obj_sash.rotation_euler.z = 0.0
    obj_bar.hide_render = False
    for tw in tmp_walls + lights:
        bpy.data.objects.remove(tw, do_unlink=True)

    return {
        "glb": glb_out,
        "hingePivotStuds": [round(v, 3) for v in hinge_s],
        "barCenterStuds": [round(v, 3) for v in bar_center],
        "parts": reps,
        "totalTriangles": sum(r["triangles"] for r in reps.values()),
    }


# =============================================================================
# 3. brankas_lurah_1978_high (~2.50 W x 1.95 D x 2.75 H studs, hollow body + hinged door)
# =============================================================================
def build_brankas_lurah_1978_high():
    reset_clean()
    mats = [
        make_pbr_mat("Safe_OliveSteel", "#3B423D", "#272C29", rough=0.76, metallic=0.35, noise_scale=24, bump_strength=0.10),  # 0 outer painted steel
        make_pbr_mat("Safe_DarkInner",  "#2A2D2B", "#1C1E1D", rough=0.84, metallic=0.25, noise_scale=26, bump_strength=0.08),  # 1 inner cavity/feet
        make_pbr_mat("Safe_AgedBrass",  "#9D8654", "#6E5C36", rough=0.55, metallic=0.72, noise_scale=30, bump_strength=0.06),  # 2 brass dial bezel/plate
        make_pbr_mat("Safe_WornChrome", "#8C908D", "#5E625F", rough=0.52, metallic=0.75, noise_scale=28, bump_strength=0.06),  # 3 handle/bolts/dial face
    ]

    # --- A) brankas_body (front opens toward -Y; hollow interior X: -1.03..+1.03, Y: -0.76..+0.78, Z: 0.40..2.46) ---
    bm_b = bmesh.new()
    # 4 heavy cast-iron corner pedestal feet (Z: 0.00..0.20)
    for fx in (-0.98, 0.98):
        for fy in (-0.70, 0.70):
            box_bounds_s(bm_b, fx - 0.24, fx + 0.24, fy - 0.22, fy + 0.22, 0.00, 0.20, bevel_s=0.02, mat_index=1)

    # Bottom heavy base plinth slab (Z: 0.18..0.42)
    box_bounds_s(bm_b, -1.25, 1.25, -0.96, 0.98, 0.18, 0.42, bevel_s=0.025, mat_index=0)
    # Top heavy crown slab (Z: 2.46..2.75)
    box_bounds_s(bm_b, -1.25, 1.25, -0.96, 0.98, 2.46, 2.75, bevel_s=0.025, mat_index=0)
    # Left wall (X: -1.23..-1.02, Y: -0.94..+0.96, Z: 0.40..2.48)
    box_bounds_s(bm_b, -1.23, -1.02, -0.94, 0.96, 0.40, 2.48, bevel_s=0.0, mat_index=0)
    # Right wall (X: +1.02..+1.23, Y: -0.94..+0.96, Z: 0.40..2.48)
    box_bounds_s(bm_b,  1.02,  1.23, -0.94, 0.96, 0.40, 2.48, bevel_s=0.0, mat_index=0)
    # Rear wall (X: -1.04..+1.04, Y: +0.76..+0.96, Z: 0.40..2.48)
    box_bounds_s(bm_b, -1.04,  1.04,  0.76, 0.96, 0.40, 2.48, bevel_s=0.0, mat_index=0)
    # Recessed inner steel divider shelf at Z = 1.36..1.44 (Y: -0.62..+0.77) so BuktiSuap1978 & RollFilm35mm sit at chest/eye level!
    box_bounds_s(bm_b, -1.01,  1.01, -0.62, 0.77, 1.36, 1.44, bevel_s=0.01, mat_index=1)
    # Subtle brass manufacturer badge plate on upper front header brow
    box_bounds_s(bm_b, -0.34,  0.34, -0.985, -0.95, 2.54, 2.67, bevel_s=0.008, mat_index=2)
    # Two outer right-side fixed hinge lugs anchored to safe body (+X/-Y corner)
    for hz in (0.68, 2.18):
        cyl_s(bm_b, 0.075, 0.075, 0.22, (1.16, -0.97, hz), segs=10, mat_index=0)

    obj_body = finalize_prop("brankas_body", bm_b, mats)

    # --- B) brankas_door (hinge pivot at right-front barrel X=+1.16, Y=-0.97, Z=+1.44 -> swings +Z / -Z cleanly!) ---
    # Wait: let's check swing direction! Door spans X: -1.00..+1.00 at Y=-0.88. Hinge is on +X (+1.16, -0.97).
    # Vector from hinge (+1.16, -0.97) to door left edge (-1.00, -0.88) is (-2.16, +0.09) (-X direction).
    # Rotating (-L, 0, 0) around +Z by theta: x' = -L*cos(theta), y' = -L*sin(theta).
    # For y' to swing OUTWARD toward -Y (y' < 0), we need sin(theta) > 0, i.e. theta = +105 deg!
    hinge_s = (1.16, -0.97, 1.44)
    bm_d = bmesh.new()
    # Heavy recessed steel door slab (fits opening X: -1.00..+1.00, Z: 0.44..2.44)
    box_bounds_s(bm_d, -0.99, 0.99, -0.95, -0.77, 0.44, 2.44, bevel_s=0.02, mat_index=0)
    # Proud outer armored face plate
    box_bounds_s(bm_d, -0.90, 0.90, -1.02, -0.93, 0.54, 2.34, bevel_s=0.02, mat_index=0)
    # Hinge barrels on door matching body lugs
    for hz in (0.88, 1.98):
        cyl_s(bm_d, 0.072, 0.072, 0.18, (1.16, -0.97, hz), segs=10, mat_index=3)
        box_bounds_s(bm_d, 0.88, 1.16, -1.00, -0.92, hz - 0.06, hz + 0.06, bevel_s=0.01, mat_index=0)

    # Center combination dial escutcheon + knurled knob (at X=+0.08, Z=1.56)
    cyl_s(bm_d, 0.28, 0.30, 0.06, (0.08, -1.04, 1.56), segs=16, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=2)
    cyl_s(bm_d, 0.21, 0.21, 0.07, (0.08, -1.07, 1.56), segs=16, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=3)
    cyl_s(bm_d, 0.11, 0.13, 0.11, (0.08, -1.12, 1.56), segs=14, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=1)

    # Left T-handle lever (at X=-0.52, Z=1.34)
    cyl_s(bm_d, 0.10, 0.11, 0.05, (-0.52, -1.04, 1.34), segs=12, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=2)
    cyl_s(bm_d, 0.045, 0.045, 0.16, (-0.52, -1.11, 1.34), segs=10, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=3)
    cyl_s(bm_d, 0.038, 0.038, 0.44, (-0.52, -1.18, 1.34), segs=10, rot_euler=(0.0, 0.0, math.radians(18)), mat_index=3)

    # 3 heavy cylindrical steel locking bolts on the left inner edge (visible when door swings open!)
    for bz in (0.82, 1.44, 2.06):
        cyl_s(bm_d, 0.055, 0.055, 0.18, (-1.04, -0.85, bz), segs=10, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=3)

    fix_all_island_normals(bm_d)
    hinge_m = Vector(hinge_s) * STUD
    for v in bm_d.verts:
        v.co -= hinge_m

    obj_door = finalize_prop("brankas_door", bm_d, mats)
    obj_door.location = hinge_m

    rep_b = kl.validate_piece(obj_body, max_tris=2200, require_closed=True)
    rep_d = kl.validate_piece(obj_door, max_tris=2200, require_closed=True)
    print(f"[SAFE 1978 VALID] body={rep_b['triangles']} tris, door={rep_d['triangles']} tris")

    bake_and_bind(obj_body, "brankas_body_1978", size=1024, samples=8)
    bake_and_bind(obj_door, "brankas_door_1978", size=512, samples=8)

    kl.ensure_dir(MESH_DIR)
    bpy.ops.object.select_all(action="DESELECT")
    obj_body.select_set(True)
    obj_door.select_set(True)
    bpy.context.view_layer.objects.active = obj_body
    glb_out = os.path.join(MESH_DIR, "brankas_lurah_1978_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_out,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_image_format="JPEG",
        export_jpeg_quality=85,
        export_materials="EXPORT",
    )

    lights = setup_preview_lighting(bpy.context.scene)
    snap_eevee("brankas_1978_closed.png", (-2.6, -4.6, 2.5), (0.0, 0.0, 1.35), lens=34.0)
    obj_door.rotation_euler.z = math.radians(105.0)
    snap_eevee("brankas_1978_open105.png", (-2.8, -4.8, 2.6), (0.2, -0.2, 1.35), lens=32.0)
    obj_door.rotation_euler.z = 0.0
    for l in lights:
        bpy.data.objects.remove(l, do_unlink=True)

    return {
        "glb": glb_out,
        "hingePivotStuds": [round(v, 3) for v in hinge_s],
        "parts": {"brankas_body": rep_b, "brankas_door": rep_d},
        "totalTriangles": rep_b["triangles"] + rep_d["triangles"],
    }


# =============================================================================
# 4. gerobak_warung_roboh_1996_high (overturned 1996 wooden vendor pushcart & spilled crates)
# =============================================================================
def build_gerobak_warung_roboh_1996_high():
    reset_clean()
    mats = [
        make_pbr_mat("GW_Teak",     "#5C4330", "#3A281C", rough=0.88, noise_scale=18, bump_strength=0.14),  # 0 weathered teak frame
        make_pbr_mat("GW_BlueWood", "#3D5862", "#273940", rough=0.86, noise_scale=20, bump_strength=0.12),  # 1 faded warung blue panels
        make_pbr_mat("GW_CrateWood","#7A6043", "#523E29", rough=0.90, noise_scale=22, bump_strength=0.14),  # 2 slatted crate wood
        make_pbr_mat("GW_IronTire", "#4B4641", "#2D2926", rough=0.68, metallic=0.58, noise_scale=26, bump_strength=0.10),  # 3 iron rim/axle
    ]

    # First build upright cart in local bm_cart, rotate onto its side (~76 deg roll + slight pitch), then add ground-resting crates!
    bm = bmesh.new()
    cart_bm = bmesh.new()

    # Cart bed & side rails (X: -2.8..+2.8 length, Y: -1.45..+1.45 width, Z: 0..2.2 local)
    box_bounds_s(cart_bm, -2.60, 2.60, -1.38, 1.38, 0.00, 0.18, bevel_s=0.015, mat_index=0)
    # Faded warung-blue side & front panels
    box_bounds_s(cart_bm, -2.56, 2.56, -1.42, -1.24, 0.20, 1.55, bevel_s=0.015, mat_index=1)
    box_bounds_s(cart_bm, -2.56, 2.56,  1.24,  1.42, 0.20, 1.55, bevel_s=0.015, mat_index=1)
    box_bounds_s(cart_bm, -2.60, -2.40, -1.22,  1.22, 0.20, 1.55, bevel_s=0.015, mat_index=1)
    # Upper slatted wooden guardrail & 4 corner posts
    for cx in (-2.52, 0.0, 2.52):
        for cy in (-1.36, 1.36):
            box_bounds_s(cart_bm, cx - 0.11, cx + 0.11, cy - 0.11, cy + 0.11, -0.15, 2.05, bevel_s=0.01, mat_index=0)
    for cy in (-1.36, 1.36):
        box_bounds_s(cart_bm, -2.64, 2.64, cy - 0.10, cy + 0.10, 1.92, 2.10, bevel_s=0.015, mat_index=0)
    box_bounds_s(cart_bm, -2.64, -2.44, -1.24, 1.24, 1.92, 2.10, bevel_s=0.015, mat_index=0)

    # Twin wooden push handles extending +X (X: +2.50..+4.15) + crossbar
    for cy in (-1.28, 1.28):
        cyl_s(cart_bm, 0.085, 0.080, 1.75, (3.32, cy, 1.25), segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=0)
    cyl_s(cart_bm, 0.075, 0.075, 2.48, (4.08, 0.0, 1.25), segs=8, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=0)

    # Iron axle + 2 spoked wooden/iron-rimmed wheels at Y = +-1.64
    cyl_s(cart_bm, 0.065, 0.065, 3.50, (-0.15, 0.0, -0.32), segs=8, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=3)
    for wy in (-1.64, 1.64):
        torus_ring_s(cart_bm, 1.28, 0.11, (-0.15, wy, -0.32), major_segs=18, minor_segs=8, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=3)
        torus_ring_s(cart_bm, 1.15, 0.08, (-0.15, wy, -0.32), major_segs=18, minor_segs=6, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=0)
        cyl_s(cart_bm, 0.22, 0.22, 0.26, (-0.15, wy, -0.32), segs=10, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=0)
        for sp in range(4):
            ang = math.radians(sp * 45.0)
            box_s(cart_bm, (0.10, 0.10, 2.22), (-0.15, wy, -0.32), rot_euler=(0.0, ang, 0.0), mat_index=0)

    # Tip the whole cart onto its -Y side so one wheel rests near Z=0 and the opposite wheel juts dramatically into the air!
    tip_rot = Euler((math.radians(78.0), math.radians(-5.0), math.radians(8.0)), "XYZ").to_matrix()
    for v in cart_bm.verts:
        v.co = tip_rot @ v.co
    min_z = min(v.co.z for v in cart_bm.verts)
    for v in cart_bm.verts:
        v.co.z -= min_z

    # Merge tipped cart into main bm
    vmap = {}
    for v in cart_bm.verts:
        vmap[v] = bm.verts.new(v.co)
    for f in cart_bm.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = f.material_index
    cart_bm.free()

    # Add 2 spilled slatted wooden warung crates resting cleanly on ground Z=0 beside the overturned cart!
    def _add_spilled_crate(cx, cy, yaw_deg, tilt_x_deg=0.0, scale=1.0):
        cb = bmesh.new()
        w, d, h = 1.65 * scale, 1.22 * scale, 1.05 * scale
        # Solid inner crate box inset slightly + outer corner posts & horizontal slats (closed solid, 0 Z-fighting!)
        box_bounds_s(cb, -w * 0.46, w * 0.46, -d * 0.46, d * 0.46, 0.04, h * 0.88, mat_index=0)
        for px in (-w * 0.48, w * 0.48):
            for py in (-d * 0.48, d * 0.48):
                box_bounds_s(cb, px - 0.07, px + 0.07, py - 0.07, py + 0.07, 0.00, h, mat_index=2)
        for sz in (0.14, h * 0.50, h * 0.86):
            box_bounds_s(cb, -w * 0.52, w * 0.52, -d * 0.53, -d * 0.45, sz - 0.08, sz + 0.08, mat_index=2)
            box_bounds_s(cb, -w * 0.52, w * 0.52,  d * 0.45,  d * 0.53, sz - 0.08, sz + 0.08, mat_index=2)
            box_bounds_s(cb, -w * 0.53, -w * 0.45, -d * 0.44, d * 0.44, sz - 0.08, sz + 0.08, mat_index=2)
            box_bounds_s(cb,  w * 0.45,  w * 0.53, -d * 0.44, d * 0.44, sz - 0.08, sz + 0.08, mat_index=2)
        rm = Euler((math.radians(tilt_x_deg), 0.0, math.radians(yaw_deg)), "XYZ").to_matrix()
        for v in cb.verts:
            v.co = rm @ v.co
        cz_min = min(v.co.z for v in cb.verts)
        off = Vector((cx * STUD, cy * STUD, -cz_min))
        cm = {}
        for v in cb.verts:
            cm[v] = bm.verts.new(v.co + off)
        for f in cb.faces:
            nf = bm.faces.new([cm[v] for v in f.verts])
            nf.material_index = f.material_index
        cb.free()

    _add_spilled_crate(-1.6, 2.55, yaw_deg=26.0, tilt_x_deg=0.0, scale=1.05)
    _add_spilled_crate( 1.25, 2.85, yaw_deg=-38.0, tilt_x_deg=88.0, scale=0.92)

    obj = finalize_prop("gerobak_warung_roboh_1996_high", bm, mats)
    rep = kl.validate_piece(obj, max_tris=3200, require_closed=True)
    print(f"[GEROBAK ROBOH VALID] tris={rep['triangles']} nm={rep['nonManifoldEdges']} inv={rep['invertedIslands']} dims={rep['dimensionsStuds']}")

    bake_and_bind(obj, "gerobak_warung_roboh_1996_high", size=1024, samples=8)

    kl.ensure_dir(MESH_DIR)
    kl.select_only(obj)
    glb_out = os.path.join(MESH_DIR, "gerobak_warung_roboh_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_out,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_image_format="JPEG",
        export_jpeg_quality=85,
        export_materials="EXPORT",
    )

    lights = setup_preview_lighting(bpy.context.scene)
    snap_eevee("gerobak_roboh_3q.png", (7.5, -7.8, 5.6), (0.0, 0.8, 1.8), lens=32.0)
    snap_eevee("gerobak_roboh_back.png", (-7.2, 8.2, 5.2), (0.0, 0.8, 1.8), lens=32.0)
    for l in lights:
        bpy.data.objects.remove(l, do_unlink=True)

    return {
        "glb": glb_out,
        "parts": {obj.name: rep},
        "totalTriangles": rep["triangles"],
    }


def main():
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(PREV_DIR)
    report = {
        "b19_dapur_window_patch": build_b19_dapur_window_patch(),
        "b08_side_window_patch": build_b08_side_window_patch(),
        "brankas_lurah_1978_high": build_brankas_lurah_1978_high(),
        "gerobak_warung_roboh_1996_high": build_gerobak_warung_roboh_1996_high(),
    }
    out_json = os.path.join(PREV_DIR, "act2a_manifest.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"[ACT2A ASSETS DONE] -> {out_json}")


if __name__ == "__main__":
    main()
