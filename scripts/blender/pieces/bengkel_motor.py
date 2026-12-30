"""Desa Wening — 09. Bengkel Motor (Open Roadside Motorcycle Repair Workshop).

Reference: docs/concept/ref_3d_rumah_kayu_bengkel.jpg (right)
Measured Reference Proportions:
- Projected 3/4 W/H ratio: ~1.60
- Weathered mossy concrete slab plinth with front wood-and-concrete driveway ramp
- Exposed weathered terracotta brick & peeling mottled plaster side/back walls
  + low front/side wing dwarf walls leaving the wide front workshop bay open
- Timber framing with 2 front corner knee braces + open rear gable clerestory
- Corrugated galvanized zinc (atap seng) gable roof with down-slope rust streaks
- Signature props: 4 stacked + 2 leaning worn rubber tires outside front-right,
  interior wooden mechanic workbench + oil can + small stool inside

Budget: <= 4,500 tris combined (docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)

Editable Separated MeshParts (in build/meshes/bengkel_motor_high.glb):
1. bengkel_motor_high  — Concrete curb/floor, mixed wood+concrete ramp, peeling
                         brick-plaster walls, timber frame/braces, corrugated zinc roof.
2. bengkel_tires       — Editable front-right stack of 4 flat + 2 leaning rubber tires.
3. bengkel_props       — Editable interior workbench, mechanic stool & oil/tool bottles.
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
# Reference-Calibrated Dimensions (studs; Front = -Y, Roof Ridge runs along X)
# ---------------------------------------------------------------------------
HX = 11.40                 # 22.8 studs X width
Y_BACK = +9.40             # Rear workshop wall outer face (+Y)
Y_BAY = -0.80              # Main open workshop entrance wall line
Y_FRONT = -7.80            # Front porch dwarf-wall & post line
WALL_T = 0.72

DECK_Z = 1.60              # Raised concrete shop floor height
LOW_WALL_Z = 4.95          # Low brick-and-plaster dwarf walls on front/porch sides
BACK_WALL_TOP = 10.85      # Enclosed workshop wall top (gap under gable for airflow!)
APEX_Y = +3.20
RIDGE_Z = 15.25            # Crisp zinc roof pitch matching Ref W/H ~1.60!
ROOF_HX = HX + 1.55
FRONT_EAVE_Y = Y_FRONT - 2.35  # -10.15
FRONT_EAVE_Z = 10.15
BACK_EAVE_Y = Y_BACK + 1.95    # +11.35
BACK_EAVE_Z = 10.85


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.45, ao_strength=0.42):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = ao_dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [(0.0, (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength, 1.0)), (0.84, (1.0, 1.0, 1.0, 1.0))])
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
    nt.links.new(color_socket, mix.inputs[6]); nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    return mix.outputs[2]


def add_corrugated_sheet(bm, hx: float, y_top: float, z_top: float, y_bot: float, z_bot: float,
                         thick_z: float, n_waves: int, wave_amp: float, mat_index: int):
    """Watertight 3D wavy corrugated zinc roof sheet with genuine zigzag eave silhouette!"""
    n_pts = n_waves * 2 + 1
    row_top_b, row_bot_b, row_top_u, row_bot_u = [], [], [], []
    for k in range(n_pts):
        x = (-hx + (2.0 * hx) * k / (n_pts - 1)) * STUD
        dz = (wave_amp if k % 2 == 1 else -wave_amp) * STUD
        row_top_b.append(bm.verts.new((x, y_top * STUD, z_top * STUD + dz)))
        row_bot_b.append(bm.verts.new((x, y_bot * STUD, z_bot * STUD + dz)))
        row_top_u.append(bm.verts.new((x, y_top * STUD, (z_top + thick_z) * STUD + dz)))
        row_bot_u.append(bm.verts.new((x, y_bot * STUD, (z_bot + thick_z) * STUD + dz)))
    faces = []
    for k in range(n_pts - 1):
        faces.append(bm.faces.new([row_bot_b[k], row_bot_b[k + 1], row_top_b[k + 1], row_top_b[k]]))
        faces.append(bm.faces.new([row_top_u[k], row_top_u[k + 1], row_bot_u[k + 1], row_bot_u[k]]))
        faces.append(bm.faces.new([row_bot_b[k], row_bot_u[k], row_bot_u[k + 1], row_bot_b[k + 1]]))
        faces.append(bm.faces.new([row_top_b[k + 1], row_top_u[k + 1], row_top_u[k], row_top_b[k]]))
    # End caps on -X and +X
    for k in range(n_pts - 1):
        pass
    # Stitch continuous side cap strip cleanly per edge
    faces.append(bm.faces.new([row_top_b[0], row_top_u[0], row_bot_u[0], row_bot_b[0]]))
    faces.append(bm.faces.new([row_bot_b[-1], row_bot_u[-1], row_top_u[-1], row_top_b[-1]]))
    for f in faces:
        f.material_index = mat_index


def add_ramp_wedge(bm, x0, x1, y_bot, z_bot, y_top, z_top, mat_index):
    """Closed 6-face concrete/wood wedge ramp sitting flush on ground (Z=0) up to plinth DECK_Z."""
    xa, xb = x0 * STUD, x1 * STUD
    yb, yt = y_bot * STUD, y_top * STUD
    zb, zt = z_bot * STUD, z_top * STUD
    # Small toe height 0.14 studs at bottom edge so closed solid with 0 degenerate edges!
    z_toe = 0.14 * STUD
    v = [
        bm.verts.new((xa, yb, zb)),
        bm.verts.new((xb, yb, zb)),
        bm.verts.new((xb, yt, zb)),
        bm.verts.new((xa, yt, zb)),
        bm.verts.new((xa, yb, zb + z_toe)),
        bm.verts.new((xb, yb, zb + z_toe)),
        bm.verts.new((xb, yt, zt)),
        bm.verts.new((xa, yt, zt)),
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


def add_torus_tire(bm, center_stud, rot_euler, major_r=1.32, tube_r=0.44, segs_u=14, segs_v=6, mat_index=0):
    """Closed watertight low-poly rubber tire ring (0 non-manifold edges!)."""
    from mathutils import Euler
    R = Euler(rot_euler, "XYZ").to_matrix()
    ctr = Vector((center_stud[0] * STUD, center_stud[1] * STUD, center_stud[2] * STUD))
    mr, tr = major_r * STUD, tube_r * STUD
    grid = []
    for i in range(segs_u):
        a = 2.0 * math.pi * i / segs_u
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(segs_v):
            b = 2.0 * math.pi * j / segs_v
            cb, sb = math.cos(b), math.sin(b)
            # Squared off motorcycle/car tread profile
            rad = mr + tr * cb
            local = Vector((rad * ca, rad * sa, tr * 0.92 * sb))
            ring.append(bm.verts.new(ctr + (R @ local)))
        grid.append(ring)
    for i in range(segs_u):
        ni = (i + 1) % segs_u
        for j in range(segs_v):
            nj = (j + 1) % segs_v
            f = bm.faces.new([grid[i][j], grid[ni][j], grid[ni][nj], grid[i][nj]])
            f.material_index = mat_index


# ---------------------------------------------------------------------------
# Procedural Reference-Sampled Materials
# ---------------------------------------------------------------------------
def make_peeling_brick_plaster_mat(name: str):
    """Weathered mottled grey-cream plaster peeling cleanly to reveal terracotta bricks!"""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_u = nt.nodes.new("ShaderNodeMath"); add_u.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_u.inputs[0]); nt.links.new(sep.outputs["Y"], add_u.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(add_u.outputs["Value"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    # Brick texture beneath peeling plaster
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.inputs["Scale"].default_value = 4.2; br.inputs["Mortar Size"].default_value = 0.035
    br.inputs["Brick Width"].default_value = 0.55; br.inputs["Row Height"].default_value = 0.22
    br.inputs["Color1"].default_value = kl.hex_to_linear("#9C5D41")
    br.inputs["Color2"].default_value = kl.hex_to_linear("#7D4731")
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#5B5247")
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    # Mottled damp plaster color (warm stained grey-cream + dark damp streaks)
    n_pl = nt.nodes.new("ShaderNodeTexNoise"); n_pl.inputs["Scale"].default_value = 1.65; n_pl.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_pl.inputs["Vector"])
    r_pl = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(r_pl.color_ramp, [
        (0.22, kl.hex_to_linear("#6E695E")),
        (0.55, kl.hex_to_linear("#9A9385")),
        (0.85, kl.hex_to_linear("#B7B0A1")),
    ])
    nt.links.new(n_pl.outputs["Fac"], r_pl.inputs["Fac"])

    # Peeling mask (more brick exposed near bottom plinth & corners; middle holds plaster)
    n_mask = nt.nodes.new("ShaderNodeTexNoise"); n_mask.inputs["Scale"].default_value = 1.15; n_mask.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_mask.inputs["Vector"])
    z_mr = nt.nodes.new("ShaderNodeMapRange"); z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = DECK_Z * STUD; z_mr.inputs["From Max"].default_value = (LOW_WALL_Z + 1.5) * STUD
    z_mr.inputs["To Min"].default_value = 0.68; z_mr.inputs["To Max"].default_value = 1.10
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])
    mul_m = nt.nodes.new("ShaderNodeMath"); mul_m.operation = "MULTIPLY"
    nt.links.new(n_mask.outputs["Fac"], mul_m.inputs[0]); nt.links.new(z_mr.outputs["Result"], mul_m.inputs[1])

    rm_peel = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_peel.color_ramp, [(0.36, (0, 0, 0, 1)), (0.43, (1, 1, 1, 1))])
    nt.links.new(mul_m.outputs["Value"], rm_peel.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_peel.outputs["Color"], mx.inputs["Factor"])
    nt.links.new(br.outputs["Color"], mx.inputs[6]); nt.links.new(r_pl.outputs["Color"], mx.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.55; bump.inputs["Distance"].default_value = 0.025
    nt.links.new(rm_peel.outputs["Color"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.93
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.45, 0.44), bsdf.inputs["Base Color"])
    return mat


def make_corrugated_zinc_mat(name: str):
    """Galvanized silver zinc sheets with down-slope (Y) corrugation ribs & rust streaks!"""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.25
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb_x = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs["X"], comb_x.inputs["X"])

    # High-frequency corrugated rib wave along X (running down Y slope!)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"
    wv.wave_profile = "SIN"; wv.inputs["Scale"].default_value = 6.2
    nt.links.new(comb_x.outputs["Vector"], wv.inputs["Vector"])

    r_zinc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(r_zinc.color_ramp, [
        (0.10, kl.hex_to_linear("#6F7375")),
        (0.55, kl.hex_to_linear("#95999B")),
        (0.92, kl.hex_to_linear("#B3B6B8")),
    ])
    nt.links.new(wv.outputs["Fac"], r_zinc.inputs["Fac"])

    # Down-slope rust streaks (stretched heavily along Y!)
    mp_r = nt.nodes.new("ShaderNodeMapping"); mp_r.inputs["Scale"].default_value = (2.4, 0.42, 1.0)
    nt.links.new(tc.outputs["Object"], mp_r.inputs["Vector"])
    nr = nt.nodes.new("ShaderNodeTexNoise"); nr.inputs["Scale"].default_value = 1.6; nr.inputs["Detail"].default_value = 7.0
    nt.links.new(mp_r.outputs["Vector"], nr.inputs["Vector"])
    rm_k = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_k.color_ramp, [(0.50, (0, 0, 0, 1)), (0.68, (0.90, 0.90, 0.90, 1))])
    nt.links.new(nr.outputs["Fac"], rm_k.inputs["Fac"])
    rm_c = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_c.color_ramp, [(0.25, kl.hex_to_linear("#5B3824")), (0.78, kl.hex_to_linear("#824E32"))])
    nt.links.new(nr.outputs["Fac"], rm_c.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_k.outputs["Color"], mx.inputs["Factor"])
    nt.links.new(r_zinc.outputs["Color"], mx.inputs[6]); nt.links.new(rm_c.outputs["Color"], mx.inputs[7])

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.72; bump.inputs["Distance"].default_value = 0.03
    nt.links.new(wv.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.66
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.35, 0.36), bsdf.inputs["Base Color"])
    return mat


def make_mossy_concrete_mat(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.0; n1.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.25, kl.hex_to_linear("#616058")), (0.58, kl.hex_to_linear("#848279")), (0.86, kl.hex_to_linear("#9E9B91"))])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.38, 0.40), bsdf.inputs["Base Color"])
    return mat


def make_timber_mat(name: str, hi="#766859", mid="#5D5043", lo="#41372D"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (12.0, 12.0, 1.5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ng = nt.nodes.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 2.5; ng.inputs["Detail"].default_value = 7.0
    nt.links.new(mp.outputs["Vector"], ng.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.22, kl.hex_to_linear(lo)), (0.55, kl.hex_to_linear(mid)), (0.86, kl.hex_to_linear(hi))])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])
    bsdf.inputs["Roughness"].default_value = 0.89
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


def build_bengkel_motor():
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("BK_") or mat.name.startswith("bengkel"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    MAT_WALL = 0
    MAT_CONC = 1
    MAT_TIMBER = 2
    MAT_ZINC = 3
    MAT_ZINC_RIDGE = 4
    MAT_RAMP_WOOD = 5

    mats_shell = [
        make_peeling_brick_plaster_mat("BK_BrickPlaster"),
        make_mossy_concrete_mat("BK_Concrete"),
        make_timber_mat("BK_Timber"),
        make_corrugated_zinc_mat("BK_ZincRoof"),
        make_corrugated_zinc_mat("BK_ZincRidge"),
        make_timber_mat("BK_RampWood", "#987F65", "#7B644D", "#5E4B39"),
    ]

    # =======================================================================
    # PART 1: bengkel_motor_high — Concrete Slab, Ramp, Peeling Brick, Zinc
    # =======================================================================
    bm = bmesh.new()

    # 1a. Concrete Workshop Floor Slab + Front Mixed Wood/Concrete Driveway Ramp
    pl_hx = HX + 0.35
    kl.add_box(bm, (pl_hx * 2.0, Y_BACK - Y_FRONT + 0.70, DECK_Z),
               (0.0, (Y_FRONT + Y_BACK) * 0.5, DECK_Z * 0.5), mat_index=MAT_CONC)
    # Front driveway ramp (-Y out from Y_FRONT - 0.35 to -11.4, shifted slightly left X=-2.2!)
    r_cx = -2.20
    add_ramp_wedge(bm, r_cx - 4.10, r_cx - 1.35, Y_FRONT - 3.60, 0.0, Y_FRONT - 0.35, DECK_Z, MAT_CONC)
    add_ramp_wedge(bm, r_cx - 1.35, r_cx + 1.35, Y_FRONT - 3.60, 0.0, Y_FRONT - 0.35, DECK_Z, MAT_RAMP_WOOD)
    add_ramp_wedge(bm, r_cx + 1.35, r_cx + 4.10, Y_FRONT - 3.60, 0.0, Y_FRONT - 0.35, DECK_Z, MAT_CONC)

    # 1b. Concrete & Timber Framing Posts (strictly butt-jointed -> 0 Z-fight!)
    post_h = BACK_WALL_TOP - DECK_Z
    # Two front awning corner posts + 2 front workshop entrance posts (wide open R15 entrance = 8.4 studs!)
    OPEN_X0, OPEN_X1 = -6.00, +2.40   # Center shifted slightly left over driveway ramp matching ref!
    for px in (-HX + 0.40, +HX - 0.40):
        # Corner posts seated cleanly at Y_FRONT + 0.35
        kl.add_box(bm, (0.64, 0.64, post_h), (px, Y_FRONT + 0.35, DECK_Z + post_h * 0.5), mat_index=MAT_TIMBER)
        # Rear corner posts at Y_BACK - 0.40
        kl.add_box(bm, (0.68, 0.68, post_h), (px, Y_BACK - 0.40, DECK_Z + post_h * 0.5), mat_index=MAT_TIMBER)
        # Mid bay posts at Y_BAY
        kl.add_box(bm, (0.68, 0.68, post_h), (px, Y_BAY, DECK_Z + post_h * 0.5), mat_index=MAT_TIMBER)

    # Entrance flanking timber posts at Y_BAY & Back wall center post (stops cleanly at BACK_WALL_TOP!)
    for px in (OPEN_X0, OPEN_X1):
        kl.add_box(bm, (0.58, 0.58, post_h), (px, Y_BAY, DECK_Z + post_h * 0.5), mat_index=MAT_TIMBER)
    kl.add_box(bm, (0.60, 0.64, post_h), (0.0, Y_BACK - 0.40, DECK_Z + post_h * 0.5), mat_index=MAT_TIMBER)

    # Front header plate + 2 Front Corner Diagonal Knee Braces!
    kl.add_box(bm, (HX * 2.0 + 0.40, 0.52, 0.46), (0.0, Y_FRONT + 0.35, BACK_WALL_TOP + 0.23), mat_index=MAT_TIMBER)
    kl.add_beam(bm, (-HX + 0.40, Y_FRONT + 0.35, BACK_WALL_TOP - 2.35), (-HX + 2.70, Y_FRONT + 0.35, BACK_WALL_TOP), 0.34, 0.34, mat_index=MAT_TIMBER)
    kl.add_beam(bm, (+HX - 0.40, Y_FRONT + 0.35, BACK_WALL_TOP - 2.35), (+HX - 2.70, Y_FRONT + 0.35, BACK_WALL_TOP), 0.34, 0.34, mat_index=MAT_TIMBER)

    # Side tie beams at Y_BAY & Y_FRONT .. Y_BACK
    for sx in (-HX + 0.40, +HX - 0.40):
        kl.add_box(bm, (0.52, (Y_BACK - 0.74) - (Y_FRONT + 0.67), 0.46), (sx, (Y_FRONT + 0.67 + Y_BACK - 0.74) * 0.5, BACK_WALL_TOP + 0.23), mat_index=MAT_TIMBER)
        # Side mid gable king-post up to roof apex
        kl.add_box(bm, (0.58, 0.58, RIDGE_Z - 0.30 - BACK_WALL_TOP - 0.46), (sx, APEX_Y, (BACK_WALL_TOP + 0.46 + RIDGE_Z - 0.30) * 0.5), mat_index=MAT_TIMBER)

    # 1c. Peeling Brick & Plaster Walls (full enclosed back box + half dwarf wings in front!)
    # Side walls (rear full enclosed Y=[Y_BAY+0.34 .. Y_BACK-0.74], front dwarf wing Y=[Y_FRONT+0.67 .. Y_BAY-0.34])
    for sx in (-HX + 0.40, +HX - 0.40):
        kl.add_box(bm, (WALL_T * 0.85, (Y_BACK - 0.74) - (Y_BAY + 0.34), post_h - 0.02),
                   (sx, (Y_BAY + 0.34 + Y_BACK - 0.74) * 0.5, DECK_Z + (post_h - 0.02) * 0.5), mat_index=MAT_WALL)
        # Side horizontal inner girt rail on interior wall face (0.04 thinner -> no Z-fight!)
        kl.add_box(bm, (WALL_T * 0.85, (Y_BAY - 0.34) - (Y_FRONT + 0.67), LOW_WALL_Z - DECK_Z),
                   (sx, (Y_FRONT + 0.67 + Y_BAY - 0.34) * 0.5, (DECK_Z + LOW_WALL_Z) * 0.5), mat_index=MAT_WALL)

    # Front porch brick-plaster wing dwarf walls (at Y_FRONT + 0.35 strictly BETWEEN corner & side! And front wing bays along Y_FRONT!)
    # Wait: look at bengkel_crop.png! The front dwarf walls sit cleanly under the front eave edge between corner post & inward return toward OPEN_X0 / OPEN_X1!
    fw_l_x0, fw_l_x1 = -HX + 0.72, OPEN_X0 + 0.28
    fw_r_x0, fw_r_x1 = OPEN_X1 - 0.28, HX - 0.72
    kl.add_box(bm, (fw_l_x1 - fw_l_x0, WALL_T * 0.85, LOW_WALL_Z - DECK_Z), ((fw_l_x0 + fw_l_x1) * 0.5, Y_FRONT + 0.35, (DECK_Z + LOW_WALL_Z) * 0.5), mat_index=MAT_WALL)
    kl.add_box(bm, (fw_r_x1 - fw_r_x0, WALL_T * 0.85, LOW_WALL_Z - DECK_Z), ((fw_r_x0 + fw_r_x1) * 0.5, Y_FRONT + 0.35, (DECK_Z + LOW_WALL_Z) * 0.5), mat_index=MAT_WALL)
    # Workshop front entrance side walls at Y_BAY (from outer wall to OPEN_X0 & OPEN_X1 -> enclosed cozy garage interior!)
    kl.add_box(bm, (OPEN_X0 - 0.29 - (-HX + 0.74), WALL_T * 0.85, post_h - 0.02),
               ((-HX + 0.74 + OPEN_X0 - 0.29) * 0.5, Y_BAY, DECK_Z + (post_h - 0.02) * 0.5), mat_index=MAT_WALL)
    kl.add_box(bm, ((HX - 0.74) - (OPEN_X1 + 0.29), WALL_T * 0.85, post_h - 0.02),
               ((OPEN_X1 + 0.29 + HX - 0.74) * 0.5, Y_BAY, DECK_Z + (post_h - 0.02) * 0.5), mat_index=MAT_WALL)
    # Workshop header beam above open bay (OPEN_X0+0.29 .. OPEN_X1-0.29) + back wall tie beam
    kl.add_box(bm, ((OPEN_X1 - 0.29) - (OPEN_X0 + 0.29), 0.52, 0.46), ((OPEN_X0 + OPEN_X1) * 0.5, Y_BAY, BACK_WALL_TOP + 0.23), mat_index=MAT_TIMBER)

    # Back Wall (+Y): split cleanly on either side of center post X=0!
    for ua, ub in ((-HX + 0.74, -0.30), (+0.30, HX - 0.74)):
        kl.add_box(bm, (ub - ua, WALL_T * 0.85, post_h - 0.02), ((ua + ub) * 0.5, Y_BACK - 0.40, DECK_Z + (post_h - 0.02) * 0.5), mat_index=MAT_WALL)
        kl.add_box(bm, (ub - ua, 0.54, 0.46), ((ua + ub) * 0.5, Y_BACK - 0.40, BACK_WALL_TOP + 0.23), mat_index=MAT_TIMBER)

    # 1d. Real 3D Corrugated Galvanized Zinc Gable Roof + Overhanging Timber Purlins/Rafters!
    # Purlins running along X (cleanly below corrugated sheets -> 0 Z-fight!)
    for t in (0.14, 0.52, 0.90):
        yf = APEX_Y + (FRONT_EAVE_Y - APEX_Y) * t
        zf = RIDGE_Z + (FRONT_EAVE_Z - RIDGE_Z) * t
        kl.add_box(bm, (ROOF_HX * 2.0 - 0.30, 0.32, 0.32), (0.0, yf, zf - 0.36), mat_index=MAT_TIMBER)
        yb = APEX_Y + (BACK_EAVE_Y - APEX_Y) * t
        zb = RIDGE_Z + (BACK_EAVE_Z - RIDGE_Z) * t
        kl.add_box(bm, (ROOF_HX * 2.0 - 0.30, 0.32, 0.32), (0.0, yb, zb - 0.36), mat_index=MAT_TIMBER)

    # Exposed gable rafters at ends & center (lowered cleanly below corrugated waves -> 0 overlap!)
    for rx in (-ROOF_HX + 0.35, -HX + 0.40, +HX - 0.40, +ROOF_HX - 0.35):
        kl.add_beam(bm, (rx, APEX_Y - 0.14, RIDGE_Z - 0.56), (rx, FRONT_EAVE_Y + 0.12, FRONT_EAVE_Z - 0.48), 0.28, 0.28, mat_index=MAT_TIMBER)
        kl.add_beam(bm, (rx, APEX_Y + 0.14, RIDGE_Z - 0.56), (rx, BACK_EAVE_Y - 0.12, BACK_EAVE_Z - 0.48), 0.28, 0.28, mat_index=MAT_TIMBER)

    # Real 3D corrugated roof sheets + stepped top galvanized ridge hood matching bengkel_crop.png!
    for tier, (t0, t1, lift_z, hx_d) in enumerate(((0.0, 0.22, 0.16, 0.0), (0.20, 1.0, 0.00, 0.025))):
        yf0 = APEX_Y + (FRONT_EAVE_Y - APEX_Y) * t0; zf0 = RIDGE_Z + (FRONT_EAVE_Z - RIDGE_Z) * t0 + lift_z
        yf1 = APEX_Y + (FRONT_EAVE_Y - APEX_Y) * t1; zf1 = RIDGE_Z + (FRONT_EAVE_Z - RIDGE_Z) * t1 + lift_z
        add_corrugated_sheet(bm, ROOF_HX - hx_d, yf0, zf0, yf1, zf1, 0.12, n_waves=26, wave_amp=0.075, mat_index=MAT_ZINC)

        yb0 = APEX_Y + (BACK_EAVE_Y - APEX_Y) * t0; zb0 = RIDGE_Z + (BACK_EAVE_Z - RIDGE_Z) * t0 + lift_z
        yb1 = APEX_Y + (BACK_EAVE_Y - APEX_Y) * t1; zb1 = RIDGE_Z + (BACK_EAVE_Z - BACK_EAVE_Z if False else BACK_EAVE_Z - RIDGE_Z) * t1 + lift_z
        add_corrugated_sheet(bm, ROOF_HX - hx_d, yb0, zb0, yb1, zb1, 0.12, n_waves=26, wave_amp=0.075, mat_index=MAT_ZINC)

    # Dark zinc apex ridge flashing cap (lifted slightly above corrugated crest!)
    kl.add_cyl(bm, 0.34, ROOF_HX * 2.0 + 0.15, (0.0, APEX_Y, RIDGE_Z + 0.42), segs=6, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=MAT_ZINC_RIDGE)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_shell = bpy.data.meshes.new("bengkel_motor_high")
    bm.to_mesh(m_shell); bm.free()
    shell_obj = bpy.data.objects.new("bengkel_motor_high", m_shell)
    bpy.context.collection.objects.link(shell_obj)
    for ms in mats_shell: shell_obj.data.materials.append(ms)
    kl.select_only(shell_obj)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(40.0), island_margin=0.005); bpy.ops.object.mode_set(mode="OBJECT")

    # =======================================================================
    # PART 2: bengkel_tires — Stack of 4 Flat + 2 Leaning Rubber Tires!
    # Placed at front-right outside dwarf wall matching bengkel_crop.png
    # =======================================================================
    mat_tire = kl.make_matte_material("BK_RubberTire", "#1E201E", roughness=0.90)
    bmt = bmesh.new()
    tx_c, ty_c = +4.65, Y_FRONT - 1.55
    for k in range(4):
        z_t = 0.42 + k * 0.84
        dx = (k % 2) * 0.10 - 0.05
        dy = ((k + 1) % 2) * 0.08 - 0.04
        add_torus_tire(bmt, (tx_c + dx, ty_c + dy, z_t), (0.02 * (k - 1), 0.0, 0.4 * k),
                       major_r=1.34, tube_r=0.42, segs_u=14, segs_v=6, mat_index=0)
    # 2 Leaning vertical tires (1 left behind stack, 1 right front — exact ref count!)
    add_torus_tire(bmt, (tx_c - 2.15, ty_c + 0.15, 1.72), (math.radians(82.0), math.radians(-18.0), 0.35),
                   major_r=1.30, tube_r=0.40, segs_u=14, segs_v=6, mat_index=0)
    add_torus_tire(bmt, (tx_c + 2.05, ty_c - 0.25, 1.72), (math.radians(82.0), math.radians(+22.0), -0.45),
                   major_r=1.30, tube_r=0.40, segs_u=14, segs_v=6, mat_index=0)

    bmesh.ops.recalc_face_normals(bmt, faces=bmt.faces)
    mt = bpy.data.meshes.new("bengkel_tires")
    bmt.to_mesh(mt); bmt.free()
    tires_obj = bpy.data.objects.new("bengkel_tires", mt)
    bpy.context.collection.objects.link(tires_obj)
    tires_obj.data.materials.append(mat_tire)

    # =======================================================================
    # PART 3: bengkel_props — Wooden Workbench, Oil Can & Mechanic Stool
    # =======================================================================
    mat_iron = kl.make_matte_material("BK_IronCan", "#3D403D", roughness=0.55)
    bmp = bmesh.new()
    # Long workshop workbench along interior back wall (+Y)
    wb_cx, wb_cy = -1.60, Y_BACK - 2.35
    kl.add_box(bmp, (9.4, 2.5, 0.22), (wb_cx, wb_cy, DECK_Z + 2.85), mat_index=0)
    kl.add_box(bmp, (8.8, 1.9, 0.16), (wb_cx, wb_cy, DECK_Z + 0.90), mat_index=0)
    for lx in (wb_cx - 4.3, wb_cx + 4.3):
        for ly in (wb_cy - 1.0, wb_cy + 1.0):
            kl.add_box(bmp, (0.34, 0.34, 2.74), (lx, ly, DECK_Z + 1.37), mat_index=0)
    # Oil bottle & wrench box on bench
    kl.add_cyl(bmp, 0.24, 0.68, (wb_cx + 2.8, wb_cy - 0.3, DECK_Z + 3.30), segs=8, mat_index=1)
    kl.add_box(bmp, (1.1, 0.65, 0.40), (wb_cx - 2.2, wb_cy, DECK_Z + 3.16), mat_index=1)
    # Small wooden mechanic stool tucked near left dwarf wall
    st_cx, st_cy = -8.4, Y_FRONT + 2.2
    kl.add_box(bmp, (1.45, 1.35, 0.18), (st_cx, st_cy, DECK_Z + 1.48), mat_index=0)
    for lx in (st_cx - 0.55, st_cx + 0.55):
        for ly in (st_cy - 0.50, st_cy + 0.50):
            kl.add_box(bmp, (0.20, 0.20, 1.39), (lx, ly, DECK_Z + 0.695), mat_index=0)

    bmesh.ops.recalc_face_normals(bmp, faces=bmp.faces)
    mp_mesh = bpy.data.meshes.new("bengkel_props")
    bmp.to_mesh(mp_mesh); bmp.free()
    props_obj = bpy.data.objects.new("bengkel_props", mp_mesh)
    bpy.context.collection.objects.link(props_obj)
    props_obj.data.materials.append(mats_shell[MAT_RAMP_WOOD])
    props_obj.data.materials.append(mat_iron)

    # -----------------------------------------------------------------------
    # Validation, ZERO Z-Fighting Audit & R15 Enterability
    # -----------------------------------------------------------------------
    parts_bake = [tires_obj, props_obj]
    all_objs = [shell_obj] + parts_bake

    bpy.ops.object.select_all(action="DESELECT")
    for po in parts_bake: po.select_set(True)
    bpy.context.view_layer.objects.active = tires_obj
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
                print(f"Z-FIGHT: {o1} vs {o2} area={area:.5f}m2 c1={tuple(round(x/STUD,2) for x in c1)} c2={tuple(round(x/STUD,2) for x in c2)}")
    print(f"Z-FIGHT AUDIT [BENGKEL]: real_same_facing_polygon_overlaps = {same_hits}")
    assert same_hits == 0, f"Found {same_hits} same-facing coplanar overlaps!"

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
        f"R15 ENTERABILITY: openBay={(OPEN_X1-0.29)-(OPEN_X0+0.29):.2f}W x {post_h:.2f}H | "
        f"frontHead={BACK_WALL_TOP - DECK_Z:.2f} | shopFloor={(HX-0.8)*2:.1f}W x {Y_BACK-Y_BAY-0.8:.1f}D"
    )

    kl.ensure_dir(TEX_DIR)
    tex_shell = bake_objects_to_pbr([shell_obj], "bengkel_shell", tex_size=1024)
    tex_parts = bake_objects_to_pbr(parts_bake, "bengkel_parts", tex_size=1024)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"; sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "bengkel_motor_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs: o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False)

    kl.write_meta(
        {
            "asset": "bengkel_motor",
            "version": 1,
            "reference": "docs/concept/ref_3d_rumah_kayu_bengkel.jpg",
            "totalTriangles": total_tris,
            "budgetMaxTris": 4500,
            "dimensionsStuds": meta_main["dimensionsStuds"],
            "separateParts": [o.name for o in all_objs],
            "glb": glb_path,
            "shellTextures": tex_shell,
            "partsTextures": tex_parts,
        },
        os.path.join(MESH_DIR, "bengkel_motor_high.meta.json"),
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_bengkel_motor()
