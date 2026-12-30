r"""Desa Jagad Liya (1996) — Reusable Hero Door Kit (4 Indonesian 1996 Door Types).

Standardized Cutout Dimensions (Blender Studs; 1 stud = 0.28 m; 4.0x scale in Roblox Studio):
  1. Door_Double_Front_1996 : Cutout 6.0W x 8.2H (frame + hinged door_L + hinged door_R + transom grille)
  2. Door_Single_Panel_1996 : Cutout 4.8W x 8.0H (frame + hinged 3-panel door + angin-angin + brass hardware)
  3. Door_Wood_Plank_1996   : Cutout 4.8W x 8.0H (frame + hinged vertical-plank Z-braced rustic door + iron hardware)
  4. Door_Bathroom_1996     : Cutout 4.8W x 8.0H (frame + hinged panel + lower krepyak moisture vent + slide bolt)

All door leaves have their object origin directly on the hinge axis so Roblox DoorService
can swing them cleanly via TweenService!

Run LIVE inside active Blender (via MCP execute_blender_code):
  exec(open(r"d:\Coding\testing-gemini\scripts\blender\pieces\doors_1996_kit.py").read())
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

ROOT_DIR = r"d:\Coding\testing-gemini"
BLENDER_DIR = os.path.join(ROOT_DIR, "scripts", "blender")
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD
BLEND_OUT = os.path.join(ROOT_DIR, "build", "doors_1996_kit_master.blend")
WALL_T = 1.00  # Standard wall thickness that kusen frames straddle cleanly on both sides


def _clear_and_get_bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (300, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def _make_wood(name, hex_a, hex_b, rough=0.84):
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (14.0, 14.0, 1.8)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.68
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = kl.hex_to_linear(hex_a)
    mix.inputs["B"].default_value = kl.hex_to_linear(hex_b)
    nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_materials():
    mats = [
        _make_wood("door_teak_dark",   "#382315", "#523622", 0.85),  # 0: teak_d (kusen & stiles)
        _make_wood("door_teak_mid",    "#563823", "#734F35", 0.82),  # 1: teak_m (panels)
        _make_wood("door_plank_rustic","#4C3726", "#664C35", 0.90),  # 2: rustic (plank door)
        kl.make_matte_material("door_brass", "#A88B4D", 0.36, 0.85), # 3: brass
        kl.make_matte_material("door_iron",  "#303234", 0.62, 0.80), # 4: iron
    ]
    mi = {"teak_d": 0, "teak_m": 1, "rustic": 2, "brass": 3, "iron": 4}
    return mats, mi


def build_kusen(name, center_x, width, height, mats, mi, with_transom=False, wood_key="teak_d"):
    """Moulded dark teak kusen casing proud on both front & back faces of a 1.0-stud wall."""
    bm = bmesh.new()
    m = mi[wood_key]
    ft = 0.42
    fd = WALL_T + 0.30  # Straddles 1.0-stud wall with 0.15-stud proud trim on both sides

    # Left & Right jambs
    kl.add_box(bm, (ft, fd, height + 0.10), (-width * 0.5 - ft * 0.5 + 0.04, 0.0, height * 0.5 + 0.05), bevel_studs=0.04, mat_index=m)
    kl.add_box(bm, (ft, fd, height + 0.10), ( width * 0.5 + ft * 0.5 - 0.04, 0.0, height * 0.5 + 0.05), bevel_studs=0.04, mat_index=m)
    # Top header & decorative stepped architrave cap
    kl.add_box(bm, (width + ft * 2.0 + 0.10, fd, ft), (0.0, 0.0, height + ft * 0.5), bevel_studs=0.04, mat_index=m)
    kl.add_box(bm, (width + ft * 2.4, fd + 0.14, 0.22), (0.0, 0.0, height + ft + 0.10), bevel_studs=0.03, mat_index=m)
    # Inner door-stop rabbet strip
    kl.add_box(bm, (0.14, 0.18, height), (-width * 0.5 + 0.06, 0.16, height * 0.5), mat_index=m)
    kl.add_box(bm, (0.14, 0.18, height), ( width * 0.5 - 0.06, 0.16, height * 0.5), mat_index=m)
    # Bottom threshold sill
    kl.add_box(bm, (width + ft * 2.0, fd + 0.16, 0.18), (0.0, 0.0, 0.09), bevel_studs=0.03, mat_index=m)

    if with_transom:
        # Upper bovenlicht transom box with vertical wooden bars
        th = 1.25
        tz = height + ft + th * 0.5
        kl.add_box(bm, (ft, fd, th), (-width * 0.5 - ft * 0.5 + 0.04, 0.0, tz), bevel_studs=0.03, mat_index=m)
        kl.add_box(bm, (ft, fd, th), ( width * 0.5 + ft * 0.5 - 0.04, 0.0, tz), bevel_studs=0.03, mat_index=m)
        kl.add_box(bm, (width + ft * 2.2, fd + 0.12, 0.36), (0.0, 0.0, height + ft + th + 0.16), bevel_studs=0.04, mat_index=m)
        n_bars = 7
        for i in range(1, n_bars):
            bx = -width * 0.5 + width * (i / n_bars)
            kl.add_box(bm, (0.16, 0.24, th - 0.12), (bx, 0.0, tz), bevel_studs=0.02, mat_index=mi["teak_m"])

    obj = kl.finalize_mesh(name, bm, mats)
    obj.location = Vector((center_x, 0.0, 0.0)) * STUD
    return obj


def build_panel_leaf(name, hinge_x, width, height, flip_dir, mats, mi, is_double=False, is_bathroom=False):
    """High-detail Indonesian teak paneled door leaf with hinge origin at (0,0,0)."""
    bm = bmesh.new()
    thick = 0.28
    s = flip_dir

    def dbox(u, v, z, du, dv, dz, bev=0.025, m=mi["teak_m"]):
        kl.add_box(bm, (du, dv, dz), (s * u, v, z), bevel_studs=bev, mat_index=m)

    # Core leaf (tight width - 0.01 so double doors close flush with zero center gap)
    dbox(width * 0.5, 0.0, height * 0.5 + 0.08, width - 0.01, thick, height - 0.18, bev=0.02, m=mi["teak_m"])

    # Outer stiles + 4 horizontal rails
    stile_w = 0.42 if not is_double else 0.36
    dbox(stile_w * 0.5 + 0.02, 0.0, height * 0.5 + 0.08, stile_w, thick + 0.14, height - 0.18, bev=0.03, m=mi["teak_d"])
    dbox(width - stile_w * 0.5 - 0.02, 0.0, height * 0.5 + 0.08, stile_w, thick + 0.14, height - 0.18, bev=0.03, m=mi["teak_d"])
    for rz, rh in [(0.06, 0.65), (0.43, 0.55), (0.81, 0.40), (0.95, 0.48)]:
        dbox(width * 0.5, 0.0, height * rz + 0.08, width - 0.16, thick + 0.14, rh, bev=0.03, m=mi["teak_d"])

    inner_w = width - 2 * stile_w - 0.16
    if is_bathroom:
        # Upper solid raised panel + Lower slatted krepyak moisture louvers
        dbox(width * 0.5, 0.0, height * 0.62 + 0.08, inner_w - 0.14, thick + 0.12, height * 0.28, bev=0.04, m=mi["teak_m"])
        for k in range(7):
            lz = height * (0.12 + k * 0.038) + 0.08
            kl.add_box(bm, (inner_w - 0.10, 0.26, 0.14), (s * width * 0.5, 0.0, lz), rot_euler=(math.radians(28), 0, 0), bevel_studs=0.015, mat_index=mi["teak_d"])
    else:
        # Upper 2 vertical raised panels + center muntin (or 1 tall panel on narrow double leaf)
        if inner_w > 2.2:
            dbox(width * 0.5, 0.0, height * 0.62 + 0.08, 0.28, thick + 0.12, height * 0.34, bev=0.025, m=mi["teak_d"])
            sub_w = (inner_w - 0.34) * 0.5
            for su in [stile_w + 0.08 + sub_w * 0.5, width - stile_w - 0.08 - sub_w * 0.5]:
                dbox(su, 0.0, height * 0.62 + 0.08, sub_w - 0.12, thick + 0.12, height * 0.28, bev=0.04, m=mi["teak_m"])
        else:
            dbox(width * 0.5, 0.0, height * 0.62 + 0.08, inner_w - 0.14, thick + 0.12, height * 0.28, bev=0.04, m=mi["teak_m"])
        # Lower wide raised panel
        dbox(width * 0.5, 0.0, height * 0.24 + 0.08, inner_w - 0.14, thick + 0.12, height * 0.27, bev=0.04, m=mi["teak_m"])

    # Upper ventilation louvers (angin-angin)
    for k in range(3):
        lz = height * (0.855 + k * 0.03) + 0.08
        dbox(width * 0.5, 0.0, lz, inner_w - 0.10, thick + 0.06, 0.11, bev=0.015, m=mi["teak_d"])

    # Center astragal strip on left leaf of double door
    if is_double and flip_dir > 0:
        dbox(width - 0.02, -thick * 0.5 - 0.05, height * 0.5 + 0.08, 0.22, 0.10, height - 0.18, bev=0.02, m=mi["teak_d"])

    # Brass Escutcheon Backplate + Curved Lever Handle + Keyhole (both sides)
    hu = width - 0.46
    dbox(hu, 0.0, height * 0.44 + 0.08, 0.22, thick + 0.18, 0.76, bev=0.02, m=mi["brass"])
    for sv in (-1, 1):
        dbox(hu - 0.16, sv * (thick * 0.5 + 0.18), height * 0.46 + 0.08, 0.46, 0.10, 0.10, bev=0.025, m=mi["brass"])
        dbox(hu, sv * (thick * 0.5 + 0.11), height * 0.46 + 0.08, 0.12, 0.14, 0.12, bev=0.015, m=mi["brass"])

    # 3 Brass Barrel Hinges along hinge edge (u = 0.03)
    for hz in [0.14, 0.50, 0.86]:
        dbox(0.03, 0.0, height * hz + 0.08, 0.14, thick + 0.16, 0.48, bev=0.025, m=mi["brass"])

    obj = kl.finalize_mesh(name, bm, mats)
    obj.location = Vector((hinge_x, 0.0, 0.0)) * STUD
    return obj


def _add_mitered_brace(bm, x0, z0, x1, z1, brace_w, y_center, y_thick, mat_idx):
    """True horizontal-cut parallelogram Z-brace: 0.00 gap AND 0.00 overlap against horizontal battens!"""
    hw = brace_w * 0.5 * STUD
    hy = y_thick * 0.5 * STUD
    yc = y_center * STUD
    xa, za, xb, zb = x0 * STUD, z0 * STUD, x1 * STUD, z1 * STUD
    # Front (y - hy) and Back (y + hy) 4 corners
    vf = [bm.verts.new((xa - hw, yc - hy, za)), bm.verts.new((xa + hw, yc - hy, za)),
          bm.verts.new((xb + hw, yc - hy, zb)), bm.verts.new((xb - hw, yc - hy, zb))]
    vb = [bm.verts.new((xa - hw, yc + hy, za)), bm.verts.new((xa + hw, yc + hy, za)),
          bm.verts.new((xb + hw, yc + hy, zb)), bm.verts.new((xb - hw, yc + hy, zb))]
    bm.faces.new(list(reversed(vf))).material_index = mat_idx
    bm.faces.new(vb).material_index = mat_idx
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((vf[i], vf[j], vb[j], vb[i])).material_index = mat_idx


def build_plank_leaf(name, hinge_x, width, height, mats, mi):
    """Rustic 1996 rural Javanese vertical-plank door: rich framed front (-Y) + mitered Z-brace back (+Y)."""
    bm = bmesh.new()
    thick = 0.26
    # Solid inner tongue-and-groove backing so zero daylight leaks between plank bevels
    kl.add_box(bm, (width - 0.04, 0.10, height - 0.20), (width * 0.5, 0.0, height * 0.5 + 0.08), mat_index=mi["teak_d"])
    n_planks = 5
    pw = (width - 0.02) / n_planks
    for i in range(n_planks):
        px = (i + 0.5) * pw + 0.01
        kl.add_box(bm, (pw - 0.02, thick, height - 0.18), (px, 0.0, height * 0.5 + 0.08), bevel_studs=0.03, mat_index=mi["teak_m"])

    # FRONT FACE (-Y): Beveled perimeter timber frame (stiles + top/mid/bottom rails) so front & back are equally detailed!
    fy = -thick * 0.5 - 0.055
    stile_w = 0.36
    kl.add_box(bm, (stile_w, 0.11, height - 0.22), (stile_w * 0.5 + 0.04, fy, height * 0.5 + 0.08), bevel_studs=0.025, mat_index=mi["teak_d"])
    kl.add_box(bm, (stile_w, 0.11, height - 0.22), (width - stile_w * 0.5 - 0.04, fy, height * 0.5 + 0.08), bevel_studs=0.025, mat_index=mi["teak_d"])
    for rz, rh in [(0.06, 0.52), (0.48, 0.44), (0.93, 0.48)]:
        kl.add_box(bm, (width - 0.16, 0.11, rh), (width * 0.5, fy, height * rz + 0.08), bevel_studs=0.025, mat_index=mi["teak_d"])

    # BACK FACE (+Y): 3 Horizontal backing battens + true mitered zero-overlap Z-braces
    batten_y = thick * 0.5 + 0.09
    bh = 0.50
    for rz in [0.16, 0.50, 0.84]:
        kl.add_box(bm, (width - 0.28, 0.18, bh), (width * 0.5, batten_y, height * rz + 0.08), bevel_studs=0.03, mat_index=mi["teak_d"])
    z_b1_top = height * 0.16 + 0.08 + bh * 0.5
    z_b2_bot = height * 0.50 + 0.08 - bh * 0.5
    z_b2_top = height * 0.50 + 0.08 + bh * 0.5
    z_b3_bot = height * 0.84 + 0.08 - bh * 0.5
    _add_mitered_brace(bm, 0.55, z_b1_top, width - 0.85, z_b2_bot, 0.42, batten_y - 0.01, 0.16, mi["teak_d"])
    _add_mitered_brace(bm, 0.55, z_b2_top, width - 0.55, z_b3_bot, 0.42, batten_y - 0.01, 0.16, mi["teak_d"])

    # Forged Iron Strap Hinges w/ raised bolt studs (front face -Y, sitting cleanly over front frame)
    for hz in [0.18, 0.82]:
        kl.add_box(bm, (1.65, 0.08, 0.28), (0.85, fy - 0.06, height * hz + 0.08), bevel_studs=0.015, mat_index=mi["iron"])
        for bx in [0.45, 0.95, 1.45]:
            kl.add_box(bm, (0.09, 0.06, 0.09), (bx, fy - 0.10, height * hz + 0.08), bevel_studs=0.01, mat_index=mi["iron"])
        kl.add_box(bm, (0.16, thick + 0.24, 0.46), (0.04, 0.0, height * hz + 0.08), bevel_studs=0.02, mat_index=mi["iron"])

    # Forged Iron Escutcheon Backplate + Lever Handle on BOTH sides (below middle rail/batten, zero overlap!)
    hu = width - 0.48
    kl.add_box(bm, (0.24, 0.07, 0.78), (hu, fy - 0.055, height * 0.41 + 0.08), bevel_studs=0.015, mat_index=mi["iron"])
    kl.add_box(bm, (0.44, 0.10, 0.10), (hu - 0.14, fy - 0.18, height * 0.42 + 0.08), bevel_studs=0.02, mat_index=mi["iron"])
    kl.add_box(bm, (0.12, 0.14, 0.12), (hu, fy - 0.11, height * 0.42 + 0.08), bevel_studs=0.01, mat_index=mi["iron"])

    kl.add_box(bm, (0.24, 0.07, 0.78), (hu, thick * 0.5 + 0.04, height * 0.39 + 0.08), bevel_studs=0.015, mat_index=mi["iron"])
    kl.add_box(bm, (0.44, 0.10, 0.10), (hu - 0.14, thick * 0.5 + 0.16, height * 0.40 + 0.08), bevel_studs=0.02, mat_index=mi["iron"])
    kl.add_box(bm, (0.12, 0.14, 0.12), (hu, thick * 0.5 + 0.10, height * 0.40 + 0.08), bevel_studs=0.01, mat_index=mi["iron"])

    obj = kl.finalize_mesh(name, bm, mats)
    obj.location = Vector((hinge_x, 0.0, 0.0)) * STUD
    return obj


def build_all_live():
    # Clear current scene cleanly (works live inside active Blender!)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    mats, mi = make_materials()
    all_objs = []

    # 1. Door_Double_Front_1996 (at X = -14.0)
    x1 = -14.0
    all_objs.append(build_kusen("Door_Double_Front_Kusen", x1, 6.0, 8.2, mats, mi, with_transom=True))
    all_objs.append(build_panel_leaf("Door_Double_Front_L", x1 - 3.0, 3.0, 8.2, +1, mats, mi, is_double=True))
    all_objs.append(build_panel_leaf("Door_Double_Front_R", x1 + 3.0, 3.0, 8.2, -1, mats, mi, is_double=True))

    # 2. Door_Single_Panel_1996 (at X = -4.0)
    x2 = -4.0
    all_objs.append(build_kusen("Door_Single_Panel_Kusen", x2, 4.8, 8.0, mats, mi, with_transom=False))
    all_objs.append(build_panel_leaf("Door_Single_Panel_Leaf", x2 - 2.4, 4.8, 8.0, +1, mats, mi))

    # 3. Door_Wood_Plank_1996 (at X = +5.0)
    x3 = 5.0
    all_objs.append(build_kusen("Door_Wood_Plank_Kusen", x3, 4.8, 8.0, mats, mi, with_transom=False))
    all_objs.append(build_plank_leaf("Door_Wood_Plank_Leaf", x3 - 2.4, 4.8, 8.0, mats, mi))

    # 4. Door_Bathroom_1996 (at X = +14.0)
    x4 = 14.0
    all_objs.append(build_kusen("Door_Bathroom_Kusen", x4, 4.8, 8.0, mats, mi, with_transom=False))
    all_objs.append(build_panel_leaf("Door_Bathroom_Leaf", x4 - 2.4, 4.8, 8.0, +1, mats, mi, is_bathroom=True))

    total_tris = 0
    for obj in all_objs:
        rep = kl.validate_piece(obj, max_tris=10000, require_closed=True)
        total_tris += rep["triangles"]
        print(f"[VALIDATED] {rep['name']}: tris={rep['triangles']} non_man={rep['nonManifoldEdges']} inv={rep['invertedIslands']}")
    print(f"[DOOR KIT TOTAL] {total_tris} tris across 4 reusable doors")

    # Lighting + World for live Material Preview
    scene = bpy.context.scene
    if not scene.world:
        scene.world = bpy.data.worlds.new("StudioWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs["Strength"].default_value = 1.2

    sun_data = bpy.data.lights.new("Sun", type="SUN")
    sun_data.energy = 2.4
    sun_obj = bpy.data.objects.new("Sun", sun_data)
    scene.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = Euler((math.radians(48), math.radians(15), math.radians(35)), "XYZ")

    # Switch active Blender 3D viewports to MATERIAL + Backface Culling + Frame All!
    bpy.ops.object.select_all(action="DESELECT")
    for obj in all_objs:
        obj.select_set(True)
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"
                        space.shading.show_backface_culling = True
                for region in area.regions:
                    if region.type == "WINDOW":
                        with bpy.context.temp_override(window=win, area=area, region=region):
                            bpy.ops.view3d.view_selected()
    bpy.ops.object.select_all(action="DESELECT")

    kl.ensure_dir(os.path.dirname(BLEND_OUT))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[LIVE BUILD COMPLETE] Saved {BLEND_OUT}")


if __name__ == "__main__":
    build_all_live()
