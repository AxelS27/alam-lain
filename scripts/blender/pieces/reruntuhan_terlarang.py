"""Desa Wening — 16. Reruntuhan Terlarang (L08 Forbidden Mossy Stone Candi Ruins).

Reference: docs/concept/ref_3d_reruntuhan.jpg (Orthographic Front + Side)
- Stepped dark volcanic-andesite terrace platform (~36W x 20D x 5.4H studs) w/ Javanese candi cornice
- Walkable front & back stone stairways (7.2W, 4 chunky weathered steps) through tall R15 gate (6.6W x 11.4H)
- Asymmetric crumbling Candi Paduraksa silhouette: intact carved right pier & stepped cornice crown,
  collapsed/shattered left outer corner & diagonal broken upper tier
- Tumbled broken stone blocks & lush olive-moss cushions on terrace corners
- Gnarled strangler-fig roots wrapping down the right pier & terrace

Budget: <= 3,500 tris combined (Hero Landmark tier, docs/budgets.md)
Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)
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

PLAT_HX = 17.50            # 35.0W platform
PLAT_HY = 9.20             # 18.4D platform
DECK_Z = 4.60              # Top of base terrace
DOOR_HW = 3.30             # 6.60W clear R15 gate passage!
DOOR_TOP_Z = 16.20         # 11.60H tall stone portal!


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]; cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos); el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.55, ao_strength=0.48):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = ao_dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [(0.0, (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength, 1.0)), (0.85, (1.0, 1.0, 1.0, 1.0))])
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
    nt.links.new(color_socket, mix.inputs[6]); nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    return mix.outputs[2]


def make_andesite_moss_stone_mat(name: str):
    """Dark weathered Javanese candi volcanic stone w/ creeping olive moss on top faces & lower damp zones."""
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord"); geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep_p.inputs["Vector"])

    # Volcanic rock porosity & block masonry seams
    n_rock = nt.nodes.new("ShaderNodeTexNoise"); n_rock.inputs["Scale"].default_value = 3.2; n_rock.inputs["Detail"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], n_rock.inputs["Vector"])
    r_st = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(r_st.color_ramp, [(0.22, kl.hex_to_linear("#2E302F")), (0.55, kl.hex_to_linear("#484A48")), (0.86, kl.hex_to_linear("#636662"))])
    nt.links.new(n_rock.outputs["Fac"], r_st.inputs["Fac"])

    add_u = nt.nodes.new("ShaderNodeMath"); add_u.operation = "ADD"; nt.links.new(sep_p.outputs["X"], add_u.inputs[0]); nt.links.new(sep_p.outputs["Y"], add_u.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(add_u.outputs["Value"], comb.inputs["X"]); nt.links.new(sep_p.outputs["Z"], comb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.inputs["Scale"].default_value = 1.6; br.inputs["Mortar Size"].default_value = 0.025
    br.inputs["Brick Width"].default_value = 0.68; br.inputs["Row Height"].default_value = 0.34
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (0.88, 0.88, 0.88, 1)
    br.inputs["Mortar"].default_value = (0.45, 0.45, 0.45, 1); nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])
    mx_b = nt.nodes.new("ShaderNodeMix"); mx_b.data_type = "RGBA"; mx_b.blend_type = "MULTIPLY"; mx_b.inputs["Factor"].default_value = 0.72
    nt.links.new(r_st.outputs["Color"], mx_b.inputs[6]); nt.links.new(br.outputs["Color"], mx_b.inputs[7])

    # Creeping olive moss driven by upward face normal + noise
    n_ms = nt.nodes.new("ShaderNodeTexNoise"); n_ms.inputs["Scale"].default_value = 1.8; n_ms.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n_ms.inputs["Vector"])
    mul_m = nt.nodes.new("ShaderNodeMath"); mul_m.operation = "MULTIPLY"
    nt.links.new(sep_n.outputs["Z"], mul_m.inputs[0]); nt.links.new(n_ms.outputs["Fac"], mul_m.inputs[1])
    rm_m = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_m.color_ramp, [(0.24, (0, 0, 0, 1)), (0.48, (0.90, 0.90, 0.90, 1))])
    nt.links.new(mul_m.outputs["Value"], rm_m.inputs["Fac"])

    mx_m = nt.nodes.new("ShaderNodeMix"); mx_m.data_type = "RGBA"
    nt.links.new(rm_m.outputs["Color"], mx_m.inputs["Factor"]); nt.links.new(mx_b.outputs[2], mx_m.inputs[6])
    mx_m.inputs[7].default_value = kl.hex_to_linear("#4B592B")

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.52; bump.inputs["Distance"].default_value = 0.03
    nt.links.new(n_rock.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(_wire_ao_tint(nt, mx_m.outputs[2], 0.55, 0.48), bsdf.inputs["Base Color"])
    return mat


def make_moss_mat(name: str):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 4.5; n.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.22, kl.hex_to_linear("#36421E")), (0.55, kl.hex_to_linear("#4D5B2C")), (0.86, kl.hex_to_linear("#65743B"))])
    nt.links.new(n.outputs["Fac"], rc.inputs["Fac"])
    bsdf.inputs["Roughness"].default_value = 0.95
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.40, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_gnarled_root_mat(name: str):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.5, 1.5, 10.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.2; n.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.20, kl.hex_to_linear("#29221A")), (0.55, kl.hex_to_linear("#41352A")), (0.86, kl.hex_to_linear("#58493A"))])
    nt.links.new(n.outputs["Fac"], rc.inputs["Fac"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.48; bump.inputs["Distance"].default_value = 0.025
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.91
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.35, 0.45), bsdf.inputs["Base Color"])
    return mat


def add_root_chain(bm, pts, radii, segs=6, mat_index=1):
    """Build one closed contiguous multi-segment twisted banyan root tube (no duplicate end caps!)."""
    rings = []
    for idx, (pt, rad) in enumerate(zip(pts, radii)):
        p = Vector(pt) * STUD
        if idx == 0:
            t = (Vector(pts[1]) - Vector(pts[0])).normalized()
        elif idx == len(pts) - 1:
            t = (Vector(pts[-1]) - Vector(pts[-2])).normalized()
        else:
            t = (Vector(pts[idx + 1]) - Vector(pts[idx - 1])).normalized()
        ref = Vector((0, 1, 0)) if abs(t.y) < 0.85 else Vector((1, 0, 0))
        u = t.cross(ref).normalized()
        v = t.cross(u).normalized()
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm.verts.new(p + (u * math.cos(a) + v * math.sin(a)) * (rad * STUD)))
        rings.append(ring)
    faces = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            faces.append(bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]]))
    faces.append(bm.faces.new(list(reversed(rings[0]))))
    faces.append(bm.faces.new(rings[-1]))
    for f in faces:
        f.material_index = mat_index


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


def build_reruntuhan_terlarang():
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("RT_") or mat.name.startswith("reruntuhan"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    MAT_STONE, MAT_MOSS, MAT_ROOT = 0, 1, 2
    mats = [
        make_andesite_moss_stone_mat("RT_AndesiteStone"),
        make_moss_mat("RT_ThickMoss"),
        make_gnarled_root_mat("RT_GnarledRoots"),
    ]

    # =======================================================================
    # PART 1: reruntuhan_terlarang_high — Stepped Terrace, Piers, Broken Crown & Rubble
    # =======================================================================
    bm = bmesh.new()

    # 1a. Stepped Javanese Candi Base Terrace Platform (non-overlapping vertical bands -> 0 Z-fight!)
    plat_bands = [
        (0.00, 1.35, PLAT_HX, PLAT_HY),
        (1.35, 3.30, PLAT_HX - 1.30, PLAT_HY - 1.30),
        (3.30, DECK_Z, PLAT_HX - 0.50, PLAT_HY - 0.50),
    ]
    for za, zb, hx, hy in plat_bands:
        kl.add_box(bm, (hx * 2.0, hy * 2.0, zb - za), (0.0, 0.0, (za + zb) * 0.5), mat_index=MAT_STONE)

    # Front (-Y) and Back (+Y) Stone Stairways (outside PLAT_HY = 9.20 so 0 Z=0 platform overlap!)
    n_st = 5
    st_w = DOOR_HW * 2.0 + 0.80   # 7.40W
    for sy_dir in (-1.0, 1.0):
        y_edge = sy_dir * PLAT_HY
        y_out = sy_dir * (PLAT_HY + 3.60)
        # Side stair cheek walls (outside tread domain!)
        for sx in (-st_w * 0.5 - 0.55, +st_w * 0.5 + 0.55):
            kl.add_box(bm, (1.10, 3.60, DECK_Z * 0.75), (sx, sy_dir * (PLAT_HY + 1.80), DECK_Z * 0.375), mat_index=MAT_STONE)
        for k in range(n_st):
            top_z = (k + 1) * (DECK_Z / n_st)
            dy_s = abs(y_out - y_edge) / n_st
            yc = y_out - sy_dir * ((k + 0.5) * dy_s)
            kl.add_box(bm, (st_w, dy_s, top_z), (0.0, yc, top_z * 0.5), mat_index=MAT_STONE)

    # Raised stone threshold slab cleanly centered inside gate piers (0.04 buried inside deck!)
    kl.add_box(bm, (DOOR_HW * 2.0, 6.20, 0.76), (0.0, 0.0, DECK_Z + 0.34), mat_index=MAT_STONE)

    # 1b. Twin Gate Piers + Asymmetric Crumbled Wing Ruins! (Bases tuck -0.04 inside deck!)
    pz0 = DECK_Z - 0.04
    # Right Gate Pier (Intact stepped candi molding!)
    kl.add_box(bm, (4.40, 6.60, 1.64), (+5.50, 0.0, (pz0 + DECK_Z + 1.60) * 0.5), mat_index=MAT_STONE)
    kl.add_box(bm, (3.40, 5.40, 6.20), (+5.50, 0.0, DECK_Z + 1.60 + 3.10), mat_index=MAT_STONE)
    # Right outer wing buttress/niche pier (butt-joined outside +7.70!)
    kl.add_box(bm, (2.20, 4.40, 5.66), (+8.85, 0.0, (pz0 - 0.02 + DECK_Z + 5.60) * 0.5), mat_index=MAT_STONE)
    kl.add_box(bm, (2.80, 5.00, 0.85), (+8.85, 0.0, DECK_Z + 6.025), mat_index=MAT_STONE)
    # Right pier stepped upper capital & cornice (up to DOOR_TOP_Z = 16.20)
    kl.add_box(bm, (4.80, 6.80, 1.15), (+5.50, 0.0, DECK_Z + 7.80 + 0.575), mat_index=MAT_STONE)
    kl.add_box(bm, (4.20, 6.00, DOOR_TOP_Z - (DECK_Z + 8.95)), (+5.50, 0.0, (DECK_Z + 8.95 + DOOR_TOP_Z) * 0.5), mat_index=MAT_STONE)

    # Left Gate Pier (Intact inner jamb column to support remaining lintel, crumbled outer wing!)
    kl.add_box(bm, (4.20, 6.60, 1.64), (-5.40, 0.0, (pz0 + DECK_Z + 1.60) * 0.5), mat_index=MAT_STONE)
    kl.add_box(bm, (3.30, 5.40, 6.20), (-5.40, 0.0, DECK_Z + 1.60 + 3.10), mat_index=MAT_STONE)
    kl.add_box(bm, (4.40, 6.50, 1.15), (-5.40, 0.0, DECK_Z + 7.80 + 0.575), mat_index=MAT_STONE)
    kl.add_box(bm, (3.90, 5.90, DOOR_TOP_Z - (DECK_Z + 8.95)), (-5.40, 0.0, (DECK_Z + 8.95 + DOOR_TOP_Z) * 0.5), mat_index=MAT_STONE)
    # Broken jagged left outer ruin stubs & leaning block matching ref! (cleanly outside -7.50)
    kl.add_box(bm, (2.40, 4.00, 3.86), (-8.80, 0.0, (pz0 - 0.02 + DECK_Z + 3.80) * 0.5), mat_index=MAT_STONE)
    kl.add_box(bm, (1.80, 3.20, 3.10), (-8.10, +0.20, DECK_Z + 5.35), rot_euler=(0.06, -0.14, 0.10), mat_index=MAT_STONE)
    kl.add_box(bm, (2.20, 3.00, 3.20), (-7.90, -0.30, DECK_Z + 10.10), rot_euler=(0.08, 0.22, -0.12), mat_index=MAT_STONE)

    # 1c. Massive Stepped Lintel Beam & Asymmetric Crumbled Paduraksa Roof Crown!
    # Main stone lintel spanning over the portal (X: -8.1 .. +9.0, Z: 16.20 .. 19.60)
    kl.add_box(bm, (16.20, 6.80, 1.40), (+0.60, 0.0, DOOR_TOP_Z + 0.70), mat_index=MAT_STONE)
    kl.add_box(bm, (17.20, 7.60, 1.10), (+0.80, 0.0, DOOR_TOP_Z + 1.40 + 0.55), mat_index=MAT_STONE)
    # Carved Paduraksa antefix diamond center motif on front & back lintel lip!
    for sy in (-1.0, 1.0):
        kl.add_box(bm, (1.40, 0.45, 1.35), (0.0, sy * 3.92, DOOR_TOP_Z + 2.20), rot_euler=(0, math.radians(45), 0), mat_index=MAT_STONE)

    # Stepped Paduraksa tiers above lintel — alternating Javanese candi cornice/neck moldings!
    crown_tiers = [
        # (z_bot, height, x0, x1, y_half)
        (DOOR_TOP_Z + 2.50, 1.15, -4.00, +7.50, 3.00),
        (DOOR_TOP_Z + 3.65, 0.70, -2.80, +7.90, 3.35),   # cornice lip
        (DOOR_TOP_Z + 4.35, 1.10, -2.00, +6.40, 2.55),
        (DOOR_TOP_Z + 5.45, 0.70, -1.00, +6.80, 2.85),   # cornice lip
        (DOOR_TOP_Z + 6.15, 1.15, +0.20, +5.20, 2.00),
        (DOOR_TOP_Z + 7.30, 0.65, +0.70, +5.55, 2.25),   # cornice lip
        (DOOR_TOP_Z + 7.95, 1.30, +1.30, +4.40, 1.50),
        (DOOR_TOP_Z + 9.25, 1.25, +1.80, +3.85, 1.15),
    ]
    for zb, ch, xa, xb, yh in crown_tiers:
        kl.add_box(bm, (xb - xa, yh * 2.0, ch), ((xa + xb) * 0.5, 0.0, zb + ch * 0.5), mat_index=MAT_STONE)
    # Small corner antefix pinnacles along intact right tier shoulders
    for px in (+4.60, +6.20):
        for py in (-2.55, +2.55):
            kl.add_box(bm, (0.78, 0.78, 1.15), (px, py, DOOR_TOP_Z + 3.85 + 0.55), mat_index=MAT_STONE)

    # 1d. Fallen Rubble Blocks on Base Terrace & Ground Flanking the Steps
    rubble_blocks = [
        ((-12.2, -3.5, DECK_Z + 0.85), (2.4, 2.0, 1.7), (0.12, 0.42, 0.35)),
        ((-14.0, +2.0, DECK_Z + 0.65), (2.0, 1.8, 1.3), (-0.18, -0.25, 0.80)),
        ((-10.8, +4.2, DECK_Z + 0.90), (2.2, 1.9, 1.8), (0.20, -0.55, 0.15)),
        ((-11.5, -10.8, 0.70), (2.8, 1.7, 1.4), (0.15, -0.35, -0.45)),
        ((+11.2, -2.5, DECK_Z + 0.85), (2.5, 2.0, 1.7), (-0.14, 0.30, -0.60)),
        ((+13.4, +3.2, DECK_Z + 0.65), (1.9, 1.8, 1.3), (0.16, -0.20, 0.40)),
    ]
    for loc, sz, rot in rubble_blocks:
        kl.add_box(bm, sz, loc, rot_euler=rot, mat_index=MAT_STONE)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_shell = bpy.data.meshes.new("reruntuhan_terlarang_high"); bm.to_mesh(m_shell); bm.free()
    shell_obj = bpy.data.objects.new("reruntuhan_terlarang_high", m_shell); bpy.context.collection.objects.link(shell_obj)
    for mt in mats: shell_obj.data.materials.append(mt)

    # =======================================================================
    # PART 2: reruntuhan_roots — Gnarled Strangler Roots & Olive Moss Mounds
    # =======================================================================
    bmr = bmesh.new()

    # Twisted banyan/strangler roots hugging the intact right pier & climbing up crown!
    root_chains = [
        ([(4.5, -2.9, 21.0), (6.5, -3.2, 18.2), (7.6, -2.8, 14.5), (8.2, -2.4, 10.0), (9.4, -2.9, 6.2), (10.5, -3.8, DECK_Z + 0.3)],
         [0.24, 0.32, 0.38, 0.34, 0.28, 0.18]),
        ([(5.8, +2.6, 20.5), (7.2, +3.0, 17.5), (8.5, +2.4, 13.0), (9.0, +2.0, 8.5), (10.2, +3.1, DECK_Z + 0.4)],
         [0.22, 0.30, 0.34, 0.28, 0.16]),
        ([(8.0, -0.4, 17.0), (9.5, +0.6, 13.5), (10.1, +0.2, 9.2), (9.8, -1.2, 6.0), (8.8, -2.2, DECK_Z + 0.25)],
         [0.24, 0.32, 0.30, 0.24, 0.15]),
        ([(9.2, -1.6, 12.2), (10.4, -2.2, 9.0), (11.6, -1.0, 6.2), (13.0, -0.4, DECK_Z + 0.35)],
         [0.20, 0.24, 0.22, 0.14]),
        ([(5.5, -3.2, 19.6), (6.1, -3.4, 15.2), (5.0, -3.4, 11.2), (6.4, -3.5, 6.8), (7.5, -4.4, DECK_Z + 0.2)],
         [0.18, 0.22, 0.24, 0.20, 0.12]),
        ([(6.6, +3.1, 18.8), (7.5, +3.4, 14.2), (6.4, +3.2, 9.6), (8.2, +3.4, 5.8)],
         [0.18, 0.24, 0.20, 0.14]),
        ([(-5.2, -2.9, 17.2), (-6.4, -2.6, 14.0), (-6.8, -2.0, 10.2), (-7.2, -2.8, 6.5)],
         [0.18, 0.22, 0.18, 0.12]),
    ]
    for pts, rads in root_chains:
        add_root_chain(bmr, pts, rads, segs=6, mat_index=MAT_ROOT)

    # Irregular low-slung creeping olive-moss cushions draping terrace ledges (never round spheres!)
    moss_blobs = [
        ((-12.2, +1.0, DECK_Z + 0.35), (4.2, 3.4, 1.35)),
        ((-10.4, -2.4, DECK_Z + 0.25), (2.8, 2.2, 1.05)),
        ((-6.8, -8.8, 0.55), (3.2, 2.2, 1.25)),
        ((+6.6, -9.0, 0.50), (3.0, 2.1, 1.15)),
        ((+13.5, -1.6, DECK_Z + 0.45), (4.5, 3.6, 1.55)),
        ((+11.2, +2.6, DECK_Z + 0.30), (3.2, 2.8, 1.20)),
        ((+13.2, +3.8, DECK_Z + 0.30), (3.4, 2.9, 1.15)),
        ((+6.0, -2.2, 19.3), (2.3, 1.7, 0.55)),
    ]
    for idx_m, (loc, scale_v) in enumerate(moss_blobs):
        res = bmesh.ops.create_icosphere(bmr, subdivisions=2, radius=STUD)
        z_floor = (DECK_Z - 0.15 if loc[2] > 2.5 and loc[2] < 10.0 else (0.0 if loc[2] < 2.5 else 18.7)) * STUD
        for v in res["verts"]:
            # Organic asymmetrical distortion instead of clean sphere
            wob = 1.0 + 0.32 * math.sin(v.co.x * 9.0 + idx_m) * math.cos(v.co.y * 8.0 - idx_m)
            vx = v.co.x * scale_v[0] * wob + loc[0] * STUD
            vy = v.co.y * scale_v[1] * wob + loc[1] * STUD
            vz = max(z_floor, v.co.z * scale_v[2] * (1.15 if v.co.z > 0 else 0.35) + loc[2] * STUD)
            v.co = Vector((vx, vy, vz))
        for f in set(f for v in res["verts"] for f in v.link_faces):
            f.material_index = MAT_MOSS

    bmesh.ops.recalc_face_normals(bmr, faces=bmr.faces)
    m_roots = bpy.data.meshes.new("reruntuhan_roots"); bmr.to_mesh(m_roots); bmr.free()
    roots_obj = bpy.data.objects.new("reruntuhan_roots", m_roots); bpy.context.collection.objects.link(roots_obj)
    for mt in mats: roots_obj.data.materials.append(mt)

    all_objs = [shell_obj, roots_obj]
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs: o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(42.0), island_margin=0.008); bpy.ops.object.mode_set(mode="OBJECT")

    # ZERO Z-Fighting Audit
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
            faces.append((o.name, pts, n, c,
                          Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
                          Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))))
        bc_z.free()
    same_hits = 0
    for i in range(len(faces)):
        o1, pts1, n1, c1, bmin1, bmax1 = faces[i]
        ref = Vector((1, 0, 0)) if abs(n1.x) < 0.8 else Vector((0, 1, 0))
        u = n1.cross(ref).normalized(); v = n1.cross(u).normalized()
        p2_1 = [((p - c1).dot(u), (p - c1).dot(v)) for p in pts1]
        if sum(p2_1[k][0] * p2_1[(k + 1) % len(p2_1)][1] - p2_1[(k + 1) % len(p2_1)][0] * p2_1[k][1] for k in range(len(p2_1))) < 0:
            p2_1 = list(reversed(p2_1))
        for j in range(i + 1, len(faces)):
            o2, pts2, n2, c2, bmin2, bmax2 = faces[j]
            if n1.dot(n2) < 0.995 or abs((c2 - c1).dot(n1)) > 0.005 or abs((c1 - c2).dot(n2)) > 0.005: continue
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
                print(f"Z-FIGHT: {o1} vs {o2} c1={tuple(round(x/STUD,2) for x in c1)} c2={tuple(round(x/STUD,2) for x in c2)}")
    print(f"Z-FIGHT AUDIT [RERUNTUHAN]: real_same_facing_polygon_overlaps = {same_hits}")
    assert same_hits == 0, f"Found {same_hits} coplanar overlaps!"

    total_tris = 0
    for o in all_objs:
        bc = bmesh.new(); bc.from_mesh(o.data)
        t = sum(len(f.verts) - 2 for f in bc.faces)
        nm = len([e for e in bc.edges if not e.is_manifold])
        isl, inv = kl._count_inverted_islands(bc); bc.free()
        assert nm == 0 and inv == 0, f"[{o.name}] nm={nm} inv={inv}"
        total_tris += t
        print(f"VALIDATION PART {o.name:28s}: tris={t:4d}, islands={isl:3d}, inv={inv}, nm={nm}")
    assert total_tris <= 3500, f"Combined tris {total_tris} > 3500!"
    print(f"TOTAL COMBINED TRIS: {total_tris} / 3500 budget ({len(all_objs)} separate parts)")

    kl.ensure_dir(TEX_DIR)
    bake_objects_to_pbr(all_objs, "reruntuhan", tex_size=1024)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"; sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "reruntuhan_terlarang_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs: o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")
    print(f"\nDONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_reruntuhan_terlarang()
