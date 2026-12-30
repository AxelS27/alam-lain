"""
mobil_wagon_1996.py — V2 Realistic 1996 4-Seat Indonesian Station Wagon
(Kijang Super / 1992-1995 era, unbranded, right-hand drive, 4 seats).

Features:
- Contoured tumblehome bodywork (X = +/-0.80 sill -> +/-0.855 waist -> +/-0.70 roof)
- 16-segment smooth wheel arches + 3D arched fender flares + 4 rubber mudflaps
- Multi-station beveled sloping hood, crowned roof, black rubber window gaskets
- Recessed door seam lines, horizontal body rub strip, contoured wrap-around bumpers
- 36-segment smooth-shaded tires with 3D shoulder tread lugs + deep-dished 10-hole steel rims
- Contoured 4-seat RHD interior visible through truly transparent glass (Alpha = 0.24)
- True-albedo Emission bake + Cycles AO bake composited into color.png and packed into orm.png
- Directional +Y-stretched tire-spray mud splatter behind wheel arches & lower sills
- 10 separated rig-ready MeshParts with exact axle & steering pivots preserved (export_apply=False)
- Zero brand logos, emblems, or license-plate text (Roblox moderation safe).
"""

import json
import math
import os
import sys
import numpy as np
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if os.path.join(REPO_ROOT, "scripts", "blender") not in sys.path:
    sys.path.insert(0, os.path.join(REPO_ROOT, "scripts", "blender"))

OUT_BLEND = os.path.join(REPO_ROOT, "build", "blend", "mobil_wagon_1996.blend")
OUT_GLB = os.path.join(REPO_ROOT, "build", "meshes", "mobil_wagon_1996_high.glb")
OUT_META = os.path.join(REPO_ROOT, "build", "meshes", "mobil_wagon_1996_high.meta.json")
TEX_DIR = os.path.join(REPO_ROOT, "build", "textures")

# Vehicle dimensions (1 Blender unit = 1m, Front = -Y, Up = +Z, Right = +X)
WHEEL_RADIUS = 0.34
WHEEL_WIDTH = 0.21
WHEEL_FL_POS = Vector((-0.78, -1.35, WHEEL_RADIUS))
WHEEL_FR_POS = Vector((0.78, -1.35, WHEEL_RADIUS))
WHEEL_RL_POS = Vector((-0.78, 1.35, WHEEL_RADIUS))
WHEEL_RR_POS = Vector((0.78, 1.35, WHEEL_RADIUS))
# Note: glTF -> Roblox mirrors X relative to -Z forward, so X = -0.40 in Blender becomes Right-Hand Drive (+X) in Roblox!
STEER_PIVOT = Vector((-0.40, -0.52, 0.94))

BAKE_RES = 1024


def srgb_to_linear(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_to_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    r = srgb_to_linear(int(h[0:2], 16) / 255.0)
    g = srgb_to_linear(int(h[2:4], 16) / 255.0)
    b = srgb_to_linear(int(h[4:6], 16) / 255.0)
    return (r, g, b, alpha)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def ensure_dirs():
    for d in [
        os.path.dirname(OUT_BLEND),
        os.path.dirname(OUT_GLB),
        TEX_DIR,
    ]:
        os.makedirs(d, exist_ok=True)


# ---------------------------------------------------------------------------
# Procedural Materials (for Cycles baking + Blender preview)
# ---------------------------------------------------------------------------

def make_paint_material(name="Mat_WagonPaint"):
    """Weathered 1996 olive-slate green paint with directional +Y tire-spray mud."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # World coordinates so fenders & separated hinged doors share seamless mud height!
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    # Base paint color variation (olive-slate #49574B to #5A6A5B)
    noise_paint = nt.nodes.new("ShaderNodeTexNoise")
    noise_paint.inputs["Scale"].default_value = 3.5
    noise_paint.inputs["Detail"].default_value = 6.0
    noise_paint.inputs["Roughness"].default_value = 0.65
    nt.links.new(geom.outputs["Position"], noise_paint.inputs["Vector"])

    paint_ramp = nt.nodes.new("ShaderNodeValToRGB")
    paint_ramp.color_ramp.elements[0].position = 0.25
    paint_ramp.color_ramp.elements[0].color = hex_to_rgba("#3D4A3F")
    paint_ramp.color_ramp.elements[1].position = 0.78
    paint_ramp.color_ramp.elements[1].color = hex_to_rgba("#59695B")
    nt.links.new(noise_paint.outputs["Fac"], paint_ramp.inputs["Fac"])

    # Directional +Y-stretched mud splatter noise (tire spray along lower sills & behind arches)
    mapping_mud = nt.nodes.new("ShaderNodeMapping")
    mapping_mud.inputs["Scale"].default_value = (1.8, 0.45, 2.8)  # stretched along Y
    nt.links.new(geom.outputs["Position"], mapping_mud.inputs["Vector"])

    noise_mud = nt.nodes.new("ShaderNodeTexNoise")
    noise_mud.inputs["Scale"].default_value = 7.5
    noise_mud.inputs["Detail"].default_value = 10.0
    noise_mud.inputs["Roughness"].default_value = 0.78
    nt.links.new(mapping_mud.outputs["Vector"], noise_mud.inputs["Vector"])

    # Height mask: strong mud below Z = 0.62, tapering out by Z = 0.88
    z_map = nt.nodes.new("ShaderNodeMapRange")
    z_map.clamp = True
    z_map.inputs["From Min"].default_value = 0.30
    z_map.inputs["From Max"].default_value = 0.86
    z_map.inputs["To Min"].default_value = 1.0
    z_map.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], z_map.inputs["Value"])

    mud_mult = nt.nodes.new("ShaderNodeMath")
    mud_mult.operation = "MULTIPLY"
    nt.links.new(z_map.outputs["Result"], mud_mult.inputs[0])
    nt.links.new(noise_mud.outputs["Fac"], mud_mult.inputs[1])

    mud_mask = nt.nodes.new("ShaderNodeMapRange")
    mud_mask.clamp = True
    mud_mask.inputs["From Min"].default_value = 0.22
    mud_mask.inputs["From Max"].default_value = 0.56
    mud_mask.inputs["To Min"].default_value = 0.0
    mud_mask.inputs["To Max"].default_value = 0.88
    nt.links.new(mud_mult.outputs["Value"], mud_mask.inputs["Value"])

    # Mud color (#5C4936 dried Javanese red-brown clay/mud)
    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs[7].default_value = hex_to_rgba("#5A4735")
    nt.links.new(mud_mask.outputs["Result"], mix_col.inputs["Factor"])
    nt.links.new(paint_ramp.outputs["Color"], mix_col.inputs[6])
    nt.links.new(mix_col.outputs[2], bsdf.inputs["Base Color"])

    # Roughness: semi-matte worn paint (0.58) -> dry rough mud (0.94)
    mix_rough = nt.nodes.new("ShaderNodeMix")
    mix_rough.data_type = "FLOAT"
    mix_rough.inputs[2].default_value = 0.56
    mix_rough.inputs[3].default_value = 0.94
    nt.links.new(mud_mask.outputs["Result"], mix_rough.inputs["Factor"])
    nt.links.new(mix_rough.outputs[0], bsdf.inputs["Roughness"])

    # Subtle metallic sheen on paint (0.12), zero on mud
    mix_met = nt.nodes.new("ShaderNodeMix")
    mix_met.data_type = "FLOAT"
    mix_met.inputs[2].default_value = 0.14
    mix_met.inputs[3].default_value = 0.0
    nt.links.new(mud_mask.outputs["Result"], mix_met.inputs["Factor"])
    nt.links.new(mix_met.outputs[0], bsdf.inputs["Metallic"])

    # Micro-bump for mud grit & paint orange-peel
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(mud_mult.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def make_solid_material(name, hex_col, roughness=0.75, metallic=0.0, bump_strength=0.06):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    base = hex_to_rgba(hex_col)
    darker = (base[0] * 0.82, base[1] * 0.82, base[2] * 0.82, 1.0)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = darker
    mix.inputs[7].default_value = base
    nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    if bump_strength > 0.0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.002
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def make_glass_material(name="Mat_WagonGlass"):
    """Truly transparent automotive glass so the 4-seat RHD interior is clearly visible."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    bsdf.inputs["Base Color"].default_value = hex_to_rgba("#9DB4B8")
    bsdf.inputs["Roughness"].default_value = 0.08
    bsdf.inputs["IOR"].default_value = 1.48
    bsdf.inputs["Alpha"].default_value = 0.24
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.65
    return mat


def build_materials():
    return {
        "paint": make_paint_material("Mat_WagonPaint"),
        "trim": make_solid_material("Mat_BlackTrim", "#151719", roughness=0.78, metallic=0.04, bump_strength=0.08),
        "rubber": make_solid_material("Mat_TireRubber", "#131416", roughness=0.88, metallic=0.0, bump_strength=0.14),
        "steel": make_solid_material("Mat_SteelRim", "#B4BABE", roughness=0.34, metallic=0.72, bump_strength=0.04),
        "chrome": make_solid_material("Mat_DullChrome", "#B8BEC2", roughness=0.28, metallic=0.82, bump_strength=0.02),
        "underbody": make_solid_material("Mat_Underbody", "#2B2622", roughness=0.92, metallic=0.12, bump_strength=0.12),
        "headlight": make_solid_material("Mat_Headlight", "#DCE3DC", roughness=0.14, metallic=0.10, bump_strength=0.02),
        "amber": make_solid_material("Mat_AmberLens", "#C97A18", roughness=0.22, metallic=0.05, bump_strength=0.02),
        "red_lens": make_solid_material("Mat_RedLens", "#9E221E", roughness=0.22, metallic=0.05, bump_strength=0.02),
        "seat_vinyl": make_solid_material("Mat_SeatVinyl", "#4A3F36", roughness=0.76, metallic=0.0, bump_strength=0.09),
        "dash": make_solid_material("Mat_Dashboard", "#26282A", roughness=0.72, metallic=0.02, bump_strength=0.07),
        "seam": make_solid_material("Mat_PanelSeam", "#171A18", roughness=0.90, metallic=0.0, bump_strength=0.0),
        "glass": make_glass_material("Mat_WagonGlass"),
    }


# ---------------------------------------------------------------------------
# Closed-Solid BMesh Helpers
# ---------------------------------------------------------------------------

def assign_mat_to_faces(bm, faces, mat_idx):
    for f in faces:
        if f.is_valid:
            f.material_index = mat_idx


def set_smooth_faces(faces, smooth=True):
    for f in faces:
        if f.is_valid:
            f.smooth = smooth


def add_box(bm, center, size, mat_idx=0, rot_euler=(0.0, 0.0, 0.0), bevel=0.0, bevel_segs=2, smooth=False):
    mat = Matrix.Translation(center) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    verts = ret["verts"]
    vset = set(verts)
    faces = [f for f in bm.faces if all(v in vset for v in f.verts)]
    if bevel > 0.0:
        edges = list({e for f in faces for e in f.edges})
        bev = bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=bevel_segs, affect="EDGES", clamp_overlap=True)
        faces = list(set(faces) | set(bev["faces"]))
    assign_mat_to_faces(bm, faces, mat_idx)
    set_smooth_faces(faces, smooth)
    return faces


def add_lofted_solid(bm, rings, mat_idx=0, smooth=True):
    """Create a guaranteed closed-solid manifold mesh from a list of 3D vertex rings (each len >= 3)."""
    n_rings = len(rings)
    ring_len = len(rings[0])
    bm_rings = []
    for ring in rings:
        bm_rings.append([bm.verts.new(Vector(p)) for p in ring])

    faces = []
    # Cap start
    faces.append(bm.faces.new(list(reversed(bm_rings[0]))))
    # Cap end
    faces.append(bm.faces.new(bm_rings[-1]))
    # Side quads
    for i in range(n_rings - 1):
        r0 = bm_rings[i]
        r1 = bm_rings[i + 1]
        for j in range(ring_len):
            jn = (j + 1) % ring_len
            faces.append(bm.faces.new([r0[j], r0[jn], r1[jn], r1[j]]))

    bmesh.ops.recalc_face_normals(bm, faces=faces)
    assign_mat_to_faces(bm, faces, mat_idx)
    set_smooth_faces(faces, smooth)
    return faces


def add_cylinder(bm, center, radius, depth, segs=24, axis="Z", mat_idx=0, smooth=True, bevel=0.0):
    if axis == "X":
        rot = Matrix.Rotation(math.pi / 2.0, 4, "Y")
    elif axis == "Y":
        rot = Matrix.Rotation(math.pi / 2.0, 4, "X")
    else:
        rot = Matrix.Identity(4)
    mat = Matrix.Translation(center) @ rot
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=radius,
        radius2=radius,
        depth=depth,
        matrix=mat,
    )
    vset = set(ret["verts"])
    faces = [f for f in bm.faces if all(v in vset for v in f.verts)]
    if bevel > 0.0:
        # Bevel only cap rim edges
        cap_edges = [e for f in faces if len(f.verts) == segs for e in f.edges]
        bev = bmesh.ops.bevel(bm, geom=list(set(cap_edges)), offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
        faces = [f for f in (set(faces) | set(bev["faces"])) if f.is_valid]
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    assign_mat_to_faces(bm, faces, mat_idx)
    set_smooth_faces(faces, smooth)
    return faces


def tumblehome_x(z):
    """Smooth realistic 1990s Indonesian wagon side profile X(z) for right side (+X)."""
    if z <= 0.30:
        return 0.79
    elif z <= 0.62:
        t = (z - 0.30) / 0.32
        return 0.79 + (0.855 - 0.79) * math.sin(t * math.pi * 0.5)
    elif z <= 1.04:
        t = (z - 0.62) / 0.42
        return 0.855 - 0.015 * (t ** 1.6)
    else:
        t = min(1.0, (z - 1.04) / 0.62)
        return 0.84 - (0.84 - 0.70) * (t ** 1.15)


def add_side_flank(bm, side_sign, mat_idx):
    """
    Build one contoured lower side flank (left=-1 or right=+1) with 16-segment
    smooth wheel arches, realistic tumblehome, and open front/rear doorway cutouts
    (Y = -0.78..+0.08 and Y = +0.14..+0.98 above Z = 0.36) so the 4 hinged doors
    swing open cleanly into the cabin.
    """
    thickness = 0.085

    def extrude_flank_poly(pts_yz):
        outer_verts = []
        inner_verts = []
        for (y, z) in pts_yz:
            xo = tumblehome_x(z) * side_sign
            xi = (tumblehome_x(z) - thickness) * side_sign
            outer_verts.append(bm.verts.new((xo, y, z)))
            inner_verts.append(bm.verts.new((xi, y, z)))
        faces = []
        faces.append(bm.faces.new(outer_verts))
        faces.append(bm.faces.new(list(reversed(inner_verts))))
        n = len(pts_yz)
        for i in range(n):
            inext = (i + 1) % n
            faces.append(bm.faces.new([outer_verts[i], outer_verts[inext], inner_verts[inext], inner_verts[i]]))
        bmesh.ops.recalc_face_normals(bm, faces=faces)
        assign_mat_to_faces(bm, faces, mat_idx)
        set_smooth_faces(faces, False)
        return faces

    # 1. Front fender (Y = -2.16 .. -0.78) with 16-seg front wheel arch
    front_pts = [(-2.16, 0.32), (-1.74, 0.30)]
    arch_segs = 16
    for i in range(arch_segs + 1):
        ang = math.pi * (1.0 - i / arch_segs)
        y = -1.35 + 0.39 * math.cos(ang)
        z = 0.34 + 0.39 * math.sin(ang)
        front_pts.append((y, max(0.30, z)))
    front_pts.extend([
        (-0.78, 0.30),
        (-0.78, 1.02),
        (-1.45, 0.99),
        (-2.08, 0.91),
        (-2.16, 0.84),
    ])
    extrude_flank_poly(front_pts)

    # 2. Rocker sill under both doors (Y = -0.78 .. +0.98, Z = 0.30 .. 0.365)
    extrude_flank_poly([
        (-0.78, 0.30),
        (0.98, 0.30),
        (0.98, 0.365),
        (-0.78, 0.365),
    ])

    # 3. Lower B-pillar post between front and rear doors (Y = +0.08 .. +0.14, Z = 0.36 .. 1.02)
    extrude_flank_poly([
        (0.08, 0.36),
        (0.14, 0.36),
        (0.14, 1.02),
        (0.08, 1.02),
    ])

    # 4. Rear quarter panel (Y = +0.98 .. +2.16) with 16-seg rear wheel arch
    rear_pts = [(0.98, 0.30)]
    for i in range(arch_segs + 1):
        ang = math.pi * (1.0 - i / arch_segs)
        y = 1.35 + 0.39 * math.cos(ang)
        z = 0.34 + 0.39 * math.sin(ang)
        rear_pts.append((y, max(0.30, z)))
    rear_pts.extend([
        (2.16, 0.33),
        (2.16, 1.02),
        (0.98, 1.02),
    ])
    extrude_flank_poly(rear_pts)


def add_fender_flare(bm, side_sign, y_center, mat_idx):
    """3D arched fender flare lip around a wheel arch (16 segments, closed solid)."""
    segs = 16
    r_in = 0.382
    r_out = 0.435
    rings = []
    for i in range(segs + 1):
        ang = math.pi * (1.0 - i / segs)
        cy = math.cos(ang)
        sz = math.sin(ang)
        y_in = y_center + r_in * cy
        z_in = 0.34 + r_in * sz
        y_out = y_center + r_out * cy
        z_out = 0.34 + r_out * sz

        x_base = tumblehome_x(max(0.30, z_out))
        x_in = (x_base - 0.02) * side_sign
        x_lip = (x_base + 0.036) * side_sign

        ring = [
            (x_in, y_in, max(0.29, z_in)),
            (x_lip, y_in, max(0.29, z_in)),
            (x_lip, y_out, max(0.29, z_out)),
            (x_in, y_out, max(0.29, z_out)),
        ]
        rings.append(ring)
    return add_lofted_solid(bm, rings, mat_idx=mat_idx, smooth=True)


def add_pillar(bm, side_sign, y_bot, y_top, width_y, mat_idx):
    """Tumblehome-following cabin pillar from beltline (Z=1.01) to roof rail (Z=1.66)."""
    z0, z1 = 1.01, 1.66
    x0_out = tumblehome_x(z0) * side_sign
    x0_in = (tumblehome_x(z0) - 0.065) * side_sign
    x1_out = tumblehome_x(z1) * side_sign
    x1_in = (tumblehome_x(z1) - 0.065) * side_sign

    hy = width_y * 0.5
    ring0 = [
        (x0_in, y_bot - hy, z0),
        (x0_out, y_bot - hy, z0),
        (x0_out, y_bot + hy, z0),
        (x0_in, y_bot + hy, z0),
    ]
    ring1 = [
        (x1_in, y_top - hy, z1),
        (x1_out, y_top - hy, z1),
        (x1_out, y_top + hy, z1),
        (x1_in, y_top + hy, z1),
    ]
    return add_lofted_solid(bm, [ring0, ring1], mat_idx=mat_idx, smooth=False)


# ---------------------------------------------------------------------------
# 10 Rig-Ready MeshParts
# ---------------------------------------------------------------------------

def create_mesh_obj(name, bm, mats, location=(0.0, 0.0, 0.0), parent=None):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(location)
    bpy.context.collection.objects.link(obj)
    for m in mats:
        obj.data.materials.append(m)
    if parent is not None:
        obj.parent = parent
    return obj


def build_body(mats_dict):
    mats = [
        mats_dict["paint"],      # 0
        mats_dict["trim"],       # 1
        mats_dict["underbody"],  # 2
        mats_dict["chrome"],     # 3
        mats_dict["seam"],       # 4
    ]
    bm = bmesh.new()

    # 1. Contoured left & right side flanks with 16-seg wheel arches
    add_side_flank(bm, -1.0, 0)
    add_side_flank(bm, 1.0, 0)

    # 2. 3D arched fender flare lips + 4 rubber mudflaps
    for s in (-1.0, 1.0):
        add_fender_flare(bm, s, -1.35, 1)
        add_fender_flare(bm, s, 1.35, 1)
        # Mudflaps behind front and rear wheels
        add_box(bm, (0.76 * s, -0.94, 0.24), (0.20, 0.025, 0.20), mat_idx=1, bevel=0.005)
        add_box(bm, (0.76 * s, 1.76, 0.24), (0.20, 0.025, 0.20), mat_idx=1, bevel=0.005)

    # 3. Multi-station beveled sloping hood (Y = -2.16 to -0.82)
    hood_stations = [
        (-2.14, 0.85, 0.88, 0.77),
        (-1.80, 0.92, 0.955, 0.80),
        (-1.30, 0.985, 1.02, 0.82),
        (-0.82, 1.015, 1.045, 0.83),
    ]
    hood_rings = []
    for (y, z_side, z_crown, hw) in hood_stations:
        ring = [
            (-hw, y, z_side - 0.055),
            (hw, y, z_side - 0.055),
            (hw, y, z_side),
            (hw * 0.65, y, z_crown - 0.008),
            (0.0, y, z_crown),
            (-hw * 0.65, y, z_crown - 0.008),
            (-hw, y, z_side),
        ]
        hood_rings.append(ring)
    add_lofted_solid(bm, hood_rings, mat_idx=0, smooth=True)

    # 4. Front cowl / nose panel & recessed grille frame
    add_box(bm, (0.0, -2.12, 0.62), (1.58, 0.14, 0.44), mat_idx=0, bevel=0.02, smooth=True)
    # Dark recessed grille box + 3 horizontal grille slats
    add_box(bm, (0.0, -2.175, 0.70), (0.94, 0.05, 0.22), mat_idx=1, bevel=0.006)
    for kz in (0.64, 0.70, 0.76):
        add_box(bm, (0.0, -2.195, kz), (0.90, 0.025, 0.018), mat_idx=1, bevel=0.003)

    # 5. Contoured front & rear wrap-around bumpers + lower front valance + tow hooks
    add_box(bm, (0.0, -2.21, 0.40), (1.68, 0.16, 0.15), mat_idx=1, bevel=0.025, bevel_segs=3, smooth=True)
    add_box(bm, (0.0, -2.14, 0.28), (1.46, 0.10, 0.10), mat_idx=1, bevel=0.01)
    for sx in (-0.42, 0.42):
        add_box(bm, (sx, -2.18, 0.25), (0.04, 0.08, 0.04), mat_idx=2, bevel=0.005)
    add_box(bm, (0.0, 2.21, 0.40), (1.68, 0.16, 0.15), mat_idx=1, bevel=0.025, bevel_segs=3, smooth=True)
    # Blank dark license plate recesses (ZERO text/logos)
    add_box(bm, (0.0, -2.285, 0.39), (0.36, 0.015, 0.11), mat_idx=4, bevel=0.003)
    add_box(bm, (0.0, 2.185, 0.72), (0.38, 0.025, 0.14), mat_idx=4, bevel=0.004)

    # 6. Rear tailgate lower panel + upper header
    add_box(bm, (0.0, 2.13, 0.71), (1.60, 0.11, 0.62), mat_idx=0, bevel=0.02, smooth=True)
    add_box(bm, (0.0, 2.09, 1.64), (1.42, 0.10, 0.08), mat_idx=0, bevel=0.012, smooth=True)

    # 7. Underbody floorpan & chassis rails
    add_box(bm, (0.0, 0.0, 0.30), (1.48, 4.18, 0.07), mat_idx=2, bevel=0.01)
    for sx in (-0.45, 0.45):
        add_box(bm, (sx, 0.0, 0.24), (0.10, 3.80, 0.08), mat_idx=2)
    # Exhaust pipe at rear right
    add_cylinder(bm, (0.48, 2.08, 0.26), 0.032, 0.36, segs=16, axis="Y", mat_idx=2, smooth=True)

    # 8. Cabin pillars (A, B, C, D) following tumblehome
    for s in (-1.0, 1.0):
        add_pillar(bm, s, -0.80, -0.44, 0.10, 0)  # A-pillar
        add_pillar(bm, s, 0.10, 0.12, 0.11, 0)    # B-pillar
        add_pillar(bm, s, 1.00, 1.02, 0.11, 0)    # C-pillar
        add_pillar(bm, s, 2.06, 2.02, 0.13, 0)    # D-pillar

    # 9. Crowned roof + roof drip rails + silver-grey roof rack rails
    roof_ys = [-0.46, 0.15, 1.05, 1.98, 2.08]
    roof_rings = []
    for y in roof_ys:
        z_edge = 1.655 if y > -0.40 else 1.635
        z_mid = z_edge + 0.065
        hw = 0.705
        ring = [
            (-hw, y, z_edge - 0.045),
            (hw, y, z_edge - 0.045),
            (hw, y, z_edge),
            (hw * 0.55, y, z_mid - 0.01),
            (0.0, y, z_mid),
            (-hw * 0.55, y, z_mid - 0.01),
            (-hw, y, z_edge),
        ]
        roof_rings.append(ring)
    add_lofted_solid(bm, roof_rings, mat_idx=0, smooth=True)

    # Roof side rails (silver-grey steel/chrome) + 2 crossbars
    for s in (-1.0, 1.0):
        add_box(bm, (0.58 * s, 0.85, 1.755), (0.032, 2.10, 0.028), mat_idx=3, bevel=0.006, smooth=True)
        for ry in (-0.12, 0.85, 1.82):
            add_box(bm, (0.58 * s, ry, 1.72), (0.036, 0.055, 0.055), mat_idx=1, bevel=0.005)
    for ry in (0.15, 1.45):
        add_box(bm, (0.0, ry, 1.755), (1.16, 0.035, 0.022), mat_idx=1, bevel=0.004)

    # 10. Side mirrors on front fenders + rear-quarter window beltline trim
    # (Door rub strips, handles & frames now live on the 4 hinged door meshes!)
    for s in (-1.0, 1.0):
        # Side mirrors mounted at front A-pillar base
        add_box(bm, (0.90 * s, -0.82, 1.06), (0.12, 0.04, 0.035), mat_idx=1, bevel=0.005)
        add_box(bm, (0.96 * s, -0.80, 1.12), (0.07, 0.10, 0.14), mat_idx=1, bevel=0.012, smooth=True)
        # Black rubber window gasket trim along rear quarter window only
        add_box(bm, (0.835 * s, 1.52, 1.025), (0.028, 1.06, 0.025), mat_idx=1)

    return create_mesh_obj("mobil_wagon_body", bm, mats)


def build_hinged_door(name, side_sign, y_hinge, y_latch, is_front, mats_dict):
    """
    Build one hinged car door (object origin AT front hinge edge so it swings cleanly!)
    plus its matching separated transparent door window glass (tucked strictly inside
    the slanted A-pillar / B-pillar frame with ZERO poke-through!).
    """
    mats = [mats_dict["paint"], mats_dict["trim"], mats_dict["seam"]]
    bm = bmesh.new()

    hinge_origin = Vector((tumblehome_x(0.70) * side_sign, y_hinge, 0.70))

    def to_local(wx, wy, wz):
        return (wx - hinge_origin.x, wy - hinge_origin.y, wz - hinge_origin.z)

    # Lower contoured door skin (Z = 0.37 .. 1.02)
    z_levels = [0.37, 0.62, 0.85, 1.02]
    rings = []
    for z in z_levels:
        xo = tumblehome_x(z) * side_sign
        xi = (tumblehome_x(z) - 0.075) * side_sign
        rings.append([
            to_local(xi, y_hinge + 0.008, z),
            to_local(xo, y_hinge + 0.008, z),
            to_local(xo, y_latch - 0.008, z),
            to_local(xi, y_latch - 0.008, z),
        ])
    add_lofted_solid(bm, rings, mat_idx=0, smooth=False)

    # Black horizontal side rub strip on door
    y_mid = 0.5 * (y_hinge + y_latch)
    door_len = (y_latch - y_hinge) - 0.04
    add_box(bm, to_local(0.862 * side_sign, y_mid, 0.62), (0.024, door_len, 0.048), mat_idx=1, bevel=0.005)

    # Door handle near rear latch edge
    add_box(bm, to_local(0.858 * side_sign, y_latch - 0.14, 0.92), (0.032, 0.13, 0.032), mat_idx=1, bevel=0.006)

    # Black beltline rubber weatherstrip on door
    add_box(bm, to_local(0.838 * side_sign, y_mid, 1.022), (0.028, door_len + 0.01, 0.024), mat_idx=1)

    # Upper window frame (front slant follows A-pillar on front doors!)
    y_top_front = (y_hinge + 0.34) if is_front else (y_hinge + 0.02)
    y_top_rear = y_latch - 0.015

    def add_frame_bar(y0_a, y0_b, z0, y1_a, y1_b, z1):
        xo0, xi0 = tumblehome_x(z0) * side_sign, (tumblehome_x(z0) - 0.045) * side_sign
        xo1, xi1 = tumblehome_x(z1) * side_sign, (tumblehome_x(z1) - 0.045) * side_sign
        r0 = [to_local(xi0, y0_a, z0), to_local(xo0, y0_a, z0), to_local(xo0, y0_b, z0), to_local(xi0, y0_b, z0)]
        r1 = [to_local(xi1, y1_a, z1), to_local(xo1, y1_a, z1), to_local(xo1, y1_b, z1), to_local(xi1, y1_b, z1)]
        add_lofted_solid(bm, [r0, r1], mat_idx=0, smooth=False)

    # Front vertical/slanted frame post
    add_frame_bar(y_hinge + 0.01, y_hinge + 0.055, 1.02, y_top_front, y_top_front + 0.045, 1.635)
    # Rear vertical frame post
    add_frame_bar(y_latch - 0.055, y_latch - 0.01, 1.02, y_top_rear - 0.045, y_top_rear, 1.635)
    # Top horizontal frame bar
    add_frame_bar(y_top_front, y_top_rear, 1.60, y_top_front, y_top_rear, 1.645)

    door_obj = create_mesh_obj(name, bm, mats, location=hinge_origin)

    # Matching transparent door window glass (strictly inside frame -> ZERO poke-through!)
    bm_g = bmesh.new()
    x0 = (tumblehome_x(1.03) - 0.022) * side_sign
    x1 = (tumblehome_x(1.605) - 0.022) * side_sign
    dx = 0.012 * side_sign
    r0 = [
        to_local(x0 - dx, y_hinge + 0.05, 1.03),
        to_local(x0, y_hinge + 0.05, 1.03),
        to_local(x0, y_latch - 0.05, 1.03),
        to_local(x0 - dx, y_latch - 0.05, 1.03),
    ]
    r1 = [
        to_local(x1 - dx, y_top_front + 0.04, 1.605),
        to_local(x1, y_top_front + 0.04, 1.605),
        to_local(x1, y_top_rear - 0.04, 1.605),
        to_local(x1 - dx, y_top_rear - 0.04, 1.605),
    ]
    add_lofted_solid(bm_g, [r0, r1], mat_idx=0, smooth=False)
    glass_obj = create_mesh_obj(name + "_glass", bm_g, [mats_dict["glass"]], location=hinge_origin)
    return door_obj, glass_obj


def build_glass(mats_dict):
    mats = [mats_dict["glass"], mats_dict["trim"]]
    bm = bmesh.new()

    # Windshield (angled from Y=-0.80, Z=1.03 to Y=-0.46, Z=1.64)
    ws_rings = [
        [(-0.74, -0.80, 1.03), (0.74, -0.80, 1.03), (0.74, -0.785, 1.03), (-0.74, -0.785, 1.03)],
        [(-0.66, -0.46, 1.63), (0.66, -0.46, 1.63), (0.66, -0.445, 1.63), (-0.66, -0.445, 1.63)],
    ]
    add_lofted_solid(bm, ws_rings, mat_idx=0, smooth=False)

    # Rear tailgate glass
    rg_rings = [
        [(-0.68, 2.10, 1.03), (0.68, 2.10, 1.03), (0.68, 2.115, 1.03), (-0.68, 2.115, 1.03)],
        [(-0.63, 2.06, 1.62), (0.63, 2.06, 1.62), (0.63, 2.075, 1.62), (-0.63, 2.075, 1.62)],
    ]
    add_lofted_solid(bm, rg_rings, mat_idx=0, smooth=False)

    # Fixed rear-quarter cargo windows only (door windows live on the 4 hinged doors!)
    win_spans = [(1.06, 1.98)]
    for s in (-1.0, 1.0):
        x0 = (tumblehome_x(1.04) - 0.025) * s
        x1 = (tumblehome_x(1.62) - 0.025) * s
        dx = 0.012 * s
        for (y0, y1) in win_spans:
            r0 = [(x0 - dx, y0, 1.04), (x0, y0, 1.04), (x0, y1, 1.04), (x0 - dx, y1, 1.04)]
            r1 = [(x1 - dx, y0 + 0.02, 1.62), (x1, y0 + 0.02, 1.62), (x1, y1 - 0.02, 1.62), (x1 - dx, y1 - 0.02, 1.62)]
            add_lofted_solid(bm, [r0, r1], mat_idx=0, smooth=False)

    return create_mesh_obj("mobil_wagon_glass", bm, mats)


def build_interior(mats_dict):
    mats = [mats_dict["seat_vinyl"], mats_dict["dash"], mats_dict["trim"]]
    bm = bmesh.new()

    # Dashboard (RHD in Roblox: instrument binnacle at X = -0.40 in Blender -> +X right side in Roblox)
    add_box(bm, (0.0, -0.66, 0.92), (1.46, 0.34, 0.24), mat_idx=1, bevel=0.025, smooth=True)
    add_box(bm, (-0.40, -0.64, 1.05), (0.42, 0.24, 0.10), mat_idx=1, bevel=0.02, smooth=True)
    # Center console + gear shifter
    add_box(bm, (0.0, -0.35, 0.48), (0.22, 0.72, 0.28), mat_idx=1, bevel=0.015)
    add_cylinder(bm, (0.0, -0.38, 0.68), 0.012, 0.22, segs=12, axis="Z", mat_idx=2, smooth=True)
    add_cylinder(bm, (0.0, -0.38, 0.80), 0.028, 0.045, segs=12, axis="Z", mat_idx=2, smooth=True)
    # Interior rearview mirror
    add_box(bm, (0.0, -0.52, 1.54), (0.20, 0.03, 0.06), mat_idx=2, bevel=0.006)

    # 4 Contoured Seats (2 front buckets + 2 rear seats with bolsters & headrests)
    seat_positions = [
        (0.40, -0.08),   # Front-right (Driver, RHD)
        (-0.40, -0.08),  # Front-left (Passenger)
        (0.40, 0.82),    # Rear-right
        (-0.40, 0.82),   # Rear-left
    ]
    for (sx, sy) in seat_positions:
        # Seat cushion
        add_box(bm, (sx, sy, 0.56), (0.48, 0.46, 0.13), mat_idx=0, bevel=0.03, smooth=True)
        # Side bolsters
        for bx in (-0.21, 0.21):
            add_box(bm, (sx + bx, sy, 0.60), (0.08, 0.44, 0.08), mat_idx=0, bevel=0.02, smooth=True)
        # Seat backrest (slightly reclined)
        add_box(bm, (sx, sy + 0.22, 0.90), (0.46, 0.12, 0.58), mat_idx=0, rot_euler=(-0.18, 0.0, 0.0), bevel=0.03, smooth=True)
        # Headrest + dual posts
        add_box(bm, (sx, sy + 0.27, 1.28), (0.24, 0.10, 0.16), mat_idx=0, rot_euler=(-0.12, 0.0, 0.0), bevel=0.025, smooth=True)
        for px in (-0.06, 0.06):
            add_cylinder(bm, (sx + px, sy + 0.26, 1.19), 0.008, 0.10, segs=8, axis="Z", mat_idx=2)

    return create_mesh_obj("mobil_wagon_interior", bm, mats)


def build_steering(mats_dict):
    mats = [mats_dict["trim"], mats_dict["dash"]]
    bm = bmesh.new()

    # Steering column shaft (local origin = STEER_PIVOT)
    add_cylinder(bm, (0.0, -0.10, -0.04), 0.035, 0.24, segs=16, axis="Y", mat_idx=1, smooth=True)
    # Steering wheel hub
    add_cylinder(bm, (0.0, 0.02, 0.0), 0.065, 0.05, segs=18, axis="Y", mat_idx=0, smooth=True)
    # Steering wheel rim (18-segment closed torus)
    r_major = 0.18
    r_minor = 0.017
    segs = 20
    rings = []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        cx = r_major * math.cos(ang)
        cz = r_major * math.sin(ang)
        # 8-sided tube cross section
        ring = []
        for j in range(8):
            phi = 2.0 * math.pi * j / 8
            rx = cx + r_minor * math.cos(phi) * math.cos(ang)
            ry = 0.04 + r_minor * math.sin(phi)
            rz = cz + r_minor * math.cos(phi) * math.sin(ang)
            ring.append((rx, ry, rz))
        rings.append(ring)
    # Close torus manually
    bm_rings = [[bm.verts.new(p) for p in r] for r in rings]
    tfaces = []
    for i in range(segs):
        r0 = bm_rings[i]
        r1 = bm_rings[(i + 1) % segs]
        for j in range(8):
            jn = (j + 1) % 8
            tfaces.append(bm.faces.new([r0[j], r0[jn], r1[jn], r1[j]]))
    bmesh.ops.recalc_face_normals(bm, faces=tfaces)
    assign_mat_to_faces(bm, tfaces, 0)
    set_smooth_faces(tfaces, True)

    # 3 Spokes
    add_box(bm, (-0.09, 0.03, 0.0), (0.16, 0.022, 0.028), mat_idx=0, bevel=0.005)
    add_box(bm, (0.09, 0.03, 0.0), (0.16, 0.022, 0.028), mat_idx=0, bevel=0.005)
    add_box(bm, (0.0, 0.03, -0.09), (0.028, 0.022, 0.16), mat_idx=0, bevel=0.005)

    return create_mesh_obj("mobil_wagon_steering", bm, mats, location=STEER_PIVOT)


def build_wheel(name, pos, is_right, mats_dict):
    """36-segment smooth-shaded tire with 3D shoulder tread lugs + deep-dished 10-hole steel rim."""
    mats = [mats_dict["rubber"], mats_dict["steel"], mats_dict["trim"]]
    bm = bmesh.new()
    s = 1.0 if is_right else -1.0

    # Tire carcass (36 segments, beveled sidewalls)
    add_cylinder(bm, (0.0, 0.0, 0.0), WHEEL_RADIUS, WHEEL_WIDTH, segs=36, axis="X", mat_idx=0, smooth=True, bevel=0.028)

    # 3D shoulder tread lugs (24 pairs around circumference)
    for i in range(24):
        ang = 2.0 * math.pi * i / 24
        ly = (WHEEL_RADIUS - 0.004) * math.cos(ang)
        lz = (WHEEL_RADIUS - 0.004) * math.sin(ang)
        add_box(bm, (0.0, ly, lz), (WHEEL_WIDTH * 0.86, 0.022, 0.014), mat_idx=0, rot_euler=(ang, 0.0, 0.0))

    # Outer steel rim barrel & lip (protrudes cleanly outside tire sidewall at +/-0.105)
    add_cylinder(bm, (0.025 * s, 0.0, 0.0), 0.215, WHEEL_WIDTH * 0.96, segs=32, axis="X", mat_idx=1, smooth=True, bevel=0.008)
    # Recessed inner dish face
    add_cylinder(bm, (0.112 * s, 0.0, 0.0), 0.188, 0.032, segs=28, axis="X", mat_idx=1, smooth=True)
    # 10 dark lug/vent recesses around the steel rim face
    for i in range(10):
        ang = 2.0 * math.pi * i / 10
        hy = 0.135 * math.cos(ang)
        hz = 0.135 * math.sin(ang)
        add_cylinder(bm, (0.128 * s, hy, hz), 0.019, 0.014, segs=10, axis="X", mat_idx=2, smooth=False)
    # Center hubcap + 5 lug nuts
    add_cylinder(bm, (0.132 * s, 0.0, 0.0), 0.056, 0.030, segs=18, axis="X", mat_idx=1, smooth=True, bevel=0.006)
    for i in range(5):
        ang = 2.0 * math.pi * i / 5
        ny = 0.076 * math.cos(ang)
        nz = 0.076 * math.sin(ang)
        add_cylinder(bm, (0.130 * s, ny, nz), 0.010, 0.018, segs=6, axis="X", mat_idx=2, smooth=False)

    return create_mesh_obj(name, bm, mats, location=pos)


def build_headlights(mats_dict):
    mats = [mats_dict["headlight"], mats_dict["amber"], mats_dict["trim"]]
    bm = bmesh.new()
    for s in (-1.0, 1.0):
        # Black bezel + rectangular glass headlight
        add_box(bm, (0.60 * s, -2.18, 0.70), (0.28, 0.045, 0.18), mat_idx=2, bevel=0.006)
        add_box(bm, (0.60 * s, -2.198, 0.70), (0.24, 0.025, 0.145), mat_idx=0, bevel=0.006, smooth=True)
        # Amber corner turn signal wrapping slightly to the side
        add_box(bm, (0.78 * s, -2.15, 0.70), (0.09, 0.09, 0.15), mat_idx=1, bevel=0.008, smooth=True)
    return create_mesh_obj("mobil_wagon_headlights", bm, mats)


def build_taillights(mats_dict):
    mats = [mats_dict["red_lens"], mats_dict["amber"], mats_dict["headlight"], mats_dict["trim"]]
    bm = bmesh.new()
    for s in (-1.0, 1.0):
        # 3-tier vertical 1990s wagon taillight cluster (amber top, red middle, white reverse bottom)
        add_box(bm, (0.74 * s, 2.175, 0.78), (0.14, 0.055, 0.34), mat_idx=3, bevel=0.006)
        add_box(bm, (0.74 * s, 2.195, 0.88), (0.115, 0.028, 0.095), mat_idx=1, bevel=0.004)  # Amber
        add_box(bm, (0.74 * s, 2.195, 0.78), (0.115, 0.028, 0.095), mat_idx=0, bevel=0.004)  # Red
        add_box(bm, (0.74 * s, 2.195, 0.68), (0.115, 0.028, 0.095), mat_idx=2, bevel=0.004)  # White
    return create_mesh_obj("mobil_wagon_taillights", bm, mats)


# ---------------------------------------------------------------------------
# UV Unwrapping, True-Albedo + AO + ORM + Normal Baking
# ---------------------------------------------------------------------------

def smart_uv_all(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")


def setup_cycles_bake():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 8
    scene.render.bake.use_clear = True


def _bake_channel_via_emission(bake_objs, img_name, res, input_name, default_val, is_color=True):
    """
    Temporarily routes each material's Principled BSDF `input_name` (Base Color,
    Roughness, or Metallic) into a ShaderNodeEmission so Cycles bakes true
    un-darkened values regardless of Metallic!
    """
    img = bpy.data.images.new(img_name, width=res, height=res, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "sRGB" if is_color else "Non-Color"

    saved_links = []
    temp_nodes = []

    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        nt = mat.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not out or not bsdf:
            continue

        # Save original surface link
        orig_from = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].is_linked else None
        saved_links.append((nt, out, orig_from))

        # Add bake target image node (selected & active)
        tex_node = nt.nodes.new("ShaderNodeTexImage")
        tex_node.image = img
        for n in nt.nodes:
            n.select = False
        tex_node.select = True
        nt.nodes.active = tex_node
        temp_nodes.append((nt, tex_node))

        # Add temporary Emission node
        emis = nt.nodes.new("ShaderNodeEmission")
        temp_nodes.append((nt, emis))

        sock = bsdf.inputs[input_name]
        if sock.is_linked:
            nt.links.new(sock.links[0].from_socket, emis.inputs["Color"])
        else:
            val = sock.default_value
            if is_color:
                emis.inputs["Color"].default_value = (val[0], val[1], val[2], 1.0)
            else:
                v = float(val) if not hasattr(val, "__len__") else float(val[0])
                emis.inputs["Color"].default_value = (v, v, v, 1.0)

        nt.links.new(emis.outputs["Emission"], out.inputs["Surface"])

    bpy.ops.object.select_all(action="DESELECT")
    for o in bake_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = bake_objs[0]
    bpy.ops.object.bake(type="EMIT")

    # Restore original material graphs
    for (nt, out, orig_from) in saved_links:
        if orig_from is not None:
            nt.links.new(orig_from, out.inputs["Surface"])
    for (nt, node) in temp_nodes:
        nt.nodes.remove(node)

    return img


def _bake_standard(bake_objs, img_name, res, bake_type, samples=16):
    img = bpy.data.images.new(img_name, width=res, height=res, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"
    bpy.context.scene.cycles.samples = samples

    temp_nodes = []
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        nt = mat.node_tree
        tex_node = nt.nodes.new("ShaderNodeTexImage")
        tex_node.image = img
        for n in nt.nodes:
            n.select = False
        tex_node.select = True
        nt.nodes.active = tex_node
        temp_nodes.append((nt, tex_node))

    bpy.ops.object.select_all(action="DESELECT")
    for o in bake_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = bake_objs[0]
    bpy.ops.object.bake(type=bake_type)

    for (nt, node) in temp_nodes:
        nt.nodes.remove(node)
    return img


def bake_all_maps(bake_objs, res=BAKE_RES):
    setup_cycles_bake()
    print(f"[mobil_wagon_1996] Baking {res}x{res} true-albedo, AO, Roughness, Metallic, Normal...")

    img_col = _bake_channel_via_emission(bake_objs, "bake_color", res, "Base Color", (0.5, 0.5, 0.5, 1.0), is_color=True)
    img_rough = _bake_channel_via_emission(bake_objs, "bake_roughness", res, "Roughness", 0.7, is_color=False)
    img_met = _bake_channel_via_emission(bake_objs, "bake_metallic", res, "Metallic", 0.0, is_color=False)
    img_ao = _bake_standard(bake_objs, "bake_ao", res, "AO", samples=12)
    img_norm = _bake_standard(bake_objs, "bake_normal", res, "NORMAL", samples=4)

    # Fast numpy compositing: AO into color.png (0.72 + 0.28 * ao) and pack ORM (R=AO, G=Roughness, B=Metallic)
    n_px = res * res
    arr_col = np.empty(n_px * 4, dtype=np.float32)
    arr_ao = np.empty(n_px * 4, dtype=np.float32)
    arr_rough = np.empty(n_px * 4, dtype=np.float32)
    arr_met = np.empty(n_px * 4, dtype=np.float32)

    img_col.pixels.foreach_get(arr_col)
    img_ao.pixels.foreach_get(arr_ao)
    img_rough.pixels.foreach_get(arr_rough)
    img_met.pixels.foreach_get(arr_met)

    arr_col = arr_col.reshape((n_px, 4))
    ao_v = arr_ao.reshape((n_px, 4))[:, 0]
    rough_v = arr_rough.reshape((n_px, 4))[:, 0]
    met_v = arr_met.reshape((n_px, 4))[:, 0]

    ao_fac = (0.72 + 0.28 * ao_v)[:, None]
    arr_col[:, :3] = np.clip(arr_col[:, :3] * ao_fac, 0.0, 1.0)
    arr_col[:, 3] = 1.0

    arr_orm = np.empty((n_px, 4), dtype=np.float32)
    arr_orm[:, 0] = ao_v
    arr_orm[:, 1] = rough_v
    arr_orm[:, 2] = met_v
    arr_orm[:, 3] = 1.0

    img_col.pixels.foreach_set(arr_col.ravel())
    img_orm = bpy.data.images.new("bake_orm", width=res, height=res, alpha=False, float_buffer=False)
    img_orm.colorspace_settings.name = "Non-Color"
    img_orm.pixels.foreach_set(arr_orm.ravel())

    paths = {
        "color": os.path.join(TEX_DIR, "mobil_wagon_1996_color.png"),
        "roughness": os.path.join(TEX_DIR, "mobil_wagon_1996_roughness.png"),
        "metallic": os.path.join(TEX_DIR, "mobil_wagon_1996_metallic.png"),
        "orm": os.path.join(TEX_DIR, "mobil_wagon_1996_orm.png"),
        "normal": os.path.join(TEX_DIR, "mobil_wagon_1996_normal.png"),
    }
    for img, p in [
        (img_col, paths["color"]),
        (img_rough, paths["roughness"]),
        (img_met, paths["metallic"]),
        (img_orm, paths["orm"]),
        (img_norm, paths["normal"]),
    ]:
        img.filepath_raw = p
        img.file_format = "PNG"
        img.save()

    # Assign unified baked PBR material to all non-glass parts
    baked_mat = bpy.data.materials.new("Mat_Wagon_BakedPBR")
    baked_mat.use_nodes = True
    nt = baked_mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def add_img_node(path, colorspace):
        n = nt.nodes.new("ShaderNodeTexImage")
        im = bpy.data.images.load(path, check_existing=True)
        im.colorspace_settings.name = colorspace
        n.image = im
        return n

    n_col = add_img_node(paths["color"], "sRGB")
    n_orm = add_img_node(paths["orm"], "Non-Color")
    n_nrm = add_img_node(paths["normal"], "Non-Color")

    sep_orm = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(n_orm.outputs["Color"], sep_orm.inputs["Color"])
    nt.links.new(n_col.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(sep_orm.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep_orm.outputs["Blue"], bsdf.inputs["Metallic"])

    nrm_map = nt.nodes.new("ShaderNodeNormalMap")
    nrm_map.inputs["Strength"].default_value = 0.85
    nt.links.new(n_nrm.outputs["Color"], nrm_map.inputs["Color"])
    nt.links.new(nrm_map.outputs["Normal"], bsdf.inputs["Normal"])

    for o in bake_objs:
        o.data.materials.clear()
        o.data.materials.append(baked_mat)

    return paths


def setup_studio_lighting():
    """Soft neutral studio lighting & grey backdrop for Blender look() renders (excluded from GLB)."""
    scene = bpy.context.scene
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = hex_to_rgba("#BFC5CC")
        bg.inputs["Strength"].default_value = 0.85

    def add_area(name, loc, rot_deg, energy, size):
        ldata = bpy.data.lights.new(name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = Vector(loc)
        lobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        bpy.context.collection.objects.link(lobj)

    add_area("KeyLight", (4.5, -5.0, 5.2), (50.0, 0.0, 42.0), 650.0, 4.0)
    add_area("FillLight", (-5.0, -3.0, 3.2), (62.0, 0.0, -58.0), 260.0, 5.0)
    add_area("RimLight", (-1.5, 5.5, 4.2), (55.0, 0.0, -165.0), 340.0, 4.5)


def validate_parts(objs):
    total_tris = 0
    report = {}
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        nm = sum(1 for e in bm.edges if not e.is_manifold)
        vol = bm.calc_volume(signed=True)
        tris = sum(len(f.verts) - 2 for f in bm.faces)
        total_tris += tris
        bm.free()
        report[o.name] = {"tris": tris, "non_manifold": nm, "volume": round(vol, 4)}
        print(f"  [CHECK] {o.name:26s} tris={tris:5d} nm={nm} vol={vol:.4f}")
        assert nm == 0, f"{o.name} has {nm} non-manifold edges!"
        assert vol > 0.0, f"{o.name} has non-positive volume ({vol})!"
    print(f"[mobil_wagon_1996] TOTAL TRIS = {total_tris} (all 10 parts closed-solid manifold)")
    return total_tris, report


def build_all():
    ensure_dirs()
    clear_scene()
    mats = build_materials()

    body = build_body(mats)
    glass = build_glass(mats)
    interior = build_interior(mats)
    steering = build_steering(mats)
    w_fl = build_wheel("mobil_wagon_wheel_FL", WHEEL_FL_POS, False, mats)
    w_fr = build_wheel("mobil_wagon_wheel_FR", WHEEL_FR_POS, True, mats)
    w_rl = build_wheel("mobil_wagon_wheel_RL", WHEEL_RL_POS, False, mats)
    w_rr = build_wheel("mobil_wagon_wheel_RR", WHEEL_RR_POS, True, mats)
    headlights = build_headlights(mats)
    taillights = build_taillights(mats)

    d_fl, dg_fl = build_hinged_door("mobil_wagon_door_FL", -1.0, -0.78, 0.08, True, mats)
    d_fr, dg_fr = build_hinged_door("mobil_wagon_door_FR", 1.0, -0.78, 0.08, True, mats)
    d_rl, dg_rl = build_hinged_door("mobil_wagon_door_RL", -1.0, 0.14, 0.98, False, mats)
    d_rr, dg_rr = build_hinged_door("mobil_wagon_door_RR", 1.0, 0.14, 0.98, False, mats)

    all_parts = [
        body, glass, interior, steering,
        w_fl, w_fr, w_rl, w_rr,
        headlights, taillights,
        d_fl, d_fr, d_rl, d_rr,
        dg_fl, dg_fr, dg_rl, dg_rr,
    ]
    bake_parts = [
        body, interior, steering,
        w_fl, w_fr, w_rl, w_rr,
        headlights, taillights,
        d_fl, d_fr, d_rl, d_rr,
    ]

    total_tris, report = validate_parts(all_parts)
    smart_uv_all(bake_parts)
    tex_paths = bake_all_maps(bake_parts, res=BAKE_RES)
    setup_studio_lighting()

    # Save .blend
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    # Export ONLY the 10 vehicle MeshParts (exclude studio lights) with export_apply=False
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_yup=True,
    )

    meta = {
        "asset": "mobil_wagon_1996",
        "version": 2,
        "total_tris": total_tris,
        "parts": report,
        "pivots": {
            "wheel_FL": list(WHEEL_FL_POS),
            "wheel_FR": list(WHEEL_FR_POS),
            "wheel_RL": list(WHEEL_RL_POS),
            "wheel_RR": list(WHEEL_RR_POS),
            "steering": list(STEER_PIVOT),
        },
        "textures": tex_paths,
        "glb": OUT_GLB,
    }
    with open(OUT_META, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    print(f"[mobil_wagon_1996] DONE -> {OUT_GLB}")


if __name__ == "__main__":
    build_all()
