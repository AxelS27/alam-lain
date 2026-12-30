"""Desa Wening — 12. Rumah Joglo (Noble Central Java Teakwood Manor House).

Reference: docs/concept/ref_3d_rumah_joglo.jpg (Orthographic Front + Side elevations)
Measured Reference Proportions:
- Front W/H: 1.161 | Side D/H: 1.177 (~54W x 52D x 46H studs!)
- Tall mossy concrete plinth (DECK_Z = 4.40) w/ coping trim & 4-tread centered
  front staircase flanked by 2 stepped concrete cheek stringers (pipi tangga)
- Unified horizontal-eave 3-pitch symmetric Joglo roof centered cleanly over the
  entire footprint (open front veranda + enclosed inner wood gebyok dalem):
  - Steep towering Brunjung crown (Z = 28.0 -> 44.5) w/ terracotta makuto crest
  - Mid flaring Penanggap & lower Panitih skirts down to Z = 18.80 perimeter eave
- Rich dark-carved aged teakwood gebyok walls + 4 veranda columns on stepped umpaks
  + carved knee brackets + 4 interior Saka Guru columns + 6 true-cutout louvered windows

Budget: <= 4,500 tris combined (Hero Landmark / Manor tier, docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)

Editable Separated MeshParts (in build/meshes/rumah_joglo_high.glb):
1. rumah_joglo_high  — Plinth, stairs & stringers, 4 umpak veranda columns, carved brackets,
                       cutout teak gebyok walls, 3-pitch Joglo roof + makuto finials,
                       and 4 interior Saka Guru pillars.
2. joglo_door_L      — Left carved front double door leaf (hinge pivot; 0.00 closed!).
3. joglo_door_R      — Right carved front double door leaf (hinge pivot; 0.00 closed!).
4. joglo_windows     — Door frame/transom + 8 twin-bay louvered teak window assemblies.
5. joglo_props       — Interior carved teak guest divan & low table along back hall.
6. joglo_glass       — Clear transparent glass panes behind all 8 true window cutouts.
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
# Reference-Calibrated Dimensions (studs; Front = -Y)
# Unified Horizontal-Eave Symmetric Joglo: Front W/H ~ 1.16, Side D/H ~ 1.17
# ---------------------------------------------------------------------------
BODY_HX = 21.60            # 43.2 studs enclosed wooden gebyok hall width
PORCH_Y0 = -20.80          # Front veranda column & plinth edge (-Y)
BODY_Y0 = -6.80            # Front gebyok wall outer face (-Y -> 14.0D open front veranda!)
BODY_Y1 = +20.80           # Back wall outer face (+Y -> 27.6D enclosed interior!)
WALL_T = 0.85

# Roof centered at (0.0, ROOF_CY = 0.0) so front veranda & back wall match unified eave level!
ROOF_CY = 0.0
EAVE_HX = 27.00            # 54.0 total roof width
EAVE_HY = 25.80            # 51.6 total roof depth
EAVE_Z = 18.80             # Unified horizontal perimeter eave (all 4 sides!)

MID_HX = 16.50
MID_HY = 14.50
MID_Z = 22.80

KNEE_HX = 10.80
KNEE_HY = 8.40
KNEE_Z = 28.40

RIDGE_HX = 5.40
RIDGE_HY = 0.45
RIDGE_Z = 44.20            # Steep towering Javanese Joglo crown!
FINIAL_Z = 46.80           # Makuto rooftop crest top (54.0 / 46.8 = 1.154 vs Ref 1.161!)

DECK_Z = 4.40              # Tall mossy concrete plinth w/ 4-tread centered front stairs
WALL_TOP_Z = EAVE_Z + 0.40 # 19.20 meets roof soffit cleanly
WAIST_Z = 8.80             # Lower gebyok carved rail height

POST_XS = (-20.80, -7.40, +7.40, +20.80)

# Openings (R15 Enterable Double Door + 8 Real Cutout Windows!)
DOOR_W = 6.00              # Frame outer -> clear 5.40W (2 x 2.70 leaves!)
DOOR_H = 9.00              # Clear dh = 8.62H >= 7.0H R15!
TRANSOM_Z1 = DECK_Z + DOOR_H + 1.80  # 15.20
FRM_T = 0.30

WIN_W = 5.20
WIN_Z0 = WAIST_Z + 0.30    # 9.10 sits directly over lower gebyok wainscot rail!
WIN_Z1 = 15.20


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.50, ao_strength=0.42):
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


def add_hip_frustum_ring(bm, hx_out, hy_out, z_out, hx_in, hy_in, z_in, thick_z, cy=0.0, mat_index=0):
    def qv(hx, hy, z):
        return [
            bm.verts.new((-hx * STUD, (cy - hy) * STUD, z * STUD)),
            bm.verts.new((+hx * STUD, (cy - hy) * STUD, z * STUD)),
            bm.verts.new((+hx * STUD, (cy + hy) * STUD, z * STUD)),
            bm.verts.new((-hx * STUD, (cy + hy) * STUD, z * STUD)),
        ]
    ol, ou = qv(hx_out, hy_out, z_out), qv(hx_out, hy_out, z_out + thick_z)
    il, iu = qv(hx_in, hy_in, z_in), qv(hx_in, hy_in, z_in + thick_z)
    faces = []
    for i in range(4):
        j = (i + 1) % 4
        faces.append(bm.faces.new([ou[i], ou[j], iu[j], iu[i]]))
        faces.append(bm.faces.new([il[i], il[j], ol[j], ol[i]]))
        faces.append(bm.faces.new([ol[i], ol[j], ou[j], ou[i]]))
        faces.append(bm.faces.new([iu[i], iu[j], il[j], il[i]]))
    for f in faces:
        f.material_index = mat_index


# ---------------------------------------------------------------------------
# Procedural Reference-Sampled Materials
# ---------------------------------------------------------------------------
def make_teak_gebyok_mat(name: str, hi="#634832", mid="#4A3422", lo="#312014", plank_lines=True):
    """Rich dark-aged Javanese carved teak wood walls, pillars & gebyok panels."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (13.0, 13.0, 1.4)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ng = nt.nodes.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 2.6; ng.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], ng.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.22, kl.hex_to_linear(lo)), (0.55, kl.hex_to_linear(mid)), (0.86, kl.hex_to_linear(hi))])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])

    base_out = rc.outputs["Color"]
    bump_src = ng.outputs["Fac"]
    if plank_lines:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        add_u = nt.nodes.new("ShaderNodeMath"); add_u.operation = "ADD"
        nt.links.new(sep.outputs["X"], add_u.inputs[0]); nt.links.new(sep.outputs["Y"], add_u.inputs[1])
        comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(add_u.outputs["Value"], comb.inputs["X"])
        wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"
        wv.wave_profile = "SAW"; wv.inputs["Scale"].default_value = 2.0
        nt.links.new(comb.outputs["Vector"], wv.inputs["Vector"])
        rm_s = nt.nodes.new("ShaderNodeValToRGB")
        set_ramp_stops(rm_s.color_ramp, [(0.0, (0.55, 0.55, 0.55, 1)), (0.14, (1.0, 1.0, 1.0, 1))])
        nt.links.new(wv.outputs["Fac"], rm_s.inputs["Fac"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
        nt.links.new(rc.outputs["Color"], mx.inputs[6]); nt.links.new(rm_s.outputs["Color"], mx.inputs[7])
        base_out = mx.outputs[2]
        bump_src = wv.outputs["Fac"]

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.42; bump.inputs["Distance"].default_value = 0.018
    nt.links.new(bump_src, bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.87
    nt.links.new(_wire_ao_tint(nt, base_out, 0.42, 0.45), bsdf.inputs["Base Color"])
    return mat


def make_terracotta_joglo_tile_mat(name: str, is_cap: bool = False):
    """Weathered terracotta-ochre clay tiles with subtle olive moss along skirt joints."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_uv = nt.nodes.new("ShaderNodeMath"); add_uv.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_uv.inputs[0]); nt.links.new(sep.outputs["Y"], add_uv.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(add_uv.outputs["Value"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.inputs["Scale"].default_value = 2.0 if is_cap else 5.0; br.inputs["Mortar Size"].default_value = 0.035
    br.inputs["Brick Width"].default_value = 0.40; br.inputs["Row Height"].default_value = 0.36
    br.inputs["Color1"].default_value = kl.hex_to_linear("#A3755B" if is_cap else "#8F6149")
    br.inputs["Color2"].default_value = kl.hex_to_linear("#885D46" if is_cap else "#714B38")
    br.inputs["Mortar"].default_value = kl.hex_to_linear("#452D1E")
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    # Subtle weathered lichen-moss speckles matching Joglo roof slope!
    nm = nt.nodes.new("ShaderNodeTexNoise"); nm.inputs["Scale"].default_value = 2.0; nm.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], nm.inputs["Vector"])
    rm_k = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_k.color_ramp, [(0.56, (0, 0, 0, 1)), (0.72, (0.78, 0.78, 0.78, 1))])
    nt.links.new(nm.outputs["Fac"], rm_k.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_k.outputs["Color"], mx.inputs["Factor"]); nt.links.new(br.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear("#565E32")

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.50; bump.inputs["Distance"].default_value = 0.022
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.90
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.44, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_mossy_concrete_mat(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.5; n1.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.24, kl.hex_to_linear("#52514B")), (0.56, kl.hex_to_linear("#76746C")), (0.85, kl.hex_to_linear("#949188"))])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])

    z_mr = nt.nodes.new("ShaderNodeMapRange"); z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = 0.0; z_mr.inputs["From Max"].default_value = DECK_Z * STUD
    z_mr.inputs["To Min"].default_value = 0.92; z_mr.inputs["To Max"].default_value = 0.14
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
    nt.links.new(z_mr.outputs["Result"], mm.inputs[0]); nt.links.new(n1.outputs["Fac"], mm.inputs[1])
    rm_k = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_k.color_ramp, [(0.20, (0, 0, 0, 1)), (0.55, (0.78, 0.78, 0.78, 1))])
    nt.links.new(mm.outputs["Value"], rm_k.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(rm_k.outputs["Color"], mx.inputs["Factor"]); nt.links.new(rc.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear("#4B532B")
    bsdf.inputs["Roughness"].default_value = 0.93
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.45, 0.42), bsdf.inputs["Base Color"])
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


def build_rumah_joglo():
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("JG_") or mat.name.startswith("joglo") or mat.name.startswith("rumah_joglo"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    MAT_GEBYOK = 0
    MAT_TEAK = 1
    MAT_CONC = 2
    MAT_TILE = 3
    MAT_CAP = 4
    MAT_IN_FLOOR = 5

    mats_shell = [
        make_teak_gebyok_mat("JG_GebyokWall", "#573E2A", "#412D1D", "#2B1C11", plank_lines=True),
        make_teak_gebyok_mat("JG_TeakFrame", "#664A33", "#4F3724", "#362316", plank_lines=False),
        make_mossy_concrete_mat("JG_MossConcrete"),
        make_terracotta_joglo_tile_mat("JG_JogloTile", is_cap=False),
        make_terracotta_joglo_tile_mat("JG_MakutoCap", is_cap=True),
        kl.make_matte_material("JG_InnerFloor", "#6B5E50", roughness=0.88),
    ]

    # =======================================================================
    # PART 1: rumah_joglo_high (ZERO Z-Fighting butt-joints!)
    # =======================================================================
    bm = bmesh.new()

    # 1a. Tall Stepped Concrete Plinth + Coping Trim + 4-Tread Front Stairs w/ Stringer Cheeks!
    pl_hx = BODY_HX + 0.70
    pl_y0 = PORCH_Y0 - 0.70
    pl_y1 = BODY_Y1 + 0.70
    pl_h = DECK_Z - 0.60
    kl.add_box(bm, (pl_hx * 2.0, pl_y1 - pl_y0, pl_h), (0.0, (pl_y0 + pl_y1) * 0.5, pl_h * 0.5), mat_index=MAT_CONC)
    # Overhanging plinth top coping rim (Z = pl_h .. DECK_Z)
    kl.add_box(bm, (pl_hx * 2.0 + 0.56, (pl_y1 - pl_y0) + 0.56, 0.60), (0.0, (pl_y0 + pl_y1) * 0.5, pl_h + 0.30), mat_index=MAT_CONC)

    # 4 Concrete front steps + 2 sloped cheek stringer walls (pipi tangga, 0.00 overlap!)
    st_w = 12.60
    cheek_w = 0.75
    tread_w = st_w - cheek_w * 2.0
    st_front_edge = pl_y0 - 0.28
    tread_d = 1.45
    for k in range(4):
        z_t = DECK_Z * (4 - k) / 4.25
        yc = st_front_edge - (k + 0.5) * tread_d
        kl.add_box(bm, (tread_w, tread_d, z_t), (0.0, yc, z_t * 0.5), mat_index=MAT_CONC)
    # 2 Stepped/sloped cheek stringer walls flanking stairs cleanly outside tread_w!
    for sx in (-st_w * 0.5 + cheek_w * 0.5, +st_w * 0.5 - cheek_w * 0.5):
        for k in range(4):
            z_c = DECK_Z * (4.1 - k * 0.88) / 4.1
            yc = st_front_edge - (k + 0.5) * tread_d
            kl.add_box(bm, (cheek_w, tread_d, z_c), (sx, yc, z_c * 0.5), mat_index=MAT_CONC)

    # Interior floor pad + flush doorway threshold sill slab (0.00 bottom door gap!)
    FLOOR_Z = DECK_Z + 0.08
    in_cy = (BODY_Y0 + BODY_Y1) * 0.5
    kl.add_box(bm, ((BODY_HX - WALL_T - 0.20) * 2.0, (BODY_Y1 - BODY_Y0) - WALL_T * 2.0 - 0.30, 0.08),
               (0.0, in_cy, DECK_Z + 0.04), mat_index=MAT_IN_FLOOR)
    kl.add_box(bm, (DOOR_W - FRM_T * 2.0, WALL_T + 0.08, 0.08),
               (0.0, BODY_Y0 + WALL_T * 0.5, DECK_Z + 0.04), mat_index=MAT_IN_FLOOR)

    # 1b. 4 Front Veranda Molded Umpaks & Teak Columns + Carved Timber Knee Brackets!
    p_y = PORCH_Y0 + 0.35
    col_top = WALL_TOP_Z - 0.65
    for px in POST_XS:
        # Molded double stone umpak pedestal
        kl.add_box(bm, (1.56, 1.56, 0.54), (px, p_y, DECK_Z + 0.27), mat_index=MAT_CONC)
        kl.add_box(bm, (1.22, 1.22, 0.72), (px, p_y, DECK_Z + 0.54 + 0.36), mat_index=MAT_CONC)
        col_z0 = DECK_Z + 1.26
        kl.add_box(bm, (0.82, 0.82, col_top - col_z0), (px, p_y, (col_z0 + col_top) * 0.5), mat_index=MAT_TEAK)
    # Front veranda header tie beam + outer side tie beams + carved wooden eave brackets!
    kl.add_box(bm, (BODY_HX * 2.0 + 0.40, 0.80, 0.72), (0.0, p_y, col_top + 0.36), mat_index=MAT_TEAK)
    for sx in (-BODY_HX + 0.80, +BODY_HX - 0.80):
        kl.add_box(bm, (0.76, (BODY_Y0 - p_y) - 0.80, 0.68), (sx, (p_y + 0.40 + BODY_Y0 - 0.40) * 0.5, col_top + 0.34), mat_index=MAT_TEAK)
    # Paired ornamental Javanese knee brackets (stepped thinner 0.26 & offset 0.08 cleanly on opposite sides of center!)
    for px, dirs in ((-20.80, (+1,)), (-7.40, (-1, +1)), (+7.40, (-1, +1)), (+20.80, (-1,))):
        for d in dirs:
            kl.add_beam(bm, (px + d * 0.22, p_y, col_top - 2.50), (px + d * 2.60, p_y, col_top), 0.26, 0.30, mat_index=MAT_TEAK)
    for sx in (-BODY_HX + 0.80, +BODY_HX - 0.80):
        kl.add_beam(bm, (sx, p_y + 0.22, col_top - 2.50), (sx, p_y + 2.60, col_top), 0.26, 0.30, mat_index=MAT_TEAK)
    # Corner projecting eave S-brackets along outer walls!
    for sx in (-1, 1):
        for py in (p_y, BODY_Y0 + 0.45, BODY_Y1 - 0.45):
            kl.add_beam(bm, (sx * (BODY_HX - 0.45), py, WALL_TOP_Z - 2.80),
                        (sx * (EAVE_HX - 1.40), py, EAVE_Z - 0.25), 0.32, 0.34, mat_index=MAT_TEAK)

    # 1c. Inner Wooden Gebyok House Posts & Cutout Walls + 4 Grand Interior Saka Guru Columns!
    w_post_z0 = DECK_Z - 0.02
    w_post_h = WALL_TOP_Z - w_post_z0
    for px in (-BODY_HX + 0.45, +BODY_HX - 0.45):
        for py in (BODY_Y0 + 0.45, BODY_Y1 - 0.45):
            kl.add_box(bm, (1.06, 1.06, w_post_h), (px, py, w_post_z0 + w_post_h * 0.5), mat_index=MAT_TEAK)
    for px in (-7.40, +7.40):
        kl.add_box(bm, (0.88, WALL_T + 0.22, w_post_h), (px, BODY_Y0 + WALL_T * 0.5, w_post_z0 + w_post_h * 0.5), mat_index=MAT_TEAK)
    kl.add_box(bm, (0.88, WALL_T + 0.22, w_post_h), (0.0, BODY_Y1 - WALL_T * 0.5, w_post_z0 + w_post_h * 0.5), mat_index=MAT_TEAK)
    for sx in (-BODY_HX + WALL_T * 0.5, +BODY_HX - WALL_T * 0.5):
        kl.add_box(bm, (WALL_T + 0.22, 0.88, w_post_h), (sx, in_cy, w_post_z0 + w_post_h * 0.5), mat_index=MAT_TEAK)

    # 4 Grand Interior Saka Guru Pillars standing cleanly on FLOOR_Z (supporting towering Brunjung crown!)
    for sgx in (-5.60, +5.60):
        for sgy in (in_cy - 5.20, in_cy + 5.20):
            kl.add_box(bm, (0.95, 0.95, KNEE_Z - FLOOR_Z - 0.40), (sgx, sgy, FLOOR_Z + (KNEE_Z - FLOOR_Z - 0.40) * 0.5), mat_index=MAT_TEAK)

    # Four carved dark teak gebyok walls divided cleanly strictly BETWEEN posts!
    w_z0 = DECK_Z - 0.03
    add_wall_with_cutouts(bm, "X", BODY_Y0 + WALL_T * 0.5, -BODY_HX + 0.98, -7.84, w_z0, WALL_TOP_Z, WALL_T,
                          [(-14.2 - WIN_W * 0.5, -14.2 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_GEBYOK)
    add_wall_with_cutouts(bm, "X", BODY_Y0 + WALL_T * 0.5, -6.96, +6.96, w_z0, WALL_TOP_Z, WALL_T,
                          [(-DOOR_W * 0.5, +DOOR_W * 0.5, w_z0, TRANSOM_Z1)], MAT_GEBYOK)
    add_wall_with_cutouts(bm, "X", BODY_Y0 + WALL_T * 0.5, +7.84, BODY_HX - 0.98, w_z0, WALL_TOP_Z, WALL_T,
                          [(+14.2 - WIN_W * 0.5, +14.2 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_GEBYOK)

    add_wall_with_cutouts(bm, "X", BODY_Y1 - WALL_T * 0.5, -BODY_HX + 0.98, -0.44, w_z0, WALL_TOP_Z, WALL_T,
                          [(-11.0 - WIN_W * 0.5, -11.0 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_GEBYOK)
    add_wall_with_cutouts(bm, "X", BODY_Y1 - WALL_T * 0.5, +0.44, BODY_HX - 0.98, w_z0, WALL_TOP_Z, WALL_T,
                          [(+11.0 - WIN_W * 0.5, +11.0 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_GEBYOK)

    side_y1 = (BODY_Y0 + 0.98 + in_cy - 0.44) * 0.5   # ~ -0.06
    side_y2 = (in_cy + 0.44 + BODY_Y1 - 0.98) * 0.5   # ~ +13.64
    for sx in (-BODY_HX + WALL_T * 0.5, +BODY_HX - WALL_T * 0.5):
        add_wall_with_cutouts(bm, "Y", sx, BODY_Y0 + 0.98, in_cy - 0.44, w_z0, WALL_TOP_Z, WALL_T,
                              [(side_y1 - WIN_W * 0.5, side_y1 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_GEBYOK)
        add_wall_with_cutouts(bm, "Y", sx, in_cy + 0.44, BODY_Y1 - 0.98, w_z0, WALL_TOP_Z, WALL_T,
                              [(side_y2 - WIN_W * 0.5, side_y2 + WIN_W * 0.5, WIN_Z0, WIN_Z1)], MAT_GEBYOK)

    # Raised horizontal teak waist rail trim along side/back exteriors (inset 0.04 at ends -> 0 Z-fight!)
    for ua, ub in ((-BODY_HX + 1.02, -0.48), (+0.48, BODY_HX - 1.02)):
        kl.add_box(bm, (ub - ua, WALL_T + 0.14, 0.34), ((ua + ub) * 0.5, BODY_Y1 - WALL_T * 0.5, WAIST_Z - 0.17), mat_index=MAT_TEAK)
    for sx in (-BODY_HX + WALL_T * 0.5, +BODY_HX - WALL_T * 0.5):
        for ya, yb in ((BODY_Y0 + 1.02, in_cy - 0.48), (in_cy + 0.48, BODY_Y1 - 1.02)):
            kl.add_box(bm, (WALL_T + 0.14, yb - ya, 0.34), (sx, (ya + yb) * 0.5, WAIST_Z - 0.17), mat_index=MAT_TEAK)

    # 1d. Unified Horizontal-Eave 3-Pitch Joglo Roof + Terracotta Makuto Crest!
    # Eave fascia perimeter trim (lisplang) strictly under eave ring
    kl.add_box(bm, (EAVE_HX * 2.0 - 0.90, 0.36, 0.65), (0.0, ROOF_CY - EAVE_HY + 0.25, EAVE_Z - 0.36), mat_index=MAT_TEAK)
    kl.add_box(bm, (EAVE_HX * 2.0 - 0.90, 0.36, 0.65), (0.0, ROOF_CY + EAVE_HY - 0.25, EAVE_Z - 0.36), mat_index=MAT_TEAK)
    kl.add_box(bm, (0.36, EAVE_HY * 2.0 - 0.20, 0.65), (-EAVE_HX + 0.25, ROOF_CY, EAVE_Z - 0.36), mat_index=MAT_TEAK)
    kl.add_box(bm, (0.36, EAVE_HY * 2.0 - 0.20, 0.65), (+EAVE_HX - 0.25, ROOF_CY, EAVE_Z - 0.36), mat_index=MAT_TEAK)

    def add_joglo_tier(hx0, hy0, z0, hx1, hy1, z1, n_steps, seed_off=0):
        add_hip_frustum_ring(bm, hx0 - 0.16, hy0 - 0.16, z0 - 0.52,
                             hx1 - 0.10, hy1 - 0.10, z1 - 0.52, 0.14, cy=ROOF_CY, mat_index=MAT_TEAK)
        for c in range(n_steps):
            t0, t1 = c / n_steps, (c + 1.0) / n_steps
            ax0 = hx0 + (hx1 - hx0) * t0 - ((c + seed_off) % 2) * 0.025
            ay0 = hy0 + (hy1 - hy0) * t0 - ((c + seed_off) % 2) * 0.025
            az0 = z0 + (z1 - z0) * t0 + 0.08
            ax1 = hx0 + (hx1 - hx0) * t1 - ((c + seed_off) % 2) * 0.025
            ay1 = hy0 + (hy1 - hy0) * t1 - ((c + seed_off) % 2) * 0.025
            az1 = z0 + (z1 - z0) * t1 + 0.01
            add_hip_frustum_ring(bm, ax0, ay0, az0, ax1, ay1, az1, 0.20, cy=ROOF_CY, mat_index=MAT_TILE)

    # 3 Classic Javanese Joglo Tiers: Panitih (4), Penanggap (3), Steep Brunjung Crown (6)!
    add_joglo_tier(EAVE_HX, EAVE_HY, EAVE_Z, MID_HX, MID_HY, MID_Z, n_steps=4, seed_off=0)
    add_joglo_tier(MID_HX, MID_HY, MID_Z, KNEE_HX, KNEE_HY, KNEE_Z, n_steps=3, seed_off=1)
    add_joglo_tier(KNEE_HX, KNEE_HY, KNEE_Z, RIDGE_HX, RIDGE_HY, RIDGE_Z, n_steps=6, seed_off=0)

    # Continuous Terracotta Hip Ridges (jurai) following the 3-pitch profile + flared corner finials!
    for sx in (-1, 1):
        for sy in (-1, 1):
            kl.add_beam(bm, (sx * RIDGE_HX, ROOF_CY + sy * RIDGE_HY, RIDGE_Z + 0.38),
                        (sx * KNEE_HX, ROOF_CY + sy * KNEE_HY, KNEE_Z + 0.42), 0.62, 0.34, mat_index=MAT_CAP)
            kl.add_beam(bm, (sx * (KNEE_HX + 0.14), ROOF_CY + sy * (KNEE_HY + 0.14), KNEE_Z + 0.36),
                        (sx * MID_HX, ROOF_CY + sy * MID_HY, MID_Z + 0.40), 0.60, 0.32, mat_index=MAT_CAP)
            kl.add_beam(bm, (sx * (MID_HX + 0.14), ROOF_CY + sy * (MID_HY + 0.14), MID_Z + 0.34),
                        (sx * EAVE_HX, ROOF_CY + sy * EAVE_HY, EAVE_Z + 0.36), 0.58, 0.32, mat_index=MAT_CAP)
            # Curled upper knee & corner eave terracotta scroll horns (makutha) flaring diagonally outward!
            kl.add_beam(bm, (sx * (KNEE_HX + 0.14), ROOF_CY + sy * (KNEE_HY + 0.14), KNEE_Z + 0.36),
                        (sx * (KNEE_HX + 0.85), ROOF_CY + sy * (KNEE_HY + 0.85), KNEE_Z + 1.35), 0.44, 0.44, mat_index=MAT_CAP)
            kl.add_beam(bm, (sx * (EAVE_HX - 0.18), ROOF_CY + sy * (EAVE_HY - 0.18), EAVE_Z + 0.34),
                        (sx * (EAVE_HX + 0.48), ROOF_CY + sy * (EAVE_HY + 0.48), EAVE_Z + 1.10), 0.44, 0.44, mat_index=MAT_CAP)

    # Top horizontal terracotta ridge beam (nok) + sculpted Makuto crown finial cluster!
    kl.add_cyl(bm, 0.52, RIDGE_HX * 2.0 + 0.40, (0.0, ROOF_CY, RIDGE_Z + 0.42),
               segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=MAT_CAP)
    for fx, fh, fw in ((-RIDGE_HX + 0.35, 1.35, 0.65), (-2.3, 1.55, 0.72), (0.0, 2.25, 1.25), (+2.3, 1.55, 0.72), (+RIDGE_HX - 0.35, 1.35, 0.65)):
        kl.add_box(bm, (fw, 0.44, fh), (fx, ROOF_CY, RIDGE_Z + 0.85 + fh * 0.5), mat_index=MAT_CAP)
    kl.add_cyl(bm, 0.32, 1.05, (0.0, ROOF_CY, RIDGE_Z + 3.45), segs=6, mat_index=MAT_CAP)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_shell = bpy.data.meshes.new("rumah_joglo_high")
    bm.to_mesh(m_shell); bm.free()
    shell_obj = bpy.data.objects.new("rumah_joglo_high", m_shell)
    bpy.context.collection.objects.link(shell_obj)
    for ms in mats_shell: shell_obj.data.materials.append(ms)
    kl.select_only(shell_obj)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(40.0), island_margin=0.005); bpy.ops.object.mode_set(mode="OBJECT")

    # =======================================================================
    # PART 2-3: joglo_door_L & joglo_door_R (0.00 Closed Seam & ZERO Slit!)
    # =======================================================================
    mat_door = make_teak_gebyok_mat("JG_DoorWood", "#543B27", "#3E2A1A", "#28190E", plank_lines=False)
    mat_knob = kl.make_matte_material("JG_BrassRing", "#B89A58", roughness=0.45)

    def make_joglo_leaf(name, dir_sign, astragal=False):
        bmd = bmesh.new()
        w_cl = (DOOR_W - FRM_T * 2.0) * 0.5
        dh = DOOR_H - FRM_T - 0.08
        dt = 0.26
        st = 0.40
        iw = w_cl - st * 2.0
        mc = dir_sign * w_cl * 0.5
        kl.add_box(bmd, (st, dt, dh), (dir_sign * st * 0.5, 0.0, dh * 0.5), mat_index=0)
        kl.add_box(bmd, (st, dt, dh), (dir_sign * (w_cl - st * 0.5), 0.0, dh * 0.5), mat_index=0)
        for rz, rh in ((0.32, 0.64), (3.55, 0.46), (dh - 0.30, 0.60)):
            kl.add_box(bmd, (iw, dt * 0.92, rh), (mc, 0.0, rz), mat_index=0)
        # Flush vertical infill panels (0.64..3.32 & 3.78..dh-0.60 -> ZERO slit gap!)
        kl.add_box(bmd, (iw, dt * 0.52, 2.68), (mc, 0.0, 1.98), mat_index=0)
        kl.add_box(bmd, (iw, dt * 0.52, dh - 4.38), (mc, 0.0, 3.78 + (dh - 4.38) * 0.5), mat_index=0)
        if astragal:
            kl.add_box(bmd, (0.18, 0.06, dh - 0.04), (dir_sign * w_cl, -(dt * 0.5 + 0.04), dh * 0.5), mat_index=0)
        hx = dir_sign * (w_cl - 0.36)
        for sy in (-1, 1):
            kl.add_cyl(bmd, 0.14, 0.14, (hx, sy * (dt * 0.5 + 0.08), 3.75), segs=7, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=1)
        bmesh.ops.recalc_face_normals(bmd, faces=bmd.faces)
        md = bpy.data.meshes.new(name); bmd.to_mesh(md); bmd.free()
        od = bpy.data.objects.new(name, md); bpy.context.collection.objects.link(od)
        od.data.materials.append(mat_door); od.data.materials.append(mat_knob)
        return od

    door_l = make_joglo_leaf("joglo_door_L", +1.0, astragal=True)
    door_l.location = ((-DOOR_W * 0.5 + FRM_T) * STUD, (BODY_Y0 + WALL_T * 0.5) * STUD, FLOOR_Z * STUD)
    door_l.rotation_euler = (0.0, 0.0, math.radians(60.0))

    door_r = make_joglo_leaf("joglo_door_R", -1.0, astragal=False)
    door_r.location = ((+DOOR_W * 0.5 - FRM_T) * STUD, (BODY_Y0 + WALL_T * 0.5) * STUD, FLOOR_Z * STUD)
    door_r.rotation_euler = (0.0, 0.0, math.radians(-52.0))

    # =======================================================================
    # PART 4: joglo_windows — Carved Door Frame + 8 Louvered Gebyok Windows
    # =======================================================================
    bmw = bmesh.new()
    kl.add_box(bmw, (FRM_T, WALL_T + 0.20, TRANSOM_Z1 - (DECK_Z - 0.02)), (-DOOR_W * 0.5 + FRM_T * 0.5, BODY_Y0 + WALL_T * 0.5, (DECK_Z - 0.02 + TRANSOM_Z1) * 0.5), mat_index=0)
    kl.add_box(bmw, (FRM_T, WALL_T + 0.20, TRANSOM_Z1 - (DECK_Z - 0.02)), (+DOOR_W * 0.5 - FRM_T * 0.5, BODY_Y0 + WALL_T * 0.5, (DECK_Z - 0.02 + TRANSOM_Z1) * 0.5), mat_index=0)
    d_in = DOOR_W - FRM_T * 2.0
    for rz in (DECK_Z + DOOR_H - FRM_T * 0.5, TRANSOM_Z1 - FRM_T * 0.5):
        kl.add_box(bmw, (d_in, WALL_T + 0.12, FRM_T), (0.0, BODY_Y0 + WALL_T * 0.5, rz), mat_index=0)
    for b in range(3):
        kl.add_box(bmw, (d_in - 0.08, 0.36, 0.08), (0.0, BODY_Y0 + WALL_T * 0.5, DECK_Z + DOOR_H + 0.36 + b * 0.40), rot_euler=(-0.35, 0, 0), mat_index=0)

    def add_gebyok_window(axis, pos, uc):
        st_thk = WALL_T + 0.20
        rl_thk = WALL_T + 0.12
        ft = 0.20
        vh = WIN_Z1 - WIN_Z0
        zc = (WIN_Z0 + WIN_Z1) * 0.5
        rail_w = WIN_W - ft * 2.0
        sh_top = WIN_Z1 - 1.35
        bay_w = (rail_w - ft) * 0.5
        if axis == "X":
            kl.add_box(bmw, (ft, st_thk, vh), (uc - WIN_W * 0.5 + ft * 0.5, pos, zc), mat_index=0)
            kl.add_box(bmw, (ft, st_thk, vh), (uc + WIN_W * 0.5 - ft * 0.5, pos, zc), mat_index=0)
            kl.add_box(bmw, (ft, st_thk * 0.94, sh_top - ft * 0.5 - (WIN_Z0 + ft)), (uc, pos, (WIN_Z0 + ft + sh_top - ft * 0.5) * 0.5), mat_index=0)
            for rz in (WIN_Z0 + ft * 0.5, sh_top, WIN_Z1 - ft * 0.5):
                kl.add_box(bmw, (rail_w, rl_thk, ft), (uc, pos, rz), mat_index=0)
            for b in range(2):
                kl.add_box(bmw, (rail_w - 0.08, 0.34, 0.08), (uc, pos, sh_top + 0.36 + b * 0.42), rot_euler=(-0.35, 0, 0), mat_index=0)
            for bx in (uc - bay_w * 0.5 - ft * 0.5, uc + bay_w * 0.5 + ft * 0.5):
                for b in range(5):
                    kl.add_box(bmw, (bay_w - 0.08, 0.26, 0.10), (bx, pos, WIN_Z0 + 0.62 + b * 0.80), rot_euler=(-0.38, 0, 0), mat_index=0)
        else:
            kl.add_box(bmw, (st_thk, ft, vh), (pos, uc - WIN_W * 0.5 + ft * 0.5, zc), mat_index=0)
            kl.add_box(bmw, (st_thk, ft, vh), (pos, uc + WIN_W * 0.5 - ft * 0.5, zc), mat_index=0)
            kl.add_box(bmw, (st_thk * 0.94, ft, sh_top - ft * 0.5 - (WIN_Z0 + ft)), (pos, uc, (WIN_Z0 + ft + sh_top - ft * 0.5) * 0.5), mat_index=0)
            for rz in (WIN_Z0 + ft * 0.5, sh_top, WIN_Z1 - ft * 0.5):
                kl.add_box(bmw, (rl_thk, rail_w, ft), (pos, uc, rz), mat_index=0)
            for b in range(2):
                kl.add_box(bmw, (0.34, rail_w - 0.08, 0.08), (pos, uc, sh_top + 0.36 + b * 0.42), rot_euler=(0, 0.35, 0), mat_index=0)
            for by in (uc - bay_w * 0.5 - ft * 0.5, uc + bay_w * 0.5 + ft * 0.5):
                for b in range(5):
                    kl.add_box(bmw, (0.26, bay_w - 0.08, 0.10), (pos, by, WIN_Z0 + 0.62 + b * 0.80), rot_euler=(0, 0.38, 0), mat_index=0)

    for bx in (-14.2, +14.2): add_gebyok_window("X", BODY_Y0 + WALL_T * 0.5, bx)
    for bx in (-11.0, +11.0): add_gebyok_window("X", BODY_Y1 - WALL_T * 0.5, bx)
    for sx in (-BODY_HX + WALL_T * 0.5, +BODY_HX - WALL_T * 0.5):
        for wy in (side_y1, side_y2): add_gebyok_window("Y", sx, wy)

    bmesh.ops.recalc_face_normals(bmw, faces=bmw.faces)
    mw = bpy.data.meshes.new("joglo_windows"); bmw.to_mesh(mw); bmw.free()
    win_obj = bpy.data.objects.new("joglo_windows", mw)
    bpy.context.collection.objects.link(win_obj)
    win_obj.data.materials.append(mat_door)

    # =======================================================================
    # PART 5: joglo_props — Interior Noble Teak Divan & Tea Table
    # =======================================================================
    bmp = bmesh.new()
    kl.add_box(bmp, (8.6, 4.2, 0.24), (-11.0, BODY_Y1 - 3.6, FLOOR_Z + 1.85), mat_index=0)
    kl.add_box(bmp, (8.6, 0.35, 2.2), (-11.0, BODY_Y1 - 1.68, FLOOR_Z + 3.07), mat_index=0)
    for lx in (-14.8, -7.2):
        for ly in (BODY_Y1 - 5.4, BODY_Y1 - 1.8):
            kl.add_box(bmp, (0.34, 0.34, 1.73), (lx, ly, FLOOR_Z + 0.865), mat_index=0)
    # Center low carved teak coffee table
    kl.add_box(bmp, (4.8, 3.2, 0.22), (+11.0, BODY_Y1 - 4.5, FLOOR_Z + 2.10), mat_index=0)
    for lx in (+9.0, +13.0):
        for ly in (BODY_Y1 - 5.8, BODY_Y1 - 3.2):
            kl.add_box(bmp, (0.28, 0.28, 1.99), (lx, ly, FLOOR_Z + 0.995), mat_index=0)

    bmesh.ops.recalc_face_normals(bmp, faces=bmp.faces)
    mp_mesh = bpy.data.meshes.new("joglo_props"); bmp.to_mesh(mp_mesh); bmp.free()
    props_obj = bpy.data.objects.new("joglo_props", mp_mesh)
    bpy.context.collection.objects.link(props_obj)
    props_obj.data.materials.append(mats_shell[MAT_TEAK])

    # =======================================================================
    # PART 6: joglo_glass — Clear Glass Panes Inside All 8 Cutout Windows
    # =======================================================================
    glass_mat = bpy.data.materials.new("JG_WindowGlass"); glass_mat.use_nodes = True
    gb = glass_mat.node_tree.nodes.get("Principled BSDF")
    gb.inputs["Base Color"].default_value = kl.hex_to_linear("#CFD8D6")
    gb.inputs["Roughness"].default_value = 0.06; gb.inputs["Metallic"].default_value = 0.0; gb.inputs["Alpha"].default_value = 0.09
    if "Transmission Weight" in gb.inputs: gb.inputs["Transmission Weight"].default_value = 0.0
    if hasattr(glass_mat, "surface_render_method"): glass_mat.surface_render_method = "BLENDED"
    glass_mat.use_backface_culling = False

    bmg = bmesh.new()
    gh_cl = (WIN_Z1 - 1.50) - (WIN_Z0 + 0.24)
    gzc_cl = (WIN_Z0 + 0.24 + WIN_Z1 - 1.50) * 0.5
    for bx in (-14.2, +14.2): kl.add_box(bmg, (WIN_W - 0.56, 0.04, gh_cl), (bx, BODY_Y0 + WALL_T * 0.5, gzc_cl), mat_index=0)
    for bx in (-11.0, +11.0): kl.add_box(bmg, (WIN_W - 0.56, 0.04, gh_cl), (bx, BODY_Y1 - WALL_T * 0.5, gzc_cl), mat_index=0)
    for sx in (-BODY_HX + WALL_T * 0.5, +BODY_HX - WALL_T * 0.5):
        for wy in (side_y1, side_y2): kl.add_box(bmg, (0.04, WIN_W - 0.56, gh_cl), (sx, wy, gzc_cl), mat_index=0)
    glass_obj = kl.finalize_mesh("joglo_glass", bmg, [glass_mat], island_margin=0.02)

    # -----------------------------------------------------------------------
    # Validation, ZERO Z-Fighting Audit & R15 Enterability
    # -----------------------------------------------------------------------
    parts_bake = [door_l, door_r, win_obj, props_obj]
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
    _saved = (tuple(door_l.rotation_euler), tuple(door_r.rotation_euler))
    door_l.rotation_euler = (0.0, 0.0, 0.0)
    door_r.rotation_euler = (0.0, 0.0, 0.0)
    run_zfight_audit("CLOSED_DOORS")
    door_l.rotation_euler, door_r.rotation_euler = _saved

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
        f"R15 ENTERABILITY: doubleDoor={DOOR_W-FRM_T*2:.2f}W x {DOOR_H-FRM_T-0.08:.2f}H | verandaDepth={BODY_Y0-PORCH_Y0:.2f} | "
        f"hallFloor={(BODY_HX-WALL_T)*2:.1f}W x {BODY_Y1-BODY_Y0-WALL_T*2:.1f}D studs"
    )

    kl.ensure_dir(TEX_DIR)
    tex_shell = bake_objects_to_pbr([shell_obj], "joglo_shell", tex_size=1024)
    door_l.rotation_euler = (0.0, 0.0, 0.0); door_r.rotation_euler = (0.0, 0.0, 0.0)
    tex_parts = bake_objects_to_pbr(parts_bake, "joglo_parts", tex_size=1024)
    door_l.rotation_euler, door_r.rotation_euler = _saved

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"; sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "rumah_joglo_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs: o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False)

    kl.write_meta(
        {
            "asset": "rumah_joglo",
            "version": 1,
            "reference": "docs/concept/ref_3d_rumah_joglo.jpg",
            "totalTriangles": total_tris,
            "budgetMaxTris": 4500,
            "dimensionsStuds": meta_main["dimensionsStuds"],
            "separateParts": [o.name for o in all_objs],
            "glb": glb_path,
            "shellTextures": tex_shell,
            "partsTextures": tex_parts,
        },
        os.path.join(MESH_DIR, "rumah_joglo_high.meta.json"),
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_rumah_joglo()
