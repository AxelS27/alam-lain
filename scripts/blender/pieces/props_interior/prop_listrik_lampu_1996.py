r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #20:
Lampu Gantung Enamel, Saklar Lampu & Kotak Sekring Tua (1996).

Exports 3 separate MeshParts in build/meshes/prop_listrik_lampu_1996_high.glb (export_apply=False):
  1. ceil_lampu_gantung — origin at top ceiling mount (0, 0, 0), hanging down to Z = -0.52m:
       Ceiling rose cap, braided cord, classic 1996 Indonesian green-enamel saucer lampshade
       (#365947 outer, #E4E7DC inner reflector), brass socket (#8C7244), and warm tungsten bulb (#F4D38B).
  2. wall_saklar_lampu — 0.09m W x 0.03m D x 0.09m H (origin at back-center Y=0, front -Y):
       Classic 1996 cream Bakelite wall light switch (#DCD4C0) with rocker toggle.
  3. wall_kotak_sekring — 0.24m W x 0.11m D x 0.34m H (origin at back-center Y=0, front -Y):
       Vintage 1996 Indonesian fuse/breaker box (kotak sekring) — dark grey/weathered steel box
       (#4A4D4F) with ceramic fuse plugs, main lever switch, and muted red hazard stripe (#8C3B2B).

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_listrik_lampu_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_listrik_lampu_1996")


# =============================================================================
# GEOMETRY HELPERS (Closed Solids, Lathe, Cylinders, Normal Fix)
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


def cyl_y_m(bm, cx, y0, y1, cz, radius, segs=12, bevel_m=0.0, mat_idx=0):
    """Closed solid cylinder aligned along the Y axis (front-back)."""
    depth = y1 - y0
    if depth <= 1e-5 or radius <= 1e-5:
        return
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    verts = ret["verts"]
    rot = Matrix.Rotation(math.pi * 0.5, 4, "X")
    cy = (y0 + y1) * 0.5
    for v in verts:
        v.co = (rot @ v.co) + Vector((cx, cy, cz))
    faces = list({f for v in verts for f in v.link_faces})
    for f in faces:
        f.material_index = mat_idx
    if bevel_m > 0:
        edges = list({e for v in verts for e in v.link_edges})
        ret_b = bmesh.ops.bevel(bm, geom=edges, offset=bevel_m, segments=1, affect="EDGES", clamp_overlap=True)
        for bf in ret_b.get("faces", []):
            bf.material_index = mat_idx


def cyl_z_m(bm, cx, cy, z0, z1, r1, r2=None, segs=12, mat_idx=0):
    """Closed solid cylinder/frustum aligned along the Z axis."""
    depth = z1 - z0
    if depth <= 1e-5:
        return
    if r2 is None:
        r2 = r1
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r1,
        radius2=r2,
        depth=depth,
    )
    verts = ret["verts"]
    cz = (z0 + z1) * 0.5
    for v in verts:
        v.co = v.co + Vector((cx, cy, cz))
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_idx


def add_lathe_solid(bm, profile_rz, segs=16, center_xy=(0.0, 0.0), mat_idx=0, seg_mats=None):
    """Closed solid lathe from [(r, z), ...] profile. Optional seg_mats list sets material per quad band."""
    cx, cy = center_xy
    rings = []
    for r, z in profile_rz:
        rr = max(0.0015, r)
        ring = [
            bm.verts.new(
                Vector((cx + rr * math.cos(2.0 * math.pi * i / segs),
                        cy + rr * math.sin(2.0 * math.pi * i / segs),
                        z))
            )
            for i in range(segs)
        ]
        rings.append(ring)
    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        m_band = seg_mats[k] if seg_mats and k < len(seg_mats) else mat_idx
        for i in range(segs):
            inext = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = m_band
            created.append(f)
    fb = bm.faces.new(list(reversed(rings[0])))
    ft = bm.faces.new(rings[-1])
    fb.material_index = seg_mats[0] if seg_mats else mat_idx
    ft.material_index = seg_mats[-1] if seg_mats else mat_idx
    created.extend([fb, ft])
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
# MATERIALS (1996 Enamel Lamp, Cream Bakelite & Weathered Steel Fuse Box)
# =============================================================================
def make_weathered_steel_material():
    """Weathered dark grey painted steel (#4A4D4F) with subtle wear & AO."""
    m = bpy.data.materials.new("listrik_steel_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#4A4D4F")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#3C3F41")
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = kl.hex_to_linear("#55585A")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.06
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.42

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.56
    rm.inputs["To Max"].default_value = 0.78

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.0012

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_shared_materials():
    """Shared material palette across all 3 electrical MeshParts.
    Metallic=0.0 so Cycles DIFFUSE COLOR bake preserves true albedo for brass/steel."""
    m_steel = make_weathered_steel_material()  # 0: Weathered steel box (#4A4D4F)
    specs = [
        ("enamel_green",    "#365947", 0.28),  # 1: Green-enamel outer lampshade (#365947)
        ("enamel_white",    "#E4E7DC", 0.26),  # 2: Inner reflector & ceramic fuse porcelain (#E4E7DC)
        ("brass_socket",    "#8C7244", 0.30),  # 3: Brass lamp socket & fuse contacts (#8C7244)
        ("tungsten_bulb",   "#F4D38B", 0.18),  # 4: Warm tungsten bulb (#F4D38B)
        ("bakelite_cream",  "#DCD4C0", 0.44),  # 5: Classic 1996 cream Bakelite switch (#DCD4C0)
        ("cord_dark",       "#222426", 0.78),  # 6: Braided cord, dark switch recess, lever grip
        ("hazard_red",      "#8C3B2B", 0.52),  # 7: Muted red hazard stripe & lever tip (#8C3B2B)
        ("steel_recess",    "#2B2D2F", 0.72),  # 8: Fuse box interior bay & dark screw heads
    ]
    mats = [m_steel]
    for name, hx, rough in specs:
        m = kl.make_matte_material(f"el_{name}", hx, roughness=rough, metallic=0.0)
        m.diffuse_color = kl.hex_to_linear(hx)
        mats.append(m)
    return mats


# =============================================================================
# 1. BUILD ceil_lampu_gantung (origin at top ceiling mount (0,0,0), down to Z=-0.52m)
# =============================================================================
def build_lampu_gantung():
    bm = bmesh.new()

    # Ceiling rose cap at Z=0.0 down to Z=-0.032
    add_lathe_solid(
        bm,
        [
            (0.044,  0.000),
            (0.044, -0.008),
            (0.032, -0.020),
            (0.015, -0.026),
            (0.011, -0.034),
            (0.003, -0.034),
        ],
        segs=12,
        mat_idx=5,  # Cream Bakelite ceiling rose
    )
    # Small brass strain-relief nut under rose
    cyl_z_m(bm, 0.0, 0.0, -0.042, -0.033, 0.008, 0.008, segs=8, mat_idx=3)

    # Braided cord hanging from Z=-0.036 down to Z=-0.312
    cyl_z_m(bm, 0.0, 0.0, -0.314, -0.036, 0.0042, 0.0042, segs=6, mat_idx=6)

    # Upper brass socket cap & stepped neck (Z=-0.308 to Z=-0.346)
    add_lathe_solid(
        bm,
        [
            (0.008, -0.306),
            (0.014, -0.312),
            (0.022, -0.318),
            (0.024, -0.332),
            (0.020, -0.344),
            (0.016, -0.348),
        ],
        segs=10,
        mat_idx=3,  # Brass socket
    )

    # Classic 1996 Indonesian green-enamel saucer lampshade (#365947 outer, #E4E7DC inner)
    # Profile goes down outer green enamel, wraps rim, and returns up inner white reflector
    shade_prof = [
        (0.022, -0.336),  # 0: top neck outer
        (0.036, -0.342),  # 1: upper collar flare
        (0.078, -0.354),  # 2: mid-upper slope
        (0.128, -0.372),  # 3: lower saucer flare
        (0.160, -0.390),  # 4: outer rim
        (0.162, -0.395),  # 5: rolled rim edge
        (0.156, -0.398),  # 6: under-rim lip
        (0.124, -0.380),  # 7: inner reflector lower
        (0.074, -0.362),  # 8: inner reflector mid
        (0.024, -0.348),  # 9: inner reflector top
    ]
    # Segments 0..4 = outer green enamel (1); 5..8 = inner white reflector (2)
    shade_mats = [1, 1, 1, 1, 1, 2, 2, 2, 2]
    add_lathe_solid(bm, shade_prof, segs=16, seg_mats=shade_mats)

    # Lower brass lamp holder sleeve extending inside shade (Z=-0.348 to Z=-0.415)
    add_lathe_solid(
        bm,
        [
            (0.021, -0.348),
            (0.022, -0.385),
            (0.024, -0.390),
            (0.020, -0.412),
            (0.017, -0.416),
        ],
        segs=10,
        mat_idx=3,  # Brass socket
    )

    # Warm tungsten bulb (#F4D38B), Z=-0.412 down to Z=-0.520
    add_lathe_solid(
        bm,
        [
            (0.015, -0.412),
            (0.018, -0.432),
            (0.032, -0.456),
            (0.036, -0.478),
            (0.031, -0.498),
            (0.019, -0.513),
            (0.005, -0.520),
        ],
        segs=10,
        mat_idx=4,  # Warm tungsten bulb
    )

    return bm


# =============================================================================
# 2. BUILD wall_saklar_lampu (0.09m W x 0.03m D x 0.09m H, origin back-center Y=0)
# =============================================================================
def build_saklar_lampu():
    bm = bmesh.new()

    # Main cream Bakelite base plate (#DCD4C0): 0.09m W x 0.018m D x 0.09m H
    # Back face at Y=0.0, front faces -Y
    box_m(bm, -0.045, 0.045, -0.018, 0.000, -0.045, 0.045, bevel_m=0.003, mat_idx=5)

    # Raised inner bezel frame around rocker switch
    box_m(bm, -0.028, 0.028, -0.022, -0.016, -0.028, 0.028, bevel_m=0.0015, mat_idx=5)

    # Subtle dark recess slot around the rocker toggle
    box_m(bm, -0.015, 0.015, -0.023, -0.019, -0.020, 0.020, bevel_m=0.0, mat_idx=6)

    # Tilted cream Bakelite rocker toggle in center (protrudes out to Y = -0.030m)
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    tilt = Matrix.Rotation(math.radians(-12.0), 4, "X")
    for v in verts:
        p = Vector((v.co.x * 0.022, v.co.y * 0.012, v.co.z * 0.034))
        v.co = (tilt @ p) + Vector((0.0, -0.024, 0.0))
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = 5
    edges = list({e for v in verts for e in v.link_edges})
    ret_b = bmesh.ops.bevel(bm, geom=edges, offset=0.0012, segments=1, affect="EDGES", clamp_overlap=True)
    for bf in ret_b.get("faces", []):
        bf.material_index = 5

    # Small dark mounting screw caps top & bottom on faceplate
    for sz in (-0.035, 0.035):
        cyl_y_m(bm, 0.0, -0.0192, -0.017, sz, radius=0.0024, segs=6, mat_idx=8)

    return bm


# =============================================================================
# 3. BUILD wall_kotak_sekring (0.24m W x 0.11m D x 0.34m H, origin back-center Y=0)
# =============================================================================
def build_kotak_sekring():
    bm = bmesh.new()

    # Main weathered steel enclosure (#4A4D4F): 0.24m W x 0.092m D x 0.34m H
    # Back face at Y=0.0, front faces -Y. Total depth with front hardware = 0.11m (Y: -0.11..0.0)
    box_m(bm, -0.120, 0.120, -0.092, 0.000, -0.170, 0.170, bevel_m=0.004, mat_idx=0)

    # Top & bottom steel conduit collars (wiring entry)
    cyl_z_m(bm, -0.055, -0.042, 0.168, 0.180, 0.014, 0.014, segs=8, mat_idx=0)
    cyl_z_m(bm,  0.055, -0.042, 0.168, 0.180, 0.014, 0.014, segs=8, mat_idx=0)

    # Recessed dark interior fuse bay in upper half (X: -0.095..0.095, Z: 0.010..0.135)
    box_m(bm, -0.095, 0.095, -0.095, -0.072, 0.010, 0.135, bevel_m=0.0, mat_idx=8)

    # Raised steel perimeter frame around upper fuse bay
    box_m(bm, -0.108,  0.108, -0.100, -0.090,  0.132, 0.152, bevel_m=0.0, mat_idx=0)  # top
    box_m(bm, -0.108,  0.108, -0.100, -0.090, -0.008, 0.012, bevel_m=0.0, mat_idx=0)  # mid
    box_m(bm, -0.108, -0.092, -0.100, -0.090,  0.010, 0.135, bevel_m=0.0, mat_idx=0)  # left
    box_m(bm,  0.092,  0.108, -0.100, -0.090,  0.010, 0.135, bevel_m=0.0, mat_idx=0)  # right

    # 3 Classic 1996 Indonesian porcelain ceramic fuse plugs (sekring batu) inside upper bay
    for fx in (-0.056, 0.000, 0.056):
        # Ceramic base block
        box_m(bm, fx - 0.020, fx + 0.020, -0.088, -0.072, 0.038, 0.106, bevel_m=0.0, mat_idx=2)
        # Screw-in porcelain fuse cap (#E4E7DC)
        cyl_y_m(bm, fx, -0.104, -0.086, 0.072, radius=0.015, segs=8, bevel_m=0.0, mat_idx=2)
        # Brass threaded ring collar (#8C7244)
        cyl_y_m(bm, fx, -0.092, -0.085, 0.072, radius=0.017, segs=8, mat_idx=3)
        # Dark glass/brass center fuse indicator eye
        cyl_y_m(bm, fx, -0.107, -0.102, 0.072, radius=0.006, segs=6, mat_idx=3)

    # Lower steel access door panel (X: -0.106..0.106, Z: -0.152..-0.014)
    box_m(bm, -0.106, 0.106, -0.102, -0.090, -0.152, -0.014, bevel_m=0.002, mat_idx=0)

    # Muted red hazard stripe (#8C3B2B) across lower door + small warning badge
    box_m(bm, -0.102, 0.102, -0.1045, -0.100, -0.044, -0.024, bevel_m=0.0, mat_idx=7)
    # Embossed ventilation louvers on lower door
    for lz in (-0.126, -0.108, -0.090):
        box_m(bm, -0.072, 0.036, -0.105, -0.100, lz - 0.004, lz + 0.004, bevel_m=0.0, mat_idx=8)

    # Door latch / thumb turn on left of lower door
    box_m(bm, -0.096, -0.082, -0.108, -0.100, -0.088, -0.068, bevel_m=0.0, mat_idx=3)

    # Main lever switch on right side (classic throw-lever breaker handle)
    # Side pivot housing
    box_m(bm, 0.116, 0.132, -0.062, -0.028, -0.048, 0.012, bevel_m=0.0, mat_idx=0)
    # Lever arm angled forward & up to Y=-0.108
    add_swept_tube(
        bm,
        [
            (Vector((0.126, -0.045, -0.018)), 0.0055),
            (Vector((0.126, -0.082,  0.028)), 0.0055),
        ],
        segs=6,
        mat_idx=3,  # Brass/steel rod
    )
    # Muted red Bakelite/rubber grip at lever tip
    cyl_y_m(bm, 0.126, -0.110, -0.076, 0.032, radius=0.0095, segs=8, bevel_m=0.0, mat_idx=7)

    # 4 corner mounting screws on front frame
    for sx in (-0.108, 0.108):
        for sz in (-0.158, 0.158):
            cyl_y_m(bm, sx, -0.095, -0.090, sz, radius=0.0035, segs=6, mat_idx=8)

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
    """Unwrap and pack all 3 objects together into one non-overlapping 0..1 UV atlas."""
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
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1000
    scene.render.resolution_y = 700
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
        ("Key", (-1.4, -1.8, 1.9), 95.0),
        ("Fill", (1.6, -1.2, 1.3), 45.0),
        ("Rim", (0.2, 1.4, 1.5), 35.0),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 1.4
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.28)) - Vector(loc)).to_track_quat("-Z", "Y")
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

    # Place side-by-side for baking & hero preview; origins remain local
    lamp = finalize_mesh_obj("ceil_lampu_gantung", build_lampu_gantung(), mats, loc=(-0.28, 0.0, 0.56))
    switch = finalize_mesh_obj("wall_saklar_lampu", build_saklar_lampu(), mats, loc=(0.00, 0.00, 0.24))
    fuse = finalize_mesh_obj("wall_kotak_sekring", build_kotak_sekring(), mats, loc=(0.24, 0.00, 0.28))

    objs = [lamp, switch, fuse]
    pack_shared_uvs(objs)

    print("\n=== PROP LISTRIK & LAMPU 1996 VALIDATION ===")
    tot_tris = sum(validate_obj(o) for o in objs)
    print(f"  TOTAL TRIS = {tot_tris} (budget <= 2500)")
    assert tot_tris <= 2500, f"Total tris {tot_tris} exceeds 2500!"

    bake_shared_pbr(objs, "prop_listrik_lampu_1996", res=1024, samples=18)

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = lamp
    glb_path = os.path.join(MESH_DIR, "prop_listrik_lampu_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    print(f"Exported -> {glb_path}")

    # Render clean 3/4 hero preview showing all 3 items side-by-side
    cam = setup_studio_render(bpy.context.scene)
    cam.location = Vector((0.52, -1.25, 0.42))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((-0.02, 0.0, 0.28)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 48.0
    prev_path = os.path.join(PREV_DIR, "01_hero_34.png")
    bpy.context.scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered preview -> {prev_path}")


if __name__ == "__main__":
    main()
