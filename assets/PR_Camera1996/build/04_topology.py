"""
Phase 4: Game-Ready Topology, Clean UVs, LOD1, Colliders, and Sockets for PR_Camera1996.
Replaces phase:02_blockout objects in LOW with clean, watertight, UV-unwrapped delivery meshes:
  - PR_Camera1996_Main_LOD0 (opaque camera body, lens barrel, controls, flash housing)
  - PR_Camera1996_Main_LOD1 (mobile LOD copy sharing Main UVs)
  - PR_Camera1996_Glass_LOD0 (lens glass + viewfinder glass, excluded from opaque bake)
  - PR_Camera1996_FlashWindow_LOD0 (Fresnel flash window, separate for Roblox flash glow)
  - COL_Camera1996 (closed collision hull in COLLISION)
  - SOCKET_grip, SOCKET_lens, SOCKET_flash (in SOCKETS)
"""
import bpy, bmesh, sys, os, math, argparse
from mathutils import Vector, Matrix, Euler

PHASE = "04_topology"
OWNER_TAG = "phase:" + PHASE

# MEASURED CONSTANTS (identical to 03_forms.py)
BODY_W = 0.1416
BODY_D = 0.0352
BODY_H = 0.0720
BASE_H = 0.0064
TOP_H = 0.0152
BODY_FRONT_Y = -BODY_D / 2.0
BODY_BACK_Y = BODY_D / 2.0

LENS_X = 0.0048
LENS_Z = 0.0338
LENS_FRONT_Y = -0.0752

PRISM_BASE_Z = 0.0718
PRISM_TOP_Z = 0.0922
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


def clear_tags(tags):
    for ob in [o for o in bpy.data.objects if o.get("owner") in tags]:
        data = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if data is not None and data.users == 0:
            if isinstance(data, bpy.types.Mesh):
                bpy.data.meshes.remove(data)


def own(ob):
    ob["owner"] = OWNER_TAG
    return ob


def shade_smooth(ob, sharp_angle=math.radians(34)):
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


def bm_add_box(bm, size, loc=(0, 0, 0), bevel_w=0.0012, segs=1):
    res = bmesh.ops.create_cube(bm, size=1.0)
    vs = res["verts"]
    bmesh.ops.scale(bm, vec=size, verts=vs)
    if bevel_w > 0:
        edges = list({e for v in vs for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=edges, offset=bevel_w, segments=segs, affect="EDGES", clamp_overlap=True)
        vs = list({v for f in bm.faces for v in f.verts})  # safe fallback handled per-part instead


def make_part_bm_box(size, loc=(0, 0, 0), bevel_w=0.0014, segs=1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel_w > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_w, segments=segs, affect="EDGES", clamp_overlap=True)
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def make_part_bm_rounded_rect(w, d, h, corner_r=0.004, corner_segs=3, bevel_z=0.0010, loc=(0, 0, 0)):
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
        bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel_z, segments=1, affect="EDGES", clamp_overlap=True)
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    return bm


def make_part_bm_cyl(r1, h, r2=None, segs=20, axis="Z", loc=(0, 0, 0), bevel_w=0.0004):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=r1, radius2=(r1 if r2 is None else r2), depth=h)
    if bevel_w > 0:
        cap_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-5]
        bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel_w, segments=1, affect="EDGES", clamp_overlap=True)
    if axis == "Y":
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, "X"), verts=bm.verts)
    elif axis == "X":
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def make_part_bm_spin_y(profile_ry, steps=28, loc=(0, 0, 0)):
    """Closed watertight lathed lens barrel around Y."""
    bm = bmesh.new()
    # Close inner hole with a center axis point at back and front recess so it is 100% watertight
    pts = [(0.0001, profile_ry[0][1])] + list(profile_ry) + [(0.0001, profile_ry[-1][1])]
    verts = [bm.verts.new((r, y, 0.0)) for r, y in pts]
    edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]
    bmesh.ops.spin(bm, geom=verts + edges, cent=(0, 0, 0), axis=(0, 1, 0),
                   angle=math.radians(360), steps=steps, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    return bm


def make_part_bm_prism():
    def sec(y0, y1, w, z):
        hw = w / 2.0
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
    return bm


def make_part_bm_strap_ring(side_sign):
    """Low-poly closed tubular triangular strap ring."""
    x_wall = side_sign * (BODY_W / 2.0)
    y_lug = -0.0125
    pts = [
        Vector((x_wall + side_sign * 0.0018, y_lug, 0.0564)),
        Vector((x_wall + side_sign * 0.0032, y_lug - 0.0052, 0.0462)),
        Vector((x_wall + side_sign * 0.0032, y_lug + 0.0052, 0.0462)),
    ]
    bm = bmesh.new()
    r = 0.00105
    segs = 6
    # Build 3 closed hexagonal rods between vertices
    for i in range(3):
        a, b = pts[i], pts[(i + 1) % 3]
        d = b - a
        length = d.length
        mid = (a + b) * 0.5
        rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        sub = bmesh.new()
        bmesh.ops.create_cone(sub, cap_ends=True, cap_tris=False, segments=segs,
                              radius1=r, radius2=r, depth=length + r * 0.6)
        bmesh.ops.transform(sub, matrix=Matrix.Translation(mid) @ rot, verts=sub.verts)
        tmp = bpy.data.meshes.new("_tmp_rod")
        sub.to_mesh(tmp)
        sub.free()
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def merge_bms(name, bms, collection="LOW", mat=None):
    merged = bmesh.new()
    for part in bms:
        tmp = bpy.data.meshes.new("_tmp_part")
        part.to_mesh(tmp)
        part.free()
        merged.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    bmesh.ops.triangulate(merged, faces=merged.faces)
    bmesh.ops.recalc_face_normals(merged, faces=merged.faces)
    me = bpy.data.meshes.new(name)
    merged.to_mesh(me)
    merged.free()
    ob = bpy.data.objects.new(name, me)
    col(collection).objects.link(ob)
    if mat is not None:
        ob.data.materials.append(mat)
    shade_smooth(ob, math.radians(34))
    return own(ob)


def unwrap_clean(ob, angle=58.0, margin=0.015):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin)
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def socket(name, location, parent=None, rotation=(0, 0, 0), size=0.025):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_type = "ARROWS"
    ob.empty_display_size = size
    col("SOCKETS").objects.link(ob)
    if parent is not None:
        ob.parent = parent
    ob.matrix_world = Matrix.Translation(Vector(location)) @ Euler(rotation).to_matrix().to_4x4()
    return own(ob)


def build(scene, args):
    # Remove blockout and any prior topology objects
    clear_tags({"phase:02_blockout", OWNER_TAG})

    mat_main = bpy.data.materials.get("MAT_Camera1996_Main") or bpy.data.materials.new("MAT_Camera1996_Main")
    mat_glass = bpy.data.materials.get("MAT_LensGlass") or bpy.data.materials.new("MAT_LensGlass")
    mat_fresnel = bpy.data.materials.get("MAT_FlashFresnel") or bpy.data.materials.new("MAT_FlashFresnel")

    # 1. OPAQUE CAMERA MAIN MESH (PR_Camera1996_Main_LOD0)
    parts = []
    # Main body shell (1 unified rounded shell so baking captures top/bottom plates + leatherette seamlessly)
    parts.append(make_part_bm_rounded_rect(BODY_W, BODY_D, BODY_H, corner_r=0.0040, corner_segs=3, bevel_z=0.0012))
    # Rear film back door + memo frame silhouette
    mid_h = BODY_H - BASE_H - TOP_H
    parts.append(make_part_bm_rounded_rect(BODY_W * 0.88, 0.0022, mid_h * 0.94, corner_r=0.0012, corner_segs=2,
                                           bevel_z=0.0004, loc=(0.0, BODY_BACK_Y + 0.0005, BASE_H + mid_h * 0.03)))
    parts.append(make_part_bm_box((0.0340, 0.0022, 0.0310), (0.0, BODY_BACK_Y + 0.0022, BASE_H + mid_h * 0.45),
                                  bevel_w=0.0004, segs=1))
    # Pentaprism + nameplate + eyepiece surround
    parts.append(make_part_bm_prism())
    parts.append(make_part_bm_box((0.0350, 0.0018, 0.0092), (LENS_X, -0.0338, 0.0738), bevel_w=0.0004, segs=1))
    parts.append(make_part_bm_box((0.0225, 0.0052, 0.0158), (LENS_X, BODY_BACK_Y + 0.0012, 0.0715),
                                  bevel_w=0.0010, segs=1))

    # Front self-timer, lens release, flash sync port
    parts.append(make_part_bm_box((0.0044, 0.0042, 0.0170), (-0.0445, BODY_FRONT_Y - 0.0016, 0.0255),
                                  bevel_w=0.0006, segs=1))
    parts.append(make_part_bm_cyl(0.0050, 0.0046, segs=14, axis="Y",
                                  loc=(-0.0445, BODY_FRONT_Y - 0.0018, 0.0175), bevel_w=0.0004))
    parts.append(make_part_bm_cyl(0.0044, 0.0038, segs=14, axis="Y",
                                  loc=(LENS_X + 0.0342, BODY_FRONT_Y - 0.0015, 0.0295), bevel_w=0.0004))
    parts.append(make_part_bm_cyl(0.0044, 0.0028, segs=12, axis="Y",
                                  loc=(0.0520, BODY_FRONT_Y - 0.0012, 0.0622), bevel_w=0.0003))

    # Strap lugs & triangular rings
    for sgn in (-1.0, 1.0):
        parts.append(make_part_bm_cyl(0.0032, 0.0036, segs=10, axis="X",
                                      loc=(sgn * (BODY_W / 2.0 + 0.0008), -0.0125, 0.0568), bevel_w=0.0002))
        parts.append(make_part_bm_strap_ring(sgn))

    # 50mm Lens Barrel (clean 28-segment lathed solid — focus/aperture ribs baked into Normal map!)
    barrel_len = BODY_FRONT_Y - LENS_FRONT_Y
    lens_profile = [
        (0.0314, 0.0005),
        (0.0314, -0.0065),
        (0.0302, -0.0092),
        (0.0302, -0.0185),
        (0.0288, -0.0195),
        (0.0288, -0.0268),
        (0.0308, -0.0278),
        (0.0308, -0.0495),
        (0.0285, -0.0505),
        (0.0285, -0.0558),
        (0.0266, -barrel_len),
        (0.0242, -barrel_len),
        (0.0226, -barrel_len + 0.0055),
        (0.0165, -barrel_len + 0.0115),
    ]
    parts.append(make_part_bm_spin_y(lens_profile, steps=28, loc=(LENS_X, BODY_FRONT_Y, LENS_Z)))

    # Top controls: rewind crank (+X), shutter speed dial, advance lever, shutter release (-X)
    parts.append(make_part_bm_cyl(0.0128, 0.0036, segs=18, axis="Z", loc=(0.0530, 0.0, BODY_H + 0.0016), bevel_w=0.0003))
    parts.append(make_part_bm_cyl(0.0100, 0.0066, segs=18, axis="Z", loc=(0.0530, 0.0, BODY_H + 0.0066), bevel_w=0.0004))
    parts.append(make_part_bm_box((0.0105, 0.0042, 0.0028), (0.0558, -0.0005, BODY_H + 0.0104), bevel_w=0.0004, segs=1))

    parts.append(make_part_bm_cyl(0.0122, 0.0094, segs=20, axis="Z", loc=(-0.0305, -0.0015, BODY_H + 0.0047), bevel_w=0.0004))
    parts.append(make_part_bm_cyl(0.0072, 0.0052, segs=14, axis="Z", loc=(-0.0480, 0.0020, BODY_H + 0.0026), bevel_w=0.0003))
    parts.append(make_part_bm_box((0.0220, 0.0062, 0.0030), (-0.0405, 0.0085, BODY_H + 0.0054), bevel_w=0.0004, segs=1))
    parts.append(make_part_bm_cyl(0.0078, 0.0054, segs=14, axis="Z", loc=(-0.0555, -0.0035, BODY_H + 0.0027), bevel_w=0.0003))
    parts.append(make_part_bm_cyl(0.0046, 0.0030, segs=14, axis="Z", loc=(-0.0555, -0.0035, BODY_H + 0.0064), bevel_w=0.0003))

    # Hot-shoe, locking wheel, flash neck, flash head housing
    parts.append(make_part_bm_box((0.0238, 0.0234, 0.0034), (LENS_X, 0.0025, PRISM_TOP_Z + 0.0017), bevel_w=0.0004, segs=1))
    parts.append(make_part_bm_cyl(0.0120, 0.0038, segs=18, axis="Z", loc=(LENS_X, 0.0025, PRISM_TOP_Z + 0.0052), bevel_w=0.0003))
    parts.append(make_part_bm_box((0.0204, 0.0196, 0.0052), (LENS_X, 0.0025, PRISM_TOP_Z + 0.0094), bevel_w=0.0005, segs=1))

    flash_h = FLASH_TOP_Z - FLASH_STALK_TOP_Z
    flash_cz = FLASH_STALK_TOP_Z + flash_h / 2.0
    parts.append(make_part_bm_box((FLASH_W, FLASH_D, flash_h), (LENS_X, FLASH_Y, flash_cz), bevel_w=0.0024, segs=2))
    parts.append(make_part_bm_box((FLASH_W - 0.0060, 0.0028, flash_h - 0.0050),
                                  (LENS_X, FLASH_Y - FLASH_D / 2.0 + 0.0006, flash_cz), bevel_w=0.0006, segs=1))

    main_lod0 = merge_bms("PR_Camera1996_Main_LOD0", parts, "LOW", mat=mat_main)
    unwrap_clean(main_lod0, angle=58.0, margin=0.018)

    # 2. GLASS MESH (PR_Camera1996_Glass_LOD0 — front lens + eyepiece glass)
    glass_parts = []
    bm_g = bmesh.new()
    bmesh.ops.create_uvsphere(bm_g, u_segments=20, v_segments=10, radius=0.0182)
    bmesh.ops.scale(bm_g, vec=(1.0, 0.28, 1.0), verts=bm_g.verts)
    bmesh.ops.translate(bm_g, vec=(LENS_X, LENS_FRONT_Y + 0.0112, LENS_Z), verts=bm_g.verts)
    glass_parts.append(bm_g)
    glass_parts.append(make_part_bm_box((0.0145, 0.0012, 0.0098), (LENS_X, BODY_BACK_Y + 0.0036, 0.0715), bevel_w=0.0, segs=1))
    glass_lod0 = merge_bms("PR_Camera1996_Glass_LOD0", glass_parts, "LOW", mat=mat_glass)
    unwrap_clean(glass_lod0, angle=66.0, margin=0.02)

    # 3. FRESNEL FLASH WINDOW (PR_Camera1996_FlashWindow_LOD0 — separate for Roblox flash glow)
    fresnel_parts = [
        make_part_bm_box((FLASH_W - 0.0098, 0.0022, flash_h - 0.0086),
                         (LENS_X, FLASH_Y - FLASH_D / 2.0 - 0.0002, flash_cz), bevel_w=0.0005, segs=1)
    ]
    fresnel_lod0 = merge_bms("PR_Camera1996_FlashWindow_LOD0", fresnel_parts, "LOW", mat=mat_fresnel)
    unwrap_clean(fresnel_lod0, angle=66.0, margin=0.02)

    # 4. LOD1 COPY OF MAIN (shares UV layout, ~35% tri count for low-graphics mobile)
    lod1 = main_lod0.copy()
    lod1.data = main_lod0.data.copy()
    lod1.name = "PR_Camera1996_Main_LOD1"
    lod1.data.name = "PR_Camera1996_Main_LOD1"
    col("LOW").objects.link(lod1)
    own(lod1)
    dec = lod1.modifiers.new("Decimate", "DECIMATE")
    dec.ratio = 0.35
    dg = bpy.context.evaluated_depsgraph_get()
    me_lod1 = bpy.data.meshes.new_from_object(lod1.evaluated_get(dg))
    old_me = lod1.data
    lod1.data = me_lod1
    lod1.modifiers.clear()
    bpy.data.meshes.remove(old_me)
    me_lod1.name = "PR_Camera1996_Main_LOD1"
    # Hide LOD1 from render/viewport in master so review renders show LOD0 cleanly
    lod1.hide_render = True
    lod1.hide_viewport = True

    # 5. COLLISION PROXY (closed simple hull in COLLISION)
    col_parts = [
        make_part_bm_box((BODY_W, BODY_D, BODY_H), (0.0, 0.0, BODY_H / 2.0), bevel_w=0.0, segs=1),
        make_part_bm_cyl(0.0310, BODY_FRONT_Y - LENS_FRONT_Y, segs=12, axis="Y",
                         loc=(LENS_X, (BODY_FRONT_Y + LENS_FRONT_Y) / 2.0, LENS_Z), bevel_w=0.0),
        make_part_bm_box((FLASH_W, FLASH_D, FLASH_TOP_Z - PRISM_BASE_Z),
                         (LENS_X, FLASH_Y, (PRISM_BASE_Z + FLASH_TOP_Z) / 2.0), bevel_w=0.0, segs=1),
    ]
    col_ob = merge_bms("COL_Camera1996", col_parts, "COLLISION", mat=mat_main)
    unwrap_clean(col_ob, angle=66.0, margin=0.02)

    # 6. SEMANTIC SOCKETS (in SOCKETS, parented to Main_LOD0)
    socket("SOCKET_grip", (-0.0560, 0.0020, 0.0360), parent=main_lod0, rotation=(0.0, 0.0, 0.0), size=0.025)
    socket("SOCKET_lens", (LENS_X, LENS_FRONT_Y, LENS_Z), parent=main_lod0, rotation=(0.0, 0.0, math.pi), size=0.025)
    socket("SOCKET_flash", (LENS_X, FLASH_Y - FLASH_D / 2.0 - 0.001, flash_cz), parent=main_lod0, rotation=(0.0, 0.0, math.pi), size=0.025)

    print(f"[04_topology] LOD0 Main tris: {len(main_lod0.data.polygons)}, Glass: {len(glass_lod0.data.polygons)}, Flash: {len(fresnel_lod0.data.polygons)}, LOD1 Main: {len(lod1.data.polygons)}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--master", required=True)
    a = p.parse_args(argv_after_dashes())
    scene = open_master(a.master)
    build(scene, a)
    save_master(a.master)
    print("[04_topology] saved", a.master)
