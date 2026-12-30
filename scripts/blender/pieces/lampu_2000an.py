"""Desa Wening — 24. Early-2000s Indonesian Village Horror Lamps Kit.

Builds 3 iconic 2000s Indonesian kampung lamp assemblies, each exported with two
cleanly separated MeshParts inside one GLB Model (`*_body` baked PBR + `*_bohlam`
frosted glass bulb so Roblox Studio can drive dim Neon glow + directional SpotLight):

1. lampu_jalan_2000an_high.glb  — PJU jalan kampung tahun 2000an: klem tiang besi,
   pipa angsa melengkung, kap seng bergelombang hijau tua berkarat, fiting hitam,
   kawat pelindung, dan bohlam pijar/merkuri tua.
2. lampu_teras_2000an_high.glb  — Lampu tempel dinding/teras rumah tahun 2000an:
   roset dinding oktagonal, pipa siku pendek, kap enamel hijau tua & putih kusam,
   fiting bakelit hitam, dan bohlam redup.
3. lampu_gantung_2000an_high.glb — Lampu gantung kabel plafon pos ronda/warung/gubuk:
   dudukan plafon, kabel pilin hitam, piringan seng enamel klasik, dan bohlam hangat.
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")


def reset_scene_clean():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("L2K_"):
            bpy.data.materials.remove(mat)
    for img in list(bpy.data.images):
        if img.name.startswith("L2K_"):
            bpy.data.images.remove(img)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def make_weathered_metal_mat(
    name: str,
    hi_hex: str,
    mid_hex: str,
    lo_hex: str,
    rust_hex: str = "#4C2B1A",
    rust_amount: float = 0.35,
    roughness_base: float = 0.62,
    metallic: float = 0.30,
    noise_scale: float = 12.0,
    bump_str: float = 0.25,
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
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(
        rc.color_ramp,
        [
            (0.20, kl.hex_to_linear(lo_hex)),
            (0.55, kl.hex_to_linear(mid_hex)),
            (0.86, kl.hex_to_linear(hi_hex)),
        ],
    )
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])

    # Fine rust / grime blotches
    n_rust = nt.nodes.new("ShaderNodeTexNoise")
    n_rust.inputs["Scale"].default_value = noise_scale * 0.55
    n_rust.inputs["Detail"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], n_rust.inputs["Vector"])

    r_mask = nt.nodes.new("ShaderNodeValToRGB")
    thresh = max(0.32, 0.78 - rust_amount * 0.5)
    set_ramp_stops(
        r_mask.color_ramp,
        [
            (thresh, (0.0, 0.0, 0.0, 1.0)),
            (min(0.95, thresh + 0.14), (1.0, 1.0, 1.0, 1.0)),
        ],
    )
    nt.links.new(n_rust.outputs["Fac"], r_mask.inputs["Fac"])

    mx_rust = nt.nodes.new("ShaderNodeMix")
    mx_rust.data_type = "RGBA"
    nt.links.new(r_mask.outputs["Color"], mx_rust.inputs["Factor"])
    nt.links.new(rc.outputs["Color"], mx_rust.inputs[6])
    mx_rust.inputs[7].default_value = kl.hex_to_linear(rust_hex)

    # Local AO darkening in crevices & joints
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = True
    ao.inputs["Distance"].default_value = 0.16
    r_ao = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(r_ao.color_ramp, [(0.0, (0.42, 0.42, 0.42, 1.0)), (0.85, (1.0, 1.0, 1.0, 1.0))])
    nt.links.new(ao.outputs["AO"], r_ao.inputs["Fac"])

    mx_ao = nt.nodes.new("ShaderNodeMix")
    mx_ao.data_type = "RGBA"
    mx_ao.blend_type = "MULTIPLY"
    mx_ao.inputs["Factor"].default_value = 1.0
    nt.links.new(mx_rust.outputs[2], mx_ao.inputs[6])
    nt.links.new(r_ao.outputs["Color"], mx_ao.inputs[7])
    nt.links.new(mx_ao.outputs[2], bsdf.inputs["Base Color"])

    # Rougher on rusted spots
    mx_rgh = nt.nodes.new("ShaderNodeMix")
    mx_rgh.data_type = "FLOAT"
    nt.links.new(r_mask.outputs["Color"], mx_rgh.inputs["Factor"])
    mx_rgh.inputs[2].default_value = roughness_base
    mx_rgh.inputs[3].default_value = min(0.95, roughness_base + 0.30)
    nt.links.new(mx_rgh.outputs[0], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(n_rust.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_bulb_mat(name: str):
    """Dim dusty 2000s amber-cream frosted glass texture."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.28
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 18.0
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(
        rc.color_ramp,
        [
            (0.25, kl.hex_to_linear("#B89552")),
            (0.60, kl.hex_to_linear("#DFBE7A")),
            (0.90, kl.hex_to_linear("#F0D79A")),
        ],
    )
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])
    nt.links.new(rc.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def add_swept_tube(
    bm: bmesh.types.BMesh,
    pts_studs: list[tuple[float, float, float]],
    radii_studs: list[float] | float,
    segs: int = 10,
    mat_index: int = 0,
    closed_loop: bool = False,
):
    """Build a watertight manifold swept tube along pts_studs."""
    n = len(pts_studs)
    if n < 2:
        return
    if isinstance(radii_studs, (int, float)):
        rlist = [float(radii_studs)] * n
    else:
        rlist = list(radii_studs)

    rings = []
    prev_up = Vector((0.0, 0.0, 1.0))
    for i in range(n):
        p = Vector(pts_studs[i]) * STUD
        if closed_loop:
            p_prev = Vector(pts_studs[(i - 1) % n]) * STUD
            p_next = Vector(pts_studs[(i + 1) % n]) * STUD
            tangent = (p_next - p_prev).normalized()
        else:
            if i == 0:
                tangent = (Vector(pts_studs[1]) * STUD - p).normalized()
            elif i == n - 1:
                tangent = (p - Vector(pts_studs[n - 2]) * STUD).normalized()
            else:
                tangent = (Vector(pts_studs[i + 1]) * STUD - Vector(pts_studs[i - 1]) * STUD).normalized()

        if abs(tangent.dot(prev_up)) > 0.96:
            prev_up = Vector((1.0, 0.0, 0.0)) if abs(tangent.x) < 0.9 else Vector((0.0, 1.0, 0.0))
        side = tangent.cross(prev_up).normalized()
        up = side.cross(tangent).normalized()
        prev_up = up

        rad = rlist[i] * STUD
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            vco = p + (side * math.cos(ang) + up * math.sin(ang)) * rad
            ring.append(bm.verts.new(vco))
        rings.append(ring)

    ring_count = len(rings)
    limit = ring_count if closed_loop else ring_count - 1
    for i in range(limit):
        r0 = rings[i]
        r1 = rings[(i + 1) % ring_count]
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new([r0[s], r0[s2], r1[s2], r1[s]])
            f.material_index = mat_index

    if not closed_loop:
        f_start = bm.faces.new(list(reversed(rings[0])))
        f_start.material_index = mat_index
        f_end = bm.faces.new(rings[-1])
        f_end.material_index = mat_index


def add_enamel_shade(
    bm: bmesh.types.BMesh,
    center_studs: tuple[float, float, float],
    axis_dir: tuple[float, float, float],
    profile_outer: list[tuple[float, float]],
    thickness_studs: float = 0.07,
    segs: int = 16,
    flute_amp: float = 0.0,
    flute_count: int = 12,
    mat_outer: int = 1,
    mat_rim: int = 2,
    mat_inner: int = 3,
):
    """Build a watertight double-walled vintage tin/enamel cone shade oriented along axis_dir (top -> bottom)."""
    ax = Vector(axis_dir).normalized()
    ref = Vector((1.0, 0.0, 0.0)) if abs(ax.x) < 0.9 else Vector((0.0, 1.0, 0.0))
    u = ax.cross(ref).normalized()
    v = ax.cross(u).normalized()
    origin = Vector(center_studs) * STUD

    def make_ring(z_s, rad_s, flute_scale):
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            scallop = 1.0 + flute_scale * math.sin(ang * flute_count) if flute_scale > 0 else 1.0
            r = rad_s * scallop * STUD
            pos = origin + ax * (z_s * STUD) + (u * math.cos(ang) + v * math.sin(ang)) * r
            ring.append(bm.verts.new(pos))
        return ring

    # Outer rings (from top z=high to bottom z=low), then inner rings (from bottom back to top)
    outer_rings = []
    for idx, (z_s, r_s) in enumerate(profile_outer):
        # Stronger corrugation toward the wide flared skirt
        t = idx / max(1, len(profile_outer) - 1)
        f_s = flute_amp * (t ** 1.15)
        outer_rings.append(make_ring(z_s, r_s, f_s))

    inner_rings = []
    for idx in range(len(profile_outer) - 1, -1, -1):
        z_s, r_s = profile_outer[idx]
        t = idx / max(1, len(profile_outer) - 1)
        f_s = flute_amp * (t ** 1.15)
        # Offset slightly inward and upward/toward top
        r_in = max(0.10, r_s - thickness_studs * 0.72)
        z_in = z_s + thickness_studs * 0.72
        inner_rings.append(make_ring(z_in, r_in, f_s * 0.65))

    all_rings = outer_rings + inner_rings
    n_outer = len(outer_rings)
    n_all = len(all_rings)

    for i in range(n_all):
        r0 = all_rings[i]
        r1 = all_rings[(i + 1) % n_all]
        if i < n_outer - 1:
            m_idx = mat_outer
        elif i == n_outer - 1:
            m_idx = mat_rim
        elif i < n_all - 1:
            m_idx = mat_inner
        else:
            m_idx = mat_outer
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new([r0[s], r0[s2], r1[s2], r1[s]])
            f.material_index = m_idx


def add_teardrop_bulb(
    bm: bmesh.types.BMesh,
    center_studs: tuple[float, float, float],
    axis_dir: tuple[float, float, float],
    rad_studs: float = 0.24,
    len_studs: float = 0.56,
    segs: int = 12,
    mat_index: int = 0,
):
    """Create a closed watertight pear/teardrop incandescent bulb along axis_dir (socket -> tip)."""
    ax = Vector(axis_dir).normalized()
    ref = Vector((1.0, 0.0, 0.0)) if abs(ax.x) < 0.9 else Vector((0.0, 1.0, 0.0))
    u = ax.cross(ref).normalized()
    v = ax.cross(u).normalized()
    c = Vector(center_studs) * STUD

    # Pear/bulb normalized axial profile (t in 0..1 from neck at top down to rounded tip)
    prof = [
        (0.00, 0.36),
        (0.22, 0.48),
        (0.45, 0.86),
        (0.66, 1.00),
        (0.84, 0.85),
        (0.95, 0.48),
    ]
    top_v = bm.verts.new(c)
    bot_v = bm.verts.new(c + ax * (len_studs * STUD))

    rings = []
    for t, rmul in prof:
        ring = []
        r = rad_studs * rmul * STUD
        zoff = ax * (t * len_studs * STUD)
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            ring.append(bm.verts.new(c + zoff + (u * math.cos(ang) + v * math.sin(ang)) * r))
        rings.append(ring)

    for s in range(segs):
        s2 = (s + 1) % segs
        f_top = bm.faces.new([top_v, rings[0][s2], rings[0][s]])
        f_top.material_index = mat_index

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new([r0[s], r0[s2], r1[s2], r1[s]])
            f.material_index = mat_index

    last = rings[-1]
    for s in range(segs):
        s2 = (s + 1) % segs
        f_bot = bm.faces.new([last[s], last[s2], bot_v])
        f_bot.material_index = mat_index


def bake_single_obj(obj, tex_prefix: str, tex_size: int = 512, metallic_baked: float = 0.20):
    kl.ensure_dir(TEX_DIR)
    col_p = os.path.join(TEX_DIR, f"{tex_prefix}_color.png")
    rgh_p = os.path.join(TEX_DIR, f"{tex_prefix}_roughness.png")
    nrm_p = os.path.join(TEX_DIR, f"{tex_prefix}_normal.png")

    def nimg(nm, cs):
        old = bpy.data.images.get(nm)
        if old:
            bpy.data.images.remove(old)
        im = bpy.data.images.new(nm, width=tex_size, height=tex_size, alpha=False)
        im.colorspace_settings.name = cs
        return im

    ic = nimg(f"L2K_{tex_prefix}_C", "sRGB")
    ir = nimg(f"L2K_{tex_prefix}_R", "Non-Color")
    inrm = nimg(f"L2K_{tex_prefix}_N", "Non-Color")

    hidden = []
    for o in bpy.data.objects:
        if o != obj and o.type == "MESH":
            hidden.append((o, o.hide_render))
            o.hide_render = True

    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 16
    sc.cycles.use_denoising = True
    sc.render.bake.margin = 4
    sc.render.bake.use_clear = True
    try:
        sc.cycles.device = "GPU"
    except Exception:
        sc.cycles.device = "CPU"
    sc.render.bake.use_pass_direct = False
    sc.render.bake.use_pass_indirect = False
    sc.render.bake.use_pass_color = True

    created_nodes = []
    for mat in obj.data.materials:
        n = mat.node_tree.nodes.new("ShaderNodeTexImage")
        n.name = "BakeTarget"
        created_nodes.append((mat.node_tree, n))

    kl.select_only(obj)
    for btype, im, path in [("DIFFUSE", ic, col_p), ("ROUGHNESS", ir, rgh_p), ("NORMAL", inrm, nrm_p)]:
        for nt, tn in created_nodes:
            tn.image = im
            nt.nodes.active = tn
        bpy.ops.object.bake(type=btype)
        im.filepath_raw = path
        im.file_format = "PNG"
        im.save()

    for nt, tn in created_nodes:
        nt.nodes.remove(tn)
    for o, hr in hidden:
        o.hide_render = hr

    bmat = bpy.data.materials.new(f"L2K_{tex_prefix}_Baked")
    bmat.use_nodes = True
    nt = bmat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic_baked
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    for p, cs, sl in [(col_p, "sRGB", "Base Color"), (rgh_p, "Non-Color", "Roughness")]:
        im = bpy.data.images.load(p, check_existing=True)
        im.colorspace_settings.name = cs
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = im
        nt.links.new(tx.outputs["Color"], bsdf.inputs[sl])

    im_n = bpy.data.images.load(nrm_p, check_existing=True)
    im_n.colorspace_settings.name = "Non-Color"
    txn = nt.nodes.new("ShaderNodeTexImage")
    txn.image = im_n
    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(txn.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])

    obj.data.materials.clear()
    obj.data.materials.append(bmat)


def export_pair_glb(objs: list, out_path: str):
    kl.ensure_dir(os.path.dirname(out_path))
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_materials="EXPORT",
    )


def get_body_materials():
    # 0=galv steel pipe, 1=vintage dark green enamel, 2=rusted rim, 3=dirty cream inner reflector, 4=black bakelite/wire, 5=ceramic white
    return [
        make_weathered_metal_mat("L2K_GalvPipe", "#666C6F", "#4B5154", "#313638", "#50301E", 0.35, 0.56, 0.38, 10.0),
        make_weathered_metal_mat("L2K_EnamelGreen", "#26402C", "#1B2E20", "#111E15", "#562F1B", 0.32, 0.50, 0.16, 11.0),
        make_weathered_metal_mat("L2K_RustRim", "#593521", "#3F2314", "#28150C", "#663A22", 0.65, 0.84, 0.25, 16.0),
        make_weathered_metal_mat("L2K_EnamelWhite", "#B5AD99", "#8E8674", "#665E4E", "#4A3A28", 0.25, 0.44, 0.05, 9.0),
        make_weathered_metal_mat("L2K_Bakelite", "#242426", "#18181A", "#0E0E10", "#2A1E17", 0.10, 0.68, 0.05, 14.0),
        make_weathered_metal_mat("L2K_Ceramic", "#ACA89E", "#8A857B", "#69655C", "#4A3C2C", 0.12, 0.38, 0.00, 12.0),
    ]


def build_lampu_jalan():
    """PJU Jalan Kampung 2000an: Pole clamp + gooseneck arm (along -Y) + corrugated tin shade + wire guard + bulb."""
    reset_scene_clean()
    mats = get_body_materials()
    bm = bmesh.new()

    # 1. Pole clamp wrapping around 1x1 stud pole centered at (0,0,0)
    kl.add_box(bm, (1.22, 1.22, 0.36), (0.0, 0.0, 0.0), bevel_studs=0.04, mat_index=0)
    kl.add_box(bm, (1.22, 1.22, 0.32), (0.0, 0.0, -1.05), bevel_studs=0.04, mat_index=0)
    # Side clamping ears & hex bolts
    for sx in (-0.68, 0.68):
        kl.add_box(bm, (0.20, 0.34, 0.32), (sx, 0.0, 0.0), mat_index=2)
        kl.add_box(bm, (0.20, 0.34, 0.28), (sx, 0.0, -1.05), mat_index=2)
        kl.add_cyl(bm, 0.09, 0.38, (sx, 0.0, 0.0), segs=6, rot_euler=(math.pi * 0.5, 0, 0), mat_index=2)
    # Vertical steel spine strap linking upper & lower clamp
    kl.add_box(bm, (0.28, 0.20, 1.40), (0.0, -0.58, -0.52), mat_index=0)

    # 2. Curved gooseneck steel pipe arching from clamp up & forward toward -Y
    arm_pts = [
        (0.0, -0.56, 0.0),
        (0.0, -1.15, 0.65),
        (0.0, -2.00, 1.28),
        (0.0, -2.95, 1.56),
        (0.0, -3.65, 1.48),
        (0.0, -3.98, 1.18),
    ]
    add_swept_tube(bm, arm_pts, 0.13, segs=10, mat_index=0)
    # Angled diagonal support strut bracing lower clamp to mid arm
    kl.add_beam(bm, (0.0, -0.58, -1.02), (0.0, -2.10, 1.22), 0.12, 0.12, mat_index=2)

    # Black external electrical wire clipped under arm
    wire_pts = [
        (0.11, -0.60, -0.18),
        (0.11, -1.95, 1.12),
        (0.11, -3.55, 1.32),
        (0.06, -3.88, 1.05),
    ]
    add_swept_tube(bm, wire_pts, 0.045, segs=6, mat_index=4)

    # 3. Corrugated vintage green-enamel PJU reflector hood centered below tip
    hood_top = (0.0, -4.04, 1.12)
    hood_axis = (0.0, -0.22, -0.975)  # tilted 12.7 deg toward street (-Y)
    # Cast junction cap & bakelite/ceramic neck
    kl.add_cyl(bm, 0.24, 0.28, (0.0, -4.00, 1.18), segs=10, rot_euler=(0.22, 0, 0), mat_index=4)
    # Double-walled radial corrugated tin shade
    profile = [
        (0.00, 0.24),
        (0.12, 0.42),
        (0.28, 0.78),
        (0.46, 1.12),
        (0.55, 1.22),
    ]
    add_enamel_shade(
        bm,
        hood_top,
        hood_axis,
        profile,
        thickness_studs=0.06,
        segs=20,
        flute_amp=0.055,
        flute_count=10,
        mat_outer=1,
        mat_rim=2,
        mat_inner=3,
    )

    # Thin iron guard ring under shade edge
    ax_v = Vector(hood_axis).normalized()
    guard_c = Vector(hood_top) + ax_v * 0.66
    guard_pts = []
    for s in range(12):
        ang = 2.0 * math.pi * s / 12
        # Perpendicular circle around hood axis
        p = guard_c + Vector((math.cos(ang) * 0.92, math.sin(ang) * 0.92 * 0.975, -math.sin(ang) * 0.92 * 0.22))
        guard_pts.append((p.x, p.y, p.z))
    add_swept_tube(bm, guard_pts, 0.032, segs=6, mat_index=2, closed_loop=True)
    # 2 guard struts connecting rim ring to guard ring
    for sx in (-0.90, 0.90):
        p_rim = Vector(hood_top) + ax_v * 0.53 + Vector((sx * 1.12, 0, 0))
        p_grd = guard_c + Vector((sx * 0.92, 0, 0))
        kl.add_beam(bm, (p_rim.x, p_rim.y, p_rim.z), (p_grd.x, p_grd.y, p_grd.z), 0.05, 0.05, mat_index=2)

    body_obj = kl.finalize_mesh("lampu_jalan_body", bm, mats, island_margin=0.015)
    meta_b = kl.validate_piece(body_obj, max_tris=1800, require_closed=True)
    bake_single_obj(body_obj, "lampu_jalan_2000an", tex_size=512, metallic_baked=0.25)

    # 4. Separate bulb MeshPart tucked cleanly inside reflector socket
    bm_bulb = bmesh.new()
    bulb_base = Vector(hood_top) + ax_v * 0.14
    add_teardrop_bulb(
        bm_bulb,
        (bulb_base.x, bulb_base.y, bulb_base.z),
        hood_axis,
        rad_studs=0.28,
        len_studs=0.68,
        segs=12,
        mat_index=0,
    )
    bulb_obj = kl.finalize_mesh("lampu_jalan_bohlam", bm_bulb, [make_bulb_mat("L2K_BulbGlow")], island_margin=0.02)
    meta_g = kl.validate_piece(bulb_obj, max_tris=250, require_closed=True)
    bake_single_obj(bulb_obj, "lampu_2000an_bohlam", tex_size=256, metallic_baked=0.0)

    out_p = os.path.join(MESH_DIR, "lampu_jalan_2000an_high.glb")
    export_pair_glb([body_obj, bulb_obj], out_p)
    print(f"LAMP [lampu_jalan_2000an_high.glb ]: body={meta_b['triangles']}t nm={meta_b['nonManifoldEdges']} inv={meta_b['invertedIslands']} | bulb={meta_g['triangles']}t dims={meta_b['dimensionsStuds']}")
    return [body_obj, bulb_obj]


def build_lampu_teras():
    """Lampu Tempel Dinding/Teras Tahun 2000an: Wall rosette + S-arm (along -Y) + conical enamel shade + bulb."""
    reset_scene_clean()
    mats = get_body_materials()
    bm = bmesh.new()

    # 1. Wall mounting rosette plate at Y=0 facing -Y
    kl.add_cyl(bm, 0.34, 0.12, (0.0, -0.06, 0.0), segs=8, rot_euler=(math.pi * 0.5, 0, 0), mat_index=4)
    kl.add_cyl(bm, 0.16, 0.16, (0.0, -0.14, 0.0), segs=8, rot_euler=(math.pi * 0.5, 0, 0), mat_index=0)

    # 2. Short S-curve wall pipe extending out toward -Y (~1.65 studs reach)
    arm_pts = [
        (0.0, -0.16, 0.0),
        (0.0, -0.58, 0.24),
        (0.0, -1.12, 0.28),
        (0.0, -1.48, 0.08),
        (0.0, -1.62, -0.18),
    ]
    add_swept_tube(bm, arm_pts, 0.09, segs=8, mat_index=0)
    kl.add_beam(bm, (0.0, -0.14, -0.22), (0.0, -0.95, 0.24), 0.075, 0.075, mat_index=2)

    # 3. Black E27 fitting & ceramic ring + enamel conical shade
    kl.add_cyl(bm, 0.16, 0.24, (0.0, -1.64, -0.22), segs=10, rot_euler=(0.14, 0, 0), mat_index=4)
    hood_top = (0.0, -1.66, -0.28)
    hood_axis = (0.0, -0.12, -0.993)
    profile = [
        (0.00, 0.18),
        (0.14, 0.38),
        (0.32, 0.68),
        (0.42, 0.76),
    ]
    add_enamel_shade(
        bm,
        hood_top,
        hood_axis,
        profile,
        thickness_studs=0.05,
        segs=16,
        flute_amp=0.0,
        mat_outer=1,
        mat_rim=2,
        mat_inner=3,
    )

    body_obj = kl.finalize_mesh("lampu_teras_body", bm, mats, island_margin=0.015)
    meta_b = kl.validate_piece(body_obj, max_tris=1200, require_closed=True)
    bake_single_obj(body_obj, "lampu_teras_2000an", tex_size=512, metallic_baked=0.22)

    bm_bulb = bmesh.new()
    ax_v = Vector(hood_axis).normalized()
    bulb_base = Vector(hood_top) + ax_v * 0.14
    add_teardrop_bulb(
        bm_bulb,
        (bulb_base.x, bulb_base.y, bulb_base.z),
        hood_axis,
        rad_studs=0.22,
        len_studs=0.52,
        segs=10,
        mat_index=0,
    )
    bulb_obj = kl.finalize_mesh("lampu_teras_bohlam", bm_bulb, [make_bulb_mat("L2K_BulbTeras")], island_margin=0.02)
    meta_g = kl.validate_piece(bulb_obj, max_tris=250, require_closed=True)
    bake_single_obj(bulb_obj, "lampu_2000an_bohlam", tex_size=256, metallic_baked=0.0)

    out_p = os.path.join(MESH_DIR, "lampu_teras_2000an_high.glb")
    export_pair_glb([body_obj, bulb_obj], out_p)
    print(f"LAMP [lampu_teras_2000an_high.glb ]: body={meta_b['triangles']}t nm={meta_b['nonManifoldEdges']} inv={meta_b['invertedIslands']} | bulb={meta_g['triangles']}t dims={meta_b['dimensionsStuds']}")
    return [body_obj, bulb_obj]


def build_lampu_gantung():
    """Lampu Gantung Plafon Pos Ronda / Warung / Gubuk 2000an: Ceiling rose at Z=0, cord dropping down to saucer enamel shade + bulb."""
    reset_scene_clean()
    mats = get_body_materials()
    bm = bmesh.new()

    # 1. Ceiling bakelite mount plate at Z=0
    kl.add_cyl(bm, 0.28, 0.10, (0.0, 0.0, -0.05), segs=10, mat_index=4)
    # Black electrical cord hanging down to shade at Z=-1.55
    add_swept_tube(bm, [(0.0, 0.0, -0.08), (0.0, 0.0, -1.52)], 0.055, segs=6, mat_index=4)
    # Ceramic/bakelite lamp socket collar
    kl.add_cyl(bm, 0.15, 0.28, (0.0, 0.0, -1.56), segs=10, mat_index=4)
    kl.add_cyl(bm, 0.17, 0.10, (0.0, 0.0, -1.68), segs=10, mat_index=5)

    # 2. Classic flared vintage enamel saucer shade
    hood_top = (0.0, 0.0, -1.66)
    hood_axis = (0.0, 0.0, -1.0)
    profile = [
        (0.00, 0.18),
        (0.12, 0.42),
        (0.28, 0.76),
        (0.38, 0.88),
    ]
    add_enamel_shade(
        bm,
        hood_top,
        hood_axis,
        profile,
        thickness_studs=0.05,
        segs=16,
        flute_amp=0.025,
        flute_count=12,
        mat_outer=1,
        mat_rim=2,
        mat_inner=3,
    )

    body_obj = kl.finalize_mesh("lampu_gantung_body", bm, mats, island_margin=0.015)
    meta_b = kl.validate_piece(body_obj, max_tris=1200, require_closed=True)
    bake_single_obj(body_obj, "lampu_gantung_2000an", tex_size=512, metallic_baked=0.22)

    bm_bulb = bmesh.new()
    add_teardrop_bulb(
        bm_bulb,
        (0.0, 0.0, -1.78),
        hood_axis,
        rad_studs=0.24,
        len_studs=0.58,
        segs=10,
        mat_index=0,
    )
    bulb_obj = kl.finalize_mesh("lampu_gantung_bohlam", bm_bulb, [make_bulb_mat("L2K_BulbGantung")], island_margin=0.02)
    meta_g = kl.validate_piece(bulb_obj, max_tris=250, require_closed=True)
    bake_single_obj(bulb_obj, "lampu_2000an_bohlam", tex_size=256, metallic_baked=0.0)

    out_p = os.path.join(MESH_DIR, "lampu_gantung_2000an_high.glb")
    export_pair_glb([body_obj, bulb_obj], out_p)
    print(f"LAMP [lampu_gantung_2000an_high.glb]: body={meta_b['triangles']}t nm={meta_b['nonManifoldEdges']} inv={meta_b['invertedIslands']} | bulb={meta_g['triangles']}t dims={meta_b['dimensionsStuds']}")
    return [body_obj, bulb_obj]


if __name__ == "__main__":
    build_lampu_jalan()
    build_lampu_teras()
    build_lampu_gantung()
