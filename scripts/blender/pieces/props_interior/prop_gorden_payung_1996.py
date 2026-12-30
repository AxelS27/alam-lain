r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #23:
Gorden Kain Jadul & Tempat Payung Bambu (1996).

Exports 2 separate movable MeshParts in build/meshes/prop_gorden_payung_1996_high.glb (export_apply=False):
  1. wall_gorden_jendela — ~1.32m W x 0.08m D x 1.38m H (origin at top-back-center Y=0, Z=0):
       Turned walnut-teak curtain rod with finials, mounting brackets, curtain rings, and
       2 parted pleated vintage 1996 fabric curtain panels (#B5A58A / #7A5A45 muted woven cotton)
       slightly gathered. Snaps flush above any window.
  2. prop_tempat_payung — ~0.28m dia x 0.56m H (origin at bottom-center (0, 0, 0)):
       Classic woven bamboo/rattan cylindrical umbrella stand (#9D7E4E / #6F5432) holding
       1 folded vintage dark umbrella (#2B3238) with curved wooden handle.

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_gorden_payung_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_gorden_payung_1996")


# =============================================================================
# GEOMETRY HELPERS (Closed Solids, Cylinders, Swept Tubes, Normal Fix)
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


def cyl_x_m(bm, x0, x1, cy, cz, r1, r2=None, segs=14, mat_idx=0):
    """Closed solid cylinder/frustum aligned along the X axis."""
    depth = x1 - x0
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
    rot = Matrix.Rotation(math.pi * 0.5, 4, "Y")
    cx = (x0 + x1) * 0.5
    for v in verts:
        v.co = (rot @ v.co) + Vector((cx, cy, cz))
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_idx


def cyl_y_m(bm, cx, y0, y1, cz, radius, segs=12, mat_idx=0):
    """Closed solid cylinder aligned along the Y axis."""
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
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_idx


def cyl_z_m(bm, cx, cy, z0, z1, r1, r2=None, segs=14, mat_idx=0):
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


def add_torus_ring_x(bm, cx, cy, cz, major_r, minor_r, segs=10, tube_segs=4, mat_idx=0):
    """Closed solid ring in Y-Z plane wrapped around X axis (for curtain rings)."""
    rings = []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        center = Vector((cx, cy + major_r * ca, cz + major_r * sa))
        radial = Vector((0.0, ca, sa))
        tangent_x = Vector((1.0, 0.0, 0.0))
        ring = []
        for j in range(tube_segs):
            tang = 2.0 * math.pi * j / tube_segs
            pt = center + radial * (minor_r * math.cos(tang)) + tangent_x * (minor_r * math.sin(tang))
            ring.append(bm.verts.new(pt))
        rings.append(ring)

    created = []
    for i in range(segs):
        inext = (i + 1) % segs
        r0, r1 = rings[i], rings[inext]
        for j in range(tube_segs):
            jnext = (j + 1) % tube_segs
            f = bm.faces.new((r0[j], r1[j], r1[jnext], r0[jnext]))
            f.material_index = mat_idx
            created.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_torus_ring_z(bm, cx, cy, cz, major_r, minor_r, segs=18, tube_segs=4, mat_idx=0):
    """Closed solid horizontal ring in X-Y plane around Z axis (for rattan hoops)."""
    rings = []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        center = Vector((cx + major_r * ca, cy + major_r * sa, cz))
        radial = Vector((ca, sa, 0.0))
        up = Vector((0.0, 0.0, 1.0))
        ring = []
        for j in range(tube_segs):
            tang = 2.0 * math.pi * j / tube_segs
            pt = center + radial * (minor_r * math.cos(tang)) + up * (minor_r * math.sin(tang))
            ring.append(bm.verts.new(pt))
        rings.append(ring)

    created = []
    for i in range(segs):
        inext = (i + 1) % segs
        r0, r1 = rings[i], rings[inext]
        for j in range(tube_segs):
            jnext = (j + 1) % tube_segs
            f = bm.faces.new((r0[j], r1[j], r1[jnext], r0[jnext]))
            f.material_index = mat_idx
            created.append(f)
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


def add_hollow_cylinder_z(bm, cx, cy, z0, z1, r_outer, r_inner, floor_h=0.025, segs=18, mat_idx=0):
    """Closed solid hollow cylindrical vessel with solid bottom floor."""
    outer_bot = []
    outer_top = []
    inner_bot = []
    inner_top = []
    z_floor = z0 + floor_h
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        outer_bot.append(bm.verts.new((cx + r_outer * ca, cy + r_outer * sa, z0)))
        outer_top.append(bm.verts.new((cx + r_outer * ca, cy + r_outer * sa, z1)))
        inner_bot.append(bm.verts.new((cx + r_inner * ca, cy + r_inner * sa, z_floor)))
        inner_top.append(bm.verts.new((cx + r_inner * ca, cy + r_inner * sa, z1)))

    created = []
    for i in range(segs):
        inext = (i + 1) % segs
        # Outer wall
        f1 = bm.faces.new((outer_bot[i], outer_bot[inext], outer_top[inext], outer_top[i]))
        # Inner wall
        f2 = bm.faces.new((inner_bot[inext], inner_bot[i], inner_top[i], inner_top[inext]))
        # Top rim
        f3 = bm.faces.new((outer_top[i], outer_top[inext], inner_top[inext], inner_top[i]))
        for f in (f1, f2, f3):
            f.material_index = mat_idx
            created.append(f)

    f_ob = bm.faces.new(list(reversed(outer_bot)))
    f_ib = bm.faces.new(inner_bot)
    f_ob.material_index = mat_idx
    f_ib.material_index = mat_idx
    created.extend([f_ob, f_ib])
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
# MATERIALS (Walnut-Teak, 1996 Woven Cotton, Bamboo/Rattan, Dark Umbrella, Iron)
# =============================================================================
def make_teak_material():
    """Walnut-teak wood shader (#3A261B, #563B2C, #684633)."""
    m = bpy.data.materials.new("gp_teak_1996")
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
    mp.inputs["Scale"].default_value = (12.0, 4.0, 4.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.0
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.62
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 3.5
    wave.inputs["Distortion"].default_value = 3.5
    wave.inputs["Detail"].default_value = 3.0
    mix_g = nt.nodes.new("ShaderNodeMix")
    mix_g.data_type = "FLOAT"
    mix_g.inputs["Factor"].default_value = 0.55

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.16
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#3A261B")
    el_mid = ramp.color_ramp.elements.new(0.54)
    el_mid.color = kl.hex_to_linear("#563B2C")
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = kl.hex_to_linear("#684633")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.06
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.38

    r_ramp = nt.nodes.new("ShaderNodeValToRGB")
    r_ramp.color_ramp.elements[0].position = 0.2
    r_ramp.color_ramp.elements[0].color = (0.34, 0.34, 0.34, 1.0)
    r_ramp.color_ramp.elements[1].position = 0.85
    r_ramp.color_ramp.elements[1].color = (0.56, 0.56, 0.56, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.004

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mix_g.inputs["A"])
    nt.links.new(wave.outputs["Fac"], mix_g.inputs["B"])
    nt.links.new(mix_g.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(mix_g.outputs["Result"], r_ramp.inputs["Fac"])
    nt.links.new(r_ramp.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(mix_g.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_curtain_fabric_material():
    """Muted 1996 woven cotton curtain (#B5A58A oatmeal cream + #7A5A45 warm earth stripe/weave)."""
    m = bpy.data.materials.new("gp_curtain_cotton_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#B5A58A")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Fine cotton weave (warp & weft via high-frequency wave bands)
    w_warp = nt.nodes.new("ShaderNodeTexWave")
    w_warp.wave_type = "BANDS"
    w_warp.bands_direction = "X"
    w_warp.inputs["Scale"].default_value = 55.0
    w_warp.inputs["Distortion"].default_value = 0.5
    w_warp.inputs["Detail"].default_value = 1.0

    w_weft = nt.nodes.new("ShaderNodeTexWave")
    w_weft.wave_type = "BANDS"
    w_weft.bands_direction = "Z"
    w_weft.inputs["Scale"].default_value = 55.0
    w_weft.inputs["Distortion"].default_value = 0.5
    w_weft.inputs["Detail"].default_value = 1.0

    mix_weave = nt.nodes.new("ShaderNodeMix")
    mix_weave.data_type = "FLOAT"
    mix_weave.inputs["Factor"].default_value = 0.5

    # Vintage 1996 rural Indonesian gingham/kotak-kotak woven cotton (muted sage-olive & faded cream)
    checker = nt.nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 34.0
    checker.inputs["Color1"].default_value = kl.hex_to_linear("#CFC7B4")
    checker.inputs["Color2"].default_value = kl.hex_to_linear("#8E9683")

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.5
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.65

    mix_age = nt.nodes.new("ShaderNodeMix")
    mix_age.data_type = "RGBA"
    mix_age.blend_type = "MULTIPLY"
    mix_age.inputs["Factor"].default_value = 0.16
    mix_age.inputs["B"].default_value = kl.hex_to_linear("#B9AC96")

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.20
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#6E7764")
    el_mid = ramp.color_ramp.elements.new(0.50)
    el_mid.color = kl.hex_to_linear("#A7AB99")
    ramp.color_ramp.elements[2].position = 0.80
    ramp.color_ramp.elements[2].color = kl.hex_to_linear("#CFC7B4")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.12
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.52

    r_ramp = nt.nodes.new("ShaderNodeValToRGB")
    r_ramp.color_ramp.elements[0].position = 0.2
    r_ramp.color_ramp.elements[0].color = (0.82, 0.82, 0.82, 1.0)
    r_ramp.color_ramp.elements[1].position = 0.85
    r_ramp.color_ramp.elements[1].color = (0.94, 0.94, 0.94, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.002

    nt.links.new(tc.outputs["Object"], w_warp.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], w_weft.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], checker.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    nt.links.new(w_warp.outputs["Fac"], mix_weave.inputs["A"])
    nt.links.new(w_weft.outputs["Fac"], mix_weave.inputs["B"])

    nt.links.new(checker.outputs["Color"], mix_age.inputs["A"])
    nt.links.new(mix_age.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    nt.links.new(mix_weave.outputs["Result"], r_ramp.inputs["Fac"])
    nt.links.new(r_ramp.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(mix_weave.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_bamboo_rattan_material():
    """Classic woven bamboo/rattan (#9D7E4E / #6F5432) with basketweave relief."""
    m = bpy.data.materials.new("gp_bamboo_rattan_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#9D7E4E")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Checker/Brick weave approximation in 3D object space using orthogonal wave bands
    w_h = nt.nodes.new("ShaderNodeTexWave")
    w_h.wave_type = "BANDS"
    w_h.bands_direction = "Z"
    w_h.inputs["Scale"].default_value = 26.0
    w_h.inputs["Distortion"].default_value = 0.4
    w_h.inputs["Detail"].default_value = 1.5

    w_v = nt.nodes.new("ShaderNodeTexWave")
    w_v.wave_type = "BANDS"
    w_v.bands_direction = "DIAGONAL"
    w_v.inputs["Scale"].default_value = 22.0
    w_v.inputs["Distortion"].default_value = 0.5
    w_v.inputs["Detail"].default_value = 1.5

    mix_w = nt.nodes.new("ShaderNodeMix")
    mix_w.data_type = "FLOAT"
    mix_w.inputs["Factor"].default_value = 0.48

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 6.0

    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "FLOAT"
    mix_c.inputs["Factor"].default_value = 0.30

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#6F5432")
    el_mid = ramp.color_ramp.elements.new(0.52)
    el_mid.color = kl.hex_to_linear("#87693F")
    ramp.color_ramp.elements[2].position = 0.84
    ramp.color_ramp.elements[2].color = kl.hex_to_linear("#9D7E4E")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.10
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.55

    r_ramp = nt.nodes.new("ShaderNodeValToRGB")
    r_ramp.color_ramp.elements[0].position = 0.2
    r_ramp.color_ramp.elements[0].color = (0.52, 0.52, 0.52, 1.0)
    r_ramp.color_ramp.elements[1].position = 0.85
    r_ramp.color_ramp.elements[1].color = (0.76, 0.76, 0.76, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.24
    bump.inputs["Distance"].default_value = 0.004

    nt.links.new(tc.outputs["Object"], w_h.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], w_v.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(w_h.outputs["Fac"], mix_w.inputs["A"])
    nt.links.new(w_v.outputs["Fac"], mix_w.inputs["B"])
    nt.links.new(mix_w.outputs["Result"], mix_c.inputs["A"])
    nt.links.new(noise.outputs["Fac"], mix_c.inputs["B"])
    nt.links.new(mix_c.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(mix_w.outputs["Result"], r_ramp.inputs["Fac"])
    nt.links.new(r_ramp.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(mix_w.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_umbrella_cloth_material():
    """Folded vintage dark umbrella (#2B3238) nylon-cotton cloth."""
    m = bpy.data.materials.new("gp_umbrella_cloth_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#2B3238")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 5.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#21262B")
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = kl.hex_to_linear("#2B3238")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.06
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.45

    bsdf.inputs["Roughness"].default_value = 0.62

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.002

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_dark_brass_iron_material():
    """Aged brass/dark iron hardware (#4E4332) for rings, ferrule, and fasteners."""
    m = bpy.data.materials.new("gp_aged_brass_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#4E4332")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.72

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 4.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#352E24")
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = kl.hex_to_linear("#6B5B40")

    r_ramp = nt.nodes.new("ShaderNodeValToRGB")
    r_ramp.color_ramp.elements[0].position = 0.2
    r_ramp.color_ramp.elements[0].color = (0.36, 0.36, 0.36, 1.0)
    r_ramp.color_ramp.elements[1].position = 0.8
    r_ramp.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], r_ramp.inputs["Fac"])
    nt.links.new(r_ramp.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_shared_materials():
    return [
        make_teak_material(),           # 0: teak rod, finials, brackets, umbrella handle
        make_curtain_fabric_material(), # 1: muted 1996 woven cotton (#B5A58A / #7A5A45)
        make_bamboo_rattan_material(),  # 2: woven bamboo/rattan (#9D7E4E / #6F5432)
        make_umbrella_cloth_material(), # 3: folded dark umbrella (#2B3238)
        make_dark_brass_iron_material(),# 4: rings, ferrule, fasteners
    ]


# =============================================================================
# CURTAIN PANEL BUILDER (Closed-Solid Pleated & Slightly Gathered Fabric)
# =============================================================================
def add_pleated_curtain_panel(bm, side_sign, x_inner_top, x_outer_top, y_rod, z_top, z_bot, mat_idx=1):
    """Build one closed-solid pleated, slightly gathered curtain panel.
    side_sign: -1 for left panel, +1 for right panel.
    """
    nx = 13  # horizontal sample columns (6 full pleats)
    nz = 6   # vertical sample rows
    thick = 0.009

    front_grid = []
    back_grid = []

    for j in range(nz):
        v = j / (nz - 1)  # 0 at top, 1 at bottom
        z = z_top + (z_bot - z_top) * v

        # Slight gathering inward near mid-height (v ~ 0.55) pulling inner edge outward
        gather = math.sin(v * math.pi) * 0.055 if v > 0.05 else 0.0
        # Slight outward flare at bottom hem
        flare = 0.025 * (v ** 1.5)

        x_in = x_inner_top + side_sign * (gather - flare * 0.4)
        x_out = x_outer_top + side_sign * (flare * 0.5)

        # Ensure x_min < x_max regardless of side_sign
        x_start = x_in
        x_end = x_out

        # Pleat depth grows from pinched top header to full drape
        pleat_amp = 0.011 + 0.010 * math.sin(v * math.pi * 0.8)

        f_row = []
        b_row = []
        for i in range(nx):
            u = i / (nx - 1)
            x = x_start + (x_end - x_start) * u
            # Alternating pleat wave across panel width
            wave = math.cos(u * math.pi * 5.0)
            y_center = y_rod - 0.004 + pleat_amp * wave
            # Keep back face clear of wall Y=0
            y_back = min(-0.012, y_center + thick * 0.5)
            y_front = y_back - thick
            f_row.append(bm.verts.new((x, y_front, z)))
            b_row.append(bm.verts.new((x, y_back, z)))
        front_grid.append(f_row)
        back_grid.append(b_row)

    created = []
    # Front and back faces
    for j in range(nz - 1):
        for i in range(nx - 1):
            ff = bm.faces.new((
                front_grid[j][i],
                front_grid[j][i + 1],
                front_grid[j + 1][i + 1],
                front_grid[j + 1][i],
            ))
            fb = bm.faces.new((
                back_grid[j][i],
                back_grid[j + 1][i],
                back_grid[j + 1][i + 1],
                back_grid[j][i + 1],
            ))
            ff.material_index = mat_idx
            fb.material_index = mat_idx
            created.extend([ff, fb])

    # Top and bottom edges
    for i in range(nx - 1):
        ft = bm.faces.new((
            front_grid[0][i],
            back_grid[0][i],
            back_grid[0][i + 1],
            front_grid[0][i + 1],
        ))
        fbot = bm.faces.new((
            front_grid[-1][i],
            front_grid[-1][i + 1],
            back_grid[-1][i + 1],
            back_grid[-1][i],
        ))
        ft.material_index = mat_idx
        fbot.material_index = mat_idx
        created.extend([ft, fbot])

    # Left and right edges
    for j in range(nz - 1):
        fl = bm.faces.new((
            front_grid[j][0],
            front_grid[j + 1][0],
            back_grid[j + 1][0],
            back_grid[j][0],
        ))
        fr = bm.faces.new((
            front_grid[j][-1],
            back_grid[j][-1],
            back_grid[j + 1][-1],
            front_grid[j + 1][-1],
        ))
        fl.material_index = mat_idx
        fr.material_index = mat_idx
        created.extend([fl, fr])

    bmesh.ops.recalc_face_normals(bm, faces=created)


# =============================================================================
# MESHPART 1: wall_gorden_jendela (~1.32m W x 0.08m D x 1.38m H, origin top-back-center Y=0, Z=0)
# =============================================================================
def build_wall_gorden_jendela(mats):
    bm = bmesh.new()

    y_rod = -0.052
    z_rod = -0.022

    # Main turned walnut-teak curtain rod (X: -0.57 to +0.57)
    cyl_x_m(bm, -0.57, 0.57, y_rod, z_rod, 0.012, 0.012, segs=12, mat_idx=0)

    # Turned walnut-teak finials at both ends (reaching X = ±0.66m -> 1.32m total width)
    for sx in (-1.0, 1.0):
        x0 = sx * 0.57
        x1 = sx * 0.59
        x2 = sx * 0.625
        x3 = sx * 0.648
        x4 = sx * 0.660
        if sx > 0:
            cyl_x_m(bm, x0, x1, y_rod, z_rod, 0.018, 0.014, segs=10, mat_idx=0)
            cyl_x_m(bm, x1, x2, y_rod, z_rod, 0.013, 0.022, segs=10, mat_idx=0)
            cyl_x_m(bm, x2, x3, y_rod, z_rod, 0.022, 0.012, segs=10, mat_idx=0)
            cyl_x_m(bm, x3, x4, y_rod, z_rod, 0.012, 0.004, segs=8, mat_idx=0)
        else:
            cyl_x_m(bm, x1, x0, y_rod, z_rod, 0.014, 0.018, segs=10, mat_idx=0)
            cyl_x_m(bm, x2, x1, y_rod, z_rod, 0.022, 0.013, segs=10, mat_idx=0)
            cyl_x_m(bm, x3, x2, y_rod, z_rod, 0.012, 0.022, segs=10, mat_idx=0)
            cyl_x_m(bm, x4, x3, y_rod, z_rod, 0.004, 0.012, segs=8, mat_idx=0)

    # 2 Wall mounting brackets (backplate flush at Y=0, top at Z=0)
    for bx in (-0.46, 0.46):
        # Vertical wall backplate (Y: -0.010 to 0.0, Z: -0.056 to 0.0)
        box_m(bm, bx - 0.016, bx + 0.016, -0.010, 0.0, -0.056, 0.0, bevel_m=0.002, mat_idx=0)
        # Horizontal support arm
        box_m(bm, bx - 0.010, bx + 0.010, y_rod - 0.012, -0.009, z_rod - 0.012, z_rod + 0.006, bevel_m=0.002, mat_idx=0)
        # Cradle collar around rod
        cyl_x_m(bm, bx - 0.013, bx + 0.013, y_rod, z_rod, 0.016, 0.016, segs=12, mat_idx=0)
        # Brass screw head on backplate
        cyl_y_m(bm, bx, -0.013, -0.009, -0.044, 0.004, segs=8, mat_idx=4)

    # 8 Curtain rings (4 per panel)
    for rx in (-0.52, -0.40, -0.28, -0.18, 0.18, 0.28, 0.40, 0.52):
        add_torus_ring_x(bm, rx, y_rod, z_rod, 0.017, 0.003, segs=8, tube_segs=4, mat_idx=4)

    # 1996 Indonesian village window-sized curtain: shorter drop (-1.02m), pinched waist tie-backs, & top poni valance!
    add_pleated_curtain_panel(bm, -1.0, -0.14, -0.55, y_rod, -0.036, -1.020, mat_idx=1)
    add_pleated_curtain_panel(bm, +1.0, +0.14, +0.55, y_rod, -0.036, -1.020, mat_idx=1)

    # Top gathered valance (poni gorden jadul) spanning across the window top
    box_m(bm, -0.56, 0.56, y_rod - 0.022, y_rod - 0.006, -0.155, -0.028, bevel_m=0.003, mat_idx=1)
    # Matching fabric tie-back cinch bands (tali pengikat gorden) around mid-height of each panel
    for sx in (-1.0, 1.0):
        cx_tie = sx * 0.40
        box_m(bm, cx_tie - 0.16, cx_tie + 0.16, y_rod - 0.026, y_rod - 0.002, -0.575, -0.535, bevel_m=0.003, mat_idx=0)

    return bm


# =============================================================================
# MESHPART 2: prop_tempat_payung (~0.28m dia x 0.56m H, origin bottom-center (0,0,0))
# =============================================================================
def build_prop_tempat_payung(mats):
    bm = bmesh.new()

    # Woven bamboo/rattan cylindrical stand (0.28m outer dia -> r=0.14m, height 0.44m)
    add_hollow_cylinder_z(
        bm,
        cx=0.0,
        cy=0.0,
        z0=0.0,
        z1=0.440,
        r_outer=0.132,
        r_inner=0.114,
        floor_h=0.028,
        segs=18,
        mat_idx=2,
    )

    # Reinforcing woven rattan hoops (bottom foot, mid band, top rim) giving 0.28m max dia
    add_torus_ring_z(bm, 0.0, 0.0, 0.016, 0.131, 0.009, segs=18, tube_segs=4, mat_idx=2)
    add_torus_ring_z(bm, 0.0, 0.0, 0.220, 0.132, 0.007, segs=18, tube_segs=4, mat_idx=2)
    add_torus_ring_z(bm, 0.0, 0.0, 0.432, 0.131, 0.009, segs=18, tube_segs=4, mat_idx=2)

    # 1 Folded vintage dark umbrella (#2B3238) leaning inside the stand
    # Build umbrella in local coordinates along +Z, then tilt & place inside the stand
    bm_umb = bmesh.new()

    # Metal ferrule tip at bottom (z = 0.0 .. 0.045)
    cyl_z_m(bm_umb, 0.0, 0.0, 0.0, 0.045, 0.006, 0.009, segs=8, mat_idx=4)

    # Folded pleated fabric canopy (z = 0.042 .. 0.395)
    segs_u = 12
    rings_z = [
        (0.042, 0.011, 0.002),
        (0.140, 0.023, 0.005),
        (0.240, 0.028, 0.006),
        (0.320, 0.025, 0.005),
        (0.395, 0.013, 0.002),
    ]
    u_rings = []
    for rz, rad, amp in rings_z:
        ring = []
        for i in range(segs_u):
            ang = 2.0 * math.pi * i / segs_u
            # Subtle 6-fold pleat modulation
            r_mod = rad + amp * math.cos(6.0 * ang)
            ring.append(bm_umb.verts.new((r_mod * math.cos(ang), r_mod * math.sin(ang), rz)))
        u_rings.append(ring)

    u_faces = []
    for k in range(len(u_rings) - 1):
        r0, r1 = u_rings[k], u_rings[k + 1]
        for i in range(segs_u):
            inext = (i + 1) % segs_u
            f = bm_umb.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = 3
            u_faces.append(f)
    f_bot = bm_umb.faces.new(list(reversed(u_rings[0])))
    f_top = bm_umb.faces.new(u_rings[-1])
    f_bot.material_index = 3
    f_top.material_index = 3
    u_faces.extend([f_bot, f_top])
    bmesh.ops.recalc_face_normals(bm_umb, faces=u_faces)

    # Tie strap around middle of folded canopy (z = 0.215 .. 0.232)
    cyl_z_m(bm_umb, 0.0, 0.0, 0.215, 0.232, 0.032, 0.032, segs=12, mat_idx=4)

    # Upper shaft + brass collar (z = 0.390 .. 0.460)
    cyl_z_m(bm_umb, 0.0, 0.0, 0.390, 0.455, 0.007, 0.007, segs=8, mat_idx=4)
    cyl_z_m(bm_umb, 0.0, 0.0, 0.445, 0.462, 0.011, 0.011, segs=10, mat_idx=4)

    # Curved wooden J-handle (teak, mat_idx=0) from z=0.460 up and curving to z~0.550
    handle_pts = [
        (Vector((0.0, 0.0, 0.458)), 0.010),
        (Vector((0.0, 0.0, 0.495)), 0.0105),
        (Vector((0.008, 0.0, 0.525)), 0.011),
        (Vector((0.025, 0.0, 0.542)), 0.011),
        (Vector((0.046, 0.0, 0.544)), 0.011),
        (Vector((0.064, 0.0, 0.530)), 0.0105),
        (Vector((0.072, 0.0, 0.506)), 0.010),
        (Vector((0.070, 0.0, 0.486)), 0.009),
    ]
    add_swept_tube(bm_umb, handle_pts, segs=8, mat_idx=0)

    # Transform umbrella to lean naturally inside the bamboo stand (top at Z ~ 0.56m)
    rot_tilt = Matrix.Rotation(math.radians(9.0), 4, "Y") @ Matrix.Rotation(math.radians(-18.0), 4, "Z")
    trans = Matrix.Translation(Vector((-0.035, 0.015, 0.028)))
    xform = trans @ rot_tilt
    bmesh.ops.transform(bm_umb, matrix=xform, verts=bm_umb.verts)

    # Merge umbrella into stand bmesh via temporary mesh
    tmp_mesh = bpy.data.meshes.new("_tmp_umb")
    bm_umb.to_mesh(tmp_mesh)
    bm_umb.free()
    bm.from_mesh(tmp_mesh)
    bpy.data.meshes.remove(tmp_mesh)

    return bm


# =============================================================================
# FINALIZE, PACK UVS, VALIDATE, BAKE, EXPORT & PREVIEW RENDER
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
    """Unwrap and pack all objects together into one non-overlapping 0..1 UV atlas."""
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
    scene.render.resolution_y = 750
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
        ("Key", (-2.2, -2.6, 2.4), 160.0),
        ("Fill", (2.4, -1.8, 1.5), 70.0),
        ("Rim", (0.2, 2.2, 2.0), 55.0),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 2.0
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0.15, 0.0, 0.72)) - Vector(loc)).to_track_quat("-Z", "Y")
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
    curtain = finalize_mesh_obj(
        "wall_gorden_jendela",
        build_wall_gorden_jendela(mats),
        mats,
        loc=(-0.22, 0.0, 1.42),
    )
    stand = finalize_mesh_obj(
        "prop_tempat_payung",
        build_prop_tempat_payung(mats),
        mats,
        loc=(0.58, -0.16, 0.0),
    )

    pack_shared_uvs([curtain, stand])

    print("\n=== PROP GORDEN & TEMPAT PAYUNG 1996 VALIDATION ===")
    tot_tris = validate_obj(curtain) + validate_obj(stand)
    print(f"  TOTAL TRIS = {tot_tris} (budget <= 3000)")
    assert tot_tris <= 3000, f"Total tris {tot_tris} exceeds 3000!"

    bake_shared_pbr([curtain, stand], "prop_gorden_payung_1996", res=1024, samples=18)

    bpy.ops.object.select_all(action="DESELECT")
    curtain.select_set(True)
    stand.select_set(True)
    bpy.context.view_layer.objects.active = curtain
    glb_path = os.path.join(MESH_DIR, "prop_gorden_payung_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    print(f"Exported -> {glb_path}")

    # Render clean 3/4 hero preview showing both items
    cam = setup_studio_render(bpy.context.scene)
    cam.location = Vector((1.22, -2.85, 1.08))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((0.05, -0.05, 0.66)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 45.0
    prev_path = os.path.join(PREV_DIR, "01_hero_34.png")
    bpy.context.scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered preview -> {prev_path}")


if __name__ == "__main__":
    main()
