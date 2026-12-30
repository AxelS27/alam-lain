r"""Desa Jagad Liya (1996) — D05 Kandang Ternak & Gudang Kayu
Steam-Quality Enterable 1996 Rural Central Java Livestock Shed & Wood Storehouse — Cycles PBR + GLB Export

Matches live gray-box D05_KandangTernak footprint (rotY=22° in Studio, +Z up in Blender, Front = -Y):
  - Scale: 1 Roblox stud = 0.28 m | Blender +Z up | Front = -Y (faces +Z in Roblox after glTF import)
  - Footprint: 24W x 16D studs (X: -12.0..+12.0, Y: -8.0..+8.0)
  - Base Plinth: Low mossy packed-stone/concrete perimeter curb (DECK_Z = 0.80) + front stone threshold step
  - Walls: WALL_H = 8.40 studs (WALL_TOP = 9.20); solid weathered planks on rear storage wall & lower dado,
           authentic open-air horizontal slatted livestock paddock rails on upper front/side bays
  - Roof: Low pitched gable corrugated tin (seng) roof (EAVE_Z = 8.95 at Y = ±9.85, RIDGE_Z = 14.10)
          with 2 overlapped sheet rows, 3D corrugation ribs running down-slope along Y, ridge cap (bubungan),
          exposed rustic timber rafters (usuk), purlins (gording), and 3 collar/king-post trusses (ZERO roof poke!)
  - Interior (Enterable open-plan stealth/cover shed):
      * Wide open front doorway: 5.20W x 7.60H clear opening (X: -2.60..+2.60, Z: 0.80..8.40, NO baked door!)
      * Built-in wooden livestock feed trough (palungan) along East-Rear wall
      * 1 low rustic divider fence splitting East livestock stall & West wood/storage stall
      * Dry timber corner rack for stacked firewood logs & 2 leaning rustic farm tools (cangkul & rake)
  - Convex-split MeshParts (6 objects):
      d05_plinth_floor, d05_posts_frame, d05_walls_slats, d05_int_trough_divider,
      d05_roof_trusses, d05_roof_seng

Run headless (4-thread hygiene for parallel jobs):
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/d05_kandang_ternak.py -- --bake
"""

import json
import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "d05_kandang_ternak")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "d05_kandang_ternak")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "d05_kandang_ternak_master.blend")
GLB_OUT = os.path.join(MESH_DIR, "d05_kandang_ternak.glb")
META_OUT = os.path.join(ROOT_DIR, "build", "d05_kandang_ternak_meta.json")

# Thread hygiene (4 parallel Blender processes on 16-thread / 15.3 GB machine)
FIXED_THREADS = 4

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (Roblox Studs; 1 stud = 0.28 m; +Z up; Front = -Y)
# =============================================================================
DECK_Z = 0.80
WALL_H = 8.40
WALL_TOP = DECK_Z + WALL_H        # 9.20

# Outer building wall envelope: 24W x 16D studs
X0, X1 = -12.0, 12.0
Y0, Y1 = -8.0, 8.0
WX_L, WX_R = -11.70, 11.70        # Side wall centerlines (outer wall face ~ ±12.0)
WY_F, WY_B = -7.70, 7.70          # Front/back wall centerlines (outer wall face ~ ±8.0)
WALL_T = 0.56                     # Nominal solid wall plank/stud envelope

# Wide open front doorway (NO baked door!)
DOOR_X = 0.0
DOOR_W = 5.20                     # X: -2.60 .. +2.60
DOOR_H = 7.60                     # Z: 0.80 .. 8.40

# Solid wainscot top height (above this, front & side paddock bays switch to open horizontal slats)
DADO_Z = 4.25
# Rear wood-storage zone stays solid all the way to WALL_TOP on side walls
STORE_Y_SPLIT = 2.40

# Low pitched gable corrugated tin (seng) roof (ridge along X at Y = 0.0)
ROOF_OH_X = 1.65
ROOF_OH_Y = 1.85
R_EX0, R_EX1 = X0 - ROOF_OH_X, X1 + ROOF_OH_X   # -13.65 .. +13.65 (27.30W)
R_EY0, R_EY1 = Y0 - ROOF_OH_Y, Y1 + ROOF_OH_Y   #  -9.85 ..  +9.85 (19.70D)
R_EAVE_Z = 8.95
R_RIDGE_Z = 14.10                 # Ridge cap top ~14.42 studs (low grounded shed!)
R_THICK = 0.14                    # Base tin sheet plate thickness
ROOF_SLOPE = (R_RIDGE_Z - R_EAVE_Z) / R_EY1     # ~0.52284 (27.6°)
ROOF_COS = math.cos(math.atan(ROOF_SLOPE))      # ~0.8861

# Stall divider position (splits wide West wood/tool stall and East livestock feeding stall)
DIV_X = 1.80
DIV_Y0, DIV_Y1 = 0.10, 7.36       # Leaves 7.26-stud deep front cross-aisle behind doorway!


def roof_top_z(y: float) -> float:
    """Exact top surface Z of the gable base tin sheet at Y."""
    t = min(1.0, abs(y) / R_EY1)
    return R_RIDGE_Z - (R_RIDGE_Z - R_EAVE_Z) * t


def roof_bot_z(y: float) -> float:
    """Exact underside Z of the gable base tin sheet at Y."""
    return roof_top_z(y) - R_THICK


# =============================================================================
# CLOSED-SOLID GEOMETRY PRIMITIVES (Zero Z-Fighting, Outward Normals)
# =============================================================================
def set_threads(scene):
    scene.render.threads_mode = "FIXED"
    scene.render.threads = FIXED_THREADS


def add_box(bm, x0, x1, y0, y1, z0, z1, mat_idx=0):
    if x1 <= x0 + 1e-4 or y1 <= y0 + 1e-4 or z1 <= z0 + 1e-4:
        return []
    cx = (x0 + x1) * 0.5 * STUD
    cy = (y0 + y1) * 0.5 * STUD
    cz = (z0 + z1) * 0.5 * STUD
    sx = (x1 - x0) * STUD
    sy = (y1 - y0) * STUD
    sz = (z1 - z0) * STUD
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    bmesh.ops.transform(
        bm,
        matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0)),
        verts=verts,
    )
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
    return verts


def add_frustum(bm, cx, cy, z0, z1, r0x, r0y, r1x, r1y, mat_idx=0):
    pts = [
        ((cx - r0x) * STUD, (cy - r0y) * STUD, z0 * STUD),
        ((cx + r0x) * STUD, (cy - r0y) * STUD, z0 * STUD),
        ((cx + r0x) * STUD, (cy + r0y) * STUD, z0 * STUD),
        ((cx - r0x) * STUD, (cy + r0y) * STUD, z0 * STUD),
        ((cx - r1x) * STUD, (cy - r1y) * STUD, z1 * STUD),
        ((cx + r1x) * STUD, (cy - r1y) * STUD, z1 * STUD),
        ((cx + r1x) * STUD, (cy + r1y) * STUD, z1 * STUD),
        ((cx - r1x) * STUD, (cy + r1y) * STUD, z1 * STUD),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        f = bm.faces.new([vs[i] for i in fi])
        f.material_index = mat_idx


def add_beam(bm, p0, p1, thick, height, mat_idx=0):
    """Exact point-to-point closed-solid beam (cannot reverse or flip!)."""
    v0 = Vector(p0) * STUD
    v1 = Vector(p1) * STUD
    dv = v1 - v0
    length = dv.length
    if length < 1e-4:
        return
    z_axis = dv.normalized()
    up_ref = Vector((0, 0, 1)) if abs(z_axis.z) < 0.95 else Vector((1, 0, 0))
    x_axis = up_ref.cross(z_axis).normalized()
    y_axis = z_axis.cross(x_axis).normalized()
    rot = Matrix((
        (x_axis.x, y_axis.x, z_axis.x, 0),
        (x_axis.y, y_axis.y, z_axis.y, 0),
        (x_axis.z, y_axis.z, z_axis.z, 0),
        (0, 0, 0, 1),
    ))
    mid = (v0 + v1) * 0.5
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    bmesh.ops.transform(
        bm,
        matrix=Matrix.Translation(mid) @ rot @ Matrix.Diagonal((thick * STUD, height * STUD, length, 1.0)),
        verts=verts,
    )
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx


def add_quad_slab(bm, p0, p1, p2, p3, thick, mat_idx):
    """Closed-solid sloped roof plate from 4 top corner points in studs (CCW from +Z)."""
    bot = [bm.verts.new((p[0] * STUD, p[1] * STUD, (p[2] - thick) * STUD)) for p in (p0, p1, p2, p3)]
    top = [bm.verts.new((p[0] * STUD, p[1] * STUD, p[2] * STUD)) for p in (p0, p1, p2, p3)]
    for verts in [
        (bot[0], bot[3], bot[2], bot[1]),
        (top[0], top[1], top[2], top[3]),
        (bot[0], bot[1], top[1], top[0]),
        (bot[1], bot[2], top[2], top[1]),
        (bot[2], bot[3], top[3], top[2]),
        (bot[3], bot[0], top[0], top[3]),
    ]:
        f = bm.faces.new(verts)
        f.material_index = mat_idx


def add_poly_prism_x(bm, x0, x1, yz_pts, mat_idx):
    """Closed-solid prism extruded along X from a CCW polygon of (y, z) points in studs."""
    n = len(yz_pts)
    left = [bm.verts.new((x0 * STUD, y * STUD, z * STUD)) for (y, z) in yz_pts]
    right = [bm.verts.new((x1 * STUD, y * STUD, z * STUD)) for (y, z) in yz_pts]
    f_l = bm.faces.new(list(reversed(left)))
    f_l.material_index = mat_idx
    f_r = bm.faces.new(right)
    f_r.material_index = mat_idx
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((left[i], right[i], right[j], left[j]))
        f.material_index = mat_idx


def add_hex_log(bm, p0, p1, r0, r1, segs=6, mat_bark=0, mat_end=1):
    """Closed-solid firewood log with tapered bark sides & pale cut end caps."""
    v0 = Vector(p0) * STUD
    v1 = Vector(p1) * STUD
    dv = v1 - v0
    length = dv.length
    if length < 1e-4:
        return
    z_axis = dv.normalized()
    up_ref = Vector((0, 0, 1)) if abs(z_axis.z) < 0.95 else Vector((1, 0, 0))
    x_axis = up_ref.cross(z_axis).normalized()
    y_axis = z_axis.cross(x_axis).normalized()
    ring0, ring1 = [], []
    for i in range(segs):
        ang = (2.0 * math.pi * i) / segs
        d_vec = x_axis * math.cos(ang) + y_axis * math.sin(ang)
        ring0.append(bm.verts.new(v0 + d_vec * (r0 * STUD)))
        ring1.append(bm.verts.new(v1 + d_vec * (r1 * STUD)))
    f0 = bm.faces.new(list(reversed(ring0)))
    f0.material_index = mat_end
    f1 = bm.faces.new(ring1)
    f1.material_index = mat_end
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
        f.material_index = mat_bark


def add_cyl_beam(bm, p0, p1, radius, segs=8, mat_idx=0):
    add_hex_log(bm, p0, p1, radius, radius, segs=segs, mat_bark=mat_idx, mat_end=mat_idx)


def fix_all_island_normals(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    visited = set()
    for start_f in bm.faces:
        if start_f in visited:
            continue
        island = []
        stack = [start_f]
        visited.add(start_f)
        while stack:
            f = stack.pop()
            island.append(f)
            for e in f.edges:
                for lf in e.link_faces:
                    if lf not in visited:
                        visited.add(lf)
                        stack.append(lf)
        signed_vol = 0.0
        for f in island:
            v0 = f.verts[0].co
            for i in range(1, len(f.verts) - 1):
                v1 = f.verts[i].co
                v2 = f.verts[i + 1].co
                signed_vol += v0.dot(v1.cross(v2)) / 6.0
        if signed_vol < 0.0:
            bmesh.ops.reverse_faces(bm, faces=island)


def finalize_mesh(name, bm, mats, island_margin=0.008):
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for m in mats:
        obj.data.materials.append(m)
    kl.select_only(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=island_margin)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


# =============================================================================
# AUTOMATED COPLANAR Z-FIGHTING AUDIT
# =============================================================================
def audit_coplanar_overlaps(objs, dist_tol=0.004, min_overlap=0.008):
    """Detect same-facing coplanar overlapping triangles across all objects."""
    planes = {}
    for obj in objs:
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        for tri in me.loop_triangles:
            vs = [mw @ me.vertices[vi].co for vi in tri.vertices]
            n = (vs[1] - vs[0]).cross(vs[2] - vs[0])
            area = n.length * 0.5
            if area < 1e-6:
                continue
            n.normalize()
            d = n.dot(vs[0])
            ax = max((abs(n.x), 0), (abs(n.y), 1), (abs(n.z), 2))[1]
            pts2 = [(v[(ax + 1) % 3], v[(ax + 2) % 3]) for v in vs]
            u0, u1 = min(p[0] for p in pts2), max(p[0] for p in pts2)
            v0, v1 = min(p[1] for p in pts2), max(p[1] for p in pts2)
            if (u1 - u0) < min_overlap or (v1 - v0) < min_overlap:
                continue
            key = (round(n.x * 20), round(n.y * 20), round(n.z * 20), round(d / 0.01))
            planes.setdefault(key, []).append((obj.name, n, d, u0, u1, v0, v1, vs))

    hits = []
    seen_pairs = set()
    for key, items in planes.items():
        if len(items) < 2:
            continue
        for i in range(len(items)):
            n1, norm1, d1, u0a, u1a, v0a, v1a, vs1 = items[i]
            for j in range(i + 1, len(items)):
                n2, norm2, d2, u0b, u1b, v0b, v1b, vs2 = items[j]
                if abs(norm1.dot(norm2)) < 0.995 or norm1.dot(norm2) < 0:
                    continue
                if abs(d1 - d2) > dist_tol:
                    continue
                ou = min(u1a, u1b) - max(u0a, u0b)
                ov = min(v1a, v1b) - max(v0a, v0b)
                if ou > min_overlap and ov > min_overlap:
                    if n1 == n2:
                        shared = sum(1 for a in vs1 for b in vs2 if (a - b).length < 1e-4)
                        if shared >= 2:
                            continue
                    pair_key = (min(n1, n2), max(n1, n2), key)
                    if pair_key not in seen_pairs:
                        seen_pairs.add(pair_key)
                        hits.append((
                            n1, n2, round(abs(d1 - d2), 4), round(ou, 3), round(ov, 3),
                            (round(norm1.x, 2), round(norm1.y, 2), round(norm1.z, 2)),
                            round(d1 / STUD, 2),
                        ))
    return hits


# =============================================================================
# GROUNDED 1996 CENTRAL JAVA MATTE PBR MATERIALS (docs/art-style-spec.md)
# =============================================================================
def _clear_and_get_bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def _wall_horiz_coord(nt, tc_obj):
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    n_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], n_sep.inputs["Vector"])
    abs_nx = nt.nodes.new("ShaderNodeMath")
    abs_nx.operation = "ABSOLUTE"
    nt.links.new(n_sep.outputs["X"], abs_nx.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    nt.links.new(abs_nx.outputs["Value"], gt.inputs[0])

    p_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc_obj, p_sep.inputs["Vector"])
    mix_h = nt.nodes.new("ShaderNodeMix")
    mix_h.data_type = "FLOAT"
    nt.links.new(gt.outputs["Value"], mix_h.inputs["Factor"])
    nt.links.new(p_sep.outputs["X"], mix_h.inputs["A"])
    nt.links.new(p_sep.outputs["Y"], mix_h.inputs["B"])

    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mix_h.outputs["Result"], comb.inputs["X"])
    nt.links.new(p_sep.outputs["Z"], comb.inputs["Y"])
    return comb.outputs["Vector"], p_sep.outputs["Z"]


def _wire_ao_mul(nt, color_out, dist_m=0.45, strength=0.36):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = True
    ao.inputs["Distance"].default_value = dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    v = 1.0 - strength
    ramp.color_ramp.elements[0].color = (v, v, v, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(color_out, mul.inputs[6])
    nt.links.new(ramp.outputs["Color"], mul.inputs[7])
    return mul.outputs[2]


def _wire_base_moss(nt, color_out, z_out, z_low_stud=0.0, z_hi_stud=2.2, moss_hex="#505A47", max_fac=0.44):
    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.clamp = True
    map_r.inputs["From Min"].default_value = z_low_stud * STUD
    map_r.inputs["From Max"].default_value = z_hi_stud * STUD
    map_r.inputs["To Min"].default_value = max_fac
    map_r.inputs["To Max"].default_value = 0.0
    nt.links.new(z_out, map_r.inputs["Value"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.8
    n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    mul_f = nt.nodes.new("ShaderNodeMath")
    mul_f.operation = "MULTIPLY"
    nt.links.new(map_r.outputs["Result"], mul_f.inputs[0])
    nt.links.new(n.outputs["Fac"], mul_f.inputs[1])

    mix_m = nt.nodes.new("ShaderNodeMix")
    mix_m.data_type = "RGBA"
    mix_m.inputs["B"].default_value = kl.hex_to_linear(moss_hex)
    nt.links.new(mul_f.outputs["Value"], mix_m.inputs["Factor"])
    nt.links.new(color_out, mix_m.inputs["A"])
    return mix_m.outputs["Result"]


def make_stone_curb_mat(name):
    """Low mossy packed-stone/concrete base curb (#696C67 / #5E645A, matte 0.90-0.96)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    uv_wall, z_out = _wall_horiz_coord(nt, tc.outputs["Object"])

    # Subtle cobble/stone joints along perimeter curb
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 3.2
    nt.links.new(uv_wall, vor.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 4.4
    n.inputs["Detail"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#696C67")
    mix.inputs["B"].default_value = kl.hex_to_linear("#5E645A")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])

    edge_ramp = nt.nodes.new("ShaderNodeValToRGB")
    edge_ramp.color_ramp.elements[0].position = 0.0
    edge_ramp.color_ramp.elements[0].color = (0.48, 0.48, 0.48, 1.0)
    edge_ramp.color_ramp.elements[1].position = 0.08
    edge_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(vor.outputs["Distance"], edge_ramp.inputs["Fac"])

    mul_seam = nt.nodes.new("ShaderNodeMix")
    mul_seam.data_type = "RGBA"
    mul_seam.blend_type = "MULTIPLY"
    mul_seam.inputs["Factor"].default_value = 0.42
    nt.links.new(mix.outputs["Result"], mul_seam.inputs["A"])
    nt.links.new(edge_ramp.outputs["Color"], mul_seam.inputs["B"])

    moss_col = _wire_base_moss(nt, mul_seam.outputs["Result"], z_out, 0.0, 0.95, "#4E5945", 0.46)
    ao_col = _wire_ao_mul(nt, moss_col, 0.42, 0.36)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])

    r_mix = nt.nodes.new("ShaderNodeMix")
    r_mix.data_type = "FLOAT"
    r_mix.inputs["A"].default_value = 0.90
    r_mix.inputs["B"].default_value = 0.96
    nt.links.new(n.outputs["Fac"], r_mix.inputs["Factor"])
    nt.links.new(r_mix.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.44
    bump.inputs["Distance"].default_value = 0.022
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_floor_mat(name):
    """Calm dusty compacted concrete & packed-earth shed floor (low contrast, matte 0.92-0.96)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.0
    n.inputs["Detail"].default_value = 9.0
    n.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    # Slight dusty warm-brown earth patches mixing over old concrete
    n_dust = nt.nodes.new("ShaderNodeTexNoise")
    n_dust.inputs["Scale"].default_value = 0.85
    n_dust.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], n_dust.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#68675F")
    mix.inputs["B"].default_value = kl.hex_to_linear("#56534A")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])

    dust_r = nt.nodes.new("ShaderNodeValToRGB")
    dust_r.color_ramp.elements[0].position = 0.45
    dust_r.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    dust_r.color_ramp.elements[1].position = 0.78
    dust_r.color_ramp.elements[1].color = (0.45, 0.45, 0.45, 1.0)
    nt.links.new(n_dust.outputs["Fac"], dust_r.inputs["Fac"])

    mix_d = nt.nodes.new("ShaderNodeMix")
    mix_d.data_type = "RGBA"
    mix_d.inputs["B"].default_value = kl.hex_to_linear("#5C4D3B")
    nt.links.new(dust_r.outputs["Color"], mix_d.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], mix_d.inputs["A"])

    ao_col = _wire_ao_mul(nt, mix_d.outputs["Result"], 0.65, 0.36)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_teak_post_mat(name, hi="#453528", lo="#2E231A", rough=0.90, moss_low=0.80, moss_hi=2.10):
    """Heavy weathered dark teak framing posts & trusses with subtle damp moss near floor."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    _, z_out = _wall_horiz_coord(nt, tc.outputs["Object"])

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (7.0, 7.0, 2.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 4.6
    n.inputs["Detail"].default_value = 9.0
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(hi)
    mix.inputs["B"].default_value = kl.hex_to_linear(lo)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])

    moss_col = _wire_base_moss(nt, mix.outputs["Result"], z_out, moss_low, moss_hi, "#4E5744", 0.30)
    ao_col = _wire_ao_mul(nt, moss_col, 0.38, 0.36)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.34
    bump.inputs["Distance"].default_value = 0.016
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_plank_wood_mat(name, hi="#5B4836", lo="#3B2E22", vertical=True, rough=0.89, with_moss=True):
    """Weathered plank wood driven by direction-aware wall coordinates (zero stretched X/Y artifacts!)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    uv_wall, z_out = _wall_horiz_coord(nt, tc.outputs["Object"])

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (12.0, 2.0, 12.0) if vertical else (2.0, 12.0, 12.0)
    nt.links.new(uv_wall, mp.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 3.2
    n.inputs["Detail"].default_value = 9.0
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])

    # Gentle tonal variation across broad patches so planks feel weathered organically
    n_var = nt.nodes.new("ShaderNodeTexNoise")
    n_var.inputs["Scale"].default_value = 1.4
    n_var.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], n_var.inputs["Vector"])

    mix_f = nt.nodes.new("ShaderNodeMath")
    mix_f.operation = "MULTIPLY_ADD"
    mix_f.inputs[1].default_value = 0.65
    nt.links.new(n.outputs["Fac"], mix_f.inputs[0])
    nt.links.new(n_var.outputs["Fac"], mix_f.inputs[2])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = kl.hex_to_linear(lo)
    ramp.color_ramp.elements[1].position = 0.92
    ramp.color_ramp.elements[1].color = kl.hex_to_linear(hi)
    nt.links.new(mix_f.outputs["Value"], ramp.inputs["Fac"])

    col = ramp.outputs["Color"]
    if with_moss:
        col = _wire_base_moss(nt, col, z_out, 0.80, 2.40, "#4E5744", 0.34)
    ao_col = _wire_ao_mul(nt, col, 0.40, 0.36)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])

    r_mix = nt.nodes.new("ShaderNodeMix")
    r_mix.data_type = "FLOAT"
    r_mix.inputs["A"].default_value = rough - 0.03
    r_mix.inputs["B"].default_value = min(0.95, rough + 0.05)
    nt.links.new(n.outputs["Fac"], r_mix.inputs["Factor"])
    nt.links.new(r_mix.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.34
    bump.inputs["Distance"].default_value = 0.016
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_log_end_mat(name):
    """Pale dusty split timber end-grain for firewood logs (makes woodpile pop gently in dark shed!)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 8.0
    n.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#82694B")
    mix.inputs["B"].default_value = kl.hex_to_linear("#655038")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.25, 0.32)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.91
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_iron_mat(name):
    """Aged matte-rusty farm tool iron head (cangkul / rake)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 6.0
    n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#4B4A48")
    mix.inputs["B"].default_value = kl.hex_to_linear("#5E4435")
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    bsdf.inputs["Metallic"].default_value = 0.0
    return mat


def make_seng_roof_mat(name):
    """Weathered corrugated tin (seng #767A7C / #878B8D) with down-slope rust streaks (#6D5443) along Y!
    Roughness 0.65 (tin) -> 0.82 (rust), Metalness 0.35 (tin) -> 0.12 (rust)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Directional streaks stretched cleanly down-slope along Y (gable slopes run ±Y!)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (8.5, 1.4, 3.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n_rust = nt.nodes.new("ShaderNodeTexNoise")
    n_rust.inputs["Scale"].default_value = 2.4
    n_rust.inputs["Detail"].default_value = 9.0
    n_rust.inputs["Roughness"].default_value = 0.62
    nt.links.new(mp.outputs["Vector"], n_rust.inputs["Vector"])

    # Slight panel-to-panel tonal variation across X sheets
    n_sheet = nt.nodes.new("ShaderNodeTexNoise")
    n_sheet.inputs["Scale"].default_value = 0.9
    n_sheet.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], n_sheet.inputs["Vector"])

    # Extra rust bias near sheet overlap seam (|Y| ~ 5.1 studs) and bottom eaves (|Y| > 7.8 studs)
    p_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], p_sep.inputs["Vector"])
    abs_y = nt.nodes.new("ShaderNodeMath")
    abs_y.operation = "ABSOLUTE"
    nt.links.new(p_sep.outputs["Y"], abs_y.inputs[0])

    # Eave damp/rust gradient
    eave_mr = nt.nodes.new("ShaderNodeMapRange")
    eave_mr.clamp = True
    eave_mr.inputs["From Min"].default_value = 6.2 * STUD
    eave_mr.inputs["From Max"].default_value = 9.6 * STUD
    eave_mr.inputs["To Min"].default_value = 0.0
    eave_mr.inputs["To Max"].default_value = 0.24
    nt.links.new(abs_y.outputs["Value"], eave_mr.inputs["Value"])

    # Mid-slope lap seam rust band around |Y| = 5.10 studs
    sub_seam = nt.nodes.new("ShaderNodeMath")
    sub_seam.operation = "SUBTRACT"
    sub_seam.inputs[1].default_value = 5.10 * STUD
    nt.links.new(abs_y.outputs["Value"], sub_seam.inputs[0])
    abs_seam = nt.nodes.new("ShaderNodeMath")
    abs_seam.operation = "ABSOLUTE"
    nt.links.new(sub_seam.outputs["Value"], abs_seam.inputs[0])
    seam_mr = nt.nodes.new("ShaderNodeMapRange")
    seam_mr.clamp = True
    seam_mr.inputs["From Min"].default_value = 0.0
    seam_mr.inputs["From Max"].default_value = 1.15 * STUD
    seam_mr.inputs["To Min"].default_value = 0.22
    seam_mr.inputs["To Max"].default_value = 0.0
    nt.links.new(abs_seam.outputs["Value"], seam_mr.inputs["Value"])

    # Multiply lap-seam + eave rust masks by uneven X-stretched noise so rust patches organically (not a straight stripe!)
    mp_patch = nt.nodes.new("ShaderNodeMapping")
    mp_patch.inputs["Scale"].default_value = (3.8, 0.85, 2.0)
    nt.links.new(tc.outputs["Object"], mp_patch.inputs["Vector"])
    n_patch = nt.nodes.new("ShaderNodeTexNoise")
    n_patch.inputs["Scale"].default_value = 1.8
    n_patch.inputs["Detail"].default_value = 4.0
    nt.links.new(mp_patch.outputs["Vector"], n_patch.inputs["Vector"])
    patch_r = nt.nodes.new("ShaderNodeValToRGB")
    patch_r.color_ramp.elements[0].position = 0.34
    patch_r.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    patch_r.color_ramp.elements[1].position = 0.72
    patch_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(n_patch.outputs["Fac"], patch_r.inputs["Fac"])

    add_bias = nt.nodes.new("ShaderNodeMath")
    add_bias.operation = "ADD"
    nt.links.new(eave_mr.outputs["Result"], add_bias.inputs[0])
    nt.links.new(seam_mr.outputs["Result"], add_bias.inputs[1])

    mul_bias = nt.nodes.new("ShaderNodeMath")
    mul_bias.operation = "MULTIPLY"
    nt.links.new(add_bias.outputs["Value"], mul_bias.inputs[0])
    nt.links.new(patch_r.outputs["Color"], mul_bias.inputs[1])

    add_rust = nt.nodes.new("ShaderNodeMath")
    add_rust.operation = "ADD"
    nt.links.new(n_rust.outputs["Fac"], add_rust.inputs[0])
    nt.links.new(mul_bias.outputs["Value"], add_rust.inputs[1])

    r_fac = nt.nodes.new("ShaderNodeValToRGB")
    r_fac.color_ramp.elements[0].position = 0.57
    r_fac.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_fac.color_ramp.elements[1].position = 0.80
    r_fac.color_ramp.elements[1].color = (0.76, 0.76, 0.76, 1.0)
    nt.links.new(add_rust.outputs["Value"], r_fac.inputs["Fac"])

    mix_tin = nt.nodes.new("ShaderNodeMix")
    mix_tin.data_type = "RGBA"
    mix_tin.inputs["A"].default_value = kl.hex_to_linear("#767A7C")
    mix_tin.inputs["B"].default_value = kl.hex_to_linear("#878B8D")
    nt.links.new(n_sheet.outputs["Fac"], mix_tin.inputs["Factor"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = kl.hex_to_linear("#6D5443")
    nt.links.new(r_fac.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(mix_tin.outputs["Result"], mix.inputs["A"])

    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.35, 0.30)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])

    # Roughness: 0.65 tin -> 0.82 rust
    mix_r = nt.nodes.new("ShaderNodeMix")
    mix_r.data_type = "FLOAT"
    mix_r.inputs["A"].default_value = 0.65
    mix_r.inputs["B"].default_value = 0.82
    nt.links.new(r_fac.outputs["Color"], mix_r.inputs["Factor"])
    nt.links.new(mix_r.outputs["Result"], bsdf.inputs["Roughness"])

    # Metalness: 0.35 tin -> 0.10 rust
    mix_m = nt.nodes.new("ShaderNodeMix")
    mix_m.data_type = "FLOAT"
    mix_m.inputs["A"].default_value = 0.35
    mix_m.inputs["B"].default_value = 0.10
    nt.links.new(r_fac.outputs["Color"], mix_m.inputs["Factor"])
    nt.links.new(mix_m.outputs["Result"], bsdf.inputs["Metallic"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.24
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(add_rust.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_materials():
    defs = [
        ("stone",      lambda: make_stone_curb_mat("D05_MossyStoneCurb")),
        ("floor",      lambda: make_floor_mat("D05_ShedFloor")),
        ("teak",       lambda: make_teak_post_mat("D05_DarkTeak", "#453528", "#2E231A", 0.90)),
        ("plank_v",    lambda: make_plank_wood_mat("D05_PlankVert", "#554332", "#3B2E22", vertical=True, rough=0.90)),
        ("plank_alt",  lambda: make_plank_wood_mat("D05_PlankAlt", "#4C3B2C", "#35291E", vertical=True, rough=0.92)),
        ("slat_h",     lambda: make_plank_wood_mat("D05_SlatHoriz", "#5E4A38", "#3E3024", vertical=False, rough=0.89, with_moss=False)),
        ("trough",     lambda: make_plank_wood_mat("D05_TroughWood", "#634E3B", "#423326", vertical=False, rough=0.90, with_moss=False)),
        ("log_bark",   lambda: make_plank_wood_mat("D05_LogBark", "#4A3828", "#312419", vertical=False, rough=0.93, with_moss=False)),
        ("log_end",    lambda: make_log_end_mat("D05_LogEnd")),
        ("iron",       lambda: make_iron_mat("D05_RustIron")),
        ("seng",       lambda: make_seng_roof_mat("D05_SengRoof")),
    ]
    mats = []
    mi = {}
    for idx, (k, fn) in enumerate(defs):
        mats.append(fn())
        mi[k] = idx
    return mats, mi


# =============================================================================
# 6 SEPARATED CONVEX-SPLIT ARCHITECTURAL MESHES
# =============================================================================
def build_plinth_floor(mats, mi):
    """Low mossy packed-stone/concrete base plinth (DECK_Z = 0.80) + front threshold step apron."""
    bm = bmesh.new()
    # 1. Perimeter stone/concrete foundation curb (slightly wider than walls: 24.70 x 16.70)
    add_box(bm, X0 - 0.35, X1 + 0.35, Y0 - 0.35, Y1 + 0.35, 0.0, 0.52, mi["stone"])
    # 2. Compacted dusty concrete/packed-stone floor slab (inset X/Y by 0.16, bottom nested inside base at Z=0.48 -> ZERO Z-fight!)
    add_box(bm, X0 - 0.19, X1 + 0.19, Y0 - 0.19, Y1 + 0.19, 0.48, DECK_Z, mi["floor"])
    # 3. Low mossy perimeter curb lip blocks flanking the front doorway (bottom nested at Z=0.48 -> ZERO Z-fight!)
    for (lx0, lx1) in [(X0 - 0.32, -2.65), (2.65, X1 + 0.32)]:
        add_box(bm, lx0, lx1, Y0 - 0.32, Y0 - 0.14, 0.48, DECK_Z + 0.14, mi["stone"])
    # Side & rear curb edge caps
    add_box(bm, X0 - 0.32, X1 + 0.32, Y1 + 0.14, Y1 + 0.32, 0.48, DECK_Z + 0.14, mi["stone"])
    add_box(bm, X0 - 0.32, X0 - 0.14, Y0 - 0.12, Y1 + 0.12, 0.48, DECK_Z + 0.14, mi["stone"])
    add_box(bm, X1 + 0.14, X1 + 0.32, Y0 - 0.12, Y1 + 0.12, 0.48, DECK_Z + 0.14, mi["stone"])
    # 4. Wide Front Doorway Stone Threshold Step (gap 0.02 outside stone curb -> zero coplanar!)
    add_box(bm, -3.20, 3.20, Y0 - 1.50, Y0 - 0.37, 0.0, 0.42, mi["stone"])
    # Slight damp stone apron corners (flush side framing stones tucked lower)
    add_box(bm, -3.60, -3.22, Y0 - 1.05, Y0 - 0.37, 0.0, 0.28, mi["stone"])
    add_box(bm, 3.22, 3.60, Y0 - 1.05, Y0 - 0.37, 0.0, 0.28, mi["stone"])
    return finalize_mesh("d05_plinth_floor", bm, mats)


def build_posts_frame(mats, mi):
    """Heavy weathered dark teak corner posts, intermediate bay posts, doorway posts & lintel,
    carved stone umpak footings, diagonal knee braces (skoor), and top wall plate beams (blandar)."""
    bm = bmesh.new()

    # 1. Four Corner Posts + low stone umpak bases (proud ±0.14 past wall outer faces!)
    c_half = 0.40
    for px in (WX_L, WX_R):
        for py in (WY_F, WY_B):
            add_frustum(bm, px, py, DECK_Z + 0.005, DECK_Z + 0.56, 0.48, 0.48, 0.43, 0.43, mi["stone"])
            add_box(bm, px - c_half, px + c_half, py - c_half, py + c_half, DECK_Z + 0.565, WALL_TOP + 0.06, mi["teak"])

    # 2. Front Doorway Framing Posts (exact 5.20W clear opening X: -2.60..+2.60!) + Header Lintel (Z: 8.40..9.18)
    for dx in (-2.94, 2.94):  # ±2.60 inner edge, ±3.28 outer edge (0.68W!)
        add_frustum(bm, dx, WY_F, DECK_Z + 0.005, DECK_Z + 0.44, 0.42, 0.44, 0.37, 0.40, mi["stone"])
        add_box(bm, dx - 0.34, dx + 0.34, WY_F - 0.41, WY_F + 0.41, DECK_Z + 0.445, WALL_TOP + 0.04, mi["teak"])
    # Heavy doorway lintel beam spanning cleanly between door posts (distinct top 9.19 & Y ±0.43 -> zero Z-fight!)
    add_box(bm, -2.58, 2.58, WY_F - 0.43, WY_F + 0.43, DECK_Z + DOOR_H, WALL_TOP - 0.01, mi["teak"])
    # Diagonal doorway upper corner braces (tiny 0.55 gussets tucked at top corners; wide 5.20W x 7.60H opening!)
    add_beam(bm, (-2.60, WY_F, DECK_Z + DOOR_H - 0.58), (-2.02, WY_F, DECK_Z + DOOR_H - 0.04), 0.22, 0.22, mi["teak"])
    add_beam(bm, (2.60, WY_F, DECK_Z + DOOR_H - 0.58), (2.02, WY_F, DECK_Z + DOOR_H - 0.04), 0.22, 0.22, mi["teak"])

    # 3. Intermediate Bay Posts (aligned with trusses at X = ±6.0 front/back, and Y = +2.40 / -2.80 on sides!)
    for px in (-6.0, 6.0):
        for py in (WY_F, WY_B):
            add_box(bm, px - 0.31, px + 0.31, py - 0.36, py + 0.36, DECK_Z + 0.01, WALL_TOP - 0.40, mi["teak"])
    # Rear center post aligned with center truss at X = 0.0
    add_box(bm, -0.31, 0.31, WY_B - 0.36, WY_B + 0.36, DECK_Z + 0.01, WALL_TOP - 0.40, mi["teak"])
    # Side wall intermediate posts: rear storage bay split at Y = STORE_Y_SPLIT (2.40), front bay split at Y = -2.70
    for py in (-2.70, STORE_Y_SPLIT):
        for px in (WX_L, WX_R):
            add_box(bm, px - 0.36, px + 0.36, py - 0.31, py + 0.31, DECK_Z + 0.01, WALL_TOP - 0.40, mi["teak"])

    # 4. Top Wall Plate Beams (blandar — proud ±0.38, stop cleanly between corner posts!)
    add_box(bm, WX_L + 0.42, WX_R - 0.42, WY_F - 0.38, WY_F + 0.38, WALL_TOP - 0.38, WALL_TOP + 0.02, mi["teak"])
    add_box(bm, WX_L + 0.42, WX_R - 0.42, WY_B - 0.38, WY_B + 0.38, WALL_TOP - 0.38, WALL_TOP + 0.02, mi["teak"])
    add_box(bm, WX_L - 0.38, WX_L + 0.38, WY_F + 0.42, WY_B - 0.42, WALL_TOP - 0.38, WALL_TOP + 0.02, mi["teak"])
    add_box(bm, WX_R - 0.38, WX_R + 0.38, WY_F + 0.42, WY_B - 0.42, WALL_TOP - 0.38, WALL_TOP + 0.02, mi["teak"])

    # 5. Mid-height Horizontal Dado Cap Rails (cleanly butt-jointed between posts, Z = 4.25..4.52!)
    for (x_a, x_b) in [(-11.28, -6.33), (-5.67, -3.30), (3.30, 5.67), (6.33, 11.28)]:
        add_box(bm, x_a, x_b, WY_F - 0.34, WY_F + 0.34, DADO_Z, DADO_Z + 0.26, mi["teak"])
    for (y_a, y_b) in [(-7.28, -3.03), (-2.37, STORE_Y_SPLIT - 0.33)]:
        add_box(bm, WX_L - 0.34, WX_L + 0.34, y_a, y_b, DADO_Z, DADO_Z + 0.26, mi["teak"])
        add_box(bm, WX_R - 0.34, WX_R + 0.34, y_a, y_b, DADO_Z, DADO_Z + 0.26, mi["teak"])

    # 6. Exterior Corner Diagonal Knee Braces (skoor) tucked high under wall plates (thick=0.26 avoids ±0.10 slat plane!)
    for (x_post, x_to) in [(WX_L + 0.40, WX_L + 1.85), (WX_R - 0.40, WX_R - 1.85)]:
        for py in (WY_F, WY_B):
            add_beam(bm, (x_post, py, WALL_TOP - 1.75), (x_to, py, WALL_TOP - 0.36), 0.26, 0.24, mi["teak"])
    for (y_post, y_to) in [(WY_F + 0.40, WY_F + 1.85), (WY_B - 0.40, WY_B - 1.85)]:
        for px in (WX_L, WX_R):
            add_beam(bm, (px, y_post, WALL_TOP - 1.75), (px, y_to, WALL_TOP - 0.36), 0.26, 0.24, mi["teak"])

    return finalize_mesh("d05_posts_frame", bm, mats)


def _add_vert_planks(bm, axis, coord, s0, s1, z0, z1, thick, rng, mi):
    """Individual rustic 3D vertical timber planks with light-tight recessed core seam backing (zero daylight slits!)."""
    span = s1 - s0
    if span < 0.2:
        return
    # Thin core seam board nested strictly inside outer plank faces (±0.03 vs ±0.17 -> zero coplanar, light-tight!)
    if axis == "Y":
        add_box(bm, s0 + 0.01, s1 - 0.01, coord - 0.03, coord + 0.03, z0 + 0.01, z1 - 0.01, mi["plank_alt"])
    else:
        add_box(bm, coord - 0.03, coord + 0.03, s0 + 0.01, s1 - 0.01, z0 + 0.01, z1 - 0.01, mi["plank_alt"])
    n = max(1, int(round(span / 0.96)))
    pw = span / n
    for i in range(n):
        pa = s0 + i * pw + 0.014
        pb = s0 + (i + 1) * pw - 0.014
        d_jit = rng.uniform(-0.024, 0.024)
        m = mi["plank_v"] if (i + rng.randint(0, 1)) % 2 == 0 else mi["plank_alt"]
        ht = thick * 0.5 + rng.uniform(-0.014, 0.018)
        if axis == "Y":
            add_box(bm, pa, pb, coord + d_jit - ht, coord + d_jit + ht, z0, z1, m)
        else:
            add_box(bm, coord + d_jit - ht, coord + d_jit + ht, pa, pb, z0, z1, m)


def _add_horiz_slats(bm, axis, coord, s0, s1, z0, z1, n_slats, mat_idx):
    """Authentic open-air horizontal paddock slats on upper half of livestock shed walls."""
    span_z = z1 - z0
    step = span_z / n_slats
    slat_h = step * 0.50  # Genuine 50% open-air gaps for breeze & horror moonlight slivers!
    for k in range(n_slats):
        za = z0 + k * step + (step - slat_h) * 0.5
        zb = za + slat_h
        if axis == "Y":
            add_box(bm, s0, s1, coord - 0.10, coord + 0.10, za, zb, mat_idx)
        else:
            add_box(bm, coord - 0.10, coord + 0.10, s0, s1, za, zb, mat_idx)


def build_walls_slats(mats, mi):
    """Solid weathered plank siding on rear storage bay & lower dado, open-air horizontal livestock
    paddock rails on upper front/side bays, plus gable end walls with ridge louver vents."""
    bm = bmesh.new()
    rng = random.Random(199605)

    # 1. Rear Wall (North, Y = WY_B): FULL solid weathered vertical planks across all 4 bays
    for (xa, xb) in [(-11.28, -6.33), (-5.67, -0.33), (0.33, 5.67), (6.33, 11.28)]:
        _add_vert_planks(bm, "Y", WY_B, xa, xb, DECK_Z + 0.02, WALL_TOP - 0.40, 0.34, rng, mi)
    # Interior horizontal backer rail mid-height across rear wall (authentic plank framing!)
    for (xa, xb) in [(-11.28, -6.33), (-5.67, -0.33), (0.33, 5.67), (6.33, 11.28)]:
        add_box(bm, xa, xb, WY_B - 0.36, WY_B - 0.21, 5.05, 5.34, mi["teak"])

    # 2. Front Wall (South, Y = WY_F): solid dado (0.82..4.23) + horizontal slatted paddock rails (4.54..8.80)
    for (xa, xb) in [(-11.28, -6.33), (-5.67, -3.30), (3.30, 5.67), (6.33, 11.28)]:
        _add_vert_planks(bm, "Y", WY_F, xa, xb, DECK_Z + 0.02, DADO_Z - 0.01, 0.34, rng, mi)
        _add_horiz_slats(bm, "Y", WY_F, xa + 0.02, xb - 0.02, DADO_Z + 0.32, WALL_TOP - 0.44, 4, mi["slat_h"])
    # Subtle vertical mid-stiffener on outer wide bays of front slats
    for sx in (-8.80, 8.80):
        add_box(bm, sx - 0.12, sx + 0.12, WY_F - 0.24, WY_F - 0.11, DADO_Z + 0.28, WALL_TOP - 0.42, mi["teak"])

    # 3. West & East Side Walls (X = WX_L, WX_R):
    #    - Rear storage bay (STORE_Y_SPLIT..WY_B): FULL solid vertical planks (protects firewood/feed!)
    #    - Front & Mid livestock bays: solid lower dado + horizontal open paddock slats on upper half!
    for px in (WX_L, WX_R):
        sign_in = +1.0 if px < 0 else -1.0
        _add_vert_planks(bm, "X", px, STORE_Y_SPLIT + 0.33, WY_B - 0.42, DECK_Z + 0.02, WALL_TOP - 0.40, 0.34, rng, mi)
        add_box(bm, px + sign_in * 0.21, px + sign_in * 0.36, STORE_Y_SPLIT + 0.33, WY_B - 0.42, 5.05, 5.34, mi["teak"])
        for (ya, yb) in [(-7.28, -3.03), (-2.37, STORE_Y_SPLIT - 0.33)]:
            _add_vert_planks(bm, "X", px, ya, yb, DECK_Z + 0.02, DADO_Z - 0.01, 0.34, rng, mi)
            _add_horiz_slats(bm, "X", px, ya + 0.02, yb - 0.02, DADO_Z + 0.32, WALL_TOP - 0.44, 4, mi["slat_h"])
            ym = (ya + yb) * 0.5
            add_box(bm, px + sign_in * 0.11, px + sign_in * 0.24, ym - 0.12, ym + 0.12, DADO_Z + 0.28, WALL_TOP - 0.42, mi["teak"])

    # 4. East & West Triangular Gable End Walls (Z = WALL_TOP+0.04 up to roof_bot(y) - 0.06)
    #    Splits around a small high slatted gable louver vent (Y: -1.65..+1.65, Z: 10.95..12.15) for airflow!
    vy0, vy1 = -1.65, 1.65
    vz0, vz1 = 10.95, 12.15
    y_edge = 7.28
    z_base = WALL_TOP + 0.03
    for px in (WX_L, WX_R):
        gx0, gx1 = px - 0.22, px + 0.22
        # Left trapezoid (-y_edge .. vy0)
        add_poly_prism_x(bm, gx0, gx1, [
            (-y_edge, z_base), (vy0, z_base),
            (vy0, roof_bot_z(vy0) - 0.08), (-y_edge, roof_bot_z(-y_edge) - 0.08),
        ], mi["plank_v"])
        # Right trapezoid (vy1 .. +y_edge)
        add_poly_prism_x(bm, gx0, gx1, [
            (vy1, z_base), (y_edge, z_base),
            (y_edge, roof_bot_z(y_edge) - 0.08), (vy1, roof_bot_z(vy1) - 0.08),
        ], mi["plank_v"])
        # Bottom center panel under vent (vy0 .. vy1, z_base .. vz0)
        add_box(bm, gx0, gx1, vy0 + 0.01, vy1 - 0.01, z_base, vz0, mi["plank_alt"])
        # Upper gable peak split into clean rectangle + triangle (zero pentagon triangulation artifact!)
        z_peak_shoulder = roof_bot_z(vy1) - 0.08
        add_box(bm, gx0, gx1, vy0 + 0.01, vy1 - 0.01, vz1, z_peak_shoulder, mi["plank_alt"])
        add_poly_prism_x(bm, gx0, gx1, [
            (vy0 + 0.01, z_peak_shoulder + 0.01), (vy1 - 0.01, z_peak_shoulder + 0.01),
            (0.0, roof_bot_z(0.0) - 0.08),
        ], mi["plank_alt"])
        # Proud vertical batten strips on gable exterior for authentic board-and-batten depth!
        sgn_out = -1.0 if px < 0 else +1.0
        for by in (-5.6, -3.7, -1.9, 1.9, 3.7, 5.6):
            z_top_b = roof_bot_z(by) - 0.28
            if z_top_b > z_base + 0.4:
                add_box(bm, px + sgn_out * 0.23, px + sgn_out * 0.31, by - 0.08, by + 0.08, z_base + 0.02, z_top_b, mi["teak"])
        # Gable vent frame + 3 horizontal wooden louver slats
        add_box(bm, px - 0.28, px + 0.28, vy0 - 0.14, vy0 + 0.02, vz0 - 0.06, vz1 + 0.06, mi["teak"])
        add_box(bm, px - 0.28, px + 0.28, vy1 - 0.02, vy1 + 0.14, vz0 - 0.06, vz1 + 0.06, mi["teak"])
        add_box(bm, px - 0.28, px + 0.28, vy0 + 0.03, vy1 - 0.03, vz0 - 0.08, vz0 + 0.06, mi["teak"])
        add_box(bm, px - 0.28, px + 0.28, vy0 + 0.03, vy1 - 0.03, vz1 - 0.06, vz1 + 0.08, mi["teak"])
        for k in range(3):
            sz = vz0 + 0.24 + k * 0.34
            add_box(bm, px - 0.18, px + 0.18, vy0 + 0.04, vy1 - 0.04, sz, sz + 0.12, mi["slat_h"])

    return finalize_mesh("d05_walls_slats", bm, mats)


def build_int_trough_divider(mats, mi):
    """Authentic rural interior (stealth/cover, wide open front cross-aisle!):
      1. Built-in wooden livestock feed trough (palungan) along East-Rear wall
      2. 1 low rustic divider fence splitting East livestock stall & West wood/tool stall
      3. Dry timber corner rack for stacked firewood logs & 2 leaning rustic farm tools"""
    bm = bmesh.new()
    rng = random.Random(199608)

    # 1. Palungan (Feed Trough) along Rear Wall (East Stall: X = +2.35..+11.05, Y = +4.95..+7.22)
    tx0, tx1 = 2.35, 11.05
    ty0, ty1 = 4.95, 7.22
    # 3 pairs of stout timber legs (inset slightly from trough edge!)
    for lx in (tx0 + 0.45, (tx0 + tx1) * 0.5, tx1 - 0.45):
        add_box(bm, lx - 0.16, lx + 0.16, ty0 + 0.12, ty0 + 0.42, DECK_Z + 0.01, DECK_Z + 2.45, mi["teak"])
        add_box(bm, lx - 0.16, lx + 0.16, ty1 - 0.42, ty1 - 0.12, DECK_Z + 0.01, DECK_Z + 2.95, mi["teak"])
        add_box(bm, lx - 0.14, lx + 0.14, ty0 + 0.44, ty1 - 0.44, DECK_Z + 0.72, DECK_Z + 0.96, mi["teak"])
    # Bottom plank bed of trough
    add_box(bm, tx0 + 0.06, tx1 - 0.06, ty0 + 0.24, ty1 - 0.20, DECK_Z + 1.38, DECK_Z + 1.60, mi["trough"])
    # Symmetric end cleat braces supporting front lip (inset cleanly inside trough ends -> zero coplanar!)
    for bx in (tx0 + 0.24, tx1 - 0.24):
        add_beam(bm, (bx, ty0 + 0.08, DECK_Z + 2.46), (bx, ty0 + 0.44, DECK_Z + 1.50), 0.14, 0.18, mi["teak"])
    # Front plank wall (2 stepped slightly angled thick boards -> solid containment!)
    add_box(bm, tx0, tx1, ty0 - 0.02, ty0 + 0.22, DECK_Z + 1.61, DECK_Z + 2.48, mi["trough"])
    add_box(bm, tx0 - 0.04, tx1 + 0.04, ty0 - 0.08, ty0 + 0.28, DECK_Z + 2.49, DECK_Z + 2.66, mi["teak"])  # Chew-rail lip
    # Rear splash board rising slightly higher along wall
    add_box(bm, tx0, tx1, ty1 - 0.20, ty1 + 0.02, DECK_Z + 1.61, DECK_Z + 3.05, mi["trough"])
    add_box(bm, tx0 - 0.04, tx1 + 0.04, ty1 - 0.24, ty1 + 0.06, DECK_Z + 3.06, DECK_Z + 3.22, mi["teak"])
    # End caps & inner mid-baffle divider
    for ex in (tx0 + 0.08, (tx0 + tx1) * 0.5, tx1 - 0.08):
        add_box(bm, ex - 0.07, ex + 0.07, ty0 + 0.24, ty1 - 0.21, DECK_Z + 1.61, DECK_Z + 2.48, mi["trough"])
    # Low front tie-rail overhead above palungan (classic livestock stanchion rail!)
    for sx in (tx0 + 0.45, tx1 - 0.45):
        add_box(bm, sx - 0.14, sx + 0.14, ty0 + 0.12, ty0 + 0.40, DECK_Z + 2.67, DECK_Z + 4.30, mi["teak"])
    add_box(bm, tx0 + 0.28, tx1 - 0.28, ty0 + 0.10, ty0 + 0.42, DECK_Z + 4.31, DECK_Z + 4.56, mi["teak"])

    # 2. Low Rustic Divider Fence splitting 2 stalls (X = DIV_X = +1.80, Y: +0.10..+7.32, height 4.55 above deck!)
    z_div_top = DECK_Z + 4.55
    for py in (DIV_Y0, (DIV_Y0 + DIV_Y1) * 0.5, DIV_Y1 - 0.22):
        add_box(bm, DIV_X - 0.22, DIV_X + 0.22, py - 0.22, py + 0.22, DECK_Z + 0.01, z_div_top + 0.20, mi["teak"])
    # 4 horizontal slatted paddock divider rails (flush-inset inside post X width -> zero coplanar!)
    for k in range(4):
        rz = DECK_Z + 0.65 + k * 1.05
        add_box(bm, DIV_X - 0.11, DIV_X + 0.11, DIV_Y0 + 0.24, (DIV_Y0 + DIV_Y1) * 0.5 - 0.24, rz, rz + 0.34, mi["slat_h"])
        add_box(bm, DIV_X - 0.11, DIV_X + 0.11, (DIV_Y0 + DIV_Y1) * 0.5 + 0.24, DIV_Y1 - 0.46, rz, rz + 0.34, mi["slat_h"])
    # Diagonal stiffening brace on front bay of divider
    add_beam(bm, (DIV_X, DIV_Y0 + 0.28, DECK_Z + 0.72), (DIV_X, (DIV_Y0 + DIV_Y1) * 0.5 - 0.28, DECK_Z + 4.00), 0.12, 0.22, mi["teak"])
    # Top cap plank
    add_box(bm, DIV_X - 0.26, DIV_X + 0.26, DIV_Y0 - 0.26, DIV_Y1 + 0.02, z_div_top + 0.21, z_div_top + 0.38, mi["teak"])

    # 3. Dry Timber Corner Rack for Farm Firewood & Tools (West-Rear corner: X = -11.15..-3.50, Y = +5.15..+7.22)
    rx0, rx1 = -11.15, -3.50
    ry0, ry1 = 5.15, 7.22
    # Raised timber sleeper skids keeping firewood dry off concrete
    for sy in (ry0 + 0.28, ry1 - 0.28):
        add_box(bm, rx0 + 0.08, rx1 - 0.08, sy - 0.15, sy + 0.15, DECK_Z + 0.01, DECK_Z + 0.42, mi["teak"])
    # Corner & mid upright stanchions
    for sx in (rx0 + 0.18, (rx0 + rx1) * 0.5, rx1 - 0.18):
        add_box(bm, sx - 0.14, sx + 0.14, ry0, ry0 + 0.28, DECK_Z + 0.43, DECK_Z + 4.65, mi["teak"])
        add_box(bm, sx - 0.14, sx + 0.14, ry1 - 0.28, ry1, DECK_Z + 0.43, DECK_Z + 5.15, mi["teak"])
    # Horizontal shelf planks at Z=DECK_Z+0.44..0.60 and upper tool/drying shelf Z=DECK_Z+3.85..4.05
    add_box(bm, rx0, rx1, ry0 + 0.03, ry1 - 0.03, DECK_Z + 0.44, DECK_Z + 0.60, mi["trough"])
    add_box(bm, rx0, rx1, ry0 + 0.03, ry1 - 0.03, DECK_Z + 3.85, DECK_Z + 4.05, mi["trough"])
    # Side restraining rails on lower firewood bay
    for sx in (rx0 + 0.18, rx1 - 0.18):
        add_box(bm, sx - 0.10, sx + 0.10, ry0 + 0.30, ry1 - 0.30, DECK_Z + 1.55, DECK_Z + 1.82, mi["slat_h"])
        add_box(bm, sx - 0.10, sx + 0.10, ry0 + 0.30, ry1 - 0.30, DECK_Z + 2.75, DECK_Z + 3.02, mi["slat_h"])

    # Stacked varied hexagonal firewood logs nestled inside BOTH lower bays (20 logs total!)
    log_z_base = DECK_Z + 0.60
    for bay_x0, bay_x1 in [(rx0 + 0.48, (rx0 + rx1) * 0.5 - 0.28), ((rx0 + rx1) * 0.5 + 0.28, rx1 - 0.48)]:
        bay_rows = [4, 4, 3]
        for row, cnt in enumerate(bay_rows):
            cz = log_z_base + 0.28 + row * 0.50
            step_x = (bay_x1 - bay_x0) / cnt
            for idx in range(cnt):
                cx = bay_x0 + (idx + 0.5) * step_x + (0.14 if row % 2 == 1 and idx < cnt - 1 else 0.0)
                if cx > bay_x1 - 0.22:
                    continue
                rad = rng.uniform(0.20, 0.26)
                y_a = ry0 + rng.uniform(0.08, 0.22)
                y_b = ry1 - rng.uniform(0.08, 0.24)
                add_hex_log(bm, (cx, y_a, cz), (cx + rng.uniform(-0.06, 0.06), y_b, cz), rad, rad * 0.92, segs=6, mat_bark=mi["log_bark"], mat_end=mi["log_end"])

    # Spare weathered wooden boards stacked neatly on upper shelf
    for k in range(3):
        by = ry0 + 0.42 + k * 0.46
        add_box(bm, rx0 + 0.22, rx1 - 0.28 + rng.uniform(-0.35, 0.0), by - 0.16, by + 0.16, DECK_Z + 4.06, DECK_Z + 4.22, mi["slat_h"])

    # 2 Leaning Rustic Farm Tools right against the rear wall between firewood rack & stall divider (hero-visible from doorway!)
    # Tool 1: Javanese Hoe (Cangkul)
    add_cyl_beam(bm, (-2.35, 6.45, DECK_Z + 0.02), (-2.35, 7.22, DECK_Z + 4.95), 0.08, segs=6, mat_idx=mi["slat_h"])
    add_box(bm, -2.65, -2.05, 6.18, 6.72, DECK_Z + 0.06, DECK_Z + 0.20, mi["iron"])
    # Tool 2: Wooden Farm Rake / Pitchfork Handle
    add_cyl_beam(bm, (-1.25, 6.42, DECK_Z + 0.02), (-1.25, 7.22, DECK_Z + 5.30), 0.075, segs=6, mat_idx=mi["slat_h"])
    add_box(bm, -1.65, -0.85, 6.32, 6.50, DECK_Z + 0.04, DECK_Z + 0.22, mi["iron"])
    for tx in (-1.58, -1.36, -1.14, -0.92):
        add_box(bm, tx - 0.04, tx + 0.04, 6.08, 6.31, DECK_Z + 0.04, DECK_Z + 0.14, mi["iron"])

    return finalize_mesh("d05_int_trough_divider", bm, mats)


def build_roof_trusses(mats, mi):
    """Exposed rustic timber rafters (usuk), purlins (gording), ridge beam (molo), 3 high kuda-kuda
    trusses, and exterior fascia/bargeboards — mathematically clamped strictly BELOW roof_bot(y)!"""
    bm = bmesh.new()

    # Rafter vertical clearance safety margin below base sheet underside:
    # Beam perpendicular height h=0.22 -> half vertical projection = 0.11 / ROOF_COS = 0.124
    # Placing centerline at roof_bot_z(y) - 0.20 keeps top corner at roof_bot - 0.076 -> ZERO poke!
    rafter_h = 0.22
    rafter_drop = 0.20

    # 1. Exposed Usuk Rafters running full gable slope (-Y & +Y; thick=0.14 distinct from truss struts!)
    for rx in (-12.9, -10.8, -8.4, -6.0, -3.6, -1.2, 1.2, 3.6, 6.0, 8.4, 10.8, 12.9):
        for sgn in (-1.0, 1.0):
            y_e = sgn * (R_EY1 - 0.16)
            y_r = sgn * 0.20
            add_beam(bm, (rx, y_e, roof_bot_z(y_e) - rafter_drop), (rx, y_r, roof_bot_z(y_r) - rafter_drop), 0.14, rafter_h, mi["teak"])

    # 2. Central Ridge Beam (molo) spanning full length cleanly underneath rafters
    z_molo_top = roof_bot_z(0.0) - 0.36
    add_box(bm, R_EX0 + 0.18, R_EX1 - 0.18, -0.20, 0.20, z_molo_top - 0.44, z_molo_top, mi["teak"])

    # 3. Longitudinal Purlins (gording) supporting rafters along X
    for py_abs in (3.80, 7.68):
        z_p_top = roof_bot_z(py_abs) - 0.35
        for sgn in (-1.0, 1.0):
            add_box(bm, R_EX0 + 0.22, R_EX1 - 0.22, sgn * py_abs - 0.14, sgn * py_abs + 0.14, z_p_top - 0.26, z_p_top, mi["teak"])

    # 4. Three Interior Kuda-Kuda Trusses (at X = -6.0, 0.0, +6.0 — completely overhead, zero head obstruction!)
    z_tie0, z_tie1 = WALL_TOP - 0.32, WALL_TOP + 0.12  # 8.88 .. 9.32
    for tx in (-6.0, 0.0, 6.0):
        # Horizontal tie-beam (blandar tarik)
        add_box(bm, tx - 0.24, tx + 0.24, WY_F + 0.44, WY_B - 0.44, z_tie0, z_tie1, mi["teak"])
        # Central king post (ander) stopping cleanly under ridge beam
        add_box(bm, tx - 0.18, tx + 0.18, -0.18, 0.18, z_tie1 + 0.02, z_molo_top - 0.46, mi["teak"])
        # Principal rafters seated below purlins / diagonal struts (thick=0.26/0.20 distinct from usuk 0.14!)
        for sgn in (-1.0, 1.0):
            y_out = sgn * 7.20
            add_beam(bm, (tx, y_out, z_tie1 + 0.08), (tx, sgn * 0.22, z_molo_top - 0.56), 0.26, 0.26, mi["teak"])
            add_beam(bm, (tx, sgn * 0.22, z_tie1 + 0.24), (tx, sgn * 3.75, roof_bot_z(3.75) - 0.88), 0.20, 0.20, mi["teak"])

    # 5. Exterior Dark Timber Fascia Boards (Lisplang) along front & back eaves
    add_box(bm, R_EX0 - 0.08, R_EX1 + 0.08, R_EY0 - 0.14, R_EY0 + 0.06, R_EAVE_Z - 0.52, R_EAVE_Z + 0.04, mi["teak"])
    add_box(bm, R_EX0 - 0.08, R_EX1 + 0.08, R_EY1 - 0.06, R_EY1 + 0.14, R_EAVE_Z - 0.52, R_EAVE_Z + 0.04, mi["teak"])
    # Sloped gable bargeboards framing West & East roof rakes (stop cleanly at ±0.12 -> zero ridge coplanar!)
    for bx in (R_EX0 - 0.06, R_EX1 + 0.06):
        add_beam(bm, (bx, R_EY0 + 0.04, R_EAVE_Z - 0.22), (bx, -0.12, R_RIDGE_Z - 0.16), 0.14, 0.42, mi["teak"])
        add_beam(bm, (bx, R_EY1 - 0.04, R_EAVE_Z - 0.22), (bx, 0.12, R_RIDGE_Z - 0.16), 0.16, 0.42, mi["teak"])

    return finalize_mesh("d05_roof_trusses", bm, mats)


def build_roof_seng(mats, mi):
    """Weathered corrugated tin (seng) gable roof — pure metal-baked MeshPart!
    2 base plates + 2 overlapped sheet rows of real 3D corrugation ribs running down-slope along Y
    + angled ridge cap (bubungan seng) crowning the peak."""
    bm = bmesh.new()

    # 1. Two mitered sloped base tin plates (tiny 0.04 gap at Y=0 sealed by ridge cap -> zero coplanar!)
    add_quad_slab(
        bm,
        (R_EX0, R_EY0, R_EAVE_Z),
        (R_EX1, R_EY0, R_EAVE_Z),
        (R_EX1, -0.02, roof_top_z(0.02)),
        (R_EX0, -0.02, roof_top_z(0.02)),
        R_THICK, mi["seng"],
    )
    add_quad_slab(
        bm,
        (R_EX1, R_EY1, R_EAVE_Z),
        (R_EX0, R_EY1, R_EAVE_Z),
        (R_EX0, 0.02, roof_top_z(0.02)),
        (R_EX1, 0.02, roof_top_z(0.02)),
        R_THICK, mi["seng"],
    )

    # 2. Real 3D Corrugation Ribs running down-slope along Y in 2 authentically overlapped rows!
    n_ribs = 24
    dx = (R_EX1 - R_EX0 - 0.50) / (n_ribs - 1)
    for i in range(n_ribs):
        rx = R_EX0 + 0.25 + i * dx
        for sgn in (-1.0, 1.0):
            # Lower sheet row (|Y| = 4.95 .. 9.86; width 0.36 distinct from overlapping upper sheet 0.42 -> zero Z-fight!)
            y_lo_top, y_lo_bot = sgn * 4.95, sgn * 9.86
            add_beam(
                bm,
                (rx, y_lo_bot, roof_top_z(y_lo_bot) + 0.055),
                (rx, y_lo_top, roof_top_z(y_lo_top) + 0.055),
                0.36, 0.11, mi["seng"],
            )
            # Upper sheet row overlapping lower row (+0.045 higher, wider 0.42 -> catches rain shadow line!)
            y_hi_top, y_hi_bot = sgn * 0.14, sgn * 5.22
            add_beam(
                bm,
                (rx, y_hi_bot, roof_top_z(y_hi_bot) + 0.105),
                (rx, y_hi_top, roof_top_z(y_hi_top) + 0.105),
                0.42, 0.11, mi["seng"],
            )

    # 3. Thin bent metal ridge cap (bubungan seng) crowning Y = 0.0
    # Proper sloped cap aprons running along X on both sides of the peak
    add_quad_slab(
        bm,
        (R_EX0 - 0.06, -0.68, roof_top_z(0.68) + 0.26),
        (R_EX1 + 0.06, -0.68, roof_top_z(0.68) + 0.26),
        (R_EX1 + 0.06, -0.02, R_RIDGE_Z + 0.30),
        (R_EX0 - 0.06, -0.02, R_RIDGE_Z + 0.30),
        0.09, mi["seng"],
    )
    add_quad_slab(
        bm,
        (R_EX1 + 0.06, 0.68, roof_top_z(0.68) + 0.26),
        (R_EX0 - 0.06, 0.68, roof_top_z(0.68) + 0.26),
        (R_EX0 - 0.06, 0.02, R_RIDGE_Z + 0.30),
        (R_EX1 + 0.06, 0.02, R_RIDGE_Z + 0.30),
        0.09, mi["seng"],
    )
    add_box(bm, R_EX0 - 0.08, R_EX1 + 0.08, -0.14, 0.14, R_RIDGE_Z + 0.22, R_RIDGE_Z + 0.36, mi["seng"])

    return finalize_mesh("d05_roof_seng", bm, mats)


# =============================================================================
# CYCLES PBR BAKING (Color, Roughness, Normal + Metallic for Seng!)
# =============================================================================
def _bake_pass_to_image(obj, img, bake_type, pass_filter=None, margin=6):
    tmp_nodes = []
    for slot in obj.material_slots:
        if slot.material and slot.material.use_nodes:
            nt = slot.material.node_tree
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = img
            nt.nodes.active = node
            tmp_nodes.append((nt, node))
    kl.select_only(obj)
    if pass_filter:
        bpy.ops.object.bake(type=bake_type, pass_filter=pass_filter, margin=margin)
    else:
        bpy.ops.object.bake(type=bake_type, margin=margin)
    for nt, n in tmp_nodes:
        nt.nodes.remove(n)


def bake_pbr_maps(obj, prefix, res=1024, bake_metallic=False):
    kl.ensure_dir(TEX_DIR)
    scene = bpy.context.scene
    set_threads(scene)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4
    scene.cycles.use_denoising = False

    color_img = bpy.data.images.new(f"{prefix}_color", width=res, height=res)
    color_img.colorspace_settings.name = "sRGB"
    rough_img = bpy.data.images.new(f"{prefix}_roughness", width=res, height=res)
    rough_img.colorspace_settings.name = "Non-Color"
    norm_img = bpy.data.images.new(f"{prefix}_normal", width=res, height=res)
    norm_img.colorspace_settings.name = "Non-Color"

    _bake_pass_to_image(obj, color_img, "DIFFUSE", {"COLOR"}, margin=6)
    _bake_pass_to_image(obj, rough_img, "ROUGHNESS", None, margin=6)
    _bake_pass_to_image(obj, norm_img, "NORMAL", None, margin=6)

    c_p = os.path.join(TEX_DIR, f"{prefix}_color.png")
    r_p = os.path.join(TEX_DIR, f"{prefix}_roughness.png")
    n_p = os.path.join(TEX_DIR, f"{prefix}_normal.png")
    for img, p in [(color_img, c_p), (rough_img, r_p), (norm_img, n_p)]:
        img.filepath_raw = p
        img.file_format = "PNG"
        img.save()

    m_p = None
    if bake_metallic:
        metal_img = bpy.data.images.new(f"{prefix}_metallic", width=res, height=res)
        metal_img.colorspace_settings.name = "Non-Color"
        saved_links = []
        tmp_emit = []
        for slot in obj.material_slots:
            mat = slot.material
            if not (mat and mat.use_nodes):
                continue
            nt = mat.node_tree
            out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not (out and bsdf):
                continue
            emit = nt.nodes.new("ShaderNodeEmission")
            m_in = bsdf.inputs["Metallic"]
            if m_in.is_linked:
                src_sock = m_in.links[0].from_socket
                nt.links.new(src_sock, emit.inputs["Color"])
            else:
                v = m_in.default_value
                emit.inputs["Color"].default_value = (v, v, v, 1.0)
            old_surf = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].is_linked else None
            nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
            saved_links.append((nt, out, old_surf))
            tmp_emit.append((nt, emit))
        _bake_pass_to_image(obj, metal_img, "EMIT", None, margin=6)
        for nt, out, old_surf in saved_links:
            if old_surf:
                nt.links.new(old_surf, out.inputs["Surface"])
        for nt, emit in tmp_emit:
            nt.nodes.remove(emit)
        m_p = os.path.join(TEX_DIR, f"{prefix}_metallic.png")
        metal_img.filepath_raw = m_p
        metal_img.file_format = "PNG"
        metal_img.save()

    return c_p, r_p, n_p, m_p


def apply_baked_pbr_material(obj, mat_name, color_path, rough_path, norm_path, metal_path=None):
    mat = bpy.data.materials.new(mat_name)
    nt, bsdf = _clear_and_get_bsdf(mat)

    def _load(path, cs):
        img = bpy.data.images.load(path, check_existing=True)
        img.colorspace_settings.name = cs
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        return tex

    t_col = _load(color_path, "sRGB")
    t_rgh = _load(rough_path, "Non-Color")
    t_nrm = _load(norm_path, "Non-Color")
    nrm_node = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(t_col.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(t_rgh.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(t_nrm.outputs["Color"], nrm_node.inputs["Color"])
    nt.links.new(nrm_node.outputs["Normal"], bsdf.inputs["Normal"])

    if metal_path:
        t_met = _load(metal_path, "Non-Color")
        nt.links.new(t_met.outputs["Color"], bsdf.inputs["Metallic"])
    else:
        bsdf.inputs["Metallic"].default_value = 0.0

    obj.data.materials.clear()
    obj.data.materials.append(mat)


# =============================================================================
# CYCLES MULTI-ANGLE PREVIEW RENDERS (4-Thread, 20 Samples)
# =============================================================================
def render_cycles_previews():
    kl.ensure_dir(PREV_DIR)
    scene = bpy.context.scene
    set_threads(scene)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 20
    try:
        scene.cycles.use_denoising = True
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        scene.cycles.use_denoising = False
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def _snap(fname, eye_s, tgt_s, lens=32.0):
        cam_data.type = "PERSP"
        cam_data.lens = lens
        eye = Vector(eye_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam_obj.location = eye
        cam_obj.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # 1. Front 3/4 (shows doorway, slats, stone curb, seng roof silhouette!)
    _snap("ext_front_3q.png", (-28.0, -34.0, 14.5), (0.0, 0.0, 5.8), lens=32.0)
    # 2. Rear 3/4 (shows solid storage wall, rear-east slats, gable louver vent, overhang!)
    _snap("ext_rear_3q.png", (30.0, 31.0, 14.0), (0.0, 0.0, 5.8), lens=32.0)
    # 3. Top-Down Roof Overview (inspects overlapped corrugated seng sheets, rust flow & ridge cap!)
    _snap("ext_top_roof.png", (-5.0, -14.0, 50.0), (0.0, 0.0, 6.0), lens=32.0)

    # Subtle warm interior QA practical lights so stalls, trough, firewood rack & rafters read cleanly
    int_lights = []
    for lx, ly, lz, energy in [
        (-5.5, -1.0, 7.6, 180.0),
        (6.0, 2.0, 7.6, 180.0),
        (0.0, 0.0, 11.4, 220.0),
    ]:
        ld = bpy.data.lights.new("IntQA", type="POINT")
        ld.energy = energy
        ld.color = (1.0, 0.86, 0.68)
        lo = bpy.data.objects.new("IntQA", ld)
        lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo)
        int_lights.append(lo)

    # 4. Interior Stalls View (right inside front doorway framing firewood rack + tools, divider fence, palungan & trusses!)
    _snap("int_stalls.png", (-1.4, -6.7, 5.4), (0.2, 5.6, 4.1), lens=17.0)

    for lo in int_lights:
        bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)


# =============================================================================
# MAIN BUILD ENTRY POINT
# =============================================================================
def build_all(do_bake=False):
    kl.reset_scene()
    set_threads(bpy.context.scene)
    mats, mi = make_materials()

    plinth = build_plinth_floor(mats, mi)
    posts = build_posts_frame(mats, mi)
    walls = build_walls_slats(mats, mi)
    interior = build_int_trough_divider(mats, mi)
    trusses = build_roof_trusses(mats, mi)
    roof_seng = build_roof_seng(mats, mi)

    bake_queue = [
        (1024, plinth,    False),
        (1024, posts,     False),
        (1024, walls,     False),
        (1024, interior,  False),
        (1024, trusses,   False),
        (1024, roof_seng, True),   # Preserves seng Metalness=0.35->0.10, Roughness=0.65->0.82!
    ]
    all_objs = [o for _, o, _ in bake_queue]

    # Validation: Closed Solids, Outward Normals, UVs, Budgets
    total_tris = 0
    stats = []
    for obj in all_objs:
        rep = kl.validate_piece(obj, max_tris=4000, require_closed=True)
        total_tris += rep["triangles"]
        stats.append(rep)
        print(
            f"[VALIDATED] {rep['name']:24s} tris={rep['triangles']:5d}  "
            f"islands={rep['islands']:3d}  inv={rep['invertedIslands']}  "
            f"nm={rep['nonManifoldEdges']}  dims={rep['dimensionsStuds']}"
        )
    print(f"[D05 TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

    # Automated Z-fighting / Coplanar Overlap Audit
    overlaps = audit_coplanar_overlaps(all_objs)
    print(f"[COPLANAR Z-FIGHT AUDIT] same-facing overlaps = {len(overlaps)}")
    for ov in overlaps[:20]:
        print("  [OVERLAP]", ov)

    # Combined Bounding Box (Blender studs)
    xs, ys, zs = [], [], []
    for obj in all_objs:
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            xs.append(wc.x / STUD)
            ys.append(wc.y / STUD)
            zs.append(wc.z / STUD)
    bbox_min = [round(min(xs), 2), round(min(ys), 2), round(min(zs), 2)]
    bbox_max = [round(max(xs), 2), round(max(ys), 2), round(max(zs), 2)]
    bbox_size = [round(bbox_max[i] - bbox_min[i], 2) for i in range(3)]
    bbox_ctr = [round((bbox_max[i] + bbox_min[i]) * 0.5, 2) for i in range(3)]
    print(f"[BBOX BLENDER STUDS] min={bbox_min} max={bbox_max} size={bbox_size} center={bbox_ctr}")

    # Doorway local coords: Blender (+X=East, -Y=Front, +Z=Up) -> Roblox glTF import (+X=East, +Y=Up, +Z=Front)
    def _b2r(pt):
        return [round(pt[0], 2), round(pt[2], 2), round(-pt[1], 2)]

    doorways = {
        "front_open_doorway": {
            "kit_match": "OPEN_DOORWAY_NO_DOOR",
            "cutout_studs": [DOOR_W, DOOR_H],
            "blender_center_studs": [DOOR_X, WY_F, DECK_Z + DOOR_H * 0.5],
            "roblox_center_studs": _b2r([DOOR_X, WY_F, DECK_Z + DOOR_H * 0.5]),
            "roblox_floor_center_studs": _b2r([DOOR_X, WY_F, DECK_Z]),
            "wall_thickness_studs": 0.82,
            "normal_out_roblox": [0, 0, 1],
        },
    }
    print("[DOORWAYS JSON]", json.dumps(doorways, indent=2))

    # Overcast Dusk-Matched Neutral QA Lighting (reveals true matte PBR albedo & subtle seng sheen!)
    scene = bpy.context.scene
    world = bpy.data.worlds.new("D05PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#C8D2D8")
        bg.inputs["Strength"].default_value = 1.15
    sun_data = bpy.data.lights.new("Sun", type="SUN")
    sun_data.energy = 2.4
    sun_data.angle = math.radians(8.0)
    sun_obj = bpy.data.objects.new("Sun", sun_data)
    sun_obj.rotation_euler = (math.radians(48), math.radians(16), math.radians(-38))
    bpy.context.collection.objects.link(sun_obj)

    if do_bake:
        for res, obj, bake_met in bake_queue:
            print(f"[BAKING] {obj.name} ({res}px, metallic={bake_met})...")
            c_p, r_p, n_p, m_p = bake_pbr_maps(obj, obj.name, res=res, bake_metallic=bake_met)
            apply_baked_pbr_material(obj, f"{obj.name}_BakedMat", c_p, r_p, n_p, m_p)

        kl.ensure_dir(MESH_DIR)
        bpy.ops.object.select_all(action="DESELECT")
        for obj in all_objs:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = all_objs[0]

        bpy.ops.export_scene.gltf(
            filepath=GLB_OUT,
            export_format="GLB",
            use_selection=True,
            export_apply=True,
            export_image_format="JPEG",
            export_jpeg_quality=88,
            export_materials="EXPORT",
        )
        size_mb = os.path.getsize(GLB_OUT) / (1024 * 1024)
        print(f"[D05 GLB EXPORTED] {GLB_OUT} ({size_mb:.2f} MB)")

    render_cycles_previews()
    kl.ensure_dir(os.path.dirname(BLEND_OUT))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[D05 SAVED] {BLEND_OUT}")

    kl.write_meta({
        "asset": "d05_kandang_ternak",
        "totalTriangles": total_tris,
        "parts": stats,
        "coplanarOverlaps": len(overlaps),
        "bboxBlenderStuds": {"min": bbox_min, "max": bbox_max, "size": bbox_size, "center": bbox_ctr},
        "doorways": doorways,
        "scaleStudToMeter": STUD,
        "blendPath": BLEND_OUT,
        "glbPath": GLB_OUT,
        "textureDir": TEX_DIR,
        "previewDir": PREV_DIR,
    }, META_OUT)
    print(f"[D05 META SAVED] {META_OUT}")


if __name__ == "__main__":
    build_all(do_bake="--bake" in sys.argv)
