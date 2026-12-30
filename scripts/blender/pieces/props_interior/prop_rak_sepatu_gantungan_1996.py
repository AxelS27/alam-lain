r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #18:
Rak Sepatu Jati & Gantungan Baju Berdiri (1996).

Exports 2 separate floor MeshParts in 1 Roblox-ready GLB (export_apply=False, each origin at bottom-center):
  build/meshes/prop_rak_sepatu_gantungan_1996_high.glb
    1. prop_rak_sepatu     (~0.78m W x 0.32m D x 0.64m H):
         3-tier slatted Javanese teak shoe rack with flared legs and side rails,
         plus 1 pair of vintage dark leather shoes (#2C221D) and 1 pair of
         classic Indonesian rubber sandal jepit resting neatly on the shelves.
    2. prop_gantungan_baju (~0.48m W x 0.48m D x 1.72m H):
         Classic standing wooden coat/hat rack (kapstok berdiri) with 4 splayed
         curved/stepped base feet, turned central wooden column with decorative
         ring collars, and 6 angled wooden/brass-tipped pegs near the top.

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_rak_sepatu_gantungan_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_rak_sepatu_gantungan_1996")


# =============================================================================
# GEOMETRY HELPERS (Closed Solids, Lathe Revolve, Flared Legs, Swept Tubes)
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


def add_lathe_solid(bm, profile_rz, segs=14, center_xy=(0.0, 0.0), mat_idx=0):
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


def add_flared_leg(bm, cx, cy, z0, z1, top_w, ankle_w, foot_w, mat_idx=0):
    """Tapered square Javanese leg with flared/beveled foot block."""
    z_foot_bot = z0 + 0.008
    z_foot_mid = z0 + 0.032
    z_ankle = z0 + 0.052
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


def add_lofted_prism(bm, sections, mat_idx=0):
    """Closed watertight loft through list of 3D vertex rings (all same vertex count)."""
    n = len(sections[0])
    rings = [[bm.verts.new(p) for p in ring] for ring in sections]
    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(n):
            inext = (i + 1) % n
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = mat_idx
            created.append(f)
    f0 = bm.faces.new(list(reversed(rings[0])))
    f1 = bm.faces.new(rings[-1])
    f0.material_index = mat_idx
    f1.material_index = mat_idx
    created.extend([f0, f1])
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
# MATERIALS (Locked Walnut-Teak Palette + Brass + Leather + Sandal Jepit)
# =============================================================================
def make_teak_material():
    m = bpy.data.materials.new("rak_teak_1996")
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
    mp.inputs["Scale"].default_value = (12.0, 12.0, 1.4)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.5
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 3.4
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


def make_shared_materials():
    m_teak = make_teak_material()  # 0: Locked walnut-teak (#3A261B, #563B2C, #684633)
    specs = [
        ("brass_old",     "#8C7244", 0.38, 0.80),  # 1: Brass peg tips / hardware
        ("leather_dark",  "#2C221D", 0.46, 0.0),   # 2: Vintage dark leather shoes
        ("shoe_sole",     "#1D1613", 0.78, 0.0),   # 3: Dark rubber/leather shoe sole
        ("sandal_cream",  "#DCD8CE", 0.74, 0.0),   # 4: Classic Swallow-style sandal jepit sole
        ("sandal_blue",   "#2A5780", 0.66, 0.0),   # 5: Classic blue rubber jepit strap & base trim
    ]
    mats = [m_teak]
    for name, hx, r, met in specs:
        m = kl.make_matte_material(f"rak_{name}", hx, roughness=r, metallic=met)
        m.diffuse_color = kl.hex_to_linear(hx)
        mats.append(m)
    return mats


# =============================================================================
# 1. BUILD PROP_RAK_SEPATU (~0.78m W x 0.32m D x 0.64m H)
# =============================================================================
def add_leather_shoe(bm, cx, cy, z_base, yaw_deg=0.0, mirror_x=1.0):
    """Closed-solid vintage 1996 dark leather shoe resting at z_base."""
    rot = Matrix.Rotation(math.radians(yaw_deg), 3, "Z")

    def _xform(pt):
        p = Vector((pt.x * mirror_x, pt.y, pt.z))
        return rot @ p + Vector((cx, cy, z_base))

    # Heel + sole silhouette (8-point oval/foot outline extruded from z=0 to z=0.014)
    # Local Y: -0.115 (heel) to +0.125 (toe)
    outline = [
        (-0.032, -0.112), ( 0.032, -0.112),
        ( 0.042, -0.040), ( 0.046,  0.042),
        ( 0.036,  0.105), ( 0.014,  0.126),
        (-0.018,  0.126), (-0.038,  0.095),
        (-0.044,  0.035), (-0.038, -0.042),
    ]
    sole_bot = [_xform(Vector((x, y, 0.000))) for x, y in outline]
    sole_top = [_xform(Vector((x, y, 0.014))) for x, y in outline]
    add_lofted_prism(bm, [sole_bot, sole_top], mat_idx=3)

    # Raised heel block under back half
    heel_outline = [
        (-0.030, -0.110), (0.030, -0.110),
        ( 0.034, -0.048), (-0.034, -0.048),
    ]
    add_lofted_prism(bm, [
        [_xform(Vector((x, y, 0.000))) for x, y in heel_outline],
        [_xform(Vector((x, y, 0.022))) for x, y in heel_outline],
    ], mat_idx=3)

    # Leather upper (lofted from sole top up to ankle collar & sloped toe box)
    upper_levels = [
        (0.013, 0.96, 1.00, 0.000),
        (0.036, 0.88, 0.95, 0.000),
        (0.056, 0.72, 0.65, -0.018),
        (0.078, 0.56, 0.34, -0.048),
    ]
    sections = []
    for z, sx, sy, y_shift in upper_levels:
        ring = []
        for ox, oy in outline:
            # Keep heel anchored, pull front back to form vamp/ankle collar
            ny = oy * sy + y_shift
            if oy > 0.03 and z > 0.040:
                ny = min(ny, 0.022)
            ring.append(_xform(Vector((ox * sx, ny, z))))
        sections.append(ring)
    add_lofted_prism(bm, sections, mat_idx=2)


def add_sandal_jepit(bm, cx, cy, z_base, yaw_deg=0.0, mirror_x=1.0):
    """Closed-solid classic Indonesian rubber sandal jepit (Swallow-style flip-flop)."""
    rot = Matrix.Rotation(math.radians(yaw_deg), 3, "Z")

    def _xform(pt):
        p = Vector((pt.x * mirror_x, pt.y, pt.z))
        return rot @ p + Vector((cx, cy, z_base))

    outline = [
        (-0.034, -0.115), ( 0.034, -0.115),
        ( 0.044, -0.035), ( 0.048,  0.048),
        ( 0.036,  0.106), ( 0.012,  0.122),
        (-0.020,  0.122), (-0.040,  0.092),
        (-0.045,  0.038), (-0.038, -0.038),
    ]
    # Bottom blue rubber layer (0..0.005)
    add_lofted_prism(bm, [
        [_xform(Vector((x, y, 0.000))) for x, y in outline],
        [_xform(Vector((x, y, 0.005))) for x, y in outline],
    ], mat_idx=5)
    # Top cream rubber footbed (0.005..0.014)
    add_lofted_prism(bm, [
        [_xform(Vector((x, y, 0.005))) for x, y in outline],
        [_xform(Vector((x, y, 0.014))) for x, y in outline],
    ], mat_idx=4)

    # Y-shaped rubber strap (two curved tubes meeting at toe post)
    toe_post = _xform(Vector((0.006, 0.072, 0.013)))
    bridge_pt = _xform(Vector((0.006, 0.064, 0.036)))
    left_anchor = _xform(Vector((-0.038, -0.010, 0.013)))
    right_anchor = _xform(Vector((0.040, -0.015, 0.013)))
    left_mid = _xform(Vector((-0.020, 0.030, 0.034)))
    right_mid = _xform(Vector((0.028, 0.028, 0.034)))

    add_swept_tube(bm, [
        (left_anchor, 0.0055),
        (left_mid, 0.0060),
        (bridge_pt, 0.0060),
        (toe_post, 0.0050),
    ], segs=6, mat_idx=5)
    add_swept_tube(bm, [
        (right_anchor, 0.0055),
        (right_mid, 0.0060),
        (bridge_pt, 0.0055),
    ], segs=6, mat_idx=5)


def build_rak_sepatu():
    """3-tier slatted Javanese teak shoe rack (~0.78m W x 0.32m D x 0.64m H)."""
    bm = bmesh.new()
    w, d, h = 0.78, 0.32, 0.64
    hw, hd = w * 0.5, d * 0.5

    leg_top = 0.036
    leg_ankle = 0.026
    leg_foot = 0.034
    lx = hw - leg_top * 0.5 - 0.008
    ly = hd - leg_top * 0.5 - 0.008

    # 4 flared Javanese teak corner legs
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_flared_leg(bm, sx * lx, sy * ly, 0.0, h, leg_top, leg_ankle, leg_foot, mat_idx=0)

    # Top back-rail & side cap rails (subtle Javanese gallery rim)
    box_m(bm, -lx + 0.016, lx - 0.016, ly - 0.010, ly + 0.010, h - 0.048, h - 0.006, bevel_m=0.0015, mat_idx=0)

    # 3 slatted tiers: bottom (0.12m), middle (0.34m), top (0.56m)
    tier_zs = [0.12, 0.34, 0.56]
    slat_count = 5
    slat_t = 0.011
    slat_w = 0.034
    rail_h = 0.024
    rail_t = 0.018

    for tz in tier_zs:
        # Front & back apron rails
        box_m(bm, -lx + 0.014, lx - 0.014, -ly - rail_t * 0.45, -ly + rail_t * 0.55, tz - rail_h, tz, bevel_m=0.0015, mat_idx=0)
        box_m(bm, -lx + 0.014, lx - 0.014,  ly - rail_t * 0.55,  ly + rail_t * 0.45, tz - rail_h, tz, bevel_m=0.0015, mat_idx=0)
        # Left & right side rails
        for sx in (-1, 1):
            cx = sx * lx
            box_m(bm, cx - rail_t * 0.5, cx + rail_t * 0.5, -ly + 0.014, ly - 0.014, tz - rail_h, tz, bevel_m=0.0015, mat_idx=0)

        # 5 longitudinal teak slats per tier
        span_y = (ly - 0.022) * 2.0
        for i in range(slat_count):
            frac = i / (slat_count - 1) - 0.5
            sy_c = frac * (span_y - slat_w)
            box_m(bm, -lx + 0.012, lx - 0.012, sy_c - slat_w * 0.5, sy_c + slat_w * 0.5, tz - slat_t, tz, bevel_m=0.0, mat_idx=0)

    # Rest 1 pair of vintage dark leather shoes neatly on the top shelf (z = 0.56m)
    add_leather_shoe(bm, -0.18, 0.01, 0.56, yaw_deg=6.0, mirror_x=1.0)
    add_leather_shoe(bm, -0.05, -0.01, 0.56, yaw_deg=-4.0, mirror_x=-1.0)

    # Rest 1 pair of classic Indonesian sandal jepit neatly on the middle shelf (z = 0.34m)
    add_sandal_jepit(bm, 0.09, 0.01, 0.34, yaw_deg=-8.0, mirror_x=1.0)
    add_sandal_jepit(bm, 0.22, -0.01, 0.34, yaw_deg=5.0, mirror_x=-1.0)

    return bm


# =============================================================================
# 2. BUILD PROP_GANTUNGAN_BAJU (~0.48m W x 0.48m D x 1.72m H)
# =============================================================================
def build_gantungan_baju():
    """Classic standing wooden coat/hat rack (kapstok berdiri, ~0.48 x 0.48 x 1.72m)."""
    bm = bmesh.new()

    # Turned central wooden column with decorative ring collars (z=0.14 to 1.72m)
    col_profile = [
        (0.036, 0.140),
        (0.044, 0.175),
        (0.044, 0.230),  # Base hub
        (0.032, 0.255),
        (0.040, 0.270),  # Lower decorative collar
        (0.029, 0.285),
        (0.026, 0.900),
        (0.034, 0.920),  # Mid-shaft turned ring
        (0.025, 0.940),
        (0.023, 1.410),
        (0.033, 1.430),  # Lower peg-tier collar
        (0.027, 1.450),
        (0.027, 1.500),
        (0.034, 1.520),  # Upper peg-tier collar
        (0.026, 1.540),
        (0.026, 1.600),
        (0.032, 1.625),  # Crown collar
        (0.018, 1.645),
        (0.028, 1.685),  # Turned finial knob
        (0.014, 1.714),
        (0.004, 1.720),
    ]
    add_lathe_solid(bm, col_profile, segs=14, center_xy=(0.0, 0.0), mat_idx=0)

    # 4 splayed curved/stepped base feet (spanning ~0.48m x 0.48m)
    for i in range(4):
        ang = math.radians(45.0 + i * 90.0)
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca  # tangent vector for width

        # Curved foot spine: (radial_dist, z, half_width, half_height)
        foot_pts = [
            (0.030, 0.205, 0.017, 0.020),
            (0.095, 0.172, 0.016, 0.018),
            (0.165, 0.105, 0.015, 0.017),
            (0.215, 0.036, 0.016, 0.015),
            (0.234, 0.018, 0.020, 0.012),
        ]
        sections = []
        for r, z, hw, hh in foot_pts:
            cx, cy = ca * r, sa * r
            ring = [
                Vector((cx - tx * hw, cy - ty * hw, z - hh)),
                Vector((cx + tx * hw, cy + ty * hw, z - hh)),
                Vector((cx + tx * hw, cy + ty * hw, z + hh)),
                Vector((cx - tx * hw, cy - ty * hw, z + hh)),
            ]
            sections.append(ring)
        # Flat stepped floor pad at z=0.000..0.018
        pad_r = 0.234
        pcx, pcy = ca * pad_r, sa * pad_r
        phw = 0.022
        sections.append([
            Vector((pcx - tx * phw - ca * 0.018, pcy - ty * phw - sa * 0.018, 0.000)),
            Vector((pcx + tx * phw - ca * 0.018, pcy + ty * phw - sa * 0.018, 0.000)),
            Vector((pcx + tx * phw + ca * 0.018, pcy + ty * phw + sa * 0.018, 0.000)),
            Vector((pcx - tx * phw + ca * 0.018, pcy - ty * phw + sa * 0.018, 0.000)),
        ])
        add_lofted_prism(bm, sections, mat_idx=0)

    # 6 angled wooden/brass-tipped pegs near the top (2 staggered tiers of 3 pegs)
    peg_specs = [
        (1.475,   0.0), (1.475, 120.0), (1.475, 240.0),
        (1.570,  60.0), (1.570, 180.0), (1.570, 300.0),
    ]
    for pz, deg in peg_specs:
        ang = math.radians(deg)
        dir_v = Vector((math.cos(ang), math.sin(ang), 0.72)).normalized()
        p0 = Vector((math.cos(ang) * 0.020, math.sin(ang) * 0.020, pz))
        p1 = p0 + dir_v * 0.065
        p2 = p0 + dir_v * 0.125
        p3 = p0 + dir_v * 0.145
        p4 = p0 + dir_v * 0.156

        # Wooden peg shaft
        add_swept_tube(bm, [
            (p0, 0.0115),
            (p1, 0.0095),
            (p2, 0.0080),
        ], segs=8, mat_idx=0)
        # Brass ferrule + knob tip
        add_swept_tube(bm, [
            (p2, 0.0085),
            (p3, 0.0130),
            (p4, 0.0065),
        ], segs=8, mat_idx=1)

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
    print(f"  [PASS] {obj.name:22s} | tris={tr:4d} | non_man={nm} | inv_isl={inv} | uv={has_uv}")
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
    scene.cycles.samples = 28
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1000
    scene.render.resolution_y = 750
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
        ("Key", (-2.2, -2.6, 2.8), 130.0),
        ("Fill", (2.4, -1.6, 1.8), 55.0),
        ("Rim", (0.0, 2.2, 2.0), 40.0),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 2.0
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.72)) - Vector(loc)).to_track_quat("-Z", "Y")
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

    # Place side-by-side on floor; origins remain local bottom-center (0, 0, 0)
    rak = finalize_mesh_obj("prop_rak_sepatu", build_rak_sepatu(), mats, loc=(-0.46, 0.0, 0.0))
    gantungan = finalize_mesh_obj("prop_gantungan_baju", build_gantungan_baju(), mats, loc=(0.44, 0.0, 0.0))

    pack_shared_uvs([rak, gantungan])

    print("\n=== PROP RAK SEPATU & GANTUNGAN BAJU 1996 VALIDATION ===")
    tot_tris = validate_obj(rak) + validate_obj(gantungan)
    print(f"  TOTAL TRIS = {tot_tris} (budget <= 3500)")
    assert tot_tris <= 3500, f"Total tris {tot_tris} exceeds 3500!"

    bake_shared_pbr([rak, gantungan], "prop_rak_sepatu_gantungan_1996", res=1024, samples=18)

    bpy.ops.object.select_all(action="DESELECT")
    rak.select_set(True)
    gantungan.select_set(True)
    bpy.context.view_layer.objects.active = rak
    glb_path = os.path.join(MESH_DIR, "prop_rak_sepatu_gantungan_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    print(f"Exported GLB -> {glb_path}")

    # Render clean 3/4 hero preview showing both items side-by-side
    cam = setup_studio_render(bpy.context.scene)
    cam.location = Vector((1.65, -3.35, 1.58))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((0.0, 0.0, 0.84)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 42.0
    prev_path = os.path.join(PREV_DIR, "01_hero_34.png")
    bpy.context.scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered preview -> {prev_path}")


if __name__ == "__main__":
    main()
