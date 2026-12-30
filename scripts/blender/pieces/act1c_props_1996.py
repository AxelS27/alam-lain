r"""Desa Jagad Liya (1996) — Act 1C Reusable Handheld & World Props (Blender Procedural Recipe).

Builds, validates (closed solid, 0 non-manifold, 0 inverted islands, <2500 tris each),
Cycles-bakes (512x512 matte PBR), exports GLB to build/meshes/, and renders preview PNGs to build/previews/act1c_props/:
  1. kunci_pas_1996.glb         — Forged matte chrome-steel open-end double wrench (~1.25 studs long)
  2. sekring_keramik_1996.glb   — Single round white ceramic plug fuse (sekring batu, ~0.38 dia x 0.42 H studs)
  3. buku_gambar_laras_1996.glb — Worn 1996 Indonesian A4 school sketchbook (~0.95 x 0.08 x 1.25 studs)
  4. foto_keluarga_laras_1996.glb — Walnut-teak tabletop picture frame + angled rear stand + flat UV canvas
                                    mapped cleanly to build/textures/act1c/foto_keluarga_laras_1996.png
                                    (ready for native display OR Roblox Decal replacement)

Conventions (matching tools_1990s.py & prop_pigura_kalender_1996.py):
  - 1 Roblox stud = 0.28 meters
  - Blender front = -Y, up = +Z
  - Matte PBR roughness strictly 0.55–0.92 (zero plastic shine)
  - Exact sRGB-to-linear hex_to_linear() colors matching docs/art-style-spec.md

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/act1c_props_1996.py
"""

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
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "act1c_baked")
ACT1C_TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "act1c")
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "act1c_props")


# =============================================================================
# Scene & Geometry Helpers (meter-space precision, closed solids)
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
        for bf in ret_b.get("faces", []):
            bf.material_index = mat_index


def cyl_m(bm, r1, r2, depth_m, center_m, segs=16, rot_euler=(0.0, 0.0, 0.0), mat_index=0):
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth_m)
    verts = ret["verts"]
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center_m)
    for v in verts:
        v.co = (rot_m @ v.co) + c
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index


def lathe_solid(bm, profile_rz, center_m=(0, 0, 0), segs=24, rot_euler=(0.0, 0.0, 0.0), mat_index=0, band_mats=None):
    """Build a watertight revolved solid from [(r, z), ...] profile (r > 0)."""
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center_m)
    rings = []
    for r, z in profile_rz:
        ring = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            p = Vector((r * math.cos(ang), r * math.sin(ang), z))
            ring.append(bm.verts.new((rot_m @ p) + c))
        rings.append(ring)

    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        mi = band_mats[k] if (band_mats and k < len(band_mats)) else mat_index
        for i in range(segs):
            ni = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
            f.material_index = mi

    fb = bm.faces.new(list(reversed(rings[0])))
    fb.material_index = band_mats[0] if band_mats else mat_index
    ft = bm.faces.new(rings[-1])
    ft.material_index = band_mats[-1] if band_mats else mat_index


def fix_all_island_normals(bm):
    """Ensure every connected closed island has strictly positive signed volume (outward normals)."""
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


def finalize_prop_mesh(name, bm, mats, island_margin=0.02):
    # Note: Do NOT call ray-based recalc_face_normals globally when radial grip ribs intersect a lathe body;
    # exact per-island divergence-theorem fix_all_island_normals guarantees 100% outward normals!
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


def validate_prop(obj, max_tris: int = 2400, require_closed: bool = True) -> dict:
    """Validate final mesh topology & per-island outward normals WITHOUT destructive recalc_face_normals."""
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
        errors.append(f"Inside-out normals detected (signed_vol={signed_vol:.6f}, inverted_islands={inverted_islands})")
    if has_neg_scale:
        errors.append(f"Negative object scale detected: {list(obj.scale)}")
    if tri_count > max_tris:
        errors.append(f"Triangles {tri_count} > budget {max_tris}")
    if not has_uv:
        errors.append("Missing UV layer")
    if errors:
        raise ValueError(f"[{obj.name}] Validation failed: " + "; ".join(errors))

    dims = [round(d / STUD, 2) for d in obj.dimensions]
    return {
        "name": obj.name,
        "triangles": tri_count,
        "islands": islands,
        "invertedIslands": inverted_islands,
        "nonManifoldEdges": len(non_manifold),
        "signedVolumeM3": round(signed_vol, 6),
        "hasUV": has_uv,
        "dimensionsStuds": dims,
    }


def extrude_2d_xy(bm, pts_xy, z_thick, z_center=0.0, center_xy=(0.0, 0.0), rot_z=0.0, mat_index=0):
    """Extrude a simple non-self-intersecting 2D XY polygon into a watertight solid along Z."""
    hz = z_thick * 0.5
    ca, sa = math.cos(rot_z), math.sin(rot_z)
    cx, cy = center_xy
    vb, vt = [], []
    for px, py in pts_xy:
        rx = px * ca - py * sa + cx
        ry = px * sa + py * ca + cy
        vb.append(bm.verts.new(Vector((rx, ry, z_center - hz))))
        vt.append(bm.verts.new(Vector((rx, ry, z_center + hz))))
    n = len(pts_xy)
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((vb[i], vb[ni], vt[ni], vt[i])).material_index = mat_index
    bm.faces.new(list(reversed(vb))).material_index = mat_index
    bm.faces.new(vt).material_index = mat_index


# =============================================================================
# Procedural Matte PBR Materials & 512x512 Cycles Baker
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
    grime_hex: str = "#382E24",
    rough: float = 0.72,
    metallic: float = 0.0,
    noise_scale: float = 22.0,
    bump_strength: float = 0.07,
    stretch_vec=(1.0, 1.0, 1.0),
    ao_dist: float = 0.04,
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
    n2.inputs["Scale"].default_value = max(6.0, noise_scale * 0.45)
    n2.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    rm = nt.nodes.new("ShaderNodeValToRGB")
    _set_ramp(rm.color_ramp, [(0.58, (0, 0, 0, 1)), (0.78, (0.60, 0.60, 0.60, 1))])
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
    _set_ramp(rao.color_ramp, [(0.0, (0.50, 0.50, 0.50, 1.0)), (0.85, (1.0, 1.0, 1.0, 1.0))])
    nt.links.new(ao.outputs["AO"], rao.inputs["Fac"])

    mx_ao = nt.nodes.new("ShaderNodeMix")
    mx_ao.data_type = "RGBA"
    mx_ao.blend_type = "MULTIPLY"
    mx_ao.inputs["Factor"].default_value = 1.0
    nt.links.new(mx.outputs[2], mx_ao.inputs[6])
    nt.links.new(rao.outputs["Color"], mx_ao.inputs[7])
    nt.links.new(mx_ao.outputs[2], bsdf.inputs["Base Color"])

    # Clamped matte PBR roughness band (strictly >= 0.55 on props per brief!)
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value = 0.0
    rr.inputs["From Max"].default_value = 1.0
    rr.inputs["To Min"].default_value = max(0.55, rough - 0.07)
    rr.inputs["To Max"].default_value = min(0.94, rough + 0.07)
    nt.links.new(ns.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_strength
    bmp.inputs["Distance"].default_value = 0.0022
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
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
        ti.image = bpy.data.images.load(p, check_existing=True)
        ti.image.colorspace_settings.name = cs
        nt.links.new(ti.outputs["Color"], bsdf.inputs[sock])

    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = bpy.data.images.load(nrm_p, check_existing=True)
    tn.image.colorspace_settings.name = "Non-Color"
    nrm_node = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tn.outputs["Color"], nrm_node.inputs["Color"])
    nt.links.new(nrm_node.outputs["Normal"], bsdf.inputs["Normal"])

    obj.data.materials.clear()
    obj.data.materials.append(bm_mat)
    return (col_p, rgh_p, nrm_p)


# =============================================================================
# 1. KUNCI PAS 1996 (Forged Open-End Double Wrench, ~1.25 studs long along Y)
#    Broad flat face along ±Z matching kunci_1990s.glb
# =============================================================================

def _make_wrench_head_poly(jaw_w, head_r, throat_d, angle_rad):
    """Build a watertight C-shaped open-end wrench jaw polygon facing -Y, rotated by angle_rad."""
    pts = []
    hw = jaw_w * 0.5
    gap_half_ang = math.asin(min(0.85, hw / head_r))
    start_ang = -math.pi * 0.5 + gap_half_ang
    end_ang = math.pi * 1.5 - gap_half_ang
    segs = 22
    for i in range(segs + 1):
        a = start_ang + (end_ang - start_ang) * (i / segs)
        pts.append((math.cos(a) * head_r, math.sin(a) * head_r))

    y_outer_l = -math.sqrt(max(1e-6, head_r * head_r - hw * hw))
    y_throat = y_outer_l + throat_d
    pts.append((-hw, y_throat + hw * 0.4))
    pts.append((-hw * 0.45, y_throat))
    pts.append((+hw * 0.45, y_throat))
    pts.append((+hw, y_throat + hw * 0.4))

    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    return [(x * ca - y * sa, x * sa + y * ca) for x, y in pts]


def build_kunci_pas_1996():
    reset_scene_clean()
    # 0=weathered matte chrome-vanadium steel with subtle natural oil/rust grime, 1=oiled recessed I-beam web
    mats = [
        make_pbr_mat("KP_Steel", "#A2A6A4", "#848988", "#656969", "#5B4331", rough=0.60, metallic=0.52, noise_scale=24, bump_strength=0.07),
        make_pbr_mat("KP_Web",   "#7B7E7E", "#606363", "#474A4A", "#4A3628", rough=0.72, metallic=0.40, noise_scale=32, bump_strength=0.10),
    ]

    bm = bmesh.new()
    # Central flat recessed I-beam shank web (runs continuously into both flared collars — zero dark gap!)
    box_m(bm, (0.025, 0.244, 0.0105), (0.0, 0.002, 0.0), bevel_m=0.0012, mat_index=1)
    # Raised outer longitudinal rim rails overlapping smoothly into both flared neck collars
    for sx in (-1.0, 1.0):
        box_m(bm, (0.0072, 0.232, 0.0160), (sx * 0.0124, 0.002, 0.0), bevel_m=0.0014, mat_index=0)
    # Flared forged neck collars bridging shank smoothly into both angled wrench heads (strictly wider than ±0.016 rails -> zero coplanar face!)
    box_m(bm, (0.041, 0.032, 0.0168), (0.0, -0.106, 0.0), bevel_m=0.002, mat_index=0)
    box_m(bm, (0.038, 0.030, 0.0158), (0.0, +0.112, 0.0), bevel_m=0.002, mat_index=0)

    # Larger front open-end C-jaw (-Y end, angled +15 deg) — smooth 22-seg forged curve, zero sticker squares!
    head_l = _make_wrench_head_poly(jaw_w=0.024, head_r=0.038, throat_d=0.033, angle_rad=math.radians(15.0))
    extrude_2d_xy(bm, head_l, z_thick=0.0176, z_center=0.0, center_xy=(0.0, -0.132), mat_index=0)

    # Smaller rear open-end C-jaw (+Y end, flipped to open toward +Y, angled +15 deg)
    head_r = _make_wrench_head_poly(jaw_w=0.019, head_r=0.031, throat_d=0.027, angle_rad=math.radians(195.0))
    extrude_2d_xy(bm, head_r, z_thick=0.0164, z_center=0.0, center_xy=(0.0, +0.136), mat_index=0)

    # Forged grip cross-ribs inside recessed handle panel
    for gy in (-0.056, -0.028, 0.000, 0.028, 0.056):
        box_m(bm, (0.016, 0.005, 0.0124), (0.0, gy, 0.0), bevel_m=0.0006, mat_index=0)

    obj = finalize_prop_mesh("kunci_pas_1996", bm, mats, island_margin=0.022)
    meta = validate_prop(obj, max_tris=2400, require_closed=True)
    texs = bake_single_obj(obj, "kunci_pas_1996", metallic_val=0.45, tex_size=512)
    glb = os.path.join(MESH_DIR, "kunci_pas_1996.glb")
    kl.export_roblox_glb(obj, glb)
    return obj, meta, glb, texs


# =============================================================================
# 2. SEKRING KERAMIK 1996 (Single Round White Ceramic Plug Fuse / Sekring Batu)
#    ~0.38 studs dia (0.106m) x 0.42 studs tall (0.118m), axis along Z
# =============================================================================

def build_sekring_keramik_1996():
    reset_scene_clean()
    # 0=aged white glazed-matte porcelain ceramic, 1=antique threaded brass screw base,
    # 2=dark smoked glass inspection window, 3=oxidized warm dark ceramic groove grime
    mats = [
        make_pbr_mat("SK_Ceramic", "#E3DED2", "#D1CBC0", "#B9B1A3", "#7C7262", rough=0.60, metallic=0.0, noise_scale=26, bump_strength=0.05),
        make_pbr_mat("SK_Brass",   "#BA9A52", "#9B7C3B", "#765C28", "#4B3A22", rough=0.58, metallic=0.62, noise_scale=30, bump_strength=0.06),
        make_pbr_mat("SK_Glass",   "#46534F", "#333D3A", "#222927", "#1C2120", rough=0.55, metallic=0.08, noise_scale=18, bump_strength=0.02),
        make_pbr_mat("SK_RimDust", "#BDB5A6", "#A49C8C", "#8A8273", "#5F5648", rough=0.78, metallic=0.0, noise_scale=32, bump_strength=0.08),
    ]

    bm = bmesh.new()
    # Multi-step watertight lathe from bottom brass contact (-0.059m) up to recessed porcelain cap (+0.059m)
    # Total height = 0.118m = 0.421 studs! Max outer radius = 0.053m -> dia 0.106m = 0.379 studs!
    profile = [
        (0.011, -0.059),   # Bottom brass center contact button
        (0.014, -0.055),
        (0.022, -0.052),   # Lower dark porcelain collar above tip
        (0.024, -0.048),
        # Stepped brass Edison screw threads (4 clean ridges, watertight!)
        (0.029, -0.046),
        (0.025, -0.042),
        (0.029, -0.038),
        (0.025, -0.034),
        (0.029, -0.030),
        (0.025, -0.026),
        (0.029, -0.022),
        (0.026, -0.017),
        # Ceramic insulator shoulder flaring smoothly outward to grip body
        (0.035, -0.012),
        (0.044, -0.004),
        (0.048, +0.004),
        # Main ceramic grip rim (0.106m dia = 0.38 studs!)
        (0.053, +0.010),
        (0.053, +0.036),
        (0.050, +0.046),
        (0.045, +0.056),
        (0.040, +0.059),   # Top rounded porcelain lip outer
        (0.032, +0.059),   # Top rounded porcelain lip inner
        (0.029, +0.048),   # Recessed well wall down to glass inspection face!
    ]
    band_mats = [
        1, 1, 3, 1,
        1, 1, 1, 1, 1, 1, 1, 1,
        0, 0, 3,
        0, 0, 0, 0, 0, 3,
    ]
    lathe_solid(bm, profile, center_m=(0.0, 0.0, 0.0), segs=28, band_mats=band_mats)

    # Recessed dark smoked glass inspection disk inside the porcelain top well
    cyl_m(bm, 0.0295, 0.0295, 0.006, (0.0, 0.0, +0.050), segs=24, mat_index=2)
    # Tiny central brass blown-fuse indicator eye visible inside glass window
    cyl_m(bm, 0.0085, 0.0075, 0.005, (0.0, 0.0, +0.0538), segs=14, mat_index=1)

    # 12 tactile radial finger-grip ribs cleanly seated on the round ceramic grip skirt
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        rx = math.cos(ang) * 0.0506
        ry = math.sin(ang) * 0.0506
        box_m(bm, (0.008, 0.0095, 0.024), (rx, ry, +0.023), rot_euler=(0.0, 0.0, ang), bevel_m=0.0012, mat_index=0)

    obj = finalize_prop_mesh("sekring_keramik_1996", bm, mats, island_margin=0.02)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38.0))
    meta = validate_prop(obj, max_tris=2400, require_closed=True)
    texs = bake_single_obj(obj, "sekring_keramik_1996", metallic_val=0.14, tex_size=512)
    glb = os.path.join(MESH_DIR, "sekring_keramik_1996.glb")
    kl.export_roblox_glb(obj, glb)
    return obj, meta, glb, texs


# =============================================================================
# 3. BUKU GAMBAR LARAS 1996 (Worn 1996 A4 School Sketchbook)
#    ~0.95 W x 0.08 D x 1.25 H studs (0.266m x 0.022m x 0.350m), front = -Y
# =============================================================================

def build_buku_gambar_laras_1996():
    reset_scene_clean()
    # 0=faded pastel-blue cardboard cover, 1=aged yellowed inner paper pages,
    # 2=dark slate-blue cloth spine binding tape, 3=cream paper cover label patch,
    # 4=muted dusty-coral accent stripe / cloth ribbon bookmark, 5=cream thread stitches
    mats = [
        make_pbr_mat("BG_Cover",  "#92A8B6", "#7B93A3", "#647B8A", "#57524A", rough=0.88, metallic=0.0, noise_scale=18, bump_strength=0.06),
        make_pbr_mat("BG_Pages",  "#E3DAC4", "#D2C6AC", "#B9AB90", "#7D705C", rough=0.92, metallic=0.0, noise_scale=42, bump_strength=0.10, stretch_vec=(1.0, 26.0, 1.0)),
        make_pbr_mat("BG_Spine",  "#556169", "#424D54", "#323A40", "#38312A", rough=0.90, metallic=0.0, noise_scale=28, bump_strength=0.08),
        make_pbr_mat("BG_Label",  "#E6DEC9", "#D7CCB4", "#C3B69D", "#8A7D66", rough=0.90, metallic=0.0, noise_scale=22, bump_strength=0.04),
        make_pbr_mat("BG_Coral",  "#B8766A", "#9B5F54", "#7D4940", "#4A342E", rough=0.88, metallic=0.0, noise_scale=26, bump_strength=0.05),
        make_pbr_mat("BG_Stitch", "#CBC1AA", "#B5AA92", "#9A8F77", "#6E6553", rough=0.92, metallic=0.0, noise_scale=30, bump_strength=0.05),
    ]

    bm = bmesh.new()
    # Upright dimensions: X=0.266m (0.95 studs), Y=0.022m (0.08 studs), Z=0.350m (1.25 studs)
    # Front cover faces -Y!

    # Stacked inner paper pages (slightly recessed inside cover lip on +X, +Z, -Z!)
    box_m(bm, (0.252, 0.0155, 0.340), (0.002, 0.0, 0.0), bevel_m=0.001, mat_index=1)

    # Front cardboard cover (-Y) with subtle bevels (slight worn overhang past pages)
    box_m(bm, (0.264, 0.0040, 0.348), (0.0, -0.0096, 0.0), bevel_m=0.0014, mat_index=0)
    # Back cardboard cover (+Y)
    box_m(bm, (0.264, 0.0040, 0.348), (0.0, +0.0096, 0.0), bevel_m=0.0014, mat_index=0)

    # Subtle worn corner wear scuff patch tucked cleanly onto top-right cover edge
    box_m(bm, (0.018, 0.0044, 0.018), (0.121, -0.0098, 0.163), bevel_m=0.001, mat_index=3)

    # Cloth binding spine tape wrapping left (-X) edge cleanly
    box_m(bm, (0.026, 0.0252, 0.350), (-0.121, 0.0, 0.0), bevel_m=0.002, mat_index=2)
    # Stitched thread binding bumps along the spine (-Y and +Y faces)
    for sz in (-0.125, -0.045, +0.045, +0.125):
        box_m(bm, (0.005, 0.0272, 0.018), (-0.119, 0.0, sz), bevel_m=0.0008, mat_index=5)

    # Vintage cream front cover label patch (slightly proud of front cover, ZERO text/logos!)
    box_m(bm, (0.146, 0.0024, 0.088), (0.012, -0.0120, +0.056), bevel_m=0.0006, mat_index=3)
    # Two thin decorative muted-pastel ruled stripes inside label patch (unmistakable school sketchbook feel!)
    box_m(bm, (0.120, 0.0018, 0.009), (0.012, -0.0132, +0.072), bevel_m=0.0004, mat_index=4)
    box_m(bm, (0.092, 0.0018, 0.006), (0.012, -0.0132, +0.050), bevel_m=0.0004, mat_index=2)
    box_m(bm, (0.072, 0.0018, 0.005), (0.012, -0.0132, +0.034), bevel_m=0.0004, mat_index=0)

    # Quiet thin cloth bookmark ribbon peeking subtly from the bottom page edge
    box_m(bm, (0.014, 0.0026, 0.026), (0.036, 0.000, -0.172), rot_euler=(0.0, math.radians(-8.0), 0.0), bevel_m=0.0004, mat_index=4)

    obj = finalize_prop_mesh("buku_gambar_laras_1996", bm, mats, island_margin=0.02)
    meta = validate_prop(obj, max_tris=2400, require_closed=True)
    texs = bake_single_obj(obj, "buku_gambar_laras_1996", metallic_val=0.0, tex_size=512)
    glb = os.path.join(MESH_DIR, "buku_gambar_laras_1996.glb")
    kl.export_roblox_glb(obj, glb)
    return obj, meta, glb, texs


# =============================================================================
# 4. FOTO KELUARGA LARAS 1996 (Tabletop Teak Picture Frame + Separate UV Canvas)
#    ~0.85 W x 1.05 H studs (0.238m x 0.294m), stand kicks back compactly (~0.19 studs D)
#    Front = -Y, sitting solidly on Z = 0!
# =============================================================================

def _make_photo_canvas_obj(img_path, x_half, z_bot, z_top, y_front, y_back):
    """Create a watertight thin rectangular canvas mesh whose -Y front face maps EXACTLY (0..1, 0..1)."""
    bm = bmesh.new()
    # Verts: 0..3 front (-Y), 4..7 back (+Y)
    v0 = bm.verts.new(Vector((-x_half, y_front, z_bot)))
    v1 = bm.verts.new(Vector((+x_half, y_front, z_bot)))
    v2 = bm.verts.new(Vector((+x_half, y_front, z_top)))
    v3 = bm.verts.new(Vector((-x_half, y_front, z_top)))
    v4 = bm.verts.new(Vector((-x_half, y_back, z_bot)))
    v5 = bm.verts.new(Vector((+x_half, y_back, z_bot)))
    v6 = bm.verts.new(Vector((+x_half, y_back, z_top)))
    v7 = bm.verts.new(Vector((-x_half, y_back, z_top)))

    f_front = bm.faces.new((v0, v1, v2, v3))   # Normal -Y (facing viewer in Blender!)
    bm.faces.new((v5, v4, v7, v6))             # Back +Y
    bm.faces.new((v4, v0, v3, v7))             # Left -X
    bm.faces.new((v1, v5, v6, v2))             # Right +X
    bm.faces.new((v4, v5, v1, v0))             # Bottom -Z
    bm.faces.new((v3, v2, v6, v7))             # Top +Z
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        if f == f_front:
            # Map upright looking from -Y toward +Y: left=-X -> u=0, right=+X -> u=1, bottom -> v=0, top -> v=1
            for loop in f.loops:
                co = loop.vert.co
                u = (co.x + x_half) / (2.0 * x_half)
                v = (co.z - z_bot) / (z_top - z_bot)
                loop[uv_layer].uv = (u, v)
        else:
            for loop in f.loops:
                loop[uv_layer].uv = (0.02, 0.02)  # Sample clean cream print border!

    mesh = bpy.data.meshes.new("foto_keluarga_laras_canvas")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("foto_keluarga_laras_canvas", mesh)
    bpy.context.collection.objects.link(obj)

    mat = bpy.data.materials.new("M_FotoKeluargaLaras_Canvas")
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.62  # Semi-matte photographic print under flat glass feel
    ti = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(img_path, check_existing=True)
    img.colorspace_settings.name = "sRGB"
    ti.image = img
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    obj.data.materials.append(mat)
    return obj


def build_foto_keluarga_laras_1996():
    reset_scene_clean()
    # Locked walnut-teak matching prop_pigura_kalender_1996_high!
    # 0=walnut-teak stepped frame, 1=hardboard dark back, 2=cream mat border, 3=aged brass hinge
    mats = [
        make_pbr_mat("FK_Teak",  "#684633", "#563B2C", "#3A261B", "#261A12", rough=0.68, metallic=0.0, noise_scale=22, bump_strength=0.06, stretch_vec=(1.8, 3.0, 9.0)),
        make_pbr_mat("FK_Back",  "#594738", "#48382C", "#362A20", "#292018", rough=0.88, metallic=0.0, noise_scale=26, bump_strength=0.08),
        make_pbr_mat("FK_Mat",   "#E4DCC9", "#D7CEBA", "#C3B9A4", "#928671", rough=0.90, metallic=0.0, noise_scale=24, bump_strength=0.03),
        make_pbr_mat("FK_Brass", "#B69650", "#95783A", "#705929", "#463720", rough=0.58, metallic=0.62, noise_scale=28, bump_strength=0.04),
    ]

    bm = bmesh.new()
    # Outer frame size: W = 0.238m (0.85 studs), H = 0.294m (1.05 studs), resting on Z=0!
    hw = 0.119
    h = 0.294
    rail = 0.024
    frame_d = 0.020
    # Slight upright backward tilt? Keep frame vertical with compact rear easel leg kicking back cleanly to +0.056m (0.20 studs total depth!)
    # Front face of frame rails at Y = -0.010, back face at Y = +0.010
    # Outer stepped moulding rails (4 separate miter-like butt-jointed closed boxes, zero coplanar overlaps!)
    # Left & right vertical stiles (full height)
    for sx in (-1.0, 1.0):
        box_m(bm, (rail, frame_d, h), (sx * (hw - rail * 0.5), 0.0, h * 0.5), bevel_m=0.0022, mat_index=0)
        # Inner stepped bevel lip slightly proud? Actually slightly recessed inside front!
        box_m(bm, (0.008, frame_d - 0.006, h - rail * 1.9), (sx * (hw - rail - 0.003), +0.002, h * 0.5), bevel_m=0.0008, mat_index=0)
    # Top & bottom horizontal rails (tucked strictly between left & right stiles -> zero Z-fighting!)
    inner_w = (hw - rail) * 2.0 - 0.0004
    box_m(bm, (inner_w, frame_d, rail), (0.0, 0.0, h - rail * 0.5), bevel_m=0.0022, mat_index=0)
    box_m(bm, (inner_w, frame_d, rail), (0.0, 0.0, rail * 0.5), bevel_m=0.0022, mat_index=0)
    box_m(bm, (inner_w - 0.012, frame_d - 0.006, 0.008), (0.0, +0.002, h - rail - 0.003), bevel_m=0.0008, mat_index=0)
    box_m(bm, (inner_w - 0.012, frame_d - 0.006, 0.008), (0.0, +0.002, rail + 0.003), bevel_m=0.0008, mat_index=0)

    # Single solid cream mat backing slab spanning full inner recess (ZERO vertical seam slits!)
    mat_t = 0.012
    box_m(bm, (hw * 2.0 - 0.014, 0.008, h - 0.014), (0.0, +0.008, h * 0.5), bevel_m=0.0008, mat_index=1)
    box_m(bm, (hw * 2.0 - 0.028, 0.004, h - 0.028), (0.0, +0.0025, h * 0.5), bevel_m=0.0004, mat_index=2)
    open_hw = hw - rail - 0.006 - mat_t  # 0.077m -> photo width = 0.154m
    open_z0 = rail + 0.006 + mat_t       # 0.042m
    open_z1 = h - rail - 0.006 - mat_t   # 0.252m -> photo height = 0.210m

    # Small brass hinge bracket & retaining turn-buttons on rear hardboard
    box_m(bm, (0.036, 0.006, 0.022), (0.0, +0.014, 0.174), bevel_m=0.001, mat_index=3)
    for sx, sz in [(-0.088, 0.070), (0.088, 0.070), (-0.088, 0.224), (0.088, 0.224)]:
        box_m(bm, (0.012, 0.004, 0.024), (sx, +0.013, sz), rot_euler=(0.0, math.radians(18.0 if sx > 0 else -18.0), 0.0), bevel_m=0.0005, mat_index=3)

    # Exact point-to-point angled rear easel leg (NEVER guess Euler sign!) from brass hinge down to ground heel pad!
    p_top = Vector((0.0, +0.014, 0.170))
    p_bot = Vector((0.0, +0.048, 0.004))
    dv = p_bot - p_top
    leg_len = dv.length
    mid = (p_top + p_bot) * 0.5
    rot_m = dv.normalized().to_track_quat("Z", "Y").to_matrix()
    ret = bmesh.ops.create_cube(bm, size=1.0)
    lverts = ret["verts"]
    for v in lverts:
        p = Vector((v.co.x * 0.056, v.co.y * 0.009, v.co.z * leg_len))
        v.co = (rot_m @ p) + mid
    ledges = list({e for v in lverts for e in v.link_edges})
    for f in {f for v in lverts for f in v.link_faces}:
        f.material_index = 1
    ret_b = bmesh.ops.bevel(bm, geom=ledges, offset=0.0012, segments=1, affect="EDGES", clamp_overlap=True)
    for bf in ret_b.get("faces", []):
        bf.material_index = 1
    # Flat horizontal heel pad centered cleanly around leg base, resting flush on Z=0!
    box_m(bm, (0.058, 0.018, 0.007), (0.0, +0.048, 0.0035), bevel_m=0.0008, mat_index=1)

    frame_obj = finalize_prop_mesh("foto_keluarga_laras_frame", bm, mats, island_margin=0.02)
    meta_frame = validate_prop(frame_obj, max_tris=2000, require_closed=True)
    texs = bake_single_obj(frame_obj, "foto_keluarga_laras_frame", metallic_val=0.0, tex_size=512)

    # Separate flat UV-mapped photo canvas seated cleanly 0.0015m proud of solid cream mat backing!
    photo_png = os.path.join(ACT1C_TEX_DIR, "foto_keluarga_laras_1996.png")
    if not os.path.exists(photo_png):
        raise FileNotFoundError(f"Missing {photo_png} — run make_act1c_textures.py first!")
    canvas_obj = _make_photo_canvas_obj(photo_png, open_hw + 0.001, open_z0 - 0.001, open_z1 + 0.001, y_front=-0.0022, y_back=+0.0008)
    meta_canvas = validate_prop(canvas_obj, max_tris=100, require_closed=True)

    # Export BOTH objects together into foto_keluarga_laras_1996.glb
    glb = os.path.join(MESH_DIR, "foto_keluarga_laras_1996.glb")
    kl.ensure_dir(MESH_DIR)
    bpy.ops.object.select_all(action="DESELECT")
    frame_obj.select_set(True)
    canvas_obj.select_set(True)
    bpy.context.view_layer.objects.active = frame_obj
    bpy.ops.export_scene.gltf(
        filepath=glb,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
    )

    combined_tris = meta_frame["triangles"] + meta_canvas["triangles"]
    # Combined bounding box in studs
    all_pts = [v.co for o in (frame_obj, canvas_obj) for v in o.data.vertices]
    dims_m = [max(p[i] for p in all_pts) - min(p[i] for p in all_pts) for i in range(3)]
    dims_studs = [round(d / STUD, 2) for d in dims_m]
    meta = {
        "name": "foto_keluarga_laras_1996",
        "triangles": combined_tris,
        "parts": [meta_frame, meta_canvas],
        "nonManifoldEdges": meta_frame["nonManifoldEdges"] + meta_canvas["nonManifoldEdges"],
        "invertedIslands": meta_frame["invertedIslands"] + meta_canvas["invertedIslands"],
        "dimensionsStuds": dims_studs,
    }
    return [frame_obj, canvas_obj], meta, glb, texs


# =============================================================================
# Studio Render Previews (CYCLES CPU, Inspect Every Prop + Rear/Angle + Lineup)
# =============================================================================

def setup_studio_world_and_lights(scene, target=(0, 0, 0), dist=0.55):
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
        ("Key",  (-1.0, -1.4, 1.3), 18.0 * (dist / 0.55) ** 2, 0.85 * dist),
        ("Fill", ( 1.3, -0.9, 0.9),  9.0 * (dist / 0.55) ** 2, 0.95 * dist),
        ("Rim",  ( 0.2,  1.4, 1.2), 11.0 * (dist / 0.55) ** 2, 0.85 * dist),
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
        ("kunci_pas_1996",           (0.24, -0.22, 0.40), (0.0, 0.0, 0.0), 0.46),
        ("sekring_keramik_1996",     (0.16, -0.18, 0.14), (0.0, 0.0, 0.0), 0.26),
        ("buku_gambar_laras_1996",   (0.32, -0.62, 0.14), (0.0, 0.0, 0.0), 0.62),
        ("foto_keluarga_laras_1996", (0.24, -0.58, 0.22), (0.0, 0.0, 0.145), 0.58),
    ]
    for name, eye, tgt, dist in shots:
        reset_scene_clean()
        bpy.ops.import_scene.gltf(filepath=os.path.join(MESH_DIR, f"{name}.glb"))
        cam = setup_studio_world_and_lights(bpy.context.scene, target=tgt, dist=dist)
        render_view(cam, eye, tgt, os.path.join(PREV_DIR, f"{name}_preview.png"))
        if name == "foto_keluarga_laras_1996":
            # Rear 3/4 view pulled back cleanly confirming angled easel stand grounds solidly into heel pad on Z=0!
            render_view(cam, (0.38, +0.44, 0.20), (0.0, 0.02, 0.125), os.path.join(PREV_DIR, "foto_keluarga_laras_rear.png"))

    # Full lineup of all 4 GLBs side by side for scale & cohesion check (generous frame margin!)
    reset_scene_clean()
    placements = [
        ("kunci_pas_1996",           (-0.42, 0.0, 0.012), (0.0, 0.0, math.radians(-18))),
        ("sekring_keramik_1996",     (-0.18, 0.0, 0.059), (0.0, 0.0, math.radians(20))),
        ("buku_gambar_laras_1996",   (+0.10, 0.0, 0.175), (0.0, 0.0, math.radians(-14))),
        ("foto_keluarga_laras_1996", (+0.42, 0.0, 0.000), (0.0, 0.0, math.radians(16))),
    ]
    for name, loc, rot in placements:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(MESH_DIR, f"{name}.glb"))
        for o in set(bpy.data.objects) - before:
            if o.parent is None:
                o.location = Vector(loc)
                o.rotation_euler = Euler(rot, "XYZ")
    cam = setup_studio_world_and_lights(bpy.context.scene, target=(0.0, 0.0, 0.13), dist=1.35)
    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 620
    render_view(cam, (0.04, -1.68, 0.46), (0.0, 0.0, 0.135), os.path.join(PREV_DIR, "all_4_props_lineup.png"))


def main():
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(PREV_DIR)
    manifest = {}
    for name, fn in [
        ("kunci_pas_1996", build_kunci_pas_1996),
        ("sekring_keramik_1996", build_sekring_keramik_1996),
        ("buku_gambar_laras_1996", build_buku_gambar_laras_1996),
        ("foto_keluarga_laras_1996", build_foto_keluarga_laras_1996),
    ]:
        _, meta, glb, _ = fn()
        print(f"[BUILT] {name}: tris={meta['triangles']}, nonManifold={meta['nonManifoldEdges']}, inverted={meta['invertedIslands']}, dimsStuds={meta['dimensionsStuds']} -> {glb}")
        manifest[name] = {**meta, "glb": glb}

    render_prop_previews()
    out_json = os.path.join(PREV_DIR, "manifest.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"[ACT1C PROPS COMPLETE] Manifest -> {out_json}")


if __name__ == "__main__":
    main()
