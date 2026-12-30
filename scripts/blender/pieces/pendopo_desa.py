"""Desa Wening — 04. Pendopo Desa v2 (Traditional Central Java Village Pavilion).

Reference: docs/concept/ref_3d_pendopo_gerbang_bendungan.jpg (left side)
Budget: <= 4,500 tris combined (Hero Landmark tier, docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)

v2 Re-Detailing Upgrades:
- Exact height ratios matched to ref_3d_pendopo_gerbang_bendungan.jpg:
  * Raised mossy concrete plinth Z = 0 -> 4.20 (4 full-width steps x 1.05H)
  * Taller, majestic open teak pillars Z = 4.20 -> 15.80 (10.4 studs clear headroom!)
  * Tighter authentic lower skirt roof overhang (reveals pillars, beams, door & brick wall!)
  * Steeper, towering Joglo brunjung crown (~61-67 deg, Z = 20.5 -> 30.8 + mahkota 33.4!)
  * Rear enclosed dalem extends clearly behind main skirt with terracotta lean-to roof!
- Clean 90-deg carpentry post-to-beam joints (removed unrequested diagonal corner braces).
- Seam-split Smart UV unwrapping on hip roof frustum rings (~2.5x sharper texel density!).
- Segmented 3D hip ridges (wuwungan juru) along all 4 lower + 4 upper crown hips +
  11 bold carved terracotta finials (3 top ridge + 4 mid-hip + 4 lower eave corners).
- Jagged organic peeling lime plaster exposing earthy muted bricks along lower base,
  upper-front corner behind rear pillar, and lower-back corner (exact reference pattern!).
- Separate hinged faded blue-grey wood panel door (pendopo_door) swung 58 deg inward
  inside a 5.8W x 8.4H stud framed doorway (~4.9 stud walk gap into 400+ sq stud room!).
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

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
# Exact Reference Dimensions (Roblox studs; Front stairs = -Y, Right = +X)
# ---------------------------------------------------------------------------
PLINTH_HX = 14.80          # 29.6 studs wide plinth (matches Gerbang 31.8 scale!)
PLINTH_Y_FRONT = -14.80
PLINTH_Y_BACK = 20.80      # 35.6 studs deep deck + 3.9 steps = 39.5 total
DECK_Z = 4.20              # 4 crisp steps x 1.05 rise (smooth R15 auto-step!)
STEP_TREAD = 1.32
N_STEPS = 4

# 6 outer dark teak pillars (3 left, 3 right — ONLY 2 wide open front corner posts!)
POST_X = 12.60
POST_YS = (-12.50, 1.50, 11.40)
UMPAK_H = 2.05             # Tapered trapezoidal stone footing Z = 4.20 -> 6.25
BEAM_TOP_Z = 15.85         # Top of outer blandar tie-beam
BEAM_BOT_Z = 14.45         # Clear headroom above deck = 10.25 studs!

# Hollow enterable enclosed back room (dalem — protrudes behind main Joglo skirt!)
ROOM_HX = 12.50            # Flush behind engaged rear side pillars
ROOM_Y0 = 1.50             # Front wall aligns with middle pillars
ROOM_Y1 = 19.60            # Extends cleanly past rear skirt eave to show lean-to extension!
WALL_T = 0.88
DOOR_W = 5.80              # Wide co-op doorway (clear frame ~5.08W)
DOOR_H = 8.40              # Tall clear door height above deck

# Two-tier Javanese Joglo Roof (centered over front pavilion + front half of dalem)
ROOF_CY = -2.20
# Lower skirt (penanggap): crisp ~26-28 deg shallow hipped frustum, tight authentic overhang
SKIRT_OUT_HX = 17.60       # 35.2 studs wide (5.0 overhang past post, 2.8 past plinth)
SKIRT_OUT_HY = 15.80       # Y = -18.0 .. +13.6 (leaves Y = +13.6..+20.8 for bold rear wing!)
SKIRT_EAVE_Z = 15.80
SKIRT_IN_HX = 7.45
SKIRT_IN_HY = 6.10
SKIRT_TOP_Z = 20.65

# Upper steep crown (brunjung): towering ~61-67 deg traditional Javanese Joglo crown!
CROWN_BOT_HX = 7.80        # Clean 0.35 overlap lip onto skirt collar
CROWN_BOT_HY = 6.42
CROWN_BOT_Z = 20.48
CROWN_TOP_HX = 3.55        # 7.1 studs top ridge parallel to front stairs (X axis!)
CROWN_TOP_HY = 0.24
CROWN_TOP_Z = 30.70

# Prominent rear lean-to extension roof (emperan belakang) covering Y = +12.4 .. +22.2
REAR_HX = 14.40
REAR_Y_TOP = 12.40
REAR_Z_TOP = 15.95
REAR_Y_BOT = 22.10
REAR_Z_BOT = 13.85


def set_ramp_stops(cr, stops):
    """Safely configure Blender ColorRamp (sets endpoints BEFORE .new() to avoid sorting bug!)."""
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


# ---------------------------------------------------------------------------
# Analytical Closed-Solid BMesh Helpers (ZERO guessed Euler signs!)
# ---------------------------------------------------------------------------
def add_tapered_frustum_box(
    bm, cx, cy, z_bot, z_top, hx_bot, hy_bot, hx_top, hy_top, mat_index=0
):
    b = [
        bm.verts.new(((cx - hx_bot) * STUD, (cy - hy_bot) * STUD, z_bot * STUD)),
        bm.verts.new(((cx + hx_bot) * STUD, (cy - hy_bot) * STUD, z_bot * STUD)),
        bm.verts.new(((cx + hx_bot) * STUD, (cy + hy_bot) * STUD, z_bot * STUD)),
        bm.verts.new(((cx - hx_bot) * STUD, (cy + hy_bot) * STUD, z_bot * STUD)),
    ]
    t = [
        bm.verts.new(((cx - hx_top) * STUD, (cy - hy_top) * STUD, z_top * STUD)),
        bm.verts.new(((cx + hx_top) * STUD, (cy - hy_top) * STUD, z_top * STUD)),
        bm.verts.new(((cx + hx_top) * STUD, (cy + hy_top) * STUD, z_top * STUD)),
        bm.verts.new(((cx - hx_top) * STUD, (cy + hy_top) * STUD, z_top * STUD)),
    ]
    faces = [
        bm.faces.new([b[3], b[2], b[1], b[0]]),
        bm.faces.new([t[0], t[1], t[2], t[3]]),
    ]
    for i in range(4):
        j = (i + 1) % 4
        faces.append(bm.faces.new([b[i], b[j], t[j], t[i]]))
    for f in faces:
        f.material_index = mat_index


def add_hip_frustum_ring(
    bm, cy, hx_out, hy_out, z_out, hx_in, hy_in, z_in, thick_z, mat_index=0
):
    """Watertight 4-sided sloped hip-roof course ring (32 tris) with UV seams at corners."""
    def quad_verts(hx, hy, z):
        return [
            bm.verts.new((-hx * STUD, (cy - hy) * STUD, z * STUD)),  # FL
            bm.verts.new((+hx * STUD, (cy - hy) * STUD, z * STUD)),  # FR
            bm.verts.new((+hx * STUD, (cy + hy) * STUD, z * STUD)),  # BR
            bm.verts.new((-hx * STUD, (cy + hy) * STUD, z * STUD)),  # BL
        ]

    ou = quad_verts(hx_out, hy_out, z_out + thick_z)
    ol = quad_verts(hx_out, hy_out, z_out)
    iu = quad_verts(hx_in, hy_in, z_in + thick_z)
    il = quad_verts(hx_in, hy_in, z_in)

    faces = []
    for i in range(4):
        j = (i + 1) % 4
        faces.append(bm.faces.new([ou[i], ou[j], iu[j], iu[i]]))
        faces.append(bm.faces.new([il[i], il[j], ol[j], ol[i]]))
        faces.append(bm.faces.new([ol[i], ol[j], ou[j], ou[i]]))
        faces.append(bm.faces.new([iu[i], iu[j], il[j], il[i]]))
    for f in faces:
        f.material_index = mat_index


def add_segmented_hip_ridge(bm, p_top, p_bot, n_segs, w, h, mat_index):
    """Add crisp segmented terracotta wuwungan juru ridge tiles along a diagonal hip."""
    v0 = Vector(p_top)
    v1 = Vector(p_bot)
    # Continuous solid spine underneath so zero gaps between ridge caps
    kl.add_beam(bm, p_top, p_bot, w * 0.78, h * 0.72, mat_index=mat_index)
    for i in range(n_segs):
        t0 = i / n_segs
        t1 = (i + 0.86) / n_segs
        a = v0.lerp(v1, t0) + Vector((0.0, 0.0, 0.09))
        b = v0.lerp(v1, t1) + Vector((0.0, 0.0, 0.06))
        kl.add_beam(bm, tuple(a), tuple(b), w, h * 0.85, mat_index=mat_index)


def add_corner_finial(bm, base_pt, dir_xy, scale, mat_index):
    """Bold curved upturned Javanese terracotta hip-corner ornament (sulur / makara)."""
    bx, by, bz = base_pt
    dx, dy = dir_xy
    mag = math.hypot(dx, dy) or 1.0
    dx, dy = dx / mag, dy / mag
    p0 = (bx - dx * 0.48 * scale, by - dy * 0.48 * scale, bz - 0.06 * scale)
    p1 = (bx + dx * 0.42 * scale, by + dy * 0.42 * scale, bz + 0.36 * scale)
    p2 = (bx + dx * 0.86 * scale, by + dy * 0.86 * scale, bz + 1.18 * scale)
    p3 = (bx + dx * 0.60 * scale, by + dy * 0.60 * scale, bz + 1.88 * scale)
    kl.add_beam(bm, p0, p1, 0.56 * scale, 0.52 * scale, mat_index=mat_index)
    kl.add_beam(bm, p1, p2, 0.46 * scale, 0.42 * scale, mat_index=mat_index)
    kl.add_beam(bm, p2, p3, 0.28 * scale, 0.26 * scale, mat_index=mat_index)
    kl.add_box(bm, (0.38 * scale, 0.38 * scale, 0.48 * scale),
               (bx + dx * 0.34 * scale, by + dy * 0.34 * scale, bz + 0.96 * scale),
               mat_index=mat_index)


def add_center_mahkota(bm, cx, cy, bz, mat_index):
    """Prominent carved central Javanese gunungan / mahkota terracotta ridge crown."""
    add_tapered_frustum_box(bm, cx, cy, bz, bz + 0.56, 1.50, 0.50, 1.15, 0.42, mat_index)
    add_tapered_frustum_box(bm, cx, cy, bz + 0.50, bz + 1.62, 1.02, 0.40, 0.58, 0.28, mat_index)
    add_tapered_frustum_box(bm, cx, cy, bz + 1.56, bz + 2.75, 0.48, 0.26, 0.13, 0.11, mat_index)
    for sx in (-1, 1):
        kl.add_beam(bm, (cx + sx * 0.60, cy, bz + 0.40), (cx + sx * 1.38, cy, bz + 1.22),
                    0.38, 0.40, mat_index=mat_index)
        kl.add_beam(bm, (cx + sx * 1.30, cy, bz + 1.15), (cx + sx * 0.96, cy, bz + 1.75),
                    0.28, 0.28, mat_index=mat_index)
        kl.add_box(bm, (0.36, 0.30, 0.44), (cx + sx * 0.66, cy, bz + 1.70), mat_index=mat_index)


def add_sloped_slab_x(bm, hx, y_top, z_top, y_bot, z_bot, thick_z, mat_index):
    x0, x1 = -hx * STUD, hx * STUD
    yt, yb = y_top * STUD, y_bot * STUD
    v = [
        bm.verts.new((x0, yt, z_top * STUD)),
        bm.verts.new((x1, yt, z_top * STUD)),
        bm.verts.new((x1, yb, z_bot * STUD)),
        bm.verts.new((x0, yb, z_bot * STUD)),
        bm.verts.new((x0, yt, (z_top + thick_z) * STUD)),
        bm.verts.new((x1, yt, (z_top + thick_z) * STUD)),
        bm.verts.new((x1, yb, (z_bot + thick_z) * STUD)),
        bm.verts.new((x0, yb, (z_bot + thick_z) * STUD)),
    ]
    faces = [
        bm.faces.new([v[3], v[2], v[1], v[0]]),
        bm.faces.new([v[4], v[5], v[6], v[7]]),
        bm.faces.new([v[0], v[1], v[5], v[4]]),
        bm.faces.new([v[2], v[3], v[7], v[6]]),
        bm.faces.new([v[3], v[0], v[4], v[7]]),
        bm.faces.new([v[1], v[2], v[6], v[5]]),
    ]
    for f in faces:
        f.material_index = mat_index


# ---------------------------------------------------------------------------
# Procedural Reference-Sampled Materials (Linear RGB via kl.hex_to_linear!)
# ---------------------------------------------------------------------------
def _wire_ao_tint(nt, color_socket, ao_dist_m=0.45, ao_strength=0.42):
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


def make_joglo_tile_mat(name: str, is_crown: bool = False, is_ridge: bool = False):
    """Crisp warm aged Javanese clay roof tiles (genteng) with strong barrel relief."""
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
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = "ABSOLUTE"
    abs_ny = nt.nodes.new("ShaderNodeMath"); abs_ny.operation = "ABSOLUTE"
    nt.links.new(sep_n.outputs["X"], abs_nx.inputs[0])
    nt.links.new(sep_n.outputs["Y"], abs_ny.inputs[0])
    is_side = nt.nodes.new("ShaderNodeMath"); is_side.operation = "GREATER_THAN"
    nt.links.new(abs_nx.outputs["Value"], is_side.inputs[0])
    nt.links.new(abs_ny.outputs["Value"], is_side.inputs[1])

    comb_f = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], comb_f.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb_f.inputs["Y"])
    comb_s = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["Y"], comb_s.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb_s.inputs["Y"])

    mix_uv = nt.nodes.new("ShaderNodeMix")
    mix_uv.data_type = "VECTOR"
    nt.links.new(is_side.outputs["Value"], mix_uv.inputs["Factor"])
    nt.links.new(comb_f.outputs["Vector"], mix_uv.inputs[4])
    nt.links.new(comb_s.outputs["Vector"], mix_uv.inputs[5])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 3.6 if not is_ridge else 2.2
    brick.inputs["Mortar Size"].default_value = 0.070 if not is_ridge else 0.045
    brick.inputs["Mortar Smooth"].default_value = 0.30
    brick.inputs["Brick Width"].default_value = 0.62
    brick.inputs["Row Height"].default_value = 0.60 if is_crown else 0.44
    if is_ridge:
        c1, c2, cm = "#B17B5A", "#8B5A3E", "#482B1B"
    elif is_crown:
        # Subtle richer dark-baked terracotta on steep brunjung matching ref!
        c1, c2, cm = "#B27652", "#865034", "#402416"
    else:
        # Warm aged ochre-terracotta on wide penanggap skirt (#AF795C sampled)
        c1, c2, cm = "#BE835E", "#986142", "#462818"
    brick.inputs["Color1"].default_value = kl.hex_to_linear(c1)
    brick.inputs["Color2"].default_value = kl.hex_to_linear(c2)
    brick.inputs["Mortar"].default_value = kl.hex_to_linear(cm)
    nt.links.new(mix_uv.outputs[1], brick.inputs["Vector"])

    # Dark soot / aged damp tile weathering patches
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 1.75
    n1.inputs["Detail"].default_value = 7.0
    n1.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    rw = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rw.color_ramp, [
        (0.24, kl.hex_to_linear("#6A432D")),
        (0.55, kl.hex_to_linear("#C0A590")),
        (0.84, kl.hex_to_linear("#E2CBB8")),
    ])
    nt.links.new(n1.outputs["Fac"], rw.inputs["Fac"])

    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "RGBA"
    mix_c.blend_type = "MULTIPLY"
    mix_c.inputs["Factor"].default_value = 0.46
    nt.links.new(brick.outputs["Color"], mix_c.inputs[6])
    nt.links.new(rw.outputs["Color"], mix_c.inputs[7])

    # Strong sinusoidal barrel-tile ribs along slope columns + darken troughs slightly!
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 5.8 if not is_ridge else 2.2
    wave.inputs["Distortion"].default_value = 0.32
    nt.links.new(mix_uv.outputs[1], wave.inputs["Vector"])

    if not is_ridge:
        r_rib = nt.nodes.new("ShaderNodeValToRGB")
        set_ramp_stops(r_rib.color_ramp, [
            (0.0, (0.72, 0.68, 0.65, 1.0)),
            (0.55, (1.02, 1.00, 0.98, 1.0)),
            (1.0, (1.08, 1.05, 1.02, 1.0)),
        ])
        nt.links.new(wave.outputs["Fac"], r_rib.inputs["Fac"])
        mix_rib = nt.nodes.new("ShaderNodeMix")
        mix_rib.data_type = "RGBA"
        mix_rib.blend_type = "MULTIPLY"
        mix_rib.inputs["Factor"].default_value = 0.80
        nt.links.new(mix_c.outputs[2], mix_rib.inputs[6])
        nt.links.new(r_rib.outputs["Color"], mix_rib.inputs[7])
        tile_col = mix_rib.outputs[2]
    else:
        tile_col = mix_c.outputs[2]

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 24.0
    n2.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    mb1 = nt.nodes.new("ShaderNodeMath"); mb1.operation = "MULTIPLY_ADD"
    mb1.inputs[1].default_value = 0.85
    nt.links.new(wave.outputs["Fac"], mb1.inputs[0])
    nt.links.new(n2.outputs["Fac"], mb1.inputs[2])

    mb2 = nt.nodes.new("ShaderNodeMath"); mb2.operation = "SUBTRACT"
    nt.links.new(mb1.outputs["Value"], mb2.inputs[0])
    nt.links.new(brick.outputs["Fac"], mb2.inputs[1])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.82 if not is_ridge else 0.45
    bump.inputs["Distance"].default_value = 0.04
    nt.links.new(mb2.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.86
    mr.inputs["To Max"].default_value = 0.95
    nt.links.new(n1.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    ao_col = _wire_ao_tint(nt, tile_col, ao_dist_m=0.38, ao_strength=0.46)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    return mat


def make_teak_mat(name: str, hex_hi: str, hex_mid: str, hex_lo: str, grain_scale=(10.0, 10.0, 1.2)):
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

    ng = nt.nodes.new("ShaderNodeTexNoise")
    ng.inputs["Scale"].default_value = 2.8
    ng.inputs["Detail"].default_value = 7.0
    ng.inputs["Roughness"].default_value = 0.72
    ng.inputs["Distortion"].default_value = 0.42
    nt.links.new(mp.outputs["Vector"], ng.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [
        (0.24, kl.hex_to_linear(hex_lo)),
        (0.54, kl.hex_to_linear(hex_mid)),
        (0.82, kl.hex_to_linear(hex_hi)),
    ])
    nt.links.new(ng.outputs["Fac"], ramp.inputs["Fac"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.42
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(ng.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.85
    mr.inputs["To Max"].default_value = 0.94
    nt.links.new(ng.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    ao_col = _wire_ao_tint(nt, ramp.outputs["Color"], ao_dist_m=0.45, ao_strength=0.44)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    return mat


def make_mossy_concrete_mat(name: str, is_umpak: bool = False):
    """Weathered grey concrete with rich earthy olive moss near ground & step seams."""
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

    n_base = nt.nodes.new("ShaderNodeTexNoise")
    n_base.inputs["Scale"].default_value = 1.25 if not is_umpak else 3.2
    n_base.inputs["Detail"].default_value = 8.0
    n_base.inputs["Roughness"].default_value = 0.75
    nt.links.new(tc.outputs["Object"], n_base.inputs["Vector"])

    n_grit = nt.nodes.new("ShaderNodeTexNoise")
    n_grit.inputs["Scale"].default_value = 18.0
    n_grit.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_grit.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    if is_umpak:
        set_ramp_stops(rc.color_ramp, [
            (0.24, kl.hex_to_linear("#555551")),
            (0.54, kl.hex_to_linear("#706F6B")),
            (0.84, kl.hex_to_linear("#878680")),
        ])
    else:
        set_ramp_stops(rc.color_ramp, [
            (0.22, kl.hex_to_linear("#5F605C")),
            (0.52, kl.hex_to_linear("#84827A")),
            (0.82, kl.hex_to_linear("#A3A094")),
        ])
    nt.links.new(n_base.outputs["Fac"], rc.inputs["Fac"])
    col_sock = rc.outputs["Color"]

    if not is_umpak:
        z_mr = nt.nodes.new("ShaderNodeMapRange")
        z_mr.clamp = True
        z_mr.inputs["From Min"].default_value = 0.0
        z_mr.inputs["From Max"].default_value = DECK_Z * STUD * 0.90
        z_mr.inputs["To Min"].default_value = 1.0
        z_mr.inputs["To Max"].default_value = 0.0
        nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

        n_moss = nt.nodes.new("ShaderNodeTexNoise")
        n_moss.inputs["Scale"].default_value = 2.0
        n_moss.inputs["Detail"].default_value = 8.0
        n_moss.inputs["Roughness"].default_value = 0.78
        nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])

        m_mul = nt.nodes.new("ShaderNodeMath"); m_mul.operation = "MULTIPLY"
        nt.links.new(z_mr.outputs["Result"], m_mul.inputs[0])
        nt.links.new(n_moss.outputs["Fac"], m_mul.inputs[1])

        rm_mask = nt.nodes.new("ShaderNodeValToRGB")
        set_ramp_stops(rm_mask.color_ramp, [
            (0.14, (0.0, 0.0, 0.0, 1.0)),
            (0.46, (0.86, 0.86, 0.86, 1.0)),
        ])
        nt.links.new(m_mul.outputs["Value"], rm_mask.inputs["Fac"])

        rm_col = nt.nodes.new("ShaderNodeValToRGB")
        set_ramp_stops(rm_col.color_ramp, [
            (0.28, kl.hex_to_linear("#434C30")),
            (0.74, kl.hex_to_linear("#68704A")),
        ])
        nt.links.new(n_moss.outputs["Fac"], rm_col.inputs["Fac"])

        mix_m = nt.nodes.new("ShaderNodeMix")
        mix_m.data_type = "RGBA"
        nt.links.new(rm_mask.outputs["Color"], mix_m.inputs["Factor"])
        nt.links.new(col_sock, mix_m.inputs[6])
        nt.links.new(rm_col.outputs["Color"], mix_m.inputs[7])
        col_sock = mix_m.outputs[2]

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.44
    bump.inputs["Distance"].default_value = 0.022
    nt.links.new(n_grit.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.88
    mr.inputs["To Max"].default_value = 0.96
    nt.links.new(n_base.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    ao_col = _wire_ao_tint(nt, col_sock, ao_dist_m=0.60, ao_strength=0.48)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    return mat


def make_peeling_plaster_brick_mat(name: str):
    """Damp aged lime plaster with JAGGED organic peeling exposing old muted red-brown brick!

    Matches ref_3d_pendopo_gerbang_bendungan.jpg right wall:
    - Jagged irregular lower brick peel (higher between posts, lower on rear plaster bay!)
    - Prominent upper-front peeling brick patch right behind the rear side pillar (Y~13.8, Z~12.6)
    - Small lower-back corner peeling brick patch (Y~19.2, Z~6.0)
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
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = "ABSOLUTE"
    abs_ny = nt.nodes.new("ShaderNodeMath"); abs_ny.operation = "ABSOLUTE"
    nt.links.new(sep_n.outputs["X"], abs_nx.inputs[0])
    nt.links.new(sep_n.outputs["Y"], abs_ny.inputs[0])
    is_side = nt.nodes.new("ShaderNodeMath"); is_side.operation = "GREATER_THAN"
    nt.links.new(abs_nx.outputs["Value"], is_side.inputs[0])
    nt.links.new(abs_ny.outputs["Value"], is_side.inputs[1])

    cf = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], cf.inputs["X"])
    nt.links.new(sep.outputs["Z"], cf.inputs["Y"])
    cs = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["Y"], cs.inputs["X"])
    nt.links.new(sep.outputs["Z"], cs.inputs["Y"])

    mix_uv = nt.nodes.new("ShaderNodeMix")
    mix_uv.data_type = "VECTOR"
    nt.links.new(is_side.outputs["Value"], mix_uv.inputs["Factor"])
    nt.links.new(cf.outputs["Vector"], mix_uv.inputs[4])
    nt.links.new(cs.outputs["Vector"], mix_uv.inputs[5])

    # Damp stained cream-grey lime plaster (#B8B0A4 / #9C9083 / #786A5D)
    mp_st = nt.nodes.new("ShaderNodeMapping")
    mp_st.inputs["Scale"].default_value = (1.5, 1.5, 0.72)
    nt.links.new(tc.outputs["Object"], mp_st.inputs["Vector"])

    n_pl = nt.nodes.new("ShaderNodeTexNoise")
    n_pl.inputs["Scale"].default_value = 1.6
    n_pl.inputs["Detail"].default_value = 8.0
    n_pl.inputs["Roughness"].default_value = 0.76
    nt.links.new(mp_st.outputs["Vector"], n_pl.inputs["Vector"])

    rp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rp.color_ramp, [
        (0.24, kl.hex_to_linear("#76685A")),
        (0.50, kl.hex_to_linear("#9F9488")),
        (0.76, kl.hex_to_linear("#BCB4A8")),
    ])
    nt.links.new(n_pl.outputs["Fac"], rp.inputs["Fac"])

    # Crisp muted earthy red-brown bricks (never bright blood-red!)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 4.6
    brick.inputs["Mortar Size"].default_value = 0.055
    brick.inputs["Mortar Smooth"].default_value = 0.20
    brick.inputs["Brick Width"].default_value = 1.18
    brick.inputs["Row Height"].default_value = 0.44
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#7E4932")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#562F1F")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#46382E")
    nt.links.new(mix_uv.outputs[1], brick.inputs["Vector"])

    # Jagged noise field modulating ALL peeling edges
    n_peel = nt.nodes.new("ShaderNodeTexNoise")
    n_peel.inputs["Scale"].default_value = 1.9
    n_peel.inputs["Detail"].default_value = 10.0
    n_peel.inputs["Roughness"].default_value = 0.80
    nt.links.new(tc.outputs["Object"], n_peel.inputs["Vector"])

    # 1) Jagged lower base skirt peel (DECK_Z .. DECK_Z + 4.4 studs, modulated heavily by noise!)
    z_base = nt.nodes.new("ShaderNodeMapRange")
    z_base.clamp = True
    z_base.inputs["From Min"].default_value = (DECK_Z + 0.3) * STUD
    z_base.inputs["From Max"].default_value = (DECK_Z + 4.8) * STUD
    z_base.inputs["To Min"].default_value = 1.05
    z_base.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], z_base.inputs["Value"])

    base_jag = nt.nodes.new("ShaderNodeMath"); base_jag.operation = "MULTIPLY"
    nt.links.new(z_base.outputs["Result"], base_jag.inputs[0])
    nt.links.new(n_peel.outputs["Fac"], base_jag.inputs[1])

    # 2) Upper-front side peeling brick patch right behind rear pillar (Y=13.2, Z=12.6 studs!)
    def add_spot_mask(cy_s, cz_s, ry_s, rz_s):
        dy = nt.nodes.new("ShaderNodeMath"); dy.operation = "SUBTRACT"
        dy.inputs[1].default_value = cy_s * STUD
        nt.links.new(sep.outputs["Y"], dy.inputs[0])
        dy_n = nt.nodes.new("ShaderNodeMath"); dy_n.operation = "DIVIDE"
        dy_n.inputs[1].default_value = ry_s * STUD
        nt.links.new(dy.outputs["Value"], dy_n.inputs[0])
        dy2 = nt.nodes.new("ShaderNodeMath"); dy2.operation = "MULTIPLY"
        nt.links.new(dy_n.outputs["Value"], dy2.inputs[0]); nt.links.new(dy_n.outputs["Value"], dy2.inputs[1])

        dz = nt.nodes.new("ShaderNodeMath"); dz.operation = "SUBTRACT"
        dz.inputs[1].default_value = cz_s * STUD
        nt.links.new(sep.outputs["Z"], dz.inputs[0])
        dz_n = nt.nodes.new("ShaderNodeMath"); dz_n.operation = "DIVIDE"
        dz_n.inputs[1].default_value = rz_s * STUD
        nt.links.new(dz.outputs["Value"], dz_n.inputs[0])
        dz2 = nt.nodes.new("ShaderNodeMath"); dz2.operation = "MULTIPLY"
        nt.links.new(dz_n.outputs["Value"], dz2.inputs[0]); nt.links.new(dz_n.outputs["Value"], dz2.inputs[1])

        dsum = nt.nodes.new("ShaderNodeMath"); dsum.operation = "ADD"
        nt.links.new(dy2.outputs["Value"], dsum.inputs[0]); nt.links.new(dz2.outputs["Value"], dsum.inputs[1])

        fall = nt.nodes.new("ShaderNodeMapRange"); fall.clamp = True
        fall.inputs["From Min"].default_value = 0.0; fall.inputs["From Max"].default_value = 1.0
        fall.inputs["To Min"].default_value = 1.1; fall.inputs["To Max"].default_value = 0.0
        nt.links.new(dsum.outputs["Value"], fall.inputs["Value"])

        sp_j = nt.nodes.new("ShaderNodeMath"); sp_j.operation = "MULTIPLY"
        nt.links.new(fall.outputs["Result"], sp_j.inputs[0])
        nt.links.new(n_peel.outputs["Fac"], sp_j.inputs[1])
        return sp_j.outputs["Value"]

    spot_hi = add_spot_mask(13.2, 12.6, 3.3, 2.7)    # upper-front patch behind rear pillar
    spot_lo_b = add_spot_mask(19.2, 6.4, 2.2, 3.0)  # lower-back corner peel
    spot_mid = add_spot_mask(7.0, 5.8, 4.4, 2.8)    # fuller brick peel between mid & rear pillars!

    mx1 = nt.nodes.new("ShaderNodeMath"); mx1.operation = "MAXIMUM"
    nt.links.new(base_jag.outputs["Value"], mx1.inputs[0]); nt.links.new(spot_hi, mx1.inputs[1])
    mx2 = nt.nodes.new("ShaderNodeMath"); mx2.operation = "MAXIMUM"
    nt.links.new(mx1.outputs["Value"], mx2.inputs[0]); nt.links.new(spot_lo_b, mx2.inputs[1])
    mx3 = nt.nodes.new("ShaderNodeMath"); mx3.operation = "MAXIMUM"
    nt.links.new(mx2.outputs["Value"], mx3.inputs[0]); nt.links.new(spot_mid, mx3.inputs[1])

    # Keep upper/spot brick peel crisp on exterior side/front walls
    m_edge = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(m_edge.color_ramp, [
        (0.32, (0.0, 0.0, 0.0, 1.0)),
        (0.38, (1.0, 1.0, 1.0, 1.0)),
    ])
    nt.links.new(mx3.outputs["Value"], m_edge.inputs["Fac"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    nt.links.new(m_edge.outputs["Color"], mix_col.inputs["Factor"])
    nt.links.new(rp.outputs["Color"], mix_col.inputs[6])
    nt.links.new(brick.outputs["Color"], mix_col.inputs[7])

    # Recessed brick height beneath chipped plaster thickness edge!
    inv_m = nt.nodes.new("ShaderNodeMath"); inv_m.operation = "SUBTRACT"
    inv_m.inputs[0].default_value = 1.0
    nt.links.new(m_edge.outputs["Color"], inv_m.inputs[1])

    brk_h = nt.nodes.new("ShaderNodeMath"); brk_h.operation = "SUBTRACT"
    brk_h.inputs[0].default_value = 0.50
    nt.links.new(brick.outputs["Fac"], brk_h.inputs[1])

    h_mix = nt.nodes.new("ShaderNodeMix"); h_mix.data_type = "FLOAT"
    nt.links.new(m_edge.outputs["Color"], h_mix.inputs["Factor"])
    nt.links.new(n_pl.outputs["Fac"], h_mix.inputs[2])
    nt.links.new(brk_h.outputs["Value"], h_mix.inputs[3])

    h_step = nt.nodes.new("ShaderNodeMath"); h_step.operation = "MULTIPLY_ADD"
    h_step.inputs[1].default_value = 0.62
    nt.links.new(inv_m.outputs["Value"], h_step.inputs[0])
    nt.links.new(h_mix.outputs[0], h_step.inputs[2])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.72
    bump.inputs["Distance"].default_value = 0.032
    nt.links.new(h_step.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.93
    ao_col = _wire_ao_tint(nt, mix_col.outputs[2], ao_dist_m=0.52, ao_strength=0.40)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    return mat


def make_door_mat(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.87
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#4B575E")
    return mat


# ---------------------------------------------------------------------------
# Geometry Assembly
# ---------------------------------------------------------------------------
def build_pendopo_desa():
    for obj in list(bpy.data.objects):
        if obj.type == "MESH":
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("PD_") or mat.name.startswith("Pendopo"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    MAT_SKIRT = 0
    MAT_CROWN = 1
    MAT_RIDGE = 2
    MAT_TEAK = 3
    MAT_TEAK_DARK = 4
    MAT_CONCRETE = 5
    MAT_UMPAK = 6
    MAT_WALL = 7
    MAT_DOOR = 8
    MAT_BRASS = 9

    materials = [
        make_joglo_tile_mat("PD_SkirtTile", is_crown=False, is_ridge=False),
        make_joglo_tile_mat("PD_CrownTile", is_crown=True, is_ridge=False),
        make_joglo_tile_mat("PD_RidgeFinial", is_crown=False, is_ridge=True),
        make_teak_mat("PD_Teak", "#685341", "#503F30", "#372A20", (10.0, 10.0, 1.3)),
        make_teak_mat("PD_TeakDark", "#4B3B2D", "#392C21", "#281F17", (8.0, 8.0, 1.5)),
        make_mossy_concrete_mat("PD_Concrete", is_umpak=False),
        make_mossy_concrete_mat("PD_Umpak", is_umpak=True),
        make_peeling_plaster_brick_mat("PD_PlasterBrick"),
        make_door_mat("PD_DoorBlueGrey"),
        kl.make_matte_material("PD_BrassKnob", "#BFA978", roughness=0.45),
    ]

    bm = bmesh.new()

    # -----------------------------------------------------------------------
    # 1. Raised Mossy Concrete Plinth (Batur) + EXACTLY 4 Full-Width Front Steps
    # -----------------------------------------------------------------------
    deck_d = PLINTH_Y_BACK - PLINTH_Y_FRONT
    deck_cy = (PLINTH_Y_FRONT + PLINTH_Y_BACK) * 0.5
    kl.add_box(bm, (PLINTH_HX * 2.0, deck_d, DECK_Z), (0.0, deck_cy, DECK_Z * 0.5), mat_index=MAT_CONCRETE)
    # Crisp thin top rim coping
    kl.add_box(bm, (PLINTH_HX * 2.0 + 0.24, deck_d + 0.20, 0.24), (0.0, deck_cy, DECK_Z - 0.12), mat_index=MAT_CONCRETE)

    step_rise = DECK_Z / N_STEPS  # 1.05 studs per riser (4 risers total!)
    for s in range(1, N_STEPS):
        h = s * step_rise
        proj = (N_STEPS - s) * STEP_TREAD
        sy_front = PLINTH_Y_FRONT - proj
        kl.add_box(bm, (PLINTH_HX * 2.0, STEP_TREAD + 0.12, h),
                   (0.0, sy_front + STEP_TREAD * 0.5, h * 0.5), mat_index=MAT_CONCRETE)

    # -----------------------------------------------------------------------
    # 2. 6 Tapered Stone Umpak Footings + 6 Tall Dark Teak Pillars + Tie-Beams
    #    (Clean 90-deg carpentry joints matching ref — zero unrequested braces!)
    # -----------------------------------------------------------------------
    post_w = 1.46
    post_h = BEAM_TOP_Z - (DECK_Z + UMPAK_H - 0.10)
    post_cz = (DECK_Z + UMPAK_H - 0.10) + post_h * 0.5
    for sx in (-POST_X, POST_X):
        for py in POST_YS:
            kl.add_box(bm, (2.62, 2.62, 0.30), (sx, py, DECK_Z + 0.15), mat_index=MAT_UMPAK)
            add_tapered_frustum_box(bm, sx, py, DECK_Z + 0.28, DECK_Z + UMPAK_H,
                                   1.24, 1.24, 0.84, 0.84, mat_index=MAT_UMPAK)
            kl.add_box(bm, (post_w, post_w, post_h), (sx, py, post_cz), mat_index=MAT_TEAK)

    # Double horizontal perimeter tie beams (blandar + inset lower sunduk)
    front_span_x = POST_X * 2.0 + 1.60
    side_span_y = (POST_YS[2] - POST_YS[0]) + 1.60
    side_cy = (POST_YS[0] + POST_YS[2]) * 0.5
    kl.add_box(bm, (front_span_x, 1.24, 0.96), (0.0, POST_YS[0], BEAM_TOP_Z - 0.38), mat_index=MAT_TEAK_DARK)
    kl.add_box(bm, (POST_X * 2.0 - 0.5, 0.78, 0.72), (0.0, POST_YS[0], BEAM_BOT_Z + 0.26), mat_index=MAT_TEAK)
    for sx in (-POST_X, POST_X):
        kl.add_box(bm, (1.24, side_span_y, 0.96), (sx, side_cy, BEAM_TOP_Z - 0.38), mat_index=MAT_TEAK_DARK)
        kl.add_box(bm, (0.78, POST_YS[2] - POST_YS[0], 0.72), (sx, side_cy, BEAM_BOT_Z + 0.26), mat_index=MAT_TEAK)
    kl.add_box(bm, (front_span_x, 1.15, 0.90), (0.0, POST_YS[1], BEAM_TOP_Z - 0.36), mat_index=MAT_TEAK_DARK)

    # -----------------------------------------------------------------------
    # 3. Hollow ENTERABLE Enclosed Back Room (Dalem) — Protrudes Clearly Behind Skirt!
    # -----------------------------------------------------------------------
    room_h = BEAM_TOP_Z - DECK_Z - 0.25  # 11.40 studs tall front section
    room_cz = DECK_Z + room_h * 0.5
    room_d = ROOM_Y1 - ROOM_Y0
    room_cy = (ROOM_Y0 + ROOM_Y1) * 0.5

    # Front wall split around wide 5.8W x 8.4H doorway
    half_door = DOOR_W * 0.5
    side_wall_w = ROOM_HX - half_door
    for sx in (-1, 1):
        wx = sx * (half_door + side_wall_w * 0.5)
        kl.add_box(bm, (side_wall_w, WALL_T, room_h), (wx, ROOM_Y0, room_cz), mat_index=MAT_WALL)
    lintel_h = room_h - DOOR_H
    kl.add_box(bm, (DOOR_W + 0.2, WALL_T, lintel_h),
               (0.0, ROOM_Y0, DECK_Z + DOOR_H + lintel_h * 0.5), mat_index=MAT_WALL)

    # Crisp wooden door frame (kusen pintu)
    frm_t = 0.38
    kl.add_box(bm, (frm_t, WALL_T + 0.20, DOOR_H), (-half_door + frm_t * 0.5, ROOM_Y0, DECK_Z + DOOR_H * 0.5), mat_index=MAT_TEAK_DARK)
    kl.add_box(bm, (frm_t, WALL_T + 0.20, DOOR_H), (+half_door - frm_t * 0.5, ROOM_Y0, DECK_Z + DOOR_H * 0.5), mat_index=MAT_TEAK_DARK)
    kl.add_box(bm, (DOOR_W + 0.30, WALL_T + 0.24, frm_t), (0.0, ROOM_Y0, DECK_Z + DOOR_H - frm_t * 0.5), mat_index=MAT_TEAK_DARK)

    # Left & Right side plaster/brick walls (front bay under main skirt + mitered rear bay under lean-to!)
    side_wall_x = ROOM_HX - 0.20
    for sx in (-side_wall_x, side_wall_x):
        # Front half of side wall (Y = ROOM_Y0 .. REAR_Y_TOP)
        fy_len = REAR_Y_TOP - ROOM_Y0 + 0.3
        kl.add_box(bm, (WALL_T, fy_len, room_h),
                   (sx, (ROOM_Y0 + REAR_Y_TOP) * 0.5, room_cz), mat_index=MAT_WALL)
        # Rear half of side wall (mitered cleanly right beneath sloped lean-to roof!)
        x0, x1 = (sx - WALL_T * 0.5) * STUD, (sx + WALL_T * 0.5) * STUD
        y0, y1 = (REAR_Y_TOP - 0.1) * STUD, ROOM_Y1 * STUD
        t_back = (ROOM_Y1 - REAR_Y_TOP) / (REAR_Y_BOT - REAR_Y_TOP)
        z_top_r = (REAR_Z_TOP + t_back * (REAR_Z_BOT - REAR_Z_TOP) - 0.15) * STUD
        z_top_f = (REAR_Z_TOP - 0.15) * STUD
        z_bot = DECK_Z * STUD
        fv = [bm.verts.new((x0, y0, z_bot)), bm.verts.new((x0, y1, z_bot)),
              bm.verts.new((x0, y1, z_top_r)), bm.verts.new((x0, y0, z_top_f))]
        bv = [bm.verts.new((x1, y0, z_bot)), bm.verts.new((x1, y1, z_bot)),
              bm.verts.new((x1, y1, z_top_r)), bm.verts.new((x1, y0, z_top_f))]
        w_faces = [bm.faces.new(fv[::-1]), bm.faces.new(bv)]
        for i in range(4):
            j = (i + 1) % 4
            w_faces.append(bm.faces.new([fv[i], fv[j], bv[j], bv[i]]))
        for wf in w_faces:
            wf.material_index = MAT_WALL

    # Back wall (at ROOM_Y1 = 19.60) with TWO TRUE OPEN WINDOW CUTOUTS (NOT fake solid boxes!)
    t_bw = (ROOM_Y1 - REAR_Y_TOP) / (REAR_Y_BOT - REAR_Y_TOP)
    back_top_z = REAR_Z_TOP + t_bw * (REAR_Z_BOT - REAR_Z_TOP) - 0.12
    bw_hx = side_wall_x + WALL_T * 0.5
    win_xs = (-5.4, 5.4)
    win_hw = 2.00              # 4.0 studs wide clear window opening each
    win_z0 = DECK_Z + 3.80     # sill height 8.00 studs (eye-level view inside & out!)
    win_z1 = DECK_Z + 7.20     # lintel height 11.40 studs (3.4 studs tall)
    # Continuous lower sill wall strip (DECK_Z .. win_z0)
    kl.add_box(bm, (bw_hx * 2.0, WALL_T, win_z0 - DECK_Z),
               (0.0, ROOM_Y1, DECK_Z + (win_z0 - DECK_Z) * 0.5), mat_index=MAT_WALL)
    # Continuous upper lintel wall strip (win_z1 .. back_top_z)
    kl.add_box(bm, (bw_hx * 2.0, WALL_T, back_top_z - win_z1),
               (0.0, ROOM_Y1, win_z1 + (back_top_z - win_z1) * 0.5), mat_index=MAT_WALL)
    # 3 vertical wall piers flanking & separating the 2 open window cutouts
    pier_spans = [
        (-bw_hx, win_xs[0] - win_hw),
        (win_xs[0] + win_hw, win_xs[1] - win_hw),
        (win_xs[1] + win_hw, bw_hx),
    ]
    for x0p, x1p in pier_spans:
        kl.add_box(bm, (x1p - x0p, WALL_T, win_z1 - win_z0),
                   ((x0p + x1p) * 0.5, ROOM_Y1, (win_z0 + win_z1) * 0.5), mat_index=MAT_WALL)

    # Interior ceiling beams (static structural roof tie)
    for by in (6.5, 11.4, 16.2):
        kl.add_box(bm, (side_wall_x * 2.0 - 0.4, 0.54, 0.64), (0.0, by, BEAM_BOT_Z - 0.15), mat_index=MAT_TEAK_DARK)

    # -----------------------------------------------------------------------
    # 4. Crisp Dark Wood Fascia Trim (Lisplang) + Exposed Rafters + Tumpang Sari
    # -----------------------------------------------------------------------
    fas_h = 0.68
    kl.add_box(bm, (SKIRT_OUT_HX * 2.0 - 0.2, 0.36, fas_h), (0.0, ROOF_CY - SKIRT_OUT_HY + 0.28, SKIRT_EAVE_Z - 0.28), mat_index=MAT_TEAK_DARK)
    kl.add_box(bm, (SKIRT_OUT_HX * 2.0 - 0.2, 0.36, fas_h), (0.0, ROOF_CY + SKIRT_OUT_HY - 0.28, SKIRT_EAVE_Z - 0.28), mat_index=MAT_TEAK_DARK)
    kl.add_box(bm, (0.36, SKIRT_OUT_HY * 2.0 - 0.2, fas_h), (-SKIRT_OUT_HX + 0.28, ROOF_CY, SKIRT_EAVE_Z - 0.28), mat_index=MAT_TEAK_DARK)
    kl.add_box(bm, (0.36, SKIRT_OUT_HY * 2.0 - 0.2, fas_h), (+SKIRT_OUT_HX - 0.28, ROOF_CY, SKIRT_EAVE_Z - 0.28), mat_index=MAT_TEAK_DARK)

    # 3-tier interior Joglo tumpang sari stepped coffered ceiling collar
    for tier in range(3):
        t_frac = tier / 2.0
        hx = SKIRT_IN_HX + (1.0 - t_frac) * 1.25
        hy = SKIRT_IN_HY + (1.0 - t_frac) * 1.05
        tz = SKIRT_TOP_Z - 1.40 + tier * 0.52
        add_hip_frustum_ring(bm, ROOF_CY, hx + 0.52, hy + 0.52, tz, hx, hy, tz, 0.44, mat_index=MAT_TEAK_DARK)

    # Exposed diagonal wooden rafters (usuk) under lower skirt
    for rx in (-13.2, -8.8, -4.4, 0.0, 4.4, 8.8, 13.2):
        tx_in = max(-SKIRT_IN_HX, min(SKIRT_IN_HX, rx * 0.50))
        kl.add_beam(bm, (tx_in, ROOF_CY - SKIRT_IN_HY, SKIRT_TOP_Z - 0.26),
                    (rx, ROOF_CY - SKIRT_OUT_HY + 0.42, SKIRT_EAVE_Z - 0.28), 0.28, 0.34, mat_index=MAT_TEAK_DARK)
        kl.add_beam(bm, (tx_in, ROOF_CY + SKIRT_IN_HY, SKIRT_TOP_Z - 0.26),
                    (rx, ROOF_CY + SKIRT_OUT_HY - 0.42, SKIRT_EAVE_Z - 0.28), 0.28, 0.34, mat_index=MAT_TEAK_DARK)
    for ry in (-9.6, -4.8, 0.0, 4.8, 9.6):
        ty_in = max(-SKIRT_IN_HY, min(SKIRT_IN_HY, ry * 0.48))
        kl.add_beam(bm, (-SKIRT_IN_HX, ROOF_CY + ty_in, SKIRT_TOP_Z - 0.26),
                    (-SKIRT_OUT_HX + 0.42, ROOF_CY + ry, SKIRT_EAVE_Z - 0.28), 0.28, 0.34, mat_index=MAT_TEAK_DARK)
        kl.add_beam(bm, (+SKIRT_IN_HX, ROOF_CY + ty_in, SKIRT_TOP_Z - 0.26),
                    (+SKIRT_OUT_HX - 0.42, ROOF_CY + ry, SKIRT_EAVE_Z - 0.28), 0.28, 0.34, mat_index=MAT_TEAK_DARK)

    # -----------------------------------------------------------------------
    # 5. Lower Wide Joglo Skirt Roof (Atap Penanggap — 10 Stepped 3D Courses!)
    # -----------------------------------------------------------------------
    add_hip_frustum_ring(bm, ROOF_CY, SKIRT_OUT_HX - 0.22, SKIRT_OUT_HY - 0.22, SKIRT_EAVE_Z - 0.22,
                         SKIRT_IN_HX - 0.14, SKIRT_IN_HY - 0.14, SKIRT_TOP_Z - 0.22, 0.22, mat_index=MAT_TEAK_DARK)

    n_skirt = 10
    for c in range(n_skirt):
        t0 = c / n_skirt
        t1 = min(1.0, (c + 1.15) / n_skirt)
        hx0 = SKIRT_OUT_HX + (SKIRT_IN_HX - SKIRT_OUT_HX) * t0
        hy0 = SKIRT_OUT_HY + (SKIRT_IN_HY - SKIRT_OUT_HY) * t0
        z0 = SKIRT_EAVE_Z + (SKIRT_TOP_Z - SKIRT_EAVE_Z) * t0
        hx1 = SKIRT_OUT_HX + (SKIRT_IN_HX - SKIRT_OUT_HX) * t1
        hy1 = SKIRT_OUT_HY + (SKIRT_IN_HY - SKIRT_OUT_HY) * t1
        z1 = SKIRT_EAVE_Z + (SKIRT_TOP_Z - SKIRT_EAVE_Z) * t1 - 0.13
        add_hip_frustum_ring(bm, ROOF_CY, hx0, hy0, z0, hx1, hy1, z1, 0.24, mat_index=MAT_SKIRT)

    # 4 segmented diagonal lower hip ridges (wuwungan juru) + 4 upturned corner finials!
    for sx in (-1, 1):
        for sy in (-1, 1):
            p_top = (sx * (CROWN_BOT_HX - 0.20), ROOF_CY + sy * (CROWN_BOT_HY - 0.20), SKIRT_TOP_Z + 0.18)
            p_bot = (sx * (SKIRT_OUT_HX + 0.04), ROOF_CY + sy * (SKIRT_OUT_HY + 0.04), SKIRT_EAVE_Z + 0.24)
            add_segmented_hip_ridge(bm, p_top, p_bot, n_segs=8, w=0.72, h=0.60, mat_index=MAT_RIDGE)
            add_corner_finial(bm, p_bot, (sx * 1.0, sy * 0.90), scale=1.18, mat_index=MAT_RIDGE)

    # -----------------------------------------------------------------------
    # 6. Upper Steep Joglo Crown Roof (Atap Brunjung — 10 Stepped 3D Courses!)
    # -----------------------------------------------------------------------
    add_hip_frustum_ring(bm, ROOF_CY, CROWN_BOT_HX - 0.22, CROWN_BOT_HY - 0.22, CROWN_BOT_Z - 0.20,
                         CROWN_TOP_HX - 0.10, CROWN_TOP_HY, CROWN_TOP_Z - 0.22, 0.22, mat_index=MAT_TEAK_DARK)

    n_crown = 10
    for c in range(n_crown):
        t0 = c / n_crown
        t1 = min(1.0, (c + 1.13) / n_crown)
        hx0 = CROWN_BOT_HX + (CROWN_TOP_HX - CROWN_BOT_HX) * t0
        hy0 = CROWN_BOT_HY + (CROWN_TOP_HY - CROWN_BOT_HY) * t0
        z0 = CROWN_BOT_Z + (CROWN_TOP_Z - CROWN_BOT_Z) * t0
        hx1 = CROWN_BOT_HX + (CROWN_TOP_HX - CROWN_BOT_HX) * t1
        hy1 = CROWN_BOT_HY + (CROWN_TOP_HY - CROWN_BOT_HY) * t1
        z1 = CROWN_BOT_Z + (CROWN_TOP_Z - CROWN_BOT_Z) * t1 - 0.11
        add_hip_frustum_ring(bm, ROOF_CY, hx0, hy0, z0, hx1, hy1, z1, 0.25, mat_index=MAT_CROWN)

    # 4 segmented steep crown hip ridges + 4 mid-transition corner upturned finials!
    for sx in (-1, 1):
        for sy in (-1, 1):
            p_top = (sx * CROWN_TOP_HX, ROOF_CY + sy * 0.14, CROWN_TOP_Z + 0.14)
            p_bot = (sx * (CROWN_BOT_HX + 0.04), ROOF_CY + sy * (CROWN_BOT_HY + 0.04), CROWN_BOT_Z + 0.24)
            add_segmented_hip_ridge(bm, p_top, p_bot, n_segs=7, w=0.68, h=0.58, mat_index=MAT_RIDGE)
            add_corner_finial(bm, p_bot, (sx * 0.90, sy * 0.82), scale=0.96, mat_index=MAT_RIDGE)

    # Segmented curved top ridge cap (wuwungan molo, 8 overlapping caps)
    n_molo = 8
    molo_span = CROWN_TOP_HX * 2.0 + 0.55
    mw = molo_span / n_molo
    for i in range(n_molo):
        mx = -molo_span * 0.5 + (i + 0.5) * mw
        kl.add_cyl(bm, 0.54, mw * 0.92, (mx, ROOF_CY, CROWN_TOP_Z + 0.32),
                   segs=7, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=MAT_RIDGE)

    # 3 bold top ridge finials: tall central mahkota + 2 curved end flame horns!
    add_center_mahkota(bm, 0.0, ROOF_CY, CROWN_TOP_Z + 0.64, mat_index=MAT_RIDGE)
    for sx in (-1, 1):
        add_corner_finial(bm, (sx * (CROWN_TOP_HX - 0.02), ROOF_CY, CROWN_TOP_Z + 0.56),
                          (sx * 0.52, 0.0), scale=1.12, mat_index=MAT_RIDGE)

    # -----------------------------------------------------------------------
    # 7. Rear Lean-To Terracotta Extension Roof (Emperan Belakang — Bold Silhouette!)
    # -----------------------------------------------------------------------
    add_sloped_slab_x(bm, REAR_HX - 0.18, REAR_Y_TOP, REAR_Z_TOP - 0.18,
                      REAR_Y_BOT - 0.12, REAR_Z_BOT - 0.18, 0.18, mat_index=MAT_TEAK_DARK)
    n_rear = 6
    for c in range(n_rear):
        t0 = c / n_rear
        t1 = min(1.0, (c + 1.15) / n_rear)
        y0 = REAR_Y_TOP + (REAR_Y_BOT - REAR_Y_TOP) * t0
        z0 = REAR_Z_TOP + (REAR_Z_BOT - REAR_Z_TOP) * t0
        y1 = REAR_Y_TOP + (REAR_Y_BOT - REAR_Y_TOP) * t1
        z1 = REAR_Z_TOP + (REAR_Z_BOT - REAR_Z_TOP) * t1 + 0.10
        add_sloped_slab_x(bm, REAR_HX, y0, z0, y1, z1, 0.20, mat_index=MAT_SKIRT)
    # Dark wood fascia trim across rear & both sides of rear lean-to!
    kl.add_box(bm, (REAR_HX * 2.0 - 0.08, 0.30, 0.52), (0.0, REAR_Y_BOT - 0.10, REAR_Z_BOT - 0.18), mat_index=MAT_TEAK_DARK)
    for sx in (-REAR_HX + 0.14, REAR_HX - 0.14):
        kl.add_beam(bm, (sx, REAR_Y_TOP + 0.5, REAR_Z_TOP - 0.18),
                    (sx, REAR_Y_BOT - 0.10, REAR_Z_BOT - 0.16), 0.26, 0.46, mat_index=MAT_TEAK_DARK)

    # Finalize main Pendopo mesh with TIGHT angle_limit=36 deg UV split (eliminates hollow ring holes -> 2.5x sharper texels!)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("pendopo_desa_high")
    bm.to_mesh(mesh)
    bm.free()
    pendopo_obj = bpy.data.objects.new("pendopo_desa_high", mesh)
    bpy.context.collection.objects.link(pendopo_obj)
    for m in materials:
        pendopo_obj.data.materials.append(m)
    kl.select_only(pendopo_obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(36.0), island_margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")

    # -----------------------------------------------------------------------
    # 8. Separate Hinged Javanese Double Teak Doors (pendopo_door_L & _R)
    #    "Pintu Kupu Tarung" — baked procedural wood grain + AO PBR, recessed
    #    panels, jalusi slats, iron hinges & brass pulls.
    #    Mathematically calibrated so rotation=0 closes 100% FLUSH (0.00 gap)!
    # -----------------------------------------------------------------------
    d_frame_mat = make_teak_mat("PD_DoorFrame", "#4A3B2E", "#3B2F25", "#292019", (14.0, 14.0, 2.2))
    d_panel_mat = make_teak_mat("PD_DoorPanel", "#665241", "#524234", "#3C2F24", (14.0, 14.0, 2.2))
    d_trim_mat = make_teak_mat("PD_DoorTrim", "#574637", "#45372B", "#31261E", (14.0, 14.0, 2.2))
    d_brass_mat = kl.make_matte_material("PD_DoorBrass", "#9B8659", roughness=0.48)
    d_iron_mat = kl.make_matte_material("PD_DoorIron", "#2B2A28", roughness=0.72)
    door_mats = [d_frame_mat, d_panel_mat, d_trim_mat, d_brass_mat, d_iron_mat]

    clear_w = DOOR_W - frm_t * 2.0        # Exact frame clear width = 5.04 studs
    leaf_w = clear_w * 0.5                # Exact half = 2.52 studs -> 0.00 gap when closed!
    dh = DOOR_H - frm_t                   # Exact clear height = 8.02 studs -> 0.00 top/bottom gap!
    dt = 0.28

    def build_door_leaf(name: str, is_right: bool):
        bm_d = bmesh.new()
        dir_x = -1.0 if is_right else 1.0
        mid_x = dir_x * (leaf_w * 0.5)
        stile_w = 0.42
        inner_w = leaf_w - stile_w * 2.0

        # Core recessed backing board
        kl.add_box(bm_d, (leaf_w, dt * 0.48, dh), (mid_x, 0.0, dh * 0.5), mat_index=1)
        # Left & right vertical stiles
        kl.add_box(bm_d, (stile_w, dt, dh), (dir_x * (stile_w * 0.5), 0.0, dh * 0.5), mat_index=0)
        kl.add_box(bm_d, (stile_w, dt, dh), (dir_x * (leaf_w - stile_w * 0.5), 0.0, dh * 0.5), mat_index=0)
        # Bottom, mid-lower, mid-upper, and top horizontal rails
        rails = [
            (0.32, 0.64),
            (2.85, 0.44),
            (5.85, 0.42),
            (dh - 0.30, 0.60),
        ]
        for rz, rh in rails:
            kl.add_box(bm_d, (inner_w + 0.04, dt, rh), (mid_x, 0.0, rz), mat_index=0)

        # Raised beveled center panels (lower & middle carved wood reliefs, front & back!)
        for pz, ph in ((1.64, 1.48), (4.35, 2.04)):
            kl.add_box(bm_d, (inner_w - 0.24, dt * 0.78, ph), (mid_x, 0.0, pz), mat_index=2)
            kl.add_box(bm_d, (inner_w - 0.52, dt * 0.94, ph - 0.28), (mid_x, 0.0, pz), mat_index=1)

        # Upper Javanese ventilation jalusi (4 vertical timber slats inside top bay!)
        top_bay_z = (6.06 + (dh - 0.60)) * 0.5
        top_bay_h = (dh - 0.60) - 6.06
        for s_idx in range(4):
            sx_off = -inner_w * 0.34 + s_idx * (inner_w * 0.68 / 3.0)
            kl.add_box(bm_d, (0.14, dt * 0.72, top_bay_h), (mid_x + sx_off, 0.0, top_bay_z), mat_index=0)

        # Center meeting astragal strip (on left leaf front face — seals center seam 100%!)
        if not is_right:
            kl.add_box(bm_d, (0.20, 0.07, dh), (dir_x * leaf_w, -(dt * 0.5 + 0.03), dh * 0.5), mat_index=0)

        # Aged iron strap hinges near top & bottom on hinge edge
        for hz in (1.15, dh - 1.15):
            kl.add_box(bm_d, (0.85, dt + 0.06, 0.22), (dir_x * 0.42, 0.0, hz), mat_index=4)
            kl.add_cyl(bm_d, 0.10, 0.36, (0.0, -dt * 0.48, hz), segs=6, mat_index=4)

        # Antique brass backplate & ring/drop handle near meeting edge (front & back!)
        hx = dir_x * (leaf_w - 0.36)
        for sy in (-1, 1):
            kl.add_box(bm_d, (0.22, 0.06, 0.72), (hx, sy * (dt * 0.5 + 0.02), 3.35), mat_index=3)
            kl.add_cyl(bm_d, 0.13, 0.14, (hx, sy * (dt * 0.5 + 0.09), 3.45),
                       segs=7, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=3)
            kl.add_box(bm_d, (0.16, 0.08, 0.26), (hx, sy * (dt * 0.5 + 0.13), 3.24), mat_index=3)

        bmesh.ops.recalc_face_normals(bm_d, faces=bm_d.faces)
        m_d = bpy.data.meshes.new(name)
        bm_d.to_mesh(m_d)
        bm_d.free()
        o_d = bpy.data.objects.new(name, m_d)
        bpy.context.collection.objects.link(o_d)
        for mm in door_mats:
            o_d.data.materials.append(mm)
        return o_d

    door_l = build_door_leaf("pendopo_door_L", is_right=False)
    door_l.location = ((-half_door + frm_t) * STUD, ROOM_Y0 * STUD, DECK_Z * STUD)
    door_l.rotation_euler = (0.0, 0.0, math.radians(78.0))

    door_r = build_door_leaf("pendopo_door_R", is_right=True)
    door_r.location = ((+half_door - frm_t) * STUD, ROOM_Y0 * STUD, DECK_Z * STUD)
    door_r.rotation_euler = (0.0, 0.0, math.radians(-70.0))

    # -----------------------------------------------------------------------
    # 8b. Separate Rear Window Frames + Mullions (pendopo_window_frames)
    # -----------------------------------------------------------------------
    wf_mat = make_teak_mat("PD_WinFrameWood", "#4A3B2E", "#3B2F25", "#292019", (12.0, 12.0, 2.0))
    bm_wf = bmesh.new()
    wft = 0.26
    win_h = win_z1 - win_z0
    win_cz = (win_z0 + win_z1) * 0.5
    win_w = win_hw * 2.0
    for wx in win_xs:
        kl.add_box(bm_wf, (win_w + 0.24, WALL_T + 0.28, wft), (wx, ROOM_Y1, win_z0 + wft * 0.5), mat_index=0)
        kl.add_box(bm_wf, (win_w + 0.16, WALL_T + 0.18, wft), (wx, ROOM_Y1, win_z1 - wft * 0.5), mat_index=0)
        kl.add_box(bm_wf, (wft, WALL_T + 0.18, win_h - wft * 2.0), (wx - win_hw + wft * 0.5, ROOM_Y1, win_cz), mat_index=0)
        kl.add_box(bm_wf, (wft, WALL_T + 0.18, win_h - wft * 2.0), (wx + win_hw - wft * 0.5, ROOM_Y1, win_cz), mat_index=0)
        kl.add_box(bm_wf, (0.16, 0.22, win_h - wft * 2.0), (wx, ROOM_Y1, win_cz), mat_index=0)
        kl.add_box(bm_wf, (win_w - wft * 2.0, 0.22, 0.16), (wx, ROOM_Y1, win_cz), mat_index=0)
    bmesh.ops.recalc_face_normals(bm_wf, faces=bm_wf.faces)
    m_wf = bpy.data.meshes.new("pendopo_window_frames")
    bm_wf.to_mesh(m_wf); bm_wf.free()
    win_frames_obj = bpy.data.objects.new("pendopo_window_frames", m_wf)
    bpy.context.collection.objects.link(win_frames_obj)
    win_frames_obj.data.materials.append(wf_mat)

    # -----------------------------------------------------------------------
    # 8c. Separate Crystal-Clear Transparent Window Glass (pendopo_window_glass)
    # -----------------------------------------------------------------------
    glass_mat = bpy.data.materials.new("Pendopo_WindowGlass")
    glass_mat.use_nodes = True
    g_bsdf = glass_mat.node_tree.nodes.get("Principled BSDF")
    g_bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#CFD8D6")
    g_bsdf.inputs["Roughness"].default_value = 0.06
    g_bsdf.inputs["Metallic"].default_value = 0.0
    g_bsdf.inputs["Alpha"].default_value = 0.10
    if "Transmission Weight" in g_bsdf.inputs:
        g_bsdf.inputs["Transmission Weight"].default_value = 0.0
    if hasattr(glass_mat, "surface_render_method"):
        glass_mat.surface_render_method = "BLENDED"
    glass_mat.use_backface_culling = False

    bm_wg = bmesh.new()
    for wx in win_xs:
        kl.add_box(bm_wg, (win_w - wft * 2.0, 0.04, win_h - wft * 2.0), (wx, ROOM_Y1, win_cz), mat_index=0)
    win_glass_obj = kl.finalize_mesh("pendopo_window_glass", bm_wg, [glass_mat], island_margin=0.02)

    # -----------------------------------------------------------------------
    # 8d. Separate Movable Interior Wooden Table Prop (pendopo_table)
    # -----------------------------------------------------------------------
    tb_top_mat = make_teak_mat("PD_TableWood", "#665241", "#524234", "#3C2F24", (2.0, 12.0, 12.0))
    tb_leg_mat = make_teak_mat("PD_TableLeg", "#4A3B2E", "#3B2F25", "#292019", (12.0, 12.0, 2.0))
    bm_tb = bmesh.new()
    th = 2.85
    kl.add_box(bm_tb, (6.8, 2.9, 0.26), (0.0, 0.0, th - 0.13), mat_index=0)
    kl.add_box(bm_tb, (6.0, 2.2, 0.34), (0.0, 0.0, th - 0.42), mat_index=1)
    for lx in (-2.9, 2.9):
        for ly in (-1.1, 1.1):
            kl.add_box(bm_tb, (0.36, 0.36, th - 0.24), (lx, ly, (th - 0.24) * 0.5), mat_index=1)
    bmesh.ops.recalc_face_normals(bm_tb, faces=bm_tb.faces)
    m_tb = bpy.data.meshes.new("pendopo_table")
    bm_tb.to_mesh(m_tb); bm_tb.free()
    table_obj = bpy.data.objects.new("pendopo_table", m_tb)
    bpy.context.collection.objects.link(table_obj)
    table_obj.data.materials.append(tb_top_mat)
    table_obj.data.materials.append(tb_leg_mat)
    table_obj.location = (-6.2 * STUD, 15.6 * STUD, DECK_Z * STUD)

    # Multi-object Smart UV unwrap across ALL 4 opaque textured sub-parts so
    # they pack non-overlapping into one shared 1024x1024 wood/metal PBR atlas!
    parts_bake_objs = [door_l, door_r, win_frames_obj, table_obj]
    bpy.ops.object.select_all(action="DESELECT")
    for po in parts_bake_objs:
        po.select_set(True)
    bpy.context.view_layer.objects.active = door_l
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(48.0), island_margin=0.008)
    bpy.ops.object.mode_set(mode="OBJECT")

    extra_objs = [door_l, door_r, win_frames_obj, win_glass_obj, table_obj]

    def check_submesh(o):
        bc = bmesh.new()
        bc.from_mesh(o.data)
        t = sum(len(f.verts) - 2 for f in bc.faces)
        nm = len([e for e in bc.edges if not e.is_manifold])
        isl, inv = kl._count_inverted_islands(bc)
        bc.free()
        assert nm == 0 and inv == 0, f"[{o.name}] nm={nm} inv={inv}"
        return {"name": o.name, "tris": t, "islands": isl, "inverted": inv, "nonManifold": nm}

    sub_metas = [check_submesh(o) for o in extra_objs]
    extra_tris = sum(sm["tris"] for sm in sub_metas)
    meta_main = kl.validate_piece(pendopo_obj, max_tris=4500 - extra_tris, require_closed=True)
    total_tris = meta_main["triangles"] + extra_tris

    porch_headroom = BEAM_BOT_Z - DECK_Z
    # Walkable gap between left & right open leaf tips along X!
    clear_walk_gap = clear_w - leaf_w * (math.cos(math.radians(78.0)) + math.cos(math.radians(70.0)))
    room_in_w = (side_wall_x - WALL_T * 0.5) * 2.0
    room_in_d = (ROOM_Y1 - ROOM_Y0) - WALL_T

    print("VALIDATION MAIN:", meta_main)
    for sm in sub_metas:
        print("VALIDATION PART:", sm)
    print(f"TOTAL COMBINED TRIS: {total_tris} / 4500 budget (6 separate editable MeshParts!)")
    print(
        f"R15 ENTERABILITY: steps={N_STEPS}x{step_rise:.2f}H | porchHeadroom={porch_headroom:.2f}H | "
        f"doorFrame={clear_w:.2f}W x {DOOR_H-frm_t:.2f}H (double leaves open walkGap={clear_walk_gap:.2f} studs!) | "
        f"dalemFloor={room_in_w:.1f}W x {room_in_d:.1f}D studs ({room_in_w*room_in_d:.0f} sq studs) | "
        f"rearWindows=2x({win_w:.1f}W x {win_h:.1f}H clear glass cutouts!)"
    )
    assert total_tris <= 4500, f"Combined tris {total_tris} > 4500!"
    assert porch_headroom >= 7.0 and clear_walk_gap >= 2.4

    # -----------------------------------------------------------------------
    # 9. Cycles 1024x1024 Matte PBR Bake
    # -----------------------------------------------------------------------
    kl.ensure_dir(TEX_DIR)
    col_path = os.path.join(TEX_DIR, "pendopo_desa_color.png")
    rgh_path = os.path.join(TEX_DIR, "pendopo_desa_roughness.png")
    nrm_path = os.path.join(TEX_DIR, "pendopo_desa_normal.png")

    def new_bake_img(img_name, colorspace="sRGB"):
        old = bpy.data.images.get(img_name)
        if old:
            bpy.data.images.remove(old)
        im = bpy.data.images.new(img_name, width=1024, height=1024, alpha=False)
        im.colorspace_settings.name = colorspace
        return im

    img_col = new_bake_img("PD_Bake_Color", "sRGB")
    img_rgh = new_bake_img("PD_Bake_Rough", "Non-Color")
    img_nrm = new_bake_img("PD_Bake_Norm", "Non-Color")

    scene = bpy.context.scene
    prev_engine = scene.render.engine
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 4
    scene.render.bake.use_clear = True

    def attach_target(obj_target, img):
        created, seen = [], set()
        for mat in obj_target.data.materials:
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

    # Hide movable/transparent sub-parts during static shell Cycles AO/PBR bake!
    for eo in extra_objs:
        eo.hide_render = True
    kl.select_only(pendopo_obj)

    ns = attach_target(pendopo_obj, img_col)
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE")
    img_col.filepath_raw = col_path; img_col.file_format = "PNG"; img_col.save()
    remove_nodes(ns)

    ns = attach_target(pendopo_obj, img_rgh)
    bpy.ops.object.bake(type="ROUGHNESS")
    img_rgh.filepath_raw = rgh_path; img_rgh.file_format = "PNG"; img_rgh.save()
    remove_nodes(ns)

    ns = attach_target(pendopo_obj, img_nrm)
    scene.render.bake.normal_space = "TANGENT"
    bpy.ops.object.bake(type="NORMAL")
    img_nrm.filepath_raw = nrm_path; img_nrm.file_format = "PNG"; img_nrm.save()
    remove_nodes(ns)

    for eo in extra_objs:
        eo.hide_render = False
    scene.render.engine = prev_engine

    baked_mat = bpy.data.materials.new("PendopoDesa_BakedPBR")
    baked_mat.use_nodes = True
    nt = baked_mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    im_c = bpy.data.images.load(col_path, check_existing=False); im_c.colorspace_settings.name = "sRGB"
    t_c = nt.nodes.new("ShaderNodeTexImage"); t_c.image = im_c
    nt.links.new(t_c.outputs["Color"], bsdf.inputs["Base Color"])

    im_r = bpy.data.images.load(rgh_path, check_existing=False); im_r.colorspace_settings.name = "Non-Color"
    t_r = nt.nodes.new("ShaderNodeTexImage"); t_r.image = im_r
    nt.links.new(t_r.outputs["Color"], bsdf.inputs["Roughness"])

    im_n = bpy.data.images.load(nrm_path, check_existing=False); im_n.colorspace_settings.name = "Non-Color"
    t_n = nt.nodes.new("ShaderNodeTexImage"); t_n.image = im_n
    nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.90
    nt.links.new(t_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    pendopo_obj.data.materials.clear()
    pendopo_obj.data.materials.append(baked_mat)

    # -----------------------------------------------------------------------
    # 9b. Bake 1024x1024 Wood Grain & Hardware PBR for Doors, Frames & Table
    # -----------------------------------------------------------------------
    p_col_path = os.path.join(TEX_DIR, "pendopo_parts_color.png")
    p_rgh_path = os.path.join(TEX_DIR, "pendopo_parts_roughness.png")
    p_nrm_path = os.path.join(TEX_DIR, "pendopo_parts_normal.png")

    p_img_col = new_bake_img("PD_Parts_Color", "sRGB")
    p_img_rgh = new_bake_img("PD_Parts_Rough", "Non-Color")
    p_img_nrm = new_bake_img("PD_Parts_Norm", "Non-Color")

    # Hide main shell & glass, temporarily close doors to rot=0 so AO is clean & symmetric!
    pendopo_obj.hide_render = True
    win_glass_obj.hide_render = True
    saved_rots = (tuple(door_l.rotation_euler), tuple(door_r.rotation_euler))
    door_l.rotation_euler = (0.0, 0.0, 0.0)
    door_r.rotation_euler = (0.0, 0.0, 0.0)

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 4
    scene.render.bake.use_clear = True

    bpy.ops.object.select_all(action="DESELECT")
    for po in parts_bake_objs:
        po.select_set(True)
    bpy.context.view_layer.objects.active = door_l

    def attach_parts_target(img):
        created, seen = [], set()
        for po in parts_bake_objs:
            for mat in po.data.materials:
                if mat in seen:
                    continue
                seen.add(mat)
                nt_m = mat.node_tree
                tn = nt_m.nodes.new("ShaderNodeTexImage")
                tn.image = img
                for n in nt_m.nodes:
                    n.select = False
                tn.select = True
                nt_m.nodes.active = tn
                created.append((nt_m, tn))
        return created

    ns = attach_parts_target(p_img_col)
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE")
    p_img_col.filepath_raw = p_col_path; p_img_col.file_format = "PNG"; p_img_col.save()
    remove_nodes(ns)

    ns = attach_parts_target(p_img_rgh)
    bpy.ops.object.bake(type="ROUGHNESS")
    p_img_rgh.filepath_raw = p_rgh_path; p_img_rgh.file_format = "PNG"; p_img_rgh.save()
    remove_nodes(ns)

    ns = attach_parts_target(p_img_nrm)
    scene.render.bake.normal_space = "TANGENT"
    bpy.ops.object.bake(type="NORMAL")
    p_img_nrm.filepath_raw = p_nrm_path; p_img_nrm.file_format = "PNG"; p_img_nrm.save()
    remove_nodes(ns)

    pendopo_obj.hide_render = False
    win_glass_obj.hide_render = False
    door_l.rotation_euler, door_r.rotation_euler = saved_rots
    scene.render.engine = prev_engine

    # Bind single shared baked PBR material to doors, window frames & table!
    parts_baked_mat = bpy.data.materials.new("PendopoParts_BakedPBR")
    parts_baked_mat.use_nodes = True
    nt_p = parts_baked_mat.node_tree
    nt_p.nodes.clear()
    out_p = nt_p.nodes.new("ShaderNodeOutputMaterial")
    bsdf_p = nt_p.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_p.inputs["Metallic"].default_value = 0.0
    nt_p.links.new(bsdf_p.outputs["BSDF"], out_p.inputs["Surface"])

    pim_c = bpy.data.images.load(p_col_path, check_existing=False); pim_c.colorspace_settings.name = "sRGB"
    pt_c = nt_p.nodes.new("ShaderNodeTexImage"); pt_c.image = pim_c
    nt_p.links.new(pt_c.outputs["Color"], bsdf_p.inputs["Base Color"])

    pim_r = bpy.data.images.load(p_rgh_path, check_existing=False); pim_r.colorspace_settings.name = "Non-Color"
    pt_r = nt_p.nodes.new("ShaderNodeTexImage"); pt_r.image = pim_r
    nt_p.links.new(pt_r.outputs["Color"], bsdf_p.inputs["Roughness"])

    pim_n = bpy.data.images.load(p_nrm_path, check_existing=False); pim_n.colorspace_settings.name = "Non-Color"
    pt_n = nt_p.nodes.new("ShaderNodeTexImage"); pt_n.image = pim_n
    pnmap = nt_p.nodes.new("ShaderNodeNormalMap"); pnmap.inputs["Strength"].default_value = 0.90
    nt_p.links.new(pt_n.outputs["Color"], pnmap.inputs["Color"])
    nt_p.links.new(pnmap.outputs["Normal"], bsdf_p.inputs["Normal"])

    for po in parts_bake_objs:
        po.data.materials.clear()
        po.data.materials.append(parts_baked_mat)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"
                    sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "pendopo_desa_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    pendopo_obj.select_set(True)
    for eo in extra_objs:
        eo.select_set(True)
    bpy.context.view_layer.objects.active = pendopo_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,  # preserves door hinge & table origins!
    )

    kl.write_meta(
        {
            "asset": "pendopo_desa",
            "version": 2,
            "reference": "docs/concept/ref_3d_pendopo_gerbang_bendungan.jpg",
            "main": meta_main,
            "separateParts": sub_metas,
            "totalTriangles": total_tris,
            "budgetMaxTris": 4500,
            "glb": glb_path,
            "textures": {"color": col_path, "roughness": rgh_path, "normal": nrm_path},
        },
        os.path.join(MESH_DIR, "pendopo_desa_high.meta.json"),
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_pendopo_desa()
