r"""Desa Jagad Liya (1996) — Reusable Hero Interior Prop #12:
TV Tabung 1996 (20-inch CRT Television + Twin V-Shaped Rabbit-Ear Antenna).

Exports 1 clean standalone Roblox-ready GLB:
  - build/meshes/prop_tv_tabung_1996_high.glb
    * MeshPart: prop_tv_tabung_1996
    * Origin at bottom-center (0, 0, 0), front facing -Y
    * Dimensions (excluding antenna): ~0.56m W x 0.44m D x 0.48m H
    * 1024px baked PBR textures (color, roughness, normal)

Run headless:
  "D:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/blender/pieces/props_interior/prop_tv_tabung_1996.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PIECES_DIR = os.path.dirname(SCRIPT_DIR)
BLENDER_DIR = os.path.dirname(PIECES_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures")
PREV_DIR = os.path.join(ROOT_DIR, "build", "previews", "prop_tv_tabung_1996")


# =============================================================================
# SHARED GEOMETRY HELPERS (from prop_meja_tamu_makan_1996.py)
# =============================================================================
def box_m(bm, x0, x1, y0, y1, z0, z1, bevel_m=0.003, mat_idx=0):
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    if sx <= 1e-5 or sy <= 1e-5 or sz <= 1e-5:
        return
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
    for v in verts:
        v.co = Vector((v.co.x * sx + cx, v.co.y * sy + cy, v.co.z * sz + cz))
    edges = list({e for v in verts for e in v.link_edges})
    faces = list({f for v in verts for f in v.link_faces})
    for f in faces:
        f.material_index = mat_idx
    if bevel_m > 0:
        ret_b = bmesh.ops.bevel(bm, geom=edges, offset=bevel_m, segments=1, affect="EDGES", clamp_overlap=True)
        for bf in ret_b.get("faces", []):
            bf.material_index = mat_idx


def add_swept_tube(bm, points_radii, segs=10, mat_idx=0):
    """Closed watertight swept circular tube along 3D polyline [(Vector, radius), ...]."""
    rings = []
    n = len(points_radii)
    for idx, (pt, rad) in enumerate(points_radii):
        if idx == 0:
            tan = (points_radii[1][0] - pt).normalized()
        elif idx == n - 1:
            tan = (pt - points_radii[-2][0]).normalized()
        else:
            tan = (points_radii[idx + 1][0] - points_radii[idx - 1][0]).normalized()
        ref = Vector((0, 1, 0)) if abs(tan.y) < 0.9 else Vector((0, 0, 1))
        u = tan.cross(ref).normalized()
        v = tan.cross(u).normalized()
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            off = u * (rad * math.cos(ang)) + v * (rad * math.sin(ang))
            ring.append(bm.verts.new(pt + off))
        rings.append(ring)

    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_idx
            created.append(f)
    f0 = bm.faces.new(list(reversed(rings[0])))
    f1 = bm.faces.new(rings[-1])
    f0.material_index = mat_idx
    f1.material_index = mat_idx
    created.extend([f0, f1])
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_tapered_loft_y(bm, sections, mat_idx=0):
    """Closed watertight loft along Y from [(y, hw, z0, z1), ...] sections."""
    rings = []
    for y, hw, z0, z1 in sections:
        ring = [
            bm.verts.new(Vector((-hw, y, z0))),
            bm.verts.new(Vector(( hw, y, z0))),
            bm.verts.new(Vector(( hw, y, z1))),
            bm.verts.new(Vector((-hw, y, z1))),
        ]
        rings.append(ring)
    created = []
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(4):
            inext = (i + 1) % 4
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.material_index = mat_idx
            created.append(f)
    f_front = bm.faces.new(list(reversed(rings[0])))
    f_back = bm.faces.new(rings[-1])
    f_front.material_index = mat_idx
    f_back.material_index = mat_idx
    created.extend([f_front, f_back])
    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_curved_crt_screen(bm, x0, x1, z0, z1, y_front, y_back, bulge=0.015, nx=6, nz=5, mat_idx=0):
    """Closed watertight curved CRT glass block bulging toward -Y."""
    cx = 0.5 * (x0 + x1)
    cz = 0.5 * (z0 + z1)
    hx = 0.5 * (x1 - x0)
    hz = 0.5 * (z1 - z0)

    front_grid = []
    back_grid = []
    for iz in range(nz + 1):
        v = iz / nz
        z = z0 + v * (z1 - z0)
        nz_norm = (z - cz) / hz
        row_f = []
        row_b = []
        for ix in range(nx + 1):
            u = ix / nx
            x = x0 + u * (x1 - x0)
            nx_norm = (x - cx) / hx
            curve = max(0.0, (1.0 - nx_norm * nx_norm * 0.88) * (1.0 - nz_norm * nz_norm * 0.88))
            yf = y_front - bulge * curve
            row_f.append(bm.verts.new(Vector((x, yf, z))))
            row_b.append(bm.verts.new(Vector((x, y_back, z))))
        front_grid.append(row_f)
        back_grid.append(row_b)

    created = []
    for iz in range(nz):
        for ix in range(nx):
            # Front face (-Y normal)
            f = bm.faces.new((
                front_grid[iz][ix],
                front_grid[iz][ix + 1],
                front_grid[iz + 1][ix + 1],
                front_grid[iz + 1][ix],
            ))
            f.material_index = mat_idx
            created.append(f)
            # Back face (+Y normal)
            fb = bm.faces.new((
                back_grid[iz][ix],
                back_grid[iz + 1][ix],
                back_grid[iz + 1][ix + 1],
                back_grid[iz][ix + 1],
            ))
            fb.material_index = mat_idx
            created.append(fb)

    # Perimeter walls (bottom, top, left, right)
    for ix in range(nx):
        f_bot = bm.faces.new((back_grid[0][ix], back_grid[0][ix + 1], front_grid[0][ix + 1], front_grid[0][ix]))
        f_top = bm.faces.new((front_grid[nz][ix], front_grid[nz][ix + 1], back_grid[nz][ix + 1], back_grid[nz][ix]))
        f_bot.material_index = mat_idx
        f_top.material_index = mat_idx
        created.extend([f_bot, f_top])
    for iz in range(nz):
        f_l = bm.faces.new((back_grid[iz][0], front_grid[iz][0], front_grid[iz + 1][0], back_grid[iz + 1][0]))
        f_r = bm.faces.new((front_grid[iz][nx], back_grid[iz][nx], back_grid[iz + 1][nx], front_grid[iz + 1][nx]))
        f_l.material_index = mat_idx
        f_r.material_index = mat_idx
        created.extend([f_l, f_r])

    bmesh.ops.recalc_face_normals(bm, faces=created)


def add_cylinder_y(bm, cx, cy0, cy1, cz, radius, segs=12, mat_idx=0):
    """Closed watertight cylinder aligned along Y (for rotary knob / buttons)."""
    r0 = []
    r1 = []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        dx = radius * math.cos(ang)
        dz = radius * math.sin(ang)
        r0.append(bm.verts.new(Vector((cx + dx, cy0, cz + dz))))
        r1.append(bm.verts.new(Vector((cx + dx, cy1, cz + dz))))
    created = []
    for i in range(segs):
        inext = (i + 1) % segs
        f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
        f.material_index = mat_idx
        created.append(f)
    f0 = bm.faces.new(list(reversed(r0)))
    f1 = bm.faces.new(r1)
    f0.material_index = mat_idx
    f1.material_index = mat_idx
    created.extend([f0, f1])
    bmesh.ops.recalc_face_normals(bm, faces=created)


def fix_all_island_normals(bm):
    bm.faces.ensure_lookup_table()
    visited = set()
    for f in bm.faces:
        if f in visited:
            continue
        stack = [f]
        group = []
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            group.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf not in visited:
                        stack.append(nf)
        vol = 0.0
        for lf in group:
            v0 = lf.verts[0].co
            for i in range(1, len(lf.verts) - 1):
                vol += v0.dot(lf.verts[i].co.cross(lf.verts[i + 1].co)) / 6.0
        if vol < 0.0:
            bmesh.ops.reverse_faces(bm, faces=group)


# =============================================================================
# MATERIALS & BAKING
# =============================================================================
def make_tv_materials():
    """Materials for TV Tabung 1996 (0..6)."""
    specs = [
        ("tv_housing",     "#2E3135", 0.52, 0.0),   # 0: Classic 1996 dark slate/charcoal ABS plastic
        ("tv_bezel_dark",  "#1E2023", 0.46, 0.0),   # 1: Inner bezel & control strip
        ("tv_crt_glass",   "#222B29", 0.12, 0.0),   # 2: Dark greenish-grey glossy CRT glass screen
        ("tv_grille_void", "#111315", 0.78, 0.0),   # 3: Recessed speaker backing & vents
        ("tv_metal_ant",   "#BCC2C8", 0.24, 0.0),   # 4: Brushed chrome/aluminum rabbit-ear antenna & badge (met=0 for Cycles diffuse bake)
        ("tv_power_btn",   "#3B3F45", 0.40, 0.0),   # 5: Tactile power/channel buttons & knob
        ("tv_standby_led", "#A82824", 0.25, 0.0),   # 6: Unlit dark-red standby LED dot
    ]
    mats = []
    for name, hx, r, met in specs:
        m = kl.make_matte_material(name, hx, roughness=r, metallic=met)
        m.diffuse_color = kl.hex_to_linear(hx)
        mats.append(m)
    return mats


def finalize_mesh_clean(name, bm, mats, loc=(0.0, 0.0, 0.0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fix_all_island_normals(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = Vector(loc)
    for m in mats:
        obj.data.materials.append(m)
    kl.select_only(obj)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40.0))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def validate_obj(obj, max_tris=2500):
    bm_v = bmesh.new()
    bm_v.from_mesh(obj.data)
    fix_all_island_normals(bm_v)
    bm_v.to_mesh(obj.data)
    nm = sum(1 for e in bm_v.edges if not e.is_manifold)
    tr = sum(len(f.verts) - 2 for f in bm_v.faces)
    isl, inv = kl._count_inverted_islands(bm_v)
    bm_v.free()
    obj.data.update()
    has_uv = len(obj.data.uv_layers) > 0
    print(f"  [PASS] {obj.name:22s} | tris={tr:4d} | non_man={nm} | inv_isl={inv} | uv={has_uv}")
    assert nm == 0 and inv == 0 and has_uv and tr <= max_tris, (
        f"Validation failed: non_man={nm}, inv_isl={inv}, uv={has_uv}, tris={tr}"
    )
    return tr


def bake_single_pbr(obj, prefix, res=1024, samples=18):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 10
    scene.render.bake.use_clear = True
    kl.select_only(obj)

    def _b(suf, bt, cs, pf=None):
        img = bpy.data.images.new(f"{prefix}_{suf}", width=res, height=res, alpha=False)
        img.colorspace_settings.name = cs
        tmp = []
        for mat in obj.data.materials:
            nt = mat.node_tree
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = img
            nt.nodes.active = node
            tmp.append((nt, node))
        if pf:
            bpy.ops.object.bake(type=bt, pass_filter=pf)
        else:
            bpy.ops.object.bake(type=bt)
        p = os.path.join(TEX_DIR, f"{prefix}_{suf}.png")
        img.filepath_raw = p
        img.file_format = "PNG"
        img.save()
        for nt, node in tmp:
            nt.nodes.remove(node)
        return p

    cp = _b("color", "DIFFUSE", "sRGB", {"COLOR"})
    rp = _b("roughness", "ROUGHNESS", "Non-Color")
    np_ = _b("normal", "NORMAL", "Non-Color")

    m = bpy.data.materials.new(f"{prefix}_baked")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    for path, cs, target in [(cp, "sRGB", "Base Color"), (rp, "Non-Color", "Roughness")]:
        n = nt.nodes.new("ShaderNodeTexImage")
        im = bpy.data.images.load(path, check_existing=True)
        im.colorspace_settings.name = cs
        n.image = im
        nt.links.new(n.outputs["Color"], bsdf.inputs[target])
    nn = nt.nodes.new("ShaderNodeTexImage")
    imn = bpy.data.images.load(np_, check_existing=True)
    imn.colorspace_settings.name = "Non-Color"
    nn.image = imn
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nn.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    obj.data.materials.clear()
    obj.data.materials.append(m)


# =============================================================================
# BUILD TV TABUNG 1996 (0.56m W x 0.44m D x 0.48m H excl. antenna, front -Y)
# =============================================================================
def build_tv_tabung_1996():
    mats = make_tv_materials()
    bm = bmesh.new()

    # 1. Four low rubberized cabinet feet (z = 0.000 .. 0.014)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            fx = sx * 0.225
            fy = sy * 0.145 if sy < 0 else 0.055
            box_m(bm, fx - 0.024, fx + 0.024, fy - 0.022, fy + 0.022, 0.000, 0.015, bevel_m=0.003, mat_idx=3)

    # 2. Front Cabinet Shell (0.56m W x 0.25m D, z = 0.014 .. 0.480, y = -0.190 .. +0.035)
    # Main front housing block (stops at -0.190 so screen sits cleanly in recessed bezel cavity)
    box_m(bm, -0.280, 0.280, -0.190, 0.035, 0.014, 0.480, bevel_m=0.008, mat_idx=0)
    # Beveled front bezel frame around screen & control strip (y = -0.220 .. -0.188)
    # Top bezel bar
    box_m(bm, -0.278, 0.278, -0.220, -0.188, 0.422, 0.478, bevel_m=0.005, mat_idx=0)
    # Bottom bezel apron (under control strip)
    box_m(bm, -0.278, 0.278, -0.220, -0.188, 0.016, 0.036, bevel_m=0.004, mat_idx=0)
    # Left & Right outer bezel pillars (housing speaker grilles)
    box_m(bm, -0.278, -0.205, -0.220, -0.188, 0.034, 0.424, bevel_m=0.005, mat_idx=0)
    box_m(bm,  0.205,  0.278, -0.220, -0.188, 0.034, 0.424, bevel_m=0.005, mat_idx=0)
    # Inner dark bezel divider above control strip
    box_m(bm, -0.208, 0.208, -0.218, -0.188, 0.094, 0.118, bevel_m=0.003, mat_idx=1)

    # 3. Rear Tapered CRT Tube Housing (y = +0.025 .. +0.220)
    add_tapered_loft_y(bm, [
        (0.022, 0.272, 0.024, 0.472),
        (0.115, 0.235, 0.055, 0.425),
        (0.185, 0.145, 0.110, 0.345),
        (0.220, 0.105, 0.140, 0.310),
    ], mat_idx=0)
    # Rear vent slats along top-rear slope (subtle 1996 CRT ventilation ribs)
    for i in range(4):
        vy = 0.055 + i * 0.022
        vz = 0.435 - i * 0.014
        box_m(bm, -0.165, 0.165, vy, vy + 0.009, vz, vz + 0.008, bevel_m=0.001, mat_idx=3)

    # 4. Curved Dark-Greenish-Grey CRT Glass Screen (#222B29, Roughness=0.12)
    # Recessed inner dark frame behind screen edge (must sit behind y_front of curved screen)
    box_m(bm, -0.206, 0.206, -0.196, -0.186, 0.114, 0.424, bevel_m=0.002, mat_idx=1)
    # Slightly curved CRT glass bulging toward -Y
    add_curved_crt_screen(
        bm,
        x0=-0.196, x1=0.196,
        z0=0.124, z1=0.414,
        y_front=-0.202, y_back=-0.192,
        bulge=0.014, nx=8, nz=6, mat_idx=2,
    )

    # 5. Side Speaker Grille Slats (Left & Right flanking the CRT screen)
    for sx in (-1.0, 1.0):
        gx0 = -0.264 if sx < 0 else 0.218
        gx1 = -0.218 if sx < 0 else 0.264
        # Dark recessed speaker backing
        box_m(bm, gx0, gx1, -0.221, -0.214, 0.155, 0.385, bevel_m=0.001, mat_idx=3)
        # 6 horizontal grille slats over the backing
        for s_i in range(6):
            sz = 0.168 + s_i * 0.036
            box_m(bm, gx0 - 0.002, gx1 + 0.002, -0.224, -0.216, sz, sz + 0.011, bevel_m=0.001, mat_idx=0)

    # 6. Bottom Control Strip (z = 0.035 .. 0.096)
    box_m(bm, -0.215, 0.215, -0.221, -0.200, 0.036, 0.095, bevel_m=0.002, mat_idx=1)
    # Tactile Power Button (left) + Standby LED dot
    box_m(bm, -0.192, -0.156, -0.229, -0.216, 0.050, 0.078, bevel_m=0.002, mat_idx=5)
    box_m(bm, -0.146, -0.136, -0.225, -0.218, 0.059, 0.069, bevel_m=0.001, mat_idx=6)
    # Center metallic brand badge
    box_m(bm, -0.042, 0.042, -0.224, -0.217, 0.058, 0.072, bevel_m=0.001, mat_idx=4)
    # 4 Tactile Channel / Volume Push Buttons
    for b_i in range(4):
        bx0 = 0.066 + b_i * 0.024
        box_m(bm, bx0, bx0 + 0.016, -0.228, -0.216, 0.054, 0.074, bevel_m=0.0015, mat_idx=5)
    # Rotary Tuning/Volume Knob (right)
    add_cylinder_y(bm, cx=0.186, cy0=-0.232, cy1=-0.215, cz=0.064, radius=0.015, segs=12, mat_idx=5)

    # 7. Twin V-Shaped Metallic Rabbit-Ear Antennas on Top (z = 0.480 .. ~0.770)
    # Swivel base puck & chrome collar
    box_m(bm, -0.048, 0.048, -0.085, -0.005, 0.476, 0.502, bevel_m=0.004, mat_idx=1)
    box_m(bm, -0.024, 0.024, -0.064, -0.024, 0.500, 0.514, bevel_m=0.003, mat_idx=4)

    # Left & Right telescopic V-antennas
    for sx in (-1.0, 1.0):
        base = Vector((sx * 0.014, -0.044, 0.506))
        dir_v = Vector((sx * 0.60, 0.04, 0.80)).normalized()
        pts = [
            (base, 0.0048),
            (base + dir_v * 0.145, 0.0042),
            (base + dir_v * 0.150, 0.0028),
            (base + dir_v * 0.315, 0.0024),
            (base + dir_v * 0.325, 0.0052),
        ]
        add_swept_tube(bm, pts, segs=8, mat_idx=4)

    return finalize_mesh_clean("prop_tv_tabung_1996", bm, mats)


def setup_studio_render(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 28
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 800
    scene.render.resolution_y = 600
    scene.view_settings.view_transform = "Standard"
    w = scene.world or bpy.data.worlds.new("StudioWorld")
    scene.world = w
    if bpy.app.version < (5, 0, 0):
        w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = kl.hex_to_linear("#DCE0E2")
        bg.inputs[1].default_value = 1.05
    for name, loc, energy in [
        ("Key", (-1.8, -2.2, 2.4), 115.0),
        ("Fill", (2.0, -1.6, 1.6), 52.0),
        ("Rim", (0.2, 2.2, 1.8), 45.0),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = 1.8
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector((0, 0, 0.30)) - Vector(loc)).to_track_quat("-Z", "Y")
        scene.collection.objects.link(lo)
    cam_d = bpy.data.cameras.new("VerifyCam")
    cam = bpy.data.objects.new("VerifyCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def main():
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(PREV_DIR)

    kl.reset_scene()
    tv = build_tv_tabung_1996()
    print("\n=== PROP TV TABUNG 1996 VALIDATION ===")
    validate_obj(tv, max_tris=2500)

    bake_single_pbr(tv, "prop_tv_tabung_1996", res=1024, samples=18)

    glb_path = os.path.join(MESH_DIR, "prop_tv_tabung_1996_high.glb")
    kl.select_only(tv)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"Exported GLB -> {glb_path}")

    # 3/4 Hero Preview Render
    cam = setup_studio_render(bpy.context.scene)
    cam.location = Vector((1.05, -1.35, 0.82))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector((0.0, 0.0, 0.36)) - cam.location).to_track_quat("-Z", "Y")
    cam.data.lens = 50.0
    prev_path = os.path.join(PREV_DIR, "01_hero_34.png")
    bpy.context.scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered hero preview -> {prev_path}")


if __name__ == "__main__":
    main()
