r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #7:
Meja Tamu Jati, Meja Makan Jati, & 10-Piece Separate Movable Tabletop Prop Kit (1996).

Built to match:
  - docs/concept/ref_prop_meja_tamu_1996.jpg
  - docs/concept/ref_prop_meja_makan_1996.jpg
  - Sampled wood palette: Dark=#3A261B, Mid=#563B2C, Lite=#684633 (matches Kursi Jati 1996!)

Exports 3 clean Roblox-ready GLBs:
  1. build/meshes/prop_meja_tamu_1996_high.glb   — Javanese teak coffee table w/ 6-slat lower shelf, carved brackets & flared feet (1.08 x 0.62 x 0.50 m)
  2. build/meshes/prop_meja_makan_1996_high.glb  — Javanese teak 4-6 seat dining table w/ 3-plank top, carved brackets & flared feet (1.56 x 0.90 x 0.76 m)
  3. build/meshes/prop_tabletop_kit_1996_high.glb — 10 SEPARATE movable MeshParts (each origin at bottom-center, baked 1024px PBR!):
       - item_teko_enamel      (1996 green-white blurik enamel teapot w/ curved spout, C-handle, lid)
       - item_gelas_kaca       (classic 1996 tea glass w/ teh)
       - item_cangkir_keramik  (ceramic teacup + saucer)
       - item_piring_keramik   (ceramic dinner plate)
       - item_mangkok_keramik  (ceramic soup bowl)
       - item_kendi_tanah      (Central Java terracotta clay water jug w/ tapered cucuk spout)
       - item_toples_kaca      (vintage snack jar w/ golden kerupuk inside & domed lid)
       - item_asbak_kayu       (carved teak ashtray)
       - item_lampu_teplok     (1996 brass kerosene lamp w/ glass chimney)
       - item_tumpukan_buku    (stacked vintage notebooks/books)

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_meja_tamu_makan_1996.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PIECES_DIR = os.path.dirname(SCRIPT_DIR)
BLENDER_DIR = os.path.dirname(PIECES_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_meja_tabletop_1996")


# =============================================================================
# GEOMETRY HELPERS (Closed Solids, Lathe Revolve, Flared Legs, Curved Tubes)
# =============================================================================
def box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.003, mat_idx=0):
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
    """Closed watertight surface of revolution around Z from (radius, z) tuples."""
    cx, cy = center_xy
    rings = []
    for r, z in profile_rz:
        rr = max(0.0015, r)
        ring = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ring.append(bm.verts.new(Vector((cx + rr * math.cos(ang), cy + rr * math.sin(ang), z))))
        rings.append(ring)

    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segs):
            inext = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = mat_idx
            created.append(f)
    f_bot = bm.faces.new(list(reversed(rings[0])))
    f_top = bm.faces.new(rings[-1])
    f_bot.material_index = mat_idx
    f_top.material_index = mat_idx
    created.extend([f_bot, f_top])
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_swept_tube(bm, points_radii, segs=10, mat_idx=0):
    """Closed watertight swept circular tube along 3D polyline [(Vector, radius), ...]."""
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


def add_flared_leg(bm, cx, cy, z0, z1, top_w, ankle_w, foot_w, mat_idx=0):
    """Tapered square Javanese leg with flared/beveled foot block (matches ref_prop_meja_tamu/makan)."""
    z_foot_bot = z0 + 0.010
    z_foot_mid = z0 + 0.036
    z_ankle = z0 + 0.058
    levels = [
        (z0, foot_w * 0.42),
        (z_foot_bot, foot_w * 0.50),
        (z_foot_mid, foot_w * 0.50),
        (z_ankle, ankle_w * 0.50),
        (z1, top_w * 0.50),
    ]
    rings = []
    for zv, hw in levels:
        rings.append([
            bm.verts.new(Vector((cx + sx * hw, cy + sy * hw, zv)))
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ])
    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(4):
            inext = (i + 1) % 4
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = mat_idx
            created.append(f)
    f_bot = bm.faces.new(list(reversed(rings[0])))
    f_top = bm.faces.new(rings[-1])
    f_bot.material_index = mat_idx
    f_top.material_index = mat_idx
    created.extend([f_bot, f_top])
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_carved_corner_bracket(bm, corner_x, corner_y, z_top, dir_x, dir_y, thick=0.016, span=0.075, drop=0.068, mat_idx=0):
    """Stepped/curved Javanese under-apron corner bracket (closed solid)."""
    # Build 3 stepped overlapping blocks to form the classic scrolled bracket silhouette
    steps = [
        (0.0, span,        0.0,        drop * 0.34),
        (0.0, span * 0.68, drop * 0.30, drop * 0.68),
        (0.0, span * 0.34, drop * 0.64, drop),
    ]
    for s0, s1, d0, d1 in steps:
        if dir_x != 0:
            x0 = corner_x + (s0 * dir_x if dir_x > 0 else -s1)
            x1 = corner_x + (s1 * dir_x if dir_x > 0 else -s0)
            y0, y1 = corner_y - thick * 0.5, corner_y + thick * 0.5
        else:
            y0 = corner_y + (s0 * dir_y if dir_y > 0 else -s1)
            y1 = corner_y + (s1 * dir_y if dir_y > 0 else -s0)
            x0, x1 = corner_x - thick * 0.5, corner_x + thick * 0.5
        box_m(bm, x0, x1, y0, y1, z_top - d1, z_top - d0, bevel_m=0.002, mat_idx=mat_idx)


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


# =============================================================================
# MATERIALS (Sampled from ref_prop_meja_tamu_1996.jpg: Dark=#3A261B, Mid=#563B2C, Lite=#684633)
# =============================================================================
def make_teak_material():
    m = bpy.data.materials.new("meja_set_teak_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#563B2C")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.2, 12.0, 3.5)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 3.2
    wave.inputs["Distortion"].default_value = 4.2
    wave.inputs["Detail"].default_value = 3.5
    mix_g = nt.nodes.new("ShaderNodeMix")
    mix_g.data_type = "FLOAT"
    mix_g.inputs["Factor"].default_value = 0.56

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.16
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#3A261B")
    el_mid = ramp.color_ramp.elements.new(0.54)
    el_mid.color = kl.hex_to_linear("#563B2C")
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = kl.hex_to_linear("#684633")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.10
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.36

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.60
    rm.inputs["To Max"].default_value = 0.78
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.002

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix_g.inputs["A"])
    nt.links.new(noise.outputs["Fac"], mix_g.inputs["B"])
    nt.links.new(mix_g.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(mix_g.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_blurik_enamel_material():
    """Iconic 1996 Indonesian green-white mottled blurik enamel teapot shader."""
    m = bpy.data.materials.new("kit_enamel_blurik")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#4B7B4E")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.28
    bsdf.inputs["Metallic"].default_value = 0.08

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 28.0
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.55

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#E4E7DC")  # Enamel cream-white
    ramp.color_ramp.elements[1].position = 0.46
    ramp.color_ramp.elements[1].color = kl.hex_to_linear("#3C6E43")  # Classic vintage green blurik

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_prop_materials():
    m_blurik = make_blurik_enamel_material()  # 0: Iconic green-white blurik enamel
    specs = [
        ("ceramic_cream", "#DDD7CA", 0.30, 0.0),   # 1: Vintage off-white ceramic plates/bowls/cups
        ("ceramic_trim",  "#6C5B4B", 0.34, 0.0),   # 2: Subtle warm stoneware rim accent
        ("glass_tint",    "#D4E4DF", 0.08, 0.0),   # 3: Clear vintage ribbed tea glass / jar / chimney
        ("terracotta",    "#8E4B33", 0.86, 0.0),   # 4: Central Java clay kendi
        ("teak_dark",     "#4B3224", 0.76, 0.0),   # 5: Carved wood ashtray
        ("brass_old",     "#8C7244", 0.38, 0.80),  # 6: Lampu teplok brass base & cap
        ("book_cover1",   "#6B362E", 0.88, 0.0),   # 7: Maroon vintage notebook cover
        ("book_cover2",   "#394B58", 0.88, 0.0),   # 8: Slate blue vintage book cover
        ("paper_aged",    "#CFC3A8", 0.94, 0.0),   # 9: Aged paper pages
        ("tea_liquid",    "#5A2E14", 0.18, 0.0),   # 10: Warm Indonesian teh inside glass
        ("kerupuk_gold",  "#D2A968", 0.82, 0.0),   # 11: Golden crackers inside glass jar
    ]
    mats = [m_blurik]
    for name, hx, r, met in specs:
        m = kl.make_matte_material(f"kit_{name}", hx, roughness=r, metallic=met)
        m.diffuse_color = kl.hex_to_linear(hx)
        if name == "glass_tint":
            bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                if "Transmission Weight" in bsdf.inputs:
                    bsdf.inputs["Transmission Weight"].default_value = 0.82
                if "Alpha" in bsdf.inputs:
                    bsdf.inputs["Alpha"].default_value = 0.38
        mats.append(m)
    return mats


def finalize_mesh_clean(name, bm, mats, loc=(0.0, 0.0, 0.0)):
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


def validate_obj(obj, max_tris=4000):
    bm_v = bmesh.new()
    bm_v.from_mesh(obj.data)
    fix_all_island_normals(bm_v)
    bm_v.to_mesh(obj.data)
    nm = sum(1 for e in bm_v.edges if not e.is_manifold)
    tr = sum(len(f.verts) - 2 for f in bm_v.faces)
    isl, inv = kl._count_inverted_islands(bm_v)
    bm_v.free()
    obj.data.update()
    print(f"  [PASS] {obj.name:22s} | tris={tr:4d} | non_man={nm} | inv_isl={inv} | uv={len(obj.data.uv_layers)>0}")
    assert nm == 0 and inv == 0 and tr <= max_tris
    return tr


def bake_single_pbr(obj, prefix, res=1024, samples=18):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 10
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


# =============================================================================
# 1. BUILD MEJA TAMU & MEJA MAKAN (Matches ref_prop_meja_tamu / meja_makan_1996)
# =============================================================================
def build_table_mesh(name, w, d, h, has_lower_shelf, plank_count, mat_teak):
    bm = bmesh.new()
    hw, hd = w * 0.5, d * 0.5
    top_t = 0.036
    apron_h = 0.072
    leg_top = 0.056 if w > 1.3 else 0.048
    leg_ankle = 0.036 if w > 1.3 else 0.031
    leg_foot = 0.046 if w > 1.3 else 0.040
    inset = 0.052

    # Beveled overhanging tabletop (1-piece or 3-plank subtle joinery)
    if plank_count > 1:
        pw = w / plank_count
        gap = 0.0025
        for p_i in range(plank_count):
            px0 = -hw + p_i * pw + (gap * 0.5 if p_i > 0 else 0.0)
            px1 = -hw + (p_i + 1) * pw - (gap * 0.5 if p_i < plank_count - 1 else 0.0)
            box_m(bm, px0, px1, -hd, hd, h - top_t, h, bevel_m=0.004, mat_idx=0)
        # Under-top core slab so gaps are shallow grooves, never see-through
        box_m(bm, -hw + 0.01, hw - 0.01, -hd + 0.01, hd - 0.01, h - top_t, h - 0.006, bevel_m=0.0, mat_idx=0)
    else:
        box_m(bm, -hw, hw, -hd, hd, h - top_t, h, bevel_m=0.005, mat_idx=0)

    # Recessed apron rails underneath tabletop
    ax0, ax1 = -hw + inset, hw - inset
    ay0, ay1 = -hd + inset, hd - inset
    z_ap0, z_ap1 = h - top_t - apron_h, h - top_t - 0.002
    rail_t = 0.022
    box_m(bm, ax0 + leg_top * 0.45, ax1 - leg_top * 0.45, ay0 + 0.004, ay0 + 0.004 + rail_t, z_ap0, z_ap1, bevel_m=0.002, mat_idx=0)
    box_m(bm, ax0 + leg_top * 0.45, ax1 - leg_top * 0.45, ay1 - 0.004 - rail_t, ay1 - 0.004, z_ap0, z_ap1, bevel_m=0.002, mat_idx=0)
    box_m(bm, ax0 + 0.004, ax0 + 0.004 + rail_t, ay0 + leg_top * 0.45, ay1 - leg_top * 0.45, z_ap0, z_ap1, bevel_m=0.002, mat_idx=0)
    box_m(bm, ax1 - 0.004 - rail_t, ax1 - 0.004, ay0 + leg_top * 0.45, ay1 - leg_top * 0.45, z_ap0, z_ap1, bevel_m=0.002, mat_idx=0)

    # 4 Tapered square legs with flared/beveled feet + 8 carved Javanese corner brackets
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lx = sx * (hw - inset)
            ly = sy * (hd - inset)
            add_flared_leg(bm, lx, ly, 0.0, h - top_t - 0.002, leg_top, leg_ankle, leg_foot, mat_idx=0)
            # X-facing bracket along front/back apron
            add_carved_corner_bracket(
                bm, lx - sx * (leg_top * 0.46), ly - sy * 0.006, z_ap0 + 0.002,
                dir_x=-sx, dir_y=0.0, thick=0.015, span=0.072, drop=0.062, mat_idx=0
            )
            # Y-facing bracket along left/right apron
            add_carved_corner_bracket(
                bm, lx - sx * 0.006, ly - sy * (leg_top * 0.46), z_ap0 + 0.002,
                dir_x=0.0, dir_y=-sy, thick=0.015, span=0.068, drop=0.062, mat_idx=0
            )

    # Open 6-slat lower shelf (Meja Tamu!)
    if has_lower_shelf:
        zs0, zs1 = 0.132, 0.156
        # Perimeter frame rails between legs
        box_m(bm, ax0 + leg_ankle * 0.3, ax1 - leg_ankle * 0.3, ay0, ay0 + 0.024, zs0, zs1, bevel_m=0.002, mat_idx=0)
        box_m(bm, ax0 + leg_ankle * 0.3, ax1 - leg_ankle * 0.3, ay1 - 0.024, ay1, zs0, zs1, bevel_m=0.002, mat_idx=0)
        box_m(bm, ax0, ax0 + 0.028, ay0 + leg_ankle * 0.3, ay1 - leg_ankle * 0.3, zs0, zs1, bevel_m=0.002, mat_idx=0)
        box_m(bm, ax1 - 0.028, ax1, ay0 + leg_ankle * 0.3, ay1 - leg_ankle * 0.3, zs0, zs1, bevel_m=0.002, mat_idx=0)
        # 6 evenly spaced longitudinal slats (matching ref_prop_meja_tamu_1996.jpg)
        num_slats = 6
        span_y = (ay1 - 0.028) - (ay0 + 0.028)
        slat_w = (span_y / num_slats) * 0.68
        for s_i in range(num_slats):
            cy = (ay0 + 0.028) + (s_i + 0.5) * (span_y / num_slats)
            box_m(bm, ax0 + 0.024, ax1 - 0.024, cy - slat_w * 0.5, cy + slat_w * 0.5, zs0 + 0.004, zs1 - 0.002, bevel_m=0.002, mat_idx=0)

    return finalize_mesh_clean(name, bm, [mat_teak])


# =============================================================================
# 2. BUILD 10 SEPARATE MOVABLE 1996 TABLETOP PROPS (Each Origin at Bottom-Center!)
# =============================================================================
def build_tabletop_kit(mats):
    items = []

    # 1) item_teko_enamel — Classic 1996 Indonesian green-white blurik enamel teapot
    bm = bmesh.new()
    add_lathe_solid(bm, [
        (0.056, 0.000), (0.072, 0.018), (0.075, 0.072), (0.064, 0.132),
        (0.055, 0.156), (0.060, 0.163), (0.048, 0.166), (0.046, 0.174), (0.018, 0.192), (0.008, 0.206)
    ], segs=18, mat_idx=0)
    # Smooth curved pouring spout (+X)
    add_swept_tube(bm, [
        (Vector((0.065, 0.0, 0.062)), 0.015),
        (Vector((0.095, 0.0, 0.095)), 0.011),
        (Vector((0.118, 0.0, 0.142)), 0.008),
        (Vector((0.130, 0.0, 0.158)), 0.007),
    ], segs=10, mat_idx=0)
    # Smooth curved C-handle (-X)
    add_swept_tube(bm, [
        (Vector((-0.058, 0.0, 0.140)), 0.007),
        (Vector((-0.095, 0.0, 0.138)), 0.007),
        (Vector((-0.106, 0.0, 0.098)), 0.007),
        (Vector((-0.092, 0.0, 0.058)), 0.007),
        (Vector((-0.066, 0.0, 0.054)), 0.007),
    ], segs=8, mat_idx=0)
    items.append(finalize_mesh_clean("item_teko_enamel", bm, mats))

    # 2) item_gelas_kaca — Classic 1996 tea glass with tea liquid inside
    bm = bmesh.new()
    add_lathe_solid(bm, [(0.028, 0.000), (0.032, 0.045), (0.036, 0.102), (0.033, 0.102), (0.029, 0.014)], segs=14, mat_idx=3)
    add_lathe_solid(bm, [(0.026, 0.016), (0.030, 0.075)], segs=12, mat_idx=10)
    items.append(finalize_mesh_clean("item_gelas_kaca", bm, mats))

    # 3) item_cangkir_keramik — Ceramic teacup + saucer w/ curved handle
    bm = bmesh.new()
    add_lathe_solid(bm, [(0.044, 0.000), (0.068, 0.010), (0.065, 0.015), (0.042, 0.007)], segs=16, mat_idx=1)
    add_lathe_solid(bm, [(0.027, 0.012), (0.038, 0.035), (0.042, 0.072), (0.038, 0.072), (0.030, 0.022)], segs=16, mat_idx=1)
    add_swept_tube(bm, [
        (Vector((0.038, 0.0, 0.062)), 0.0045),
        (Vector((0.056, 0.0, 0.058)), 0.0045),
        (Vector((0.056, 0.0, 0.035)), 0.0045),
        (Vector((0.034, 0.0, 0.026)), 0.0045),
    ], segs=8, mat_idx=1)
    items.append(finalize_mesh_clean("item_cangkir_keramik", bm, mats))

    # 4) item_piring_keramik — Ceramic dinner plate (clean cream stoneware)
    bm = bmesh.new()
    add_lathe_solid(bm, [(0.075, 0.000), (0.125, 0.018), (0.122, 0.024), (0.074, 0.009)], segs=18, mat_idx=1)
    items.append(finalize_mesh_clean("item_piring_keramik", bm, mats))

    # 5) item_mangkok_keramik — Ceramic soup bowl
    bm = bmesh.new()
    add_lathe_solid(bm, [(0.042, 0.000), (0.072, 0.028), (0.084, 0.072), (0.078, 0.072), (0.065, 0.028), (0.038, 0.012)], segs=16, mat_idx=1)
    items.append(finalize_mesh_clean("item_mangkok_keramik", bm, mats))

    # 6) item_kendi_tanah — Traditional Javanese terracotta clay water jug w/ tapered cucuk spout
    bm = bmesh.new()
    add_lathe_solid(bm, [
        (0.052, 0.000), (0.088, 0.055), (0.092, 0.115), (0.072, 0.165),
        (0.031, 0.205), (0.029, 0.255), (0.044, 0.275), (0.038, 0.280)
    ], segs=18, mat_idx=4)
    # Tapered angled pouring spout (cucuk)
    add_swept_tube(bm, [
        (Vector((0.078, 0.0, 0.125)), 0.016),
        (Vector((0.112, 0.0, 0.158)), 0.011),
        (Vector((0.132, 0.0, 0.184)), 0.007),
    ], segs=10, mat_idx=4)
    items.append(finalize_mesh_clean("item_kendi_tanah", bm, mats))

    # 7) item_toples_kaca — Vintage glass snack jar w/ golden kerupuk inside & domed glass lid
    bm = bmesh.new()
    add_lathe_solid(bm, [(0.056, 0.000), (0.068, 0.016), (0.068, 0.145), (0.055, 0.165)], segs=18, mat_idx=3)
    # Golden kerupuk/biscuit contents visible inside jar
    add_lathe_solid(bm, [(0.050, 0.016), (0.054, 0.122), (0.042, 0.132)], segs=12, mat_idx=11)
    # Domed glass lid + knob
    add_lathe_solid(bm, [(0.058, 0.162), (0.060, 0.182), (0.022, 0.194), (0.016, 0.214), (0.006, 0.218)], segs=16, mat_idx=3)
    items.append(finalize_mesh_clean("item_toples_kaca", bm, mats))

    # 8) item_asbak_kayu — Carved square teak ashtray
    bm = bmesh.new()
    box_m(bm, -0.062, 0.062, -0.062, 0.062, 0.000, 0.028, bevel_m=0.005, mat_idx=5)
    box_m(bm, -0.042, 0.042, -0.042, 0.042, 0.024, 0.030, bevel_m=0.002, mat_idx=2)
    items.append(finalize_mesh_clean("item_asbak_kayu", bm, mats))

    # 9) item_lampu_teplok — 1996 kerosene table lamp (aged brass base + glass chimney)
    bm = bmesh.new()
    add_lathe_solid(bm, [(0.052, 0.000), (0.064, 0.028), (0.058, 0.078), (0.028, 0.105), (0.034, 0.122)], segs=18, mat_idx=6)
    add_lathe_solid(bm, [(0.028, 0.120), (0.042, 0.165), (0.024, 0.245), (0.026, 0.288)], segs=18, mat_idx=3)
    items.append(finalize_mesh_clean("item_lampu_teplok", bm, mats))

    # 10) item_tumpukan_buku — Stacked vintage notebooks/books
    bm = bmesh.new()
    box_m(bm, -0.115, 0.115, -0.082, 0.082, 0.000, 0.026, bevel_m=0.003, mat_idx=7)
    box_m(bm, -0.108, 0.108, -0.075, 0.075, 0.004, 0.022, bevel_m=0.001, mat_idx=9)
    box_m(bm, -0.102, 0.098, -0.076, 0.072, 0.027, 0.050, bevel_m=0.003, mat_idx=8)
    items.append(finalize_mesh_clean("item_tumpukan_buku", bm, mats))

    return items


def setup_studio_render(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 800
    scene.render.resolution_y = 600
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
        lo.rotation_quaternion = (Vector((0, 0, 0.55)) - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)
    cam_d = bpy.data.cameras.new("VerifyCam")
    cam = bpy.data.objects.new("VerifyCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def main():
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(PREV_DIR)

    # --- A. MEJA TAMU (Coffee Table — matches ref_prop_meja_tamu_1996.jpg) ---
    kl.reset_scene()
    mat_t = make_teak_material()
    meja_tamu = build_table_mesh("prop_meja_tamu_1996", 1.08, 0.62, 0.50, True, 1, mat_t)
    print("\n=== PROP MEJA TAMU 1996 VALIDATION ===")
    validate_obj(meja_tamu)
    bake_single_pbr(meja_tamu, "prop_meja_tamu_1996", res=1024, samples=18)
    kl.select_only(meja_tamu)
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(MESH_DIR, "prop_meja_tamu_1996_high.glb"),
        export_format="GLB", use_selection=True, export_apply=True, export_materials="EXPORT",
    )

    # Render Meja Tamu hero preview (with teapot, teacups, snack jar, teplok)
    prop_mats_a = make_prop_materials()
    kit_a = build_tabletop_kit(prop_mats_a)
    tamu_layout = {
        "item_teko_enamel":     (-0.12,  0.04, 0.50),
        "item_toples_kaca":     ( 0.14,  0.05, 0.50),
        "item_lampu_teplok":    ( 0.34,  0.04, 0.50),
        "item_cangkir_keramik": (-0.30, -0.10, 0.50),
    }
    for it in kit_a:
        if it.name in tamu_layout:
            it.location = Vector(tamu_layout[it.name])
        else:
            it.hide_render = True
    cam_a = setup_studio_render(bpy.context.scene)
    cam_a.location = Vector((1.15, -1.55, 1.02))
    cam_a.rotation_mode = "QUATERNION"
    cam_a.rotation_quaternion = (Vector((0.0, 0.0, 0.36)) - cam_a.location).to_track_quat("-Z", "Y")
    cam_a.data.lens = 52.0
    bpy.context.scene.render.filepath = os.path.join(PREV_DIR, "01_meja_tamu_hero.png")
    bpy.ops.render.render(write_still=True)

    # --- B. MEJA MAKAN (Dining Table — matches ref_prop_meja_makan_1996.jpg) ---
    kl.reset_scene()
    mat_t2 = make_teak_material()
    meja_makan = build_table_mesh("prop_meja_makan_1996", 1.56, 0.90, 0.76, False, 3, mat_t2)
    print("\n=== PROP MEJA MAKAN 1996 VALIDATION ===")
    validate_obj(meja_makan)
    bake_single_pbr(meja_makan, "prop_meja_makan_1996", res=1024, samples=18)
    kl.select_only(meja_makan)
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(MESH_DIR, "prop_meja_makan_1996_high.glb"),
        export_format="GLB", use_selection=True, export_apply=True, export_materials="EXPORT",
    )

    # --- C. 10-PIECE SEPARATE MOVABLE TABLETOP PROP KIT ---
    kl.reset_scene()
    prop_mats = make_prop_materials()
    kit_items = build_tabletop_kit(prop_mats)
    print("\n=== 10-PIECE SEPARATE TABLETOP KIT VALIDATION ===")
    tot = 0
    for idx, it in enumerate(kit_items):
        tot += validate_obj(it, max_tris=2000)
        col = idx % 5
        row = idx // 5
        it.location = Vector(((col - 2.0) * 0.34, (row - 0.5) * 0.34, 0.0))
    print(f"TOTAL KIT TRIS across {len(kit_items)} separate items: {tot}")
    # Bake procedural green-white blurik enamel texture onto item_teko_enamel so Roblox GLB imports it 100%!
    bake_single_pbr(kit_items[0], "kit_teko_blurik", res=512, samples=12)

    bpy.ops.object.select_all(action="DESELECT")
    for it in kit_items:
        it.select_set(True)
    bpy.context.view_layer.objects.active = kit_items[0]
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(MESH_DIR, "prop_tabletop_kit_1996_high.glb"),
        export_format="GLB", use_selection=True, export_apply=False, export_materials="EXPORT",
    )
    print("Exported 10-piece separate tabletop kit GLB!")

    # --- D. STAGED VERIFICATION RENDER (Meja Makan + Arranged Separate Tabletop Props!) ---
    mat_t3 = make_teak_material()
    demo_makan = build_table_mesh("demo_meja_makan", 1.56, 0.90, 0.76, False, 3, mat_t3)
    placements = {
        "item_teko_enamel":     (-0.22,  0.05, 0.76),
        "item_gelas_kaca":      (-0.02, -0.14, 0.76),
        "item_cangkir_keramik": (-0.36, -0.18, 0.76),
        "item_piring_keramik":  ( 0.28, -0.18, 0.76),
        "item_mangkok_keramik": ( 0.28,  0.14, 0.76),
        "item_kendi_tanah":     ( 0.52,  0.16, 0.76),
        "item_toples_kaca":     ( 0.06,  0.20, 0.76),
        "item_asbak_kayu":      (-0.52, -0.20, 0.76),
        "item_lampu_teplok":    (-0.52,  0.16, 0.76),
        "item_tumpukan_buku":   ( 0.50, -0.18, 0.76),
    }
    for it in kit_items:
        if it.name in placements:
            it.location = Vector(placements[it.name])

    cam_b = setup_studio_render(bpy.context.scene)
    for name, loc, tgt, lens in [
        ("02_meja_makan_hero", (1.60, -2.00, 1.50), (0.0, 0.0, 0.58), 50.0),
        ("03_tabletop_props_closeup", (0.72, -1.22, 1.36), (0.0, 0.0, 0.84), 52.0),
    ]:
        cam_b.location = Vector(loc)
        cam_b.rotation_mode = "QUATERNION"
        cam_b.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
        cam_b.data.lens = lens
        out_p = os.path.join(PREV_DIR, f"{name}.png")
        bpy.context.scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        print(f"Rendered preview -> {out_p}")


if __name__ == "__main__":
    main()
