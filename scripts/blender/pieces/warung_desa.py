"""Desa Wening — 03. Warung Desa (Early 2000s Rural Central Java Roadside Stall).

Reference: docs/concept/ref_3d_warung_pos_ronda.jpg (left side)
Budget: <= 4,500 tris combined (Hero Landmark tier, docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)

Key fidelity features vs ref_3d_warung_pos_ronda.jpg:
- Exact height ratios matched to reference (ground->counter 25%, etalase 48%,
  front awning eave 55%, main roof eave 68%, ridge 100%, total ~15.4 studs tall).
- ONLY TWO (2) front awning corner posts (zero center post blocking etalase/bench).
- True closed watertight sinusoidal corrugated tin awnings (front + left side)
  with directional down-slope warm orange-brown rust streaks on dull zinc.
- Mitered vertical wooden planks on ALL walls AND left/right gable triangles.
- Crystal-clear separate glass mesh (warung_desa_glass, low alpha, no white frost)
  so all 8 snack jars, 1 tan cup, and 10 bottles read sharply inside the etalase.
- Right side behind counter left open as an enterable doorway for Roblox gameplay.
- Two splayed A-frame wooden benches with zero post collision, flush on Z = 0.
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
# Exact Reference Dimensions (in Roblox studs; front faces -Y, left is -X)
# ---------------------------------------------------------------------------
CABIN_HALF_X = 6.50        # 13.0 studs wide main cabin
CABIN_HALF_Y = 4.20        # 8.4 studs deep main cabin

ROOF_HALF_X = 7.60         # 15.2 studs wide main clay-tile roof (1.1 overhang/side)
ROOF_HALF_Y = 5.70         # 11.4 studs deep main roof (1.5 overhang front/back)
EAVE_Z = 10.45             # Main roof outer eave height at abs(Y) = ROOF_HALF_Y
RIDGE_Z = 15.40            # Main roof ridge apex (~41 deg slope, W:slant = 2.01:1)

COUNTER_Z = 3.75           # Counter top surface (24.4% of ridge height)
COUNTER_THICK = 0.25
ETALASE_TOP_Z = 7.35       # Glass cabinet top (47.7% of ridge height)

# Front corrugated tin awning (tucked snugly under main roof front eave)
F_AWN_Y_TOP = -5.20
F_AWN_Z_TOP = 10.22
F_AWN_Y_BOT = -9.05
F_AWN_Z_BOT = 8.50
F_AWN_HALF_X = 7.52

# Left side corrugated tin awning (tucked under left gable horizontal tie-beam)
L_AWN_X_TOP = -6.58
L_AWN_Z_TOP = 10.20
L_AWN_X_BOT = -9.95
L_AWN_Z_BOT = 8.55
L_AWN_Y_FRONT = -4.55
L_AWN_Y_BACK = 4.15


def roof_plane_z(abs_y: float) -> float:
    """Height of main roof underside plane at given abs(Y) in studs."""
    return RIDGE_Z - (RIDGE_Z - EAVE_Z) * (abs_y / ROOF_HALF_Y)


def f_awn_z(y: float) -> float:
    t = (y - F_AWN_Y_TOP) / (F_AWN_Y_BOT - F_AWN_Y_TOP)
    return F_AWN_Z_TOP + t * (F_AWN_Z_BOT - F_AWN_Z_TOP)


def l_awn_z(x: float) -> float:
    t = (x - L_AWN_X_TOP) / (L_AWN_X_BOT - L_AWN_X_TOP)
    return L_AWN_Z_TOP + t * (L_AWN_Z_BOT - L_AWN_Z_TOP)


# ---------------------------------------------------------------------------
# Custom Closed-Solid BMesh Helpers
# ---------------------------------------------------------------------------
def add_mitered_gable_plank(
    bm: bmesh.types.BMesh,
    x_center: float,
    thick_x: float,
    y0: float,
    y1: float,
    z_bot: float,
    z_margin: float = 0.14,
    mat_index: int = 0,
):
    """Add a closed 6-face (or 7-face peak) vertical plank clipped tightly under main roof."""
    x0 = (x_center - thick_x * 0.5) * STUD
    x1 = (x_center + thick_x * 0.5) * STUD
    zb = z_bot * STUD

    # If plank straddles the ridge Y = 0, include apex vertex for crisp peak fit
    if y0 < 0.0 < y1:
        profile_yz = [
            (y0, z_bot),
            (y1, z_bot),
            (y1, max(z_bot + 0.05, roof_plane_z(abs(y1)) - z_margin)),
            (0.0, max(z_bot + 0.05, roof_plane_z(0.0) - z_margin)),
            (y0, max(z_bot + 0.05, roof_plane_z(abs(y0)) - z_margin)),
        ]
    else:
        profile_yz = [
            (y0, z_bot),
            (y1, z_bot),
            (y1, max(z_bot + 0.05, roof_plane_z(abs(y1)) - z_margin)),
            (y0, max(z_bot + 0.05, roof_plane_z(abs(y0)) - z_margin)),
        ]

    front_v = [bm.verts.new((x0, py * STUD, pz * STUD)) for py, pz in profile_yz]
    back_v = [bm.verts.new((x1, py * STUD, pz * STUD)) for py, pz in profile_yz]
    n = len(profile_yz)
    faces = [
        bm.faces.new(front_v[::-1]),
        bm.faces.new(back_v),
    ]
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new([front_v[i], front_v[j], back_v[j], back_v[i]]))
    for f in faces:
        f.material_index = mat_index


def add_corrugated_sheet_front(
    bm: bmesh.types.BMesh,
    x_min: float,
    x_max: float,
    y_top: float,
    z_top: float,
    y_bot: float,
    z_bot: float,
    waves: int = 24,
    amp: float = 0.085,
    thick: float = 0.065,
    mat_index: int = 0,
):
    """Build a closed watertight corrugated tin sheet sloping along -Y (front awning)."""
    # 2 samples per wave crest/trough gives crisp zig-zag wave silhouette at minimal tris
    stations = waves * 2 + 1
    dx = (x_max - x_min) / (stations - 1)
    dy = y_bot - y_top
    dz = z_bot - z_top
    length = math.hypot(dy, dz)
    # Normal pointing up-forward (+Z, -Y)
    ny = -dz / length
    nz = dy / length
    if nz < 0:
        ny, nz = -ny, -nz

    top_upper, top_lower = [], []
    bot_upper, bot_lower = [], []
    for i in range(stations):
        x = (x_min + i * dx) * STUD
        off = amp if (i % 2 == 0) else -amp
        u_off = (off + thick * 0.5) * STUD
        l_off = (off - thick * 0.5) * STUD
        top_upper.append(bm.verts.new((x, y_top * STUD + ny * u_off, z_top * STUD + nz * u_off)))
        top_lower.append(bm.verts.new((x, y_top * STUD + ny * l_off, z_top * STUD + nz * l_off)))
        bot_upper.append(bm.verts.new((x, y_bot * STUD + ny * u_off, z_bot * STUD + nz * u_off)))
        bot_lower.append(bm.verts.new((x, y_bot * STUD + ny * l_off, z_bot * STUD + nz * l_off)))

    faces = []
    for i in range(stations - 1):
        # Upper face, lower face, front eave lip cap, back top lip cap
        faces.append(bm.faces.new([top_upper[i], bot_upper[i], bot_upper[i + 1], top_upper[i + 1]]))
        faces.append(bm.faces.new([top_lower[i + 1], bot_lower[i + 1], bot_lower[i], top_lower[i]]))
        faces.append(bm.faces.new([bot_upper[i], bot_lower[i], bot_lower[i + 1], bot_upper[i + 1]]))
        faces.append(bm.faces.new([top_upper[i + 1], top_lower[i + 1], top_lower[i], top_upper[i]]))
    # Left & right end caps
    faces.append(bm.faces.new([top_upper[0], top_lower[0], bot_lower[0], bot_upper[0]]))
    faces.append(bm.faces.new([bot_upper[-1], bot_lower[-1], top_lower[-1], top_upper[-1]]))
    for f in faces:
        f.material_index = mat_index


def add_corrugated_sheet_left(
    bm: bmesh.types.BMesh,
    y_min: float,
    y_max: float,
    x_top: float,
    z_top: float,
    x_bot: float,
    z_bot: float,
    waves: int = 15,
    amp: float = 0.085,
    thick: float = 0.065,
    mat_index: int = 0,
):
    """Build a closed watertight corrugated tin sheet sloping along -X (left side awning)."""
    stations = waves * 2 + 1
    dy = (y_max - y_min) / (stations - 1)
    dx = x_bot - x_top
    dz = z_bot - z_top
    length = math.hypot(dx, dz)
    nx = -dz / length
    nz = dx / length
    if nz < 0:
        nx, nz = -nx, -nz

    top_upper, top_lower = [], []
    bot_upper, bot_lower = [], []
    for i in range(stations):
        y = (y_min + i * dy) * STUD
        off = amp if (i % 2 == 0) else -amp
        u_off = (off + thick * 0.5) * STUD
        l_off = (off - thick * 0.5) * STUD
        top_upper.append(bm.verts.new((x_top * STUD + nx * u_off, y, z_top * STUD + nz * u_off)))
        top_lower.append(bm.verts.new((x_top * STUD + nx * l_off, y, z_top * STUD + nz * l_off)))
        bot_upper.append(bm.verts.new((x_bot * STUD + nx * u_off, y, z_bot * STUD + nz * u_off)))
        bot_lower.append(bm.verts.new((x_bot * STUD + nx * l_off, y, z_bot * STUD + nz * l_off)))

    faces = []
    for i in range(stations - 1):
        faces.append(bm.faces.new([top_upper[i + 1], bot_upper[i + 1], bot_upper[i], top_upper[i]]))
        faces.append(bm.faces.new([top_lower[i], bot_lower[i], bot_lower[i + 1], top_lower[i + 1]]))
        faces.append(bm.faces.new([bot_upper[i + 1], bot_lower[i + 1], bot_lower[i], bot_upper[i]]))
        faces.append(bm.faces.new([top_upper[i], top_lower[i], top_lower[i + 1], top_upper[i + 1]]))
    faces.append(bm.faces.new([bot_upper[0], bot_lower[0], top_lower[0], top_upper[0]]))
    faces.append(bm.faces.new([top_upper[-1], top_lower[-1], bot_lower[-1], bot_upper[-1]]))
    for f in faces:
        f.material_index = mat_index


def add_tapered_cyl(
    bm: bmesh.types.BMesh,
    r_bot: float,
    r_top: float,
    h: float,
    center: tuple[float, float, float],
    segs: int = 8,
    mat_index: int = 0,
):
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r_bot * STUD,
        radius2=r_top * STUD,
        depth=h * STUD,
    )
    cx, cy, cz = (c * STUD for c in center)
    for v in ret["verts"]:
        v.co += Vector((cx, cy, cz))
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = mat_index


def add_jar(bm, x, y, z_base, rad, h, body_mat, lid_mat, fill_mat=None, fill_ratio=0.0):
    """Low-poly detailed cylindrical Javanese warung snack jar (toples)."""
    if fill_mat is not None and fill_ratio > 0.05:
        fh = h * fill_ratio
        uh = h - fh
        kl.add_cyl(bm, rad, fh, (x, y, z_base + fh * 0.5), segs=7, mat_index=fill_mat)
        kl.add_cyl(bm, rad * 0.985, uh, (x, y, z_base + fh + uh * 0.5), segs=7, mat_index=body_mat)
    else:
        kl.add_cyl(bm, rad, h, (x, y, z_base + h * 0.5), segs=8, mat_index=body_mat)
    kl.add_cyl(bm, rad * 0.80, 0.20, (x, y, z_base + h + 0.09), segs=7, mat_index=lid_mat)


def add_bottle(bm, x, y, z_base, rad, h_body, h_neck, body_mat, cap_mat):
    """Low-poly glass bottle with crisp tapered shoulder/neck & cap."""
    kl.add_cyl(bm, rad, h_body, (x, y, z_base + h_body * 0.5), segs=7, mat_index=body_mat)
    add_tapered_cyl(bm, rad, rad * 0.42, h_neck,
                    (x, y, z_base + h_body + h_neck * 0.5), segs=6, mat_index=body_mat)
    kl.add_cyl(bm, rad * 0.48, 0.14,
               (x, y, z_base + h_body + h_neck + 0.06), segs=6, mat_index=cap_mat)


def add_bench(bm, cx, cy, length, width, height, along_x: bool, mat_top: int, mat_leg: int):
    """Weathered splayed A-frame wooden bench flush on Z = 0."""
    top_t = 0.22
    leg_w = 0.24
    splay_top = width * 0.30
    splay_bot = width * 0.52
    rung_z = 0.68
    inset = length * 0.39

    if along_x:
        kl.add_box(bm, (length, width, top_t), (cx, cy, height - top_t * 0.5), mat_index=mat_top)
        for sx in (-inset, inset):
            lx = cx + sx
            kl.add_beam(bm, (lx, cy - splay_bot, 0.0), (lx, cy - splay_top, height - top_t * 0.6),
                        leg_w, leg_w, mat_index=mat_leg)
            kl.add_beam(bm, (lx, cy + splay_bot, 0.0), (lx, cy + splay_top, height - top_t * 0.6),
                        leg_w, leg_w, mat_index=mat_leg)
            t_r = rung_z / (height - top_t * 0.6)
            ry = splay_bot + t_r * (splay_top - splay_bot)
            kl.add_box(bm, (0.18, ry * 2.0, 0.18), (lx, cy, rung_z), mat_index=mat_leg)
        kl.add_box(bm, (inset * 2.0, 0.18, 0.18), (cx, cy, rung_z), mat_index=mat_leg)
    else:
        kl.add_box(bm, (width, length, top_t), (cx, cy, height - top_t * 0.5), mat_index=mat_top)
        for sy in (-inset, inset):
            ly = cy + sy
            kl.add_beam(bm, (cx - splay_bot, ly, 0.0), (cx - splay_top, ly, height - top_t * 0.6),
                        leg_w, leg_w, mat_index=mat_leg)
            kl.add_beam(bm, (cx + splay_bot, ly, 0.0), (cx + splay_top, ly, height - top_t * 0.6),
                        leg_w, leg_w, mat_index=mat_leg)
            t_r = rung_z / (height - top_t * 0.6)
            rx = splay_bot + t_r * (splay_top - splay_bot)
            kl.add_box(bm, (rx * 2.0, 0.18, 0.18), (cx, ly, rung_z), mat_index=mat_leg)
        kl.add_box(bm, (0.18, inset * 2.0, 0.18), (cx, cy, rung_z), mat_index=mat_leg)


# ---------------------------------------------------------------------------
# Procedural Reference-Sampled Materials (Linear RGB via kl.hex_to_linear!)
# ---------------------------------------------------------------------------
def _wire_ao_tint(nt, color_socket, ao_dist_m=0.28, ao_strength=0.34):
    """Multiply subtle local crevice AO into albedo for crisp plank & tile seams."""
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = True
    ao.inputs["Distance"].default_value = ao_dist_m

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(color_socket, mix.inputs[6])
    nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    return mix.outputs[2]


def make_terracotta_mat(name: str, is_ridge: bool = False):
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
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    # Individual clay tile grid pattern (Brick texture on X & Y in meters)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 4.4 if not is_ridge else 2.6
    brick.inputs["Mortar Size"].default_value = 0.044
    brick.inputs["Mortar Smooth"].default_value = 0.32
    brick.inputs["Bias"].default_value = 0.0
    brick.inputs["Brick Width"].default_value = 0.92
    brick.inputs["Row Height"].default_value = 0.85
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#C48455" if not is_ridge else "#C6936B")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#9C6139" if not is_ridge else "#A8744E")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#57351F")
    nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])

    # Warm organic clay soot/weathering variation
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 2.4
    n1.inputs["Detail"].default_value = 6.0
    n1.inputs["Roughness"].default_value = 0.68
    nt.links.new(mp.outputs["Vector"], n1.inputs["Vector"])

    ramp_w = nt.nodes.new("ShaderNodeValToRGB")
    ramp_w.color_ramp.elements[0].position = 0.28
    ramp_w.color_ramp.elements[0].color = kl.hex_to_linear("#7D4F30")
    ramp_w.color_ramp.elements[1].position = 0.72
    ramp_w.color_ramp.elements[1].color = kl.hex_to_linear("#DCBA9B")
    nt.links.new(n1.outputs["Fac"], ramp_w.inputs["Fac"])

    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "RGBA"
    mix_c.blend_type = "MULTIPLY"
    mix_c.inputs["Factor"].default_value = 0.42
    nt.links.new(brick.outputs["Color"], mix_c.inputs[6])
    nt.links.new(ramp_w.outputs["Color"], mix_c.inputs[7])

    # Subtle scallop wave along X for curved genteng kodok relief
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 4.4 if not is_ridge else 2.6
    wave.inputs["Distortion"].default_value = 0.6
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])

    # Fine clay micro-grain
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 28.0
    n2.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], n2.inputs["Vector"])

    # Combine brick mortar + scallop + micro-grain into bump
    m_b1 = nt.nodes.new("ShaderNodeMath")
    m_b1.operation = "MULTIPLY_ADD"
    m_b1.inputs[1].default_value = 0.45
    nt.links.new(wave.outputs["Fac"], m_b1.inputs[0])
    nt.links.new(n2.outputs["Fac"], m_b1.inputs[2])

    m_b2 = nt.nodes.new("ShaderNodeMath")
    m_b2.operation = "SUBTRACT"
    nt.links.new(m_b1.outputs["Value"], m_b2.inputs[0])
    nt.links.new(brick.outputs["Fac"], m_b2.inputs[1])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.62 if not is_ridge else 0.40
    bump.inputs["Distance"].default_value = 0.028
    nt.links.new(m_b2.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Strictly matte clay roughness 0.87..0.95
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.2
    mr.inputs["From Max"].default_value = 0.8
    mr.inputs["To Min"].default_value = 0.86
    mr.inputs["To Max"].default_value = 0.95
    nt.links.new(n1.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    ao_col = _wire_ao_tint(nt, mix_c.outputs[2], ao_dist_m=0.22, ao_strength=0.38)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    return mat


def make_wood_mat(name: str, hex_a: str, hex_b: str, hex_dark: str, grain_scale=(14.0, 14.0, 1.8), plank_jitter: bool = True):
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
    mp.inputs["Scale"].default_value = grain_scale
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    n_grain = nt.nodes.new("ShaderNodeTexNoise")
    n_grain.inputs["Scale"].default_value = 3.2
    n_grain.inputs["Detail"].default_value = 7.0
    n_grain.inputs["Roughness"].default_value = 0.68
    n_grain.inputs["Distortion"].default_value = 0.35
    nt.links.new(mp.outputs["Vector"], n_grain.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e0 = ramp.color_ramp.elements[0]
    e_end = ramp.color_ramp.elements[1]
    e0.position = 0.25
    e0.color = kl.hex_to_linear(hex_dark)
    e_end.position = 0.80
    e_end.color = kl.hex_to_linear(hex_a)
    e1 = ramp.color_ramp.elements.new(0.53)
    e1.color = kl.hex_to_linear(hex_b)
    nt.links.new(n_grain.outputs["Fac"], ramp.inputs["Fac"])

    col_out = ramp.outputs["Color"]

    if plank_jitter:
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 5.5
        vor.inputs["Randomness"].default_value = 0.15
        mp_p = nt.nodes.new("ShaderNodeMapping")
        mp_p.inputs["Scale"].default_value = (1.0, 1.0, 0.05)
        nt.links.new(tc.outputs["Object"], mp_p.inputs["Vector"])
        nt.links.new(mp_p.outputs["Vector"], vor.inputs["Vector"])

        r_p = nt.nodes.new("ShaderNodeValToRGB")
        r_p.color_ramp.elements[0].position = 0.0
        r_p.color_ramp.elements[0].color = (0.78, 0.76, 0.74, 1.0)
        r_p.color_ramp.elements[1].position = 1.0
        r_p.color_ramp.elements[1].color = (1.12, 1.10, 1.07, 1.0)
        nt.links.new(vor.outputs["Color"], r_p.inputs["Fac"])

        mix_p = nt.nodes.new("ShaderNodeMix")
        mix_p.data_type = "RGBA"
        mix_p.blend_type = "MULTIPLY"
        mix_p.inputs["Factor"].default_value = 0.65
        nt.links.new(col_out, mix_p.inputs[6])
        nt.links.new(r_p.outputs["Color"], mix_p.inputs[7])
        col_out = mix_p.outputs[2]

    # Broad damp weathering near bottom of walls
    n_broad = nt.nodes.new("ShaderNodeTexNoise")
    n_broad.inputs["Scale"].default_value = 1.3
    n_broad.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], n_broad.inputs["Vector"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.86
    mr.inputs["To Max"].default_value = 0.95
    nt.links.new(n_grain.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n_grain.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    ao_col = _wire_ao_tint(nt, col_out, ao_dist_m=0.30, ao_strength=0.40)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    return mat


def make_rusted_tin_mat(name: str, slope_axis: str = "Y"):
    """Weathered warm zinc with bold orange-brown rust bands matching ref_3d_warung_pos_ronda.jpg.

    Reference spatial pattern:
    - Front awning (slope along Y, varies across X in meters [-2.1..+2.1]):
      zinc far-left -> BOLD rust left-center -> zinc + thin streaks mid -> BOLD rust right side!
    - Left awning (slope along X, varies across Y in meters [-1.3..+1.2]):
      zinc + streaks front -> BOLD rust mid/back -> weathered zinc back edge!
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

    # Spatial band guide matching exact reference rust zone layout (0 = rusty, 1 = zinc)
    band_mr = nt.nodes.new("ShaderNodeMapRange")
    band_ramp = nt.nodes.new("ShaderNodeValToRGB")
    # Helper: grab endpoints BEFORE calling .new() because Blender keeps ColorRamp sorted!
    def set_ramp_stops(cr, stops):
        cr.elements[0].position = stops[0][0]
        cr.elements[0].color = stops[0][1]
        cr.elements[1].position = stops[-1][0]
        cr.elements[1].color = stops[-1][1]
        for pos, col in stops[1:-1]:
            el = cr.elements.new(pos)
            el.color = col

    if slope_axis == "Y":
        # X in meters: -F_AWN_HALF_X*0.28 (-2.11) to +2.11 (matches ref front awning rust bands!)
        band_mr.inputs["From Min"].default_value = -F_AWN_HALF_X * STUD
        band_mr.inputs["From Max"].default_value = F_AWN_HALF_X * STUD
        nt.links.new(sep.outputs["X"], band_mr.inputs["Value"])
        set_ramp_stops(band_ramp.color_ramp, [
            (0.04, (0.86, 0.86, 0.86, 1.0)),  # weathered zinc far-left edge
            (0.24, (0.04, 0.04, 0.04, 1.0)),  # BOLD warm rust patch left-center
            (0.36, (0.20, 0.20, 0.20, 1.0)),  # tapering left-center rust
            (0.49, (0.86, 0.86, 0.86, 1.0)),  # dull silver-grey zinc center
            (0.61, (0.36, 0.36, 0.36, 1.0)),  # mid-right rust streaks
            (0.71, (0.80, 0.80, 0.80, 1.0)),  # narrow zinc strip before right rust
            (0.86, (0.05, 0.05, 0.05, 1.0)),  # BOLD warm rust patch far-right
            (0.98, (0.22, 0.22, 0.22, 1.0)),  # rusty right edge matching ref!
        ])
    else:
        # Y in meters: L_AWN_Y_FRONT*0.28 (-1.27) to L_AWN_Y_BACK*0.28 (+1.16)
        band_mr.inputs["From Min"].default_value = L_AWN_Y_FRONT * STUD
        band_mr.inputs["From Max"].default_value = L_AWN_Y_BACK * STUD
        nt.links.new(sep.outputs["Y"], band_mr.inputs["Value"])
        set_ramp_stops(band_ramp.color_ramp, [
            (0.08, (0.80, 0.80, 0.80, 1.0)),  # weathered zinc front edge
            (0.34, (0.08, 0.08, 0.08, 1.0)),  # BOLD rust patch front-middle
            (0.56, (0.76, 0.76, 0.76, 1.0)),  # weathered zinc strip
            (0.78, (0.08, 0.08, 0.08, 1.0)),  # BOLD rust patch rear-middle
            (0.96, (0.55, 0.55, 0.55, 1.0)),  # weathered stained back edge
        ])
    nt.links.new(band_mr.outputs["Result"], band_ramp.inputs["Fac"])

    mp_streak = nt.nodes.new("ShaderNodeMapping")
    if slope_axis == "Y":
        mp_streak.inputs["Scale"].default_value = (3.8, 0.72, 1.0)  # streaks down Y with organic length break
    else:
        mp_streak.inputs["Scale"].default_value = (0.72, 3.8, 1.0)  # streaks down X with organic length break
    nt.links.new(tc.outputs["Object"], mp_streak.inputs["Vector"])

    # Primary down-slope rust streak noise
    n_rust = nt.nodes.new("ShaderNodeTexNoise")
    n_rust.inputs["Scale"].default_value = 2.6
    n_rust.inputs["Detail"].default_value = 8.0
    n_rust.inputs["Roughness"].default_value = 0.76
    n_rust.inputs["Distortion"].default_value = 0.55
    nt.links.new(mp_streak.outputs["Vector"], n_rust.inputs["Vector"])

    # Secondary isotropic blotchy patch breakup (eliminates clean straight stripe look!)
    n_blotch = nt.nodes.new("ShaderNodeTexNoise")
    n_blotch.inputs["Scale"].default_value = 4.6
    n_blotch.inputs["Detail"].default_value = 9.0
    n_blotch.inputs["Roughness"].default_value = 0.80
    n_blotch.inputs["Distortion"].default_value = 0.35
    nt.links.new(tc.outputs["Object"], n_blotch.inputs["Vector"])

    # Combine spatial bands (46%) + down-slope streaks (34%) + irregular blotchiness (28%)
    n_combo = nt.nodes.new("ShaderNodeMath")
    n_combo.operation = "MULTIPLY_ADD"
    n_combo.inputs[1].default_value = 0.56
    nt.links.new(n_rust.outputs["Fac"], n_combo.inputs[0])

    b_scaled = nt.nodes.new("ShaderNodeMath")
    b_scaled.operation = "MULTIPLY"
    b_scaled.inputs[1].default_value = 0.44
    nt.links.new(n_blotch.outputs["Fac"], b_scaled.inputs[0])
    nt.links.new(b_scaled.outputs["Value"], n_combo.inputs[2])

    mix_mask = nt.nodes.new("ShaderNodeMath")
    mix_mask.operation = "MULTIPLY_ADD"
    mix_mask.inputs[1].default_value = 0.48
    nt.links.new(band_ramp.outputs["Color"], mix_mask.inputs[0])

    c_scaled = nt.nodes.new("ShaderNodeMath")
    c_scaled.operation = "MULTIPLY"
    c_scaled.inputs[1].default_value = 0.62
    nt.links.new(n_combo.outputs["Value"], c_scaled.inputs[0])
    nt.links.new(c_scaled.outputs["Value"], mix_mask.inputs[2])

    # Exact weathered earthy iron-oxide rust & dull pewter zinc (sampled from ref_3d_warung_pos_ronda.jpg!)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [
        (0.28, kl.hex_to_linear("#573521")),  # deep dark aged iron rust
        (0.42, kl.hex_to_linear("#7E4F34")),  # earthy weathered brown-rust (NOT bright orange!)
        (0.54, kl.hex_to_linear("#946E57")),  # dusty rust-stained zinc (#916854/#966B53 sampled!)
        (0.65, kl.hex_to_linear("#8E8A84")),  # dull aged galvanized zinc
        (0.84, kl.hex_to_linear("#A39F99")),  # lighter worn zinc highlight
    ])
    nt.links.new(mix_mask.outputs["Value"], ramp.inputs["Fac"])

    n_pit = nt.nodes.new("ShaderNodeTexNoise")
    n_pit.inputs["Scale"].default_value = 26.0
    n_pit.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_pit.inputs["Vector"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.30
    mr.inputs["From Max"].default_value = 0.72
    mr.inputs["To Min"].default_value = 0.94
    mr.inputs["To Max"].default_value = 0.76
    nt.links.new(mix_mask.outputs["Value"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.36
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n_pit.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    ao_col = _wire_ao_tint(nt, ramp.outputs["Color"], ao_dist_m=0.14, ao_strength=0.40)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    return mat


def make_clear_glass_mat(name: str):
    """Crystal-clear subtly tinted etalase glass (NO frosted white scatter in Blender!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#D6DDDB")
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.55
    bsdf.inputs["IOR"].default_value = 1.45
    bsdf.inputs["Alpha"].default_value = 0.085
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.0
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    if hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    mat.use_backface_culling = False
    return mat


# ---------------------------------------------------------------------------
# Geometry Assembly
# ---------------------------------------------------------------------------
def build_warung_desa():
    # Clear existing meshes cleanly (preserve user camera/lights if desired, then rebuild clean scene)
    for obj in list(bpy.data.objects):
        if obj.type == "MESH":
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("WD_") or mat.name.startswith("Warung"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    # Material palette (indices)
    MAT_ROOF = 0
    MAT_RIDGE = 1
    MAT_WOOD_WALL = 2
    MAT_WOOD_FRAME = 3
    MAT_WOOD_BENCH = 4
    MAT_WOOD_DARK = 5
    MAT_TIN_FRONT = 6
    MAT_TIN_LEFT = 7
    MAT_JAR_GLASS = 8
    MAT_JAR_CREAM = 9
    MAT_JAR_TAN = 10
    MAT_JAR_LID = 11
    MAT_BOT_PALE = 12
    MAT_BOT_SAGE = 13
    MAT_BOT_DARK = 14
    MAT_CUP_TAN = 15

    materials = [
        make_terracotta_mat("WD_Terracotta", is_ridge=False),
        make_terracotta_mat("WD_Ridge", is_ridge=True),
        make_wood_mat("WD_WoodWall", "#8E7D6A", "#7A6957", "#594B3D", (12.0, 12.0, 1.4), True),
        make_wood_mat("WD_WoodFrame", "#857462", "#705F4E", "#4E4134", (10.0, 10.0, 2.2), False),
        make_wood_mat("WD_WoodBench", "#A1927F", "#8E7F6D", "#6B5E4F", (2.0, 12.0, 12.0), False),
        make_wood_mat("WD_WoodDark", "#5D4F41", "#4C4034", "#372E24", (10.0, 10.0, 1.6), True),
        make_rusted_tin_mat("WD_TinFront", slope_axis="Y"),
        make_rusted_tin_mat("WD_TinLeft", slope_axis="X"),
        kl.make_matte_material("WD_JarGlass", "#8E918B", roughness=0.38),
        kl.make_matte_material("WD_JarCream", "#E4DCCE", roughness=0.88),
        kl.make_matte_material("WD_JarTan", "#B5A58E", roughness=0.88),
        kl.make_matte_material("WD_JarLid", "#615345", roughness=0.80),
        kl.make_matte_material("WD_BotPale", "#D7D2C8", roughness=0.40),
        kl.make_matte_material("WD_BotSage", "#A2ACA1", roughness=0.40),
        kl.make_matte_material("WD_BotDark", "#463528", roughness=0.44),
        kl.make_matte_material("WD_CupTan", "#A6805B", roughness=0.88),
    ]

    bm = bmesh.new()

    # -----------------------------------------------------------------------
    # 1. Floor Deck & 4 Main Corner Posts
    # -----------------------------------------------------------------------
    kl.add_box(bm, (CABIN_HALF_X * 2.0, CABIN_HALF_Y * 2.0, 0.16), (0.0, 0.0, 0.08), mat_index=MAT_WOOD_DARK)

    post_s = 0.44
    wall_top_z = EAVE_Z
    for sx in (-CABIN_HALF_X, CABIN_HALF_X):
        for sy in (-CABIN_HALF_Y, CABIN_HALF_Y):
            kl.add_box(bm, (post_s, post_s, wall_top_z), (sx, sy, wall_top_z * 0.5), mat_index=MAT_WOOD_FRAME)

    # Top wall plates (front & back running along X)
    for sy in (-CABIN_HALF_Y, CABIN_HALF_Y):
        kl.add_box(bm, (CABIN_HALF_X * 2.0 + 0.5, 0.36, 0.36), (0.0, sy, wall_top_z - 0.10), mat_index=MAT_WOOD_FRAME)

    # Horizontal gable tie-beams (left & right running along Y, protruding neatly under main eaves!)
    tie_len = (ROOF_HALF_Y - 0.35) * 2.0
    for sx in (-CABIN_HALF_X, CABIN_HALF_X):
        kl.add_box(bm, (0.42, tie_len, 0.38), (sx, 0.0, wall_top_z - 0.06), mat_index=MAT_WOOD_FRAME)

    # Bottom timber sill beams (left, back, front)
    kl.add_box(bm, (0.38, CABIN_HALF_Y * 2.0, 0.28), (-CABIN_HALF_X, 0.0, 0.14), mat_index=MAT_WOOD_FRAME)
    kl.add_box(bm, (CABIN_HALF_X * 2.0, 0.38, 0.28), (0.0, CABIN_HALF_Y, 0.14), mat_index=MAT_WOOD_FRAME)
    kl.add_box(bm, (CABIN_HALF_X * 2.0, 0.38, 0.28), (0.0, -CABIN_HALF_Y, 0.14), mat_index=MAT_WOOD_FRAME)

    # -----------------------------------------------------------------------
    # 2. Left Wall Vertical Wooden Planks + Wide Open Side Serving Window
    # -----------------------------------------------------------------------
    win_y0, win_y1 = -2.60, 2.35
    win_z0, win_z1 = COUNTER_Z, 8.65
    plank_t = 0.22
    plank_gap = 0.05  # Crisp physical shadow groove between planks!

    def add_vertical_plank_run_y(x_pos, y_start, y_end, z_bot, z_top, n_planks, mat_idx):
        span = y_end - y_start
        pw = span / n_planks
        h = z_top - z_bot
        if h <= 0.05 or n_planks <= 0:
            return
        for i in range(n_planks):
            cy = y_start + (i + 0.5) * pw
            # Tiny thickness variation for rustic hand-sawn realism
            dt = 0.025 if (i % 3 == 0) else (-0.015 if (i % 2 == 0) else 0.0)
            kl.add_box(bm, (plank_t + dt, pw - plank_gap, h), (x_pos, cy, z_bot + h * 0.5), mat_index=mat_idx)

    # Left wall front pillar planks, back pillar planks, below window, above window
    add_vertical_plank_run_y(-CABIN_HALF_X, -CABIN_HALF_Y + 0.20, win_y0, 0.26, wall_top_z - 0.22, 2, MAT_WOOD_WALL)
    add_vertical_plank_run_y(-CABIN_HALF_X, win_y1, CABIN_HALF_Y - 0.20, 0.26, wall_top_z - 0.22, 2, MAT_WOOD_WALL)
    add_vertical_plank_run_y(-CABIN_HALF_X, win_y0, win_y1, 0.26, win_z0 - 0.14, 7, MAT_WOOD_WALL)
    add_vertical_plank_run_y(-CABIN_HALF_X, win_y0, win_y1, win_z1 + 0.14, wall_top_z - 0.22, 7, MAT_WOOD_WALL)

    # Left wall dark recessed backing strips behind plank gaps (0 daylight leaks!)
    kl.add_box(bm, (0.06, win_y1 - win_y0, win_z0 - 0.40),
               (-CABIN_HALF_X, (win_y0 + win_y1) * 0.5, 0.26 + (win_z0 - 0.40) * 0.5), mat_index=MAT_WOOD_DARK)
    kl.add_box(bm, (0.06, win_y0 - (-CABIN_HALF_Y + 0.20), wall_top_z - 0.48),
               (-CABIN_HALF_X, (-CABIN_HALF_Y + 0.20 + win_y0) * 0.5, 0.26 + (wall_top_z - 0.48) * 0.5), mat_index=MAT_WOOD_DARK)
    kl.add_box(bm, (0.06, (CABIN_HALF_Y - 0.20) - win_y1, wall_top_z - 0.48),
               (-CABIN_HALF_X, (win_y1 + CABIN_HALF_Y - 0.20) * 0.5, 0.26 + (wall_top_z - 0.48) * 0.5), mat_index=MAT_WOOD_DARK)

    # Window frame jambs, flush sill, and lintel
    kl.add_box(bm, (0.34, 0.26, wall_top_z - 0.30), (-CABIN_HALF_X, win_y0, wall_top_z * 0.5), mat_index=MAT_WOOD_FRAME)
    kl.add_box(bm, (0.34, 0.26, wall_top_z - 0.30), (-CABIN_HALF_X, win_y1, wall_top_z * 0.5), mat_index=MAT_WOOD_FRAME)
    kl.add_box(bm, (0.38, win_y1 - win_y0 + 0.24, 0.22), (-CABIN_HALF_X, (win_y0 + win_y1) * 0.5, win_z0 - 0.11), mat_index=MAT_WOOD_FRAME)
    kl.add_box(bm, (0.34, win_y1 - win_y0 + 0.24, 0.24), (-CABIN_HALF_X, (win_y0 + win_y1) * 0.5, win_z1 + 0.12), mat_index=MAT_WOOD_FRAME)

    # Left & Right Gable Triangles — 11 Mitered 3D Vertical Planks matching wall rhythm!
    gable_planks = 11
    g_span = (CABIN_HALF_Y - 0.05) * 2.0
    g_pw = g_span / gable_planks
    for sx in (-CABIN_HALF_X, CABIN_HALF_X):
        for i in range(gable_planks):
            gy0 = -(CABIN_HALF_Y - 0.05) + i * g_pw + plank_gap * 0.5
            gy1 = gy0 + g_pw - plank_gap
            add_mitered_gable_plank(bm, sx, plank_t, gy0, gy1, wall_top_z + 0.10, z_margin=0.14, mat_index=MAT_WOOD_WALL)

    # -----------------------------------------------------------------------
    # 3. Back Wall Vertical Planks (clean, zero poking side edges!) + Interior Rails
    # -----------------------------------------------------------------------
    back_top_z = roof_plane_z(CABIN_HALF_Y) - 0.18
    back_planks = 14
    bx_start = -CABIN_HALF_X + 0.22
    bx_end = CABIN_HALF_X - 0.22
    bpw = (bx_end - bx_start) / back_planks
    for i in range(back_planks):
        cx = bx_start + (i + 0.5) * bpw
        dt = 0.02 if (i % 3 == 0) else 0.0
        kl.add_box(bm, (bpw - plank_gap, plank_t + dt, back_top_z - 0.24),
                   (cx, CABIN_HALF_Y, 0.24 + (back_top_z - 0.24) * 0.5), mat_index=MAT_WOOD_WALL)
    # Thin recessed dark backing core inside back wall (preserves 3D plank grooves, 0 light slits!)
    kl.add_box(bm, (bx_end - bx_start, 0.06, back_top_z - 0.28),
               (0.0, CABIN_HALF_Y, 0.24 + (back_top_z - 0.28) * 0.5), mat_index=MAT_WOOD_DARK)
    # Subtle rear horizontal batten trim on inside (visible through left window like reference!)
    for rz in (3.65, 6.40):
        kl.add_box(bm, (CABIN_HALF_X * 2.0 - 0.5, 0.22, 0.22), (0.0, CABIN_HALF_Y - 0.20, rz), mat_index=MAT_WOOD_DARK)
    # Neat weathered wooden back storage shelf overhead (high Z=5.55 so full walking floor below is clear!)
    kl.add_box(bm, (6.4, 1.00, 0.15), (-2.4, CABIN_HALF_Y - 0.62, 5.55), mat_index=MAT_WOOD_DARK)
    # Inner under-counter storage shelf behind front counter (authentic warung detail, 0 floor space lost!)
    kl.add_box(bm, (CABIN_HALF_X * 2.0 - 0.6, 1.85, 0.14), (0.0, -3.12, 1.65), mat_index=MAT_WOOD_DARK)

    # -----------------------------------------------------------------------
    # 4. Right Side — Open Enterable Doorway Behind Counter (+ low counter-end panel)
    # -----------------------------------------------------------------------
    # Low vertical plank side skirt closing right end of counter (Y = -4.2 to -1.95)
    add_vertical_plank_run_y(CABIN_HALF_X, -CABIN_HALF_Y + 0.22, -1.95, 0.26, COUNTER_Z - COUNTER_THICK, 3, MAT_WOOD_WALL)
    kl.add_box(bm, (0.34, 0.30, COUNTER_Z - COUNTER_THICK), (CABIN_HALF_X, -1.95, (COUNTER_Z - COUNTER_THICK) * 0.5), mat_index=MAT_WOOD_FRAME)

    # -----------------------------------------------------------------------
    # 5. Front Counter Skirt & Overhanging Counter Slab
    # -----------------------------------------------------------------------
    skirt_h = COUNTER_Z - COUNTER_THICK - 0.26
    skirt_planks = 14
    for i in range(skirt_planks):
        cx = bx_start + (i + 0.5) * bpw
        dt = 0.02 if (i % 2 == 0) else 0.0
        kl.add_box(bm, (bpw - plank_gap, plank_t + dt, skirt_h),
                   (cx, -CABIN_HALF_Y + 0.08, 0.26 + skirt_h * 0.5), mat_index=MAT_WOOD_WALL)
    # Recessed dark backing inside front counter skirt (0 light slits!)
    kl.add_box(bm, (bx_end - bx_start, 0.06, skirt_h - 0.02),
               (0.0, -CABIN_HALF_Y + 0.08, 0.26 + skirt_h * 0.5), mat_index=MAT_WOOD_DARK)
    # Upper front apron rail under counter lip
    kl.add_box(bm, (CABIN_HALF_X * 2.0 - 0.2, 0.32, 0.24),
               (0.0, -CABIN_HALF_Y + 0.04, COUNTER_Z - COUNTER_THICK - 0.12), mat_index=MAT_WOOD_FRAME)
    # Overhanging counter top slab (prominent lip protruding in front & slightly left/right)
    kl.add_box(bm, (CABIN_HALF_X * 2.0 + 0.65, 2.95, COUNTER_THICK),
               (0.0, -3.35, COUNTER_Z - COUNTER_THICK * 0.5), mat_index=MAT_WOOD_BENCH)

    # -----------------------------------------------------------------------
    # 6. Glass Display Cabinet (Etalase) Wooden Frame + Exact Reference Props
    # -----------------------------------------------------------------------
    et_hx = 5.95
    et_y0, et_y1 = -4.35, -2.18
    et_z0, et_z1 = COUNTER_Z, ETALASE_TOP_Z
    et_mid_z = 5.52
    fr = 0.18
    et_h = et_z1 - et_z0
    et_d = et_y1 - et_y0
    et_cy = (et_y0 + et_y1) * 0.5

    # Vertical posts (4 outer corners + front & back center dividers)
    for ex in (-et_hx, 0.0, et_hx):
        for ey in (et_y0, et_y1):
            kl.add_box(bm, (fr, fr, et_h), (ex, ey, et_z0 + et_h * 0.5), mat_index=MAT_WOOD_FRAME)
    # Horizontal top & bottom X rails (front & back)
    for ez in (et_z0 + fr * 0.5, et_z1 - fr * 0.5):
        for ey in (et_y0, et_y1):
            kl.add_box(bm, (et_hx * 2.0 + fr, fr, fr), (0.0, ey, ez), mat_index=MAT_WOOD_FRAME)
    # Side horizontal Y rails (left, center, right) at top, bottom & shelf height
    for ez in (et_z0 + fr * 0.5, et_mid_z, et_z1 - fr * 0.5):
        for ex in (-et_hx, 0.0, et_hx):
            kl.add_box(bm, (fr, et_d, fr * 0.85), (ex, et_cy, ez), mat_index=MAT_WOOD_FRAME)
    # Interior middle display shelf slab (left & right)
    kl.add_box(bm, (et_hx * 2.0 - fr, et_d - 0.16, 0.10), (0.0, et_cy, et_mid_z), mat_index=MAT_WOOD_BENCH)

    # --- LEFT COMPARTMENT: 4 top snack jars + 4 bottom snack jars ---
    jar_xs = (-4.82, -3.56, -2.30, -1.04)
    jar_y = -3.28
    # Top shelf (4 clear/semi-filled jars)
    top_fills = [(None, 0.0), (MAT_JAR_TAN, 0.35), (None, 0.0), (MAT_JAR_TAN, 0.28)]
    for i, jx in enumerate(jar_xs):
        fm, ratio = top_fills[i]
        add_jar(bm, jx, jar_y + (0.06 if i % 2 else -0.05), et_mid_z + 0.05,
                rad=0.43, h=1.08 + (0.04 if i == 1 else 0.0),
                body_mat=MAT_JAR_GLASS, lid_mat=MAT_JAR_LID, fill_mat=fm, fill_ratio=ratio)
    # Bottom shelf (4 jars; jar #1 has signature bright creamy-white snack filling!)
    bot_fills = [(MAT_JAR_CREAM, 0.62), (MAT_JAR_TAN, 0.48), (MAT_JAR_GLASS, 0.0), (MAT_JAR_TAN, 0.25)]
    for i, jx in enumerate(jar_xs):
        fm, ratio = bot_fills[i]
        add_jar(bm, jx, jar_y + (-0.05 if i % 2 else 0.05), et_z0 + 0.01,
                rad=0.43, h=1.08,
                body_mat=MAT_JAR_GLASS, lid_mat=MAT_JAR_LID,
                fill_mat=fm if ratio > 0 else None, fill_ratio=ratio)

    # --- RIGHT COMPARTMENT: Top (1 tan cup + 4 tall slim bottles) + Bottom (2 dark + 4 pale bottles) ---
    # Small tan cup/bowl on top-left of right compartment
    add_tapered_cyl(bm, 0.28, 0.38, 0.62, (1.15, -3.25, et_mid_z + 0.36), segs=9, mat_index=MAT_CUP_TAN)
    # 4 tall slim pale bottles on top-right
    for i, bx in enumerate((2.35, 3.15, 3.95, 4.78)):
        add_bottle(bm, bx, -3.28 + (0.08 if i % 2 else -0.06), et_mid_z + 0.05,
                   rad=0.22, h_body=0.76 + (0.05 if i in (1, 2) else 0.0), h_neck=0.48,
                   body_mat=MAT_BOT_PALE if i != 2 else MAT_BOT_SAGE, cap_mat=MAT_JAR_LID)
    # 2 shorter dark soy/syrup bottles on bottom-left (nudged slightly right so BOTH show in 3/4 view!)
    for i, bx in enumerate((1.18, 1.84)):
        add_bottle(bm, bx, -3.25 + (0.08 if i else -0.08), et_z0 + 0.01,
                   rad=0.22, h_body=0.64, h_neck=0.35,
                   body_mat=MAT_BOT_DARK, cap_mat=MAT_JAR_LID)
    # 4 tall pale bottles on bottom-right
    for i, bx in enumerate((2.64, 3.40, 4.16, 4.92)):
        add_bottle(bm, bx, -3.30 + (-0.07 if i % 2 else 0.06), et_z0 + 0.01,
                   rad=0.23, h_body=0.80 + (0.06 if i in (0, 2) else 0.0), h_neck=0.48,
                   body_mat=MAT_BOT_PALE if i % 2 == 0 else MAT_BOT_SAGE, cap_mat=MAT_JAR_LID)

    # -----------------------------------------------------------------------
    # 7. Main Clay-Tile Gable Roof (9 stepped 3D courses/slope + segmented ridge!)
    # -----------------------------------------------------------------------
    slope_dy = ROOF_HALF_Y
    slope_dz = RIDGE_Z - EAVE_Z
    slope_len = math.hypot(slope_dy, slope_dz)
    slope_ang = math.atan2(slope_dz, slope_dy)  # radians (~0.715 rad = 41 deg)

    # Under-roof dark timber sheathing deck (prevents any light leak between courses)
    # Right-hand rule around +X: rx = -slope_ang slopes +Y DOWN; rx = +slope_ang slopes -Y DOWN!
    deck_t = 0.16
    for side in (-1, 1):
        cy = side * (ROOF_HALF_Y * 0.5)
        cz = (RIDGE_Z + EAVE_Z) * 0.5 - 0.12
        rx = -side * slope_ang
        kl.add_box(bm, (ROOF_HALF_X * 2.0 - 0.16, slope_len - 0.05, deck_t),
                   (0.0, cy, cz), rot_euler=(rx, 0.0, 0.0), mat_index=MAT_WOOD_DARK)

    # 9 stepped overlapping clay tile courses per slope
    n_courses = 9
    course_step = slope_len / n_courses
    tile_len = course_step * 1.15
    tile_t = 0.14
    ny_up = slope_dz / slope_len
    nz_up = slope_dy / slope_len
    for side in (-1, 1):
        for c in range(n_courses):
            s_mid = (c + 0.5) * course_step
            frac = s_mid / slope_len  # 0 = ridge, 1 = eave
            y_base = side * (frac * ROOF_HALF_Y)
            z_base = RIDGE_Z - frac * slope_dz
            # Slight kick-up so each upper course overlaps gracefully over the lower one!
            kick = 0.055
            rx = -side * (slope_ang - kick)
            off_n = 0.075
            cy = y_base + side * ny_up * off_n
            cz = z_base + nz_up * off_n
            kl.add_box(bm, (ROOF_HALF_X * 2.0, tile_len, tile_t),
                       (0.0, cy, cz), rot_euler=(rx, 0.0, 0.0), mat_index=MAT_ROOF)

    # Exposed horizontal purlin stubs (gording) under left & right gable overhangs (ref detail!)
    for side in (-1, 1):
        for frac in (0.28, 0.62, 0.94):
            py = side * (frac * (ROOF_HALF_Y - 0.18))
            pz = roof_plane_z(abs(py)) - 0.24
            kl.add_box(bm, (ROOF_HALF_X * 2.0 - 0.24, 0.26, 0.28), (0.0, py, pz), mat_index=MAT_WOOD_DARK)
    # Ridge pole inside gable apex
    kl.add_box(bm, (ROOF_HALF_X * 2.0 - 0.20, 0.30, 0.32), (0.0, 0.0, RIDGE_Z - 0.30), mat_index=MAT_WOOD_DARK)

    # Bargeboard rafter edges along left & right gable overhangs
    for gx in (-ROOF_HALF_X + 0.22, ROOF_HALF_X - 0.22):
        for side in (-1, 1):
            kl.add_beam(bm, (gx, 0.0, RIDGE_Z - 0.16),
                        (gx, side * (ROOF_HALF_Y - 0.08), EAVE_Z - 0.14),
                        0.20, 0.32, mat_index=MAT_WOOD_DARK)

    # Segmented curved terracotta ridge cap (wuwungan — 11 overlapping caps!)
    n_ridge = 11
    r_w = (ROOF_HALF_X * 2.0 + 0.10) / n_ridge
    for i in range(n_ridge):
        rx_pos = -(ROOF_HALF_X + 0.05) + (i + 0.5) * r_w
        kl.add_cyl(bm, 0.34, r_w * 0.94, (rx_pos, 0.0, RIDGE_Z + 0.14),
                   segs=6, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=MAT_RIDGE)

    # -----------------------------------------------------------------------
    # 8. Front Corrugated Tin Awning + ONLY TWO (2) Front Corner Posts!
    # -----------------------------------------------------------------------
    add_corrugated_sheet_front(
        bm,
        x_min=-F_AWN_HALF_X, x_max=F_AWN_HALF_X,
        y_top=F_AWN_Y_TOP, z_top=F_AWN_Z_TOP,
        y_bot=F_AWN_Y_BOT, z_bot=F_AWN_Z_BOT,
        waves=26, amp=0.068, thick=0.052,
        mat_index=MAT_TIN_FRONT,
    )

    f_post_y = -8.62
    f_hdr_z = f_awn_z(f_post_y) - 0.24  # Strictly beneath tin wave troughs!
    # ONLY 2 front posts: left & right (NO center post blocking etalase/bench!)
    for fx in (-CABIN_HALF_X, CABIN_HALF_X):
        kl.add_box(bm, (0.36, 0.36, f_hdr_z), (fx, f_post_y, f_hdr_z * 0.5), mat_index=MAT_WOOD_FRAME)
        # Side horizontal tie beam from front awning post back to cabin corner post
        kl.add_beam(bm, (fx, f_post_y, f_hdr_z - 0.10), (fx, -CABIN_HALF_Y, f_hdr_z - 0.10),
                    0.24, 0.24, mat_index=MAT_WOOD_FRAME)

    # Front header beam across under front awning edge
    kl.add_box(bm, (F_AWN_HALF_X * 2.0 - 0.30, 0.26, 0.26), (0.0, f_post_y, f_hdr_z), mat_index=MAT_WOOD_FRAME)
    # Mid purlin under front awning
    f_mid_y = (F_AWN_Y_TOP + f_post_y) * 0.5
    kl.add_box(bm, (F_AWN_HALF_X * 2.0 - 0.40, 0.20, 0.20), (0.0, f_mid_y, f_awn_z(f_mid_y) - 0.22), mat_index=MAT_WOOD_DARK)
    # 4 sloped rafters under front tin (strictly below troughs!)
    for rx in (-CABIN_HALF_X, -2.2, 2.2, CABIN_HALF_X):
        kl.add_beam(bm, (rx, -CABIN_HALF_Y, F_AWN_Z_TOP - 0.12),
                    (rx, f_post_y, f_hdr_z - 0.02), 0.18, 0.22, mat_index=MAT_WOOD_DARK)

    # -----------------------------------------------------------------------
    # 9. Left Side Corrugated Tin Awning + Clean Angled Diagonal Struts
    # -----------------------------------------------------------------------
    add_corrugated_sheet_left(
        bm,
        y_min=L_AWN_Y_FRONT, y_max=L_AWN_Y_BACK,
        x_top=L_AWN_X_TOP, z_top=L_AWN_Z_TOP,
        x_bot=L_AWN_X_BOT, z_bot=L_AWN_Z_BOT,
        waves=15, amp=0.068, thick=0.052,
        mat_index=MAT_TIN_LEFT,
    )

    l_out_x = -9.45
    l_out_z = l_awn_z(l_out_x) - 0.22
    # Outer & inner longitudinal purlins under left tin awning
    kl.add_box(bm, (0.22, L_AWN_Y_BACK - L_AWN_Y_FRONT - 0.30, 0.22),
               (l_out_x, (L_AWN_Y_FRONT + L_AWN_Y_BACK) * 0.5, l_out_z), mat_index=MAT_WOOD_DARK)
    kl.add_box(bm, (0.22, L_AWN_Y_BACK - L_AWN_Y_FRONT - 0.30, 0.22),
               (-6.72, (L_AWN_Y_FRONT + L_AWN_Y_BACK) * 0.5, L_AWN_Z_TOP - 0.24), mat_index=MAT_WOOD_DARK)

    # 2 clean sloped rafters + 2 diagonal wooden struts (from window jamb posts up-out!)
    for by in (win_y0, win_y1):
        kl.add_beam(bm, (-CABIN_HALF_X, by, L_AWN_Z_TOP - 0.24),
                    (l_out_x, by, l_out_z), 0.20, 0.22, mat_index=MAT_WOOD_FRAME)
        # Clean diagonal support strut up-and-out matching reference!
        kl.add_beam(bm, (-CABIN_HALF_X - 0.08, by, 7.35),
                    (-8.95, by, l_awn_z(-8.95) - 0.24), 0.22, 0.22, mat_index=MAT_WOOD_FRAME)
    # Plus front & back edge rafters tucked cleanly against tin
    for ey in (L_AWN_Y_FRONT + 0.22, L_AWN_Y_BACK - 0.22):
        kl.add_beam(bm, (-CABIN_HALF_X, ey, L_AWN_Z_TOP - 0.24),
                    (l_out_x, ey, l_out_z), 0.16, 0.18, mat_index=MAT_WOOD_DARK)

    # -----------------------------------------------------------------------
    # 10. Two Splayed A-Frame Wooden Benches (exact reference positions, 0 clipping!)
    # -----------------------------------------------------------------------
    # Front bench (wide, centered nicely between front-left & front-right posts!)
    add_bench(bm, cx=0.35, cy=-7.30, length=8.40, width=1.45, height=2.05,
              along_x=True, mat_top=MAT_WOOD_BENCH, mat_leg=MAT_WOOD_FRAME)
    # Left side bench (parallel to left wall under side awning!)
    add_bench(bm, cx=-8.32, cy=-0.35, length=6.80, width=1.42, height=2.05,
              along_x=False, mat_top=MAT_WOOD_BENCH, mat_leg=MAT_WOOD_FRAME)

    # Finalize main opaque mesh
    warung_obj = kl.finalize_mesh("warung_desa_high", bm, materials, island_margin=0.006)

    # -----------------------------------------------------------------------
    # 11. Separate Crystal-Clear Glass Panes (warung_desa_glass)
    # -----------------------------------------------------------------------
    bm_g = bmesh.new()
    gt = 0.035  # Thin closed-solid panes (0 non-manifold edges, 0 inverted islands)
    gh = et_h - fr * 2.0
    gz = et_z0 + et_h * 0.5
    gw_half = et_hx - fr * 1.0
    gd = et_d - fr
    # Front-left & front-right panes
    kl.add_box(bm_g, (gw_half, gt, gh), (-et_hx * 0.5, et_y0, gz), mat_index=0)
    kl.add_box(bm_g, (gw_half, gt, gh), (et_hx * 0.5, et_y0, gz), mat_index=0)
    # Left & right side panes
    kl.add_box(bm_g, (gt, gd, gh), (-et_hx, et_cy, gz), mat_index=0)
    kl.add_box(bm_g, (gt, gd, gh), (et_hx, et_cy, gz), mat_index=0)
    # Top glass pane
    kl.add_box(bm_g, (et_hx * 2.0 - fr, gd, gt), (0.0, et_cy, et_z1 - fr * 0.5), mat_index=0)
    glass_mat = make_clear_glass_mat("Warung_EtalaseGlass")
    glass_obj = kl.finalize_mesh("warung_desa_glass", bm_g, [glass_mat], island_margin=0.02)

    # Validate BOTH meshes strictly against 4,500 combined Hero budget!
    meta_main = kl.validate_piece(warung_obj, max_tris=4440, require_closed=True)
    meta_glass = kl.validate_piece(glass_obj, max_tris=120, require_closed=True)
    total_tris = meta_main["triangles"] + meta_glass["triangles"]
    # Verify Roblox R15 Enterability & Game-Logic Clearances (R15 = ~2.0W x 5.5H studs)
    door_clear_w = (CABIN_HALF_Y - post_s * 0.5) - (-1.95 + 0.15)
    door_clear_h = wall_top_z - 0.35 - 0.16
    interior_clear_d = (CABIN_HALF_Y - 0.14) - (-3.35 + 2.95 * 0.5)
    interior_clear_w = (CABIN_HALF_X - 0.14) * 2.0
    front_awn_clear_h = f_hdr_z - 0.13
    print("VALIDATION MAIN :", meta_main)
    print("VALIDATION GLASS:", meta_glass)
    print(f"TOTAL COMBINED TRIS: {total_tris} / 4500 budget")
    print(
        f"R15 ENTERABILITY: rightDoor={door_clear_w:.2f}W x {door_clear_h:.2f}H studs | "
        f"interiorFloor={interior_clear_w:.2f}W x {interior_clear_d:.2f}D studs | "
        f"frontAwningHeadroom={front_awn_clear_h:.2f}H studs"
    )
    assert door_clear_w >= 4.0 and door_clear_h >= 7.0, "Doorway too small for Roblox R15 player!"
    assert interior_clear_d >= 4.5, "Interior walkway behind counter too cramped!"
    if total_tris > 4500:
        raise ValueError(f"Combined triangles {total_tris} > 4500 Hero budget!")

    # -----------------------------------------------------------------------
    # 12. Bake 1024x1024 Matte PBR Maps (Cycles CPU, Safe Selection)
    # -----------------------------------------------------------------------
    kl.ensure_dir(TEX_DIR)
    col_path = os.path.join(TEX_DIR, "warung_desa_color.png")
    rgh_path = os.path.join(TEX_DIR, "warung_desa_roughness.png")
    nrm_path = os.path.join(TEX_DIR, "warung_desa_normal.png")

    def new_bake_img(img_name, colorspace="sRGB"):
        old = bpy.data.images.get(img_name)
        if old:
            bpy.data.images.remove(old)
        im = bpy.data.images.new(img_name, width=1024, height=1024, alpha=False)
        im.colorspace_settings.name = colorspace
        return im

    img_col = new_bake_img("WD_Bake_Color", "sRGB")
    img_rgh = new_bake_img("WD_Bake_Rough", "Non-Color")
    img_nrm = new_bake_img("WD_Bake_Norm", "Non-Color")

    scene = bpy.context.scene
    prev_engine = scene.render.engine
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 4
    scene.render.bake.use_clear = True

    def attach_target(img):
        nodes_created = []
        for mat in warung_obj.data.materials:
            nt = mat.node_tree
            tn = nt.nodes.new("ShaderNodeTexImage")
            tn.image = img
            for n in nt.nodes:
                n.select = False
            tn.select = True
            nt.nodes.active = tn
            nodes_created.append((nt, tn))
        return nodes_created

    def remove_nodes(nodes_created):
        for nt, tn in nodes_created:
            nt.nodes.remove(tn)

    # Hide glass while baking opaque mesh so glass never darkens AO inside etalase!
    glass_obj.hide_render = True
    kl.select_only(warung_obj)

    # Bake Albedo (Color + subtle crevice AO wired in shader)
    ns = attach_target(img_col)
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE")
    img_col.filepath_raw = col_path
    img_col.file_format = "PNG"
    img_col.save()
    remove_nodes(ns)

    # Bake Roughness
    ns = attach_target(img_rgh)
    bpy.ops.object.bake(type="ROUGHNESS")
    img_rgh.filepath_raw = rgh_path
    img_rgh.file_format = "PNG"
    img_rgh.save()
    remove_nodes(ns)

    # Bake Normal (Tangent space)
    ns = attach_target(img_nrm)
    scene.render.bake.normal_space = "TANGENT"
    bpy.ops.object.bake(type="NORMAL")
    img_nrm.filepath_raw = nrm_path
    img_nrm.file_format = "PNG"
    img_nrm.save()
    remove_nodes(ns)

    glass_obj.hide_render = False
    scene.render.engine = prev_engine

    # -----------------------------------------------------------------------
    # 13. Assign Single Clean Baked PBR Material to warung_desa_high
    # -----------------------------------------------------------------------
    baked_mat = bpy.data.materials.new("WarungDesa_BakedPBR")
    baked_mat.use_nodes = True
    nt = baked_mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    im_c = bpy.data.images.load(col_path, check_existing=False)
    im_c.colorspace_settings.name = "sRGB"
    t_c = nt.nodes.new("ShaderNodeTexImage")
    t_c.image = im_c
    nt.links.new(t_c.outputs["Color"], bsdf.inputs["Base Color"])

    im_r = bpy.data.images.load(rgh_path, check_existing=False)
    im_r.colorspace_settings.name = "Non-Color"
    t_r = nt.nodes.new("ShaderNodeTexImage")
    t_r.image = im_r
    nt.links.new(t_r.outputs["Color"], bsdf.inputs["Roughness"])

    im_n = bpy.data.images.load(nrm_path, check_existing=False)
    im_n.colorspace_settings.name = "Non-Color"
    t_n = nt.nodes.new("ShaderNodeTexImage")
    t_n.image = im_n
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 0.85
    nt.links.new(t_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    warung_obj.data.materials.clear()
    warung_obj.data.materials.append(baked_mat)

    # Enable backface culling check in all 3D viewports
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"
                    sp.shading.show_backface_culling = True

    # -----------------------------------------------------------------------
    # 14. Export Combined GLB (warung_desa_high + warung_desa_glass)
    # -----------------------------------------------------------------------
    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "warung_desa_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    warung_obj.select_set(True)
    glass_obj.select_set(True)
    bpy.context.view_layer.objects.active = warung_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
    )

    kl.write_meta(
        {
            "asset": "warung_desa",
            "version": 2,
            "reference": "docs/concept/ref_3d_warung_pos_ronda.jpg",
            "main": meta_main,
            "glass": meta_glass,
            "totalTriangles": total_tris,
            "budgetMaxTris": 4500,
            "glb": glb_path,
            "textures": {"color": col_path, "roughness": rgh_path, "normal": nrm_path},
        },
        os.path.join(MESH_DIR, "warung_desa_high.meta.json"),
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_warung_desa()
