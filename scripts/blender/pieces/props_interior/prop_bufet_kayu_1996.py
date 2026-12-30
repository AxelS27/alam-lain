r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #3: Bufet Kayu Jati 1996 (Sideboard Credenza).

Reference: docs/concept/ref_prop_bufet_kayu_1996.jpg (4-View Turnaround)
Ruler-Measured Proportions (pure meters; 1 Roblox stud = 0.28 m):
  - Total Height : 0.860 m (3.07 studs)
  - Body Width   : 1.360 m (4.86 studs) | Top Overhang Width: 1.440 m
  - Body Depth   : 0.525 m (1.88 studs) | Flat back for wall placement

Separated Interactive MeshParts in build/meshes/prop_bufet_kayu_1996_high.glb:
  1. bufet_body     — Hollow 2-bay upper drawer carcass + lower cabinet w/ center divider & 2 interior
                      shelves (rak), recessed side panels, beveled overhanging top, 4 tapered legs, flat back.
  2. bufet_drawer_L — Left hollow sliding upper drawer + tarnished brass knob (slides along -Y).
  3. bufet_drawer_R — Right hollow sliding upper drawer + tarnished brass knob (slides along -Y).
  4. bufet_door_L   — Left hinged beveled-panel door + 2 brass hinges & pull handle (independent hinge!).
  5. bufet_door_R   — Right hinged beveled-panel door + 2 brass hinges & pull handle (independent hinge!).

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_bufet_kayu_1996.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PIECES_DIR = os.path.dirname(SCRIPT_DIR)
BLENDER_DIR = os.path.dirname(PIECES_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_bufet_kayu_1996")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "prop_bufet_kayu_1996_master.blend")

# Ruler-measured dimensions (meters)
BW = 1.360
BH = BW * 0.5       # 0.680
BD = 0.525
DY = BD * 0.5       # 0.2625
H_TOT = 0.860

Z_LEG_TOP = 0.145
Z_PLINTH_TOP = 0.175
Z_DOOR_TOP = 0.618
Z_MID_TOP = 0.648
Z_DRAWER_TOP = 0.788
Z_FRIEZE_TOP = 0.818
GAP = 0.003


# =============================================================================
# GEOMETRY HELPERS
# =============================================================================
def box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.004, mat_idx=0):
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
        bmesh.ops.bevel(bm, geom=edges, offset=bevel_m, segments=1, affect="EDGES", clamp_overlap=True)


def cyl_m(bm, cx, cy, cz, rad, height, segs=12, axis="Z", mat_idx=1):
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=rad, radius2=rad, depth=height
    )
    rot = (0.0, math.pi * 0.5, 0.0) if axis == "X" else ((math.pi * 0.5, 0.0, 0.0) if axis == "Y" else (0.0, 0.0, 0.0))
    rm = Euler(rot, "XYZ").to_matrix()
    for v in ret["verts"]:
        v.co = (rm @ v.co) + Vector((cx, cy, cz))
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = mat_idx


def add_tapered_foot(bm, cx, cy, z0, z1, top_w, top_d, bot_w, bot_d, mat_idx=0):
    htw, htd = top_w * 0.5, top_d * 0.5
    hbw, hbd = bot_w * 0.5, bot_d * 0.5
    tv = [
        bm.verts.new(Vector((cx - htw, cy - htd, z1))),
        bm.verts.new(Vector((cx + htw, cy - htd, z1))),
        bm.verts.new(Vector((cx + htw, cy + htd, z1))),
        bm.verts.new(Vector((cx - htw, cy + htd, z1))),
    ]
    bv = [
        bm.verts.new(Vector((cx - hbw, cy - hbd, z0))),
        bm.verts.new(Vector((cx + hbw, cy - hbd, z0))),
        bm.verts.new(Vector((cx + hbw, cy + hbd, z0))),
        bm.verts.new(Vector((cx - hbw, cy + hbd, z0))),
    ]
    faces = [
        (tv[0], tv[1], tv[2], tv[3]),
        (bv[3], bv[2], bv[1], bv[0]),
        (tv[0], bv[0], bv[1], tv[1]),
        (tv[1], bv[1], bv[2], tv[2]),
        (tv[2], bv[2], bv[3], tv[3]),
        (tv[3], bv[3], bv[0], tv[0]),
    ]
    created = []
    for fv in faces:
        f = bm.faces.new(fv)
        f.material_index = mat_idx
        created.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_brass_pull_handle(bm, cx, y_face, cz, mat_idx=1):
    cyl_m(bm, cx, y_face - 0.012, cz + 0.036, 0.006, 0.024, segs=8, axis="Y", mat_idx=mat_idx)
    cyl_m(bm, cx, y_face - 0.012, cz - 0.036, 0.006, 0.024, segs=8, axis="Y", mat_idx=mat_idx)
    cyl_m(bm, cx, y_face - 0.024, cz, 0.0065, 0.088, segs=8, axis="Z", mat_idx=mat_idx)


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
# MATERIALS (Unified 1996 Javanese Aged Walnut-Teak + Tarnished Brass)
# =============================================================================
def make_teak_material():
    m = bpy.data.materials.new("bufet_teak_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#5B3C27")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (12.0, 12.0, 3.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 12.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.68

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 5.5
    wave.inputs["Distortion"].default_value = 6.0
    wave.inputs["Detail"].default_value = 5.0

    mix_g = nt.nodes.new("ShaderNodeMix")
    mix_g.data_type = "FLOAT"
    mix_g.inputs["Factor"].default_value = 0.58

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#3A2516")
    el_mid = ramp.color_ramp.elements.new(0.55)
    el_mid.color = kl.hex_to_linear("#5B3C27")
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = kl.hex_to_linear("#714E35")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.10
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.45

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.66
    rm.inputs["To Max"].default_value = 0.82

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.10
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


def make_brass_material():
    m = bpy.data.materials.new("bufet_brass_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#7E6841")
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#7E6841")
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.44
    return m


def finalize_part(name, bm, mats, origin_world=(0.0, 0.0, 0.0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = Vector(origin_world)
    for m in mats:
        obj.data.materials.append(m)
    kl.select_only(obj)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38.0))
    return obj


# =============================================================================
# BUILD BUFET KAYU JATI 1996 (5 INDEPENDENTLY INTERACTIVE MESHPARTS!)
# =============================================================================
def build_bufet():
    kl.reset_scene()
    mats = [make_teak_material(), make_brass_material()]

    # 1. BUFET BODY (Hollow Cabinet + 2 Interior Shelves + 2 Hollow Drawer Bays)
    bm_body = bmesh.new()
    wall_t = 0.044

    # 4 Tapered Corner Legs (Z: 0 -> 0.145m) + lower perimeter apron rails
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            add_tapered_foot(bm_body, sx * (BH - 0.046), sy * (DY - 0.046), 0.0, Z_LEG_TOP, 0.082, 0.082, 0.052, 0.052, 0)
    box_m(bm_body, -BH + 0.08, BH - 0.08, -DY + 0.015, -DY + 0.052, 0.095, Z_LEG_TOP - GAP, bevel_m=0.003, mat_idx=0)
    box_m(bm_body, -BH + 0.08, BH - 0.08,  DY - 0.052,  DY - 0.015, 0.095, Z_LEG_TOP - GAP, bevel_m=0.003, mat_idx=0)
    for sx in (-1.0, 1.0):
        x0, x1 = (BH - 0.052, BH - 0.015) if sx > 0 else (-BH + 0.015, -BH + 0.052)
        box_m(bm_body, x0, x1, -DY + 0.08, DY - 0.08, 0.095, Z_LEG_TOP - GAP, bevel_m=0.003, mat_idx=0)

    # Base plinth molding ledge (Z: 0.145 -> 0.175m; flush at back)
    box_m(bm_body, -BH - 0.020, BH + 0.020, -DY - 0.020, DY, Z_LEG_TOP, Z_PLINTH_TOP, bevel_m=0.004, mat_idx=0)

    # Interior bottom floor of lower cabinet
    box_m(bm_body, -BH + wall_t, BH - wall_t, -DY + 0.004, DY - 0.032, Z_PLINTH_TOP + GAP, Z_PLINTH_TOP + 0.028, bevel_m=0.002, mat_idx=0)

    # Flat back plank wall (4 vertical planks, Z: Z_PLINTH_TOP -> Z_FRIEZE_TOP)
    pw = (BW - wall_t * 2) / 4.0
    for i in range(4):
        px0 = -BH + wall_t + i * pw + 0.002
        px1 = -BH + wall_t + (i + 1) * pw - 0.002
        box_m(bm_body, px0, px1, DY - 0.030, DY, Z_PLINTH_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)

    # Left & Right Side Walls with Recessed Beveled Panels + Front Corner Stiles
    for sx in (-1.0, 1.0):
        ix0, ix1 = (BH - wall_t, BH - 0.012) if sx > 0 else (-BH + 0.012, -BH + wall_t)
        box_m(bm_body, ix0, ix1, -DY, DY, Z_PLINTH_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)
        # Raised side frame stiles & rails
        ox0, ox1 = (BH - 0.010, BH + 0.005) if sx > 0 else (-BH - 0.005, -BH + 0.010)
        box_m(bm_body, ox0, ox1, -DY, -DY + 0.075, Z_PLINTH_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.003, mat_idx=0)
        box_m(bm_body, ox0, ox1, DY - 0.075, DY, Z_PLINTH_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.003, mat_idx=0)
        box_m(bm_body, ox0, ox1, -DY + 0.078, DY - 0.078, Z_PLINTH_TOP + GAP, Z_PLINTH_TOP + 0.072, bevel_m=0.003, mat_idx=0)
        box_m(bm_body, ox0, ox1, -DY + 0.078, DY - 0.078, Z_FRIEZE_TOP - 0.072, Z_FRIEZE_TOP, bevel_m=0.003, mat_idx=0)
        # Front vertical outer stiles flanking doors & drawers
        fx0, fx1 = (BH - 0.072, BH) if sx > 0 else (-BH, -BH + 0.072)
        box_m(bm_body, fx0, fx1, -DY - 0.003, -DY + 0.042, Z_PLINTH_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.003, mat_idx=0)

    # Center vertical divider (separating Left/Right cabinets AND Left/Right upper drawers!)
    box_m(bm_body, -0.016, 0.016, -DY + 0.036, DY - 0.032, Z_PLINTH_TOP + 0.030, Z_FRIEZE_TOP - GAP, bevel_m=0.002, mat_idx=0)
    # Center front mullion stile between the 2 upper drawers
    box_m(bm_body, -0.018, 0.018, -DY - 0.002, -DY + 0.034, Z_MID_TOP + GAP, Z_DRAWER_TOP, bevel_m=0.002, mat_idx=0)

    # Mid horizontal divider shelf separating lower cabinet from upper drawer bays!
    box_m(bm_body, -BH + wall_t + GAP, BH - wall_t - GAP, -DY + 0.002, DY - 0.032, Z_DOOR_TOP, Z_MID_TOP, bevel_m=0.003, mat_idx=0)

    # 2 INTERIOR SHELVES (RAK) inside Left & Right lower cabinets (for keys, notes, clues!)
    box_m(bm_body, -BH + wall_t + GAP, -0.019, -DY + 0.042, DY - 0.034, 0.390, 0.414, bevel_m=0.002, mat_idx=0)
    box_m(bm_body,  0.019, BH - wall_t - GAP, -DY + 0.042, DY - 0.034, 0.390, 0.414, bevel_m=0.002, mat_idx=0)

    # Upper frieze trim + thick beveled overhanging tabletop (flush at back!)
    box_m(bm_body, -BH - 0.014, BH + 0.014, -DY - 0.014, DY, Z_DRAWER_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.003, mat_idx=0)
    box_m(bm_body, -BH - 0.040, BH + 0.040, -DY - 0.035, DY, Z_FRIEZE_TOP + GAP, H_TOT, bevel_m=0.005, mat_idx=0)

    # -------------------------------------------------------------------------
    # 2 & 3. TWO INDEPENDENT HOLLOW SLIDING UPPER DRAWERS (bufet_drawer_L / _R)
    # -------------------------------------------------------------------------
    def build_drawer(x0_face, x1_face):
        bm_d = bmesh.new()
        cx = (x0_face + x1_face) * 0.5
        cz = (Z_MID_TOP + Z_DRAWER_TOP) * 0.5
        # Beveled front face plate + brass knob
        box_m(bm_d, x0_face, x1_face, -DY - 0.016, -DY + 0.014, Z_MID_TOP + 0.008, Z_DRAWER_TOP - 0.008, bevel_m=0.003, mat_idx=0)
        cyl_m(bm_d, cx, -DY - 0.030, cz, 0.018, 0.024, segs=12, axis="Y", mat_idx=1)
        # Hollow 4-sided wooden drawer box
        ix0, ix1 = x0_face + 0.010, x1_face - 0.010
        iy0, iy1 = -DY + 0.016, DY - 0.048
        iz0, iz1 = Z_MID_TOP + 0.012, Z_DRAWER_TOP - 0.016
        box_m(bm_d, ix0, ix1, iy0, iy1, iz0, iz0 + 0.014, bevel_m=0.002, mat_idx=0)
        box_m(bm_d, ix0, ix0 + 0.016, iy0, iy1, iz0 + 0.016, iz1, bevel_m=0.002, mat_idx=0)
        box_m(bm_d, ix1 - 0.016, ix1, iy0, iy1, iz0 + 0.016, iz1, bevel_m=0.002, mat_idx=0)
        box_m(bm_d, ix0 + 0.018, ix1 - 0.018, iy1 - 0.016, iy1, iz0 + 0.016, iz1, bevel_m=0.002, mat_idx=0)
        return bm_d

    bm_dw_l = build_drawer(-BH + 0.076, -0.022)
    bm_dw_r = build_drawer( 0.022, BH - 0.076)

    # -------------------------------------------------------------------------
    # 4 & 5. TWO INDEPENDENT HINGED CABINET DOORS (bufet_door_L / _R)
    # -------------------------------------------------------------------------
    door_w = 0.600
    door_h = Z_DOOR_TOP - Z_PLINTH_TOP - 0.008  # 0.435 m
    dt = 0.030
    sw = 0.068

    def build_door(is_left):
        bm_dr = bmesh.new()
        if is_left:
            x0, x1 = 0.002, door_w - 0.002
            hx, px = 0.0, door_w - 0.036
        else:
            x0, x1 = -door_w + 0.002, -0.002
            hx, px = 0.0, -door_w + 0.036
        # Stiles & rails
        box_m(bm_dr, x0, x0 + sw, -dt * 0.5, dt * 0.5, 0.004, door_h, bevel_m=0.003, mat_idx=0)
        box_m(bm_dr, x1 - sw, x1, -dt * 0.5, dt * 0.5, 0.004, door_h, bevel_m=0.003, mat_idx=0)
        box_m(bm_dr, x0 + sw + GAP, x1 - sw - GAP, -dt * 0.5, dt * 0.5, 0.004, 0.068, bevel_m=0.003, mat_idx=0)
        box_m(bm_dr, x0 + sw + GAP, x1 - sw - GAP, -dt * 0.5, dt * 0.5, door_h - 0.068, door_h, bevel_m=0.003, mat_idx=0)
        # Recessed beveled center wood panel (clean groove overlap — zero light slit!)
        box_m(bm_dr, x0 + sw - 0.004, x1 - sw + 0.004, -0.006, 0.011, 0.064, door_h - 0.064, bevel_m=0.005, mat_idx=0)
        # 2 Brass barrel hinges along hinge axis X=0
        for hz in (0.095, door_h - 0.095):
            cyl_m(bm_dr, hx, -dt * 0.5 - 0.005, hz, 0.008, 0.056, segs=8, axis="Z", mat_idx=1)
        # Tarnished brass pull handle
        add_brass_pull_handle(bm_dr, px, -dt * 0.5, door_h * 0.50, mat_idx=1)
        return bm_dr

    bm_dl = build_door(is_left=True)
    bm_dr = build_door(is_left=False)

    obj_body = finalize_part("bufet_body", bm_body, mats, (0.0, 0.0, 0.0))
    obj_dw_l = finalize_part("bufet_drawer_L", bm_dw_l, mats, (0.0, 0.0, 0.0))
    obj_dw_r = finalize_part("bufet_drawer_R", bm_dw_r, mats, (0.0, 0.0, 0.0))
    obj_dl = finalize_part("bufet_door_L", bm_dl, mats, (-BH + 0.074, -DY + 0.008, Z_PLINTH_TOP))
    obj_dr = finalize_part("bufet_door_R", bm_dr, mats, (+BH - 0.074, -DY + 0.008, Z_PLINTH_TOP))
    parts = [obj_body, obj_dw_l, obj_dw_r, obj_dl, obj_dr]

    # Shared non-overlapping Smart UV pack into 1 atlas for all 5 parts
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_body
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")

    print("\n=== PROP BUFET KAYU 1996 VALIDATION ===")
    tot = 0
    for o in parts:
        bm_v = bmesh.new()
        bm_v.from_mesh(o.data)
        fix_all_island_normals(bm_v)
        bm_v.to_mesh(o.data)
        nm = sum(1 for e in bm_v.edges if not e.is_manifold)
        tr = sum(len(f.verts) - 2 for f in bm_v.faces)
        isl, inv = kl._count_inverted_islands(bm_v)
        bm_v.free()
        o.data.update()
        tot += tr
        print(f"  [PASS] {o.name:16s} | tris={tr:4d} | islands={isl:2d} | non_man={nm} | inv_isl={inv} | uv={len(o.data.uv_layers)>0}")
        assert nm == 0 and inv == 0 and tr <= 6000
    print(f"TOTAL TRIS across 5 MeshParts: {tot}")

    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(PREV_DIR)

    col_p, rough_p, norm_p = bake_shared_pbr(parts, res=2048, samples=20)
    baked_mat = build_baked_material(col_p, rough_p, norm_p)
    for o in parts:
        o.data.materials.clear()
        o.data.materials.append(baked_mat)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_body
    glb_path = os.path.join(MESH_DIR, "prop_bufet_kayu_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path, export_format="GLB", use_selection=True,
        export_apply=False, export_materials="EXPORT",
    )
    print(f"Exported Roblox-ready GLB -> {glb_path}")
    render_verification(obj_dl, obj_dw_r)


def bake_shared_pbr(parts, res=2048, samples=20):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 10

    def _bake(suffix, btype, cs, pfilter=None):
        img_name = f"prop_bufet_kayu_1996_{suffix}"
        img = bpy.data.images.new(img_name, width=res, height=res, alpha=False)
        img.colorspace_settings.name = cs
        tmp = []
        for mat in {m for o in parts for m in o.data.materials if m}:
            nt = mat.node_tree
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = img
            nt.nodes.active = node
            tmp.append((nt, node))
        for idx, o in enumerate(parts):
            scene.render.bake.use_clear = (idx == 0)
            kl.select_only(o)
            if pfilter:
                bpy.ops.object.bake(type=btype, pass_filter=pfilter)
            else:
                bpy.ops.object.bake(type=btype)
        out_p = os.path.join(TEX_DIR, f"{img_name}.png")
        img.filepath_raw = out_p
        img.file_format = "PNG"
        img.save()
        for nt, node in tmp:
            nt.nodes.remove(node)
        print(f"Baked shared {suffix} ({res}px) -> {out_p}")
        return out_p

    return (
        _bake("color", "DIFFUSE", "sRGB", pfilter={"COLOR"}),
        _bake("roughness", "ROUGHNESS", "Non-Color"),
        _bake("normal", "NORMAL", "Non-Color"),
    )


def build_baked_material(col_p, rough_p, norm_p):
    m = bpy.data.materials.new("prop_bufet_kayu_1996_baked")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0

    def add_img(path, cs):
        n = nt.nodes.new("ShaderNodeTexImage")
        im = bpy.data.images.load(path, check_existing=True)
        im.colorspace_settings.name = cs
        n.image = im
        return n

    c_n, r_n, n_n = add_img(col_p, "sRGB"), add_img(rough_p, "Non-Color"), add_img(norm_p, "Non-Color")
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(c_n.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(r_n.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(n_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def render_verification(obj_dl, obj_dw_r):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 20
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 512
    scene.render.resolution_y = 512
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"

    w = scene.world or bpy.data.worlds.new("StudioWorld")
    scene.world = w
    if bpy.app.version < (5, 0, 0):
        w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs[1].default_value = 1.05

    for name, loc, energy in [("Key", (-2.0, -2.6, 2.8), 110.0), ("Fill", (2.4, -1.6, 1.8), 55.0), ("Back", (0.0, 2.8, 2.0), 45.0)]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 2.0
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.43)) - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)

    cam_d = bpy.data.cameras.new("VerifyCam")
    cam = bpy.data.objects.new("VerifyCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam

    center = Vector((0.0, 0.0, 0.43))
    for name, loc, lens in [
        ("01_front",   (0.0, -2.9, 0.45), 60.0),
        ("02_side",    (2.9,  0.0, 0.45), 60.0),
        ("03_back",    (0.0,  2.9, 0.45), 60.0),
        ("04_hero_34", (1.9, -2.3, 0.92), 55.0),
    ]:
        cam.location = Vector(loc)
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = (center - Vector(loc)).to_track_quat("-Z", "Y")
        cam.data.lens = lens
        out_p = os.path.join(PREV_DIR, f"{name}.png")
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)

    # 5th shot: open left door (1-by-1!) + slide right drawer out to verify interior shelf & drawer!
    obj_dl.rotation_euler = (0.0, 0.0, math.radians(-105.0))
    obj_dw_r.location = Vector((0.0, -0.26, 0.0))
    cam.location = Vector((1.7, -2.2, 0.96))
    cam.rotation_quaternion = (center - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 52.0
    out_open = os.path.join(PREV_DIR, "05_interactive_open.png")
    scene.render.filepath = out_open
    bpy.ops.render.render(write_still=True)
    print(f"Rendered interactive open verification -> {out_open}")
    obj_dl.rotation_euler = (0.0, 0.0, 0.0)
    obj_dw_r.location = Vector((0.0, 0.0, 0.0))


if __name__ == "__main__":
    build_bufet()
