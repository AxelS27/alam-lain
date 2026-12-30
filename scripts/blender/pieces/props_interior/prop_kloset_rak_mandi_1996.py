r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #15: Kloset Jongkok & Rak Sabun Kamar Mandi (1996).

Built for the Kamar Mandi room of B01 Rumah Keluarga.

Separated MeshParts in build/meshes/prop_kloset_rak_mandi_1996_high.glb (2 parts):
  1. mandi_kloset_jongkok — Classic 1996 Indonesian ceramic squat toilet mounted on a weathered
                            tiled concrete step plinth (~0.62m W x 0.54m D x 0.16m H, origin at
                            bottom-center), with off-white ceramic pan (#DFDCD2), raised ribbed
                            footrest pads on left & right, curved front splash lip, and recessed
                            dark drain hole.
  2. mandi_rak_sabun      — Small 1996 wooden/plastic bathroom wall caddy (~0.34m W x 0.14m D x
                            0.18m H, origin at back-center for wall mounting) holding a vintage
                            bar soap in tray + classic shampoo bottle.

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_kloset_rak_mandi_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_kloset_rak_mandi_1996")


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


def add_lathe_solid(bm, profile_rz, segs=18, center_xy=(0.0, 0.0), scale_xy=(1.0, 1.0), mat_idx=0):
    cx, cy = center_xy
    sx, sy = scale_xy
    rings = []
    for r, z in profile_rz:
        rr = max(0.002, r)
        ring = [
            bm.verts.new(
                Vector((
                    cx + rr * sx * math.cos(2.0 * math.pi * i / segs),
                    cy + rr * sy * math.sin(2.0 * math.pi * i / segs),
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


def add_curved_splash_lip(bm, x_half=0.118, y_front=-0.215, y_back=-0.145, z_base=0.110, z_peak=0.160, segs=8, mat_idx=2):
    """Closed manifold arched front splash hood at -Y."""
    rings = []
    for i in range(segs + 1):
        t = -1.0 + 2.0 * (i / segs)  # -1 .. +1 across X
        x = t * x_half
        arch = math.cos(t * math.pi * 0.5)
        z_top = z_base + 0.012 + (z_peak - z_base - 0.012) * (arch ** 0.75)
        y_f = y_front + 0.014 * (1.0 - arch)
        y_b = y_back + 0.010 * (1.0 - arch)
        v0 = bm.verts.new(Vector((x, y_f, z_base)))
        v1 = bm.verts.new(Vector((x, y_b, z_base)))
        v2 = bm.verts.new(Vector((x, y_b + 0.008, z_top)))
        v3 = bm.verts.new(Vector((x, y_f + 0.008, z_top)))
        rings.append((v0, v1, v2, v3))

    created = []
    for i in range(segs):
        a0, a1, a2, a3 = rings[i]
        b0, b1, b2, b3 = rings[i + 1]
        created.append(bm.faces.new((a0, b0, b1, a1)))
        created.append(bm.faces.new((a1, b1, b2, a2)))
        created.append(bm.faces.new((a2, b2, b3, a3)))
        created.append(bm.faces.new((a3, b3, b0, a0)))
    created.append(bm.faces.new((rings[0][0], rings[0][1], rings[0][2], rings[0][3])))
    created.append(bm.faces.new((rings[-1][3], rings[-1][2], rings[-1][1], rings[-1][0])))
    for f in created:
        f.material_index = mat_idx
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
    # 0: Weathered Cement Step Plinth
    m_cement = bpy.data.materials.new("kloset_cement_plinth")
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
    noise.inputs["Scale"].default_value = 11.0
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.65

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#75736B")
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = kl.hex_to_linear("#9B988F")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.14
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

    # 1: Classic 1996 Muted Sage/Cream Ceramic Tile (plinth top deck)
    m_tile = bpy.data.materials.new("kloset_plinth_tile")
    if bpy.app.version < (5, 0, 0):
        m_tile.use_nodes = True
    m_tile.diffuse_color = kl.hex_to_linear("#B7C1B2")
    nt_t = m_tile.node_tree
    nt_t.nodes.clear()
    out_t = nt_t.nodes.new("ShaderNodeOutputMaterial")
    bsdf_t = nt_t.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_t.inputs["Metallic"].default_value = 0.0
    bsdf_t.inputs["Roughness"].default_value = 0.34

    tc_t = nt_t.nodes.new("ShaderNodeTexCoord")
    brk = nt_t.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.squash = 1.0
    brk.inputs["Scale"].default_value = 7.5
    brk.inputs["Mortar Size"].default_value = 0.030
    brk.inputs["Mortar Smooth"].default_value = 0.12
    brk.inputs["Brick Width"].default_value = 1.0
    brk.inputs["Row Height"].default_value = 1.0
    brk.inputs["Color1"].default_value = kl.hex_to_linear("#C4C9BC")
    brk.inputs["Color2"].default_value = kl.hex_to_linear("#A6B3A2")
    brk.inputs["Mortar"].default_value = kl.hex_to_linear("#6F6D66")

    ao_t = nt_t.nodes.new("ShaderNodeAmbientOcclusion")
    ao_t.inputs["Distance"].default_value = 0.12
    mix_ao_t = nt_t.nodes.new("ShaderNodeMix")
    mix_ao_t.data_type = "RGBA"
    mix_ao_t.blend_type = "MULTIPLY"
    mix_ao_t.inputs["Factor"].default_value = 0.35

    bump_t = nt_t.nodes.new("ShaderNodeBump")
    bump_t.inputs["Strength"].default_value = 0.14
    bump_t.inputs["Distance"].default_value = 0.003

    nt_t.links.new(tc_t.outputs["Object"], brk.inputs["Vector"])
    nt_t.links.new(brk.outputs["Color"], mix_ao_t.inputs["A"])
    nt_t.links.new(ao_t.outputs["Color"], mix_ao_t.inputs["B"])
    nt_t.links.new(mix_ao_t.outputs["Result"], bsdf_t.inputs["Base Color"])
    nt_t.links.new(brk.outputs["Fac"], bump_t.inputs["Height"])
    nt_t.links.new(bump_t.outputs["Normal"], bsdf_t.inputs["Normal"])
    nt_t.links.new(bsdf_t.outputs["BSDF"], out_t.inputs["Surface"])

    # 2: Off-White Ceramic Squat Pan (#DFDCD2) with subtle AO & gloss
    m_cer = bpy.data.materials.new("kloset_ceramic_pan")
    if bpy.app.version < (5, 0, 0):
        m_cer.use_nodes = True
    m_cer.diffuse_color = kl.hex_to_linear("#DFDCD2")
    nt_c = m_cer.node_tree
    nt_c.nodes.clear()
    out_c = nt_c.nodes.new("ShaderNodeOutputMaterial")
    bsdf_c = nt_c.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_c.inputs["Metallic"].default_value = 0.0
    bsdf_c.inputs["Roughness"].default_value = 0.24

    tc_c = nt_c.nodes.new("ShaderNodeTexCoord")
    noise_c = nt_c.nodes.new("ShaderNodeTexNoise")
    noise_c.inputs["Scale"].default_value = 9.0
    noise_c.inputs["Detail"].default_value = 4.0
    ramp_c = nt_c.nodes.new("ShaderNodeValToRGB")
    ramp_c.color_ramp.elements[0].position = 0.25
    ramp_c.color_ramp.elements[0].color = kl.hex_to_linear("#D2CFC4")
    ramp_c.color_ramp.elements[1].position = 0.75
    ramp_c.color_ramp.elements[1].color = kl.hex_to_linear("#E4E1D8")

    ao_c = nt_c.nodes.new("ShaderNodeAmbientOcclusion")
    ao_c.inputs["Distance"].default_value = 0.12
    mix_ao_c = nt_c.nodes.new("ShaderNodeMix")
    mix_ao_c.data_type = "RGBA"
    mix_ao_c.blend_type = "MULTIPLY"
    mix_ao_c.inputs["Factor"].default_value = 0.38

    nt_c.links.new(tc_c.outputs["Object"], noise_c.inputs["Vector"])
    nt_c.links.new(noise_c.outputs["Fac"], ramp_c.inputs["Fac"])
    nt_c.links.new(ramp_c.outputs["Color"], mix_ao_c.inputs["A"])
    nt_c.links.new(ao_c.outputs["Color"], mix_ao_c.inputs["B"])
    nt_c.links.new(mix_ao_c.outputs["Result"], bsdf_c.inputs["Base Color"])
    nt_c.links.new(bsdf_c.outputs["BSDF"], out_c.inputs["Surface"])

    specs = [
        ("drain_dark",   "#1C1B19", 0.55, 0.0),   # 3: Dark recessed drain hole
        ("caddy_wood",   "#8A6A4B", 0.62, 0.0),   # 4: Weathered teak/varnished wood wall caddy
        ("screw_metal",  "#7A7872", 0.42, 0.78),  # 5: Aged steel/brass mounting screws
        ("soap_tray",    "#C7C9BD", 0.42, 0.0),   # 6: Muted cream-sage plastic soap tray
        ("vintage_soap", "#D69E8E", 0.58, 0.0),   # 7: Vintage coral-cream bar soap
        ("shampoo_teal", "#3B6A64", 0.34, 0.0),   # 8: Classic 1996 teal-green shampoo bottle
    ]
    mats = [m_cement, m_tile, m_cer]
    for name, hx, r, met in specs:
        m = kl.make_matte_material(f"kloset_{name}", hx, roughness=r, metallic=met)
        m.diffuse_color = kl.hex_to_linear(hx)
        mats.append(m)
    return mats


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
    return obj


def bake_shared_pbr(parts, res=1024, samples=16):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 8

    def _bake(suffix, btype, cs, pfilter=None):
        img_name = f"prop_kloset_rak_mandi_1996_{suffix}"
        img = bpy.data.images.new(img_name, width=res, height=res, alpha=False)
        img.colorspace_settings.name = cs
        tmp = []
        for mat in {m for o in parts for m in o.data.materials if m}:
            nt = mat.node_tree
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = img
            nt.nodes.active = node
            tmp.append((nt, node))
        for idx, o in enumerate(parts):
            scene.render.bake.use_clear = (idx == 0)
            kl.select_only(o)
            if pfilter:
                bpy.ops.object.bake(type=btype, pass_filter=pfilter)
            else:
                bpy.ops.object.bake(type=btype)
        out_p = os.path.join(TEX_DIR, f"{img_name}.png")
        img.filepath_raw = out_p
        img.file_format = "PNG"
        img.save()
        for nt, node in tmp:
            nt.nodes.remove(node)
        print(f"Baked shared {suffix} ({res}px) -> {out_p}")
        return out_p

    return (
        _bake("color", "DIFFUSE", "sRGB", pfilter={"COLOR"}),
        _bake("roughness", "ROUGHNESS", "Non-Color"),
        _bake("normal", "NORMAL", "Non-Color"),
    )


def build_baked_material(col_p, rough_p, norm_p):
    m = bpy.data.materials.new("prop_kloset_rak_mandi_1996_baked")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0

    def add_img(path, cs):
        n = nt.nodes.new("ShaderNodeTexImage")
        im = bpy.data.images.load(path, check_existing=True)
        im.colorspace_settings.name = cs
        n.image = im
        return n

    c_n = add_img(col_p, "sRGB")
    r_n = add_img(rough_p, "Non-Color")
    n_n = add_img(norm_p, "Non-Color")
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(c_n.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(r_n.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(n_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def build_kloset_rak_mandi():
    kl.reset_scene()
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(PREV_DIR)
    mats = make_materials()

    # ------------------------------------------------------------------
    # 1. mandi_kloset_jongkok (~0.62m W x 0.54m D x 0.16m H, bottom-center)
    # ------------------------------------------------------------------
    bm_k = bmesh.new()

    # Lower solid concrete plinth slab (0.000 -> 0.030m)
    box_m(bm_k, -0.310, 0.310, -0.270, 0.270, 0.000, 0.030, bevel_m=0.004, mat_idx=0)

    # Surrounding concrete plinth walls (0.030 -> 0.078m) framing the recessed bowl
    box_m(bm_k, -0.310, -0.135, -0.270,  0.270, 0.030, 0.078, bevel_m=0.004, mat_idx=0)  # Left
    box_m(bm_k,  0.135,  0.310, -0.270,  0.270, 0.030, 0.078, bevel_m=0.004, mat_idx=0)  # Right
    box_m(bm_k, -0.135,  0.135, -0.270, -0.155, 0.030, 0.078, bevel_m=0.004, mat_idx=0)  # Front
    box_m(bm_k, -0.135,  0.135,  0.155,  0.270, 0.030, 0.078, bevel_m=0.004, mat_idx=0)  # Back

    # Tiled top deck of the step plinth (0.078 -> 0.095m)
    box_m(bm_k, -0.310, -0.135, -0.270,  0.270, 0.078, 0.095, bevel_m=0.003, mat_idx=1)  # Left tile
    box_m(bm_k,  0.135,  0.310, -0.270,  0.270, 0.078, 0.095, bevel_m=0.003, mat_idx=1)  # Right tile
    box_m(bm_k, -0.135,  0.135, -0.270, -0.155, 0.078, 0.095, bevel_m=0.003, mat_idx=1)  # Front tile
    box_m(bm_k, -0.135,  0.135,  0.155,  0.270, 0.078, 0.095, bevel_m=0.003, mat_idx=1)  # Back tile

    # Off-white ceramic squat pan outer deck/flange (0.095 -> 0.112m)
    box_m(bm_k, -0.245, -0.112, -0.215,  0.215, 0.095, 0.112, bevel_m=0.005, mat_idx=2)  # Left pan deck
    box_m(bm_k,  0.112,  0.245, -0.215,  0.215, 0.095, 0.112, bevel_m=0.005, mat_idx=2)  # Right pan deck
    box_m(bm_k, -0.112,  0.112, -0.215, -0.135, 0.095, 0.112, bevel_m=0.005, mat_idx=2)  # Front pan deck
    box_m(bm_k, -0.112,  0.112,  0.135,  0.215, 0.095, 0.112, bevel_m=0.005, mat_idx=2)  # Back pan deck

    # Recessed ceramic bowl floor & sloped oval inner basin (0.030 -> 0.098m)
    box_m(bm_k, -0.140, 0.140, -0.160, 0.160, 0.030, 0.046, bevel_m=0.002, mat_idx=2)
    add_lathe_solid(
        bm_k,
        [
            (0.136, 0.042),
            (0.136, 0.098),
            (0.116, 0.102),
            (0.096, 0.070),
            (0.076, 0.046),
        ],
        segs=18,
        center_xy=(0.0, 0.0),
        scale_xy=(1.04, 1.24),
        mat_idx=2,
    )

    # Recessed dark drain hole toward the rear of the bowl (flush dark pit)
    add_lathe_solid(
        bm_k,
        [
            (0.042, 0.030),
            (0.042, 0.047),
        ],
        segs=16,
        center_xy=(0.0, 0.052),
        scale_xy=(1.0, 1.0),
        mat_idx=3,
    )

    # Raised ribbed footrest pads on left & right (Z: 0.112 -> 0.125m)
    for sx in (-1.0, 1.0):
        x_in = 0.135 * sx
        x_out = 0.222 * sx
        x0, x1 = min(x_in, x_out), max(x_in, x_out)
        box_m(bm_k, x0, x1, -0.125, 0.125, 0.112, 0.120, bevel_m=0.003, mat_idx=2)
        for r_idx in range(6):
            ry = -0.095 + r_idx * 0.038
            box_m(bm_k, x0 + 0.008, x1 - 0.008, ry - 0.007, ry + 0.007, 0.120, 0.126, bevel_m=0.002, mat_idx=2)

    # Curved front splash lip at -Y rising to 0.160m
    add_curved_splash_lip(
        bm_k,
        x_half=0.118,
        y_front=-0.215,
        y_back=-0.145,
        z_base=0.110,
        z_peak=0.160,
        segs=8,
        mat_idx=2,
    )

    # ------------------------------------------------------------------
    # 2. mandi_rak_sabun (~0.34m W x 0.14m D x 0.18m H, back-center origin)
    # ------------------------------------------------------------------
    bm_r = bmesh.new()

    # Back wall-mounting plate (Y: -0.014 .. 0.000, Z: -0.065 .. +0.065)
    box_m(bm_r, -0.170, 0.170, -0.014, 0.000, -0.065, 0.065, bevel_m=0.003, mat_idx=4)

    # Twin metal screw heads on back plate
    for sx in (-0.142, 0.142):
        box_m(bm_r, sx - 0.006, sx + 0.006, -0.019, -0.014, 0.036, 0.048, bevel_m=0.002, mat_idx=5)

    # Main horizontal shelf deck (Y: -0.140 .. -0.014, Z: -0.090 .. -0.072)
    box_m(bm_r, -0.170, 0.170, -0.140, -0.014, -0.090, -0.072, bevel_m=0.003, mat_idx=4)

    # Left & right side guard rails + front retention rail
    box_m(bm_r, -0.170, -0.156, -0.140, -0.014, -0.072, -0.036, bevel_m=0.002, mat_idx=4)  # Left rail
    box_m(bm_r,  0.156,  0.170, -0.140, -0.014, -0.072, -0.036, bevel_m=0.002, mat_idx=4)  # Right rail
    box_m(bm_r, -0.156,  0.156, -0.140, -0.126, -0.072, -0.042, bevel_m=0.002, mat_idx=4)  # Front rail

    # Twin corner gusset brackets under shelf (within Z >= -0.090)
    for sx in (-0.130, 0.130):
        box_m(bm_r, sx - 0.008, sx + 0.008, -0.085, -0.014, -0.072, -0.030, bevel_m=0.002, mat_idx=4)

    # Vintage soap tray (left side: X: -0.142 .. -0.016)
    box_m(bm_r, -0.142, -0.016, -0.118, -0.030, -0.072, -0.058, bevel_m=0.003, mat_idx=6)
    # Tray rim ridges
    box_m(bm_r, -0.134, -0.024, -0.110, -0.100, -0.058, -0.053, bevel_m=0.001, mat_idx=6)
    box_m(bm_r, -0.134, -0.024, -0.048, -0.038, -0.058, -0.053, bevel_m=0.001, mat_idx=6)

    # Vintage bar soap resting in tray
    box_m(bm_r, -0.122, -0.036, -0.098, -0.050, -0.056, -0.030, bevel_m=0.006, mat_idx=7)

    # Classic 1996 shampoo bottle (right side: X = +0.082, Y = -0.076, Z = -0.072 .. +0.090)
    add_lathe_solid(
        bm_r,
        [
            (0.029, -0.072),
            (0.032, -0.058),
            (0.033,  0.028),
            (0.024,  0.052),
            (0.013,  0.062),
            (0.013,  0.070),
        ],
        segs=16,
        center_xy=(0.082, -0.076),
        scale_xy=(1.0, 0.78),
        mat_idx=8,
    )
    # Off-white flip-top cap
    add_lathe_solid(
        bm_r,
        [
            (0.015, 0.068),
            (0.015, 0.088),
            (0.012, 0.090),
        ],
        segs=14,
        center_xy=(0.082, -0.076),
        scale_xy=(1.0, 0.85),
        mat_idx=2,
    )

    obj_k = finalize_part("mandi_kloset_jongkok", bm_k, mats, (0.0, 0.0, 0.0))
    obj_r = finalize_part("mandi_rak_sabun", bm_r, mats, (0.0, 0.24, 0.42))
    parts = [obj_k, obj_r]

    # Shared non-overlapping UV atlas across both parts
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_k
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")

    print("\n=== PROP KLOSET & RAK SABUN MANDI 1996 VALIDATION ===")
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
        print(f"  [PASS] {o.name:22s} | tris={tr:4d} | islands={isl:2d} | non_man={nm} | inv_isl={inv} | uv={uv_ok}")
        assert nm == 0 and inv == 0 and uv_ok
    print(f"TOTAL TRIS across 2 MeshParts: {tot}")
    assert tot <= 3000, f"Exceeded 3000 tris: {tot}"

    col_p, rough_p, norm_p = bake_shared_pbr(parts, res=1024, samples=16)
    baked_mat = build_baked_material(col_p, rough_p, norm_p)
    for o in parts:
        o.data.materials.clear()
        o.data.materials.append(baked_mat)

    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_k
    glb_path = os.path.join(MESH_DIR, "prop_kloset_rak_mandi_1996_high.glb")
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

    target = Vector((0.0, 0.05, 0.20))
    for name, loc, energy in [("Key", (-1.4, -1.8, 2.2), 110.0), ("Fill", (1.8, -1.2, 1.5), 50.0)]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 1.8
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (target - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)

    cam_d = bpy.data.cameras.new("VerifyCam")
    cam = bpy.data.objects.new("VerifyCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = Vector((0.95, -1.15, 0.88))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (target - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 48.0

    out_p = os.path.join(PREV_DIR, "01_hero_34.png")
    scene.render.filepath = out_p
    bpy.ops.render.render(write_still=True)
    print(f"Rendered Kloset & Rak Sabun preview -> {out_p}")


if __name__ == "__main__":
    build_kloset_rak_mandi()
