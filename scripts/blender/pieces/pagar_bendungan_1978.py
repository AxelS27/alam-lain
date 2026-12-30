"""Desa Jagad Liya (1996) — Pagar Pengaman Bendungan 1978 (RiverDam_3D Anti-Climb Security Kit).

Matches pintu_air_tua.py rusted industrial steel palette (#353230 / #433C38 / #6E4027 / #8C4826).
4 Separate Closed-Solid Watertight MeshParts (combined <= 4,500 tris):
1. dam_west_gate_frame  — Heavy steel portal frame across WestAbutment_Ramp (14.2W x 10.8H)
                          with outward-flared spiked wings & 45° double-sided overhang barbs
2. dam_west_gate_leaf   — Hinged heavy iron gate leaf (origin on hinge axis for Act 2B unlock!)
                          with dense spear-topped bars, diagonal brace, lockbox & 3D padlock/chain
3. dam_crest_divider    — Permanent tall anti-climb partition fence (17.0W x 10.5H) with
                          45° double-sided spear overhangs blocking dam crest crossing
4. dam_step_barrier     — Modular heavy spiked anti-climb barrier (16.5W x 6.8H) for
                          blocking both West & East 3-step South concrete spillway wings

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/pagar_bendungan_1978.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews")


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def _wire_ao_tint(nt, color_socket, ao_dist_m=0.30, ao_strength=0.42):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
    ao.only_local = True
    ao.inputs["Distance"].default_value = ao_dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [
        (0.0, (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength, 1.0)),
        (0.84, (1.0, 1.0, 1.0, 1.0)),
    ])
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(color_socket, mix.inputs[6])
    nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    return mix.outputs[2]


def make_dam_iron_mat(name: str, heavy_rust: bool = False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n_rust = nt.nodes.new("ShaderNodeTexNoise")
    n_rust.inputs["Scale"].default_value = 3.4
    n_rust.inputs["Detail"].default_value = 8.0
    n_rust.inputs["Roughness"].default_value = 0.78
    n_rust.inputs["Distortion"].default_value = 0.35
    nt.links.new(tc.outputs["Object"], n_rust.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    if heavy_rust:
        set_ramp_stops(ramp.color_ramp, [
            (0.20, kl.hex_to_linear("#63311A")),
            (0.36, kl.hex_to_linear("#8C4826")),
            (0.54, kl.hex_to_linear("#55443A")),
            (0.76, kl.hex_to_linear("#3A3532")),
        ])
    else:
        set_ramp_stops(ramp.color_ramp, [
            (0.26, kl.hex_to_linear("#6E4027")),
            (0.42, kl.hex_to_linear("#55443A")),
            (0.58, kl.hex_to_linear("#433C38")),
            (0.78, kl.hex_to_linear("#353230")),
        ])
    nt.links.new(n_rust.outputs["Fac"], ramp.inputs["Fac"])

    n_pit = nt.nodes.new("ShaderNodeTexNoise")
    n_pit.inputs["Scale"].default_value = 24.0
    n_pit.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_pit.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.42
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(n_pit.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.80
    mr.inputs["To Max"].default_value = 0.94
    nt.links.new(n_rust.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    nt.links.new(_wire_ao_tint(nt, ramp.outputs["Color"], 0.25, 0.42), bsdf.inputs["Base Color"])
    return mat


def add_spear(bm, base_pt, w_studs=0.26, h_studs=0.72, mat_index=0):
    cx, cy, cz = (v * STUD for v in base_pt)
    r = w_studs * 0.5 * STUD
    h = h_studs * STUD
    pts = [
        Vector((cx, cy, cz)),
        Vector((cx + r, cy, cz + h * 0.30)),
        Vector((cx, cy + r, cz + h * 0.30)),
        Vector((cx - r, cy, cz + h * 0.30)),
        Vector((cx, cy - r, cz + h * 0.30)),
        Vector((cx, cy, cz + h)),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for t in [
        (vs[0], vs[2], vs[1]), (vs[0], vs[3], vs[2]), (vs[0], vs[4], vs[3]), (vs[0], vs[1], vs[4]),
        (vs[5], vs[1], vs[2]), (vs[5], vs[2], vs[3]), (vs[5], vs[3], vs[4]), (vs[5], vs[4], vs[1]),
    ]:
        f = bm.faces.new(t)
        f.material_index = mat_index


def bake_objects_to_pbr(objs, tex_prefix, tex_size=1024):
    col_path = os.path.join(TEX_DIR, f"{tex_prefix}_color.png")
    rgh_path = os.path.join(TEX_DIR, f"{tex_prefix}_roughness.png")
    nrm_path = os.path.join(TEX_DIR, f"{tex_prefix}_normal.png")

    def new_img(nm, cs):
        im = bpy.data.images.new(nm, width=tex_size, height=tex_size, alpha=False)
        im.colorspace_settings.name = cs
        return im

    img_col, img_rgh, img_nrm = new_img(f"{tex_prefix}_C", "sRGB"), new_img(f"{tex_prefix}_R", "Non-Color"), new_img(f"{tex_prefix}_N", "Non-Color")
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 4
    scene.render.bake.use_clear = True

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

    def attach(img):
        created, seen = [], set()
        for o in objs:
            for mat in o.data.materials:
                if mat in seen: continue
                seen.add(mat); nt = mat.node_tree
                tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img
                for n in nt.nodes: n.select = False
                tn.select = True; nt.nodes.active = tn; created.append((nt, tn))
        return created

    def remove(lst):
        for nt, tn in lst: nt.nodes.remove(tn)

    ns = attach(img_col)
    scene.render.bake.use_pass_direct = False; scene.render.bake.use_pass_indirect = False; scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE"); img_col.filepath_raw = col_path; img_col.file_format = "PNG"; img_col.save(); remove(ns)

    ns = attach(img_rgh)
    bpy.ops.object.bake(type="ROUGHNESS"); img_rgh.filepath_raw = rgh_path; img_rgh.file_format = "PNG"; img_rgh.save(); remove(ns)

    ns = attach(img_nrm)
    scene.render.bake.normal_space = "TANGENT"
    bpy.ops.object.bake(type="NORMAL"); img_nrm.filepath_raw = nrm_path; img_nrm.file_format = "PNG"; img_nrm.save(); remove(ns)

    bmat = bpy.data.materials.new(f"{tex_prefix}_BakedPBR")
    bmat.use_nodes = True; nt = bmat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0; nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def tx(path, cs):
        im = bpy.data.images.load(path, check_existing=False); im.colorspace_settings.name = cs
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; return n

    tc, tr, tn = tx(col_path, "sRGB"), tx(rgh_path, "Non-Color"), tx(nrm_path, "Non-Color")
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.90
    nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    for o in objs:
        o.data.materials.clear(); o.data.materials.append(bmat)


def render_preview(views):
    kl.ensure_dir(PREV_DIR)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 640
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.get("PrevWorld") or bpy.data.worlds.new("PrevWorld")
    scene.world = world; world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#4D5254")
        bg.inputs["Strength"].default_value = 1.30

    sun_d = bpy.data.lights.new("SunKey", type="SUN")
    sun_d.energy = 2.6
    sun = bpy.data.objects.new("SunKey", sun_d)
    sun.rotation_euler = (math.radians(52), math.radians(15), math.radians(-42))
    bpy.context.collection.objects.link(sun)

    cam_d = bpy.data.cameras.new("PrevCam")
    cam = bpy.data.objects.new("PrevCam", cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    for out_name, pos_s, tgt_s, lens in views:
        cam_d.lens = lens
        pos = Vector(pos_s) * STUD
        tgt = Vector(tgt_s) * STUD
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREV_DIR, out_name)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED PREVIEW: {scene.render.filepath}")

    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(sun, do_unlink=True)


def build_pagar_bendungan_1978():
    kl.reset_scene()
    mat_frame = make_dam_iron_mat("PB_DamIronFrame", heavy_rust=False)
    mat_rust = make_dam_iron_mat("PB_DamIronRust", heavy_rust=True)

    # =======================================================================
    # 1. dam_west_gate_frame — Heavy Portal + Flanking Spiked Wings + 45° Overhang
    # =======================================================================
    bm_f = bmesh.new()
    # Main H-beam uprights framing the 9.6-stud gate opening (Y = ±5.0)
    for sy in (-1.0, 1.0):
        py = sy * 5.15
        kl.add_box(bm_f, (0.72, 0.72, 12.6), (0.0, py, 4.30), mat_index=0)
        kl.add_box(bm_f, (1.15, 1.15, 0.45), (0.0, py, -1.80), mat_index=0)
        # Flanking outward spiked anti-climb wing extension (3.2 studs each side)
        wy_mid = sy * 7.20
        kl.add_box(bm_f, (0.58, 0.58, 11.4), (0.0, sy * 8.65, 3.70), mat_index=0)
        kl.add_box(bm_f, (0.28, 3.10, 0.28), (0.0, wy_mid, 1.20), mat_index=0)
        kl.add_box(bm_f, (0.28, 3.10, 0.28), (0.0, wy_mid, 5.10), mat_index=0)
        kl.add_box(bm_f, (0.28, 3.10, 0.28), (0.0, wy_mid, 8.95), mat_index=0)
        for fy in (sy * 6.20, sy * 7.15, sy * 8.10):
            kl.add_box(bm_f, (0.18, 0.18, 8.50), (0.0, fy, 5.05), mat_index=0)
            add_spear(bm_f, (0.0, fy, 9.25), 0.28, 0.72, mat_index=0)

    # Top heavy steel crossbeam header
    kl.add_box(bm_f, (0.76, 17.90, 0.72), (0.0, 0.0, 10.25), mat_index=0)
    # Double-sided 45° angled anti-climb overhang arms + spear spikes along entire 17.9W crown!
    ky = -8.2
    while ky <= 8.21:
        kl.add_beam(bm_f, (0.0, ky, 10.45), (-1.45, ky, 11.95), 0.14, 0.14, mat_index=0)
        kl.add_beam(bm_f, (0.0, ky, 10.45), (1.45, ky, 11.95), 0.14, 0.14, mat_index=0)
        ky += 1.64
    kl.add_box(bm_f, (0.22, 16.80, 0.22), (-1.38, 0.0, 11.88), mat_index=0)
    kl.add_box(bm_f, (0.22, 16.80, 0.22), (1.38, 0.0, 11.88), mat_index=0)

    bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
    m_f = bpy.data.meshes.new("dam_west_gate_frame"); bm_f.to_mesh(m_f); bm_f.free()
    frame_obj = bpy.data.objects.new("dam_west_gate_frame", m_f)
    bpy.context.collection.objects.link(frame_obj)
    frame_obj.data.materials.append(mat_frame)

    # =======================================================================
    # 2. dam_west_gate_leaf — Hinged Heavy Gate Leaf + Lockbox & 3D Padlock
    #    Origin placed on hinge axis (0, +4.72, 0) for smooth Act 2B unlock!
    # =======================================================================
    bm_g = bmesh.new()
    gw = 9.44  # +4.72 -> -4.72
    mid_y = -gw * 0.5
    kl.add_box(bm_g, (0.38, 0.38, 9.40), (0.0, -0.19, 4.95), mat_index=1)
    kl.add_box(bm_g, (0.38, 0.38, 9.40), (0.0, -gw + 0.19, 4.95), mat_index=1)
    for rz in (0.55, 4.65, 9.25):
        kl.add_box(bm_g, (0.32, gw - 0.72, 0.36), (0.0, mid_y, rz), mat_index=1)
    kl.add_beam(bm_g, (0.14, -0.45, 0.75), (0.14, -gw + 0.45, 4.50), 0.16, 0.16, mat_index=1)
    kl.add_beam(bm_g, (-0.14, -0.45, 9.05), (-0.14, -gw + 0.45, 4.80), 0.16, 0.16, mat_index=1)
    for i in range(1, 9):
        by = -0.40 - (gw - 0.80) * (i / 9.0)
        kl.add_box(bm_g, (0.18, 0.18, 9.35), (0.0, by, 5.05), mat_index=1)
        add_spear(bm_g, (0.0, by, 9.65), 0.28, 0.68, mat_index=1)
    # Lockbox + heavy padlock on meeting stile
    kl.add_box(bm_g, (0.48, 0.85, 1.05), (-0.18, -gw + 0.55, 4.65), mat_index=1)
    kl.add_box(bm_g, (0.30, 0.56, 0.66), (-0.48, -gw + 0.55, 4.05), bevel_studs=0.04, mat_index=1)

    bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
    m_g = bpy.data.meshes.new("dam_west_gate_leaf"); bm_g.to_mesh(m_g); bm_g.free()
    leaf_obj = bpy.data.objects.new("dam_west_gate_leaf", m_g)
    bpy.context.collection.objects.link(leaf_obj)
    leaf_obj.data.materials.append(mat_frame)
    leaf_obj.data.materials.append(mat_rust)
    leaf_obj.location = (0.0, 4.72 * STUD, 0.0)

    # =======================================================================
    # 3. dam_crest_divider — Permanent 17.0W x 10.5H Anti-Climb Catwalk Partition
    # =======================================================================
    bm_c = bmesh.new()
    for py in (-8.3, -4.15, 0.0, 4.15, 8.3):
        kl.add_box(bm_c, (0.48, 0.48, 10.5), (0.0, py, 5.25), mat_index=0)
        kl.add_box(bm_c, (1.05, 1.05, 0.34), (0.0, py, 0.17), mat_index=0)
    for rz in (0.75, 4.80, 9.85):
        kl.add_box(bm_c, (0.28, 16.5, 0.28), (0.0, 0.0, rz), mat_index=0)
    y_b = -7.6
    while y_b <= 7.61:
        kl.add_box(bm_c, (0.16, 0.16, 9.80), (0.0, y_b, 5.30), mat_index=1)
        kl.add_beam(bm_c, (0.0, y_b, 9.85), (-1.50, y_b, 11.40), 0.13, 0.13, mat_index=1)
        kl.add_beam(bm_c, (0.0, y_b, 9.85), (1.50, y_b, 11.40), 0.13, 0.13, mat_index=1)
        y_b += 1.38
    kl.add_box(bm_c, (0.20, 16.2, 0.20), (-1.45, 0.0, 11.35), mat_index=0)
    kl.add_box(bm_c, (0.20, 16.2, 0.20), (1.45, 0.0, 11.35), mat_index=0)

    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    m_c = bpy.data.meshes.new("dam_crest_divider"); bm_c.to_mesh(m_c); bm_c.free()
    crest_obj = bpy.data.objects.new("dam_crest_divider", m_c)
    bpy.context.collection.objects.link(crest_obj)
    crest_obj.data.materials.append(mat_frame)
    crest_obj.data.materials.append(mat_rust)
    crest_obj.location = (18.0 * STUD, 0.0, 0.0)

    # =======================================================================
    # 4. dam_step_barrier — Modular 16.5W x 6.8H Spiked Spillway Step Barrier
    # =======================================================================
    bm_s = bmesh.new()
    for py in (-8.0, -2.67, 2.67, 8.0):
        kl.add_box(bm_s, (0.44, 0.44, 6.80), (0.0, py, 3.40), mat_index=0)
        kl.add_box(bm_s, (0.98, 0.98, 0.30), (0.0, py, 0.15), mat_index=0)
    for rz in (0.65, 3.55, 6.15):
        kl.add_box(bm_s, (0.26, 16.0, 0.26), (0.0, 0.0, rz), mat_index=0)
    y_s = -7.3
    while y_s <= 7.31:
        kl.add_box(bm_s, (0.16, 0.16, 6.20), (0.0, y_s, 3.45), mat_index=1)
        add_spear(bm_s, (0.0, y_s, 6.48), 0.26, 0.72, mat_index=1)
        kl.add_beam(bm_s, (0.0, y_s, 6.15), (-1.15, y_s, 7.25), 0.12, 0.12, mat_index=1)
        y_s += 1.46

    bmesh.ops.recalc_face_normals(bm_s, faces=bm_s.faces)
    m_s = bpy.data.meshes.new("dam_step_barrier"); bm_s.to_mesh(m_s); bm_s.free()
    step_obj = bpy.data.objects.new("dam_step_barrier", m_s)
    bpy.context.collection.objects.link(step_obj)
    step_obj.data.materials.append(mat_frame)
    step_obj.data.materials.append(mat_rust)
    step_obj.location = (34.0 * STUD, 0.0, 0.0)

    all_objs = [frame_obj, leaf_obj, crest_obj, step_obj]
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = frame_obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(48.0), island_margin=0.008)
    bpy.ops.object.mode_set(mode="OBJECT")

    total_tris = 0
    for o in all_objs:
        bc = bmesh.new(); bc.from_mesh(o.data)
        t = sum(len(f.verts) - 2 for f in bc.faces)
        nm = len([e for e in bc.edges if not e.is_manifold])
        isl, inv = kl._count_inverted_islands(bc); bc.free()
        assert nm == 0 and inv == 0, f"[{o.name}] nm={nm} inv={inv}"
        total_tris += t
        print(f"VALIDATION [{o.name:22s}]: tris={t:5d}, islands={isl:3d}, inv={inv}, nm={nm}")
    assert total_tris <= 4500, f"Combined tris {total_tris} > 4500!"
    print(f"TOTAL COMBINED TRIS: {total_tris} / 4500 budget")

    kl.ensure_dir(TEX_DIR)
    bake_objects_to_pbr(all_objs, "pagar_bendungan_1978", tex_size=1024)

    render_preview([
        ("pagar_bendungan_1978_overview.png", (-24.0, -34.0, 14.0), (16.0, 0.0, 5.0), 30.0),
        ("pagar_bendungan_1978_gate_close.png", (-18.0, -10.0, 7.2), (0.0, 0.0, 5.2), 34.0),
    ])

    # Reset object locations to (0,0,0) ONLY on crest & step before export? No, keeping them spaced in GLB
    # is fine, we reposition each MeshPart cleanly in Roblox Studio!
    kl.ensure_dir(MESH_DIR)
    glb_path = os.path.join(MESH_DIR, "pagar_bendungan_1978_high.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in all_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = frame_obj
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_materials="EXPORT",
    )
    print(f"DONE! Exported {glb_path} ({os.path.getsize(glb_path) // 1024} KB)")


if __name__ == "__main__":
    build_pagar_bendungan_1978()
