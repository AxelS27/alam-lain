r"""Desa Jagad Liya (1996) — Act 1E Surgical Building Patches (B16 & B15).

Reuses exact make_materials(), bake_pbr_maps(), apply_baked_pbr_material(), and finalize_mesh()
from b16_balai_desa.py and b15_sd_desa.py so baked PBR & world-pivot coordinates match Studio 1:1.
NEVER rebuilds full buildings and NEVER overwrites original b16/b15 texture backups!

Outputs:
  1. build/meshes/b16_arsip_window_patch.glb
     - b16_windows (all 8 outer frames; inner mullions/transom removed ONLY on Ruang Arsip east stealth window)
     - b16_glass (7 windows only; Ruang Arsip stealth window glass removed)
     - b16_arsip_win_sash (hinge-origin casement wood frame+mullions+transom+louvers at X=24.26, Y=10.54, Z=7.20 studs)
     - b16_arsip_win_sash_glass (child of b16_arsip_win_sash sharing exact hinge pivot)
  2. build/meshes/b15_act1e_walls_patch.glb
     - b15_walls_back (+ rear vent cutout at Y=+28.0, X=+15.5, W=4.40, sill=2.15, top=5.25)
     - b15_int_partitions (+ 2 single doorways 5.10x8.25 with wood kusen at X=-21.0 on Y=-2.0 & Y=+10.0)

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/act1e_building_patches.py
"""

from __future__ import annotations

import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
for p in (BLENDER_DIR, SCRIPT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import kit_lib as kl
import b16_balai_desa as b16
import b15_sd_desa as b15

STUD = kl.STUD
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "act1e")
TEX_B16_PATCH = os.path.join(ROOT_DIR, "build", "textures", "act1e_b16_patch")
TEX_B15_PATCH = os.path.join(ROOT_DIR, "build", "textures", "act1e_b15_patch")


def _setup_preview_lighting(scene):
    world = bpy.data.worlds.new("PatchWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs["Strength"].default_value = 1.25
    sun_d = bpy.data.lights.new("Sun", type="SUN")
    sun_d.energy = 2.6
    sun_o = bpy.data.objects.new("Sun", sun_d)
    sun_o.rotation_euler = (math.radians(52), math.radians(16), math.radians(-125))
    bpy.context.collection.objects.link(sun_o)
    sun_d2 = bpy.data.lights.new("SunFill", type="SUN")
    sun_d2.energy = 1.4
    sun_o2 = bpy.data.objects.new("SunFill", sun_d2)
    sun_o2.rotation_euler = (math.radians(58), math.radians(-12), math.radians(55))
    bpy.context.collection.objects.link(sun_o2)


def _snap_eevee(fname, eye_s, tgt_s, lens=30.0, res=(960, 640)):
    kl.ensure_dir(PREV_DIR)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    cd = bpy.data.cameras.new("QACam")
    cd.lens = lens
    co = bpy.data.objects.new("QACam", cd)
    bpy.context.collection.objects.link(co)
    sc.camera = co
    eye = Vector(eye_s) * STUD
    tgt = Vector(tgt_s) * STUD
    co.location = eye
    co.rotation_mode = "QUATERNION"
    co.rotation_quaternion = (tgt - eye).to_track_quat("-Z", "Y")
    sc.render.filepath = os.path.join(PREV_DIR, fname)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.cameras.remove(cd)


def build_b16_arsip_window_patch():
    kl.reset_scene()
    b16.TEX_DIR = TEX_B16_PATCH
    kl.ensure_dir(TEX_B16_PATCH)
    mats, mi = b16.make_materials()
    glass_mat = b16.make_glass_material()

    bm_w = bmesh.new()
    bm_g = bmesh.new()
    bm_sash = bmesh.new()
    bm_sash_g = bmesh.new()

    ft = 0.24
    ht = b16.EXT_T * 0.5 + 0.12
    target_win = ("X", b16.X_MAX, 13.0, b16.WIN_W, b16.WIN_H, b16.STEALTH_WIN_SILL)
    found_target = False
    hinge_s = None

    for win in b16.WINDOWS:
        axis, coord, c, w, h, z0 = win
        z1 = z0 + h
        a0, a1 = c - w * 0.5, c + w * 0.5

        def _wbox(bm_t, s0, s1, d0, d1, bz0, bz1):
            if axis == "Y":
                b16.add_box(bm_t, s0, s1, coord + d0, coord + d1, bz0, bz1, mi["wood"])
            else:
                b16.add_box(bm_t, coord + d0, coord + d1, s0, s1, bz0, bz1, mi["wood"])

        def _gbox(bm_t, s0, s1, bz0, bz1):
            if axis == "Y":
                b16.add_box(bm_t, s0, s1, coord - 0.05, coord + 0.05, bz0, bz1, 0)
            else:
                b16.add_box(bm_t, coord - 0.05, coord + 0.05, s0, s1, bz0, bz1, 0)

        # Outer frame ALWAYS stays inside b16_windows for all 8 windows
        _wbox(bm_w, a0, a0 + ft, -ht, ht, z0, z1)
        _wbox(bm_w, a1 - ft, a1, -ht, ht, z0, z1)
        _wbox(bm_w, a0 - 0.16, a1 + 0.16, -ht - 0.06, ht + 0.06, z0 - 0.08, z0 + ft)
        _wbox(bm_w, a0 - 0.16, a1 + 0.16, -ht - 0.06, ht + 0.06, z1 - ft, z1 + 0.10)

        z_tr = z1 - h * 0.24
        m1, m2 = a0 + w / 3.0, a0 + 2.0 * w / 3.0

        if win == target_win:
            found_target = True
            # Hinge edge along outer face (+X) on south jamb (a0 + ft = 10.54) so outward -Z rotation swings clear!
            hinge_s = (coord + 0.26, a0 + ft, (z0 + z1) * 0.5)
            # Outer sash rim fitting cleanly inside [a0+ft .. a1-ft, z0+ft .. z1-ft]
            st = 0.18
            s_a0, s_a1 = a0 + ft + 0.02, a1 - ft - 0.02
            s_z0, s_z1 = z0 + ft + 0.02, z1 - ft - 0.02
            _wbox(bm_sash, s_a0, s_a0 + st, -0.26, 0.26, s_z0, s_z1)
            _wbox(bm_sash, s_a1 - st, s_a1, -0.26, 0.26, s_z0, s_z1)
            _wbox(bm_sash, s_a0 + st, s_a1 - st, -0.26, 0.26, s_z0, s_z0 + st)
            _wbox(bm_sash, s_a0 + st, s_a1 - st, -0.26, 0.26, s_z1 - st, s_z1)
            # Transom horizontal bar + 2 mullions + 2 louver slats inside sash
            _wbox(bm_sash, s_a0 + st, s_a1 - st, -0.24, 0.24, z_tr - 0.09, z_tr + 0.09)
            _wbox(bm_sash, m1 - 0.09, m1 + 0.09, -0.20, 0.20, s_z0 + st, s_z1 - st)
            _wbox(bm_sash, m2 - 0.09, m2 + 0.09, -0.20, 0.20, s_z0 + st, s_z1 - st)
            for k in (1, 2):
                vz = z_tr + (s_z1 - st - z_tr) * (k / 3.0)
                _wbox(bm_sash, s_a0 + st, s_a1 - st, -0.17, 0.17, vz - 0.05, vz + 0.05)
            # Matching glass pane inside sash
            _gbox(bm_sash_g, s_a0 + st, s_a1 - st, s_z0 + st, s_z1 - st)
        else:
            _wbox(bm_w, a0 + ft, a1 - ft, -0.26, 0.26, z_tr - 0.09, z_tr + 0.09)
            _wbox(bm_w, m1 - 0.09, m1 + 0.09, -0.22, 0.22, z0 + ft, z1 - ft)
            _wbox(bm_w, m2 - 0.09, m2 + 0.09, -0.22, 0.22, z0 + ft, z1 - ft)
            for k in (1, 2):
                vz = z_tr + (z1 - ft - z_tr) * (k / 3.0)
                _wbox(bm_w, a0 + ft, a1 - ft, -0.18, 0.18, vz - 0.05, vz + 0.05)
            _gbox(bm_g, a0 + ft, a1 - ft, z0 + ft, z1 - ft)

    assert found_target and hinge_s is not None, "Target Ruang Arsip stealth window not found in b16.WINDOWS!"

    # Shift sash & sash_glass vertices so object origin sits DIRECTLY on hinge edge!
    hinge_m = Vector(hinge_s) * STUD
    for bm_tmp in (bm_sash, bm_sash_g):
        for v in bm_tmp.verts:
            v.co -= hinge_m

    obj_win = b16.finalize_mesh("b16_windows", bm_w, mats)
    obj_glass = b16.finalize_mesh("b16_glass", bm_g, [glass_mat])
    obj_sash = b16.finalize_mesh("b16_arsip_win_sash", bm_sash, mats)
    obj_sash_g = b16.finalize_mesh("b16_arsip_win_sash_glass", bm_sash_g, [glass_mat])

    obj_sash.location = hinge_m
    obj_sash_g.parent = obj_sash
    obj_sash_g.location = Vector((0.0, 0.0, 0.0))

    # Validate every piece closed-solid outward-normal
    reps = {}
    for o in (obj_win, obj_glass, obj_sash, obj_sash_g):
        reps[o.name] = kl.validate_piece(o, max_tris=20000, require_closed=True)
        print(f"[B16 PATCH VALID] {o.name}: tris={reps[o.name]['triangles']}, nm={reps[o.name]['nonManifoldEdges']}, inv={reps[o.name]['invertedIslands']}, dims={reps[o.name]['dimensionsStuds']}")

    # Bake PBR maps with EXACT b16_balai_desa pipeline!
    c_w, r_w, n_w = b16.bake_pbr_maps(obj_win, "b16_windows", res=1024)
    b16.apply_baked_pbr_material(obj_win, "b16_windows_BakedMat", c_w, r_w, n_w)

    c_s, r_s, n_s = b16.bake_pbr_maps(obj_sash, "b16_arsip_win_sash", res=512)
    b16.apply_baked_pbr_material(obj_sash, "b16_arsip_win_sash_BakedMat", c_s, r_s, n_s)

    # Export GLB with export_apply=False so hinge pivot of b16_arsip_win_sash is preserved!
    kl.ensure_dir(MESH_DIR)
    bpy.ops.object.select_all(action="DESELECT")
    for o in (obj_win, obj_glass, obj_sash, obj_sash_g):
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj_win
    glb_out = os.path.join(MESH_DIR, "b16_arsip_window_patch.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_out,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_image_format="JPEG",
        export_jpeg_quality=85,
        export_materials="EXPORT",
    )

    # QA renders: add temporary b16 right wall ghost so we verify exact alignment & 32-deg ajar clearance!
    tmp_walls = b16.build_exterior_walls(mats, mi)
    _setup_preview_lighting(bpy.context.scene)
    _snap_eevee("b16_arsip_win_closed.png", (38.0, 6.0, 8.2), (24.0, 13.0, 7.2), lens=32.0)
    obj_sash.rotation_euler.z = math.radians(-32.0)
    _snap_eevee("b16_arsip_win_ajar32.png", (38.0, 6.0, 8.2), (24.0, 13.0, 7.2), lens=32.0)
    obj_sash.rotation_euler.z = 0.0
    for tw in tmp_walls:
        bpy.data.objects.remove(tw, do_unlink=True)

    return {
        "glb": glb_out,
        "hingePivotStuds": [round(v, 3) for v in hinge_s],
        "parts": reps,
        "totalTriangles": sum(r["triangles"] for r in reps.values()),
    }


def build_b15_act1e_walls_patch():
    kl.reset_scene()
    b15.TEX_DIR = TEX_B15_PATCH
    kl.ensure_dir(TEX_B15_PATCH)
    mats, mi = b15.make_materials()

    # 1. b15_walls_back — add ONLY 1 low rear vent cutout at Y=+28.0: X=+15.5, W=4.4, sill=2.15, top=5.25
    bm_b = bmesh.new()
    b_in_ops = [
        (-11.5, b15.DOOR_W, b15.DECK_Z, b15.DECK_Z + b15.DOOR_H),
        ( -4.5, b15.WIN_W,  b15.WIN_SILL, b15.WIN_SILL + b15.WIN_H),
        (  4.5, b15.WIN_W,  b15.WIN_SILL, b15.WIN_SILL + b15.WIN_H),
        ( 11.5, b15.DOOR_W, b15.DECK_Z, b15.DECK_Z + b15.DOOR_H),
    ]
    b15.add_wall_openings(bm_b, "Y", b15.Y_BACK_IN, b15.EXT_T, b15.X_IN_L - 0.5, b15.X_IN_R + 0.5, b_in_ops, mi["plaster"])
    b15.add_kusen_frame(bm_b, "Y", b15.Y_BACK_IN, b15.EXT_T, -11.5, b15.DOOR_W, b15.DECK_Z, b15.DECK_Z + b15.DOOR_H, mi["wood"])
    b15.add_kusen_frame(bm_b, "Y", b15.Y_BACK_IN, b15.EXT_T,  11.5, b15.DOOR_W, b15.DECK_Z, b15.DECK_Z + b15.DOOR_H, mi["wood"])

    b_out_ops = [
        (-22.0, b15.WIN_W, b15.WIN_SILL, b15.WIN_SILL + b15.WIN_H),
        ( -9.0, b15.WIN_W, b15.WIN_SILL, b15.WIN_SILL + b15.WIN_H),
        (  9.0, b15.WIN_W, b15.WIN_SILL, b15.WIN_SILL + b15.WIN_H),
        ( 15.5, 4.40,      2.15,         5.25),   # NEW Act 1E rear ventilation opening!
        ( 22.0, b15.WIN_W, b15.WIN_SILL, b15.WIN_SILL + b15.WIN_H),
    ]
    b15.add_wall_openings(bm_b, "Y", b15.Y_BACK_OUT, b15.EXT_T, b15.X_OUT_L + 0.5, b15.X_OUT_R - 0.5, b_out_ops, mi["plaster"])
    obj_b = b15.finalize_mesh("b15_walls_back", bm_b, mats)

    # 2. b15_int_partitions — add 2 single doorways (5.10x8.25 + kusen) at X=-21.0 on Y=-2.0 and Y=+10.0
    bm_i = bmesh.new()
    # Ruang Guru <-> Toilet (Y = -2.0)
    b15.add_wall_openings(bm_i, "Y", b15.Y_GURU_WC, b15.INT_T, b15.X_OUT_L + 0.4, b15.X_IN_L - 0.4, [(-21.0, b15.DOOR_W, b15.DECK_Z, b15.DECK_Z + b15.DOOR_H)], mi["plaster"])
    b15.add_kusen_frame(bm_i, "Y", b15.Y_GURU_WC, b15.INT_T, -21.0, b15.DOOR_W, b15.DECK_Z, b15.DECK_Z + b15.DOOR_H, mi["wood"])
    # Toilet <-> Kelas 1 (Y = +10.0)
    b15.add_wall_openings(bm_i, "Y", b15.Y_BACK_IN, b15.INT_T, b15.X_OUT_L + 0.4, b15.X_IN_L - 0.4, [(-21.0, b15.DOOR_W, b15.DECK_Z, b15.DECK_Z + b15.DOOR_H)], mi["plaster"])
    b15.add_kusen_frame(bm_i, "Y", b15.Y_BACK_IN, b15.INT_T, -21.0, b15.DOOR_W, b15.DECK_Z, b15.DECK_Z + b15.DOOR_H, mi["wood"])
    # Kelas 1 <-> Kelas 2 (unchanged)
    b15.add_wall_openings(bm_i, "X", b15.X_K1_K2, b15.INT_T, b15.Y_BACK_IN + 0.4, b15.Y_BACK_OUT - 0.4, [(14.5, b15.DOOR_W, b15.DECK_Z, b15.DECK_Z + b15.DOOR_H)], mi["plaster"])
    b15.add_kusen_frame(bm_i, "X", b15.X_K1_K2, b15.INT_T, 14.5, b15.DOOR_W, b15.DECK_Z, b15.DECK_Z + b15.DOOR_H, mi["wood"])
    # Kelas 2 <-> Kelas 3 (unchanged)
    b15.add_wall_openings(bm_i, "Y", b15.Y_BACK_IN, b15.INT_T, b15.X_IN_R + 0.4, b15.X_OUT_R - 0.4, [(26.0, b15.DOOR_W, b15.DECK_Z, b15.DECK_Z + b15.DOOR_H)], mi["plaster"])
    b15.add_kusen_frame(bm_i, "Y", b15.Y_BACK_IN, b15.INT_T, 26.0, b15.DOOR_W, b15.DECK_Z, b15.DECK_Z + b15.DOOR_H, mi["wood"])
    obj_i = b15.finalize_mesh("b15_int_partitions", bm_i, mats)

    reps = {}
    for o in (obj_b, obj_i):
        reps[o.name] = kl.validate_piece(o, max_tris=20000, require_closed=True)
        print(f"[B15 PATCH VALID] {o.name}: tris={reps[o.name]['triangles']}, nm={reps[o.name]['nonManifoldEdges']}, inv={reps[o.name]['invertedIslands']}, dims={reps[o.name]['dimensionsStuds']}")

    # Bake PBR maps with EXACT b15_sd_desa pipeline & resolutions!
    c_b, r_b, n_b = b15.bake_pbr_maps(obj_b, "b15_walls_back", res=2048)
    b15.apply_baked_pbr_material(obj_b, "b15_walls_back_BakedMat", c_b, r_b, n_b)

    c_i, r_i, n_i = b15.bake_pbr_maps(obj_i, "b15_int_partitions", res=1024)
    b15.apply_baked_pbr_material(obj_i, "b15_int_partitions_BakedMat", c_i, r_i, n_i)

    kl.ensure_dir(MESH_DIR)
    bpy.ops.object.select_all(action="DESELECT")
    obj_b.select_set(True)
    obj_i.select_set(True)
    bpy.context.view_layer.objects.active = obj_b
    glb_out = os.path.join(MESH_DIR, "b15_act1e_walls_patch.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_out,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_image_format="JPEG",
        export_jpeg_quality=85,
        export_materials="EXPORT",
    )

    # QA renders: add temporary b15 fixtures (showing FuseBox & WC divider check!) and test-fit ventilasi_kisi_b15_1996_high.glb
    tmp_fix = b15.build_school_fixtures(mats, mi)
    tmp_plinth = b15.build_plinth_and_courtyard(mats, mi)
    before = set(bpy.data.objects)
    vent_glb = os.path.join(MESH_DIR, "ventilasi_kisi_b15_1996_high.glb")
    if os.path.exists(vent_glb):
        bpy.ops.import_scene.gltf(filepath=vent_glb)
        for o in set(bpy.data.objects) - before:
            if o.parent is None:
                # Orient -Y exterior of vent facing +Y rear wall of B15 -> rot Z = 180 deg!
                o.rotation_euler.z = math.radians(180.0)
                o.location = Vector((15.5, b15.Y_BACK_OUT, 1.95)) * STUD
    _setup_preview_lighting(bpy.context.scene)
    _snap_eevee("b15_vent_rear.png", (21.0, 44.0, 6.2), (15.5, 28.0, 5.2), lens=30.0)
    _snap_eevee("b15_int_doors.png", (-22.0, -14.0, 7.6), (-22.5, 8.0, 5.6), lens=24.0)
    _snap_eevee("b15_wc_divider_check.png", (-26.5, 19.0, 7.6), (-23.0, 2.0, 5.5), lens=24.0)
    for o in (tmp_fix, tmp_plinth):
        bpy.data.objects.remove(o, do_unlink=True)

    return {
        "glb": glb_out,
        "parts": reps,
        "totalTriangles": sum(r["triangles"] for r in reps.values()),
    }


def build_b15_school_fixtures_patch():
    kl.reset_scene()
    b15.TEX_DIR = TEX_B15_PATCH
    kl.ensure_dir(TEX_B15_PATCH)
    mats, mi = b15.make_materials()

    # Exact copy of b15.build_school_fixtures() with ONLY the Ruang Guru Wall Fuse Box
    # shifted west by 5.0 studs (X: -24.6..-22.4 -> -29.6..-27.4), completely clear of X=-21.0 doorway!
    bm = bmesh.new()
    # 1. KELAS 1 Wall Blackboard
    b15.add_box(bm, -0.75, -0.45, 18.4, 26.4, b15.DECK_Z + 3.4, b15.DECK_Z + 8.0, mi["board"])
    b15.add_box(bm, -0.92, -0.45, 18.2, 26.6, b15.DECK_Z + 3.2, b15.DECK_Z + 3.5, mi["wood"])
    # 2. KELAS 2 Wall Blackboard
    b15.add_box(bm, 0.45, 0.75, 18.4, 26.4, b15.DECK_Z + 3.4, b15.DECK_Z + 8.0, mi["board"])
    b15.add_box(bm, 0.45, 0.92, 18.2, 26.6, b15.DECK_Z + 3.2, b15.DECK_Z + 3.5, mi["wood"])
    # 3. KELAS 3 Wall Blackboard
    b15.add_box(bm, 21.5, 30.5, -21.35, -21.05, b15.DECK_Z + 3.4, b15.DECK_Z + 8.0, mi["board"])
    b15.add_box(bm, 21.3, 30.7, -21.35, -20.90, b15.DECK_Z + 3.2, b15.DECK_Z + 3.5, mi["wood"])
    # 4. RUANG GURU Wall Fuse Box — shifted -5.0 studs west onto solid plaster wall (X: -29.6..-27.4)
    b15.add_box(bm, -29.6, -27.4, -2.95, -2.45, b15.DECK_Z + 4.4, b15.DECK_Z + 6.6, mi["metal"])
    b15.add_box(bm, -29.3, -27.7, -3.05, -2.92, b15.DECK_Z + 4.7, b15.DECK_Z + 6.3, mi["concrete"])
    b15.add_box(bm, -28.7, -28.3, -3.14, -3.02, b15.DECK_Z + 5.2, b15.DECK_Z + 5.7, mi["red"])
    # 5. TOILET / WC SEKOLAH floor & center stall divider (unchanged)
    b15.add_box(bm, -34.4, -17.6, -1.5, 9.5, b15.DECK_Z, b15.DECK_Z + 0.08, mi["wctile"])
    b15.add_box(bm, -34.4, -25.5, 3.7, 4.3, b15.DECK_Z, b15.DECK_Z + 7.2, mi["wctile"])

    obj_fix = b15.finalize_mesh("b15_school_fixtures", bm, mats)
    rep = kl.validate_piece(obj_fix, max_tris=20000, require_closed=True)
    print(f"[B15 FIXTURES PATCH VALID] {obj_fix.name}: tris={rep['triangles']}, nm={rep['nonManifoldEdges']}, inv={rep['invertedIslands']}, dims={rep['dimensionsStuds']}")

    # Bake PBR maps at 2048px matching original b15_sd_desa.py
    c_f, r_f, n_f = b15.bake_pbr_maps(obj_fix, "b15_school_fixtures_patch", res=2048)
    b15.apply_baked_pbr_material(obj_fix, "b15_school_fixtures_BakedMat", c_f, r_f, n_f)

    kl.ensure_dir(MESH_DIR)
    kl.select_only(obj_fix)
    glb_out = os.path.join(MESH_DIR, "b15_school_fixtures_patch.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_out,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_image_format="JPEG",
        export_jpeg_quality=85,
        export_materials="EXPORT",
    )

    # Verification render matching b15_int_doors.png (+ temporary plinth & patched int_partitions imported!)
    tmp_plinth = b15.build_plinth_and_courtyard(mats, mi)
    walls_glb = os.path.join(MESH_DIR, "b15_act1e_walls_patch.glb")
    if os.path.exists(walls_glb):
        bpy.ops.import_scene.gltf(filepath=walls_glb)
    _setup_preview_lighting(bpy.context.scene)
    _snap_eevee("b15_int_doors_fixed.png", (-24.5, -15.5, 7.6), (-24.0, 6.0, 5.6), lens=22.0)
    bpy.data.objects.remove(tmp_plinth, do_unlink=True)

    return {
        "glb": glb_out,
        "fuseBoxXStuds": [-29.6, -27.4],
        "parts": {"b15_school_fixtures": rep},
        "totalTriangles": rep["triangles"],
    }


def build_b15_int_partitions_solid():
    """Rebuild ONLY b15_int_partitions with ALL 4 interior pass-through doorways sealed solid.
    Every room (Ruang Guru, WC, Kelas 1, Kelas 2 [Laras], Kelas 3) becomes 100% independent —
    accessible ONLY via its own courtyard/selasar door (or Kelas 2's rear louver vent!).
    """
    kl.reset_scene()
    solid_tex_dir = os.path.join(ROOT_DIR, "build", "textures", "act1e_b15_solid_partitions")
    b15.TEX_DIR = solid_tex_dir
    kl.ensure_dir(solid_tex_dir)
    mats, mi = b15.make_materials()

    bm_i = bmesh.new()
    # 1. Ruang Guru <-> Toilet/WC solid wall (Y = -2.0, X: -35..-17)
    b15.add_box(bm_i, b15.X_OUT_L + 0.4, b15.X_IN_L - 0.4, b15.Y_GURU_WC - b15.INT_T * 0.5, b15.Y_GURU_WC + b15.INT_T * 0.5, b15.DECK_Z, b15.WALL_TOP, mi["plaster"])
    # 2. Toilet/WC <-> Kelas 1 solid wall (Y = +10.0, X: -35..-17)
    b15.add_box(bm_i, b15.X_OUT_L + 0.4, b15.X_IN_L - 0.4, b15.Y_BACK_IN - b15.INT_T * 0.5, b15.Y_BACK_IN + b15.INT_T * 0.5, b15.DECK_Z, b15.WALL_TOP, mi["plaster"])
    # 3. Kelas 1 <-> Kelas 2 solid wall (X = 0.0, Y: +10..+28)
    b15.add_box(bm_i, b15.X_K1_K2 - b15.INT_T * 0.5, b15.X_K1_K2 + b15.INT_T * 0.5, b15.Y_BACK_IN + 0.4, b15.Y_BACK_OUT - 0.4, b15.DECK_Z, b15.WALL_TOP, mi["plaster"])
    # 4. Kelas 2 <-> Kelas 3 solid wall (Y = +10.0, X: +17..+35)
    b15.add_box(bm_i, b15.X_IN_R + 0.4, b15.X_OUT_R - 0.4, b15.Y_BACK_IN - b15.INT_T * 0.5, b15.Y_BACK_IN + b15.INT_T * 0.5, b15.DECK_Z, b15.WALL_TOP, mi["plaster"])

    obj_i = b15.finalize_mesh("b15_int_partitions", bm_i, mats)
    rep = kl.validate_piece(obj_i, max_tris=20000, require_closed=True)
    print(f"[B15 SOLID PARTITIONS VALID] {obj_i.name}: tris={rep['triangles']}, nm={rep['nonManifoldEdges']}, inv={rep['invertedIslands']}, dims={rep['dimensionsStuds']}")

    c_i, r_i, n_i = b15.bake_pbr_maps(obj_i, "b15_int_partitions", res=1024)
    b15.apply_baked_pbr_material(obj_i, "b15_int_partitions_BakedMat", c_i, r_i, n_i)

    kl.ensure_dir(MESH_DIR)
    bpy.ops.object.select_all(action="DESELECT")
    obj_i.select_set(True)
    bpy.context.view_layer.objects.active = obj_i
    glb_out = os.path.join(MESH_DIR, "b15_int_partitions_solid.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_out,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_image_format="JPEG",
        export_jpeg_quality=85,
        export_materials="EXPORT",
    )

    # Top-down QA render proving all 4 interior walls are solid with zero doorway cutouts
    _setup_preview_lighting(bpy.context.scene)
    _snap_eevee("b15_solid_partitions_top.png", (0.0, -4.0, 68.0), (0.0, 8.0, 5.0), lens=26.0)
    return {
        "glb": glb_out,
        "parts": {"b15_int_partitions": rep},
        "totalTriangles": rep["triangles"],
    }


def main():
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(PREV_DIR)
    if "--fixtures-only" in sys.argv:
        report = {"b15_school_fixtures_patch": build_b15_school_fixtures_patch()}
        out_json = os.path.join(PREV_DIR, "fixtures_patch_manifest.json")
    elif "--solid-partitions-only" in sys.argv:
        report = {"b15_int_partitions_solid": build_b15_int_partitions_solid()}
        out_json = os.path.join(PREV_DIR, "solid_partitions_manifest.json")
    else:
        report = {
            "b16_arsip_window_patch": build_b16_arsip_window_patch(),
            "b15_act1e_walls_patch": build_b15_act1e_walls_patch(),
            "b15_school_fixtures_patch": build_b15_school_fixtures_patch(),
        }
        out_json = os.path.join(PREV_DIR, "patches_manifest.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"[ACT1E PATCHES DONE] -> {out_json}")


if __name__ == "__main__":
    main()
