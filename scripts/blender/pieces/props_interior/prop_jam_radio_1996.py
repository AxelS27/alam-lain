r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #13:
Radio Kaset Jadul & Jam Dinding Tua (1996).

Exports 2 separate movable MeshParts in build/meshes/prop_jam_radio_1996_high.glb (export_apply=False):
  1. item_radio_kaset — ~0.36m W x 0.13m D x 0.21m H (origin at bottom-center (0, 0, 0)):
       Classic 1996 Indonesian portable AM/FM cassette radio with dark charcoal & walnut-teak
       trim housing, dual circular speaker grilles, recessed cassette deck door with window &
       tape spools, analog frequency dial strip (#D8CFBA) with red needle, top carrying handle,
       rotary tuning knobs, piano-key transport buttons, and telescopic chrome antenna.
  2. item_jam_dinding — ~0.30m W x 0.11m D x 0.54m H (origin at back-center so back face sits at Y=0):
       Classic 1996 Javanese wooden pendulum wall clock with walnut-teak arched/stepped cabinet,
       cream dial face (#E6DFCF) with dark hour/minute hands & 12 tick marks, and lower framed
       pendulum chamber with brass pendulum disc & rod (#8C7244) inside.

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_jam_radio_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_jam_radio_1996")


# =============================================================================
# GEOMETRY HELPERS (Closed Solids, Cylinders, Swept Tubes, Normal Fix)
# =============================================================================
def box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.002, mat_idx=0):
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


def cyl_y_m(bm, cx, y0, y1, cz, radius, segs=16, bevel_m=0.0, mat_idx=0):
    """Closed solid cylinder aligned along the Y axis (front-back)."""
    depth = y1 - y0
    if depth <= 1e-5 or radius <= 1e-5:
        return
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    verts = ret["verts"]
    rot = Matrix.Rotation(math.pi * 0.5, 4, "X")
    cy = (y0 + y1) * 0.5
    for v in verts:
        v.co = (rot @ v.co) + Vector((cx, cy, cz))
    faces = list({f for v in verts for f in v.link_faces})
    for f in faces:
        f.material_index = mat_idx
    if bevel_m > 0:
        edges = list({e for v in verts for e in v.link_edges})
        ret_b = bmesh.ops.bevel(bm, geom=edges, offset=bevel_m, segments=1, affect="EDGES", clamp_overlap=True)
        for bf in ret_b.get("faces", []):
            bf.material_index = mat_idx


def cyl_z_m(bm, cx, cy, z0, z1, r1, r2=None, segs=14, mat_idx=0):
    """Closed solid cylinder/frustum aligned along the Z axis."""
    depth = z1 - z0
    if depth <= 1e-5:
        return
    if r2 is None:
        r2 = r1
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r1,
        radius2=r2,
        depth=depth,
    )
    verts = ret["verts"]
    cz = (z0 + z1) * 0.5
    for v in verts:
        v.co = v.co + Vector((cx, cy, cz))
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_idx


def add_swept_tube(bm, points_radii, segs=8, mat_idx=0):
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


def add_torus_ring_y(bm, cx, cy, cz, major_r, minor_r, segs=18, tube_segs=6, mat_idx=0):
    """Closed solid ring in X-Z plane facing Y (used for speaker bezels & clock dial bezel)."""
    rings = []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        center = Vector((cx + major_r * ca, cy, cz + major_r * sa))
        radial = Vector((ca, 0.0, sa))
        forward = Vector((0.0, 1.0, 0.0))
        ring = []
        for j in range(tube_segs):
            tang = 2.0 * math.pi * j / tube_segs
            pt = center + radial * (minor_r * math.cos(tang)) + forward * (minor_r * math.sin(tang))
            ring.append(bm.verts.new(pt))
        rings.append(ring)

    created = []
    for i in range(segs):
        inext = (i + 1) % segs
        r0, r1 = rings[i], rings[inext]
        for j in range(tube_segs):
            jnext = (j + 1) % tube_segs
            f = bm.faces.new((r0[j], r1[j], r1[jnext], r0[jnext]))
            f.material_index = mat_idx
            created.append(f)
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


# =============================================================================
# MATERIALS (Locked Walnut-Teak Palette + Vintage 1996 Radio/Clock Finishes)
# =============================================================================
def make_teak_material():
    """Locked walnut-teak wood shader (#3A261B, #563B2C, #684633)."""
    m = bpy.data.materials.new("jam_radio_teak_1996")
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
    mp.inputs["Scale"].default_value = (2.0, 4.0, 12.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.5
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 3.5
    wave.inputs["Distortion"].default_value = 4.0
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
    ao.inputs["Distance"].default_value = 0.08
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.35

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.58
    rm.inputs["To Max"].default_value = 0.76
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.07
    bump.inputs["Distance"].default_value = 0.0015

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


def make_shared_materials():
    """Material list shared by both item_radio_kaset and item_jam_dinding.
    Note: Metallic is kept at 0.0 so Cycles DIFFUSE COLOR bake preserves true albedo
    for brass (#8C7244) and chrome (#C8CCD0), while Roughness distinguishes sheen."""
    m_teak = make_teak_material()  # 0: Walnut-teak wood (#3A261B / #563B2C / #684633)
    specs = [
        ("charcoal_body",   "#262729", 0.68),  # 1: Classic 1996 radio dark charcoal ABS housing
        ("speaker_mesh",    "#161719", 0.88),  # 2: Deep speaker grille / dark recess / clock hands
        ("dial_strip",      "#D8CFBA", 0.45),  # 3: Radio analog frequency dial strip (#D8CFBA)
        ("clock_dial",      "#E6DFCF", 0.55),  # 4: Clock cream dial face (#E6DFCF)
        ("brass_aged",      "#8C7244", 0.30),  # 5: Brass pendulum, rod, clock bezel (#8C7244)
        ("chrome_metal",    "#C6CACD", 0.22),  # 6: Telescopic antenna, speaker trim, knob caps
        ("needle_red",      "#B83228", 0.40),  # 7: Red AM/FM tuning needle & record button accent
        ("cassette_inside", "#1F2225", 0.35),  # 8: Recessed cassette deck window / interior
        ("teak_dark_back",  "#2A1B12", 0.80),  # 9: Dark recessed clock pendulum chamber back
    ]
    mats = [m_teak]
    for name, hx, rough in specs:
        m = kl.make_matte_material(f"jr_{name}", hx, roughness=rough, metallic=0.0)
        m.diffuse_color = kl.hex_to_linear(hx)
        mats.append(m)
    return mats


# =============================================================================
# 1. BUILD item_radio_kaset (~0.36m W x 0.13m D x 0.21m H, origin bottom-center)
# =============================================================================
def build_radio_kaset(mats):
    bm = bmesh.new()

    # Main dimensions: W=0.36 (X: -0.18..0.18), D=0.13 (Y: -0.065..0.065), H=0.21 (Z: 0.0..0.21)
    # Front faces -Y.
    # 4 small rubber feet at bottom (Z: 0.000..0.008)
    for fx in (-0.145, 0.145):
        for fy in (-0.045, 0.045):
            cyl_z_m(bm, fx, fy, 0.000, 0.009, 0.011, 0.013, segs=8, mat_idx=2)

    # Main charcoal housing (Z: 0.008..0.172, X: -0.168..0.168, Y: -0.056..0.062)
    box_m(bm, -0.168, 0.168, -0.056, 0.062, 0.008, 0.172, bevel_m=0.005, mat_idx=1)

    # Walnut-teak wood-trim side cheeks (bring total width to 0.36m: X=-0.180..0.180)
    box_m(bm, -0.180, -0.164, -0.058, 0.064, 0.010, 0.170, bevel_m=0.003, mat_idx=0)
    box_m(bm,  0.164,  0.180, -0.058, 0.064, 0.010, 0.170, bevel_m=0.003, mat_idx=0)

    # Front upper wood-trim accent strip & lower front lip
    box_m(bm, -0.165, 0.165, -0.062, -0.052, 0.154, 0.170, bevel_m=0.0, mat_idx=0)
    box_m(bm, -0.165, 0.165, -0.061, -0.052, 0.008, 0.022, bevel_m=0.0, mat_idx=1)

    # Dual circular speaker grilles (left X=-0.110, right X=+0.110, Z=0.078)
    for sx in (-0.110, 0.110):
        # Outer chrome/silver speaker trim ring
        add_torus_ring_y(bm, sx, -0.058, 0.078, major_r=0.044, minor_r=0.0035, segs=14, tube_segs=4, mat_idx=6)
        # Inner dark speaker grille disc
        cyl_y_m(bm, sx, -0.059, -0.051, 0.078, radius=0.042, segs=14, mat_idx=2)
        # Center dust-cap dome / badge
        cyl_y_m(bm, sx, -0.062, -0.057, 0.078, radius=0.013, segs=10, mat_idx=6)
        # Horizontal protective grille bars across speaker
        for gz in (0.058, 0.078, 0.098):
            half_w = math.sqrt(max(0.0, 0.041**2 - (gz - 0.078)**2))
            if half_w > 0.008:
                box_m(bm, sx - half_w, sx + half_w, -0.061, -0.056, gz - 0.0018, gz + 0.0018, bevel_m=0.0, mat_idx=1)

    # Center analog frequency dial strip (#D8CFBA) in upper center (X: -0.054..0.054, Z: 0.126..0.150)
    box_m(bm, -0.056, 0.056, -0.061, -0.052, 0.124, 0.152, bevel_m=0.0, mat_idx=2)  # dark bezel
    box_m(bm, -0.051, 0.051, -0.0625, -0.058, 0.128, 0.148, bevel_m=0.0, mat_idx=3) # cream #D8CFBA strip
    # Subtle frequency tick marks & red tuning needle
    for tx in (-0.040, -0.024, -0.008, 0.008, 0.024, 0.040):
        box_m(bm, tx - 0.0008, tx + 0.0008, -0.0635, -0.061, 0.139, 0.146, bevel_m=0.0, mat_idx=2)
    box_m(bm, 0.011, 0.014, -0.0642, -0.0615, 0.129, 0.147, bevel_m=0.0, mat_idx=7)   # red needle

    # Recessed cassette deck door in center (X: -0.052..0.052, Z: 0.042..0.116)
    box_m(bm, -0.052, 0.052, -0.061, -0.052, 0.042, 0.116, bevel_m=0.0, mat_idx=1)   # door frame
    box_m(bm, -0.044, 0.044, -0.0625, -0.055, 0.054, 0.104, bevel_m=0.0, mat_idx=8) # dark deck window
    # Visible cassette tape spools & center bridge inside window
    for rx in (-0.018, 0.018):
        cyl_y_m(bm, rx, -0.064, -0.058, 0.079, radius=0.010, segs=10, mat_idx=3)
        cyl_y_m(bm, rx, -0.065, -0.060, 0.079, radius=0.004, segs=6, mat_idx=2)
    # Cassette label strip
    box_m(bm, -0.028, 0.028, -0.0635, -0.059, 0.060, 0.067, bevel_m=0.0, mat_idx=3)

    # 5 tactile piano-key transport buttons below cassette door (Play, Pause, FF, Rew, Stop/Eject)
    for idx in range(5):
        bx0 = -0.046 + idx * 0.019
        bx1 = bx0 + 0.015
        m_btn = 7 if idx == 0 else 6  # Red REC/PLAY accent or chrome/silver keys
        box_m(bm, bx0, bx1, -0.065, -0.053, 0.024, 0.036, bevel_m=0.0, mat_idx=m_btn)

    # Front tone/band rotary knobs & right-side Tuning/Volume knobs
    for kx in (-0.125, -0.088):
        cyl_y_m(bm, kx, -0.067, -0.054, 0.138, radius=0.009, segs=10, mat_idx=2)
        cyl_y_m(bm, kx, -0.069, -0.064, 0.138, radius=0.0065, segs=10, mat_idx=6)
    for kz in (0.128, 0.086):
        ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10, radius1=0.013, radius2=0.012, depth=0.014)
        rot = Matrix.Rotation(math.pi * 0.5, 4, "Y")
        for v in ret["verts"]:
            v.co = (rot @ v.co) + Vector((0.186, -0.010, kz))
        for f in {f for v in ret["verts"] for f in v.link_faces}:
            f.material_index = 2

    # Top carrying handle (Z: 0.170..0.210, total height = 0.21m)
    for hx in (-0.125, 0.125):
        box_m(bm, hx - 0.009, hx + 0.009, -0.012, 0.012, 0.170, 0.198, bevel_m=0.0, mat_idx=1)
    add_swept_tube(bm, [
        (Vector((-0.125, 0.0, 0.196)), 0.0075),
        (Vector((-0.105, 0.0, 0.203)), 0.0080),
        (Vector(( 0.000, 0.0, 0.204)), 0.0085),
        (Vector(( 0.105, 0.0, 0.203)), 0.0080),
        (Vector(( 0.125, 0.0, 0.196)), 0.0075),
    ], segs=6, mat_idx=1)

    # Telescopic chrome antenna on back-left top (swivel base + 2 stepped segments + tip ball)
    cyl_z_m(bm, -0.138, 0.044, 0.170, 0.184, 0.007, 0.006, segs=8, mat_idx=6)
    add_swept_tube(bm, [
        (Vector((-0.138, 0.044, 0.180)), 0.0045),
        (Vector((-0.102, 0.046, 0.245)), 0.0040),
    ], segs=6, mat_idx=6)
    add_swept_tube(bm, [
        (Vector((-0.102, 0.046, 0.245)), 0.0030),
        (Vector((-0.068, 0.048, 0.308)), 0.0025),
    ], segs=6, mat_idx=6)
    # Small antenna tip ball
    ret_b = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.0048)
    for v in ret_b["verts"]:
        v.co = v.co + Vector((-0.068, 0.048, 0.308))
    for f in {f for v in ret_b["verts"] for f in v.link_faces}:
        f.material_index = 6

    return bm


# =============================================================================
# 2. BUILD item_jam_dinding (~0.30m W x 0.11m D x 0.54m H, origin at back-center)
# =============================================================================
def build_jam_dinding(mats):
    bm = bmesh.new()

    # Dimensions: W=0.30 (X: -0.15..0.15), D=0.11 (Y: -0.11..0.00), H=0.54 (Z: -0.27..0.27)
    # Local origin (0, 0, 0) is at the exact BACK-CENTER of the clock (back face at Y=0.0)!
    # Front faces -Y.

    # Back panel (solid walnut-teak, Y: -0.014..0.000, X: -0.128..0.128, Z: -0.248..0.228)
    box_m(bm, -0.128, 0.128, -0.014, 0.000, -0.248, 0.228, bevel_m=0.0, mat_idx=0)

    # Left & Right cabinet side walls (Y: -0.095..0.000, tucked into crown & base)
    box_m(bm, -0.132, -0.108, -0.095, 0.000, -0.250, 0.230, bevel_m=0.0, mat_idx=0)
    box_m(bm,  0.108,  0.132, -0.095, 0.000, -0.250, 0.230, bevel_m=0.0, mat_idx=0)

    # Top & Bottom cabinet shelves + mid divider between dial & pendulum chamber
    box_m(bm, -0.132, 0.132, -0.095, 0.000,  0.202,  0.225, bevel_m=0.0, mat_idx=0)  # Top
    box_m(bm, -0.132, 0.132, -0.095, 0.000, -0.245, -0.222, bevel_m=0.0, mat_idx=0) # Bottom
    box_m(bm, -0.112, 0.112, -0.092, -0.010, -0.006, 0.014, bevel_m=0.0, mat_idx=0) # Mid divider

    # Dark recessed interior backing for lower pendulum chamber (Y: -0.018..-0.012)
    box_m(bm, -0.106, 0.106, -0.018, -0.012, -0.222, -0.006, bevel_m=0.0, mat_idx=9)

    # Stepped Javanese top crown / pediment (Z: 0.225..0.270, W up to 0.30m)
    box_m(bm, -0.150, 0.150, -0.110, 0.000, 0.225, 0.246, bevel_m=0.003, mat_idx=0)
    box_m(bm, -0.124, 0.124, -0.102, 0.000, 0.246, 0.262, bevel_m=0.003, mat_idx=0)
    box_m(bm, -0.082, 0.082, -0.096, 0.000, 0.262, 0.270, bevel_m=0.002, mat_idx=0)

    # Stepped bottom base molding (Z: -0.270..-0.245, W up to 0.30m)
    box_m(bm, -0.150, 0.150, -0.110, 0.000, -0.270, -0.245, bevel_m=0.003, mat_idx=0)

    # Front decorative side pilasters (left & right carved columns)
    for px in (-0.120, 0.120):
        box_m(bm, px - 0.014, px + 0.014, -0.106, -0.088, -0.238, 0.220, bevel_m=0.0, mat_idx=0)

    # --- UPPER DIAL CHAMBER (Center Z = +0.108) ---
    dial_z = 0.108
    # Wooden bezel frame around dial
    box_m(bm, -0.108, 0.108, -0.095, -0.075, 0.190, 0.204, bevel_m=0.0, mat_idx=0)
    box_m(bm, -0.108, 0.108, -0.095, -0.075, 0.014, 0.028, bevel_m=0.0, mat_idx=0)

    # Cream dial face (#E6DFCF)
    cyl_y_m(bm, 0.0, -0.078, -0.068, dial_z, radius=0.082, segs=18, mat_idx=4)
    # Brass dial bezel ring (#8C7244)
    add_torus_ring_y(bm, 0.0, -0.080, dial_z, major_r=0.083, minor_r=0.005, segs=18, tube_segs=4, mat_idx=5)

    # 12 dark hour tick marks around dial perimeter
    for h in range(12):
        ang = 2.0 * math.pi * h / 12.0
        tx = 0.068 * math.sin(ang)
        tz = dial_z + 0.068 * math.cos(ang)
        tick_r = 0.0045 if (h % 3 == 0) else 0.0030
        cyl_y_m(bm, tx, -0.080, -0.076, tz, radius=tick_r, segs=4, mat_idx=2)

    # Dark hour hand (~10 o'clock) & minute hand (~2 o'clock) + brass center pin
    for ang_deg, length, thick in [(305.0, 0.044, 0.0032), (55.0, 0.062, 0.0024)]:
        rad = math.radians(ang_deg)
        p0 = Vector((0.0, -0.081, dial_z))
        p1 = Vector((length * math.sin(rad), -0.081, dial_z + length * math.cos(rad)))
        diff = p1 - p0
        mid = (p0 + p1) * 0.5
        rot_m = diff.normalized().to_track_quat("Z", "Y").to_matrix()
        ret = bmesh.ops.create_cube(bm, size=1.0)
        for v in ret["verts"]:
            p = Vector((v.co.x * thick * 2.0, v.co.y * 0.0025, v.co.z * diff.length))
            v.co = (rot_m @ p) + mid
        for f in {f for v in ret["verts"] for f in v.link_faces}:
            f.material_index = 2
    cyl_y_m(bm, 0.0, -0.084, -0.078, dial_z, radius=0.005, segs=8, mat_idx=5)

    # --- LOWER PENDULUM CHAMBER (Z: -0.222..-0.006) ---
    # Framed wooden window border (open center so brass pendulum reads clearly!)
    box_m(bm, -0.108, -0.086, -0.102, -0.088, -0.224, -0.006, bevel_m=0.0, mat_idx=0)
    box_m(bm,  0.086,  0.108, -0.102, -0.088, -0.224, -0.006, bevel_m=0.0, mat_idx=0)
    box_m(bm, -0.088,  0.088, -0.102, -0.088, -0.022, -0.006, bevel_m=0.0, mat_idx=0)
    box_m(bm, -0.088,  0.088, -0.102, -0.088, -0.224, -0.208, bevel_m=0.0, mat_idx=0)

    # Brass pendulum rod & disc inside chamber (slightly angled ~4 deg for life!)
    swing = math.radians(4.0)
    pivot = Vector((0.0, -0.050, -0.008))
    bob_pos = pivot + Vector((0.155 * math.sin(swing), 0.0, -0.155 * math.cos(swing)))
    add_swept_tube(bm, [(pivot, 0.0032), (bob_pos, 0.0032)], segs=6, mat_idx=5)
    cyl_y_m(bm, bob_pos.x, bob_pos.y - 0.008, bob_pos.y + 0.008, bob_pos.z, radius=0.030, segs=14, bevel_m=0.0, mat_idx=5)

    return bm


# =============================================================================
# FINALIZATION, SHARED UV PACKING, VALIDATION & 1024px SHARED PBR BAKE
# =============================================================================
def finalize_mesh_obj(name, bm, mats, loc=(0.0, 0.0, 0.0)):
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
    return obj


def pack_shared_uvs(objs):
    """Unwrap and pack all objects together into one non-overlapping 0..1 UV atlas."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")


def validate_obj(obj):
    bm_v = bmesh.new()
    bm_v.from_mesh(obj.data)
    fix_all_island_normals(bm_v)
    bm_v.to_mesh(obj.data)
    nm = sum(1 for e in bm_v.edges if not e.is_manifold)
    tr = sum(len(f.verts) - 2 for f in bm_v.faces)
    isl, inv = kl._count_inverted_islands(bm_v)
    bm_v.free()
    obj.data.update()
    has_uv = len(obj.data.uv_layers) > 0
    print(f"  [PASS] {obj.name:20s} | tris={tr:4d} | non_man={nm} | inv_isl={inv} | uv={has_uv}")
    assert nm == 0 and inv == 0 and has_uv
    return tr


def bake_shared_pbr(objs, prefix, res=1024, samples=18):
    """Bake shared 1024px color, roughness, and normal maps across all objs."""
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

    # Collect unique materials across objects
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
    if bpy.app.version < (5, 0, 0):
        baked_mat.use_nodes = True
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


def setup_studio_render(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1000
    scene.render.resolution_y = 700
    scene.view_settings.view_transform = "Standard"
    w = scene.world or bpy.data.worlds.new("StudioWorld")
    scene.world = w
    if bpy.app.version < (5, 0, 0):
        w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs[1].default_value = 1.05
    for name, loc, energy in [
        ("Key", (-1.4, -1.8, 1.9), 95.0),
        ("Fill", (1.6, -1.2, 1.3), 45.0),
        ("Rim", (0.2, 1.4, 1.5), 35.0),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 1.4
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.24)) - Vector(loc)).to_track_quat("-Z", "Y")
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

    kl.reset_scene()
    mats = make_shared_materials()

    # Place side-by-side for baking & hero preview; origins remain local (bottom-center & back-center)
    radio = finalize_mesh_obj("item_radio_kaset", build_radio_kaset(mats), mats, loc=(-0.22, 0.0, 0.0))
    clock = finalize_mesh_obj("item_jam_dinding", build_jam_dinding(mats), mats, loc=(0.24, 0.055, 0.27))

    pack_shared_uvs([radio, clock])

    print("\n=== PROP JAM & RADIO 1996 VALIDATION ===")
    tot_tris = validate_obj(radio) + validate_obj(clock)
    print(f"  TOTAL TRIS = {tot_tris} (budget <= 3000)")
    assert tot_tris <= 3000, f"Total tris {tot_tris} exceeds 3000!"

    bake_shared_pbr([radio, clock], "prop_jam_radio_1996", res=1024, samples=18)

    bpy.ops.object.select_all(action="DESELECT")
    radio.select_set(True)
    clock.select_set(True)
    bpy.context.view_layer.objects.active = radio
    glb_path = os.path.join(MESH_DIR, "prop_jam_radio_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    print(f"Exported -> {glb_path}")

    # Render clean 3/4 hero preview showing both items side-by-side
    cam = setup_studio_render(bpy.context.scene)
    cam.location = Vector((0.56, -1.28, 0.44))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((0.02, 0.0, 0.25)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 48.0
    prev_path = os.path.join(PREV_DIR, "01_hero_34.png")
    bpy.context.scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered preview -> {prev_path}")


if __name__ == "__main__":
    main()
