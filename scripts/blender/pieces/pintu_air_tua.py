"""Desa Wening — 05. Pintu Air Tua (Old Mossy Concrete River Sluice Dam).

Reference: docs/concept/ref_3d_pendopo_gerbang_bendungan.jpg (right side)
Budget: <= 4,500 tris combined (Hero Landmark tier, docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)

5 Separate Editable MeshParts (for Roblox gameplay & level design!):
1. pintu_air_high     — Mossy concrete basin apron, culvert tunnel under walkable
                        catwalk bridge, overhanging coping slabs, & 3-step wings.
2. pintu_air_railings — Weathered rusted iron pipe guardrails (left-to-bridge
                        3-post back rail + front-left & front-right 2-post rails).
3. pintu_air_frame    — Fixed rusted steel gantry portal, vertical guide channels,
                        top double C-channel beam, bolts & center bearing collar.
4. pintu_air_gate     — Sliding rusted steel sluice leaf (default cracked open
                        1.4 studs at bottom; slides +5.8 studs up cleanly so R15
                        players can swim/walk through the 7.6W x 7.2H channel!).
5. pintu_air_wheel    — Top handwheel (6 radial spokes + collar) & ribbed threaded
                        lifting spindle (origin on vertical spindle axis for smooth
                        spin animation synced with gate lift!).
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

# ---------------------------------------------------------------------------
# Exact Reference Dimensions (Roblox studs; Open basin faces -Y, Left = -X)
# Sibling ratio vs Gerbang Wening (31.8W x 22.6H) matched cleanly!
# ---------------------------------------------------------------------------
HALF_W = 15.20             # 30.4 studs overall outer width
CH_HW = 4.20               # 8.4 studs sluice culvert width between concrete piers
BASIN_Y_FRONT = -14.20     # Front tip of stepped wing buttresses
BACK_Y = 12.20             # Back face of concrete dam structure
# Total depth = 26.4 studs, plus overhanging coping rims = ~27.0 studs

APRON_Z = 1.10             # Basin floor concrete apron thickness
DECK_Z = 10.60             # Top walkable catwalk deck surface height (Z=10.6)
COPING_T = 0.68            # Crisp overhanging concrete deck coping slab
CULVERT_H = 7.75           # Clear culvert tunnel opening height above apron (APRON_Z -> 8.85)

# Walkable bridge catwalk behind sluice gantry (between GANTRY_Y and BACK_Y)
GANTRY_Y = 2.60            # Iron gantry plane (behind stepped wings, front of bridge!)
BRIDGE_WALK_D = BACK_Y - (GANTRY_Y + 0.55)  # ~9.0 studs deep catwalk behind gantry!

# 3 symmetric descending wing steps forward of upper deck (on left & right wings)
STEP_DEFS = [
    # (y_front, y_back, top_z)
    (1.60,  BACK_Y, 10.60),   # Top platform (with coping overhang!)
    (-3.20, 1.65,   8.15),    # Step 1 down (-2.45)
    (-8.40, -3.15,  5.70),    # Step 2 down (-2.45)
    (-14.20, -8.35, 3.25),    # Step 3 front low pier block (-2.45)
]

# Iron Gantry & Wheel Heights (matching 22.2 total height vs Gerbang 22.6!)
GANTRY_TOP_Z = 16.90       # Top horizontal crossbeam center
WHEEL_Z = 18.05            # Horizontal handwheel center slightly snugger above bearing
SPINDLE_TOP_Z = 22.20      # Protruding tall threaded lifting screw!
GATE_H = 8.40
GATE_OPEN_BOT_Z = APRON_Z + 1.35  # Cracked open 1.35 studs at bottom like ref!


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


# ---------------------------------------------------------------------------
# Closed-Solid BMesh Helpers for Pipes, Bent Elbows & Wheel Torus
# ---------------------------------------------------------------------------
def add_pipe_cyl(bm, p1, p2, rad, segs=6, mat_index=0):
    """Exact point-to-point closed cylinder between p1 and p2 (in studs)."""
    v1 = Vector(p1) * STUD
    v2 = Vector(p2) * STUD
    diff = v2 - v1
    length = diff.length
    if length < 1e-5:
        return
    mid = (v1 + v2) * 0.5
    rot_m = diff.normalized().to_track_quat("Z", "Y").to_matrix()
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=rad * STUD,
        radius2=rad * STUD,
        depth=length,
    )
    for v in ret["verts"]:
        v.co = (rot_m @ v.co) + mid
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = mat_index


def add_bent_u_rail(bm, posts_xy, z_base, height, rad=0.145, radius_corner=0.45, mat_index=0):
    """Build a crisp weathered tubular steel railing with rounded top corner bends!"""
    z_top = z_base + height
    z_mid = z_base + height * 0.52

    # Vertical intermediate posts + corner legs up to bend start
    pts_top = []
    for idx, (px, py) in enumerate(posts_xy):
        is_end = (idx == 0 or idx == len(posts_xy) - 1)
        leg_top = (z_top - radius_corner) if is_end else z_top
        add_pipe_cyl(bm, (px, py, z_base), (px, py, leg_top), rad, segs=6, mat_index=mat_index)
        # Small circular base flange bolted onto concrete slab
        kl.add_cyl(bm, rad * 1.95, 0.14, (px, py, z_base + 0.07), segs=6, mat_index=mat_index)

    # Compute horizontal tangent direction for rounded corner elbows
    p_start = Vector((posts_xy[0][0], posts_xy[0][1], 0.0))
    p_end = Vector((posts_xy[-1][0], posts_xy[-1][1], 0.0))
    tangent = (p_end - p_start).normalized()

    # Rounded 2-segment corner bend at start
    s_leg = p_start + Vector((0, 0, z_top - radius_corner))
    s_mid = p_start + tangent * (radius_corner * 0.29) + Vector((0, 0, z_top - radius_corner * 0.29))
    s_top = p_start + tangent * radius_corner + Vector((0, 0, z_top))
    add_pipe_cyl(bm, tuple(s_leg), tuple(s_mid), rad, segs=6, mat_index=mat_index)
    add_pipe_cyl(bm, tuple(s_mid), tuple(s_top), rad, segs=6, mat_index=mat_index)

    # Rounded 2-segment corner bend at end
    e_leg = p_end + Vector((0, 0, z_top - radius_corner))
    e_mid = p_end - tangent * (radius_corner * 0.29) + Vector((0, 0, z_top - radius_corner * 0.29))
    e_top = p_end - tangent * radius_corner + Vector((0, 0, z_top))
    add_pipe_cyl(bm, tuple(e_top), tuple(e_mid), rad, segs=6, mat_index=mat_index)
    add_pipe_cyl(bm, tuple(e_mid), tuple(e_leg), rad, segs=6, mat_index=mat_index)

    # Continuous top horizontal rail + mid horizontal rail
    add_pipe_cyl(bm, tuple(s_top), tuple(e_top), rad, segs=6, mat_index=mat_index)
    add_pipe_cyl(bm, (p_start.x, p_start.y, z_mid), (p_end.x, p_end.y, z_mid), rad * 0.92, segs=6, mat_index=mat_index)


def add_torus_ring(bm, center_studs, major_rad, minor_rad, maj_segs=18, min_segs=6, mat_index=0):
    """Build a watertight horizontal torus wheel rim centered at center_studs."""
    cx, cy, cz = (v * STUD for v in center_studs)
    R = major_rad * STUD
    r = minor_rad * STUD
    rings = []
    for i in range(maj_segs):
        theta = (2.0 * math.pi * i) / maj_segs
        ct, st = math.cos(theta), math.sin(theta)
        ring = []
        for j in range(min_segs):
            phi = (2.0 * math.pi * j) / min_segs
            cp, sp = math.cos(phi), math.sin(phi)
            px = cx + (R + r * cp) * ct
            py = cy + (R + r * cp) * st
            pz = cz + r * sp
            ring.append(bm.verts.new((px, py, pz)))
        rings.append(ring)

    faces = []
    for i in range(maj_segs):
        ni = (i + 1) % maj_segs
        for j in range(min_segs):
            nj = (j + 1) % min_segs
            faces.append(bm.faces.new([rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]]))
    for f in faces:
        f.material_index = mat_index


# ---------------------------------------------------------------------------
# Procedural Reference-Sampled Materials (sRGB -> Linear!)
# ---------------------------------------------------------------------------
def _wire_ao_tint(nt, color_socket, ao_dist_m=0.45, ao_strength=0.45):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = True
    ao.inputs["Distance"].default_value = ao_dist_m

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [
        (0.0, (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength, 1.0)),
        (0.84, (1.0, 1.0, 1.0, 1.0)),
    ])
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(color_socket, mix.inputs[6])
    nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    return mix.outputs[2]


def make_mossy_dam_concrete_mat(name: str):
    """Heavy weathered mossy concrete matching ref_3d_pendopo_gerbang_bendungan.jpg dam.

    Organic multi-scale olive moss across side walls, ground seams, inner corner
    puddles, and horizontal step tops — while preserving weathered grey coping!
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])

    # Concrete grain + macro stain tonal variation
    n_base = nt.nodes.new("ShaderNodeTexNoise")
    n_base.inputs["Scale"].default_value = 1.4
    n_base.inputs["Detail"].default_value = 8.0
    n_base.inputs["Roughness"].default_value = 0.74
    nt.links.new(tc.outputs["Object"], n_base.inputs["Vector"])

    n_grit = nt.nodes.new("ShaderNodeTexNoise")
    n_grit.inputs["Scale"].default_value = 18.0
    n_grit.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_grit.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.22, kl.hex_to_linear("#68675F")),
        (0.54, kl.hex_to_linear("#8D8A81")),
        (0.84, kl.hex_to_linear("#ABA79C")),
    ])
    nt.links.new(n_base.outputs["Fac"], rc.inputs["Fac"])

    # Vertical rainwater streaks + bold patchy moss clumps matching ref!
    mp_st = nt.nodes.new("ShaderNodeMapping")
    mp_st.inputs["Scale"].default_value = (1.8, 1.8, 0.42)
    nt.links.new(tc.outputs["Object"], mp_st.inputs["Vector"])

    n_streak = nt.nodes.new("ShaderNodeTexNoise")
    n_streak.inputs["Scale"].default_value = 2.0
    n_streak.inputs["Detail"].default_value = 10.0
    n_streak.inputs["Roughness"].default_value = 0.82
    n_streak.inputs["Distortion"].default_value = 0.45
    nt.links.new(mp_st.outputs["Vector"], n_streak.inputs["Vector"])

    # Height factor (1 at damp base, 0.56 mid-walls, 0.25 cleaner coping top)
    z_mr = nt.nodes.new("ShaderNodeMapRange")
    z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = 0.0
    z_mr.inputs["From Max"].default_value = DECK_Z * STUD * 1.02
    z_mr.inputs["To Min"].default_value = 1.05
    z_mr.inputs["To Max"].default_value = 0.28
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

    # Vertical walls hold slightly richer moss clumps; coping edges stay mostly clean grey
    is_vert = nt.nodes.new("ShaderNodeMapRange")
    is_vert.clamp = True
    is_vert.inputs["From Min"].default_value = 0.4
    is_vert.inputs["From Max"].default_value = 0.8
    is_vert.inputs["To Min"].default_value = 0.98
    is_vert.inputs["To Max"].default_value = 0.56
    nt.links.new(sep_n.outputs["Z"], is_vert.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    nt.links.new(z_mr.outputs["Result"], m1.inputs[0])
    nt.links.new(is_vert.outputs["Result"], m1.inputs[1])

    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(n_streak.outputs["Fac"], m2.inputs[1])

    # Tighter patchy moss contrast (bold clumps vs clean concrete pockets!)
    rm_mask = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_mask.color_ramp, [
        (0.22, (0.0, 0.0, 0.0, 1.0)),
        (0.37, (0.76, 0.76, 0.76, 1.0)),
        (0.54, (0.96, 0.96, 0.96, 1.0)),
    ])
    nt.links.new(m2.outputs["Value"], rm_mask.inputs["Fac"])

    rm_col = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_col.color_ramp, [
        (0.24, kl.hex_to_linear("#3B4225")),
        (0.52, kl.hex_to_linear("#555E38")),
        (0.82, kl.hex_to_linear("#737B4A")),
    ])
    nt.links.new(n_streak.outputs["Fac"], rm_col.inputs["Fac"])

    mix_m = nt.nodes.new("ShaderNodeMix")
    mix_m.data_type = "RGBA"
    nt.links.new(rm_mask.outputs["Color"], mix_m.inputs["Factor"])
    nt.links.new(rc.outputs["Color"], mix_m.inputs[6])
    nt.links.new(rm_col.outputs["Color"], mix_m.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.52
    bump.inputs["Distance"].default_value = 0.025
    nt.links.new(n_grit.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.88
    mr.inputs["To Max"].default_value = 0.96
    nt.links.new(n_base.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    ao_col = _wire_ao_tint(nt, mix_m.outputs[2], ao_dist_m=0.58, ao_strength=0.46)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    return mat


def make_rusted_iron_mat(name: str, heavy_bottom_rust: bool = False):
    """Aged structural steel + bold orange-brown rust patches (matte PBR for Roblox!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0  # Keep diffuse PBR clean in Roblox Future lighting
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    n_rust = nt.nodes.new("ShaderNodeTexNoise")
    n_rust.inputs["Scale"].default_value = 3.2
    n_rust.inputs["Detail"].default_value = 8.0
    n_rust.inputs["Roughness"].default_value = 0.78
    n_rust.inputs["Distortion"].default_value = 0.35
    nt.links.new(tc.outputs["Object"], n_rust.inputs["Vector"])

    fac_sock = n_rust.outputs["Fac"]

    if heavy_bottom_rust:
        # Top half of gate plate stays weathered charcoal steel; bottom waterline is rich rust!
        z_rust = nt.nodes.new("ShaderNodeMapRange")
        z_rust.clamp = True
        z_rust.inputs["From Min"].default_value = 0.35
        z_rust.inputs["From Max"].default_value = 1.95
        z_rust.inputs["To Min"].default_value = 0.20
        z_rust.inputs["To Max"].default_value = 0.85
        nt.links.new(sep.outputs["Z"], z_rust.inputs["Value"])

        m_fin = nt.nodes.new("ShaderNodeMath"); m_fin.operation = "MULTIPLY"
        nt.links.new(z_rust.outputs["Result"], m_fin.inputs[0])
        nt.links.new(n_rust.outputs["Fac"], m_fin.inputs[1])
        fac_sock = m_fin.outputs["Value"]

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    if heavy_bottom_rust:
        set_ramp_stops(ramp.color_ramp, [
            (0.16, kl.hex_to_linear("#63311A")),  # deep wet iron oxide rust at waterline
            (0.26, kl.hex_to_linear("#8C4826")),  # bold sienna rust patch
            (0.38, kl.hex_to_linear("#61493C")),  # rust-stained iron
            (0.50, kl.hex_to_linear("#4B4743")),  # weathered dark charcoal-grey gate steel!
        ])
    else:
        # Gantry frame, stiffener ribs, wheel & railings = dark weathered charcoal iron + subtle rust
        set_ramp_stops(ramp.color_ramp, [
            (0.28, kl.hex_to_linear("#6E4027")),  # subtle aged rust accents
            (0.42, kl.hex_to_linear("#55443A")),  # warm bronze-brown iron
            (0.56, kl.hex_to_linear("#433C38")),  # dark weathered structural steel
            (0.76, kl.hex_to_linear("#353230")),  # dark gunmetal iron!
        ])
    nt.links.new(fac_sock, ramp.inputs["Fac"])

    n_pit = nt.nodes.new("ShaderNodeTexNoise")
    n_pit.inputs["Scale"].default_value = 24.0
    n_pit.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_pit.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.42
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n_pit.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.78
    mr.inputs["To Max"].default_value = 0.94
    nt.links.new(n_rust.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    ao_col = _wire_ao_tint(nt, ramp.outputs["Color"], ao_dist_m=0.22, ao_strength=0.40)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    return mat


# ---------------------------------------------------------------------------
# Cycles Bake Helper for Standalone Sub-Parts
# ---------------------------------------------------------------------------
def bake_objects_to_pbr(objs, tex_prefix, tex_size=1024):
    col_path = os.path.join(TEX_DIR, f"{tex_prefix}_color.png")
    rgh_path = os.path.join(TEX_DIR, f"{tex_prefix}_roughness.png")
    nrm_path = os.path.join(TEX_DIR, f"{tex_prefix}_normal.png")

    def new_img(nm, cs):
        old = bpy.data.images.get(nm)
        if old:
            bpy.data.images.remove(old)
        im = bpy.data.images.new(nm, width=tex_size, height=tex_size, alpha=False)
        im.colorspace_settings.name = cs
        return im

    img_col = new_img(f"{tex_prefix}_C", "sRGB")
    img_rgh = new_img(f"{tex_prefix}_R", "Non-Color")
    img_nrm = new_img(f"{tex_prefix}_N", "Non-Color")

    # Hide non-target meshes so AO stays clean & modular
    hidden = []
    target_set = set(objs)
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in target_set:
            hidden.append((o, o.hide_render))
            o.hide_render = True

    scene = bpy.context.scene
    prev_engine = scene.render.engine
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 4
    scene.render.bake.use_clear = True

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

    def attach_target(img):
        created, seen = [], set()
        for o in objs:
            for mat in o.data.materials:
                if mat in seen:
                    continue
                seen.add(mat)
                nt = mat.node_tree
                tn = nt.nodes.new("ShaderNodeTexImage")
                tn.image = img
                for n in nt.nodes:
                    n.select = False
                tn.select = True
                nt.nodes.active = tn
                created.append((nt, tn))
        return created

    def remove_nodes(created):
        for nt, tn in created:
            nt.nodes.remove(tn)

    ns = attach_target(img_col)
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE")
    img_col.filepath_raw = col_path; img_col.file_format = "PNG"; img_col.save()
    remove_nodes(ns)

    ns = attach_target(img_rgh)
    bpy.ops.object.bake(type="ROUGHNESS")
    img_rgh.filepath_raw = rgh_path; img_rgh.file_format = "PNG"; img_rgh.save()
    remove_nodes(ns)

    ns = attach_target(img_nrm)
    scene.render.bake.normal_space = "TANGENT"
    bpy.ops.object.bake(type="NORMAL")
    img_nrm.filepath_raw = nrm_path; img_nrm.file_format = "PNG"; img_nrm.save()
    remove_nodes(ns)

    for o, prev_h in hidden:
        o.hide_render = prev_h
    scene.render.engine = prev_engine

    # Bind single clean baked PBR material
    bmat = bpy.data.materials.new(f"{tex_prefix}_BakedPBR")
    bmat.use_nodes = True
    nt = bmat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    ic = bpy.data.images.load(col_path, check_existing=False); ic.colorspace_settings.name = "sRGB"
    tc_n = nt.nodes.new("ShaderNodeTexImage"); tc_n.image = ic
    nt.links.new(tc_n.outputs["Color"], bsdf.inputs["Base Color"])

    ir = bpy.data.images.load(rgh_path, check_existing=False); ir.colorspace_settings.name = "Non-Color"
    tr_n = nt.nodes.new("ShaderNodeTexImage"); tr_n.image = ir
    nt.links.new(tr_n.outputs["Color"], bsdf.inputs["Roughness"])

    inrm = bpy.data.images.load(nrm_path, check_existing=False); inrm.colorspace_settings.name = "Non-Color"
    tn_n = nt.nodes.new("ShaderNodeTexImage"); tn_n.image = inrm
    nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.90
    nt.links.new(tn_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(bmat)

    return {"color": col_path, "roughness": rgh_path, "normal": nrm_path}


# ---------------------------------------------------------------------------
# Geometry Assembly
# ---------------------------------------------------------------------------
def build_pintu_air_tua():
    for obj in list(bpy.data.objects):
        if obj.type == "MESH":
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("PA_") or mat.name.startswith("pintu_air"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    mat_conc = make_mossy_dam_concrete_mat("PA_MossyConcrete")
    mat_iron_frame = make_rusted_iron_mat("PA_IronFrame", heavy_bottom_rust=False)
    mat_iron_gate = make_rusted_iron_mat("PA_IronGate", heavy_bottom_rust=True)

    # =======================================================================
    # PART 1: pintu_air_high — Stepped Mossy Concrete Wing Walls, Apron & Bridge
    # =======================================================================
    bm_c = bmesh.new()

    # 1a. Full bottom concrete spillway basin apron slab
    apron_d = BACK_Y - BASIN_Y_FRONT
    apron_cy = (BASIN_Y_FRONT + BACK_Y) * 0.5
    kl.add_box(bm_c, (HALF_W * 2.0, apron_d, APRON_Z), (0.0, apron_cy, APRON_Z * 0.5), mat_index=0)

    # 1b. Stepped Left & Right concrete wing buttresses (exact 3-step descent!)
    wing_w = HALF_W - CH_HW  # 11.0 studs wide each wing
    wing_cx = CH_HW + wing_w * 0.5
    for sx in (-wing_cx, wing_cx):
        for idx, (y0, y1, tz) in enumerate(STEP_DEFS):
            body_top = (DECK_Z - COPING_T) if idx == 0 else tz
            bh = body_top - APRON_Z
            kl.add_box(bm_c, (wing_w, y1 - y0, bh),
                       (sx, (y0 + y1) * 0.5, APRON_Z + bh * 0.5), mat_index=0)

    # 1c. Center culvert bridge deck spanning smoothly across sluice channel!
    # Leaves open water tunnel underneath (APRON_Z -> APRON_Z + CULVERT_H = 8.55)
    bridge_bot_z = APRON_Z + CULVERT_H  # 8.55
    bridge_y0 = GANTRY_Y - 0.15
    bridge_body_h = (DECK_Z - COPING_T) - bridge_bot_z
    kl.add_box(bm_c, (CH_HW * 2.0 + 0.4, BACK_Y - bridge_y0, bridge_body_h),
               (0.0, (bridge_y0 + BACK_Y) * 0.5, bridge_bot_z + bridge_body_h * 0.5), mat_index=0)

    # 1d. Crisp overhanging concrete top deck coping slab (exact ref silhouette!)
    top_y0 = STEP_DEFS[0][0] - 0.28
    top_y1 = BACK_Y + 0.26
    for sx in (-1, 1):
        cx = sx * (CH_HW + wing_w * 0.5 + 0.14)
        kl.add_box(bm_c, (wing_w + 0.28, top_y1 - top_y0, COPING_T),
                   (cx, (top_y0 + top_y1) * 0.5, DECK_Z - COPING_T * 0.5), mat_index=0)
    kl.add_box(bm_c, (CH_HW * 2.0 + 0.2, BACK_Y + 0.26 - (GANTRY_Y - 0.14), COPING_T),
               (0.0, (GANTRY_Y - 0.14 + BACK_Y + 0.26) * 0.5, DECK_Z - COPING_T * 0.5), mat_index=0)

    # 1e. Subtle sluice sill strip on floor directly beneath iron gate track
    kl.add_box(bm_c, (CH_HW * 2.0, 1.35, 0.22), (0.0, GANTRY_Y, APRON_Z + 0.11), mat_index=0)

    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    m_conc = bpy.data.meshes.new("pintu_air_high")
    bm_c.to_mesh(m_conc); bm_c.free()
    conc_obj = bpy.data.objects.new("pintu_air_high", m_conc)
    bpy.context.collection.objects.link(conc_obj)
    conc_obj.data.materials.append(mat_conc)
    kl.select_only(conc_obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(45.0), island_margin=0.008)
    bpy.ops.object.mode_set(mode="OBJECT")

    # =======================================================================
    # PART 2: pintu_air_railings — Weathered Iron Safety Guardrails
    # Exact ref layout:
    # - Long 3-post back guardrail along +Y_BACK (left corner -> behind right gantry!)
    # - Short 2-post front-left guardrail (above left wing Step 1 drop-off)
    # - Short 2-post front-right guardrail (above right wing Step 1 drop-off)
    # Left & Right outer ends remain open so players can walk straight onto bridge!
    # =======================================================================
    bm_r = bmesh.new()
    rail_h = 3.55
    rail_y_back = BACK_Y - 0.55
    rail_y_front = STEP_DEFS[0][0] + 0.55

    # Long continuous back guardrail (3 posts: far-left corner, mid-left wing, behind right gantry)
    add_bent_u_rail(
        bm_r,
        posts_xy=[
            (-HALF_W + 0.70, rail_y_back),
            (-CH_HW - 3.60,  rail_y_back),
            (+CH_HW + 0.35,  rail_y_back),
        ],
        z_base=DECK_Z, height=rail_h, rad=0.145, radius_corner=0.45, mat_index=0,
    )
    # Short 2-post guardrail guarding front edge of left upper deck
    add_bent_u_rail(
        bm_r,
        posts_xy=[
            (-HALF_W + 2.20, rail_y_front),
            (-CH_HW - 0.55,  rail_y_front),
        ],
        z_base=DECK_Z, height=rail_h, rad=0.145, radius_corner=0.42, mat_index=0,
    )
    # Short 2-post guardrail guarding front edge of right upper deck
    add_bent_u_rail(
        bm_r,
        posts_xy=[
            (+CH_HW + 0.55,  rail_y_front),
            (+HALF_W - 1.60, rail_y_front),
        ],
        z_base=DECK_Z, height=rail_h, rad=0.145, radius_corner=0.42, mat_index=0,
    )
    rail_obj = kl.finalize_mesh("pintu_air_railings", bm_r, [mat_iron_frame], island_margin=0.012)

    # =======================================================================
    # PART 3: pintu_air_frame — Fixed Rusted Steel Gantry Portal & Guide Channels
    # =======================================================================
    bm_f = bmesh.new()
    col_x = CH_HW - 0.38     # H-columns tucked flush against inner concrete pier walls
    col_h = GANTRY_TOP_Z - APRON_Z + 0.45
    col_cz = APRON_Z + col_h * 0.5

    for sx in (-1, 1):
        cx = sx * col_x
        # Vertical H-beam / U-channel upright (outer web + front/back flanges)
        kl.add_box(bm_f, (0.28, 1.35, col_h), (cx + sx * 0.20, GANTRY_Y, col_cz), mat_index=0)
        kl.add_box(bm_f, (0.58, 0.24, col_h), (cx, GANTRY_Y - 0.55, col_cz), mat_index=0)
        kl.add_box(bm_f, (0.58, 0.24, col_h), (cx, GANTRY_Y + 0.55, col_cz), mat_index=0)
        # Heavy steel anchor gussets bolting uprights to upper concrete piers!
        kl.add_box(bm_f, (0.45, 1.65, 0.65), (cx + sx * 0.25, GANTRY_Y, DECK_Z + 0.30), mat_index=0)

    # Top heavy steel double C-channel crossbeam (matches ref grooved top beam!)
    span_w = col_x * 2.0 + 1.05
    kl.add_box(bm_f, (span_w, 0.26, 0.92), (0.0, GANTRY_Y - 0.50, GANTRY_TOP_Z), mat_index=0)
    kl.add_box(bm_f, (span_w, 0.26, 0.92), (0.0, GANTRY_Y + 0.50, GANTRY_TOP_Z), mat_index=0)
    kl.add_box(bm_f, (span_w, 1.24, 0.26), (0.0, GANTRY_Y, GANTRY_TOP_Z - 0.35), mat_index=0)
    # Corner plate gussets & rivets along top beam
    for sx in (-col_x, col_x):
        kl.add_box(bm_f, (0.85, 1.48, 0.32), (sx, GANTRY_Y, GANTRY_TOP_Z + 0.44), mat_index=0)
    # Center cast-iron spindle collar / bearing box sitting atop crossbeam
    kl.add_box(bm_f, (1.45, 1.50, 0.42), (0.0, GANTRY_Y, GANTRY_TOP_Z + 0.42), mat_index=0)
    kl.add_cyl(bm_f, 0.52, 0.60, (0.0, GANTRY_Y, GANTRY_TOP_Z + 0.78), segs=10, mat_index=0)

    frame_obj = kl.finalize_mesh("pintu_air_frame", bm_f, [mat_iron_frame], island_margin=0.012)

    # =======================================================================
    # PART 4: pintu_air_gate — Sliding Rusted Steel Sluice Gate Leaf
    # Uses 2 materials:
    #   [0] mat_iron_gate  (rusty waterline plate panels!)
    #   [1] mat_iron_frame (darker charcoal structural steel frame & cross ribs!)
    # =======================================================================
    bm_g = bmesh.new()
    gate_w = (col_x - 0.12) * 2.0
    # Core heavy riveted iron leaf plate (rustier bottom waterline zone!)
    kl.add_box(bm_g, (gate_w, 0.22, GATE_H), (0.0, 0.0, GATE_H * 0.5), mat_index=0)
    # Left & right vertical slide shoes (dark frame steel!)
    for sx in (-gate_w * 0.5 + 0.16, gate_w * 0.5 - 0.16):
        kl.add_box(bm_g, (0.32, 0.44, GATE_H), (sx, 0.0, GATE_H * 0.5), mat_index=1)
    # Top, bottom, middle-lower & upper horizontal stiffener ribs (dark frame steel!)
    for hz in (0.18, 2.75, 5.45, GATE_H - 0.18):
        kl.add_box(bm_g, (gate_w, 0.46, 0.34), (0.0, -0.05, hz), mat_index=1)
    # Central vertical stiffening rib
    kl.add_box(bm_g, (0.36, 0.48, GATE_H), (0.0, -0.05, GATE_H * 0.5), mat_index=1)
    # Prominent lifting trunnion / threaded nut block at top center of gate
    kl.add_box(bm_g, (0.82, 0.74, 0.92), (0.0, -0.06, GATE_H + 0.32), mat_index=1)
    # Connecting vertical steel spindle shaft attached directly up from trunnion through gantry!
    lower_shaft_h = (GANTRY_TOP_Z - 0.10) - (GATE_OPEN_BOT_Z + GATE_H)
    kl.add_cyl(bm_g, 0.20, lower_shaft_h + 1.0, (0.0, 0.0, GATE_H + lower_shaft_h * 0.5 + 0.2), segs=8, mat_index=1)

    gate_obj = kl.finalize_mesh("pintu_air_gate", bm_g, [mat_iron_gate, mat_iron_frame], island_margin=0.012)
    gate_obj.location = (0.0, GANTRY_Y * STUD, GATE_OPEN_BOT_Z * STUD)

    # =======================================================================
    # PART 5: pintu_air_wheel — Rotating Cast-Iron Handwheel + Threaded Screw Stem
    # =======================================================================
    bm_w = bmesh.new()
    wheel_r = 2.05
    add_torus_ring(bm_w, (0.0, 0.0, 0.0), major_rad=wheel_r, minor_rad=0.18,
                   maj_segs=18, min_segs=6, mat_index=0)
    kl.add_cyl(bm_w, 0.54, 0.48, (0.0, 0.0, 0.0), segs=10, mat_index=0)
    for i in range(6):
        ang = (2.0 * math.pi * i) / 6.0
        p1 = (0.42 * math.cos(ang), 0.42 * math.sin(ang), 0.0)
        p2 = ((wheel_r - 0.10) * math.cos(ang), (wheel_r - 0.10) * math.sin(ang), 0.0)
        add_pipe_cyl(bm_w, p1, p2, 0.135, segs=6, mat_index=0)

    # Sleek threaded lifting screw stem projecting prominently above wheel
    stem_bot = -0.80
    stem_top = SPINDLE_TOP_Z - WHEEL_Z
    kl.add_cyl(bm_w, 0.19, stem_top - stem_bot, (0.0, 0.0, (stem_bot + stem_top) * 0.5), segs=8, mat_index=0)
    z_thr = 0.38
    while z_thr < stem_top - 0.14:
        kl.add_cyl(bm_w, 0.25, 0.09, (0.0, 0.0, z_thr), segs=8, mat_index=0)
        z_thr += 0.26
    # Sleek chamfered tip (not oversized blob!)
    kl.add_cyl(bm_w, 0.21, 0.16, (0.0, 0.0, stem_top + 0.04), segs=8, mat_index=0)

    wheel_obj = kl.finalize_mesh("pintu_air_wheel", bm_w, [mat_iron_frame], island_margin=0.015)
    wheel_obj.location = (0.0, GANTRY_Y * STUD, WHEEL_Z * STUD)

    # -----------------------------------------------------------------------
    # Geometry Validation & Roblox R15 Gameplay Clearance Verification
    # -----------------------------------------------------------------------
    sub_objs = [rail_obj, frame_obj, gate_obj, wheel_obj]
    all_objs = [conc_obj] + sub_objs
    total_tris = 0
    for o in all_objs:
        bc = bmesh.new()
        bc.from_mesh(o.data)
        t = sum(len(f.verts) - 2 for f in bc.faces)
        nm = len([e for e in bc.edges if not e.is_manifold])
        isl, inv = kl._count_inverted_islands(bc)
        has_uv = len(o.data.uv_layers) > 0
        bc.free()
        assert nm == 0 and inv == 0 and has_uv, f"[{o.name}] nm={nm} inv={inv} uv={has_uv}"
        total_tris += t
        print(f"VALIDATION PART {o.name:18s}: tris={t:4d}, islands={isl:3d}, inv={inv}, nm={nm}")

    meta_main = kl.validate_piece(conc_obj, max_tris=4500, require_closed=True)
    assert total_tris <= 4500, f"Combined tris {total_tris} > 4500!"
    print(f"TOTAL COMBINED TRIS: {total_tris} / 4500 budget (5 separate editable MeshParts!)")
    print(
        f"GAME LOGIC & ACCESS: bridgeWalkD={BACK_Y - GANTRY_Y - 0.6:.1f} studs | "
        f"sluiceChannelW={(col_x - 0.2)*2:.1f} studs | culvertH={CULVERT_H:.2f} studs | "
        f"wingStepRise={2.45:.2f} studs | dimsStuds={meta_main['dimensionsStuds']}"
    )

    # -----------------------------------------------------------------------
    # Multi-Object Smart UV Unwrap & Bake TWO Clean PBR Atlases:
    # 1) pintu_air_concrete (1024x1024 for mossy stepped concrete)
    # 2) pintu_air_iron     (1024x1024 shared cleanly by rails, frame, gate, wheel!)
    # -----------------------------------------------------------------------
    kl.ensure_dir(TEX_DIR)
    tex_conc = bake_objects_to_pbr([conc_obj], "pintu_air_concrete", tex_size=1024)

    # Pack all 4 iron MeshParts cleanly non-overlapping onto one 1024x1024 rusted iron atlas!
    bpy.ops.object.select_all(action="DESELECT")
    for io in sub_objs:
        io.select_set(True)
    bpy.context.view_layer.objects.active = frame_obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(48.0), island_margin=0.008)
    bpy.ops.object.mode_set(mode="OBJECT")
    tex_iron = bake_objects_to_pbr(sub_objs, "pintu_air_iron", tex_size=1024)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"
                    sp.shading.show_backface_culling = True

    # -----------------------------------------------------------------------
    # Export Combined 5-Part GLB (preserving sliding gate & spinning wheel origins!)
    # -----------------------------------------------------------------------
    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "pintu_air_tua_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = conc_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
    )

    kl.write_meta(
        {
            "asset": "pintu_air_tua",
            "version": 1,
            "reference": "docs/concept/ref_3d_pendopo_gerbang_bendungan.jpg",
            "totalTriangles": total_tris,
            "budgetMaxTris": 4500,
            "dimensionsStuds": meta_main["dimensionsStuds"],
            "separateParts": [o.name for o in all_objs],
            "glb": glb_path,
            "concreteTextures": tex_conc,
            "ironTextures": tex_iron,
        },
        os.path.join(MESH_DIR, "pintu_air_tua_high.meta.json"),
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_pintu_air_tua()
