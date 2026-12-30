"""Desa Wening — 15. Jembatan Bambu Sungai (Weathered Rural Bamboo Footbridge).

Reference: docs/concept/ref_3d_gubuk_jembatan.jpg (Bottom Row: Side + 3/4 view)
- Span: 48.0W (along X) x 8.4D (along Y) x 13.0H (Z: -4.0 submerged pilings -> +5.0 deck -> +9.0 rails)
- 4 paired bamboo trestle bents w/ underwater/bank pilings, cross X-braces & dark ijuk rope lashings
- Split-bamboo walkable deck (7.6W clear R15 crossing) + twin-tier bamboo side handrails
- Zero Z-fighting, closed manifold geometry, 1024x1024 Cycles PBR baked

Budget: <= 2,500 tris combined (Hero Bridge / Landmark tier, docs/budgets.md)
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

HALF_L = 24.0              # 48.0 studs span along X
HALF_W = 3.80              # 7.60 studs clear width along Y
BOT_Z = -4.00              # Deep pilings into river bed
DECK_Z = 5.00              # Walkable bamboo bridge deck
RAIL_Z = 8.95              # Top handrail height (~3.95 studs above deck)


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]; cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos); el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.45, ao_strength=0.45):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = ao_dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [(0.0, (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength, 1.0)), (0.85, (1.0, 1.0, 1.0, 1.0))])
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
    nt.links.new(color_socket, mix.inputs[6]); nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    return mix.outputs[2]


def make_bamboo_pole_mat(name: str, hi="#8F8362", mid="#6D6247", lo="#4B4330", is_deck=False):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (14.0, 1.8, 2.0) if is_deck else (3.0, 3.0, 3.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ng = nt.nodes.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 3.2; ng.inputs["Detail"].default_value = 7.0
    nt.links.new(mp.outputs["Vector"], ng.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.22, kl.hex_to_linear(lo)), (0.55, kl.hex_to_linear(mid)), (0.86, kl.hex_to_linear(hi))])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])

    # Damp moss on submerged/lower river pilings (Z < 1.5 studs)
    z_mr = nt.nodes.new("ShaderNodeMapRange"); z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = BOT_Z * STUD; z_mr.inputs["From Max"].default_value = 1.8 * STUD
    z_mr.inputs["To Min"].default_value = 0.78; z_mr.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(z_mr.outputs["Result"], mx.inputs["Factor"]); nt.links.new(rc.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = kl.hex_to_linear("#434F2B")

    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.42; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(ng.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.88
    nt.links.new(_wire_ao_tint(nt, mx.outputs[2], 0.40, 0.42), bsdf.inputs["Base Color"])
    return mat


def make_ijuk_rope_mat(name: str):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); ng = nt.nodes.new("ShaderNodeTexNoise")
    ng.inputs["Scale"].default_value = 9.0; ng.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ng.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [(0.25, kl.hex_to_linear("#1B1814")), (0.60, kl.hex_to_linear("#2E2822")), (0.88, kl.hex_to_linear("#40382F"))])
    nt.links.new(ng.outputs["Fac"], rc.inputs["Fac"])
    bsdf.inputs["Roughness"].default_value = 0.94
    nt.links.new(_wire_ao_tint(nt, rc.outputs["Color"], 0.30, 0.40), bsdf.inputs["Base Color"])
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


def build_jembatan_bambu():
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("JB_") or mat.name.startswith("jembatan"):
            bpy.data.materials.remove(mat)

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    MAT_POLE, MAT_DECK, MAT_ROPE = 0, 1, 2
    mats = [
        make_bamboo_pole_mat("JB_BambooPole", "#8F8362", "#6C6146", "#4B4330", is_deck=False),
        make_bamboo_pole_mat("JB_BambooDeck", "#988B68", "#74684B", "#524934", is_deck=True),
        make_ijuk_rope_mat("JB_IjukRope"),
    ]

    # =======================================================================
    # PART 1: jembatan_bambu_high — Pilings, X-Braces, Bearers, Deck & Lashings
    # =======================================================================
    bm = bmesh.new()

    # 1a. 4 Paired Bamboo Trestle Bents along span (X = -22, -7.5, +7.5, +22)
    bent_xs = (-22.0, -7.5, +7.5, +22.0)
    post_h = RAIL_Z - BOT_Z
    for bx in bent_xs:
        for sy in (-1.0, 1.0):
            py = sy * HALF_W
            kl.add_cyl(bm, 0.34, post_h, (bx, py, (BOT_Z + RAIL_Z) * 0.5), segs=7, mat_index=MAT_POLE)
            # Dark ijuk rope lashing collars (0.36 tall > 0.30 rail height -> 0 coplanar Z-fight!)
            for rz in (1.20, DECK_Z - 0.36, DECK_Z + 1.85, RAIL_Z - 0.55):
                kl.add_cyl(bm, 0.42, 0.36, (bx, py, rz), segs=7, mat_index=MAT_ROPE)
        # Cross-transverse bamboo bearer beam under deck + overlapped diagonal X-brace (real lashed offset!)
        kl.add_box(bm, (0.48, HALF_W * 2.0 + 0.80, 0.44), (bx, 0.0, DECK_Z - 0.48), mat_index=MAT_POLE)
        kl.add_beam(bm, (bx - 0.15, -HALF_W + 0.15, -1.80), (bx - 0.15, +HALF_W - 0.15, DECK_Z - 0.85), 0.24, 0.24, mat_index=MAT_POLE)
        kl.add_beam(bm, (bx + 0.15, +HALF_W - 0.15, -1.80), (bx + 0.15, -HALF_W + 0.15, DECK_Z - 0.85), 0.24, 0.24, mat_index=MAT_POLE)
        kl.add_cyl(bm, 0.40, 0.56, (bx, 0.0, (DECK_Z - 0.85 - 1.80) * 0.5), segs=6, mat_index=MAT_ROPE)

    # Side longitudinal X-braces inside end bays (-22..-7.5 and +7.5..+22), offset slightly like real lashed bamboo!
    for xa, xb in ((-22.0, -7.5), (+7.5, +22.0)):
        for sy in (-1.0, 1.0):
            py = sy * (HALF_W - 0.05)
            kl.add_beam(bm, (xa + 0.35, py - 0.13, -1.60), (xb - 0.35, py - 0.13, DECK_Z - 0.85), 0.22, 0.22, mat_index=MAT_POLE)
            kl.add_beam(bm, (xb - 0.35, py + 0.13, -1.60), (xa + 0.35, py + 0.13, DECK_Z - 0.85), 0.22, 0.22, mat_index=MAT_POLE)

    # 1b. 4 Longitudinal Bamboo Stringers + Continuous Split-Bamboo Walkable Deck
    for sy_off in (-3.20, -1.10, +1.10, +3.20):
        kl.add_box(bm, (HALF_L * 2.0 - 0.16, 0.38, 0.38), (0.0, sy_off, DECK_Z - 0.19 - 0.24), mat_index=MAT_POLE)
    # Solid walkable split-bamboo slat deck (Z: DECK_Z - 0.22 .. DECK_Z)
    kl.add_box(bm, (HALF_L * 2.0, HALF_W * 2.0 - 0.56, 0.22), (0.0, 0.0, DECK_Z - 0.11), mat_index=MAT_DECK)
    # Edge curb poles along deck sides (protrude +0.10 beyond deck end -> natural bamboo ends & 0 Z-fight!)
    for sy in (-1.0, 1.0):
        kl.add_box(bm, (HALF_L * 2.0 + 0.20, 0.34, 0.34), (0.0, sy * (HALF_W - 0.42), DECK_Z + 0.06), mat_index=MAT_POLE)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_shell = bpy.data.meshes.new("jembatan_bambu_high"); bm.to_mesh(m_shell); bm.free()
    shell_obj = bpy.data.objects.new("jembatan_bambu_high", m_shell); bpy.context.collection.objects.link(shell_obj)
    for mt in mats: shell_obj.data.materials.append(mt)

    # =======================================================================
    # PART 2: jembatan_bambu_rails — Twin-Tier Bamboo Handrails (Left/Right)
    # =======================================================================
    bmr = bmesh.new()
    for sy in (-1.0, 1.0):
        py = sy * (HALF_W + 0.18)
        for rz in (DECK_Z + 1.85, RAIL_Z - 0.55):
            for xa, xb in ((-23.4, -7.85), (-7.15, +7.15), (+7.85, +23.4)):
                kl.add_box(bmr, (xb - xa, 0.30, 0.30), ((xa + xb) * 0.5, py, rz), mat_index=MAT_POLE)
    bmesh.ops.recalc_face_normals(bmr, faces=bmr.faces)
    m_rails = bpy.data.meshes.new("jembatan_bambu_rails"); bmr.to_mesh(m_rails); bmr.free()
    rails_obj = bpy.data.objects.new("jembatan_bambu_rails", m_rails); bpy.context.collection.objects.link(rails_obj)
    for mt in mats: rails_obj.data.materials.append(mt)

    all_objs = [shell_obj, rails_obj]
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
    print(f"Z-FIGHT AUDIT [JEMBATAN_BAMBU]: real_same_facing_polygon_overlaps = {same_hits}")
    assert same_hits == 0, f"Found {same_hits} coplanar overlaps!"

    total_tris = 0
    for o in all_objs:
        bc = bmesh.new(); bc.from_mesh(o.data)
        t = sum(len(f.verts) - 2 for f in bc.faces)
        nm = len([e for e in bc.edges if not e.is_manifold])
        isl, inv = kl._count_inverted_islands(bc); bc.free()
        assert nm == 0 and inv == 0, f"[{o.name}] nm={nm} inv={inv}"
        total_tris += t
        print(f"VALIDATION PART {o.name:20s}: tris={t:4d}, islands={isl:3d}, inv={inv}, nm={nm}")
    assert total_tris <= 2500, f"Combined tris {total_tris} > 2500!"
    print(f"TOTAL COMBINED TRIS: {total_tris} / 2500 budget ({len(all_objs)} separate parts)")

    kl.ensure_dir(TEX_DIR)
    bake_objects_to_pbr(all_objs, "jembatan_bambu", tex_size=1024)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "MATERIAL"; sp.shading.show_backface_culling = True

    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "jembatan_bambu_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs: o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT")
    print(f"\nDONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_jembatan_bambu()
