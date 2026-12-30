"""Desa Jagad Liya (1996) — Raka's 1990s Indonesian Commuter-Trail Motorcycle.

Inspired by classic 1990s Indonesian utility/reporter motorcycles (Honda Win 100 / GL-100 era),
weathered for wet Central Java forest roads in October 1996 — strictly zero third-party logos
or text for Roblox moderation safety.

Designed for FULL DRIVABILITY & QTE ANIMATION in Roblox Studio:
- Front faces -Y, Up = +Z, Right = +X, Ground contact = Z = 0.0 (1 unit = 1 meter; 1 stud = 0.28 m).
- Separated, closed-solid MeshParts with exact rotation pivots preserved (export_apply=False):
  1. motor_raka_chassis           (Origin 0, 0, 0)         — Frame, tank, ribbed seat, 100cc engine + spark plug + carb, swingarm, dual shocks, exhaust, rear rack, rear fender
  2. motor_raka_steer             (Origin 0, -0.41, 0.80)  — Steering neck pivot (25 deg fork rake), triple clamps, telescopic forks + rubber gaiters, front fender, square headlamp cowling, speedo, handlebars, levers, mirror housings, front signal pods
  3. motor_raka_wheel_front       (Origin 0, -0.64, 0.31)  — Exact front axle pivot: treaded tire, steel rim, drum hub, wire spokes
  4. motor_raka_wheel_rear        (Origin 0, +0.64, 0.31)  — Exact rear axle pivot: wider treaded tire, steel rim, hub + rear sprocket, wire spokes
  5. motor_raka_kickstarter       (Origin 0.12, 0.02, 0.34)— Exact right crankcase shaft pivot for Prolog QTE kick-start animation
  6. motor_raka_stand             (Origin -0.11, 0.08, 0.23)— Exact left kickstand pivot (tucked in riding pose, flips down when parked)
  7. motor_raka_glass             (Origin 0, -0.41, 0.80)  — Crystal-clear headlight lens & speedometer glass (steers with front assembly)
  8. motor_raka_mirror_glass      (Origin 0, -0.41, 0.80)  — Reflective mirror faces on left/right rear-view mirrors
  9. motor_raka_bulb              (Origin 0, -0.41, 0.80)  — Inner warm-tungsten headlight bulb/reflector core (Neon + SpotLight in Roblox)
 10. motor_raka_steer_amber_glass (Origin 0, -0.41, 0.80)  — Front amber turn-signal lenses
 11. motor_raka_taillight_glass   (Origin 0, 0, 0)         — Rear ruby taillight & amber turn-signal lenses
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

try:
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    SCRIPT_DIR = r"d:\Coding\testing-gemini\scripts\blender\pieces"
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")

# ---------------------------------------------------------------------------
# Key Dimensions & Pivots (Meters; Front = -Y, Up = +Z, Right = +X)
# ---------------------------------------------------------------------------
WHEEL_RADIUS = 0.310          # Outer tire radius (0.62 m diameter ~ 2.21 studs)
FRONT_AXLE = Vector((0.0, -0.640, WHEEL_RADIUS))
REAR_AXLE = Vector((0.0, +0.640, WHEEL_RADIUS))
STEER_PIVOT = Vector((0.0, -0.410, 0.800))
KICK_PIVOT = Vector((0.120, 0.025, 0.340))
STAND_PIVOT = Vector((-0.115, 0.090, 0.225))
RAKE_RAD = math.atan2(STEER_PIVOT.y - FRONT_AXLE.y, STEER_PIVOT.z - FRONT_AXLE.z)  # ~25.1 deg


def reset_scene_clean():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("MR_"):
            bpy.data.materials.remove(mat)
    for img in list(bpy.data.images):
        if img.name.startswith("MR_"):
            bpy.data.images.remove(img)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0


# ---------------------------------------------------------------------------
# Closed-Solid Metric Geometry Primitives
# ---------------------------------------------------------------------------
def box_m(bm, size_m, center_m, rot_euler=(0.0, 0.0, 0.0), bevel_m=0.0, mat_index=0):
    sx, sy, sz = size_m
    cx, cy, cz = center_m
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    for v in verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        v.co = (rot_m @ p) + Vector((cx, cy, cz))
    edges = list({e for v in verts for e in v.link_edges})
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index
    if bevel_m > 0.0:
        bmesh.ops.bevel(
            bm, geom=edges, offset=bevel_m, segments=1, affect="EDGES", clamp_overlap=True
        )


def cyl_m(bm, r1, r2, depth_m, center_m, segs=12, rot_euler=(0.0, 0.0, 0.0), mat_index=0):
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r1,
        radius2=r2,
        depth=depth_m,
    )
    verts = ret["verts"]
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center_m)
    for v in verts:
        v.co = (rot_m @ v.co) + c
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index
    return verts


def beam_m(bm, p1, p2, w_m, h_m, mat_index=0):
    v1 = Vector(p1)
    v2 = Vector(p2)
    diff = v2 - v1
    length = diff.length
    if length < 1e-5:
        return
    mid = (v1 + v2) * 0.5
    rot_m = diff.normalized().to_track_quat("Z", "Y").to_matrix()
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    for v in verts:
        p = Vector((v.co.x * w_m, v.co.y * h_m, v.co.z * length))
        v.co = (rot_m @ p) + mid
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index


def sweep_tube(bm, pts_m, radius_m, segs=10, mat_index=0, radii=None, closed_loop=False):
    """Watertight swept cylindrical tube along 3D polyline pts_m."""
    pts = [Vector(p) for p in pts_m]
    n = len(pts)
    if n < 2:
        return
    rings = []
    prev_up = Vector((0.0, 0.0, 1.0))
    for i, p in enumerate(pts):
        if closed_loop:
            tang = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized()
        elif i == 0:
            tang = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            tang = (pts[-1] - pts[-2]).normalized()
        else:
            t1 = (pts[i] - pts[i - 1]).normalized()
            t2 = (pts[i + 1] - pts[i]).normalized()
            tang = (t1 + t2)
            tang = tang.normalized() if tang.length > 1e-5 else t1

        if abs(tang.dot(prev_up)) > 0.96:
            ref = Vector((1.0, 0.0, 0.0)) if abs(tang.x) < 0.8 else Vector((0.0, 1.0, 0.0))
            side = tang.cross(ref).normalized()
        else:
            side = tang.cross(prev_up).normalized()
        up = side.cross(tang).normalized()
        prev_up = up

        r = radii[i] if radii else radius_m
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            offset = side * (math.cos(ang) * r) + up * (math.sin(ang) * r)
            ring.append(bm.verts.new(p + offset))
        rings.append(ring)

    ring_count = n if closed_loop else n - 1
    for i in range(ring_count):
        r1 = rings[i]
        r2 = rings[(i + 1) % n]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r1[s], r1[sn], r2[sn], r2[s]))
            f.material_index = mat_index

    if not closed_loop:
        f_start = bm.faces.new(list(reversed(rings[0])))
        f_start.material_index = mat_index
        f_end = bm.faces.new(rings[-1])
        f_end.material_index = mat_index


def loft_y_sections(bm, sections, mat_index=0):
    """Loft a watertight closed solid along Y from [(y, [(x, z), ...]), ...].
    Every section must have the same number of points in CCW order in XZ plane.
    """
    rings = []
    for y_val, prof in sections:
        ring = [bm.verts.new((x, y_val, z)) for (x, z) in prof]
        rings.append(ring)
    m = len(sections[0][1])
    for i in range(len(rings) - 1):
        r1, r2 = rings[i], rings[i + 1]
        for j in range(m):
            jn = (j + 1) % m
            f = bm.faces.new((r1[j], r1[jn], r2[jn], r2[j]))
            f.material_index = mat_index
    f_front = bm.faces.new(list(reversed(rings[0])))
    f_front.material_index = mat_index
    f_back = bm.faces.new(rings[-1])
    f_back.material_index = mat_index


def revolve_wheel_profile(bm, profile_rz, segs=22, mat_index=0):
    """Revolve a closed 2D (radius, x_half_offset) profile around the local X axis (axle)."""
    rings = []
    m = len(profile_rz)
    for s in range(segs):
        ang = 2.0 * math.pi * s / segs
        cy, cz = math.cos(ang), math.sin(ang)
        ring = [bm.verts.new((x_off, r * cy, r * cz)) for (r, x_off) in profile_rz]
        rings.append(ring)
    for s in range(segs):
        r1 = rings[s]
        r2 = rings[(s + 1) % segs]
        for j in range(m):
            jn = (j + 1) % m
            f = bm.faces.new((r1[j], r2[j], r2[jn], r1[jn]))
            f.material_index = mat_index


def curved_fender(bm, center_yz, rad_inner, thick, width, ang_start, ang_end, steps=10, mat_index=0):
    """Closed-solid curved mudguard arc around X axis."""
    cy0, cz0 = center_yz
    hw = width * 0.5
    rad_outer = rad_inner + thick
    rings = []
    for i in range(steps + 1):
        t = i / steps
        ang = ang_start + (ang_end - ang_start) * t
        ca, sa = math.cos(ang), math.sin(ang)
        # Crowned cross-section (slight drop at edges)
        prof = [
            (-hw, rad_inner - 0.008),
            (-hw * 0.65, rad_inner),
            (+hw * 0.65, rad_inner),
            (+hw, rad_inner - 0.008),
            (+hw, rad_outer - 0.008),
            (+hw * 0.65, rad_outer),
            (-hw * 0.65, rad_outer),
            (-hw, rad_outer - 0.008),
        ]
        ring = [bm.verts.new((x, cy0 + r * ca, cz0 + r * sa)) for (x, r) in prof]
        rings.append(ring)
    m = len(rings[0])
    for i in range(len(rings) - 1):
        r1, r2 = rings[i], rings[i + 1]
        for j in range(m):
            jn = (j + 1) % m
            f = bm.faces.new((r1[j], r2[j], r2[jn], r1[jn]))
            f.material_index = mat_index
    f0 = bm.faces.new(list(reversed(rings[0])))
    f0.material_index = mat_index
    f1 = bm.faces.new(rings[-1])
    f1.material_index = mat_index


# ---------------------------------------------------------------------------
# Procedural Weathered 1990s Materials (sRGB -> Linear via kl.hex_to_linear)
# ---------------------------------------------------------------------------
def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def make_bike_pbr_mat(
    name: str,
    hi_hex: str,
    mid_hex: str,
    lo_hex: str,
    grime_hex: str = "#473B2E",
    grime_amt: float = 0.22,
    rough_base: float = 0.50,
    metallic: float = 0.25,
    noise_scale: float = 14.0,
    bump_str: float = 0.12,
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
    ns.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(
        rc.color_ramp,
        [
            (0.20, kl.hex_to_linear(lo_hex)),
            (0.55, kl.hex_to_linear(mid_hex)),
            (0.86, kl.hex_to_linear(hi_hex)),
        ],
    )
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])

    n_gr = nt.nodes.new("ShaderNodeTexNoise")
    n_gr.inputs["Scale"].default_value = noise_scale * 0.65
    n_gr.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_gr.inputs["Vector"])

    rmask = nt.nodes.new("ShaderNodeValToRGB")
    th = max(0.35, 0.80 - grime_amt * 0.55)
    set_ramp_stops(
        rmask.color_ramp,
        [(th, (0.0, 0.0, 0.0, 1.0)), (min(0.95, th + 0.14), (1.0, 1.0, 1.0, 1.0))],
    )
    nt.links.new(n_gr.outputs["Fac"], rmask.inputs["Fac"])

    mx_gr = nt.nodes.new("ShaderNodeMix")
    mx_gr.data_type = "RGBA"
    nt.links.new(rmask.outputs["Color"], mx_gr.inputs["Factor"])
    nt.links.new(rc.outputs["Color"], mx_gr.inputs[6])
    mx_gr.inputs[7].default_value = kl.hex_to_linear(grime_hex)

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = True
    ao.inputs["Distance"].default_value = 0.14
    rao = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rao.color_ramp, [(0.0, (0.48, 0.48, 0.48, 1.0)), (0.85, (1.0, 1.0, 1.0, 1.0))])
    nt.links.new(ao.outputs["AO"], rao.inputs["Fac"])

    mx_ao = nt.nodes.new("ShaderNodeMix")
    mx_ao.data_type = "RGBA"
    mx_ao.blend_type = "MULTIPLY"
    mx_ao.inputs["Factor"].default_value = 1.0
    nt.links.new(mx_gr.outputs[2], mx_ao.inputs[6])
    nt.links.new(rao.outputs["Color"], mx_ao.inputs[7])
    nt.links.new(mx_ao.outputs[2], bsdf.inputs["Base Color"])

    mx_rgh = nt.nodes.new("ShaderNodeMix")
    mx_rgh.data_type = "FLOAT"
    nt.links.new(rmask.outputs["Color"], mx_rgh.inputs["Factor"])
    mx_rgh.inputs[2].default_value = rough_base
    mx_rgh.inputs[3].default_value = min(0.94, rough_base + 0.28)
    nt.links.new(mx_rgh.outputs[0], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def get_opaque_materials():
    # 0=Body Paint (Dark Forest Slate), 1=Frame Satin Black, 2=Aged Chrome/Steel,
    # 3=Engine Alloy, 4=Rubber/Tire/Grips, 5=Worn Vinyl Seat, 6=Heat-Tarnished Exhaust,
    # 7=Cream Stripe/Spark Ceramic, 8=Rust/Mud Accents
    return [
        make_bike_pbr_mat("MR_BodyPaint", "#263B32", "#1D2E27", "#14211B", "#4A3E31", 0.18, 0.44, 0.25, 10.0, 0.06),
        make_bike_pbr_mat("MR_FrameBlack", "#2B2D2F", "#1E2022", "#131416", "#4B2E1E", 0.22, 0.58, 0.25, 14.0, 0.10),
        make_bike_pbr_mat("MR_ChromeAged", "#A2A8AD", "#848A90", "#656B70", "#5A4230", 0.16, 0.30, 0.82, 16.0, 0.05),
        make_bike_pbr_mat("MR_EngineAlloy", "#7E8386", "#666A6E", "#4D5154", "#3E342B", 0.24, 0.52, 0.60, 22.0, 0.14),
        make_bike_pbr_mat("MR_RubberTire", "#262524", "#1C1B1A", "#121111", "#4F4031", 0.30, 0.84, 0.00, 18.0, 0.20),
        make_bike_pbr_mat("MR_SeatVinyl", "#2F2621", "#231C18", "#17120F", "#3B2F26", 0.15, 0.72, 0.00, 16.0, 0.12),
        make_bike_pbr_mat("MR_ExhaustHeat", "#8C7563", "#6E5A4B", "#4F3F33", "#4F2C19", 0.34, 0.42, 0.72, 12.0, 0.10),
        make_bike_pbr_mat("MR_CreamCeramic", "#C7C0B0", "#ABA392", "#8A8374", "#6B5B4A", 0.12, 0.46, 0.05, 12.0, 0.04),
        make_bike_pbr_mat("MR_RustHardware", "#6B4229", "#52311D", "#382011", "#543A28", 0.45, 0.76, 0.35, 18.0, 0.16),
    ]


def make_glass_mat(name: str, hex_col: str = "#D4DFDC", alpha: float = 0.12, rough: float = 0.05):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear(hex_col)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.60
    bsdf.inputs["IOR"].default_value = 1.48
    bsdf.inputs["Alpha"].default_value = alpha
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.0
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    if hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    mat.use_backface_culling = False
    return mat


def make_mirror_mat(name: str = "MR_MirrorGlass"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#C4CFD4")
    bsdf.inputs["Metallic"].default_value = 0.96
    bsdf.inputs["Roughness"].default_value = 0.05
    return mat


def make_bulb_mat(name: str = "MR_HeadlightBulb"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#FFE2A8")
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Metallic"].default_value = 0.10
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = kl.hex_to_linear("#FFB85C")
        bsdf.inputs["Emission Strength"].default_value = 2.2
    return mat


# ---------------------------------------------------------------------------
# Sub-Part Builders (Each in Local Pivot Coordinates!)
# ---------------------------------------------------------------------------
def build_chassis(mats):
    """Origin (0, 0, 0): Backbone frame, tank, ribbed seat, 100cc engine, carb, spark plug,
    swingarm, dual shocks, exhaust muffler, rear fender, utility rack, taillight housing."""
    bm = bmesh.new()

    # 1. Main steel backbone frame & cradle
    # Head tube at STEER_PIVOT (0, -0.41, 0.80) along RAKE_RAD
    dx_r = math.sin(RAKE_RAD)
    dz_r = math.cos(RAKE_RAD)
    ht_top = (0.0, STEER_PIVOT.y + dx_r * 0.075, STEER_PIVOT.z + dz_r * 0.075)
    ht_bot = (0.0, STEER_PIVOT.y - dx_r * 0.075, STEER_PIVOT.z - dz_r * 0.075)
    sweep_tube(bm, [ht_bot, ht_top], 0.025, segs=10, mat_index=1)

    # Upper spine under tank -> seat rails + central vertical frame post to swingarm pivot
    sweep_tube(bm, [(0.0, -0.37, 0.82), (0.0, -0.15, 0.77), (0.0, 0.14, 0.70)], 0.021, segs=8, mat_index=1)
    sweep_tube(bm, [(0.0, 0.12, 0.70), (0.0, 0.13, 0.48), (0.0, 0.13, 0.31)], 0.020, segs=10, mat_index=1)
    # Swingarm pivot cross-tube
    cyl_m(bm, 0.024, 0.024, 0.21, (0.0, 0.13, 0.31), segs=10, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=1)
    # Front downtube cradling engine (ends cleanly inside swingarm cross-tube)
    sweep_tube(
        bm,
        [(0.0, -0.43, 0.72), (0.0, -0.27, 0.44), (0.0, -0.11, 0.24), (0.0, 0.13, 0.25)],
        0.017,
        segs=8,
        mat_index=1,
    )
    # Rear subframe rails (left & right) supporting seat & shock tops
    for sx in (-0.085, +0.085):
        sweep_tube(
            bm,
            [(sx * 0.45, 0.12, 0.69), (sx, 0.34, 0.70), (sx, 0.68, 0.69)],
            0.013,
            segs=6,
            mat_index=1,
        )
        sweep_tube(bm, [(sx * 0.75, 0.13, 0.31), (sx, 0.44, 0.68)], 0.012, segs=6, mat_index=1)

    # 2. Classic 1990s Boxy-Chamfered Fuel Tank (Honda Win / GL vibe)
    tank_sections = [
        (-0.37, [(-0.075, 0.77), (-0.095, 0.84), (-0.068, 0.905), (0.068, 0.905), (0.095, 0.84), (0.075, 0.77)]),
        (-0.27, [(-0.105, 0.76), (-0.128, 0.85), (-0.092, 0.925), (0.092, 0.925), (0.128, 0.85), (0.105, 0.76)]),
        (-0.14, [(-0.095, 0.74), (-0.118, 0.83), (-0.082, 0.895), (0.082, 0.895), (0.118, 0.83), (0.095, 0.74)]),
        (-0.04, [(-0.068, 0.72), (-0.082, 0.79), (-0.058, 0.835), (0.058, 0.835), (0.082, 0.79), (0.068, 0.72)]),
    ]
    loft_y_sections(bm, tank_sections, mat_index=0)
    # Chrome fuel cap (slightly embedded on top of tank)
    cyl_m(bm, 0.028, 0.028, 0.018, (0.0, -0.24, 0.928), segs=10, mat_index=2)
    # Subtle cream side trim stripe (proud by 3 mm on tank sides, zero brand text!)
    for sx in (-1.0, +1.0):
        box_m(bm, (0.008, 0.21, 0.018), (sx * 0.122, -0.22, 0.845), rot_euler=(0.08, 0.0, sx * -0.05), mat_index=7)

    # 3. Long Ribbed Vinyl Seat (two-person 90s commuter seat)
    seat_sections = [
        (-0.05, [(-0.072, 0.725), (-0.085, 0.780), (-0.055, 0.815), (0.055, 0.815), (0.085, 0.780), (0.072, 0.725)]),
        (+0.16, [(-0.098, 0.705), (-0.108, 0.765), (-0.072, 0.795), (0.072, 0.795), (0.108, 0.765), (0.098, 0.705)]),
        (+0.40, [(-0.102, 0.715), (-0.112, 0.778), (-0.074, 0.812), (0.074, 0.812), (0.112, 0.778), (0.102, 0.715)]),
        (+0.58, [(-0.090, 0.728), (-0.098, 0.785), (-0.065, 0.816), (0.065, 0.816), (0.098, 0.785), (0.090, 0.728)]),
    ]
    loft_y_sections(bm, seat_sections, mat_index=5)
    # Subtle seat ribs across rider/pillion top (narrower than seat crown so zero edge overlap)
    for ry in (0.07, 0.16, 0.25, 0.34, 0.43):
        box_m(bm, (0.112, 0.016, 0.010), (0.0, ry, 0.805), bevel_m=0.003, mat_index=5)

    # Side under-seat utility covers (tucked neatly proud of frame tubes)
    for sx in (-1.0, +1.0):
        box_m(bm, (0.026, 0.24, 0.16), (sx * 0.096, 0.26, 0.58), rot_euler=(-0.14, 0.0, 0.0), bevel_m=0.010, mat_index=0)

    # 4. 100cc Air-Cooled Horizontal/Slanted Engine + Crankcase + Carb + Exposed Spark Plug
    # Lower crankcase & clutch/magneto covers
    box_m(bm, (0.185, 0.24, 0.16), (0.0, -0.02, 0.33), bevel_m=0.018, mat_index=3)
    cyl_m(bm, 0.072, 0.072, 0.225, (0.0, 0.02, 0.33), segs=12, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=3)
    cyl_m(bm, 0.056, 0.056, 0.215, (0.0, -0.09, 0.34), segs=10, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=3)
    # Forward-slanted cylinder barrel (typical horizontal/semi-horizontal 100cc Win style)
    cyl_ang = math.radians(66.0)
    box_m(bm, (0.115, 0.125, 0.135), (0.0, -0.17, 0.43), rot_euler=(cyl_ang, 0.0, 0.0), bevel_m=0.008, mat_index=3)
    # 5 distinct cooling fins around cylinder
    for fi in range(5):
        t = (fi - 2) * 0.022
        fy = -0.17 - math.sin(cyl_ang) * t
        fz = 0.43 + math.cos(cyl_ang) * t
        box_m(bm, (0.148, 0.142, 0.007), (0.0, fy, fz), rot_euler=(cyl_ang, 0.0, 0.0), mat_index=3)
    # Cylinder head cover
    box_m(bm, (0.128, 0.125, 0.062), (0.0, -0.255, 0.470), rot_euler=(cyl_ang, 0.0, 0.0), bevel_m=0.010, mat_index=3)
    # Visible Spark Plug (right side of cylinder head — key Prolog detail!) + rubber cap + wire
    cyl_m(bm, 0.009, 0.009, 0.036, (0.075, -0.23, 0.46), segs=6, rot_euler=(0.0, math.pi * 0.42, 0.0), mat_index=7)
    cyl_m(bm, 0.011, 0.011, 0.024, (0.095, -0.23, 0.465), segs=8, rot_euler=(0.0, math.pi * 0.42, 0.0), mat_index=4)
    sweep_tube(bm, [(0.102, -0.23, 0.47), (0.09, -0.18, 0.56), (0.04, -0.14, 0.66)], 0.005, segs=5, mat_index=4)
    # Carburetor + intake manifold + air filter box above engine
    cyl_m(bm, 0.022, 0.022, 0.070, (0.0, -0.15, 0.54), segs=8, rot_euler=(0.35, 0.0, 0.0), mat_index=3)
    box_m(bm, (0.068, 0.075, 0.078), (0.0, -0.09, 0.56), bevel_m=0.010, mat_index=3)
    box_m(bm, (0.115, 0.140, 0.115), (0.0, +0.05, 0.56), bevel_m=0.014, mat_index=4)

    # 5. Rider & Pillion Footpegs + Gear Shifter
    box_m(bm, (0.36, 0.024, 0.024), (0.0, -0.02, 0.225), mat_index=1)
    for sx in (-1.0, +1.0):
        cyl_m(bm, 0.017, 0.017, 0.085, (sx * 0.195, -0.02, 0.225), segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=4)
        cyl_m(bm, 0.014, 0.014, 0.070, (sx * 0.165, +0.40, 0.34), segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=4)
    # Left gear shifter lever
    beam_m(bm, (-0.10, -0.01, 0.28), (-0.11, -0.13, 0.25), 0.012, 0.016, mat_index=2)
    cyl_m(bm, 0.010, 0.010, 0.042, (-0.125, -0.13, 0.25), segs=6, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=4)

    # 6. Rear Swingarm + Chain Guard + Dual Rear Shocks
    for sx in (-0.092, +0.092):
        beam_m(bm, (sx, 0.14, 0.31), (sx, REAR_AXLE.y, REAR_AXLE.z), 0.024, 0.036, mat_index=1)
        # Rear shock absorber (upper damper + spring rings + lower shaft)
        top_sh = (sx * 1.05, 0.44, 0.68)
        bot_sh = (sx * 1.08, 0.59, 0.34)
        beam_m(bm, top_sh, bot_sh, 0.020, 0.020, mat_index=2)
        for k in range(5):
            ft = 0.25 + k * 0.11
            p_ring = Vector(top_sh).lerp(Vector(bot_sh), ft)
            dir_v = (Vector(bot_sh) - Vector(top_sh)).normalized()
            ang_x = math.atan2(dir_v.y, -dir_v.z)
            cyl_m(bm, 0.024, 0.024, 0.016, p_ring, segs=10, rot_euler=(ang_x, 0.0, 0.0), mat_index=1)
    # Left enclosed chain guard (classic 90s Indonesian commuter)
    box_m(bm, (0.028, 0.46, 0.085), (-0.112, 0.39, 0.315), bevel_m=0.008, mat_index=1)

    # 7. Exhaust Header & Muffler (right side) with Heat Shield
    ex_pts = [
        (0.0, -0.25, 0.43),
        (0.06, -0.26, 0.26),
        (0.11, -0.10, 0.20),
        (0.125, 0.18, 0.21),
        (0.135, 0.42, 0.25),
        (0.138, 0.72, 0.28),
    ]
    ex_rads = [0.017, 0.017, 0.018, 0.022, 0.038, 0.036]
    sweep_tube(bm, ex_pts, 0.020, segs=10, mat_index=6, radii=ex_rads)
    # Heat shield plate along muffler
    box_m(bm, (0.012, 0.26, 0.048), (0.172, 0.50, 0.265), rot_euler=(0.12, 0.0, 0.0), bevel_m=0.006, mat_index=2)

    # 8. Rear Fender, Rubber Mudflap, Rear Utility Rack, Taillight Housing & Rear Turn Signals
    curved_fender(
        bm,
        (REAR_AXLE.y, REAR_AXLE.z),
        rad_inner=0.355,
        thick=0.014,
        width=0.145,
        ang_start=math.radians(22.0),
        ang_end=math.radians(118.0),
        steps=10,
        mat_index=0,
    )
    # Hanging black rubber mudflap
    box_m(bm, (0.125, 0.010, 0.12), (0.0, 0.96, 0.41), rot_euler=(-0.22, 0.0, 0.0), mat_index=4)
    # Steel rear luggage/camera-bag rack behind seat (90s reporter touch!)
    for sx in (-0.095, +0.095):
        sweep_tube(bm, [(sx, 0.56, 0.74), (sx, 0.85, 0.75)], 0.010, segs=6, mat_index=2)
        beam_m(bm, (sx, 0.54, 0.68), (sx, 0.79, 0.74), 0.014, 0.014, mat_index=2)
    for ry in (0.61, 0.71, 0.81):
        beam_m(bm, (-0.095, ry, 0.745), (0.095, ry, 0.745), 0.014, 0.012, mat_index=2)
    beam_m(bm, (-0.095, 0.85, 0.75), (0.095, 0.85, 0.75), 0.016, 0.016, mat_index=2)

    # Taillight bracket + housing + rear turn signal pods + rear license plate
    box_m(bm, (0.10, 0.055, 0.065), (0.0, 0.90, 0.67), rot_euler=(-0.15, 0.0, 0.0), bevel_m=0.008, mat_index=1)
    # Blank weathered metal license plate (no text/numbers for Roblox moderation!)
    box_m(bm, (0.16, 0.010, 0.095), (0.0, 0.945, 0.565), rot_euler=(-0.18, 0.0, 0.0), bevel_m=0.003, mat_index=1)
    for sx in (-1.0, +1.0):
        beam_m(bm, (sx * 0.06, 0.88, 0.665), (sx * 0.135, 0.88, 0.665), 0.014, 0.014, mat_index=1)
        box_m(bm, (0.045, 0.048, 0.045), (sx * 0.15, 0.88, 0.665), bevel_m=0.008, mat_index=1)

    obj = kl.finalize_mesh("motor_raka_chassis", bm, mats, island_margin=0.012)
    obj.location = (0.0, 0.0, 0.0)
    return obj


def build_steer(mats):
    """Origin at STEER_PIVOT (0, -0.41, 0.80): Triple clamps, forks + rubber boots, front fender,
    square 90s headlamp housing, analog speedo, high braced handlebars, grips, levers, mirrors."""
    bm = bmesh.new()

    # Local coordinates relative to STEER_PIVOT!
    axle_loc = FRONT_AXLE - STEER_PIVOT
    dir_fork = axle_loc.normalized()

    # Upper & lower triple clamps
    box_m(bm, (0.185, 0.065, 0.022), (0.0, 0.0, 0.08), rot_euler=(RAKE_RAD, 0.0, 0.0), bevel_m=0.005, mat_index=1)
    box_m(bm, (0.185, 0.068, 0.024), (0.0, dir_fork.y * 0.12, dir_fork.z * 0.12), rot_euler=(RAKE_RAD, 0.0, 0.0), bevel_m=0.005, mat_index=1)

    # Left & right telescopic fork legs + corrugated rubber fork boots (gaiters)
    for sx in (-0.078, +0.078):
        p_top = Vector((sx, -dir_fork.y * 0.09, -dir_fork.z * 0.09))
        p_mid = p_top.lerp(Vector((sx, axle_loc.y, axle_loc.z)), 0.56)
        p_bot = Vector((sx, axle_loc.y, axle_loc.z))
        # Upper chrome stanchion
        sweep_tube(bm, [p_top, p_mid], 0.015, segs=8, mat_index=2)
        # Corrugated black rubber fork gaiter (4 bellows rings)
        for bi in range(4):
            pb = p_top.lerp(p_mid, 0.42 + bi * 0.14)
            cyl_m(bm, 0.022, 0.022, 0.022, pb, segs=10, rot_euler=(RAKE_RAD, 0.0, 0.0), mat_index=4)
        # Lower fork slider tube
        sweep_tube(bm, [p_mid, p_bot], 0.021, segs=8, mat_index=3)

    # Front fender (curved around front axle in local space!)
    curved_fender(
        bm,
        (axle_loc.y, axle_loc.z),
        rad_inner=0.355,
        thick=0.013,
        width=0.132,
        ang_start=math.radians(62.0),
        ang_end=math.radians(146.0),
        steps=10,
        mat_index=0,
    )
    # Front fender steel stay bracket
    for sx in (-0.072, +0.072):
        beam_m(bm, (sx, axle_loc.y + 0.02, axle_loc.z + 0.08), (sx * 0.85, axle_loc.y - 0.08, axle_loc.z + 0.35), 0.010, 0.010, mat_index=2)

    # Iconic 1990s Square Headlamp Cowling (hollowed front cavity for bulb + glass lens!)
    # Shell: back box + top/bottom/left/right frame walls creating real recessed reflector bay
    hl_y = -0.145
    hl_z = -0.025
    # Back cap
    box_m(bm, (0.165, 0.065, 0.125), (0.0, hl_y + 0.040, hl_z), bevel_m=0.010, mat_index=1)
    # 4 bezel walls around front cavity facing -Y
    box_m(bm, (0.165, 0.055, 0.020), (0.0, hl_y - 0.012, hl_z + 0.052), bevel_m=0.004, mat_index=1)  # top + small visor
    box_m(bm, (0.165, 0.055, 0.020), (0.0, hl_y - 0.012, hl_z - 0.052), bevel_m=0.004, mat_index=1)  # bottom
    box_m(bm, (0.020, 0.055, 0.088), (-0.072, hl_y - 0.012, hl_z), bevel_m=0.004, mat_index=1)       # left
    box_m(bm, (0.020, 0.055, 0.088), (+0.072, hl_y - 0.012, hl_z), bevel_m=0.004, mat_index=1)       # right
    # Side mounting ears
    for sx in (-0.084, +0.084):
        beam_m(bm, (sx * 0.92, -0.04, -0.025), (sx, hl_y + 0.03, hl_z), 0.010, 0.026, mat_index=1)

    # Analog Speedometer Pod + Ignition Barrel above headlamp (aligned strictly along n_sp)
    sp_base = Vector((0.0, -0.085, 0.110))
    n_sp = Vector((0.0, -math.sin(0.68), math.cos(0.68)))
    cyl_m(bm, 0.044, 0.046, 0.048, tuple(sp_base), segs=12, rot_euler=(0.68, 0.0, 0.0), mat_index=1)
    # Recessed dial backing sitting cleanly proud of pod top (no coplanar face!)
    cyl_m(bm, 0.035, 0.035, 0.006, tuple(sp_base + n_sp * 0.0275), segs=12, rot_euler=(0.68, 0.0, 0.0), mat_index=7)

    # Front turn signal stalks & pods
    for sx in (-1.0, +1.0):
        beam_m(bm, (sx * 0.085, -0.10, -0.01), (sx * 0.155, -0.10, -0.01), 0.012, 0.012, mat_index=1)
        box_m(bm, (0.042, 0.045, 0.042), (sx * 0.175, -0.10, -0.01), bevel_m=0.008, mat_index=1)

    # Tall 90s Commuter-Trail Handlebars + Cross-Brace + Rubber Grips + Levers
    hb_pts = [
        (-0.37, +0.04, 0.22),
        (-0.26, +0.01, 0.23),
        (-0.14, -0.02, 0.21),
        (-0.07, -0.02, 0.12),
        (+0.07, -0.02, 0.12),
        (+0.14, -0.02, 0.21),
        (+0.26, +0.01, 0.23),
        (+0.37, +0.04, 0.22),
    ]
    sweep_tube(bm, hb_pts, 0.011, segs=8, mat_index=2)
    # Crossbar brace
    beam_m(bm, (-0.135, -0.01, 0.205), (0.135, -0.01, 0.205), 0.012, 0.012, mat_index=2)
    # Handlebar risers
    for sx in (-0.045, +0.045):
        beam_m(bm, (sx, -0.01, 0.08), (sx, -0.02, 0.125), 0.022, 0.022, mat_index=1)
    # Left & right rubber grips + control switches + brake/clutch levers
    for sx in (-1.0, +1.0):
        cyl_m(bm, 0.017, 0.017, 0.115, (sx * 0.315, 0.025, 0.225), segs=8, rot_euler=(0.0, math.pi * 0.5, sx * -0.25), mat_index=4)
        box_m(bm, (0.036, 0.036, 0.040), (sx * 0.24, 0.01, 0.226), bevel_m=0.005, mat_index=1)
        beam_m(bm, (sx * 0.24, -0.01, 0.22), (sx * 0.35, -0.035, 0.21), 0.008, 0.014, mat_index=2)

    # Rear-View Mirrors (stalks + square-rounded housings facing +Y back at rider)
    for sx in (-1.0, +1.0):
        m_pts = [
            (sx * 0.22, 0.00, 0.24),
            (sx * 0.26, 0.01, 0.36),
            (sx * 0.31, 0.02, 0.40),
        ]
        sweep_tube(bm, m_pts, 0.006, segs=6, mat_index=1)
        # Mirror housing (open cavity on +Y side for mirror glass!)
        box_m(bm, (0.105, 0.024, 0.068), (sx * 0.32, 0.018, 0.415), rot_euler=(0.0, 0.0, sx * -0.18), bevel_m=0.006, mat_index=1)

    obj = kl.finalize_mesh("motor_raka_steer", bm, mats, island_margin=0.012)
    obj.location = tuple(STEER_PIVOT)
    return obj


def build_wheel(name: str, pivot_vec: Vector, tire_half_w: float, has_sprocket: bool, mats):
    """Exact axle-centered wheel (Origin = axle) for clean Roblox HingeConstraint / CFrame spin."""
    bm = bmesh.new()

    r_out = WHEEL_RADIUS
    r_rim_out = 0.222
    r_rim_in = 0.198
    r_hub = 0.062

    # 1. Tire torus-like profile (chamfered commuter-trail cross section)
    hw = tire_half_w
    tire_prof = [
        (r_rim_out - 0.005, -hw * 0.72),
        (r_out - 0.022, -hw),
        (r_out, -hw * 0.55),
        (r_out, +hw * 0.55),
        (r_out - 0.022, +hw),
        (r_rim_out - 0.005, +hw * 0.72),
    ]
    revolve_wheel_profile(bm, tire_prof, segs=22, mat_index=4)

    # Subtle raised tread blocks around tire (gives super clear visual feedback when wheel spins!)
    for s in range(16):
        ang = 2.0 * math.pi * s / 16
        r_mid = r_out + 0.002
        cy, cz = math.cos(ang) * r_mid, math.sin(ang) * r_mid
        x_off = (0.010 if s % 2 == 0 else -0.010)
        box_m(bm, (hw * 1.15, 0.028, 0.012), (x_off, cy, cz), rot_euler=(ang - math.pi * 0.5, 0.0, 0.0), mat_index=4)

    # 2. Steel wheel rim
    rw = hw * 0.76
    rim_prof = [
        (r_rim_in, -rw),
        (r_rim_out, -rw),
        (r_rim_out, +rw),
        (r_rim_in, +rw),
    ]
    revolve_wheel_profile(bm, rim_prof, segs=22, mat_index=2)

    # 3. Center drum brake hub + axle end-caps
    cyl_m(bm, r_hub, r_hub, hw * 2.15, (0.0, 0.0, 0.0), segs=12, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=3)
    cyl_m(bm, 0.020, 0.020, hw * 2.60, (0.0, 0.0, 0.0), segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=2)

    if has_sprocket:
        # Rear chain sprocket on left side (-X)
        cyl_m(bm, 0.095, 0.095, 0.010, (-hw * 1.28, 0.0, 0.0), segs=14, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=8)

    # 4. 10 crossed steel spoke pairs (20 spokes, slightly thicker for crisp silhouette)
    for s in range(10):
        ang1 = 2.0 * math.pi * s / 10
        ang2 = ang1 + 0.35
        sx = hw * 0.75 if s % 2 == 0 else -hw * 0.75
        p_hub = (sx, math.cos(ang1) * (r_hub * 0.85), math.sin(ang1) * (r_hub * 0.85))
        p_rim = (0.0, math.cos(ang2) * (r_rim_in + 0.004), math.sin(ang2) * (r_rim_in + 0.004))
        beam_m(bm, p_hub, p_rim, 0.0070, 0.0070, mat_index=2)

    obj = kl.finalize_mesh(name, bm, mats, island_margin=0.012)
    obj.location = tuple(pivot_vec)
    return obj


def build_kickstarter(mats):
    """Origin at KICK_PIVOT (0.12, 0.025, 0.34): Forged steel kick-starter arm + rubber pedal."""
    bm = bmesh.new()
    # Shaft collar at origin
    cyl_m(bm, 0.016, 0.016, 0.036, (0.012, 0.0, 0.0), segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=2)
    # Swept crank arm arcing out and up-back (ready to kick down in QTE!)
    arm_pts = [
        (0.024, 0.0, 0.0),
        (0.055, 0.015, 0.045),
        (0.068, 0.075, 0.145),
        (0.068, 0.115, 0.215),
    ]
    sweep_tube(bm, arm_pts, 0.0095, segs=6, mat_index=2)
    # Folding rubber kick pedal protruding to +X
    cyl_m(bm, 0.014, 0.014, 0.075, (0.105, 0.115, 0.215), segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=4)

    obj = kl.finalize_mesh("motor_raka_kickstarter", bm, mats, island_margin=0.02)
    obj.location = tuple(KICK_PIVOT)
    return obj


def build_stand(mats):
    """Origin at STAND_PIVOT (-0.115, 0.09, 0.225): Side kickstand in tucked riding position."""
    bm = bmesh.new()
    cyl_m(bm, 0.014, 0.014, 0.028, (0.0, 0.0, 0.0), segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=1)
    # Tucked back & slightly up so zero ground collision while riding!
    beam_m(bm, (0.0, 0.0, 0.0), (-0.035, 0.26, -0.035), 0.016, 0.016, mat_index=1)
    box_m(bm, (0.040, 0.040, 0.010), (-0.042, 0.265, -0.038), rot_euler=(0.15, 0.0, 0.0), mat_index=1)

    obj = kl.finalize_mesh("motor_raka_stand", bm, mats, island_margin=0.02)
    obj.location = tuple(STAND_PIVOT)
    return obj


def build_glass_and_light_parts():
    """Creates separate crystal-clear glass, mirror glass, bulb, and amber/red lens MeshParts."""
    objs = []

    # 1. motor_raka_glass (origin = STEER_PIVOT): Clear headlight lens + speedometer glass
    bm_g = bmesh.new()
    # Square headlight glass lens seated cleanly inside the front cowling cavity
    box_m(bm_g, (0.120, 0.012, 0.084), (0.0, -0.175, -0.025), bevel_m=0.003, mat_index=0)
    # Round speedometer glass disc cleanly proud of dial face with air gap
    sp_base = Vector((0.0, -0.085, 0.110))
    n_sp = Vector((0.0, -math.sin(0.68), math.cos(0.68)))
    cyl_m(bm_g, 0.038, 0.038, 0.007, tuple(sp_base + n_sp * 0.0365), segs=12, rot_euler=(0.68, 0.0, 0.0), mat_index=0)
    g_obj = kl.finalize_mesh("motor_raka_glass", bm_g, [make_glass_mat("MR_ClearGlass", "#D6E2DF", 0.14, 0.05)], island_margin=0.02)
    g_obj.location = tuple(STEER_PIVOT)
    objs.append(g_obj)

    # 2. motor_raka_mirror_glass (origin = STEER_PIVOT): Reflective mirror faces on +Y side
    bm_m = bmesh.new()
    for sx in (-1.0, +1.0):
        box_m(bm_m, (0.092, 0.006, 0.056), (sx * 0.32, 0.031, 0.415), rot_euler=(0.0, 0.0, sx * -0.18), mat_index=0)
    m_obj = kl.finalize_mesh("motor_raka_mirror_glass", bm_m, [make_mirror_mat("MR_MirrorGlass")], island_margin=0.02)
    m_obj.location = tuple(STEER_PIVOT)
    objs.append(m_obj)

    # 3. motor_raka_bulb (origin = STEER_PIVOT): Inner reflector + warm tungsten bulb behind glass
    bm_b = bmesh.new()
    # Reflector backing plate + glowing bulb sphere/cylinder inside headlamp cavity
    box_m(bm_b, (0.112, 0.010, 0.076), (0.0, -0.140, -0.025), mat_index=0)
    cyl_m(bm_b, 0.018, 0.012, 0.024, (0.0, -0.156, -0.025), segs=10, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=0)
    b_obj = kl.finalize_mesh("motor_raka_bulb", bm_b, [make_bulb_mat("MR_HeadlightBulb")], island_margin=0.02)
    b_obj.location = tuple(STEER_PIVOT)
    objs.append(b_obj)

    # 4. motor_raka_steer_amber_glass (origin = STEER_PIVOT): Front turn-signal amber lenses
    bm_sa = bmesh.new()
    for sx in (-1.0, +1.0):
        box_m(bm_sa, (0.032, 0.012, 0.032), (sx * 0.175, -0.126, -0.01), bevel_m=0.004, mat_index=0)
    sa_obj = kl.finalize_mesh(
        "motor_raka_steer_amber_glass",
        bm_sa,
        [make_glass_mat("MR_FrontAmberGlass", "#E08215", 0.48, 0.08)],
        island_margin=0.02,
    )
    sa_obj.location = tuple(STEER_PIVOT)
    objs.append(sa_obj)

    # 5. motor_raka_taillight_glass (origin = 0,0,0): Rear ruby taillight lens + rear amber lenses
    bm_t = bmesh.new()
    # Ruby taillight lens on +Y face of rear taillight housing
    box_m(bm_t, (0.088, 0.016, 0.052), (0.0, 0.930, 0.665), rot_euler=(-0.15, 0.0, 0.0), bevel_m=0.005, mat_index=0)
    # Rear turn signal amber lenses
    for sx in (-1.0, +1.0):
        box_m(bm_t, (0.032, 0.012, 0.032), (sx * 0.15, 0.908, 0.665), bevel_m=0.004, mat_index=1)
    t_obj = kl.finalize_mesh(
        "motor_raka_taillight_glass",
        bm_t,
        [
            make_glass_mat("MR_TailRedGlass", "#C21D18", 0.45, 0.08),
            make_glass_mat("MR_RearAmberGlass", "#E08215", 0.48, 0.08),
        ],
        island_margin=0.02,
    )
    t_obj.location = (0.0, 0.0, 0.0)
    objs.append(t_obj)

    return objs


# ---------------------------------------------------------------------------
# Multi-Object PBR Bake (Color, Roughness, Metallic, Normal)
# ---------------------------------------------------------------------------
def bake_opaque_atlas(objs: list, prefix: str = "motor_raka_1996", tex_size: int = 1024):
    kl.ensure_dir(TEX_DIR)
    col_p = os.path.join(TEX_DIR, f"{prefix}_color.png")
    rgh_p = os.path.join(TEX_DIR, f"{prefix}_roughness.png")
    met_p = os.path.join(TEX_DIR, f"{prefix}_metallic.png")
    nrm_p = os.path.join(TEX_DIR, f"{prefix}_normal.png")

    # Pack all opaque mechanical parts onto one shared non-overlapping UV atlas
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(48.0), island_margin=0.008)
    bpy.ops.object.mode_set(mode="OBJECT")

    ic = bpy.data.images.new(f"MR_{prefix}_C", tex_size, tex_size, alpha=False)
    ic.colorspace_settings.name = "sRGB"
    ir = bpy.data.images.new(f"MR_{prefix}_R", tex_size, tex_size, alpha=False)
    ir.colorspace_settings.name = "Non-Color"
    im_m = bpy.data.images.new(f"MR_{prefix}_M", tex_size, tex_size, alpha=False)
    im_m.colorspace_settings.name = "Non-Color"
    inrm = bpy.data.images.new(f"MR_{prefix}_N", tex_size, tex_size, alpha=False)
    inrm.colorspace_settings.name = "Non-Color"

    hidden = []
    for o in bpy.data.objects:
        if o not in objs and o.type == "MESH":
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

    # Collect unique materials across all opaque objects
    unique_mats = []
    for o in objs:
        for m in o.data.materials:
            if m and m not in unique_mats:
                unique_mats.append(m)

    bake_nodes = []
    for m in unique_mats:
        n = m.node_tree.nodes.new("ShaderNodeTexImage")
        n.name = "BakeTarget"
        bake_nodes.append((m.node_tree, n))

    def run_bake(btype, im, path):
        for nt, tn in bake_nodes:
            tn.image = im
            nt.nodes.active = tn
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.bake(type=btype)
        im.filepath_raw = path
        im.file_format = "PNG"
        im.save()

    run_bake("DIFFUSE", ic, col_p)
    run_bake("ROUGHNESS", ir, rgh_p)
    run_bake("NORMAL", inrm, nrm_p)

    # Bake Metallic map via temporary Emission shader so chrome vs paint vs rubber stays exact!
    saved_links = []
    for m in unique_mats:
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        bsdf = nt.nodes.get("Principled BSDF")
        if out and bsdf:
            met_val = bsdf.inputs["Metallic"].default_value
            orig_src = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].links else None
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (met_val, met_val, met_val, 1.0)
            nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
            saved_links.append((nt, out, orig_src, em))

    run_bake("EMIT", im_m, met_p)

    for nt, out, orig_src, em in saved_links:
        if orig_src:
            nt.links.new(orig_src, out.inputs["Surface"])
        nt.nodes.remove(em)

    for nt, tn in bake_nodes:
        nt.nodes.remove(tn)
    for o, hr in hidden:
        o.hide_render = hr

    # Pack Roughness (G) + Metallic (B) into one glTF-compliant ORM image (eliminates multi-image warning!)
    orm_p = os.path.join(TEX_DIR, f"{prefix}_orm.png")
    im_orm = bpy.data.images.new(f"MR_{prefix}_ORM", tex_size, tex_size, alpha=False)
    im_orm.colorspace_settings.name = "Non-Color"
    r_px = list(ir.pixels)
    m_px = list(im_m.pixels)
    orm_px = [1.0] * len(r_px)
    orm_px[1::4] = r_px[1::4]   # Green = Roughness
    orm_px[2::4] = m_px[2::4]   # Blue = Metallic
    im_orm.pixels[:] = orm_px
    im_orm.filepath_raw = orm_p
    im_orm.file_format = "PNG"
    im_orm.save()

    # Bind single clean glTF-ready baked material using ORM Separate Color
    bmat = bpy.data.materials.new(f"MR_{prefix}_Baked")
    bmat.use_nodes = True
    nt = bmat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    im_c_disk = bpy.data.images.load(col_p, check_existing=True)
    im_c_disk.colorspace_settings.name = "sRGB"
    tx_c = nt.nodes.new("ShaderNodeTexImage")
    tx_c.image = im_c_disk
    nt.links.new(tx_c.outputs["Color"], bsdf.inputs["Base Color"])

    im_orm_disk = bpy.data.images.load(orm_p, check_existing=True)
    im_orm_disk.colorspace_settings.name = "Non-Color"
    tx_orm = nt.nodes.new("ShaderNodeTexImage")
    tx_orm.image = im_orm_disk
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tx_orm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])

    im_n = bpy.data.images.load(nrm_p, check_existing=True)
    im_n.colorspace_settings.name = "Non-Color"
    txn = nt.nodes.new("ShaderNodeTexImage")
    txn.image = im_n
    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(txn.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])

    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(bmat)

    return {"color": col_p, "roughness": rgh_p, "metallic": met_p, "orm": orm_p, "normal": nrm_p}


# ---------------------------------------------------------------------------
# Coplanar Z-Fighting Audit (Same-Facing Overlapping Polygons)
# ---------------------------------------------------------------------------
def audit_z_fighting(all_objs):
    def _poly_clip_2d(subj, clip):
        def inside(p, a, b):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-7

        def inter(p1, p2, a, b):
            dc = (a[0] - b[0], a[1] - b[1])
            dp = (p1[0] - p2[0], p1[1] - p2[1])
            n1 = a[0] * b[1] - a[1] * b[0]
            n2 = p1[0] * p2[1] - p1[1] * p2[0]
            den = dc[0] * dp[1] - dc[1] * dp[0]
            return p1 if abs(den) < 1e-12 else ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)

        out = list(subj)
        for ii in range(len(clip)):
            a, b = clip[ii - 1], clip[ii]
            inp, out = out, []
            if not inp:
                break
            s = inp[-1]
            for e in inp:
                if inside(e, a, b):
                    if not inside(s, a, b):
                        out.append(inter(s, e, a, b))
                    out.append(e)
                elif inside(s, a, b):
                    out.append(inter(s, e, a, b))
                s = e
        return out

    def _poly_area_2d(pts):
        return 0.0 if len(pts) < 3 else 0.5 * abs(
            sum(pts[ii][0] * pts[(ii + 1) % len(pts)][1] - pts[(ii + 1) % len(pts)][0] * pts[ii][1] for ii in range(len(pts)))
        )

    bpy.context.view_layer.update()
    faces = []
    for o in all_objs:
        bc_z = bmesh.new()
        bc_z.from_mesh(o.data)
        bc_z.transform(o.matrix_world)
        bc_z.normal_update()
        for f in bc_z.faces:
            pts = [v.co.copy() for v in f.verts]
            n = f.normal.normalized()
            c = f.calc_center_median()
            faces.append((
                o.name,
                pts,
                n,
                c,
                c.dot(n),
                Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
                Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))),
            ))
        bc_z.free()

    same_hits = 0
    for i in range(len(faces)):
        o1, pts1, n1, c1, d1, bmin1, bmax1 = faces[i]
        ref = Vector((1, 0, 0)) if abs(n1.x) < 0.8 else Vector((0, 1, 0))
        u = n1.cross(ref).normalized()
        v = n1.cross(u).normalized()
        p2_1 = [((p - c1).dot(u), (p - c1).dot(v)) for p in pts1]
        if sum(p2_1[k][0] * p2_1[(k + 1) % len(p2_1)][1] - p2_1[(k + 1) % len(p2_1)][0] * p2_1[k][1] for k in range(len(p2_1))) < 0:
            p2_1 = list(reversed(p2_1))
        for j in range(i + 1, len(faces)):
            o2, pts2, n2, c2, d2, bmin2, bmax2 = faces[j]
            if n1.dot(n2) < 0.995 or abs(d1 - d2) > 0.0025:
                continue
            if (
                bmax1.x + 1e-4 < bmin2.x
                or bmax2.x + 1e-4 < bmin1.x
                or bmax1.y + 1e-4 < bmin2.y
                or bmax2.y + 1e-4 < bmin1.y
                or bmax1.z + 1e-4 < bmin2.z
                or bmax2.z + 1e-4 < bmin1.z
            ):
                continue
            p2_2 = [((p - c1).dot(u), (p - c1).dot(v)) for p in pts2]
            if sum(p2_2[k][0] * p2_2[(k + 1) % len(p2_2)][1] - p2_2[(k + 1) % len(p2_2)][0] * p2_2[k][1] for k in range(len(p2_2))) < 0:
                p2_2 = list(reversed(p2_2))
            area = _poly_area_2d(_poly_clip_2d(p2_1, p2_2))
            if area > 5e-5:
                same_hits += 1
                print(f"Z-FIGHT: {o1} vs {o2} area={area:.6f}m2 c1={tuple(round(x,3) for x in c1)} c2={tuple(round(x,3) for x in c2)}")
    print(f"Z-FIGHT AUDIT [MOTOR_RAKA]: real_same_facing_polygon_overlaps = {same_hits}")
    assert same_hits == 0, f"Found {same_hits} same-facing coplanar overlaps!"


def ensure_outward_islands(obj):
    """Guarantee every closed-manifold mesh island has positive signed volume (outward normals)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    visited = set()
    fixed = 0
    for f in bm.faces:
        if f in visited:
            continue
        stack = [f]
        grp = []
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            grp.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf not in visited:
                        stack.append(nf)
        vol = 0.0
        for lf in grp:
            v0 = lf.verts[0].co
            for i in range(1, len(lf.verts) - 1):
                vol += v0.dot(lf.verts[i].co.cross(lf.verts[i + 1].co)) / 6.0
        if vol < 0:
            bmesh.ops.reverse_faces(bm, faces=grp)
            fixed += 1
    if fixed > 0:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        # Re-verify after recalc: if recalc flipped anything back, reverse without recalc
        bm.normal_update()
        visited2 = set()
        for f in bm.faces:
            if f in visited2:
                continue
            stack = [f]
            grp = []
            while stack:
                cur = stack.pop()
                if cur in visited2:
                    continue
                visited2.add(cur)
                grp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf not in visited2:
                            stack.append(nf)
            vol = 0.0
            for lf in grp:
                v0 = lf.verts[0].co
                for i in range(1, len(lf.verts) - 1):
                    vol += v0.dot(lf.verts[i].co.cross(lf.verts[i + 1].co)) / 6.0
            if vol < 0:
                bmesh.ops.reverse_faces(bm, faces=grp)
        bm.to_mesh(obj.data)
    bm.free()


# ---------------------------------------------------------------------------
# Main Build + Validate + Bake + Export
# ---------------------------------------------------------------------------
def build_motor_raka_1996():
    reset_scene_clean()
    mats = get_opaque_materials()

    chassis_obj = build_chassis(mats)
    steer_obj = build_steer(mats)
    wheel_f_obj = build_wheel("motor_raka_wheel_front", FRONT_AXLE, tire_half_w=0.042, has_sprocket=False, mats=mats)
    wheel_r_obj = build_wheel("motor_raka_wheel_rear", REAR_AXLE, tire_half_w=0.050, has_sprocket=True, mats=mats)
    kick_obj = build_kickstarter(mats)
    stand_obj = build_stand(mats)
    glass_objs = build_glass_and_light_parts()

    opaque_objs = [chassis_obj, steer_obj, wheel_f_obj, wheel_r_obj, kick_obj, stand_obj]
    all_objs = opaque_objs + glass_objs

    for o in all_objs:
        ensure_outward_islands(o)

    audit_z_fighting(all_objs)

    total_tris = 0
    part_stats = {}
    for o in all_objs:
        bc = bmesh.new()
        bc.from_mesh(o.data)
        t = sum(len(f.verts) - 2 for f in bc.faces)
        nm = len([e for e in bc.edges if not e.is_manifold])
        isl, inv = kl._count_inverted_islands(bc)
        vol = bc.calc_volume(signed=True)
        bc.free()
        assert nm == 0 and inv == 0 and vol > 0, f"[{o.name}] nm={nm} inv={inv} vol={vol}"
        total_tris += t
        part_stats[o.name] = {"tris": t, "islands": isl, "nonManifold": nm, "inverted": inv}
        print(f"PART {o.name:28s}: tris={t:4d}, islands={isl:3d}, nm={nm}, inv={inv}, origin={tuple(round(v, 3) for v in o.location)}")

    print(f"TOTAL COMBINED TRIS: {total_tris} ({len(all_objs)} rig-ready MeshParts)")

    tex_paths = bake_opaque_atlas(opaque_objs, prefix="motor_raka_1996", tex_size=1024)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"
                    sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "motor_raka_1996_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = chassis_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_materials="EXPORT",
    )

    meta_path = os.path.join(MESH_DIR, "motor_raka_1996_high.meta.json")
    kl.write_meta(
        {
            "asset": "motor_raka_1996",
            "version": 1,
            "inspiration": "1990s Indonesian commuter-trail motorcycle (Honda Win 100 / GL-era homage, zero logos)",
            "scale": "1 Blender unit = 1 meter (Roblox 1 stud = 0.28 m)",
            "totalTriangles": total_tris,
            "separateParts": [o.name for o in all_objs],
            "partStats": part_stats,
            "pivotsMeters": {
                "chassis": [0.0, 0.0, 0.0],
                "steer": [round(v, 4) for v in STEER_PIVOT],
                "steerRakeDeg": round(math.degrees(RAKE_RAD), 2),
                "wheelFront": [round(v, 4) for v in FRONT_AXLE],
                "wheelRear": [round(v, 4) for v in REAR_AXLE],
                "wheelRadiusM": WHEEL_RADIUS,
                "kickstarter": [round(v, 4) for v in KICK_PIVOT],
                "stand": [round(v, 4) for v in STAND_PIVOT],
            },
            "robloxSetup": {
                "glassParts": ["motor_raka_glass", "motor_raka_steer_amber_glass", "motor_raka_taillight_glass"],
                "glassMaterial": "Enum.Material.Glass",
                "glassTransparency": {"clear": 0.78, "amberRed": 0.45},
                "bulbPart": "motor_raka_bulb",
                "mirrorPart": "motor_raka_mirror_glass",
            },
            "glb": glb_path,
            "textures": tex_paths,
        },
        meta_path,
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_motor_raka_1996()
