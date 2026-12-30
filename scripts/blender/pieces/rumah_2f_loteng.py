"""Desa Wening — 13. Rumah Bata 2 Lantai + Loteng (3-Story Brick & Timber Attic House).

Reference: docs/concept/ref_3d_rumah_2f_loteng.jpg (Orthographic Front + Side elevations)
Measured Reference Proportions:
- Front W/H: 0.908 | Side D/H: 0.867 (~46W x 43D x 51H studs across 3 stories!)
- Floor 1 (1F): Mossy concrete plinth (Z=2.0), partial right-half terracotta porch awning
  on 2 timber posts covering main front door + window, left window open to sky,
  interior 1F->2F staircase up through stairwell floor cutout
- Floor 2 (2F): Recessed open left-half front balcony w/ wooden balustrade & balcony door,
  right-half enclosed stucco room w/ exposed red-brick peel patches & 3-part window,
  4-sided terracotta hip roof skirt + interior 2F->Loteng staircase
- Floor 3 (Loteng / Attic): Inset horizontal dark-wood plank attic w/ front twin
  shuttered windows, left/right cracked gable shutter windows, tall terracotta gable roof

Budget: <= 4,500 tris combined (Hero Landmark / Multi-Story tier, docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)

Editable Separated MeshParts (in build/meshes/rumah_2f_loteng_high.glb):
1. rumah_2f_loteng_high  — Plinth, walls w/ true cutouts + brick peel patches, 2F slab w/
                           stairwell cutout + balcony deck, 3F wood attic + floor cutout,
                           2 walkable interior staircases (1F->2F->3F), porch, 2F/3F roofs.
2. rum2f_door_front      — 1F main plank front door (hinge pivot; 0.00 closed & threshold!).
3. rum2f_door_balcony    — 2F balcony access door (hinge pivot; 0.00 closed!).
4. rum2f_windows         — Door frames, 2F balcony wood railing, 1F/2F/3F window frames & shutters.
5. rum2f_glass           — Clear transparent glass panes inside all 1F/2F/3F cutout windows.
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
# Reference-Calibrated Dimensions (studs; Front = -Y, Roof Ridge along X)
# Front W/H ~ 0.908, Side D/H ~ 0.867
# ---------------------------------------------------------------------------
HX = 19.00                 # 38.0 studs enclosed main walls width
Y0 = -16.00                # Front main ground & 2F outer wall face (-Y)
Y1 = +17.50                # Back wall outer face (+Y -> 33.5D deep!)
Y_MID = (Y0 + Y1) * 0.5    # +0.75
WALL_T = 0.85

# 1F Right-Half Front Porch (-Y outside X in [-4.8 .. +19.0])
PORCH_Y0 = -22.80
PORCH_X0 = -4.80
DECK_Z = 2.00

# Story Levels (R15 comfortable head heights & walkable stair rises!)
F2_FLOOR_BOT = 16.20
F2_FLOOR_TOP = 17.00       # 1F floor-to-ceiling ~14.1 studs!
BALC_Y1 = -7.00            # 2F Left Balcony wall recessed back to Y = -7.00 (9.0D open veranda!)
BALC_X_SPLIT = -0.20       # Left X < -0.20 is open balcony; Right X >= -0.20 is enclosed 2F wall!

F2_WALL_TOP = 30.80        # 2F roof eave height (~13.8 studs clear!)
F2_ROOF_HX = HX + 3.80     # 22.80 -> 45.60 total width!
F2_EAVE_Y0 = Y0 - 3.60     # -19.60
F2_EAVE_Y1 = Y1 + 3.40     # +20.90
F2_ROOF_TOP_Z = 35.80

# Floor 3 (Loteng Wooden Attic): Inset cleanly above 2F hip skirt!
ATTIC_HX = 16.50
ATTIC_Y0 = -8.60
ATTIC_Y1 = +13.60
ATTIC_MID_Y = (ATTIC_Y0 + ATTIC_Y1) * 0.5   # +2.50
F3_FLOOR_BOT = 34.40
F3_FLOOR_TOP = 35.10
F3_WALL_TOP = 42.55         # Seals tightly up into 3F roof backing (zero eave light leak!)
F3_RIDGE_Z = 50.60         # Total height 50.6 (W=45.6 / H=50.6 = 0.901 vs Ref 0.908!)
F3_ROOF_HX = ATTIC_HX + 2.60
F3_EAVE_Y0 = ATTIC_Y0 - 2.60  # -11.20
F3_EAVE_Y1 = ATTIC_Y1 + 2.60  # +16.20
F3_EAVE_Z = 40.90

# Doors & Windows (True Cutouts + R15 Walkable!)
DOOR_W = 4.90              # Clear 4.30W!
DOOR_H = 8.40              # Clear dh = 8.02H >= 7.0H R15!
FRM_T = 0.30

# Stairwell Floor Cutout Bounds (L-shaped R15 walkable <= 0.76 rise stairs!)
# 1F->2F (20 steps @ 0.746Z): Flight 1A (+Y along X=14.1..18.1) -> MidLanding -> Flight 1B (-X along Y=12.6..16.6)
ST1_A = (+13.95, +18.15, +8.20, +16.65)
ST1_B = (+2.40, +13.95, +12.40, +16.65)
# 2F->3F (24 steps @ 0.754Z): Flight 2A (-Y along X=-15.8..-11.6) -> MidLanding -> Flight 2B (+X along Y=-2.6..+1.5 under 3F ridge!)
ST2_A = (-15.80, -11.60, -2.60, +4.20)
ST2_B = (-11.60, +1.40, -2.60, +1.50)


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]; cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos); el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.50, ao_strength=0.42):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = ao_dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [(0.0, (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength, 1.0)), (0.85, (1.0, 1.0, 1.0, 1.0))])
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
    nt.links.new(color_socket, mix.inputs[6]); nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    return mix.outputs[2]


def add_wall_with_cutouts(bm, axis: str, pos: float, span_min: float, span_max: float,
                          z_bot: float, z_top: float, thick: float, openings: list, mat_index: int):
    u_cuts = sorted({span_min, span_max} | {op[0] for op in openings} | {op[1] for op in openings})
    for i in range(len(u_cuts) - 1):
        u0, u1 = u_cuts[i], u_cuts[i + 1]
        if u1 - u0 < 0.02:
            continue
        uc, uw = (u0 + u1) * 0.5, u1 - u0
        voids = sorted([(op[2], op[3]) for op in openings if op[0] <= u0 + 1e-4 and op[1] >= u1 - 1e-4])
        z_cur = z_bot
        solid_spans = []
        for vz0, vz1 in voids:
            if vz0 > z_cur + 0.02:
                solid_spans.append((z_cur, vz0))
            z_cur = max(z_cur, vz1)
        if z_top > z_cur + 0.02:
            solid_spans.append((z_cur, z_top))
        for za, zb in solid_spans:
            sz, zc = zb - za, (za + zb) * 0.5
            if axis == "X":
                kl.add_box(bm, (uw, thick, sz), (uc, pos, zc), mat_index=mat_index)
            else:
                kl.add_box(bm, (thick, uw, sz), (pos, uc, zc), mat_index=mat_index)


def add_slab_with_cutout(bm, x0, x1, y0, y1, z0, z1, holes: list, mat_index: int):
    """Build floor slab divided cleanly around rectangular holes, merging collinear runs to save tris."""
    xs = sorted({x0, x1} | {h[0] for h in holes} | {h[1] for h in holes})
    ys = sorted({y0, y1} | {h[2] for h in holes} | {h[3] for h in holes})
    hz, cz = z1 - z0, (z0 + z1) * 0.5
    # Greedy Y-strip merge per X-band so slab needs only ~4-5 boxes instead of 20+
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i + 1]
        if xb - xa < 0.02: continue
        xc, xw = (xa + xb) * 0.5, xb - xa
        run_y0 = None
        for j in range(len(ys) - 1):
            ya, yb = ys[j], ys[j + 1]
            if yb - ya < 0.02: continue
            inside_hole = any(h[0] <= xa + 1e-4 and h[1] >= xb - 1e-4 and h[2] <= ya + 1e-4 and h[3] >= yb - 1e-4 for h in holes)
            if not inside_hole:
                if run_y0 is None: run_y0 = ya
            else:
                if run_y0 is not None:
                    kl.add_box(bm, (xw, ya - run_y0, hz), (xc, (run_y0 + ya) * 0.5, cz), mat_index=mat_index)
                    run_y0 = None
        if run_y0 is not None:
            kl.add_box(bm, (xw, ys[-1] - run_y0, hz), (xc, (run_y0 + ys[-1]) * 0.5, cz), mat_index=mat_index)


def add_unified_stair_flight(bm, x0, x1, y0, y1, z0, z1, n_steps, dir_axis, mat_index):
    """Closed-solid single-piece staircase w/ crisp stepped treads, flat sloped underside & 0 Z-fight!"""
    # Build 2D profile (u = forward run, w = vertical height) then extrude cleanly across perpendicular width
    w_span = (y1 - y0) if dir_axis in ("+Y", "-Y") else (x1 - x0)
    run_len = (y1 - y0) if dir_axis in ("+Y", "-Y") else (x1 - x0)
    du = run_len / n_steps
    dz = (z1 - z0) / n_steps
    # Profile loop along forward axis u (0 .. run_len): steps on top, clean diagonal soffit beneath
    prof = [(0.0, 0.0)]
    for k in range(n_steps):
        prof.append((k * du, (k + 1) * dz))
        prof.append(((k + 1) * du, (k + 1) * dz))
    # Back / top closure down to sloped soffit thickness (~0.95 studs)
    soffit = min(1.05, dz * 1.45)
    prof.append((run_len, (z1 - z0) - soffit))
    prof.append((du * 0.8, 0.0))

    def _to_world(u_val, z_rel, side_val):
        z_w = (z0 + z_rel) * STUD
        if dir_axis == "+Y":
            return Vector((side_val * STUD, (y0 + u_val) * STUD, z_w))
        if dir_axis == "-Y":
            return Vector((side_val * STUD, (y1 - u_val) * STUD, z_w))
        if dir_axis == "+X":
            return Vector(((x0 + u_val) * STUD, side_val * STUD, z_w))
        # "-X"
        return Vector(((x1 - u_val) * STUD, side_val * STUD, z_w))

    s_a = x0 if dir_axis in ("+Y", "-Y") else y0
    s_b = x1 if dir_axis in ("+Y", "-Y") else y1
    va = [bm.verts.new(_to_world(u, zr, s_a)) for (u, zr) in prof]
    vb = [bm.verts.new(_to_world(u, zr, s_b)) for (u, zr) in prof]
    faces = []
    # Side caps (keep quad/convex chunks or polygon; Smart UV & bmesh handle N-gon sides cleanly; triangulate later or convex slices)
    faces.append(bm.faces.new(va))
    faces.append(bm.faces.new(list(reversed(vb))))
    nn = len(prof)
    for idx in range(nn):
        nxt = (idx + 1) % nn
        faces.append(bm.faces.new([va[idx], vb[idx], vb[nxt], va[nxt]]))
    for f in faces:
        f.material_index = mat_index


def add_hip_ring_rect(bm, x0_o, x1_o, y0_o, y1_o, z_o, x0_i, x1_i, y0_i, y1_i, z_i, thick_z, mat_index=0):
    def qv(x0, x1, y0, y1, z):
        return [bm.verts.new((x0 * STUD, y0 * STUD, z * STUD)), bm.verts.new((x1 * STUD, y0 * STUD, z * STUD)),
                bm.verts.new((x1 * STUD, y1 * STUD, z * STUD)), bm.verts.new((x0 * STUD, y1 * STUD, z * STUD))]
    ol, ou = qv(x0_o, x1_o, y0_o, y1_o, z_o), qv(x0_o, x1_o, y0_o, y1_o, z_o + thick_z)
    il, iu = qv(x0_i, x1_i, y0_i, y1_i, z_i), qv(x0_i, x1_i, y0_i, y1_i, z_i + thick_z)
    faces = []
    for i in range(4):
        j = (i + 1) % 4
        faces.append(bm.faces.new([ou[i], ou[j], iu[j], iu[i]]))
        faces.append(bm.faces.new([il[i], il[j], ol[j], ol[i]]))
        faces.append(bm.faces.new([ol[i], ol[j], ou[j], ou[i]]))
        faces.append(bm.faces.new([iu[i], iu[j], il[j], il[i]]))
    for f in faces: f.material_index = mat_index


def add_sloped_roof_strip(bm, x0_s, x1_s, y_top, z_top, y_bot, z_bot, thick_z, mat_index):
    x0, x1 = x0_s * STUD, x1_s * STUD
    v = [
        bm.verts.new((x0, y_top * STUD, z_top * STUD)), bm.verts.new((x1, y_top * STUD, z_top * STUD)),
        bm.verts.new((x1, y_bot * STUD, z_bot * STUD)), bm.verts.new((x0, y_bot * STUD, z_bot * STUD)),
        bm.verts.new((x0, y_top * STUD, (z_top + thick_z) * STUD)), bm.verts.new((x1, y_top * STUD, (z_top + thick_z) * STUD)),
        bm.verts.new((x1, y_bot * STUD, (z_bot + thick_z) * STUD)), bm.verts.new((x0, y_bot * STUD, (z_bot + thick_z) * STUD)),
    ]
    faces = [
        bm.faces.new([v[3], v[2], v[1], v[0]]), bm.faces.new([v[4], v[5], v[6], v[7]]),
        bm.faces.new([v[0], v[1], v[5], v[4]]), bm.faces.new([v[2], v[3], v[7], v[6]]),
        bm.faces.new([v[3], v[0], v[4], v[7]]), bm.faces.new([v[1], v[2], v[6], v[5]]),
    ]
    for f in faces: f.material_index = mat_index


def add_gable_triangle_fill(bm, x_center, thick, y_left, y_apex, y_right, z_base, z_apex, mat_index):
    xa, xb = (x_center - thick * 0.5) * STUD, (x_center + thick * 0.5) * STUD
    yl, ya, yr = y_left * STUD, y_apex * STUD, y_right * STUD
    zb, za = z_base * STUD, z_apex * STUD
    v = [bm.verts.new((xa, yl, zb)), bm.verts.new((xa, yr, zb)), bm.verts.new((xa, ya, za)),
         bm.verts.new((xb, yl, zb)), bm.verts.new((xb, yr, zb)), bm.verts.new((xb, ya, za))]
    faces = [bm.faces.new([v[0], v[1], v[2]]), bm.faces.new([v[5], v[4], v[3]]),
             bm.faces.new([v[0], v[3], v[4], v[1]]), bm.faces.new([v[1], v[4], v[5], v[2]]), bm.faces.new([v[2], v[5], v[3], v[0]])]
    for f in faces: f.material_index = mat_index


# ---------------------------------------------------------------------------
# Procedural Reference-Sampled Materials
# ---------------------------------------------------------------------------
def make_plaster_brick_peel_mat(name: str):
    """Weathered cream stucco w/ damp mossy lower band & localized exposed red-brick peel patches!"""
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_u = nt.nodes.new("ShaderNodeMath"); add_u.operation = "ADD"; nt.links.new(sep.outputs["X"], add_u.inputs[0]); nt.links.new(sep.outputs["Y"], add_u.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(add_u.outputs["Value"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    # Plaster base (warm off-white #D4D2C7 w/ damp staining)
    n_pl = nt.nodes.new("ShaderNodeTexNoise"); n_pl.inputs["Scale"].default_value = 1.4; n_pl.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_pl.inputs["Vector"])
    r_pl = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(r_pl.color_ramp, [(0.22, kl.hex_to_linear("#A6A497")), (0.55, kl.hex_to_linear("#C7C5B8")), (0.85, kl.hex_to_linear("#DDDCD2"))])
    nt.links.new(n_pl.outputs["Fac"], r_pl.inputs["Fac"])

    # Readable exposed red-brick courses (matching ref front-right 2F, side 2F top, side 1F upper)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.inputs["Scale"].default_value = 1.8; br.inputs["Mortar Size"].default_value = 0.055
    br.inputs["Brick Width"].default_value = 0.62; br.inputs["Row Height"].default_value = 0.28
    br.inputs["Color1"].default_value = kl.hex_to_linear("#B35A3E"); br.inputs["Color2"].default_value = kl.hex_to_linear("#8D412A")
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#B5AA9A"); nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    # Organic noise-eroded localized brick-peel mask centered at exact reference wall spots!
    n_edge = nt.nodes.new("ShaderNodeTexNoise"); n_edge.inputs["Scale"].default_value = 3.2; n_edge.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_edge.inputs["Vector"])

    def _patch_mask(cx, cy, cz, rx, ry, rz):
        sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"
        sub.inputs[1].default_value = (cx * STUD, cy * STUD, cz * STUD)
        nt.links.new(tc.outputs["Object"], sub.inputs[0])
        div = nt.nodes.new("ShaderNodeVectorMath"); div.operation = "DIVIDE"
        div.inputs[1].default_value = (rx * STUD, ry * STUD, rz * STUD)
        nt.links.new(sub.outputs["Vector"], div.inputs[0])
        ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
        nt.links.new(div.outputs["Vector"], ln.inputs[0])
        # Perturb normalized ellipsoid radius with noise so edge looks ragged/peeling
        n_off = nt.nodes.new("ShaderNodeMath"); n_off.operation = "MULTIPLY_ADD"
        n_off.inputs[1].default_value = 0.45; n_off.inputs[2].default_value = -0.22
        nt.links.new(n_edge.outputs["Fac"], n_off.inputs[0])
        d_p = nt.nodes.new("ShaderNodeMath"); d_p.operation = "ADD"
        nt.links.new(ln.outputs["Value"], d_p.inputs[0]); nt.links.new(n_off.outputs["Value"], d_p.inputs[1])
        rm = nt.nodes.new("ShaderNodeMapRange"); rm.clamp = True
        rm.inputs["From Min"].default_value = 0.85; rm.inputs["From Max"].default_value = 1.00
        rm.inputs["To Min"].default_value = 1.0; rm.inputs["To Max"].default_value = 0.0
        nt.links.new(d_p.outputs["Value"], rm.inputs["Value"])
        return rm.outputs["Result"]

    p1 = _patch_mask(+13.0, Y0 - 0.04, 18.6, 3.2, 0.55, 1.45)       # Front 2F exterior only (0 bleed inside!)
    p2 = _patch_mask(HX + 0.04, -11.5, 28.0, 0.55, 3.4, 1.50)       # Right side 2F exterior only
    p3 = _patch_mask(HX + 0.04, +11.8, 14.2, 0.55, 3.8, 1.55)       # Right side 1F exterior only
    p4 = _patch_mask(-HX - 0.04, +6.5, 27.6, 0.55, 3.6, 1.45)       # Left side 2F exterior only
    m12 = nt.nodes.new("ShaderNodeMath"); m12.operation = "MAXIMUM"; nt.links.new(p1, m12.inputs[0]); nt.links.new(p2, m12.inputs[1])
    m34 = nt.nodes.new("ShaderNodeMath"); m34.operation = "MAXIMUM"; nt.links.new(p3, m34.inputs[0]); nt.links.new(p4, m34.inputs[1])
    m_all = nt.nodes.new("ShaderNodeMath"); m_all.operation = "MAXIMUM"; nt.links.new(m12.outputs["Value"], m_all.inputs[0]); nt.links.new(m34.outputs["Value"], m_all.inputs[1])

    mx1 = nt.nodes.new("ShaderNodeMix"); mx1.data_type = "RGBA"
    nt.links.new(m_all.outputs["Value"], mx1.inputs["Factor"]); nt.links.new(r_pl.outputs["Color"], mx1.inputs[6]); nt.links.new(br.outputs["Color"], mx1.inputs[7])

    # Climbing damp green-olive moss near Z = DECK_Z bottom!
    z_mr = nt.nodes.new("ShaderNodeMapRange"); z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = DECK_Z * STUD; z_mr.inputs["From Max"].default_value = (DECK_Z + 4.8) * STUD
    z_mr.inputs["To Min"].default_value = 1.05; z_mr.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; nt.links.new(z_mr.outputs["Result"], mm.inputs[0]); nt.links.new(n_pl.outputs["Fac"], mm.inputs[1])
    rm_k = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(rm_k.color_ramp, [(0.18, (0, 0, 0, 1)), (0.48, (0.85, 0.85, 0.85, 1))])
    nt.links.new(mm.outputs["Value"], rm_k.inputs["Fac"])
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = "RGBA"
    nt.links.new(rm_k.outputs["Color"], mx2.inputs["Factor"]); nt.links.new(mx1.outputs[2], mx2.inputs[6])
    mx2.inputs[7].default_value = kl.hex_to_linear("#565E33")

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.38; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(n_pl.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, mx2.outputs[2], 0.50, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_horizontal_wood_siding_mat(name: str):
    """Dark aged horizontal wood plank siding for the 3F Loteng attic (crisp ~1.1 stud plank pitch)."""
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs["Z"], comb.inputs["X"])
    # Scale 0.55 -> crisp horizontal clapboards ~0.30m tall so 7 planks visibly read on 3F!
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"; wv.wave_profile = "SAW"; wv.inputs["Scale"].default_value = 0.58
    nt.links.new(comb.outputs["Vector"], wv.inputs["Vector"])

    mp_g = nt.nodes.new("ShaderNodeMapping"); mp_g.inputs["Scale"].default_value = (1.6, 1.6, 12.0)
    nt.links.new(tc.outputs["Object"], mp_g.inputs["Vector"])
    ng = nt.nodes.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 2.2; ng.inputs["Detail"].default_value = 7.0
    nt.links.new(mp_g.outputs["Vector"], ng.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.20, kl.hex_to_linear("#3D3127")), (0.55, kl.hex_to_linear("#564638")), (0.86, kl.hex_to_linear("#6E5B4B"))])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])

    rm_s = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(rm_s.color_ramp, [(0.0, (0.46, 0.46, 0.46, 1)), (0.16, (1.0, 1.0, 1.0, 1))])
    nt.links.new(wv.outputs["Fac"], rm_s.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    nt.links.new(rc.outputs["Color"], mx.inputs[6]); nt.links.new(rm_s.outputs["Color"], mx.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.55; bump.inputs["Distance"].default_value = 0.025
    nt.links.new(wv.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.89
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.42, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_terracotta_roof_mat(name: str, is_cap: bool = False):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs["X"], comb.inputs["X"]); nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.inputs["Scale"].default_value = 1.4 if is_cap else 2.2; br.inputs["Mortar Size"].default_value = 0.035
    br.inputs["Brick Width"].default_value = 0.36; br.inputs["Row Height"].default_value = 0.42
    br.inputs["Color1"].default_value = kl.hex_to_linear("#BA7450" if is_cap else "#AF6846")
    br.inputs["Color2"].default_value = kl.hex_to_linear("#9C5B3C" if is_cap else "#8E4E31")
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#5C311F"); nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.55; bump.inputs["Distance"].default_value = 0.025
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.90
    nt.links.new(_wire_ao_tint(nt, br.outputs["Color"], 0.44, 0.40), bsdf.inputs["Base Color"])
    return mat


def make_concrete_mat(name: str):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.6; n1.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.24, kl.hex_to_linear("#63635C")), (0.56, kl.hex_to_linear("#87867E")), (0.86, kl.hex_to_linear("#A2A098"))])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.45, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_wood_trim_mat(name: str, hi="#6B5644", mid="#524031", lo="#382A1E"):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (12.0, 12.0, 1.5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ng = nt.nodes.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 2.6; ng.inputs["Detail"].default_value = 7.0
    nt.links.new(mp.outputs["Vector"], ng.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.22, kl.hex_to_linear(lo)), (0.55, kl.hex_to_linear(mid)), (0.86, kl.hex_to_linear(hi))])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])
    bsdf.inputs["Roughness"].default_value = 0.88
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.35, 0.40), bsdf.inputs["Base Color"])
    return mat


def bake_objects_to_pbr(objs, tex_prefix, tex_size=1024):
    col_path = os.path.join(TEX_DIR, f"{tex_prefix}_color.png")
    rgh_path = os.path.join(TEX_DIR, f"{tex_prefix}_roughness.png")
    nrm_path = os.path.join(TEX_DIR, f"{tex_prefix}_normal.png")

    def new_img(nm, cs):
        old = bpy.data.images.get(nm)
        if old: bpy.data.images.remove(old)
        im = bpy.data.images.new(nm, width=tex_size, height=tex_size, alpha=False)
        im.colorspace_settings.name = cs; return im

    img_col, img_rgh, img_nrm = new_img(f"{tex_prefix}_C", "sRGB"), new_img(f"{tex_prefix}_R", "Non-Color"), new_img(f"{tex_prefix}_N", "Non-Color")
    hidden = []
    target_set = set(objs)
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in target_set:
            hidden.append((o, o.hide_render)); o.hide_render = True

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 16
    scene.cycles.use_denoising = False; scene.render.bake.margin = 4; scene.render.bake.use_clear = True

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

    def attach_target(img):
        created, seen = [], set()
        for o in objs:
            for mat in o.data.materials:
                if mat in seen: continue
                seen.add(mat); nt = mat.node_tree; tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img
                for n in nt.nodes: n.select = False
                tn.select = True; nt.nodes.active = tn; created.append((nt, tn))
        return created

    def remove_nodes(created):
        for nt, tn in created: nt.nodes.remove(tn)

    ns = attach_target(img_col)
    scene.render.bake.use_pass_direct = False; scene.render.bake.use_pass_indirect = False; scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE"); img_col.filepath_raw = col_path; img_col.file_format = "PNG"; img_col.save(); remove_nodes(ns)

    ns = attach_target(img_rgh)
    bpy.ops.object.bake(type="ROUGHNESS"); img_rgh.filepath_raw = rgh_path; img_rgh.file_format = "PNG"; img_rgh.save(); remove_nodes(ns)

    ns = attach_target(img_nrm)
    bpy.ops.object.bake(type="NORMAL"); img_nrm.filepath_raw = nrm_path; img_nrm.file_format = "PNG"; img_nrm.save(); remove_nodes(ns)

    for o, hr in hidden: o.hide_render = hr

    bmat = bpy.data.materials.new(f"{tex_prefix}_BakedPBR")
    bmat.use_nodes = True; nt = bmat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0; nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def add_tex(path, cs):
        im = bpy.data.images.load(path); im.colorspace_settings.name = cs
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; return tx

    tc, tr, tn = add_tex(col_path, "sRGB"), add_tex(rgh_path, "Non-Color"), add_tex(nrm_path, "Non-Color")
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"]); nt.links.new(tn.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])

    for o in objs:
        o.data.materials.clear(); o.data.materials.append(bmat)
    return {"color": col_path, "roughness": rgh_path, "normal": nrm_path}


def build_rumah_2f_loteng():
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("R2F_") or mat.name.startswith("rum2f") or mat.name.startswith("rumah_2f"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    MAT_WALL = 0
    MAT_CONC = 1
    MAT_ATTIC = 2
    MAT_WOOD = 3
    MAT_TILE = 4
    MAT_CAP = 5
    MAT_IN_FLOOR = 6

    mats_shell = [
        make_plaster_brick_peel_mat("R2F_CreamWall"),
        make_concrete_mat("R2F_Concrete"),
        make_horizontal_wood_siding_mat("R2F_AtticSiding"),
        make_wood_trim_mat("R2F_WoodTrim"),
        make_terracotta_roof_mat("R2F_ClayTile", is_cap=False),
        make_terracotta_roof_mat("R2F_ClayCap", is_cap=True),
        kl.make_matte_material("R2F_FloorDeck", "#7D756A", roughness=0.88),
    ]

    # =======================================================================
    # PART 1: rumah_2f_loteng_high — 3-Story Shell w/ Cutout Stairs & Balcony
    # =======================================================================
    bm = bmesh.new()

    # 1a. 1F Plinth, Right-Half Porch Slab & Front Step (non-overlapping butt joints!)
    kl.add_box(bm, (HX * 2.0 + 0.40, Y1 - Y0 + 0.40, DECK_Z), (0.0, Y_MID, DECK_Z * 0.5), mat_index=MAT_CONC)
    # Right-half porch concrete slab starts cleanly at Y0 - 0.20 out to PORCH_Y0!
    p_len_y = (Y0 - 0.20) - PORCH_Y0
    p_cy = (PORCH_Y0 + Y0 - 0.20) * 0.5
    kl.add_box(bm, (HX + 0.20 - PORCH_X0, p_len_y, DECK_Z * 0.90), ((PORCH_X0 + HX + 0.20) * 0.5, p_cy, DECK_Z * 0.45), mat_index=MAT_CONC)
    # Front doorstep outside main door (-0.80 center)
    kl.add_box(bm, (DOOR_W + 1.4, 2.20, DECK_Z * 0.48), (-0.80, PORCH_Y0 - 1.10, DECK_Z * 0.24), mat_index=MAT_CONC)

    # Interior 1F clean floor pad + flush doorway threshold sill slabs (buried -0.04 inside plinth so 0 bottom Z-fight!)
    FLOOR_Z = DECK_Z + 0.08
    kl.add_box(bm, ((HX - WALL_T - 0.20) * 2.0, (Y1 - Y0) - WALL_T * 2.0 - 0.30, 0.12), (0.0, Y_MID, DECK_Z + 0.02), mat_index=MAT_IN_FLOOR)
    kl.add_box(bm, (DOOR_W - FRM_T * 2.0, WALL_T + 0.08, 0.12), (-0.80, Y0 + WALL_T * 0.5, DECK_Z + 0.02), mat_index=MAT_IN_FLOOR)
    kl.add_box(bm, (DOOR_W - FRM_T * 2.0, WALL_T + 0.08, 0.06), (-5.6, BALC_Y1 + WALL_T * 0.5, F2_FLOOR_TOP + 0.01), mat_index=MAT_IN_FLOOR)

    # 1F Right Porch: 2 Timber Posts + Tie-Beams + Knee Braces + Sloped Terracotta Porch Awning!
    awn_top_y, awn_top_z = Y0 - 0.15, F2_FLOOR_BOT - 0.15
    awn_bot_y, awn_bot_z = PORCH_Y0 - 1.35, 11.40
    tie_z = awn_bot_z - 0.52
    for px in (PORCH_X0 + 0.55, HX - 0.55):
        ph = awn_bot_z + 0.08 - DECK_Z * 0.90
        kl.add_box(bm, (0.62, 0.62, ph), (px, PORCH_Y0 + 0.55, DECK_Z * 0.90 + ph * 0.5), mat_index=MAT_WOOD)
        kl.add_box(bm, (0.48, Y0 - (PORCH_Y0 + 0.86), 0.46), (px, (PORCH_Y0 + 0.86 + Y0) * 0.5, tie_z), mat_index=MAT_WOOD)
        kl.add_beam(bm, (px, PORCH_Y0 + 0.84, tie_z - 1.65), (px, PORCH_Y0 + 2.35, tie_z - 0.22), 0.34, 0.26, mat_index=MAT_WOOD)
    kl.add_box(bm, ((HX - 0.86) - (PORCH_X0 + 0.86), 0.48, 0.48), ((PORCH_X0 + HX) * 0.5, PORCH_Y0 + 0.55, tie_z - 0.05), mat_index=MAT_WOOD)
    add_sloped_roof_strip(bm, PORCH_X0 + 0.15, HX + 0.25, awn_top_y, awn_top_z - 0.42, awn_bot_y + 0.12, awn_bot_z - 0.42, 0.14, MAT_WOOD)
    for c in range(4):
        t0, t1 = c / 4.0, (c + 1.0) / 4.0
        yt = awn_top_y + (awn_bot_y - awn_top_y) * t0
        yb = awn_top_y + (awn_bot_y - awn_top_y) * t1
        zt = awn_top_z + (awn_bot_z - awn_top_z) * t0 + 0.02
        zb = awn_top_z + (awn_bot_z - awn_top_z) * t1 + 0.12
        dx_m = (c % 2) * 0.02
        add_sloped_roof_strip(bm, PORCH_X0 + dx_m, HX + 0.35 - dx_m, yt, zt, yb, zb, 0.18, MAT_TILE)

    # 1b. Exterior Corner Pilasters + 1F Walls w/ True Door & 4 Cutout Windows!
    pil_w = 1.15
    pil_z0 = DECK_Z - 0.03
    for px in (-HX + pil_w * 0.5, +HX - pil_w * 0.5):
        for py in (Y0 + pil_w * 0.5, Y1 - pil_w * 0.5):
            # Front-left corner & rear corners run cleanly all the way up from DECK_Z-0.03 -> F2_WALL_TOP!
            kl.add_box(bm, (pil_w, pil_w, F2_WALL_TOP - pil_z0), (px, py, (pil_z0 + F2_WALL_TOP) * 0.5), mat_index=MAT_WALL)
    # 1F Middle split pilaster on Front (at BALC_X_SPLIT) + Side & Back floor trim band!
    w1_z0 = DECK_Z - 0.02
    f1_front_ops = [
        (-11.8 - 2.6, -11.8 + 2.6, 5.20, 12.20),
        (-0.80 - DOOR_W * 0.5, -0.80 + DOOR_W * 0.5, w1_z0, 12.20),
        (+10.4 - 2.6, +10.4 + 2.6, 5.20, 12.20),
    ]
    add_wall_with_cutouts(bm, "X", Y0 + WALL_T * 0.5, -HX + pil_w, +HX - pil_w, w1_z0, F2_FLOOR_BOT, WALL_T, f1_front_ops, MAT_WALL)
    # 1F Back Wall (+Y): 2 rear windows
    f1_back_ops = [(-10.0 - 2.6, -10.0 + 2.6, 5.20, 12.20), (+10.0 - 2.6, +10.0 + 2.6, 5.20, 12.20)]
    add_wall_with_cutouts(bm, "X", Y1 - WALL_T * 0.5, -HX + pil_w, +HX - pil_w, w1_z0, F2_FLOOR_BOT, WALL_T, f1_back_ops, MAT_WALL)
    # 1F Left (-X) & Right (+X) Solid Plastered Side Walls (matching calm SIDE view ref!)
    for sx in (-HX + WALL_T * 0.5, +HX - WALL_T * 0.5):
        kl.add_box(bm, (WALL_T, (Y1 - pil_w) - (Y0 + pil_w), F2_FLOOR_BOT - w1_z0),
                   (sx, Y_MID, (w1_z0 + F2_FLOOR_BOT) * 0.5), mat_index=MAT_WALL)

    # 1c. 1F Interior Partitions (Living Room + Kitchen + Stair Hall), Ceiling Joists & 2F Slab w/ ST1 Cutout!
    int_t = 0.65
    # Ends tuck +0.03 inside exterior walls (±18.18) and top +0.02 inside F2_FLOOR_BOT concrete slab -> 0 coplanar Z-fight!
    f1_div_ops = [(-12.0, -7.4, FLOOR_Z - 0.02, 10.60), (+4.5, +9.5, FLOOR_Z - 0.02, 11.20)]
    add_wall_with_cutouts(bm, "X", +1.50, -HX + WALL_T - 0.03, +HX - WALL_T + 0.03, FLOOR_Z - 0.02, F2_FLOOR_BOT + 0.02, int_t, f1_div_ops, MAT_WALL)
    add_wall_with_cutouts(bm, "Y", +2.00, +1.50 + int_t * 0.5, Y1 - WALL_T + 0.03, FLOOR_Z - 0.02, F2_FLOOR_BOT + 0.02, int_t,
                          [(+5.0, +9.5, FLOOR_Z - 0.02, 10.60)], MAT_WALL)
    # 1F Living Room + Kitchen center timber ceiling joist
    kl.add_box(bm, (0.42, (1.50 - int_t * 0.5) - (Y0 + WALL_T) - 0.04, 0.44),
               (-4.0, (Y0 + WALL_T + 1.50 - int_t * 0.5) * 0.5, F2_FLOOR_BOT - 0.22), mat_index=MAT_WOOD)
    kl.add_box(bm, (0.42, (Y1 - WALL_T) - (1.50 + int_t * 0.5) - 0.04, 0.44),
               (-6.0, (1.50 + int_t * 0.5 + Y1 - WALL_T) * 0.5, F2_FLOOR_BOT - 0.22), mat_index=MAT_WOOD)

    add_slab_with_cutout(bm, -HX - 0.12, +HX + 0.12, Y0 - 0.12, Y1 + 0.12, F2_FLOOR_BOT, F2_FLOOR_TOP,
                         holes=[ST1_A, ST1_B], mat_index=MAT_CONC)

    def add_rail_segment(rail_bm, p0, p1, add_post_0=True, add_post_1=True):
        """Non-overlapping butt-jointed timber guardrail/handrail between post centers p0 and p1."""
        pw, ph, r_w, r_h = 0.28, 3.25, 0.20, 0.20
        if add_post_0:
            kl.add_box(rail_bm, (pw, pw, ph), (p0[0], p0[1], p0[2] + ph * 0.5), mat_index=MAT_WOOD)
        if add_post_1:
            kl.add_box(rail_bm, (pw, pw, ph), (p1[0], p1[1], p1[2] + ph * 0.5), mat_index=MAT_WOOD)
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln > 0.4:
            t_in = 0.145 / ln
            pa = (p0[0] + dx * t_in, p0[1] + dy * t_in, p0[2] + dz * t_in)
            pb = (p1[0] - dx * t_in, p1[1] - dy * t_in, p1[2] - dz * t_in)
            kl.add_beam(rail_bm, (pa[0], pa[1], pa[2] + ph - 0.22), (pb[0], pb[1], pb[2] + ph - 0.22), r_w, r_h, mat_index=MAT_WOOD)

    # Staircase 1: L-shaped 1F -> 2F (18 steps @ 0.829Z rise -> super smooth R15 climb!)
    ST1_MID_Z = FLOOR_Z + (F2_FLOOR_TOP - FLOOR_Z) * (8.0 / 18.0)   # 8.711
    add_unified_stair_flight(bm, +14.15, +18.10, +4.20, +12.60, FLOOR_Z, ST1_MID_Z, 8, "+Y", MAT_WOOD)
    add_rail_segment(bm, (13.98, 4.20, FLOOR_Z), (13.98, 12.50, ST1_MID_Z), add_post_0=True, add_post_1=False)
    kl.add_box(bm, (4.15, 4.02, 0.65), (16.025, 14.61, ST1_MID_Z - 0.325), mat_index=MAT_WOOD)
    kl.add_box(bm, (0.36, 0.36, ST1_MID_Z - 0.65 - FLOOR_Z), (14.14, 12.79, (FLOOR_Z + ST1_MID_Z - 0.65) * 0.5), mat_index=MAT_WOOD)
    add_unified_stair_flight(bm, +2.40, +13.95, +12.65, +16.60, ST1_MID_Z, F2_FLOOR_TOP, 10, "-X", MAT_WOOD)
    add_rail_segment(bm, (13.98, 12.50, ST1_MID_Z), (2.45, 12.50, F2_FLOOR_TOP), add_post_0=True, add_post_1=False)
    # 2F Guardrails around ST1 stairwell opening (butt-jointed corner posts!)
    add_rail_segment(bm, (13.82, 8.20, F2_FLOOR_TOP), (13.82, 12.22, F2_FLOOR_TOP), add_post_0=True, add_post_1=True)
    add_rail_segment(bm, (13.82, 12.22, F2_FLOOR_TOP), (2.45, 12.22, F2_FLOOR_TOP), add_post_0=False, add_post_1=True)

    # 1d. 2F Enclosed Front-Right Bedroom + Open Recessed Left Balcony (-Y) + Inner Ceiling Tray!
    # Balcony left side open header beam stops cleanly at separator column face (BALC_X_SPLIT - 0.425)!
    kl.add_box(bm, ((BALC_X_SPLIT - 0.425) - (-HX + pil_w), 0.72, 1.35),
               ((-HX + pil_w + BALC_X_SPLIT - 0.425) * 0.5, Y0 + 0.45, F2_WALL_TOP - 0.675), mat_index=MAT_WALL)
    # Vertical separator column at BALC_X_SPLIT
    kl.add_box(bm, (0.85, 0.85, F2_WALL_TOP - F2_FLOOR_TOP), (BALC_X_SPLIT, Y0 + 0.45, (F2_FLOOR_TOP + F2_WALL_TOP) * 0.5), mat_index=MAT_WALL)
    # Recessed Balcony Back Wall (at Y = BALC_Y1, X = [-HX+pil_w .. BALC_X_SPLIT-0.425]) w/ Door + Window!
    balc_ops = [
        (-13.6 - 2.4, -13.6 + 2.4, 20.4, 27.6),
        (-5.6 - DOOR_W * 0.5, -5.6 + DOOR_W * 0.5, F2_FLOOR_TOP - 0.02, 27.6),
    ]
    add_wall_with_cutouts(bm, "X", BALC_Y1 + WALL_T * 0.5, -HX + pil_w, BALC_X_SPLIT - 0.425,
                          F2_FLOOR_TOP, F2_WALL_TOP, WALL_T, balc_ops, MAT_WALL)
    # Interior 2F Front-Right Bedroom enclosure (wall at X = BALC_X_SPLIT from Y0+0.88..+2.00 + back partition at Y=+2.00 w/ Door!)
    kl.add_box(bm, (int_t, +2.00 - (Y0 + 0.88), F2_WALL_TOP - F2_FLOOR_TOP),
               (BALC_X_SPLIT, (Y0 + 0.88 + 2.00) * 0.5, (F2_FLOOR_TOP + F2_WALL_TOP) * 0.5), mat_index=MAT_WALL)
    add_wall_with_cutouts(bm, "X", +2.00 + int_t * 0.5, BALC_X_SPLIT + int_t * 0.5, +HX - WALL_T,
                          F2_FLOOR_TOP, F2_WALL_TOP, int_t, [(+4.5, +9.0, F2_FLOOR_TOP - 0.02, 25.4)], MAT_WALL)
    # 2F Right-Half Front Wall (at Y0): Large 3-bay window cutout!
    f2_front_ops = [(+9.4 - 3.6, +9.4 + 3.6, 20.6, 27.8)]
    add_wall_with_cutouts(bm, "X", Y0 + WALL_T * 0.5, BALC_X_SPLIT + 0.425, +HX - pil_w,
                          F2_FLOOR_TOP, F2_WALL_TOP, WALL_T, f2_front_ops, MAT_WALL)
    # 2F Back Wall (+Y): 2 rear windows (back-left moved to -7.4 to stay completely clear of ST2 stair entry!)
    f2_back_ops = [(-7.4 - 2.4, -7.4 + 2.4, 20.4, 27.6), (+10.0 - 2.6, +10.0 + 2.6, 20.4, 27.6)]
    add_wall_with_cutouts(bm, "X", Y1 - WALL_T * 0.5, -HX + pil_w, +HX - pil_w, F2_FLOOR_TOP, F2_WALL_TOP, WALL_T, f2_back_ops, MAT_WALL)
    # 2F Left (-X, only behind BALC_Y1+WALL_T!) & Right (+X, full Y0+pil_w..Y1-pil_w!) Plaster Walls!
    kl.add_box(bm, (WALL_T, (Y1 - pil_w) - (BALC_Y1 + WALL_T), F2_WALL_TOP - F2_FLOOR_TOP),
               (-HX + WALL_T * 0.5, (BALC_Y1 + WALL_T + Y1 - pil_w) * 0.5, (F2_FLOOR_TOP + F2_WALL_TOP) * 0.5), mat_index=MAT_WALL)
    kl.add_box(bm, (WALL_T, (Y1 - pil_w) - (Y0 + pil_w), F2_WALL_TOP - F2_FLOOR_TOP),
               (+HX - WALL_T * 0.5, Y_MID, (F2_FLOOR_TOP + F2_WALL_TOP) * 0.5), mat_index=MAT_WALL)
    # 2F Interior Sloped Wood Perimeter Soffit Ceiling (cleanly sealing gap between 2F walls 30.80 and 3F slab 34.40!)
    add_hip_ring_rect(bm, -HX + 0.05, +HX - 0.05, Y0 + 0.05, Y1 - 0.05, F2_WALL_TOP - 0.14,
                      -ATTIC_HX - 0.05, +ATTIC_HX + 0.05, ATTIC_Y0 - 0.05, ATTIC_Y1 + 0.05, F3_FLOOR_BOT - 0.14, 0.14, MAT_WOOD)

    # 1e. 2F Sloped Hip Terracotta Skirt Roof (4 stepped clay courses bridging 2F walls -> 3F Attic!)
    add_hip_ring_rect(bm, -F2_ROOF_HX + 0.18, +F2_ROOF_HX - 0.18, F2_EAVE_Y0 + 0.18, F2_EAVE_Y1 - 0.18, F2_WALL_TOP - 0.48,
                      -ATTIC_HX + 0.2, +ATTIC_HX - 0.2, ATTIC_Y0 + 0.2, ATTIC_Y1 - 0.2, F2_ROOF_TOP_Z - 0.48, 0.14, MAT_WOOD)
    n_f2r = 4
    for c in range(n_f2r):
        t0, t1 = c / n_f2r, (c + 1.0) / n_f2r
        dx_m = (c % 2) * 0.025
        add_hip_ring_rect(
            bm,
            -F2_ROOF_HX + (ATTIC_HX - F2_ROOF_HX) * (-t0) + dx_m,
            +F2_ROOF_HX + (ATTIC_HX - F2_ROOF_HX) * t0 - dx_m,
            F2_EAVE_Y0 + (ATTIC_Y0 - F2_EAVE_Y0) * t0 + dx_m,
            F2_EAVE_Y1 + (ATTIC_Y1 - F2_EAVE_Y1) * t0 - dx_m,
            F2_WALL_TOP + (F2_ROOF_TOP_Z - F2_WALL_TOP) * t0 + 0.08,
            -F2_ROOF_HX + (ATTIC_HX - F2_ROOF_HX) * (-t1) + dx_m,
            +F2_ROOF_HX + (ATTIC_HX - F2_ROOF_HX) * t1 - dx_m,
            F2_EAVE_Y0 + (ATTIC_Y0 - F2_EAVE_Y0) * t1 + dx_m,
            F2_EAVE_Y1 + (ATTIC_Y1 - F2_EAVE_Y1) * t1 - dx_m,
            F2_WALL_TOP + (F2_ROOF_TOP_Z - F2_WALL_TOP) * t1 + 0.01,
            0.20, MAT_TILE
        )
    # 2F Hip ridges (jurai)
    for sx, x_e, x_i in ((-1, -F2_ROOF_HX, -ATTIC_HX), (+1, +F2_ROOF_HX, +ATTIC_HX)):
        for y_e, y_i in ((F2_EAVE_Y0, ATTIC_Y0), (F2_EAVE_Y1, ATTIC_Y1)):
            kl.add_beam(bm, (x_i, y_i, F2_ROOF_TOP_Z + 0.34), (x_e, y_e, F2_WALL_TOP + 0.36), 0.56, 0.32, mat_index=MAT_CAP)

    # 1f. 3F Loteng Timber Floor Slab (w/ ST2 Cutout centered under ridge!) + L-Shaped 2F->3F Staircase!
    add_slab_with_cutout(bm, -ATTIC_HX + 0.10, +ATTIC_HX - 0.10, ATTIC_Y0 + 0.10, ATTIC_Y1 - 0.10,
                         F3_FLOOR_BOT, F3_FLOOR_TOP, holes=[ST2_A, ST2_B], mat_index=MAT_WOOD)
    ST2_MID_Z = F2_FLOOR_TOP + (F3_FLOOR_TOP - F2_FLOOR_TOP) * (10.0 / 22.0)   # 25.227
    add_unified_stair_flight(bm, -15.75, -11.65, +1.50, +12.50, F2_FLOOR_TOP, ST2_MID_Z, 10, "-Y", MAT_WOOD)
    add_rail_segment(bm, (-11.46, +12.50, F2_FLOOR_TOP), (-11.46, +1.52, ST2_MID_Z), add_post_0=True, add_post_1=False)
    kl.add_box(bm, (4.10, 4.10, 0.65), (-13.70, -0.55, ST2_MID_Z - 0.325), mat_index=MAT_WOOD)
    kl.add_box(bm, (0.36, 0.36, ST2_MID_Z - 0.65 - F2_FLOOR_TOP), (-15.55, -2.40, (F2_FLOOR_TOP + ST2_MID_Z - 0.65) * 0.5), mat_index=MAT_WOOD)
    kl.add_box(bm, (0.36, 0.36, ST2_MID_Z - 0.65 - F2_FLOOR_TOP), (-11.85, -2.40, (F2_FLOOR_TOP + ST2_MID_Z - 0.65) * 0.5), mat_index=MAT_WOOD)
    add_unified_stair_flight(bm, -11.60, +1.40, -2.55, +1.30, ST2_MID_Z, F3_FLOOR_TOP, 12, "+X", MAT_WOOD)
    add_rail_segment(bm, (-11.46, +1.52, ST2_MID_Z), (+1.36, +1.52, F3_FLOOR_TOP), add_post_0=True, add_post_1=True)
    # 3F Loteng Stairwell Guardrails (clean butt-jointed perimeter without doubling Flight 2B's top rail!)
    add_rail_segment(bm, (-15.70, +4.35, F3_FLOOR_TOP), (-11.45, +4.35, F3_FLOOR_TOP), add_post_0=True, add_post_1=True)
    add_rail_segment(bm, (-11.45, +4.35, F3_FLOOR_TOP), (-11.45, +1.68, F3_FLOOR_TOP), add_post_0=False, add_post_1=True)
    add_rail_segment(bm, (-15.70, -2.75, F3_FLOOR_TOP), (+1.35, -2.75, F3_FLOOR_TOP), add_post_0=True, add_post_1=True)

    # 3F Attic Exposed Timber A-Frame Roof Trusses (Kuda-Kuda seamlessly connected to rafters & collar tie!)
    for kx in (-7.5, +7.5):
        kl.add_box(bm, (0.38, 0.48, 4.90), (kx, ATTIC_MID_Y, 47.65), mat_index=MAT_WOOD)
        kl.add_beam(bm, (kx, ATTIC_Y0 + 0.80, F3_WALL_TOP - 0.25), (kx, ATTIC_MID_Y - 0.26, F3_RIDGE_Z - 0.72), 0.34, 0.32, mat_index=MAT_WOOD)
        kl.add_beam(bm, (kx, ATTIC_Y1 - 0.80, F3_WALL_TOP - 0.25), (kx, ATTIC_MID_Y + 0.26, F3_RIDGE_Z - 0.72), 0.34, 0.32, mat_index=MAT_WOOD)
        kl.add_box(bm, (0.32, 13.4, 0.38), (kx, ATTIC_MID_Y, 45.10), mat_index=MAT_WOOD)

    # 1g. 3F Wooden Attic Walls (Horizontal Wood Siding + Corner/Center Posts + Gable Triangles!)
    a_z0 = F3_FLOOR_TOP - 0.02
    a_wt = 0.65
    for px in (-ATTIC_HX + 0.38, 0.0, +ATTIC_HX - 0.38):
        for py in (ATTIC_Y0 + 0.38, ATTIC_Y1 - 0.38):
            if px == 0.0 or py in (ATTIC_Y0 + 0.38, ATTIC_Y1 - 0.38):
                kl.add_box(bm, (0.76, 0.76, F3_WALL_TOP - a_z0), (px, py, (a_z0 + F3_WALL_TOP) * 0.5), mat_index=MAT_ATTIC)
    # Attic Front (-Y): 2 shuttered windows symmetrical (-8.5, +8.5)
    f3_ops_l = [(-8.5 - 2.0, -8.5 + 2.0, 36.8, 40.3)]
    f3_ops_r = [(+8.5 - 2.0, +8.5 + 2.0, 36.8, 40.3)]
    add_wall_with_cutouts(bm, "X", ATTIC_Y0 + a_wt * 0.5, -ATTIC_HX + 0.76, -0.38, a_z0, F3_WALL_TOP, a_wt, f3_ops_l, MAT_ATTIC)
    add_wall_with_cutouts(bm, "X", ATTIC_Y0 + a_wt * 0.5, +0.38, +ATTIC_HX - 0.76, a_z0, F3_WALL_TOP, a_wt, f3_ops_r, MAT_ATTIC)
    add_wall_with_cutouts(bm, "X", ATTIC_Y1 - a_wt * 0.5, -ATTIC_HX + 0.76, -0.38, a_z0, F3_WALL_TOP, a_wt, f3_ops_l, MAT_ATTIC)
    add_wall_with_cutouts(bm, "X", ATTIC_Y1 - a_wt * 0.5, +0.38, +ATTIC_HX - 0.76, a_z0, F3_WALL_TOP, a_wt, f3_ops_r, MAT_ATTIC)
    # Attic Left (-X) & Right (+X) Gable Walls w/ Centered Window + Triangle Peak!
    s3_ops = [(ATTIC_MID_Y - 1.8, ATTIC_MID_Y + 1.8, 36.8, 40.3)]
    for sx in (-ATTIC_HX + a_wt * 0.5, +ATTIC_HX - a_wt * 0.5):
        add_wall_with_cutouts(bm, "Y", sx, ATTIC_Y0 + 0.76, ATTIC_Y1 - 0.76, a_z0, F3_WALL_TOP, a_wt, s3_ops, MAT_ATTIC)
        add_gable_triangle_fill(bm, sx, a_wt * 0.92, ATTIC_Y0 + 0.10, ATTIC_MID_Y, ATTIC_Y1 - 0.10,
                                F3_WALL_TOP, F3_RIDGE_Z - 0.25, mat_index=MAT_ATTIC)

    # 1h. 3F Tall Terracotta Gable Roof (ridge backing meets at ATTIC_MID_Y -> 0 ridge light leak!)
    add_sloped_roof_strip(bm, -F3_ROOF_HX + 0.20, +F3_ROOF_HX - 0.20, ATTIC_MID_Y, F3_RIDGE_Z - 0.36, F3_EAVE_Y0 + 0.20, F3_EAVE_Z - 0.36, 0.14, MAT_WOOD)
    add_sloped_roof_strip(bm, -F3_ROOF_HX + 0.20, +F3_ROOF_HX - 0.20, ATTIC_MID_Y, F3_RIDGE_Z - 0.36, F3_EAVE_Y1 - 0.20, F3_EAVE_Z - 0.36, 0.14, MAT_WOOD)
    for ss, ye in ((-1.0, F3_EAVE_Y0), (+1.0, F3_EAVE_Y1)):
        for c in range(6):
            t0, t1 = c / 6.0, (c + 1.0) / 6.0
            yt = ATTIC_MID_Y + (ye - ATTIC_MID_Y) * t0 - ss * (-0.06 if c == 0 else 0.0)
            yb = ATTIC_MID_Y + (ye - ATTIC_MID_Y) * t1
            zt = F3_RIDGE_Z + (F3_EAVE_Z - F3_RIDGE_Z) * t0 + 0.02
            zb = F3_RIDGE_Z + (F3_EAVE_Z - F3_RIDGE_Z) * t1 + 0.14
            dx_m = ((c + (1 if ss > 0 else 0)) % 2) * 0.025
            add_sloped_roof_strip(bm, -F3_ROOF_HX + dx_m, +F3_ROOF_HX - dx_m, yt, zt, yb, zb, 0.20, MAT_TILE)
    for gx in (-F3_ROOF_HX + 0.32, +F3_ROOF_HX - 0.32):
        kl.add_beam(bm, (gx, ATTIC_MID_Y - 0.26, F3_RIDGE_Z + 0.42), (gx, F3_EAVE_Y0 + 0.04, F3_EAVE_Z + 0.56), 0.58, 0.32, mat_index=MAT_CAP)
        kl.add_beam(bm, (gx, ATTIC_MID_Y + 0.26, F3_RIDGE_Z + 0.42), (gx, F3_EAVE_Y1 - 0.04, F3_EAVE_Z + 0.56), 0.58, 0.32, mat_index=MAT_CAP)
    kl.add_cyl(bm, 0.50, F3_ROOF_HX * 2.0 + 0.20, (0.0, ATTIC_MID_Y, F3_RIDGE_Z + 0.46), segs=6, rot_euler=(0, math.pi * 0.5, 0), mat_index=MAT_CAP)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_shell = bpy.data.meshes.new("rumah_2f_loteng_high"); bm.to_mesh(m_shell); bm.free()
    shell_obj = bpy.data.objects.new("rumah_2f_loteng_high", m_shell); bpy.context.collection.objects.link(shell_obj)
    for ms in mats_shell: shell_obj.data.materials.append(ms)
    kl.select_only(shell_obj)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(40.0), island_margin=0.005); bpy.ops.object.mode_set(mode="OBJECT")

    # =======================================================================
    # PART 2-3: rum2f_door_front & rum2f_door_balcony (0.00 Closed Seam & ZERO Slit!)
    # =======================================================================
    mat_door = make_wood_trim_mat("R2F_DoorWood", "#7A624B", "#5E4937", "#423326")
    mat_knob = kl.make_matte_material("R2F_BrassKnob", "#B59A5B", roughness=0.45)

    def make_door(name, dh):
        bmd = bmesh.new()
        w_cl = DOOR_W - FRM_T * 2.0
        dt, st = 0.24, 0.38
        iw = w_cl - st * 2.0
        kl.add_box(bmd, (st, dt, dh), (st * 0.5, 0.0, dh * 0.5), mat_index=0)
        kl.add_box(bmd, (st, dt, dh), (w_cl - st * 0.5, 0.0, dh * 0.5), mat_index=0)
        for rz, rh in ((0.30, 0.60), (3.45, 0.44), (dh - 0.28, 0.56)):
            kl.add_box(bmd, (iw, dt * 0.92, rh), (w_cl * 0.5, 0.0, rz), mat_index=0)
        kl.add_box(bmd, (iw, dt * 0.50, 2.63), (w_cl * 0.5, 0.0, 1.915), mat_index=0)
        kl.add_box(bmd, (iw, dt * 0.50, dh - 4.23), (w_cl * 0.5, 0.0, 3.67 + (dh - 4.23) * 0.5), mat_index=0)
        for sy in (-1, 1):
            kl.add_cyl(bmd, 0.12, 0.14, (w_cl - 0.36, sy * (dt * 0.5 + 0.07), 3.65), segs=7, rot_euler=(math.pi * 0.5, 0, 0), mat_index=1)
        bmesh.ops.recalc_face_normals(bmd, faces=bmd.faces)
        md = bpy.data.meshes.new(name); bmd.to_mesh(md); bmd.free()
        od = bpy.data.objects.new(name, md); bpy.context.collection.objects.link(od)
        od.data.materials.append(mat_door); od.data.materials.append(mat_knob)
        return od

    door_1f = make_door("rum2f_door_front", DOOR_H - FRM_T - 0.08)
    door_1f.location = ((-0.80 - DOOR_W * 0.5 + FRM_T) * STUD, (Y0 + WALL_T * 0.5) * STUD, FLOOR_Z * STUD)
    door_1f.rotation_euler = (0.0, 0.0, math.radians(64.0))

    door_2f = make_door("rum2f_door_balcony", DOOR_H - FRM_T - 0.04)
    door_2f.location = ((-5.6 - DOOR_W * 0.5 + FRM_T) * STUD, (BALC_Y1 + WALL_T * 0.5) * STUD, (F2_FLOOR_TOP + 0.04) * STUD)
    door_2f.rotation_euler = (0.0, 0.0, math.radians(58.0))

    # =======================================================================
    # PART 4: rum2f_windows — Balcony Railing, Door Jambs, Windows & Shutters
    # =======================================================================
    bmw = bmesh.new()
    # 2F Balcony Wooden Railing (Front along Y0 + Left side opening at -HX+WALL_T*0.5!)
    rail_z0, rail_z1 = F2_FLOOR_TOP, F2_FLOOR_TOP + 4.40
    # Front balcony railing (between -HX+pil_w .. BALC_X_SPLIT-0.425)
    bx0, bx1 = -HX + pil_w, BALC_X_SPLIT - 0.425
    kl.add_box(bmw, (bx1 - bx0, 0.42, 0.24), ((bx0 + bx1) * 0.5, Y0 + 0.45, rail_z1 - 0.12), mat_index=0)
    kl.add_box(bmw, (bx1 - bx0, 0.38, 0.24), ((bx0 + bx1) * 0.5, Y0 + 0.45, rail_z0 + 0.35), mat_index=0)
    for k in range(6):
        rx = bx0 + 0.70 + k * ((bx1 - bx0 - 1.40) / 5.0)
        kl.add_box(bmw, (0.24, 0.24, rail_z1 - rail_z0 - 0.71), (rx, Y0 + 0.45, (rail_z0 + 0.47 + rail_z1 - 0.24) * 0.5), mat_index=0)
    # Left side open balcony railing (between Y0+pil_w .. BALC_Y1)
    by0, by1 = Y0 + pil_w, BALC_Y1
    kl.add_box(bmw, (0.42, by1 - by0, 0.24), (-HX + 0.55, (by0 + by1) * 0.5, rail_z1 - 0.12), mat_index=0)
    kl.add_box(bmw, (0.38, by1 - by0, 0.24), (-HX + 0.55, (by0 + by1) * 0.5, rail_z0 + 0.35), mat_index=0)
    for k in range(4):
        ry = by0 + 0.65 + k * ((by1 - by0 - 1.30) / 3.0)
        kl.add_box(bmw, (0.24, 0.24, rail_z1 - rail_z0 - 0.71), (-HX + 0.55, ry, (rail_z0 + 0.47 + rail_z1 - 0.24) * 0.5), mat_index=0)

    # Door jambs & transoms (1F Door + 2F Balcony Door)
    for dc, dy, dz0 in ((-0.80, Y0 + WALL_T * 0.5, DECK_Z), (-5.6, BALC_Y1 + WALL_T * 0.5, F2_FLOOR_TOP)):
        t1 = dz0 + DOOR_H + 1.80
        if dz0 == F2_FLOOR_TOP: t1 = 27.6
        kl.add_box(bmw, (FRM_T, WALL_T + 0.18, t1 - dz0), (dc - DOOR_W * 0.5 + FRM_T * 0.5, dy, (dz0 + t1) * 0.5), mat_index=0)
        kl.add_box(bmw, (FRM_T, WALL_T + 0.18, t1 - dz0), (dc + DOOR_W * 0.5 - FRM_T * 0.5, dy, (dz0 + t1) * 0.5), mat_index=0)
        kl.add_box(bmw, (DOOR_W - FRM_T * 2.0, WALL_T + 0.10, FRM_T), (dc, dy, dz0 + DOOR_H - FRM_T * 0.5), mat_index=0)
        kl.add_box(bmw, (DOOR_W - FRM_T * 2.0, WALL_T + 0.10, FRM_T), (dc, dy, t1 - FRM_T * 0.5), mat_index=0)

    def add_framed_window(axis, pos, uc, z0, z1, uw, thick, add_center_mull=True, n_bars=4):
        st_t, rl_t, ft = thick + 0.18, thick + 0.10, 0.20
        vh, zc = z1 - z0, (z0 + z1) * 0.5
        rw = uw - ft * 2.0
        if axis == "X":
            kl.add_box(bmw, (ft, st_t, vh), (uc - uw * 0.5 + ft * 0.5, pos, zc), mat_index=0)
            kl.add_box(bmw, (ft, st_t, vh), (uc + uw * 0.5 - ft * 0.5, pos, zc), mat_index=0)
            if add_center_mull:
                kl.add_box(bmw, (ft, st_t * 0.92, vh - ft * 2.0), (uc, pos, zc), mat_index=0)
            kl.add_box(bmw, (rw, rl_t, ft), (uc, pos, z0 + ft * 0.5), mat_index=0)
            kl.add_box(bmw, (rw, rl_t, ft), (uc, pos, z1 - ft * 0.5), mat_index=0)
            for b in range(n_bars):
                bz = z0 + 0.8 + b * ((vh - 1.6) / max(1, n_bars - 1))
                kl.add_box(bmw, (rw - 0.10, 0.14, 0.09), (uc, pos, bz), mat_index=0)
        else:
            kl.add_box(bmw, (st_t, ft, vh), (pos, uc - uw * 0.5 + ft * 0.5, zc), mat_index=0)
            kl.add_box(bmw, (st_t, ft, vh), (pos, uc + uw * 0.5 - ft * 0.5, zc), mat_index=0)
            kl.add_box(bmw, (rl_t, rw, ft), (pos, uc, z0 + ft * 0.5), mat_index=0)
            kl.add_box(bmw, (rl_t, rw, ft), (pos, uc, z1 - ft * 0.5), mat_index=0)
            # Side attic cracked shutters
            for side in (-1.0, 1.0):
                ang = -side * (-1.0 if pos < 0 else +1.0) * math.radians(24.0)
                lw = (rw - 0.04) * 0.5
                hy = uc + side * (rw * 0.5 - 0.02)
                cy_r = -side * lw * 0.48
                kl.add_box(bmw, (0.14, lw, vh - ft * 2.0),
                           (pos + (-1.0 if pos < 0 else +1.0) * (thick * 0.45) - math.sin(ang) * cy_r,
                            hy + math.cos(ang) * cy_r, zc), rot_euler=(0, 0, ang), mat_index=0)

    # 1F front/back windows (1 center bar on front windows, clean mullions on back!)
    for ux in (-11.8, +10.4): add_framed_window("X", Y0 + WALL_T * 0.5, ux, 5.20, 12.20, 5.20, WALL_T, n_bars=1)
    for ux in (-10.0, +10.0): add_framed_window("X", Y1 - WALL_T * 0.5, ux, 5.20, 12.20, 5.20, WALL_T, n_bars=0)
    # 2F front/back windows (back-left window at -7.4 clear of ST2 stair entry!)
    add_framed_window("X", BALC_Y1 + WALL_T * 0.5, -13.6, 20.4, 27.6, 4.80, WALL_T, n_bars=0)
    add_framed_window("X", Y0 + WALL_T * 0.5, +9.4, 20.6, 27.8, 7.20, WALL_T, n_bars=0)
    for ux in (-7.4, +10.0): add_framed_window("X", Y1 - WALL_T * 0.5, ux, 20.4, 27.6, 4.80 if ux < 0 else 5.20, WALL_T, n_bars=0)
    # Interior wood doorway casings (1F Kitchen + Stair Hall arch + 2F Bedroom door -> framed architectural finish!)
    for dc, dy, dw, dz0, dz1 in (
        (-9.70, +1.50, 4.60, FLOOR_Z, 10.60),
        (+7.00, +1.50, 5.00, FLOOR_Z, 11.20),
        (+6.75, +2.00 + int_t * 0.5, 4.50, F2_FLOOR_TOP, 25.40),
    ):
        kl.add_box(bmw, (0.20, int_t + 0.14, dz1 - dz0), (dc - dw * 0.5 + 0.10, dy, (dz0 + dz1) * 0.5), mat_index=0)
        kl.add_box(bmw, (0.20, int_t + 0.14, dz1 - dz0), (dc + dw * 0.5 - 0.10, dy, (dz0 + dz1) * 0.5), mat_index=0)
        kl.add_box(bmw, (dw - 0.40, int_t + 0.10, 0.22), (dc, dy, dz1 - 0.11), mat_index=0)

    # Simple grounded interior wooden furniture (coffee table, bench, kitchen counter, bed, attic crates!)
    kl.add_box(bmw, (3.6, 2.0, 0.22), (-7.0, -7.8, FLOOR_Z + 1.55), mat_index=0)
    kl.add_box(bmw, (0.24, 1.7, 1.44), (-8.5, -7.8, FLOOR_Z + 0.72), mat_index=0)
    kl.add_box(bmw, (0.24, 1.7, 1.44), (-5.5, -7.8, FLOOR_Z + 0.72), mat_index=0)
    kl.add_box(bmw, (5.2, 1.9, 1.55), (-7.0, -4.6, FLOOR_Z + 0.775), mat_index=0)
    kl.add_box(bmw, (5.2, 0.24, 1.40), (-7.0, -3.77, FLOOR_Z + 2.25), mat_index=0)
    kl.add_box(bmw, (5.8, 2.1, 2.40), (-11.0, +15.3, FLOOR_Z + 1.20), mat_index=0)
    kl.add_box(bmw, (4.6, 6.2, 1.25), (+13.8, -5.0, F2_FLOOR_TOP + 0.625), mat_index=0)
    kl.add_box(bmw, (4.6, 0.32, 2.10), (+13.8, -2.06, F2_FLOOR_TOP + 2.30), mat_index=0)
    kl.add_box(bmw, (2.4, 2.4, 2.20), (+12.0, +8.5, F3_FLOOR_TOP + 1.10), mat_index=0)
    # 3F Loteng front & back windows get solid double wood shutter panels matching ref!
    def add_shuttered_attic_window(pos, uc, z0, z1, uw, thick, sign_y):
        st_t, rl_t, ft = thick + 0.18, thick + 0.10, 0.20
        vh, zc = z1 - z0, (z0 + z1) * 0.5
        rw = uw - ft * 2.0
        kl.add_box(bmw, (ft, st_t, vh), (uc - uw * 0.5 + ft * 0.5, pos, zc), mat_index=0)
        kl.add_box(bmw, (ft, st_t, vh), (uc + uw * 0.5 - ft * 0.5, pos, zc), mat_index=0)
        kl.add_box(bmw, (rw, rl_t, ft), (uc, pos, z0 + ft * 0.5), mat_index=0)
        kl.add_box(bmw, (rw, rl_t, ft), (uc, pos, z1 - ft * 0.5), mat_index=0)
        lw = (rw - 0.08) * 0.5
        for side in (-1.0, 1.0):
            kl.add_box(bmw, (lw, 0.16, vh - ft * 2.0 - 0.04), (uc + side * (lw * 0.5 + 0.02), pos + sign_y * (thick * 0.28), zc), mat_index=0)

    for ux in (-8.5, +8.5):
        add_shuttered_attic_window(ATTIC_Y0 + a_wt * 0.5, ux, 36.8, 40.3, 4.00, a_wt, -1.0)
        add_shuttered_attic_window(ATTIC_Y1 - a_wt * 0.5, ux, 36.8, 40.3, 4.00, a_wt, +1.0)
    for sx in (-ATTIC_HX + a_wt * 0.5, +ATTIC_HX - a_wt * 0.5):
        add_framed_window("Y", sx, ATTIC_MID_Y, 36.8, 40.3, 3.60, a_wt)

    bmesh.ops.recalc_face_normals(bmw, faces=bmw.faces)
    mw = bpy.data.meshes.new("rum2f_windows"); bmw.to_mesh(mw); bmw.free()
    win_obj = bpy.data.objects.new("rum2f_windows", mw); bpy.context.collection.objects.link(win_obj)
    win_obj.data.materials.append(mat_door)

    # =======================================================================
    # PART 5: rum2f_glass — Clear Glass Panes Inside All 1F/2F/3F Cutout Windows
    # =======================================================================
    glass_mat = bpy.data.materials.new("R2F_WindowGlass"); glass_mat.use_nodes = True
    gb = glass_mat.node_tree.nodes.get("Principled BSDF")
    gb.inputs["Base Color"].default_value = kl.hex_to_linear("#CFD8D6")
    gb.inputs["Roughness"].default_value = 0.06; gb.inputs["Metallic"].default_value = 0.0; gb.inputs["Alpha"].default_value = 0.09
    if "Transmission Weight" in gb.inputs: gb.inputs["Transmission Weight"].default_value = 0.0
    if hasattr(glass_mat, "surface_render_method"): glass_mat.surface_render_method = "BLENDED"
    glass_mat.use_backface_culling = False

    bmg = bmesh.new()
    for ux in (-11.8, +10.4): kl.add_box(bmg, (4.68, 0.04, 6.40), (ux, Y0 + WALL_T * 0.5, 8.70), mat_index=0)
    for ux in (-10.0, +10.0): kl.add_box(bmg, (4.68, 0.04, 6.40), (ux, Y1 - WALL_T * 0.5, 8.70), mat_index=0)
    kl.add_box(bmg, (4.28, 0.04, 6.60), (-13.6, BALC_Y1 + WALL_T * 0.5, 24.0), mat_index=0)
    kl.add_box(bmg, (6.68, 0.04, 6.60), (+9.4, Y0 + WALL_T * 0.5, 24.2), mat_index=0)
    for ux in (-7.4, +10.0): kl.add_box(bmg, (4.28 if ux < 0 else 4.68, 0.04, 6.60), (ux, Y1 - WALL_T * 0.5, 24.0), mat_index=0)
    for sx in (-ATTIC_HX + a_wt * 0.5, +ATTIC_HX - a_wt * 0.5):
        kl.add_box(bmg, (0.04, 3.08, 2.98), (sx, ATTIC_MID_Y, 38.55), mat_index=0)
    glass_obj = kl.finalize_mesh("rum2f_glass", bmg, [glass_mat], island_margin=0.02)

    # -----------------------------------------------------------------------
    # Validation, ZERO Z-Fighting Audit & Multi-Floor R15 Check
    # -----------------------------------------------------------------------
    parts_bake = [door_1f, door_2f, win_obj]
    all_objs = [shell_obj] + parts_bake + [glass_obj]

    bpy.ops.object.select_all(action="DESELECT")
    for po in parts_bake: po.select_set(True)
    bpy.context.view_layer.objects.active = win_obj
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(46.0), island_margin=0.008); bpy.ops.object.mode_set(mode="OBJECT")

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

    def run_zfight_audit(tag):
        bpy.context.view_layer.update()
        faces = []
        for o in all_objs:
            bc_z = bmesh.new(); bc_z.from_mesh(o.data); bc_z.transform(o.matrix_world); bc_z.normal_update()
            for f in bc_z.faces:
                pts = [v.co.copy() for v in f.verts]; n = f.normal.normalized(); c = f.calc_center_median()
                faces.append((o.name, pts, n, c, c.dot(n),
                              Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
                              Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))))
            bc_z.free()
        same_hits = 0
        for i in range(len(faces)):
            o1, pts1, n1, c1, d1, bmin1, bmax1 = faces[i]
            ref = Vector((1, 0, 0)) if abs(n1.x) < 0.8 else Vector((0, 1, 0))
            u = n1.cross(ref).normalized(); v = n1.cross(u).normalized()
            p2_1 = [((p - c1).dot(u), (p - c1).dot(v)) for p in pts1]
            if sum(p2_1[k][0] * p2_1[(k + 1) % len(p2_1)][1] - p2_1[(k + 1) % len(p2_1)][0] * p2_1[k][1] for k in range(len(p2_1))) < 0:
                p2_1 = list(reversed(p2_1))
            for j in range(i + 1, len(faces)):
                o2, pts2, n2, c2, d2, bmin2, bmax2 = faces[j]
                if n1.dot(n2) < 0.995 or abs((c2 - c1).dot(n1)) > 0.005 or abs((c1 - c2).dot(n2)) > 0.005: continue
                if (bmax1.x + 1e-4 < bmin2.x or bmax2.x + 1e-4 < bmin1.x or
                    bmax1.y + 1e-4 < bmin2.y or bmax2.y + 1e-4 < bmin1.y or
                    bmax1.z + 1e-4 < bmin2.z or bmax2.z + 1e-4 < bmin1.z):
                    continue
                p2_2 = [((p - c1).dot(u), (p - c1).dot(v)) for p in pts2]
                if sum(p2_2[k][0] * p2_2[(k + 1) % len(p2_2)][1] - p2_2[(k + 1) % len(p2_2)][0] * p2_2[k][1] for k in range(len(p2_2))) < 0:
                    p2_2 = list(reversed(p2_2))
                area = _poly_area_2d(_poly_clip_2d(p2_1, p2_2))
                if area > 1e-4:
                    same_hits += 1
                    print(f"Z-FIGHT [{tag}]: {o1} vs {o2} area={area:.5f}m2 c1={tuple(round(x/STUD,2) for x in c1)} c2={tuple(round(x/STUD,2) for x in c2)}")
        print(f"Z-FIGHT AUDIT [{tag}]: real_same_facing_polygon_overlaps = {same_hits}")
        assert same_hits == 0, f"[{tag}] Found {same_hits} same-facing coplanar overlaps!"

    run_zfight_audit("OPEN_DOORS")
    _saved = (tuple(door_1f.rotation_euler), tuple(door_2f.rotation_euler))
    door_1f.rotation_euler = (0.0, 0.0, 0.0); door_2f.rotation_euler = (0.0, 0.0, 0.0)
    run_zfight_audit("CLOSED_DOORS")
    door_1f.rotation_euler, door_2f.rotation_euler = _saved

    total_tris = 0
    for o in all_objs:
        bc = bmesh.new(); bc.from_mesh(o.data)
        t = sum(len(f.verts) - 2 for f in bc.faces)
        nm = len([e for e in bc.edges if not e.is_manifold])
        isl, inv = kl._count_inverted_islands(bc); bc.free()
        assert nm == 0 and inv == 0, f"[{o.name}] nm={nm} inv={inv}"
        total_tris += t
        print(f"VALIDATION PART {o.name:20s}: tris={t:4d}, islands={isl:3d}, inv={inv}, nm={nm}")

    meta_main = kl.validate_piece(shell_obj, max_tris=4500, require_closed=True)
    assert total_tris <= 4500, f"Combined tris {total_tris} > 4500!"
    print(f"TOTAL COMBINED TRIS: {total_tris} / 4500 budget ({len(all_objs)} separate parts)")
    print(
        f"R15 ENTERABILITY: 1F/2F_Doors={DOOR_W-FRM_T*2:.2f}W x {DOOR_H-FRM_T-0.08:.2f}H | "
        f"Stairs=5.0W (10/11 steps) | ClearHeights: 1F={F2_FLOOR_BOT-FLOOR_Z:.1f}, 2F={F3_FLOOR_BOT-F2_FLOOR_TOP:.1f}, Loteng={F3_RIDGE_Z-F3_FLOOR_TOP:.1f}"
    )

    kl.ensure_dir(TEX_DIR)
    tex_shell = bake_objects_to_pbr([shell_obj], "rum2f_shell", tex_size=1024)
    door_1f.rotation_euler = (0.0, 0.0, 0.0); door_2f.rotation_euler = (0.0, 0.0, 0.0)
    tex_parts = bake_objects_to_pbr(parts_bake, "rum2f_parts", tex_size=1024)
    door_1f.rotation_euler, door_2f.rotation_euler = _saved

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"; sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "rumah_2f_loteng_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs: o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False)

    kl.write_meta(
        {
            "asset": "rumah_2f_loteng",
            "version": 1,
            "reference": "docs/concept/ref_3d_rumah_2f_loteng.jpg",
            "totalTriangles": total_tris,
            "budgetMaxTris": 4500,
            "dimensionsStuds": meta_main["dimensionsStuds"],
            "separateParts": [o.name for o in all_objs],
            "glb": glb_path,
            "shellTextures": tex_shell,
            "partsTextures": tex_parts,
        },
        os.path.join(MESH_DIR, "rumah_2f_loteng_high.meta.json"),
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_rumah_2f_loteng()
