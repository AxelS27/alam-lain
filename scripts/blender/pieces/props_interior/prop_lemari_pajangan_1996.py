r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #14: Lemari Pajangan Kaca 2-Pintu Jati 1996.

1996 Javanese walnut-teak living-room glass display cabinet:
  - Dimensions: 1.040 m W x 0.420 m D x 1.680 m H (pure meters; 1 Roblox stud = 0.28 m)
  - Palette: Dark=#3A261B, Mid=#563B2C, Lite=#684633, Tarnished Brass=#8C7244, Vintage Glass=#CFD8D4

Separated Interactive MeshParts in build/meshes/prop_lemari_pajangan_1996_high.glb:
  1. pajangan_body     — Hollow walnut-teak shell w/ flared Javanese feet, plinth, top cornice,
                         solid plank back, 3 interior display shelves (for books/ceramics/clues),
                         and 2-bay lower drawer compartment.
  2. pajangan_door_L   — Tall left hinged framed-glass door (origin on outer left vertical hinge edge).
  3. pajangan_door_R   — Tall right hinged framed-glass door (origin on outer right vertical hinge edge).
  4. pajangan_drawer_L — Hollow sliding bottom-left drawer w/ brass knob (slides along -Y).
  5. pajangan_drawer_R — Hollow sliding bottom-right drawer w/ brass knob (slides along -Y).

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_lemari_pajangan_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_lemari_pajangan_1996")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "prop_lemari_pajangan_1996_master.blend")

# =============================================================================
# DIMENSIONS (meters)
# =============================================================================
BW = 1.040
BH = BW * 0.5          # 0.520
BD = 0.420
DY = BD * 0.5          # 0.210 (back = +DY, front = -DY)
H_TOT = 1.680

Z_LEG_TOP = 0.095
Z_PLINTH_TOP = 0.130
Z_DRAWER_FLOOR_TOP = 0.154
Z_DRAWER_BAY_TOP = 0.336
Z_DISPLAY_FLOOR_TOP = 0.366
Z_DOOR_TOP = 1.594
Z_FRIEZE_TOP = 1.636
GAP = 0.0025


# =============================================================================
# GEOMETRY HELPERS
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
        bmesh.ops.bevel(bm, geom=edges, offset=bevel_m, segments=1, affect="EDGES", clamp_overlap=True)


def cyl_m(bm, cx, cy, cz, rad, height, segs=10, axis="Z", mat_idx=1):
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=rad, radius2=rad, depth=height
    )
    rot = (0.0, math.pi * 0.5, 0.0) if axis == "X" else ((math.pi * 0.5, 0.0, 0.0) if axis == "Y" else (0.0, 0.0, 0.0))
    rm = Euler(rot, "XYZ").to_matrix()
    for v in ret["verts"]:
        v.co = (rm @ v.co) + Vector((cx, cy, cz))
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = mat_idx


def add_flared_javanese_foot(bm, cx, cy, sx, sy, z0, z1, mat_idx=0):
    """Tapered Javanese foot with subtle outward splay at the base."""
    htw, htd = 0.036, 0.036
    hbw, hbd = 0.024, 0.024
    splay_x = sx * 0.010
    splay_y = sy * 0.010
    tv = [
        bm.verts.new(Vector((cx - htw, cy - htd, z1))),
        bm.verts.new(Vector((cx + htw, cy - htd, z1))),
        bm.verts.new(Vector((cx + htw, cy + htd, z1))),
        bm.verts.new(Vector((cx - htw, cy + htd, z1))),
    ]
    bv = [
        bm.verts.new(Vector((cx + splay_x - hbw, cy + splay_y - hbd, z0))),
        bm.verts.new(Vector((cx + splay_x + hbw, cy + splay_y - hbd, z0))),
        bm.verts.new(Vector((cx + splay_x + hbw, cy + splay_y + hbd, z0))),
        bm.verts.new(Vector((cx + splay_x - hbw, cy + splay_y + hbd, z0))),
    ]
    faces = [
        (tv[0], tv[1], tv[2], tv[3]),
        (bv[3], bv[2], bv[1], bv[0]),
        (tv[0], bv[0], bv[1], tv[1]),
        (tv[1], bv[1], bv[2], tv[2]),
        (tv[2], bv[2], bv[3], tv[3]),
        (tv[3], bv[3], bv[0], tv[0]),
    ]
    created = []
    for fv in faces:
        f = bm.faces.new(fv)
        f.material_index = mat_idx
        created.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_brass_pull_handle(bm, cx, y_face, cz, mat_idx=1):
    cyl_m(bm, cx, y_face - 0.011, cz + 0.034, 0.0055, 0.022, segs=8, axis="Y", mat_idx=mat_idx)
    cyl_m(bm, cx, y_face - 0.011, cz - 0.034, 0.0055, 0.022, segs=8, axis="Y", mat_idx=mat_idx)
    cyl_m(bm, cx, y_face - 0.022, cz, 0.006, 0.082, segs=8, axis="Z", mat_idx=mat_idx)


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
# MATERIALS (1996 Javanese Walnut-Teak + Tarnished Brass + Vintage Glass)
# =============================================================================
def make_teak_material():
    m = bpy.data.materials.new("pajangan_teak_1996")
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
    mp.inputs["Scale"].default_value = (11.0, 11.0, 3.2)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 12.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.68

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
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
    ao.inputs["Distance"].default_value = 0.10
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


def make_brass_material():
    m = bpy.data.materials.new("pajangan_brass_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#8C7244")
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#8C7244")
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.44
    return m


def make_glass_material():
    m = bpy.data.materials.new("pajangan_glass_1996")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#CFD8D4")
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#CFD8D4")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.08
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = 0.25
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    return m


def finalize_part(name, bm, mats, origin_world=(0.0, 0.0, 0.0)):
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


# =============================================================================
# BUILD LEMARI PAJANGAN KACA 2-PINTU JATI 1996 (5 INTERACTIVE MESHPARTS)
# =============================================================================
def build_lemari_pajangan():
    kl.reset_scene()
    teak_mat = make_teak_material()
    brass_mat = make_brass_material()
    glass_mat = make_glass_material()
    mats_solid = [teak_mat, brass_mat]
    mats_glass = [teak_mat, brass_mat, glass_mat]

    # -------------------------------------------------------------------------
    # 1. PAJANGAN BODY (Hollow Shell + Flared Feet + 3 Display Shelves + Lower Drawer Bay)
    # -------------------------------------------------------------------------
    bm_body = bmesh.new()
    wall_t = 0.036

    # 4 Flared Javanese Corner Feet (Z: 0 -> 0.095m) + lower apron rails
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            add_flared_javanese_foot(
                bm_body, sx * (BH - 0.042), sy * (DY - 0.042), sx, sy, 0.0, Z_LEG_TOP, 0
            )
    box_m(bm_body, -BH + 0.072, BH - 0.072, -DY + 0.014, -DY + 0.046, 0.046, Z_LEG_TOP - GAP, bevel_m=0.002, mat_idx=0)
    box_m(bm_body, -BH + 0.072, BH - 0.072,  DY - 0.046,  DY - 0.014, 0.046, Z_LEG_TOP - GAP, bevel_m=0.002, mat_idx=0)
    for sx in (-1.0, 1.0):
        x0, x1 = (BH - 0.046, BH - 0.014) if sx > 0 else (-BH + 0.014, -BH + 0.046)
        box_m(bm_body, x0, x1, -DY + 0.072, DY - 0.072, 0.046, Z_LEG_TOP - GAP, bevel_m=0.002, mat_idx=0)

    # Lower base plinth molding (Z: 0.095 -> 0.130m; flush at back)
    box_m(bm_body, -BH - 0.014, BH + 0.014, -DY - 0.014, DY, Z_LEG_TOP, Z_PLINTH_TOP, bevel_m=0.003, mat_idx=0)

    # Lower drawer compartment floor (Z: 0.1325 -> 0.154m)
    box_m(bm_body, -BH + wall_t, BH - wall_t, -DY + 0.004, DY - 0.026, Z_PLINTH_TOP + GAP, Z_DRAWER_FLOOR_TOP, bevel_m=0.002, mat_idx=0)

    # Center vertical partition dividing the 2 bottom drawers
    box_m(bm_body, -0.016, 0.016, -DY - 0.002, DY - 0.026, Z_DRAWER_FLOOR_TOP + GAP, Z_DRAWER_BAY_TOP - GAP, bevel_m=0.002, mat_idx=0)

    # Display compartment floor / divider above drawers (Z: 0.336 -> 0.366m)
    box_m(bm_body, -BH + wall_t + GAP, BH - wall_t - GAP, -DY - 0.006, DY - 0.026, Z_DRAWER_BAY_TOP, Z_DISPLAY_FLOOR_TOP, bevel_m=0.003, mat_idx=0)

    # Solid plank back wall (4 vertical planks, Z_PLINTH_TOP -> Z_FRIEZE_TOP)
    pw = (BW - wall_t * 2) / 4.0
    for i in range(4):
        px0 = -BH + wall_t + i * pw + 0.002
        px1 = -BH + wall_t + (i + 1) * pw - 0.002
        box_m(bm_body, px0, px1, DY - 0.024, DY, Z_PLINTH_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)

    # Full-height side walls + raised side frame stiles/rails + front outer stiles
    for sx in (-1.0, 1.0):
        ix0, ix1 = (BH - wall_t, BH - 0.008) if sx > 0 else (-BH + 0.008, -BH + wall_t)
        box_m(bm_body, ix0, ix1, -DY, DY, Z_PLINTH_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)
        # Raised side frame stiles & rails
        ox0, ox1 = (BH - 0.007, BH + 0.004) if sx > 0 else (-BH - 0.004, -BH + 0.007)
        box_m(bm_body, ox0, ox1, -DY, -DY + 0.052, Z_PLINTH_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)
        box_m(bm_body, ox0, ox1, DY - 0.052, DY, Z_PLINTH_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)
        box_m(bm_body, ox0, ox1, -DY + 0.054, DY - 0.054, Z_PLINTH_TOP + GAP, Z_PLINTH_TOP + 0.054, bevel_m=0.002, mat_idx=0)
        box_m(bm_body, ox0, ox1, -DY + 0.054, DY - 0.054, Z_FRIEZE_TOP - 0.054, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)
        # Front vertical outer stiles flanking drawers & tall glass doors
        fx0, fx1 = (BH - 0.050, BH) if sx > 0 else (-BH, -BH + 0.050)
        box_m(bm_body, fx0, fx1, -DY - 0.002, -DY + 0.036, Z_PLINTH_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)

    # 3 Interior display shelves (evenly spaced for books/ceramics/clues)
    for sz in (0.672, 0.980, 1.288):
        box_m(bm_body, -BH + wall_t + GAP, BH - wall_t - GAP, -DY + 0.040, DY - 0.026, sz, sz + 0.024, bevel_m=0.002, mat_idx=0)

    # Upper frieze trim + thick beveled overhanging top cornice (flush at back)
    box_m(bm_body, -BH - 0.010, BH + 0.010, -DY - 0.010, DY, Z_DOOR_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.002, mat_idx=0)
    box_m(bm_body, -BH - 0.026, BH + 0.026, -DY - 0.024, DY, Z_FRIEZE_TOP + GAP, H_TOT, bevel_m=0.004, mat_idx=0)

    # -------------------------------------------------------------------------
    # 2 & 3. HOLLOW SLIDING BOTTOM DRAWERS (pajangan_drawer_L / _R)
    # -------------------------------------------------------------------------
    def build_bottom_drawer(dx0, dx1):
        bm_dw = bmesh.new()
        cx_dw = (dx0 + dx1) * 0.5
        cz_dw = (Z_DRAWER_FLOOR_TOP + Z_DRAWER_BAY_TOP) * 0.5
        # Beveled front face plate + brass knob
        box_m(bm_dw, dx0, dx1, -DY - 0.014, -DY + 0.014, Z_DRAWER_FLOOR_TOP + 0.005, Z_DRAWER_BAY_TOP - 0.005, bevel_m=0.003, mat_idx=0)
        cyl_m(bm_dw, cx_dw, -DY - 0.025, cz_dw, 0.015, 0.020, segs=10, axis="Y", mat_idx=1)
        # Hollow 4-sided wooden drawer box (bottom, left, right, back)
        ix0, ix1 = dx0 + 0.008, dx1 - 0.008
        iy0, iy1 = -DY + 0.016, DY - 0.040
        iz0, iz1 = Z_DRAWER_FLOOR_TOP + 0.010, Z_DRAWER_BAY_TOP - 0.014
        box_m(bm_dw, ix0, ix1, iy0, iy1, iz0, iz0 + 0.013, bevel_m=0.002, mat_idx=0)
        box_m(bm_dw, ix0, ix0 + 0.014, iy0, iy1, iz0 + 0.015, iz1, bevel_m=0.002, mat_idx=0)
        box_m(bm_dw, ix1 - 0.014, ix1, iy0, iy1, iz0 + 0.015, iz1, bevel_m=0.002, mat_idx=0)
        box_m(bm_dw, ix0 + 0.016, ix1 - 0.016, iy1 - 0.014, iy1, iz0 + 0.015, iz1, bevel_m=0.002, mat_idx=0)
        return bm_dw

    bm_dw_l = build_bottom_drawer(-BH + 0.053, -0.019)
    bm_dw_r = build_bottom_drawer(0.019, BH - 0.053)

    # -------------------------------------------------------------------------
    # 4 & 5. TALL HINGED FRAMED-GLASS DOORS (pajangan_door_L / pajangan_door_R)
    # -------------------------------------------------------------------------
    door_w = BH - 0.050  # 0.470 m
    door_h = Z_DOOR_TOP - Z_DISPLAY_FLOOR_TOP - 0.004  # 1.224 m
    dt = 0.026
    sw = 0.052
    muntin_z1 = door_h * 0.333
    muntin_z2 = door_h * 0.667

    def build_glass_door(is_left):
        bm_gd = bmesh.new()
        bm_gl = bmesh.new()
        if is_left:
            x0, x1 = 0.002, door_w - 0.002
            hx, px = 0.0, door_w - 0.030
        else:
            x0, x1 = -door_w + 0.002, -0.002
            hx, px = 0.0, -door_w + 0.030
        # Wooden stiles & top/bottom rails (open hollow frame!)
        box_m(bm_gd, x0, x0 + sw, -dt * 0.5, dt * 0.5, 0.002, door_h, bevel_m=0.002, mat_idx=0)
        box_m(bm_gd, x1 - sw, x1, -dt * 0.5, dt * 0.5, 0.002, door_h, bevel_m=0.002, mat_idx=0)
        box_m(bm_gd, x0 + sw + GAP, x1 - sw - GAP, -dt * 0.5, dt * 0.5, 0.002, 0.056, bevel_m=0.002, mat_idx=0)
        box_m(bm_gd, x0 + sw + GAP, x1 - sw - GAP, -dt * 0.5, dt * 0.5, door_h - 0.056, door_h, bevel_m=0.002, mat_idx=0)
        # Two horizontal wooden muntin bars (3-pane vertical division)
        for mz in (muntin_z1, muntin_z2):
            box_m(bm_gd, x0 + sw + GAP, x1 - sw - GAP, -dt * 0.42, dt * 0.42, mz - 0.013, mz + 0.013, bevel_m=0.002, mat_idx=0)
        # Three separate translucent glass panes (exported as pajangan_glass_L / _R for real Roblox Glass Transparency!)
        box_m(bm_gl, x0 + sw - 0.003, x1 - sw + 0.003, -0.004, 0.004, 0.054, muntin_z1 - 0.011, bevel_m=0.0, mat_idx=0)
        box_m(bm_gl, x0 + sw - 0.003, x1 - sw + 0.003, -0.004, 0.004, muntin_z1 + 0.011, muntin_z2 - 0.011, bevel_m=0.0, mat_idx=0)
        box_m(bm_gl, x0 + sw - 0.003, x1 - sw + 0.003, -0.004, 0.004, muntin_z2 + 0.011, door_h - 0.054, bevel_m=0.0, mat_idx=0)
        # 3 Brass barrel hinges along hinge axis X=0
        for hz in (0.120, door_h * 0.50, door_h - 0.120):
            cyl_m(bm_gd, hx, -dt * 0.5 - 0.004, hz, 0.007, 0.048, segs=8, axis="Z", mat_idx=1)
        # Tarnished brass pull handle
        add_brass_pull_handle(bm_gd, px, -dt * 0.5, door_h * 0.46, mat_idx=1)
        return bm_gd, bm_gl

    bm_dl, bm_gl_l = build_glass_door(is_left=True)
    bm_dr, bm_gl_r = build_glass_door(is_left=False)

    obj_body = finalize_part("pajangan_body", bm_body, mats_solid, (0.0, 0.0, 0.0))
    obj_dw_l = finalize_part("pajangan_drawer_L", bm_dw_l, mats_solid, (0.0, 0.0, 0.0))
    obj_dw_r = finalize_part("pajangan_drawer_R", bm_dw_r, mats_solid, (0.0, 0.0, 0.0))
    obj_dl = finalize_part("pajangan_door_L", bm_dl, mats_solid, (-BH + 0.050, -DY + 0.008, Z_DISPLAY_FLOOR_TOP))
    obj_dr = finalize_part("pajangan_door_R", bm_dr, mats_solid, (+BH - 0.050, -DY + 0.008, Z_DISPLAY_FLOOR_TOP))
    obj_gl_l = finalize_part("pajangan_glass_L", bm_gl_l, [glass_mat], (-BH + 0.050, -DY + 0.008, Z_DISPLAY_FLOOR_TOP))
    obj_gl_r = finalize_part("pajangan_glass_R", bm_gl_r, [glass_mat], (+BH - 0.050, -DY + 0.008, Z_DISPLAY_FLOOR_TOP))
    parts = [obj_body, obj_dw_l, obj_dw_r, obj_dl, obj_dr]

    # Shared non-overlapping Smart UV pack into 1 atlas for all 5 parts
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts + [obj_gl_l, obj_gl_r]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_body
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")

    print("\n=== PROP LEMARI PAJANGAN 1996 VALIDATION ===")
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
        tot += tr
        print(f"  [PASS] {o.name:18s} | tris={tr:4d} | islands={isl:2d} | non_man={nm} | inv_isl={inv} | uv={len(o.data.uv_layers)>0}")
        assert nm == 0 and inv == 0
    print(f"TOTAL TRIS across 5 MeshParts: {tot}")
    assert tot <= 4500, f"Total tris {tot} exceeds 4500 cap!"

    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(PREV_DIR)

    col_p, rough_p, norm_p = bake_shared_pbr(parts, res=1024, samples=18)
    baked_mat = build_baked_material(col_p, rough_p, norm_p)

    for o in parts:
        has_glass = any(f.material_index == 2 for f in o.data.polygons)
        if has_glass:
            for f in o.data.polygons:
                f.material_index = 1 if f.material_index == 2 else 0
            o.data.materials.clear()
            o.data.materials.append(baked_mat)
            o.data.materials.append(glass_mat)
        else:
            for f in o.data.polygons:
                f.material_index = 0
            o.data.materials.clear()
            o.data.materials.append(baked_mat)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts + [obj_gl_l, obj_gl_r]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_body
    glb_path = os.path.join(MESH_DIR, "prop_lemari_pajangan_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path, export_format="GLB", use_selection=True,
        export_apply=False, export_materials="EXPORT",
    )
    print(f"Exported Roblox-ready GLB -> {glb_path}")
    render_verification(obj_dl, obj_dr, obj_dw_l, obj_dw_r)


def bake_shared_pbr(parts, res=1024, samples=18):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 10

    def _bake(suffix, btype, cs, pfilter=None):
        img_name = f"prop_lemari_pajangan_1996_{suffix}"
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
    m = bpy.data.materials.new("prop_lemari_pajangan_1996_baked")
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


def render_verification(obj_dl, obj_dr, obj_dw_l, obj_dw_r):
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

    center = Vector((0.0, 0.0, 0.84))
    for name, loc, energy in [("Key", (-2.2, -3.0, 2.8), 140.0), ("Fill", (2.6, -2.0, 1.8), 75.0), ("Back", (0.0, 3.0, 2.2), 60.0)]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 2.4
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (center - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)

    cam_d = bpy.data.cameras.new("VerifyCam")
    cam = bpy.data.objects.new("VerifyCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # 1. Closed 3/4 Hero Preview
    cam.location = Vector((1.70, -2.40, 1.25))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (center - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 45.0
    out_closed = os.path.join(PREV_DIR, "01_closed_hero.png")
    scene.render.filepath = out_closed
    bpy.ops.render.render(write_still=True)
    print(f"Rendered closed hero preview -> {out_closed}")

    # 2. Interactive Open Preview (1 door ajar & 1 drawer open to verify pivot origins & interior)
    obj_dl.rotation_euler = (0.0, 0.0, math.radians(-85.0))
    obj_dw_r.location = Vector((0.0, -0.22, 0.0))
    cam.location = Vector((1.80, -2.50, 1.28))
    cam.rotation_quaternion = (center - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 45.0
    out_open = os.path.join(PREV_DIR, "02_interactive_open.png")
    scene.render.filepath = out_open
    bpy.ops.render.render(write_still=True)
    print(f"Rendered interactive open preview -> {out_open}")

    # Restore closed state
    obj_dl.rotation_euler = (0.0, 0.0, 0.0)
    obj_dr.rotation_euler = (0.0, 0.0, 0.0)
    obj_dw_l.location = Vector((0.0, 0.0, 0.0))
    obj_dw_r.location = Vector((0.0, 0.0, 0.0))


if __name__ == "__main__":
    build_lemari_pajangan()
