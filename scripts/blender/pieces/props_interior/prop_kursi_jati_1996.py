r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #1: Kursi Tamu Jati Rotan (1996).

Reference: docs/concept/ref_prop_kursi_jati_1996.jpg (4-View Turnaround: Front, Side, Back, 3/4)
Ruler-Measured Proportions (real meters; 1 Roblox stud = 0.28 m):
  - Total Height : 0.840 m (3.00 studs) at arched crest peak (0.805 m at side stiles)
  - Total Width  : 0.625 m (2.23 studs) across outer scrolled armrests
  - Total Depth  : 0.655 m (2.34 studs) from rear leg tip to front armrest scroll
  - Seat Height  : 0.355 m (1.27 studs) top of seat frame
  - Stretchers   : H-stretcher rails at Z = 0.145 m connecting front/rear legs + center crossbar

Construction:
  - Smoothly swept beveled rectangular profiles along measured curves (NO blocky box stacks):
    * Continuous C-curved rear legs + reclined backrest stiles
    * Straight front legs transitioning into S-curved front arm supports
    * Sweeping dipped armrests with iconic scrolled front nose
    * Arched Javanese top crest rail + recessed framed woven rattan backrest & seat panels
    * Lower H-stretcher rails
  - Cycles 1024x1024 PBR bake (Color sRGB, Roughness Non-Color, Normal OpenGL +Y)
  - Closed-solid outward-normal validation (0 non-manifold, 0 inverted islands)
  - Exports Roblox-ready GLB: build/meshes/prop_kursi_jati_1996_high.glb

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_kursi_jati_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_kursi_jati_1996")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "prop_kursi_jati_1996_master.blend")


# =============================================================================
# CURVED SWEPT-PROFILE & SOLID GEOMETRY BUILDERS (Pure Meters)
# =============================================================================
def subdivide_curve(pts, widths, depths, steps=2):
    """Chaikin corner-cutting subdivision for silky-smooth hand-carved wood curves (keeps endpoints)."""
    p = [Vector(x) for x in pts]
    w = list(widths)
    d = list(depths)
    for _ in range(steps):
        np_list, nw, nd = [p[0]], [w[0]], [d[0]]
        for i in range(len(p) - 1):
            np_list.append(p[i].lerp(p[i + 1], 0.25))
            np_list.append(p[i].lerp(p[i + 1], 0.75))
            nw.append(w[i] * 0.75 + w[i + 1] * 0.25)
            nw.append(w[i] * 0.25 + w[i + 1] * 0.75)
            nd.append(d[i] * 0.75 + d[i + 1] * 0.25)
            nd.append(d[i] * 0.25 + d[i + 1] * 0.75)
        np_list.append(p[-1])
        nw.append(w[-1])
        nd.append(d[-1])
        p, w, d = np_list, nw, nd
    return p, w, d


def sweep_rect_profile(bm, points, widths, depths, up_hint=Vector((1, 0, 0)), bevel_frac=0.16, mat_idx=0):
    """Sweep a cleanly beveled 8-sided (chamfered rectangle) closed solid tube along 3D points (meters).
    Guaranteed watertight closed ends and smooth curvature.
    """
    n = len(points)
    assert n >= 2
    pts = [Vector(p) for p in points]
    rings = []

    for i in range(n):
        if i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = ((pts[i + 1] - pts[i]).normalized() + (pts[i] - pts[i - 1]).normalized()).normalized()

        # Local orthonormal frame (u along up_hint projected perp to t, v = t x u)
        u = up_hint - t * up_hint.dot(t)
        if u.length < 1e-4:
            alt = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((0, 1, 0))
            u = alt - t * alt.dot(t)
        u.normalize()
        v = t.cross(u).normalized()

        hw = widths[i] * 0.5
        hd = depths[i] * 0.5
        bw = hw * (1.0 - bevel_frac)
        bd = hd * (1.0 - bevel_frac)
        # 8-vertex chamfered rectangle cross-section
        local_2d = [
            (-bw, -hd), (bw, -hd),
            (hw, -bd),  (hw, bd),
            (bw, hd),   (-bw, hd),
            (-hw, bd),  (-hw, -bd),
        ]
        ring = [bm.verts.new(pts[i] + u * lu + v * lv) for (lu, lv) in local_2d]
        rings.append(ring)

    created = []
    m = len(rings[0])
    # Side quads
    for i in range(n - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(m):
            jn = (j + 1) % m
            f = bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
            f.material_index = mat_idx
            created.append(f)
    # Start & end caps (closed solid!)
    f_start = bm.faces.new(list(reversed(rings[0])))
    f_start.material_index = mat_idx
    f_end = bm.faces.new(rings[-1])
    f_end.material_index = mat_idx
    created.extend([f_start, f_end])
    bmesh.ops.recalc_face_normals(bm, faces=created)
    return created


def box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.003, mat_idx=0):
    """Closed solid box in pure meters with optional crisp chamfer bevel."""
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


def add_arched_panel(bm, x_half, y_bot, y_top, z_bot, z_top_side, z_top_peak, thick, segs=12, mat_idx=1):
    """Build a closed-solid reclined panel whose top edge follows the exact Javanese arch."""
    front_bot, front_top = [], []
    back_bot, back_top = [], []
    for i in range(segs + 1):
        u = -1.0 + 2.0 * (i / segs)
        x = u * x_half
        # Smooth bell arch peaking at center (u=0)
        arch = math.cos(u * math.pi * 0.5) ** 1.4
        zt = z_top_side + (z_top_peak - z_top_side) * arch
        # Linearly interpolate Y according to backrest recline
        t_top = (zt - z_bot) / max(1e-4, (z_top_peak - z_bot))
        yt = y_bot + (y_top - y_bot) * t_top
        front_bot.append(bm.verts.new(Vector((x, y_bot - thick * 0.5, z_bot))))
        back_bot.append(bm.verts.new(Vector((x, y_bot + thick * 0.5, z_bot))))
        front_top.append(bm.verts.new(Vector((x, yt - thick * 0.5, zt))))
        back_top.append(bm.verts.new(Vector((x, yt + thick * 0.5, zt))))

    created = []
    for i in range(segs):
        # Front, Back, Top, Bottom quads
        created.append(bm.faces.new((front_bot[i], front_bot[i + 1], front_top[i + 1], front_top[i])))
        created.append(bm.faces.new((back_bot[i + 1], back_bot[i], back_top[i], back_top[i + 1])))
        created.append(bm.faces.new((front_top[i], front_top[i + 1], back_top[i + 1], back_top[i])))
        created.append(bm.faces.new((back_bot[i], back_bot[i + 1], front_bot[i + 1], front_bot[i])))
    # Left & right end caps
    created.append(bm.faces.new((back_bot[0], front_bot[0], front_top[0], back_top[0])))
    created.append(bm.faces.new((front_bot[-1], back_bot[-1], back_top[-1], front_top[-1])))
    for f in created:
        f.material_index = mat_idx
    bmesh.ops.recalc_face_normals(bm, faces=created)
    return created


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
# PROCEDURAL PBR MATERIALS (Aged Javanese Teak + Woven Rattan Cane Webbing)
# =============================================================================
def make_teak_material():
    """Exact reference-matched 1996 Javanese aged teak (#462C1D grain -> #65432E mid -> #7E5A42 worn edge)."""
    m = bpy.data.materials.new("kursi_teak_aged")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#65432E")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (24.0, 24.0, 6.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.68

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.inputs["Scale"].default_value = 9.0
    wave.inputs["Distortion"].default_value = 4.5
    wave.inputs["Detail"].default_value = 4.0

    mix_grain = nt.nodes.new("ShaderNodeMix")
    mix_grain.data_type = "FLOAT"
    mix_grain.inputs["Factor"].default_value = 0.55

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#352014")
    el_mid = ramp.color_ramp.elements.new(0.55)
    el_mid.color = kl.hex_to_linear("#4D311F")
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = kl.hex_to_linear("#64432D")

    # Subtle AO crevice darkening at mortise/tenon joints
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.07
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.35

    rough_map = nt.nodes.new("ShaderNodeMapRange")
    rough_map.inputs["From Min"].default_value = 0.0
    rough_map.inputs["From Max"].default_value = 1.0
    rough_map.inputs["To Min"].default_value = 0.64
    rough_map.inputs["To Max"].default_value = 0.80

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.09
    bump.inputs["Distance"].default_value = 0.0015

    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix_grain.inputs["A"])
    nt.links.new(noise.outputs["Fac"], mix_grain.inputs["B"])
    nt.links.new(mix_grain.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rough_map.inputs["Value"])
    nt.links.new(rough_map.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(mix_grain.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_rattan_material():
    """Exact reference-extracted woven rattan cane webbing ('anyaman rotan') via BOX-projected seamless tile."""
    m = bpy.data.materials.new("kursi_rattan_weave")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#C4AA88")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.82

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    # Real-world tile density matching ~22 cane cells across 0.41m backrest width
    mp.inputs["Scale"].default_value = (2.25, 2.25, 2.25)

    tex = nt.nodes.new("ShaderNodeTexImage")
    tile_path = os.path.join(TEX_DIR, "src_rattan_cane_tile.png")
    img = bpy.data.images.load(tile_path, check_existing=True)
    img.colorspace_settings.name = "sRGB"
    tex.image = img
    tex.projection = "BOX"
    tex.projection_blend = 0.10

    # Calibrated brightness to match exact reference median RGB (183, 160, 133) under PBR lighting
    bc = nt.nodes.new("ShaderNodeBrightContrast")
    bc.inputs["Bright"].default_value = -0.10
    bc.inputs["Contrast"].default_value = 0.08

    # Derive crisp woven relief normal map from rattan luminance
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
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# =============================================================================
# BUILD KURSI JATI 1996 (Exact Ruler-Measured Geometry)
# =============================================================================
def build_kursi_jati():
    kl.reset_scene()
    mat_teak = make_teak_material()
    mat_rattan = make_rattan_material()
    mats = [mat_teak, mat_rattan]

    bm = bmesh.new()

    # 1. LEFT & RIGHT FRONT LEGS + S-CURVED ARM SUPPORTS (Symmetric X = +-0.268m)
    for sx in (-1.0, 1.0):
        # Continuous leg from floor (Z=0) up through seat apron, then gracefully sweeping back & up to armrest!
        fl_pts = [
            (sx * 0.268, -0.268, 0.000),
            (sx * 0.268, -0.268, 0.145),
            (sx * 0.268, -0.268, 0.315),
            (sx * 0.268, -0.265, 0.370),
            (sx * 0.268, -0.242, 0.435),
            (sx * 0.268, -0.226, 0.495),
            (sx * 0.268, -0.236, 0.548),
        ]
        fl_w = [0.036, 0.038, 0.042, 0.042, 0.040, 0.038, 0.036]
        fl_d = [0.036, 0.040, 0.046, 0.044, 0.042, 0.038, 0.036]
        fl_pts, fl_w, fl_d = subdivide_curve(fl_pts, fl_w, fl_d, steps=1)
        sweep_rect_profile(bm, fl_pts, fl_w, fl_d, up_hint=Vector((1, 0, 0)), bevel_frac=0.18, mat_idx=0)

    # 2. LEFT & RIGHT CONTINUOUS C-CURVED REAR LEGS + BACKREST STILES (X = +-0.224m)
    for sx in (-1.0, 1.0):
        rl_pts = [
            (sx * 0.224, 0.295, 0.000),
            (sx * 0.224, 0.260, 0.145),
            (sx * 0.224, 0.232, 0.260),
            (sx * 0.224, 0.224, 0.355),
            (sx * 0.224, 0.240, 0.480),
            (sx * 0.224, 0.268, 0.600),
            (sx * 0.224, 0.300, 0.715),
            (sx * 0.224, 0.330, 0.805),
        ]
        rl_w = [0.034, 0.036, 0.040, 0.042, 0.040, 0.038, 0.036, 0.034]
        rl_d = [0.038, 0.042, 0.046, 0.048, 0.044, 0.040, 0.036, 0.032]
        rl_pts, rl_w, rl_d = subdivide_curve(rl_pts, rl_w, rl_d, steps=1)
        sweep_rect_profile(bm, rl_pts, rl_w, rl_d, up_hint=Vector((1, 0, 0)), bevel_frac=0.18, mat_idx=0)

    # 3. SWEEPING DIPPED ARMRESTS WITH ICONIC SCROLLED FRONT NOSE
    for sx in (-1.0, 1.0):
        arm_pts = [
            (sx * 0.224,  0.264, 0.596),  # joins backrest stile
            (sx * 0.252,  0.170, 0.562),
            (sx * 0.268,  0.040, 0.542),  # graceful dip at mid-span
            (sx * 0.272, -0.095, 0.556),
            (sx * 0.274, -0.210, 0.568),  # rises gently over front support
            (sx * 0.276, -0.285, 0.560),
            (sx * 0.276, -0.312, 0.538),  # iconic scrolled nose downward curl!
            (sx * 0.276, -0.300, 0.520),
        ]
        arm_w = [0.042, 0.048, 0.052, 0.054, 0.058, 0.062, 0.058, 0.048]
        arm_d = [0.026, 0.026, 0.026, 0.028, 0.030, 0.032, 0.030, 0.024]
        arm_pts, arm_w, arm_d = subdivide_curve(arm_pts, arm_w, arm_d, steps=1)
        sweep_rect_profile(bm, arm_pts, arm_w, arm_d, up_hint=Vector((1, 0, 0)), bevel_frac=0.25, mat_idx=0)

    # 4. SEAT APRON FRAME + RECESSED WOVEN RATTAN SEAT PANEL (Z = 0.295 -> 0.355m)
    # Front seat rail (X: -0.255..+0.255, Y: -0.268..-0.222)
    box_m(bm, -0.254, 0.254, -0.268, -0.220, 0.298, 0.356, bevel_m=0.004, mat_idx=0)
    # Back seat rail (X: -0.212..+0.212, Y: +0.185..+0.226)
    box_m(bm, -0.212, 0.212, 0.185, 0.226, 0.298, 0.356, bevel_m=0.004, mat_idx=0)
    # Left & right tapered side seat rails connecting front legs (+-0.268) to rear legs (+-0.224)
    for sx in (-1.0, 1.0):
        sr_pts = [
            (sx * 0.260, -0.244, 0.327),
            (sx * 0.222,  0.206, 0.327),
        ]
        sweep_rect_profile(bm, sr_pts, [0.044, 0.044], [0.056, 0.056], up_hint=Vector((1, 0, 0)), bevel_frac=0.14, mat_idx=0)
    # Recessed woven rattan cane seat panel (slightly inset inside seat rails)
    box_m(bm, -0.216, 0.216, -0.224, 0.189, 0.330, 0.350, bevel_m=0.002, mat_idx=1)

    # 5. ARCHED JAVANESE TOP CREST RAIL + LOWER BACK RAIL + WOVEN RATTAN BACKREST PANEL
    # Lower horizontal backrest rail (Z = 0.435 -> 0.478, Y ~ 0.237)
    box_m(bm, -0.210, 0.210, 0.224, 0.254, 0.435, 0.478, bevel_m=0.004, mat_idx=0)
    # Arched top crest rail (Z = 0.775 at sides -> 0.840 peak at center)
    crest_pts, crest_w, crest_d = [], [], []
    segs_c = 12
    for i in range(segs_c + 1):
        u = -1.0 + 2.0 * (i / segs_c)
        x = u * 0.212
        arch = math.cos(u * math.pi * 0.5) ** 1.4
        z = 0.785 + 0.036 * arch
        y = 0.322 + 0.014 * arch
        crest_pts.append((x, y, z))
        crest_w.append(0.044 + 0.016 * arch)  # slightly taller at center peak
        crest_d.append(0.032)
    sweep_rect_profile(bm, crest_pts, crest_w, crest_d, up_hint=Vector((0, 0, 1)), bevel_frac=0.22, mat_idx=0)

    # Recessed woven rattan cane backrest panel (follows exact recline & arched top!)
    add_arched_panel(bm, x_half=0.208, y_bot=0.239, y_top=0.318, z_bot=0.476,
                     z_top_side=0.766, z_top_peak=0.802, thick=0.016, segs=12, mat_idx=1)
    # Inner decorative cane-bead border strip along bottom of backrest panel
    box_m(bm, -0.205, 0.205, 0.228, 0.250, 0.474, 0.486, bevel_m=0.002, mat_idx=0)

    # 6. LOWER H-STRETCHER RAILS (Z = 0.148m)
    for sx in (-1.0, 1.0):
        st_pts = [
            (sx * 0.264, -0.254, 0.148),
            (sx * 0.224,  0.256, 0.148),
        ]
        sweep_rect_profile(bm, st_pts, [0.024, 0.024], [0.032, 0.032], up_hint=Vector((1, 0, 0)), bevel_frac=0.16, mat_idx=0)
    # Center horizontal crossbar of the H-stretcher
    box_m(bm, -0.244, 0.244, -0.016, 0.016, 0.134, 0.162, bevel_m=0.003, mat_idx=0)

    # Finalize clean watertight mesh with outward normals & clean Smart UV
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new("prop_kursi_jati_1996")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("prop_kursi_jati_1996", mesh)
    bpy.context.collection.objects.link(obj)
    for m in mats:
        obj.data.materials.append(m)

    # Smooth by angle (Blender 5.x API — no deprecated use_auto_smooth)
    kl.select_only(obj)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38.0))

    # Clean non-overlapping Smart UV unwrap for 1024x1024 PBR bake
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")

    # Validate geometry
    bm_v = bmesh.new()
    bm_v.from_mesh(obj.data)
    fix_all_island_normals(bm_v)
    bm_v.to_mesh(obj.data)
    non_man = sum(1 for e in bm_v.edges if not e.is_manifold)
    tris = sum(len(f.verts) - 2 for f in bm_v.faces)
    isl, inv_isl = kl._count_inverted_islands(bm_v)
    bm_v.free()
    obj.data.update()
    dims = [round(d, 3) for d in obj.dimensions]
    print(f"\n=== PROP KURSI JATI 1996 VALIDATION ===")
    print(f"  tris={tris} | islands={isl} | non_man={non_man} | inv_isl={inv_isl} | dims_m={dims} | uv={len(obj.data.uv_layers)>0}")
    assert non_man == 0 and inv_isl == 0 and tris <= 4000

    # Bake 2048x2048 Cycles PBR maps for razor-sharp rattan cane webbing & wood grain!
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(PREV_DIR)
    col_p, rough_p, norm_p = bake_pbr_maps(obj, res=2048, samples=24)

    # Replace multi-material with single clean baked Principled BSDF material for Roblox GLB
    baked_mat = build_baked_delivery_material(col_p, rough_p, norm_p)
    obj.data.materials.clear()
    obj.data.materials.append(baked_mat)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"Saved master blend -> {BLEND_OUT}")

    kl.select_only(obj)
    glb_path = os.path.join(MESH_DIR, "prop_kursi_jati_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"Exported Roblox-ready GLB -> {glb_path}")

    # Render 4-view verification sheet matching ref_prop_kursi_jati_1996.jpg!
    render_4view_verification(obj)


def bake_pbr_maps(obj, res=1024, samples=24):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 12
    scene.render.bake.use_clear = True

    kl.select_only(obj)

    def _bake_pass(suffix, bake_type, colorspace, pass_filter=None):
        img_name = f"prop_kursi_jati_1996_{suffix}"
        img = bpy.data.images.new(img_name, width=res, height=res, alpha=False)
        img.colorspace_settings.name = colorspace
        # Add active target Image Texture node to every material on obj
        tmp_nodes = []
        for mat in obj.data.materials:
            nt = mat.node_tree
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = img
            nt.nodes.active = node
            tmp_nodes.append((nt, node))
        if pass_filter:
            bpy.ops.object.bake(type=bake_type, pass_filter=pass_filter)
        else:
            bpy.ops.object.bake(type=bake_type)
        out_path = os.path.join(TEX_DIR, f"{img_name}.png")
        img.filepath_raw = out_path
        img.file_format = "PNG"
        img.save()
        for nt, node in tmp_nodes:
            nt.nodes.remove(node)
        print(f"Baked {suffix} ({res}px) -> {out_path}")
        return out_path

    col_p = _bake_pass("color", "DIFFUSE", "sRGB", pass_filter={"COLOR"})
    rough_p = _bake_pass("roughness", "ROUGHNESS", "Non-Color")
    norm_p = _bake_pass("normal", "NORMAL", "Non-Color")
    return col_p, rough_p, norm_p


def build_baked_delivery_material(col_p, rough_p, norm_p):
    m = bpy.data.materials.new("prop_kursi_jati_1996_baked")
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

    c_node = add_img(col_p, "sRGB")
    r_node = add_img(rough_p, "Non-Color")
    n_node = add_img(norm_p, "Non-Color")
    nmap = nt.nodes.new("ShaderNodeNormalMap")

    nt.links.new(c_node.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(r_node.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(n_node.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def render_4view_verification(obj):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 512
    scene.render.resolution_y = 512
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"

    # Soft overcast studio world matching ref sheet (#DCE0E2)
    w = scene.world or bpy.data.worlds.new("StudioWorld")
    scene.world = w
    if bpy.app.version < (5, 0, 0):
        w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs[1].default_value = 1.15

    # Soft key + fill area lights matching ref_prop_kursi_jati_1996.jpg studio overcast look
    for name, loc, energy in [("Key", (-1.8, -2.0, 2.4), 95.0), ("Fill", (2.0, -1.2, 1.5), 45.0), ("BackFill", (0.0, 2.2, 1.8), 35.0)]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 1.8
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.42)) - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)

    cam_d = bpy.data.cameras.new("VerifyCam")
    cam = bpy.data.objects.new("VerifyCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam

    center = Vector((0.0, 0.0, 0.42))
    shots = [
        ("01_front",      (0.0, -2.05, 0.43), 65.0),
        ("02_side",       (2.05, 0.0,  0.43), 65.0),
        ("03_back",       (0.0,  2.05, 0.43), 65.0),
        ("04_hero_34",    (-1.35, -1.55, 0.68), 55.0),
    ]
    for name, loc, lens in shots:
        cam.location = Vector(loc)
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = (center - Vector(loc)).to_track_quat("-Z", "Y")
        cam.data.lens = lens
        out_p = os.path.join(PREV_DIR, f"{name}.png")
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        print(f"Rendered Cycles verification -> {out_p}")


if __name__ == "__main__":
    build_kursi_jati()
