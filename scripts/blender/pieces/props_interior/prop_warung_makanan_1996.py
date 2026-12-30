r"""Desa Jagad Liya (1996) — High-Detail 1996 Javanese Warung Food, Drink & Display Kit
Hero-craft closed-solid procedural food & beverage props with Cycles PBR bake (1024-2048px):

Exported as individual cleanly-named MeshParts in build/meshes/prop_warung_makanan_1996_high.glb:
  1. food_baki_gorengan       — Woven bamboo tampah tray + sculpted folded banana leaf (daun pisang)
                                piled with crispy organic Tempe Mendoan, Pisang Goreng Kipas,
                                Bakwan Sayur, Tahu Isi & curved green Cabai Rawit chilies!
  2. food_piring_nasi_lauk    — Vintage cream-and-green floral-rimmed ceramic plate with sculpted
                                dome of steamed Nasi Putih, Telur Ceplok (wavy white + domed yolk),
                                Tempe Orek chunks, Tumis Sayur & curved pink-beige Kerupuk Udang!
  3. food_kaleng_krupuk       — Classic 1996 Indonesian turquoise/blue tin Kaleng Krupuk (Blekan)
                                with embossed side ribs, hinged top lid + pull ring, and spiral
                                wavy white Kerupuk Kampung visible inside!
  4. food_kaleng_krupuk_glass — Clear circular front viewing window glass for Kaleng Krupuk.
  5. food_toples_jajanan      — Tall 12-sided jar red screw lid + stacked crispy Rempeyek / Rengginang
                                & peanuts visible inside.
  6. food_toples_jajanan_glass— Crystal-clear 12-sided glass jar shell.
  7. food_termos_kopi         — Classic 1996 steel vacuum thermos (Termos Air Panas) with fluted
                                vintage red-cream body, chrome collar, curved handle & cup-cap lid!
  8. food_nampan_kopi_sq02    — Hero SQ-02 Wooden Serving Tray with raised beveled side rails & handles,
                                iconic green-mottled Enamel Teapot (Teko Blirik) with curved spout & lid,
                                and 2 classic Gelas Belimbing Kopi Tubruk + saucers + stainless spoons!
  9. food_nampan_kopi_glass   — Crystal-clear 12-fluted glass tumblers for the 2 Kopi Tubruk glasses.
 10. food_botol_kecap_saus    — Authentic warung condiment set: tapered dark-glass Botol Kecap Manis,
                                red Botol Sambal, plus ceramic Mangkuk Sambal & wooden spoon!
 11. food_pisang_gantung      — Iconic hanging bunch of 8 curved ripe yellow-green Pisang Raja bananas
                                tied to a natural twine loop for hanging under the warung eave!

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_warung_makanan_1996.py -- --bake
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
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "prop_warung_makanan_1996")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_warung_makanan_1996")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "prop_warung_makanan_1996_master.blend")


# =============================================================================
# GEOMETRY UTILITIES (Closed Solids, Smooth Sculpted Organic Forms)
# =============================================================================
def fix_all_island_normals(bm):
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


def add_box(bm, x0, x1, y0, y1, z0, z1, mat_idx=0, rot_euler=None, pivot=None):
    if x1 <= x0 + 1e-4 or y1 <= y0 + 1e-4 or z1 <= z0 + 1e-4:
        return []
    cx = (x0 + x1) * 0.5 * STUD
    cy = (y0 + y1) * 0.5 * STUD
    cz = (z0 + z1) * 0.5 * STUD
    sx = (x1 - x0) * STUD
    sy = (y1 - y0) * STUD
    sz = (z1 - z0) * STUD
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    if rot_euler is not None:
        piv = Vector(pivot) * STUD if pivot else Vector((cx, cy, cz))
        rot_m = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
        mat = Matrix.Translation(piv) @ rot_m @ Matrix.Translation(-piv) @ mat
    bmesh.ops.transform(bm, matrix=mat, verts=verts)
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
    return verts


def add_lathe_solid(bm, rings_rz, segs=16, center=(0, 0, 0), flute_amp=0.0, flute_count=0,
                    oval_x=1.0, oval_y=1.0, mat_idx=0, smooth=True, rot_euler=None):
    cx, cy, cz = (v * STUD for v in center)
    ring_verts = []
    for r_s, z_s in rings_rz:
        row = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            r = r_s
            if flute_amp > 0.0 and flute_count > 0:
                r += flute_amp * math.cos(flute_count * ang)
            r = max(0.006, r)
            v = bm.verts.new((
                cx + math.cos(ang) * r * oval_x * STUD,
                cy + math.sin(ang) * r * oval_y * STUD,
                cz + z_s * STUD,
            ))
            row.append(v)
        ring_verts.append(row)

    all_verts = [v for row in ring_verts for v in row]
    if rot_euler is not None:
        piv = Vector((cx, cy, cz))
        rot_m = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=Matrix.Translation(piv) @ rot_m @ Matrix.Translation(-piv), verts=all_verts)

    for i in range(len(ring_verts) - 1):
        r1, r2 = ring_verts[i], ring_verts[i + 1]
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new([r1[s], r1[s2], r2[s2], r2[s]])
            f.material_index = mat_idx
            f.smooth = smooth
    f_bot = bm.faces.new(list(reversed(ring_verts[0])))
    f_bot.material_index = mat_idx; f_bot.smooth = False
    f_top = bm.faces.new(ring_verts[-1])
    f_top.material_index = mat_idx; f_top.smooth = False


def add_hollow_lathe(bm, outer_rz, inner_rz, segs=16, center=(0, 0, 0), flute_amp=0.0, flute_count=0,
                     mat_idx=0, smooth=True):
    cx, cy, cz = (v * STUD for v in center)
    full_rz = list(outer_rz) + list(reversed(inner_rz))
    ring_verts = []
    for idx, (r_s, z_s) in enumerate(full_rz):
        is_outer = idx < len(outer_rz)
        row = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            r = r_s
            if is_outer and flute_amp > 0.0 and flute_count > 0 and z_s > outer_rz[0][1] + 0.04:
                r += flute_amp * math.cos(flute_count * ang)
            r = max(0.008, r)
            row.append(bm.verts.new((cx + math.cos(ang) * r * STUD, cy + math.sin(ang) * r * STUD, cz + z_s * STUD)))
        ring_verts.append(row)
    for i in range(len(ring_verts) - 1):
        r1, r2 = ring_verts[i], ring_verts[i + 1]
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new([r1[s], r1[s2], r2[s2], r2[s]])
            f.material_index = mat_idx; f.smooth = smooth
    f_bot = bm.faces.new(list(reversed(ring_verts[0])))
    f_bot.material_index = mat_idx; f_bot.smooth = False
    f_in = bm.faces.new(ring_verts[-1])
    f_in.material_index = mat_idx; f_in.smooth = False


def add_sculpted_blob(bm, center, scale_xyz, subdivs=2, bump_amp=0.14, seed=1.0,
                      rot_euler=(0, 0, 0), mat_idx=0, flatten_bottom=False, wave_freq=3.5):
    """Organic bumpy closed-solid food piece (crispy gorengan, bakwan, rice mound, etc.)."""
    ret = bmesh.ops.create_icosphere(bm, subdivisions=subdivs, radius=1.0)
    verts = ret["verts"]
    sx, sy, sz = (s * STUD for s in scale_xyz)
    cx, cy, cz = (c * STUD for c in center)
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    for v in verts:
        p = v.co
        # Deterministic organic crispy/wavy perturbation
        h1 = math.sin(p.x * wave_freq + seed * 1.7) * math.cos(p.y * (wave_freq + 1.1) - seed * 2.3)
        h2 = math.sin((p.x + p.y) * (wave_freq * 1.8) + p.z * 4.0 + seed * 3.1)
        disp = 1.0 + bump_amp * (0.65 * h1 + 0.35 * h2)
        lx = p.x * sx * disp
        ly = p.y * sy * disp
        lz = p.z * sz * disp
        if flatten_bottom and lz < -sz * 0.35:
            lz = -sz * 0.35 + (lz + sz * 0.35) * 0.25
        v.co = rot_m @ Vector((lx, ly, lz)) + Vector((cx, cy, cz))
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = True


def add_curved_tube(bm, pts_r, segs=10, mat_idx=0, smooth=True):
    """Build a closed-solid curved organic tube along [(x, y, z, radius), ...] in studs (chilies, bananas, spouts, handles)."""
    rings = []
    n = len(pts_r)
    for i, (px, py, pz, r_s) in enumerate(pts_r):
        p = Vector((px, py, pz)) * STUD
        if i == 0:
            tang = (Vector(pts_r[1][:3]) - Vector(pts_r[0][:3])).normalized()
        elif i == n - 1:
            tang = (Vector(pts_r[-1][:3]) - Vector(pts_r[-2][:3])).normalized()
        else:
            tang = (Vector(pts_r[i + 1][:3]) - Vector(pts_r[i - 1][:3])).normalized()
        up_ref = Vector((0, 0, 1)) if abs(tang.z) < 0.92 else Vector((1, 0, 0))
        u_ax = up_ref.cross(tang).normalized()
        v_ax = tang.cross(u_ax).normalized()
        r = max(0.005, r_s) * STUD
        row = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            row.append(bm.verts.new(p + (u_ax * math.cos(ang) + v_ax * math.sin(ang)) * r))
        rings.append(row)
    for i in range(n - 1):
        r1, r2 = rings[i], rings[i + 1]
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new([r1[s], r1[s2], r2[s2], r2[s]])
            f.material_index = mat_idx; f.smooth = smooth
    f0 = bm.faces.new(list(reversed(rings[0]))); f0.material_index = mat_idx; f0.smooth = False
    f1 = bm.faces.new(rings[-1]); f1.material_index = mat_idx; f1.smooth = False


def add_wavy_kerupuk(bm, center, radius=0.32, thick=0.055, segs=18, rot_euler=(0, 0, 0), mat_idx=0):
    """Sculpted wavy curled Indonesian Kerupuk Kampung disc (closed solid)."""
    cx, cy, cz = (c * STUD for c in center)
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    rings_top = []
    rings_bot = []
    for ring_t in (0.38, 0.72, 1.0):
        rt, rb = [], []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            # Ruffled wavy kerupuk edge!
            rad = radius * ring_t * (1.0 + 0.14 * math.sin(5.0 * ang) + 0.08 * math.cos(3.0 * ang))
            wave_z = 0.055 * ring_t * math.sin(4.0 * ang) + 0.03 * (ring_t ** 2) * math.cos(2.0 * ang)
            x = math.cos(ang) * rad * STUD
            y = math.sin(ang) * rad * STUD
            zt = (wave_z + thick * 0.5) * STUD
            zb = (wave_z - thick * 0.5) * STUD
            rt.append(bm.verts.new(rot_m @ Vector((x, y, zt)) + Vector((cx, cy, cz))))
            rb.append(bm.verts.new(rot_m @ Vector((x, y, zb)) + Vector((cx, cy, cz))))
        rings_top.append(rt)
        rings_bot.append(rb)
    # Center caps
    ct = bm.verts.new(rot_m @ Vector((0, 0, thick * 0.55 * STUD)) + Vector((cx, cy, cz)))
    cb = bm.verts.new(rot_m @ Vector((0, 0, -thick * 0.55 * STUD)) + Vector((cx, cy, cz)))
    for s in range(segs):
        s2 = (s + 1) % segs
        f = bm.faces.new([ct, rings_top[0][s], rings_top[0][s2]]); f.material_index = mat_idx; f.smooth = True
        f = bm.faces.new([cb, rings_bot[0][s2], rings_bot[0][s]]); f.material_index = mat_idx; f.smooth = True
    for i in range(len(rings_top) - 1):
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new([rings_top[i][s], rings_top[i + 1][s], rings_top[i + 1][s2], rings_top[i][s2]]); f.material_index = mat_idx; f.smooth = True
            f = bm.faces.new([rings_bot[i][s2], rings_bot[i + 1][s2], rings_bot[i + 1][s], rings_bot[i][s]]); f.material_index = mat_idx; f.smooth = True
    # Outer rim stitch
    for s in range(segs):
        s2 = (s + 1) % segs
        f = bm.faces.new([rings_top[-1][s], rings_bot[-1][s], rings_bot[-1][s2], rings_top[-1][s2]])
        f.material_index = mat_idx; f.smooth = True


def finalize_prop(name, bm, mats, loc_studs=(0, 0, 0)):
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc_studs) * STUD
    bpy.context.collection.objects.link(obj)
    for m in mats:
        obj.data.materials.append(m)
    kl.select_only(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.025)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


# =============================================================================
# FOOD & VESSEL PBR MATERIALS (Appetizing Grounded 1996 Palette, sRGB->Linear)
# =============================================================================
def _clear_and_get_bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def make_organic_mat(name, hi_hex, mid_hex, lo_hex, rough=0.72, metallic=0.0, scale=18.0, bump_str=0.25):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = metallic
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = 9.0
    ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    rc.color_ramp.elements[0].position = 0.20; rc.color_ramp.elements[0].color = kl.hex_to_linear(lo_hex)
    el = rc.color_ramp.elements.new(0.55); el.color = kl.hex_to_linear(mid_hex)
    rc.color_ramp.elements[2].position = 0.86; rc.color_ramp.elements[2].color = kl.hex_to_linear(hi_hex)
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = 0.14
    rm = nt.nodes.new("ShaderNodeValToRGB")
    rm.color_ramp.elements[0].position = 0.0; rm.color_ramp.elements[0].color = (0.68, 0.68, 0.68, 1.0)
    rm.color_ramp.elements[1].position = 0.85; rm.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao.outputs["AO"], rm.inputs["Fac"])

    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
    nt.links.new(rc.outputs["Color"], mul.inputs[6])
    nt.links.new(rm.outputs["Color"], mul.inputs[7])
    nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = rough
    if bump_str > 0.01:
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump_str; b.inputs["Distance"].default_value = 0.008
        nt.links.new(ns.outputs["Fac"], b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_blirik_enamel_mat(name):
    """Iconic Indonesian vintage mottled green-and-cream enamelware (Teko Blirik)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.08
    bsdf.inputs["Roughness"].default_value = 0.34
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 26.0; n.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    rc.color_ramp.elements[0].position = 0.38; rc.color_ramp.elements[0].color = kl.hex_to_linear("#255A3E")
    rc.color_ramp.elements[1].position = 0.62; rc.color_ramp.elements[1].color = kl.hex_to_linear("#C8D4B8")
    nt.links.new(n.outputs["Fac"], rc.inputs["Fac"])
    nt.links.new(rc.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def make_clear_glass_mat(name="Food_ClearGlass", hex_tint="#DAE6E2", alpha=0.14):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    try:
        mat.surface_render_method = "BLENDED"
    except Exception:
        pass
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = kl.hex_to_linear(hex_tint)
        bsdf.inputs["Roughness"].default_value = 0.05
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Alpha"].default_value = alpha
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.0
    return mat


def make_materials():
    specs = [
        ("bamboo",      lambda: make_organic_mat("FM_Bamboo",      "#B8955E", "#987645", "#6E532E", rough=0.84, scale=22.0, bump_str=0.35)),
        ("leaf",        lambda: make_organic_mat("FM_BananaLeaf",  "#4D7832", "#3A5F24", "#274418", rough=0.58, scale=14.0, bump_str=0.22)),
        ("gorengan",    lambda: make_organic_mat("FM_Gorengan",    "#D89438", "#B56F20", "#7D4410", rough=0.68, scale=32.0, bump_str=0.45)),
        ("pisang_grg",  lambda: make_organic_mat("FM_PisangGrg",   "#E2A642", "#C47D24", "#8A4F14", rough=0.62, scale=28.0, bump_str=0.40)),
        ("bakwan",      lambda: make_organic_mat("FM_Bakwan",      "#CE8B32", "#A4621C", "#6E3F12", rough=0.72, scale=36.0, bump_str=0.50)),
        ("chili",       lambda: make_organic_mat("FM_ChiliGreen",  "#5A9628", "#3F7318", "#264B0C", rough=0.38, scale=16.0, bump_str=0.10)),
        ("ceramic",     lambda: make_organic_mat("FM_Ceramic",     "#EAE4D6", "#DDD5C4", "#C2B8A4", rough=0.32, scale=10.0, bump_str=0.05)),
        ("ceramic_rim", lambda: make_organic_mat("FM_CeramicRim",  "#3A6C48", "#2B5336", "#1D3B25", rough=0.34, scale=12.0, bump_str=0.05)),
        ("rice",        lambda: make_organic_mat("FM_SteamedRice", "#F4F1E8", "#E6E1D4", "#CFC8B8", rough=0.78, scale=55.0, bump_str=0.48)),
        ("egg_white",   lambda: make_organic_mat("FM_EggWhite",    "#F6F2E4", "#E8DFC4", "#C49C5C", rough=0.45, scale=20.0, bump_str=0.15)),
        ("egg_yolk",    lambda: make_organic_mat("FM_EggYolk",     "#F2A418", "#DC820E", "#B25E08", rough=0.30, scale=14.0, bump_str=0.08)),
        ("tempe_orek",  lambda: make_organic_mat("FM_TempeOrek",   "#8A441C", "#622B0E", "#3D1806", rough=0.52, scale=28.0, bump_str=0.35)),
        ("kerupuk",     lambda: make_organic_mat("FM_Kerupuk",     "#F2E8D0", "#DFD0B0", "#C4B08C", rough=0.76, scale=38.0, bump_str=0.42)),
        ("blekan_tin",  lambda: make_organic_mat("FM_BlekanTin",   "#4B8998", "#356B7A", "#244C58", rough=0.44, metallic=0.38, scale=12.0, bump_str=0.18)),
        ("red_lid",     lambda: make_organic_mat("FM_RedLid",      "#B83226", "#94221A", "#6A1510", rough=0.42, scale=16.0, bump_str=0.12)),
        ("chrome",      lambda: make_organic_mat("FM_Chrome",      "#CFD4D2", "#A8AEAC", "#7A807E", rough=0.28, metallic=0.72, scale=14.0, bump_str=0.06)),
        ("wood_tray",   lambda: make_organic_mat("FM_WoodTray",    "#6E4B2E", "#52361F", "#382414", rough=0.76, scale=16.0, bump_str=0.22)),
        ("blirik",      lambda: make_blirik_enamel_mat("FM_TekoBlirik")),
        ("coffee",      lambda: make_organic_mat("FM_KopiTubruk",  "#2A170E", "#1C0E08", "#100805", rough=0.16, scale=18.0, bump_str=0.04)),
        ("kecap_glass", lambda: make_organic_mat("FM_KecapGlass",  "#2B160C", "#1B0C06", "#0E0603", rough=0.18, scale=12.0, bump_str=0.04)),
        ("sambal",      lambda: make_organic_mat("FM_SambalRed",   "#C43018", "#9A1E0E", "#6B1108", rough=0.34, scale=28.0, bump_str=0.22)),
        ("banana",      lambda: make_organic_mat("FM_BananaRipe",  "#E4BE3A", "#C89E26", "#7A6A22", rough=0.58, scale=14.0, bump_str=0.12)),
        ("banana_tip",  lambda: make_organic_mat("FM_BananaTip",   "#46341E", "#302212", "#1E140A", rough=0.85, scale=20.0, bump_str=0.20)),
    ]
    mats, mi = [], {}
    for idx, (k, fn) in enumerate(specs):
        mats.append(fn())
        mi[k] = idx
    return mats, mi


# =============================================================================
# 1. FOOD_BAKI_GORENGAN (Tampah + Daun Pisang + Mendoan, Pisang Goreng, Bakwan, Cabai Rawit)
# =============================================================================
def build_baki_gorengan(mats, mi, loc):
    bm = bmesh.new()
    # Woven shallow round bamboo tampah tray (radius 1.30 studs, rolled bamboo rim)
    add_hollow_lathe(
        bm,
        outer_rz=[(0.98, 0.0), (1.18, 0.06), (1.30, 0.22), (1.34, 0.28), (1.28, 0.34)],
        inner_rz=[(0.96, 0.09), (1.14, 0.14), (1.22, 0.28), (1.24, 0.33)],
        segs=24,
        mat_idx=mi["bamboo"],
    )
    # Sculpted curved banana leaf liner resting on the tampah floor (slightly ruffled edge!)
    add_sculpted_blob(bm, (0.0, 0.0, 0.13), (1.06, 0.96, 0.045), subdivs=2, bump_amp=0.10, seed=2.1, mat_idx=mi["leaf"], flatten_bottom=True)
    # Leaf midrib vein
    add_curved_tube(bm, [(-0.98, 0.0, 0.16, 0.03), (0.0, 0.02, 0.17, 0.035), (0.98, -0.02, 0.16, 0.025)], segs=6, mat_idx=mi["leaf"])

    # Pile of 4 Crispy Tempe Mendoan / Tahu Isi (back-left quadrant)
    mendoan_specs = [
        ((-0.44,  0.34, 0.26), (0.42, 0.28, 0.09), (0.12, -0.18,  0.35), 1.1),
        ((-0.30,  0.14, 0.36), (0.40, 0.26, 0.09), (-0.15, 0.22,  0.85), 2.4),
        ((-0.58,  0.04, 0.30), (0.38, 0.25, 0.085), (0.18, 0.14, -0.40), 3.7),
        ((-0.18,  0.42, 0.38), (0.36, 0.24, 0.085), (-0.08, -0.25, 1.15), 4.9),
    ]
    for pos, sc, rot, sd in mendoan_specs:
        add_sculpted_blob(bm, pos, sc, subdivs=2, bump_amp=0.18, seed=sd, rot_euler=rot, mat_idx=mi["gorengan"], wave_freq=5.0)

    # Pile of 4 Pisang Goreng Kipas (fanned golden crispy fried bananas, front-right)
    pisang_specs = [
        (( 0.44,  0.22, 0.28), (0.46, 0.24, 0.11), (0.14,  0.24, -0.55), 6.2),
        (( 0.30, -0.08, 0.36), (0.44, 0.22, 0.11), (-0.18, -0.15,  0.28), 7.5),
        (( 0.56, -0.22, 0.28), (0.42, 0.22, 0.10), (0.10, -0.22,  0.95), 8.8),
        (( 0.14,  0.18, 0.45), (0.40, 0.21, 0.10), (0.20,  0.18, -0.20), 9.4),
    ]
    for pos, sc, rot, sd in pisang_specs:
        add_sculpted_blob(bm, pos, sc, subdivs=2, bump_amp=0.22, seed=sd, rot_euler=rot, mat_idx=mi["pisang_grg"], wave_freq=4.5)

    # Pile of 4 Crispy Ruffled Bakwan Sayur (front-left)
    bakwan_specs = [
        ((-0.26, -0.44, 0.26), (0.30, 0.28, 0.11), (0.08,  0.12, 0.2), 11.1),
        (( 0.08, -0.48, 0.28), (0.31, 0.29, 0.11), (-0.14, 0.10, 1.1), 12.3),
        ((-0.08, -0.26, 0.39), (0.29, 0.27, 0.10), (0.16, -0.18, 2.0), 13.7),
        ((-0.52, -0.34, 0.32), (0.28, 0.26, 0.10), (-0.10, -0.22, 0.7), 14.5),
    ]
    for pos, sc, rot, sd in bakwan_specs:
        add_sculpted_blob(bm, pos, sc, subdivs=2, bump_amp=0.24, seed=sd, rot_euler=rot, mat_idx=mi["bakwan"], wave_freq=6.0)

    # 5 Tiny Curved Green Cabai Rawit Chilies tucked along front edge!
    chili_paths = [
        [(0.62, -0.52, 0.22, 0.035), (0.72, -0.46, 0.24, 0.042), (0.82, -0.36, 0.23, 0.024), (0.88, -0.28, 0.22, 0.010)],
        [(0.48, -0.64, 0.22, 0.032), (0.60, -0.60, 0.24, 0.040), (0.70, -0.54, 0.23, 0.022), (0.76, -0.48, 0.22, 0.010)],
        [(0.28, -0.74, 0.21, 0.034), (0.39, -0.70, 0.23, 0.040), (0.48, -0.64, 0.22, 0.020), (0.54, -0.59, 0.21, 0.009)],
        [(-0.74, -0.18, 0.22, 0.032), (-0.70, -0.06, 0.24, 0.040), (-0.64, 0.04, 0.23, 0.020), (-0.58, 0.10, 0.22, 0.009)],
        [(-0.64, -0.48, 0.22, 0.034), (-0.54, -0.56, 0.24, 0.040), (-0.44, -0.60, 0.23, 0.020), (-0.36, -0.62, 0.22, 0.009)],
    ]
    for path in chili_paths:
        add_curved_tube(bm, path, segs=7, mat_idx=mi["chili"])

    return finalize_prop("food_baki_gorengan", bm, mats, loc)


# =============================================================================
# 2. FOOD_PIRING_NASI_LAUK (Ceramic Plate + Nasi Putih + Telur Ceplok + Tempe Orek + Kerupuk)
# =============================================================================
def build_piring_nasi(mats, mi, loc):
    bm = bmesh.new()
    # Vintage ceramic plate with foot ring + wide rim
    add_hollow_lathe(
        bm,
        outer_rz=[(0.48, 0.0), (0.52, 0.04), (0.86, 0.14), (1.02, 0.22), (1.00, 0.26)],
        inner_rz=[(0.50, 0.07), (0.76, 0.12), (0.94, 0.21), (0.97, 0.25)],
        segs=24,
        mat_idx=mi["ceramic"],
    )
    # Green vintage enamel trim HOLLOW ring around outer rim (never covers plate interior!)
    add_hollow_lathe(
        bm,
        outer_rz=[(0.96, 0.205), (1.03, 0.235), (1.01, 0.268)],
        inner_rz=[(0.91, 0.215), (0.94, 0.258)],
        segs=24,
        mat_idx=mi["ceramic_rim"],
    )

    # Steamed white rice dome (Nasi Putih) on back-left of plate
    add_sculpted_blob(bm, (-0.22, 0.16, 0.28), (0.42, 0.38, 0.24), subdivs=2, bump_amp=0.09, seed=21.0, mat_idx=mi["rice"], flatten_bottom=True, wave_freq=9.0)

    # Telur Ceplok (crispy-edged wavy fried egg white + bright glossy golden yolk dome!)
    add_sculpted_blob(bm, (0.28, -0.10, 0.19), (0.38, 0.33, 0.055), subdivs=2, bump_amp=0.16, seed=25.0, mat_idx=mi["egg_white"], flatten_bottom=True)
    add_sculpted_blob(bm, (0.30, -0.08, 0.26), (0.14, 0.14, 0.095), subdivs=2, bump_amp=0.03, seed=26.0, mat_idx=mi["egg_yolk"], flatten_bottom=True)

    # Glazed brown Tempe Orek chunks & green Tumis Sayur piled clearly on front-left!
    for idx, (px, py, pz) in enumerate([
        (-0.34, -0.32, 0.21), (-0.18, -0.40, 0.22), (-0.02, -0.34, 0.21),
        (-0.24, -0.22, 0.26), (-0.42, -0.18, 0.21), (-0.12, -0.24, 0.25),
    ]):
        add_sculpted_blob(bm, (px, py, pz), (0.12, 0.09, 0.075), subdivs=1, bump_amp=0.18, seed=30 + idx, rot_euler=(0.2 * idx, -0.15 * idx, 0.8 * idx), mat_idx=mi["tempe_orek"])
    for idx, (px, py, pz) in enumerate([(0.10, 0.42, 0.21), (0.26, 0.36, 0.22), (0.36, 0.24, 0.21), (0.18, 0.28, 0.24)]):
        add_sculpted_blob(bm, (px, py, pz), (0.13, 0.10, 0.075), subdivs=1, bump_amp=0.20, seed=40 + idx, mat_idx=mi["leaf"])

    # Wavy Kerupuk Udang resting on back-right rim of plate!
    add_wavy_kerupuk(bm, (0.48, 0.38, 0.34), radius=0.35, thick=0.05, rot_euler=(0.35, -0.42, 0.3), mat_idx=mi["kerupuk"])

    return finalize_prop("food_piring_nasi_lauk", bm, mats, loc)


# =============================================================================
# 3. FOOD_KALENG_KRUPUK (Iconic 1996 Indonesian Turquoise Blekan Tin + Glass + Wavy Kerupuk Inside!)
# =============================================================================
def build_kaleng_krupuk(mats, mi, glass_mat, loc):
    bm = bmesh.new()
    bm_g = bmesh.new()

    # Square tin blekan body (1.40W x 1.40D x 1.75H) with hollow interior & circular front window cutout!
    hw, hh = 0.70, 1.75
    t = 0.065
    # Bottom, back, left, right walls
    add_box(bm, -hw, hw, -hw, hw, 0.0, t, mi["blekan_tin"])
    add_box(bm, -hw, hw, hw - t, hw, t, hh, mi["blekan_tin"])
    add_box(bm, -hw, -hw + t, -hw, hw, t, hh, mi["blekan_tin"])
    add_box(bm, hw - t, hw, -hw, hw, t, hh, mi["blekan_tin"])
    # Front wall framing a clear square-octagonal viewing window (X: -0.46..+0.46, Z: 0.32..1.38)
    add_box(bm, -hw, hw, -hw, -hw + t, t, 0.32, mi["blekan_tin"])
    add_box(bm, -hw, hw, -hw, -hw + t, 1.38, hh, mi["blekan_tin"])
    add_box(bm, -hw, -0.46, -hw, -hw + t, 0.32, 1.38, mi["blekan_tin"])
    add_box(bm, 0.46, hw, -hw, -hw + t, 0.32, 1.38, mi["blekan_tin"])
    # Embossed horizontal tin reinforcement ribs on sides + chrome window bezel
    for rz in (0.45, 0.90, 1.35):
        add_box(bm, -hw - 0.02, -hw, -hw + 0.12, hw - 0.12, rz - 0.03, rz + 0.03, mi["blekan_tin"])
        add_box(bm, hw, hw + 0.02, -hw + 0.12, hw - 0.12, rz - 0.03, rz + 0.03, mi["blekan_tin"])
    # Chrome bezel framing front window
    add_box(bm, -0.50, 0.50, -hw - 0.03, -hw + 0.02, 0.28, 0.34, mi["chrome"])
    add_box(bm, -0.50, 0.50, -hw - 0.03, -hw + 0.02, 1.36, 1.42, mi["chrome"])
    add_box(bm, -0.50, -0.44, -hw - 0.03, -hw + 0.02, 0.34, 1.36, mi["chrome"])
    add_box(bm, 0.44, 0.50, -hw - 0.03, -hw + 0.02, 0.34, 1.36, mi["chrome"])
    # Top round/square slip-on blekan lid + chrome pull handle
    add_box(bm, -hw - 0.04, hw + 0.04, -hw - 0.04, hw + 0.04, hh - 0.04, hh + 0.12, mi["blekan_tin"])
    add_lathe_solid(bm, [(0.52, hh + 0.12), (0.50, hh + 0.20), (0.44, hh + 0.23)], segs=20, mat_idx=mi["blekan_tin"])
    add_curved_tube(bm, [(-0.18, 0, hh + 0.22, 0.032), (-0.14, 0, hh + 0.38, 0.032), (0.14, 0, hh + 0.38, 0.032), (0.18, 0, hh + 0.22, 0.032)], segs=8, mat_idx=mi["chrome"])

    # 6 Sculpted Wavy White Kerupuk Kampung piled visibly inside the blekan!
    krupuk_pos = [
        ((-0.18, -0.12, 0.38), (0.4, 0.2, 0.5)),
        (( 0.20, -0.08, 0.42), (-0.3, 0.5, 1.2)),
        (( 0.02,  0.14, 0.64), (0.5, -0.4, 2.0)),
        ((-0.16, -0.16, 0.82), (0.8, 0.3, -0.6)),
        (( 0.18, -0.14, 0.96), (-0.6, -0.2, 0.9)),
        (( 0.00, -0.05, 1.22), (0.4, 0.6, 1.7)),
    ]
    for pos, rot in krupuk_pos:
        add_wavy_kerupuk(bm, pos, radius=0.33, thick=0.06, segs=16, rot_euler=rot, mat_idx=mi["kerupuk"])

    # Clear front viewing glass pane (separate MeshPart!)
    add_box(bm_g, -0.45, 0.45, -hw - 0.01, -hw + 0.03, 0.33, 1.37, 0)

    obj_tin = finalize_prop("food_kaleng_krupuk", bm, mats, loc)
    obj_glass = finalize_prop("food_kaleng_krupuk_glass", bm_g, [glass_mat], loc)
    return obj_tin, obj_glass


# =============================================================================
# 4. FOOD_TOPLES_JAJANAN (12-Sided Vintage Glass Jar + Red Screw Lid + Crispy Rempeyek/Snacks Inside)
# =============================================================================
def build_toples_jajanan(mats, mi, glass_mat, loc):
    bm = bmesh.new()
    bm_g = bmesh.new()

    # Clear 12-sided thick glass jar shell
    add_hollow_lathe(
        bm_g,
        outer_rz=[(0.48, 0.0), (0.54, 0.08), (0.55, 1.22), (0.46, 1.38), (0.42, 1.48)],
        inner_rz=[(0.42, 0.10), (0.47, 0.16), (0.48, 1.20), (0.40, 1.36), (0.36, 1.48)],
        segs=12,
        mat_idx=0,
        smooth=False,
    )
    # Ribbed classic red plastic screw lid
    add_lathe_solid(
        bm,
        [(0.45, 1.44), (0.47, 1.48), (0.47, 1.66), (0.44, 1.70), (0.36, 1.72)],
        segs=24,
        flute_amp=0.015,
        flute_count=24,
        mat_idx=mi["red_lid"],
    )
    # Stacked crispy Rempeyek / Rengginang snacks filling the jar visibly!
    for k in range(7):
        ang = k * 1.15
        z = 0.24 + k * 0.15
        add_sculpted_blob(
            bm,
            (math.cos(ang) * 0.11, math.sin(ang) * 0.11, z),
            (0.32, 0.28, 0.065),
            subdivs=2,
            bump_amp=0.22,
            seed=50 + k,
            rot_euler=(0.15 * math.sin(ang), 0.18 * math.cos(ang), ang),
            mat_idx=mi["gorengan"] if k % 2 == 0 else mi["kerupuk"],
            wave_freq=5.5,
        )

    return finalize_prop("food_toples_jajanan", bm, mats, loc), finalize_prop("food_toples_jajanan_glass", bm_g, [glass_mat], loc)


# =============================================================================
# 5. FOOD_TERMOS_KOPI (Classic 1996 Steel Vacuum Thermos — Red/Cream + Chrome Collar + Handle)
# =============================================================================
def build_termos_kopi(mats, mi, loc):
    bm = bmesh.new()
    # Painted vintage red fluted lower body + cream mid band + chrome base & shoulder + cup-cap lid
    add_lathe_solid(bm, [(0.44, 0.0), (0.48, 0.05), (0.48, 0.14)], segs=20, mat_idx=mi["chrome"])
    add_lathe_solid(bm, [(0.48, 0.14), (0.49, 0.20), (0.49, 1.05)], segs=20, flute_amp=0.008, flute_count=20, mat_idx=mi["red_lid"])
    add_lathe_solid(bm, [(0.495, 1.05), (0.495, 1.38)], segs=20, mat_idx=mi["ceramic"])
    add_lathe_solid(bm, [(0.49, 1.38), (0.49, 1.68), (0.42, 1.82)], segs=20, mat_idx=mi["red_lid"])
    # Chrome neck collar
    add_lathe_solid(bm, [(0.42, 1.82), (0.34, 1.92), (0.32, 2.02)], segs=20, mat_idx=mi["chrome"])
    # Cup-shaped screw cap lid
    add_lathe_solid(bm, [(0.34, 2.00), (0.36, 2.06), (0.35, 2.34), (0.31, 2.40)], segs=20, mat_idx=mi["red_lid"])
    # Molded ergonomic C-handle on side (+X)
    add_curved_tube(
        bm,
        [(0.46, 0, 1.62, 0.055), (0.72, 0, 1.56, 0.058), (0.76, 0, 1.15, 0.058), (0.70, 0, 0.72, 0.055), (0.46, 0, 0.66, 0.055)],
        segs=10,
        mat_idx=mi["ceramic"],
    )
    return finalize_prop("food_termos_kopi", bm, mats, loc)


# =============================================================================
# 6. FOOD_NAMPAN_KOPI_SQ02 (Wooden Serving Tray + Teko Blirik Enamel Hijau + 2 Gelas Belimbing Kopi!)
# =============================================================================
def build_nampan_kopi_sq02(mats, mi, glass_mat, loc):
    bm = bmesh.new()
    bm_g = bmesh.new()

    # Handcrafted wooden serving tray (2.80W x 1.80D) with raised beveled rim rails & side grip bars
    tw, td = 1.40, 0.90
    add_box(bm, -tw, tw, -td, td, 0.0, 0.09, mi["wood_tray"])
    add_box(bm, -tw, tw, -td, -td + 0.09, 0.09, 0.24, mi["wood_tray"])
    add_box(bm, -tw, tw, td - 0.09, td, 0.09, 0.24, mi["wood_tray"])
    add_box(bm, -tw, -tw + 0.09, -td + 0.09, td - 0.09, 0.09, 0.26, mi["wood_tray"])
    add_box(bm, tw - 0.09, tw, -td + 0.09, td - 0.09, 0.09, 0.26, mi["wood_tray"])
    # Raised arched wooden handles on left & right ends
    for sx in (-tw + 0.045, tw - 0.045):
        add_curved_tube(bm, [(sx, -0.32, 0.25, 0.036), (sx, -0.24, 0.38, 0.038), (sx, 0.24, 0.38, 0.038), (sx, 0.32, 0.25, 0.036)], segs=8, mat_idx=mi["wood_tray"])

    # Iconic Green-Mottled Enamel Teapot (Teko Blirik) on left of tray (-0.62, 0.02, 0.09)
    tc = (-0.62, 0.02, 0.09)
    add_lathe_solid(
        bm,
        [(0.34, 0.0), (0.48, 0.14), (0.50, 0.42), (0.44, 0.86), (0.36, 1.06), (0.39, 1.12)],
        segs=20,
        center=tc,
        mat_idx=mi["blirik"],
    )
    # Domed lid + dark knob
    add_lathe_solid(bm, [(0.37, 1.12), (0.30, 1.22), (0.12, 1.28)], segs=18, center=tc, mat_idx=mi["blirik"])
    add_lathe_solid(bm, [(0.05, 1.28), (0.09, 1.34), (0.07, 1.40)], segs=12, center=tc, mat_idx=mi["coffee"])
    # S-curved teapot spout pointing +X toward cups
    add_curved_tube(
        bm,
        [(tc[0] + 0.42, tc[1], tc[2] + 0.30, 0.10),
         (tc[0] + 0.62, tc[1], tc[2] + 0.56, 0.08),
         (tc[0] + 0.72, tc[1], tc[2] + 0.92, 0.062),
         (tc[0] + 0.82, tc[1], tc[2] + 1.08, 0.052)],
        segs=10,
        mat_idx=mi["blirik"],
    )
    # Teapot loop handle on -X
    add_curved_tube(
        bm,
        [(tc[0] - 0.38, tc[1], tc[2] + 0.92, 0.048),
         (tc[0] - 0.68, tc[1], tc[2] + 0.86, 0.052),
         (tc[0] - 0.72, tc[1], tc[2] + 0.52, 0.052),
         (tc[0] - 0.46, tc[1], tc[2] + 0.30, 0.048)],
        segs=10,
        mat_idx=mi["blirik"],
    )

    # 2 Classic Gelas Belimbing Kopi Tubruk + Ceramic Saucers + Stainless Spoons on right of tray!
    for gx, gy in [(0.56, -0.34), (0.64, 0.36)]:
        # Ceramic saucer (lepek) + green rim
        add_hollow_lathe(
            bm,
            outer_rz=[(0.26, 0.09), (0.44, 0.14), (0.48, 0.19)],
            inner_rz=[(0.24, 0.13), (0.40, 0.16), (0.46, 0.19)],
            segs=18,
            center=(gx, gy, 0.0),
            mat_idx=mi["ceramic"],
        )
        # Hot dark Kopi Tubruk coffee liquid inside the fluted glass
        add_lathe_solid(bm, [(0.19, 0.24), (0.23, 0.76)], segs=16, center=(gx, gy, 0.0), mat_idx=mi["coffee"])
        # Stainless tea spoon resting on saucer rim
        add_curved_tube(
            bm,
            [(gx + 0.26, gy - 0.22, 0.17, 0.022), (gx + 0.38, gy - 0.10, 0.20, 0.016), (gx + 0.48, gy + 0.08, 0.22, 0.014)],
            segs=6,
            mat_idx=mi["chrome"],
        )
        # Fluted 12-ribbed Gelas Belimbing clear glass tumbler (in bm_g!)
        add_hollow_lathe(
            bm_g,
            outer_rz=[(0.22, 0.14), (0.24, 0.28), (0.28, 0.90), (0.28, 0.94)],
            inner_rz=[(0.19, 0.24), (0.24, 0.90), (0.25, 0.94)],
            segs=16,
            center=(gx, gy, 0.0),
            flute_amp=0.014,
            flute_count=12,
            mat_idx=0,
        )

    return finalize_prop("food_nampan_kopi_sq02", bm, mats, loc), finalize_prop("food_nampan_kopi_glass", bm_g, [glass_mat], loc)


# =============================================================================
# 7. FOOD_BOTOL_KECAP_SAUS (Botol Kecap Manis + Botol Sambal + Mangkuk Sambal & Sendok)
# =============================================================================
def build_botol_kecap_saus(mats, mi, loc):
    bm = bmesh.new()
    # Tall tapered dark-glass Botol Kecap Manis (-0.34, 0.0, 0.0)
    add_lathe_solid(
        bm,
        [(0.20, 0.0), (0.22, 0.05), (0.22, 0.72), (0.18, 0.94), (0.095, 1.18), (0.095, 1.40), (0.11, 1.44)],
        segs=16,
        center=(-0.34, 0.0, 0.0),
        mat_idx=mi["kecap_glass"],
    )
    # Vintage cream-paper wrap label band (zero text!) + red bottle cap
    add_lathe_solid(bm, [(0.228, 0.24), (0.228, 0.64)], segs=16, center=(-0.34, 0.0, 0.0), mat_idx=mi["ceramic"])
    add_lathe_solid(bm, [(0.108, 1.42), (0.112, 1.56), (0.095, 1.58)], segs=14, center=(-0.34, 0.0, 0.0), mat_idx=mi["red_lid"])

    # Slightly shorter Red Botol Sambal / Saos (0.12, 0.14, 0.0)
    add_lathe_solid(
        bm,
        [(0.18, 0.0), (0.19, 0.05), (0.19, 0.62), (0.15, 0.80), (0.085, 1.02), (0.085, 1.22)],
        segs=16,
        center=(0.12, 0.14, 0.0),
        mat_idx=mi["sambal"],
    )
    add_lathe_solid(bm, [(0.198, 0.22), (0.198, 0.54)], segs=16, center=(0.12, 0.14, 0.0), mat_idx=mi["ceramic"])
    add_lathe_solid(bm, [(0.096, 1.20), (0.098, 1.32), (0.082, 1.34)], segs=14, center=(0.12, 0.14, 0.0), mat_idx=mi["ceramic"])

    # Small Ceramic Mangkuk Sambal + Chili paste + Tiny wooden spoon (0.38, -0.26, 0.0)
    mc = (0.38, -0.26, 0.0)
    add_hollow_lathe(
        bm,
        outer_rz=[(0.18, 0.0), (0.26, 0.12), (0.29, 0.28)],
        inner_rz=[(0.16, 0.07), (0.24, 0.26)],
        segs=16,
        center=mc,
        mat_idx=mi["ceramic"],
    )
    add_sculpted_blob(bm, (mc[0], mc[1], 0.20), (0.21, 0.21, 0.06), subdivs=2, bump_amp=0.14, seed=77.0, mat_idx=mi["sambal"])
    add_curved_tube(bm, [(mc[0] - 0.05, mc[1], 0.22, 0.02), (mc[0] + 0.18, mc[1] - 0.12, 0.44, 0.018)], segs=6, mat_idx=mi["wood_tray"])

    return finalize_prop("food_botol_kecap_saus", bm, mats, loc)


# =============================================================================
# 8. FOOD_PISANG_GANTUNG (Iconic Hanging Bunch of 8 Curved Ripe Pisang Raja Bananas!)
# =============================================================================
def build_pisang_gantung(mats, mi, loc):
    bm = bmesh.new()
    # Natural hanging twine rope + slim arched green-brown sisir stalk (tangkai pisang)
    add_curved_tube(bm, [(0, 0.05, 1.80, 0.025), (0, 0.05, 1.05, 0.028)], segs=7, mat_idx=mi["bamboo"])
    add_curved_tube(
        bm,
        [(-0.42, 0.08, 0.92, 0.065), (-0.18, 0.04, 1.04, 0.085), (0.0, 0.02, 1.08, 0.092), (0.18, 0.04, 1.04, 0.085), (0.42, 0.08, 0.92, 0.065)],
        segs=8,
        mat_idx=mi["leaf"],
    )

    # 9 Realistic Crescent-Curved Ripe Pisang Raja fingers arching outward & curling UP at tips!
    for row in range(2):
        count = 5 if row == 0 else 4
        y_base = -0.02 if row == 0 else 0.14
        for k in range(count):
            t = (k - (count - 1) * 0.5) / max(1.0, (count - 1) * 0.5)  # -1..+1
            x0 = t * 0.38
            z0 = 1.04 - 0.12 * (t * t)
            fan_x = t * 0.24
            out_y = -0.34 if row == 0 else -0.10
            # Authentic crescent banana curve: starts at stem -> curves down & forward -> curls gently upward at blossom tip!
            pts = [
                (x0,                 y_base,                 z0,         0.042),
                (x0 + fan_x * 0.25,  y_base + out_y * 0.38,  z0 - 0.22,  0.095),
                (x0 + fan_x * 0.52,  y_base + out_y * 0.85,  z0 - 0.48,  0.112),
                (x0 + fan_x * 0.72,  y_base + out_y * 1.32,  z0 - 0.64,  0.105),
                (x0 + fan_x * 0.86,  y_base + out_y * 1.66,  z0 - 0.58,  0.072),
                (x0 + fan_x * 0.94,  y_base + out_y * 1.82,  z0 - 0.48,  0.026),
            ]
            add_curved_tube(bm, pts, segs=8, mat_idx=mi["banana"])
            tip = pts[-1]
            add_sculpted_blob(bm, (tip[0], tip[1] - 0.02, tip[2] + 0.02), (0.028, 0.028, 0.032), subdivs=1, bump_amp=0.1, seed=k + row * 7, mat_idx=mi["banana_tip"])

    return finalize_prop("food_pisang_gantung", bm, mats, loc)


# =============================================================================
# BAKE, RENDER QA & GLB EXPORT
# =============================================================================
def bake_pbr_maps(obj, prefix, res=1024):
    kl.ensure_dir(TEX_DIR)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4
    scene.cycles.use_denoising = False

    color_img = bpy.data.images.new(f"{prefix}_color", width=res, height=res)
    color_img.colorspace_settings.name = "sRGB"
    rough_img = bpy.data.images.new(f"{prefix}_roughness", width=res, height=res)
    rough_img.colorspace_settings.name = "Non-Color"
    norm_img = bpy.data.images.new(f"{prefix}_normal", width=res, height=res)
    norm_img.colorspace_settings.name = "Non-Color"

    def _add_img_node(mat, img):
        nt = mat.node_tree
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = img
        nt.nodes.active = node
        return node

    kl.select_only(obj)
    for bake_type, img, pass_f, fname in [
        ("DIFFUSE", color_img, {"COLOR"}, f"{prefix}_color.png"),
        ("ROUGHNESS", rough_img, set(), f"{prefix}_roughness.png"),
        ("NORMAL", norm_img, set(), f"{prefix}_normal.png"),
    ]:
        tmp_nodes = []
        for slot in obj.material_slots:
            if slot.material and slot.material.use_nodes:
                tmp_nodes.append((slot.material.node_tree, _add_img_node(slot.material, img)))
        if pass_f:
            bpy.ops.object.bake(type=bake_type, pass_filter=pass_f, margin=12)
        else:
            bpy.ops.object.bake(type=bake_type, margin=12)
        out_p = os.path.join(TEX_DIR, fname)
        img.filepath_raw = out_p
        img.file_format = "PNG"
        img.save()
        for nt, n in tmp_nodes:
            nt.nodes.remove(n)

    return (
        os.path.join(TEX_DIR, f"{prefix}_color.png"),
        os.path.join(TEX_DIR, f"{prefix}_roughness.png"),
        os.path.join(TEX_DIR, f"{prefix}_normal.png"),
    )


def apply_baked_pbr(obj, mat_name, color_path, rough_path, norm_path):
    mat = bpy.data.materials.new(mat_name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0

    def _load(path, cs):
        img = bpy.data.images.load(path, check_existing=True)
        img.colorspace_settings.name = cs
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        return tex

    t_col = _load(color_path, "sRGB")
    t_rgh = _load(rough_path, "Non-Color")
    t_nrm = _load(norm_path, "Non-Color")
    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(t_col.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(t_rgh.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(t_nrm.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def render_qa_shots():
    kl.ensure_dir(PREV_DIR)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    cam_d = bpy.data.cameras.new("FoodCam")
    cam_o = bpy.data.objects.new("FoodCam", cam_d)
    bpy.context.collection.objects.link(cam_o)
    scene.camera = cam_o

    def _snap(fname, eye_s, tgt_s, lens=42.0):
        cam_d.lens = lens
        eye = Vector(eye_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam_o.location = eye
        cam_o.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, fname)
        bpy.ops.render.render(write_still=True)

    _snap("food_hero_all.png", (0.5, -10.5, 5.2), (0.0, 0.0, 0.7), lens=38.0)
    _snap("food_closeup_gorengan_nasi.png", (-3.8, -4.5, 3.0), (-3.8, 0.0, 0.25), lens=46.0)
    _snap("food_closeup_kaleng_toples_kopi.png", (2.6, -5.8, 2.8), (2.4, 0.0, 0.8), lens=44.0)

    bpy.data.objects.remove(cam_o, do_unlink=True)


def build_all(do_bake=False):
    kl.reset_scene()
    mats, mi = make_materials()
    glass_mat = make_clear_glass_mat()

    # Arrange all 8 hero props neatly in a showcase line for inspection & easy separation in Studio
    o_gorengan = build_baki_gorengan(mats, mi, (-5.2, 0.0, 0.0))
    o_nasi     = build_piring_nasi(mats, mi, (-2.4, 0.0, 0.0))
    o_kaleng, o_kaleng_g = build_kaleng_krupuk(mats, mi, glass_mat, (0.0, 0.0, 0.0))
    o_toples, o_toples_g = build_toples_jajanan(mats, mi, glass_mat, (2.0, 0.0, 0.0))
    o_termos   = build_termos_kopi(mats, mi, (3.6, 0.0, 0.0))
    o_nampan, o_nampan_g = build_nampan_kopi_sq02(mats, mi, glass_mat, (0.0, -2.6, 0.0))
    o_kecap    = build_botol_kecap_saus(mats, mi, (5.2, 0.0, 0.0))
    o_pisang   = build_pisang_gantung(mats, mi, (-5.2, -2.8, 0.4))

    opaque_objs = [o_gorengan, o_nasi, o_kaleng, o_toples, o_termos, o_nampan, o_kecap, o_pisang]
    glass_objs = [o_kaleng_g, o_toples_g, o_nampan_g]
    all_objs = opaque_objs + glass_objs

    total_tris = 0
    for obj in all_objs:
        rep = kl.validate_piece(obj, max_tris=20000, require_closed=True)
        total_tris += rep["triangles"]
    print(f"[WARUNG FOOD KIT TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

    scene = bpy.context.scene
    world = bpy.data.worlds.new("FoodWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#DEDAD2")
        bg.inputs["Strength"].default_value = 1.25
    sun_d = bpy.data.lights.new("Sun", type="SUN"); sun_d.energy = 2.6
    sun_o = bpy.data.objects.new("Sun", sun_d)
    sun_o.rotation_euler = (math.radians(48), math.radians(20), math.radians(-30))
    bpy.context.collection.objects.link(sun_o)

    if do_bake:
        for g in glass_objs:
            g.hide_render = True
        for obj in opaque_objs:
            res = 1024
            c_p, r_p, n_p = bake_pbr_maps(obj, obj.name, res=res)
            apply_baked_pbr(obj, f"{obj.name}_BakedMat", c_p, r_p, n_p)
        for g in glass_objs:
            g.hide_render = False

        kl.ensure_dir(MESH_DIR)
        bpy.ops.object.select_all(action="DESELECT")
        for obj in all_objs:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = all_objs[0]

        glb_out = os.path.join(MESH_DIR, "prop_warung_makanan_1996_high.glb")
        bpy.ops.export_scene.gltf(
            filepath=glb_out,
            export_format="GLB",
            use_selection=True,
            export_apply=False,
            export_image_format="JPEG",
            export_jpeg_quality=88,
            export_materials="EXPORT",
        )
        size_mb = os.path.getsize(glb_out) / (1024 * 1024)
        print(f"[FOOD KIT GLB EXPORTED] {glb_out} ({size_mb:.2f} MB)")

    render_qa_shots()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[FOOD KIT SAVED] {BLEND_OUT}")


if __name__ == "__main__":
    do_bake = "--bake" in sys.argv
    build_all(do_bake=do_bake)
