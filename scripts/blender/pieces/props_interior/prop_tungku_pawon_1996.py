r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #8: Tungku Bata Pawon 1996 (Javanese Hearth Stove).

Built to match:
  - docs/concept/ref_prop_tungku_pawon_1996.jpg
  - Sampled palette: Brick=#805D49 / #5C4131, Mortar=#9E998E, Aluminum Panci=#939491

Separated MeshParts in build/meshes/prop_tungku_pawon_1996_high.glb (5 parts):
  1. pawon_tungku_body  — Aged clay-brick (horizontal courses, 1024px baked PBR) & soot-stained cement top
                          with 2 true arched firebox openings & recessed ash beds (1.44 x 0.72 x 0.68 m).
  2. pawon_wajan        — Traditional seasoned cast-iron wok (wajan) with twin curved ear handles (movable!).
  3. pawon_panci        — Aged dull-aluminum boiling pot (panci, #939491) with twin handles (movable!).
  4. pawon_panci_lid    — Matching pot lid w/ dark bakelite top knob (movable!).
  5. pawon_kayu_bakar   — Split dry firewood logs bundle (movable!).

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_tungku_pawon_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_tungku_pawon_1996")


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


def add_lathe_solid(bm, profile_rz, segs=18, center_xy=(0.0, 0.0), mat_idx=0):
    cx, cy = center_xy
    rings = []
    for r, z in profile_rz:
        rr = max(0.002, r)
        ring = [bm.verts.new(Vector((cx + rr * math.cos(2 * math.pi * i / segs),
                                     cy + rr * math.sin(2 * math.pi * i / segs), z))) for i in range(segs)]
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


def add_arch_spandrel(bm, cx, y0, y1, z_spring, z_top, half_w, segs=10, mat_idx=0):
    """Closed watertight brick arch spandrel filling from semicircular arch intrados up to z_top."""
    # Build solid arch ring + spandrel segments cleanly
    r_in = half_w
    pts_in = []
    pts_out = []
    for i in range(segs + 1):
        ang = math.pi * (1.0 - i / segs)  # pi -> 0 (left to right)
        xi = cx + r_in * math.cos(ang)
        zi = z_spring + r_in * math.sin(ang)
        xo = cx + half_w * math.cos(ang)
        pts_in.append((xi, zi))
        pts_out.append((xo, z_top))
    for i in range(segs):
        x0_in, z0_in = pts_in[i]
        x1_in, z1_in = pts_in[i + 1]
        x0_out, _ = pts_out[i]
        x1_out, _ = pts_out[i + 1]
        # Front & back quads extruded Y0..Y1
        vf = [
            bm.verts.new(Vector((x0_in, y0, z0_in))),
            bm.verts.new(Vector((x1_in, y0, z1_in))),
            bm.verts.new(Vector((x1_out, y0, z_top))),
            bm.verts.new(Vector((x0_out, y0, z_top))),
        ]
        vb = [
            bm.verts.new(Vector((x0_in, y1, z0_in))),
            bm.verts.new(Vector((x1_in, y1, z1_in))),
            bm.verts.new(Vector((x1_out, y1, z_top))),
            bm.verts.new(Vector((x0_out, y1, z_top))),
        ]
        faces = [
            (vf[0], vf[1], vf[2], vf[3]),
            (vb[3], vb[2], vb[1], vb[0]),
            (vf[0], vb[0], vb[1], vf[1]),
            (vf[2], vb[2], vb[3], vf[3]),
            (vf[3], vb[3], vb[0], vf[0]),
            (vf[1], vb[1], vb[2], vf[2]),
        ]
        created = [bm.faces.new(fv) for fv in faces]
        for f in created:
            f.material_index = mat_idx
        bmesh.ops.recalc_face_normals(bm, faces=created)


def cyl_m(bm, cx, cy, cz, rad, height, segs=10, axis="Y", mat_idx=0):
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=rad, radius2=rad * 0.92, depth=height)
    rot = (0.0, math.pi * 0.5, 0.0) if axis == "X" else ((math.pi * 0.5, 0.0, 0.0) if axis == "Y" else (0.0, 0.0, 0.0))
    rm = Euler(rot, "XYZ").to_matrix()
    for v in ret["verts"]:
        v.co = (rm @ v.co) + Vector((cx, cy, cz))
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = mat_idx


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
    # 0: Horizontal Clay Brick + Mortar (mapped via (X+Y, Z, 0) so ALL 4 vertical walls have horizontal brick courses!)
    m_brick = bpy.data.materials.new("pawon_brick")
    if bpy.app.version < (5, 0, 0):
        m_brick.use_nodes = True
    m_brick.diffuse_color = kl.hex_to_linear("#805D49")
    nt = m_brick.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.92

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.inputs["Scale"].default_value = 3.2
    brk.inputs["Mortar Size"].default_value = 0.032
    brk.inputs["Mortar Smooth"].default_value = 0.12
    brk.inputs["Bias"].default_value = -0.1
    brk.inputs["Brick Width"].default_value = 0.55
    brk.inputs["Row Height"].default_value = 0.22
    brk.inputs["Color1"].default_value = kl.hex_to_linear("#805D49")
    brk.inputs["Color2"].default_value = kl.hex_to_linear("#5C4131")
    brk.inputs["Mortar"].default_value = kl.hex_to_linear("#9E998E")

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.0
    noise.inputs["Detail"].default_value = 6.0
    mix_soot = nt.nodes.new("ShaderNodeMix")
    mix_soot.data_type = "RGBA"
    mix_soot.blend_type = "MULTIPLY"
    mix_soot.inputs["Factor"].default_value = 0.22
    mix_soot.inputs["B"].default_value = kl.hex_to_linear("#6A635A")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.14
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.42
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.24
    bump.inputs["Distance"].default_value = 0.005

    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], mix_soot.inputs["A"])
    nt.links.new(mix_soot.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    specs = [
        ("plaster_soot", "#9A968D", 0.94, 0.0),   # 1: Weathered cement mortar top slab
        ("ash_charcoal", "#242120", 0.96, 0.0),   # 2: Firebox dark soot & ash
        ("cast_iron",    "#2F2A27", 0.56, 0.65),  # 3: Seasoned dark cast-iron wajan
        ("pot_metal",    "#939491", 0.42, 0.82),  # 4: Dull vintage aluminum panci (#939491)
        ("firewood",     "#6E4D34", 0.90, 0.0),   # 5: Split dry firewood logs
        ("bakelite",     "#262423", 0.45, 0.0),   # 6: Dark bakelite pot lid knob
    ]
    mats = [m_brick]
    for name, hx, r, met in specs:
        m = kl.make_matte_material(f"pawon_{name}", hx, roughness=r, metallic=met)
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


def finalize_part(name, bm, mats, loc=(0.0, 0.0, 0.0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = Vector(loc)
    for m in mats:
        obj.data.materials.append(m)
    kl.select_only(obj)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40.0))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def build_tungku_pawon():
    kl.reset_scene()
    mats = make_materials()

    # 1. TUNGKU BODY (1.44m W x 0.72m D x 0.67m H; 2 ARCHED firebox openings + ash beds + cement top!)
    bm_t = bmesh.new()
    # Low hearth floor plinth (0 -> 0.06m)
    box_m(bm_t, -0.72, 0.72, -0.36, 0.36, 0.00, 0.06, bevel_m=0.006, mat_idx=0)
    # 3 Vertical brick piers (left: -0.72..-0.54, center: -0.14..0.14, right: 0.54..0.72)
    box_m(bm_t, -0.72, -0.54, -0.36, 0.36, 0.062, 0.60, bevel_m=0.005, mat_idx=0)
    box_m(bm_t, -0.14,  0.14, -0.36, 0.36, 0.062, 0.60, bevel_m=0.005, mat_idx=0)
    box_m(bm_t,  0.54,  0.72, -0.36, 0.36, 0.062, 0.60, bevel_m=0.005, mat_idx=0)
    # 2 True brick arch spandrels above left & right firebox mouths (opening span 0.40m -> half_w = 0.20m)
    add_arch_spandrel(bm_t, -0.34, -0.36, 0.14, z_spring=0.28, z_top=0.60, half_w=0.20, segs=10, mat_idx=0)
    add_arch_spandrel(bm_t,  0.34, -0.36, 0.14, z_spring=0.28, z_top=0.60, half_w=0.20, segs=10, mat_idx=0)
    # Solid brick back wall behind both fireboxes
    box_m(bm_t, -0.538, -0.142, 0.14, 0.36, 0.062, 0.60, bevel_m=0.004, mat_idx=0)
    box_m(bm_t,  0.142,  0.538, 0.14, 0.36, 0.062, 0.60, bevel_m=0.004, mat_idx=0)
    # Dark soot ash beds inside both fireboxes
    box_m(bm_t, -0.535, -0.145, -0.30, 0.135, 0.062, 0.095, bevel_m=0.004, mat_idx=2)
    box_m(bm_t,  0.145,  0.535, -0.30, 0.135, 0.062, 0.095, bevel_m=0.004, mat_idx=2)
    # Overhanging weathered cement mortar top slab (0.602 -> 0.672m)
    box_m(bm_t, -0.745, 0.745, -0.385, 0.385, 0.602, 0.672, bevel_m=0.007, mat_idx=1)
    # 2 Raised burner collar rings + dark fire holes on top surface
    for bx in (-0.34, 0.34):
        add_lathe_solid(bm_t, [(0.165, 0.672), (0.175, 0.692), (0.145, 0.698), (0.135, 0.675)], segs=18, center_xy=(bx, -0.02), mat_idx=1)
        add_lathe_solid(bm_t, [(0.132, 0.674), (0.132, 0.682)], segs=16, center_xy=(bx, -0.02), mat_idx=2)

    # 2. MOVABLE CAST-IRON WOK (pawon_wajan — curved ear handles, origin at bottom center!)
    bm_w = bmesh.new()
    add_lathe_solid(bm_w, [
        (0.08, 0.000), (0.16, 0.032), (0.215, 0.092), (0.232, 0.128),
        (0.222, 0.130), (0.202, 0.092), (0.150, 0.038), (0.075, 0.010)
    ], segs=20, mat_idx=3)
    for sx in (-1.0, 1.0):
        add_swept_tube(bm_w, [
            (Vector((sx * 0.215, -0.032, 0.112)), 0.007),
            (Vector((sx * 0.258, -0.020, 0.135)), 0.007),
            (Vector((sx * 0.258,  0.020, 0.135)), 0.007),
            (Vector((sx * 0.215,  0.032, 0.112)), 0.007),
        ], segs=8, mat_idx=3)

    # 3. MOVABLE DULL-ALUMINUM COOKING POT (pawon_panci — origin at bottom center!)
    bm_p = bmesh.new()
    add_lathe_solid(bm_p, [
        (0.138, 0.000), (0.148, 0.020), (0.150, 0.165), (0.158, 0.172),
        (0.142, 0.172), (0.140, 0.018)
    ], segs=20, mat_idx=4)
    for sx in (-1.0, 1.0):
        add_swept_tube(bm_p, [
            (Vector((sx * 0.145, -0.028, 0.120)), 0.0065),
            (Vector((sx * 0.180, -0.020, 0.145)), 0.0065),
            (Vector((sx * 0.180,  0.020, 0.145)), 0.0065),
            (Vector((sx * 0.145,  0.028, 0.120)), 0.0065),
        ], segs=8, mat_idx=4)

    # 4. MOVABLE POT LID (pawon_panci_lid — domed aluminum + dark bakelite top knob)
    bm_l = bmesh.new()
    add_lathe_solid(bm_l, [(0.160, 0.000), (0.145, 0.026), (0.028, 0.036)], segs=20, mat_idx=4)
    add_lathe_solid(bm_l, [(0.018, 0.035), (0.026, 0.055), (0.014, 0.062)], segs=14, mat_idx=6)

    # 5. MOVABLE FIREWOOD LOGS BUNDLE (pawon_kayu_bakar — 5 split dry logs)
    bm_f = bmesh.new()
    for (lx, lz) in [(-0.075, 0.034), (0.0, 0.034), (0.075, 0.034), (-0.038, 0.092), (0.038, 0.092)]:
        cyl_m(bm_f, lx, 0.0, lz, 0.032, 0.42, segs=8, axis="Y", mat_idx=5)

    obj_t = finalize_part("pawon_tungku_body", bm_t, mats, (0.0, 0.0, 0.0))
    # Bake 1024px PBR onto pawon_tungku_body so horizontal brick courses & mortar export cleanly to Roblox!
    bake_body_pbr(obj_t, "prop_tungku_pawon_body", res=1024, samples=16)

    obj_w = finalize_part("pawon_wajan", bm_w, mats, (-0.34, -0.02, 0.688))
    obj_p = finalize_part("pawon_panci", bm_p, mats, (0.34, -0.02, 0.695))
    obj_l = finalize_part("pawon_panci_lid", bm_l, mats, (0.34, -0.02, 0.867))
    obj_f = finalize_part("pawon_kayu_bakar", bm_f, mats, (-0.34, -0.18, 0.096))
    parts = [obj_t, obj_w, obj_p, obj_l, obj_f]

    print("\n=== PROP TUNGKU PAWON 1996 VALIDATION ===")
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
        print(f"  [PASS] {o.name:20s} | tris={tr:4d} | non_man={nm} | inv_isl={inv} | uv={len(o.data.uv_layers)>0}")
        assert nm == 0 and inv == 0
    print(f"TOTAL PAWON TRIS across 5 parts: {tot}")

    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(PREV_DIR)
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_t
    glb_path = os.path.join(MESH_DIR, "prop_tungku_pawon_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path, export_format="GLB", use_selection=True,
        export_apply=False, export_materials="EXPORT",
    )
    print(f"Exported Roblox-ready GLB -> {glb_path}")

    # Render verification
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
    for name, loc, energy in [("Key", (-2.2, -2.4, 2.8), 125.0), ("Fill", (2.4, -1.5, 1.8), 55.0)]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 2.0
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.44)) - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)

    cam_d = bpy.data.cameras.new("VerifyCam")
    cam = bpy.data.objects.new("VerifyCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = Vector((1.55, -2.05, 1.25))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((0.0, 0.0, 0.44)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 50.0
    out_p = os.path.join(PREV_DIR, "01_hero_34.png")
    scene.render.filepath = out_p
    bpy.ops.render.render(write_still=True)
    print(f"Rendered Pawon preview -> {out_p}")


if __name__ == "__main__":
    build_tungku_pawon()
