r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #21: Dipan Single Jati 1996.

Measured Proportions (pure meters; 1 Roblox stud = 0.28 m):
  - Overall Width  : 1.040 m (3.71 studs)
  - Overall Length : 2.020 m (7.21 studs)  (-Y = Footboard, +Y = Headboard)
  - Headboard Peak : 0.880 m (3.14 studs)  | Corner posts: 0.720 m + turned ball finials
  - Footboard Peak : 0.560 m (2.00 studs)  | Corner posts: 0.460 m + turned ball finials
  - Under-Bed Clear: 0.250 m (0.89 studs) open under-bed clearance
  - Origin         : Bottom-center (0, 0, 0)
  - Bedding        : Kapok mattress + 1 centered cotton pillow (NO guling bolster)
                     + folded Javanese Batik Kawung blanket

Materials:
  - Unified 1996 Javanese aged walnut-teak wood (#3A261B -> #563B2C -> #684633)
  - Warm cream matte kapok cotton bedsheet & single pillow (#ABA08E -> #CEC5B3)
  - Reference-extracted maroon-brown Javanese batik blanket (src_dipan_batik_swatch.png)
  - Cycles 1024x1024 PBR bake (Color sRGB, Roughness Non-Color, Normal OpenGL +Y)

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_dipan_single_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_dipan_single_1996")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "prop_dipan_single_1996_master.blend")

# Real-world dimensions (meters; -Y = footboard front, +Y = headboard back)
W = 1.040
HW = W * 0.5         # 0.520
L = 2.020
HL = L * 0.5         # 1.010
Z_RAIL_BOT = 0.250
Z_RAIL_TOP = 0.390
Z_MAT_TOP = 0.540
POST_W = 0.072
POST_OFF = 0.038


# =============================================================================
# GEOMETRY HELPERS (Arched Headboard/Footboard, Soft Pillow, Turned Finials)
# =============================================================================
def box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.004, segs=1, mat_idx=0):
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
            bm, geom=edges, offset=bevel_m, segments=segs,
            affect="EDGES", clamp_overlap=True, material=mat_idx,
        )
        for f in ret_b.get("faces", []):
            f.material_index = mat_idx


def add_turned_leg_post(bm, cx, cy, z_top, mat_idx=0):
    """Tapered foot + collar ring + square main post + turned wooden ball finial on top."""
    htw, hbw = POST_W * 0.48, POST_W * 0.30
    tv = [bm.verts.new(Vector((cx + sx * htw, cy + sy * htw, 0.20))) for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
    bv = [bm.verts.new(Vector((cx + sx * hbw, cy + sy * hbw, 0.00))) for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
    faces = [
        (tv[0], tv[1], tv[2], tv[3]), (bv[3], bv[2], bv[1], bv[0]),
        (tv[0], bv[0], bv[1], tv[1]), (tv[1], bv[1], bv[2], tv[2]),
        (tv[2], bv[2], bv[3], tv[3]), (tv[3], bv[3], bv[0], tv[0]),
    ]
    created = [bm.faces.new(fv) for fv in faces]
    for f in created:
        f.material_index = mat_idx
    bmesh.ops.recalc_face_normals(bm, faces=created)
    # Collar ring + square post body up to z_top
    box_m(bm, cx - POST_W * 0.52, cx + POST_W * 0.52, cy - POST_W * 0.52, cy + POST_W * 0.52, 0.202, 0.236, bevel_m=0.004, mat_idx=mat_idx)
    box_m(bm, cx - POST_W * 0.48, cx + POST_W * 0.48, cy - POST_W * 0.48, cy + POST_W * 0.48, 0.238, z_top, bevel_m=0.005, mat_idx=mat_idx)
    # Turned wooden neck + spherical ball finial on top of corner post
    ret_n = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10, radius1=0.028, radius2=0.019, depth=0.028)
    for v in ret_n["verts"]:
        v.co += Vector((cx, cy, z_top + 0.016))
    for f in {f for v in ret_n["verts"] for f in v.link_faces}:
        f.material_index = mat_idx
    ret_b = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.038)
    for v in ret_b["verts"]:
        v.co += Vector((cx, cy, z_top + 0.058))
    for f in {f for v in ret_b["verts"] for f in v.link_faces}:
        f.material_index = mat_idx


def add_arched_board(bm, y_center, x_half, z_bot, z_side, z_peak, thick, segs=12, mat_idx=0):
    """Graceful ogee-arched Javanese headboard/footboard solid slab + crest molding."""
    def arch_z(u):
        return z_side + (z_peak - z_side) * (0.5 + 0.5 * math.cos(u * math.pi)) ** 1.35

    fb, ft, bb, bt = [], [], [], []
    ht = thick * 0.5
    for i in range(segs + 1):
        u = -1.0 + 2.0 * (i / segs)
        x = u * x_half
        zt = arch_z(u)
        fb.append(bm.verts.new(Vector((x, y_center - ht, z_bot))))
        bb.append(bm.verts.new(Vector((x, y_center + ht, z_bot))))
        ft.append(bm.verts.new(Vector((x, y_center - ht, zt))))
        bt.append(bm.verts.new(Vector((x, y_center + ht, zt))))

    created = []
    for i in range(segs):
        created.append(bm.faces.new((fb[i], fb[i + 1], ft[i + 1], ft[i])))
        created.append(bm.faces.new((bb[i + 1], bb[i], bt[i], bt[i + 1])))
        created.append(bm.faces.new((ft[i], ft[i + 1], bt[i + 1], bt[i])))
        created.append(bm.faces.new((bb[i], bb[i + 1], fb[i + 1], fb[i])))
    created.append(bm.faces.new((bb[0], fb[0], ft[0], bt[0])))
    created.append(bm.faces.new((fb[-1], bb[-1], bt[-1], ft[-1])))
    for f in created:
        f.material_index = mat_idx
    bmesh.ops.recalc_face_normals(bm, faces=created)

    # Raised proud arched crest rail molding along the top curve
    ct_f0, ct_f1, ct_b0, ct_b1 = [], [], [], []
    ct_h = 0.048
    ht2 = thick * 0.5 + 0.011
    for i in range(segs + 1):
        u = -1.0 + 2.0 * (i / segs)
        x = u * x_half
        zt = arch_z(u)
        ct_f0.append(bm.verts.new(Vector((x, y_center - ht2, zt - ct_h))))
        ct_b0.append(bm.verts.new(Vector((x, y_center + ht2, zt - ct_h))))
        ct_f1.append(bm.verts.new(Vector((x, y_center - ht2, zt + 0.010))))
        ct_b1.append(bm.verts.new(Vector((x, y_center + ht2, zt + 0.010))))
    c2 = []
    for i in range(segs):
        c2.append(bm.faces.new((ct_f0[i], ct_f0[i + 1], ct_f1[i + 1], ct_f1[i])))
        c2.append(bm.faces.new((ct_b0[i + 1], ct_b0[i], ct_b1[i], ct_b1[i + 1])))
        c2.append(bm.faces.new((ct_f1[i], ct_f1[i + 1], ct_b1[i + 1], ct_b1[i])))
        c2.append(bm.faces.new((ct_b0[i], ct_b0[i + 1], ct_f0[i + 1], ct_f0[i])))
    c2.append(bm.faces.new((ct_b0[0], ct_f0[0], ct_f1[0], ct_b1[0])))
    c2.append(bm.faces.new((ct_f0[-1], ct_b0[-1], ct_b1[-1], ct_f1[-1])))
    for f in c2:
        f.material_index = mat_idx
    bmesh.ops.recalc_face_normals(bm, faces=c2)

    # Center vertical mullion & bottom proud rail (creates 2 authentic recessed Javanese panels)
    box_m(bm, -0.032, 0.032, y_center - ht2 + 0.002, y_center + ht2 - 0.002, z_bot + 0.042, z_peak - ct_h - 0.004, bevel_m=0.004, mat_idx=mat_idx)
    box_m(bm, -x_half, x_half, y_center - ht2 + 0.002, y_center + ht2 - 0.002, z_bot, z_bot + 0.050, bevel_m=0.004, mat_idx=mat_idx)


def add_soft_pillow(bm, center, sx, sy, sz, rot_x_deg=0.0, mat_idx=1):
    """Plump rounded cotton pillow using superellipsoid-shaped uvsphere."""
    ret = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=1.0)
    rm = Euler((math.radians(rot_x_deg), 0.0, 0.0), "XYZ").to_matrix()
    for v in ret["verts"]:
        nx = math.copysign(abs(v.co.x) ** 0.72, v.co.x)
        ny = math.copysign(abs(v.co.y) ** 0.72, v.co.y)
        nz = math.copysign(abs(v.co.z) ** 0.80, v.co.z)
        p = Vector((nx * sx * 0.5, ny * sy * 0.5, nz * sz * 0.5))
        v.co = (rm @ p) + Vector(center)
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = mat_idx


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
# MATERIALS (Unified Teak + Kapok Cotton + Reference-Extracted Batik Blanket)
# =============================================================================
def make_teak_material():
    m = bpy.data.materials.new("dipan_teak_1996")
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
    mp.inputs["Scale"].default_value = (12.0, 12.0, 3.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 12.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.68
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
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
    ao.inputs["Distance"].default_value = 0.12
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


def make_cotton_material():
    """Warm cream matte kapok cotton matching dipan double (#ABA08E -> #CEC5B3)."""
    m = bpy.data.materials.new("dipan_cotton_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#C4B9A5")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.94

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.72

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#ABA08E")
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = kl.hex_to_linear("#CEC5B3")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.14
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.35

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.003

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_batik_material():
    """Reference-extracted maroon-brown Javanese batik blanket (src_dipan_batik_swatch.png)."""
    m = bpy.data.materials.new("dipan_batik_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#6E4638")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.92

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.8, 1.8, 1.8)

    tex = nt.nodes.new("ShaderNodeTexImage")
    sw_p = os.path.join(TEX_DIR, "src_dipan_batik_swatch.png")
    img = bpy.data.images.load(sw_p, check_existing=True)
    img.colorspace_settings.name = "sRGB"
    tex.image = img
    tex.projection = "BOX"
    tex.projection_blend = 0.15

    bc = nt.nodes.new("ShaderNodeBrightContrast")
    bc.inputs["Bright"].default_value = -0.06
    bc.inputs["Contrast"].default_value = 0.06

    rgb2bw = nt.nodes.new("ShaderNodeRGBToBW")
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.003

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bc.inputs["Color"])
    nt.links.new(bc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], rgb2bw.inputs["Color"])
    nt.links.new(rgb2bw.outputs["Val"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# =============================================================================
# BUILD DIPAN SINGLE 1996
# =============================================================================
def build_dipan():
    kl.reset_scene()
    mats = [make_teak_material(), make_cotton_material(), make_batik_material()]
    bm = bmesh.new()

    # 1. FOUR CORNER POSTS WITH TAPERED LEGS & TURNED BALL FINIALS
    for sx in (-1.0, 1.0):
        # Headboard tall corner posts (+Y = +HL - POST_OFF)
        add_turned_leg_post(bm, sx * (HW - POST_OFF), HL - POST_OFF, 0.740, mat_idx=0)
        # Footboard lower corner posts (-Y = -HL + POST_OFF)
        add_turned_leg_post(bm, sx * (HW - POST_OFF), -HL + POST_OFF, 0.460, mat_idx=0)

    # 2. ARCHED RECESSED-PANEL HEADBOARD & FOOTBOARD (Headboard peak = 0.870 + 0.010 = 0.880m)
    add_arched_board(bm, HL - POST_OFF, HW - POST_W, Z_RAIL_BOT, 0.700, 0.870, thick=0.044, segs=12, mat_idx=0)
    add_arched_board(bm, -HL + POST_OFF, HW - POST_W, Z_RAIL_BOT, 0.430, 0.550, thick=0.044, segs=12, mat_idx=0)

    # 3. STURDY SIDE RAILS & SLAT SUPPORT DECK (Z: 0.250 -> 0.390m — clear open under-bed)
    for sx in (-1.0, 1.0):
        x0, x1 = (HW - 0.060, HW - 0.018) if sx > 0 else (-HW + 0.018, -HW + 0.060)
        box_m(bm, x0, x1, -HL + 0.072, HL - 0.072, Z_RAIL_BOT, Z_RAIL_TOP, bevel_m=0.005, mat_idx=0)
    # Recessed wooden mattress support board (seals underside)
    box_m(bm, -HW + 0.062, HW - 0.062, -HL + 0.076, HL - 0.076, Z_RAIL_BOT + 0.045, Z_RAIL_BOT + 0.085, bevel_m=0.002, mat_idx=0)

    # 4. THICK SOFTLY ROUNDED KAPOK MATTRESS (Z: 0.338 -> 0.540m)
    box_m(bm, -HW + 0.066, HW - 0.066, -HL + 0.084, HL - 0.084, Z_RAIL_BOT + 0.088, Z_MAT_TOP, bevel_m=0.036, segs=2, mat_idx=1)

    # 5. ONE PLUMP COTTON PILLOW ONLY (NO guling bolster per critical user rule)
    add_soft_pillow(bm, (0.0, HL - 0.30, Z_MAT_TOP + 0.085), 0.58, 0.38, 0.17, rot_x_deg=18.0, mat_idx=1)

    # 6. FOLDED MAROON-BROWN JAVANESE BATIK BLANKET ACROSS FOOT HALF
    box_m(bm, -HW + 0.058, HW - 0.058, -HL + 0.22, -0.18, Z_MAT_TOP - 0.008, Z_MAT_TOP + 0.028, bevel_m=0.012, segs=2, mat_idx=2)
    for sx in (-1.0, 1.0):
        fx0, fx1 = (HW - 0.072, HW - 0.052) if sx > 0 else (-HW + 0.052, -HW + 0.072)
        box_m(bm, fx0, fx1, -HL + 0.23, -0.19, Z_RAIL_TOP + 0.004, Z_MAT_TOP + 0.008, bevel_m=0.005, mat_idx=2)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new("prop_dipan_single_1996")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("prop_dipan_single_1996", mesh)
    bpy.context.collection.objects.link(obj)
    for m in mats:
        obj.data.materials.append(m)

    kl.select_only(obj)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(42.0))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")

    bm_v = bmesh.new()
    bm_v.from_mesh(obj.data)
    fix_all_island_normals(bm_v)
    bm_v.to_mesh(obj.data)
    nm = sum(1 for e in bm_v.edges if not e.is_manifold)
    tr = sum(len(f.verts) - 2 for f in bm_v.faces)
    isl, inv = kl._count_inverted_islands(bm_v)
    bm_v.free()
    obj.data.update()
    print(f"\n=== PROP DIPAN SINGLE 1996 VALIDATION ===")
    print(f"  [PASS] tris={tr} | islands={isl} | non_man={nm} | inv_isl={inv} | dims_m={[round(d,3) for d in obj.dimensions]} | uv={len(obj.data.uv_layers)>0}")
    assert nm == 0 and inv == 0 and len(obj.data.uv_layers) > 0 and tr <= 2800

    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(PREV_DIR)

    col_p, rough_p, norm_p = bake_pbr(obj, res=1024, samples=20)
    baked_mat = build_baked_material(col_p, rough_p, norm_p)
    obj.data.materials.clear()
    obj.data.materials.append(baked_mat)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    kl.select_only(obj)
    glb_path = os.path.join(MESH_DIR, "prop_dipan_single_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path, export_format="GLB", use_selection=True,
        export_apply=True, export_materials="EXPORT",
    )
    print(f"Exported Roblox-ready GLB -> {glb_path}")
    render_verification()


def bake_pbr(obj, res=1024, samples=20):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 8
    scene.render.bake.use_clear = True
    kl.select_only(obj)

    def _bake(suffix, btype, cs, pfilter=None):
        img_name = f"prop_dipan_single_1996_{suffix}"
        img = bpy.data.images.new(img_name, width=res, height=res, alpha=False)
        img.colorspace_settings.name = cs
        tmp = []
        for mat in obj.data.materials:
            nt = mat.node_tree
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = img
            nt.nodes.active = node
            tmp.append((nt, node))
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
        print(f"Baked {suffix} ({res}px) -> {out_p}")
        return out_p

    return (
        _bake("color", "DIFFUSE", "sRGB", pfilter={"COLOR"}),
        _bake("roughness", "ROUGHNESS", "Non-Color"),
        _bake("normal", "NORMAL", "Non-Color"),
    )


def build_baked_material(col_p, rough_p, norm_p):
    m = bpy.data.materials.new("prop_dipan_single_1996_baked")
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


def render_verification():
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

    for name, loc, energy in [("Key", (-2.6, -3.0, 3.4), 140.0), ("Fill", (3.0, -1.8, 2.0), 65.0), ("Back", (0.0, 3.2, 2.2), 50.0)]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 2.4
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.44)) - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)

    cam_d = bpy.data.cameras.new("VerifyCam")
    cam = bpy.data.objects.new("VerifyCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam

    center = Vector((0.0, 0.0, 0.44))
    for name, loc, lens in [
        ("01_hero_34", (2.1, -2.5, 1.35), 52.0),
    ]:
        cam.location = Vector(loc)
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = (center - Vector(loc)).to_track_quat("-Z", "Y")
        cam.data.lens = lens
        out_p = os.path.join(PREV_DIR, f"{name}.png")
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        print(f"Rendered verification -> {out_p}")


if __name__ == "__main__":
    build_dipan()
