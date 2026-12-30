r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #9:
Kursi Makan Jati (1996) — Javanese Teak & Woven Rattan Dining Chair.

Built to pair with prop_meja_makan_1996 (0.76m dining table) and match:
  - docs/concept/ref_prop_meja_makan_1996.jpg
  - docs/concept/ref_prop_kursi_jati_1996.jpg
  - Sampled wood palette: Dark=#3A261B, Mid=#563B2C, Lite=#684633

Dimensions:
  - 0.46m W x 0.48m D x 0.94m H (seat height 0.46m)
  - Origin at bottom-center (0, 0, 0), front facing -Y

Exports:
  - build/meshes/prop_kursi_makan_1996_high.glb
  - build/textures/prop_kursi_makan_1996_{color,roughness,normal}.png (1024px)
  - build/previews/prop_kursi_makan_1996/01_hero_34.png

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_kursi_makan_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_kursi_makan_1996")


# =============================================================================
# GEOMETRY HELPERS (Shared conventions from prop_meja_tamu_makan_1996.py)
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
        ret_b = bmesh.ops.bevel(
            bm, geom=edges, offset=bevel_m, segments=1, affect="EDGES", clamp_overlap=True
        )
        for bf in ret_b.get("faces", []):
            bf.material_index = mat_idx


def add_flared_leg(bm, cx, cy, z0, z1, top_w, ankle_w, foot_w, mat_idx=0):
    """Tapered square Javanese leg with flared/beveled foot block."""
    z_foot_bot = z0 + 0.010
    z_foot_mid = z0 + 0.036
    z_ankle = z0 + 0.058
    levels = [
        (z0, foot_w * 0.42),
        (z_foot_bot, foot_w * 0.50),
        (z_foot_mid, foot_w * 0.50),
        (z_ankle, ankle_w * 0.50),
        (z1, top_w * 0.50),
    ]
    rings = []
    for zv, hw in levels:
        rings.append([
            bm.verts.new(Vector((cx + sx * hw, cy + sy * hw, zv)))
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ])
    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(4):
            inext = (i + 1) % 4
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = mat_idx
            created.append(f)
    f_bot = bm.faces.new(list(reversed(rings[0])))
    f_top = bm.faces.new(rings[-1])
    f_bot.material_index = mat_idx
    f_top.material_index = mat_idx
    created.extend([f_bot, f_top])
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_rear_leg_stile(bm, cx, mat_idx=0):
    """Continuous closed-solid rear leg with flared foot rising seamlessly into raked backrest stile."""
    # (z, cy, half_wx, half_wy)
    levels = [
        (0.000, 0.212, 0.018, 0.018),
        (0.010, 0.212, 0.021, 0.021),
        (0.036, 0.212, 0.021, 0.021),
        (0.058, 0.208, 0.016, 0.016),
        (0.380, 0.194, 0.021, 0.021),
        (0.460, 0.192, 0.021, 0.021),
        (0.680, 0.214, 0.019, 0.020),
        (0.925, 0.238, 0.018, 0.019),
        (0.940, 0.240, 0.015, 0.016),
    ]
    rings = []
    for zv, cy, hwx, hwy in levels:
        rings.append([
            bm.verts.new(Vector((cx + sx * hwx, cy + sy * hwy, zv)))
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ])
    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(4):
            inext = (i + 1) % 4
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = mat_idx
            created.append(f)
    f_bot = bm.faces.new(list(reversed(rings[0])))
    f_top = bm.faces.new(rings[-1])
    f_bot.material_index = mat_idx
    f_top.material_index = mat_idx
    created.extend([f_bot, f_top])
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_raked_box(bm, x0, x1, y_bot, y_top, z_bot, z_top, half_thick_y, mat_idx=0):
    """Closed-solid beveled-feel raked slat/rail following backrest rake."""
    y_mid = (y_bot + y_top) * 0.5
    z_mid = (z_bot + z_top) * 0.5
    # Build 2-level lofted quad prism
    pts_z = [(z_bot, y_bot), (z_mid, y_mid), (z_top, y_top)]
    rings = []
    for zv, yv in pts_z:
        rings.append([
            bm.verts.new(Vector((x0, yv - half_thick_y, zv))),
            bm.verts.new(Vector((x1, yv - half_thick_y, zv))),
            bm.verts.new(Vector((x1, yv + half_thick_y, zv))),
            bm.verts.new(Vector((x0, yv + half_thick_y, zv))),
        ])
    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(4):
            inext = (i + 1) % 4
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = mat_idx
            created.append(f)
    f_bot = bm.faces.new(list(reversed(rings[0])))
    f_top = bm.faces.new(rings[-1])
    f_bot.material_index = mat_idx
    f_top.material_index = mat_idx
    created.extend([f_bot, f_top])
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_arched_crest_rail(bm, x_span=0.195, segs=10, mat_idx=0):
    """Arched Javanese top crest rail spanning between left & right rear stiles."""
    rings = []
    for i in range(segs + 1):
        u = -1.0 + 2.0 * (i / segs)
        x = u * x_span
        arch = math.cos(u * math.pi * 0.5) ** 1.35
        z_bot = 0.870 + 0.012 * arch
        z_top = 0.918 + 0.022 * arch  # peaks at 0.940m at center
        y_ctr = 0.233 + 0.004 * arch
        hy = 0.016
        rings.append([
            bm.verts.new(Vector((x, y_ctr - hy, z_bot))),
            bm.verts.new(Vector((x, y_ctr + hy, z_bot))),
            bm.verts.new(Vector((x, y_ctr + hy, z_top))),
            bm.verts.new(Vector((x, y_ctr - hy, z_top))),
        ])
    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for j in range(4):
            jn = (j + 1) % 4
            f = bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
            f.material_index = mat_idx
            created.append(f)
    f0 = bm.faces.new(rings[0])
    f1 = bm.faces.new(list(reversed(rings[-1])))
    f0.material_index = mat_idx
    f1.material_index = mat_idx
    created.extend([f0, f1])
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_carved_corner_bracket(bm, corner_x, corner_y, z_top, dir_x, dir_y, thick=0.014, span=0.052, drop=0.048, mat_idx=0):
    """Stepped Javanese under-apron corner bracket (closed solid)."""
    steps = [
        (0.0, span,        0.0,        drop * 0.34),
        (0.0, span * 0.68, drop * 0.30, drop * 0.68),
        (0.0, span * 0.34, drop * 0.64, drop),
    ]
    for s0, s1, d0, d1 in steps:
        if dir_x != 0:
            x0 = corner_x + (s0 * dir_x if dir_x > 0 else -s1)
            x1 = corner_x + (s1 * dir_x if dir_x > 0 else -s0)
            y0, y1 = corner_y - thick * 0.5, corner_y + thick * 0.5
        else:
            y0 = corner_y + (s0 * dir_y if dir_y > 0 else -s1)
            y1 = corner_y + (s1 * dir_y if dir_y > 0 else -s0)
            x0, x1 = corner_x - thick * 0.5, corner_x + thick * 0.5
        box_m(bm, x0, x1, y0, y1, z_top - d1, z_top - d0, bevel_m=0.0015, mat_idx=mat_idx)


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
# MATERIALS (Exact Meja Makan Teak Palette + Woven Rattan Cane Seat)
# =============================================================================
def make_teak_material():
    """Exact palette from prop_meja_tamu_makan_1996.py: Dark=#3A261B, Mid=#563B2C, Lite=#684633."""
    m = bpy.data.materials.new("kursi_makan_teak_1996")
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
    mp.inputs["Scale"].default_value = (6.5, 6.5, 1.4)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 2.4
    wave.inputs["Distortion"].default_value = 4.8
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
    rm.inputs["To Min"].default_value = 0.60
    rm.inputs["To Max"].default_value = 0.78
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


def make_rattan_material():
    """Woven rattan cane webbing ('anyaman rotan') reusing src_rattan_cane_tile.png if available."""
    m = bpy.data.materials.new("kursi_makan_rattan_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#C4AA88")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.82

    tile_path = os.path.join(TEX_DIR, "src_rattan_cane_tile.png")
    if os.path.exists(tile_path):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (2.35, 2.35, 2.35)

        tex = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(tile_path, check_existing=True)
        img.colorspace_settings.name = "sRGB"
        tex.image = img
        tex.projection = "BOX"
        tex.projection_blend = 0.10

        bc = nt.nodes.new("ShaderNodeBrightContrast")
        bc.inputs["Bright"].default_value = -0.10
        bc.inputs["Contrast"].default_value = 0.08

        rgb2bw = nt.nodes.new("ShaderNodeRGBToBW")
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.55
        bump.inputs["Distance"].default_value = 0.005

        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bc.inputs["Color"])
        nt.links.new(bc.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(tex.outputs["Color"], rgb2bw.inputs["Color"])
        nt.links.new(rgb2bw.outputs["Val"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#B89C78")

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# =============================================================================
# BUILD KURSI MAKAN JATI (0.46m W x 0.48m D x 0.94m H; seat 0.46m)
# =============================================================================
def build_kursi_makan_mesh(name, mats):
    bm = bmesh.new()

    # 1. Front Tapered Flared Legs (z = 0.0 to 0.440)
    leg_x = 0.195
    front_y = -0.205
    for sx in (-1.0, 1.0):
        add_flared_leg(bm, sx * leg_x, front_y, 0.0, 0.442, 0.042, 0.032, 0.042, mat_idx=0)

    # 2. Rear Legs continuing seamlessly into raked Backrest Stiles (z = 0.0 to 0.940)
    for sx in (-1.0, 1.0):
        add_rear_leg_stile(bm, sx * leg_x, mat_idx=0)

    # 3. 4-Rail Seat Apron (z = 0.388 to 0.442)
    z_apr0, z_apr1 = 0.388, 0.442
    # Front & Rear aprons
    box_m(bm, -0.185, 0.185, -0.214, -0.192, z_apr0, z_apr1, bevel_m=0.002, mat_idx=0)
    box_m(bm, -0.185, 0.185,  0.184,  0.206, z_apr0, z_apr1, bevel_m=0.002, mat_idx=0)
    # Left & Right side aprons
    for sx in (-1.0, 1.0):
        cx = sx * leg_x
        box_m(bm, cx - 0.011, cx + 0.011, -0.195, 0.195, z_apr0, z_apr1, bevel_m=0.002, mat_idx=0)

    # 4. Carved Javanese Corner Brackets under front & side aprons
    for sx in (-1.0, 1.0):
        add_carved_corner_bracket(bm, sx * 0.174, -0.203, z_apr0, -sx, 0, mat_idx=0)
        add_carved_corner_bracket(bm, sx * leg_x, -0.184, z_apr0, 0, 1, mat_idx=0)
        add_carved_corner_bracket(bm, sx * leg_x,  0.174, z_apr0, 0, -1, mat_idx=0)

    # 5. Lower H-Stretcher Bracing (z = 0.145 to 0.171)
    for sx in (-1.0, 1.0):
        cx = sx * leg_x
        box_m(bm, cx - 0.012, cx + 0.012, -0.205, 0.198, 0.145, 0.171, bevel_m=0.002, mat_idx=0)
    box_m(bm, -(leg_x - 0.010), leg_x - 0.010, -0.014, 0.014, 0.147, 0.169, bevel_m=0.002, mat_idx=0)

    # 6. Seat Frame (0.46m W x 0.48m D total footprint, top at z = 0.460m)
    z_sf0, z_sf1 = 0.438, 0.460
    # Front, rear, left, right frame rails
    box_m(bm, -0.230,  0.230, -0.240, -0.182, z_sf0, z_sf1, bevel_m=0.003, mat_idx=0)
    box_m(bm, -0.230,  0.230,  0.168,  0.218, z_sf0, z_sf1, bevel_m=0.003, mat_idx=0)
    box_m(bm, -0.230, -0.176, -0.186,  0.172, z_sf0, z_sf1, bevel_m=0.003, mat_idx=0)
    box_m(bm,  0.176,  0.230, -0.186,  0.172, z_sf0, z_sf1, bevel_m=0.003, mat_idx=0)

    # Woven Rattan Cane Seat Pad (recessed cleanly inside seat frame)
    box_m(bm, -0.180, 0.180, -0.186, 0.172, 0.440, 0.456, bevel_m=0.002, mat_idx=1)

    # 7. Javanese Backrest (Arched Crest Rail + Lower Rail + 5 Vertical Slats)
    add_arched_crest_rail(bm, x_span=0.195, segs=10, mat_idx=0)
    # Lower backrest rail (z = 0.540..0.578)
    add_raked_box(bm, -0.190, 0.190, 0.200, 0.204, 0.540, 0.578, half_thick_y=0.014, mat_idx=0)

    # 5 Vertical Javanese Backrest Slats following exact rake (from z=0.572 to z=0.888)
    for x_off in (-0.116, -0.058, 0.0, 0.058, 0.116):
        w_half = 0.018 if abs(x_off) < 0.01 else 0.013
        add_raked_box(
            bm,
            x_off - w_half, x_off + w_half,
            0.203, 0.233,
            0.572, 0.888,
            half_thick_y=0.008,
            mat_idx=0,
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fix_all_island_normals(bm)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for m in mats:
        obj.data.materials.append(m)

    kl.select_only(obj)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40.0))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def validate_obj(obj, max_tris=3500):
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
    print(f"  [PASS] {obj.name:24s} | tris={tr:4d} | non_man={nm} | inv_isl={inv} | uv={has_uv}")
    assert nm == 0 and inv == 0 and has_uv and tr <= max_tris
    return tr


def bake_single_pbr(obj, prefix, res=1024, samples=18):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 10
    scene.render.bake.use_clear = True
    kl.select_only(obj)

    def _b(suf, bt, cs, pf=None):
        img = bpy.data.images.new(f"{prefix}_{suf}", width=res, height=res, alpha=False)
        img.colorspace_settings.name = cs
        tmp = []
        for mat in obj.data.materials:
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

    cp = _b("color", "DIFFUSE", "sRGB", {"COLOR"})
    rp = _b("roughness", "ROUGHNESS", "Non-Color")
    np_ = _b("normal", "NORMAL", "Non-Color")

    m = bpy.data.materials.new(f"{prefix}_baked")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    nt = m.node_tree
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
    obj.data.materials.clear()
    obj.data.materials.append(m)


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
    for name, loc, energy in [("Key", (-2.0, -2.2, 2.6), 120.0), ("Fill", (2.2, -1.4, 1.6), 55.0)]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 2.0
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.45)) - Vector(loc)).to_track_quat("-Z", "Y")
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
    mats = [make_teak_material(), make_rattan_material()]
    chair = build_kursi_makan_mesh("prop_kursi_makan_1996", mats)

    print("\n=== PROP KURSI MAKAN JATI 1996 VALIDATION ===")
    validate_obj(chair, max_tris=3500)

    bake_single_pbr(chair, "prop_kursi_makan_1996", res=1024, samples=18)

    kl.select_only(chair)
    glb_path = os.path.join(MESH_DIR, "prop_kursi_makan_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"Exported GLB -> {glb_path}")

    cam = setup_studio_render(bpy.context.scene)
    cam.location = Vector((1.28, -1.62, 1.06))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((0.0, 0.0, 0.46)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 45.0
    prev_path = os.path.join(PREV_DIR, "01_hero_34.png")
    bpy.context.scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered preview -> {prev_path}")


if __name__ == "__main__":
    main()
