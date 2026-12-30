"""Shared deterministic botanical foliage & low-poly bark library for Desa Wening.

Follows .agents/skills/lowpoly-tree-generation/SKILL.md & docs/budgets.md:
- Generates 2x2 (1024x1024) RGBA open botanical leaf-spray atlases (zero magenta/key spill,
  RGB edge dilation into transparent pixels, 20-40% open-spray opaque coverage, visible
  twigs anchored cleanly at bottom-center attach points).
- Builds closed-solid 4-6 sided deterministic gnarled bark tubes with flared root skirts
  (underground -0.5 stud skirt so trees seat cleanly on slopes without floating bases).
- Builds V-folded cutout leaf-spray cards pinned to twig axes with smooth crown-proxy
  normals (never back-lit black undersides) and zero Z-fighting.
"""

import math
import os
import random
import numpy as np
import bpy
import bmesh
from mathutils import Vector

import kit_lib as kl

STUD = kl.STUD


def hex_rgb01(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0)


def _draw_capsule_sdf(gx, gy, p0, p1, r0, r1):
    """Exact vectorized 2D tapered capsule distance & along-t."""
    vx, vy = p1[0] - p0[0], p1[1] - p0[1]
    l2 = vx * vx + vy * vy + 1e-8
    t = np.clip(((gx - p0[0]) * vx + (gy - p0[1]) * vy) / l2, 0.0, 1.0)
    px, py = p0[0] + t * vx, p0[1] + t * vy
    dist = np.sqrt((gx - px) ** 2 + (gy - py) ** 2)
    rad = r0 + (r1 - r0) * t
    return dist - rad, t


def _draw_leaf(gx, gy, cx, cy, angle, length, width):
    """Vectorized lanceolate/ovate leaf SDF in normalized pixel coordinates."""
    ca, sa = math.cos(angle), math.sin(angle)
    dx, dy = gx - cx, gy - cy
    u = dx * ca + dy * sa         # along leaf axis (0 .. length)
    v = -dx * sa + dy * ca        # across leaf width
    un = u / max(length, 1e-4)
    # Tapered botanical ovate/lance profile: slim base -> belly at 0.38 -> pointed tip at 1.0
    profile = np.sin(np.clip(un, 0.0, 1.0) * math.pi) ** 0.72 * (1.0 - 0.18 * un)
    half_w = width * 0.5 * profile
    inside_u = (un >= 0.0) & (un <= 1.0)
    sdf = np.where(inside_u, np.abs(v) - half_w, 999.0)
    return sdf, un, v / max(width * 0.5, 1e-4)


def _dilate_rgba_edges(rgba: np.ndarray, iters: int = 8):
    """Copy nearest opaque RGB color into adjacent transparent pixels (0 halo mip bleeding!)."""
    out = rgba.copy()
    alpha = out[..., 3] > 0.1
    rgb = out[..., :3].copy()
    mask = alpha.copy()
    for _ in range(iters):
        new_mask = mask.copy()
        new_rgb = rgb.copy()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sy0, sy1 = max(0, -dy), rgb.shape[0] - max(0, dy)
            sx0, sx1 = max(0, -dx), rgb.shape[1] - max(0, dx)
            ty0, ty1 = max(0, dy), rgb.shape[0] - max(0, -dy)
            tx0, tx1 = max(0, dx), rgb.shape[1] - max(0, -dx)
            fill = (~new_mask[ty0:ty1, tx0:tx1]) & mask[sy0:sy1, sx0:sx1]
            if np.any(fill):
                dst_slice = new_rgb[ty0:ty1, tx0:tx1]
                src_slice = rgb[sy0:sy1, sx0:sx1]
                dst_slice[fill] = src_slice[fill]
                new_mask[ty0:ty1, tx0:tx1] |= fill
        rgb, mask = new_rgb, new_mask
    out[..., :3] = rgb
    return out


def generate_spray_atlas_pngs(species: str, out_dir: str, tex_size: int = 1024):
    """Generate crisp 2x2 botanical open-spray RGBA atlas + roughness + normal maps."""
    os.makedirs(out_dir, exist_ok=True)
    half = tex_size // 2
    atlas_rgba = np.zeros((tex_size, tex_size, 4), dtype=np.float32)
    atlas_nrm = np.zeros((tex_size, tex_size, 3), dtype=np.float32)
    atlas_nrm[..., 0] = 0.5; atlas_nrm[..., 1] = 0.5; atlas_nrm[..., 2] = 1.0
    atlas_rgh = np.full((tex_size, tex_size), 0.88, dtype=np.float32)

    gy_c, gx_c = np.mgrid[0:half, 0:half].astype(np.float32)

    palettes = {
        "banyan":  {"twig": "#3C3226", "leaf_a": "#2D4224", "leaf_b": "#3D582E", "vein": "#4E6A3B", "tip": "#4B6638"},
        "bamboo":  {"twig": "#495432", "leaf_a": "#354F27", "leaf_b": "#476634", "vein": "#5C7C42", "tip": "#5E7B44"},
        "kamboja": {"twig": "#595448", "leaf_a": "#364E29", "leaf_b": "#4B6937", "vein": "#68824E", "tip": "#D9D6C4"},
        "banana":  {"twig": "#4D6035", "leaf_a": "#385729", "leaf_b": "#4D7236", "vein": "#6A8946", "tip": "#5B5434"},
    }
    pal = palettes[species]
    c_twig = np.array(hex_rgb01(pal["twig"]), dtype=np.float32)
    c_la = np.array(hex_rgb01(pal["leaf_a"]), dtype=np.float32)
    c_lb = np.array(hex_rgb01(pal["leaf_b"]), dtype=np.float32)
    c_vein = np.array(hex_rgb01(pal["vein"]), dtype=np.float32)
    c_tip = np.array(hex_rgb01(pal["tip"]), dtype=np.float32)

    for cell_idx in range(4):
        rng = random.Random(101 + cell_idx * 37 + sum(ord(c) for c in species))
        cell_rgb = np.zeros((half, half, 3), dtype=np.float32)
        cell_a = np.zeros((half, half), dtype=np.float32)
        cell_nx = np.zeros((half, half), dtype=np.float32)
        cell_ny = np.zeros((half, half), dtype=np.float32)

        def paint_twig(p0, p1, r0, r1):
            nonlocal cell_a
            sdf, _ = _draw_capsule_sdf(gx_c, gy_c, p0, p1, r0, r1)
            m = np.clip(1.0 - sdf / 1.5, 0.0, 1.0)
            upd = m > cell_a
            cell_rgb[upd] = c_twig
            cell_a = np.maximum(cell_a, m)

        def paint_leaf(cx, cy, ang, ln, wd, shade_mix, is_blossom=False):
            sdf, un, vn = _draw_leaf(gx_c, gy_c, cx, cy, ang, ln, wd)
            m = np.clip(1.0 - sdf / 1.5, 0.0, 1.0)
            vis = m > 0.05
            if not np.any(vis):
                return
            base = c_tip if is_blossom else (c_la * (1.0 - shade_mix) + c_lb * shade_mix)
            # Midrib vein highlight + subtle edge shading
            vein_f = np.exp(-((vn * 4.5) ** 2)) * (1.0 - un * 0.45)
            col = base[None, None, :] * (0.86 + 0.14 * (1.0 - np.abs(vn[..., None]))) + c_vein[None, None, :] * (0.28 * vein_f[..., None])
            col = np.clip(col, 0.0, 1.0)
            # Apply over existing with crisp edge
            a_new = np.clip(m, 0.0, 1.0)
            cell_rgb[vis] = cell_rgb[vis] * (1.0 - a_new[vis, None]) + col[vis] * a_new[vis, None]
            cell_a[vis] = np.maximum(cell_a[vis], a_new[vis])
            cell_nx[vis] = -vn[vis] * 0.25 * math.sin(ang)
            cell_ny[vis] = vn[vis] * 0.25 * math.cos(ang)

        cx0 = half * 0.5
        if species == "banana":
            # Authentic Indonesian banana leaf: broad continuous paddle blade w/ 2-4 wind-split tears!
            p_pet = (cx0, 6.0)
            p_base = (cx0, half * 0.16)
            p_tip = (cx0 + rng.uniform(-12, 12), half * 0.93)
            paint_twig(p_pet, p_base, 7.5, 6.0)
            # Vectorized broad banana lamina spanning u in [0.15..0.93]
            dx, dy = p_tip[0] - p_base[0], p_tip[1] - p_base[1]
            ang = math.atan2(dy, dx)
            ln = math.hypot(dx, dy)
            sdf_b, un_b, vn_b = _draw_leaf(gx_c, gy_c, p_base[0], p_base[1], ang, ln, half * 0.52)
            m_b = np.clip(1.0 - sdf_b / 1.5, 0.0, 1.0)
            # Carve 3-4 realistic diagonal wind-split tears across the broad banana blade
            for sp_i in range(4):
                side = -1.0 if (sp_i % 2 == 0) else 1.0
                u_tear = rng.uniform(0.24, 0.78)
                v_tear = side * rng.uniform(0.06, 0.14) * half
                # Tear ribbon perpendicular-angled outward from midrib
                tear_w = rng.uniform(0.014, 0.028)
                u_band = np.abs(un_b - u_tear - side * vn_b * 0.06)
                in_tear = (u_band < tear_w) & (vn_b * side > 0.12)
                m_b = np.where(in_tear, 0.0, m_b)
            # Ribbed lateral vein pattern across blade
            lat_ribs = 0.5 + 0.5 * np.sin((un_b * 42.0 - np.abs(vn_b) * 4.5) * math.pi)
            shade = np.clip(0.84 + 0.16 * lat_ribs - 0.10 * np.abs(vn_b), 0.0, 1.0)
            midrib_mask = (np.abs(vn_b) < 0.045) & (un_b >= 0.0) & (un_b <= 0.95)
            col_b = (c_la * 0.35 + c_lb * 0.65)[None, None, :] * shade[..., None] + c_vein[None, None, :] * (0.22 * lat_ribs[..., None])
            col_b[midrib_mask] = c_vein * 1.08
            # Occasional dry brown leaf margin patch near edge/tip
            brown_edge = np.clip((np.abs(vn_b) - 0.85) * 4.0 + (un_b - 0.82) * 2.0, 0.0, 0.45)
            col_b = col_b * (1.0 - brown_edge[..., None]) + c_tip[None, None, :] * brown_edge[..., None]
            vis_b = m_b > 0.05
            cell_rgb[vis_b] = np.clip(col_b[vis_b], 0.0, 1.0)
            cell_a[vis_b] = np.maximum(cell_a[vis_b], m_b[vis_b])
            cell_nx[vis_b] = -vn_b[vis_b] * 0.30
            paint_twig(p_base, (p_tip[0], p_tip[1] * 0.92), 5.5, 1.5)
        elif species == "bamboo":
            # Feathery bamboo node-branchlet spray (~18-24% open coverage, clipped safe inside 512!)
            p_base = (cx0, 6.0)
            p_mid = (cx0 + rng.uniform(-16, 16), half * 0.42)
            p_top = (cx0 + rng.uniform(-24, 24), half * 0.78)
            paint_twig(p_base, p_mid, 3.6, 2.2)
            paint_twig(p_mid, p_top, 2.2, 1.1)
            for node_frac in (0.26, 0.48, 0.68, 0.86):
                nx = p_base[0] + (p_top[0] - p_base[0]) * node_frac
                ny = p_base[1] + (p_top[1] - p_base[1]) * node_frac
                for side in (-1.0, 1.0):
                    sub_ang = math.pi * 0.5 - side * rng.uniform(0.45, 0.95)
                    sub_len = half * rng.uniform(0.26, 0.36)
                    sx1 = min(half - 54.0, max(54.0, nx + math.cos(sub_ang) * sub_len))
                    sy1 = min(half - 64.0, ny + math.sin(sub_ang) * sub_len)
                    paint_twig((nx, ny), (sx1, sy1), 1.8, 0.8)
                    for lf in range(7):
                        t_l = 0.20 + 0.78 * (lf / 6.0)
                        lx = nx + (sx1 - nx) * t_l
                        ly = ny + (sy1 - ny) * t_l
                        lang = sub_ang + rng.uniform(-0.55, 0.55)
                        paint_leaf(lx, ly, lang, rng.uniform(56, 86), rng.uniform(13, 18), rng.random())
            for k in range(5):
                paint_leaf(p_top[0], p_top[1] - 8, math.pi * 0.5 + (k - 2.0) * 0.34, rng.uniform(54, 78), 14.0, rng.random())
        else:
            # Banyan or Kamboja open multi-twig botanical spray (kept inside cell margin so no clipped tips!)
            p_trunk = (cx0, 6.0)
            p_fork = (cx0 + rng.uniform(-12, 12), half * 0.28)
            paint_twig(p_trunk, p_fork, 4.8, 3.0)
            n_twigs = 6 if species == "banyan" else 4
            for t_i in range(n_twigs):
                ang_t = math.pi * 0.5 + (t_i - (n_twigs - 1) * 0.5) * (0.36 if species == "banyan" else 0.46) + rng.uniform(-0.08, 0.08)
                t_len = half * rng.uniform(0.42, 0.56)
                tx1 = min(half - 58.0, max(58.0, p_fork[0] + math.cos(ang_t) * t_len))
                ty1 = min(half - 62.0, p_fork[1] + math.sin(ang_t) * t_len)
                paint_twig(p_fork, (tx1, ty1), 2.5, 1.1)
                n_leaves = 10 if species == "banyan" else 7
                for l_i in range(n_leaves):
                    lt = (0.24 if species == "banyan" else 0.52) + (0.74 if species == "banyan" else 0.46) * (l_i / max(1, n_leaves - 1))
                    lx = p_fork[0] + (tx1 - p_fork[0]) * lt
                    ly = p_fork[1] + (ty1 - p_fork[1]) * lt
                    side = -1.0 if (l_i % 2 == 0) else 1.0
                    lang = ang_t + side * rng.uniform(0.45, 0.95)
                    l_len = rng.uniform(44, 62) if species == "banyan" else rng.uniform(58, 78)
                    l_wid = rng.uniform(26, 36) if species == "banyan" else rng.uniform(22, 30)
                    paint_leaf(lx, ly, lang, l_len, l_wid, rng.random())
                paint_leaf(tx1, ty1, ang_t + rng.uniform(-0.18, 0.18), 52 if species == "banyan" else 70, 26, rng.random())
                if species == "kamboja" and (cell_idx + t_i) % 2 == 0:
                    for p_i in range(5):
                        paint_leaf(tx1, ty1, p_i * (2.0 * math.pi / 5.0), 18.0, 12.0, 1.0, is_blossom=True)

        # Place cell into 2x2 atlas (row 0 = top, row 1 = bottom -> in UV v=0 is bottom!)
        row, col_i = cell_idx // 2, cell_idx % 2
        y0, x0 = row * half, col_i * half
        cell_rgba = np.dstack([cell_rgb, cell_a])
        cell_rgba = _dilate_rgba_edges(cell_rgba, iters=8)
        atlas_rgba[y0:y0 + half, x0:x0 + half] = cell_rgba
        atlas_nrm[y0:y0 + half, x0:x0 + half, 0] = 0.5 + cell_nx * 0.5
        atlas_nrm[y0:y0 + half, x0:x0 + half, 1] = 0.5 + cell_ny * 0.5
        atlas_rgh[y0:y0 + half, x0:x0 + half] = 0.85

    def save_img(name, arr_flat, cs, has_alpha):
        old = bpy.data.images.get(name)
        if old: bpy.data.images.remove(old)
        im = bpy.data.images.new(name, width=tex_size, height=tex_size, alpha=has_alpha)
        im.colorspace_settings.name = cs
        im.pixels.foreach_set(arr_flat)
        out_p = os.path.join(out_dir, f"{name}.png")
        im.filepath_raw = out_p
        im.file_format = "PNG"
        im.save()
        return out_p

    # Save color RGBA (straight RGBA -> clean open cutout sprays!)
    p_col = save_img(f"{species}_leaves_color", atlas_rgba.ravel(), "sRGB", True)
    rgh_rgba = np.dstack([atlas_rgh, atlas_rgh, atlas_rgh, np.ones_like(atlas_rgh)]).ravel()
    p_rgh = save_img(f"{species}_leaves_roughness", rgh_rgba, "Non-Color", False)
    nrm_rgba = np.dstack([atlas_nrm[..., 0], atlas_nrm[..., 1], atlas_nrm[..., 2], np.ones_like(atlas_rgh)]).ravel()
    p_nrm = save_img(f"{species}_leaves_normal", nrm_rgba, "Non-Color", False)
    return {"color": p_col, "roughness": p_rgh, "normal": p_nrm}


def make_cutout_leaf_material(name: str, tex_paths: dict):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def load_tx(p, cs):
        im = bpy.data.images.load(p); im.colorspace_settings.name = cs
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; return tx

    tc = load_tx(tex_paths["color"], "sRGB")
    tr = load_tx(tex_paths["roughness"], "Non-Color")
    tn = load_tx(tex_paths["normal"], "Non-Color")
    nrm = nt.nodes.new("ShaderNodeNormalMap")

    nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tc.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(tn.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])

    # Alpha clip / hashed cutout for clean non-sorted leaf sprays in Blender & glTF MASK!
    if hasattr(mat, "blend_method"):
        mat.blend_method = "CLIP"
    if hasattr(mat, "alpha_threshold"):
        mat.alpha_threshold = 0.42
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False
    return mat


def add_tapered_tube(bm, pts, radii, sides=6, flare_base=False, cap_top=True, bury_base=True, mat_index=0):
    """Build closed-solid low-poly tube (4-6 sides) with optional root flare & -0.5 stud soil skirt."""
    rings = []
    pt_vecs = [Vector(p) * STUD for p in pts]
    r_vals = list(radii)
    if flare_base and len(pt_vecs) >= 2:
        # Insert extra flared ground skirt at z=-0.5*STUD so roots seat into uneven terrain!
        base_dir = (pt_vecs[1] - pt_vecs[0]).normalized()
        p_skirt = pt_vecs[0] - base_dir * (0.55 * STUD)
        p_skirt.z = min(pt_vecs[0].z - 0.45 * STUD, -0.45 * STUD)
        pt_vecs = [p_skirt] + pt_vecs
        r_vals = [r_vals[0] * 1.45] + [r_vals[0] * 1.25] + r_vals[1:]

    for idx, (p, rad) in enumerate(zip(pt_vecs, r_vals)):
        if idx == 0:
            t = (pt_vecs[1] - pt_vecs[0]).normalized()
        elif idx == len(pt_vecs) - 1:
            t = (pt_vecs[-1] - pt_vecs[-2]).normalized()
        else:
            t = (pt_vecs[idx + 1] - pt_vecs[idx - 1]).normalized()
        ref = Vector((0, 1, 0)) if abs(t.y) < 0.85 else Vector((1, 0, 0))
        u = t.cross(ref).normalized()
        v = t.cross(u).normalized()
        ring = []
        for s in range(sides):
            a = 2.0 * math.pi * s / sides
            wob = 1.0 + (0.14 * math.sin(a * 3.0 + idx) if (flare_base and idx <= 2) else 0.0)
            ring.append(bm.verts.new(p + (u * math.cos(a) + v * math.sin(a)) * (rad * STUD * wob)))
        rings.append(ring)

    faces = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for s in range(sides):
            sn = (s + 1) % sides
            faces.append(bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]]))

    # Close base & tip cleanly (cone cap or flat cap tucked inside parent/ground)
    if bury_base:
        t0 = (pt_vecs[1] - pt_vecs[0]).normalized()
        apex_b = bm.verts.new(pt_vecs[0] + t0 * (r_vals[0] * 0.35 * STUD))
        for s in range(sides):
            sn = (s + 1) % sides
            faces.append(bm.faces.new([rings[0][sn], rings[0][s], apex_b]))
    else:
        faces.append(bm.faces.new(list(reversed(rings[0]))))

    if cap_top:
        tn = (pt_vecs[-1] - pt_vecs[-2]).normalized()
        apex_t = bm.verts.new(pt_vecs[-1] + tn * (r_vals[-1] * 0.9 * STUD))
        for s in range(sides):
            sn = (s + 1) % sides
            faces.append(bm.faces.new([rings[-1][s], rings[-1][sn], apex_t]))
    else:
        faces.append(bm.faces.new(rings[-1]))

    for f in faces:
        f.material_index = mat_index


def add_sprig_card(bm, uv_layer, attach_pt_s, dir_vec, length_s, width_s, fold=0.14, cell_idx=0, roll_rad=0.0):
    """Add a 2-quad V-folded botanical spray card rooted accurately at attach_pt_s (studs)."""
    d = dir_vec.normalized()
    ref = Vector((0, 0, 1)) if abs(d.z) < 0.88 else Vector((0, 1, 0))
    side = d.cross(ref).normalized()
    up_n = side.cross(d).normalized()
    # Apply axial roll
    cr, sr = math.cos(roll_rad), math.sin(roll_rad)
    s_rot = side * cr + up_n * sr
    u_rot = -side * sr + up_n * cr

    p0 = Vector(attach_pt_s) * STUD
    L = length_s * STUD
    W = width_s * 0.5 * STUD
    drop = u_rot * (-fold * W)

    # 6 vertices forming V-folded midrib + two angled wing quads!
    vb_m = bm.verts.new(p0)
    vb_l = bm.verts.new(p0 - s_rot * W + drop)
    vb_r = bm.verts.new(p0 + s_rot * W + drop)
    vt_m = bm.verts.new(p0 + d * L)
    vt_l = bm.verts.new(p0 + d * L - s_rot * W + drop)
    vt_r = bm.verts.new(p0 + d * L + s_rot * W + drop)

    f_l = bm.faces.new([vb_l, vb_m, vt_m, vt_l])
    f_r = bm.faces.new([vb_m, vb_r, vt_r, vt_m])

    # UV cell coordinates (row 0 is bottom in Blender UV, row 1 is top; in generate_spray_atlas_pngs row 0=bot!)
    row, col = cell_idx // 2, cell_idx % 2
    u0, u1 = col * 0.5 + 0.01, (col + 1) * 0.5 - 0.01
    v0, v1 = row * 0.5 + 0.01, (row + 1) * 0.5 - 0.01
    um = (u0 + u1) * 0.5

    uv_l = [(u0, v0), (um, v0), (um, v1), (u0, v1)]
    uv_r = [(um, v0), (u1, v0), (u1, v1), (um, v1)]
    for lp, uv in zip(f_l.loops, uv_l):
        lp[uv_layer].uv = uv
    for lp, uv in zip(f_r.loops, uv_r):
        lp[uv_layer].uv = uv


def add_arched_frond_card(bm, uv_layer, attach_pt_s, dir_xy, tilt_deg, droop_deg, length_s, width_s, segs=4, fold=0.22, cell_idx=0):
    """Multi-segment arched V-fold banana/palm frond anchored on stem axis."""
    h_dir = Vector((dir_xy[0], dir_xy[1], 0.0)).normalized()
    side = Vector((-h_dir.y, h_dir.x, 0.0))
    p_cur = Vector(attach_pt_s) * STUD
    ds = (length_s * STUD) / segs
    W = width_s * 0.5 * STUD
    row, col = cell_idx // 2, cell_idx % 2
    u0, u1 = col * 0.5 + 0.01, (col + 1) * 0.5 - 0.01
    v0, v1 = row * 0.5 + 0.01, (row + 1) * 0.5 - 0.01
    um = (u0 + u1) * 0.5

    ring_verts = []
    for k in range(segs + 1):
        s_frac = k / segs
        pitch = math.radians(tilt_deg - droop_deg * (s_frac ** 1.45))
        if k > 0:
            step_dir = h_dir * math.cos(pitch) + Vector((0, 0, math.sin(pitch)))
            p_cur = p_cur + step_dir * ds
        drop_z = -fold * W * (0.4 + 0.6 * math.sin(s_frac * math.pi))
        w_cur = W * (0.65 + 0.35 * math.sin(s_frac * math.pi * 0.85 + 0.2))
        vm = bm.verts.new(p_cur)
        vl = bm.verts.new(p_cur - side * w_cur + Vector((0, 0, drop_z)))
        vr = bm.verts.new(p_cur + side * w_cur + Vector((0, 0, drop_z)))
        ring_verts.append((vl, vm, vr, v0 + (v1 - v0) * s_frac))

    for k in range(segs):
        vl0, vm0, vr0, va = ring_verts[k]
        vl1, vm1, vr1, vb = ring_verts[k + 1]
        fl = bm.faces.new([vl0, vm0, vm1, vl1])
        fr = bm.faces.new([vm0, vr0, vr1, vm1])
        for lp, uv in zip(fl.loops, [(u0, va), (um, va), (um, vb), (u0, vb)]):
            lp[uv_layer].uv = uv
        for lp, uv in zip(fr.loops, [(um, va), (u1, va), (u1, vb), (um, vb)]):
            lp[uv_layer].uv = uv
