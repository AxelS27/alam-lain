r"""Desa Jagad Liya (1996) — Reusable Hero Prop #24:
HT (Handy Talky / Walkie-Talkie) ala 1996 (Motorola GP300 / Kenwood / Icom style).

Exports 1 clean standalone Roblox-ready GLB:
  - build/meshes/prop_ht_1996_high.glb
    * MeshPart: prop_ht_1996
    * Origin at bottom-center (0, 0, 0), front facing -Y
    * Dimensions: ~0.064m W x 0.042m D x 0.145m H main body (+ 0.155m antenna, ~0.30m total H)
    * 1024px baked PBR textures (color, roughness, normal)

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_ht_1996.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PIECES_DIR = os.path.dirname(SCRIPT_DIR)
BLENDER_DIR = os.path.dirname(PIECES_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_ht_1996")


# =============================================================================
# GEOMETRY HELPERS (Closed Solids, Cylinders, Normal Fix)
# =============================================================================
def box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.001, mat_idx=0):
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


def cyl_y_m(bm, cx, y0, y1, cz, radius, segs=8, mat_idx=0):
    """Closed solid cylinder aligned along the Y axis (front-back)."""
    depth = y1 - y0
    if depth <= 1e-5 or radius <= 1e-5:
        return
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    verts = ret["verts"]
    rot = Matrix.Rotation(math.pi * 0.5, 4, "X")
    cy = (y0 + y1) * 0.5
    for v in verts:
        v.co = (rot @ v.co) + Vector((cx, cy, cz))
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_idx


def cyl_z_m(bm, cx, cy, z0, z1, r1, r2=None, segs=12, mat_idx=0):
    """Closed solid cylinder/frustum aligned along the Z axis."""
    depth = z1 - z0
    if depth <= 1e-5:
        return
    if r2 is None:
        r2 = r1
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r1,
        radius2=r2,
        depth=depth,
    )
    verts = ret["verts"]
    cz = (z0 + z1) * 0.5
    for v in verts:
        v.co = v.co + Vector((cx, cy, cz))
    for f in {f for v in verts for f in v.link_faces}:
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
# MATERIALS & BAKING
# =============================================================================
def make_ht_materials():
    """Materials for HT 1996 (0..8)."""
    specs = [
        ("ht_abs_body",    "#222427", 0.56, 0.0),  # 0: Matte dark-charcoal ABS main casing
        ("ht_battery",     "#1C1E20", 0.62, 0.0),  # 1: Detachable lower battery pack & grip ribs
        ("ht_recess_dark", "#141517", 0.78, 0.0),  # 2: Speaker recess, battery seam, LCD bezel, mic hole
        ("ht_rubber_ant",  "#1A1B1D", 0.68, 0.0),  # 3: Flexible rubber-ducky antenna & rotary knobs
        ("ht_ptt_rubber",  "#2F3236", 0.64, 0.0),  # 4: Ribbed rubber PTT & monitor side buttons
        ("ht_keypad_btn",  "#323539", 0.48, 0.0),  # 5: Tactile 4x3 rubber keypad buttons
        ("ht_badge_metal", "#8A9096", 0.28, 0.0),  # 6: Subtle silver-grey brand badge strip
        ("ht_lcd_glass",   "#6F7D6A", 0.18, 0.0),  # 7: Vintage green-grey backlit/monochrome LCD window
        ("ht_led_red",     "#B83028", 0.22, 0.0),  # 8: Top red/green status LED indicator dot
        ("ht_belt_clip",   "#3E4145", 0.34, 0.0),  # 9: Spring-loaded gunmetal belt clip
    ]
    mats = []
    for name, hx, r, met in specs:
        m = kl.make_matte_material(name, hx, roughness=r, metallic=met)
        m.diffuse_color = kl.hex_to_linear(hx)
        mats.append(m)
    return mats


def finalize_mesh_clean(name, bm, mats, loc=(0.0, 0.0, 0.0)):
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
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def validate_obj(obj, max_tris=2500):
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
    assert nm == 0 and inv == 0 and has_uv and tr <= max_tris, (
        f"Validation failed: non_man={nm}, inv_isl={inv}, uv={has_uv}, tris={tr}"
    )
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


# =============================================================================
# BUILD HT 1996 (0.064m W x 0.042m D x 0.145m H body + 0.155m antenna, front -Y)
# =============================================================================
def build_ht_1996():
    mats = make_ht_materials()
    bm = bmesh.new()

    # 1. Detachable Lower Battery Pack (z = 0.000 .. 0.042) + Seam Groove (z = 0.042 .. 0.044)
    box_m(bm, -0.0315, 0.0315, -0.0205, 0.0205, 0.000, 0.042, bevel_m=0.0025, mat_idx=1)
    # Recessed battery seam collar
    box_m(bm, -0.0300, 0.0300, -0.0190, 0.0190, 0.041, 0.045, bevel_m=0.0005, mat_idx=2)
    # Rear battery release latch tab (+Y)
    box_m(bm, -0.0085, 0.0085, 0.0185, 0.0225, 0.039, 0.049, bevel_m=0.0008, mat_idx=1)

    # 2. Main Chunky ABS Casing (z = 0.044 .. 0.142) + Stepped Top Shoulder (z = 0.140 .. 0.145)
    box_m(bm, -0.0320, 0.0320, -0.0210, 0.0210, 0.044, 0.142, bevel_m=0.0030, mat_idx=0)
    box_m(bm, -0.0295, 0.0295, -0.0190, 0.0190, 0.140, 0.145, bevel_m=0.0018, mat_idx=0)

    # Right side (+X) subtle tactile grip ribs
    for i in range(4):
        rz = 0.056 + i * 0.008
        box_m(bm, 0.0308, 0.0332, -0.011, 0.011, rz, rz + 0.0032, bevel_m=0.0006, mat_idx=1)

    # 3. Top-Right Tapered Rubber-Ducky Helical Antenna (z = 0.145 .. 0.300)
    ant_x, ant_y = 0.0175, 0.000
    # Ribbed base collar (3 stacked rings)
    cyl_z_m(bm, ant_x, ant_y, 0.144, 0.151, 0.0088, 0.0085, segs=12, mat_idx=3)
    cyl_z_m(bm, ant_x, ant_y, 0.151, 0.158, 0.0076, 0.0076, segs=12, mat_idx=3)
    cyl_z_m(bm, ant_x, ant_y, 0.158, 0.165, 0.0080, 0.0068, segs=12, mat_idx=3)
    # Tapered flexible helical mast
    cyl_z_m(bm, ant_x, ant_y, 0.164, 0.293, 0.0058, 0.0030, segs=10, mat_idx=3)
    # Rounded antenna tip cap
    cyl_z_m(bm, ant_x, ant_y, 0.292, 0.300, 0.0032, 0.0018, segs=10, mat_idx=3)

    # 4. Top-Left Twin Knurled Rotary Knobs (Channel Selector & Power/Volume) + LED Dot
    # Channel selector knob (inner-left)
    cyl_z_m(bm, -0.0045, 0.000, 0.144, 0.148, 0.0074, 0.0074, segs=12, mat_idx=1)
    cyl_z_m(bm, -0.0045, 0.000, 0.147, 0.165, 0.0068, 0.0062, segs=12, mat_idx=3)
    # Power/Volume knob (outer-left)
    cyl_z_m(bm, -0.0205, 0.000, 0.144, 0.148, 0.0066, 0.0066, segs=12, mat_idx=1)
    cyl_z_m(bm, -0.0205, 0.000, 0.147, 0.162, 0.0060, 0.0054, segs=12, mat_idx=3)
    # Red status LED indicator dot on top-front shoulder
    cyl_z_m(bm, -0.0125, -0.0155, 0.144, 0.1475, 0.0020, 0.0018, segs=8, mat_idx=8)

    # 5. Front Face (-Y) Details
    # Speaker grille recessed backing (z = 0.110 .. 0.138)
    box_m(bm, -0.0225, 0.0225, -0.0222, -0.0195, 0.110, 0.138, bevel_m=0.0008, mat_idx=2)
    # 5 horizontal speaker louver slats
    for s_i in range(5):
        sz = 0.112 + s_i * 0.0056
        box_m(bm, -0.0235, 0.0235, -0.0232, -0.0212, sz, sz + 0.0024, bevel_m=0.0004, mat_idx=0)

    # Small mic pinhole (left of badge)
    cyl_y_m(bm, -0.0175, -0.0226, -0.0205, 0.1035, 0.0016, segs=8, mat_idx=2)
    # Subtle silver-grey brand badge strip
    box_m(bm, -0.0110, 0.0215, -0.0226, -0.0205, 0.1010, 0.1065, bevel_m=0.0005, mat_idx=6)

    # Vintage green-grey monochrome LCD window (z = 0.082 .. 0.098)
    box_m(bm, -0.0215, 0.0215, -0.0224, -0.0200, 0.0815, 0.0980, bevel_m=0.0007, mat_idx=2)
    box_m(bm, -0.0185, 0.0185, -0.0230, -0.0214, 0.0835, 0.0960, bevel_m=0.0004, mat_idx=7)

    # Classic 1996 4x3 tactile rubber keypad (z = 0.048 .. 0.078)
    for row in range(4):
        bz0 = 0.0725 - row * 0.0072
        for col in range(3):
            bx0 = -0.0175 + col * 0.0128
            box_m(
                bm,
                bx0, bx0 + 0.0094,
                -0.0234, -0.0205,
                bz0, bz0 + 0.0048,
                bevel_m=0.0006,
                mat_idx=5,
            )

    # 6. Left Side (-X) Controls: Ribbed Rubber PTT Button + Monitor Button
    # PTT base pad
    box_m(bm, -0.0352, -0.0310, -0.0095, 0.0095, 0.088, 0.124, bevel_m=0.0012, mat_idx=4)
    # 4 horizontal tactile grip ribs on PTT
    for r_i in range(4):
        pz = 0.093 + r_i * 0.0076
        box_m(bm, -0.0365, -0.0345, -0.0075, 0.0075, pz, pz + 0.0028, bevel_m=0.0004, mat_idx=4)
    # Monitor / squelch button below PTT
    box_m(bm, -0.0344, -0.0310, -0.0065, 0.0065, 0.068, 0.080, bevel_m=0.0010, mat_idx=4)

    # 7. Back (+Y) Spring-Loaded Metal Belt Clip
    # Hinge mount block
    box_m(bm, -0.013, 0.013, 0.020, 0.0265, 0.108, 0.124, bevel_m=0.0012, mat_idx=9)
    # Vertical spring-steel clip arm
    box_m(bm, -0.011, 0.011, 0.0245, 0.0285, 0.056, 0.122, bevel_m=0.0010, mat_idx=9)
    # Flared bottom lip
    box_m(bm, -0.011, 0.011, 0.0265, 0.0315, 0.049, 0.057, bevel_m=0.0010, mat_idx=9)

    return finalize_mesh_clean("prop_ht_1996", bm, mats)


def setup_studio_render(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 800
    scene.render.resolution_y = 800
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
        ("Key", (-0.9, -1.1, 1.2), 45.0),
        ("Fill", (1.0, -0.8, 0.8), 22.0),
        ("Rim", (0.1, 1.1, 0.9), 20.0),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 1.0
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.14)) - Vector(loc)).to_track_quat("-Z", "Y")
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
    ht = build_ht_1996()
    print("\n=== PROP HT 1996 VALIDATION ===")
    validate_obj(ht, max_tris=2500)

    bake_single_pbr(ht, "prop_ht_1996", res=1024, samples=18)

    glb_path = os.path.join(MESH_DIR, "prop_ht_1996_high.glb")
    kl.select_only(ht)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"Exported GLB -> {glb_path}")

    # 3/4 Hero Preview Render (front-left 3/4 so PTT side button + front face + knobs + antenna are all visible)
    cam = setup_studio_render(bpy.context.scene)
    cam.location = Vector((-0.34, -0.52, 0.25))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((0.0, 0.0, 0.145)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 55.0
    prev_path = os.path.join(PREV_DIR, "01_hero_34.png")
    bpy.context.scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered hero preview -> {prev_path}")


if __name__ == "__main__":
    main()
