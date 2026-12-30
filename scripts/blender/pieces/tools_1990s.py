"""Desa Wening (1990s) — 6 Custom Handheld Tool Models (Blender Procedural Recipe).

Builds, validates, Cycles-bakes (512x512 PBR), and exports GLB for:
1. senter_1990s   — 1990s Indonesian classic 2D-cell metal/ribbed flashlight (Eveready/National vibe)
2. kunci_1990s    — 1990s vintage brass/iron house & padlock key with ornate bow + keyring
3. kapak_1990s    — 1990s rural utility wood-chopping axe (S-curved hardwood handle + forged iron head)
4. obeng_1990s    — 1990s workshop fluted amber/red acetate screwdriver + steel shaft + flathead tip
5. medkit_1990s   — 1990s enameled off-white metal Kotak P3K with latches, carry handle & muted green cross
6. bandage_1990s  — 1990s rolled cotton gauze bandage (kain kasa) with spiral wraps, core, tail & tape

All meshes:
- 100% closed solid (0 non-manifold edges, 0 inverted islands)
- Strictly ZERO text, ZERO brand logos, ZERO red cross on white, ZERO blood (Roblox moderation safe)
- Exact sRGB-to-linear hex_to_linear() colors matching docs/art-style-spec.md
- Clean UV Smart Project + 512x512 Cycles PBR bake (Color, Roughness, Normal) -> build/meshes/<name>.glb
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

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


# ---------------------------------------------------------------------------
# Scene & geometry helpers (meter-space for handheld precision)
# ---------------------------------------------------------------------------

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


def box_m(bm, size_m, center_m, rot_euler=(0.0, 0.0, 0.0), bevel_m=0.0, segs=1, mat_index=0):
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
        ret_b = bmesh.ops.bevel(bm, geom=edges, offset=bevel_m, segments=segs, affect="EDGES", clamp_overlap=True)
        for f in ret_b.get("faces", []):
            f.material_index = mat_index


def cyl_m(bm, r1, r2, depth_m, center_m, segs=16, rot_euler=(0.0, 0.0, 0.0), mat_index=0, scale_xy=(1.0, 1.0)):
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth_m
    )
    verts = ret["verts"]
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center_m)
    sx, sy = scale_xy
    for v in verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z))
        v.co = (rot_m @ p) + c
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


def lathe_solid(bm, profile_rz, center_m=(0, 0, 0), segs=16, rot_euler=(0.0, 0.0, 0.0), scale_xy=(1.0, 1.0), mat_index=0):
    """Build a watertight revolved solid from [(r, z), ...] (z ascending, r > 0)."""
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center_m)
    sx, sy = scale_xy
    rings = []
    for r, z in profile_rz:
        ring = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            p = Vector((r * math.cos(ang) * sx, r * math.sin(ang) * sy, z))
            ring.append(bm.verts.new((rot_m @ p) + c))
        rings.append(ring)

    # Side quads
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segs):
            ni = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
            f.material_index = mat_index

    # Bottom cap (reverse winding)
    f_bot = bm.faces.new(list(reversed(rings[0])))
    f_bot.material_index = mat_index
    # Top cap
    f_top = bm.faces.new(rings[-1])
    f_top.material_index = mat_index


def torus_m(bm, major_r, minor_r, major_segs=18, minor_segs=8, center_m=(0, 0, 0), rot_euler=(0.0, 0.0, 0.0), scale_xyz=(1.0, 1.0, 1.0), mat_index=0):
    """Create a closed-solid torus ring."""
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center_m)
    sx, sy, sz = scale_xyz
    rings = []
    for i in range(major_segs):
        theta = 2.0 * math.pi * i / major_segs
        ct, st = math.cos(theta), math.sin(theta)
        ring = []
        for j in range(minor_segs):
            phi = 2.0 * math.pi * j / minor_segs
            cp, sp = math.cos(phi), math.sin(phi)
            rr = major_r + minor_r * cp
            p = Vector((rr * ct * sx, rr * st * sy, minor_r * sp * sz))
            ring.append(bm.verts.new((rot_m @ p) + c))
        rings.append(ring)

    for i in range(major_segs):
        ni = (i + 1) % major_segs
        for j in range(minor_segs):
            nj = (j + 1) % minor_segs
            f = bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
            f.material_index = mat_index


def sweep_oval_tube(bm, points_xyz, radii_xy, segs=12, mat_index=0):
    """Sweep a closed-solid oval/elliptical tube along a 3D spine with capped ends."""
    n = len(points_xyz)
    rings = []
    for k in range(n):
        p = Vector(points_xyz[k])
        if k == 0:
            tang = (Vector(points_xyz[1]) - p).normalized()
        elif k == n - 1:
            tang = (p - Vector(points_xyz[k - 1])).normalized()
        else:
            tang = (Vector(points_xyz[k + 1]) - Vector(points_xyz[k - 1])).normalized()

        # Frame with local X = world X (stable for YZ-plane curves like axe handle)
        right = Vector((1.0, 0.0, 0.0))
        if abs(tang.dot(right)) > 0.95:
            right = Vector((0.0, 1.0, 0.0))
        up = tang.cross(right).normalized()
        right = up.cross(tang).normalized()

        rx, ry = radii_xy[k]
        ring = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            offset = right * (rx * math.cos(ang)) + up * (ry * math.sin(ang))
            ring.append(bm.verts.new(p + offset))
        rings.append(ring)

    for k in range(n - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segs):
            ni = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
            f.material_index = mat_index

    f0 = bm.faces.new(list(reversed(rings[0])))
    f0.material_index = mat_index
    f1 = bm.faces.new(rings[-1])
    f1.material_index = mat_index


def extrude_polygon_solid(bm, pts_2d, thickness_m, axis="X", center_m=(0, 0, 0), mat_index=0):
    """Extrude a convex/simple 2D polygon into a watertight solid centered on `axis`."""
    half = thickness_m * 0.5
    c = Vector(center_m)
    v_neg, v_pos = [], []
    for u, v in pts_2d:
        if axis == "X":
            p0 = Vector((-half, u, v)) + c
            p1 = Vector((+half, u, v)) + c
        elif axis == "Y":
            p0 = Vector((u, -half, v)) + c
            p1 = Vector((u, +half, v)) + c
        else:
            p0 = Vector((u, v, -half)) + c
            p1 = Vector((u, v, +half)) + c
        v_neg.append(bm.verts.new(p0))
        v_pos.append(bm.verts.new(p1))

    n = len(pts_2d)
    for i in range(n):
        ni = (i + 1) % n
        f = bm.faces.new((v_neg[i], v_neg[ni], v_pos[ni], v_pos[i]))
        f.material_index = mat_index
    f_a = bm.faces.new(list(reversed(v_neg)))
    f_a.material_index = mat_index
    f_b = bm.faces.new(v_pos)
    f_b.material_index = mat_index


# ---------------------------------------------------------------------------
# Procedural PBR Material Builder (sRGB->Linear + AO + Micro-Bump)
# ---------------------------------------------------------------------------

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
    grime_hex: str = "#2F261E",
    rough: float = 0.72,
    metallic: float = 0.0,
    noise_scale: float = 22.0,
    bump_strength: float = 0.08,
    stretch_vec=(1.0, 1.0, 1.0),
    ao_dist: float = 0.04,
):
    mat = bpy.data.materials.new(name)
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
    n2.inputs["Scale"].default_value = max(6.0, noise_scale * 0.45)
    n2.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    rm = nt.nodes.new("ShaderNodeValToRGB")
    _set_ramp(rm.color_ramp, [(0.60, (0, 0, 0, 1)), (0.78, (0.65, 0.65, 0.65, 1))])
    nt.links.new(n2.outputs["Fac"], rm.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(rm.outputs["Color"], mx.inputs["Factor"])
    nt.links.new(rc.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear(grime_hex)

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = True
    ao.inputs["Distance"].default_value = ao_dist
    rao = nt.nodes.new("ShaderNodeValToRGB")
    _set_ramp(rao.color_ramp, [(0.0, (0.48, 0.48, 0.48, 1.0)), (0.85, (1.0, 1.0, 1.0, 1.0))])
    nt.links.new(ao.outputs["AO"], rao.inputs["Fac"])

    mx_ao = nt.nodes.new("ShaderNodeMix")
    mx_ao.data_type = "RGBA"
    mx_ao.blend_type = "MULTIPLY"
    mx_ao.inputs["Factor"].default_value = 1.0
    nt.links.new(mx.outputs[2], mx_ao.inputs[6])
    nt.links.new(rao.outputs["Color"], mx_ao.inputs[7])
    nt.links.new(mx_ao.outputs[2], bsdf.inputs["Base Color"])

    # Slight roughness variation
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value = 0.0
    rr.inputs["From Max"].default_value = 1.0
    rr.inputs["To Min"].default_value = max(0.25, rough - 0.08)
    rr.inputs["To Max"].default_value = min(0.98, rough + 0.08)
    nt.links.new(ns.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_strength
    bmp.inputs["Distance"].default_value = 0.0025
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


# ---------------------------------------------------------------------------
# Cycles 512x512 PBR Baker & GLB Exporter
# ---------------------------------------------------------------------------

def bake_and_export(obj, asset_name: str, metallic_val: float = 0.0, tex_size: int = 512):
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(MESH_DIR)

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

    # Temporarily zero metallic for DIFFUSE bake so metallic faces don't bake black!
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

    # 1. Color (Diffuse)
    for _, t in tex_nodes:
        t.image = ic
    bpy.ops.object.bake(type="DIFFUSE")
    ic.filepath_raw = col_p
    ic.file_format = "PNG"
    ic.save()

    # Restore metallic for roughness/normal
    for bsdf, mv in saved_metallics:
        bsdf.inputs["Metallic"].default_value = mv

    # 2. Roughness
    for _, t in tex_nodes:
        t.image = ir
    bpy.ops.object.bake(type="ROUGHNESS")
    ir.filepath_raw = rgh_p
    ir.file_format = "PNG"
    ir.save()

    # 3. Normal
    for _, t in tex_nodes:
        t.image = inrm
    bpy.ops.object.bake(type="NORMAL")
    inrm.filepath_raw = nrm_p
    inrm.file_format = "PNG"
    inrm.save()

    # Assign clean baked single material
    bm_mat = bpy.data.materials.new(f"M_{asset_name}_Baked")
    bm_mat.use_nodes = True
    nt = bm_mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic_val
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc_img = nt.nodes.new("ShaderNodeTexImage")
    tc_img.image = bpy.data.images.load(col_p)
    tc_img.image.colorspace_settings.name = "sRGB"
    nt.links.new(tc_img.outputs["Color"], bsdf.inputs["Base Color"])

    tr_img = nt.nodes.new("ShaderNodeTexImage")
    tr_img.image = bpy.data.images.load(rgh_p)
    tr_img.image.colorspace_settings.name = "Non-Color"
    nt.links.new(tr_img.outputs["Color"], bsdf.inputs["Roughness"])

    tn_img = nt.nodes.new("ShaderNodeTexImage")
    tn_img.image = bpy.data.images.load(nrm_p)
    tn_img.image.colorspace_settings.name = "Non-Color"
    nrm_node = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tn_img.outputs["Color"], nrm_node.inputs["Color"])
    nt.links.new(nrm_node.outputs["Normal"], bsdf.inputs["Normal"])

    obj.data.materials.clear()
    obj.data.materials.append(bm_mat)

    glb_path = os.path.join(MESH_DIR, f"{asset_name}.glb")
    kl.export_roblox_glb(obj, glb_path)
    return glb_path, (col_p, rgh_p, nrm_p)


# ===========================================================================
# 1. SENTER 1990s (Flashlight — Classic 1990s Indonesian 2D-cell Metal/Ribbed)
# Oriented along -Y (front beam) to +Y (tailcap), centered near origin
# Length ~0.24m (0.86 studs), Head dia ~0.068m
# ===========================================================================

def build_senter_1990s():
    reset_scene_clean()
    # 0=ribbed vintage dark-charcoal/forest-slate painted barrel, 1=aged brushed aluminum/chrome head & tail,
    # 2=crimson-red 90s Eveready-style accent ring & thumb switch, 3=dark rubber grip rings, 4=warm tungsten lens
    mats = [
        make_pbr_mat("SN_Barrel", "#3C4246", "#2C3135", "#1F2326", "#2A241E", rough=0.62, metallic=0.25, noise_scale=30),
        make_pbr_mat("SN_Chrome", "#A6ACA8", "#8B918E", "#6F7472", "#473D32", rough=0.42, metallic=0.55, noise_scale=25),
        make_pbr_mat("SN_RedAccent", "#9E362A", "#822A20", "#631F17", "#36271E", rough=0.58, metallic=0.0, noise_scale=20),
        make_pbr_mat("SN_Rubber", "#26282A", "#1C1E20", "#131416", "#2E251C", rough=0.84, metallic=0.0, noise_scale=35),
        make_pbr_mat("SN_Lens", "#F2DFB4", "#DEC68F", "#C4A970", "#9E8758", rough=0.30, metallic=0.0, noise_scale=12, bump_strength=0.02),
    ]

    bm = bmesh.new()
    # Lathe along Z then rotate +90 deg around X so +Z becomes -Y (front) and -Z becomes +Y (tail)
    rot_front = (math.radians(90.0), 0.0, 0.0)

    # Main ribbed barrel + flared 1990s reflector head (from tail z=-0.116 to neck z=+0.046)
    barrel_profile = [
        (0.0195, -0.116),
        (0.0205, -0.112),
        (0.0205, +0.042),
        (0.022, +0.046),
    ]
    lathe_solid(bm, barrel_profile, segs=14, rot_euler=rot_front, mat_index=0)

    # Knurled/ribbed grip bands along barrel (classic 90s Eveready/Tigerhead rings)
    for y_pos in (-0.016, +0.002, +0.020, +0.038, +0.056, +0.074):
        cyl_m(bm, 0.0222, 0.0222, 0.007, (0.0, y_pos, 0.0), segs=14, rot_euler=rot_front, mat_index=3)

    # Vintage crimson accent collar at neck (iconic 90s Indonesian flashlight stripe!)
    cyl_m(bm, 0.0235, 0.0235, 0.012, (0.0, -0.044, 0.0), segs=14, rot_euler=rot_front, mat_index=2)

    # Brushed chrome flared reflector cone + stepped cooling collar
    head_profile = [
        (0.022, +0.050),
        (0.032, +0.088),
        (0.0350, +0.094),
        (0.0350, +0.114),
        (0.0315, +0.116),
    ]
    lathe_solid(bm, head_profile, segs=14, rot_euler=rot_front, mat_index=1)

    # Octagonal anti-roll rubber/plastic rim around bezel (apothem 0.0398*cos(22.5)=0.0368 > 0.0350!)
    cyl_m(bm, 0.0398, 0.0398, 0.014, (0.0, -0.105, 0.0), segs=8, rot_euler=rot_front, mat_index=3)

    # Recessed warm tungsten glass lens disk at front (-Y = -0.116)
    cyl_m(bm, 0.0285, 0.0285, 0.005, (0.0, -0.116, 0.0), segs=14, rot_euler=rot_front, mat_index=4)

    # Chrome tailcap (cleanly wider than barrel r=0.0205 -> zero sawtooth!) + metal lanyard ring
    cyl_m(bm, 0.0238, 0.0228, 0.022, (0.0, +0.112, 0.0), segs=14, rot_euler=rot_front, mat_index=1)
    torus_m(bm, 0.010, 0.0022, major_segs=12, minor_segs=6, center_m=(0.0, +0.130, 0.0), rot_euler=(0.0, math.radians(90.0), 0.0), mat_index=1)

    # Classic 1990s side sliding thumb switch housing on top (+Z)
    box_m(bm, (0.014, 0.044, 0.009), (0.0, -0.022, +0.023), bevel_m=0.002, mat_index=1)
    # Red textured slide button
    box_m(bm, (0.010, 0.018, 0.007), (0.0, -0.026, +0.0285), bevel_m=0.0018, mat_index=2)

    obj = kl.finalize_mesh("senter_1990s", bm, mats, island_margin=0.018)
    meta = kl.validate_piece(obj, max_tris=1200, require_closed=True)
    glb, texs = bake_and_export(obj, "senter_1990s", metallic_val=0.22)
    return obj, meta, glb


# ===========================================================================
# 2. KUNCI 1990s (Vintage Indonesian Brass/Iron House & Padlock Key)
# Oriented along -Y (teeth/tip) to +Y (bow/keyring), flat in XY plane
# Length ~0.16m (scaled slightly hero-readable for Roblox hand ~0.58 studs)
# ===========================================================================

def build_kunci_1990s():
    reset_scene_clean()
    # 0=aged antique brass, 1=darker tarnished brass/bronze crevices, 2=worn steel keyring
    mats = [
        make_pbr_mat("KN_Brass", "#C8A458", "#A8843E", "#7E6028", "#4A3B22", rough=0.46, metallic=0.65, noise_scale=35),
        make_pbr_mat("KN_Tarnish", "#8F7034", "#705524", "#4E3A17", "#362A18", rough=0.62, metallic=0.45, noise_scale=30),
        make_pbr_mat("KN_Ring", "#919698", "#74797C", "#565B5E", "#3D352B", rough=0.50, metallic=0.65, noise_scale=28),
    ]

    bm = bmesh.new()

    # Ornate 1990s vintage key bow (thickened oval ring with real through-hole!)
    torus_m(
        bm,
        major_r=0.022,
        minor_r=0.0062,
        major_segs=18,
        minor_segs=8,
        center_m=(0.0, +0.056, 0.0),
        scale_xyz=(1.25, 0.92, 0.65),
        mat_index=0,
    )
    # Decorative side trefoil lobes on the bow (classic antique house key silhouette)
    for sx in (-1.0, 1.0):
        cyl_m(bm, 0.0095, 0.0095, 0.0075, (sx * 0.026, +0.056, 0.0), segs=12, mat_index=0)
    cyl_m(bm, 0.010, 0.010, 0.0075, (0.0, +0.077, 0.0), segs=12, mat_index=0)

    # Split metal keyring attached to top of bow (+Y)
    torus_m(
        bm,
        major_r=0.017,
        minor_r=0.0022,
        major_segs=16,
        minor_segs=6,
        center_m=(0.0, +0.092, 0.0),
        rot_euler=(0.0, math.radians(28.0), 0.0),
        mat_index=2,
    )

    # Stepped decorative collar/shoulder between bow and shaft
    rot_y = (math.radians(90.0), 0.0, 0.0)
    cyl_m(bm, 0.0092, 0.0092, 0.008, (0.0, +0.032, 0.0), segs=12, rot_euler=rot_y, mat_index=1)
    cyl_m(bm, 0.0072, 0.0072, 0.007, (0.0, +0.024, 0.0), segs=12, rot_euler=rot_y, mat_index=0)

    # Main cylindrical key shaft (-Y forward)
    cyl_m(bm, 0.0052, 0.0052, 0.105, (0.0, -0.028, 0.0), segs=12, rot_euler=rot_y, mat_index=0)
    # Rounded shaft tip cap
    cyl_m(bm, 0.0052, 0.0032, 0.008, (0.0, -0.083, 0.0), segs=12, rot_euler=rot_y, mat_index=1)

    # Detailed multi-stepped wards/bitting teeth protruding to +X (unmistakable key silhouette!)
    box_m(bm, (0.020, 0.008, 0.0065), (+0.014, -0.056, 0.0), bevel_m=0.001, mat_index=0)
    box_m(bm, (0.013, 0.007, 0.0060), (+0.010, -0.065, 0.0), bevel_m=0.001, mat_index=1)
    box_m(bm, (0.022, 0.010, 0.0065), (+0.015, -0.075, 0.0), bevel_m=0.001, mat_index=0)
    # Cross ward notch bar connecting teeth
    box_m(bm, (0.006, 0.028, 0.0048), (+0.011, -0.066, 0.0), bevel_m=0.0008, mat_index=1)

    obj = kl.finalize_mesh("kunci_1990s", bm, mats, island_margin=0.02)
    meta = kl.validate_piece(obj, max_tris=1200, require_closed=True)
    glb, texs = bake_and_export(obj, "kunci_1990s", metallic_val=0.55)
    return obj, meta, glb


# ===========================================================================
# 3. KAPAK 1990s (Rural Indonesian Utility Wood-Chopping Axe)
# Handle runs along Z (bottom pommel z=-0.34m to head z=+0.34m), blade faces -Y!
# Total length ~0.70m (~2.5 studs, matches existing Axe Handle 2.50 studs!)
# ===========================================================================

def build_kapak_1990s():
    reset_scene_clean()
    # 0=weathered Indonesian teak/hardwood handle, 1=grip tape/aged dark wood wrap,
    # 2=forged matte dark iron axe head, 3=honed worn steel cutting bevel edge
    mats = [
        make_pbr_mat("AX_Wood", "#7A5B3E", "#5E442C", "#422E1D", "#2E2216", rough=0.86, metallic=0.0, noise_scale=16, stretch_vec=(1.0, 1.0, 0.18)),
        make_pbr_mat("AX_Wrap", "#3A3128", "#2B241D", "#1E1914", "#292018", rough=0.90, metallic=0.0, noise_scale=32),
        make_pbr_mat("AX_Iron", "#4A4E52", "#35393D", "#232629", "#523726", rough=0.64, metallic=0.55, noise_scale=28),
        make_pbr_mat("AX_Edge", "#A0A6AA", "#858B90", "#676D72", "#4E3A2A", rough=0.38, metallic=0.70, noise_scale=35),
    ]

    bm = bmesh.new()

    # Ergonomic S-curved hickory/teak axe handle (swept oval tube along YZ plane)
    handle_pts = [
        (0.0, +0.028, -0.340),  # Flared fawn's-foot pommel bottom
        (0.0, +0.018, -0.295),
        (0.0, +0.004, -0.210),
        (0.0, -0.008, -0.090),
        (0.0, -0.004, +0.060),
        (0.0, +0.008, +0.195),
        (0.0, +0.004, +0.290),
        (0.0, +0.000, +0.345),  # Top eye protrusion
    ]
    handle_radii = [
        (0.016, 0.030),  # Wide flared pommel
        (0.014, 0.022),
        (0.013, 0.020),
        (0.014, 0.021),
        (0.015, 0.023),
        (0.016, 0.025),
        (0.017, 0.027),
        (0.015, 0.024),
    ]
    sweep_oval_tube(bm, handle_pts, handle_radii, segs=12, mat_index=0)

    # Aged cloth/leather grip collar wraps hugging the exact curved handle spine
    for z_w, y_w in ((-0.242, +0.009), (-0.214, +0.004), (-0.186, +0.001), (-0.158, -0.002)):
        cyl_m(bm, 0.0152, 0.0152, 0.021, (0.0, y_w, z_w), segs=12, scale_xy=(1.0, 1.48), mat_index=1)

    # Forged dark-iron axe head:
    # 1) Eye socket / poll block (around top of handle, z=+0.265..+0.335)
    box_m(bm, (0.044, 0.074, 0.072), (0.0, +0.012, +0.292), bevel_m=0.006, mat_index=2)
    # 2) Flat hammered poll butt (+Y rear face)
    box_m(bm, (0.040, 0.026, 0.066), (0.0, +0.052, +0.292), bevel_m=0.004, mat_index=2)

    # 3) Tapered forged axe cheek (flares cleanly from eye to wide curved cutting blade toward -Y!)
    # Build explicit watertight wedge-flared cheek mesh
    # Back section (at y=-0.020): x=±0.021, z=[0.258, 0.326]
    # Mid section  (at y=-0.095): x=±0.013, z=[0.236, 0.338]
    # Bevel start  (at y=-0.145): x=±0.006, z=[0.220, 0.346]
    # Cutting edge (at y=-0.168): x=±0.0018, z=[0.224, 0.342]
    sections = [
        (-0.020, 0.021, 0.258, 0.326, 2),
        (-0.088, 0.014, 0.238, 0.336, 2),
        (-0.142, 0.0065, 0.222, 0.346, 3),
        (-0.168, 0.0018, 0.228, 0.340, 3),
    ]
    sec_rings = []
    for y_pos, hx, z_bot, z_top, _ in sections:
        ring = [
            bm.verts.new(Vector((-hx, y_pos, z_bot))),
            bm.verts.new(Vector((+hx, y_pos, z_bot))),
            bm.verts.new(Vector((+hx, y_pos, z_top))),
            bm.verts.new(Vector((-hx, y_pos, z_top))),
        ]
        sec_rings.append(ring)

    for k in range(len(sec_rings) - 1):
        r0, r1 = sec_rings[k], sec_rings[k + 1]
        mi = sections[k + 1][4]
        for i in range(4):
            ni = (i + 1) % 4
            f = bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
            f.material_index = mi

    # Cap back and front cutting edge
    f_back = bm.faces.new(list(reversed(sec_rings[0])))
    f_back.material_index = 2
    f_edge = bm.faces.new(sec_rings[-1])
    f_edge.material_index = 3

    # Metal eye wedge driven into top of wooden handle
    box_m(bm, (0.007, 0.036, 0.010), (0.0, 0.0, +0.348), bevel_m=0.0015, mat_index=3)

    obj = kl.finalize_mesh("kapak_1990s", bm, mats, island_margin=0.018)
    meta = kl.validate_piece(obj, max_tris=1200, require_closed=True)
    glb, texs = bake_and_export(obj, "kapak_1990s", metallic_val=0.25)
    return obj, meta, glb


# ===========================================================================
# 4. OBENG 1990s (Classic 1990s Indonesian Fluted Amber/Red Workshop Screwdriver)
# Oriented along -Y (flathead tip) to +Y (fluted handle butt)
# Total length ~0.30m (~1.07 studs, matches existing Screwdriver)
# ===========================================================================

def build_obeng_1990s():
    reset_scene_clean()
    # 0=classic 90s amber-ochre/burnt-orange fluted acetate handle, 1=black ribbed grip collar & end stripes,
    # 2=chrome-vanadium steel rod, 3=darkened hardened steel flathead tip
    mats = [
        make_pbr_mat("OB_Amber", "#C46A22", "#A45318", "#7E3C0F", "#3D2B1A", rough=0.48, metallic=0.0, noise_scale=24),
        make_pbr_mat("OB_BlackGrip", "#2B2D2F", "#1E2022", "#141517", "#32281E", rough=0.78, metallic=0.0, noise_scale=30),
        make_pbr_mat("OB_Steel", "#B4B9BC", "#969C9F", "#767C80", "#4A4035", rough=0.36, metallic=0.75, noise_scale=26),
        make_pbr_mat("OB_Tip", "#5E6367", "#484C50", "#323538", "#3B2E22", rough=0.48, metallic=0.68, noise_scale=32),
    ]

    bm = bmesh.new()
    rot_front = (math.radians(90.0), 0.0, 0.0)

    # Classic contoured 1990s screwdriver handle (y=+0.010 to +0.135 -> z=-0.135 to -0.010 in lathe)
    handle_profile = [
        (0.010, -0.134),  # Rounded dome butt
        (0.016, -0.128),
        (0.0185, -0.112),
        (0.0175, -0.060),
        (0.0135, -0.038),  # Thumb neck pinch
        (0.0165, -0.022),  # Front bolster flare
        (0.0145, -0.010),
    ]
    lathe_solid(bm, handle_profile, segs=18, rot_euler=rot_front, mat_index=0)

    # 6 classic longitudinal fluted grip ribs around the handle (iconic 90s workshop screwdriver!)
    for i in range(6):
        ang = 2.0 * math.pi * i / 6.0
        rx = math.cos(ang) * 0.0176
        rz = math.sin(ang) * 0.0176
        box_m(
            bm,
            (0.0056, 0.070, 0.0056),
            (rx, +0.088, rz),
            rot_euler=(0.0, ang, 0.0),
            bevel_m=0.0,
            mat_index=1,
        )

    # Black knurled ferrule / collar at front of handle
    cyl_m(bm, 0.0142, 0.0110, 0.014, (0.0, +0.003, 0.0), segs=14, rot_euler=rot_front, mat_index=1)
    # Metal bolster ring
    cyl_m(bm, 0.0092, 0.0075, 0.009, (0.0, -0.008, 0.0), segs=14, rot_euler=rot_front, mat_index=2)

    # Steel cylindrical shaft extending toward -Y
    cyl_m(bm, 0.0044, 0.0044, 0.140, (0.0, -0.080, 0.0), segs=12, rot_euler=rot_front, mat_index=2)

    # Tapered hardened flathead screwdriver tip (-Y = -0.175 to -0.148, ascending Y for outward winding)
    tip_sections = [
        (-0.175, 0.0072, 0.0012),
        (-0.162, 0.0068, 0.0028),
        (-0.148, 0.0044, 0.0044),
    ]
    t_rings = []
    for y_pos, hx, hz in tip_sections:
        t_rings.append([
            bm.verts.new(Vector((-hx, y_pos, -hz))),
            bm.verts.new(Vector((+hx, y_pos, -hz))),
            bm.verts.new(Vector((+hx, y_pos, +hz))),
            bm.verts.new(Vector((-hx, y_pos, +hz))),
        ])
    for k in range(len(t_rings) - 1):
        r0, r1 = t_rings[k], t_rings[k + 1]
        for i in range(4):
            ni = (i + 1) % 4
            f = bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
            f.material_index = 3
    bm.faces.new(list(reversed(t_rings[0]))).material_index = 3
    bm.faces.new(t_rings[-1]).material_index = 3

    obj = kl.finalize_mesh("obeng_1990s", bm, mats, island_margin=0.02)
    meta = kl.validate_piece(obj, max_tris=1200, require_closed=True)
    glb, texs = bake_and_export(obj, "obeng_1990s", metallic_val=0.35)
    return obj, meta, glb


# ===========================================================================
# 5. MEDKIT / KOTAK P3K 1990s (Retro Enameled Steel First Aid Kit)
# Safe muted forest-green medical cross (ZERO bright red cross on white!)
# Size ~0.31m W x 0.105m D x 0.23m H (~1.11 x 0.38 x 0.82 studs, matches ReviveKit!)
# ===========================================================================

def build_medkit_1990s():
    reset_scene_clean()
    # 0=aged retro off-white/warm-ivory enameled steel box, 1=muted vintage green medical cross & trim,
    # 2=brushed galvanized steel latches & hinges, 3=dark bakelite/rubber carry handle & corner bumpers
    mats = [
        make_pbr_mat("MK_Enamel", "#D6CFC0", "#C0B8A6", "#A49B88", "#615444", rough=0.58, metallic=0.10, noise_scale=18),
        make_pbr_mat("MK_GreenCross", "#3B7A52", "#2D6341", "#204A2F", "#2D3628", rough=0.64, metallic=0.0, noise_scale=22),
        make_pbr_mat("MK_Steel", "#9AA0A3", "#7D8386", "#5F6568", "#4A3C2E", rough=0.45, metallic=0.65, noise_scale=26),
        make_pbr_mat("MK_Handle", "#323436", "#232527", "#17181A", "#332920", rough=0.78, metallic=0.0, noise_scale=28),
    ]

    bm = bmesh.new()

    # Main retro steel first-aid case body (rear half + front lid seam cleanly stepped!)
    # Rear case shell
    box_m(bm, (0.300, 0.060, 0.220), (0.0, +0.020, 0.0), bevel_m=0.012, segs=2, mat_index=0)
    # Front hinged lid shell (slightly inset in X/Z by 2mm for crisp seam line)
    box_m(bm, (0.296, 0.044, 0.216), (0.0, -0.030, 0.0), bevel_m=0.010, segs=2, mat_index=0)

    # Dark rubberized seam gasket strip between lid and body
    box_m(bm, (0.302, 0.008, 0.222), (0.0, -0.008, 0.0), bevel_m=0.002, mat_index=3)

    # Raised decorative medical badge plate on front lid (-Y face)
    box_m(bm, (0.128, 0.008, 0.128), (0.0, -0.053, 0.0), bevel_m=0.003, mat_index=0)
    # Raised muted green medical cross (proud of badge plate, staggered 0.6mm in Y for zero coplanar center!)
    box_m(bm, (0.088, 0.007, 0.028), (0.0, -0.058, 0.0), bevel_m=0.0015, mat_index=1)
    box_m(bm, (0.028, 0.0076, 0.088), (0.0, -0.0583, 0.0), bevel_m=0.0015, mat_index=1)

    # Subtle green accent stripe on back (+Y) too so it reads from both sides
    box_m(bm, (0.072, 0.006, 0.022), (0.0, +0.051, 0.0), bevel_m=0.0015, mat_index=1)
    box_m(bm, (0.022, 0.0066, 0.072), (0.0, +0.0513, 0.0), bevel_m=0.0015, mat_index=1)

    # Contoured top bakelite carry handle with real cutout (+Z top)
    for sx in (-1.0, 1.0):
        # Metal mounting brackets
        box_m(bm, (0.022, 0.028, 0.012), (sx * 0.068, 0.0, +0.114), bevel_m=0.002, mat_index=2)
        # Vertical handle posts
        box_m(bm, (0.016, 0.018, 0.032), (sx * 0.068, 0.0, +0.132), bevel_m=0.003, mat_index=3)
    # Top grip bar
    box_m(bm, (0.156, 0.022, 0.018), (0.0, 0.0, +0.150), bevel_m=0.005, mat_index=3)

    # Twin metal toggle clasp latches on top flanking handle
    for sx in (-1.0, 1.0):
        box_m(bm, (0.030, 0.034, 0.016), (sx * 0.112, -0.008, +0.114), bevel_m=0.002, mat_index=2)
        box_m(bm, (0.024, 0.010, 0.028), (sx * 0.112, -0.026, +0.102), bevel_m=0.002, mat_index=2)

    # Twin bottom metal hinges (-Z bottom)
    for sx in (-1.0, 1.0):
        cyl_m(bm, 0.007, 0.007, 0.034, (sx * 0.095, -0.008, -0.112), segs=10, rot_euler=(0.0, math.radians(90.0), 0.0), mat_index=2)

    # Four subtle protective dark corner feet/bumpers at bottom corners
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            box_m(bm, (0.026, 0.024, 0.010), (sx * 0.124, sy * 0.024, -0.111), bevel_m=0.002, mat_index=3)

    obj = kl.finalize_mesh("medkit_1990s", bm, mats, island_margin=0.018)
    meta = kl.validate_piece(obj, max_tris=1200, require_closed=True)
    glb, texs = bake_and_export(obj, "medkit_1990s", metallic_val=0.18)
    return obj, meta, glb


# ===========================================================================
# 6. BANDAGE / PERBAN 1990s (Rolled Cotton Gauze Bandage / Kain Kasa Gulung)
# Warm aged cotton-linen fabric with spiral wrap ridges, hollow cardboard core,
# trailing draped gauze flap & vintage cloth tape strip (ZERO blood!)
# Size ~0.13m W x 0.12m dia (~0.46 x 0.44 studs, matches Bandage!)
# ===========================================================================

def build_bandage_1990s():
    reset_scene_clean()
    # 0=aged off-white woven cotton gauze, 1=slightly darker inner wrap creases,
    # 2=brown kraft cardboard inner core, 3=vintage beige medical cloth tape (plaster)
    mats = [
        make_pbr_mat("BG_Gauze", "#DDD5C4", "#C9BFA9", "#B0A58E", "#7A6E5A", rough=0.94, metallic=0.0, noise_scale=42, bump_strength=0.14),
        make_pbr_mat("BG_Crease", "#C2B8A3", "#ADA28C", "#918672", "#6B604E", rough=0.96, metallic=0.0, noise_scale=38, bump_strength=0.12),
        make_pbr_mat("BG_Core", "#8C6F4D", "#73593C", "#59432B", "#3F3020", rough=0.92, metallic=0.0, noise_scale=24),
        make_pbr_mat("BG_Tape", "#C9A87C", "#B08F64", "#91734C", "#5E4B33", rough=0.82, metallic=0.0, noise_scale=30, bump_strength=0.08),
    ]

    bm = bmesh.new()
    # Roll axis along X (matches existing Bandage Handle 0.46 x 0.44 x 0.44 studs!)
    rot_x = (0.0, math.radians(90.0), 0.0)

    # Outer soft cotton gauze roll with organic slight barrel bulge & subtle end bevels
    roll_profile = [
        (0.022, -0.062),
        (0.056, -0.062),
        (0.060, -0.056),
        (0.062, -0.028),
        (0.061, +0.000),
        (0.062, +0.028),
        (0.060, +0.056),
        (0.056, +0.062),
        (0.022, +0.062),
    ]
    lathe_solid(bm, roll_profile, segs=16, rot_euler=rot_x, mat_index=0)

    # Concentric rolled-layer end ridges on both ±X end faces (looks like real rolled gauze!)
    for sx in (-1.0, 1.0):
        for r_ring in (0.035, 0.049):
            torus_m(
                bm,
                major_r=r_ring,
                minor_r=0.0024,
                major_segs=14,
                minor_segs=6,
                center_m=(sx * 0.062, 0.0, 0.0),
                rot_euler=rot_x,
                mat_index=1,
            )

    # Brown kraft cardboard inner core protruding slightly at both ends
    cyl_m(bm, 0.022, 0.022, 0.130, (0.0, 0.0, 0.0), segs=14, rot_euler=rot_x, mat_index=2)
    # Recessed dark core center caps
    cyl_m(bm, 0.017, 0.017, 0.132, (0.0, 0.0, 0.0), segs=14, rot_euler=rot_x, mat_index=1)

    # Tightly hugged outer overlapping gauze wrap band around front-top arc + beige medical cloth tape!
    flap_pts = []
    for k in range(7):
        ang = math.radians(15.0 + k * 22.0)  # +Z top-front to -Y front-bottom
        r_arc = 0.0615 + 0.0020 * (k / 6.0)
        flap_pts.append((-r_arc * math.sin(ang), r_arc * math.cos(ang)))
    thick = 0.0038
    hx = 0.058
    ribbon_in_l, ribbon_out_l = [], []
    ribbon_in_r, ribbon_out_r = [], []
    for k, (py, pz) in enumerate(flap_pts):
        v_rad = Vector((0.0, py, pz)).normalized()
        p_in = Vector((0.0, py, pz))
        p_out = p_in + v_rad * thick
        ribbon_in_l.append(bm.verts.new(Vector((-hx, p_in.y, p_in.z))))
        ribbon_out_l.append(bm.verts.new(Vector((-hx, p_out.y, p_out.z))))
        ribbon_in_r.append(bm.verts.new(Vector((+hx, p_in.y, p_in.z))))
        ribbon_out_r.append(bm.verts.new(Vector((+hx, p_out.y, p_out.z))))

    n_fp = len(flap_pts)
    for k in range(n_fp - 1):
        bm.faces.new((ribbon_out_l[k], ribbon_out_r[k], ribbon_out_r[k + 1], ribbon_out_l[k + 1])).material_index = 0
        bm.faces.new((ribbon_in_r[k], ribbon_in_l[k], ribbon_in_l[k + 1], ribbon_in_r[k + 1])).material_index = 1
        bm.faces.new((ribbon_in_l[k], ribbon_out_l[k], ribbon_out_l[k + 1], ribbon_in_l[k + 1])).material_index = 1
        bm.faces.new((ribbon_out_r[k], ribbon_in_r[k], ribbon_in_r[k + 1], ribbon_out_r[k + 1])).material_index = 1
    bm.faces.new((ribbon_in_l[0], ribbon_in_r[0], ribbon_out_r[0], ribbon_out_l[0])).material_index = 1
    bm.faces.new((ribbon_out_l[-1], ribbon_out_r[-1], ribbon_in_r[-1], ribbon_in_l[-1])).material_index = 0

    # Vintage beige cloth medical tape strip (plaster) securing the loose gauze end on the front-top!
    box_m(
        bm,
        (0.032, 0.0055, 0.040),
        (0.0, -0.065, +0.012),
        rot_euler=(math.radians(12.0), 0.0, math.radians(-5.0)),
        bevel_m=0.001,
        mat_index=3,
    )

    obj = kl.finalize_mesh("bandage_1990s", bm, mats, island_margin=0.02)
    meta = kl.validate_piece(obj, max_tris=1200, require_closed=True)
    glb, texs = bake_and_export(obj, "bandage_1990s", metallic_val=0.0)
    return obj, meta, glb


# ===========================================================================
# Main Batch Runner + Showcase Scene Builder
# ===========================================================================

def build_all_tools():
    builders = [
        ("senter_1990s", build_senter_1990s),
        ("kunci_1990s", build_kunci_1990s),
        ("kapak_1990s", build_kapak_1990s),
        ("obeng_1990s", build_obeng_1990s),
        ("medkit_1990s", build_medkit_1990s),
        ("bandage_1990s", build_bandage_1990s),
    ]
    results = []
    for name, fn in builders:
        obj, meta, glb = fn()
        print(f"BUILT {name}: tris={meta['triangles']}, nonManifold={meta['nonManifoldEdges']}, inverted={meta['invertedIslands']}, dimsStuds={meta['dimensionsStuds']} -> {glb}")
        results.append((name, meta, glb))

    # Assemble all 6 exported GLBs side-by-side in one showcase scene for visual inspection!
    reset_scene_clean()
    spacing_x = [
        ("senter_1990s", -0.75, 0.0, 0.08, (0, 0, math.radians(-25))),
        ("kunci_1990s", -0.45, 0.0, 0.05, (math.radians(20), 0, math.radians(-20))),
        ("obeng_1990s", -0.15, 0.0, 0.06, (0, 0, math.radians(-25))),
        ("bandage_1990s", +0.16, 0.0, 0.08, (0, 0, math.radians(-20))),
        ("medkit_1990s", +0.52, 0.0, 0.14, (0, 0, math.radians(-18))),
        ("kapak_1990s", +0.92, 0.0, 0.36, (0, 0, math.radians(-25))),
    ]
    for name, x, y, z, rot in spacing_x:
        glb_path = os.path.join(MESH_DIR, f"{name}.glb")
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=glb_path)
        new_objs = [o for o in bpy.data.objects if o not in before]
        for o in new_objs:
            if o.parent is None:
                o.location = (x, y, z)
                o.rotation_euler = rot

    # Enable backface culling on viewport for visual check
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for space in area.spaces:
                if space.type == "VIEW_3D":
                    space.shading.show_backface_culling = True

    print("ALL 6 TOOLS BUILT, BAKED, EXPORTED, AND STAGED IN SHOWCASE!")
    return results


if __name__ == "__main__":
    build_all_tools()
