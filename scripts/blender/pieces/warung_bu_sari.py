"""Desa Wening — 21. Warung Bu Sari (B04_WarungBuSari: 2-Story L-Shaped Brick & Wood Village Shop-House).

Spec: docs/map-grid.json & docs/map-grid-plan.md
- B04_WarungBuSari: 2-Story Village Warung ("Toko Kaca + Rumah"), style "warung_brick",
  shape "L", enterable, ~48.4W x 42.4D x 35.6H studs (fits [50, 44] grid slot).
- Ground Floor (1F):
  - Mossy concrete plinth w/ front customer steps & L-courtyard side terrace steps.
  - Main front warung bay (X = -22..+4, Y = -16..+18) w/ rusted corrugated zinc awning on teak
    posts, wide open serving counter, crystal-clear glass etalase cabinet holding 6 snack jars
    (toples) + 6 bottles, customer wooden bench, and enterable shop doorway (warung_door_front).
  - Interior L-wing connection (open archway through X = +4) into Family Room & Rear Storage
    (X = +4..+22, Y = -2..+18), side residential doorway (warung_door_side), and wall shelving.
  - Walkable L-shaped 1F->2F interior wooden staircase (20 steps, <= 0.64 stud rise, 4.4W).
- Second Floor (2F):
  - Residential upper story over main block (X = -22..+4, Y = -16..+18) w/ recessed covered
    front wooden balcony + teak balustrade, balcony access door (warung_door_balcony),
    shuttered/framed windows, and 2-story L-shaped hip/Limasan aged terracotta clay tile roofs.

Budget: <= 4,500 tris combined (Hero Landmark tier, docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)

Editable Separated MeshParts (in build/meshes/warung_bu_sari_high.glb):
1. warung_bu_sari_high  — Plinth, stairs, cut-out 1F/2F walls (exposed old brick + peeling
                          plaster + moss), 2F slab w/ stairwell cutout, balcony, interior
                          staircase, timber posts/beams, tin awning & terracotta clay roofs.
2. warung_door_front    — 1F shop front door leaf (hinge pivot; 0.00 closed seam!).
3. warung_door_side     — 1F L-wing terrace side door leaf (hinge pivot; 0.00 closed seam!).
4. warung_door_balcony  — 2F balcony access door leaf (hinge pivot; 0.00 closed seam!).
5. warung_windows       — Door/window frames, 2F balcony balustrade & stairwell guardrails.
6. warung_props         — Glass etalase frame, warung counter shelves, bench, 6 toples + 6 bottles.
7. warung_glass         — Crystal-clear glass panes (etalase cabinet + 1F/2F windows).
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
# Architectural Dimensions (Roblox studs; +Z up, front faces -Y)
# ---------------------------------------------------------------------------
FLOOR_Z = 2.00

# Main 2-story block: X in [-22.0, +4.0] (26W), Y in [-16.0, +18.0] (34D)
MX0, MX1 = -22.0, +4.0
MY0, MY1 = -16.0, +18.0

# 1F Right L-Wing (Family / Gudang): X in [+4.0, +22.0] (18W), Y in [-2.0, +18.0] (20D)
WX1 = +22.0
WY0 = -2.0
WALL_T = 0.80

# Front Shop Awning (Rusted Seng) covering X in [-22.6, +4.4], Y in [-15.8, -22.2]
AWN_X0, AWN_X1 = -22.6, +4.4
AWN_Y_TOP, AWN_Z_TOP = -15.6, 13.10
AWN_Y_BOT, AWN_Z_BOT = -22.2, 10.30

# Story Levels (1F: 2.0 -> 14.0 [12.0H]; 2F: 14.8 -> 27.10 [12.3H])
F2_FLOOR_BOT = 14.00
F2_FLOOR_TOP = 14.80
F2_WALL_TOP = 27.10

# 1F L-Wing Roof (X = +4.0 .. +24.2, Y = -4.2 .. +20.2)
W_EAVE_Z = 13.50
W_RIDGE_Z = 19.90

# 2F Balcony Bay (Front Left X = -22.0 .. -5.0, Y = -16.0 .. -10.2)
BALC_X1 = -5.0
BALC_Y1 = -10.2

# 2F Hip Roof (X = -24.4 .. +6.4, Y = -18.4 .. +20.4)
R2_X0, R2_X1 = MX0 - 2.4, MX1 + 2.4
R2_Y0, R2_Y1 = MY0 - 2.4, MY1 + 2.4
R2_EAVE_Z = 25.30
R2_KNEE_Z = 30.90
R2_RIDGE_Z = 35.70

# Standard R15 Openings
DOOR_W = 4.60
DOOR_H = 8.40
FRM_T = 0.28

# Stairwell Cutout Bounds (L-shaped, back-left corner, clear 4.4W)
# Flight 1A: +X along Y=+12.8..+17.2, X=-21.0..-14.2 (10 steps, Z=2.0 -> 8.4)
# Landing  : X=-14.2..-9.8, Y=+12.8..+17.2 (Z=8.4)
# Flight 1B: -Y along X=-14.2..-9.8, Y=+5.8..+12.8 (10 steps, Z=8.4 -> 14.8)
ST_A = (-21.1, -14.2, +12.7, +17.3)
ST_B = (-14.2, -9.7, +5.7, +17.3)


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.48, ao_strength=0.40):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = True
    ao.inputs["Distance"].default_value = ao_dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(
        ramp.color_ramp,
        [(0.0, (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength, 1.0)), (0.85, (1.0, 1.0, 1.0, 1.0))],
    )
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(color_socket, mix.inputs[6])
    nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    return mix.outputs[2]


# ---------------------------------------------------------------------------
# Closed-Solid Cutout / Staircase / Roof Helpers (Zero Z-Fight!)
# ---------------------------------------------------------------------------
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
    xs = sorted({x0, x1} | {h[0] for h in holes} | {h[1] for h in holes})
    ys = sorted({y0, y1} | {h[2] for h in holes} | {h[3] for h in holes})
    hz, cz = z1 - z0, (z0 + z1) * 0.5
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i + 1]
        if xb - xa < 0.02:
            continue
        xc, xw = (xa + xb) * 0.5, xb - xa
        run_y0 = None
        for j in range(len(ys) - 1):
            ya, yb = ys[j], ys[j + 1]
            if yb - ya < 0.02:
                continue
            inside = any(h[0] <= xa + 1e-4 and h[1] >= xb - 1e-4 and h[2] <= ya + 1e-4 and h[3] >= yb - 1e-4 for h in holes)
            if not inside:
                if run_y0 is None:
                    run_y0 = ya
            else:
                if run_y0 is not None:
                    kl.add_box(bm, (xw, ya - run_y0, hz), (xc, (run_y0 + ya) * 0.5, cz), mat_index=mat_index)
                    run_y0 = None
        if run_y0 is not None:
            kl.add_box(bm, (xw, ys[-1] - run_y0, hz), (xc, (run_y0 + ys[-1]) * 0.5, cz), mat_index=mat_index)


def add_unified_stair_flight(bm, x0, x1, y0, y1, z0, z1, n_steps, dir_axis, mat_index):
    run_len = (y1 - y0) if dir_axis in ("+Y", "-Y") else (x1 - x0)
    du = run_len / n_steps
    dz = (z1 - z0) / n_steps
    prof = [(0.0, 0.0)]
    for k in range(n_steps):
        prof.append((k * du, (k + 1) * dz))
        prof.append(((k + 1) * du, (k + 1) * dz))
    soffit = min(0.95, dz * 1.45)
    prof.append((run_len, (z1 - z0) - soffit))
    prof.append((du * 0.85, 0.0))

    def _to_world(u_val, z_rel, side_val):
        z_w = (z0 + z_rel) * STUD
        if dir_axis == "+Y":
            return Vector((side_val * STUD, (y0 + u_val) * STUD, z_w))
        if dir_axis == "-Y":
            return Vector((side_val * STUD, (y1 - u_val) * STUD, z_w))
        if dir_axis == "+X":
            return Vector(((x0 + u_val) * STUD, side_val * STUD, z_w))
        return Vector(((x1 - u_val) * STUD, side_val * STUD, z_w))

    s_a = x0 if dir_axis in ("+Y", "-Y") else y0
    s_b = x1 if dir_axis in ("+Y", "-Y") else y1
    va = [bm.verts.new(_to_world(u, zr, s_a)) for (u, zr) in prof]
    vb = [bm.verts.new(_to_world(u, zr, s_b)) for (u, zr) in prof]
    faces = [bm.faces.new(va), bm.faces.new(list(reversed(vb)))]
    nn = len(prof)
    for idx in range(nn):
        nxt = (idx + 1) % nn
        faces.append(bm.faces.new([va[idx], vb[idx], vb[nxt], va[nxt]]))
    for f in faces:
        f.material_index = mat_index


def add_hip_ring_rect(bm, x0_o, x1_o, y0_o, y1_o, z_o, x0_i, x1_i, y0_i, y1_i, z_i, thick_z, mat_index=0):
    def qv(x0, x1, y0, y1, z):
        return [
            bm.verts.new((x0 * STUD, y0 * STUD, z * STUD)),
            bm.verts.new((x1 * STUD, y0 * STUD, z * STUD)),
            bm.verts.new((x1 * STUD, y1 * STUD, z * STUD)),
            bm.verts.new((x0 * STUD, y1 * STUD, z * STUD)),
        ]
    ol, ou = qv(x0_o, x1_o, y0_o, y1_o, z_o), qv(x0_o, x1_o, y0_o, y1_o, z_o + thick_z)
    il, iu = qv(x0_i, x1_i, y0_i, y1_i, z_i), qv(x0_i, x1_i, y0_i, y1_i, z_i + thick_z)
    faces = []
    for i in range(4):
        j = (i + 1) % 4
        faces.append(bm.faces.new([ou[i], ou[j], iu[j], iu[i]]))
        faces.append(bm.faces.new([il[i], il[j], ol[j], ol[i]]))
        faces.append(bm.faces.new([ol[i], ol[j], ou[j], ou[i]]))
        faces.append(bm.faces.new([iu[i], iu[j], il[j], il[i]]))
    for f in faces:
        f.material_index = mat_index


def add_pitched_gable_roof(bm, x0, x1, y_eave, y_ridge, z_eave, z_ridge, thick_z, mat_index=0):
    """Closed hip/gable wing roof connecting cleanly at x0 into 2F wall and hipped/eaved at x1."""
    v = [
        bm.verts.new((x0 * STUD, y_eave * STUD, z_eave * STUD)),
        bm.verts.new((x1 * STUD, y_eave * STUD, z_eave * STUD)),
        bm.verts.new((x1 * STUD, (2.0 * y_ridge - y_eave) * STUD, z_eave * STUD)),
        bm.verts.new((x0 * STUD, (2.0 * y_ridge - y_eave) * STUD, z_eave * STUD)),
        bm.verts.new((x0 * STUD, y_ridge * STUD, z_ridge * STUD)),
        bm.verts.new((x1 * STUD, y_ridge * STUD, z_ridge * STUD)),
    ]
    vu = [
        bm.verts.new((x0 * STUD, y_eave * STUD, (z_eave + thick_z) * STUD)),
        bm.verts.new((x1 * STUD, y_eave * STUD, (z_eave + thick_z) * STUD)),
        bm.verts.new((x1 * STUD, (2.0 * y_ridge - y_eave) * STUD, (z_eave + thick_z) * STUD)),
        bm.verts.new((x0 * STUD, (2.0 * y_ridge - y_eave) * STUD, (z_eave + thick_z) * STUD)),
        bm.verts.new((x0 * STUD, y_ridge * STUD, (z_ridge + thick_z) * STUD)),
        bm.verts.new((x1 * STUD, y_ridge * STUD, (z_ridge + thick_z) * STUD)),
    ]
    faces = [
        bm.faces.new([vu[0], vu[1], vu[5], vu[4]]),
        bm.faces.new([v[4], v[5], v[1], v[0]]),
        bm.faces.new([vu[2], vu[3], vu[4], vu[5]]),
        bm.faces.new([v[4], v[3], v[2], v[5]]),
        bm.faces.new([v[0], v[1], vu[1], vu[0]]),
        bm.faces.new([v[2], v[3], vu[3], vu[2]]),
        bm.faces.new([v[1], v[5], vu[5], vu[1]]),
        bm.faces.new([v[5], v[2], vu[2], vu[5]]),
        bm.faces.new([v[3], v[4], vu[4], vu[3]]),
        bm.faces.new([v[4], v[0], vu[0], vu[4]]),
    ]
    for f in faces:
        f.material_index = mat_index


def add_gable_wall_fill(bm, x_center, thick, y_a, y_ridge, y_b, z_base, z_ridge, mat_index):
    xa = (x_center - thick * 0.5) * STUD
    xb = (x_center + thick * 0.5) * STUD
    ya, yr, yb = y_a * STUD, y_ridge * STUD, y_b * STUD
    zb, zr = z_base * STUD, z_ridge * STUD
    v = [
        bm.verts.new((xa, ya, zb)), bm.verts.new((xa, yb, zb)), bm.verts.new((xa, yr, zr)),
        bm.verts.new((xb, ya, zb)), bm.verts.new((xb, yb, zb)), bm.verts.new((xb, yr, zr)),
    ]
    faces = [
        bm.faces.new([v[0], v[1], v[2]]),
        bm.faces.new([v[5], v[4], v[3]]),
        bm.faces.new([v[0], v[3], v[4], v[1]]),
        bm.faces.new([v[1], v[4], v[5], v[2]]),
        bm.faces.new([v[2], v[5], v[3], v[0]]),
    ]
    for f in faces:
        f.material_index = mat_index


def add_corrugated_awning(bm, x_min, x_max, y_top, z_top, y_bot, z_bot, waves=18, amp=0.09, thick=0.07, mat_index=0):
    stations = waves * 2 + 1
    dx = (x_max - x_min) / (stations - 1)
    dy, dz = y_bot - y_top, z_bot - z_top
    ln = math.hypot(dy, dz)
    ny, nz = -dz / ln, dy / ln
    if nz < 0:
        ny, nz = -ny, -nz

    tu, tl, bu, bl = [], [], [], []
    for i in range(stations):
        x = x_min + i * dx
        off = amp if (i % 2 == 0) else -amp
        tu.append(bm.verts.new((x * STUD, (y_top + ny * (off + thick * 0.5)) * STUD, (z_top + nz * (off + thick * 0.5)) * STUD)))
        tl.append(bm.verts.new((x * STUD, (y_top + ny * (off - thick * 0.5)) * STUD, (z_top + nz * (off - thick * 0.5)) * STUD)))
        bu.append(bm.verts.new((x * STUD, (y_bot + ny * (off + thick * 0.5)) * STUD, (z_bot + nz * (off + thick * 0.5)) * STUD)))
        bl.append(bm.verts.new((x * STUD, (y_bot + ny * (off - thick * 0.5)) * STUD, (z_bot + nz * (off - thick * 0.5)) * STUD)))

    faces = []
    for i in range(stations - 1):
        faces.append(bm.faces.new([tu[i], tu[i + 1], bu[i + 1], bu[i]]))
        faces.append(bm.faces.new([bl[i], bl[i + 1], tl[i + 1], tl[i]]))
        faces.append(bm.faces.new([bu[i], bu[i + 1], bl[i + 1], bl[i]]))
        faces.append(bm.faces.new([tl[i], tl[i + 1], tu[i + 1], tu[i]]))
    # End caps on left & right sheet ends:
    faces.append(bm.faces.new([tl[0], bl[0], bu[0], tu[0]]))
    faces.append(bm.faces.new([tu[-1], bu[-1], bl[-1], tl[-1]]))
    for f in faces:
        f.material_index = mat_index


def add_cylinder_prop(bm, center, r_bot, r_top, height, sides=8, mat_index=0):
    cx, cy, zb = (v * STUD for v in center)
    zt = zb + height * STUD
    vb = [bm.verts.new((cx + r_bot * STUD * math.cos(2 * math.pi * i / sides), cy + r_bot * STUD * math.sin(2 * math.pi * i / sides), zb)) for i in range(sides)]
    vt = [bm.verts.new((cx + r_top * STUD * math.cos(2 * math.pi * i / sides), cy + r_top * STUD * math.sin(2 * math.pi * i / sides), zt)) for i in range(sides)]
    faces = [bm.faces.new(vb[::-1]), bm.faces.new(vt)]
    for i in range(sides):
        j = (i + 1) % sides
        faces.append(bm.faces.new([vb[i], vb[j], vt[j], vt[i]]))
    for f in faces:
        f.material_index = mat_index


# ---------------------------------------------------------------------------
# Procedural Reference-Matched PBR Materials
# ---------------------------------------------------------------------------
def make_warung_brick_plaster_mat(name: str):
    """Warung Bu Sari 1F+2F wall: lower exposed old terracotta brick + peeling cream plaster + damp moss."""
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_u = nt.nodes.new("ShaderNodeMath"); add_u.operation = "ADD"; nt.links.new(sep.outputs["X"], add_u.inputs[0]); nt.links.new(sep.outputs["Y"], add_u.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(add_u.outputs["Value"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    # Plaster base (#8D8679 - #A69D8D weathered cream-grey stucco)
    n_pl = nt.nodes.new("ShaderNodeTexNoise"); n_pl.inputs["Scale"].default_value = 1.4; n_pl.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_pl.inputs["Vector"])
    r_pl = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(r_pl.color_ramp, [(0.22, kl.hex_to_linear("#7C766B")), (0.55, kl.hex_to_linear("#958E80")), (0.85, kl.hex_to_linear("#ADA595"))])
    nt.links.new(n_pl.outputs["Fac"], r_pl.inputs["Fac"])

    # Exposed old brick (#6B4435, #7A4E3D)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.inputs["Scale"].default_value = 1.9; br.inputs["Mortar Size"].default_value = 0.055
    br.inputs["Brick Width"].default_value = 0.62; br.inputs["Row Height"].default_value = 0.28
    br.inputs["Color1"].default_value = kl.hex_to_linear("#7A4E3D"); br.inputs["Color2"].default_value = kl.hex_to_linear("#59382C")
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#9A9080"); nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    # Wainscot brick dado below Z = FLOOR_Z + 4.4 + organic peel patches higher up
    z_br = nt.nodes.new("ShaderNodeMapRange"); z_br.clamp = True
    z_br.inputs["From Min"].default_value = (FLOOR_Z + 3.8) * STUD; z_br.inputs["From Max"].default_value = (FLOOR_Z + 5.2) * STUD
    z_br.inputs["To Min"].default_value = 1.0; z_br.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], z_br.inputs["Value"])
    n_edge = nt.nodes.new("ShaderNodeTexNoise"); n_edge.inputs["Scale"].default_value = 2.6; n_edge.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_edge.inputs["Vector"])
    n_sc = nt.nodes.new("ShaderNodeMath"); n_sc.operation = "MULTIPLY_ADD"
    n_sc.inputs[1].default_value = 0.55; n_sc.inputs[2].default_value = -0.22
    nt.links.new(n_edge.outputs["Fac"], n_sc.inputs[0])
    m_dado = nt.nodes.new("ShaderNodeMath"); m_dado.operation = "ADD"; m_dado.use_clamp = True
    nt.links.new(z_br.outputs["Result"], m_dado.inputs[0]); nt.links.new(n_sc.outputs["Value"], m_dado.inputs[1])
    rm_dado = nt.nodes.new("ShaderNodeMapRange"); rm_dado.clamp = True
    rm_dado.inputs["From Min"].default_value = 0.35; rm_dado.inputs["From Max"].default_value = 0.58
    nt.links.new(m_dado.outputs["Value"], rm_dado.inputs["Value"])

    mx1 = nt.nodes.new("ShaderNodeMix"); mx1.data_type = "RGBA"
    nt.links.new(rm_dado.outputs["Result"], mx1.inputs["Factor"]); nt.links.new(r_pl.outputs["Color"], mx1.inputs[6]); nt.links.new(br.outputs["Color"], mx1.inputs[7])

    # Damp green moss along bottom 4 studs
    z_mr = nt.nodes.new("ShaderNodeMapRange"); z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = FLOOR_Z * STUD; z_mr.inputs["From Max"].default_value = (FLOOR_Z + 4.0) * STUD
    z_mr.inputs["To Min"].default_value = 0.95; z_mr.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; nt.links.new(z_mr.outputs["Result"], mm.inputs[0]); nt.links.new(n_pl.outputs["Fac"], mm.inputs[1])
    rm_k = nt.nodes.new("ShaderNodeValToRGB"); set_ramp_stops(rm_k.color_ramp, [(0.20, (0, 0, 0, 1)), (0.50, (0.85, 0.85, 0.85, 1))])
    nt.links.new(mm.outputs["Value"], rm_k.inputs["Fac"])
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = "RGBA"
    nt.links.new(rm_k.outputs["Color"], mx2.inputs["Factor"]); nt.links.new(mx1.outputs[2], mx2.inputs[6])
    mx2.inputs[7].default_value = kl.hex_to_linear("#56604E")

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.38; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(n_pl.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, mx2.outputs[2], 0.48, 0.40), bsdf.inputs["Base Color"])
    return mat


def make_rusted_tin_mat(name: str):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 0.35, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.8; n1.inputs["Detail"].default_value = 7.0
    nt.links.new(mp.outputs["Vector"], n1.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.26, kl.hex_to_linear("#6D5443")), (0.50, kl.hex_to_linear("#878B8D")), (0.80, kl.hex_to_linear("#767A7C"))])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])
    rr = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rr.color_ramp, [(0.25, (0.88, 0.88, 0.88, 1)), (0.65, (0.65, 0.65, 0.65, 1))])
    nt.links.new(n1.outputs["Fac"], rr.inputs["Fac"])
    bsdf.inputs["Metallic"].default_value = 0.32
    nt.links.new(rr.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.35, 0.38), bsdf.inputs["Base Color"])
    return mat


def make_terracotta_mat(name: str, is_cap=False):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs["X"], comb.inputs["X"]); nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.inputs["Scale"].default_value = 1.4 if is_cap else 2.2; br.inputs["Mortar Size"].default_value = 0.035
    br.inputs["Brick Width"].default_value = 0.36; br.inputs["Row Height"].default_value = 0.42
    br.inputs["Color1"].default_value = kl.hex_to_linear("#8F5945" if is_cap else "#7E4C3A")
    br.inputs["Color2"].default_value = kl.hex_to_linear("#683D2F")
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#4B2D22"); nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.55; bump.inputs["Distance"].default_value = 0.025
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.89
    nt.links.new(_wire_ao_tint(nt, br.outputs["Color"], 0.44, 0.40), bsdf.inputs["Base Color"])
    return mat


def make_concrete_mat(name: str):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.6; n1.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.24, kl.hex_to_linear("#696C67")), (0.56, kl.hex_to_linear("#7B7E79")), (0.86, kl.hex_to_linear("#8C8E89"))])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.45, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_wood_mat(name: str, hi="#6B5642", mid="#4E3D2E", lo="#3E3024"):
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
    bsdf.inputs["Roughness"].default_value = 0.89
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.36, 0.40), bsdf.inputs["Base Color"])
    return mat


def make_clear_glass_mat(name: str):
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#C4D4D6")
    bsdf.inputs["Roughness"].default_value = 0.08
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Alpha"].default_value = 0.24
    mat.blend_method = "BLEND"
    return mat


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

    img_col, img_rgh, img_nrm = new_img(f"{tex_prefix}_C", "sRGB"), new_img(f"{tex_prefix}_R", "Non-Color"), new_img(f"{tex_prefix}_N", "Non-Color")
    hidden = []
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in objs and not o.hide_render:
            o.hide_render = True
            hidden.append(o)

    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 16
    sc.cycles.use_denoising = True
    try:
        sc.cycles.device = "GPU"
    except Exception:
        sc.cycles.device = "CPU"
    sc.render.bake.use_pass_direct = False
    sc.render.bake.use_pass_indirect = False
    sc.render.bake.use_pass_color = True
    sc.render.bake.margin = 6

    for o in objs:
        for mat in o.data.materials:
            if mat and mat.use_nodes:
                nt = mat.node_tree
                if not any(n.type == "TEX_IMAGE" for n in nt.nodes):
                    n = nt.nodes.new("ShaderNodeTexImage")
                    n.name = "BakeTarget"
                for n in nt.nodes:
                    if n.name == "BakeTarget":
                        n.image = img_col
                        nt.nodes.active = n

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

    def _run_bake(btype, im, path):
        for o in objs:
            for mat in o.data.materials:
                if mat and mat.use_nodes:
                    for n in mat.node_tree.nodes:
                        if n.name == "BakeTarget":
                            n.image = im
                            mat.node_tree.nodes.active = n
        bpy.ops.object.bake(type=btype)
        im.filepath_raw = path
        im.file_format = "PNG"
        im.save()

    _run_bake("DIFFUSE", img_col, col_path)
    _run_bake("ROUGHNESS", img_rgh, rgh_path)
    _run_bake("NORMAL", img_nrm, nrm_path)
    for o in hidden:
        o.hide_render = False

    bmat = bpy.data.materials.new(f"{tex_prefix}_BakedPBR")
    bmat.use_nodes = True
    nt = bmat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def add_t(pth, cs):
        im = bpy.data.images.load(pth, check_existing=True)
        im.colorspace_settings.name = cs
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = im
        return tx

    tc, tr, tn = add_t(col_path, "sRGB"), add_t(rgh_path, "Non-Color"), add_t(nrm_path, "Non-Color")
    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(tn.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(bmat)
    return {"color": col_path, "roughness": rgh_path, "normal": nrm_path}


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_warung_bu_sari():
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("WBS_") or mat.name.startswith("wbs_"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    # Material palette indices for main shell & trim
    M_CONC, M_WALL, M_WOOD, M_FLOOR, M_ROOF, M_CAP, M_TIN, M_JAR, M_BOT = range(9)
    mats = [
        make_concrete_mat("WBS_Concrete"),
        make_warung_brick_plaster_mat("WBS_BrickPlaster"),
        make_wood_mat("WBS_Wood", "#6B5642", "#4E3D2E", "#3B2D21"),
        make_wood_mat("WBS_FloorWood", "#7A6550", "#5F4D3C", "#463729"),
        make_terracotta_mat("WBS_RoofTile", is_cap=False),
        make_terracotta_mat("WBS_RoofCap", is_cap=True),
        make_rusted_tin_mat("WBS_RustedTin"),
        kl.make_matte_material("WBS_JarCream", "#DED5C5", roughness=0.86),
        kl.make_matte_material("WBS_BotSage", "#6E8572", roughness=0.45),
    ]

    bm = bmesh.new()

    # =======================================================================
    # 1. MOSSY CONCRETE L-PLINTH & ACCESS STEPS (Z = 0 .. 2.0)
    # =======================================================================
    # Main block plinth + front veranda customer apron (Y = -21.8 .. +18.2)
    kl.add_box(bm, (MX1 - MX0 + 1.2, 40.2, FLOOR_Z), ((MX0 + MX1) * 0.5, -1.7, FLOOR_Z * 0.5), mat_index=M_CONC)
    # Front customer steps (Y = -21.8 .. -23.2)
    kl.add_box(bm, (16.0, 1.4, 1.0), (-9.0, -22.5, 0.50), mat_index=M_CONC)
    # Right L-wing plinth + side terrace pad (X = +4.6 .. +22.4, Y = -6.8 .. +18.2)
    kl.add_box(bm, (17.8, 25.0, FLOOR_Z), (+13.5, +5.7, FLOOR_Z * 0.5), mat_index=M_CONC)
    # Side residential steps (X = +5.6 .. +12.6, Y = -6.8 .. -8.2)
    kl.add_box(bm, (7.0, 1.4, 1.0), (+9.1, -7.5, 0.50), mat_index=M_CONC)

    # =======================================================================
    # 2. FLOOR 1 WALLS WITH TRUE DOOR, ETALASE & WINDOW CUTOUTS
    # =======================================================================
    # Open serving counter window: X = -19.2 .. -5.8, Z = 5.4 .. 10.6
    # Shop entrance doorway: X = -3.4 .. +1.2, Z = 2.0 .. 10.4
    CNT_X0, CNT_X1 = -19.2, -5.8
    CNT_Z0, CNT_Z1 = 5.4, 10.6
    D1_X0, D1_X1 = -3.4, +1.2

    add_wall_with_cutouts(
        bm, "X", MY0, MX0 + 0.47, MX1 - 0.47, FLOOR_Z, F2_FLOOR_BOT, WALL_T,
        [(CNT_X0, CNT_X1, CNT_Z0, CNT_Z1), (D1_X0, D1_X1, FLOOR_Z, FLOOR_Z + DOOR_H)], M_WALL,
    )
    # Left wall 1F (X = -22.0): two windows (front shop + stair landing)
    add_wall_with_cutouts(
        bm, "Y", MX0, MY0 + 0.47, MY1 - 0.47, FLOOR_Z, F2_FLOOR_BOT, WALL_T,
        [(-11.0, -5.0, 5.5, 10.2), (+2.0, +8.0, 5.5, 10.2)], M_WALL,
    )
    # Main Rear wall 1F (Y = +18.0): split cleanly around (MX1, MY1) spine corner column!
    add_wall_with_cutouts(
        bm, "X", MY1, MX0 + 0.47, MX1 - 0.47, FLOOR_Z, F2_FLOOR_BOT, WALL_T,
        [], M_WALL,
    )
    add_wall_with_cutouts(
        bm, "X", MY1, MX1 + 0.47, WX1 - 0.47, FLOOR_Z, F2_FLOOR_BOT, WALL_T,
        [(+8.5, +15.5, 5.5, 10.2)], M_WALL,
    )
    # Spine wall at X = +4.0 between Main Block & L-Wing: split cleanly around (MX1, WY0) post!
    add_wall_with_cutouts(
        bm, "Y", MX1, MY0 + 0.47, WY0 - 0.47, FLOOR_Z, F2_FLOOR_BOT, WALL_T,
        [], M_WALL,
    )
    add_wall_with_cutouts(
        bm, "Y", MX1, WY0 + 0.47, MY1 - 0.47, FLOOR_Z, F2_FLOOR_BOT, WALL_T,
        [(+0.5, +7.5, FLOOR_Z, FLOOR_Z + 8.6)], M_WALL,
    )
    # L-Wing Front Wall (Y = -2.0, X = +4.47 .. +21.53): side door + window
    D2_X0, D2_X1 = +6.6, +11.2
    add_wall_with_cutouts(
        bm, "X", WY0, MX1 + 0.47, WX1 - 0.47, FLOOR_Z, F2_FLOOR_BOT, WALL_T,
        [(D2_X0, D2_X1, FLOOR_Z, FLOOR_Z + DOOR_H), (+13.8, +19.2, 5.5, 10.2)], M_WALL,
    )
    # L-Wing Right Outer Wall (X = +22.0, Y = -2.0 .. +18.0): twin window
    add_wall_with_cutouts(
        bm, "Y", WX1, WY0 + 0.47, MY1 - 0.47, FLOOR_Z, F2_FLOOR_BOT, WALL_T,
        [(+4.5, +11.5, 5.5, 10.2)], M_WALL,
    )
    # Triangular gable fill atop L-wing right wall (X = +22.0, Z = 13.5 .. 20.5)
    add_gable_wall_fill(bm, WX1, 0.72, WY0, (+WY0 + MY1) * 0.5, MY1, W_EAVE_Z, W_RIDGE_Z - 0.25, M_WALL)

    # 1F Corner Columns (slightly proud `0.94` thickness for crisp teak corner posts & 0 Z-fight!)
    for cx, cy in [
        (MX0, MY0), (MX0, MY1), (MX1, MY0), (MX1, WY0), (MX1, MY1), (WX1, WY0), (WX1, MY1)
    ]:
        h_col = F2_FLOOR_BOT - FLOOR_Z
        kl.add_box(bm, (0.94, 0.94, h_col), (cx, cy, FLOOR_Z + h_col * 0.5), mat_index=M_WOOD)

    # Front Shop Awning Timber Posts (3 posts supporting rusted tin awning along Y = -21.2)
    for ax in (-21.8, -5.2, +3.6):
        z_top_p = AWN_Z_BOT + (AWN_Z_TOP - AWN_Z_BOT) * ((-21.2 - AWN_Y_BOT) / (AWN_Y_TOP - AWN_Y_BOT)) - 0.22
        kl.add_box(bm, (0.55, 0.55, z_top_p - FLOOR_Z), (ax, -21.2, (z_top_p + FLOOR_Z) * 0.5), mat_index=M_WOOD)

    # Rusted Corrugated Tin Storefront Awning (Y = -15.6 -> -22.2)
    add_corrugated_awning(bm, AWN_X0, AWN_X1, AWN_Y_TOP, AWN_Z_TOP, AWN_Y_BOT, AWN_Z_BOT, waves=22, amp=0.09, thick=0.08, mat_index=M_TIN)

    # Side Terrace Timber Canopy Posts & Small Shed Awning over Side Door (X = +5.6 .. +13.2, Y = -2.2 .. -6.5)
    for sx in (+5.8, +12.8):
        kl.add_box(bm, (0.52, 0.52, 9.15), (sx, -6.2, FLOOR_Z + 4.575), mat_index=M_WOOD)
    add_corrugated_awning(bm, +5.2, +13.6, -2.0, 13.0, -6.7, 11.1, waves=8, amp=0.08, thick=0.07, mat_index=M_TIN)

    # 1F Terracotta Pitched Roof over Right L-Wing (X = +4.4 .. +24.0, Y = -4.2 .. +20.2)
    add_pitched_gable_roof(bm, MX1 + 0.42, WX1 + 2.0, WY0 - 2.2, (+WY0 + MY1) * 0.5, W_EAVE_Z, W_RIDGE_Z, 0.65, mat_index=M_ROOF)
    kl.add_box(bm, (WX1 + 2.20 - (MX1 + 0.30), 0.72, 0.44), ((MX1 + 0.30 + WX1 + 2.20) * 0.5, (WY0 + MY1) * 0.5, W_RIDGE_Z + 0.82), mat_index=M_CAP)

    # =======================================================================
    # 3. 2F SLAB WITH STAIRWELL CUTOUT + WALKABLE L-STAIRCASE (1F -> 2F)
    # =======================================================================
    # Split 2F slab cleanly around ST_A + ST_B holes
    add_slab_with_cutout(bm, MX0 - 0.40, MX1 + 0.40, MY0 - 0.40, MY1 + 0.40, F2_FLOOR_BOT, F2_FLOOR_TOP, [ST_A, ST_B], M_FLOOR)
    # 1F->2F Walkable L-Staircase:
    # Flight 1A (+X): X = -21.0 .. -14.2, Y = +12.8 .. +17.2, Z = 2.0 -> 8.4 (10 steps, rise 0.64)
    add_unified_stair_flight(bm, -21.0, -14.2, +12.8, +17.2, FLOOR_Z, 8.40, 10, "+X", M_FLOOR)
    # Mid-Landing: X = -14.2 .. -9.8, Y = +12.8 .. +17.2, Z = 7.55 -> 8.40
    kl.add_box(bm, (4.4, 4.4, 0.85), (-12.0, +15.0, 7.975), mat_index=M_FLOOR)
    # Flight 1B (-Y): X = -14.2 .. -9.8, Y = +5.8 .. +12.8, Z = 8.40 -> 14.80 (10 steps, rise 0.64)
    add_unified_stair_flight(bm, -14.2, -9.8, +5.8, +12.8, 8.40, F2_FLOOR_TOP, 10, "-Y", M_FLOOR)

    # =======================================================================
    # 4. FLOOR 2 WALLS (MAIN LIVING QUARTERS + FRONT BALCONY RECESS)
    # =======================================================================
    # Balcony wall sits back at Y = BALC_Y1 (-10.2) for X in [MX0 .. BALC_X1 (-5.0)]
    DB_X0, DB_X1 = -16.8, -12.2
    add_wall_with_cutouts(
        bm, "X", BALC_Y1, MX0 + 0.47, BALC_X1 - 0.47, F2_FLOOR_TOP, F2_WALL_TOP, WALL_T,
        [(DB_X0, DB_X1, F2_FLOOR_TOP, F2_FLOOR_TOP + DOOR_H), (-10.8, -6.2, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8)], M_WALL,
    )
    # Balcony partition X = BALC_X1 connecting Y = MY0 .. BALC_Y1
    add_wall_with_cutouts(bm, "Y", BALC_X1, MY0 + 0.47, BALC_Y1 - 0.47, F2_FLOOR_TOP, F2_WALL_TOP, WALL_T, [], M_WALL)
    # Front-Right enclosed 2F bay (X = BALC_X1 .. MX1, Y = MY0): 3-part teak window
    add_wall_with_cutouts(
        bm, "X", MY0, BALC_X1 + 0.47, MX1 - 0.47, F2_FLOOR_TOP, F2_WALL_TOP, WALL_T,
        [(-3.2, +2.2, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8)], M_WALL,
    )
    # Left Wall 2F (Y = BALC_Y1 .. MY1 along X = MX0)
    add_wall_with_cutouts(
        bm, "Y", MX0, BALC_Y1 + 0.47, MY1 - 0.47, F2_FLOOR_TOP, F2_WALL_TOP, WALL_T,
        [(-5.5, +1.5, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8), (+7.0, +13.0, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8)], M_WALL,
    )
    # Right Wall 2F (Y = MY0 .. MY1 along X = MX1) — sits safely above 1F wing roof ridge (Z=20.5)!
    add_wall_with_cutouts(
        bm, "Y", MX1, MY0 + 0.47, MY1 - 0.47, F2_FLOOR_TOP, F2_WALL_TOP, WALL_T,
        [(-12.5, -5.5, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8), (+4.0, +11.0, F2_FLOOR_TOP + 6.5, F2_FLOOR_TOP + 9.5)], M_WALL,
    )
    # Rear Wall 2F (X = MX0 .. MX1 along Y = MY1)
    add_wall_with_cutouts(
        bm, "X", MY1, MX0 + 0.47, MX1 - 0.47, F2_FLOOR_TOP, F2_WALL_TOP, WALL_T,
        [(-15.0, -8.5, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8), (-4.0, +2.0, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8)], M_WALL,
    )

    # 2F Corner Columns + Balcony Outer Support Post (X = -22.0, Y = -16.0)
    h_2f = F2_WALL_TOP - F2_FLOOR_TOP
    for cx, cy in [(MX0, BALC_Y1), (MX0, MY1), (BALC_X1, MY0), (BALC_X1, BALC_Y1), (MX1, MY0), (MX1, MY1)]:
        kl.add_box(bm, (0.94, 0.94, h_2f), (cx, cy, F2_FLOOR_TOP + h_2f * 0.5), mat_index=M_WOOD)
    # Front-left corner & mid veranda posts supporting 2F roof tie-beam cleanly underneath
    h_post_b = h_2f - 0.72
    for bx in (MX0 + 0.30, -13.5):
        kl.add_box(bm, (0.76, 0.76, h_post_b), (bx, MY0 + 0.30, F2_FLOOR_TOP + h_post_b * 0.5), mat_index=M_WOOD)
    # Upper perimeter wall-plate beam tying balcony & roof together (zero overlap with corner cols)
    kl.add_box(bm, (BALC_X1 - 0.47 - (MX0 - 0.08), 0.76, 0.72), (((MX0 - 0.08) + (BALC_X1 - 0.47)) * 0.5, MY0 + 0.30, F2_WALL_TOP - 0.36), mat_index=M_WOOD)
    kl.add_box(bm, (0.76, (BALC_Y1 - 0.47) - (MY0 + 0.68), 0.72), (MX0 + 0.30, ((MY0 + 0.68) + (BALC_Y1 - 0.47)) * 0.5, F2_WALL_TOP - 0.36), mat_index=M_WOOD)

    # =======================================================================
    # 5. 2F TWO-TIER INDONESIAN LIMASAN / HIP TERRACOTTA ROOF
    # =======================================================================
    # Perimeter eave overhang (R2_X0..R2_X1, R2_Y0..R2_Y1) tapering smoothly to steep upper hip crown
    add_hip_ring_rect(
        bm,
        R2_X0, R2_X1, R2_Y0, R2_Y1, R2_EAVE_Z,
        -17.0, -1.0, -10.5, +12.5, R2_KNEE_Z,
        0.72, mat_index=M_ROOF,
    )
    add_hip_ring_rect(
        bm,
        -17.0, -1.0, -10.5, +12.5, R2_KNEE_Z,
        -10.2, -7.8, -5.0, +7.0, R2_RIDGE_Z,
        0.72, mat_index=M_ROOF,
    )
    # Roof top cap & terracotta ridge beam (makuto / wuwungan)
    kl.add_box(bm, (2.8, 12.4, 0.68), (-9.0, +1.0, R2_RIDGE_Z + 0.40), mat_index=M_ROOF)
    kl.add_box(bm, (0.85, 13.0, 0.55), (-9.0, +1.0, R2_RIDGE_Z + 0.90), mat_index=M_CAP)
    for gy in (-5.2, +7.2):
        kl.add_box(bm, (0.95, 0.95, 0.85), (-9.0, gy, R2_RIDGE_Z + 1.30), mat_index=M_CAP)

    shell_obj = kl.finalize_mesh("warung_bu_sari_high", bm, mats, island_margin=0.005)

    # =======================================================================
    # 6. SEPARATE HINGED DOOR LEAVES (0.00 CLOSED GAP + FLUSH THRESHOLD)
    # =======================================================================
    def build_door_leaf(obj_name, hinge_xy_s, w_clear, h_clear, thick, z_base, open_deg=0.0, hinge_side="L"):
        bd = bmesh.new()
        cx_s = (w_clear * 0.5) if hinge_side == "L" else (-w_clear * 0.5)
        kl.add_box(bd, (w_clear, thick, h_clear), (cx_s, 0.0, h_clear * 0.5), mat_index=0)
        obj = kl.finalize_mesh(obj_name, bd, [mats[M_WOOD]], island_margin=0.02)
        obj.location = (hinge_xy_s[0] * STUD, hinge_xy_s[1] * STUD, z_base * STUD)
        obj.rotation_euler = (0.0, 0.0, math.radians(open_deg))
        return obj

    door_front = build_door_leaf("warung_door_front", (D1_X0 + FRM_T + 0.02, MY0), (D1_X1 - D1_X0) - FRM_T * 2.0 - 0.04, DOOR_H - FRM_T - 0.04, 0.24, FLOOR_Z + 0.02, open_deg=68.0)
    door_side = build_door_leaf("warung_door_side", (D2_X0 + FRM_T + 0.02, WY0), (D2_X1 - D2_X0) - FRM_T * 2.0 - 0.04, DOOR_H - FRM_T - 0.04, 0.24, FLOOR_Z + 0.02, open_deg=55.0)
    door_balc = build_door_leaf("warung_door_balcony", (DB_X0 + FRM_T + 0.02, BALC_Y1), (DB_X1 - DB_X0) - FRM_T * 2.0 - 0.04, DOOR_H - FRM_T - 0.04, 0.24, F2_FLOOR_TOP + 0.02, open_deg=-52.0)

    # =======================================================================
    # 7. FRAMES, BALCONY BALUSTRADE & STAIRWELL GUARDRAILS (warung_windows)
    # =======================================================================
    bw = bmesh.new()

    def add_door_frame_x(x0, x1, y_pos, z_bot, h_tot):
        zt = z_bot + h_tot
        kl.add_box(bw, (FRM_T, WALL_T + 0.08, h_tot), (x0 + FRM_T * 0.5, y_pos, z_bot + h_tot * 0.5), mat_index=0)
        kl.add_box(bw, (FRM_T, WALL_T + 0.08, h_tot), (x1 - FRM_T * 0.5, y_pos, z_bot + h_tot * 0.5), mat_index=0)
        kl.add_box(bw, (x1 - x0 - FRM_T * 2.0, WALL_T + 0.08, FRM_T), ((x0 + x1) * 0.5, y_pos, zt - FRM_T * 0.5), mat_index=0)

    add_door_frame_x(D1_X0, D1_X1, MY0, FLOOR_Z, DOOR_H)
    add_door_frame_x(D2_X0, D2_X1, WY0, FLOOR_Z, DOOR_H)
    add_door_frame_x(DB_X0, DB_X1, BALC_Y1, F2_FLOOR_TOP, DOOR_H)

    # Window frames + center mullions (placed around every window void cleanly)
    def add_win_frame(axis, pos, u0, u1, z0, z1, n_bays=2):
        uc, zc = (u0 + u1) * 0.5, (z0 + z1) * 0.5
        span, hh = u1 - u0, z1 - z0
        ft = 0.24
        if axis == "X":
            kl.add_box(bw, (ft, WALL_T + 0.06, hh), (u0 + ft * 0.5, pos, zc))
            kl.add_box(bw, (ft, WALL_T + 0.06, hh), (u1 - ft * 0.5, pos, zc))
            kl.add_box(bw, (span - ft * 2.0, WALL_T + 0.06, ft), (uc, pos, z0 + ft * 0.5))
            kl.add_box(bw, (span - ft * 2.0, WALL_T + 0.06, ft), (uc, pos, z1 - ft * 0.5))
            for b in range(1, n_bays):
                bu = u0 + b * (span / n_bays)
                kl.add_box(bw, (0.16, 0.36, hh - ft * 2.0), (bu, pos, zc))
        else:
            kl.add_box(bw, (WALL_T + 0.06, ft, hh), (pos, u0 + ft * 0.5, zc))
            kl.add_box(bw, (WALL_T + 0.06, ft, hh), (pos, u1 - ft * 0.5, zc))
            kl.add_box(bw, (WALL_T + 0.06, span - ft * 2.0, ft), (pos, uc, z0 + ft * 0.5))
            kl.add_box(bw, (WALL_T + 0.06, span - ft * 2.0, ft), (pos, uc, z1 - ft * 0.5))
            for b in range(1, n_bays):
                bu = u0 + b * (span / n_bays)
                kl.add_box(bw, (0.36, 0.16, hh - ft * 2.0), (pos, bu, zc))

    add_win_frame("Y", MX0, -11.0, -5.0, 5.5, 10.2, 2)
    add_win_frame("Y", MX0, +2.0, +8.0, 5.5, 10.2, 2)
    add_win_frame("X", MY1, +8.5, +15.5, 5.5, 10.2, 2)
    add_win_frame("X", WY0, +13.8, +19.2, 5.5, 10.2, 2)
    add_win_frame("Y", WX1, +4.5, +11.5, 5.5, 10.2, 2)
    add_win_frame("X", BALC_Y1, -10.8, -6.2, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8, 2)
    add_win_frame("X", MY0, -3.2, +2.2, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8, 2)
    add_win_frame("Y", MX0, -5.5, +1.5, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8, 2)
    add_win_frame("Y", MX0, +7.0, +13.0, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8, 2)
    add_win_frame("Y", MX1, -12.5, -5.5, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8, 2)
    add_win_frame("Y", MX1, +4.0, +11.0, F2_FLOOR_TOP + 6.5, F2_FLOOR_TOP + 9.5, 2)
    add_win_frame("X", MY1, -15.0, -8.5, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8, 2)
    add_win_frame("X", MY1, -4.0, +2.0, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8, 2)

    # 2F Balcony Wood Balustrade (front X = -21.6 .. -5.4 along Y = MY0 + 0.30, + left return)
    kl.add_box(bw, (15.8, 0.38, 0.24), (-13.5, MY0 + 0.30, F2_FLOOR_TOP + 3.35), mat_index=0)
    kl.add_box(bw, (0.38, 5.0, 0.24), (MX0 + 0.30, -12.9, F2_FLOOR_TOP + 3.35), mat_index=0)
    for bx in [-20.5, -18.5, -16.5, -14.5, -11.8, -9.8, -7.8, -6.0]:
        kl.add_box(bw, (0.20, 0.20, 3.2), (bx, MY0 + 0.30, F2_FLOOR_TOP + 1.60), mat_index=0)
    for by in [-14.2, -12.6, -11.0]:
        kl.add_box(bw, (0.20, 0.20, 3.2), (MX0 + 0.30, by, F2_FLOOR_TOP + 1.60), mat_index=0)

    # 2F Stairwell Guardrail (along open South edge Y = +5.6 & East edge X = -9.6 leaving south entry open!)
    kl.add_box(bw, (0.24, 11.4, 0.24), (-9.6, +11.5, F2_FLOOR_TOP + 3.25), mat_index=0)
    for gy in (+6.6, +9.0, +11.4, +13.8, +16.2):
        kl.add_box(bw, (0.20, 0.20, 3.1), (-9.6, gy, F2_FLOOR_TOP + 1.55), mat_index=0)

    win_obj = kl.finalize_mesh("warung_windows", bw, [mats[M_WOOD]], island_margin=0.02)

    # =======================================================================
    # 8. WARUNG ETALASE COUNTER, SHELVES, BENCH, JARS & BOTTLES (warung_props)
    # =======================================================================
    bp = bmesh.new()
    # Counter slab sitting cleanly above sill lip (Z = 5.42 .. 5.70)
    kl.add_box(bp, (CNT_X1 - CNT_X0 - 0.08, 2.8, 0.28), ((CNT_X0 + CNT_X1) * 0.5, MY0 - 0.1, CNT_Z0 + 0.16), mat_index=0)
    # Glass Etalase Frame sitting on counter slab (Z = 5.70 .. 9.10, zero self-overlap!)
    EX0, EX1 = -18.2, -6.8
    EY0, EY1 = -16.6, -14.8
    EZ0, EZ1 = CNT_Z0 + 0.30, CNT_Z0 + 3.70
    # Vertical posts strictly between bottom & top plates (EZ0+0.12 .. EZ1-0.12)
    for ex in (EX0, (EX0 + EX1) * 0.5, EX1):
        for ey in (EY0, EY1):
            kl.add_box(bp, (0.14, 0.14, EZ1 - EZ0 - 0.24), (ex, ey, (EZ0 + EZ1) * 0.5), mat_index=0)
    # Bottom & top frame caps (full footprint), mid shelf trimmed cleanly inside posts!
    for ez in (EZ0 + 0.06, EZ1 - 0.06):
        kl.add_box(bp, (EX1 - EX0 + 0.14, EY1 - EY0 + 0.14, 0.12), ((EX0 + EX1) * 0.5, (EY0 + EY1) * 0.5, ez), mat_index=0)
    kl.add_box(bp, (EX1 - EX0 - 0.16, EY1 - EY0 - 0.16, 0.12), ((EX0 + EX1) * 0.5, (EY0 + EY1) * 0.5, EZ0 + 1.70), mat_index=0)
    # 6 Cylindrical Snack Jars (toples) on upper etalase shelf + 6 bottles on lower shelf
    for jx in (-16.8, -15.2, -13.6, -11.0, -9.4, -7.8):
        add_cylinder_prop(bp, (jx, (EY0 + EY1) * 0.5, EZ0 + 1.76), 0.42, 0.42, 1.05, sides=8, mat_index=1)
        add_cylinder_prop(bp, (jx, (EY0 + EY1) * 0.5, EZ0 + 2.81), 0.36, 0.36, 0.18, sides=8, mat_index=0)
        add_cylinder_prop(bp, (jx, (EY0 + EY1) * 0.5, EZ0 + 0.12), 0.24, 0.10, 1.10, sides=6, mat_index=2)

    # Long Customer Bench under Front Awning (X = -18.8 .. -7.2, Y = -19.2)
    kl.add_box(bp, (11.6, 1.8, 0.22), (-13.0, -19.2, FLOOR_Z + 1.85), mat_index=0)
    for lx in (-17.6, -13.0, -8.4):
        kl.add_box(bp, (0.30, 1.5, 1.75), (lx, -19.2, FLOOR_Z + 0.875), mat_index=0)

    # Interior Wall Storage Shelf Rack in Warung (along window-free spine wall) & Gudang
    kl.add_box(bp, (1.5, 9.6, 0.20), (MX1 - 1.20, -8.5, FLOOR_Z + 3.2), mat_index=0)
    kl.add_box(bp, (1.5, 9.6, 0.20), (MX1 - 1.20, -8.5, FLOOR_Z + 6.4), mat_index=0)
    kl.add_box(bp, (9.0, 1.6, 0.20), (+16.5, MY1 - 1.25, FLOOR_Z + 3.5), mat_index=0)

    props_obj = kl.finalize_mesh("warung_props", bp, [mats[M_WOOD], mats[M_JAR], mats[M_BOT]], island_margin=0.02)

    # =======================================================================
    # 9. CLEAR GLASS PANES (warung_glass — ETALASE + ALL WINDOW OPENINGS)
    # =======================================================================
    bg = bmesh.new()
    # Two clear etalase front glass bays cleanly between the 3 vertical posts!
    ex_mid = (EX0 + EX1) * 0.5
    kl.add_box(bg, (ex_mid - EX0 - 0.18, 0.05, EZ1 - EZ0 - 0.28), ((EX0 + ex_mid) * 0.5, EY0, (EZ0 + EZ1) * 0.5), mat_index=0)
    kl.add_box(bg, (EX1 - ex_mid - 0.18, 0.05, EZ1 - EZ0 - 0.28), ((ex_mid + EX1) * 0.5, EY0, (EZ0 + EZ1) * 0.5), mat_index=0)
    # Clear window panes across all cutouts
    for ax, ps, ua, ub, za, zb in [
        ("Y", MX0, -11.0, -5.0, 5.5, 10.2), ("Y", MX0, +2.0, +8.0, 5.5, 10.2),
        ("X", MY1, +8.5, +15.5, 5.5, 10.2), ("X", WY0, +13.8, +19.2, 5.5, 10.2), ("Y", WX1, +4.5, +11.5, 5.5, 10.2),
        ("X", BALC_Y1, -10.8, -6.2, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8),
        ("X", MY0, -3.2, +2.2, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8),
        ("Y", MX0, -5.5, +1.5, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8),
        ("Y", MX0, +7.0, +13.0, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8),
        ("Y", MX1, -12.5, -5.5, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8),
        ("Y", MX1, +4.0, +11.0, F2_FLOOR_TOP + 6.5, F2_FLOOR_TOP + 9.5),
        ("X", MY1, -15.0, -8.5, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8),
        ("X", MY1, -4.0, +2.0, F2_FLOOR_TOP + 3.2, F2_FLOOR_TOP + 7.8),
    ]:
        if ax == "X":
            kl.add_box(bg, (ub - ua - 0.52, 0.06, zb - za - 0.52), ((ua + ub) * 0.5, ps, (za + zb) * 0.5), mat_index=0)
        else:
            kl.add_box(bg, (0.06, ub - ua - 0.52, zb - za - 0.52), (ps, (ua + ub) * 0.5, (za + zb) * 0.5), mat_index=0)

    glass_obj = kl.finalize_mesh("warung_glass", bg, [make_clear_glass_mat("WBS_ClearGlass")], island_margin=0.02)

    # =======================================================================
    # 10. UV PACKING, Z-FIGHTING AUDIT, TRIANGLE BUDGET & CYCLES PBR BAKE
    # =======================================================================
    parts_bake = [door_front, door_side, door_balc, win_obj, props_obj]
    all_objs = [shell_obj] + parts_bake + [glass_obj]

    bpy.ops.object.select_all(action="DESELECT")
    for po in parts_bake:
        po.select_set(True)
    bpy.context.view_layer.objects.active = win_obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(46.0), island_margin=0.008)
    bpy.ops.object.mode_set(mode="OBJECT")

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
                faces.append((o.name, pts, n, c,
                              Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
                              Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))))
            bc_z.free()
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
                area = _poly_area_2d(_poly_clip_2d(p2_1, p2_2))
                if area > 1e-4:
                    same_hits += 1
                    print(f"Z-FIGHT [{tag}]: {o1} vs {o2} area={area:.5f}m2 c1={tuple(round(x/STUD,2) for x in c1)} c2={tuple(round(x/STUD,2) for x in c2)}")
        print(f"Z-FIGHT AUDIT [{tag}]: real_same_facing_polygon_overlaps = {same_hits}")
        assert same_hits == 0, f"[{tag}] Found {same_hits} same-facing coplanar overlaps!"

    run_zfight_audit("OPEN_DOORS")
    _saved = (tuple(door_front.rotation_euler), tuple(door_side.rotation_euler), tuple(door_balc.rotation_euler))
    for d in (door_front, door_side, door_balc):
        d.rotation_euler = (0.0, 0.0, 0.0)
    run_zfight_audit("CLOSED_DOORS")
    door_front.rotation_euler, door_side.rotation_euler, door_balc.rotation_euler = _saved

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

    kl.ensure_dir(TEX_DIR)
    tex_shell = bake_objects_to_pbr([shell_obj], "wbs_shell", tex_size=1024)
    for d in (door_front, door_side, door_balc):
        d.rotation_euler = (0.0, 0.0, 0.0)
    tex_parts = bake_objects_to_pbr(parts_bake, "wbs_parts", tex_size=1024)
    door_front.rotation_euler, door_side.rotation_euler, door_balc.rotation_euler = _saved

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"; sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "warung_bu_sari_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False)

    kl.write_meta(
        {
            "asset": "warung_bu_sari",
            "version": 1,
            "mapId": "B04_WarungBuSari",
            "totalTriangles": total_tris,
            "budgetMaxTris": 4500,
            "dimensionsStuds": meta_main["dimensionsStuds"],
            "separateParts": [o.name for o in all_objs],
            "glb": glb_path,
            "shellTextures": tex_shell,
            "partsTextures": tex_parts,
        },
        os.path.join(MESH_DIR, "warung_bu_sari_high.meta.json"),
    )
    print(f"\nDONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_warung_bu_sari()
