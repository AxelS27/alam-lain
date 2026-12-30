"""
Phase 2: Blockout for PR_Camera1996 (1996 35mm Journalist SLR Film Camera).
Primary masses and accurate silhouette matching ref/front.png and ref/side.png.
Coordinate convention: metres, Z up, subject faces -Y, origin at ground center (0, 0, 0).
"""
import bpy, bmesh, sys, os, math, argparse
from mathutils import Vector, Matrix

PHASE = "02_blockout"
OWNER_TAG = "phase:" + PHASE

# MEASURED CONSTANTS (metres, from ref/front.png & ref/side.png at 0.0003455 m/px)
BODY_W = 0.1420           # front.png: 411 px
BODY_D = 0.0356           # side.png: 103 px (Y in [-0.0178, +0.0178])
BODY_H = 0.0722           # front.png: z=0.0000..0.0722
LENS_X = 0.0074           # front.png: +21.5 px right of body center
LENS_Z = 0.0337           # side.png: midpoint of lens [0.0038..0.0636]
LENS_R = 0.0299           # side.png: outer barrel radius
LENS_FRONT_Y = -0.0755    # side.png: lens front edge
BODY_FRONT_Y = -BODY_D / 2.0
BODY_BACK_Y = BODY_D / 2.0

PRISM_BASE_Z = 0.0722     # front.png
PRISM_TOP_Z = 0.0940      # front.png / side.png
FLASH_STALK_TOP_Z = 0.1045  # front.png / side.png
FLASH_TOP_Z = 0.1270      # front.png / side.png
FLASH_W = 0.0456          # front.png: 132 px
FLASH_D = 0.0463          # side.png: 134 px
FLASH_Y = -0.0074         # side.png: center of flash head


def argv_after_dashes():
    a = sys.argv
    return a[a.index("--") + 1:] if "--" in a else []


def open_master(path):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path))
    return bpy.context.scene


def save_master(path):
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path))


def col(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def clear_owned(tag=None):
    tag = tag or OWNER_TAG
    for ob in [o for o in bpy.data.objects if o.get("owner") == tag]:
        data = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if data is not None and data.users == 0:
            if isinstance(data, bpy.types.Mesh):
                bpy.data.meshes.remove(data)


def own(ob):
    ob["owner"] = OWNER_TAG
    return ob


def new_mesh_object(name, bm, collection="LOW", location=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = location
    col(collection).objects.link(ob)
    return own(ob)


def box(name, size, location=(0, 0, 0), collection="LOW"):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    return new_mesh_object(name, bm, collection, location)


def cylinder(name, radius, height, segments=28, axis="Z", location=(0, 0, 0), radius_top=None, collection="LOW"):
    bm = bmesh.new()
    r2 = radius if radius_top is None else radius_top
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                          radius1=radius, radius2=r2, depth=height)
    if axis == "X":
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"), verts=bm.verts)
    elif axis == "Y":
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, "X"), verts=bm.verts)
    return new_mesh_object(name, bm, collection, location)


def loft(name, sections, collection="LOW"):
    bm = bmesh.new()
    rings = []
    for sec in sections:
        vs = [bm.verts.new(Vector(p)) for p in sec]
        ring = [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        bmesh.ops.bridge_loops(bm, edges=a + b)
    bmesh.ops.contextual_create(bm, geom=rings[0])
    bmesh.ops.contextual_create(bm, geom=rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_mesh_object(name, bm, collection)


def rect_sec(cx, y0, y1, w, z):
    hw = w / 2.0
    return [(cx - hw, y0, z), (cx + hw, y0, z), (cx + hw, y1, z), (cx - hw, y1, z)]


def build(scene, args):
    # 1. Main camera body chassis
    box("PR_Camera1996_Body_BLK", (BODY_W, BODY_D, BODY_H), (0.0, 0.0, BODY_H / 2.0))

    # 2. Rear film back slight protrusion
    box("PR_Camera1996_FilmBack_BLK", (BODY_W * 0.90, 0.0020, BODY_H * 0.68),
        (0.0, BODY_BACK_Y + 0.0010, BODY_H * 0.44))

    # 3. Pentaprism housing (lofted front-to-top profile matching front.png & side.png)
    prism_sections = [
        rect_sec(LENS_X, -0.0345, 0.0160, 0.0480, 0.0650),  # lower nose above lens
        rect_sec(LENS_X, -0.0345, 0.0160, 0.0468, 0.0722),  # top deck level
        rect_sec(LENS_X, -0.0340, 0.0158, 0.0420, 0.0795),  # front fascia top
        rect_sec(LENS_X, -0.0200, 0.0114, 0.0224, PRISM_TOP_Z),  # pentaprism flat peak
    ]
    loft("PR_Camera1996_Prism_BLK", prism_sections)

    # 4. Viewfinder eyepiece (back of prism)
    box("PR_Camera1996_Eyepiece_BLK", (0.0220, 0.0060, 0.0160),
        (LENS_X, 0.0174, 0.0715))

    # 5. Hot-shoe plate & flash stalk
    box("PR_Camera1996_HotShoe_BLK", (0.0245, 0.0242, 0.0035),
        (LENS_X, 0.0028, PRISM_TOP_Z + 0.00175))
    cylinder("PR_Camera1996_FlashStalk_BLK", 0.0108, FLASH_STALK_TOP_Z - (PRISM_TOP_Z + 0.0035),
             segments=20, axis="Z",
             location=(LENS_X, 0.0025, (PRISM_TOP_Z + 0.0035 + FLASH_STALK_TOP_Z) / 2.0))

    # 6. Rectangular hot-shoe flash head
    flash_h = FLASH_TOP_Z - FLASH_STALK_TOP_Z
    box("PR_Camera1996_Flash_BLK", (FLASH_W, FLASH_D, flash_h),
        (LENS_X, FLASH_Y, FLASH_STALK_TOP_Z + flash_h / 2.0))

    # 7. 50mm lens barrel (stepped cylinders matching side.png)
    # Bayonet collar + aperture ring + focus ring + front barrel
    lens_len = BODY_FRONT_Y - LENS_FRONT_Y
    cylinder("PR_Camera1996_LensBase_BLK", 0.0308, 0.0160, segments=32, axis="Y",
             location=(LENS_X, BODY_FRONT_Y - 0.0080, LENS_Z))
    cylinder("PR_Camera1996_LensFocus_BLK", LENS_R, 0.0330, segments=32, axis="Y",
             location=(LENS_X, BODY_FRONT_Y - 0.0325, LENS_Z))
    cylinder("PR_Camera1996_LensFront_BLK", 0.0282, 0.0095, segments=32, axis="Y",
             location=(LENS_X, LENS_FRONT_Y + 0.00475, LENS_Z))

    # 8. Top controls: rewind crank (+X), shutter speed dial (-X), shutter release (-X)
    cylinder("PR_Camera1996_RewindBase_BLK", 0.0132, 0.0038, segments=24, axis="Z",
             location=(0.0530, 0.0, BODY_H + 0.0019))
    cylinder("PR_Camera1996_RewindKnob_BLK", 0.0098, 0.0058, segments=24, axis="Z",
             location=(0.0530, 0.0, BODY_H + 0.0067))
    box("PR_Camera1996_RewindCrank_BLK", (0.0050, 0.0070, 0.0030),
        (0.0585, 0.0, BODY_H + 0.0102))

    cylinder("PR_Camera1996_ShutterDial_BLK", 0.0128, 0.0098, segments=24, axis="Z",
             location=(-0.0298, -0.0020, BODY_H + 0.0049))
    cylinder("PR_Camera1996_ShutterBtn_BLK", 0.0082, 0.0062, segments=20, axis="Z",
             location=(-0.0535, -0.0020, BODY_H + 0.0031))
    cylinder("PR_Camera1996_ShutterTop_BLK", 0.0046, 0.0025, segments=16, axis="Z",
             location=(-0.0535, -0.0020, BODY_H + 0.0074))

    # 9. Side strap rings (left and right silhouettes)
    for side_sign, tag in [(-1.0, "L"), (1.0, "R")]:
        box(f"PR_Camera1996_StrapLug_{tag}_BLK", (0.0040, 0.0070, 0.0080),
            (side_sign * (BODY_W / 2.0 + 0.0015), -0.0020, 0.0560))
        box(f"PR_Camera1996_StrapRing_{tag}_BLK", (0.0045, 0.0130, 0.0140),
            (side_sign * (BODY_W / 2.0 + 0.0020), -0.0020, 0.0490))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--master", required=True)
    a = p.parse_args(argv_after_dashes())
    scene = open_master(a.master)
    clear_owned()
    build(scene, a)
    save_master(a.master)
    print("[02_blockout] saved", a.master)
