r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #16:
Pigura Foto Keluarga & Kalender Dinding (1996).

Exports 3 separate wall-mounted MeshParts in build/meshes/prop_pigura_kalender_1996_high.glb
(export_apply=False, origin at back-center Y=0 so back face snaps flush to walls, front faces -Y):
  1. wall_pigura_besar — ~0.48m W x 0.035m D x 0.62m H:
       Stepped walnut-teak frame (#3A261B, #563B2C, #684633) with cream mat border (#DFD7C4)
       and baked sepia-toned family portrait silhouette texture inside.
  2. wall_pigura_kecil — ~0.28m W x 0.028m D x 0.36m H:
       Companion smaller walnut-teak frame with cream mat border and sepia portrait inside.
  3. wall_kalender_1996 — ~0.36m W x 0.015m D x 0.56m H:
       Classic 1996 Indonesian hanging wall calendar — top metal binding strip (#4E5052),
       hanging wire loop, top illustration panel (muted 1996 scenic landscape), and lower
       off-white calendar sheet (#E2DAC8) with subtle dark/red date grid lines baked onto texture.

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_pigura_kalender_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_pigura_kalender_1996")


# =============================================================================
# GEOMETRY HELPERS (Closed Solids, Swept Tubes, Normal Fix)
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
# PROCEDURAL SHADERS FOR 1024px SHARED PBR BAKE
# =============================================================================
def _new_principled_mat(name, diffuse_hex):
    m = bpy.data.materials.new(name)
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear(diffuse_hex)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf


def make_teak_material():
    """Locked walnut-teak wood shader (#3A261B, #563B2C, #684633)."""
    m, nt, bsdf = _new_principled_mat("pk_teak_1996", "#563B2C")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.2, 4.0, 12.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.5
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 3.5
    wave.inputs["Distortion"].default_value = 4.0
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
    ao.inputs["Distance"].default_value = 0.06
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.35

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.56
    rm.inputs["To Max"].default_value = 0.74
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.0012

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
    return m


def _create_baked_image_mat(name, width, height, pixel_fn, roughness=0.58):
    """Generate a deterministic pixel-painted texture via bpy.data.images and map Object X/Z to UV."""
    img = bpy.data.images.new(name, width=width, height=height, alpha=False)
    img.colorspace_settings.name = "sRGB"
    buf = [0.0] * (width * height * 4)
    for py in range(height):
        v = (py + 0.5) / height
        for px in range(width):
            u = (px + 0.5) / width
            r, g, b = pixel_fn(u, v)
            idx = (py * width + px) * 4
            buf[idx] = r
            buf[idx + 1] = g
            buf[idx + 2] = b
            buf[idx + 3] = 1.0
    img.pixels.foreach_set(buf)
    img.pack()
    return img


def _srgb_tuple(hx):
    c = kl.hex_to_linear(hx)
    # Convert linear back to sRGB for image pixel buffer
    def _lin_to_srgb(v):
        if v <= 0.0031308:
            return v * 12.92
        return 1.055 * (v ** (1.0 / 2.4)) - 0.055
    return (_lin_to_srgb(c[0]), _lin_to_srgb(c[1]), _lin_to_srgb(c[2]))


def _lerp_rgb(c0, c1, t):
    t = max(0.0, min(1.0, t))
    return (
        c0[0] + (c1[0] - c0[0]) * t,
        c0[1] + (c1[1] - c0[1]) * t,
        c0[2] + (c1[2] - c0[2]) * t,
    )


def _hash2(u, v):
    n = math.sin(u * 127.1 + v * 311.7) * 43758.5453123
    return n - math.floor(n)


def _ellipse_mask(u, v, cx, cz, rx, rz, soft=0.02):
    d = math.sqrt(((u - cx) / rx) ** 2 + ((v - cz) / rz) ** 2)
    if d <= 1.0 - soft:
        return 1.0
    if d >= 1.0 + soft:
        return 0.0
    return 1.0 - (d - (1.0 - soft)) / (2.0 * soft)


def _make_object_mapped_image_mat(name, img, x_min, x_max, z_min, z_max, roughness=0.58):
    """Map an image cleanly across local Object X/Z bounds so Cycles bakes it into the shared atlas."""
    m, nt, bsdf = _new_principled_mat(name, "#B8A484")
    bsdf.inputs["Roughness"].default_value = roughness

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mx = nt.nodes.new("ShaderNodeMapRange")
    mx.inputs["From Min"].default_value = x_min
    mx.inputs["From Max"].default_value = x_max
    mx.inputs["To Min"].default_value = 0.0
    mx.inputs["To Max"].default_value = 1.0
    mz = nt.nodes.new("ShaderNodeMapRange")
    mz.inputs["From Min"].default_value = z_min
    mz.inputs["From Max"].default_value = z_max
    mz.inputs["To Min"].default_value = 0.0
    mz.inputs["To Max"].default_value = 1.0

    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "EXTEND"

    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], mx.inputs["Value"])
    nt.links.new(sep.outputs["Z"], mz.inputs["Value"])
    nt.links.new(mx.outputs["Result"], comb.inputs["X"])
    nt.links.new(mz.outputs["Result"], comb.inputs["Y"])
    nt.links.new(comb.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def make_portrait_besar_mat():
    """Sepia-toned 1996 Javanese family portrait silhouette (3 figures: father, mother, child)."""
    bg_light = _srgb_tuple("#C9B48F")
    bg_dark = _srgb_tuple("#8C724F")
    sil_dark = _srgb_tuple("#3A2719")
    sil_mid = _srgb_tuple("#573D28")
    highlight = _srgb_tuple("#9F8460")

    def pixel_fn(u, v):
        # Vignette & aged photo studio backdrop
        dist = math.sqrt(((u - 0.5) * 1.15) ** 2 + ((v - 0.52) * 1.05) ** 2)
        col = _lerp_rgb(bg_light, bg_dark, min(1.0, dist * 1.18))
        # Subtle vintage studio curtain vertical folds in background
        fold = 0.5 + 0.5 * math.sin(u * 26.0)
        col = _lerp_rgb(col, bg_dark, 0.06 * fold)

        # Father (left-center): shoulders + head + traditional peci cap
        f_body = _ellipse_mask(u, v, 0.34, 0.16, 0.19, 0.34, 0.025)
        f_head = _ellipse_mask(u, v, 0.34, 0.58, 0.092, 0.105, 0.015)
        f_peci = 1.0 if (0.245 <= u <= 0.435 and 0.655 <= v <= 0.740) else 0.0
        f_mask = max(f_body, f_head, f_peci)

        # Mother (right-center): shoulders/kebaya + head + sanggul hair bun
        m_body = _ellipse_mask(u, v, 0.66, 0.15, 0.18, 0.31, 0.025)
        m_head = _ellipse_mask(u, v, 0.66, 0.54, 0.085, 0.098, 0.015)
        m_bun = _ellipse_mask(u, v, 0.69, 0.63, 0.055, 0.048, 0.015)
        m_mask = max(m_body, m_head, m_bun)

        # Child (front center): smaller shoulders + head
        c_body = _ellipse_mask(u, v, 0.50, 0.08, 0.13, 0.22, 0.025)
        c_head = _ellipse_mask(u, v, 0.50, 0.36, 0.068, 0.078, 0.015)
        c_mask = max(c_body, c_head)

        # Composite back-to-front with subtle sepia shading
        if max(f_mask, m_mask) > 0.0:
            p_col = _lerp_rgb(sil_mid, sil_dark, 0.65 if v < 0.42 else 0.45)
            # Subtle collar/face highlight
            if _ellipse_mask(u, v, 0.34, 0.57, 0.055, 0.065, 0.02) > 0.3 or _ellipse_mask(u, v, 0.66, 0.53, 0.050, 0.060, 0.02) > 0.3:
                p_col = _lerp_rgb(p_col, highlight, 0.22)
            col = _lerp_rgb(col, p_col, max(f_mask, m_mask))
        if c_mask > 0.0:
            c_col = _lerp_rgb(sil_mid, sil_dark, 0.55)
            if _ellipse_mask(u, v, 0.50, 0.36, 0.042, 0.048, 0.02) > 0.3:
                c_col = _lerp_rgb(c_col, highlight, 0.24)
            col = _lerp_rgb(col, c_col, c_mask)

        # Aged sepia border & fine film grain
        edge = min(u, 1.0 - u, v, 1.0 - v)
        if edge < 0.04:
            col = _lerp_rgb(col, bg_light, (0.04 - edge) / 0.04 * 0.45)
        grain = (_hash2(u * 256.0, v * 256.0) - 0.5) * 0.045
        return (max(0.0, min(1.0, col[0] + grain)), max(0.0, min(1.0, col[1] + grain)), max(0.0, min(1.0, col[2] + grain)))

    img = _create_baked_image_mat("pk_portrait_besar_tex", 256, 360, pixel_fn)
    return _make_object_mapped_image_mat("pk_portrait_besar", img, -0.145, 0.145, -0.205, 0.205, roughness=0.45)


def make_portrait_kecil_mat():
    """Sepia-toned 1996 elder/individual portrait silhouette for companion small frame."""
    bg_light = _srgb_tuple("#C7B28B")
    bg_dark = _srgb_tuple("#876D4B")
    sil_dark = _srgb_tuple("#382518")
    sil_mid = _srgb_tuple("#543A26")
    highlight = _srgb_tuple("#9B805C")

    def pixel_fn(u, v):
        dist = math.sqrt(((u - 0.5) * 1.2) ** 2 + ((v - 0.5) * 1.1) ** 2)
        col = _lerp_rgb(bg_light, bg_dark, min(1.0, dist * 1.2))
        body = _ellipse_mask(u, v, 0.50, 0.16, 0.26, 0.34, 0.03)
        head = _ellipse_mask(u, v, 0.50, 0.59, 0.135, 0.145, 0.02)
        bun = _ellipse_mask(u, v, 0.54, 0.72, 0.075, 0.060, 0.02)
        mask = max(body, head, bun)
        if mask > 0.0:
            p_col = _lerp_rgb(sil_mid, sil_dark, 0.60 if v < 0.44 else 0.45)
            if _ellipse_mask(u, v, 0.50, 0.58, 0.085, 0.095, 0.025) > 0.3:
                p_col = _lerp_rgb(p_col, highlight, 0.24)
            col = _lerp_rgb(col, p_col, mask)
        grain = (_hash2(u * 192.0, v * 256.0) - 0.5) * 0.05
        return (max(0.0, min(1.0, col[0] + grain)), max(0.0, min(1.0, col[1] + grain)), max(0.0, min(1.0, col[2] + grain)))

    img = _create_baked_image_mat("pk_portrait_kecil_tex", 192, 256, pixel_fn)
    return _make_object_mapped_image_mat("pk_portrait_kecil", img, -0.084, 0.084, -0.120, 0.120, roughness=0.45)


def make_calendar_art_mat():
    """Muted 1996 Indonesian scenic landscape panel (volcano, mist, rice terraces, warm sky)."""
    sky_top = _srgb_tuple("#7E8E92")
    sky_mid = _srgb_tuple("#C9B896")
    sky_low = _srgb_tuple("#D49C72")
    mtn_far = _srgb_tuple("#5E6B69")
    mtn_near = _srgb_tuple("#3F5143")
    terrace_a = _srgb_tuple("#5D6B42")
    terrace_b = _srgb_tuple("#465332")
    border_col = _srgb_tuple("#E2DAC8")

    def pixel_fn(u, v):
        # Cream print border
        if u < 0.04 or u > 0.96 or v < 0.05 or v > 0.95:
            return border_col
        # Sky gradient
        if v > 0.55:
            col = _lerp_rgb(sky_mid, sky_top, (v - 0.55) / 0.40)
        else:
            col = _lerp_rgb(sky_low, sky_mid, v / 0.55)
        # Distant Javanese volcano cone centered around u=0.56
        volcano_h = 0.44 + 0.36 * max(0.0, 1.0 - abs(u - 0.56) * 3.1)
        if v < volcano_h:
            col = _lerp_rgb(mtn_far, sky_mid, max(0.0, (0.55 - v) * 0.4))
        # Midground ridge
        ridge_h = 0.36 + 0.10 * math.sin(u * 5.2 + 0.8) + 0.05 * math.cos(u * 11.0)
        if v < ridge_h:
            col = mtn_near
        # Foreground rice terraces
        if v < 0.28:
            step = int((0.28 - v) * 22.0 + 0.3 * math.sin(u * 9.0))
            col = terrace_a if (step % 2 == 0) else terrace_b
        grain = (_hash2(u * 256.0, v * 192.0) - 0.5) * 0.035
        return (max(0.0, min(1.0, col[0] + grain)), max(0.0, min(1.0, col[1] + grain)), max(0.0, min(1.0, col[2] + grain)))

    img = _create_baked_image_mat("pk_cal_art_tex", 256, 192, pixel_fn)
    return _make_object_mapped_image_mat("pk_cal_art", img, -0.166, 0.166, 0.036, 0.242, roughness=0.62)


def make_calendar_sheet_mat():
    """Lower off-white 1996 calendar sheet (#E2DAC8) with dark/red header & date grid lines."""
    paper = _srgb_tuple("#E2DAC8")
    paper_dark = _srgb_tuple("#D1C7B2")
    dark_ink = _srgb_tuple("#2E2A26")
    grid_ink = _srgb_tuple("#6D655B")
    red_ink = _srgb_tuple("#A42D24")

    def pixel_fn(u, v):
        col = paper
        # Subtle paper aging toward bottom edge
        if v < 0.12:
            col = _lerp_rgb(paper_dark, paper, v / 0.12)

        # Top month/year header band (v: 0.83..0.95)
        if 0.06 <= u <= 0.94 and 0.84 <= v <= 0.94:
            if u < 0.30:
                return red_ink     # Red "1996" / month badge
            return dark_ink        # Month title bar

        # Thin horizontal divider below header
        if 0.06 <= u <= 0.94 and 0.81 <= v <= 0.822:
            return red_ink

        # 7-column x 5-row calendar date grid (u: 0.06..0.94, v: 0.08..0.80)
        gx0, gx1 = 0.06, 0.94
        gz0, gz1 = 0.08, 0.80
        if gx0 <= u <= gx1 and gz0 <= v <= gz1:
            nu = (u - gx0) / (gx1 - gx0)
            nv = (v - gz0) / (gz1 - gz0)
            col_f = nu * 7.0
            row_f = nv * 6.0  # top row = day names, 5 rows of dates
            cx = col_f - math.floor(col_f)
            cy = row_f - math.floor(row_f)
            c_idx = int(math.floor(col_f))
            r_idx = int(math.floor(row_f))

            # Grid lines
            if cx < 0.045 or cx > 0.955 or cy < 0.055 or cy > 0.945 or nu < 0.008 or nu > 0.992 or nv < 0.008 or nv > 0.992:
                return grid_ink

            # Day-of-week header row (r_idx == 5)
            if r_idx == 5:
                if 0.20 <= cx <= 0.80 and 0.30 <= cy <= 0.70:
                    return red_ink if c_idx == 0 else dark_ink
                return _lerp_rgb(paper, paper_dark, 0.35)

            # Date number glyphs (small crisp blocks inside cells; skip 2 leading/trailing empty cells)
            cell_num = (4 - r_idx) * 7 + c_idx
            if 2 <= cell_num <= 32:
                if 0.28 <= cx <= 0.68 and 0.34 <= cy <= 0.68:
                    return red_ink if c_idx == 0 else dark_ink

        grain = (_hash2(u * 256.0, v * 256.0) - 0.5) * 0.025
        return (max(0.0, min(1.0, col[0] + grain)), max(0.0, min(1.0, col[1] + grain)), max(0.0, min(1.0, col[2] + grain)))

    img = _create_baked_image_mat("pk_cal_sheet_tex", 256, 256, pixel_fn)
    return _make_object_mapped_image_mat("pk_cal_sheet", img, -0.172, 0.172, -0.278, 0.032, roughness=0.78)


def make_shared_materials():
    """Shared material list for all 3 wall-mounted props."""
    m_teak = make_teak_material()                                                    # 0: Walnut-teak frame
    m_mat = kl.make_matte_material("pk_cream_mat", "#DFD7C4", roughness=0.78)        # 1: Cream mat border (#DFD7C4)
    m_mat.diffuse_color = kl.hex_to_linear("#DFD7C4")
    m_metal = kl.make_matte_material("pk_metal_strip", "#4E5052", roughness=0.38)    # 2: Calendar metal binding (#4E5052)
    m_metal.diffuse_color = kl.hex_to_linear("#4E5052")
    m_back = kl.make_matte_material("pk_backing_dark", "#2E2219", roughness=0.85)    # 3: Recessed frame backing
    m_back.diffuse_color = kl.hex_to_linear("#2E2219")
    m_port_b = make_portrait_besar_mat()                                             # 4: Large sepia family portrait
    m_port_k = make_portrait_kecil_mat()                                             # 5: Small sepia portrait
    m_cal_art = make_calendar_art_mat()                                              # 6: 1996 scenic landscape panel
    m_cal_sheet = make_calendar_sheet_mat()                                          # 7: 1996 off-white date grid (#E2DAC8)
    return [m_teak, m_mat, m_metal, m_back, m_port_b, m_port_k, m_cal_art, m_cal_sheet]


# =============================================================================
# 1. BUILD wall_pigura_besar (~0.48m W x 0.035m D x 0.62m H, origin back-center Y=0)
# =============================================================================
def build_pigura_besar():
    bm = bmesh.new()
    # W=0.48 (X: -0.24..0.24), D=0.035 (Y: -0.035..0.000), H=0.62 (Z: -0.31..0.31)
    # Solid backing board
    box_m(bm, -0.232, 0.232, -0.008, 0.000, -0.302, 0.302, bevel_m=0.0, mat_idx=3)

    # Outer stepped walnut-teak frame (4 rails, Y: -0.035..0.000)
    fw = 0.036
    box_m(bm, -0.240, -0.240 + fw, -0.035, 0.000, -0.310,  0.310, bevel_m=0.0025, mat_idx=0)
    box_m(bm,  0.240 - fw,  0.240, -0.035, 0.000, -0.310,  0.310, bevel_m=0.0025, mat_idx=0)
    box_m(bm, -0.240 + fw,  0.240 - fw, -0.035, 0.000,  0.310 - fw,  0.310, bevel_m=0.0025, mat_idx=0)
    box_m(bm, -0.240 + fw,  0.240 - fw, -0.035, 0.000, -0.310, -0.310 + fw, bevel_m=0.0025, mat_idx=0)

    # Inner stepped walnut-teak molding lip (Y: -0.024..-0.006)
    ix, iz = 0.204, 0.274
    iw = 0.014
    box_m(bm, -ix, -ix + iw, -0.024, -0.006, -iz, iz, bevel_m=0.0012, mat_idx=0)
    box_m(bm,  ix - iw,  ix, -0.024, -0.006, -iz, iz, bevel_m=0.0012, mat_idx=0)
    box_m(bm, -ix + iw,  ix - iw, -0.024, -0.006,  iz - iw, iz, bevel_m=0.0012, mat_idx=0)
    box_m(bm, -ix + iw,  ix - iw, -0.024, -0.006, -iz, -iz + iw, bevel_m=0.0012, mat_idx=0)

    # Cream mat border (#DFD7C4)
    box_m(bm, -0.192, 0.192, -0.015, -0.007, -0.262, 0.262, bevel_m=0.0, mat_idx=1)

    # Recessed sepia-toned family portrait panel
    box_m(bm, -0.145, 0.145, -0.018, -0.013, -0.205, 0.205, bevel_m=0.0, mat_idx=4)
    return bm


# =============================================================================
# 2. BUILD wall_pigura_kecil (~0.28m W x 0.028m D x 0.36m H, origin back-center Y=0)
# =============================================================================
def build_pigura_kecil():
    bm = bmesh.new()
    # W=0.28 (X: -0.14..0.14), D=0.028 (Y: -0.028..0.000), H=0.36 (Z: -0.18..0.18)
    box_m(bm, -0.134, 0.134, -0.007, 0.000, -0.174, 0.174, bevel_m=0.0, mat_idx=3)

    # Outer stepped walnut-teak frame
    fw = 0.026
    box_m(bm, -0.140, -0.140 + fw, -0.028, 0.000, -0.180,  0.180, bevel_m=0.002, mat_idx=0)
    box_m(bm,  0.140 - fw,  0.140, -0.028, 0.000, -0.180,  0.180, bevel_m=0.002, mat_idx=0)
    box_m(bm, -0.140 + fw,  0.140 - fw, -0.028, 0.000,  0.180 - fw,  0.180, bevel_m=0.002, mat_idx=0)
    box_m(bm, -0.140 + fw,  0.140 - fw, -0.028, 0.000, -0.180, -0.180 + fw, bevel_m=0.002, mat_idx=0)

    # Inner stepped walnut-teak lip
    ix, iz = 0.114, 0.154
    iw = 0.010
    box_m(bm, -ix, -ix + iw, -0.020, -0.005, -iz, iz, bevel_m=0.001, mat_idx=0)
    box_m(bm,  ix - iw,  ix, -0.020, -0.005, -iz, iz, bevel_m=0.001, mat_idx=0)
    box_m(bm, -ix + iw,  ix - iw, -0.020, -0.005,  iz - iw, iz, bevel_m=0.001, mat_idx=0)
    box_m(bm, -ix + iw,  ix - iw, -0.020, -0.005, -iz, -iz + iw, bevel_m=0.001, mat_idx=0)

    # Cream mat border (#DFD7C4)
    box_m(bm, -0.106, 0.106, -0.013, -0.006, -0.146, 0.146, bevel_m=0.0, mat_idx=1)

    # Sepia portrait panel
    box_m(bm, -0.084, 0.084, -0.016, -0.011, -0.120, 0.120, bevel_m=0.0, mat_idx=5)
    return bm


# =============================================================================
# 3. BUILD wall_kalender_1996 (~0.36m W x 0.015m D x 0.56m H, origin back-center Y=0)
# =============================================================================
def build_kalender_1996():
    bm = bmesh.new()
    # W=0.36 (X: -0.18..0.18), D=0.015 (Y: -0.015..0.000), H=0.56 (Z: -0.28..0.28)
    # Backing sheet / calendar stack
    box_m(bm, -0.174, 0.174, -0.007, 0.000, -0.280, 0.252, bevel_m=0.0, mat_idx=1)

    # Top illustration panel (muted 1996 scenic landscape)
    box_m(bm, -0.166, 0.166, -0.011, -0.006, 0.036, 0.242, bevel_m=0.0, mat_idx=6)

    # Lower off-white calendar sheet (#E2DAC8) with baked dark/red date grid
    box_m(bm, -0.172, 0.172, -0.012, -0.006, -0.278, 0.032, bevel_m=0.0, mat_idx=7)

    # Top metal binding strip (#4E5052)
    box_m(bm, -0.180, 0.180, -0.015, 0.000, 0.246, 0.268, bevel_m=0.0018, mat_idx=2)

    # Hanging wire loop (up to Z=0.280 so total height = 0.56m)
    add_swept_tube(bm, [
        (Vector((-0.052, -0.005, 0.266)), 0.0018),
        (Vector((-0.026, -0.005, 0.275)), 0.0018),
        (Vector(( 0.000, -0.005, 0.280)), 0.0020),
        (Vector(( 0.026, -0.005, 0.275)), 0.0018),
        (Vector(( 0.052, -0.005, 0.266)), 0.0018),
    ], segs=6, mat_idx=2)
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
    print(f"  [PASS] {obj.name:20s} | tris={tr:4d} | non_man={nm} | inv_isl={inv} | uv={has_uv}")
    assert nm == 0 and inv == 0 and has_uv
    return tr


def bake_shared_pbr(objs, prefix, res=1024, samples=18):
    """Bake shared 1024px color, roughness, and normal maps across all 3 objects."""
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
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 760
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
        ("Key", (-1.5, -2.0, 1.8), 110.0),
        ("Fill", (1.6, -1.5, 1.2), 55.0),
        ("Rim", (0.0, 1.4, 1.5), 35.0),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 1.6
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.34)) - Vector(loc)).to_track_quat("-Z", "Y")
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

    # Side-by-side layout on Y=0 wall plane; each object's local origin is back-center Y=0
    p_besar = finalize_mesh_obj("wall_pigura_besar", build_pigura_besar(), mats, loc=(-0.44, 0.0, 0.34))
    p_kecil = finalize_mesh_obj("wall_pigura_kecil", build_pigura_kecil(), mats, loc=( 0.00, 0.0, 0.34))
    kal = finalize_mesh_obj("wall_kalender_1996", build_kalender_1996(), mats, loc=( 0.39, 0.0, 0.34))

    objs = [p_besar, p_kecil, kal]
    pack_shared_uvs(objs)

    print("\n=== PROP PIGURA & KALENDER 1996 VALIDATION ===")
    tot_tris = sum(validate_obj(o) for o in objs)
    print(f"  TOTAL TRIS = {tot_tris} (budget <= 2500)")
    assert tot_tris <= 2500, f"Total tris {tot_tris} exceeds 2500!"

    bake_shared_pbr(objs, "prop_pigura_kalender_1996", res=1024, samples=18)

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = p_besar
    glb_path = os.path.join(MESH_DIR, "prop_pigura_kalender_1996_high.glb")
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
    cam.location = Vector((0.68, -1.72, 0.56))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((-0.02, 0.0, 0.34)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 48.0
    prev_path = os.path.join(PREV_DIR, "01_hero_34.png")
    bpy.context.scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered preview -> {prev_path}")


if __name__ == "__main__":
    main()
