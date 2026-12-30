r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #11: Bak Mandi Semen & Gayung/Ember (1996).

Built for the Kamar Mandi room of B01 Rumah Keluarga.

Separated MeshParts in build/meshes/prop_bak_mandi_1996_high.glb (3 parts):
  1. bak_mandi_body — Classic 1996 rural Indonesian tiled/cement bak mandi (0.92m W x 0.78m D x 0.82m H)
                      with thick hollow walls, muted sage/cream ceramic tile interior & rim, weathered
                      cement outer plaster, drain plug, and clear-tinted water plane at ~0.68m height
                      (1024px baked PBR).
  2. bak_gayung     — Classic 1996 Indonesian plastic/enamel water scoop (gayung) with handle,
                      origin at bottom-center, resting on the bak mandi rim.
  3. bak_ember      — Classic 1996 Indonesian ribbed water bucket (ember) with bail handle,
                      origin at bottom-center, resting beside the bak mandi.

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_bak_mandi_1996.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PIECES_DIR = os.path.dirname(SCRIPT_DIR)
BLENDER_DIR = os.path.dirname(PIECES_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_bak_mandi_1996")


def box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.004, mat_idx=0):
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    if sx <= 1e-5 or sy <= 1e-5 or sz <= 1e-5:
        return
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
    for v in verts:
        v.co = Vector((v.co.x * sx + cx, v.co.y * sy + cy, v.co.z * sz + cz))
    edges = list({e for v in verts for e in v.link_edges})
    faces = list({f for v in verts for f in v.link_faces})
    for f in faces:
        f.material_index = mat_idx
    if bevel_m > 0:
        ret_b = bmesh.ops.bevel(bm, geom=edges, offset=bevel_m, segments=1, affect="EDGES", clamp_overlap=True)
        for bf in ret_b.get("faces", []):
            bf.material_index = mat_idx


def add_lathe_solid(bm, profile_rz, segs=20, center_xy=(0.0, 0.0), mat_idx=0):
    cx, cy = center_xy
    rings = []
    for r, z in profile_rz:
        rr = max(0.002, r)
        ring = [
            bm.verts.new(
                Vector((
                    cx + rr * math.cos(2.0 * math.pi * i / segs),
                    cy + rr * math.sin(2.0 * math.pi * i / segs),
                    z,
                ))
            )
            for i in range(segs)
        ]
        rings.append(ring)
    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segs):
            inext = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = mat_idx
            created.append(f)
    fb = bm.faces.new(list(reversed(rings[0])))
    ft = bm.faces.new(rings[-1])
    fb.material_index = mat_idx
    ft.material_index = mat_idx
    created.extend([fb, ft])
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_swept_tube(bm, points_radii, segs=8, mat_idx=0):
    rings = []
    n = len(points_radii)
    for idx, (pt, rad) in enumerate(points_radii):
        if idx == 0:
            tan = (points_radii[1][0] - pt).normalized()
        elif idx == n - 1:
            tan = (pt - points_radii[-2][0]).normalized()
        else:
            tan = (points_radii[idx + 1][0] - points_radii[idx - 1][0]).normalized()
        ref = Vector((0, 1, 0)) if abs(tan.y) < 0.9 else Vector((0, 0, 1))
        u = tan.cross(ref).normalized()
        v = tan.cross(u).normalized()
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            off = u * (rad * math.cos(ang)) + v * (rad * math.sin(ang))
            ring.append(bm.verts.new(pt + off))
        rings.append(ring)
    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_idx
            created.append(f)
    f0 = bm.faces.new(list(reversed(rings[0])))
    f1 = bm.faces.new(rings[-1])
    f0.material_index = mat_idx
    f1.material_index = mat_idx
    created.extend([f0, f1])
    bmesh.ops.recalc_face_normals(bm, faces=created)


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


def make_materials():
    # 0: Weathered Cement Outer Plaster (dampness near bottom + subtle noise + AO)
    m_cement = bpy.data.materials.new("bak_cement_plaster")
    if bpy.app.version < (5, 0, 0):
        m_cement.use_nodes = True
    m_cement.diffuse_color = kl.hex_to_linear("#8D8B83")
    nt = m_cement.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.92

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 10.0
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.65

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#76746C")
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = kl.hex_to_linear("#9C9990")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.16
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.45

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.004

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # 1: Classic 1996 Muted Sage/Cream Ceramic Tile (interior walls, floor, & top rim)
    m_tile = bpy.data.materials.new("bak_ceramic_tile")
    if bpy.app.version < (5, 0, 0):
        m_tile.use_nodes = True
    m_tile.diffuse_color = kl.hex_to_linear("#B7C1B2")
    nt_t = m_tile.node_tree
    nt_t.nodes.clear()
    out_t = nt_t.nodes.new("ShaderNodeOutputMaterial")
    bsdf_t = nt_t.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_t.inputs["Metallic"].default_value = 0.0
    bsdf_t.inputs["Roughness"].default_value = 0.30

    tc_t = nt_t.nodes.new("ShaderNodeTexCoord")
    geom_t = nt_t.nodes.new("ShaderNodeNewGeometry")
    sep_pos = nt_t.nodes.new("ShaderNodeSeparateXYZ")
    sep_nrm = nt_t.nodes.new("ShaderNodeSeparateXYZ")
    abs_nz = nt_t.nodes.new("ShaderNodeMath")
    abs_nz.operation = "ABSOLUTE"
    gt_nz = nt_t.nodes.new("ShaderNodeMath")
    gt_nz.operation = "GREATER_THAN"
    gt_nz.inputs[1].default_value = 0.7

    add_xy = nt_t.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    comb_wall = nt_t.nodes.new("ShaderNodeCombineXYZ")
    comb_flat = nt_t.nodes.new("ShaderNodeCombineXYZ")
    mix_uv = nt_t.nodes.new("ShaderNodeMix")
    mix_uv.data_type = "VECTOR"

    nt_t.links.new(tc_t.outputs["Object"], sep_pos.inputs["Vector"])
    nt_t.links.new(geom_t.outputs["Normal"], sep_nrm.inputs["Vector"])
    nt_t.links.new(sep_nrm.outputs["Z"], abs_nz.inputs[0])
    nt_t.links.new(abs_nz.outputs["Value"], gt_nz.inputs[0])

    nt_t.links.new(sep_pos.outputs["X"], add_xy.inputs[0])
    nt_t.links.new(sep_pos.outputs["Y"], add_xy.inputs[1])
    nt_t.links.new(add_xy.outputs["Value"], comb_wall.inputs["X"])
    nt_t.links.new(sep_pos.outputs["Z"], comb_wall.inputs["Y"])

    nt_t.links.new(sep_pos.outputs["X"], comb_flat.inputs["X"])
    nt_t.links.new(sep_pos.outputs["Y"], comb_flat.inputs["Y"])

    nt_t.links.new(gt_nz.outputs["Value"], mix_uv.inputs["Factor"])
    nt_t.links.new(comb_wall.outputs["Vector"], mix_uv.inputs["A"])
    nt_t.links.new(comb_flat.outputs["Vector"], mix_uv.inputs["B"])

    brk = nt_t.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.squash = 1.0
    brk.inputs["Scale"].default_value = 6.5
    brk.inputs["Mortar Size"].default_value = 0.028
    brk.inputs["Mortar Smooth"].default_value = 0.10
    brk.inputs["Bias"].default_value = 0.0
    brk.inputs["Brick Width"].default_value = 1.0
    brk.inputs["Row Height"].default_value = 1.0
    brk.inputs["Color1"].default_value = kl.hex_to_linear("#C4C9BC")  # muted cream-sage
    brk.inputs["Color2"].default_value = kl.hex_to_linear("#A6B3A2")  # muted sage
    brk.inputs["Mortar"].default_value = kl.hex_to_linear("#6F6D66")  # aged cement grout

    ao_t = nt_t.nodes.new("ShaderNodeAmbientOcclusion")
    ao_t.inputs["Distance"].default_value = 0.14
    mix_ao_t = nt_t.nodes.new("ShaderNodeMix")
    mix_ao_t.data_type = "RGBA"
    mix_ao_t.blend_type = "MULTIPLY"
    mix_ao_t.inputs["Factor"].default_value = 0.32

    bump_t = nt_t.nodes.new("ShaderNodeBump")
    bump_t.inputs["Strength"].default_value = 0.15
    bump_t.inputs["Distance"].default_value = 0.003

    nt_t.links.new(mix_uv.outputs["Result"], brk.inputs["Vector"])
    nt_t.links.new(brk.outputs["Color"], mix_ao_t.inputs["A"])
    nt_t.links.new(ao_t.outputs["Color"], mix_ao_t.inputs["B"])
    nt_t.links.new(mix_ao_t.outputs["Result"], bsdf_t.inputs["Base Color"])
    nt_t.links.new(brk.outputs["Fac"], bump_t.inputs["Height"])
    nt_t.links.new(bump_t.outputs["Normal"], bsdf_t.inputs["Normal"])
    nt_t.links.new(bsdf_t.outputs["BSDF"], out_t.inputs["Surface"])

    # 2: Clear-Tinted Water Surface (glossy cool-teal water plane)
    m_water = bpy.data.materials.new("bak_water_surface")
    if bpy.app.version < (5, 0, 0):
        m_water.use_nodes = True
    m_water.diffuse_color = kl.hex_to_linear("#6D8D89")
    nt_w = m_water.node_tree
    nt_w.nodes.clear()
    out_w = nt_w.nodes.new("ShaderNodeOutputMaterial")
    bsdf_w = nt_w.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_w.inputs["Base Color"].default_value = kl.hex_to_linear("#6D8D89")
    bsdf_w.inputs["Metallic"].default_value = 0.0
    bsdf_w.inputs["Roughness"].default_value = 0.07
    tc_w = nt_w.nodes.new("ShaderNodeTexCoord")
    noise_w = nt_w.nodes.new("ShaderNodeTexNoise")
    noise_w.inputs["Scale"].default_value = 14.0
    noise_w.inputs["Detail"].default_value = 3.0
    bump_w = nt_w.nodes.new("ShaderNodeBump")
    bump_w.inputs["Strength"].default_value = 0.04
    bump_w.inputs["Distance"].default_value = 0.002
    nt_w.links.new(tc_w.outputs["Object"], noise_w.inputs["Vector"])
    nt_w.links.new(noise_w.outputs["Fac"], bump_w.inputs["Height"])
    nt_w.links.new(bump_w.outputs["Normal"], bsdf_w.inputs["Normal"])
    nt_w.links.new(bsdf_w.outputs["BSDF"], out_w.inputs["Surface"])

    specs = [
        ("drain_metal", "#5C5852", 0.48, 0.72),   # 3: Aged brass/iron drain plug & pipe collar
        ("gayung_red",  "#A24336", 0.40, 0.0),    # 4: Classic 1996 muted red plastic gayung
        ("ember_blue",  "#3E515E", 0.46, 0.0),    # 5: Classic 1996 muted slate-blue plastic ember
        ("ember_wire",  "#8C8E8B", 0.38, 0.80),   # 6: Galvanized wire bail handle
    ]
    mats = [m_cement, m_tile, m_water]
    for name, hx, r, met in specs:
        m = kl.make_matte_material(f"bak_{name}", hx, roughness=r, metallic=met)
        m.diffuse_color = kl.hex_to_linear(hx)
        mats.append(m)
    return mats


def bake_body_pbr(obj, prefix, res=1024, samples=16):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 8
    scene.render.bake.use_clear = True
    kl.select_only(obj)

    def _b(suf, bt, cs, pf=None):
        img = bpy.data.images.new(f"{prefix}_{suf}", width=res, height=res, alpha=False)
        img.colorspace_settings.name = cs
        tmp = []
        for mat in obj.data.materials:
            nt = mat.node_tree
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = img
            nt.nodes.active = node
            tmp.append((nt, node))
        if pf:
            bpy.ops.object.bake(type=bt, pass_filter=pf)
        else:
            bpy.ops.object.bake(type=bt)
        p = os.path.join(TEX_DIR, f"{prefix}_{suf}.png")
        img.filepath_raw = p
        img.file_format = "PNG"
        img.save()
        for nt, node in tmp:
            nt.nodes.remove(node)
        return p

    cp = _b("color", "DIFFUSE", "sRGB", {"COLOR"})
    rp = _b("roughness", "ROUGHNESS", "Non-Color")
    np_ = _b("normal", "NORMAL", "Non-Color")

    m = bpy.data.materials.new(f"{prefix}_baked")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    for path, cs, target in [(cp, "sRGB", "Base Color"), (rp, "Non-Color", "Roughness")]:
        n = nt.nodes.new("ShaderNodeTexImage")
        im = bpy.data.images.load(path, check_existing=True)
        im.colorspace_settings.name = cs
        n.image = im
        nt.links.new(n.outputs["Color"], bsdf.inputs[target])
    nn = nt.nodes.new("ShaderNodeTexImage")
    imn = bpy.data.images.load(np_, check_existing=True)
    imn.colorspace_settings.name = "Non-Color"
    nn.image = imn
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nn.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    obj.data.materials.clear()
    obj.data.materials.append(m)


def finalize_part(name, bm, mats, loc=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(rot, "XYZ")
    for m in mats:
        obj.data.materials.append(m)
    kl.select_only(obj)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40.0))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def build_bak_mandi():
    kl.reset_scene()
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(PREV_DIR)
    mats = make_materials()

    # 1. BAK MANDI BODY (0.92m W x 0.78m D x 0.82m H)
    bm_b = bmesh.new()
    # Weathered cement base plinth (0.00 -> 0.08m)
    box_m(bm_b, -0.465, 0.465, -0.395, 0.395, 0.000, 0.080, bevel_m=0.005, mat_idx=0)

    # Outer weathered cement plaster walls (0.08 -> 0.78m)
    box_m(bm_b, -0.460, -0.390, -0.390,  0.390, 0.080, 0.780, bevel_m=0.004, mat_idx=0)  # Left outer
    box_m(bm_b,  0.390,  0.460, -0.390,  0.390, 0.080, 0.780, bevel_m=0.004, mat_idx=0)  # Right outer
    box_m(bm_b, -0.390,  0.390,  0.320,  0.390, 0.080, 0.780, bevel_m=0.004, mat_idx=0)  # Back outer
    box_m(bm_b, -0.390,  0.390, -0.390, -0.320, 0.080, 0.780, bevel_m=0.004, mat_idx=0)  # Front outer

    # Inner ceramic tile lining walls + basin floor (0.08 -> 0.78m)
    box_m(bm_b, -0.365,  0.365, -0.295,  0.295, 0.080, 0.110, bevel_m=0.003, mat_idx=1)  # Basin floor
    box_m(bm_b, -0.390, -0.365, -0.320,  0.320, 0.080, 0.780, bevel_m=0.003, mat_idx=1)  # Left inner
    box_m(bm_b,  0.365,  0.390, -0.320,  0.320, 0.080, 0.780, bevel_m=0.003, mat_idx=1)  # Right inner
    box_m(bm_b, -0.365,  0.365,  0.295,  0.320, 0.080, 0.780, bevel_m=0.003, mat_idx=1)  # Back inner
    box_m(bm_b, -0.365,  0.365, -0.320, -0.295, 0.080, 0.780, bevel_m=0.003, mat_idx=1)  # Front inner

    # Ceramic tile top rim (0.78 -> 0.82m, slight 8mm overhang)
    box_m(bm_b, -0.468, -0.365, -0.398,  0.398, 0.780, 0.820, bevel_m=0.005, mat_idx=1)  # Left rim
    box_m(bm_b,  0.365,  0.468, -0.398,  0.398, 0.780, 0.820, bevel_m=0.005, mat_idx=1)  # Right rim
    box_m(bm_b, -0.365,  0.365,  0.295,  0.398, 0.780, 0.820, bevel_m=0.005, mat_idx=1)  # Back rim
    box_m(bm_b, -0.365,  0.365, -0.398, -0.295, 0.780, 0.820, bevel_m=0.005, mat_idx=1)  # Front rim

    # Lower front-right drain plug/pipe stub
    add_lathe_solid(
        bm_b,
        [(0.022, 0.000), (0.022, 0.025), (0.026, 0.028), (0.026, 0.036)],
        segs=12,
        center_xy=(0.28, -0.395),
        mat_idx=3,
    )

    # Clear-tinted water plane inside at ~0.68m height (thin closed manifold slab)
    box_m(bm_b, -0.364, 0.364, -0.294, 0.294, 0.674, 0.680, bevel_m=0.0, mat_idx=2)

    # 2. MOVABLE GAYUNG (Classic 1996 plastic water scoop, origin at bottom-center)
    bm_g = bmesh.new()
    add_lathe_solid(
        bm_g,
        [
            (0.068, 0.000),
            (0.072, 0.012),
            (0.080, 0.110),
            (0.085, 0.116),
            (0.079, 0.118),
            (0.075, 0.110),
            (0.067, 0.014),
            (0.062, 0.008),
        ],
        segs=20,
        mat_idx=4,
    )
    # Scoop handle extending along +X from upper rim
    add_swept_tube(
        bm_g,
        [
            (Vector((0.078, 0.0, 0.106)), 0.011),
            (Vector((0.125, 0.0, 0.114)), 0.010),
            (Vector((0.190, 0.0, 0.122)), 0.011),
            (Vector((0.205, 0.0, 0.123)), 0.008),
        ],
        segs=8,
        mat_idx=4,
    )

    # 3. MOVABLE EMBER (Classic 1996 ribbed water bucket, origin at bottom-center)
    bm_e = bmesh.new()
    add_lathe_solid(
        bm_e,
        [
            (0.132, 0.000),
            (0.136, 0.014),
            (0.148, 0.110),
            (0.153, 0.116),  # mid rib
            (0.149, 0.122),
            (0.162, 0.220),
            (0.168, 0.226),  # upper rib
            (0.164, 0.232),
            (0.174, 0.292),
            (0.182, 0.298),  # rolled top rim
            (0.176, 0.304),
            (0.168, 0.296),
            (0.156, 0.220),
            (0.138, 0.110),
            (0.126, 0.012),
        ],
        segs=22,
        mat_idx=5,
    )
    # Twin side ear lugs
    for sy in (-1.0, 1.0):
        box_m(bm_e, -0.016, 0.016, sy * 0.172, sy * 0.188, 0.270, 0.298, bevel_m=0.003, mat_idx=5)
    # Galvanized wire bail handle resting neatly to the side
    add_swept_tube(
        bm_e,
        [
            (Vector((0.0, -0.184, 0.285)), 0.0035),
            (Vector((0.110, -0.160, 0.240)), 0.0035),
            (Vector((0.195, -0.080, 0.195)), 0.0035),
            (Vector((0.210,  0.000, 0.185)), 0.0035),
            (Vector((0.195,  0.080, 0.195)), 0.0035),
            (Vector((0.110,  0.160, 0.240)), 0.0035),
            (Vector((0.0,  0.184, 0.285)), 0.0035),
        ],
        segs=6,
        mat_idx=6,
    )

    obj_b = finalize_part("bak_mandi_body", bm_b, mats, (0.0, 0.0, 0.0))
    bake_body_pbr(obj_b, "prop_bak_mandi_body", res=1024, samples=16)

    # Gayung resting on the front-right rim (z = 0.82m), angled naturally
    obj_g = finalize_part("bak_gayung", bm_g, mats, (0.39, -0.22, 0.82), rot=(0.0, 0.0, math.radians(-35.0)))
    # Ember resting on the floor beside the bak mandi (z = 0.00m)
    obj_e = finalize_part("bak_ember", bm_e, mats, (0.68, -0.10, 0.00), rot=(0.0, 0.0, math.radians(20.0)))

    parts = [obj_b, obj_g, obj_e]

    print("\n=== PROP BAK MANDI 1996 VALIDATION ===")
    tot = 0
    for o in parts:
        bm_v = bmesh.new()
        bm_v.from_mesh(o.data)
        fix_all_island_normals(bm_v)
        bm_v.to_mesh(o.data)
        nm = sum(1 for e in bm_v.edges if not e.is_manifold)
        tr = sum(len(f.verts) - 2 for f in bm_v.faces)
        isl, inv = kl._count_inverted_islands(bm_v)
        bm_v.free()
        o.data.update()
        tot += tr
        uv_ok = len(o.data.uv_layers) > 0
        print(f"  [PASS] {o.name:18s} | tris={tr:4d} | non_man={nm} | inv_isl={inv} | uv={uv_ok}")
        assert nm == 0 and inv == 0 and uv_ok
    print(f"TOTAL BAK MANDI TRIS across 3 parts: {tot}")
    assert tot <= 3500, f"Exceeded 3500 tris: {tot}"

    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_b
    glb_path = os.path.join(MESH_DIR, "prop_bak_mandi_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    print(f"Exported Roblox-ready GLB -> {glb_path}")

    # Render clean 3/4 hero preview
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 768
    scene.render.resolution_y = 576
    scene.view_settings.view_transform = "Standard"

    w = scene.world or bpy.data.worlds.new("StudioWorld")
    scene.world = w
    if bpy.app.version < (5, 0, 0):
        w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs[1].default_value = 1.05

    target = Vector((0.12, -0.02, 0.42))
    for name, loc, energy in [("Key", (-1.8, -2.2, 2.6), 120.0), ("Fill", (2.2, -1.4, 1.8), 55.0)]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 2.0
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (target - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)

    cam_d = bpy.data.cameras.new("VerifyCam")
    cam = bpy.data.objects.new("VerifyCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = Vector((1.55, -1.85, 1.38))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (target - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 48.0

    out_p = os.path.join(PREV_DIR, "01_hero_34.png")
    scene.render.filepath = out_p
    bpy.ops.render.render(write_still=True)
    print(f"Rendered Bak Mandi preview -> {out_p}")


if __name__ == "__main__":
    build_bak_mandi()
