r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #10: Rak Dapur / Lemari Piring Kayu Jati 1996.

1996 Javanese walnut-teak two-tier kitchen cabinet / rak piring:
  - Dimensions: 1.100 m W x 0.460 m D x 1.720 m H (pure meters; 1 Roblox stud = 0.28 m)
  - Palette: Dark=#3A261B, Mid=#563B2C, Lite=#684633, Tarnished Brass=#8C7244, Vintage Glass=#CFD8D4

Separated Interactive MeshParts in build/meshes/prop_rak_dapur_1996_high.glb:
  1. rak_body         — True hollow two-tier cabinet shell w/ 4 tapered feet, plinth, flat plank back,
                        recessed side panels, 1 lower interior shelf, mid countertop ledge, 2 upper
                        interior shelves (for plates/bowls/keys/clues), and top overhanging cornice.
  2. rak_door_L       — Lower left hinged paneled wood door (origin on outer left vertical hinge edge).
  3. rak_door_R       — Lower right hinged paneled wood door (origin on outer right vertical hinge edge).
  4. rak_drawer       — Hollow sliding middle drawer w/ twin tarnished brass knobs (slides along -Y).
  5. rak_upper_door_L — Upper left hinged framed-glass door (origin on outer left vertical hinge edge).
  6. rak_upper_door_R — Upper right hinged framed-glass door (origin on outer right vertical hinge edge).

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_rak_dapur_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_rak_dapur_1996")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "prop_rak_dapur_1996_master.blend")

# =============================================================================
# DIMENSIONS (meters)
# =============================================================================
BW = 1.100
BH = BW * 0.5          # 0.550
BD = 0.460
DY = BD * 0.5          # 0.230 (back = +DY, front lower = -DY)
Y_UP_FRONT = -0.180    # Upper cabinet stepped back 5cm for counter lip
H_TOT = 1.720

Z_LEG_TOP = 0.090
Z_PLINTH_TOP = 0.125
Z_LOW_DOOR_TOP = 0.720
Z_DIV_TOP = 0.748
Z_DRAWER_TOP = 0.868
Z_COUNTER_TOP = 0.905
Z_UP_DOOR_TOP = 1.665
Z_FRIEZE_TOP = 1.688
GAP = 0.003


# =============================================================================
# GEOMETRY HELPERS
# =============================================================================
def box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.003, mat_idx=0):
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


def cyl_m(bm, cx, cy, cz, rad, height, segs=10, axis="Z", mat_idx=1):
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
    cyl_m(bm, cx, y_face - 0.011, cz + 0.032, 0.0055, 0.022, segs=8, axis="Y", mat_idx=mat_idx)
    cyl_m(bm, cx, y_face - 0.011, cz - 0.032, 0.0055, 0.022, segs=8, axis="Y", mat_idx=mat_idx)
    cyl_m(bm, cx, y_face - 0.022, cz, 0.006, 0.078, segs=8, axis="Z", mat_idx=mat_idx)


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
# MATERIALS (1996 Javanese Walnut-Teak + Tarnished Brass + Vintage Glass)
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
    mp.inputs["Scale"].default_value = (11.0, 11.0, 3.2)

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
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#3A261B")
    el_mid = ramp.color_ramp.elements.new(0.55)
    el_mid.color = kl.hex_to_linear("#563B2C")
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = kl.hex_to_linear("#684633")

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
    m = bpy.data.materials.new("rak_brass_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#8C7244")
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#8C7244")
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.44
    return m


def make_glass_material():
    m = bpy.data.materials.new("rak_glass_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#CFD8D4")
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#CFD8D4")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.08
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = 0.25
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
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
# BUILD RAK DAPUR / LEMARI PIRING 1996 (6 INTERACTIVE MESHPARTS)
# =============================================================================
def build_rak_dapur():
    kl.reset_scene()
    teak_mat = make_teak_material()
    brass_mat = make_brass_material()
    glass_mat = make_glass_material()
    mats_solid = [teak_mat, brass_mat]
    mats_glass = [teak_mat, brass_mat, glass_mat]

    # -------------------------------------------------------------------------
    # 1. RAK BODY (Hollow Lower + Upper Cabinet Shell + 3 Interior Shelves)
    # -------------------------------------------------------------------------
    bm_body = bmesh.new()
    wall_t = 0.038

    # 4 Tapered Corner Feet (Z: 0 -> 0.090m) + lower apron rails
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            add_tapered_foot(bm_body, sx * (BH - 0.042), sy * (DY - 0.042), 0.0, Z_LEG_TOP, 0.070, 0.070, 0.048, 0.048, 0)
    box_m(bm_body, -BH + 0.07, BH - 0.07, -DY + 0.014, -DY + 0.046, 0.048, Z_LEG_TOP - GAP, bevel_m=0.002, mat_idx=0)
    box_m(bm_body, -BH + 0.07, BH - 0.07,  DY - 0.046,  DY - 0.014, 0.048, Z_LEG_TOP - GAP, bevel_m=0.002, mat_idx=0)
    for sx in (-1.0, 1.0):
        x0, x1 = (BH - 0.046, BH - 0.014) if sx > 0 else (-BH + 0.014, -BH + 0.046)
        box_m(bm_body, x0, x1, -DY + 0.07, DY - 0.07, 0.048, Z_LEG_TOP - GAP, bevel_m=0.002, mat_idx=0)

    # Lower base plinth molding (Z: 0.090 -> 0.125m; flush at back)
    box_m(bm_body, -BH - 0.014, BH + 0.014, -DY - 0.014, DY, Z_LEG_TOP, Z_PLINTH_TOP, bevel_m=0.003, mat_idx=0)

    # Lower cabinet interior floor
    box_m(bm_body, -BH + wall_t, BH - wall_t, -DY + 0.004, DY - 0.028, Z_PLINTH_TOP + GAP, Z_PLINTH_TOP + 0.026, bevel_m=0.002, mat_idx=0)

    # Flat back plank wall (4 vertical planks, full height Z_PLINTH_TOP -> Z_FRIEZE_TOP)
    pw = (BW - wall_t * 2) / 4.0
    for i in range(4):
        px0 = -BH + wall_t + i * pw + 0.002
        px1 = -BH + wall_t + (i + 1) * pw - 0.002
        box_m(bm_body, px0, px1, DY - 0.026, DY, Z_PLINTH_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)

    # Lower side walls + recessed side panels + front outer stiles (Z_PLINTH_TOP -> Z_COUNTER_TOP)
    for sx in (-1.0, 1.0):
        ix0, ix1 = (BH - wall_t, BH - 0.010) if sx > 0 else (-BH + 0.010, -BH + wall_t)
        box_m(bm_body, ix0, ix1, -DY, DY, Z_PLINTH_TOP + GAP, Z_COUNTER_TOP - 0.036, bevel_m=0.002, mat_idx=0)
        # Raised side frame stiles & rails
        ox0, ox1 = (BH - 0.009, BH + 0.004) if sx > 0 else (-BH - 0.004, -BH + 0.009)
        box_m(bm_body, ox0, ox1, -DY, -DY + 0.056, Z_PLINTH_TOP + GAP, Z_COUNTER_TOP - 0.036, bevel_m=0.002, mat_idx=0)
        box_m(bm_body, ox0, ox1, DY - 0.056, DY, Z_PLINTH_TOP + GAP, Z_COUNTER_TOP - 0.036, bevel_m=0.002, mat_idx=0)
        box_m(bm_body, ox0, ox1, -DY + 0.058, DY - 0.058, Z_PLINTH_TOP + GAP, Z_PLINTH_TOP + 0.058, bevel_m=0.002, mat_idx=0)
        box_m(bm_body, ox0, ox1, -DY + 0.058, DY - 0.058, Z_COUNTER_TOP - 0.094, Z_COUNTER_TOP - 0.036, bevel_m=0.002, mat_idx=0)
        # Front vertical outer stiles flanking lower doors & drawer
        fx0, fx1 = (BH - 0.056, BH) if sx > 0 else (-BH, -BH + 0.056)
        box_m(bm_body, fx0, fx1, -DY - 0.002, -DY + 0.038, Z_PLINTH_TOP + GAP, Z_COUNTER_TOP - 0.036, bevel_m=0.002, mat_idx=0)

    # Mid horizontal divider shelf separating lower doors from drawer bay
    box_m(bm_body, -BH + wall_t + GAP, BH - wall_t - GAP, -DY + 0.002, DY - 0.028, Z_LOW_DOOR_TOP, Z_DIV_TOP, bevel_m=0.002, mat_idx=0)

    # Lower cabinet interior shelf (rak)
    box_m(bm_body, -BH + wall_t + GAP, BH - wall_t - GAP, -DY + 0.040, DY - 0.028, 0.410, 0.434, bevel_m=0.002, mat_idx=0)

    # Mid countertop ledge (Z: 0.868 -> 0.905; flush at back)
    box_m(bm_body, -BH - 0.018, BH + 0.018, -DY - 0.018, DY, Z_DRAWER_TOP + GAP, Z_COUNTER_TOP, bevel_m=0.004, mat_idx=0)

    # Upper cabinet side walls + raised side frame + front outer stiles (Z_COUNTER_TOP -> Z_FRIEZE_TOP)
    for sx in (-1.0, 1.0):
        ix0, ix1 = (BH - wall_t, BH - 0.010) if sx > 0 else (-BH + 0.010, -BH + wall_t)
        box_m(bm_body, ix0, ix1, Y_UP_FRONT, DY, Z_COUNTER_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)
        ox0, ox1 = (BH - 0.009, BH + 0.004) if sx > 0 else (-BH - 0.004, -BH + 0.009)
        box_m(bm_body, ox0, ox1, Y_UP_FRONT, Y_UP_FRONT + 0.052, Z_COUNTER_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)
        box_m(bm_body, ox0, ox1, DY - 0.052, DY, Z_COUNTER_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)
        box_m(bm_body, ox0, ox1, Y_UP_FRONT + 0.054, DY - 0.054, Z_COUNTER_TOP + GAP, Z_COUNTER_TOP + 0.054, bevel_m=0.002, mat_idx=0)
        box_m(bm_body, ox0, ox1, Y_UP_FRONT + 0.054, DY - 0.054, Z_FRIEZE_TOP - 0.054, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)
        # Front vertical outer stiles flanking upper glass doors
        fx0, fx1 = (BH - 0.056, BH) if sx > 0 else (-BH, -BH + 0.056)
        box_m(bm_body, fx0, fx1, Y_UP_FRONT - 0.002, Y_UP_FRONT + 0.038, Z_COUNTER_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)

    # 2 Upper interior shelves (rak) for plates/bowls/keys/clues
    box_m(bm_body, -BH + wall_t + GAP, BH - wall_t - GAP, Y_UP_FRONT + 0.040, DY - 0.028, 1.145, 1.169, bevel_m=0.002, mat_idx=0)
    box_m(bm_body, -BH + wall_t + GAP, BH - wall_t - GAP, Y_UP_FRONT + 0.040, DY - 0.028, 1.400, 1.424, bevel_m=0.002, mat_idx=0)

    # Upper frieze trim + thick beveled overhanging top cornice (flush at back!)
    box_m(bm_body, -BH - 0.010, BH + 0.010, Y_UP_FRONT - 0.010, DY, Z_UP_DOOR_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)
    box_m(bm_body, -BH - 0.028, BH + 0.028, Y_UP_FRONT - 0.026, DY, Z_FRIEZE_TOP + GAP, H_TOT, bevel_m=0.004, mat_idx=0)

    # -------------------------------------------------------------------------
    # 2. HOLLOW SLIDING MIDDLE DRAWER (rak_drawer)
    # -------------------------------------------------------------------------
    bm_dw = bmesh.new()
    dw_x0, dw_x1 = -BH + 0.060, BH - 0.060
    cz_dw = (Z_DIV_TOP + Z_DRAWER_TOP) * 0.5
    # Beveled front face plate + 2 symmetrical tarnished brass knobs
    box_m(bm_dw, dw_x0, dw_x1, -DY - 0.014, -DY + 0.014, Z_DIV_TOP + 0.005, Z_DRAWER_TOP - 0.005, bevel_m=0.003, mat_idx=0)
    for kx in (-0.240, 0.240):
        cyl_m(bm_dw, kx, -DY - 0.026, cz_dw, 0.015, 0.020, segs=10, axis="Y", mat_idx=1)
    # Hollow 4-sided wooden drawer box
    ix0, ix1 = dw_x0 + 0.010, dw_x1 - 0.010
    iy0, iy1 = -DY + 0.016, DY - 0.044
    iz0, iz1 = Z_DIV_TOP + 0.010, Z_DRAWER_TOP - 0.014
    box_m(bm_dw, ix0, ix1, iy0, iy1, iz0, iz0 + 0.013, bevel_m=0.002, mat_idx=0)
    box_m(bm_dw, ix0, ix0 + 0.015, iy0, iy1, iz0 + 0.015, iz1, bevel_m=0.002, mat_idx=0)
    box_m(bm_dw, ix1 - 0.015, ix1, iy0, iy1, iz0 + 0.015, iz1, bevel_m=0.002, mat_idx=0)
    box_m(bm_dw, ix0 + 0.017, ix1 - 0.017, iy1 - 0.015, iy1, iz0 + 0.015, iz1, bevel_m=0.002, mat_idx=0)

    # -------------------------------------------------------------------------
    # 3 & 4. LOWER HINGED PANELED WOOD DOORS (rak_door_L / rak_door_R)
    # -------------------------------------------------------------------------
    door_w = 0.494
    low_door_h = Z_LOW_DOOR_TOP - Z_PLINTH_TOP - 0.006  # 0.589 m
    dt = 0.028
    sw = 0.056

    def build_lower_door(is_left):
        bm_dr = bmesh.new()
        if is_left:
            x0, x1 = 0.002, door_w - 0.002
            hx, px = 0.0, door_w - 0.032
        else:
            x0, x1 = -door_w + 0.002, -0.002
            hx, px = 0.0, -door_w + 0.032
        # Stiles & rails
        box_m(bm_dr, x0, x0 + sw, -dt * 0.5, dt * 0.5, 0.003, low_door_h, bevel_m=0.002, mat_idx=0)
        box_m(bm_dr, x1 - sw, x1, -dt * 0.5, dt * 0.5, 0.003, low_door_h, bevel_m=0.002, mat_idx=0)
        box_m(bm_dr, x0 + sw + GAP, x1 - sw - GAP, -dt * 0.5, dt * 0.5, 0.003, 0.058, bevel_m=0.002, mat_idx=0)
        box_m(bm_dr, x0 + sw + GAP, x1 - sw - GAP, -dt * 0.5, dt * 0.5, low_door_h - 0.058, low_door_h, bevel_m=0.002, mat_idx=0)
        # Recessed beveled center wood panel
        box_m(bm_dr, x0 + sw - 0.004, x1 - sw + 0.004, -0.005, 0.010, 0.054, low_door_h - 0.054, bevel_m=0.004, mat_idx=0)
        # 2 Brass barrel hinges along hinge axis X=0
        for hz in (0.095, low_door_h - 0.095):
            cyl_m(bm_dr, hx, -dt * 0.5 - 0.004, hz, 0.007, 0.050, segs=8, axis="Z", mat_idx=1)
        # Tarnished brass pull handle
        add_brass_pull_handle(bm_dr, px, -dt * 0.5, low_door_h * 0.62, mat_idx=1)
        return bm_dr

    bm_dl = build_lower_door(is_left=True)
    bm_dr = build_lower_door(is_left=False)

    # -------------------------------------------------------------------------
    # 5 & 6. UPPER HINGED FRAMED-GLASS DOORS (rak_upper_door_L / _R)
    # -------------------------------------------------------------------------
    up_door_h = Z_UP_DOOR_TOP - Z_COUNTER_TOP - 0.006  # 0.754 m
    muntin_z = up_door_h * 0.50

    def build_upper_glass_door(is_left):
        bm_ug = bmesh.new()
        if is_left:
            x0, x1 = 0.002, door_w - 0.002
            hx, px = 0.0, door_w - 0.032
        else:
            x0, x1 = -door_w + 0.002, -0.002
            hx, px = 0.0, -door_w + 0.032
        # Wooden stiles & rails
        box_m(bm_ug, x0, x0 + sw, -dt * 0.5, dt * 0.5, 0.003, up_door_h, bevel_m=0.002, mat_idx=0)
        box_m(bm_ug, x1 - sw, x1, -dt * 0.5, dt * 0.5, 0.003, up_door_h, bevel_m=0.002, mat_idx=0)
        box_m(bm_ug, x0 + sw + GAP, x1 - sw - GAP, -dt * 0.5, dt * 0.5, 0.003, 0.058, bevel_m=0.002, mat_idx=0)
        box_m(bm_ug, x0 + sw + GAP, x1 - sw - GAP, -dt * 0.5, dt * 0.5, up_door_h - 0.058, up_door_h, bevel_m=0.002, mat_idx=0)
        # Center horizontal wooden muntin bar
        box_m(bm_ug, x0 + sw + GAP, x1 - sw - GAP, -dt * 0.42, dt * 0.42, muntin_z - 0.015, muntin_z + 0.015, bevel_m=0.002, mat_idx=0)
        # Two clear vintage glass panes (closed solid thin boxes seated inside frame)
        box_m(bm_ug, x0 + sw - 0.003, x1 - sw + 0.003, -0.004, 0.004, 0.055, muntin_z - 0.013, bevel_m=0.0, mat_idx=2)
        box_m(bm_ug, x0 + sw - 0.003, x1 - sw + 0.003, -0.004, 0.004, muntin_z + 0.013, up_door_h - 0.055, bevel_m=0.0, mat_idx=2)
        # 2 Brass barrel hinges along hinge axis X=0
        for hz in (0.110, up_door_h - 0.110):
            cyl_m(bm_ug, hx, -dt * 0.5 - 0.004, hz, 0.007, 0.050, segs=8, axis="Z", mat_idx=1)
        # Tarnished brass pull handle
        add_brass_pull_handle(bm_ug, px, -dt * 0.5, up_door_h * 0.36, mat_idx=1)
        return bm_ug

    bm_ug_l = build_upper_glass_door(is_left=True)
    bm_ug_r = build_upper_glass_door(is_left=False)

    obj_body = finalize_part("rak_body", bm_body, mats_solid, (0.0, 0.0, 0.0))
    obj_dw = finalize_part("rak_drawer", bm_dw, mats_solid, (0.0, 0.0, 0.0))
    obj_dl = finalize_part("rak_door_L", bm_dl, mats_solid, (-BH + 0.056, -DY + 0.008, Z_PLINTH_TOP))
    obj_dr = finalize_part("rak_door_R", bm_dr, mats_solid, (+BH - 0.056, -DY + 0.008, Z_PLINTH_TOP))
    obj_ug_l = finalize_part("rak_upper_door_L", bm_ug_l, mats_glass, (-BH + 0.056, Y_UP_FRONT + 0.008, Z_COUNTER_TOP))
    obj_ug_r = finalize_part("rak_upper_door_R", bm_ug_r, mats_glass, (+BH - 0.056, Y_UP_FRONT + 0.008, Z_COUNTER_TOP))
    parts = [obj_body, obj_dw, obj_dl, obj_dr, obj_ug_l, obj_ug_r]

    # Shared non-overlapping Smart UV pack into 1 atlas for all 6 parts
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_body
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")

    print("\n=== PROP RAK DAPUR 1996 VALIDATION ===")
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
        print(f"  [PASS] {o.name:18s} | tris={tr:4d} | islands={isl:2d} | non_man={nm} | inv_isl={inv} | uv={len(o.data.uv_layers)>0}")
        assert nm == 0 and inv == 0
    print(f"TOTAL TRIS across 6 MeshParts: {tot}")
    assert tot <= 5000, f"Total tris {tot} exceeds 5000 cap!"

    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(PREV_DIR)

    col_p, rough_p, norm_p = bake_shared_pbr(parts, res=1024, samples=18)
    baked_mat = build_baked_material(col_p, rough_p, norm_p)

    for o in parts:
        has_glass = any(f.material_index == 2 for f in o.data.polygons)
        if has_glass:
            for f in o.data.polygons:
                f.material_index = 1 if f.material_index == 2 else 0
            o.data.materials.clear()
            o.data.materials.append(baked_mat)
            o.data.materials.append(glass_mat)
        else:
            for f in o.data.polygons:
                f.material_index = 0
            o.data.materials.clear()
            o.data.materials.append(baked_mat)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_body
    glb_path = os.path.join(MESH_DIR, "prop_rak_dapur_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path, export_format="GLB", use_selection=True,
        export_apply=False, export_materials="EXPORT",
    )
    print(f"Exported Roblox-ready GLB -> {glb_path}")
    render_verification(obj_dl, obj_dr, obj_dw, obj_ug_l, obj_ug_r)


def bake_shared_pbr(parts, res=1024, samples=18):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 10

    def _bake(suffix, btype, cs, pfilter=None):
        img_name = f"prop_rak_dapur_1996_{suffix}"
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
    m = bpy.data.materials.new("prop_rak_dapur_1996_baked")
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


def render_verification(obj_dl, obj_dr, obj_dw, obj_ug_l, obj_ug_r):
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

    center = Vector((0.0, 0.0, 0.86))
    for name, loc, energy in [("Key", (-2.2, -3.0, 2.8), 140.0), ("Fill", (2.6, -2.0, 1.8), 75.0), ("Back", (0.0, 3.0, 2.2), 60.0)]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 2.4
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (center - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)

    cam_d = bpy.data.cameras.new("VerifyCam")
    cam = bpy.data.objects.new("VerifyCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # 1. Closed 3/4 Hero Preview
    cam.location = Vector((1.75, -2.45, 1.28))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (center - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 45.0
    out_closed = os.path.join(PREV_DIR, "01_closed_hero.png")
    scene.render.filepath = out_closed
    bpy.ops.render.render(write_still=True)
    print(f"Rendered closed hero preview -> {out_closed}")

    # 2. Interactive Open Preview (doors ajar + drawer open to verify pivot origins & interior shelves)
    obj_dl.rotation_euler = (0.0, 0.0, math.radians(-100.0))
    obj_dr.rotation_euler = (0.0, 0.0, math.radians(55.0))
    obj_dw.location = Vector((0.0, -0.24, 0.0))
    obj_ug_l.rotation_euler = (0.0, 0.0, math.radians(-95.0))
    obj_ug_r.rotation_euler = (0.0, 0.0, math.radians(60.0))
    cam.location = Vector((1.85, -2.55, 1.32))
    cam.rotation_quaternion = (center - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 45.0
    out_open = os.path.join(PREV_DIR, "02_interactive_open.png")
    scene.render.filepath = out_open
    bpy.ops.render.render(write_still=True)
    print(f"Rendered interactive open preview -> {out_open}")

    # Restore closed state
    obj_dl.rotation_euler = (0.0, 0.0, 0.0)
    obj_dr.rotation_euler = (0.0, 0.0, 0.0)
    obj_dw.location = Vector((0.0, 0.0, 0.0))
    obj_ug_l.rotation_euler = (0.0, 0.0, 0.0)
    obj_ug_r.rotation_euler = (0.0, 0.0, 0.0)


if __name__ == "__main__":
    build_rak_dapur()
