import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROPS_DIR = os.path.join(SCRIPT_DIR, "props_interior")
BLENDER_ROOT = os.path.dirname(SCRIPT_DIR)
for p in (BLENDER_ROOT, PROPS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import kit_lib as kl
import prop_warung_makanan_1996 as pwm

STUD = pwm.STUD
MESH_DIR = os.path.abspath(os.path.join(BLENDER_ROOT, "..", "..", "build", "meshes"))
PREV_DIR = os.path.abspath(os.path.join(BLENDER_ROOT, "..", "..", "build", "previews", "act1d_props"))
TEX_DIR = os.path.abspath(os.path.join(BLENDER_ROOT, "..", "..", "build", "textures", "nampan_modular"))
BLEND_OUT = os.path.abspath(os.path.join(BLENDER_ROOT, "..", "..", "build", "nampan_kopi_modular_1996.blend"))


def build_tray_base(mats, mi):
    bm = bmesh.new()
    tw, td = 1.40, 0.90
    pwm.add_box(bm, -tw, tw, -td, td, 0.0, 0.09, mi["wood_tray"])
    pwm.add_box(bm, -tw, tw, -td, -td + 0.09, 0.09, 0.24, mi["wood_tray"])
    pwm.add_box(bm, -tw, tw, td - 0.09, td, 0.09, 0.24, mi["wood_tray"])
    pwm.add_box(bm, -tw, -tw + 0.09, -td + 0.09, td - 0.09, 0.09, 0.26, mi["wood_tray"])
    pwm.add_box(bm, tw - 0.09, tw, -td + 0.09, td - 0.09, 0.09, 0.26, mi["wood_tray"])
    for sx in (-tw + 0.045, tw - 0.045):
        pwm.add_curved_tube(
            bm,
            [(sx, -0.32, 0.25, 0.036), (sx, -0.24, 0.38, 0.038), (sx, 0.24, 0.38, 0.038), (sx, 0.32, 0.25, 0.036)],
            segs=8,
            mat_idx=mi["wood_tray"],
        )

    tc = (-0.62, 0.02, 0.09)
    pwm.add_lathe_solid(
        bm,
        [(0.34, 0.0), (0.48, 0.14), (0.50, 0.42), (0.44, 0.86), (0.36, 1.06), (0.39, 1.12)],
        segs=20,
        center=tc,
        mat_idx=mi["blirik"],
    )
    pwm.add_lathe_solid(bm, [(0.37, 1.12), (0.30, 1.22), (0.12, 1.28)], segs=18, center=tc, mat_idx=mi["blirik"])
    pwm.add_lathe_solid(bm, [(0.05, 1.28), (0.09, 1.34), (0.07, 1.40)], segs=12, center=tc, mat_idx=mi["coffee"])
    pwm.add_curved_tube(
        bm,
        [
            (tc[0] + 0.42, tc[1], tc[2] + 0.30, 0.10),
            (tc[0] + 0.62, tc[1], tc[2] + 0.56, 0.08),
            (tc[0] + 0.72, tc[1], tc[2] + 0.92, 0.062),
            (tc[0] + 0.82, tc[1], tc[2] + 1.08, 0.052),
        ],
        segs=10,
        mat_idx=mi["blirik"],
    )
    pwm.add_curved_tube(
        bm,
        [
            (tc[0] - 0.38, tc[1], tc[2] + 0.92, 0.048),
            (tc[0] - 0.68, tc[1], tc[2] + 0.86, 0.052),
            (tc[0] - 0.72, tc[1], tc[2] + 0.52, 0.052),
            (tc[0] - 0.46, tc[1], tc[2] + 0.30, 0.048),
        ],
        segs=10,
        mat_idx=mi["blirik"],
    )
    return pwm.finalize_prop("nampan_kopi_base", bm, mats, (0.0, 0.0, 0.0))


def build_single_cup(mats, mi, glass_mat, idx, gx, gy):
    bm = bmesh.new()
    bm_g = bmesh.new()
    pwm.add_hollow_lathe(
        bm,
        outer_rz=[(0.26, 0.09), (0.44, 0.14), (0.48, 0.19)],
        inner_rz=[(0.24, 0.13), (0.40, 0.16), (0.46, 0.19)],
        segs=18,
        center=(gx, gy, 0.0),
        mat_idx=mi["ceramic"],
    )
    pwm.add_lathe_solid(bm, [(0.19, 0.24), (0.23, 0.76)], segs=16, center=(gx, gy, 0.0), mat_idx=mi["coffee"])
    pwm.add_curved_tube(
        bm,
        [(gx + 0.26, gy - 0.22, 0.17, 0.022), (gx + 0.38, gy - 0.10, 0.20, 0.016), (gx + 0.48, gy + 0.08, 0.22, 0.014)],
        segs=6,
        mat_idx=mi["chrome"],
    )
    pwm.add_hollow_lathe(
        bm_g,
        outer_rz=[(0.22, 0.14), (0.24, 0.28), (0.28, 0.90), (0.28, 0.94)],
        inner_rz=[(0.19, 0.24), (0.24, 0.90), (0.25, 0.94)],
        segs=16,
        center=(gx, gy, 0.0),
        flute_amp=0.014,
        flute_count=12,
        mat_idx=0,
    )
    o_s = pwm.finalize_prop(f"nampan_kopi_cup{idx}_solid", bm, mats, (0.0, 0.0, 0.0))
    o_g = pwm.finalize_prop(f"nampan_kopi_cup{idx}_glass", bm_g, [glass_mat], (0.0, 0.0, 0.0))
    return o_s, o_g


def main():
    kl.reset_scene()
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(PREV_DIR)
    pwm.TEX_DIR = TEX_DIR

    mats, mi = pwm.make_materials()
    glass_mat = pwm.make_clear_glass_mat()

    o_base = build_tray_base(mats, mi)
    o_c1s, o_c1g = build_single_cup(mats, mi, glass_mat, 1, 0.56, -0.34)
    o_c2s, o_c2g = build_single_cup(mats, mi, glass_mat, 2, 0.64, 0.36)

    solid_objs = [o_base, o_c1s, o_c2s]
    glass_objs = [o_c1g, o_c2g]
    all_objs = solid_objs + glass_objs

    scene = bpy.context.scene
    world = bpy.data.worlds.new("TrayWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = kl.hex_to_linear("#DEDAD2")
        bg.inputs["Strength"].default_value = 1.25
    sun_d = bpy.data.lights.new("Sun", type="SUN")
    sun_d.energy = 2.6
    sun_o = bpy.data.objects.new("Sun", sun_d)
    sun_o.rotation_euler = (math.radians(48), math.radians(20), math.radians(-30))
    bpy.context.collection.objects.link(sun_o)

    for g in glass_objs:
        g.hide_render = True
    for obj in solid_objs:
        res = 1024 if obj == o_base else 512
        # Hide other solid objects during bake so removing a cup leaves ZERO dark shadow scar!
        for other in solid_objs:
            other.hide_render = (other != obj)
        c_p, r_p, n_p = pwm.bake_pbr_maps(obj, obj.name, res=res)
        pwm.apply_baked_pbr(obj, f"{obj.name}_BakedMat", c_p, r_p, n_p)
    for obj in all_objs:
        obj.hide_render = False

    bpy.ops.object.select_all(action="DESELECT")
    for obj in all_objs:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = o_base
    glb_out = os.path.join(MESH_DIR, "nampan_kopi_modular_1996.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_out,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_image_format="JPEG",
        export_jpeg_quality=88,
        export_materials="EXPORT",
    )

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 540
    cam_d = bpy.data.cameras.new("Cam")
    cam_o = bpy.data.objects.new("Cam", cam_d)
    bpy.context.collection.objects.link(cam_o)
    scene.camera = cam_o
    eye = Vector((0.4, -4.2, 2.5)) * STUD
    tgt = Vector((0.0, 0.0, 0.55)) * STUD
    cam_o.location = eye
    cam_o.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(PREV_DIR, "nampan_kopi_modular_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam_o, do_unlink=True)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[DONE] {glb_out} ({os.path.getsize(glb_out) / (1024 * 1024):.2f} MB)")


if __name__ == "__main__":
    main()
