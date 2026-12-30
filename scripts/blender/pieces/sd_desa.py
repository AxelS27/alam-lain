"""Desa Wening — 10. SD Desa (Rural Central Java Elementary School — 3 Classrooms).

Reference: docs/concept/ref_3d_sd_desa.jpg (Orthographic Front + Side elevations)
Measured Reference Proportions:
- Front Elevation W/H: 2.402 | Side Elevation D/H: 1.421
- Continuous grey weathered concrete plinth extending into front 4-column
  corridor (selasar depan) with 3 entry steps & rear open walkway (selasar belakang)
- Exact 3 identical classroom bays: each has 1 dark-brown wood door (+ transom)
  on right and 1 3-part framed school window (+ upper jalusi slats) on left
- Cream-off-white weathered plaster walls with corner pilasters & side gable vents
- Double terracotta clay-tile roof tier: front porch canopy + tall main gable roof
  with stepped tile courses, raised terracotta verge caps (ban-banan) & ridge cap

Budget: <= 4,500 tris combined (Hero Landmark tier, docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)

Editable Separated MeshParts (in build/meshes/sd_desa_high.glb):
1. sd_desa_high     — Concrete plinth/corridors/steps, 4 columns w/ bases & capitals,
                      3-classroom walls w/ TRUE door/window/vent cutouts, 2 interior
                      partition walls, timber rafters/purlins, double terracotta roofs.
2. sd_door_1/2/3    — 3 individually hinged classroom doors (hinge pivot; 0.00 closed!).
3. sd_windows       — Door frames/transoms, 3+3 3-bay window frames/louvers, 2 side vents.
4. sd_props         — 3 classroom chalkboards, 3 teacher desks & 6 student desks.
5. sd_glass         — Clear transparent glass panes inside all 6 classroom cutout windows.
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")

# ---------------------------------------------------------------------------
# Reference-Calibrated Dimensions (studs; Front = -Y, Roof Ridge along X)
# Exact orthographic W/H = 2.402, D/H = 1.421 -> 86.4W x 49.0D x 36.0H!
# ---------------------------------------------------------------------------
HX = 42.00                 # 84.0 studs building X width (3 classrooms x 28 studs!)
WALL_T = 0.90

Y_WALL0 = -7.20            # Front classroom wall outer face (-Y)
Y_WALL1 = +19.20           # Back classroom wall outer face (+Y -> 24.6D interior!)
Y_MID = (Y_WALL0 + Y_WALL1) * 0.5   # +6.00
PORCH_Y0 = -17.00          # Front corridor edge (-Y -> 9.8D walkway!)
REAR_Y1 = +29.20           # Rear concrete terrace edge (+Y -> 10.0D rear walkway!)

DECK_Z = 2.20              # Raised concrete plinth top height
WALL_TOP_Z = 21.40         # Main classroom eave wall-plate top
AWN_BOT_Z = 15.80          # Front porch column header & lower canopy eave
AWN_TOP_Z = 18.60          # Where porch awning meets main front wall (3.0 clerestory below main eave!)
RIDGE_Z = 35.80            # Main gable ridge height

ROOF_HX = HX + 1.60        # 43.60 roof edge -> 87.20 total width
MAIN_EAVE_FRONT_Y = Y_WALL0 - 3.00   # -10.20 (slightly behind porch canopy edge)
MAIN_EAVE_BACK_Y = Y_WALL1 + 3.20    # +22.40
MAIN_EAVE_Z = 20.50

AWN_FRONT_Y = PORCH_Y0 - 2.00        # -19.00 overhang past front columns!
AWN_BACK_Y = Y_WALL0 - 0.15

# 3 Classroom Bay Centers: -27.5, 0.0, +27.5 (each bay ~27.3 wide between pilasters!)
BAY_CENTERS = (-27.4, 0.0, +27.4)
COL_XS = (-HX + 0.55, -13.70, +13.70, +HX - 0.55)

# Openings per classroom bay (local offset relative to bay_cx):
# Window left of door (local [-10.0 .. +0.8] = 10.8W), Door right of window (local [+3.8 .. +8.8] = 5.0W!)
DOOR_REL_C = +6.30
DOOR_W = 4.90              # Frame outer -> clear 4.30W!
DOOR_H = 8.40              # Clear dh = 8.05H >= 7.0H R15 threshold!
TRANSOM_Z1 = 12.60
FRM_T = 0.30

WIN_REL_C = -4.60
WIN_W = 10.80              # Wide 3-part classroom window!
WIN_Z0 = 6.20
WIN_Z1 = 12.60


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.50, ao_strength=0.40):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = ao_dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [(0.0, (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength, 1.0)), (0.85, (1.0, 1.0, 1.0, 1.0))])
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
    nt.links.new(color_socket, mix.inputs[6]); nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    return mix.outputs[2]


def add_wall_with_cutouts(bm, axis: str, pos: float, span_min: float, span_max: float,
                          z_bot: float, z_top: float, thick: float, openings: list, mat_index: int):
    u_cuts = sorted({span_min, span_max} | {op[0] for op in openings} | {op[1] for op in openings})
    for i in range(len(u_cuts) - 1):
        u0, u1 = u_cuts[i], u_cuts[i + 1]
        if u1 - u0 < 0.02:
            continue
        uc, uw = (u0 + u1) * 0.5, u1 - u0
        voids = sorted([(op[2], op[3]) for op in openings if op[0] <= u0 + 1e-4 and op[1] >= u1 - 1e-4])
        z_cur = z_bot
        solid_spans = []
        for vz0, vz1 in voids:
            if vz0 > z_cur + 0.02:
                solid_spans.append((z_cur, vz0))
            z_cur = max(z_cur, vz1)
        if z_top > z_cur + 0.02:
            solid_spans.append((z_cur, z_top))
        for za, zb in solid_spans:
            sz, zc = zb - za, (za + zb) * 0.5
            if axis == "X":
                kl.add_box(bm, (uw, thick, sz), (uc, pos, zc), mat_index=mat_index)
            else:
                kl.add_box(bm, (thick, uw, sz), (pos, uc, zc), mat_index=mat_index)


def add_sloped_roof_strip(bm, x0_s: float, x1_s: float, y_top: float, z_top: float,
                          y_bot: float, z_bot: float, thick_z: float, mat_index: int):
    x0, x1 = x0_s * STUD, x1_s * STUD
    v = [
        bm.verts.new((x0, y_top * STUD, z_top * STUD)),
        bm.verts.new((x1, y_top * STUD, z_top * STUD)),
        bm.verts.new((x1, y_bot * STUD, z_bot * STUD)),
        bm.verts.new((x0, y_bot * STUD, z_bot * STUD)),
        bm.verts.new((x0, y_top * STUD, (z_top + thick_z) * STUD)),
        bm.verts.new((x1, y_top * STUD, (z_top + thick_z) * STUD)),
        bm.verts.new((x1, y_bot * STUD, (z_bot + thick_z) * STUD)),
        bm.verts.new((x0, y_bot * STUD, (z_bot + thick_z) * STUD)),
    ]
    faces = [
        bm.faces.new([v[3], v[2], v[1], v[0]]),
        bm.faces.new([v[4], v[5], v[6], v[7]]),
        bm.faces.new([v[0], v[1], v[5], v[4]]),
        bm.faces.new([v[2], v[3], v[7], v[6]]),
        bm.faces.new([v[3], v[0], v[4], v[7]]),
        bm.faces.new([v[1], v[2], v[6], v[5]]),
    ]
    for f in faces:
        f.material_index = mat_index


def add_gable_triangle_fill(bm, x_center: float, thick: float, y_left: float, y_apex: float,
                            y_right: float, z_base: float, z_apex: float, mat_index: int):
    xa, xb = (x_center - thick * 0.5) * STUD, (x_center + thick * 0.5) * STUD
    yl, ya, yr = y_left * STUD, y_apex * STUD, y_right * STUD
    zb, za = z_base * STUD, z_apex * STUD
    v = [
        bm.verts.new((xa, yl, zb)), bm.verts.new((xa, yr, zb)), bm.verts.new((xa, ya, za)),
        bm.verts.new((xb, yl, zb)), bm.verts.new((xb, yr, zb)), bm.verts.new((xb, ya, za)),
    ]
    faces = [
        bm.faces.new([v[0], v[1], v[2]]),
        bm.faces.new([v[5], v[4], v[3]]),
        bm.faces.new([v[0], v[3], v[4], v[1]]),
        bm.faces.new([v[1], v[4], v[5], v[2]]),
        bm.faces.new([v[2], v[5], v[3], v[0]]),
    ]
    for f in faces:
        f.material_index = mat_index


# ---------------------------------------------------------------------------
# Procedural Reference-Sampled Materials
# ---------------------------------------------------------------------------
def make_school_cream_plaster_mat(name: str):
    """Warm cream-off-white painted school plaster with damp bottom streaks & mottled eave dirt."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.2, 1.2, 0.55)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.1; n1.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], n1.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.24, kl.hex_to_linear("#9C9686")),
        (0.55, kl.hex_to_linear("#C4BEB0")),
        (0.85, kl.hex_to_linear("#DDD8CA")),
    ])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])

    # Lower wall damp streaks near concrete plinth
    z_mr = nt.nodes.new("ShaderNodeMapRange"); z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = DECK_Z * STUD; z_mr.inputs["From Max"].default_value = (DECK_Z + 5.5) * STUD
    z_mr.inputs["To Min"].default_value = 0.90; z_mr.inputs["To Max"].default_value = 0.12
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
    nt.links.new(z_mr.outputs["Result"], mm.inputs[0]); nt.links.new(n1.outputs["Fac"], mm.inputs[1])
    rm_k = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_k.color_ramp, [(0.16, (0, 0, 0, 1)), (0.50, (0.78, 0.78, 0.78, 1))])
    nt.links.new(mm.outputs["Value"], rm_k.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_k.outputs["Color"], mx.inputs["Factor"])
    nt.links.new(rc.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear("#787364")

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.30; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.55, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_terracotta_tile_mat(name: str, is_cap: bool = False):
    """Crisp orange-terracotta Indonesian SD genteng roof with deep tile ribs & gentle soot/weathering."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs["X"], comb.inputs["X"]); nt.links.new(sep.outputs["Y"], comb.inputs["Y"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.inputs["Scale"].default_value = 2.0 if is_cap else 3.8; br.inputs["Mortar Size"].default_value = 0.03
    br.inputs["Brick Width"].default_value = 0.32; br.inputs["Row Height"].default_value = 0.44
    br.inputs["Color1"].default_value = kl.hex_to_linear("#BE8164" if is_cap else "#AD6D50")
    br.inputs["Color2"].default_value = kl.hex_to_linear("#A66D52" if is_cap else "#8C5238")
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#5C3524")
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    # Vertical corrugated clay pan shadow lines along X!
    comb_x = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs["X"], comb_x.inputs["X"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"
    wv.wave_profile = "SIN"; wv.inputs["Scale"].default_value = 2.8
    nt.links.new(comb_x.outputs["Vector"], wv.inputs["Vector"])
    rm_w = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_w.color_ramp, [(0.0, (0.72, 0.72, 0.72, 1)), (0.35, (1.0, 1.0, 1.0, 1))])
    nt.links.new(wv.outputs["Fac"], rm_w.inputs["Fac"])

    mxw = nt.nodes.new("ShaderNodeMix"); mxw.data_type = "RGBA"; mxw.blend_type = "MULTIPLY"; mxw.inputs["Factor"].default_value = 1.0
    nt.links.new(br.outputs["Color"], mxw.inputs[6]); nt.links.new(rm_w.outputs["Color"], mxw.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.50; bump.inputs["Distance"].default_value = 0.025
    nt.links.new(wv.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.90
    nt.links.new(_wire_ao_tint(nt, mxw.outputs[2], 0.45, 0.40), bsdf.inputs["Base Color"])
    return mat


def make_concrete_slab_mat(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.4; n1.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.24, kl.hex_to_linear("#6F6D66")), (0.56, kl.hex_to_linear("#96938A")), (0.85, kl.hex_to_linear("#AFAEA3"))])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.45, 0.40), bsdf.inputs["Base Color"])
    return mat


def make_dark_wood_mat(name: str, hi="#5B483A", mid="#46362A", lo="#31251C"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (12.0, 12.0, 1.5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ng = nt.nodes.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 2.6; ng.inputs["Detail"].default_value = 7.0
    nt.links.new(mp.outputs["Vector"], ng.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.22, kl.hex_to_linear(lo)), (0.55, kl.hex_to_linear(mid)), (0.86, kl.hex_to_linear(hi))])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])
    bsdf.inputs["Roughness"].default_value = 0.87
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.35, 0.40), bsdf.inputs["Base Color"])
    return mat


def bake_objects_to_pbr(objs, tex_prefix, tex_size=1024):
    col_path = os.path.join(TEX_DIR, f"{tex_prefix}_color.png")
    rgh_path = os.path.join(TEX_DIR, f"{tex_prefix}_roughness.png")
    nrm_path = os.path.join(TEX_DIR, f"{tex_prefix}_normal.png")

    def new_img(nm, cs):
        old = bpy.data.images.get(nm)
        if old: bpy.data.images.remove(old)
        im = bpy.data.images.new(nm, width=tex_size, height=tex_size, alpha=False)
        im.colorspace_settings.name = cs; return im

    img_col, img_rgh, img_nrm = new_img(f"{tex_prefix}_C", "sRGB"), new_img(f"{tex_prefix}_R", "Non-Color"), new_img(f"{tex_prefix}_N", "Non-Color")
    hidden = []
    target_set = set(objs)
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in target_set:
            hidden.append((o, o.hide_render)); o.hide_render = True

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 16
    scene.cycles.use_denoising = False; scene.render.bake.margin = 4; scene.render.bake.use_clear = True

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

    def attach_target(img):
        created, seen = [], set()
        for o in objs:
            for mat in o.data.materials:
                if mat in seen: continue
                seen.add(mat); nt = mat.node_tree; tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img
                for n in nt.nodes: n.select = False
                tn.select = True; nt.nodes.active = tn; created.append((nt, tn))
        return created

    def remove_nodes(created):
        for nt, tn in created: nt.nodes.remove(tn)

    ns = attach_target(img_col)
    scene.render.bake.use_pass_direct = False; scene.render.bake.use_pass_indirect = False; scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE"); img_col.filepath_raw = col_path; img_col.file_format = "PNG"; img_col.save(); remove_nodes(ns)

    ns = attach_target(img_rgh)
    bpy.ops.object.bake(type="ROUGHNESS"); img_rgh.filepath_raw = rgh_path; img_rgh.file_format = "PNG"; img_rgh.save(); remove_nodes(ns)

    ns = attach_target(img_nrm)
    bpy.ops.object.bake(type="NORMAL"); img_nrm.filepath_raw = nrm_path; img_nrm.file_format = "PNG"; img_nrm.save(); remove_nodes(ns)

    for o, hr in hidden: o.hide_render = hr

    bmat = bpy.data.materials.new(f"{tex_prefix}_BakedPBR")
    bmat.use_nodes = True; nt = bmat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0; nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def add_tex(path, cs):
        im = bpy.data.images.load(path); im.colorspace_settings.name = cs
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; return tx

    tc, tr, tn = add_tex(col_path, "sRGB"), add_tex(rgh_path, "Non-Color"), add_tex(nrm_path, "Non-Color")
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"]); nt.links.new(tn.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])

    for o in objs:
        o.data.materials.clear(); o.data.materials.append(bmat)
    return {"color": col_path, "roughness": rgh_path, "normal": nrm_path}


def build_sd_desa():
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("SD_") or mat.name.startswith("sd_"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    MAT_WALL = 0
    MAT_CONC = 1
    MAT_WOOD = 2
    MAT_TILE = 3
    MAT_CAP = 4
    MAT_IN_FLOOR = 5

    mats_shell = [
        make_school_cream_plaster_mat("SD_CreamWall"),
        make_concrete_slab_mat("SD_ConcretePlinth"),
        make_dark_wood_mat("SD_DarkTimber"),
        make_terracotta_tile_mat("SD_TerracottaTile", is_cap=False),
        make_terracotta_tile_mat("SD_TerracottaCap", is_cap=True),
        kl.make_matte_material("SD_ClassroomFloor", "#9C9486", roughness=0.88),
    ]

    # =======================================================================
    # PART 1: sd_desa_high — Static Shell (ZERO Coplanar Z-Fight Faces!)
    # =======================================================================
    bm = bmesh.new()

    # 1a. Continuous Concrete Plinth (Porch + Main + Rear Selasar -> partitioned non-overlapping!)
    pl_w = (HX + 0.50) * 2.0
    pl_len = REAR_Y1 - PORCH_Y0
    kl.add_box(bm, (pl_w, pl_len, DECK_Z), (0.0, (PORCH_Y0 + REAR_Y1) * 0.5, DECK_Z * 0.5), mat_index=MAT_CONC)
    # 3 Front concrete steps outside front corridor directly aligned with the 3 classroom doors!
    for bcx in BAY_CENTERS:
        kl.add_box(bm, (DOOR_W + 1.4, 2.20, DECK_Z * 0.52), (bcx, PORCH_Y0 - 1.10, DECK_Z * 0.26), mat_index=MAT_CONC)
    # Clean interior floor pads + flush doorway threshold sills (0.00 bottom gap under closed doors!)
    FLOOR_Z = DECK_Z + 0.08
    for bcx in BAY_CENTERS:
        kl.add_box(bm, (25.6, (Y_WALL1 - Y_WALL0) - WALL_T * 2.0 - 0.30, 0.08),
                   (bcx, Y_MID, DECK_Z + 0.04), mat_index=MAT_IN_FLOOR)
        # Flush stone/concrete threshold slab right under each doorway (DECK_Z .. FLOOR_Z)
        kl.add_box(bm, (DOOR_W - FRM_T * 2.0, WALL_T + 0.10, 0.08),
                   (bcx + DOOR_REL_C, Y_WALL0 + WALL_T * 0.5, DECK_Z + 0.04), mat_index=MAT_IN_FLOOR)

    # 1b. Exact 4 Front Corridor Columns w/ Chamfered Base Plinths & Capitals + Corner Pilasters
    col_z0 = DECK_Z - 0.02
    col_top = AWN_BOT_Z - 0.52
    for cx in COL_XS:
        # Flared concrete pedestal footing
        kl.add_box(bm, (1.42, 1.42, 1.15), (cx, PORCH_Y0 + 0.72, col_z0 + 0.575), mat_index=MAT_WALL)
        # Main column shaft strictly above pedestal footing
        kl.add_box(bm, (1.06, 1.06, col_top - (col_z0 + 1.15) - 0.55),
                   (cx, PORCH_Y0 + 0.72, (col_z0 + 1.15 + col_top - 0.55) * 0.5), mat_index=MAT_WALL)
        # Stepped square capital collar
        kl.add_box(bm, (1.36, 1.36, 0.55), (cx, PORCH_Y0 + 0.72, col_top - 0.275), mat_index=MAT_WALL)
    # Continuous corridor concrete tie beam ON TOP of the 4 column capitals!
    kl.add_box(bm, (HX * 2.0 + 0.40, 1.18, 0.52), (0.0, PORCH_Y0 + 0.72, col_top + 0.26), mat_index=MAT_WALL)

    # Corner & front/back exterior vertical pilasters along main walls (proud 0.14 past walls, 0 corner overlap!)
    pil_bot = DECK_Z - 0.02
    pil_h = WALL_TOP_Z - pil_bot
    for px in (-HX + 0.55, +HX - 0.55):
        for py in (Y_WALL0 + 0.55, Y_WALL1 - 0.55):
            kl.add_box(bm, (1.28, 1.28, pil_h), (px, py, pil_bot + pil_h * 0.5), mat_index=MAT_WALL)
    # Two intermediate front wall pilasters aligned behind middle corridor columns (-13.70, +13.70)
    for px in (-13.70, +13.70):
        kl.add_box(bm, (1.16, WALL_T + 0.26, pil_h), (px, Y_WALL0 + WALL_T * 0.5, pil_bot + pil_h * 0.5), mat_index=MAT_WALL)
        kl.add_box(bm, (1.16, WALL_T + 0.26, pil_h), (px, Y_WALL1 - WALL_T * 0.5, pil_bot + pil_h * 0.5), mat_index=MAT_WALL)

    # 1c. Three Classroom Main Walls + 2 Interior Partition Walls (TRUE Cutouts & ZERO Z-Fighting!)
    w_z0 = DECK_Z - 0.03
    # Front wall split into 3 separate classroom bays cleanly between pilasters (-HX+1.19 .. -14.28, -13.12 .. +13.12, +14.28 .. HX-1.19)
    bay_spans = [(-HX + 1.19, -14.28), (-13.12, +13.12), (+14.28, HX - 1.19)]
    for idx, (u_min, u_max) in enumerate(bay_spans):
        bcx = BAY_CENTERS[idx]
        f_ops = [
            (bcx + WIN_REL_C - WIN_W * 0.5, bcx + WIN_REL_C + WIN_W * 0.5, WIN_Z0, WIN_Z1),
            (bcx + DOOR_REL_C - DOOR_W * 0.5, bcx + DOOR_REL_C + DOOR_W * 0.5, w_z0, TRANSOM_Z1),
        ]
        add_wall_with_cutouts(bm, "X", Y_WALL0 + WALL_T * 0.5, u_min, u_max, w_z0, WALL_TOP_Z, WALL_T, f_ops, MAT_WALL)

        # Back wall (+Y): symmetrical rear classroom 3-bay cutout windows aligned cleanly!
        r_ops = [(bcx - WIN_W * 0.5, bcx + WIN_W * 0.5, WIN_Z0, WIN_Z1)]
        add_wall_with_cutouts(bm, "X", Y_WALL1 - WALL_T * 0.5, u_min, u_max, w_z0, WALL_TOP_Z, WALL_T, r_ops, MAT_WALL)

    # Left (-X) & Right (+X) Side Walls + Horizontal Mid-Wall Lintel Louver Vent + Gable Triangles!
    sv_w, sv_z0, sv_z1 = 10.60, 12.20, 14.30
    side_ops = [(Y_MID - sv_w * 0.5, Y_MID + sv_w * 0.5, sv_z0, sv_z1)]
    for sx in (-HX + WALL_T * 0.5, +HX - WALL_T * 0.5):
        add_wall_with_cutouts(bm, "Y", sx, Y_WALL0 + 1.19, Y_WALL1 - 1.19, w_z0, WALL_TOP_Z, WALL_T, side_ops, MAT_WALL)
        # Solid gable triangle fill cleanly above WALL_TOP_Z up to RIDGE_Z!
        add_gable_triangle_fill(bm, sx, WALL_T * 0.90, Y_WALL0 + 0.15, Y_MID, Y_WALL1 - 0.15,
                                WALL_TOP_Z, RIDGE_Z - 0.25, mat_index=MAT_WALL)

    # 2 Interior Classroom Partition Walls at X = -13.70 and X = +13.70 (strictly inside main walls -> 0 pilaster overlap!)
    for ix in (-13.70, +13.70):
        kl.add_box(bm, (0.60, (Y_WALL1 - Y_WALL0) - WALL_T * 2.0 - 0.28, WALL_TOP_Z - DECK_Z - 0.05),
                   (ix, Y_MID, DECK_Z + (WALL_TOP_Z - DECK_Z - 0.05) * 0.5), mat_index=MAT_WALL)

    # 1d. Lower Front Corridor Awning Roof (5 stepped courses + exposed rafters & terracotta end verge!)
    for rx in (-ROOF_HX + 0.5, -28.0, -13.70, 0.0, +13.70, +28.0, +ROOF_HX - 0.5):
        kl.add_beam(bm, (rx, AWN_BACK_Y - 0.15, AWN_TOP_Z - 0.72), (rx, AWN_FRONT_Y + 0.25, AWN_BOT_Z - 0.72), 0.34, 0.32, mat_index=MAT_WOOD)
    add_sloped_roof_strip(bm, -ROOF_HX + 0.18, +ROOF_HX - 0.18, AWN_BACK_Y - 0.08, AWN_TOP_Z - 0.38,
                          AWN_FRONT_Y + 0.18, AWN_BOT_Z - 0.38, 0.14, MAT_WOOD)
    n_awn = 5
    for c in range(n_awn):
        t0, t1 = c / n_awn, (c + 1.0) / n_awn
        yt = AWN_BACK_Y + (AWN_FRONT_Y - AWN_BACK_Y) * t0
        yb = AWN_BACK_Y + (AWN_FRONT_Y - AWN_BACK_Y) * t1
        zt = AWN_TOP_Z + (AWN_BOT_Z - AWN_TOP_Z) * t0 + 0.04
        zb = AWN_TOP_Z + (AWN_BOT_Z - AWN_TOP_Z) * t1 + 0.16
        dx_m = (c % 2) * 0.025
        add_sloped_roof_strip(bm, -ROOF_HX + dx_m, +ROOF_HX - dx_m, yt, zt, yb, zb, 0.18, MAT_TILE)
    # Raised terracotta verge caps cleanly above roof tiles along Left & Right ends of front canopy!
    for gx in (-ROOF_HX + 0.32, +ROOF_HX - 0.32):
        kl.add_beam(bm, (gx, AWN_BACK_Y - 0.04, AWN_TOP_Z + 0.44), (gx, AWN_FRONT_Y + 0.04, AWN_BOT_Z + 0.48), 0.58, 0.32, mat_index=MAT_CAP)

    # 1e. Tall Upper Main Terracotta Gable Roof (8 stepped courses each slope + ridge cap + verge!)
    # Under-roof timber rafters & protruding purlins under -X & +X gable eaves (safely below wood soffit!)
    for py, pz in ((Y_MID, RIDGE_Z - 0.85), (Y_MID - 5.4, 30.5), (Y_MID + 5.4, 30.5), (Y_MID - 10.8, 25.5), (Y_MID + 10.8, 25.5)):
        kl.add_box(bm, (ROOF_HX * 2.0 - 0.45, 0.42, 0.42), (0.0, py, pz), mat_index=MAT_WOOD)
    for rx in (-ROOF_HX + 0.55, -28.0, 0.0, +28.0, +ROOF_HX - 0.55):
        kl.add_beam(bm, (rx, Y_MID - 0.22, RIDGE_Z - 0.78), (rx, MAIN_EAVE_FRONT_Y + 0.25, MAIN_EAVE_Z - 0.70), 0.36, 0.32, mat_index=MAT_WOOD)
        kl.add_beam(bm, (rx, Y_MID + 0.22, RIDGE_Z - 0.78), (rx, MAIN_EAVE_BACK_Y - 0.25, MAIN_EAVE_Z - 0.70), 0.36, 0.32, mat_index=MAT_WOOD)

    add_sloped_roof_strip(bm, -ROOF_HX + 0.20, +ROOF_HX - 0.20, Y_MID - 0.12, RIDGE_Z - 0.40, MAIN_EAVE_FRONT_Y + 0.20, MAIN_EAVE_Z - 0.40, 0.14, MAT_WOOD)
    add_sloped_roof_strip(bm, -ROOF_HX + 0.20, +ROOF_HX - 0.20, Y_MID + 0.12, RIDGE_Z - 0.40, MAIN_EAVE_BACK_Y - 0.20, MAIN_EAVE_Z - 0.40, 0.14, MAT_WOOD)

    n_main = 8
    for slope_sign, y_eave in ((-1.0, MAIN_EAVE_FRONT_Y), (+1.0, MAIN_EAVE_BACK_Y)):
        for c in range(n_main):
            t0, t1 = c / n_main, (c + 1.0) / n_main
            yt = Y_MID + (y_eave - Y_MID) * t0 - slope_sign * (-0.06 if c == 0 else 0.0)
            yb = Y_MID + (y_eave - Y_MID) * t1
            zt = RIDGE_Z + (MAIN_EAVE_Z - RIDGE_Z) * t0 + 0.02
            zb = RIDGE_Z + (MAIN_EAVE_Z - RIDGE_Z) * t1 + 0.16
            dx_m = ((c + (1 if slope_sign > 0 else 0)) % 2) * 0.025
            add_sloped_roof_strip(bm, -ROOF_HX + dx_m, +ROOF_HX - dx_m, yt, zt, yb, zb, 0.20, MAT_TILE)

    # Thick stepped terracotta verge caps strictly proud of tile surface (0 Z-fight!) & ridge cap!
    for gx in (-ROOF_HX + 0.34, +ROOF_HX - 0.34):
        kl.add_beam(bm, (gx, Y_MID - 0.26, RIDGE_Z + 0.46), (gx, MAIN_EAVE_FRONT_Y + 0.04, MAIN_EAVE_Z + 0.66), 0.64, 0.32, mat_index=MAT_CAP)
        kl.add_beam(bm, (gx, Y_MID + 0.26, RIDGE_Z + 0.46), (gx, MAIN_EAVE_BACK_Y - 0.04, MAIN_EAVE_Z + 0.66), 0.64, 0.32, mat_index=MAT_CAP)
    kl.add_cyl(bm, 0.56, ROOF_HX * 2.0 + 0.20, (0.0, Y_MID, RIDGE_Z + 0.52),
               segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=MAT_CAP)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_shell = bpy.data.meshes.new("sd_desa_high")
    bm.to_mesh(m_shell); bm.free()
    shell_obj = bpy.data.objects.new("sd_desa_high", m_shell)
    bpy.context.collection.objects.link(shell_obj)
    for ms in mats_shell: shell_obj.data.materials.append(ms)
    kl.select_only(shell_obj)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(40.0), island_margin=0.005); bpy.ops.object.mode_set(mode="OBJECT")

    # =======================================================================
    # PART 2-4: sd_door_1, sd_door_2, sd_door_3 (Hinge Origin, 0.00 Closed!)
    # =======================================================================
    mat_door = make_dark_wood_mat("SD_DoorPanel", "#5C4738", "#48372B", "#32251C")
    mat_knob = kl.make_matte_material("SD_DoorHandle", "#B0ABA2", roughness=0.45)

    def make_school_door(name, open_deg):
        bmd = bmesh.new()
        w_cl = DOOR_W - FRM_T * 2.0
        dh = DOOR_H - FRM_T - 0.08
        dt = 0.24
        st = 0.38
        iw = w_cl - st * 2.0
        kl.add_box(bmd, (st, dt, dh), (st * 0.5, 0.0, dh * 0.5), mat_index=0)
        kl.add_box(bmd, (st, dt, dh), (w_cl - st * 0.5, 0.0, dh * 0.5), mat_index=0)
        for rz, rh in ((0.30, 0.60), (3.45, 0.44), (dh - 0.28, 0.56)):
            kl.add_box(bmd, (iw, dt * 0.92, rh), (w_cl * 0.5, 0.0, rz), mat_index=0)
        # Flush vertical infill panels cleanly meeting 0.60..3.23 & 3.67..dh-0.56 (ZERO slit gap!)
        kl.add_box(bmd, (iw, dt * 0.50, 2.63), (w_cl * 0.5, 0.0, 1.915), mat_index=0)
        kl.add_box(bmd, (iw, dt * 0.50, dh - 4.23), (w_cl * 0.5, 0.0, 3.67 + (dh - 4.23) * 0.5), mat_index=0)
        for sy in (-1, 1):
            kl.add_box(bmd, (0.36, 0.10, 0.14), (w_cl - 0.42, sy * (dt * 0.5 + 0.07), 3.65), mat_index=1)
        bmesh.ops.recalc_face_normals(bmd, faces=bmd.faces)
        md = bpy.data.meshes.new(name)
        bmd.to_mesh(md); bmd.free()
        od = bpy.data.objects.new(name, md)
        bpy.context.collection.objects.link(od)
        od.data.materials.append(mat_door); od.data.materials.append(mat_knob)
        return od

    doors = []
    # Bay 1 open 58 deg, Bay 2 CLOSED (0 deg) proving 0.00 flush fit, Bay 3 open 70 deg!
    for idx, (bcx, ang) in enumerate(zip(BAY_CENTERS, (58.0, 0.0, 70.0)), start=1):
        d = make_school_door(f"sd_door_{idx}", ang)
        d.location = ((bcx + DOOR_REL_C - DOOR_W * 0.5 + FRM_T) * STUD, (Y_WALL0 + WALL_T * 0.5) * STUD, FLOOR_Z * STUD)
        d.rotation_euler = (0.0, 0.0, math.radians(ang))
        doors.append(d)

    # =======================================================================
    # PART 5: sd_windows — Frames, Transoms, 3-Bay School Windows & Side Vents
    # =======================================================================
    bmw = bmesh.new()

    def add_3bay_school_window(pos_y, uc):
        """Crisp 3-part Indonesian SD window: 3 bays w/ continuous rails, jalusi & center clear bay."""
        st_thk = WALL_T + 0.22
        rl_thk = WALL_T + 0.14
        ft = 0.22
        vh = WIN_Z1 - WIN_Z0
        zc = (WIN_Z0 + WIN_Z1) * 0.5
        rail_w = WIN_W - ft * 2.0
        sh_top = WIN_Z1 - 1.55   # Upper 1.55 is continuous 2-slat jalusi transom!
        bay_w = (rail_w - ft * 2.0) / 3.0
        # Outer left & right stiles + 2 lower bay mullions stopping cleanly at sh_top - ft*0.5 (0 Z-fight!)
        kl.add_box(bmw, (ft, st_thk, vh), (uc - WIN_W * 0.5 + ft * 0.5, pos_y, zc), mat_index=0)
        kl.add_box(bmw, (ft, st_thk, vh), (uc + WIN_W * 0.5 - ft * 0.5, pos_y, zc), mat_index=0)
        mull_z0 = WIN_Z0 + ft
        mull_z1 = sh_top - ft * 0.5
        for mx in (uc - bay_w * 0.5 - ft * 0.5, uc + bay_w * 0.5 + ft * 0.5):
            kl.add_box(bmw, (ft, st_thk * 0.94, mull_z1 - mull_z0), (mx, pos_y, (mull_z0 + mull_z1) * 0.5), mat_index=0)
        # Continuous horizontal bottom, middle & top rails + continuous 2-blade jalusi transom!
        for rz in (WIN_Z0 + ft * 0.5, sh_top, WIN_Z1 - ft * 0.5):
            kl.add_box(bmw, (rail_w, rl_thk, ft), (uc, pos_y, rz), mat_index=0)
        for b in range(2):
            bz = sh_top + 0.42 + b * 0.48
            kl.add_box(bmw, (rail_w - 0.08, 0.36, 0.08), (uc, pos_y, bz), rot_euler=(-0.35, 0, 0), mat_index=0)
        # Signature left & right flanking bays get 2 crisp horizontal louver/security bars (center stays clear!)
        bay_cs = (uc - bay_w - ft, uc, uc + bay_w + ft)
        for bx in (bay_cs[0], bay_cs[2]):
            for b in range(2):
                bz = WIN_Z0 + 1.35 + b * 1.45
                kl.add_box(bmw, (bay_w - 0.06, 0.14, 0.09), (bx, pos_y, bz), mat_index=0)

    for bcx in BAY_CENTERS:
        # Door jambs + 3-slat jalusi transom above each door
        dx = bcx + DOOR_REL_C
        kl.add_box(bmw, (FRM_T, WALL_T + 0.22, TRANSOM_Z1 - DECK_Z), (dx - DOOR_W * 0.5 + FRM_T * 0.5, Y_WALL0 + WALL_T * 0.5, (DECK_Z + TRANSOM_Z1) * 0.5), mat_index=0)
        kl.add_box(bmw, (FRM_T, WALL_T + 0.22, TRANSOM_Z1 - DECK_Z), (dx + DOOR_W * 0.5 - FRM_T * 0.5, Y_WALL0 + WALL_T * 0.5, (DECK_Z + TRANSOM_Z1) * 0.5), mat_index=0)
        d_in_w = DOOR_W - FRM_T * 2.0
        for rz in (DECK_Z + DOOR_H - FRM_T * 0.5, TRANSOM_Z1 - FRM_T * 0.5):
            kl.add_box(bmw, (d_in_w, WALL_T + 0.14, FRM_T), (dx, Y_WALL0 + WALL_T * 0.5, rz), mat_index=0)
        for b in range(3):
            kl.add_box(bmw, (d_in_w - 0.06, 0.36, 0.08), (dx, Y_WALL0 + WALL_T * 0.5, DECK_Z + DOOR_H + 0.36 + b * 0.40), rot_euler=(-0.35, 0, 0), mat_index=0)

        # Front 3-bay classroom window
        add_3bay_school_window(Y_WALL0 + WALL_T * 0.5, bcx + WIN_REL_C)
        # Rear 3-bay classroom window
        add_3bay_school_window(Y_WALL1 - WALL_T * 0.5, bcx)

    # Side Gable Twin Horizontal Louver Vents (-X & +X)!
    for sx in (-HX + WALL_T * 0.5, +HX - WALL_T * 0.5):
        sv_thk_s, sv_thk_r, ft = WALL_T + 0.22, WALL_T + 0.14, 0.22
        sv_h = sv_z1 - sv_z0
        sv_zc = (sv_z0 + sv_z1) * 0.5
        kl.add_box(bmw, (sv_thk_s, ft, sv_h), (sx, Y_MID - sv_w * 0.5 + ft * 0.5, sv_zc), mat_index=0)
        kl.add_box(bmw, (sv_thk_s, ft, sv_h), (sx, Y_MID + sv_w * 0.5 - ft * 0.5, sv_zc), mat_index=0)
        kl.add_box(bmw, (sv_thk_s * 0.94, ft, sv_h - ft * 2.0), (sx, Y_MID, sv_zc), mat_index=0)
        half_sv = (sv_w - ft * 3.0) * 0.5
        for side_y in (Y_MID - half_sv * 0.5 - ft * 0.5, Y_MID + half_sv * 0.5 + ft * 0.5):
            kl.add_box(bmw, (sv_thk_r, half_sv, ft), (sx, side_y, sv_z0 + ft * 0.5), mat_index=0)
            kl.add_box(bmw, (sv_thk_r, half_sv, ft), (sx, side_y, sv_z1 - ft * 0.5), mat_index=0)
            for b in range(4):
                kl.add_box(bmw, (0.36, half_sv - 0.06, 0.08), (sx, side_y, sv_z0 + 0.38 + b * 0.36), rot_euler=(0, 0.35, 0), mat_index=0)

    bmesh.ops.recalc_face_normals(bmw, faces=bmw.faces)
    mw = bpy.data.meshes.new("sd_windows")
    bmw.to_mesh(mw); bmw.free()
    win_obj = bpy.data.objects.new("sd_windows", mw)
    bpy.context.collection.objects.link(win_obj)
    win_obj.data.materials.append(mat_door)

    # =======================================================================
    # PART 6: sd_props — 3 Chalkboards, 3 Teacher Desks & 6 Student Desks
    # =======================================================================
    mat_slate = kl.make_matte_material("SD_Chalkboard", "#2D3B32", roughness=0.90)
    mat_desk = make_dark_wood_mat("SD_DeskTeak", "#7C5F47", "#634B37", "#473526")
    bmp = bmesh.new()
    for idx, bcx in enumerate(BAY_CENTERS):
        # Dark-green chalkboard mounted on interior right/left classroom wall!
        board_x = bcx + 12.90 if idx < 2 else bcx - 12.90
        kl.add_box(bmp, (0.16, 11.2, 5.2), (board_x, Y_MID, FLOOR_Z + 7.2), mat_index=0)
        kl.add_box(bmp, (0.28, 11.5, 0.24), (board_x, Y_MID, FLOOR_Z + 4.48), mat_index=1)
        # Teacher desk (panel legs for clean low-poly budget & generous R15 walkable aisles!)
        td_x = board_x - 3.6 if idx < 2 else board_x + 3.6
        kl.add_box(bmp, (2.8, 4.4, 0.18), (td_x, Y_MID - 4.2, FLOOR_Z + 2.65), mat_index=1)
        for ly in (Y_MID - 6.1, Y_MID - 2.3):
            kl.add_box(bmp, (2.4, 0.22, 2.56), (td_x, ly, FLOOR_Z + 1.28), mat_index=1)
        # 2 Student wooden desks inside each classroom (clean panel legs!)
        for d_off_y in (-2.2, +4.4):
            dx_s = bcx - 2.6 if idx < 2 else bcx + 2.6
            kl.add_box(bmp, (2.2, 4.2, 0.16), (dx_s, Y_MID + d_off_y, FLOOR_Z + 2.35), mat_index=1)
            for ly in (Y_MID + d_off_y - 1.8, Y_MID + d_off_y + 1.8):
                kl.add_box(bmp, (1.8, 0.18, 2.27), (dx_s, ly, FLOOR_Z + 1.135), mat_index=1)

    bmesh.ops.recalc_face_normals(bmp, faces=bmp.faces)
    mp_mesh = bpy.data.meshes.new("sd_props")
    bmp.to_mesh(mp_mesh); bmp.free()
    props_obj = bpy.data.objects.new("sd_props", mp_mesh)
    bpy.context.collection.objects.link(props_obj)
    props_obj.data.materials.append(mat_slate); props_obj.data.materials.append(mat_desk)

    # =======================================================================
    # PART 7: sd_glass — Crystal-Clear Transparent Glass Panes (All 6 Windows)
    # =======================================================================
    glass_mat = bpy.data.materials.new("SD_WindowGlass")
    glass_mat.use_nodes = True
    gb = glass_mat.node_tree.nodes.get("Principled BSDF")
    gb.inputs["Base Color"].default_value = kl.hex_to_linear("#CFD8D6")
    gb.inputs["Roughness"].default_value = 0.06; gb.inputs["Metallic"].default_value = 0.0; gb.inputs["Alpha"].default_value = 0.09
    if "Transmission Weight" in gb.inputs:
        gb.inputs["Transmission Weight"].default_value = 0.0
    if hasattr(glass_mat, "surface_render_method"):
        glass_mat.surface_render_method = "BLENDED"
    glass_mat.use_backface_culling = False

    bmg = bmesh.new()
    gh_cl = (WIN_Z1 - 1.70) - (WIN_Z0 + 0.24)
    gzc_cl = (WIN_Z0 + 0.24 + WIN_Z1 - 1.70) * 0.5
    for bcx in BAY_CENTERS:
        kl.add_box(bmg, (WIN_W - 0.56, 0.04, gh_cl), (bcx + WIN_REL_C, Y_WALL0 + WALL_T * 0.5, gzc_cl), mat_index=0)
        kl.add_box(bmg, (WIN_W - 0.56, 0.04, gh_cl), (bcx, Y_WALL1 - WALL_T * 0.5, gzc_cl), mat_index=0)
    glass_obj = kl.finalize_mesh("sd_glass", bmg, [glass_mat], island_margin=0.02)

    # -----------------------------------------------------------------------
    # Validation, ZERO Z-Fighting Audit & R15 Enterability
    # -----------------------------------------------------------------------
    parts_bake = doors + [win_obj, props_obj]
    all_objs = [shell_obj] + parts_bake + [glass_obj]

    bpy.ops.object.select_all(action="DESELECT")
    for po in parts_bake: po.select_set(True)
    bpy.context.view_layer.objects.active = win_obj
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(46.0), island_margin=0.008); bpy.ops.object.mode_set(mode="OBJECT")

    def _poly_clip_2d(subj, clip):
        def inside(p, a, b): return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-7
        def inter(p1, p2, a, b):
            dc = (a[0] - b[0], a[1] - b[1]); dp = (p1[0] - p2[0], p1[1] - p2[1])
            n1 = a[0] * b[1] - a[1] * b[0]; n2 = p1[0] * p2[1] - p1[1] * p2[0]
            den = dc[0] * dp[1] - dc[1] * dp[0]
            return p1 if abs(den) < 1e-12 else ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)
        out = list(subj)
        for ii in range(len(clip)):
            a, b = clip[ii - 1], clip[ii]; inp, out = out, []
            if not inp: break
            s = inp[-1]
            for e in inp:
                if inside(e, a, b):
                    if not inside(s, a, b): out.append(inter(s, e, a, b))
                    out.append(e)
                elif inside(s, a, b): out.append(inter(s, e, a, b))
                s = e
        return out

    def _poly_area_2d(pts):
        return 0.0 if len(pts) < 3 else 0.5 * abs(sum(pts[ii][0] * pts[(ii + 1) % len(pts)][1] - pts[(ii + 1) % len(pts)][0] * pts[ii][1] for ii in range(len(pts))))

    def run_zfight_audit(tag):
        bpy.context.view_layer.update()
        faces = []
        for o in all_objs:
            bc_z = bmesh.new(); bc_z.from_mesh(o.data); bc_z.transform(o.matrix_world); bc_z.normal_update()
            for f in bc_z.faces:
                pts = [v.co.copy() for v in f.verts]; n = f.normal.normalized(); c = f.calc_center_median()
                faces.append((o.name, pts, n, c, c.dot(n),
                              Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
                              Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))))
            bc_z.free()
        same_hits = 0
        for i in range(len(faces)):
            o1, pts1, n1, c1, d1, bmin1, bmax1 = faces[i]
            ref = Vector((1, 0, 0)) if abs(n1.x) < 0.8 else Vector((0, 1, 0))
            u = n1.cross(ref).normalized(); v = n1.cross(u).normalized()
            p2_1 = [((p - c1).dot(u), (p - c1).dot(v)) for p in pts1]
            if sum(p2_1[k][0] * p2_1[(k + 1) % len(p2_1)][1] - p2_1[(k + 1) % len(p2_1)][0] * p2_1[k][1] for k in range(len(p2_1))) < 0:
                p2_1 = list(reversed(p2_1))
            for j in range(i + 1, len(faces)):
                o2, pts2, n2, c2, d2, bmin2, bmax2 = faces[j]
                if n1.dot(n2) < 0.995 or abs(d1 - d2) > 0.005: continue
                if (bmax1.x + 1e-4 < bmin2.x or bmax2.x + 1e-4 < bmin1.x or
                    bmax1.y + 1e-4 < bmin2.y or bmax2.y + 1e-4 < bmin1.y or
                    bmax1.z + 1e-4 < bmin2.z or bmax2.z + 1e-4 < bmin1.z):
                    continue
                p2_2 = [((p - c1).dot(u), (p - c1).dot(v)) for p in pts2]
                if sum(p2_2[k][0] * p2_2[(k + 1) % len(p2_2)][1] - p2_2[(k + 1) % len(p2_2)][0] * p2_2[k][1] for k in range(len(p2_2))) < 0:
                    p2_2 = list(reversed(p2_2))
                area = _poly_area_2d(_poly_clip_2d(p2_1, p2_2))
                if area > 1e-4:
                    same_hits += 1
                    print(f"Z-FIGHT [{tag}]: {o1} vs {o2} area={area:.5f}m2 c1={tuple(round(x/STUD,2) for x in c1)} c2={tuple(round(x/STUD,2) for x in c2)}")
        print(f"Z-FIGHT AUDIT [{tag}]: real_same_facing_polygon_overlaps = {same_hits}")
        assert same_hits == 0, f"[{tag}] Found {same_hits} same-facing coplanar overlaps!"

    run_zfight_audit("OPEN_DOORS")
    _saved = [tuple(d.rotation_euler) for d in doors]
    for d in doors: d.rotation_euler = (0.0, 0.0, 0.0)
    run_zfight_audit("CLOSED_DOORS")
    for d, r in zip(doors, _saved): d.rotation_euler = r

    total_tris = 0
    for o in all_objs:
        bc = bmesh.new(); bc.from_mesh(o.data)
        t = sum(len(f.verts) - 2 for f in bc.faces)
        nm = len([e for e in bc.edges if not e.is_manifold])
        isl, inv = kl._count_inverted_islands(bc); bc.free()
        assert nm == 0 and inv == 0, f"[{o.name}] nm={nm} inv={inv}"
        total_tris += t
        print(f"VALIDATION PART {o.name:20s}: tris={t:4d}, islands={isl:3d}, inv={inv}, nm={nm}")

    meta_main = kl.validate_piece(shell_obj, max_tris=4500, require_closed=True)
    assert total_tris <= 4500, f"Combined tris {total_tris} > 4500!"
    print(f"TOTAL COMBINED TRIS: {total_tris} / 4500 budget ({len(all_objs)} separate parts)")
    print(
        f"R15 ENTERABILITY: doorClear={DOOR_W-FRM_T*2:.2f}W x {DOOR_H-FRM_T-0.08:.2f}H | "
        f"corridorDepth={Y_WALL0-PORCH_Y0:.2f} | eachClassroom=26.2W x {Y_WALL1-Y_WALL0-WALL_T*2:.1f}D studs"
    )

    kl.ensure_dir(TEX_DIR)
    tex_shell = bake_objects_to_pbr([shell_obj], "sd_shell", tex_size=1024)
    for d in doors: d.rotation_euler = (0.0, 0.0, 0.0)
    tex_parts = bake_objects_to_pbr(parts_bake, "sd_parts", tex_size=1024)
    for d, r in zip(doors, _saved): d.rotation_euler = r

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"; sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "sd_desa_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs: o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False)

    kl.write_meta(
        {
            "asset": "sd_desa",
            "version": 1,
            "reference": "docs/concept/ref_3d_sd_desa.jpg",
            "totalTriangles": total_tris,
            "budgetMaxTris": 4500,
            "dimensionsStuds": meta_main["dimensionsStuds"],
            "separateParts": [o.name for o in all_objs],
            "glb": glb_path,
            "shellTextures": tex_shell,
            "partsTextures": tex_parts,
        },
        os.path.join(MESH_DIR, "sd_desa_high.meta.json"),
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_sd_desa()
