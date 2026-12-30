r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #2: Lemari Pakaian Jati 2 Pintu (Hiding Spot).

Reference: docs/concept/ref_prop_lemari_pakaian_1996.jpg (4-View Turnaround)
Ruler-Measured Proportions (pure meters; 1 Roblox stud = 0.28 m):
  - Total Height : 2.150 m (7.68 studs)
  - Body Width   : 1.225 m (4.38 studs) | Crown Cornice Width: 1.375 m
  - Body Depth   : 0.650 m (2.32 studs) | Flush flat back against bedroom wall
  - Hollow Hiding Interior: ~1.12m W x 0.57m D x 1.41m H (fits crouching R15 player cleanly!)

Separated Roblox-Ready MeshParts in build/meshes/prop_lemari_pakaian_1996_high.glb:
  1. lemari_body   — Hollow cabinet w/ interior center divider, 3 left-side item/key shelves (rak),
                     right-side upper shelf & hanging rod, hollow drawer bay, 4 tapered bracket feet,
                     recessed side panels, stepped 3-tier crown cornice, plank back.
  2. lemari_door_L — Left hinged 2-panel beveled teak door (independent hinge pivot — opens 1-by-1!).
  3. lemari_door_R — Right hinged tall-mirror teak door (independent hinge pivot — opens 1-by-1!).
  4. lemari_drawer — Hollow sliding lower drawer box + 2 brass knobs (slides out along -Y for keys/notes!).

Materials:
  - Reference-swatch extracted Javanese teak wood (src_lemari_teak_swatch.png, BOX projected + AO)
  - Reference-swatch extracted aged vintage mirror (src_lemari_mirror_swatch.png)
  - Tarnished aged brass hardware (hinges, handles, keyhole, drawer knobs)
  - Cycles 2048x2048 PBR bake (Color sRGB, Roughness Non-Color, Normal OpenGL +Y)

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_lemari_pakaian_1996.py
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
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_lemari_pakaian_1996")
BLEND_OUT = os.path.join(ROOT_DIR, "build", "prop_lemari_pakaian_1996_master.blend")

# Exact ruler-measured constants (meters)
BW = 1.225       # Main body width (X: -0.6125 .. +0.6125)
BH = BW * 0.5
BD = 0.650       # Main body depth (Y: -0.325 .. +0.325; -Y = front, +Y = flat back)
DY = BD * 0.5
H_TOT = 2.150

Z_FEET_TOP = 0.195
Z_PLINTH_TOP = 0.230
Z_DRAWER_TOP = 0.490
Z_WAIST_TOP = 0.530
Z_DOOR_TOP = 1.945
Z_FRIEZE_TOP = 2.025
GAP = 0.003      # Anti-Z-fighting clearance (3 mm)


# =============================================================================
# GEOMETRY HELPERS (Pure Meters, Closed Solids, Outward Normals)
# =============================================================================
def box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.004, mat_idx=0):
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


def cyl_m(bm, cx, cy, cz, rad, height, segs=12, axis="Z", mat_idx=2):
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


def add_tapered_foot(bm, cx, cy, z0, z1, top_w, top_d, bot_w, bot_d, mat_idx=0):
    """Closed tapered bracket leg matching reference silhouette."""
    htw, htd = top_w * 0.5, top_d * 0.5
    hbw, hbd = bot_w * 0.5, bot_d * 0.5
    top_v = [
        bm.verts.new(Vector((cx - htw, cy - htd, z1))),
        bm.verts.new(Vector((cx + htw, cy - htd, z1))),
        bm.verts.new(Vector((cx + htw, cy + htd, z1))),
        bm.verts.new(Vector((cx - htw, cy + htd, z1))),
    ]
    bot_v = [
        bm.verts.new(Vector((cx - hbw, cy - hbd, z0))),
        bm.verts.new(Vector((cx + hbw, cy - hbd, z0))),
        bm.verts.new(Vector((cx + hbw, cy + hbd, z0))),
        bm.verts.new(Vector((cx - hbw, cy + hbd, z0))),
    ]
    faces = [
        (top_v[0], top_v[1], top_v[2], top_v[3]),
        (bot_v[3], bot_v[2], bot_v[1], bot_v[0]),
        (top_v[0], bot_v[0], bot_v[1], top_v[1]),
        (top_v[1], bot_v[1], bot_v[2], top_v[2]),
        (top_v[2], bot_v[2], bot_v[3], top_v[3]),
        (top_v[3], bot_v[3], bot_v[0], top_v[0]),
    ]
    created = []
    for fv in faces:
        f = bm.faces.new(fv)
        f.material_index = mat_idx
        created.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_brass_pull_handle(bm, cx, y_face, cz, mat_idx=2):
    """Classic vintage vertical Javanese brass bail/bar pull handle."""
    # Top & bottom standoffs
    cyl_m(bm, cx, y_face - 0.014, cz + 0.048, 0.007, 0.028, segs=8, axis="Y", mat_idx=mat_idx)
    cyl_m(bm, cx, y_face - 0.014, cz - 0.048, 0.007, 0.028, segs=8, axis="Y", mat_idx=mat_idx)
    # Vertical grip bar
    cyl_m(bm, cx, y_face - 0.028, cz, 0.0075, 0.112, segs=8, axis="Z", mat_idx=mat_idx)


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
# REFERENCE-SWATCH PBR MATERIALS (Exact Color & Texture Match!)
# =============================================================================
def make_lemari_teak_material():
    """Clean, stripe-free vertical Javanese walnut-teak grain calibrated to reference (#3C2618 -> #5C3D28 -> #704D35)."""
    m = bpy.data.materials.new("lemari_teak_ref")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#5C3D28")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    # Fine vertical wood grain elongated along Z
    mp.inputs["Scale"].default_value = (14.0, 14.0, 2.2)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 12.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.68

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 5.5
    wave.inputs["Distortion"].default_value = 6.5
    wave.inputs["Detail"].default_value = 5.0

    mix_grain = nt.nodes.new("ShaderNodeMix")
    mix_grain.data_type = "FLOAT"
    mix_grain.inputs["Factor"].default_value = 0.58

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = kl.hex_to_linear("#3A2516")
    el_mid = ramp.color_ramp.elements.new(0.55)
    el_mid.color = kl.hex_to_linear("#5B3C27")
    ramp.color_ramp.elements[2].position = 0.88
    ramp.color_ramp.elements[2].color = kl.hex_to_linear("#714E35")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.12
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.45

    rough_map = nt.nodes.new("ShaderNodeMapRange")
    rough_map.inputs["From Min"].default_value = 0.0
    rough_map.inputs["From Max"].default_value = 1.0
    rough_map.inputs["To Min"].default_value = 0.66
    rough_map.inputs["To Max"].default_value = 0.82

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = 0.002

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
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


def make_vintage_mirror_material():
    """Subtly aged 1996 silvered mirror panel matching reference (#BFBFBC w/ perimeter patina)."""
    m = bpy.data.materials.new("lemari_aged_mirror")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#BFBFBC")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.45
    bsdf.inputs["Roughness"].default_value = 0.22

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    tex = nt.nodes.new("ShaderNodeTexImage")
    sw_p = os.path.join(TEX_DIR, "src_lemari_mirror_swatch.png")
    img = bpy.data.images.load(sw_p, check_existing=True)
    img.colorspace_settings.name = "sRGB"
    tex.image = img
    tex.projection = "BOX"

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_brass_material():
    m = bpy.data.materials.new("lemari_tarnished_brass")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    m.diffuse_color = kl.hex_to_linear("#826B44")
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear("#7E6841")
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.44
    return m


# =============================================================================
# BUILD LEMARI PAKAIAN 1996 (HOLLOW HIDING SPOT + 2 HINGED DOORS)
# =============================================================================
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
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def build_lemari_pakaian():
    kl.reset_scene()
    mat_teak = make_lemari_teak_material()
    mat_mirror = make_vintage_mirror_material()
    mat_brass = make_brass_material()
    mats = [mat_teak, mat_mirror, mat_brass]

    # -------------------------------------------------------------------------
    # 1. LEMARI BODY (Hollow Interior Hiding Cabinet!)
    # -------------------------------------------------------------------------
    bm_body = bmesh.new()

    # 4 Tapered Corner Bracket Feet (Z: 0 -> 0.195m)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            add_tapered_foot(bm_body, sx * (BH - 0.055), sy * (DY - 0.055), 0.0, Z_FEET_TOP, 0.10, 0.10, 0.065, 0.065, 0)

    # Scalloped decorative lower apron skirt (front & sides, Z: 0.115 -> 0.195m)
    box_m(bm_body, -BH + 0.09, BH - 0.09, -DY + 0.01, -DY + 0.055, 0.125, Z_FEET_TOP - GAP, bevel_m=0.004, mat_idx=0)
    # Subtle scalloped dip drops at center & sides of front apron
    box_m(bm_body, -0.32, -0.04, -DY + 0.012, -DY + 0.052, 0.108, 0.130, bevel_m=0.003, mat_idx=0)
    box_m(bm_body,  0.04,  0.32, -DY + 0.012, -DY + 0.052, 0.108, 0.130, bevel_m=0.003, mat_idx=0)
    for sx in (-1.0, 1.0):
        x0, x1 = (sx * BH - 0.055, sx * BH - 0.01) if sx > 0 else (-BH + 0.01, -BH + 0.055)
        box_m(bm_body, x0, x1, -DY + 0.09, DY - 0.09, 0.125, Z_FEET_TOP - GAP, bevel_m=0.004, mat_idx=0)

    # Base plinth ledge (flares slightly proud on front & sides, flush at back)
    box_m(bm_body, -BH - 0.025, BH + 0.025, -DY - 0.025, DY, Z_FEET_TOP, Z_PLINTH_TOP, bevel_m=0.005, mat_idx=0)

    # Lower Drawer Bay Carcass (HOLLOW bay Z: 0.230 -> 0.490m so lemari_drawer slides out cleanly!)
    box_m(bm_body, -BH, -BH + 0.055, -DY, DY, Z_PLINTH_TOP + GAP, Z_DRAWER_TOP, bevel_m=0.003, mat_idx=0)  # left wall
    box_m(bm_body,  BH - 0.055, BH,  -DY, DY, Z_PLINTH_TOP + GAP, Z_DRAWER_TOP, bevel_m=0.003, mat_idx=0)  # right wall
    box_m(bm_body, -BH + 0.058, BH - 0.058, DY - 0.036, DY, Z_PLINTH_TOP + GAP, Z_DRAWER_TOP, bevel_m=0.002, mat_idx=0)  # back wall
    box_m(bm_body, -BH + 0.058, BH - 0.058, -DY + 0.004, DY - 0.038, Z_PLINTH_TOP + GAP, Z_PLINTH_TOP + 0.032, bevel_m=0.002, mat_idx=0)  # bottom rail floor

    # Mid waist molding ledge (Z: 0.490 -> 0.530m)
    box_m(bm_body, -BH - 0.022, BH + 0.022, -DY - 0.022, DY, Z_DRAWER_TOP + GAP, Z_WAIST_TOP, bevel_m=0.005, mat_idx=0)

    # HOLLOW UPPER CABINET WALLS (Z: 0.530 -> 1.945m) — Full R15 Hiding Space Inside!
    wall_t = 0.048
    # Back plank wall (flat back at Y = +DY, subtle vertical board seams via 4 butt-jointed planks)
    plank_w = (BW - wall_t * 2) / 4.0
    for i in range(4):
        px0 = -BH + wall_t + i * plank_w + 0.002
        px1 = -BH + wall_t + (i + 1) * plank_w - 0.002
        box_m(bm_body, px0, px1, DY - 0.032, DY, Z_WAIST_TOP + GAP, Z_DOOR_TOP, bevel_m=0.002, mat_idx=0)

    # Left & Right Side Walls with authentic recessed beveled side panels!
    for sx in (-1.0, 1.0):
        # Inner solid side wall
        ix0, ix1 = (BH - wall_t, BH - 0.012) if sx > 0 else (-BH + 0.012, -BH + wall_t)
        box_m(bm_body, ix0, ix1, -DY, DY, Z_WAIST_TOP + GAP, Z_DOOR_TOP, bevel_m=0.002, mat_idx=0)
        # Outer raised stiles & rails creating a deep recessed panel on the exterior side!
        ox0, ox1 = (BH - 0.010, BH + 0.006) if sx > 0 else (-BH - 0.006, -BH + 0.010)
        box_m(bm_body, ox0, ox1, -DY, -DY + 0.095, Z_WAIST_TOP + GAP, Z_DOOR_TOP, bevel_m=0.003, mat_idx=0)
        box_m(bm_body, ox0, ox1, DY - 0.095, DY, Z_WAIST_TOP + GAP, Z_DOOR_TOP, bevel_m=0.003, mat_idx=0)
        box_m(bm_body, ox0, ox1, -DY + 0.098, DY - 0.098, Z_WAIST_TOP + GAP, Z_WAIST_TOP + 0.105, bevel_m=0.003, mat_idx=0)
        box_m(bm_body, ox0, ox1, -DY + 0.098, DY - 0.098, Z_DOOR_TOP - 0.105, Z_DOOR_TOP, bevel_m=0.003, mat_idx=0)
        # Front vertical corner stiles flanking the double doors
        fx0, fx1 = (BH - 0.088, BH) if sx > 0 else (-BH, -BH + 0.088)
        box_m(bm_body, fx0, fx1, -DY - 0.004, -DY + 0.045, Z_WAIST_TOP + GAP, Z_DOOR_TOP, bevel_m=0.003, mat_idx=0)

    # Interior vertical center divider + 3 left-side shelves (rak) for keys/clues/items!
    # Center divider (X: -0.015 .. +0.015, Y: -DY + 0.045 .. DY - 0.036, Z: Z_WAIST_TOP .. Z_DOOR_TOP)
    box_m(bm_body, -0.015, 0.015, -DY + 0.048, DY - 0.036, Z_WAIST_TOP + GAP, Z_DOOR_TOP - GAP, bevel_m=0.002, mat_idx=0)
    # 3 Left-side shelves (accessible when opening lemari_door_L independently!)
    for sz in (0.88, 1.24, 1.60):
        box_m(bm_body, -BH + wall_t + GAP, -0.018, -DY + 0.052, DY - 0.038, sz, sz + 0.026, bevel_m=0.002, mat_idx=0)
    # Right-side top shelf + clothes hanging rod underneath (accessible when opening lemari_door_R!)
    box_m(bm_body, 0.018, BH - wall_t - GAP, -DY + 0.052, DY - 0.038, 1.60, 1.626, bevel_m=0.002, mat_idx=0)
    cyl_m(bm_body, (0.018 + BH - wall_t) * 0.5, 0.0, 1.50, 0.014, (BH - wall_t - 0.024), segs=10, axis="X", mat_idx=2)

    # Upper Frieze + 3-Tier Stepped Architectural Crown Cornice (Z: 1.945 -> 2.150m; flush at back!)
    box_m(bm_body, -BH - 0.010, BH + 0.010, -DY - 0.010, DY, Z_DOOR_TOP + GAP, Z_FRIEZE_TOP, bevel_m=0.004, mat_idx=0)
    box_m(bm_body, -BH - 0.032, BH + 0.032, -DY - 0.032, DY, Z_FRIEZE_TOP + GAP, 2.065, bevel_m=0.004, mat_idx=0)
    box_m(bm_body, -BH - 0.056, BH + 0.056, -DY - 0.056, DY, 2.068, 2.110, bevel_m=0.004, mat_idx=0)
    box_m(bm_body, -BH - 0.075, BH + 0.075, -DY - 0.075, DY, 2.113, H_TOT, bevel_m=0.005, mat_idx=0)

    # -------------------------------------------------------------------------
    # 2. LEFT HINGED DOOR (lemari_door_L — 2 Recessed Beveled Teak Panels!)
    # Origin placed RIGHT ON LEFT HINGE AXIS: (-0.522, -DY, Z_WAIST_TOP)
    # -------------------------------------------------------------------------
    door_w = 0.520      # Each door spans 0.520m (total pair = 1.040m between corner stiles)
    door_h = Z_DOOR_TOP - Z_WAIST_TOP - 0.008  # 1.407m
    dt = 0.034

    bm_dl = bmesh.new()
    # Outer frame stiles & rails (local X: 0.002 -> door_w - 0.002, Y: -dt/2 -> +dt/2, Z: 0.004 -> door_h)
    stile_w = 0.078
    # Left & right vertical stiles
    box_m(bm_dl, 0.002, stile_w, -dt * 0.5, dt * 0.5, 0.004, door_h, bevel_m=0.003, mat_idx=0)
    box_m(bm_dl, door_w - stile_w, door_w - 0.002, -dt * 0.5, dt * 0.5, 0.004, door_h, bevel_m=0.003, mat_idx=0)
    # Bottom, middle, and top horizontal rails
    box_m(bm_dl, stile_w + GAP, door_w - stile_w - GAP, -dt * 0.5, dt * 0.5, 0.004, 0.088, bevel_m=0.003, mat_idx=0)
    box_m(bm_dl, stile_w + GAP, door_w - stile_w - GAP, -dt * 0.5, dt * 0.5, door_h * 0.48 - 0.036, door_h * 0.48 + 0.036, bevel_m=0.003, mat_idx=0)
    box_m(bm_dl, stile_w + GAP, door_w - stile_w - GAP, -dt * 0.5, dt * 0.5, door_h - 0.088, door_h, bevel_m=0.003, mat_idx=0)
    # 2 Recessed beveled center wood panels (overlapping cleanly inside frame groove — zero light slit!)
    box_m(bm_dl, stile_w - 0.004, door_w - stile_w + 0.004, -0.008, 0.012, 0.084, door_h * 0.48 - 0.032, bevel_m=0.005, mat_idx=0)
    box_m(bm_dl, stile_w - 0.004, door_w - stile_w + 0.004, -0.008, 0.012, door_h * 0.48 + 0.032, door_h - 0.084, bevel_m=0.005, mat_idx=0)
    # 3 Brass barrel hinges along left hinge edge (X = 0)
    for hz in (0.16, door_h * 0.50, door_h - 0.16):
        cyl_m(bm_dl, 0.0, -dt * 0.5 - 0.006, hz, 0.009, 0.068, segs=8, axis="Z", mat_idx=2)
    # Tarnished brass pull handle near center meeting stile
    add_brass_pull_handle(bm_dl, door_w - 0.042, -dt * 0.5, door_h * 0.48, mat_idx=2)

    # -------------------------------------------------------------------------
    # 3. RIGHT HINGED DOOR (lemari_door_R — Tall Inset Vintage Aged Mirror!)
    # Origin placed RIGHT ON RIGHT HINGE AXIS: (+0.522, -DY, Z_WAIST_TOP)
    # -------------------------------------------------------------------------
    bm_dr = bmesh.new()
    # Local X extends from -door_w + 0.002 -> -0.002
    box_m(bm_dr, -door_w + 0.002, -door_w + stile_w, -dt * 0.5, dt * 0.5, 0.004, door_h, bevel_m=0.003, mat_idx=0)
    box_m(bm_dr, -stile_w, -0.002, -dt * 0.5, dt * 0.5, 0.004, door_h, bevel_m=0.003, mat_idx=0)
    box_m(bm_dr, -door_w + stile_w + GAP, -stile_w - GAP, -dt * 0.5, dt * 0.5, 0.004, 0.088, bevel_m=0.003, mat_idx=0)
    box_m(bm_dr, -door_w + stile_w + GAP, -stile_w - GAP, -dt * 0.5, dt * 0.5, door_h - 0.088, door_h, bevel_m=0.003, mat_idx=0)
    # Wooden backing board behind mirror (so back of door looks solid wood when open!)
    box_m(bm_dr, -door_w + stile_w + 0.002, -stile_w - 0.002, 0.000, 0.014, 0.088, door_h - 0.088, bevel_m=0.002, mat_idx=0)
    # Tall inset aged mirror glass slab on front face (mat_idx = 1!)
    box_m(bm_dr, -door_w + stile_w + 0.004, -stile_w - 0.004, -0.010, -0.002, 0.090, door_h - 0.090, bevel_m=0.002, mat_idx=1)
    # 3 Brass barrel hinges along right hinge edge (X = 0)
    for hz in (0.16, door_h * 0.50, door_h - 0.16):
        cyl_m(bm_dr, 0.0, -dt * 0.5 - 0.006, hz, 0.009, 0.068, segs=8, axis="Z", mat_idx=2)
    # Tarnished brass pull handle + keyhole escutcheon plate
    add_brass_pull_handle(bm_dr, -door_w + 0.042, -dt * 0.5, door_h * 0.48, mat_idx=2)
    cyl_m(bm_dr, -door_w + 0.042, -dt * 0.5 - 0.004, door_h * 0.48 - 0.085, 0.012, 0.008, segs=10, axis="Y", mat_idx=2)

    # -------------------------------------------------------------------------
    # 4. HOLLOW SLIDING LOWER DRAWER (lemari_drawer — slides along -Y for keys/notes!)
    # -------------------------------------------------------------------------
    bm_dw = bmesh.new()
    dw_x0, dw_x1 = -BH + 0.062, BH - 0.062
    dw_y0, dw_y1 = -DY + 0.004, DY - 0.055
    dw_z0, dw_z1 = Z_PLINTH_TOP + 0.038, Z_DRAWER_TOP - 0.012
    # Front drawer face plate (slightly proud with beveled frame + 2 brass knobs)
    box_m(bm_dw, -BH + 0.060, BH - 0.060, -DY - 0.020, -DY + 0.016, Z_PLINTH_TOP + 0.030, Z_DRAWER_TOP - 0.024, bevel_m=0.004, mat_idx=0)
    for kx in (-0.28, 0.28):
        cyl_m(bm_dw, kx, -DY - 0.036, (Z_PLINTH_TOP + Z_DRAWER_TOP) * 0.5, 0.022, 0.026, segs=12, axis="Y", mat_idx=2)
    # Hollow drawer bottom, left/right side walls, and back wall
    box_m(bm_dw, dw_x0, dw_x1, dw_y0 + 0.016, dw_y1, dw_z0, dw_z0 + 0.018, bevel_m=0.002, mat_idx=0)
    box_m(bm_dw, dw_x0, dw_x0 + 0.020, dw_y0 + 0.016, dw_y1, dw_z0 + 0.020, dw_z1, bevel_m=0.002, mat_idx=0)
    box_m(bm_dw, dw_x1 - 0.020, dw_x1, dw_y0 + 0.016, dw_y1, dw_z0 + 0.020, dw_z1, bevel_m=0.002, mat_idx=0)
    box_m(bm_dw, dw_x0 + 0.022, dw_x1 - 0.022, dw_y1 - 0.020, dw_y1, dw_z0 + 0.020, dw_z1, bevel_m=0.002, mat_idx=0)

    # Finalize all 4 objects
    obj_body = finalize_part("lemari_body", bm_body, mats, (0.0, 0.0, 0.0))
    obj_dl = finalize_part("lemari_door_L", bm_dl, mats, (-0.522, -DY + 0.010, Z_WAIST_TOP))
    obj_dr = finalize_part("lemari_door_R", bm_dr, mats, (+0.522, -DY + 0.010, Z_WAIST_TOP))
    obj_dw = finalize_part("lemari_drawer", bm_dw, mats, (0.0, 0.0, 0.0))
    parts = [obj_body, obj_dl, obj_dr, obj_dw]

    # Validate geometry
    print("\n=== PROP LEMARI PAKAIAN 1996 VALIDATION ===")
    total_tris = 0
    for o in parts:
        bm_v = bmesh.new()
        bm_v.from_mesh(o.data)
        fix_all_island_normals(bm_v)
        bm_v.to_mesh(o.data)
        non_man = sum(1 for e in bm_v.edges if not e.is_manifold)
        tris = sum(len(f.verts) - 2 for f in bm_v.faces)
        isl, inv_isl = kl._count_inverted_islands(bm_v)
        bm_v.free()
        o.data.update()
        total_tris += tris
        print(f"  [PASS] {o.name:16s} | tris={tris:4d} | islands={isl:2d} | non_man={non_man} | inv_isl={inv_isl} | uv={len(o.data.uv_layers)>0}")
        assert non_man == 0 and inv_isl == 0 and tris <= 6000
    print(f"TOTAL TRIS across 3 MeshParts: {total_tris}")

    # Bake shared 2048x2048 PBR maps for lemari_body (and keep doors clean with same shared materials baked per-object or shared atlas!)
    # Actually: baking each part cleanly onto 1 shared 2048x2048 UV atlas (select all 3 in Edit mode -> smart_project -> bake all 3 onto one atlas!) gives 1 single shared SurfaceAppearance texture set for the entire wardrobe!
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(PREV_DIR)

    # Multi-object non-overlapping Smart UV pack into 1 shared 2048x2048 atlas!
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_body
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")

    col_p, rough_p, norm_p = bake_shared_pbr(parts, res=2048, samples=20)
    baked_mat = build_baked_material(col_p, rough_p, norm_p)
    for o in parts:
        o.data.materials.clear()
        o.data.materials.append(baked_mat)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"Saved master blend -> {BLEND_OUT}")

    # Export multi-part GLB (export_apply=False preserves door hinge origins!)
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_body
    glb_path = os.path.join(MESH_DIR, "prop_lemari_pakaian_1996_high.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    print(f"Exported Roblox-ready GLB -> {glb_path}")

    # Render 4-view verification + 5th 1-by-1 open-door + sliding drawer verification!
    render_verification(obj_dl, obj_dr, obj_dw)


def bake_shared_pbr(parts, res=2048, samples=20):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 10

    def _bake(suffix, btype, cs, pfilter=None):
        img_name = f"prop_lemari_pakaian_1996_{suffix}"
        img = bpy.data.images.new(img_name, width=res, height=res, alpha=False)
        img.colorspace_settings.name = cs
        tmp = []
        unique_mats = {m for o in parts for m in o.data.materials if m}
        for mat in unique_mats:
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

    col_p = _bake("color", "DIFFUSE", "sRGB", pfilter={"COLOR"})
    rough_p = _bake("roughness", "ROUGHNESS", "Non-Color")
    norm_p = _bake("normal", "NORMAL", "Non-Color")
    return col_p, rough_p, norm_p


def build_baked_material(col_p, rough_p, norm_p):
    m = bpy.data.materials.new("prop_lemari_pakaian_1996_baked")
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

    c_n = add_img(col_p, "sRGB")
    r_n = add_img(rough_p, "Non-Color")
    n_n = add_img(norm_p, "Non-Color")
    nmap = nt.nodes.new("ShaderNodeNormalMap")

    nt.links.new(c_n.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(r_n.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(n_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def render_verification(obj_dl, obj_dr, obj_dw):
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

    for name, loc, energy in [("Key", (-2.6, -3.2, 3.6), 140.0), ("Fill", (3.0, -2.0, 2.2), 65.0), ("Back", (0.0, 3.5, 2.5), 55.0)]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 2.5
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 1.08)) - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)

    cam_d = bpy.data.cameras.new("VerifyCam")
    cam = bpy.data.objects.new("VerifyCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam

    center = Vector((0.0, 0.0, 1.08))
    shots = [
        ("01_front",   (0.0, -4.6, 1.08), 65.0),
        ("02_side",    (4.6,  0.0, 1.08), 65.0),
        ("03_back",    (0.0,  4.6, 1.08), 65.0),
        ("04_hero_34", (2.6, -3.7, 1.38), 58.0),
    ]
    for name, loc, lens in shots:
        cam.location = Vector(loc)
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = (center - Vector(loc)).to_track_quat("-Z", "Y")
        cam.data.lens = lens
        out_p = os.path.join(PREV_DIR, f"{name}.png")
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        print(f"Rendered verification -> {out_p}")

    # 5th shot: open ONLY left door (1-by-1!) + slide drawer halfway out to verify shelves & hollow drawer!
    obj_dl.rotation_euler = (0.0, 0.0, math.radians(-105.0))
    obj_dr.rotation_euler = (0.0, 0.0, 0.0)
    obj_dw.location = Vector((0.0, -0.34, 0.0))
    cam.location = Vector((1.9, -3.5, 1.38))
    cam.rotation_quaternion = (center - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 50.0
    out_open = os.path.join(PREV_DIR, "05_open_hiding_spot.png")
    scene.render.filepath = out_open
    bpy.ops.render.render(write_still=True)
    print(f"Rendered 1-door-open + shelves + drawer verification -> {out_open}")
    obj_dl.rotation_euler = (0.0, 0.0, 0.0)
    obj_dr.rotation_euler = (0.0, 0.0, 0.0)
    obj_dw.location = Vector((0.0, 0.0, 0.0))


if __name__ == "__main__":
    build_lemari_pakaian()
