r"""Desa Jagad Liya (1996) — Act 1A Hero Clues:
Teh Hangat (Gelas Belimbing + Lepek + Sendok) & Botol Minyak Kayu Putih Klasik.

Exports 5 clean closed-solid MeshParts in build/meshes/prop_teh_minyak_1996_high.glb (export_apply=False):
  1. teh_lepek_keramik  — Vintage cream ceramic saucer with dark-sage rim band + stainless tea spoon
  2. teh_isi_cair       — Warm amber brewed tea volume inside the glass
  3. teh_gelas_kaca     — 12-fluted Indonesian glass tumbler (gelas belimbing) with thick base
  4. minyak_botol_kaca  — Flattened-oval emerald glass apothecary bottle with shoulder & neck ring
  5. minyak_tutup_label — Ribbed ivory screw cap + collar + vintage sage/gold paper wrap label (zero text)

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_teh_minyak_1996.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PIECES_DIR = os.path.dirname(SCRIPT_DIR)
BLENDER_DIR = os.path.dirname(PIECES_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_teh_minyak_1996")


def fix_all_island_normals(bm: bmesh.types.BMesh):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    visited = set()
    for start_f in bm.faces:
        if start_f in visited:
            continue
        island = []
        stack = [start_f]
        visited.add(start_f)
        while stack:
            f = stack.pop()
            island.append(f)
            for e in f.edges:
                for lf in e.link_faces:
                    if lf not in visited:
                        visited.add(lf)
                        stack.append(lf)
        signed_vol = 0.0
        for f in island:
            v0 = f.verts[0].co
            for i in range(1, len(f.verts) - 1):
                v1 = f.verts[i].co
                v2 = f.verts[i + 1].co
                signed_vol += v0.dot(v1.cross(v2)) / 6.0
        if signed_vol < 0.0:
            bmesh.ops.reverse_faces(bm, faces=island)


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def make_noise_mat(
    name: str,
    hi_hex: str,
    mid_hex: str,
    lo_hex: str,
    roughness_base: float = 0.65,
    metallic: float = 0.0,
    noise_scale: float = 18.0,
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
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(
        rc.color_ramp,
        [
            (0.18, kl.hex_to_linear(lo_hex)),
            (0.55, kl.hex_to_linear(mid_hex)),
            (0.88, kl.hex_to_linear(hi_hex)),
        ],
    )
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])
    nt.links.new(rc.outputs["Color"], bsdf.inputs["Base Color"])

    rr = nt.nodes.new("ShaderNodeValToRGB")
    r_lo = max(0.12, roughness_base - 0.08)
    r_hi = min(0.95, roughness_base + 0.10)
    set_ramp_stops(rr.color_ramp, [(0.2, (r_lo, r_lo, r_lo, 1.0)), (0.8, (r_hi, r_hi, r_hi, 1.0))])
    nt.links.new(ns.outputs["Fac"], rr.inputs["Fac"])
    nt.links.new(rr.outputs["Color"], bsdf.inputs["Roughness"])
    return mat


def make_glass_mat(name: str, hex_tint: str, alpha: float):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    try:
        mat.surface_render_method = "BLENDED"
    except Exception:
        pass
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = kl.hex_to_linear(hex_tint)
        bsdf.inputs["Roughness"].default_value = 0.08
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Alpha"].default_value = alpha
    return mat


def make_shared_opaque_materials():
    # 0: Ceramic Saucer Cream
    m_ceramic = make_noise_mat("TM_CeramicCream", "#E5DFCF", "#D7D0BE", "#C4BCA8", roughness_base=0.34, noise_scale=12.0)
    # 1: Ceramic Rim Accent (vintage Javanese dark sage green)
    m_ceramic_trim = make_noise_mat("TM_CeramicTrim", "#3B5E42", "#2C4B33", "#203A26", roughness_base=0.38, noise_scale=20.0)
    # 2: Stainless Tea Spoon
    m_steel = make_noise_mat("TM_SteelSpoon", "#C7CCD0", "#A6ACB2", "#848A90", roughness_base=0.28, metallic=0.88, noise_scale=26.0)
    # 3: Warm Amber Tea Liquid
    m_tea = make_noise_mat("TM_TeaAmber", "#9C4A18", "#7B360E", "#522106", roughness_base=0.14, noise_scale=10.0)
    # 4: Cream Paper Label (Minyak Kayu Putih)
    m_label = make_noise_mat("TM_LabelPaper", "#EAE2CC", "#DDD3B8", "#C9BE9F", roughness_base=0.88, noise_scale=22.0)
    # 5: Label Border Stripe (classic eucalyptus green & muted gold feel)
    m_label_green = make_noise_mat("TM_LabelGreen", "#2D6B41", "#225432", "#183E24", roughness_base=0.84, noise_scale=24.0)
    # 6: Label Gold Inner Rule
    m_label_gold = make_noise_mat("TM_LabelGold", "#B8974A", "#9B7C38", "#7E632A", roughness_base=0.55, metallic=0.35, noise_scale=24.0)
    # 7: Ivory Bakelite Screw Cap
    m_cap = make_noise_mat("TM_BakeliteCap", "#EDEAE0", "#DFDBD0", "#CBC6B9", roughness_base=0.48, noise_scale=20.0)
    return [m_ceramic, m_ceramic_trim, m_steel, m_tea, m_label, m_label_green, m_label_gold, m_cap]


def add_lathe_solid(
    bm: bmesh.types.BMesh,
    rings_rz: list[tuple[float, float]],
    segs: int = 20,
    rx_scale: float = 1.0,
    ry_scale: float = 1.0,
    flute_amp: float = 0.0,
    flute_count: int = 0,
    mat_index: int = 0,
    trim_ring_indices: set[int] | None = None,
    trim_mat_index: int = 1,
):
    ring_verts = []
    for r_m, z_m in rings_rz:
        row = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            flute = 1.0 + (flute_amp * math.cos(flute_count * ang) if flute_count > 0 else 0.0)
            rr = max(1e-4, r_m * flute)
            row.append(bm.verts.new((rr * rx_scale * math.cos(ang), rr * ry_scale * math.sin(ang), z_m)))
        ring_verts.append(row)

    for i in range(len(ring_verts) - 1):
        r0, r1 = ring_verts[i], ring_verts[i + 1]
        use_trim = trim_ring_indices is not None and (i in trim_ring_indices)
        fmat = trim_mat_index if use_trim else mat_index
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = fmat

    fb = bm.faces.new(list(reversed(ring_verts[0])))
    fb.material_index = mat_index
    ft = bm.faces.new(ring_verts[-1])
    ft.material_index = mat_index


def add_hollow_vessel(
    bm: bmesh.types.BMesh,
    outer_rz: list[tuple[float, float]],
    inner_rz: list[tuple[float, float]],
    segs: int = 24,
    rx_scale: float = 1.0,
    ry_scale: float = 1.0,
    flute_amp: float = 0.0,
    flute_count: int = 0,
    mat_index: int = 0,
):
    profile = list(outer_rz) + list(reversed(inner_rz))
    ring_verts = []
    for idx, (r_m, z_m) in enumerate(profile):
        is_inner = idx >= len(outer_rz)
        row = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            amp = (flute_amp * 0.45) if is_inner else flute_amp
            flute = 1.0 + (amp * math.cos(flute_count * ang) if flute_count > 0 else 0.0)
            rr = max(1e-4, r_m * flute)
            row.append(bm.verts.new((rr * rx_scale * math.cos(ang), rr * ry_scale * math.sin(ang), z_m)))
        ring_verts.append(row)

    for i in range(len(ring_verts) - 1):
        r0, r1 = ring_verts[i], ring_verts[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_index

    fb = bm.faces.new(list(reversed(ring_verts[0])))
    fb.material_index = mat_index
    fi = bm.faces.new(ring_verts[-1])
    fi.material_index = mat_index


def add_oval_band(
    bm: bmesh.types.BMesh,
    rx_outer: float,
    ry_outer: float,
    rx_inner: float,
    ry_inner: float,
    z0: float,
    z1: float,
    segs: int = 24,
    mat_index: int = 4,
):
    """Watertight thin sleeve wrapping the flattened oval bottle body."""
    outer_bot, outer_top, inner_bot, inner_top = [], [], [], []
    for s in range(segs):
        ang = 2.0 * math.pi * s / segs
        ca, sa = math.cos(ang), math.sin(ang)
        outer_bot.append(bm.verts.new((rx_outer * ca, ry_outer * sa, z0)))
        outer_top.append(bm.verts.new((rx_outer * ca, ry_outer * sa, z1)))
        inner_bot.append(bm.verts.new((rx_inner * ca, ry_inner * sa, z0)))
        inner_top.append(bm.verts.new((rx_inner * ca, ry_inner * sa, z1)))

    for s in range(segs):
        sn = (s + 1) % segs
        for quad in [
            (outer_bot[s], outer_bot[sn], outer_top[sn], outer_top[s]),
            (inner_top[s], inner_top[sn], inner_bot[sn], inner_bot[s]),
            (outer_top[s], outer_top[sn], inner_top[sn], inner_top[s]),
            (inner_bot[s], inner_bot[sn], outer_bot[sn], outer_bot[s]),
        ]:
            f = bm.faces.new(quad)
            f.material_index = mat_index


def add_tea_spoon(bm: bmesh.types.BMesh, mat_index: int = 2):
    """Add a small closed-solid stainless tea spoon resting on the saucer rim."""
    pts = [
        (-0.050, 0.000, 0.019, 0.0045, 0.0018),
        (-0.042, 0.000, 0.015, 0.0135, 0.0026),
        (-0.032, 0.000, 0.014, 0.0155, 0.0030),
        (-0.020, 0.000, 0.016, 0.0095, 0.0026),
        (-0.006, 0.000, 0.021, 0.0040, 0.0018),
        ( 0.022, 0.000, 0.025, 0.0038, 0.0017),
        ( 0.054, 0.000, 0.030, 0.0052, 0.0018),
        ( 0.068, 0.000, 0.032, 0.0042, 0.0015),
    ]
    rot = Euler((math.radians(8.0), math.radians(-10.0), math.radians(38.0)), "XYZ").to_matrix()
    offset = Vector((0.068, -0.048, 0.008))

    rings = []
    segs = 10
    for lx, ly, lz, hw, hh in pts:
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            p_local = Vector((lx, ly + hw * math.cos(ang), lz + hh * math.sin(ang)))
            ring.append(bm.verts.new((rot @ p_local) + offset))
        rings.append(ring)

    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_index
    f0 = bm.faces.new(list(reversed(rings[0])))
    f1 = bm.faces.new(rings[-1])
    f0.material_index = mat_index
    f1.material_index = mat_index


def build_teh_lepek() -> bmesh.types.BMesh:
    bm = bmesh.new()
    # Vintage ceramic saucer (~0.23m dia -> 0.82 studs, height ~0.028m)
    rings = [
        (0.058, 0.000),
        (0.064, 0.005),
        (0.095, 0.012),
        (0.118, 0.026),
        (0.121, 0.028),  # Trim rim outer
        (0.116, 0.029),  # Trim rim inner
        (0.088, 0.016),
        (0.056, 0.010),
        (0.018, 0.009),
    ]
    add_lathe_solid(bm, rings, segs=24, mat_index=0, trim_ring_indices={3, 4}, trim_mat_index=1)
    add_tea_spoon(bm, mat_index=2)
    return bm


def build_teh_isi_cair() -> bmesh.types.BMesh:
    bm = bmesh.new()
    # Warm amber brewed tea column with clear 4mm wall clearance inside fluted glass
    rings = [
        (0.038, 0.022),
        (0.041, 0.055),
        (0.045, 0.104),
        (0.0465, 0.132),  # slight meniscus edge
        (0.044, 0.130),
        (0.018, 0.128),
    ]
    add_lathe_solid(bm, rings, segs=20, mat_index=3)
    return bm


def build_teh_gelas_kaca() -> bmesh.types.BMesh:
    bm = bmesh.new()
    # Classic Indonesian 12-fluted glass (gelas belimbing) resting in saucer well (Z=0.009..0.184)
    outer = [
        (0.049, 0.009),
        (0.051, 0.024),
        (0.055, 0.090),
        (0.061, 0.178),
        (0.061, 0.184),
    ]
    inner = [
        (0.043, 0.019),
        (0.048, 0.090),
        (0.056, 0.178),
        (0.057, 0.184),
    ]
    add_hollow_vessel(bm, outer, inner, segs=24, flute_amp=0.052, flute_count=12, mat_index=0)
    return bm


def build_minyak_botol_kaca() -> bmesh.types.BMesh:
    bm = bmesh.new()
    # Iconic flattened-oval emerald glass apothecary bottle (~0.10m W x 0.068m D x 0.215m H)
    # Using elliptical rx_scale=1.0, ry_scale=0.68 for the body, transitioning smoothly to round neck
    # Build body + shoulder + neck with clean profile
    outer_body = [
        (0.044, 0.000, 1.00, 0.68),
        (0.049, 0.010, 1.00, 0.68),
        (0.050, 0.122, 1.00, 0.68),
        (0.044, 0.142, 0.96, 0.72),
        (0.024, 0.162, 1.00, 0.94),
        (0.018, 0.172, 1.00, 1.00),
        (0.018, 0.194, 1.00, 1.00),
        (0.021, 0.198, 1.00, 1.00),
        (0.019, 0.204, 1.00, 1.00),
    ]
    inner_body = [
        (0.036, 0.014, 1.00, 0.64),
        (0.042, 0.120, 1.00, 0.64),
        (0.036, 0.138, 0.96, 0.68),
        (0.013, 0.164, 1.00, 1.00),
        (0.013, 0.204, 1.00, 1.00),
    ]
    segs = 24
    profile = outer_body + list(reversed(inner_body))
    ring_verts = []
    for r_m, z_m, sx, sy in profile:
        row = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            row.append(bm.verts.new((r_m * sx * math.cos(ang), r_m * sy * math.sin(ang), z_m)))
        ring_verts.append(row)

    for i in range(len(ring_verts) - 1):
        r0, r1 = ring_verts[i], ring_verts[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = 0
    bm.faces.new(list(reversed(ring_verts[0]))).material_index = 0
    bm.faces.new(ring_verts[-1]).material_index = 0
    return bm


def build_minyak_tutup_label() -> bmesh.types.BMesh:
    bm = bmesh.new()
    # 1. Cream paper label wrapping bottle waist (Z=0.024..0.114), zero text for Roblox moderation safety
    add_oval_band(bm, 0.0518, 0.0518 * 0.685, 0.0496, 0.0496 * 0.685, 0.024, 0.114, segs=24, mat_index=4)
    # Top & bottom classic green ornamental stripes
    add_oval_band(bm, 0.0524, 0.0524 * 0.688, 0.0512, 0.0512 * 0.688, 0.104, 0.112, segs=24, mat_index=5)
    add_oval_band(bm, 0.0524, 0.0524 * 0.688, 0.0512, 0.0512 * 0.688, 0.026, 0.034, segs=24, mat_index=5)
    # Thin gold inner border rules + decorative front medallion emblem (pure geometry, zero text)
    add_oval_band(bm, 0.0526, 0.0526 * 0.690, 0.0515, 0.0515 * 0.690, 0.100, 0.103, segs=24, mat_index=6)
    add_oval_band(bm, 0.0526, 0.0526 * 0.690, 0.0515, 0.0515 * 0.690, 0.035, 0.038, segs=24, mat_index=6)

    # Small green emblem oval on front (-Y) & back (+Y) of label
    for side in (-1.0, 1.0):
        ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=14, radius1=0.015, radius2=0.015, depth=0.004)
        rot = Matrix.Rotation(math.pi * 0.5, 4, "X")
        for v in ret["verts"]:
            v.co = (rot @ Vector((v.co.x * 1.15, v.co.y, v.co.z * 1.35))) + Vector((0.0, side * 0.0352, 0.069))
        for f in {f for v in ret["verts"] for f in v.link_faces}:
            f.material_index = 5

    # 2. Ribbed ivory Bakelite screw cap on bottle neck (Z=0.178..0.222) + lower tamper seal ring
    cap_rings = [
        (0.0215, 0.175),
        (0.0225, 0.181),
        (0.0195, 0.183),
        (0.0225, 0.186),
        (0.0225, 0.214),
        (0.0205, 0.220),
        (0.0120, 0.222),
    ]
    add_lathe_solid(bm, cap_rings, segs=24, flute_amp=0.045, flute_count=16, mat_index=7)
    return bm


def finalize_obj(name: str, bm: bmesh.types.BMesh, mats: list, loc=(0.0, 0.0, 0.0)):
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
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(42.0))
    return obj


def pack_shared_uvs(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")


def validate_obj(obj) -> int:
    bm_v = bmesh.new()
    bm_v.from_mesh(obj.data)
    fix_all_island_normals(bm_v)
    bm_v.to_mesh(obj.data)
    nm = sum(1 for e in bm_v.edges if not e.is_manifold)
    tr = sum(len(f.verts) - 2 for f in bm_v.faces)
    _, inv = kl._count_inverted_islands(bm_v)
    bm_v.free()
    obj.data.update()
    has_uv = len(obj.data.uv_layers) > 0
    print(f"  [PASS] {obj.name:20s} | tris={tr:4d} | non_man={nm} | inv_isl={inv} | uv={has_uv}")
    assert nm == 0 and inv == 0 and has_uv, f"Validation failed on {obj.name}: nm={nm} inv={inv} uv={has_uv}"
    return tr


def bake_shared_pbr(objs, prefix: str, res: int = 1024, samples: int = 18):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 10
    scene.render.bake.use_clear = True

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

    uniq_mats = []
    seen = set()
    for o in objs:
        for mat in o.data.materials:
            if mat not in seen:
                seen.add(mat)
                uniq_mats.append(mat)

    def _bake_pass(suf, bt, cs, pf=None):
        img = bpy.data.images.new(f"{prefix}_{suf}", width=res, height=res, alpha=False)
        img.colorspace_settings.name = cs
        tmp = []
        for mat in uniq_mats:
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

    cp = _bake_pass("color", "DIFFUSE", "sRGB", {"COLOR"})
    rp = _bake_pass("roughness", "ROUGHNESS", "Non-Color")
    np_ = _bake_pass("normal", "NORMAL", "Non-Color")

    baked_mat = bpy.data.materials.new(f"{prefix}_baked")
    nt = baked_mat.node_tree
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

    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(baked_mat)


def setup_preview_render(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 36
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1000
    scene.render.resolution_y = 700
    scene.view_settings.view_transform = "Standard"
    w = scene.world or bpy.data.worlds.new("PreviewWorld")
    scene.world = w
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = kl.hex_to_linear("#D6DADC")
        bg.inputs[1].default_value = 1.10
    for name, loc, energy in [
        ("Key", (-0.8, -1.1, 1.2), 48.0),
        ("Fill", (1.0, -0.8, 0.8), 24.0),
        ("Rim", (0.1, 0.9, 1.0), 22.0),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 0.9
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.11)) - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)
    cam_d = bpy.data.cameras.new("PreviewCam")
    cam = bpy.data.objects.new("PreviewCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def main():
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(PREV_DIR)

    kl.reset_scene()
    opaque_mats = make_shared_opaque_materials()
    glass_tea_mat = make_glass_mat("TM_TeaGlass", "#DCE8E5", 0.24)
    glass_minyak_mat = make_glass_mat("TM_MinyakGlass", "#226B39", 0.72)

    # Arrange naturally side-by-side (local Z=0 is bottom surface resting on nakas)
    tea_loc = (0.095, -0.012, 0.0)
    minyak_loc = (-0.115, 0.025, 0.0)

    lepek = finalize_obj("teh_lepek_keramik", build_teh_lepek(), opaque_mats, loc=tea_loc)
    tea_liq = finalize_obj("teh_isi_cair", build_teh_isi_cair(), opaque_mats, loc=tea_loc)
    tea_glass = finalize_obj("teh_gelas_kaca", build_teh_gelas_kaca(), [glass_tea_mat], loc=tea_loc)

    minyak_glass = finalize_obj("minyak_botol_kaca", build_minyak_botol_kaca(), [glass_minyak_mat], loc=minyak_loc)
    minyak_cap_lbl = finalize_obj("minyak_tutup_label", build_minyak_tutup_label(), opaque_mats, loc=minyak_loc)

    # Slight natural 12-degree rotation on bottle so label/oval face reads well from bedroom & InspectUI
    minyak_glass.rotation_euler = (0.0, 0.0, math.radians(-14.0))
    minyak_cap_lbl.rotation_euler = (0.0, 0.0, math.radians(-14.0))

    opaque_objs = [lepek, tea_liq, minyak_cap_lbl]
    all_objs = [lepek, tea_liq, tea_glass, minyak_glass, minyak_cap_lbl]

    pack_shared_uvs(opaque_objs)
    pack_shared_uvs([tea_glass])
    pack_shared_uvs([minyak_glass])

    print("\n=== PROP TEH & MINYAK KAYU PUTIH 1996 VALIDATION ===")
    tot_tris = sum(validate_obj(o) for o in all_objs)
    print(f"  TOTAL TRIS = {tot_tris}")

    bake_shared_pbr(opaque_objs, "prop_teh_minyak_1996", res=1024, samples=18)

    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = lepek
    glb_path = os.path.join(MESH_DIR, "prop_teh_minyak_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    print(f"Exported -> {glb_path}")

    cam = setup_preview_render(bpy.context.scene)
    cam.location = Vector((0.06, -0.58, 0.28))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((-0.01, 0.0, 0.10)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 50.0
    prev_path = os.path.join(PREV_DIR, "01_hero_34.png")
    bpy.context.scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered preview -> {prev_path}")


if __name__ == "__main__":
    main()
