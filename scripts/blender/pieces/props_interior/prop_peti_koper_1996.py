r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #22:
Peti Kayu Berengsel & Koper Tua (1996).

Exports 3 separate MeshParts in a single Roblox-ready GLB (`export_apply=False`):
  build/meshes/prop_peti_koper_1996_high.glb
    1. peti_body      (~0.82m W x 0.46m D x 0.42m H, origin at bottom-center (0, 0, 0)):
                      True hollow wooden storage chest with real recessed interior floor & walls
                      (for hiding keys/notes), iron corner straps, side carry handles, and front
                      brass lock hasp staple.
    2. peti_lid       (Separately hinged chest lid with iron straps & front brass hasp strap,
                      origin placed at the rear-top hinge edge (0.0, +0.23m, 0.42m) so rotating
                      around X swings it open cleanly upward).
    3. item_koper_tua (~0.56m W x 0.36m D x 0.18m H, origin at bottom-center):
                      Vintage 1996 dark-brown leather/fiber suitcase (#4A2E20) with reinforced
                      corners, twin brass latches, and carry handle.

Shared 1024px PBR textures baked to:
  build/textures/prop_peti_koper_1996_{color,roughness,normal}.png

Verification renders saved to:
  build/previews/prop_peti_koper_1996/{01_closed_hero,02_lid_open}.png

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_peti_koper_1996.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PIECES_DIR = os.path.dirname(SCRIPT_DIR)
BLENDER_DIR = os.path.dirname(PIECES_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_peti_koper_1996")


# =============================================================================
# GEOMETRY HELPERS (Closed Solids, Swept Tubes, Outward Normals)
# =============================================================================
def box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.0025, segments=1, mat_idx=0):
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
        ret_b = bmesh.ops.bevel(
            bm, geom=edges, offset=bevel_m, segments=segments,
            affect="EDGES", clamp_overlap=True,
        )
        for bf in ret_b.get("faces", []):
            bf.material_index = mat_idx


def cyl_m(bm, cx, cy, cz, radius, depth, segs=10, axis="Z", mat_idx=0):
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=radius, radius2=radius, depth=depth,
    )
    verts = ret["verts"]
    for v in verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        if axis == "X":
            v.co = Vector((z + cx, y + cy, x + cz))
        elif axis == "Y":
            v.co = Vector((x + cx, z + cy, y + cz))
        else:
            v.co = Vector((x + cx, y + cy, z + cz))
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_idx


def add_swept_tube(bm, points_radii, segs=6, mat_idx=0):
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
# MATERIALS (Locked Walnut-Teak, Dark Iron, Brass, Vintage Leather)
# =============================================================================
def make_teak_material():
    """Locked walnut-teak palette (#3A261B, #563B2C, #684633) matching prop_meja_tamu_makan_1996."""
    m = bpy.data.materials.new("peti_walnut_teak_1996")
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
    mp.inputs["Scale"].default_value = (1.4, 10.0, 4.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 3.2
    wave.inputs["Distortion"].default_value = 4.2
    wave.inputs["Detail"].default_value = 3.5
    mix_g = nt.nodes.new("ShaderNodeMix")
    mix_g.data_type = "FLOAT"
    mix_g.inputs["Factor"].default_value = 0.56

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.16
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#3A261B")
    el_mid = ramp.color_ramp.elements.new(0.54)
    el_mid.color = kl.hex_to_linear("#563B2C")
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = kl.hex_to_linear("#684633")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.10
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.36

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.62
    rm.inputs["To Max"].default_value = 0.80
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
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


def make_iron_material():
    """Dark iron straps & carry handles (#36383A)."""
    m = bpy.data.materials.new("peti_dark_iron_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#36383A")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.45

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 22.0
    noise.inputs["Detail"].default_value = 6.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#292B2D")
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = kl.hex_to_linear("#3F4245")

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.50
    rm.inputs["To Max"].default_value = 0.70

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_brass_material():
    """Aged brass lock hasp & suitcase latches (#8C7244)."""
    m = bpy.data.materials.new("peti_brass_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#8C7244")
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#8C7244")
    bsdf.inputs["Metallic"].default_value = 0.35
    bsdf.inputs["Roughness"].default_value = 0.38
    return m


def make_leather_material():
    """Vintage 1996 dark-brown leather/fiber suitcase (#4A2E20)."""
    m = bpy.data.materials.new("koper_leather_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#4A2E20")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 34.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.65

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.22
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#3A2217")
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = kl.hex_to_linear("#583828")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.08
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.34

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.65
    rm.inputs["To Max"].default_value = 0.84
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.0015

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


# =============================================================================
# 1. PETI BODY (~0.82m W x 0.46m D x 0.42m H, origin at bottom-center (0,0,0))
# =============================================================================
def build_peti_body(mats):
    bm = bmesh.new()
    W, D, H = 0.82, 0.46, 0.42
    hx, hy = W * 0.5, D * 0.5
    wt = 0.028  # Wood wall thickness
    z_base = 0.024

    # Two low wooden base skids (Z: 0.00 -> 0.024)
    for sx in (-1.0, 1.0):
        cx = sx * (hx - 0.055)
        box_m(bm, cx - 0.032, cx + 0.032, -hy + 0.012, hy - 0.012, 0.0, z_base, bevel_m=0.002, mat_idx=0)

    # Solid recessed interior chest floor (Z: 0.024 -> 0.054)
    box_m(bm, -hx + 0.002, hx - 0.002, -hy + 0.002, hy - 0.002, z_base, 0.054, bevel_m=0.002, mat_idx=0)

    # 4 True hollow walls (Z: 0.054 -> 0.420)
    box_m(bm, -hx, hx, -hy, -hy + wt, 0.054, H, bevel_m=0.002, mat_idx=0)            # Front (-Y)
    box_m(bm, -hx, hx, hy - wt, hy, 0.054, H, bevel_m=0.002, mat_idx=0)              # Back (+Y)
    box_m(bm, -hx, -hx + wt, -hy + wt + 0.001, hy - wt - 0.001, 0.054, H, bevel_m=0.002, mat_idx=0)  # Left
    box_m(bm, hx - wt, hx, -hy + wt + 0.001, hy - wt - 0.001, 0.054, H, bevel_m=0.002, mat_idx=0)    # Right

    # Mid-height & upper horizontal wood trim rails around exterior
    for z0, z1 in ((0.054, 0.084), (H - 0.032, H - 0.002)):
        box_m(bm, -hx - 0.004, hx + 0.004, -hy - 0.004, -hy + 0.002, z0, z1, bevel_m=0.0015, mat_idx=0)
        box_m(bm, -hx - 0.004, hx + 0.004, hy - 0.002, hy + 0.004, z0, z1, bevel_m=0.0015, mat_idx=0)
        box_m(bm, -hx - 0.004, -hx + 0.002, -hy, hy, z0, z1, bevel_m=0.0015, mat_idx=0)
        box_m(bm, hx - 0.002, hx + 0.004, -hy, hy, z0, z1, bevel_m=0.0015, mat_idx=0)

    # Iron corner straps (4 vertical L-brackets wrapping X and Y corners, proud of 4mm wood trim)
    st = 0.0075
    sw = 0.036
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            # Face on X-side (extends out to hx + st)
            x0 = hx + 0.0005 if sx > 0 else -hx - st
            x1 = hx + st if sx > 0 else -hx - 0.0005
            y0 = hy - sw if sy > 0 else -hy - st
            y1 = hy + st if sy > 0 else -hy + sw
            box_m(bm, x0, x1, y0, y1, z_base, H - 0.002, bevel_m=0.001, mat_idx=1)
            # Face on Y-side (stops short of X-plate to avoid coplanar overlap)
            y0f = hy + 0.0005 if sy > 0 else -hy - st
            y1f = hy + st if sy > 0 else -hy - 0.0005
            x0f = hx - sw if sx > 0 else -hx - 0.0002
            x1f = hx + 0.0002 if sx > 0 else -hx + sw
            box_m(bm, x0f, x1f, y0f, y1f, z_base, H - 0.002, bevel_m=0.001, mat_idx=1)

    # Twin vertical iron bands on front & back (aligned with lid straps at X = +-0.23)
    for bx in (-0.23, 0.23):
        box_m(bm, bx - 0.016, bx + 0.016, -hy - 0.006, -hy - 0.001, z_base, H - 0.002, bevel_m=0.001, mat_idx=1)
        box_m(bm, bx - 0.016, bx + 0.016, hy + 0.001, hy + 0.006, z_base, H - 0.002, bevel_m=0.001, mat_idx=1)

    # Side iron carry handles (-X and +X)
    for sx in (-1.0, 1.0):
        xp = sx * (hx + 0.004)
        xo = sx * (hx + 0.022)
        # Mounting plate
        box_m(bm, min(xp, sx * hx), max(xp, sx * hx), -0.055, 0.055, 0.235, 0.285, bevel_m=0.0015, mat_idx=1)
        # Eyelets
        for ey in (-0.036, 0.036):
            cyl_m(bm, xp + sx * 0.006, ey, 0.262, 0.007, 0.012, segs=8, axis="X", mat_idx=1)
        # Drop bail handle (swept tube)
        pts = [
            (Vector((xp + sx * 0.006, -0.036, 0.260)), 0.0055),
            (Vector((xo, -0.034, 0.228)), 0.0055),
            (Vector((xo + sx * 0.003, 0.0, 0.214)), 0.0065),
            (Vector((xo, 0.034, 0.228)), 0.0055),
            (Vector((xp + sx * 0.006, 0.036, 0.260)), 0.0055),
        ]
        add_swept_tube(bm, pts, segs=6, mat_idx=1)

    # Front brass lock hasp escutcheon & staple loop (centered at X=0, Y=-hy)
    box_m(bm, -0.030, 0.030, -hy - 0.008, -hy - 0.001, 0.310, 0.390, bevel_m=0.002, mat_idx=2)
    # Brass staple loop protruding forward
    box_m(bm, -0.010, 0.010, -hy - 0.024, -hy - 0.008, 0.342, 0.362, bevel_m=0.0015, mat_idx=2)

    return finalize_part("peti_body", bm, mats, (0.0, 0.0, 0.0))


# =============================================================================
# 2. PETI LID (Origin at rear-top hinge edge: Y = +0.23m, Z = 0.42m)
# =============================================================================
def build_peti_lid(mats):
    bm = bmesh.new()
    W, D = 0.82, 0.46
    hx = W * 0.5 + 0.008  # Slight 8mm overhang

    # Local Y spans from -0.468 (front) to +0.008 (rear hinge edge)
    # Local Z spans from -0.014 (skirt) to +0.072 (cambered top)
    y_front, y_back = -D - 0.008, 0.008

    # Lower lid skirt frame
    box_m(bm, -hx, hx, y_front, y_back, -0.008, 0.032, bevel_m=0.003, mat_idx=0)
    # Raised top plank panel
    box_m(bm, -hx + 0.018, hx - 0.018, y_front + 0.016, y_back - 0.014, 0.032, 0.068, bevel_m=0.004, mat_idx=0)

    # Twin iron straps wrapping over lid + rear hinge barrels at (X=+-0.23, Y=0, Z=0)
    for bx in (-0.23, 0.23):
        # Top strap
        box_m(bm, bx - 0.016, bx + 0.016, y_front - 0.004, y_back + 0.004, 0.030, 0.073, bevel_m=0.001, mat_idx=1)
        # Front lip strap
        box_m(bm, bx - 0.016, bx + 0.016, y_front - 0.005, y_front + 0.001, -0.014, 0.034, bevel_m=0.001, mat_idx=1)
        # Rear hinge barrel right at origin Y=0, Z=0
        cyl_m(bm, bx, 0.0, 0.0, 0.011, 0.044, segs=8, axis="X", mat_idx=1)

    # Front brass hasp strap (hinged from lid front lip, overlaps body staple when closed)
    box_m(bm, -0.018, 0.018, y_front - 0.010, y_front - 0.001, -0.068, 0.022, bevel_m=0.0015, mat_idx=2)
    # Brass hinge knuckle on top of hasp
    cyl_m(bm, 0.0, y_front - 0.006, 0.018, 0.007, 0.040, segs=8, axis="X", mat_idx=2)

    return finalize_part("peti_lid", bm, mats, (0.0, 0.23, 0.42))


# =============================================================================
# 3. ITEM KOPER TUA (~0.56m W x 0.36m D x 0.18m H, origin at bottom-center)
# =============================================================================
def build_koper_tua(mats):
    bm = bmesh.new()
    W, D, H = 0.56, 0.36, 0.18
    hx, hy = W * 0.5, D * 0.5

    # Lower shell & upper clamshell lid (beveled vintage fiber/leather)
    box_m(bm, -hx, hx, -hy, hy, 0.000, 0.112, bevel_m=0.010, segments=2, mat_idx=3)
    box_m(bm, -hx + 0.002, hx - 0.002, -hy + 0.002, hy - 0.002, 0.114, H, bevel_m=0.010, segments=2, mat_idx=3)

    # Center seam piping band
    box_m(bm, -hx - 0.003, hx + 0.003, -hy - 0.003, hy + 0.003, 0.108, 0.118, bevel_m=0.002, mat_idx=0)

    # Twin leather straps wrapping around suitcase (X = +-0.16)
    for sx in (-0.16, 0.16):
        box_m(bm, sx - 0.014, sx + 0.014, -hy - 0.004, hy + 0.004, -0.002, H + 0.003, bevel_m=0.0015, mat_idx=0)

    # 8 Reinforced dark corner caps
    cw, ch = 0.042, 0.036
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            for sz, z0, z1 in ((0.0, 0.0, ch), (1.0, H - ch, H)):
                cx0 = hx - cw if sx > 0 else -hx - 0.003
                cx1 = hx + 0.003 if sx > 0 else -hx + cw
                cy0 = hy - cw if sy > 0 else -hy - 0.003
                cy1 = hy + 0.003 if sy > 0 else -hy + cw
                box_m(bm, cx0, cx1, cy0, cy1, z0 - 0.002, z1 + 0.002, bevel_m=0.003, mat_idx=1)

    # Twin brass latches on front edge (Y = -hy, X = +-0.16, Z = 0.113)
    for lx in (-0.16, 0.16):
        box_m(bm, lx - 0.018, lx + 0.018, -hy - 0.010, -hy - 0.002, 0.088, 0.136, bevel_m=0.002, mat_idx=2)

    # Front carry handle (dark leather arch + brass D-ring mounts)
    for mx in (-0.068, 0.068):
        box_m(bm, mx - 0.010, mx + 0.010, -hy - 0.008, -hy - 0.001, 0.072, 0.098, bevel_m=0.0015, mat_idx=2)
    h_pts = [
        (Vector((-0.068, -hy - 0.008, 0.085)), 0.007),
        (Vector((-0.052, -hy - 0.036, 0.085)), 0.008),
        (Vector(( 0.000, -hy - 0.044, 0.085)), 0.009),
        (Vector(( 0.052, -hy - 0.036, 0.085)), 0.008),
        (Vector(( 0.068, -hy - 0.008, 0.085)), 0.007),
    ]
    add_swept_tube(bm, h_pts, segs=6, mat_idx=0)

    return finalize_part("item_koper_tua", bm, mats, (0.0, 0.0, 0.0))


# =============================================================================
# FINALIZE, VALIDATE, SHARED 1024px PBR BAKE, GLB EXPORT & PREVIEWS
# =============================================================================
def finalize_part(name, bm, mats, origin_world):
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


def validate_parts(parts, max_total_tris=3500):
    print("\n=== PROP PETI & KOPER 1996 VALIDATION ===")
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
        has_uv = len(o.data.uv_layers) > 0
        tot += tr
        print(f"  [PASS] {o.name:16s} | tris={tr:4d} | islands={isl:2d} | non_man={nm} | inv_isl={inv} | uv={has_uv}")
        assert nm == 0 and inv == 0 and has_uv
    print(f"TOTAL TRIS across {len(parts)} MeshParts: {tot} (budget <= {max_total_tris})")
    assert tot <= max_total_tris, f"Total tris {tot} exceeds {max_total_tris}"


def bake_shared_pbr(parts, res=1024, samples=18):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 10

    def _bake(suffix, btype, cs, pfilter=None):
        img_name = f"prop_peti_koper_1996_{suffix}"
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
    m = bpy.data.materials.new("prop_peti_koper_1996_baked")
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


def setup_studio_render(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 800
    scene.render.resolution_y = 600
    scene.view_settings.view_transform = "Standard"
    w = scene.world or bpy.data.worlds.new("StudioWorld")
    scene.world = w
    if bpy.app.version < (5, 0, 0):
        w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs[1].default_value = 1.05
    for name, loc, energy in [("Key", (-1.8, -2.2, 2.4), 115.0), ("Fill", (2.0, -1.5, 1.6), 55.0)]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 1.8
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0.2, 0.0, 0.25)) - Vector(loc)).to_track_quat("-Z", "Y")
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

    mats = [
        make_teak_material(),     # 0: Walnut-teak (#3A261B, #563B2C, #684633)
        make_iron_material(),     # 1: Dark iron (#36383A)
        make_brass_material(),    # 2: Brass (#8C7244)
        make_leather_material(),  # 3: Vintage leather/fiber (#4A2E20)
    ]

    obj_body = build_peti_body(mats)
    obj_lid = build_peti_lid(mats)
    obj_koper = build_koper_tua(mats)
    parts = [obj_body, obj_lid, obj_koper]

    # Shared non-overlapping UV pack across all 3 MeshParts
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_body
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")

    validate_parts(parts, max_total_tris=3500)

    col_p, rough_p, norm_p = bake_shared_pbr(parts, res=1024, samples=18)
    baked_mat = build_baked_material(col_p, rough_p, norm_p)
    for o in parts:
        o.data.materials.clear()
        o.data.materials.append(baked_mat)

    # Export all 3 separate MeshParts at rest pose (koper offset beside chest or at origin?
    # Keep koper at (0,0,0) or neatly beside? Export with export_apply=False so each MeshPart
    # preserves its exact pivot/origin!)
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_body
    glb_path = os.path.join(MESH_DIR, "prop_peti_koper_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    print(f"Exported 3-part Roblox-ready GLB -> {glb_path}")

    # Arrange koper beside chest for preview renders
    obj_koper.location = Vector((0.82, 0.04, 0.0))
    obj_koper.rotation_euler = (0.0, 0.0, math.radians(-16.0))

    cam = setup_studio_render(bpy.context.scene)
    cam.location = Vector((1.55, -2.05, 1.18))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((0.26, 0.0, 0.28)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 45.0

    # Preview 1: Closed hero
    p1 = os.path.join(PREV_DIR, "01_closed_hero.png")
    bpy.context.scene.render.filepath = p1
    bpy.ops.render.render(write_still=True)
    print(f"Rendered preview -> {p1}")

    # Preview 2: Lid tilted open 55 deg around rear-top hinge edge
    obj_lid.rotation_euler = (math.radians(-55.0), 0.0, 0.0)
    p2 = os.path.join(PREV_DIR, "02_lid_open.png")
    bpy.context.scene.render.filepath = p2
    bpy.ops.render.render(write_still=True)
    print(f"Rendered preview -> {p2}")


if __name__ == "__main__":
    main()
