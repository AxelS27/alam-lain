"""Desa Jagad Liya (1996) — Warung Table & Roadside Depot Props Kit.

Builds 4 authentic 1990s Indonesian warung & road-maintenance props using kit_lib.py:
1. gelas_kopi_warung_high.glb — Fluted warung coffee glass (gelas belimbing) with kopi tubruk,
   vintage ceramic saucer (lepek), and stainless spoon.
2. termos_air_1990_high.glb   — Classic 1990s red/cream steel vacuum thermos with handle & cup lid.
3. toples_krupuk_1990_high.glb — Clear 12-sided warung glass snack jar with red screw lid & snacks inside.
4. drum_bensin_1990_high.glb  — Weathered 200L steel fuel drum with rolled chimes, ribs & bung plugs.
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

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
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("WTP_"):
            bpy.data.materials.remove(mat)
    for img in list(bpy.data.images):
        if img.name.startswith("WTP_"):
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


def make_weathered_mat(
    name: str,
    hi_hex: str,
    mid_hex: str,
    lo_hex: str,
    rust_hex: str = "#4C2B1A",
    wear_amt: float = 0.25,
    roughness_base: float = 0.55,
    metallic: float = 0.0,
    noise_scale: float = 14.0,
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
    ns.inputs["Detail"].default_value = 7.0
    ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(
        rc.color_ramp,
        [
            (0.18, kl.hex_to_linear(lo_hex)),
            (0.54, kl.hex_to_linear(mid_hex)),
            (0.88, kl.hex_to_linear(hi_hex)),
        ],
    )
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])

    if wear_amt > 0.01:
        n_wear = nt.nodes.new("ShaderNodeTexNoise")
        n_wear.inputs["Scale"].default_value = noise_scale * 0.55
        n_wear.inputs["Detail"].default_value = 8.0
        nt.links.new(tc.outputs["Object"], n_wear.inputs["Vector"])

        w_mask = nt.nodes.new("ShaderNodeValToRGB")
        thresh = max(0.30, 0.78 - wear_amt * 0.5)
        set_ramp_stops(
            w_mask.color_ramp,
            [(thresh, (0.0, 0.0, 0.0, 1.0)), (min(0.95, thresh + 0.14), (1.0, 1.0, 1.0, 1.0))],
        )
        nt.links.new(n_wear.outputs["Fac"], w_mask.inputs["Fac"])

        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["B"].default_value = kl.hex_to_linear(rust_hex)
        nt.links.new(w_mask.outputs["Color"], mx.inputs["Factor"])
        nt.links.new(rc.outputs["Color"], mx.inputs["A"])
        nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(rc.outputs["Color"], bsdf.inputs["Base Color"])

    rr = nt.nodes.new("ShaderNodeValToRGB")
    r_lo = max(0.12, roughness_base - 0.10)
    r_hi = min(0.96, roughness_base + 0.14)
    set_ramp_stops(rr.color_ramp, [(0.2, (r_lo, r_lo, r_lo, 1.0)), (0.8, (r_hi, r_hi, r_hi, 1.0))])
    nt.links.new(ns.outputs["Fac"], rr.inputs["Fac"])
    nt.links.new(rr.outputs["Color"], bsdf.inputs["Roughness"])
    return mat


def make_clear_glass_mat(name: str, hex_tint: str = "#D4E0DC", alpha: float = 0.14):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    try:
        mat.surface_render_method = "BLENDED"
    except Exception:
        pass
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = kl.hex_to_linear(hex_tint)
        bsdf.inputs["Roughness"].default_value = 0.06
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Alpha"].default_value = alpha
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.0
    return mat


def add_lathe_solid(
    bm: bmesh.types.BMesh,
    rings_rz: list[tuple[float, float]],
    segs: int = 12,
    center_studs: tuple[float, float, float] = (0.0, 0.0, 0.0),
    flute_amp: float = 0.0,
    flute_count: int = 0,
    mat_index: int = 0,
    smooth_sides: bool = True,
):
    """Build a watertight closed-solid revolved shell from (radius, z) profile rings."""
    cx, cy, cz = (v * STUD for v in center_studs)
    ring_verts = []
    for r_stud, z_stud in rings_rz:
        row = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            r = r_stud
            if flute_amp > 0.0 and flute_count > 0:
                r += flute_amp * math.cos(flute_count * ang)
            r = max(0.01, r)
            v = bm.verts.new((cx + math.cos(ang) * r * STUD, cy + math.sin(ang) * r * STUD, cz + z_stud * STUD))
            row.append(v)
        ring_verts.append(row)

    for i in range(len(ring_verts) - 1):
        r1, r2 = ring_verts[i], ring_verts[i + 1]
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new([r1[s], r1[s2], r2[s2], r2[s]])
            f.material_index = mat_index
            f.smooth = smooth_sides

    # Cap bottom & top rings (flat caps stay crisp)
    f_bot = bm.faces.new(list(reversed(ring_verts[0])))
    f_bot.material_index = mat_index
    f_bot.smooth = False
    f_top = bm.faces.new(ring_verts[-1])
    f_top.material_index = mat_index
    f_top.smooth = False


def add_hollow_lathe_vessel(
    bm: bmesh.types.BMesh,
    outer_rz: list[tuple[float, float]],
    inner_rz: list[tuple[float, float]],
    segs: int = 12,
    center_studs: tuple[float, float, float] = (0.0, 0.0, 0.0),
    flute_amp: float = 0.0,
    flute_count: int = 0,
    mat_index: int = 0,
    smooth_sides: bool = True,
):
    """Build a watertight hollow cup/glass vessel by stitching outer bottom->rim->inner rim->inner floor."""
    # Profile loops from bottom center -> outer wall up -> rim top -> inner wall down -> inner center
    cx, cy, cz = (v * STUD for v in center_studs)
    full_rz = list(outer_rz) + list(reversed(inner_rz))
    ring_verts = []
    for idx, (r_stud, z_stud) in enumerate(full_rz):
        is_outer = idx < len(outer_rz)
        row = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            r = r_stud
            if is_outer and flute_amp > 0.0 and flute_count > 0 and z_stud > outer_rz[0][1] + 0.04:
                r += flute_amp * math.cos(flute_count * ang)
            r = max(0.015, r)
            v = bm.verts.new((cx + math.cos(ang) * r * STUD, cy + math.sin(ang) * r * STUD, cz + z_stud * STUD))
            row.append(v)
        ring_verts.append(row)

    for i in range(len(ring_verts) - 1):
        r1, r2 = ring_verts[i], ring_verts[i + 1]
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new([r1[s], r1[s2], r2[s2], r2[s]])
            f.material_index = mat_index
            f.smooth = smooth_sides

    f_outer_bot = bm.faces.new(list(reversed(ring_verts[0])))
    f_outer_bot.material_index = mat_index
    f_outer_bot.smooth = False
    f_inner_floor = bm.faces.new(ring_verts[-1])
    f_inner_floor.material_index = mat_index
    f_inner_floor.smooth = False


def apply_sharp_edges(obj, angle_deg: float = 36.0):
    """Mark edges sharper than angle_deg as sharp (split normals via EdgeSplit modifier on export-safe copy or mark sharp)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.edges.ensure_lookup_table()
    thresh = math.radians(angle_deg)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2:
            ang = e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0)
            e.smooth = ang <= thresh
        else:
            e.smooth = False
    bm.to_mesh(obj.data)
    bm.free()
    # Add EdgeSplit modifier with only use_edge_sharp so hard creases export cleanly to glTF
    mod = obj.modifiers.new("CrispCreases", type="EDGE_SPLIT")
    mod.use_edge_angle = False
    mod.use_edge_sharp = True
    kl.select_only(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)


def add_swept_handle(
    bm: bmesh.types.BMesh,
    pts_studs: list[tuple[float, float, float]],
    half_w: float,
    half_h: float,
    mat_index: int = 0,
):
    """Build a single watertight closed-solid square/beveled C-handle along a 3D polyline."""
    rings = []
    for idx, p in enumerate(pts_studs):
        v_p = Vector(p) * STUD
        if idx == 0:
            tangent = (Vector(pts_studs[1]) - Vector(pts_studs[0])).normalized()
        elif idx == len(pts_studs) - 1:
            tangent = (Vector(pts_studs[-1]) - Vector(pts_studs[-2])).normalized()
        else:
            t1 = (Vector(pts_studs[idx]) - Vector(pts_studs[idx - 1])).normalized()
            t2 = (Vector(pts_studs[idx + 1]) - Vector(pts_studs[idx])).normalized()
            tangent = (t1 + t2).normalized()
        side = Vector((0.0, 1.0, 0.0))
        up_perp = tangent.cross(side).normalized()
        hw, hh = half_w * STUD, half_h * STUD
        ring = [
            bm.verts.new(v_p - side * hw - up_perp * hh),
            bm.verts.new(v_p + side * hw - up_perp * hh),
            bm.verts.new(v_p + side * hw + up_perp * hh),
            bm.verts.new(v_p - side * hw + up_perp * hh),
        ]
        rings.append(ring)

    for i in range(len(rings) - 1):
        r1, r2 = rings[i], rings[i + 1]
        for k in range(4):
            k2 = (k + 1) % 4
            f = bm.faces.new([r1[k], r1[k2], r2[k2], r2[k]])
            f.material_index = mat_index
            f.smooth = False
    for cap in (list(reversed(rings[0])), rings[-1]):
        f = bm.faces.new(cap)
        f.material_index = mat_index
        f.smooth = False


def add_spoon_solid(bm: bmesh.types.BMesh, mat_index: int = 2):
    """Build a single connected watertight stainless teaspoon resting on the saucer rim."""
    # Stations from bowl tip -> wide bowl -> neck -> handle end: (center_x, center_y, center_z, half_width, half_thick)
    stations = [
        (0.20, 0.145, 0.140, 0.022, 0.010),
        (0.25, 0.165, 0.138, 0.048, 0.012),
        (0.30, 0.185, 0.145, 0.020, 0.010),
        (0.42, 0.235, 0.162, 0.016, 0.009),
        (0.56, 0.295, 0.180, 0.022, 0.009),
    ]
    dir_xy = Vector((0.36, 0.15, 0.0)).normalized()
    perp_xy = Vector((-dir_xy.y, dir_xy.x, 0.0))
    rings = []
    for cx, cy, cz, hw, ht in stations:
        c = Vector((cx * STUD, cy * STUD, cz * STUD))
        p = perp_xy * (hw * STUD)
        u = Vector((0.0, 0.0, ht * STUD))
        rings.append([
            bm.verts.new(c - p - u),
            bm.verts.new(c + p - u),
            bm.verts.new(c + p + u),
            bm.verts.new(c - p + u),
        ])
    for i in range(len(rings) - 1):
        r1, r2 = rings[i], rings[i + 1]
        for k in range(4):
            k2 = (k + 1) % 4
            f = bm.faces.new([r1[k], r1[k2], r2[k2], r2[k]])
            f.material_index = mat_index
            f.smooth = False
    for cap in (list(reversed(rings[0])), rings[-1]):
        f = bm.faces.new(cap)
        f.material_index = mat_index
        f.smooth = False


def bake_obj(obj, tex_prefix: str, tex_size: int = 512, metallic_baked: float = 0.0):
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

    ic = nimg(f"WTP_{tex_prefix}_C", "sRGB")
    ir = nimg(f"WTP_{tex_prefix}_R", "Non-Color")
    inrm = nimg(f"WTP_{tex_prefix}_N", "Non-Color")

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

    bmat = bpy.data.materials.new(f"WTP_{tex_prefix}_Baked")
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


def export_glb(objs: list, out_path: str):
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


# ---------------------------------------------------------------------------
# 1. Gelas Kopi Warung (Gelas Belimbing + Kopi Tubruk + Lepek + Sendok)
# ---------------------------------------------------------------------------
def build_gelas_kopi(export_files: bool = True, lod: str = "high"):
    reset_scene_clean()
    is_low = lod == "low"
    # Solid opaque parts: 0=vintage cream ceramic saucer, 1=dark coffee liquid, 2=stainless spoon
    m_saucer = make_weathered_mat("WTP_Saucer", "#C8C2B2", "#AEA896", "#8C8675", "#6B5A45", 0.20, 0.35, 0.0, 18.0)
    m_coffee = make_weathered_mat("WTP_Coffee", "#2A180E", "#1D1009", "#120904", "#3B2416", 0.14, 0.18, 0.0, 22.0)
    m_spoon = make_weathered_mat("WTP_Spoon", "#A6ACB0", "#868C90", "#646A6E", "#4A3E35", 0.08, 0.30, 0.80, 16.0)

    bm_solid = bmesh.new()
    if is_low:
        add_lathe_solid(bm_solid, [(0.34, 0.0), (0.50, 0.08), (0.48, 0.11)], segs=8, mat_index=0)
        add_lathe_solid(bm_solid, [(0.21, 0.20), (0.25, 0.64)], segs=8, mat_index=1)
        saucer_top = 0.095
    else:
        # Ceramic saucer (lepek) at Z=0..0.13
        add_hollow_lathe_vessel(
            bm_solid,
            outer_rz=[(0.26, 0.0), (0.44, 0.04), (0.52, 0.13)],
            inner_rz=[(0.24, 0.055), (0.42, 0.07), (0.49, 0.13)],
            segs=12,
            center_studs=(0.0, 0.0, 0.0),
            mat_index=0,
        )
        # Dark kopi tubruk body inside the glass (strictly smaller than inner glass wall, resting above saucer floor)
        add_lathe_solid(
            bm_solid,
            rings_rz=[(0.19, 0.21), (0.23, 0.62), (0.245, 0.64)],
            segs=10,
            center_studs=(0.0, 0.0, 0.0),
            mat_index=1,
        )
        # Small stainless teaspoon resting cleanly on saucer rim (single watertight shell)
        add_spoon_solid(bm_solid, mat_index=2)
        saucer_top = 0.065

    solid_obj = kl.finalize_mesh("gelas_kopi_cup", bm_solid, [m_saucer, m_coffee, m_spoon], island_margin=0.02)
    meta_s = kl.validate_piece(solid_obj, max_tris=260 if not is_low else 95, require_closed=True)
    apply_sharp_edges(solid_obj, 36.0)
    tex_prefix = "gelas_kopi_warung" if not is_low else "gelas_kopi_warung_low"
    if export_files:
        bake_obj(solid_obj, tex_prefix, tex_size=256 if is_low else 512, metallic_baked=0.05)

    # Clear fluted glass tumbler (gelas belimbing: 8 alternating flutes via 16 segs)
    bm_glass = bmesh.new()
    if is_low:
        add_lathe_solid(bm_glass, [(0.23, saucer_top), (0.295, 0.82)], segs=8, mat_index=0)
    else:
        add_hollow_lathe_vessel(
            bm_glass,
            outer_rz=[(0.23, 0.065), (0.26, 0.42), (0.295, 0.82)],
            inner_rz=[(0.20, 0.195), (0.26, 0.82)],
            segs=16,
            center_studs=(0.0, 0.0, 0.0),
            flute_amp=0.018,
            flute_count=8,
            mat_index=0,
        )
    glass_obj = kl.finalize_mesh("gelas_kopi_glass", bm_glass, [make_clear_glass_mat("WTP_ClearGlass", "#DCE6E2", 0.12)], island_margin=0.02)
    meta_g = kl.validate_piece(glass_obj, max_tris=55 if is_low else 170, require_closed=True)
    apply_sharp_edges(glass_obj, 38.0)
    total_t = meta_s["triangles"] + meta_g["triangles"]
    assert total_t <= (150 if is_low else 400), f"gelas_kopi {lod} exceeded budget: {total_t}"

    if export_files:
        export_glb([solid_obj, glass_obj], os.path.join(MESH_DIR, f"gelas_kopi_warung_{lod}.glb"))
    print(f"PROP [gelas_kopi_warung_{lod}]: cup={meta_s['triangles']}t nm={meta_s['nonManifoldEdges']} inv={meta_s['invertedIslands']} | glass={meta_g['triangles']}t | total={total_t}t")
    return [solid_obj, glass_obj]


# ---------------------------------------------------------------------------
# 2. Termos Air Panas 1990an (Red/Cream Steel Vacuum Thermos)
# ---------------------------------------------------------------------------
def build_termos_1990(export_files: bool = True, lod: str = "high"):
    reset_scene_clean()
    is_low = lod == "low"
    m_red = make_weathered_mat("WTP_TermosRed", "#B3392E", "#8F2A21", "#6A1D16", "#4A281A", 0.22, 0.42, 0.15, 14.0)
    m_cream = make_weathered_mat("WTP_TermosCream", "#D2C6AA", "#B3A68A", "#8F8268", "#5A4A36", 0.18, 0.48, 0.0, 15.0)
    m_dark = make_weathered_mat("WTP_TermosSeal", "#302C28", "#201D1A", "#12100E", "#3A281C", 0.10, 0.65, 0.0, 16.0)

    segs = 8 if is_low else 12
    bm = bmesh.new()
    # Bottom cream base skirt (Z=0..0.22)
    add_lathe_solid(bm, [(0.36, 0.0), (0.39, 0.22)], segs=segs, mat_index=1)
    # Main red metal cylinder body (Z=0.225..1.18)
    add_lathe_solid(bm, [(0.375, 0.225), (0.385, 0.70), (0.375, 1.18)], segs=segs, mat_index=0)
    # Cream shoulder collar (Z=1.185..1.42)
    add_lathe_solid(bm, [(0.382, 1.185), (0.28, 1.42)], segs=segs, mat_index=1)
    if not is_low:
        # Dark gasket ring (Z=1.425..1.48)
        add_lathe_solid(bm, [(0.285, 1.425), (0.285, 1.48)], segs=segs, mat_index=2)
    # Screw-on cream cup cap (Z=1.485..1.76)
    add_lathe_solid(bm, [(0.29, 1.44 if is_low else 1.485), (0.27, 1.76)], segs=segs, mat_index=1)
    # Side carry handle on +X (single swept watertight shell)
    if is_low:
        kl.add_beam(bm, (0.36, 0.0, 1.24), (0.54, 0.0, 0.56), 0.10, 0.09, mat_index=1)
    else:
        add_swept_handle(
            bm,
            [(0.36, 0.0, 1.28), (0.54, 0.0, 1.24), (0.54, 0.0, 0.56), (0.36, 0.0, 0.52)],
            half_w=0.05,
            half_h=0.045,
            mat_index=1,
        )

    obj = kl.finalize_mesh("termos_air_1990", bm, [m_red, m_cream, m_dark], island_margin=0.02)
    meta = kl.validate_piece(obj, max_tris=150 if is_low else 400, require_closed=True)
    apply_sharp_edges(obj, 36.0)
    tex_prefix = "termos_air_1990" if not is_low else "termos_air_1990_low"
    if export_files:
        bake_obj(obj, tex_prefix, tex_size=256 if is_low else 512, metallic_baked=0.08)
        export_glb([obj], os.path.join(MESH_DIR, f"termos_air_1990_{lod}.glb"))
    print(f"PROP [termos_air_1990_{lod}]: tris={meta['triangles']} nm={meta['nonManifoldEdges']} inv={meta['invertedIslands']} dims={meta['dimensionsStuds']}")
    return [obj]


# ---------------------------------------------------------------------------
# 3. Toples Krupuk / Gorengan 1990an (Clear Glass Jar + Red Lid + Snacks Inside)
# ---------------------------------------------------------------------------
def build_toples_krupuk(export_files: bool = True, lod: str = "high"):
    reset_scene_clean()
    is_low = lod == "low"
    m_lid = make_weathered_mat("WTP_ToplesLid", "#B5352C", "#912720", "#6B1A15", "#4D2618", 0.18, 0.45, 0.05, 16.0)
    m_snack = make_weathered_mat("WTP_Krupuk", "#D6AF66", "#B88C44", "#8E682B", "#6B4A1E", 0.35, 0.86, 0.0, 20.0)

    bm_body = bmesh.new()
    if is_low:
        add_lathe_solid(bm_body, [(0.34, 0.87), (0.32, 1.06)], segs=8, mat_index=0)
        kl.add_cyl(bm_body, 0.22, 0.22, (0.0, 0.0, 0.44), segs=6, mat_index=1)
    else:
        # Ribbed red screw lid capping cleanly over the top neck (Z=0.865..1.055)
        add_lathe_solid(bm_body, [(0.34, 0.865), (0.345, 1.015), (0.32, 1.055)], segs=12, mat_index=0)
        # Small raised handle knob on lid center
        add_lathe_solid(bm_body, [(0.11, 1.060), (0.13, 1.125), (0.09, 1.145)], segs=10, mat_index=0)
        # 4 chunky golden krupuk/biscuit discs stacked loosely inside the jar (strictly inside glass radius < 0.28)
        for i, (ox, oy, oz, rx, ry) in enumerate([
            (0.0, 0.0, 0.20, 0.12, 0.05),
            (-0.07, 0.06, 0.38, -0.25, 0.18),
            (0.07, -0.05, 0.55, 0.28, -0.22),
            (-0.03, -0.05, 0.72, 0.18, 0.25),
        ]):
            kl.add_cyl(bm_body, 0.20, 0.12, (ox, oy, oz), segs=8, rot_euler=(rx, ry, i * 0.7), mat_index=1)

    body_obj = kl.finalize_mesh("toples_krupuk_body", bm_body, [m_lid, m_snack], island_margin=0.02)
    meta_b = kl.validate_piece(body_obj, max_tris=90 if is_low else 260, require_closed=True)
    apply_sharp_edges(body_obj, 36.0)
    tex_prefix = "toples_krupuk_1990" if not is_low else "toples_krupuk_1990_low"
    if export_files:
        bake_obj(body_obj, tex_prefix, tex_size=256 if is_low else 512, metallic_baked=0.02)

    bm_glass = bmesh.new()
    if is_low:
        add_lathe_solid(bm_glass, [(0.34, 0.0), (0.36, 0.87)], segs=8, mat_index=0)
    else:
        add_hollow_lathe_vessel(
            bm_glass,
            outer_rz=[(0.33, 0.0), (0.37, 0.12), (0.37, 0.78), (0.31, 0.875)],
            inner_rz=[(0.29, 0.08), (0.33, 0.16), (0.33, 0.76), (0.28, 0.875)],
            segs=10,
            mat_index=0,
        )
    glass_obj = kl.finalize_mesh("toples_krupuk_glass", bm_glass, [make_clear_glass_mat("WTP_JarGlass", "#E0ECE8", 0.12)], island_margin=0.02)
    meta_g = kl.validate_piece(glass_obj, max_tris=60 if is_low else 170, require_closed=True)
    apply_sharp_edges(glass_obj, 36.0)
    total_t = meta_b["triangles"] + meta_g["triangles"]
    assert total_t <= (150 if is_low else 400), f"toples_krupuk {lod} exceeded budget: {total_t}"

    if export_files:
        export_glb([body_obj, glass_obj], os.path.join(MESH_DIR, f"toples_krupuk_1990_{lod}.glb"))
    print(f"PROP [toples_krupuk_1990_{lod}]: body={meta_b['triangles']}t nm={meta_b['nonManifoldEdges']} inv={meta_b['invertedIslands']} | glass={meta_g['triangles']}t | total={total_t}t")
    return [body_obj, glass_obj]


# ---------------------------------------------------------------------------
# 4. Drum Bensin 1990an (Weathered 200L Steel Drum with Chimes, Ribs & Bung)
# ---------------------------------------------------------------------------
def build_drum_bensin(export_files: bool = True, lod: str = "high"):
    reset_scene_clean()
    is_low = lod == "low"
    m_blue = make_weathered_mat("WTP_DrumBlue", "#3B6280", "#2B4A63", "#1D3447", "#61341D", 0.42, 0.64, 0.32, 9.0)
    m_rust = make_weathered_mat("WTP_DrumRust", "#633820", "#4A2815", "#321A0D", "#784426", 0.65, 0.82, 0.25, 14.0)

    bm = bmesh.new()
    if is_low:
        rings = [
            (1.43, 0.00), (1.39, 0.16),
            (1.45, 1.46), (1.39, 1.54),
            (1.45, 2.74), (1.39, 2.82),
            (1.43, 4.22),
        ]
        add_lathe_solid(bm, rings, segs=8, mat_index=0)
        add_lathe_solid(bm, [(0.20, 4.18), (0.20, 4.30)], segs=6, center_studs=(0.70, 0.20, 0.0), mat_index=1)
    else:
        # 200L drum body (4.22 studs tall, radius ~1.42 studs) with rolled chimes & pressed structural ribs (364t total)
        rings = [
            (1.42, 0.00), (1.46, 0.12), (1.39, 0.18),
            (1.39, 1.38), (1.47, 1.46), (1.39, 1.54),
            (1.39, 2.66), (1.47, 2.74), (1.39, 2.82),
            (1.39, 4.02), (1.46, 4.14), (1.36, 4.22), (1.31, 4.15),
        ]
        add_lathe_solid(bm, rings, segs=12, mat_index=0)
        # Two bung caps protruding cleanly from recessed drum head (Z=4.15)
        add_lathe_solid(bm, [(0.20, 4.11), (0.20, 4.27)], segs=8, center_studs=(0.70, 0.20, 0.0), mat_index=1)
        add_lathe_solid(bm, [(0.11, 4.11), (0.11, 4.25)], segs=8, center_studs=(-0.72, -0.25, 0.0), mat_index=1)

    obj = kl.finalize_mesh("drum_bensin_1990", bm, [m_blue, m_rust], island_margin=0.02)
    meta = kl.validate_piece(obj, max_tris=150 if is_low else 400, require_closed=True)
    apply_sharp_edges(obj, 36.0)
    tex_prefix = "drum_bensin_1990" if not is_low else "drum_bensin_1990_low"
    if export_files:
        bake_obj(obj, tex_prefix, tex_size=256 if is_low else 512, metallic_baked=0.28)
        export_glb([obj], os.path.join(MESH_DIR, f"drum_bensin_1990_{lod}.glb"))
    print(f"PROP [drum_bensin_1990_{lod}]: tris={meta['triangles']} nm={meta['nonManifoldEdges']} inv={meta['invertedIslands']} dims={meta['dimensionsStuds']}")
    return [obj]


def build_showcase_in_blender():
    """Build all 4 props (High <= 400t + Low <= 150t LODs) and assemble High LODs side-by-side for inspection."""
    reset_scene_clean()
    for lod in ("high", "low"):
        build_gelas_kopi(export_files=True, lod=lod)
        build_termos_1990(export_files=True, lod=lod)
        build_toples_krupuk(export_files=True, lod=lod)
        build_drum_bensin(export_files=True, lod=lod)

    # Reload exported HIGH GLBs side-by-side in one showcase scene for multi-angle look!
    reset_scene_clean()
    placements = [
        ("gelas_kopi_warung_high.glb", (-1.5 * STUD, 0.0, 0.0)),
        ("termos_air_1990_high.glb", (-0.2 * STUD, 0.0, 0.0)),
        ("toples_krupuk_1990_high.glb", (1.1 * STUD, 0.0, 0.0)),
        ("drum_bensin_1990_high.glb", (3.6 * STUD, 0.0, 0.0)),
    ]
    for fname, offset in placements:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(MESH_DIR, fname))
        for o in set(bpy.data.objects) - before:
            if o.parent is None:
                o.location += Vector(offset)
    return "Built, validated, baked & exported High + Low LODs for all 4 1990s props!"


if __name__ == "__main__":
    print(build_showcase_in_blender())
