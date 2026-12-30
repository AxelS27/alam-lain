r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #19:
Cermin Dinding Jati & Lukisan Pemandangan (1996).

Exports 2 separate wall-mounted MeshParts in build/meshes/prop_cermin_lukisan_1996_high.glb (export_apply=False):
  1. wall_cermin_jati — ~0.54m W x 0.04m D x 0.84m H (origin at back-center so back face sits at Y=0, front -Y):
       Classic 1996 Javanese carved walnut-teak wall mirror (#3A261B, #563B2C, #684633) with
       stepped arched crest top, inner chamfered molding, and aged reflective silvered glass
       (#A7B2B0, Metallic=0.85, Roughness=0.14 kept as a separate material slot).
  2. wall_lukisan_sawah — ~0.84m W x 0.035m D x 0.56m H (origin at back-center so back face sits at Y=0, front -Y):
       Classic 1996 Indonesian rustic rice-paddy & volcano landscape painting (Mooi Indie
       muted sage hills, golden-green terraced paddies, misty sky) inside a stepped
       walnut-teak frame with inner gold/cream fillet.

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_cermin_lukisan_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_cermin_lukisan_1996")


# =============================================================================
# GEOMETRY HELPERS (Closed Solids, Extruded Profiles, Normal Fix)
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


def extrude_xz_profile_y(bm, xz_pts, y0, y1, mat_idx=0):
    """Create a closed watertight prism extruded along Y from a 2D (x, z) polygon."""
    if len(xz_pts) < 3 or (y1 - y0) <= 1e-5:
        return
    front_verts = [bm.verts.new(Vector((x, y0, z))) for x, z in xz_pts]
    back_verts = [bm.verts.new(Vector((x, y1, z))) for x, z in xz_pts]
    created = []
    f_front = bm.faces.new(front_verts)
    f_back = bm.faces.new(list(reversed(back_verts)))
    f_front.material_index = mat_idx
    f_back.material_index = mat_idx
    created.extend([f_front, f_back])
    n = len(xz_pts)
    for i in range(n):
        j = (i + 1) % n
        fs = bm.faces.new((front_verts[i], back_verts[i], back_verts[j], front_verts[j]))
        fs.material_index = mat_idx
        created.append(fs)
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_chamfered_frame_y(bm, outer_x0, outer_x1, outer_z0, outer_z1,
                          inner_x0, inner_x1, inner_z0, inner_z1,
                          y_back, y_front, chamfer_w=0.008, chamfer_d=0.008, mat_idx=0):
    """Build 4 closed watertight frame rails with an inner 45-deg chamfered lip."""
    # Bottom rail (full width)
    p_bot = [
        (outer_x0, outer_z0),
        (outer_x1, outer_z0),
        (outer_x1, inner_z0),
        (inner_x0, inner_z0),
        (outer_x0, inner_z0),
    ]
    # Simpler & cleaner: 4 separate closed mitered/stepped rails with chamfered inner edge!
    # Left stile
    box_m(bm, outer_x0, inner_x0, y_front + chamfer_d, y_back, outer_z0, outer_z1, bevel_m=0.001, mat_idx=mat_idx)
    box_m(bm, outer_x0, inner_x0 - chamfer_w, y_front, y_front + chamfer_d + 0.002, outer_z0, outer_z1, bevel_m=0.0015, mat_idx=mat_idx)
    # Right stile
    box_m(bm, inner_x1, outer_x1, y_front + chamfer_d, y_back, outer_z0, outer_z1, bevel_m=0.001, mat_idx=mat_idx)
    box_m(bm, inner_x1 + chamfer_w, outer_x1, y_front, y_front + chamfer_d + 0.002, outer_z0, outer_z1, bevel_m=0.0015, mat_idx=mat_idx)
    # Bottom rail
    box_m(bm, inner_x0, inner_x1, y_front + chamfer_d, y_back, outer_z0, inner_z0, bevel_m=0.001, mat_idx=mat_idx)
    box_m(bm, inner_x0 - chamfer_w, inner_x1 + chamfer_w, y_front, y_front + chamfer_d + 0.002, outer_z0, inner_z0 - chamfer_w, bevel_m=0.0015, mat_idx=mat_idx)
    # Top rail
    box_m(bm, inner_x0, inner_x1, y_front + chamfer_d, y_back, inner_z1, outer_z1, bevel_m=0.001, mat_idx=mat_idx)
    box_m(bm, inner_x0 - chamfer_w, inner_x1 + chamfer_w, y_front, y_front + chamfer_d + 0.002, inner_z1 + chamfer_w, outer_z1, bevel_m=0.0015, mat_idx=mat_idx)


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
# MATERIALS (Walnut-Teak, Gold/Cream Fillet, Mooi Indie Painting, Silvered Glass)
# =============================================================================
def make_teak_material():
    """Locked walnut-teak wood shader (#3A261B, #563B2C, #684633)."""
    m = bpy.data.materials.new("cl_teak_1996")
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
    mp.inputs["Scale"].default_value = (6.0, 4.0, 2.5)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 7.5
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 3.2
    wave.inputs["Distortion"].default_value = 4.2
    wave.inputs["Detail"].default_value = 3.5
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
    mix_ao.inputs["Factor"].default_value = 0.35

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.54
    rm.inputs["To Max"].default_value = 0.74
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.0015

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


def make_lukisan_sawah_material():
    """Procedural Mooi Indie 1996 Indonesian rice-paddy & volcano landscape painting shader.
    Uses Object coordinates on wall_lukisan_sawah (canvas X: -0.34..0.34, Z: -0.20..0.20)."""
    m = bpy.data.materials.new("cl_lukisan_sawah_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#7A8455")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0

    def _link_math(op, a, b=None):
        nd = nt.nodes.new("ShaderNodeMath")
        nd.operation = op
        if isinstance(a, (int, float)):
            nd.inputs[0].default_value = a
        else:
            nt.links.new(a, nd.inputs[0])
        if b is not None:
            if isinstance(b, (int, float)):
                nd.inputs[1].default_value = b
            else:
                nt.links.new(b, nd.inputs[1])
        return nd.outputs["Value"]

    def _mix_col(fac, col_a, col_b):
        nd = nt.nodes.new("ShaderNodeMix")
        nd.data_type = "RGBA"
        if isinstance(fac, (int, float)):
            nd.inputs["Factor"].default_value = fac
        else:
            nt.links.new(fac, nd.inputs["Factor"])
        if isinstance(col_a, tuple):
            nd.inputs["A"].default_value = col_a
        else:
            nt.links.new(col_a, nd.inputs["A"])
        if isinstance(col_b, tuple):
            nd.inputs["B"].default_value = col_b
        else:
            nt.links.new(col_b, nd.inputs["B"])
        return nd.outputs["Result"]

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Normalize canvas coordinates: u in [0,1] from X in [-0.34, 0.34], v in [0,1] from Z in [-0.20, 0.20]
    u = _link_math("ADD", _link_math("DIVIDE", sep.outputs["X"], 0.68), 0.5)
    v = _link_math("ADD", _link_math("DIVIDE", sep.outputs["Z"], 0.40), 0.5)

    # Painterly brush noise & cloud noise
    noise_cloud = nt.nodes.new("ShaderNodeTexNoise")
    noise_cloud.inputs["Scale"].default_value = 6.5
    noise_cloud.inputs["Detail"].default_value = 5.0
    noise_cloud.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], noise_cloud.inputs["Vector"])

    noise_brush = nt.nodes.new("ShaderNodeTexNoise")
    noise_brush.inputs["Scale"].default_value = 28.0
    noise_brush.inputs["Detail"].default_value = 6.0
    noise_brush.inputs["Roughness"].default_value = 0.7
    nt.links.new(tc.outputs["Object"], noise_brush.inputs["Vector"])

    # 1. Misty Sky gradient (pale warm mist at horizon -> muted sage-blue at top)
    sky_fac = _link_math("ADD", v, _link_math("MULTIPLY", noise_cloud.outputs["Fac"], 0.16))
    sky_ramp = nt.nodes.new("ShaderNodeValToRGB")
    sky_ramp.color_ramp.elements[0].position = 0.42
    sky_ramp.color_ramp.elements[0].color = kl.hex_to_linear("#DCD5C2")  # warm horizon mist
    el_s1 = sky_ramp.color_ramp.elements.new(0.68)
    el_s1.color = kl.hex_to_linear("#9EB0B0")  # muted dusty sky
    sky_ramp.color_ramp.elements[2].position = 0.95
    sky_ramp.color_ramp.elements[2].color = kl.hex_to_linear("#788C91")  # upper slate-blue sky
    nt.links.new(sky_fac, sky_ramp.inputs["Fac"])

    # 2. Volcano silhouette (centered at u=0.58, peak ~0.78, organic painterly slope)
    du_volc = _link_math("ABSOLUTE", _link_math("SUBTRACT", u, 0.58))
    volc_ridge = _link_math("SUBTRACT", 0.77, _link_math("MULTIPLY", du_volc, 0.92))
    volc_ridge_n = _link_math("ADD", volc_ridge, _link_math("MULTIPLY", _link_math("SUBTRACT", noise_cloud.outputs["Fac"], 0.5), 0.09))
    volc_mask = _link_math("LESS_THAN", v, volc_ridge_n)
    # Atmospheric haze on volcano base
    volc_haze = _link_math("SUBTRACT", 1.0, _link_math("MULTIPLY", _link_math("SUBTRACT", v, 0.40), 2.2))
    volc_col = _mix_col(
        _link_math("MAXIMUM", 0.0, _link_math("MINIMUM", 0.78, volc_haze)),
        kl.hex_to_linear("#526265"),
        kl.hex_to_linear("#AEB8B3"),
    )
    col_sky_volc = _mix_col(volc_mask, sky_ramp.outputs["Color"], volc_col)

    # 3. Muted Sage Foothills (v < 0.52 + wavy ridge)
    hill_wave = _link_math("MULTIPLY", _link_math("SINE", _link_math("MULTIPLY", u, 7.5)), 0.045)
    hill_ridge = _link_math("ADD", 0.48, _link_math("ADD", hill_wave, _link_math("MULTIPLY", _link_math("SUBTRACT", noise_cloud.outputs["Fac"], 0.5), 0.11)))
    hill_mask = _link_math("LESS_THAN", v, hill_ridge)
    hill_col = _mix_col(
        noise_brush.outputs["Fac"],
        kl.hex_to_linear("#4B5B45"),
        kl.hex_to_linear("#687A5C"),
    )
    col_bg = _mix_col(hill_mask, col_sky_volc, hill_col)

    # 4. Golden-Green Terraced Rice Paddies (v < 0.41 + gentle curve)
    paddy_top = _link_math("ADD", 0.40, _link_math("MULTIPLY", _link_math("SINE", _link_math("MULTIPLY", u, 4.2)), 0.025))
    paddy_mask = _link_math("LESS_THAN", v, paddy_top)

    # Terrace bands (perspective-compressed near horizon, wider in foreground)
    v_warp = _link_math("ADD", v, _link_math("MULTIPLY", _link_math("SINE", _link_math("MULTIPLY", u, 9.0)), 0.015))
    v_warp2 = _link_math("ADD", v_warp, _link_math("MULTIPLY", _link_math("SUBTRACT", noise_cloud.outputs["Fac"], 0.5), 0.055))
    terrace_phase = _link_math("FRACT", _link_math("MULTIPLY", _link_math("POWER", _link_math("MAXIMUM", 0.01, v_warp2), 0.72), 11.0))

    # Bund / pematang dark earthen ridge when terrace_phase < 0.12
    bund_mask = _link_math("LESS_THAN", terrace_phase, 0.12)
    paddy_ramp = nt.nodes.new("ShaderNodeValToRGB")
    paddy_ramp.color_ramp.elements[0].position = 0.15
    paddy_ramp.color_ramp.elements[0].color = kl.hex_to_linear("#566632")  # deep paddy green
    el_p1 = paddy_ramp.color_ramp.elements.new(0.48)
    el_p1.color = kl.hex_to_linear("#8C8B40")  # golden-green ripening rice
    el_p2 = paddy_ramp.color_ramp.elements.new(0.75)
    el_p2.color = kl.hex_to_linear("#A69349")  # warm harvest gold
    paddy_ramp.color_ramp.elements[3].position = 0.94
    paddy_ramp.color_ramp.elements[3].color = kl.hex_to_linear("#9EA584")  # water sky-reflection glint
    nt.links.new(terrace_phase, paddy_ramp.inputs["Fac"])

    paddy_textured = _mix_col(
        _link_math("MULTIPLY", noise_brush.outputs["Fac"], 0.45),
        paddy_ramp.outputs["Color"],
        kl.hex_to_linear("#6F7A3B"),
    )
    paddy_with_bunds = _mix_col(bund_mask, paddy_textured, kl.hex_to_linear("#463927"))
    col_scene = _mix_col(paddy_mask, col_bg, paddy_with_bunds)

    # 5. Rustic left-bank tree/foliage cluster silhouette + thin trunk (organic, non-circular)
    trunk_mask = _link_math(
        "MULTIPLY",
        _link_math("LESS_THAN", _link_math("ABSOLUTE", _link_math("SUBTRACT", u, 0.155)), 0.008),
        _link_math("MULTIPLY", _link_math("GREATER_THAN", v, 0.28), _link_math("LESS_THAN", v, 0.49)),
    )
    col_with_trunk = _mix_col(trunk_mask, col_scene, kl.hex_to_linear("#3E2E20"))

    tree_dx = _link_math("DIVIDE", _link_math("SUBTRACT", u, 0.155), 0.13)
    tree_dz = _link_math("DIVIDE", _link_math("SUBTRACT", v, 0.51), 0.12)
    tree_dist = _link_math("ADD", _link_math("MULTIPLY", tree_dx, tree_dx), _link_math("MULTIPLY", tree_dz, tree_dz))
    tree_n = _link_math("ADD", tree_dist, _link_math("MULTIPLY", _link_math("SUBTRACT", noise_cloud.outputs["Fac"], 0.5), 1.05))
    tree_mask = _link_math("LESS_THAN", tree_n, 0.48)
    tree_col = _mix_col(noise_brush.outputs["Fac"], kl.hex_to_linear("#2F3D23"), kl.hex_to_linear("#465834"))
    col_final = _mix_col(tree_mask, col_with_trunk, tree_col)

    # Canvas weave + oil brushstroke roughness & bump
    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.50
    rm.inputs["To Max"].default_value = 0.68
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.07
    bump.inputs["Distance"].default_value = 0.0012

    nt.links.new(col_final, bsdf.inputs["Base Color"])
    nt.links.new(noise_brush.outputs["Fac"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise_brush.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_mirror_glass_material():
    """Aged reflective silvered glass (#A7B2B0, Metallic=0.85, Roughness=0.14).
    Kept as a separate material slot so it stays metallic and reflective after baking."""
    m = bpy.data.materials.new("cermin_glass_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#A7B2B0")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#A7B2B0")
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.14
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_shared_materials():
    """Material list:
      0: Walnut-teak wood (#3A261B / #563B2C / #684633)
      1: Inner gold/cream fillet (#C7AD72)
      2: Dark recessed back / shadow trim (#2A1B12)
      3: Mooi Indie rice-paddy & volcano landscape painting
      4: Aged reflective silvered mirror glass (#A7B2B0, Metallic=0.85, Roughness=0.14) — kept separate!
    """
    m_teak = make_teak_material()
    m_fillet = kl.make_matte_material("cl_gold_cream_fillet", "#C7AD72", roughness=0.42, metallic=0.0)
    m_fillet.diffuse_color = kl.hex_to_linear("#C7AD72")
    m_back = kl.make_matte_material("cl_teak_dark_back", "#2A1B12", roughness=0.82, metallic=0.0)
    m_back.diffuse_color = kl.hex_to_linear("#2A1B12")
    m_painting = make_lukisan_sawah_material()
    m_glass = make_mirror_glass_material()
    return [m_teak, m_fillet, m_back, m_painting, m_glass]


# =============================================================================
# 1. BUILD wall_cermin_jati (~0.54m W x 0.04m D x 0.84m H, origin back-center Y=0)
# =============================================================================
def build_cermin_jati():
    bm = bmesh.new()

    # Bounds: W=0.54 (X: -0.270..0.270), D=0.04 (Y: -0.040..0.000), H=0.84 (Z: -0.420..0.420)
    # Front faces -Y; back face sits flush at Y=0.0.

    # Solid backing panel behind mirror (Y: -0.009..0.000)
    box_m(bm, -0.245, 0.245, -0.009, 0.000, -0.405, 0.315, bevel_m=0.0, mat_idx=2)

    # Outer main walnut-teak frame with inner chamfered molding (mirror opening X: -0.188..0.188, Z: -0.340..0.265)
    add_chamfered_frame_y(
        bm,
        outer_x0=-0.256, outer_x1=0.256, outer_z0=-0.402, outer_z1=0.318,
        inner_x0=-0.188, inner_x1=0.188, inner_z0=-0.340, inner_z1=0.265,
        y_back=0.000, y_front=-0.032,
        chamfer_w=0.010, chamfer_d=0.009,
        mat_idx=0,
    )

    # Bottom stepped apron molding (full 0.54m width: X: -0.270..0.270, Z: -0.420..-0.388)
    box_m(bm, -0.270, 0.270, -0.038, 0.000, -0.420, -0.398, bevel_m=0.002, mat_idx=0)
    box_m(bm, -0.262, 0.262, -0.035, 0.000, -0.398, -0.382, bevel_m=0.0015, mat_idx=0)

    # Upper cornice ledge below the arched crest (full 0.54m width: X: -0.270..0.270, Z: 0.305..0.340)
    box_m(bm, -0.270, 0.270, -0.040, 0.000, 0.312, 0.336, bevel_m=0.002, mat_idx=0)
    box_m(bm, -0.258, 0.258, -0.036, 0.000, 0.296, 0.312, bevel_m=0.0015, mat_idx=0)

    # Stepped Javanese arched crest top (Z: 0.336..0.420)
    # Tier 1: stepped shoulder plinth
    box_m(bm, -0.215, 0.215, -0.036, 0.000, 0.336, 0.356, bevel_m=0.002, mat_idx=0)
    # Tier 2: carved arched crown (extruded smooth Javanese arch profile, peaking at Z=0.420)
    arch_pts = []
    segs = 12
    for i in range(segs + 1):
        t = i / segs
        ang = math.pi * (1.0 - t)  # pi .. 0 (left to right)
        x = 0.175 * math.cos(ang)
        z = 0.354 + 0.066 * math.sin(ang)
        arch_pts.append((x, z))
    extrude_xz_profile_y(bm, arch_pts, y0=-0.037, y1=0.000, mat_idx=0)

    # Inner raised arch relief & central carved medallion boss on the crest
    inner_arch_pts = []
    for i in range(segs + 1):
        t = i / segs
        ang = math.pi * (1.0 - t)
        x = 0.130 * math.cos(ang)
        z = 0.356 + 0.046 * math.sin(ang)
        inner_arch_pts.append((x, z))
    extrude_xz_profile_y(bm, inner_arch_pts, y0=-0.039, y1=-0.033, mat_idx=0)
    box_m(bm, -0.022, 0.022, -0.042, -0.037, 0.358, 0.382, bevel_m=0.003, mat_idx=0)

    # Aged reflective silvered mirror glass (mat_idx=4, kept as separate reflective material slot)
    box_m(bm, -0.192, 0.192, -0.016, -0.008, -0.344, 0.269, bevel_m=0.0, mat_idx=4)

    return bm


# =============================================================================
# 2. BUILD wall_lukisan_sawah (~0.84m W x 0.035m D x 0.56m H, origin back-center Y=0)
# =============================================================================
def build_lukisan_sawah():
    bm = bmesh.new()

    # Bounds: W=0.84 (X: -0.420..0.420), D=0.035 (Y: -0.035..0.000), H=0.56 (Z: -0.280..0.280)
    # Front faces -Y; back face sits flush at Y=0.0.

    # Solid backing panel (Y: -0.009..0.000)
    box_m(bm, -0.408, 0.408, -0.009, 0.000, -0.268, 0.268, bevel_m=0.0, mat_idx=2)

    # Outer stepped walnut-teak frame (outer: +-0.420 x +-0.280, inner: +-0.356 x +-0.216)
    # Outer raised lip (Y: -0.035..0.000)
    box_m(bm, -0.420, -0.388, -0.035, 0.000, -0.280, 0.280, bevel_m=0.002, mat_idx=0)   # Left outer
    box_m(bm,  0.388,  0.420, -0.035, 0.000, -0.280, 0.280, bevel_m=0.002, mat_idx=0)   # Right outer
    box_m(bm, -0.390,  0.390, -0.035, 0.000,  0.248, 0.280, bevel_m=0.002, mat_idx=0)   # Top outer
    box_m(bm, -0.390,  0.390, -0.035, 0.000, -0.280, -0.248, bevel_m=0.002, mat_idx=0)  # Bottom outer

    # Mid stepped walnut-teak inner tier (Y: -0.028..-0.005)
    box_m(bm, -0.390, -0.356, -0.028, -0.005, -0.250, 0.250, bevel_m=0.0015, mat_idx=0)  # Left mid
    box_m(bm,  0.356,  0.390, -0.028, -0.005, -0.250, 0.250, bevel_m=0.0015, mat_idx=0)  # Right mid
    box_m(bm, -0.358,  0.358, -0.028, -0.005,  0.216, 0.250, bevel_m=0.0015, mat_idx=0)  # Top mid
    box_m(bm, -0.358,  0.358, -0.028, -0.005, -0.250, -0.216, bevel_m=0.0015, mat_idx=0) # Bottom mid

    # Inner gold/cream fillet liner (mat_idx=1, Y: -0.023..-0.007)
    box_m(bm, -0.358, -0.340, -0.023, -0.007, -0.218, 0.218, bevel_m=0.001, mat_idx=1)   # Left fillet
    box_m(bm,  0.340,  0.358, -0.023, -0.007, -0.218, 0.218, bevel_m=0.001, mat_idx=1)   # Right fillet
    box_m(bm, -0.342,  0.342, -0.023, -0.007,  0.200, 0.218, bevel_m=0.001, mat_idx=1)   # Top fillet
    box_m(bm, -0.342,  0.342, -0.023, -0.007, -0.218, -0.200, bevel_m=0.001, mat_idx=1)  # Bottom fillet

    # Mooi Indie rice-paddy & volcano canvas (mat_idx=3, X: -0.342..0.342, Z: -0.202..0.202)
    box_m(bm, -0.342, 0.342, -0.016, -0.008, -0.202, 0.202, bevel_m=0.0, mat_idx=3)

    return bm


# =============================================================================
# FINALIZATION, SHARED UV PACKING, VALIDATION & 1024px PBR BAKE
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
    print(f"  [PASS] {obj.name:20s} | tris={tr:4d} | non_man={nm} | inv_isl={inv} | uv={has_uv}")
    assert nm == 0 and inv == 0 and has_uv
    return tr


def bake_shared_pbr(objs, glass_mat, prefix, res=1024, samples=18):
    """Bake shared 1024px color, roughness, and normal maps across all non-glass surfaces,
    while preserving the reflective metallic silvered mirror glass as a separate material slot."""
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

    # Assign baked_mat to all non-glass faces, and keep glass_mat on mirror glass faces
    for o in objs:
        glass_idx = None
        for idx, mat in enumerate(o.data.materials):
            if mat == glass_mat:
                glass_idx = idx
                break
        glass_polys = [p.index for p in o.data.polygons if glass_idx is not None and p.material_index == glass_idx]
        o.data.materials.clear()
        o.data.materials.append(baked_mat)
        if glass_polys:
            o.data.materials.append(glass_mat)
            glass_set = set(glass_polys)
            for p in o.data.polygons:
                p.material_index = 1 if p.index in glass_set else 0
        else:
            for p in o.data.polygons:
                p.material_index = 0


def setup_studio_render(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 36
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 760
    scene.view_settings.view_transform = "Standard"
    w = scene.world or bpy.data.worlds.new("StudioWorld")
    scene.world = w
    if bpy.app.version < (5, 0, 0):
        w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = kl.hex_to_linear("#D6DADC")
        bg.inputs[1].default_value = 1.05
    for name, loc, energy in [
        ("Key", (-1.8, -2.2, 2.2), 130.0),
        ("Fill", (2.0, -1.6, 1.5), 60.0),
        ("Rim", (0.2, 1.6, 1.8), 45.0),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 1.6
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.42)) - Vector(loc)).to_track_quat("-Z", "Y")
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
    glass_mat = mats[4]

    # Place side-by-side for baking & hero preview; back faces sit at Y=0 in local space
    cermin = finalize_mesh_obj("wall_cermin_jati", build_cermin_jati(), mats, loc=(-0.44, 0.0, 0.44))
    lukisan = finalize_mesh_obj("wall_lukisan_sawah", build_lukisan_sawah(), mats, loc=(0.36, 0.0, 0.44))

    pack_shared_uvs([cermin, lukisan])

    print("\n=== PROP CERMIN & LUKISAN 1996 VALIDATION ===")
    tot_tris = validate_obj(cermin) + validate_obj(lukisan)
    print(f"  TOTAL TRIS = {tot_tris} (budget <= 2500)")
    assert tot_tris <= 2500, f"Total tris {tot_tris} exceeds 2500!"

    bake_shared_pbr([cermin, lukisan], glass_mat, "prop_cermin_lukisan_1996", res=1024, samples=18)

    bpy.ops.object.select_all(action="DESELECT")
    cermin.select_set(True)
    lukisan.select_set(True)
    bpy.context.view_layer.objects.active = cermin
    glb_path = os.path.join(MESH_DIR, "prop_cermin_lukisan_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    print(f"Exported -> {glb_path}")

    # Render clean 3/4 hero preview showing both items side-by-side
    cam = setup_studio_render(bpy.context.scene)
    cam.location = Vector((0.78, -2.05, 0.68))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((0.0, 0.0, 0.43)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 48.0
    prev_path = os.path.join(PREV_DIR, "01_hero_34.png")
    bpy.context.scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered preview -> {prev_path}")


if __name__ == "__main__":
    main()
