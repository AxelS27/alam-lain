r"""Desa Jagad Liya (1996) — D02 Rumah Tani Selatan (Rumah Kayu Buruh Tani)
Steam-Quality Enterable 1996 Rural Central Java Wooden Farmer's House — Cycles PBR + GLB Export

Matches live gray-box footprint D02_RumahTaniSelatan (rotY=-12°, Blender +Z up, Front = -Y):
  - Scale: 1 Roblox stud = 0.28 m | Blender +Z up | Front = -Y (glTF -> Roblox +Z Front, +Y Up, +X East)
  - Main House Body: 38W x 32D studs (X: -19..+19, Y: -16..+16), NO side wing
    DECK_Z = 1.80, WALL_H = 11.00 (WALL_TOP = 12.80), Limasan ridge Z = 24.00 (kerpus top ~24.72).
  - Front Covered Veranda (Teras Kayu): 30W x 5.5D studs (X: -15..+15, Y: -21.5..-16.0)
    4 weathered teak posts on carved river-stone umpak blocks, diagonal knee braces (skoor),
    low rustic wooden rails on outer bays, wide center entry bay, stone steps to Z = 0.
  - Rear Corrugated Tin (Seng) Kitchen Lean-to Awning (+Y back side):
    Protects back doorway with real 3D corrugated ribs, timber wall ledger, purlins,
    and cantilevered angled brackets flanking outside the 5.10W rear door cutout.
  - Distinct Timber-Dominated Rustic Look (contrasts sharply against plaster D01 & D04):
    * Low mossy river-stone plinth & foundation (#696C67 / #5E645A, matte 0.92-0.96)
    * Full-height aged dark weathered teak plank walls (#4E3D2E / #5E4A38 / #3E3024, moss near base)
    * Darker aged mossy brown-terracotta Limasan clay roof (#683D2F / #5C4A3B, dedicated rib/kerpus mat)
    * Weathered corrugated tin (seng #767A7C, rust #6D5443, Roughness 0.65, Metalness 0.35)
  - Enterable 2-Room Interior (zero freestanding pillars blocking 4-player co-op!):
    * Ruang Depan (Front Living Space): Y = -15.5..+3.2, built-in rustic bale/dipan bench along West wall
    * Timber half-partition at Y = +3.5 with wide open archway (7.5W x 8.8H)
    * Dapur / Gudang (Rear Kitchen & Storage): Y = +3.8..+15.5, rustic plank counter along Back-East wall
    * Exposed wooden kuda-kuda roof trusses (mathematically verified: 0 vertices poke through roof slopes!)
  - Standardized Reusable Kit Door Cutouts (NO doors or kusen baked inside GLB!):
      * Front Main Door    (-Y): 5.10W x 8.25H at (X = 0.0, Y = -16.0, Z = 1.80..10.05) -> Door_Wood_Plank_1996
      * Rear Kitchen Door  (+Y): 5.10W x 8.25H at (X = 0.0, Y = +16.0, Z = 1.80..10.05) -> Door_Wood_Plank_1996
  - Convex-split MeshParts (11 objects):
      d02_plinth_floor, d02_veranda, d02_wall_front, d02_wall_back, d02_wall_left, d02_wall_right,
      d02_int_partition_bale, d02_roof_trusses, d02_roof_main, d02_back_awning, d02_windows_trim

Run headless (4-thread hygiene for parallel Blender jobs):
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/d02_rumah_tani_selatan.py -- --bake
"""

import math
import os
import sys
import json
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
ASSET_NAME = "d02_rumah_tani_selatan"
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", ASSET_NAME)
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", ASSET_NAME)
BLEND_OUT = os.path.join(ROOT_DIR, "build", f"{ASSET_NAME}_master.blend")
GLB_OUT = os.path.join(MESH_DIR, f"{ASSET_NAME}.glb")
META_OUT = os.path.join(ROOT_DIR, "build", f"{ASSET_NAME}_meta.json")

# Thread hygiene (4 parallel jobs on 16-thread / 15.3 GB machine)
RENDER_THREADS = 4
PREVIEW_SAMPLES = 20
BAKE_SAMPLES = 4

# =============================================================================
# MASTER ARCHITECTURAL CONSTANTS (Roblox Studs; 1 stud = 0.28 m; +Z up; Front = -Y)
# =============================================================================
DECK_Z = 1.80
EXT_T = 1.00                 # Exact match to doors_1996_kit.py WALL_T = 1.00

# Main Rectangular Rustic Farmer's House: 38W x 32D
MX0, MX1 = -19.0, 19.0
MY0, MY1 = -16.0, 16.0
WALL_H = 11.00
WALL_TOP = DECK_Z + WALL_H   # 12.80
DADO_Z = 5.20                # Horizontal aged plank dado height (with moss staining at base)

# Front Covered Veranda (Teras Kayu): 30W x 5.5D on -Y front
PX0, PX1 = -15.0, 15.0
PY0, PY1 = -21.5, -16.0

# Exact Reusable Door Kit Cutouts (Door_Wood_Plank_1996: 5.10W x 8.25H — NO doors/kusen baked!)
DOOR_W = 5.10
DOOR_H = 8.25
FRONT_DOOR_X = 0.0
BACK_DOOR_X = 0.0

# Interior Half-Partition separating Ruang Depan <-> Dapur/Gudang
INT_Y = 3.50
INT_T = 0.60
ARCH_X = 0.0
ARCH_W = 7.50                # X: -3.75..+3.75
ARCH_H = 8.80                # Z: 1.80..10.60
PART_TOP_Z = 10.60           # Plank wing top; cap rail up to 11.18 (open truss space above!)

# Main 4-Slope Limasan Terracotta Roof (darker mossy aged clay)
M_OH = 2.60
M_EX0, M_EX1 = MX0 - M_OH, MX1 + M_OH    # -21.60 .. +21.60 (43.2W)
M_EY0, M_EY1 = MY0 - M_OH, MY1 + M_OH    # -18.60 .. +18.60 (37.2D)
M_RX0, M_RX1 = -6.50, 6.50               # 13.0 ridge (classic Limasan proportion)
M_RY = 0.0
M_EAVE_Z = 13.40                         # Thick 0.48 -> bottom 12.92; fascia bottom 12.80
M_RIDGE_Z = 24.00                        # Kerpus cap top ~24.72 studs!
M_ROOF_THICK = 0.48

# Veranda Lean-to Terracotta Skirt Roof (steps cleanly below main fascia bottom 12.80!)
P_Y_TOP, P_Z_TOP = MY0 - 0.52, 12.42     # Tucked outside front wall trim
P_Y_BOT, P_Z_BOT = PY0 - 1.30, 10.30     # Overhang 1.30 past veranda edge (Y=-22.80)
P_ROOF_THICK = 0.34

# Rear Kitchen Corrugated Tin (Seng) Lean-to Awning (+Y)
AWN_X0, AWN_X1 = -6.80, 6.80             # 13.6W protecting rear door (-2.55..+2.55) + flanking brackets
AWN_Y0, AWN_Y1 = MY1 + 0.54, MY1 + 6.00  # 16.54 .. 22.00 (5.46D)
AWN_Z0, AWN_Z1 = 11.72, 10.05            # Slopes down toward back yard (+Y)

# Windows: (axis, coord, center, width, z0, z1, has_shutters, out_sign, tag)
# Verified strictly clear of framing posts (±6.20), partition (Y=+3.50), awning (-6.80..+6.80), and bale!
WINDOWS = [
    # Front wall (-Y = -16.0): flanking main entrance under veranda
    ("Y", MY0, -10.50, 4.40, 5.45, 9.20, True, -1, "front_w"),
    ("Y", MY0,  10.50, 4.40, 5.45, 9.20, True, -1, "front_e"),
    # Back wall (+Y = +16.0): flanking rear tin awning (-6.8..+6.8) cleanly!
    ("Y", MY1, -10.50, 3.60, 6.20, 9.20, True, +1, "back_w"),
    ("Y", MY1,  10.50, 4.00, 5.65, 9.10, True, +1, "back_e_kitchen"),
    # West wall (-X = -19.0): living room window above bale/dipan + kitchen side window
    ("X", MX0,  -6.50, 4.40, 5.45, 9.20, True, -1, "west_living"),
    ("X", MX0,   9.80, 3.60, 5.85, 9.20, True, -1, "west_kitchen"),
    # East wall (+X = +19.0): living room window + kitchen side window
    ("X", MX1,  -6.50, 4.40, 5.45, 9.20, True, +1, "east_living"),
    ("X", MX1,   9.80, 3.60, 5.85, 9.20, True, +1, "east_kitchen"),
]

# High Krepyak Wooden Louver Vent Bays: (axis, coord, s0, s1, z0, z1)
# Tucked cleanly strictly BETWEEN framing posts & above windows (zero post slicing!)
VENTS = [
    # Back wall upper bays (outside awning -6.8..+6.8 & strictly inside outer posts ±16.00!)
    ("Y", MY1, -15.40, -8.20, 10.65, 11.75),
    ("Y", MY1,   8.20, 15.40, 10.65, 11.75),
    # West wall upper bays (strictly between posts -11.60..-1.40 and partition +3.50..corner!)
    ("X", MX0, -11.00, -2.00, 10.65, 11.75),
    ("X", MX0,   5.60, 13.80, 10.65, 11.75),
    # East wall upper bays (strictly between posts -11.60..-1.40 and partition +3.50..corner!)
    ("X", MX1, -11.00, -2.00, 10.65, 11.75),
    ("X", MX1,   5.60, 13.80, 10.65, 11.75),
]


# =============================================================================
# MATHEMATICAL ROOF HELPER & TRUSS CLEARANCE VERIFIER
# =============================================================================
def main_roof_z(x: float, y: float) -> float:
    """Exact top surface Z of the 4-slope Main Limasan roof."""
    ty = abs(y - M_RY) / (M_EY1 - M_RY)
    dx = max(0.0, abs(x) - M_RX1)
    tx = dx / (M_EX1 - M_RX1)
    return M_RIDGE_Z - (M_RIDGE_Z - M_EAVE_Z) * max(tx, ty)


def verify_truss_roof_clearance(truss_obj):
    """Mathematically verify 0 truss vertices poke through or touch the underside of the Limasan roof."""
    poking = []
    min_clearance = 999.0
    mw = truss_obj.matrix_world
    for v in truss_obj.data.vertices:
        wc = mw @ v.co
        xs, ys, zs = wc.x / STUD, wc.y / STUD, wc.z / STUD
        if zs <= WALL_TOP + 0.05:
            continue
        roof_under = main_roof_z(xs, ys) - M_ROOF_THICK
        clr = roof_under - zs
        if clr < min_clearance:
            min_clearance = clr
        if clr <= 0.02:
            poking.append((round(xs, 2), round(ys, 2), round(zs, 2), round(roof_under, 2), round(clr, 3)))
    print(f"[TRUSS ROOF CLEARANCE] poking_verts={len(poking)}  min_clearance_studs={min_clearance:.3f}")
    if poking:
        for p in poking[:10]:
            print("  [POKE]", p)
        raise ValueError(f"Roof truss clearance failed: {len(poking)} vertices poke roof underside!")


# =============================================================================
# CLOSED-SOLID GEOMETRY PRIMITIVES (Zero Z-Fighting, Outward Normals)
# =============================================================================
def _apply_thread_hygiene():
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = RENDER_THREADS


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
    """Exact point-to-point closed-solid beam (cannot flip or reverse!)."""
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


def add_tri_slab(bm, p0, p1, p2, thick, mat_idx):
    """Closed-solid sloped triangular hip plate from 3 top corner points in studs (CCW from +Z)."""
    bot = [bm.verts.new((p[0] * STUD, p[1] * STUD, (p[2] - thick) * STUD)) for p in (p0, p1, p2)]
    top = [bm.verts.new((p[0] * STUD, p[1] * STUD, p[2] * STUD)) for p in (p0, p1, p2)]
    for verts in [
        (bot[0], bot[2], bot[1]),
        (top[0], top[1], top[2]),
        (bot[0], bot[1], top[1], top[0]),
        (bot[1], bot[2], top[2], top[1]),
        (bot[2], bot[0], top[0], top[2]),
    ]:
        f = bm.faces.new(verts)
        f.material_index = mat_idx


def add_sloped_slab_y(bm, x0, x1, y0, z0, y1, z1, thick, mat_idx):
    add_quad_slab(bm, (x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1), thick, mat_idx)


def add_slat_tilted(bm, axis, coord, s0, s1, zc, depth, thick, tilt_deg, mat_idx):
    """Closed-solid tilted krepyak louver slat aligned strictly inside vent bay."""
    ang = math.radians(tilt_deg)
    length = (s1 - s0) * STUD
    if length < 1e-4:
        return
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    if axis == "Y":
        cx = (s0 + s1) * 0.5 * STUD
        rot = Matrix.Rotation(ang, 4, "X")
        mat = Matrix.Translation((cx, coord * STUD, zc * STUD)) @ rot @ Matrix.Diagonal((length, depth * STUD, thick * STUD, 1.0))
    else:
        cy = (s0 + s1) * 0.5 * STUD
        rot = Matrix.Rotation(ang, 4, "Y")
        mat = Matrix.Translation((coord * STUD, cy, zc * STUD)) @ rot @ Matrix.Diagonal((depth * STUD, length, thick * STUD, 1.0))
    bmesh.ops.transform(bm, matrix=mat, verts=verts)
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx


def add_timber_wall(bm, axis, coord, t, a0, a1, z_bot, z_dado, z_top, openings, mi):
    """Exact 2D rectangular decomposition around openings -> horizontal plank dado + vertical aged teak boards.
    Guarantees ZERO overlapping coplanar faces and ZERO non-manifold edges."""
    ht = t * 0.5
    xs = sorted(
        {round(a0, 4), round(a1, 4)}
        | {round(max(a0, oc - ow * 0.5), 4) for (oc, ow, _, _) in openings}
        | {round(min(a1, oc + ow * 0.5), 4) for (oc, ow, _, _) in openings}
    )
    zs = sorted(
        {round(z_bot, 4), round(z_dado, 4), round(z_top, 4)}
        | {round(max(z_bot, oz0), 4) for (_, _, oz0, _) in openings}
        | {round(min(z_top, oz1), 4) for (_, _, _, oz1) in openings}
    )

    def _is_open(sm, zm):
        for (oc, ow, oz0, oz1) in openings:
            if (oc - ow * 0.5 + 1e-4) < sm < (oc + ow * 0.5 - 1e-4) and (oz0 + 1e-4) < zm < (oz1 - 1e-4):
                return True
        return False

    def _band_mat(zm):
        return mi["plank_dado"] if zm < z_dado else mi["plank_wall"]

    for i in range(len(xs) - 1):
        s0, s1 = xs[i], xs[i + 1]
        if s1 - s0 < 1e-3:
            continue
        sm = (s0 + s1) * 0.5
        run_z0, run_z1, run_m = None, None, None
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            if zb - za < 1e-3:
                continue
            zm = (za + zb) * 0.5
            if _is_open(sm, zm):
                if run_m is not None:
                    if axis == "Y":
                        add_box(bm, s0, s1, coord - ht, coord + ht, run_z0, run_z1, run_m)
                    else:
                        add_box(bm, coord - ht, coord + ht, s0, s1, run_z0, run_z1, run_m)
                    run_m = None
                continue
            m = _band_mat(zm)
            if run_m == m and abs(za - run_z1) < 1e-3:
                run_z1 = zb
            else:
                if run_m is not None:
                    if axis == "Y":
                        add_box(bm, s0, s1, coord - ht, coord + ht, run_z0, run_z1, run_m)
                    else:
                        add_box(bm, coord - ht, coord + ht, s0, s1, run_z0, run_z1, run_m)
                run_z0, run_z1, run_m = za, zb, m
        if run_m is not None:
            if axis == "Y":
                add_box(bm, s0, s1, coord - ht, coord + ht, run_z0, run_z1, run_m)
            else:
                add_box(bm, coord - ht, coord + ht, s0, s1, run_z0, run_z1, run_m)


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
                if norm1.dot(norm2) < 0.995:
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
# GROUNDED 1996 RUSTIC TIMBER MATTE PBR MATERIALS (docs/art-style-spec.md)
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
    """Direction-aware (horizontal, Z) coord so perpendicular walls NEVER stretch or speckle!"""
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    n_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], n_sep.inputs["Vector"])
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = "ABSOLUTE"
    nt.links.new(n_sep.outputs["X"], abs_nx.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    nt.links.new(abs_nx.outputs["Value"], gt.inputs[0])

    p_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc_obj, p_sep.inputs["Vector"])
    mix_h = nt.nodes.new("ShaderNodeMix"); mix_h.data_type = "FLOAT"
    nt.links.new(gt.outputs["Value"], mix_h.inputs["Factor"])
    nt.links.new(p_sep.outputs["X"], mix_h.inputs["A"])
    nt.links.new(p_sep.outputs["Y"], mix_h.inputs["B"])

    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mix_h.outputs["Result"], comb.inputs["X"])
    nt.links.new(p_sep.outputs["Z"], comb.inputs["Y"])
    return comb.outputs["Vector"], p_sep.outputs["Z"]


def _wire_ao_mul(nt, color_out, dist_m=0.45, strength=0.34):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = True
    ao.inputs["Distance"].default_value = dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    v = 1.0 - strength
    ramp.color_ramp.elements[0].position = 0.0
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


def _wire_base_moss(nt, color_out, z_out, z_low_stud=1.8, z_hi_stud=3.9, moss_hex="#4F5A46", max_fac=0.42):
    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.clamp = True
    map_r.inputs["From Min"].default_value = z_low_stud * STUD
    map_r.inputs["From Max"].default_value = z_hi_stud * STUD
    map_r.inputs["To Min"].default_value = max_fac
    map_r.inputs["To Max"].default_value = 0.0
    nt.links.new(z_out, map_r.inputs["Value"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.8; n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    mul_f = nt.nodes.new("ShaderNodeMath"); mul_f.operation = "MULTIPLY"
    nt.links.new(map_r.outputs["Result"], mul_f.inputs[0])
    nt.links.new(n.outputs["Fac"], mul_f.inputs[1])

    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = "RGBA"
    mix_m.inputs["B"].default_value = kl.hex_to_linear(moss_hex)
    nt.links.new(mul_f.outputs["Value"], mix_m.inputs["Factor"])
    nt.links.new(color_out, mix_m.inputs["A"])
    return mix_m.outputs["Result"]


def make_plank_wall_mat(name, vertical=True, hi="#5E4A38", lo="#3E3024", moss_z=(1.8, 3.8), moss_fac=0.0):
    """Weathered aged Javanese teak plank wall with realistic board seams, subtle per-plank value shifts,
    directional grain, and optional damp moss near the plinth base."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    uv_wall, z_out = _wall_horiz_coord(nt, tc.outputs["Object"])

    # Plank seams + subtle per-board variation using TexBrick
    brick = nt.nodes.new("ShaderNodeTexBrick")
    if vertical:
        # Continuous full-height rustic boards running unbroken from dado rail to top plate!
        brick.offset = 0.0
        brick.offset_frequency = 1
        brick.inputs["Scale"].default_value = 3.2
        brick.inputs["Brick Width"].default_value = 0.25
        brick.inputs["Row Height"].default_value = 12.0
    else:
        brick.offset = 0.45
        brick.offset_frequency = 2
        brick.inputs["Scale"].default_value = 3.0
        brick.inputs["Brick Width"].default_value = 3.20
        brick.inputs["Row Height"].default_value = 0.28
    brick.inputs["Mortar Size"].default_value = 0.022
    brick.inputs["Color1"].default_value = kl.hex_to_linear(hi)
    brick.inputs["Color2"].default_value = kl.hex_to_linear(lo)
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#261D15")
    nt.links.new(uv_wall, brick.inputs["Vector"])

    # Directional wood grain noise stretched along board direction
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (13.0, 2.0, 10.0) if vertical else (2.0, 13.0, 10.0)
    nt.links.new(uv_wall, mp.inputs["Vector"])
    n_grain = nt.nodes.new("ShaderNodeTexNoise")
    n_grain.inputs["Scale"].default_value = 3.8; n_grain.inputs["Detail"].default_value = 9.0
    n_grain.inputs["Roughness"].default_value = 0.68
    nt.links.new(mp.outputs["Vector"], n_grain.inputs["Vector"])

    # Multiply subtle grain tone over per-board albedo
    g_ramp = nt.nodes.new("ShaderNodeValToRGB")
    g_ramp.color_ramp.elements[0].position = 0.20; g_ramp.color_ramp.elements[0].color = (0.72, 0.72, 0.72, 1.0)
    g_ramp.color_ramp.elements[1].position = 0.80; g_ramp.color_ramp.elements[1].color = (1.14, 1.12, 1.08, 1.0)
    nt.links.new(n_grain.outputs["Fac"], g_ramp.inputs["Fac"])

    mul_g = nt.nodes.new("ShaderNodeMix"); mul_g.data_type = "RGBA"; mul_g.blend_type = "MULTIPLY"
    mul_g.inputs["Factor"].default_value = 0.65
    nt.links.new(brick.outputs["Color"], mul_g.inputs[6])
    nt.links.new(g_ramp.outputs["Color"], mul_g.inputs[7])

    col = mul_g.outputs[2]
    if moss_fac > 0.0:
        col = _wire_base_moss(nt, col, z_out, moss_z[0], moss_z[1], "#4E5A46", moss_fac)
    ao_col = _wire_ao_mul(nt, col, 0.45, 0.36)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])

    # Matte weathered wood roughness variation (0.86..0.95)
    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = "FLOAT"
    mix_r.inputs["A"].default_value = 0.86
    mix_r.inputs["B"].default_value = 0.95
    nt.links.new(n_grain.outputs["Fac"], mix_r.inputs["Factor"])
    nt.links.new(mix_r.outputs["Result"], bsdf.inputs["Roughness"])

    # Combined plank seam + wood grain bump
    b_mix = nt.nodes.new("ShaderNodeMath"); b_mix.operation = "MULTIPLY_ADD"
    b_mix.inputs[1].default_value = 0.65
    nt.links.new(brick.outputs["Fac"], b_mix.inputs[0])
    nt.links.new(n_grain.outputs["Fac"], b_mix.inputs[2])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.42; bump.inputs["Distance"].default_value = 0.018
    nt.links.new(b_mix.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_wood_mat(name, hi="#4E3D2E", lo="#33271D", rough=0.89):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6.0, 6.0, 2.2)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 5.0; n.inputs["Detail"].default_value = 9.0
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(hi)
    mix.inputs["B"].default_value = kl.hex_to_linear(lo)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.38, 0.32)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.30; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_wood_floor_mat(name):
    """Wide aged Javanese teak floorboards running along X with muted dark seams (calm, low eye-strain)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    p_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], p_sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(p_sep.outputs["X"], comb.inputs["X"])
    nt.links.new(p_sep.outputs["Y"], comb.inputs["Y"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.45
    brick.inputs["Scale"].default_value = 2.6
    brick.inputs["Brick Width"].default_value = 3.20
    brick.inputs["Row Height"].default_value = 0.34
    brick.inputs["Mortar Size"].default_value = 0.018
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#5B4736")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#483729")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#2B2018")
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    n_g = nt.nodes.new("ShaderNodeTexNoise")
    n_g.inputs["Scale"].default_value = 4.2; n_g.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_g.inputs["Vector"])
    mix_d = nt.nodes.new("ShaderNodeMix"); mix_d.data_type = "RGBA"
    mix_d.inputs["Factor"].default_value = 0.24
    mix_d.inputs["B"].default_value = kl.hex_to_linear("#3C3025")
    nt.links.new(n_g.outputs["Fac"], mix_d.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mix_d.inputs["A"])

    ao_col = _wire_ao_mul(nt, mix_d.outputs["Result"], 0.60, 0.35)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32; bump.inputs["Distance"].default_value = 0.014
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_river_stone_mat(name):
    """Low mossy river-stone (batu kali) plinth & steps (#696C67 / #5E645A, matte 0.92-0.96)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    p_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], p_sep.inputs["Vector"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 3.8
    vor.inputs["Randomness"].default_value = 0.78
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 3.6; n.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    # Grounded muted river-stone mortar crevices (subtle, realistic — never cartoonish mosaic!)
    edge_r = nt.nodes.new("ShaderNodeValToRGB")
    edge_r.color_ramp.elements[0].position = 0.015; edge_r.color_ramp.elements[0].color = kl.hex_to_linear("#5B5E58")
    edge_r.color_ramp.elements[1].position = 0.085; edge_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(vor.outputs["Distance"], edge_r.inputs["Fac"])

    mix_s = nt.nodes.new("ShaderNodeMix"); mix_s.data_type = "RGBA"
    mix_s.inputs["A"].default_value = kl.hex_to_linear("#6E716B")
    mix_s.inputs["B"].default_value = kl.hex_to_linear("#5A5F56")
    nt.links.new(n.outputs["Fac"], mix_s.inputs["Factor"])

    mul_m = nt.nodes.new("ShaderNodeMix"); mul_m.data_type = "RGBA"; mul_m.blend_type = "MULTIPLY"
    mul_m.inputs["Factor"].default_value = 0.52
    nt.links.new(mix_s.outputs["Result"], mul_m.inputs[6])
    nt.links.new(edge_r.outputs["Color"], mul_m.inputs[7])

    moss_col = _wire_base_moss(nt, mul_m.outputs[2], p_sep.outputs["Z"], 0.0, 1.55, "#4E5A45", 0.44)
    ao_col = _wire_ao_mul(nt, moss_col, 0.45, 0.34)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.36; bump.inputs["Distance"].default_value = 0.020
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_dark_mat(name):
    """Darker aged mossy brown-terracotta Limasan roof tiles (#683D2F / #5C4A3B, matte 0.86-0.94)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    n_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], n_sep.inputs["Vector"])
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = "ABSOLUTE"
    nt.links.new(n_sep.outputs["X"], abs_nx.inputs[0])
    abs_ny = nt.nodes.new("ShaderNodeMath"); abs_ny.operation = "ABSOLUTE"
    nt.links.new(n_sep.outputs["Y"], abs_ny.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    nt.links.new(abs_nx.outputs["Value"], gt.inputs[0])
    nt.links.new(abs_ny.outputs["Value"], gt.inputs[1])

    p_sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], p_sep.inputs["Vector"])
    mix_u = nt.nodes.new("ShaderNodeMix"); mix_u.data_type = "FLOAT"
    nt.links.new(gt.outputs["Value"], mix_u.inputs["Factor"])
    nt.links.new(p_sep.outputs["X"], mix_u.inputs["A"])
    nt.links.new(p_sep.outputs["Y"], mix_u.inputs["B"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mix_u.outputs["Result"], comb.inputs["X"])
    nt.links.new(p_sep.outputs["Z"], comb.inputs["Y"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 4.6
    brick.inputs["Brick Width"].default_value = 0.36
    brick.inputs["Row Height"].default_value = 0.42
    brick.inputs["Mortar Size"].default_value = 0.030
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#683D2F")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#5C4A3B")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#31241B")
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 1.9; n_moss.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])
    r_m = nt.nodes.new("ShaderNodeValToRGB")
    r_m.color_ramp.elements[0].position = 0.50; r_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_m.color_ramp.elements[1].position = 0.76; r_m.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)
    nt.links.new(n_moss.outputs["Fac"], r_m.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["B"].default_value = kl.hex_to_linear("#484C38")
    nt.links.new(r_m.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])

    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.45, 0.36)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.46; bump.inputs["Distance"].default_value = 0.022
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_genteng_rib_dark_mat(name):
    """Dedicated terracotta tile-lip / kerpus ridge-cap material (NO horizontal Z mortar stripes!)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")

    n_var = nt.nodes.new("ShaderNodeTexNoise")
    n_var.inputs["Scale"].default_value = 3.4; n_var.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_var.inputs["Vector"])
    mix_t = nt.nodes.new("ShaderNodeMix"); mix_t.data_type = "RGBA"
    mix_t.inputs["A"].default_value = kl.hex_to_linear("#683D2F")
    mix_t.inputs["B"].default_value = kl.hex_to_linear("#5C4A3B")
    nt.links.new(n_var.outputs["Fac"], mix_t.inputs["Factor"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 1.9; n_moss.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])
    r_m = nt.nodes.new("ShaderNodeValToRGB")
    r_m.color_ramp.elements[0].position = 0.54; r_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_m.color_ramp.elements[1].position = 0.78; r_m.color_ramp.elements[1].color = (0.48, 0.48, 0.48, 1.0)
    nt.links.new(n_moss.outputs["Fac"], r_m.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["B"].default_value = kl.hex_to_linear("#484C38")
    nt.links.new(r_m.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(mix_t.outputs["Result"], mix.inputs["A"])

    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.35, 0.28)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32; bump.inputs["Distance"].default_value = 0.016
    nt.links.new(n_var.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_seng_mat(name):
    """Weathered corrugated tin (seng #767A7C, rust #6D5443 streaks flowing down-slope along +Y!).
    Roughness = 0.65 (tin) -> 0.80 (rust), Metalness = 0.35 (tin) -> 0.12 (rust)."""
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Directional rust streaks along slope Y
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (8.5, 1.5, 4.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n_rust = nt.nodes.new("ShaderNodeTexNoise")
    n_rust.inputs["Scale"].default_value = 2.6; n_rust.inputs["Detail"].default_value = 9.0
    nt.links.new(mp.outputs["Vector"], n_rust.inputs["Vector"])

    r_fac = nt.nodes.new("ShaderNodeValToRGB")
    r_fac.color_ramp.elements[0].position = 0.50; r_fac.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    r_fac.color_ramp.elements[1].position = 0.72; r_fac.color_ramp.elements[1].color = (0.76, 0.76, 0.76, 1.0)
    nt.links.new(n_rust.outputs["Fac"], r_fac.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear("#767A7C")
    mix.inputs["B"].default_value = kl.hex_to_linear("#6D5443")
    nt.links.new(r_fac.outputs["Color"], mix.inputs["Factor"])

    ao_col = _wire_ao_mul(nt, mix.outputs["Result"], 0.35, 0.28)
    nt.links.new(ao_col, bsdf.inputs["Base Color"])

    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = "FLOAT"
    mix_r.inputs["A"].default_value = 0.65
    mix_r.inputs["B"].default_value = 0.80
    nt.links.new(r_fac.outputs["Color"], mix_r.inputs["Factor"])
    nt.links.new(mix_r.outputs["Result"], bsdf.inputs["Roughness"])

    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = "FLOAT"
    mix_m.inputs["A"].default_value = 0.35
    mix_m.inputs["B"].default_value = 0.12
    nt.links.new(r_fac.outputs["Color"], mix_m.inputs["Factor"])
    nt.links.new(mix_m.outputs["Result"], bsdf.inputs["Metallic"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.24; bump.inputs["Distance"].default_value = 0.011
    nt.links.new(n_rust.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_materials():
    defs = [
        ("stone",        lambda: make_river_stone_mat("D02_MossyRiverStone")),
        ("plank_dado",   lambda: make_plank_wall_mat("D02_PlankDado", vertical=False, hi="#4E3D2E", lo="#3A2D21", moss_z=(1.8, 3.8), moss_fac=0.44)),
        ("plank_wall",   lambda: make_plank_wall_mat("D02_PlankWall", vertical=True,  hi="#5E4A38", lo="#403125", moss_z=(1.8, 3.8), moss_fac=0.0)),
        ("teak",         lambda: make_wood_mat("D02_DarkTeak", "#4E3D2E", "#33271D", 0.89)),
        ("warm_wood",    lambda: make_wood_mat("D02_WarmWood", "#6B5642", "#4E3D2E", 0.87)),
        ("wood_floor",   lambda: make_wood_floor_mat("D02_WoodFloor")),
        ("genteng",      lambda: make_genteng_dark_mat("D02_GentengDark")),
        ("genteng_rib",  lambda: make_genteng_rib_dark_mat("D02_GentengRibDark")),
        ("seng",         lambda: make_seng_mat("D02_SengTin")),
    ]
    mats, mi = [], {}
    for idx, (k, fn) in enumerate(defs):
        mats.append(fn())
        mi[k] = idx
    return mats, mi


# =============================================================================
# 11 SEPARATED CONVEX-SPLIT ARCHITECTURAL MESHES
# =============================================================================
def build_plinth_floor(mats, mi):
    """Low mossy river-stone plinth + plank main floor + front veranda deck & stone steps + rear kitchen steps.
    ZERO coplanar Z-fighting AND zero doorway floor gaps!"""
    bm = bmesh.new()
    # 1. Main house river-stone plinth + timber plank floor slab
    add_box(bm, MX0 - 0.55, MX1 + 0.55, MY0 - 0.55, MY1 + 0.55, 0.0, DECK_Z - 0.30, mi["stone"])
    add_box(bm, MX0 - 0.45, MX1 + 0.45, MY0 - 0.45, MY1 + 0.45, DECK_Z - 0.30, DECK_Z, mi["wood_floor"])

    # 2. Front Covered Veranda (tucked seamlessly under main edge with -0.02 Z offset -> zero crack, zero Z-fighting!)
    add_box(bm, PX0 - 0.38, PX1 + 0.38, PY0 - 0.38, MY0 - 0.57, 0.0, DECK_Z - 0.33, mi["stone"])
    add_box(bm, PX0 - 0.28, PX1 + 0.28, PY0 - 0.28, MY0 - 0.40, DECK_Z - 0.32, DECK_Z - 0.02, mi["warm_wood"])
    # Front stone steps down to Z = 0 centered on doorway X = 0
    add_box(bm, -4.80, 4.80, PY0 - 1.48, PY0 - 0.40, 0.0, 1.22, mi["stone"])
    add_box(bm, -5.20, 5.20, PY0 - 2.58, PY0 - 1.50, 0.0, 0.62, mi["stone"])

    # 3. Rear Kitchen Landing & Steps (+Y back side protecting entry height)
    add_box(bm, -4.10, 4.10, MY1 + 0.57, MY1 + 3.20, 0.0, DECK_Z - 0.33, mi["stone"])
    add_box(bm, -4.00, 4.00, MY1 + 0.40, MY1 + 3.12, DECK_Z - 0.32, DECK_Z - 0.02, mi["stone"])
    add_box(bm, -3.70, 3.70, MY1 + 3.22, MY1 + 4.30, 0.0, 1.22, mi["stone"])
    add_box(bm, -4.00, 4.00, MY1 + 4.32, MY1 + 5.40, 0.0, 0.62, mi["stone"])

    return finalize_mesh("d02_plinth_floor", bm, mats)


def build_veranda(mats, mi):
    """Front Covered Veranda (Teras Kayu): 4 weathered teak posts on low river-stone umpak blocks,
    diagonal knee braces (skoor), lintel beam, tie-beams, and low rustic wooden rails on outer bays."""
    bm = bmesh.new()
    py_post = PY0 + 0.72          # -20.78
    deck_p = DECK_Z - 0.02        # 1.78
    beam_z0, beam_z1 = 9.55, 10.15  # Clear headroom 7.77 studs above veranda deck!

    posts_x = [-14.20, -5.00, 5.00, 14.20]
    for px in posts_x:
        # Low river-stone umpak block
        add_frustum(bm, px, py_post, deck_p, deck_p + 0.88, 0.62, 0.62, 0.44, 0.44, mi["stone"])
        # Main vertical weathered teak post (embeds cleanly into lintel beam!)
        add_box(bm, px - 0.36, px + 0.36, py_post - 0.36, py_post + 0.36, deck_p + 0.88, beam_z1 + 0.14, mi["teak"])
        # Diagonal knee braces (skoor) along X
        if px > -13.0:
            add_beam(bm, (px - 0.30, py_post, beam_z0 - 1.40), (px - 1.65, py_post, beam_z0 + 0.08), 0.22, 0.26, mi["teak"])
        if px < 13.0:
            add_beam(bm, (px + 0.30, py_post, beam_z0 - 1.40), (px + 1.65, py_post, beam_z0 + 0.08), 0.22, 0.26, mi["teak"])
        # Tie-beam back toward front wall (stops clear outside wall trim plane -> zero Z-fighting!)
        add_box(bm, px - 0.26, px + 0.26, py_post + 0.38, MY0 - 0.70, beam_z0 + 0.06, beam_z1 - 0.06, mi["teak"])
        # Top stub bracket supporting skirt roof underside
        add_box(bm, px - 0.24, px + 0.24, py_post - 0.24, py_post + 0.24, beam_z1 + 0.14, 10.68, mi["teak"])

    # Continuous front lintel beam
    add_box(bm, -14.88, 14.88, py_post - 0.42, py_post + 0.42, beam_z0, beam_z1, mi["teak"])

    # Low rustic timber porch rails on outer bays (leaves 10-stud central bay wide open!)
    for (rx0, rx1) in [(-13.82, -5.38), (5.38, 13.82)]:
        add_box(bm, rx0, rx1, py_post - 0.15, py_post + 0.15, deck_p + 2.75, deck_p + 3.04, mi["teak"])
        add_box(bm, rx0, rx1, py_post - 0.13, py_post + 0.13, deck_p + 0.56, deck_p + 0.80, mi["teak"])
        for frac in (0.20, 0.40, 0.60, 0.80):
            sx = rx0 + (rx1 - rx0) * frac
            add_box(bm, sx - 0.12, sx + 0.12, py_post - 0.11, py_post + 0.11, deck_p + 0.80, deck_p + 2.75, mi["warm_wood"])

    return finalize_mesh("d02_veranda", bm, mats)


def build_exterior_walls(mats, mi):
    """4 separated pure-convex timber-dominated exterior walls.
    EXACT 5.10W x 8.25H frameless door cutouts on Front (-Y) and Back (+Y) for Door_Wood_Plank_1996!"""
    ht = EXT_T * 0.5  # 0.50

    # --- 1. Front Wall (Y = -16.0, X: -18.34..+18.34) ---
    bm_f = bmesh.new()
    f_ops = [(FRONT_DOOR_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H)]
    for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS:
        if ax == "Y" and abs(coord - MY0) < 0.1:
            f_ops.append((c, w, z0, z1))
    add_timber_wall(bm_f, "Y", MY0, EXT_T, MX0 + 0.66, MX1 - 0.66, DECK_Z, DADO_Z, WALL_TOP, f_ops, mi)
    # Exterior vertical framing studs (aligned with bay posts ±6.20, outer ±16.00 clear of back vents!)
    for px in (-16.00, -6.20, 6.20, 16.00):
        add_box(bm_f, px - 0.22, px + 0.22, MY0 - ht - 0.16, MY0 - ht - 0.02, DECK_Z + 0.01, WALL_TOP - 0.60, mi["teak"])
    # Subtle door-flanking exterior trim posts (well outside 5.10W doorway: ±3.45 -> 0.90 clear of cutout!)
    for px in (-3.45, 3.45):
        add_box(bm_f, px - 0.18, px + 0.18, MY0 - ht - 0.14, MY0 - ht - 0.02, DECK_Z + 0.01, P_Z_TOP - 0.50, mi["teak"])
    # Proud horizontal dado rail segmented cleanly BETWEEN vertical studs & door!
    for (bx0, bx1) in [(MX0 + 0.70, -16.24), (-15.76, -6.44), (-5.96, -3.65), (3.65, 5.96), (6.44, 15.76), (16.24, MX1 - 0.70)]:
        add_box(bm_f, bx0, bx1, MY0 - ht - 0.14, MY0 - ht - 0.02, DADO_Z - 0.16, DADO_Z + 0.16, mi["teak"])
    # Interior horizontal dado cap (skips door cutout!)
    for (bx0, bx1) in [(MX0 + 0.70, -2.60), (2.60, MX1 - 0.70)]:
        add_box(bm_f, bx0, bx1, MY0 + ht + 0.02, MY0 + ht + 0.12, DADO_Z - 0.14, DADO_Z + 0.14, mi["teak"])
    # Top wall plate beams (outside & inside)
    add_box(bm_f, MX0 + 0.70, MX1 - 0.70, MY0 - ht - 0.18, MY0 - ht - 0.02, WALL_TOP - 0.58, WALL_TOP - 0.01, mi["teak"])
    add_box(bm_f, MX0 + 0.70, MX1 - 0.70, MY0 + ht + 0.02, MY0 + ht + 0.22, WALL_TOP - 0.58, WALL_TOP - 0.01, mi["teak"])
    wall_front = finalize_mesh("d02_wall_front", bm_f, mats)

    # --- 2. Back Wall (Y = +16.0, X: -18.34..+18.34) ---
    bm_b = bmesh.new()
    b_ops = [(BACK_DOOR_X, DOOR_W, DECK_Z, DECK_Z + DOOR_H)]
    for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS:
        if ax == "Y" and abs(coord - MY1) < 0.1:
            b_ops.append((c, w, z0, z1))
    for (ax, c, s0, s1, z0, z1) in VENTS:
        if ax == "Y" and abs(c - MY1) < 0.1:
            b_ops.append(((s0 + s1) * 0.5, s1 - s0, z0, z1))
    add_timber_wall(bm_b, "Y", MY1, EXT_T, MX0 + 0.66, MX1 - 0.66, DECK_Z, DADO_Z, WALL_TOP, b_ops, mi)
    for px in (-16.00, -6.20, 6.20, 16.00):
        add_box(bm_b, px - 0.22, px + 0.22, MY1 + ht + 0.02, MY1 + ht + 0.16, DECK_Z + 0.01, WALL_TOP - 0.60, mi["teak"])
    # Dado rail segmented cleanly between studs & door
    for (bx0, bx1) in [(MX0 + 0.70, -16.24), (-15.76, -6.44), (-5.96, -2.62), (2.62, 5.96), (6.44, 15.76), (16.24, MX1 - 0.70)]:
        add_box(bm_b, bx0, bx1, MY1 + ht + 0.02, MY1 + ht + 0.14, DADO_Z - 0.16, DADO_Z + 0.16, mi["teak"])
    for (bx0, bx1) in [(MX0 + 0.70, -2.60), (2.60, MX1 - 0.70)]:
        add_box(bm_b, bx0, bx1, MY1 - ht - 0.12, MY1 - ht - 0.02, DADO_Z - 0.14, DADO_Z + 0.14, mi["teak"])
    add_box(bm_b, MX0 + 0.70, MX1 - 0.70, MY1 + ht + 0.02, MY1 + ht + 0.18, WALL_TOP - 0.58, WALL_TOP - 0.01, mi["teak"])
    add_box(bm_b, MX0 + 0.70, MX1 - 0.70, MY1 - ht - 0.22, MY1 - ht - 0.02, WALL_TOP - 0.58, WALL_TOP - 0.01, mi["teak"])
    wall_back = finalize_mesh("d02_wall_back", bm_b, mats)

    # --- 3. Left / West Wall (X = -19.0, Y: -15.34..+15.34) ---
    bm_l = bmesh.new()
    l_ops = []
    for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS:
        if ax == "X" and abs(coord - MX0) < 0.1:
            l_ops.append((c, w, z0, z1))
    for (ax, c, s0, s1, z0, z1) in VENTS:
        if ax == "X" and abs(c - MX0) < 0.1:
            l_ops.append(((s0 + s1) * 0.5, s1 - s0, z0, z1))
    add_timber_wall(bm_l, "X", MX0, EXT_T, MY0 + 0.66, MY1 - 0.66, DECK_Z, DADO_Z, WALL_TOP, l_ops, mi)
    # Corner teak pilasters stepping proudly outside walls (taller ±0.01 -> zero Z-fighting!)
    for py in (MY0, MY1):
        add_box(bm_l, MX0 - ht - 0.18, MX0 + ht + 0.18, py - ht - 0.18, py + ht + 0.18, DECK_Z - 0.01, WALL_TOP + 0.01, mi["teak"])
    # Vertical framing studs aligned with interior partition (Y=+3.50) & outer bay
    for py in (-11.60, -1.40, INT_Y):
        add_box(bm_l, MX0 - ht - 0.16, MX0 - ht - 0.02, py - 0.22, py + 0.22, DECK_Z + 0.01, WALL_TOP - 0.60, mi["teak"])
    for (by0, by1) in [(MY0 + 0.70, -11.84), (-11.36, -1.64), (-1.16, INT_Y - 0.24), (INT_Y + 0.24, MY1 - 0.70)]:
        add_box(bm_l, MX0 - ht - 0.14, MX0 - ht - 0.02, by0, by1, DADO_Z - 0.16, DADO_Z + 0.16, mi["teak"])
    add_box(bm_l, MX0 - ht - 0.18, MX0 - ht - 0.02, MY0 + 0.70, MY1 - 0.70, WALL_TOP - 0.58, WALL_TOP - 0.01, mi["teak"])
    add_box(bm_l, MX0 + ht + 0.02, MX0 + ht + 0.22, MY0 + 0.70, MY1 - 0.70, WALL_TOP - 0.58, WALL_TOP - 0.01, mi["teak"])
    wall_left = finalize_mesh("d02_wall_left", bm_l, mats)

    # --- 4. Right / East Wall (X = +19.0, Y: -15.34..+15.34) ---
    bm_r = bmesh.new()
    r_ops = []
    for (ax, coord, c, w, z0, z1, _, _, _) in WINDOWS:
        if ax == "X" and abs(coord - MX1) < 0.1:
            r_ops.append((c, w, z0, z1))
    for (ax, c, s0, s1, z0, z1) in VENTS:
        if ax == "X" and abs(c - MX1) < 0.1:
            r_ops.append(((s0 + s1) * 0.5, s1 - s0, z0, z1))
    add_timber_wall(bm_r, "X", MX1, EXT_T, MY0 + 0.66, MY1 - 0.66, DECK_Z, DADO_Z, WALL_TOP, r_ops, mi)
    for py in (MY0, MY1):
        add_box(bm_r, MX1 - ht - 0.18, MX1 + ht + 0.18, py - ht - 0.18, py + ht + 0.18, DECK_Z - 0.01, WALL_TOP + 0.01, mi["teak"])
    for py in (-11.60, -1.40, INT_Y):
        add_box(bm_r, MX1 + ht + 0.02, MX1 + ht + 0.16, py - 0.22, py + 0.22, DECK_Z + 0.01, WALL_TOP - 0.60, mi["teak"])
    for (by0, by1) in [(MY0 + 0.70, -11.84), (-11.36, -1.64), (-1.16, INT_Y - 0.24), (INT_Y + 0.24, MY1 - 0.70)]:
        add_box(bm_r, MX1 + ht + 0.02, MX1 + ht + 0.14, by0, by1, DADO_Z - 0.16, DADO_Z + 0.16, mi["teak"])
    add_box(bm_r, MX1 + ht + 0.02, MX1 + ht + 0.18, MY0 + 0.70, MY1 - 0.70, WALL_TOP - 0.58, WALL_TOP - 0.01, mi["teak"])
    add_box(bm_r, MX1 - ht - 0.22, MX1 - ht - 0.02, MY0 + 0.70, MY1 - 0.70, WALL_TOP - 0.58, WALL_TOP - 0.01, mi["teak"])
    wall_right = finalize_mesh("d02_wall_right", bm_r, mats)

    return [wall_front, wall_back, wall_left, wall_right]


def build_int_partition_bale(mats, mi):
    """Interior rustic timber carpentry (leaves massive open walking floor for co-op!):
      1. Timber half-partition at Y = +3.50 with wide open archway (7.50W x 8.80H), open above Z=11.18 to trusses!
      2. Built-in rustic wooden bale/dipan bench along West living room wall (under West window!)
      3. Rustic timber kitchen counter/prep table along Back-East wall (under rear kitchen window!)"""
    bm = bmesh.new()
    ht = INT_T * 0.5
    ax0, ax1 = ARCH_X - ARCH_W * 0.5, ARCH_X + ARCH_W * 0.5  # -3.75 .. +3.75

    # 1. Flanking timber half-partition wings (inset cleanly from floor/walls/jambs -> zero Z-fighting!)
    add_timber_wall(bm, "Y", INT_Y, INT_T, MX0 + 0.54, ax0 - 0.44, DECK_Z + 0.04, DADO_Z, PART_TOP_Z - 0.02, [], mi)
    add_timber_wall(bm, "Y", INT_Y, INT_T, ax1 + 0.44, MX1 - 0.54, DECK_Z + 0.04, DADO_Z, PART_TOP_Z - 0.02, [], mi)

    # Moulded dark teak archway jamb posts & continuous top lintel cap spanning full width
    for jx in (ax0 - 0.22, ax1 + 0.22):
        add_box(bm, jx - 0.20, jx + 0.20, INT_Y - ht - 0.14, INT_Y + ht + 0.14, DECK_Z + 0.01, PART_TOP_Z - 0.01, mi["teak"])
    add_box(bm, MX0 + 0.54, MX1 - 0.54, INT_Y - ht - 0.16, INT_Y + ht + 0.16, PART_TOP_Z + 0.01, PART_TOP_Z + 0.56, mi["teak"])
    # Vertical decorative framing battens & dado rails on both faces
    for fx in (-12.50, -8.20, 8.20, 12.50):
        add_box(bm, fx - 0.15, fx + 0.15, INT_Y - ht - 0.12, INT_Y - ht - 0.02, DECK_Z + 0.06, PART_TOP_Z - 0.04, mi["teak"])
        add_box(bm, fx - 0.15, fx + 0.15, INT_Y + ht + 0.02, INT_Y + ht + 0.12, DECK_Z + 0.06, PART_TOP_Z - 0.04, mi["teak"])
    for (dx0, dx1) in [(MX0 + 0.58, -12.67), (-12.33, -8.37), (-8.03, ax0 - 0.46), (ax1 + 0.46, 8.03), (8.37, 12.33), (12.67, MX1 - 0.58)]:
        add_box(bm, dx0, dx1, INT_Y - ht - 0.11, INT_Y - ht - 0.02, DADO_Z - 0.14, DADO_Z + 0.14, mi["teak"])
        add_box(bm, dx0, dx1, INT_Y + ht + 0.02, INT_Y + ht + 0.11, DADO_Z - 0.14, DADO_Z + 0.14, mi["teak"])
    # Decorative high archway corner skoor braces (stay well clear of player heads!)
    add_beam(bm, (ax0 + 0.02, INT_Y, DECK_Z + ARCH_H - 1.35), (ax0 + 1.35, INT_Y, DECK_Z + ARCH_H - 0.02), 0.24, 0.22, mi["teak"])
    add_beam(bm, (ax1 - 0.02, INT_Y, DECK_Z + ARCH_H - 1.35), (ax1 - 1.35, INT_Y, DECK_Z + ARCH_H - 0.02), 0.24, 0.22, mi["teak"])

    # 2. Built-in Rustic Wooden Bale / Dipan Bench along West Living Room Wall (under window Y=-6.5!)
    # Dimensions: 4.30D x 10.20L, seat top Z = 3.60 (backrest top Z = 4.58 < window sill 5.45!)
    bx0, bx1, by0, by1 = -18.42, -14.12, -11.60, -1.40
    z_seat0, z_seat1 = DECK_Z + 1.54, DECK_Z + 1.80
    # 6 stout square teak legs + end stretchers
    for lx in (bx0 + 0.30, bx1 - 0.30):
        for ly in (by0 + 0.32, (by0 + by1) * 0.5, by1 - 0.32):
            add_box(bm, lx - 0.20, lx + 0.20, ly - 0.20, ly + 0.20, DECK_Z + 0.02, z_seat0 - 0.01, mi["teak"])
    for ly in (by0 + 0.32, (by0 + by1) * 0.5, by1 - 0.32):
        add_box(bm, bx0 + 0.52, bx1 - 0.52, ly - 0.14, ly + 0.14, DECK_Z + 0.55, DECK_Z + 0.82, mi["teak"])
    # Side & front/back apron rails
    add_box(bm, bx1 - 0.36, bx1 - 0.10, by0 + 0.54, (by0 + by1) * 0.5 - 0.22, z_seat0 - 0.38, z_seat0 - 0.01, mi["teak"])
    add_box(bm, bx1 - 0.36, bx1 - 0.10, (by0 + by1) * 0.5 + 0.22, by1 - 0.54, z_seat0 - 0.38, z_seat0 - 0.01, mi["teak"])
    # Slatted wooden plank deck (7 thick slats running along Y with clean 0.10 gaps!)
    n_slats = 7
    sw = (bx1 - bx0) / n_slats
    for i in range(n_slats):
        xa = bx0 + i * sw + 0.05
        xb = bx0 + (i + 1) * sw - 0.05
        add_box(bm, xa, xb, by0, by1, z_seat0, z_seat1, mi["warm_wood"])
    # Low rustic side armrests (at both ends of dipan) & low back rail below West window sill
    for ly in (by0 + 0.22, by1 - 0.22):
        add_box(bm, bx0 + 0.08, bx1 - 0.08, ly - 0.16, ly + 0.16, z_seat1 + 0.02, z_seat1 + 0.96, mi["teak"])
    add_box(bm, bx0 + 0.08, bx0 + 0.34, by0 + 0.40, by1 - 0.40, z_seat1 + 0.68, z_seat1 + 0.98, mi["teak"])

    # 3. Rustic Plank Kitchen Prep Counter / Shelf Table along Back-East Wall (clear of X=+6.20 pilaster!)
    kx0, kx1, ky0, ky1 = 6.75, 15.65, 12.60, 15.38
    kz_top0, kz_top1 = DECK_Z + 2.48, DECK_Z + 2.80  # 4.60 < window sill 5.65!
    for lx in (kx0 + 0.40, (kx0 + kx1) * 0.5, kx1 - 0.40):
        for ly in (ky0 + 0.36, ky1 - 0.36):
            add_box(bm, lx - 0.18, lx + 0.18, ly - 0.18, ly + 0.18, DECK_Z + 0.03, kz_top0 - 0.01, mi["teak"])
        add_box(bm, lx - 0.14, lx + 0.14, ky0 + 0.56, ky1 - 0.56, DECK_Z + 0.85, DECK_Z + 1.08, mi["teak"])
    # Lower storage slatted shelf planks (inset inside legs -> zero coplanar face!)
    add_box(bm, kx0 + 0.62, kx1 - 0.62, ky0 + 0.28, ky1 - 0.28, DECK_Z + 1.10, DECK_Z + 1.28, mi["warm_wood"])
    # Solid thick butcher-block plank countertop
    add_box(bm, kx0, kx1, ky0, ky1, kz_top0, kz_top1, mi["warm_wood"])
    # Subtle rear backsplash lip strip on countertop
    add_box(bm, kx0 + 0.04, kx1 - 0.04, ky1 - 0.22, ky1 - 0.04, kz_top1 + 0.01, kz_top1 + 0.46, mi["teak"])

    return finalize_mesh("d02_int_partition_bale", bm, mats)


def build_roof_trusses(mats, mi):
    """Exposed Javanese weathered timber kuda-kuda roof trusses + ridge beam (molo) + purlins (gording)
    + jack rafters. Engaged wall soko pilasters ONLY — zero freestanding interior pillars!
    Mathematically clamped strictly below main_roof_z(x, y) - M_ROOF_THICK."""
    bm = bmesh.new()

    # 1. Engaged perimeter soko pilasters hugging interior walls
    for px in (-12.50, -6.20, 6.20, 12.50):
        add_box(bm, px - 0.30, px + 0.30, MY0 + 0.54, MY0 + 1.02, DECK_Z + 0.02, WALL_TOP - 0.62, mi["teak"])
        add_box(bm, px - 0.30, px + 0.30, MY1 - 1.02, MY1 - 0.54, DECK_Z + 0.02, WALL_TOP - 0.62, mi["teak"])
    for px in (MX0 + 0.76, MX1 - 0.76):
        for py in (MY0 + 0.76, MY1 - 0.76):
            add_box(bm, px - 0.28, px + 0.28, py - 0.28, py + 0.28, DECK_Z + 0.02, WALL_TOP - 0.62, mi["teak"])

    # 2. Four Main Kuda-Kuda Timber Trusses (at X = -12.5, -6.2, +6.2, +12.5)
    z_tie0, z_tie1 = WALL_TOP - 0.54, WALL_TOP + 0.14  # 12.26 .. 12.94
    for tx in (-12.50, -6.20, 6.20, 12.50):
        y_span = 15.20
        z_peak_safe = main_roof_z(tx, 0.0) - M_ROOF_THICK - 0.62
        z_eave_s = min(z_tie1 + 0.18, main_roof_z(tx, -y_span) - M_ROOF_THICK - 0.65)
        # Main horizontal tie-beam (blandar tarik)
        add_box(bm, tx - 0.30, tx + 0.30, -y_span, y_span, z_tie0, z_tie1, mi["teak"])
        # Central king post (ander)
        if z_peak_safe > z_tie1 + 1.0:
            add_box(bm, tx - 0.24, tx + 0.24, -0.26, 0.26, z_tie1 + 0.02, z_peak_safe, mi["teak"])
            # Principal rafters (kaki kuda-kuda)
            add_beam(bm, (tx, -y_span + 0.35, z_eave_s), (tx, -0.28, z_peak_safe - 0.24), 0.36, 0.42, mi["teak"])
            add_beam(bm, (tx,  y_span - 0.35, z_eave_s), (tx,  0.28, z_peak_safe - 0.24), 0.36, 0.42, mi["teak"])
            # Diagonal queen struts (skoor kuda-kuda)
            mid_y = y_span * 0.44
            mid_z = z_eave_s + (z_peak_safe - 0.24 - z_eave_s) * 0.56 - 0.26
            if mid_z > z_tie1 + 0.8:
                add_beam(bm, (tx, -0.28, z_tie1 + 0.28), (tx, -mid_y, mid_z), 0.24, 0.28, mi["teak"])
                add_beam(bm, (tx,  0.28, z_tie1 + 0.28), (tx,  mid_y, mid_z), 0.24, 0.28, mi["teak"])
            # Short collar beam midway up
            cy_c = y_span * 0.38
            if mid_z > z_tie1 + 2.0:
                add_box(bm, tx - 0.14, tx + 0.14, -cy_c, cy_c, mid_z - 0.32, mid_z + 0.04, mi["teak"])

    # Heavy central ridge beam (molo) spanning the 2 middle trusses
    z_molo = M_RIDGE_Z - M_ROOF_THICK - 0.62
    add_box(bm, -5.94, 5.94, -0.28, 0.28, z_molo - 0.54, z_molo, mi["teak"])

    # Longitudinal purlins (gording) safely inset inside East/West hip slopes!
    for py_abs in (6.20, 11.40):
        y_out = py_abs + 0.26
        zp = main_roof_z(0.0, y_out) - M_ROOF_THICK - 0.58
        t_req = (M_RIDGE_Z - (zp + M_ROOF_THICK + 0.52)) / (M_RIDGE_Z - M_EAVE_Z)
        half_x = max(2.0, M_RX1 + t_req * (M_EX1 - M_RX1) - 1.05)
        for sgn in (-1, 1):
            add_box(bm, -half_x, half_x, sgn * py_abs - 0.20, sgn * py_abs + 0.20, zp - 0.38, zp, mi["teak"])

    # Exposed interior jack rafters lining front/back & hip undersides
    slope_y_over_x = (M_EY1 - M_RY) / (M_EX1 - M_RX1)
    for rx in range(-16, 17, 4):
        y_hip = max(0.0, (abs(rx) - M_RX1) * slope_y_over_x)
        y_start = max(1.0, y_hip + 1.1)
        y_end = 15.10
        if y_end > y_start + 0.9:
            for sgn in (-1, 1):
                z_top_r = main_roof_z(rx, sgn * y_start) - M_ROOF_THICK - 0.54
                z_bot_r = main_roof_z(rx, sgn * y_end) - M_ROOF_THICK - 0.54
                if z_top_r > z_bot_r + 0.25:
                    add_beam(bm, (rx, sgn * y_end, z_bot_r), (rx, sgn * y_start, z_top_r), 0.18, 0.22, mi["warm_wood"])
    slope_x_over_y = (M_EX1 - M_RX1) / (M_EY1 - M_RY)
    for ry in (-10, -5, 0, 5, 10):
        x_hip = M_RX1 + abs(ry) * slope_x_over_y
        x_start = x_hip + 1.1
        x_end = 18.10
        if x_end > x_start + 0.9:
            for sgn in (-1, 1):
                z_top_r = main_roof_z(sgn * x_start, ry) - M_ROOF_THICK - 0.54
                z_bot_r = main_roof_z(sgn * x_end, ry) - M_ROOF_THICK - 0.54
                if z_top_r > z_bot_r + 0.25:
                    add_beam(bm, (sgn * x_end, ry, z_bot_r), (sgn * x_start, ry, z_top_r), 0.18, 0.22, mi["warm_wood"])

    return finalize_mesh("d02_roof_trusses", bm, mats)


def build_roof_main(mats, mi):
    """Darker aged mossy brown-terracotta 4-slope Limasan roof + stepped 3D tile courses + kerpus ridge/hip caps
    (dedicated genteng_rib material) + exposed usuk rafter tails + teak fascia + eaves frieze + veranda skirt roof."""
    bm = bmesh.new()

    # 1. Exact 4-slope Limasan Main Roof Plates
    add_quad_slab(bm, (M_EX0, M_EY0, M_EAVE_Z), (M_EX1, M_EY0, M_EAVE_Z), (M_RX1, M_RY, M_RIDGE_Z), (M_RX0, M_RY, M_RIDGE_Z), M_ROOF_THICK, mi["genteng"])
    add_quad_slab(bm, (M_EX1, M_EY1, M_EAVE_Z), (M_EX0, M_EY1, M_EAVE_Z), (M_RX0, M_RY, M_RIDGE_Z), (M_RX1, M_RY, M_RIDGE_Z), M_ROOF_THICK, mi["genteng"])
    add_tri_slab(bm, (M_EX0, M_EY1, M_EAVE_Z), (M_EX0, M_EY0, M_EAVE_Z), (M_RX0, M_RY, M_RIDGE_Z), M_ROOF_THICK, mi["genteng"])
    add_tri_slab(bm, (M_EX1, M_EY0, M_EAVE_Z), (M_EX1, M_EY1, M_EAVE_Z), (M_RX1, M_RY, M_RIDGE_Z), M_ROOF_THICK, mi["genteng"])

    # 2. Main Ridge Cap (Kerpus) & 4 Diagonal Hip Caps (dedicated genteng_rib material!)
    add_box(bm, M_RX0 - 0.34, M_RX1 + 0.34, M_RY - 0.46, M_RY + 0.46, M_RIDGE_Z - 0.14, M_RIDGE_Z + 0.46, mi["genteng_rib"])
    add_box(bm, M_RX0 - 0.44, M_RX1 + 0.44, M_RY - 0.24, M_RY + 0.24, M_RIDGE_Z + 0.48, M_RIDGE_Z + 0.72, mi["genteng_rib"])
    for p_eave, p_ridge in [
        ((M_EX0, M_EY0, M_EAVE_Z + 0.16), (M_RX0, M_RY, M_RIDGE_Z + 0.14)),
        ((M_EX1, M_EY0, M_EAVE_Z + 0.16), (M_RX1, M_RY, M_RIDGE_Z + 0.14)),
        ((M_EX0, M_EY1, M_EAVE_Z + 0.16), (M_RX0, M_RY, M_RIDGE_Z + 0.14)),
        ((M_EX1, M_EY1, M_EAVE_Z + 0.16), (M_RX1, M_RY, M_RIDGE_Z + 0.14)),
    ]:
        add_beam(bm, p_eave, p_ridge, 0.54, 0.46, mi["genteng_rib"])

    # 3. 3D Stepped Horizontal Genteng Tile Courses (9 courses for crisp Limasan silhouette)
    n_courses = 9
    for i in range(1, n_courses):
        t = i / float(n_courses)
        cz = M_EAVE_Z + (M_RIDGE_Z - M_EAVE_Z) * t
        cx0 = M_EX0 + (M_RX0 - M_EX0) * t
        cx1 = M_EX1 + (M_RX1 - M_EX1) * t
        cy0 = M_EY0 + (M_RY - M_EY0) * t
        cy1 = M_EY1 + (M_RY - M_EY1) * t
        add_box(bm, cx0 + 0.24, cx1 - 0.24, cy0 - 0.14, cy0 + 0.14, cz - 0.10, cz + 0.14, mi["genteng_rib"])
        add_box(bm, cx0 + 0.24, cx1 - 0.24, cy1 - 0.14, cy1 + 0.14, cz - 0.10, cz + 0.14, mi["genteng_rib"])
        add_box(bm, cx0 - 0.14, cx0 + 0.14, cy0 + 0.24, cy1 - 0.24, cz - 0.10, cz + 0.14, mi["genteng_rib"])
        add_box(bm, cx1 - 0.14, cx1 + 0.14, cy0 + 0.24, cy1 - 0.24, cz - 0.10, cz + 0.14, mi["genteng_rib"])

    # 4. Dark Teak Fascia Boards (Lisplang) around Main Eaves (soffit down to 12.80)
    f_z0, f_z1 = M_EAVE_Z - 0.60, M_EAVE_Z + 0.04
    add_box(bm, M_EX0 - 0.14, M_EX1 + 0.14, M_EY0 - 0.16, M_EY0 + 0.12, f_z0, f_z1, mi["teak"])
    add_box(bm, M_EX0 - 0.14, M_EX1 + 0.14, M_EY1 - 0.12, M_EY1 + 0.16, f_z0, f_z1, mi["teak"])
    add_box(bm, M_EX0 - 0.16, M_EX0 + 0.12, M_EY0 + 0.14, M_EY1 - 0.14, f_z0, f_z1, mi["teak"])
    add_box(bm, M_EX1 - 0.12, M_EX1 + 0.16, M_EY0 + 0.14, M_EY1 - 0.14, f_z0, f_z1, mi["teak"])

    # Exposed Usuk Rafter Tails under all 4 Main Eaves
    for ux in range(-19, 20, 3):
        add_beam(bm, (ux, M_EY0 + 0.14, M_EAVE_Z - 0.44), (ux, MY0 - 0.50, M_EAVE_Z + 0.85), 0.18, 0.24, mi["teak"])
        add_beam(bm, (ux, M_EY1 - 0.14, M_EAVE_Z - 0.44), (ux, MY1 + 0.50, M_EAVE_Z + 0.85), 0.18, 0.24, mi["teak"])
    for uy in range(-14, 15, 3):
        add_beam(bm, (M_EX0 + 0.14, uy, M_EAVE_Z - 0.44), (MX0 - 0.50, uy, M_EAVE_Z + 0.96), 0.18, 0.24, mi["teak"])
        add_beam(bm, (M_EX1 - 0.14, uy, M_EAVE_Z - 0.44), (MX1 + 0.50, uy, M_EAVE_Z + 0.96), 0.18, 0.24, mi["teak"])

    # 5. Upper Eaves Timber Frieze Enclosure (bridges WALL_TOP=12.80 up to roof underside 14.40 -> ZERO sky leak!)
    add_box(bm, MX0 - 0.48, MX1 + 0.48, MY0 - 0.48, MY0 + 0.48, WALL_TOP + 0.01, 14.32, mi["plank_wall"])
    add_box(bm, MX0 - 0.48, MX1 + 0.48, MY1 - 0.48, MY1 + 0.48, WALL_TOP + 0.01, 14.32, mi["plank_wall"])
    add_box(bm, MX0 - 0.48, MX0 + 0.48, MY0 + 0.50, MY1 - 0.50, WALL_TOP + 0.01, 14.32, mi["plank_wall"])
    add_box(bm, MX1 - 0.48, MX1 + 0.48, MY0 + 0.50, MY1 - 0.50, WALL_TOP + 0.01, 14.32, mi["plank_wall"])

    # 6. Lower Front Veranda Terracotta Skirt Roof
    p_x0, p_x1 = PX0 - 1.30, PX1 + 1.30  # -16.3 .. +16.3
    add_sloped_slab_y(bm, p_x0, p_x1, P_Y_BOT, P_Z_BOT, P_Y_TOP - 0.04, P_Z_TOP, P_ROOF_THICK, mi["genteng"])
    for i in range(1, 5):
        t = i / 5.0
        py = P_Y_BOT + (P_Y_TOP - 0.04 - P_Y_BOT) * t
        pz = P_Z_BOT + (P_Z_TOP - P_Z_BOT) * t
        add_box(bm, p_x0 + 0.08, p_x1 - 0.08, py - 0.12, py + 0.12, pz - 0.08, pz + 0.12, mi["genteng_rib"])
    # Fascia, side bargeboards & proud flashing ledger (cleanly clear of MY0-0.68 top plate!)
    add_box(bm, p_x0 - 0.14, p_x1 + 0.14, P_Y_BOT - 0.18, P_Y_BOT + 0.08, P_Z_BOT - 0.48, P_Z_BOT + 0.04, mi["teak"])
    for sx in (p_x0 + 0.14, p_x1 - 0.14):
        add_beam(bm, (sx, P_Y_BOT + 0.10, P_Z_BOT - 0.16), (sx, P_Y_TOP - 0.22, P_Z_TOP - 0.16), 0.22, 0.36, mi["teak"])
    add_box(bm, p_x0 - 0.08, p_x1 + 0.08, P_Y_TOP - 0.32, P_Y_TOP - 0.19, P_Z_TOP - 0.02, P_Z_TOP + 0.26, mi["teak"])
    # Exposed veranda usuk rafter tails
    for ux in range(-15, 16, 3):
        add_beam(bm, (ux, P_Y_BOT + 0.10, P_Z_BOT - 0.34), (ux, P_Y_TOP - 0.22, P_Z_TOP - 0.36), 0.16, 0.22, mi["teak"])

    return finalize_mesh("d02_roof_main", bm, mats)


def build_back_awning(mats, mi):
    """Weathered corrugated tin (seng) kitchen lean-to awning (+Y back side) protecting rear doorway!
    Real 3D corrugation ribs + timber ledger + underside purlins + angled brackets flanking outside 5.10W door."""
    bm = bmesh.new()
    # Base sloped tin sheet (0.10 thick)
    add_sloped_slab_y(bm, AWN_X0, AWN_X1, AWN_Y0, AWN_Z0, AWN_Y1, AWN_Z1, 0.10, mi["seng"])

    # Real 3D corrugated ribs running down-slope along +Y
    n_ribs = 20
    dx = (AWN_X1 - AWN_X0) / n_ribs
    for i in range(n_ribs):
        rx = AWN_X0 + (i + 0.5) * dx
        add_beam(bm, (rx, AWN_Y0, AWN_Z0 + 0.06), (rx, AWN_Y1, AWN_Z1 + 0.06), 0.22, 0.11, mi["seng"])

    # Wall ledger (outside back wall pilasters at MY1 + 0.68) & underside cross purlins
    add_box(bm, AWN_X0 - 0.08, AWN_X1 + 0.08, MY1 + 0.68, MY1 + 0.92, AWN_Z0 - 0.56, AWN_Z0 - 0.08, mi["teak"])
    for py, pz in [(AWN_Y0 + 1.55, AWN_Z0 - 0.62), (AWN_Y1 - 0.85, AWN_Z1 - 0.02)]:
        add_box(bm, AWN_X0 + 0.10, AWN_X1 - 0.10, py - 0.14, py + 0.14, pz - 0.26, pz - 0.04, mi["teak"])

    # 2 cantilevered angled timber wall brackets flanking outside the 5.10W doorway (X=±3.95 -> 1.40 clear of jambs!)
    for bx in (-3.95, 3.95):
        add_beam(bm, (bx, MY1 + 0.94, AWN_Z0 - 0.46), (bx, AWN_Y1 - 0.48, AWN_Z1 - 0.30), 0.24, 0.26, mi["teak"])
        add_beam(bm, (bx, MY1 + 0.94, 8.60), (bx, AWN_Y0 + 3.45, AWN_Z0 - 1.38), 0.20, 0.22, mi["teak"])
        add_box(bm, bx - 0.16, bx + 0.16, MY1 + 0.68, MY1 + 0.92, 8.35, AWN_Z0 - 0.58, mi["teak"])

    return finalize_mesh("d02_back_awning", bm, mats)


def build_windows_trim(mats, mi):
    """Rustic moulded teak windows with vertical wooden security bars (tralis kayu),
    open battened plank shutters, AND high tilted krepyak wooden louver vents."""
    bm = bmesh.new()
    ht = EXT_T * 0.5 + 0.16  # 0.66 -> prouder than wall framing studs (0.64) -> zero Z-fighting!
    ft = 0.22

    # 1. Windows + Shutters
    for (axis, coord, c, w, z0, z1, has_shutters, out_s, _) in WINDOWS:
        a0, a1 = c - w * 0.5, c + w * 0.5

        def _wbox(s0, s1, d0, d1, bz0, bz1, m_idx=mi["teak"]):
            if axis == "Y":
                add_box(bm, s0, s1, coord + d0, coord + d1, bz0, bz1, m_idx)
            else:
                add_box(bm, coord + d0, coord + d1, s0, s1, bz0, bz1, m_idx)

        # Moulded frame (jambs inset ±0.03 vs sill/header -> zero Z-fighting!)
        _wbox(a0, a0 + ft, -ht + 0.03, ht - 0.03, z0 + ft, z1 - ft)
        _wbox(a1 - ft, a1, -ht + 0.03, ht - 0.03, z0 + ft, z1 - ft)
        _wbox(a0 - 0.18, a1 + 0.18, -ht - 0.10, ht + 0.10, z0 - 0.12, z0 + ft)
        _wbox(a0 - 0.14, a1 + 0.14, -ht - 0.08, ht + 0.08, z1 - ft, z1 + 0.14)

        # Vertical wooden security bars + horizontal cross rail
        n_bars = 5 if w >= 4.0 else 4
        for k in range(1, n_bars):
            bx = a0 + ft + (w - 2 * ft) * (k / n_bars)
            _wbox(bx - 0.08, bx + 0.08, -0.14, 0.14, z0 + ft + 0.01, z1 - ft - 0.01, mi["warm_wood"])
        z_mid = (z0 + z1) * 0.5
        _wbox(a0 + ft + 0.01, a1 - ft - 0.01, -0.22, 0.22, z_mid - 0.08, z_mid + 0.08, mi["teak"])

        # Open hinged weathered plank shutters with horizontal battens + small iron strap hinges
        if has_shutters:
            sh_w = (w - 0.18) * 0.48
            sh_d0 = out_s * (ht + 0.04)
            sh_d1 = out_s * (ht + 0.22)
            d_min, d_max = min(sh_d0, sh_d1), max(sh_d0, sh_d1)
            for idx_sh, (s0, s1) in enumerate([(a0 - sh_w - 0.10, a0 - 0.10), (a1 + 0.10, a1 + sh_w + 0.10)]):
                _wbox(s0, s1, d_min, d_max, z0 + 0.14, z1 - 0.14, mi["plank_wall"])
                bd0 = out_s * (ht + 0.24)
                bd1 = out_s * (ht + 0.32)
                bd_min, bd_max = min(bd0, bd1), max(bd0, bd1)
                _wbox(s0 + 0.08, s1 - 0.08, bd_min, bd_max, z0 + 0.32, z0 + 0.68, mi["teak"])
                _wbox(s0 + 0.08, s1 - 0.08, bd_min, bd_max, z1 - 0.68, z1 - 0.32, mi["teak"])
                # Hinge straps on inner shutter edge
                hd0 = out_s * (ht + 0.34)
                hd1 = out_s * (ht + 0.40)
                hd_min, hd_max = min(hd0, hd1), max(hd0, hd1)
                hx0, hx1 = (s1 - 0.56, s1 - 0.04) if idx_sh == 0 else (s0 + 0.04, s0 + 0.56)
                _wbox(hx0, hx1, hd_min, hd_max, z0 + 0.42, z0 + 0.58, mi["teak"])
                _wbox(hx0, hx1, hd_min, hd_max, z1 - 0.58, z1 - 0.42, mi["teak"])

    # 2. High Krepyak Wooden Louver Vent Bays (slats split cleanly around mid-stile -> zero intersections!)
    vft = 0.14
    for (axis, coord, s0, s1, z0, z1) in VENTS:
        sm = (s0 + s1) * 0.5
        if axis == "Y":
            add_box(bm, s0, s0 + vft, coord - ht + 0.03, coord + ht - 0.03, z0 + vft, z1 - vft, mi["teak"])
            add_box(bm, s1 - vft, s1, coord - ht + 0.03, coord + ht - 0.03, z0 + vft, z1 - vft, mi["teak"])
            add_box(bm, s0 - 0.08, s1 + 0.08, coord - ht - 0.04, coord + ht + 0.04, z0 - 0.06, z0 + vft, mi["teak"])
            add_box(bm, s0 - 0.08, s1 + 0.08, coord - ht - 0.04, coord + ht + 0.04, z1 - vft, z1 + 0.06, mi["teak"])
            add_box(bm, sm - 0.09, sm + 0.09, coord - 0.34, coord + 0.34, z0 + vft + 0.01, z1 - vft - 0.01, mi["teak"])
        else:
            add_box(bm, coord - ht + 0.03, coord + ht - 0.03, s0, s0 + vft, z0 + vft, z1 - vft, mi["teak"])
            add_box(bm, coord - ht + 0.03, coord + ht - 0.03, s1 - vft, s1, z0 + vft, z1 - vft, mi["teak"])
            add_box(bm, coord - ht - 0.04, coord + ht + 0.04, s0 - 0.08, s1 + 0.08, z0 - 0.06, z0 + vft, mi["teak"])
            add_box(bm, coord - ht - 0.04, coord + ht + 0.04, s0 - 0.08, s1 + 0.08, z1 - vft, z1 + 0.06, mi["teak"])
            add_box(bm, coord - 0.34, coord + 0.34, sm - 0.09, sm + 0.09, z0 + vft + 0.01, z1 - vft - 0.01, mi["teak"])

        for k in range(3):
            zc = z0 + vft + (z1 - z0 - 2 * vft) * ((k + 0.5) / 3.0)
            tilt = 32.0 if (coord < 0) else -32.0
            add_slat_tilted(bm, axis, coord, s0 + vft + 0.03, sm - 0.11, zc, 0.54, 0.09, tilt, mi["warm_wood"])
            add_slat_tilted(bm, axis, coord, sm + 0.11, s1 - vft - 0.03, zc, 0.54, 0.09, tilt, mi["warm_wood"])

    return finalize_mesh("d02_windows_trim", bm, mats)


# =============================================================================
# CYCLES PBR BAKING (Color, Roughness, Normal + optional Metallic for Seng)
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
    _apply_thread_hygiene()
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = BAKE_SAMPLES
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
                nt.links.new(m_in.links[0].from_socket, emit.inputs["Color"])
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
# CYCLES MULTI-ANGLE PREVIEW RENDERS (5 required views!)
# =============================================================================
def render_cycles_previews():
    kl.ensure_dir(PREV_DIR)
    scene = bpy.context.scene
    _apply_thread_hygiene()
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = PREVIEW_SAMPLES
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

    def _snap(fname, eye_s, tgt_s, lens=30.0):
        cam_data.type = "PERSP"
        cam_data.lens = lens
        eye = Vector(eye_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam_obj.location = eye
        cam_obj.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # 1. Exterior Front 3/4 (veranda, dark timber walls, Limasan roof, front steps)
    _snap("ext_front_3q.png", (-46.0, -58.0, 20.0), (0.0, -2.0, 10.5), lens=32.0)
    # 2. Exterior Rear 3/4 (corrugated seng kitchen lean-to awning, rear steps, back windows, vents)
    _snap("ext_rear_3q.png", (46.0, 56.0, 21.0), (0.0, 2.0, 10.5), lens=32.0)
    # 3. Top-Down Roof Overview (framed with clean margin showing Limasan hips, veranda & tin awning!)
    _snap("ext_top_roof.png", (-2.0, -14.0, 96.0), (0.0, -1.0, 9.0), lens=32.0)

    # Warm moody interior practical lights for clear QA visibility of trusses, timber walls & furniture
    int_lights = []
    for lx, ly, lz, energy in [
        (0.0, -6.5, 11.2, 340.0),
        (-10.0, -6.5, 9.5, 220.0),
        (10.0, -6.5, 9.5, 220.0),
        (0.0, 9.5, 10.8, 300.0),
        (0.0, 0.0, 18.2, 380.0),   # Illuminates exposed kuda-kuda roof trusses!
    ]:
        ld = bpy.data.lights.new("IntQA", type="POINT")
        ld.energy = energy
        ld.color = (1.0, 0.86, 0.68)
        lo = bpy.data.objects.new("IntQA", ld)
        lo.location = Vector((lx, ly, lz)) * STUD
        bpy.context.collection.objects.link(lo)
        int_lights.append(lo)

    # 4. Interior Main Room (Ruang Depan -> bale/dipan, half-partition archway, exposed kuda-kuda trusses)
    _snap("int_main_room.png", (14.5, -13.5, 6.4), (-7.0, 3.0, 9.2), lens=21.0)
    # 5. Interior Rear Kitchen (Dapur -> rustic prep counter, back door cutout, archway looking forward, trusses)
    _snap("int_back_kitchen.png", (-15.0, 13.0, 6.4), (5.5, 4.5, 7.8), lens=21.0)

    for lo in int_lights:
        bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)


# =============================================================================
# MAIN BUILD ENTRY POINT
# =============================================================================
def build_all(do_bake=False):
    kl.reset_scene()
    _apply_thread_hygiene()
    mats, mi = make_materials()

    plinth = build_plinth_floor(mats, mi)
    veranda = build_veranda(mats, mi)
    wall_f, wall_b, wall_l, wall_r = build_exterior_walls(mats, mi)
    int_part = build_int_partition_bale(mats, mi)
    trusses = build_roof_trusses(mats, mi)
    roof_main = build_roof_main(mats, mi)
    back_awning = build_back_awning(mats, mi)
    win_trim = build_windows_trim(mats, mi)

    # Mathematical roof-truss clearance assertion
    verify_truss_roof_clearance(trusses)

    bake_queue = [
        (2048, plinth,      False),  # Hero 1
        (1024, veranda,     False),
        (2048, wall_f,      False),  # Hero 2
        (1024, wall_b,      False),
        (1024, wall_l,      False),
        (1024, wall_r,      False),
        (1024, int_part,    False),
        (1024, trusses,     False),
        (2048, roof_main,   False),  # Hero 3
        (1024, back_awning, True),   # Seng Metalness=0.35, Roughness=0.65
        (1024, win_trim,    False),
    ]
    all_objs = [o for _, o, _ in bake_queue]

    # Geometry Validation
    total_tris = 0
    stats = []
    for obj in all_objs:
        rep = kl.validate_piece(obj, max_tris=12000, require_closed=True)
        total_tris += rep["triangles"]
        stats.append(rep)
        print(
            f"[VALIDATED] {rep['name']:24s} tris={rep['triangles']:5d}  "
            f"islands={rep['islands']:3d}  inv={rep['invertedIslands']}  "
            f"nm={rep['nonManifoldEdges']}  dims={rep['dimensionsStuds']}"
        )
    print(f"[D02 TOTAL TRIANGLES] {total_tris} across {len(all_objs)} separated MeshParts")

    # Automated Coplanar Z-Fighting Audit
    overlaps = audit_coplanar_overlaps(all_objs)
    print(f"[COPLANAR Z-FIGHT AUDIT] same-facing overlaps = {len(overlaps)}")
    for ov in overlaps[:30]:
        print("  [OVERLAP]", ov)

    # Combined Bounding Box in Blender studs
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
        "front_main_door": {
            "kit_match": "Door_Wood_Plank_1996",
            "cutout_studs": [DOOR_W, DOOR_H],
            "blender_center_studs": [FRONT_DOOR_X, MY0, DECK_Z + DOOR_H * 0.5],
            "roblox_center_studs": _b2r([FRONT_DOOR_X, MY0, DECK_Z + DOOR_H * 0.5]),
            "roblox_floor_center_studs": _b2r([FRONT_DOOR_X, MY0, DECK_Z]),
            "wall_thickness_studs": EXT_T,
            "normal_out_roblox": [0, 0, 1],
        },
        "rear_kitchen_door": {
            "kit_match": "Door_Wood_Plank_1996",
            "cutout_studs": [DOOR_W, DOOR_H],
            "blender_center_studs": [BACK_DOOR_X, MY1, DECK_Z + DOOR_H * 0.5],
            "roblox_center_studs": _b2r([BACK_DOOR_X, MY1, DECK_Z + DOOR_H * 0.5]),
            "roblox_floor_center_studs": _b2r([BACK_DOOR_X, MY1, DECK_Z]),
            "wall_thickness_studs": EXT_T,
            "normal_out_roblox": [0, 0, -1],
        },
        "interior_partition_archway": {
            "kit_match": "OPEN_ARCHWAY_NO_DOOR",
            "cutout_studs": [ARCH_W, ARCH_H],
            "blender_center_studs": [ARCH_X, INT_Y, DECK_Z + ARCH_H * 0.5],
            "roblox_center_studs": _b2r([ARCH_X, INT_Y, DECK_Z + ARCH_H * 0.5]),
            "roblox_floor_center_studs": _b2r([ARCH_X, INT_Y, DECK_Z]),
        },
    }
    print("[DOORWAYS JSON]", json.dumps(doorways, indent=2))

    # Overcast Dusk-Matched Neutral QA Lighting
    scene = bpy.context.scene
    world = bpy.data.worlds.new("D02PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#C8D2D8")
        bg.inputs["Strength"].default_value = 1.20
    sun_data = bpy.data.lights.new("Sun", type="SUN")
    sun_data.energy = 2.45
    sun_data.angle = math.radians(8.0)
    sun_obj = bpy.data.objects.new("Sun", sun_data)
    sun_obj.rotation_euler = (math.radians(46), math.radians(16), math.radians(-38))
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
        print(f"[D02 GLB EXPORTED] {GLB_OUT} ({size_mb:.2f} MB)")

    render_cycles_previews()
    kl.ensure_dir(os.path.dirname(BLEND_OUT))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[D02 SAVED] {BLEND_OUT}")

    kl.write_meta({
        "asset": ASSET_NAME,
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
    print(f"[D02 META SAVED] {META_OUT}")


if __name__ == "__main__":
    build_all(do_bake="--bake" in sys.argv)
