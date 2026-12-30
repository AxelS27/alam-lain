"""Desa Jagad Liya (1996) — Jembatan Beton 1978 + Integrated Spiked Iron Gate (L05).

Exact Roblox Studio Alignment:
- Center in Studio: (1969.58, 3.02, -24.0)  [Blender (0, 0, 0) = Studio road topY 3.02]
- Span along X: [-51.0, +51.0] = 102.0 studs (WestJoint X=1918.58 .. EastJoint X=2020.58)
- Outer width along Y: [-12.0, +12.0] = 24.0 studs (clear roadway ~20.0 studs)
- Coordinate map (glTF export_yup=True): Blender +X -> +X, +Z -> +Y, +Y -> -Z (North)

6 Separate Watertight Closed-Solid Mesh Objects:
1. jembatan_beton_deck      — Road slab, curbs, side box girders, haunches, 3 river piers
2. jembatan_beton_parapets  — Mossy concrete lower parapets, pilasters, sloped copings,
                               2 monumental West Gapura gate pillars, flared wing walls, East end piers
3. jembatan_beton_ironwork  — Tall spiked wrought-iron parapet railings, West wing fences,
                               overhead riveted portal crossbeam + header plaque, 2 gooseneck lamps
4. jembatan_gate_leaf_N     — Origin on North hinge axis (-49.5, +9.65, 0) for Act 2B swing
5. jembatan_gate_leaf_S     — Origin on South hinge axis (-49.5, -9.65, 0) for Act 2B swing
6. jembatan_gate_chain      — Origin at center seam (-49.5, 0, 4.4); 3D linked chains + heavy padlock

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/jembatan_beton_1978.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews")

HALF_L = 51.0       # 102 studs total span
HALF_W = 12.0       # 24 studs outer width
PORTAL_X = -49.5    # West monumental gate X
EAST_PIER_X = 49.5  # East end piers X
PARAPET_Y = 11.35   # Centerline of parapet walls


# ---------------------------------------------------------------------------
# Shader Helpers (sRGB -> Linear, strictly matte PBR, NO text/blood!)
# ---------------------------------------------------------------------------
def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.45, ao_strength=0.45):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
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


def make_mossy_concrete_mat(name: str, is_road: bool = False):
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

    n_base = nt.nodes.new("ShaderNodeTexNoise")
    n_base.inputs["Scale"].default_value = 1.1 if is_road else 1.5
    n_base.inputs["Detail"].default_value = 8.0
    n_base.inputs["Roughness"].default_value = 0.76
    nt.links.new(tc.outputs["Object"], n_base.inputs["Vector"])

    n_grit = nt.nodes.new("ShaderNodeTexNoise")
    n_grit.inputs["Scale"].default_value = 16.0
    n_grit.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_grit.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    if is_road:
        set_ramp_stops(rc.color_ramp, [
            (0.20, kl.hex_to_linear("#3C3D3A")),
            (0.55, kl.hex_to_linear("#50514C")),
            (0.86, kl.hex_to_linear("#686861")),
        ])
    else:
        set_ramp_stops(rc.color_ramp, [
            (0.20, kl.hex_to_linear("#585A52")),
            (0.52, kl.hex_to_linear("#76776E")),
            (0.84, kl.hex_to_linear("#908E84")),
        ])
    nt.links.new(n_base.outputs["Fac"], rc.inputs["Fac"])

    # Rainwater seepage streaks + olive moss clinging to lower walls, piers, and damp edges
    mp_st = nt.nodes.new("ShaderNodeMapping")
    mp_st.inputs["Scale"].default_value = (1.6, 1.6, 0.36)
    nt.links.new(tc.outputs["Object"], mp_st.inputs["Vector"])

    n_streak = nt.nodes.new("ShaderNodeTexNoise")
    n_streak.inputs["Scale"].default_value = 2.0
    n_streak.inputs["Detail"].default_value = 9.0
    n_streak.inputs["Roughness"].default_value = 0.80
    n_streak.inputs["Distortion"].default_value = 0.42
    nt.links.new(mp_st.outputs["Vector"], n_streak.inputs["Vector"])

    z_mr = nt.nodes.new("ShaderNodeMapRange")
    z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = -5.0 * STUD
    z_mr.inputs["From Max"].default_value = (1.2 if is_road else 10.5) * STUD
    z_mr.inputs["To Min"].default_value = 0.92 if is_road else 1.05
    z_mr.inputs["To Max"].default_value = 0.16 if is_road else 0.32
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

    is_vert = nt.nodes.new("ShaderNodeMapRange")
    is_vert.clamp = True
    is_vert.inputs["From Min"].default_value = 0.45
    is_vert.inputs["From Max"].default_value = 0.85
    is_vert.inputs["To Min"].default_value = 0.95
    is_vert.inputs["To Max"].default_value = 0.45 if is_road else 0.62
    nt.links.new(sep_n.outputs["Z"], is_vert.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(z_mr.outputs["Result"], m1.inputs[0])
    nt.links.new(is_vert.outputs["Result"], m1.inputs[1])

    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(n_streak.outputs["Fac"], m2.inputs[1])

    rm_mask = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_mask.color_ramp, [
        (0.24, (0.0, 0.0, 0.0, 1.0)),
        (0.40, (0.72, 0.72, 0.72, 1.0)),
        (0.58, (0.94, 0.94, 0.94, 1.0)),
    ])
    nt.links.new(m2.outputs["Value"], rm_mask.inputs["Fac"])

    rm_col = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_col.color_ramp, [
        (0.22, kl.hex_to_linear("#2F381E")),
        (0.52, kl.hex_to_linear("#46502C")),
        (0.84, kl.hex_to_linear("#5E683B")),
    ])
    nt.links.new(n_streak.outputs["Fac"], rm_col.inputs["Fac"])

    mix_m = nt.nodes.new("ShaderNodeMix")
    mix_m.data_type = "RGBA"
    nt.links.new(rm_mask.outputs["Color"], mix_m.inputs["Factor"])
    nt.links.new(rc.outputs["Color"], mix_m.inputs[6])
    nt.links.new(rm_col.outputs["Color"], mix_m.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.50
    bump.inputs["Distance"].default_value = 0.025
    nt.links.new(n_grit.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.88
    mr.inputs["To Max"].default_value = 0.96
    nt.links.new(n_base.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    ao_col = _wire_ao_tint(nt, mix_m.outputs[2], ao_dist_m=0.60, ao_strength=0.46)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    return mat


def make_wrought_iron_mat(name: str, rust_bias: float = 0.50):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n_rust = nt.nodes.new("ShaderNodeTexNoise")
    n_rust.inputs["Scale"].default_value = 3.8
    n_rust.inputs["Detail"].default_value = 8.0
    n_rust.inputs["Roughness"].default_value = 0.78
    n_rust.inputs["Distortion"].default_value = 0.35
    nt.links.new(tc.outputs["Object"], n_rust.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [
        (0.22, kl.hex_to_linear("#5B301B")),  # deep iron-oxide rust
        (0.36 + (rust_bias - 0.5) * 0.2, kl.hex_to_linear("#764123")),  # sienna rust band
        (0.50, kl.hex_to_linear("#3F3A36")),  # weathered dark iron
        (0.74, kl.hex_to_linear("#2C2927")),  # soot charcoal wrought iron
    ])
    nt.links.new(n_rust.outputs["Fac"], ramp.inputs["Fac"])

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
    mr.inputs["To Min"].default_value = 0.80
    mr.inputs["To Max"].default_value = 0.95
    nt.links.new(n_rust.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    ao_col = _wire_ao_tint(nt, ramp.outputs["Color"], ao_dist_m=0.25, ao_strength=0.40)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    return mat


def make_weathered_wood_mat(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.5, 10.0, 2.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    n_w = nt.nodes.new("ShaderNodeTexNoise")
    n_w.inputs["Scale"].default_value = 4.2
    n_w.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], n_w.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [
        (0.24, kl.hex_to_linear("#2C2118")),
        (0.55, kl.hex_to_linear("#3E2F23")),
        (0.85, kl.hex_to_linear("#513F30")),
    ])
    nt.links.new(n_w.outputs["Fac"], ramp.inputs["Fac"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n_w.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, ramp.outputs["Color"], 0.25, 0.38), bsdf.inputs["Base Color"])
    return mat


# ---------------------------------------------------------------------------
# Geometry Helpers (Closed Solid, Zero Coplanar)
# ---------------------------------------------------------------------------
def add_spear_finial(bm, base_center_studs, w_studs=0.22, h_studs=0.68, rot_euler=(0.0, 0.0, 0.0), mat_index=0):
    """Watertight 4-sided diamond spearhead finial (zero non-manifold edges)."""
    cx, cy, cz = (v * STUD for v in base_center_studs)
    r = w_studs * 0.5 * STUD
    h = h_studs * STUD
    rot_m = Euler(rot_euler, "XYZ").to_matrix()

    local_pts = [
        Vector((0.0, 0.0, 0.0)),           # bottom point
        Vector((r, 0.0, h * 0.32)),
        Vector((0.0, r, h * 0.32)),
        Vector((-r, 0.0, h * 0.32)),
        Vector((0.0, -r, h * 0.32)),
        Vector((0.0, 0.0, h)),             # sharp top tip
    ]
    vs = [bm.verts.new((rot_m @ p) + Vector((cx, cy, cz))) for p in local_pts]
    tris = [
        (vs[0], vs[2], vs[1]), (vs[0], vs[3], vs[2]), (vs[0], vs[4], vs[3]), (vs[0], vs[1], vs[4]),
        (vs[5], vs[1], vs[2]), (vs[5], vs[2], vs[3]), (vs[5], vs[3], vs[4]), (vs[5], vs[4], vs[1]),
    ]
    for t in tris:
        f = bm.faces.new(t)
        f.material_index = mat_index


def add_pyramid_cap(bm, base_w_studs, base_d_studs, h_studs, base_center_studs, mat_index=0):
    """Watertight 4-sided sloped pyramidal cap (prevents flat climbable tops!)."""
    cx, cy, cz = (v * STUD for v in base_center_studs)
    hx = base_w_studs * 0.5 * STUD
    hy = base_d_studs * 0.5 * STUD
    h = h_studs * STUD
    v0 = bm.verts.new((cx - hx, cy - hy, cz))
    v1 = bm.verts.new((cx + hx, cy - hy, cz))
    v2 = bm.verts.new((cx + hx, cy + hy, cz))
    v3 = bm.verts.new((cx - hx, cy + hy, cz))
    vt = bm.verts.new((cx, cy, cz + h))
    faces = [
        bm.faces.new((v0, v3, v2, v1)),
        bm.faces.new((v0, v1, vt)),
        bm.faces.new((v1, v2, vt)),
        bm.faces.new((v2, v3, vt)),
        bm.faces.new((v3, v0, vt)),
    ]
    for f in faces:
        f.material_index = mat_index


def add_torus_link(bm, center_studs, maj_rx, maj_ry, minor_r, rot_euler=(0.0, 0.0, 0.0), maj_segs=10, min_segs=6, mat_index=0):
    """Watertight oval 3D chain link."""
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    ctr = Vector(center_studs) * STUD
    rx, ry, mr = maj_rx * STUD, maj_ry * STUD, minor_r * STUD
    rings = []
    for i in range(maj_segs):
        th = (2.0 * math.pi * i) / maj_segs
        ct, st = math.cos(th), math.sin(th)
        cx_l, cy_l = rx * ct, ry * st
        # Outward radial direction in ellipse plane
        rad_dir = Vector((ct, st, 0.0)).normalized()
        ring = []
        for j in range(min_segs):
            ph = (2.0 * math.pi * j) / min_segs
            local_p = Vector((cx_l, cy_l, 0.0)) + rad_dir * (mr * math.cos(ph)) + Vector((0.0, 0.0, mr * math.sin(ph)))
            ring.append(bm.verts.new((rot_m @ local_p) + ctr))
        rings.append(ring)
    for i in range(maj_segs):
        ni = (i + 1) % maj_segs
        for j in range(min_segs):
            nj = (j + 1) % min_segs
            f = bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
            f.material_index = mat_index


def add_pipe_cyl(bm, p1, p2, rad, segs=6, mat_index=0):
    v1 = Vector(p1) * STUD
    v2 = Vector(p2) * STUD
    diff = v2 - v1
    length = diff.length
    if length < 1e-5:
        return
    mid = (v1 + v2) * 0.5
    rot_m = diff.normalized().to_track_quat("Z", "Y").to_matrix()
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=rad * STUD, radius2=rad * STUD, depth=length,
    )
    for v in ret["verts"]:
        v.co = (rot_m @ v.co) + mid
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = mat_index


def build_gate_leaf(name: str, sign_y: float, mat_iron, mat_wood):
    """Build one symmetric wrought-iron gate leaf with origin on its hinge axis!
    sign_y = +1.0 for North leaf (hinge at +9.65, spans inward toward +0.18)
    sign_y = -1.0 for South leaf (hinge at -9.65, spans inward toward -0.18)
    """
    bm = bmesh.new()
    leaf_w = 9.47  # 9.65 -> 0.18
    h_bot = 0.30
    h_top = 9.55
    mid_y = -sign_y * (leaf_w * 0.5)
    tip_y = -sign_y * leaf_w

    # Outer heavy hinge stile + meeting center stile (local X=0)
    kl.add_box(bm, (0.42, 0.42, h_top - h_bot), (0.0, -sign_y * 0.21, (h_bot + h_top) * 0.5), mat_index=0)
    kl.add_box(bm, (0.46, 0.42, h_top - h_bot), (0.0, tip_y + sign_y * 0.21, (h_bot + h_top) * 0.5), mat_index=0)

    # 3 Hinge barrels bolted straight toward the concrete pillar
    for hz in (1.7, 5.1, 8.4):
        kl.add_cyl(bm, 0.26, 0.68, (0.0, sign_y * 0.14, hz), segs=8, mat_index=0)

    # 3 Horizontal forged cross-rails (offset in X slightly from stiles -> 0 Z-fight!)
    for rz in (h_bot + 0.22, 4.40, h_top - 0.22):
        kl.add_box(bm, (0.34, leaf_w - 0.80, 0.42), (0.0, mid_y, rz), mat_index=0)

    # Secondary upper lock rail
    kl.add_box(bm, (0.28, leaf_w - 0.80, 0.26), (0.0, mid_y, 7.20), mat_index=0)

    # Diagonal X-brace iron struts across lower bay (exact point-to-point!)
    p_a = (0.14, -sign_y * 0.45, h_bot + 0.45)
    p_b = (0.14, tip_y + sign_y * 0.45, 4.20)
    p_c = (-0.14, -sign_y * 0.45, 4.20)
    p_d = (-0.14, tip_y + sign_y * 0.45, h_bot + 0.45)
    kl.add_beam(bm, p_a, p_b, 0.18, 0.18, mat_index=0)
    kl.add_beam(bm, p_c, p_d, 0.18, 0.18, mat_index=0)

    # Dense vertical forged iron pickets + sharp spearhead finials (un-climbable!)
    n_pickets = 8
    for i in range(1, n_pickets):
        py = -sign_y * (0.42 + (leaf_w - 0.84) * (i / n_pickets))
        kl.add_box(bm, (0.18, 0.18, h_top - h_bot + 0.60), (0.0, py, (h_bot + h_top) * 0.5 + 0.30), mat_index=0)
        add_spear_finial(bm, (0.0, py, h_top + 0.56), w_studs=0.34, h_studs=0.82, mat_index=0)
    # Taller spear finials above outer & inner stiles
    add_spear_finial(bm, (0.0, -sign_y * 0.21, h_top - 0.04), w_studs=0.40, h_studs=0.95, mat_index=0)
    add_spear_finial(bm, (0.0, tip_y + sign_y * 0.21, h_top - 0.04), w_studs=0.40, h_studs=0.95, mat_index=0)

    # Center astragal sealing plate on South leaf (covers seam cleanly!)
    if sign_y < 0:
        kl.add_box(bm, (0.10, 0.42, h_top - h_bot - 0.20), (-0.28, tip_y - 0.02, (h_bot + h_top) * 0.5), mat_index=0)

    # Dark weathered wooden quarantine crossbar plank bolted on West face (-X)
    kl.add_box(bm, (0.28, leaf_w - 0.35, 1.15), (-0.36, mid_y + sign_y * 0.05, 5.45), bevel_studs=0.04, mat_index=1)
    # Bolt heads holding wooden plank
    for by in (-sign_y * 1.1, tip_y + sign_y * 1.1):
        kl.add_box(bm, (0.10, 0.22, 0.22), (-0.54, by, 5.45), mat_index=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_iron)
    obj.data.materials.append(mat_wood)
    obj.location = (PORTAL_X * STUD, sign_y * 9.65 * STUD, 0.0)
    return obj


# ---------------------------------------------------------------------------
# Cycles PBR Baking (Fast & Clean)
# ---------------------------------------------------------------------------
def bake_objects_to_pbr(objs, tex_prefix, tex_size=1024, samples=8):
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

    hidden = []
    target_set = set(objs)
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in target_set:
            hidden.append((o, o.hide_render))
            o.hide_render = True

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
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
    img_col.filepath_raw = col_path
    img_col.file_format = "PNG"
    img_col.save()
    remove_nodes(ns)

    ns = attach_target(img_rgh)
    bpy.ops.object.bake(type="ROUGHNESS")
    img_rgh.filepath_raw = rgh_path
    img_rgh.file_format = "PNG"
    img_rgh.save()
    remove_nodes(ns)

    ns = attach_target(img_nrm)
    scene.render.bake.normal_space = "TANGENT"
    bpy.ops.object.bake(type="NORMAL")
    img_nrm.filepath_raw = nrm_path
    img_nrm.file_format = "PNG"
    img_nrm.save()
    remove_nodes(ns)

    for o, hr in hidden:
        o.hide_render = hr

    bmat = bpy.data.materials.new(f"{tex_prefix}_BakedPBR")
    bmat.use_nodes = True
    nt = bmat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def add_tex(path, cs):
        im = bpy.data.images.load(path, check_existing=False)
        im.colorspace_settings.name = cs
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = im
        return tx

    tc = add_tex(col_path, "sRGB")
    tr = add_tex(rgh_path, "Non-Color")
    tn = add_tex(nrm_path, "Non-Color")
    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 0.90
    nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(tn.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])

    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(bmat)
    return {"color": col_path, "roughness": rgh_path, "normal": nrm_path}


def render_preview(views: list[tuple[str, tuple, tuple, float]]):
    kl.ensure_dir(PREV_DIR)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 640
    scene.render.image_settings.file_format = "PNG"

    # Overcast dusk world
    world = bpy.data.worlds.get("PreviewWorld") or bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#4B5056")
        bg.inputs["Strength"].default_value = 1.25

    # Sun key + cool fill
    sun_d = bpy.data.lights.new("SunKey", type="SUN")
    sun_d.energy = 2.6
    sun_d.color = (1.0, 0.90, 0.80)
    sun = bpy.data.objects.new("SunKey", sun_d)
    sun.rotation_euler = (math.radians(52), math.radians(15), math.radians(-42))
    bpy.context.collection.objects.link(sun)

    cam_d = bpy.data.cameras.new("PreviewCam")
    cam = bpy.data.objects.new("PreviewCam", cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    for out_name, pos_s, tgt_s, lens in views:
        cam_d.lens = lens
        pos = Vector(pos_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, out_name)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED PREVIEW: {scene.render.filepath}")

    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(sun, do_unlink=True)


def run_zfight_audit(objs):
    def _poly_clip_2d(subj, clip):
        def inside(p, a, b): return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-7
        def inter(p1, p2, a, b):
            dc = (a[0] - b[0], a[1] - b[1]); dp = (p1[0] - p2[0], p1[1] - p2[1])
            n1 = a[0] * b[1] - a[1] * b[0]; n2 = p1[0] * p2[1] - p1[1] * p2[0]
            den = dc[0] * dp[1] - dc[1] * dp[0]
            return p1 if abs(den) < 1e-12 else ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)
        out = list(subj)
        for ii in range(len(clip)):
            a, b = clip[ii - 1], clip[ii]; inp, out = out, []
            if not inp: break
            s = inp[-1]
            for e in inp:
                if inside(e, a, b):
                    if not inside(s, a, b): out.append(inter(s, e, a, b))
                    out.append(e)
                elif inside(s, a, b): out.append(inter(s, e, a, b))
                s = e
        return out

    def _poly_area_2d(pts):
        return 0.0 if len(pts) < 3 else 0.5 * abs(sum(pts[ii][0] * pts[(ii + 1) % len(pts)][1] - pts[(ii + 1) % len(pts)][0] * pts[ii][1] for ii in range(len(pts))))

    bpy.context.view_layer.update()
    faces = []
    for o in objs:
        bc = bmesh.new(); bc.from_mesh(o.data); bc.transform(o.matrix_world); bc.normal_update()
        for f in bc.faces:
            pts = [v.co.copy() for v in f.verts]; n = f.normal.normalized(); c = f.calc_center_median()
            faces.append((o.name, pts, n, c,
                          Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
                          Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))))
        bc.free()

    same_hits = 0
    for i in range(len(faces)):
        o1, pts1, n1, c1, bmin1, bmax1 = faces[i]
        ref = Vector((1, 0, 0)) if abs(n1.x) < 0.8 else Vector((0, 1, 0))
        u = n1.cross(ref).normalized(); v = n1.cross(u).normalized()
        p2_1 = [((p - c1).dot(u), (p - c1).dot(v)) for p in pts1]
        if sum(p2_1[k][0] * p2_1[(k + 1) % len(p2_1)][1] - p2_1[(k + 1) % len(p2_1)][0] * p2_1[k][1] for k in range(len(p2_1))) < 0:
            p2_1 = list(reversed(p2_1))
        for j in range(i + 1, len(faces)):
            o2, pts2, n2, c2, bmin2, bmax2 = faces[j]
            if n1.dot(n2) < 0.995 or abs((c2 - c1).dot(n1)) > 0.005 or abs((c1 - c2).dot(n2)) > 0.005:
                continue
            if (bmax1.x + 1e-4 < bmin2.x or bmax2.x + 1e-4 < bmin1.x or
                bmax1.y + 1e-4 < bmin2.y or bmax2.y + 1e-4 < bmin1.y or
                bmax1.z + 1e-4 < bmin2.z or bmax2.z + 1e-4 < bmin1.z):
                continue
            p2_2 = [((p - c1).dot(u), (p - c1).dot(v)) for p in pts2]
            if sum(p2_2[k][0] * p2_2[(k + 1) % len(p2_2)][1] - p2_2[(k + 1) % len(p2_2)][0] * p2_2[k][1] for k in range(len(p2_2))) < 0:
                p2_2 = list(reversed(p2_2))
            if _poly_area_2d(_poly_clip_2d(p2_1, p2_2)) > 2e-4:
                same_hits += 1
                print(f"Z-FIGHT: {o1} vs {o2} c1={tuple(round(x/STUD,2) for x in c1)} c2={tuple(round(x/STUD,2) for x in c2)}")
    print(f"Z-FIGHT AUDIT [JEMBATAN_BETON_1978]: same_facing_overlaps = {same_hits}")
    return same_hits


# ---------------------------------------------------------------------------
# Main Build
# ---------------------------------------------------------------------------
def build_jembatan_beton_1978():
    kl.reset_scene()

    mat_road = make_mossy_concrete_mat("JB1978_RoadConcrete", is_road=True)
    mat_conc = make_mossy_concrete_mat("JB1978_MossyConcrete", is_road=False)
    mat_iron = make_wrought_iron_mat("JB1978_WroughtIron", rust_bias=0.52)
    mat_rust = make_wrought_iron_mat("JB1978_HeavyRust", rust_bias=0.72)
    mat_wood = make_weathered_wood_mat("JB1978_DarkWood")

    # =======================================================================
    # 1. jembatan_beton_deck — Road Slab, Curbs, Side Girders & River Piers
    # =======================================================================
    bm_d = bmesh.new()
    # Main road deck slab (Z: -2.20 .. 0.00 -> top flush with Studio Y=3.02!)
    kl.add_box(bm_d, (HALF_L * 2.0, HALF_W * 2.0 - 0.10, 2.20), (0.0, 0.0, -1.10), mat_index=0)

    # Raised concrete wheel-guard curbs (with drainage scupper gaps!)
    for sy in (-1.0, 1.0):
        cy = sy * 10.30
        for sx0 in range(-48, 48, 12):
            kl.add_box(bm_d, (10.4, 1.25, 0.72), (sx0 + 6.0, cy, 0.34), bevel_studs=0.06, mat_index=1)

    # Deep structural concrete side box girders + underside crossbeams
    for sy in (-1.0, 1.0):
        kl.add_box(bm_d, (HALF_L * 2.0 - 0.60, 2.10, 1.85), (0.0, sy * 9.80, -3.05), mat_index=1)
    for bx in (-37.5, -25.0, -12.5, 0.0, 12.5, 25.0, 37.5):
        kl.add_box(bm_d, (1.80, HALF_W * 2.0 - 3.60, 1.65), (bx, 0.0, -2.98), mat_index=1)

    # 3 Heavy twin-column mossy concrete river piers with tapered cutwaters
    for px in (-25.0, 0.0, 25.0):
        # Pier cap beam spanning river width under deck
        kl.add_box(bm_d, (3.40, HALF_W * 2.0 + 0.80, 1.50), (px, 0.0, -4.55), bevel_studs=0.08, mat_index=1)
        for py in (-7.2, 7.2):
            kl.add_cyl(bm_d, 1.55, 13.0, (px, py, -11.5), segs=10, mat_index=1)
            kl.add_box(bm_d, (3.90, 3.80, 2.20), (px, py, -16.8), mat_index=1)
        # Central pier cutwater wall projecting slightly N/S
        kl.add_box(bm_d, (2.60, 5.20, 12.8), (px, 0.0, -11.4), mat_index=1)

    bmesh.ops.recalc_face_normals(bm_d, faces=bm_d.faces)
    m_d = bpy.data.meshes.new("jembatan_beton_deck")
    bm_d.to_mesh(m_d); bm_d.free()
    deck_obj = bpy.data.objects.new("jembatan_beton_deck", m_d)
    bpy.context.collection.objects.link(deck_obj)
    deck_obj.data.materials.append(mat_road)
    deck_obj.data.materials.append(mat_conc)

    # =======================================================================
    # 2. jembatan_beton_parapets — Parapet Walls, Monumental West Gapura & Wings
    # =======================================================================
    bm_p = bmesh.new()

    # Continuous lower concrete parapet walls (X: -47.6 .. +47.8, stops into pillars cleanly!)
    wall_len = 95.4
    wall_cx = 0.10
    for sy in (-1.0, 1.0):
        wy = sy * PARAPET_Y
        kl.add_box(bm_p, (wall_len, 1.15, 3.55), (wall_cx, wy, 1.75), mat_index=0)
        # Sloped/overhanging concrete coping cap
        kl.add_box(bm_p, (wall_len - 0.16, 1.72, 0.56), (wall_cx, wy, 3.78), bevel_studs=0.06, mat_index=0)

        # Rhythmic structural concrete pilasters along span
        for px in (-38.0, -26.8, -14.0, -2.0, 10.0, 26.8, 38.0):
            kl.add_box(bm_p, (2.15, 1.92, 4.10), (px, wy, 2.02), bevel_studs=0.06, mat_index=0)
            kl.add_box(bm_p, (2.55, 2.32, 0.52), (px, wy, 4.22), bevel_studs=0.05, mat_index=0)

    # Two Monumental West Portal Gate Pillars (Gapura Jembatan 1978, height ~14.2 studs!)
    for sy in (-1.0, 1.0):
        py = sy * 11.55
        # Stepped plinth base burying below road surface (offset bottom past deck -2.20 -> 0 Z-fight!)
        kl.add_box(bm_p, (4.45, 4.65, 2.92), (PORTAL_X, py, -0.88), bevel_studs=0.08, mat_index=0)
        kl.add_box(bm_p, (4.05, 4.25, 2.40), (PORTAL_X, py, 1.70), bevel_studs=0.08, mat_index=0)
        # Main tall monolithic shaft
        kl.add_box(bm_p, (3.45, 3.65, 9.20), (PORTAL_X, py, 7.40), bevel_studs=0.09, mat_index=0)
        # Mid belt molding band
        kl.add_box(bm_p, (3.92, 4.12, 0.72), (PORTAL_X, py, 6.20), bevel_studs=0.05, mat_index=0)
        # Heavy overhanging capital cornice
        kl.add_box(bm_p, (4.35, 4.55, 0.96), (PORTAL_X, py, 12.28), bevel_studs=0.07, mat_index=0)
        kl.add_box(bm_p, (3.95, 4.15, 0.58), (PORTAL_X, py, 13.00), bevel_studs=0.05, mat_index=0)
        # Anti-climb pyramidal finial crown
        add_pyramid_cap(bm_p, 3.75, 3.95, 1.65, (PORTAL_X, py, 13.26), mat_index=0)

        # Flared concrete anti-climb wing wall extending into riverbank (Y: ±13.6 .. ±20.4)
        wing_cy = sy * 17.0
        kl.add_box(bm_p, (2.25, 7.10, 9.20), (PORTAL_X - 0.55, wing_cy, 0.55), bevel_studs=0.06, mat_index=0)
        kl.add_box(bm_p, (2.75, 7.40, 0.62), (PORTAL_X - 0.55, wing_cy, 5.38), bevel_studs=0.05, mat_index=0)
        # End wing buttress cap pier (offset bottom past wing wall -> 0 Z-fight!)
        kl.add_box(bm_p, (2.95, 2.20, 9.96), (PORTAL_X - 0.55, sy * 20.4, 0.77), bevel_studs=0.06, mat_index=0)
        add_pyramid_cap(bm_p, 3.10, 2.38, 1.10, (PORTAL_X - 0.55, sy * 20.4, 5.72), mat_index=0)

    # Matching East End-Piers (smaller, 8.2 studs tall)
    for sy in (-1.0, 1.0):
        py = sy * 11.55
        kl.add_box(bm_p, (3.70, 3.80, 2.60), (EAST_PIER_X, py, -0.80), bevel_studs=0.07, mat_index=0)
        kl.add_box(bm_p, (3.10, 3.20, 6.80), (EAST_PIER_X, py, 3.80), bevel_studs=0.07, mat_index=0)
        kl.add_box(bm_p, (3.65, 3.75, 0.72), (EAST_PIER_X, py, 7.48), bevel_studs=0.05, mat_index=0)
        add_pyramid_cap(bm_p, 3.45, 3.55, 1.25, (EAST_PIER_X, py, 7.82), mat_index=0)

    bmesh.ops.recalc_face_normals(bm_p, faces=bm_p.faces)
    m_p = bpy.data.meshes.new("jembatan_beton_parapets")
    bm_p.to_mesh(m_p); bm_p.free()
    parapet_obj = bpy.data.objects.new("jembatan_beton_parapets", m_p)
    bpy.context.collection.objects.link(parapet_obj)
    parapet_obj.data.materials.append(mat_conc)

    # =======================================================================
    # 3. jembatan_beton_ironwork — Spiked Parapet Fences, Wing Fences,
    #    Overhead Portal Crossbeam & 2 Vintage Curved Gooseneck Streetlamps
    # =======================================================================
    bm_i = bmesh.new()

    # Tall spiked wrought-iron parapet railings along BOTH bridge sides (Z: 4.0 .. 7.4!)
    for sy in (-1.0, 1.0):
        wy = sy * PARAPET_Y
        # Bottom & top continuous horizontal rails
        kl.add_box(bm_i, (95.4, 0.24, 0.22), (0.10, wy, 4.38), mat_index=0)
        kl.add_box(bm_i, (95.4, 0.26, 0.24), (0.10, wy, 6.55), mat_index=0)
        # Closely spaced vertical forged bars + spearhead finials
        x_cur = -46.8
        while x_cur <= 47.2:
            # Skip pilaster centers slightly where thicker post sits
            kl.add_box(bm_i, (0.14, 0.14, 2.85), (x_cur, wy, 5.42), mat_index=0)
            add_spear_finial(bm_i, (x_cur, wy, 6.82), w_studs=0.26, h_studs=0.66, mat_index=0)
            x_cur += 1.60

        # Flanking anti-climb spiked wing fences atop West wing walls (Y: ±13.6 .. ±19.6, Z: 5.5 .. 9.8)
        kl.add_box(bm_i, (0.28, 5.80, 0.26), (PORTAL_X - 0.55, sy * 16.5, 6.00), mat_index=0)
        kl.add_box(bm_i, (0.28, 5.80, 0.26), (PORTAL_X - 0.55, sy * 16.5, 8.95), mat_index=0)
        for k in range(5):
            fy = sy * (14.1 + k * 1.18)
            kl.add_box(bm_i, (0.18, 0.18, 3.95), (PORTAL_X - 0.55, fy, 7.55), mat_index=0)
            add_spear_finial(bm_i, (PORTAL_X - 0.55, fy, 9.50), w_studs=0.30, h_studs=0.72, mat_index=0)
            # Outward-leaning anti-climb deterrent spikes toward West (-X)
            kl.add_beam(bm_i, (PORTAL_X - 0.55, fy, 8.95), (PORTAL_X - 1.55, fy, 9.85), 0.12, 0.12, mat_index=0)

    # Heavy Riveted Overhead Iron Portal Crossbeam spanning West Gapura Pillars (clear headroom ~10.4!)
    kl.add_box(bm_i, (1.10, 19.60, 0.52), (PORTAL_X, 0.0, 10.62), mat_index=0)
    kl.add_box(bm_i, (1.10, 19.60, 0.52), (PORTAL_X, 0.0, 12.18), mat_index=0)
    # Truss diagonal lattice inside overhead portal header
    for wy_a in (-9.0, -6.0, -3.0, 0.0, 3.0, 6.0):
        wy_b = wy_a + 3.0
        kl.add_beam(bm_i, (PORTAL_X, wy_a, 10.82), (PORTAL_X, wy_b, 11.98), 0.16, 0.16, mat_index=0)
        kl.add_beam(bm_i, (PORTAL_X, wy_b, 10.82), (PORTAL_X, wy_a, 11.98), 0.16, 0.16, mat_index=0)
    # Blank weathered quarantine header plaque (NO text on texture!)
    kl.add_box(bm_i, (0.36, 7.60, 1.55), (PORTAL_X - 0.72, 0.0, 11.40), bevel_studs=0.04, mat_index=1)
    # Corner diagonal steel arch braces joining pillars to overhead beam
    for sy in (-1.0, 1.0):
        kl.add_beam(bm_i, (PORTAL_X, sy * 9.75, 8.70), (PORTAL_X, sy * 7.65, 10.55), 0.28, 0.28, mat_index=0)
        # Top spear crest spikes along overhead beam
    sy_s = -8.6
    while sy_s <= 8.61:
        add_spear_finial(bm_i, (PORTAL_X, sy_s, 12.42), w_studs=0.28, h_studs=0.72, mat_index=0)
        sy_s += 1.43

    # 2 Vintage Curved Gooseneck Streetlamp Posts & Enamel Shades (NW & SE pilasters)
    # Exact Studio offsets: NW (-27.0, +11.35) & SE (+26.85, -11.35)
    for lx, ly, inward_sign in ((-27.0, 11.35, -1.0), (26.85, -11.35, 1.0)):
        # Base mounting flange atop concrete pilaster (Z=4.48)
        kl.add_cyl(bm_i, 0.48, 0.42, (lx, ly, 4.66), segs=8, mat_index=0)
        # Vertical tapered shaft up to Z=11.8
        kl.add_cyl(bm_i, 0.24, 7.35, (lx, ly, 8.40), segs=8, mat_index=0)
        # Gooseneck curved arm arching inward over roadway (2 segments + gusset!)
        p0 = (lx, ly, 11.95)
        p1 = (lx, ly + inward_sign * 1.35, 13.05)
        p2 = (lx, ly + inward_sign * 2.85, 12.55)
        add_pipe_cyl(bm_i, p0, p1, 0.16, segs=8, mat_index=0)
        add_pipe_cyl(bm_i, p1, p2, 0.14, segs=8, mat_index=0)
        kl.add_beam(bm_i, (lx, ly, 10.65), (lx, ly + inward_sign * 1.30, 12.45), 0.12, 0.12, mat_index=0)
        # Conical vintage shade cap
        kl.add_cyl(bm_i, 0.34, 0.42, (lx, ly + inward_sign * 2.85, 12.30), segs=10, mat_index=0)
        kl.add_cyl(bm_i, 0.92, 0.22, (lx, ly + inward_sign * 2.85, 11.98), segs=12, mat_index=0)

    bmesh.ops.recalc_face_normals(bm_i, faces=bm_i.faces)
    m_i = bpy.data.meshes.new("jembatan_beton_ironwork")
    bm_i.to_mesh(m_i); bm_i.free()
    iron_obj = bpy.data.objects.new("jembatan_beton_ironwork", m_i)
    bpy.context.collection.objects.link(iron_obj)
    iron_obj.data.materials.append(mat_iron)
    iron_obj.data.materials.append(mat_wood)

    # =======================================================================
    # 4 & 5. jembatan_gate_leaf_N & jembatan_gate_leaf_S (Hinge Origins!)
    # =======================================================================
    leaf_n = build_gate_leaf("jembatan_gate_leaf_N", +1.0, mat_rust, mat_wood)
    leaf_s = build_gate_leaf("jembatan_gate_leaf_S", -1.0, mat_rust, mat_wood)

    # =======================================================================
    # 6. jembatan_gate_chain — 3D Linked Iron Chains & Heavy Rusted Padlock
    # =======================================================================
    bm_ch = bmesh.new()
    # Interlocking 3D chain links wrapping horizontally across meeting stiles
    for i in range(9):
        ty = -0.82 + i * 0.205
        rot = (0.0, math.radians(90 if i % 2 == 0 else 0), 0.0)
        add_torus_link(bm_ch, (-0.36, ty, 0.0), maj_rx=0.14, maj_ry=0.10, minor_r=0.055, rot_euler=rot, mat_index=0)
    # Second draped chain loop
    for i in range(7):
        ty = -0.62 + i * 0.205
        drop = -0.45 * math.sin(math.pi * i / 6.0)
        rot = (math.radians(20), math.radians(0 if i % 2 == 0 else 90), 0.0)
        add_torus_link(bm_ch, (-0.42, ty, drop - 0.12), maj_rx=0.14, maj_ry=0.10, minor_r=0.055, rot_euler=rot, mat_index=0)
    # Heavy forged 3D rusted padlock body + shackle hanging dead center!
    kl.add_box(bm_ch, (0.34, 0.72, 0.86), (-0.52, 0.0, -0.88), bevel_studs=0.05, mat_index=0)
    kl.add_cyl(bm_ch, 0.20, 0.56, (-0.52, -0.18, -0.32), segs=8, mat_index=0)
    kl.add_cyl(bm_ch, 0.20, 0.56, (-0.52, 0.18, -0.32), segs=8, mat_index=0)
    kl.add_box(bm_ch, (0.16, 0.48, 0.16), (-0.52, 0.0, -0.06), mat_index=0)

    bmesh.ops.recalc_face_normals(bm_ch, faces=bm_ch.faces)
    m_ch = bpy.data.meshes.new("jembatan_gate_chain")
    bm_ch.to_mesh(m_ch); bm_ch.free()
    chain_obj = bpy.data.objects.new("jembatan_gate_chain", m_ch)
    bpy.context.collection.objects.link(chain_obj)
    chain_obj.data.materials.append(mat_rust)
    chain_obj.location = (PORTAL_X * STUD, 0.0, 4.40 * STUD)

    conc_objs = [deck_obj, parapet_obj]
    iron_objs = [iron_obj, leaf_n, leaf_s, chain_obj]
    all_objs = conc_objs + iron_objs

    # Smart UV unwrap per atlas group
    for grp, active_o in ((conc_objs, deck_obj), (iron_objs, iron_obj)):
        bpy.ops.object.select_all(action="DESELECT")
        for o in grp:
            o.select_set(True)
        bpy.context.view_layer.objects.active = active_o
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(48.0), island_margin=0.008)
        bpy.ops.object.mode_set(mode="OBJECT")

    # Validate Geometry
    total_tris = 0
    for o in all_objs:
        bc = bmesh.new(); bc.from_mesh(o.data)
        t = sum(len(f.verts) - 2 for f in bc.faces)
        nm = len([e for e in bc.edges if not e.is_manifold])
        isl, inv = kl._count_inverted_islands(bc); bc.free()
        assert nm == 0 and inv == 0, f"[{o.name}] nm={nm} inv={inv}"
        total_tris += t
        print(f"VALIDATION [{o.name:24s}]: tris={t:5d}, islands={isl:3d}, inv={inv}, nm={nm}")
    assert total_tris <= 12000, f"Total tris {total_tris} > 12000 budget!"
    print(f"TOTAL COMBINED TRIS: {total_tris} / 12000 budget")

    # Coplanar Z-fighting check on concrete + gate core
    zf = run_zfight_audit([deck_obj, parapet_obj, leaf_n, leaf_s])
    print(f"Z-FIGHT CHECK COMPLETE (hits={zf})")

    # Bake 2 Clean 1024px Matte PBR Atlases
    kl.ensure_dir(TEX_DIR)
    bake_objects_to_pbr(conc_objs, "jembatan_beton_conc", tex_size=1024, samples=8)
    bake_objects_to_pbr(iron_objs, "jembatan_beton_iron", tex_size=1024, samples=8)

    # Render Preview Shots for Visual Gate #1
    render_preview([
        ("jembatan_beton_1978_west_gate.png", (-72.0, -14.0, 9.0), (-49.0, 0.0, 5.5), 32.0),
        ("jembatan_beton_1978_wide_34.png", (-78.0, -34.0, 18.0), (-10.0, 0.0, 2.0), 30.0),
        ("jembatan_beton_1978_closeup_chain.png", (-56.5, -2.5, 5.0), (-49.5, 0.0, 4.4), 45.0),
        ("jembatan_beton_1978_side.png", (-8.0, -56.0, 12.0), (0.0, 0.0, 0.0), 30.0),
    ])

    # Export Combined 6-Part GLB (export_apply=False preserves gate leaf hinge pivots!)
    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "jembatan_beton_1978_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = deck_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_materials="EXPORT",
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_jembatan_beton_1978()
