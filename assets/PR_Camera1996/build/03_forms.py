"""
Phase 3: Detailed Hard-Surface Forms for PR_Camera1996 (1996 35mm Journalist SLR Film Camera).
Builds high-detail source meshes in HIGH collection (for review & normal/AO baking).
All dimensions in metres, Z up, facing -Y, origin at ground center (0, 0, 0).
"""
import bpy, bmesh, sys, os, math, argparse
from mathutils import Vector, Matrix

PHASE = "03_forms"
OWNER_TAG = "phase:" + PHASE

# MEASURED CONSTANTS (refined from Phase 2 compare overlays)
BODY_W = 0.1416           # front.png
BODY_D = 0.0352           # side.png
BODY_H = 0.0720           # front.png
BASE_H = 0.0064           # bottom gunmetal plate height
TOP_H = 0.0152            # top gunmetal plate height
BODY_FRONT_Y = -BODY_D / 2.0
BODY_BACK_Y = BODY_D / 2.0

LENS_X = 0.0048           # centered on ref/front.png flash/prism/lens
LENS_Z = 0.0338           # aligned to ref/side.png lens axis
LENS_FRONT_Y = -0.0752    # side.png

PRISM_BASE_Z = 0.0718
PRISM_TOP_Z = 0.0922      # refined from Phase 3 side overlay
FLASH_STALK_TOP_Z = 0.1045
FLASH_TOP_Z = 0.1270
FLASH_W = 0.0454
FLASH_D = 0.0446
FLASH_Y = -0.0068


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
            elif isinstance(data, bpy.types.Curve):
                bpy.data.curves.remove(data)


def own(ob):
    ob["owner"] = OWNER_TAG
    return ob


def shade_smooth(ob, sharp_angle=math.radians(32)):
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0.0) <= sharp_angle
    bm.to_mesh(me)
    bm.free()
    return ob


def new_mesh(name, bm, collection="HIGH", location=(0, 0, 0), rotation=(0, 0, 0), mat=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = location
    ob.rotation_euler = rotation
    col(collection).objects.link(ob)
    if mat is not None:
        ob.data.materials.append(mat)
    shade_smooth(ob)
    return own(ob)


def beveled_box(name, size, location=(0, 0, 0), bevel_w=0.0018, segs=3, mat=None, collection="HIGH"):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel_w > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_w, segments=segs, affect="EDGES", clamp_overlap=True)
    return new_mesh(name, bm, collection, location, mat=mat)


def rounded_rect_extrude(name, w, d, h, corner_r=0.004, corner_segs=6, bevel_z=0.0012,
                         location=(0, 0, 0), mat=None, collection="HIGH"):
    """Extrude a rectangle with rounded XY corners along Z (from 0 to h) and beveled top/bottom rims."""
    hw, hd = w / 2.0, d / 2.0
    r = min(corner_r, hw * 0.45, hd * 0.45)
    pts = []
    corners = [
        (hw - r, hd - r, 0.0, math.pi / 2),
        (-hw + r, hd - r, math.pi / 2, math.pi),
        (-hw + r, -hd + r, math.pi, 3 * math.pi / 2),
        (hw - r, -hd + r, 3 * math.pi / 2, 2 * math.pi),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(corner_segs + 1):
            a = a0 + (a1 - a0) * (i / corner_segs)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0.0)) for x, y in pts]
    f_bot = bm.faces.new(vs)
    res = bmesh.ops.extrude_face_region(bm, geom=[f_bot])
    top_vs = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, h), verts=top_vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel_z > 0:
        cap_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-5]
        bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel_z, segments=2, affect="EDGES", clamp_overlap=True)
    return new_mesh(name, bm, collection, location, mat=mat)


def profile_spin_y(name, profile_ry, steps=48, location=(0, 0, 0), mat=None, collection="HIGH"):
    """Lathe a 2D profile (radius, y_local) around the Y axis (lens axis)."""
    bm = bmesh.new()
    verts = [bm.verts.new((r, y, 0.0)) for r, y in profile_ry]
    edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]
    bmesh.ops.spin(bm, geom=verts + edges, cent=(0, 0, 0), axis=(0, 1, 0),
                   angle=math.radians(360), steps=steps, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    # Cap open ends if radius > 0
    return new_mesh(name, bm, collection, location, mat=mat)


def knurled_cylinder(name, r_base, r_tip, height, teeth=48, axis="Z", location=(0, 0, 0),
                     mat=None, collection="HIGH"):
    """Cylinder with real geometric knurling/ribbing around circumference."""
    bm = bmesh.new()
    n = teeth * 2
    bot_vs, top_vs = [], []
    for i in range(n):
        ang = 2.0 * math.pi * i / n
        r = r_tip if (i % 2 == 0) else r_base
        x, y = r * math.cos(ang), r * math.sin(ang)
        bot_vs.append(bm.verts.new((x, y, -height / 2.0)))
        top_vs.append(bm.verts.new((x, y, height / 2.0)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot_vs[i], bot_vs[j], top_vs[j], top_vs[i]))
    bm.faces.new(list(reversed(bot_vs)))
    bm.faces.new(top_vs)
    if axis == "Y":
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, "X"), verts=bm.verts)
    elif axis == "X":
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"), verts=bm.verts)
    return new_mesh(name, bm, collection, location, mat=mat)


def cyl(name, r1, h, r2=None, segs=32, axis="Z", location=(0, 0, 0), bevel_w=0.0005, mat=None, collection="HIGH"):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=r1, radius2=(r1 if r2 is None else r2), depth=h)
    if bevel_w > 0:
        cap_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-5]
        bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel_w, segments=2, affect="EDGES", clamp_overlap=True)
    if axis == "Y":
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, "X"), verts=bm.verts)
    elif axis == "X":
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"), verts=bm.verts)
    return new_mesh(name, bm, collection, location, mat=mat)


def make_base_materials():
    def m(name, rgba, rough, metal):
        mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        if bpy.app.version < (5, 0, 0):
            mat.use_nodes = True
        bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        return mat

    return {
        "gunmetal": m("MAT_Gunmetal", (0.28, 0.29, 0.29, 1.0), 0.38, 0.85),
        "leather": m("MAT_Leatherette", (0.045, 0.047, 0.050, 1.0), 0.82, 0.0),
        "anodized": m("MAT_AnodizedBlack", (0.040, 0.042, 0.045, 1.0), 0.52, 0.25),
        "rubber": m("MAT_RubberGrip", (0.032, 0.034, 0.036, 1.0), 0.85, 0.0),
        "glass": m("MAT_LensGlass", (0.025, 0.065, 0.060, 1.0), 0.06, 0.0),
        "fresnel": m("MAT_FlashFresnel", (0.72, 0.74, 0.73, 1.0), 0.16, 0.0),
    }


def build_pentaprism(mats):
    """Build the classic chamfered angular SLR pentaprism housing."""
    def sec(y0, y1, w, z):
        hw = w / 2.0
        # 8-point chamfered octagon per cross-section for crisp Nikon FM2 prism facets
        c = min(0.0045, hw * 0.22)
        return [
            (LENS_X - hw + c, y0, z),
            (LENS_X + hw - c, y0, z),
            (LENS_X + hw, y0 + c, z),
            (LENS_X + hw, y1 - c, z),
            (LENS_X + hw - c, y1, z),
            (LENS_X - hw + c, y1, z),
            (LENS_X - hw, y1 - c, z),
            (LENS_X - hw, y0 + c, z),
        ]

    sections = [
        sec(-0.0336, 0.0156, 0.0472, 0.0645),
        sec(-0.0338, 0.0156, 0.0462, 0.0718),
        sec(-0.0332, 0.0154, 0.0418, 0.0785),
        sec(-0.0235, 0.0128, 0.0298, 0.0860),
        sec(-0.0145, 0.0108, 0.0218, PRISM_TOP_Z),
    ]
    bm = bmesh.new()
    rings = []
    for s in sections:
        vs = [bm.verts.new(Vector(p)) for p in s]
        ring = [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        bmesh.ops.bridge_loops(bm, edges=a + b)
    bmesh.ops.contextual_create(bm, geom=rings[0])
    bmesh.ops.contextual_create(bm, geom=rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.0008, segments=2, affect="EDGES", clamp_overlap=True)
    new_mesh("PR_Camera1996_Prism_HIGH", bm, "HIGH", mat=mats["gunmetal"])

    # Recessed front nameplate bevel panel on pentaprism nose (blank, no text/logo!)
    beveled_box("PR_Camera1996_PrismFrontPlate_HIGH", (0.0355, 0.0020, 0.0095),
                (LENS_X, -0.0342, 0.0738), bevel_w=0.0006, segs=2, mat=mats["gunmetal"])


def build_strap_ring(side_sign, tag, mats):
    """Metal strap eyelet lug + dangling triangular split ring (positioned near front edge per side.png)."""
    x_wall = side_sign * (BODY_W / 2.0)
    y_lug = -0.0125
    # Eyelet boss sticking out of side plate
    cyl(f"PR_Camera1996_StrapLug_{tag}_HIGH", 0.0032, 0.0036, segs=20, axis="X",
        location=(x_wall + side_sign * 0.0008, y_lug, 0.0568), bevel_w=0.0004, mat=mats["gunmetal"])

    # Triangular wire ring hanging down from eyelet
    pts = [
        (x_wall + side_sign * 0.0018, y_lug, 0.0564),
        (x_wall + side_sign * 0.0032, y_lug - 0.0052, 0.0462),
        (x_wall + side_sign * 0.0032, y_lug + 0.0052, 0.0462),
        (x_wall + side_sign * 0.0018, y_lug, 0.0564),
    ]
    cu = bpy.data.curves.new(f"PR_Camera1996_StrapRing_{tag}_CRV", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    cu.bevel_depth = 0.00105
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    tmp_ob = bpy.data.objects.new(f"_tmp_ring_{tag}", cu)
    col("HIGH").objects.link(tmp_ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp_ob.evaluated_get(dg))
    bpy.data.objects.remove(tmp_ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    me.name = f"PR_Camera1996_StrapRing_{tag}_HIGH"
    ob = bpy.data.objects.new(me.name, me)
    col("HIGH").objects.link(ob)
    ob.data.materials.append(mats["gunmetal"])
    shade_smooth(ob)
    own(ob)


def build(scene, args):
    mats = make_base_materials()

    # 1. MAIN CAMERA BODY (layered: bottom plate, leatherette middle, top plate)
    rounded_rect_extrude("PR_Camera1996_BasePlate_HIGH", BODY_W, BODY_D, BASE_H,
                         corner_r=0.0042, bevel_z=0.0012, location=(0, 0, 0.0), mat=mats["gunmetal"])

    mid_h = BODY_H - BASE_H - TOP_H
    rounded_rect_extrude("PR_Camera1996_LeatherBody_HIGH", BODY_W - 0.0006, BODY_D - 0.0006, mid_h + 0.001,
                         corner_r=0.0038, bevel_z=0.0006, location=(0, 0, BASE_H - 0.0005), mat=mats["leather"])

    rounded_rect_extrude("PR_Camera1996_TopPlate_HIGH", BODY_W, BODY_D, TOP_H,
                         corner_r=0.0042, bevel_z=0.0012, location=(0, 0, BODY_H - TOP_H), mat=mats["gunmetal"])

    # Subtle horizontal chrome/gunmetal accent trim grooves between leatherette and plates
    rounded_rect_extrude("PR_Camera1996_UpperTrim_HIGH", BODY_W + 0.0004, BODY_D + 0.0004, 0.0014,
                         corner_r=0.0042, bevel_z=0.0003, location=(0, 0, BODY_H - TOP_H - 0.0008), mat=mats["anodized"])

    # 2. REAR FILM DOOR + SQUARE FILM-MEMO HOLDER FRAME (matching ref/back.png)
    rounded_rect_extrude("PR_Camera1996_FilmDoor_HIGH", BODY_W * 0.88, 0.0024, mid_h * 0.94,
                         corner_r=0.0015, bevel_z=0.0005,
                         location=(0.0, BODY_BACK_Y + 0.0006, BASE_H + mid_h * 0.03), mat=mats["leather"])
    # Film memo holder frame (4 thin rim rails around a recessed center plate)
    memo_w, memo_h, memo_z = 0.0340, 0.0310, BASE_H + mid_h * 0.45
    memo_y = BODY_BACK_Y + 0.0022
    beveled_box("PR_Camera1996_MemoBack_HIGH", (memo_w - 0.004, 0.0010, memo_h - 0.004),
                (0.0, memo_y - 0.0002, memo_z), bevel_w=0.0002, segs=1, mat=mats["anodized"])
    for rname, rsz, rloc in [
        ("MemoL", (0.0032, 0.0022, memo_h), (-memo_w / 2 + 0.0016, memo_y + 0.0004, memo_z)),
        ("MemoR", (0.0032, 0.0022, memo_h), (memo_w / 2 - 0.0016, memo_y + 0.0004, memo_z)),
        ("MemoB", (memo_w, 0.0022, 0.0032), (0.0, memo_y + 0.0004, memo_z - memo_h / 2 + 0.0016)),
        ("MemoT", (memo_w, 0.0018, 0.0022), (0.0, memo_y + 0.0002, memo_z + memo_h / 2 - 0.0011)),
    ]:
        beveled_box(f"PR_Camera1996_{rname}_HIGH", rsz, rloc, bevel_w=0.0003, segs=2, mat=mats["anodized"])

    # 3. PENTAPRISM & VIEWFINDER EYEPIECE
    build_pentaprism(mats)
    # Eyepiece rubber surround (back of pentaprism)
    beveled_box("PR_Camera1996_EyepieceFrame_HIGH", (0.0225, 0.0052, 0.0158),
                (LENS_X, BODY_BACK_Y + 0.0012, 0.0715), bevel_w=0.0012, segs=2, mat=mats["rubber"])
    beveled_box("PR_Camera1996_EyepieceGlass_HIGH", (0.0145, 0.0012, 0.0098),
                (LENS_X, BODY_BACK_Y + 0.0036, 0.0715), bevel_w=0.0002, segs=1, mat=mats["glass"])

    # 4. FRONT DETAILS (self-timer lever on -X, lens release button on +X, flash sync port on +X)
    # Self-timer lever (-X lower front)
    beveled_box("PR_Camera1996_SelfTimerStem_HIGH", (0.0044, 0.0045, 0.0170),
                (-0.0445, BODY_FRONT_Y - 0.0018, 0.0255), bevel_w=0.0008, segs=2, mat=mats["anodized"])
    cyl("PR_Camera1996_SelfTimerPivot_HIGH", 0.0052, 0.0048, segs=24, axis="Y",
        location=(-0.0445, BODY_FRONT_Y - 0.0020, 0.0175), bevel_w=0.0006, mat=mats["gunmetal"])
    cyl("PR_Camera1996_SelfTimerBtn_HIGH", 0.0036, 0.0056, segs=20, axis="Y",
        location=(-0.0445, BODY_FRONT_Y - 0.0024, 0.0175), bevel_w=0.0005, mat=mats["anodized"])

    # Lens release button (+X next to lens)
    cyl("PR_Camera1996_LensReleaseRing_HIGH", 0.0046, 0.0038, segs=20, axis="Y",
        location=(LENS_X + 0.0342, BODY_FRONT_Y - 0.0015, 0.0295), bevel_w=0.0004, mat=mats["gunmetal"])
    cyl("PR_Camera1996_LensReleaseBtn_HIGH", 0.0032, 0.0046, segs=20, axis="Y",
        location=(LENS_X + 0.0342, BODY_FRONT_Y - 0.0020, 0.0295), bevel_w=0.0004, mat=mats["anodized"])

    # Flash PC sync socket (+X upper front plate)
    cyl("PR_Camera1996_SyncPort_HIGH", 0.0044, 0.0030, segs=20, axis="Y",
        location=(0.0520, BODY_FRONT_Y - 0.0012, 0.0622), bevel_w=0.0004, mat=mats["anodized"])

    # 5. STRAP LUGS & TRIANGULAR SPLIT RINGS
    build_strap_ring(-1.0, "L", mats)
    build_strap_ring(1.0, "R", mats)

    # 6. 50mm PRIME LENS BARREL + RIBBED FOCUS & APERTURE RINGS + RECESSED COATED GLASS
    # Lens mount flange (gunmetal)
    cyl("PR_Camera1996_LensFlange_HIGH", 0.0314, 0.0065, segs=48, axis="Y",
        location=(LENS_X, BODY_FRONT_Y - 0.0028, LENS_Z), bevel_w=0.0007, mat=mats["gunmetal"])
    # Main stepped anodized black lens barrel (lathed from mount to front filter thread)
    # y_local is relative to (LENS_X, BODY_FRONT_Y, LENS_Z), extending toward -Y
    barrel_len = BODY_FRONT_Y - LENS_FRONT_Y  # ~0.0576 m
    barrel_profile = [
        (0.0306, -0.0050),
        (0.0306, -0.0090),
        (0.0294, -0.0095),
        (0.0294, -0.0185),
        (0.0286, -0.0195),
        (0.0286, -0.0265),
        (0.0298, -0.0272),
        (0.0298, -0.0495),
        (0.0284, -0.0505),
        (0.0284, -0.0558),
        (0.0266, -barrel_len),
        (0.0242, -barrel_len),
        (0.0228, -barrel_len + 0.0055),
        (0.0180, -barrel_len + 0.0110),
        (0.0155, -barrel_len + 0.0130),
    ]
    profile_spin_y("PR_Camera1996_LensBarrel_HIGH", barrel_profile, steps=48,
                   location=(LENS_X, BODY_FRONT_Y, LENS_Z), mat=mats["anodized"])

    # Aperture grip ring (fine ribbed rubber)
    knurled_cylinder("PR_Camera1996_ApertureRing_HIGH", 0.0294, 0.0305, 0.0072, teeth=56, axis="Y",
                     location=(LENS_X, BODY_FRONT_Y - 0.0140, LENS_Z), mat=mats["rubber"])
    # Wide focus grip ring (bold waffle-ribbed rubber)
    knurled_cylinder("PR_Camera1996_FocusRing_HIGH", 0.0298, 0.0312, 0.0195, teeth=48, axis="Y",
                     location=(LENS_X, BODY_FRONT_Y - 0.0385, LENS_Z), mat=mats["rubber"])
    # Subtle metallic silver ring accent between aperture & focus ring
    cyl("PR_Camera1996_LensSilverRing_HIGH", 0.0292, 0.0014, segs=48, axis="Y",
        location=(LENS_X, BODY_FRONT_Y - 0.0220, LENS_Z), bevel_w=0.0002, mat=mats["gunmetal"])

    # Recessed convex front glass element (multi-coated dark blue-green glass)
    bm_g = bmesh.new()
    bmesh.ops.create_uvsphere(bm_g, u_segments=32, v_segments=16, radius=0.0185)
    bmesh.ops.scale(bm_g, vec=(1.0, 0.28, 1.0), verts=bm_g.verts)
    new_mesh("PR_Camera1996_LensGlass_HIGH", bm_g, "HIGH",
             location=(LENS_X, LENS_FRONT_Y + 0.0115, LENS_Z), mat=mats["glass"])

    # 7. TOP MECHANICAL CONTROLS (rewind crank +X, shutter dial & advance lever & release -X)
    # Rewind crank assembly (+X = +0.0530)
    cyl("PR_Camera1996_RewindBase_HIGH", 0.0128, 0.0036, segs=32, axis="Z",
        location=(0.0530, 0.0, BODY_H + 0.0016), bevel_w=0.0005, mat=mats["anodized"])
    knurled_cylinder("PR_Camera1996_RewindKnob_HIGH", 0.0094, 0.0102, 0.0056, teeth=36, axis="Z",
                     location=(0.0530, 0.0, BODY_H + 0.0062), mat=mats["anodized"])
    cyl("PR_Camera1996_RewindCap_HIGH", 0.0086, 0.0014, segs=24, axis="Z",
        location=(0.0530, 0.0, BODY_H + 0.0092), bevel_w=0.0003, mat=mats["gunmetal"])
    beveled_box("PR_Camera1996_RewindCrankArm_HIGH", (0.0105, 0.0042, 0.0028),
                (0.0558, -0.0005, BODY_H + 0.0104), bevel_w=0.0005, segs=2, mat=mats["anodized"])

    # Shutter speed dial (-X = -0.0305)
    cyl("PR_Camera1996_ShutterDialBase_HIGH", 0.0124, 0.0028, segs=32, axis="Z",
        location=(-0.0305, -0.0015, BODY_H + 0.0014), bevel_w=0.0004, mat=mats["gunmetal"])
    knurled_cylinder("PR_Camera1996_ShutterDial_HIGH", 0.0114, 0.0122, 0.0066, teeth=40, axis="Z",
                     location=(-0.0305, -0.0015, BODY_H + 0.0060), mat=mats["anodized"])

    # Film advance lever (-X = -0.0480, sweeping toward back +Y)
    cyl("PR_Camera1996_AdvancePivot_HIGH", 0.0072, 0.0052, segs=24, axis="Z",
        location=(-0.0480, 0.0020, BODY_H + 0.0026), bevel_w=0.0004, mat=mats["gunmetal"])
    beveled_box("PR_Camera1996_AdvanceArm_HIGH", (0.0220, 0.0062, 0.0030),
                (-0.0405, 0.0085, BODY_H + 0.0054), bevel_w=0.0006, segs=2, mat=mats["anodized"])

    # Shutter release button + collar (-X = -0.0555)
    cyl("PR_Camera1996_ShutterCollar_HIGH", 0.0078, 0.0054, segs=24, axis="Z",
        location=(-0.0555, -0.0035, BODY_H + 0.0027), bevel_w=0.0005, mat=mats["gunmetal"])
    cyl("PR_Camera1996_ShutterButton_HIGH", 0.0046, 0.0030, segs=24, axis="Z",
        location=(-0.0555, -0.0035, BODY_H + 0.0064), bevel_w=0.0005, mat=mats["gunmetal"])

    # 8. HOT-SHOE & COMPACT 1996 RECTANGULAR FLASH UNIT
    # Hot-shoe mount foot
    beveled_box("PR_Camera1996_HotShoeBase_HIGH", (0.0238, 0.0234, 0.0034),
                (LENS_X, 0.0025, PRISM_TOP_Z + 0.0017), bevel_w=0.0005, segs=2, mat=mats["gunmetal"])
    # Knurled locking wheel
    knurled_cylinder("PR_Camera1996_FlashLockWheel_HIGH", 0.0112, 0.0124, 0.0038, teeth=36, axis="Z",
                     location=(LENS_X, 0.0025, PRISM_TOP_Z + 0.0052), mat=mats["anodized"])
    # Upper flash neck / stalk
    beveled_box("PR_Camera1996_FlashNeck_HIGH", (0.0204, 0.0196, 0.0052),
                (LENS_X, 0.0025, PRISM_TOP_Z + 0.0094), bevel_w=0.0008, segs=2, mat=mats["anodized"])

    # Flash head housing (matte black rounded box with recessed front bevel for Fresnel lens)
    flash_h = FLASH_TOP_Z - FLASH_STALK_TOP_Z
    flash_cz = FLASH_STALK_TOP_Z + flash_h / 2.0
    beveled_box("PR_Camera1996_FlashBody_HIGH", (FLASH_W, FLASH_D, flash_h),
                (LENS_X, FLASH_Y, flash_cz), bevel_w=0.0030, segs=3, mat=mats["anodized"])

    # Recessed front bezel lip around Fresnel flash window
    beveled_box("PR_Camera1996_FlashBezel_HIGH", (FLASH_W - 0.0060, 0.0030, flash_h - 0.0050),
                (LENS_X, FLASH_Y - FLASH_D / 2.0 + 0.0008, flash_cz), bevel_w=0.0008, segs=2, mat=mats["rubber"])

    # Clear ribbed Fresnel flash lens window
    beveled_box("PR_Camera1996_FlashLens_HIGH", (FLASH_W - 0.0098, 0.0022, flash_h - 0.0086),
                (LENS_X, FLASH_Y - FLASH_D / 2.0 + 0.0002, flash_cz), bevel_w=0.0006, segs=2, mat=mats["fresnel"])

    # Subtle horizontal Fresnel rib ridges across the flash window
    for i in range(-3, 4):
        rz = flash_cz + i * 0.0017
        beveled_box(f"PR_Camera1996_FresnelRib_{i+4}_HIGH", (FLASH_W - 0.0110, 0.0006, 0.0005),
                    (LENS_X, FLASH_Y - FLASH_D / 2.0 - 0.0007, rz), bevel_w=0.0001, segs=1, mat=mats["fresnel"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--master", required=True)
    a = p.parse_args(argv_after_dashes())
    scene = open_master(a.master)
    clear_owned()
    build(scene, a)
    save_master(a.master)
    print("[03_forms] saved", a.master)
