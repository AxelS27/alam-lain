"""Desa Jagad Liya (1996) — Modular Cemetery Gate & Fresh Liang Lahat 3D Kit.

Builds, validates, Cycles-bakes matte 1996 PBR textures, renders multi-angle
verification previews, and exports TWO pivot-safe GLB assets:

1. build/meshes/gerbang_makam_modular_1996.glb
   - gerbang_makam_frame   (pivot: 0.00, 0.00, 0.00 studs; clear inner opening X = -5.82..+5.82 = 11.64 studs)
   - gerbang_makam_leaf_L  (pivot: -5.80, 0.00, 0.00 studs; closed along +X, width 5.74 studs -> X = -5.80..-0.06)
   - gerbang_makam_leaf_R  (pivot: +5.80, 0.00, 0.00 studs; closed along -X, width 5.74 studs -> X = +0.06..+5.80)
   - gerbang_makam_gembok  (pivot: 0.00, 0.00, 4.10 studs; rusted chain loop + aged padlock around center stiles)

2. build/meshes/liang_lahat_1996.glb
   - liang_lahat_pit       (pivot: 0.00, 0.00, 0.00 studs; rim at Z = 0, sunken cavity ~3.6 x 7.2 x 4.0 studs below Z = 0,
                            outer wall thickness 0.45 studs, stepped ceruk liang lahat side shelf + 5 kamboja roots)
   - liang_lahat_gundukan  (pivot: 0.00, 0.00, 0.00 studs; clumpy wet earth mounds at X = +-2.95 over weathered tikar pandan
                            edge + stack of 5 rough-cut teak papan penutup liang boards)
   - liang_lahat_cangkul   (pivot: -2.85, -1.35, 1.15 studs; 1996 Javanese steel cangkul w/ mud collar & 4.2-stud handle)

Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD). Front = -Y, Up = +Z.
Exported with export_apply=False so all hinge/prop pivots are preserved in Roblox Studio.

Run headless (only when live Blender GUI is not open):
  "D:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background --python scripts/blender/pieces/makam_modular_1996.py
"""

import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(os.path.dirname(BLENDER_DIR))
if BLENDER_DIR not in sys.path:
    sys.path.insert(0, BLENDER_DIR)

import kit_lib as kl

STUD = kl.STUD
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "makam_modular_1996")
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
RENDER_DIR = os.path.join(ROOT_DIR, "build", "renders")


# ===========================================================================
# Scene & World-Space BMesh Geometry Primitives (coordinates in Roblox studs)
# ===========================================================================
def reset_scene_clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def _assign_mat(verts, mat_index):
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index


def add_box(bm, size_s, center_s, rot_euler=(0.0, 0.0, 0.0), bevel_s=0.0, mat_index=0, segs=1):
    sx, sy, sz = (v * STUD for v in size_s)
    cx, cy, cz = (v * STUD for v in center_s)
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    for v in verts:
        v.co = (rot_m @ Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))) + Vector((cx, cy, cz))
    edges = list({e for v in verts for e in v.link_edges})
    _assign_mat(verts, mat_index)
    if bevel_s > 0.0:
        bev = bmesh.ops.bevel(
            bm,
            geom=edges,
            offset=bevel_s * STUD,
            segments=segs,
            affect="EDGES",
            clamp_overlap=True,
        )
        for bf in bev.get("faces", []):
            bf.material_index = mat_index
        return list({v for f in bev.get("faces", []) for v in f.verts})
    return verts


def add_beam(bm, p1_s, p2_s, w_s, h_s, mat_index=0, bevel_s=0.0):
    v1 = Vector(p1_s) * STUD
    v2 = Vector(p2_s) * STUD
    diff = v2 - v1
    length = diff.length
    if length < 1e-5:
        return
    mid = (v1 + v2) * 0.5
    rot_m = diff.normalized().to_track_quat("Z", "Y").to_matrix()
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    for v in verts:
        v.co = (rot_m @ Vector((v.co.x * w_s * STUD, v.co.y * h_s * STUD, v.co.z * length))) + mid
    edges = list({e for v in verts for e in v.link_edges})
    _assign_mat(verts, mat_index)
    if bevel_s > 0.0:
        bev = bmesh.ops.bevel(
            bm, geom=edges, offset=bevel_s * STUD, segments=1, affect="EDGES", clamp_overlap=True
        )
        for bf in bev.get("faces", []):
            bf.material_index = mat_index


def add_cone(bm, r1_s, r2_s, h_s, center_s, segs=12, rot_euler=(0.0, 0.0, 0.0), mat_index=0):
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r1_s * STUD,
        radius2=r2_s * STUD,
        depth=h_s * STUD,
    )
    verts = ret["verts"]
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center_s) * STUD
    for v in verts:
        v.co = (rot_m @ v.co) + c
    _assign_mat(verts, mat_index)
    return verts


def add_torus(bm, center_s, maj_r, min_r, maj_segs=14, min_segs=6, rot_euler=(0.0, 0.0, 0.0),
              scale_xyz=(1.0, 1.0, 1.0), mat_index=0):
    c = Vector(center_s) * STUD
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    R = maj_r * STUD
    r = min_r * STUD
    sx, sy, sz = scale_xyz
    rings = []
    for i in range(maj_segs):
        th = 2.0 * math.pi * i / maj_segs
        ct, st = math.cos(th), math.sin(th)
        ring = []
        for j in range(min_segs):
            ph = 2.0 * math.pi * j / min_segs
            cp, sp = math.cos(ph), math.sin(ph)
            p = Vector((((R + r * cp) * ct) * sx, ((R + r * cp) * st) * sy, (r * sp) * sz))
            ring.append(bm.verts.new((rot_m @ p) + c))
        rings.append(ring)
    for i in range(maj_segs):
        ni = (i + 1) % maj_segs
        for j in range(min_segs):
            nj = (j + 1) % min_segs
            f = bm.faces.new([rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]])
            f.material_index = mat_index


def add_tube_sweep(bm, pts_s, radii_s, segs=8, cap_ends=True, mat_index=0):
    """Build a watertight swept circular tube along a 3D polyline (world studs)."""
    pts = [Vector(p) * STUD for p in pts_s]
    if isinstance(radii_s, (int, float)):
        rads = [radii_s * STUD] * len(pts)
    else:
        rads = [r * STUD for r in radii_s]

    n = len(pts)
    if n < 2:
        return
    tangents = []
    for i in range(n):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = (pts[i] - pts[i - 1]).normalized() + (pts[i + 1] - pts[i]).normalized()
        tangents.append(t.normalized())

    t0 = tangents[0]
    ref = Vector((1.0, 0.0, 0.0)) if abs(t0.x) < 0.85 else Vector((0.0, 1.0, 0.0))
    u = t0.cross(ref).normalized()
    v = t0.cross(u).normalized()

    rings = []
    for i in range(n):
        if i > 0:
            axis = tangents[i - 1].cross(tangents[i])
            if axis.length > 1e-6:
                ang = tangents[i - 1].angle(tangents[i])
                rm = Matrix.Rotation(ang, 3, axis.normalized())
                u = (rm @ u).normalized()
                v = tangents[i].cross(u).normalized()
        ring = []
        r = rads[i]
        for s in range(segs):
            th = 2.0 * math.pi * s / segs
            pos = pts[i] + (u * math.cos(th) + v * math.sin(th)) * r
            ring.append(bm.verts.new(pos))
        rings.append(ring)

    faces = []
    for i in range(n - 1):
        for s in range(segs):
            ns = (s + 1) % segs
            faces.append(bm.faces.new([rings[i][s], rings[i][ns], rings[i + 1][ns], rings[i + 1][s]]))
    if cap_ends:
        faces.append(bm.faces.new(list(reversed(rings[0]))))
        faces.append(bm.faces.new(rings[-1]))
    for f in faces:
        f.material_index = mat_index


def add_spear_finial(bm, base_center_s, base_w_s, neck_h_s, tip_h_s, mat_index=0):
    """Forged 4-sided diamond wrought-iron cemetery spearhead tip (watertight closed solid)."""
    cx, cy, cz = (v * STUD for v in base_center_s)
    hw_neck = base_w_s * 0.30 * STUD
    hw_flare = base_w_s * 0.48 * STUD
    hy_flare = base_w_s * 0.38 * STUD
    z0 = cz
    z1 = cz + neck_h_s * STUD
    z2 = z1 + tip_h_s * 0.35 * STUD
    z3 = z1 + tip_h_s * STUD

    r0 = [
        bm.verts.new((cx - hw_neck, cy - hw_neck, z0)),
        bm.verts.new((cx + hw_neck, cy - hw_neck, z0)),
        bm.verts.new((cx + hw_neck, cy + hw_neck, z0)),
        bm.verts.new((cx - hw_neck, cy + hw_neck, z0)),
    ]
    r1 = [
        bm.verts.new((cx - hw_neck, cy - hw_neck, z1)),
        bm.verts.new((cx + hw_neck, cy - hw_neck, z1)),
        bm.verts.new((cx + hw_neck, cy + hw_neck, z1)),
        bm.verts.new((cx - hw_neck, cy + hw_neck, z1)),
    ]
    r2 = [
        bm.verts.new((cx - hw_flare, cy - hy_flare, z2)),
        bm.verts.new((cx + hw_flare, cy - hy_flare, z2)),
        bm.verts.new((cx + hw_flare, cy + hy_flare, z2)),
        bm.verts.new((cx - hw_flare, cy + hy_flare, z2)),
    ]
    apex = bm.verts.new((cx, cy, z3))

    faces = [bm.faces.new(list(reversed(r0)))]
    for i in range(4):
        ni = (i + 1) % 4
        faces.append(bm.faces.new([r0[i], r0[ni], r1[ni], r1[i]]))
        faces.append(bm.faces.new([r1[i], r1[ni], r2[ni], r2[i]]))
        faces.append(bm.faces.new([r2[i], r2[ni], apex]))
    for f in faces:
        f.material_index = mat_index


def make_obj_with_world_pivot(name, bm, materials, pivot_world_s=(0.0, 0.0, 0.0)):
    """Convert a world-space BMesh into a Blender Object whose local origin sits at pivot_world_s."""
    piv_m = Vector(pivot_world_s) * STUD
    for v in bm.verts:
        v.co -= piv_m
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = piv_m
    for m in materials:
        obj.data.materials.append(m)
    return obj


def smart_unwrap_multi(objs, angle_deg=58.0, margin=0.012):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(
        angle_limit=math.radians(angle_deg),
        island_margin=margin,
        scale_to_bounds=False,
    )
    bpy.ops.object.mode_set(mode="OBJECT")


# ===========================================================================
# Automated Topology, Outward-Normal, Budget & Coplanar Z-Fighting Audit
# ===========================================================================
def audit_coplanar_overlaps(objs, plane_eps_m=0.0035, min_overlap_m=0.005):
    """Detect same-facing coplanar overlapping polygons across all objects in world space."""
    polys = []
    for o in objs:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        for p in o.data.polygons:
            if p.area < 1e-7:
                continue
            wn = (nm @ p.normal).normalized()
            wverts = [mw @ o.data.vertices[vi].co for vi in p.vertices]
            d = wn.dot(wverts[0])
            mn = Vector((min(v.x for v in wverts), min(v.y for v in wverts), min(v.z for v in wverts)))
            mx = Vector((max(v.x for v in wverts), max(v.y for v in wverts), max(v.z for v in wverts)))
            polys.append((o.name, p.index, wn, d, mn, mx, wverts))

    overlaps = 0
    n = len(polys)
    for i in range(n):
        on1, pi1, wn1, d1, mn1, mx1, wv1 = polys[i]
        # Project axis to drop (largest normal component)
        ax = 0 if (abs(wn1.x) >= abs(wn1.y) and abs(wn1.x) >= abs(wn1.z)) else (1 if abs(wn1.y) >= abs(wn1.z) else 2)
        u_ax, v_ax = ((1, 2) if ax == 0 else ((0, 2) if ax == 1 else (0, 1)))
        for j in range(i + 1, n):
            on2, pi2, wn2, d2, mn2, mx2, wv2 = polys[j]
            if on1 == on2:
                # Connected faces in the same mesh sharing an edge on the same plane are adjacent quads, not Z-fighting
                continue
            if wn1.dot(wn2) < 0.996:
                continue
            if abs(d1 - d2) > plane_eps_m:
                continue
            du = min(mx1[u_ax], mx2[u_ax]) - max(mn1[u_ax], mn2[u_ax])
            dv = min(mx1[v_ax], mx2[v_ax]) - max(mn1[v_ax], mn2[v_ax])
            if du > min_overlap_m and dv > min_overlap_m:
                overlaps += 1
    return overlaps


def validate_objects(objs, max_total_tris):
    results = []
    total_tris = 0
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

        # Guarantee every closed connected island has positive signed volume
        seen_f = set()
        for f0 in bm.faces:
            if f0 in seen_f:
                continue
            comp = []
            stack = [f0]
            seen_f.add(f0)
            while stack:
                cf = stack.pop()
                comp.append(cf)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf not in seen_f:
                            seen_f.add(nf)
                            stack.append(nf)
            isl_vol = 0.0
            for cf in comp:
                vs = cf.verts
                v0 = vs[0].co
                for k in range(1, len(vs) - 1):
                    isl_vol += v0.dot(vs[k].co.cross(vs[k + 1].co)) / 6.0
            if isl_vol < 0.0:
                bmesh.ops.reverse_faces(bm, faces=comp)

        nm = len([e for e in bm.edges if not e.is_manifold])
        tris = sum(len(f.verts) - 2 for f in bm.faces)
        isl, inv = kl._count_inverted_islands(bm)
        vol = bm.calc_volume(signed=True)
        has_uv = len(o.data.uv_layers) > 0
        bm.to_mesh(o.data)
        bm.free()

        # Compute world bounding box in studs
        w_corners = [o.matrix_world @ Vector(c) for c in o.bound_box]
        w_min = [round(min(c[k] for c in w_corners) / STUD, 3) for k in range(3)]
        w_max = [round(max(c[k] for c in w_corners) / STUD, 3) for k in range(3)]
        dims = [round(d / STUD, 3) for d in o.dimensions]
        piv_s = [round(v / STUD, 3) for v in o.location]
        piv_m = [round(v, 5) for v in o.location]
        bbox_center_s = [round((w_min[k] + w_max[k]) * 0.5, 3) for k in range(3)]

        if nm != 0 or inv != 0 or vol <= 0 or not has_uv or any(s <= 0 for s in o.scale):
            raise ValueError(
                f"[{o.name}] FAILED validation: nm={nm} inv={inv} vol={vol:.5f} uv={has_uv} scale={list(o.scale)}"
            )

        total_tris += tris
        info = {
            "name": o.name,
            "triangles": tris,
            "islands": isl,
            "invertedIslands": inv,
            "nonManifoldEdges": nm,
            "signedVolumeM3": round(vol, 5),
            "dimensionsStuds": dims,
            "pivotStuds": piv_s,
            "pivotMeters": piv_m,
            "worldBoundsMinStuds": w_min,
            "worldBoundsMaxStuds": w_max,
            "worldBBoxCenterStuds": bbox_center_s,
        }
        results.append(info)
        print(
            f"  [OK] {o.name:24s} tris={tris:4d} isl={isl:2d} nm={nm} inv={inv} "
            f"pivot={piv_s} dims={dims}"
        )

    coplanar = audit_coplanar_overlaps(objs)
    print(f"  [AUDIT] Cross-object coplanar overlaps = {coplanar} | Total tris = {total_tris} / {max_total_tris}")
    if coplanar != 0:
        raise ValueError(f"Detected {coplanar} cross-object coplanar Z-fighting overlaps!")
    if total_tris > max_total_tris:
        raise ValueError(f"Combined triangles {total_tris} exceeds budget {max_total_tris}!")
    return total_tris, results


# ===========================================================================
# Grounded 1996 Rural Central Java Matte PBR Materials (World-Space Position!)
# ===========================================================================
def _wire_local_ao(nt, col_sock, ao_dist_m=0.25, ao_strength=0.44, tint_hex="#36413A"):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.only_local = True  # Critical: movable leaves/gembok/cangkul never cast baked scars on neighbors!
    ao.inputs["Distance"].default_value = ao_dist_m

    mx_tint = nt.nodes.new("ShaderNodeMix")
    mx_tint.data_type = "RGBA"
    mx_tint.blend_type = "MIX"
    mx_tint.inputs[6].default_value = kl.hex_to_linear(tint_hex)
    mx_tint.inputs[7].default_value = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao.outputs["AO"], mx_tint.inputs[0])

    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = ao_strength
    nt.links.new(col_sock, mx.inputs[6])
    nt.links.new(mx_tint.outputs[2], mx.inputs[7])
    return mx.outputs[2]


def make_mossy_concrete_mat(name):
    """Weathered 1996 cemetery concrete pillars & capstones (#7B7E79 family + damp moss)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])

    n_macro = nt.nodes.new("ShaderNodeTexNoise")
    n_macro.inputs["Scale"].default_value = 2.4
    n_macro.inputs["Detail"].default_value = 7.0
    n_macro.inputs["Roughness"].default_value = 0.68
    nt.links.new(geom.outputs["Position"], n_macro.inputs["Vector"])

    n_grit = nt.nodes.new("ShaderNodeTexNoise")
    n_grit.inputs["Scale"].default_value = 18.0
    n_grit.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], n_grit.inputs["Vector"])

    rc_stone = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc_stone.color_ramp, [
        (0.18, kl.hex_to_linear("#565A54")),
        (0.55, kl.hex_to_linear("#767A74")),
        (0.86, kl.hex_to_linear("#8C8F89")),
    ])
    nt.links.new(n_macro.outputs["Fac"], rc_stone.inputs["Fac"])

    # Vertical rainwater streak moss + upward-ledge moss + low-Z base dampness
    mp_st = nt.nodes.new("ShaderNodeMapping")
    mp_st.inputs["Scale"].default_value = (1.8, 1.8, 0.42)
    nt.links.new(geom.outputs["Position"], mp_st.inputs["Vector"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 3.1
    n_moss.inputs["Detail"].default_value = 8.0
    n_moss.inputs["Roughness"].default_value = 0.74
    n_moss.inputs["Distortion"].default_value = 0.30
    nt.links.new(mp_st.outputs["Vector"], n_moss.inputs["Vector"])

    z_mr = nt.nodes.new("ShaderNodeMapRange")
    z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = 0.0
    z_mr.inputs["From Max"].default_value = 9.5 * STUD
    z_mr.inputs["To Min"].default_value = 1.12
    z_mr.inputs["To Max"].default_value = 0.42
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

    up_mr = nt.nodes.new("ShaderNodeMapRange")
    up_mr.clamp = True
    up_mr.inputs["From Min"].default_value = 0.25
    up_mr.inputs["From Max"].default_value = 0.90
    up_mr.inputs["To Min"].default_value = 0.76
    up_mr.inputs["To Max"].default_value = 1.32
    nt.links.new(sep_n.outputs["Z"], up_mr.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(z_mr.outputs["Result"], m1.inputs[0])
    nt.links.new(up_mr.outputs["Result"], m1.inputs[1])

    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(n_moss.outputs["Fac"], m2.inputs[1])

    rm_mask = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_mask.color_ramp, [
        (0.24, (0.0, 0.0, 0.0, 1.0)),
        (0.50, (0.86, 0.86, 0.86, 1.0)),
    ])
    nt.links.new(m2.outputs["Value"], rm_mask.inputs["Fac"])

    rc_moss = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc_moss.color_ramp, [
        (0.22, kl.hex_to_linear("#33442C")),
        (0.76, kl.hex_to_linear("#4D6141")),
    ])
    nt.links.new(n_grit.outputs["Fac"], rc_moss.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(rm_mask.outputs["Color"], mx.inputs[0])
    nt.links.new(rc_stone.outputs["Color"], mx.inputs[6])
    nt.links.new(rc_moss.outputs["Color"], mx.inputs[7])

    nt.links.new(_wire_local_ao(nt, mx.outputs[2], 0.32, 0.48), bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["To Min"].default_value = 0.89
    mr.inputs["To Max"].default_value = 0.96
    nt.links.new(n_grit.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.26
    bmp.inputs["Distance"].default_value = 0.016
    nt.links.new(n_grit.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_mossy_brick_mat(name):
    """Weathered old Javanese red-brown brick (#6B4435 family) with recessed dark mortar & low moss."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.93
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    # Project X+Z along wall faces so brick courses run horizontally on both front/back & end caps
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#6E4637")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#58372B")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#4E5049")
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.012
    brick.inputs["Mortar Smooth"].default_value = 0.15
    brick.inputs["Bias"].default_value = -0.15
    brick.inputs["Brick Width"].default_value = 0.24
    brick.inputs["Row Height"].default_value = 0.105
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 3.4
    n_moss.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], n_moss.inputs["Vector"])

    z_mr = nt.nodes.new("ShaderNodeMapRange")
    z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = 0.10
    z_mr.inputs["From Max"].default_value = 4.8 * STUD
    z_mr.inputs["To Min"].default_value = 0.95
    z_mr.inputs["To Max"].default_value = 0.35
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

    mul_m = nt.nodes.new("ShaderNodeMath")
    mul_m.operation = "MULTIPLY"
    nt.links.new(n_moss.outputs["Fac"], mul_m.inputs[0])
    nt.links.new(z_mr.outputs["Result"], mul_m.inputs[1])

    cr_m = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(cr_m.color_ramp, [(0.34, (0, 0, 0, 1)), (0.58, (0.78, 0.78, 0.78, 1))])
    nt.links.new(mul_m.outputs["Value"], cr_m.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[7].default_value = kl.hex_to_linear("#46563F")
    nt.links.new(cr_m.outputs["Color"], mx.inputs[0])
    nt.links.new(brick.outputs["Color"], mx.inputs[6])

    nt.links.new(_wire_local_ao(nt, mx.outputs[2], 0.25, 0.42), bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.32
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(brick.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_wrought_iron_mat(name, metallic=0.22, rust_bias=0.50):
    """Rusted wrought-iron cemetery bars & chain links (matte dark iron + vertical flaky brown rust)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.8, 2.8, 0.85)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])

    n_rust = nt.nodes.new("ShaderNodeTexNoise")
    n_rust.inputs["Scale"].default_value = 4.2
    n_rust.inputs["Detail"].default_value = 8.0
    n_rust.inputs["Roughness"].default_value = 0.72
    nt.links.new(mp.outputs["Vector"], n_rust.inputs["Vector"])

    n_fine = nt.nodes.new("ShaderNodeTexNoise")
    n_fine.inputs["Scale"].default_value = 26.0
    n_fine.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], n_fine.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.18, kl.hex_to_linear("#2E2926")),
        (max(0.22, rust_bias - 0.08), kl.hex_to_linear("#43352D")),
        (min(0.82, rust_bias + 0.14), kl.hex_to_linear("#6B4836")),
        (0.92, kl.hex_to_linear("#7F553E")),
    ])
    nt.links.new(n_rust.outputs["Fac"], rc.inputs["Fac"])
    nt.links.new(_wire_local_ao(nt, rc.outputs["Color"], 0.14, 0.42, "#241E1B"), bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = 0.20
    mr.inputs["From Max"].default_value = 0.85
    mr.inputs["To Min"].default_value = 0.74
    mr.inputs["To Max"].default_value = 0.91
    nt.links.new(n_rust.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22
    bmp.inputs["Distance"].default_value = 0.010
    nt.links.new(n_fine.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_tarnished_brass_mat(name):
    """Weathered 1990s tarnished brass padlock body."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.38
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 24.0
    n.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], n.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.22, kl.hex_to_linear("#4B3E28")),
        (0.58, kl.hex_to_linear("#76613C")),
        (0.86, kl.hex_to_linear("#91784B")),
    ])
    nt.links.new(n.outputs["Fac"], rc.inputs["Fac"])
    nt.links.new(_wire_local_ao(nt, rc.outputs["Color"], 0.08, 0.38, "#2A2216"), bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["To Min"].default_value = 0.66
    mr.inputs["To Max"].default_value = 0.84
    nt.links.new(n.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def make_layered_javanese_clay_mat(name):
    """Stratified damp Central Javanese laterite clay & dark wet subsoil along pit depth Z (-4.0..0.0 studs)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    # Coarse 3D soil clod noise + horizontal sedimentary strata wave
    n_clod = nt.nodes.new("ShaderNodeTexNoise")
    n_clod.inputs["Scale"].default_value = 4.6
    n_clod.inputs["Detail"].default_value = 8.0
    n_clod.inputs["Roughness"].default_value = 0.72
    nt.links.new(geom.outputs["Position"], n_clod.inputs["Vector"])

    n_crumb = nt.nodes.new("ShaderNodeTexNoise")
    n_crumb.inputs["Scale"].default_value = 26.0
    n_crumb.inputs["Detail"].default_value = 7.0
    nt.links.new(geom.outputs["Position"], n_crumb.inputs["Vector"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 20.0
    nt.links.new(geom.outputs["Position"], vor.inputs["Vector"])

    # Normalized depth factor: Z = +0.10*STUD (1.0 topsoil rim) -> Z = -4.0*STUD (0.0 deep wet subsoil)
    z_norm = nt.nodes.new("ShaderNodeMapRange")
    z_norm.clamp = True
    z_norm.inputs["From Min"].default_value = -4.05 * STUD
    z_norm.inputs["From Max"].default_value = 0.12 * STUD
    z_norm.inputs["To Min"].default_value = 0.0
    z_norm.inputs["To Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], z_norm.inputs["Value"])

    # Perturb strata height slightly with clod noise so soil horizons undulate naturally
    strata_shift = nt.nodes.new("ShaderNodeMath")
    strata_shift.operation = "MULTIPLY_ADD"
    strata_shift.inputs[1].default_value = 0.22
    nt.links.new(n_clod.outputs["Fac"], strata_shift.inputs[0])
    nt.links.new(z_norm.outputs["Result"], strata_shift.inputs[2])

    rc_soil = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc_soil.color_ramp, [
        (0.08, kl.hex_to_linear("#271E17")),  # Deep damp subsoil floor & ceruk
        (0.32, kl.hex_to_linear("#3B291F")),  # Lower moist clay-loam
        (0.58, kl.hex_to_linear("#5F3F2D")),  # Mid Javanese red-brown laterite clay band
        (0.78, kl.hex_to_linear("#4E3728")),  # Upper subsoil
        (0.96, kl.hex_to_linear("#3E3529")),  # Dark humid humus rim
    ])
    nt.links.new(strata_shift.outputs["Value"], rc_soil.inputs["Fac"])

    # Modulate with fine soil crumb variation
    mx_crumb = nt.nodes.new("ShaderNodeMix")
    mx_crumb.data_type = "RGBA"
    mx_crumb.blend_type = "MULTIPLY"
    mx_crumb.inputs[0].default_value = 0.22
    nt.links.new(rc_soil.outputs["Color"], mx_crumb.inputs[6])
    nt.links.new(n_crumb.outputs["Color"], mx_crumb.inputs[7])

    nt.links.new(_wire_local_ao(nt, mx_crumb.outputs[2], 0.36, 0.50, "#1E1915"), bsdf.inputs["Base Color"])

    # Deeper wet subsoil slightly lower roughness (0.80) vs upper matte soil (0.95)
    mr_rgh = nt.nodes.new("ShaderNodeMapRange")
    mr_rgh.clamp = True
    mr_rgh.inputs["From Min"].default_value = 0.0
    mr_rgh.inputs["From Max"].default_value = 1.0
    mr_rgh.inputs["To Min"].default_value = 0.80
    mr_rgh.inputs["To Max"].default_value = 0.95
    nt.links.new(z_norm.outputs["Result"], mr_rgh.inputs["Value"])
    nt.links.new(mr_rgh.outputs["Result"], bsdf.inputs["Roughness"])

    mb = nt.nodes.new("ShaderNodeMath")
    mb.operation = "MULTIPLY_ADD"
    mb.inputs[1].default_value = 0.65
    nt.links.new(n_crumb.outputs["Fac"], mb.inputs[0])
    nt.links.new(vor.outputs["Distance"], mb.inputs[2])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.36
    bmp.inputs["Distance"].default_value = 0.016
    nt.links.new(mb.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_fresh_mound_earth_mat(name):
    """Freshly excavated wet clumpy earth mounds (rich brown-clay clods + damp humus)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 6.5
    n1.inputs["Detail"].default_value = 8.0
    n1.inputs["Roughness"].default_value = 0.74
    nt.links.new(geom.outputs["Position"], n1.inputs["Vector"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 24.0
    nt.links.new(geom.outputs["Position"], vor.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.18, kl.hex_to_linear("#2F2219")),
        (0.48, kl.hex_to_linear("#4B3426")),
        (0.76, kl.hex_to_linear("#624331")),
        (0.92, kl.hex_to_linear("#704E3A")),
    ])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])
    nt.links.new(_wire_local_ao(nt, rc.outputs["Color"], 0.24, 0.48, "#211812"), bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["To Min"].default_value = 0.84
    mr.inputs["To Max"].default_value = 0.95
    nt.links.new(n1.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.38
    bmp.inputs["Distance"].default_value = 0.015
    nt.links.new(vor.outputs["Distance"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_root_bark_mat(name):
    """Pale gnarled kamboja root tendrils protruding from dark soil walls."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.90
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 18.0
    n.inputs["Detail"].default_value = 7.0
    nt.links.new(geom.outputs["Position"], n.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.20, kl.hex_to_linear("#5E5342")),
        (0.58, kl.hex_to_linear("#83765F")),
        (0.88, kl.hex_to_linear("#9C8E74")),
    ])
    nt.links.new(n.outputs["Fac"], rc.inputs["Fac"])
    nt.links.new(_wire_local_ao(nt, rc.outputs["Color"], 0.12, 0.36, "#2E261E"), bsdf.inputs["Base Color"])
    return mat


def make_tikar_pandan_mat(name):
    """Weathered woven tikar pandan mat with 45-deg pandan strip cross-weave & mud-stained inner edge."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.91
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])

    w1 = nt.nodes.new("ShaderNodeTexWave")
    w1.wave_type = "BANDS"
    w1.bands_direction = "X"
    w1.inputs["Scale"].default_value = 28.0
    w1.inputs["Distortion"].default_value = 0.35
    nt.links.new(mp.outputs["Vector"], w1.inputs["Vector"])

    w2 = nt.nodes.new("ShaderNodeTexWave")
    w2.wave_type = "BANDS"
    w2.bands_direction = "Y"
    w2.inputs["Scale"].default_value = 28.0
    w2.inputs["Distortion"].default_value = 0.35
    nt.links.new(mp.outputs["Vector"], w2.inputs["Vector"])

    mxw = nt.nodes.new("ShaderNodeMath")
    mxw.operation = "MULTIPLY"
    nt.links.new(w1.outputs["Fac"], mxw.inputs[0])
    nt.links.new(w2.outputs["Fac"], mxw.inputs[1])

    rc_weave = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc_weave.color_ramp, [
        (0.15, kl.hex_to_linear("#5B4E35")),
        (0.55, kl.hex_to_linear("#7F6E4C")),
        (0.86, kl.hex_to_linear("#96845E")),
    ])
    nt.links.new(mxw.outputs["Value"], rc_weave.inputs["Fac"])

    # Damp soil stain patches on tikar
    n_dirt = nt.nodes.new("ShaderNodeTexNoise")
    n_dirt.inputs["Scale"].default_value = 3.6
    n_dirt.inputs["Detail"].default_value = 6.0
    nt.links.new(geom.outputs["Position"], n_dirt.inputs["Vector"])

    cr_d = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(cr_d.color_ramp, [(0.48, (0, 0, 0, 1)), (0.76, (0.65, 0.65, 0.65, 1))])
    nt.links.new(n_dirt.outputs["Fac"], cr_d.inputs["Fac"])

    mx_d = nt.nodes.new("ShaderNodeMix")
    mx_d.data_type = "RGBA"
    mx_d.inputs[7].default_value = kl.hex_to_linear("#483728")
    nt.links.new(cr_d.outputs["Color"], mx_d.inputs[0])
    nt.links.new(rc_weave.outputs["Color"], mx_d.inputs[6])

    nt.links.new(_wire_local_ao(nt, mx_d.outputs[2], 0.16, 0.42, "#2A2218"), bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.28
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(mxw.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_teak_wood_mat(name, hi_hex="#6E563E", mid_hex="#523F2D", lo_hex="#392B1E", rough=0.89):
    """Rough-sawn Central Javanese teak boards & worn hardwood cangkul handle."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.4, 11.0, 2.8)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 4.2
    n.inputs["Detail"].default_value = 8.0
    n.inputs["Distortion"].default_value = 0.75
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.18, kl.hex_to_linear(lo_hex)),
        (0.54, kl.hex_to_linear(mid_hex)),
        (0.86, kl.hex_to_linear(hi_hex)),
    ])
    nt.links.new(n.outputs["Fac"], rc.inputs["Fac"])
    nt.links.new(_wire_local_ao(nt, rc.outputs["Color"], 0.14, 0.42, "#241B13"), bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.20
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(n.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_cangkul_steel_mat(name, mud_top_z_studs=1.45):
    """Weathered forged steel cangkul blade & collar with red-clay mud caked near the embedded edge."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 18.0
    n.inputs["Detail"].default_value = 7.0
    nt.links.new(geom.outputs["Position"], n.inputs["Vector"])

    rc_steel = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc_steel.color_ramp, [
        (0.20, kl.hex_to_linear("#353738")),
        (0.58, kl.hex_to_linear("#4F5253")),
        (0.88, kl.hex_to_linear("#686B6B")),
    ])
    nt.links.new(n.outputs["Fac"], rc_steel.inputs["Fac"])

    # Mud caking mask stronger toward the buried cutting edge
    z_mr = nt.nodes.new("ShaderNodeMapRange")
    z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = (mud_top_z_studs - 0.55) * STUD
    z_mr.inputs["From Max"].default_value = (mud_top_z_studs + 0.25) * STUD
    z_mr.inputs["To Min"].default_value = 0.92
    z_mr.inputs["To Max"].default_value = 0.12
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

    mul_m = nt.nodes.new("ShaderNodeMath")
    mul_m.operation = "MULTIPLY"
    nt.links.new(z_mr.outputs["Result"], mul_m.inputs[0])
    nt.links.new(n.outputs["Fac"], mul_m.inputs[1])

    cr_mud = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(cr_mud.color_ramp, [(0.18, (0, 0, 0, 1)), (0.42, (0.88, 0.88, 0.88, 1))])
    nt.links.new(mul_m.outputs["Value"], cr_mud.inputs["Fac"])

    mx_col = nt.nodes.new("ShaderNodeMix")
    mx_col.data_type = "RGBA"
    mx_col.inputs[7].default_value = kl.hex_to_linear("#583B2A")
    nt.links.new(cr_mud.outputs["Color"], mx_col.inputs[0])
    nt.links.new(rc_steel.outputs["Color"], mx_col.inputs[6])
    nt.links.new(_wire_local_ao(nt, mx_col.outputs[2], 0.12, 0.40), bsdf.inputs["Base Color"])

    # Bare steel metallic ~0.26 / rough 0.68; mud-caked zone metallic 0.0 / rough 0.92
    mr_met = nt.nodes.new("ShaderNodeMapRange")
    mr_met.clamp = True
    mr_met.inputs["From Min"].default_value = 0.0
    mr_met.inputs["From Max"].default_value = 1.0
    mr_met.inputs["To Min"].default_value = 0.26
    mr_met.inputs["To Max"].default_value = 0.0
    nt.links.new(cr_mud.outputs["Color"], mr_met.inputs["Value"])
    nt.links.new(mr_met.outputs["Result"], bsdf.inputs["Metallic"])

    mr_rgh = nt.nodes.new("ShaderNodeMapRange")
    mr_rgh.clamp = True
    mr_rgh.inputs["From Min"].default_value = 0.0
    mr_rgh.inputs["From Max"].default_value = 1.0
    mr_rgh.inputs["To Min"].default_value = 0.68
    mr_rgh.inputs["To Max"].default_value = 0.93
    nt.links.new(cr_mud.outputs["Color"], mr_rgh.inputs["Value"])
    nt.links.new(mr_rgh.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.24
    bmp.inputs["Distance"].default_value = 0.010
    nt.links.new(n.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


# ===========================================================================
# Multi-Object Cycles PBR Baker & Pivot-Preserving GLB Exporter
# ===========================================================================
def bake_objects_pbr(objs, atlas_name, tex_size=1024, normal_strength=0.90):
    kl.ensure_dir(TEX_DIR)
    col_path = os.path.join(TEX_DIR, f"{atlas_name}_color.png")
    rgh_path = os.path.join(TEX_DIR, f"{atlas_name}_roughness.png")
    nrm_path = os.path.join(TEX_DIR, f"{atlas_name}_normal.png")
    met_path = os.path.join(TEX_DIR, f"{atlas_name}_metallic.png")

    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 12
    sc.cycles.use_denoising = False
    sc.render.bake.margin = max(6, tex_size // 128)
    sc.render.bake.use_clear = True
    sc.render.bake.use_pass_direct = False
    sc.render.bake.use_pass_indirect = False
    sc.render.bake.use_pass_color = True

    used_mats = []
    seen = set()
    for o in objs:
        for m in o.data.materials:
            if m and m.use_nodes and m not in seen:
                seen.add(m)
                used_mats.append(m)

    def _run_bake(btype, path, cs):
        img = bpy.data.images.new(f"tmp_{atlas_name}_{btype}", tex_size, tex_size, alpha=False)
        img.colorspace_settings.name = cs
        temp_nodes = []
        for m in used_mats:
            nt = m.node_tree
            tn = nt.nodes.new("ShaderNodeTexImage")
            tn.image = img
            for n in nt.nodes:
                n.select = False
            tn.select = True
            nt.nodes.active = tn
            temp_nodes.append((nt, tn))

        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.bake(type=btype)

        img.filepath_raw = path
        img.file_format = "PNG"
        img.save()
        for nt, tn in temp_nodes:
            nt.nodes.remove(tn)
        bpy.data.images.remove(img)

    print(f"  Baking {atlas_name} ({tex_size}x{tex_size} Color/Roughness/Normal/Metallic)...")
    _run_bake("DIFFUSE", col_path, "sRGB")
    _run_bake("ROUGHNESS", rgh_path, "Non-Color")
    _run_bake("NORMAL", nrm_path, "Non-Color")

    # Bake Metallic via EMIT pass so metal/non-metal separation embeds cleanly in glTF ORM
    saved_links = []
    temp_emits = []
    for m in used_mats:
        nt = m.node_tree
        out_n = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not out_n or not bsdf:
            continue
        surf_in = out_n.inputs["Surface"]
        prev_sock = surf_in.links[0].from_socket if surf_in.is_linked else None
        saved_links.append((nt, surf_in, prev_sock))
        emit = nt.nodes.new("ShaderNodeEmission")
        met_in = bsdf.inputs["Metallic"]
        if met_in.is_linked:
            nt.links.new(met_in.links[0].from_socket, emit.inputs["Color"])
        else:
            v = float(met_in.default_value)
            emit.inputs["Color"].default_value = (v, v, v, 1.0)
        nt.links.new(emit.outputs["Emission"], surf_in)
        temp_emits.append((nt, emit))

    _run_bake("EMIT", met_path, "Non-Color")

    for nt, surf_in, prev_sock in saved_links:
        for lk in list(surf_in.links):
            nt.links.remove(lk)
        if prev_sock is not None:
            nt.links.new(prev_sock, surf_in)
    for nt, emit in temp_emits:
        nt.nodes.remove(emit)

    # Bind single clean baked Principled BSDF material across all sub-meshes
    bmat = bpy.data.materials.new(f"Mat_{atlas_name}")
    bmat.use_nodes = True
    if hasattr(bmat, "use_backface_culling"):
        bmat.use_backface_culling = True
    nt = bmat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    ic = bpy.data.images.load(col_path, check_existing=False)
    ic.colorspace_settings.name = "sRGB"
    tc_n = nt.nodes.new("ShaderNodeTexImage")
    tc_n.image = ic
    nt.links.new(tc_n.outputs["Color"], bsdf.inputs["Base Color"])

    ir = bpy.data.images.load(rgh_path, check_existing=False)
    ir.colorspace_settings.name = "Non-Color"
    tr_n = nt.nodes.new("ShaderNodeTexImage")
    tr_n.image = ir
    nt.links.new(tr_n.outputs["Color"], bsdf.inputs["Roughness"])

    im = bpy.data.images.load(met_path, check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    tm_n = nt.nodes.new("ShaderNodeTexImage")
    tm_n.image = im
    nt.links.new(tm_n.outputs["Color"], bsdf.inputs["Metallic"])

    inrm = bpy.data.images.load(nrm_path, check_existing=False)
    inrm.colorspace_settings.name = "Non-Color"
    tn_n = nt.nodes.new("ShaderNodeTexImage")
    tn_n.image = inrm
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = normal_strength
    nt.links.new(tn_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(bmat)

    return {
        "color": col_path,
        "roughness": rgh_path,
        "normal": nrm_path,
        "metallic": met_path,
    }


def export_multi_glb(objs, out_path):
    kl.ensure_dir(os.path.dirname(out_path))
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,   # CRITICAL: Preserves hinge & prop pivots!
        export_yup=True,
        export_materials="EXPORT",
    )
    return os.path.getsize(out_path)


# ===========================================================================
# Verification Preview Renderer (Neutral Overcast Softbox)
# ===========================================================================
def render_preview_shots(objs, asset_slug, shots, add_ground=True, ground_hole_xy_s=None,
                         res_x=1120, res_y=800, samples=28):
    """Render list of shots: [(suffix, eye_studs, target_studs, lens_mm), ...]."""
    kl.ensure_dir(RENDER_DIR)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    enum_ids = [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items]
    sc.view_settings.view_transform = "AgX" if "AgX" in enum_ids else "Filmic"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.30

    world = bpy.data.worlds.get("_PreviewWorld") or bpy.data.worlds.new("_PreviewWorld")
    sc.world = world
    world.use_nodes = True
    wnt = world.node_tree
    wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    bg = wnt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = kl.hex_to_linear("#6A7A83")
    bg.inputs["Strength"].default_value = 1.05
    wnt.links.new(bg.outputs["Background"], wout.inputs["Surface"])

    tmp_objs = []
    if add_ground:
        bm_g = bmesh.new()
        R = 45.0
        if ground_hole_xy_s is not None:
            hx, hy = ground_hole_xy_s
            # 4 ground quads around the pit opening at Z = -0.008 studs so the sunken pit below Z=0 is unobscured!
            pts = [
                (-R, -R), (R, -R), (R, R), (-R, R),
                (-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy),
            ]
            vs = [bm_g.verts.new((x * STUD, y * STUD, -0.008 * STUD)) for x, y in pts]
            for q in [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
                bm_g.faces.new([vs[i] for i in q])
        else:
            vs = [bm_g.verts.new((x * STUD, y * STUD, -0.008 * STUD)) for x, y in [(-R, -R), (R, -R), (R, R), (-R, R)]]
            bm_g.faces.new(vs)
        gm_mesh = bpy.data.meshes.new("_PreviewGroundMesh")
        bm_g.to_mesh(gm_mesh)
        bm_g.free()
        gnd = bpy.data.objects.new("_PreviewGround", gm_mesh)
        bpy.context.collection.objects.link(gnd)
        gmat = kl.make_matte_material("_PreviewGroundMat", "#454A46", roughness=0.96, metallic=0.0)
        gnd.data.materials.append(gmat)
        tmp_objs.append(gnd)

    def _add_area(name, loc_s, tgt_s, energy, size_m, hex_col):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = size_m
        ld.color = kl.hex_to_linear(hex_col)[:3]
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = Vector(loc_s) * STUD
        d = (Vector(tgt_s) * STUD - lo.location).normalized()
        lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        tmp_objs.append(lo)

    _add_area("_Key", (-24.0, -28.0, 30.0), (0.0, 0.0, 2.0), 1900.0, 7.5, "#F6EAD8")
    _add_area("_Fill", (26.0, -18.0, 18.0), (0.0, 0.0, 1.0), 850.0, 8.5, "#C7D9E5")
    _add_area("_Rim", (6.0, 30.0, 24.0), (0.0, 0.0, 2.0), 1050.0, 6.5, "#DCE5EC")

    cam_d = bpy.data.cameras.new("_PreviewCam")
    cam_o = bpy.data.objects.new("_PreviewCam", cam_d)
    bpy.context.collection.objects.link(cam_o)
    sc.camera = cam_o
    tmp_objs.append(cam_o)

    rendered = []
    for suffix, eye_s, tgt_s, lens in shots:
        cam_d.type = "PERSP"
        cam_d.lens = lens
        cam_o.location = Vector(eye_s) * STUD
        look = (Vector(tgt_s) * STUD - cam_o.location).normalized()
        cam_o.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
        out_p = os.path.join(RENDER_DIR, f"{asset_slug}_{suffix}.png")
        sc.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        rendered.append(out_p)

    for to in tmp_objs:
        data = to.data
        bpy.data.objects.remove(to, do_unlink=True)
        if isinstance(data, bpy.types.Mesh):
            bpy.data.meshes.remove(data)
        elif isinstance(data, bpy.types.Light):
            bpy.data.lights.remove(data)
        elif isinstance(data, bpy.types.Camera):
            bpy.data.cameras.remove(data)
    return rendered


# ===========================================================================
# ASSET 1: gerbang_makam_modular_1996
# ===========================================================================
def _build_gate_leaf_bm(dir_sign: float):
    """Build one closed wrought-iron gate leaf in world studs.
    dir_sign = +1.0 for leaf_L (hinge at X = -5.80, extending +X by 5.74 studs to X = -0.06).
    dir_sign = -1.0 for leaf_R (hinge at X = +5.80, extending -X by 5.74 studs to X = +0.06).
    All u values stay strictly within [0.00, 5.74] so leaf width == 5.74 studs and center gap == 0.12 studs!
    """
    hinge_x = -5.80 if dir_sign > 0 else +5.80
    bm = bmesh.new()

    def wx(u):
        return hinge_x + dir_sign * u

    # 1. Two heavy cylindrical hinge collars (u in [0.00, 0.16], centered at u = 0.08)
    #    plus connecting forged hinge strap lugs into outer stile (u in [0.15, 0.22])
    for hz in (1.46, 6.96):
        add_cone(bm, 0.08, 0.08, 0.34, (wx(0.08), 0.0, hz), segs=10, mat_index=0)
        add_box(bm, (0.10, 0.11, 0.22), (wx(0.17), 0.0, hz), mat_index=0)

    # 2. Outer Hinge Stile (u in [0.20, 0.44], center u = 0.32, Y = 0.24)
    add_box(bm, (0.24, 0.24, 7.02), (wx(0.32), 0.0, 4.09), bevel_s=0.018, mat_index=0)
    add_spear_finial(bm, (wx(0.32), 0.0, 7.60), base_w_s=0.22, neck_h_s=0.06, tip_h_s=0.26, mat_index=0)

    # 3. Inner Center Meeting Stile (u in [5.50, 5.74], center u = 5.62, Y = 0.24 -> exact inner edge X = -+0.06!)
    add_box(bm, (0.24, 0.24, 8.60), (wx(5.62), 0.0, 4.88), bevel_s=0.018, mat_index=0)
    add_spear_finial(bm, (wx(5.62), 0.0, 9.18), base_w_s=0.23, neck_h_s=0.06, tip_h_s=0.30, mat_index=0)

    # 4. Horizontal rails strictly butt-jointed between stiles (u = 0.44 .. 5.50, span = 5.06, Y = 0.18 < 0.24!)
    rail_span = 5.06
    rail_cu = 0.44 + rail_span * 0.5
    add_box(bm, (rail_span, 0.19, 0.22), (wx(rail_cu), 0.0, 0.85), bevel_s=0.012, mat_index=0)   # Bottom rail
    add_box(bm, (rail_span, 0.16, 0.15), (wx(rail_cu), 0.0, 1.48), bevel_s=0.010, mat_index=0)   # Lower kick rail
    add_box(bm, (rail_span, 0.18, 0.19), (wx(rail_cu), 0.0, 4.10), bevel_s=0.012, mat_index=0)   # Mid lock rail

    # Center lock latch plate & staple eye near meeting stile (Z = 4.10, Y = 0.13)
    add_box(bm, (0.34, 0.13, 0.52), (wx(5.33), 0.0, 4.10), bevel_s=0.012, mat_index=0)

    # 5. Sweeping arched top rail rising from Z = 7.45 (at u = 0.44) to Z = 9.10 (at u = 5.50)
    def arch_z(t):
        return 7.45 + 1.65 * (t ** 1.35)

    arch_segs = 8
    for i in range(arch_segs):
        t0 = i / arch_segs
        t1 = (i + 1) / arch_segs
        u0 = 0.44 + t0 * rail_span
        u1 = 0.44 + t1 * rail_span
        add_beam(bm, (wx(u0), 0.0, arch_z(t0)), (wx(u1), 0.0, arch_z(t1)), 0.18, 0.19, mat_index=0)

    # 6. Vertical wrought-iron spear-tip bars (Y = 0.11 < rail Y 0.16..0.19 -> zero coplanar planes!)
    num_spaces = 9
    for b in range(1, num_spaces):
        tb = b / num_spaces
        ub = 0.44 + tb * rail_span
        zb_top = arch_z(tb) + 0.40
        bar_h = zb_top - 0.96
        add_box(bm, (0.11, 0.11, bar_h), (wx(ub), 0.0, 0.96 + bar_h * 0.5), mat_index=0)
        add_spear_finial(bm, (wx(ub), 0.0, zb_top), base_w_s=0.14, neck_h_s=0.04, tip_h_s=0.28, mat_index=0)

    # 7. Three classic Javanese wrought-iron ring scrolls between bottom rail (0.85) & kick rail (1.48)
    for r_idx in (1, 4, 7):
        tr = (r_idx + 0.5) / num_spaces
        ur = 0.44 + tr * rail_span
        add_torus(bm, (wx(ur), 0.0, 1.165), maj_r=0.18, min_r=0.032, maj_segs=10, min_segs=4,
                  rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=0)

    return bm


def build_gerbang_makam_modular():
    print("\n=== Building Asset 1/2: gerbang_makam_modular_1996 ===")
    reset_scene_clean()

    m_stone = make_mossy_concrete_mat("GM_MossyConcrete")
    m_brick = make_mossy_brick_mat("GM_MossyBrick")
    m_iron = make_wrought_iron_mat("GM_WroughtIron", metallic=0.22, rust_bias=0.50)
    m_dark_iron = make_wrought_iron_mat("GM_ChainIron", metallic=0.28, rust_bias=0.44)
    m_brass = make_tarnished_brass_mat("GM_PadlockBrass")

    # -----------------------------------------------------------------------
    # 1. gerbang_makam_frame (pivot at 0, 0, 0)
    #    Two mossy concrete pillars at X = -7.2 and X = +7.2
    #    Clear inner opening between pillars: X = -5.82 .. +5.82 (11.64 studs wide!)
    # -----------------------------------------------------------------------
    bm_f = bmesh.new()
    for sx in (-7.20, +7.20):
        dir_x = -1.0 if sx < 0 else +1.0

        # Buried footing skirt (Z = -0.80 .. 0.00): inner face at |X| = 5.82, outer at |X| = 8.86
        add_box(bm_f, (3.04, 3.24, 0.80), (sx + dir_x * 0.14, 0.0, -0.40), mat_index=0)

        # Lower pillar plinth (Z = 0.00 .. 1.56): inner face at |X| = 5.82, outer at |X| = 8.82
        add_box(bm_f, (3.00, 3.10, 1.56), (sx + dir_x * 0.12, 0.0, 0.78), bevel_s=0.05, mat_index=0)

        # Main pillar shaft (Z = 1.56 .. 8.40): centered at sx = +-7.20, width 2.76 -> inner face |X| = 5.82, outer |X| = 8.58!
        add_box(bm_f, (2.76, 2.76, 6.84), (sx, 0.0, 4.98), bevel_s=0.05, mat_index=0)

        # 3-tier beveled concrete capstone (Z = 8.40 .. 9.85, matching zone3_makam_tua_cungkup.jpg!)
        add_box(bm_f, (3.28, 3.28, 0.62), (sx, 0.0, 8.71), bevel_s=0.05, mat_index=0)
        add_box(bm_f, (2.86, 2.86, 0.45), (sx, 0.0, 9.245), bevel_s=0.05, mat_index=0)
        add_box(bm_f, (2.16, 2.16, 0.38), (sx, 0.0, 9.66), bevel_s=0.05, mat_index=0)

        # Flanking weathered red-brown mossy brick wall stub extending outward 5.4 studs (|X| = 8.58 -> 13.98)
        # Footing & lower concrete damp-course (strictly narrower in Y than pillar -> zero coplanar faces!)
        add_box(bm_f, (5.12, 1.62, 0.70), (dir_x * 11.42, 0.0, -0.35), mat_index=0)
        add_box(bm_f, (5.16, 1.54, 0.48), (dir_x * 11.40, 0.0, 0.24), bevel_s=0.03, mat_index=0)
        # Brick wall body (Z = 0.48 .. 5.10, embedded 0.08 into pillar shaft at |X| = 8.50 .. 13.98)
        add_box(bm_f, (5.48, 1.44, 4.62), (dir_x * 11.24, 0.0, 2.79), bevel_s=0.03, mat_index=1)
        # Overhanging mossy concrete wall coping cap (Z = 5.10 .. 5.65, |X| = 8.50 .. 14.10)
        add_box(bm_f, (5.60, 1.86, 0.55), (dir_x * 11.30, 0.0, 5.375), bevel_s=0.05, mat_index=0)

        # Anchor hinge pintle brackets mounted into inner pillar face (stopping at |X| = 5.805, Z below collar!)
        for pz in (1.23, 6.73):
            add_box(bm_f, (0.14, 0.16, 0.12), (dir_x * 5.86, 0.0, pz), mat_index=2)
            # Pintle pin (r = 0.042, Z = pz .. pz + 0.12, sits cleanly below leaf collar bottom at pz + 0.06)
            add_cone(bm_f, 0.042, 0.042, 0.10, (dir_x * 5.81, 0.0, pz + 0.01), segs=8, mat_index=2)

    frame_obj = make_obj_with_world_pivot("gerbang_makam_frame", bm_f, [m_stone, m_brick, m_iron], (0.0, 0.0, 0.0))

    # -----------------------------------------------------------------------
    # 2. gerbang_makam_leaf_L (pivot right at left hinge: -5.80, 0.0, 0.0 studs)
    # -----------------------------------------------------------------------
    bm_l = _build_gate_leaf_bm(dir_sign=+1.0)
    leaf_l_obj = make_obj_with_world_pivot("gerbang_makam_leaf_L", bm_l, [m_iron], (-5.80, 0.0, 0.0))

    # -----------------------------------------------------------------------
    # 3. gerbang_makam_leaf_R (pivot right at right hinge: +5.80, 0.0, 0.0 studs)
    # -----------------------------------------------------------------------
    bm_r = _build_gate_leaf_bm(dir_sign=-1.0)
    leaf_r_obj = make_obj_with_world_pivot("gerbang_makam_leaf_R", bm_r, [m_iron], (+5.80, 0.0, 0.0))

    # -----------------------------------------------------------------------
    # 4. gerbang_makam_gembok (pivot at center lock: 0.0, 0.0, 4.10 studs)
    #    Heavy rusted chain loop wrapping around both center meeting stiles
    #    (X = -0.30..+0.30) + tarnished brass/steel padlock hanging in front (-Y)
    # -----------------------------------------------------------------------
    bm_g = bmesh.new()
    # Closed continuous stadium loop of 10 tightly interlocked rusted chain links around center stiles (X = -0.18 & +0.18)
    # Stadium path: front run Y=-0.19, back run Y=+0.19, semicircular ends centered at X=+-0.20 (radius 0.19 -> X_max=+-0.39)
    stadium_samples = [
        # Front run (left to right)
        (-0.22, -0.185, 4.09,  0.0),
        ( 0.00, -0.200, 4.05,  0.0),   # bottom-front link where padlock shackle threads through!
        (+0.22, -0.185, 4.09,  0.0),
        # Right end wrap
        (+0.36, -0.095, 4.14,  math.radians(58)),
        (+0.36, +0.095, 4.17,  math.radians(122)),
        # Back run (right to left)
        (+0.20, +0.185, 4.19,  math.pi),
        ( 0.00, +0.190, 4.20,  math.pi),
        (-0.20, +0.185, 4.19,  math.pi),
        # Left end wrap
        (-0.36, +0.095, 4.17, -math.radians(122)),
        (-0.36, -0.095, 4.14, -math.radians(58)),
    ]
    for idx_c, (cx, cy, cz, yaw_t) in enumerate(stadium_samples):
        # Alternate roll by 90 deg every link so links physically interlock!
        roll_c = math.radians(20) if (idx_c % 2 == 1) else math.radians(82)
        add_torus(
            bm_g, (cx, cy, cz),
            maj_r=0.112, min_r=0.030, maj_segs=10, min_segs=4,
            rot_euler=(roll_c, 0.0, yaw_t), scale_xyz=(1.34, 0.84, 1.0), mat_index=0,
        )

    # Hardened steel padlock U-shackle threading directly through front-center chain link at (0.0, -0.20, 4.05)
    shackle_pts = [
        (-0.095, -0.21, 3.74),
        (-0.095, -0.21, 3.95),
        (-0.068, -0.21, 4.03),
        ( 0.000, -0.21, 4.06),
        ( 0.068, -0.21, 4.03),
        ( 0.095, -0.21, 3.95),
        ( 0.095, -0.21, 3.74),
    ]
    add_tube_sweep(bm_g, shackle_pts, 0.030, segs=8, cap_ends=True, mat_index=0)
    # Shackle iron heel collars
    for sx_c in (-0.095, +0.095):
        add_cone(bm_g, 0.045, 0.045, 0.05, (sx_c, -0.21, 3.76), segs=8, mat_index=0)

    # Weathered tarnished brass padlock body (Z = 3.32 .. 3.74)
    add_box(bm_g, (0.35, 0.17, 0.42), (0.0, -0.21, 3.53), bevel_s=0.03, mat_index=1)
    # Dark steel bottom keyhole plate & front rivet pins
    add_box(bm_g, (0.29, 0.13, 0.04), (0.0, -0.21, 3.30), bevel_s=0.008, mat_index=0)
    for rx in (-0.115, +0.115):
        add_cone(bm_g, 0.022, 0.022, 0.02, (rx, -0.302, 3.42), segs=6, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=0)

    gembok_obj = make_obj_with_world_pivot("gerbang_makam_gembok", bm_g, [m_dark_iron, m_brass], (0.0, 0.0, 4.10))

    objs = [frame_obj, leaf_l_obj, leaf_r_obj, gembok_obj]
    smart_unwrap_multi(objs, angle_deg=58.0, margin=0.010)
    total_tris, parts_meta = validate_objects(objs, max_total_tris=4500)
    tex = bake_objects_pbr(objs, "gerbang_makam_modular_1996", tex_size=1024)

    glb_path = os.path.join(MESH_DIR, "gerbang_makam_modular_1996.glb")
    glb_bytes = export_multi_glb(objs, glb_path)

    # Render closed verification views
    renders = render_preview_shots(
        objs,
        "gerbang_makam_modular_1996",
        [
            ("front", (0.0, -34.0, 5.2), (0.0, 0.0, 4.8), 46.0),
            ("3q", (-21.5, -27.5, 9.5), (0.0, 0.0, 4.6), 44.0),
            ("detail_gembok", (-1.8, -5.8, 4.5), (0.0, -0.1, 4.0), 50.0),
        ],
        add_ground=True,
    )

    # Also render hinge-open verification proof (leaf_L +72 deg, leaf_R -72 deg, gembok hidden)
    leaf_l_obj.rotation_euler = (0.0, 0.0, math.radians(72.0))
    leaf_r_obj.rotation_euler = (0.0, 0.0, math.radians(-72.0))
    gembok_obj.hide_render = True
    open_renders = render_preview_shots(
        objs,
        "gerbang_makam_modular_1996",
        [("open_hinge_test", (-16.0, -26.5, 9.0), (0.0, 1.5, 4.6), 44.0)],
        add_ground=True,
    )
    leaf_l_obj.rotation_euler = (0.0, 0.0, 0.0)
    leaf_r_obj.rotation_euler = (0.0, 0.0, 0.0)
    gembok_obj.hide_render = False
    renders.extend(open_renders)

    return {
        "asset": "gerbang_makam_modular_1996",
        "glb": glb_path,
        "glbKB": round(glb_bytes / 1024, 1),
        "totalTriangles": total_tris,
        "parts": parts_meta,
        "textures": tex,
        "renders": renders,
    }


# ===========================================================================
# ASSET 2: liang_lahat_1996
# ===========================================================================
def _rect_loop_uv(seg_x=8, seg_y=8):
    """Generate 32 counter-clockwise normalized perimeter parameters (u, v) in [-1, +1]^2."""
    pts = []
    for i in range(seg_x):
        pts.append((-1.0 + 2.0 * i / seg_x, -1.0))       # -Y bottom edge
    for j in range(seg_y):
        pts.append((+1.0, -1.0 + 2.0 * j / seg_y))       # +X right edge
    for i in range(seg_x):
        pts.append((+1.0 - 2.0 * i / seg_x, +1.0))       # +Y top edge
    for j in range(seg_y):
        pts.append((-1.0, +1.0 - 2.0 * j / seg_y))       # -X left edge
    return pts


def _cap_rect_ring_grid(bm, ring_verts, seg_x=8, seg_y=8, z_fn=None, flip_normal=False, mat_index=0):
    """Cap a 2*(seg_x+seg_y) rectangular perimeter ring with a clean all-quad grid (0 poles, 0 ngons)."""
    # Map perimeter vertices onto grid boundary [0..seg_x] x [0..seg_y]
    grid = [[None for _ in range(seg_y + 1)] for _ in range(seg_x + 1)]
    idx = 0
    for i in range(seg_x):
        grid[i][0] = ring_verts[idx]; idx += 1
    for j in range(seg_y):
        grid[seg_x][j] = ring_verts[idx]; idx += 1
    for i in range(seg_x, 0, -1):
        grid[i][seg_y] = ring_verts[idx]; idx += 1
    for j in range(seg_y, 0, -1):
        grid[0][j] = ring_verts[idx]; idx += 1

    # Bilinearly interpolate interior vertices
    c00 = grid[0][0].co
    c10 = grid[seg_x][0].co
    c01 = grid[0][seg_y].co
    c11 = grid[seg_x][seg_y].co
    for i in range(1, seg_x):
        tx = i / seg_x
        bot = grid[i][0].co
        top = grid[i][seg_y].co
        for j in range(1, seg_y):
            ty = j / seg_y
            lft = grid[0][j].co
            rgt = grid[seg_x][j].co
            # Coons patch interpolation for curved/perturbed boundaries!
            lin_x = lft.lerp(rgt, tx)
            lin_y = bot.lerp(top, ty)
            bil = c00.lerp(c10, tx).lerp(c01.lerp(c11, tx), ty)
            p = lin_x + lin_y - bil
            if z_fn is not None:
                p.z = z_fn(tx, ty, p.x / STUD, p.y / STUD) * STUD
            grid[i][j] = bm.verts.new(p)

    for i in range(seg_x):
        for j in range(seg_y):
            quad = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
            if flip_normal:
                quad = list(reversed(quad))
            f = bm.faces.new(quad)
            f.material_index = mat_index


def build_liang_lahat_pit_bm():
    """Watertight closed-solid recessed earth pit shell:
    - Rim at Z = 0.0
    - Outer wall thickness ~0.45 studs (outer X in [-2.35, +2.25], Y in [-4.05, +4.05], outer base Z = -4.25)
    - Inner cavity ~3.60 studs wide X (-1.80..+1.80) x 7.20 studs long Y (-3.60..+3.60) x 4.00 studs deep (Z = -4.00)
    - Traditional stepped ceruk liang lahat side shelf at Z = -2.60 along +X side + undercut lahat trough along -X
    - 5 pale gnarled kamboja root tendrils protruding naturally from upper dirt walls
    """
    bm = bmesh.new()
    seg_x, seg_y = 8, 8
    uvs = _rect_loop_uv(seg_x, seg_y)

    # Ring specs from outer bottom cap -> outer walls -> ground rim lip -> inner walls -> ceruk step -> inner floor:
    # (x_min, x_max, y_min, y_max, z_base, wobble_xy, wobble_z)
    ring_specs = [
        # Outer underground shell (thickness 0.45 studs around inner cavity)
        (-2.36, +2.26, -4.06, +4.06, -4.25, 0.00, 0.00),  # 0: outer bottom
        (-2.36, +2.26, -4.06, +4.06, -2.20, 0.02, 0.00),  # 1: outer mid
        (-2.28, +2.25, -4.05, +4.05, -0.10, 0.04, 0.01),  # 2: outer collar just below ground
        # Ground rim lip at Z = 0 (slight natural hand-dug bevel lip Z = +0.06)
        (-2.06, +2.06, -3.84, +3.84, +0.06, 0.05, 0.03),  # 3: rim outer crest
        (-1.82, +1.82, -3.62, +3.62, +0.03, 0.05, 0.03),  # 4: rim inner edge (3.64 x 7.24 opening)
        # Upper & mid hand-dug pit shaft walls (Z = 0 -> -2.52)
        (-1.80, +1.80, -3.60, +3.60, -0.75, 0.06, 0.03),  # 5: topsoil-to-clay wall
        (-1.79, +1.79, -3.58, +3.58, -1.65, 0.06, 0.03),  # 6: red-brown clay wall
        (-1.80, +1.78, -3.56, +3.56, -2.52, 0.05, 0.02),  # 7: just above ceruk shelf
        # Traditional stepped ceruk liang lahat:
        # +X side steps inward to X = +0.42 forming a 1.36-stud wide earthen support shelf at Z = -2.60!
        # -X side undercuts slightly outward to X = -1.94 forming the recessed burial ceruk down to Z = -4.00!
        (-1.85, +1.10, -3.54, +3.54, -2.58, 0.04, 0.02),  # 8: mid-shelf tread
        (-1.90, +0.42, -3.52, +3.52, -2.64, 0.04, 0.02),  # 9: inner lip of ceruk shelf
        (-1.95, +0.36, -3.50, +3.50, -3.32, 0.04, 0.02),  # 10: undercut ceruk side niche
        (-1.86, +0.32, -3.46, +3.46, -4.00, 0.03, 0.01),  # 11: inner pit floor at Z = -4.00 studs
    ]

    rings = []
    for r_i, (x0, x1, y0, y1, zb, w_xy, w_z) in enumerate(ring_specs):
        ring = []
        cx = (x0 + x1) * 0.5
        hx = (x1 - x0) * 0.5
        cy = (y0 + y1) * 0.5
        hy = (y1 - y0) * 0.5
        for p_i, (u, v) in enumerate(uvs):
            ang = 2.0 * math.pi * p_i / len(uvs)
            dx = w_xy * math.sin(ang * 3.0 + r_i * 0.9) * (1.0 - 0.35 * abs(u * v))
            dy = w_xy * math.cos(ang * 4.0 - r_i * 0.7) * (1.0 - 0.35 * abs(u * v))
            dz = w_z * math.sin(ang * 5.0 + r_i * 1.1)
            px = cx + u * hx + dx
            py = cy + v * hy + dy
            pz = zb + dz
            ring.append(bm.verts.new((px * STUD, py * STUD, pz * STUD)))
        rings.append(ring)

    m = len(uvs)
    for r_i in range(len(rings) - 1):
        for k in range(m):
            nk = (k + 1) % m
            f = bm.faces.new([rings[r_i][k], rings[r_i][nk], rings[r_i + 1][nk], rings[r_i + 1][k]])
            f.material_index = 0

    # Cap outer bottom (ring 0, normal -Z -> flip_normal=True) & inner floor (ring -1, normal +Z -> flip_normal=False)
    _cap_rect_ring_grid(bm, rings[0], seg_x, seg_y, flip_normal=True, mat_index=0)
    _cap_rect_ring_grid(
        bm, rings[-1], seg_x, seg_y,
        z_fn=lambda tx, ty, x, y: -4.00 + 0.03 * math.sin(x * 2.1) * math.cos(y * 1.4),
        flip_normal=False, mat_index=0,
    )

    # 5 pale gnarled kamboja root tendrils protruding naturally from the upper dirt walls (Z = -0.35..-1.85)
    roots = [
        # Left (-X) wall roots
        ([(-1.92, -1.95, -0.48), (-1.66, -1.82, -0.62), (-1.48, -1.65, -0.88), (-1.52, -1.52, -1.22), (-1.62, -1.46, -1.48)],
         [0.085, 0.068, 0.048, 0.030, 0.015]),
        ([(-1.92, +1.35, -0.72), (-1.62, +1.22, -0.92), (-1.44, +1.02, -1.24), (-1.50, +0.88, -1.62)],
         [0.075, 0.056, 0.036, 0.016]),
        # Forked branchlet off root 1
        ([(-1.56, -1.72, -0.75), (-1.38, -1.88, -0.96), (-1.36, -1.98, -1.18)],
         [0.040, 0.026, 0.013]),
        # Right (+X) wall root
        ([(+1.92, +0.55, -0.56), (+1.64, +0.42, -0.76), (+1.48, +0.24, -1.08), (+1.54, +0.10, -1.38)],
         [0.080, 0.058, 0.038, 0.016]),
        # Head (+Y) wall root
        ([(-0.45, +3.72, -0.62), (-0.34, +3.44, -0.82), (-0.20, +3.28, -1.15), (-0.26, +3.22, -1.46)],
         [0.072, 0.052, 0.034, 0.015]),
    ]
    for r_pts, r_rads in roots:
        add_tube_sweep(bm, r_pts, r_rads, segs=6, cap_ends=True, mat_index=1)

    return bm


def _eval_mound_z(wx, wy, x_center, y_min, y_max, half_w, peak_h, base_z=-0.24, seed=0.0):
    """Exact analytical height of the soil mound surface at world (wx, wy) so clods seat cleanly with zero floating!"""
    uy = ((wy - y_min) / max(1e-5, (y_max - y_min))) * 2.0 - 1.0
    uy_c = max(-1.0, min(1.0, uy))
    edge_wobble = 1.0 + 0.12 * math.sin(uy_c * 5.2 + seed) + 0.07 * math.cos(uy_c * 9.1 - seed * 1.3)
    ux = (wx - x_center) / max(1e-5, (half_w * edge_wobble))
    if abs(ux) >= 1.0 or abs(uy) >= 1.0:
        return base_z
    env_x = max(0.0, 1.0 - ux * ux)
    env_y = max(0.0, 1.0 - (abs(uy) ** 2.6))
    env = (env_x ** 0.82) * (env_y ** 0.75)
    humps = (
        0.78
        + 0.22 * math.sin(uy * 4.6 + seed * 1.7)
        + 0.14 * math.cos(ux * 4.2 - uy * 6.3 + seed)
        + 0.09 * math.sin(wx * 3.8 + wy * 3.3)
    )
    return base_z + (peak_h - base_z) * env * humps


def _add_soil_mound_grid(bm, x_center, y_min, y_max, half_w, peak_h, base_z=-0.24, nx=8, ny=15, seed=0.0, mat_index=0):
    """Build a closed-solid elongated organic pile of freshly shoveled wet earth (top grid + flat buried base)."""
    top_grid = []
    bot_grid = []
    for ix in range(nx + 1):
        ux = (ix / nx) * 2.0 - 1.0  # -1..+1 across mound width
        t_row = []
        b_row = []
        for iy in range(ny + 1):
            uy = (iy / ny) * 2.0 - 1.0  # -1..+1 along mound length
            edge_wobble = 1.0 + 0.12 * math.sin(uy * 5.2 + seed) + 0.07 * math.cos(uy * 9.1 - seed * 1.3)
            wx = x_center + ux * half_w * edge_wobble
            wy = y_min + (iy / ny) * (y_max - y_min) + 0.08 * math.sin(ux * 3.5 + uy * 4.0 + seed)
            wz = _eval_mound_z(wx, wy, x_center, y_min, y_max, half_w, peak_h, base_z=base_z, seed=seed)
            t_row.append(bm.verts.new((wx * STUD, wy * STUD, wz * STUD)))
            b_row.append(bm.verts.new((wx * STUD, wy * STUD, (base_z - 0.04) * STUD)))
        top_grid.append(t_row)
        bot_grid.append(b_row)

    top_faces = []
    other_faces = []
    for ix in range(nx):
        for iy in range(ny):
            top_faces.append(bm.faces.new([top_grid[ix][iy], top_grid[ix + 1][iy], top_grid[ix + 1][iy + 1], top_grid[ix][iy + 1]]))
            other_faces.append(bm.faces.new([bot_grid[ix][iy + 1], bot_grid[ix + 1][iy + 1], bot_grid[ix + 1][iy], bot_grid[ix][iy]]))
    # Stitch 4 perimeter walls
    for ix in range(nx):
        other_faces.append(bm.faces.new([top_grid[ix + 1][0], top_grid[ix][0], bot_grid[ix][0], bot_grid[ix + 1][0]]))
        other_faces.append(bm.faces.new([top_grid[ix][ny], top_grid[ix + 1][ny], bot_grid[ix + 1][ny], bot_grid[ix][ny]]))
    for iy in range(ny):
        other_faces.append(bm.faces.new([top_grid[0][iy], top_grid[0][iy + 1], bot_grid[0][iy + 1], bot_grid[0][iy]]))
        other_faces.append(bm.faces.new([top_grid[nx][iy + 1], top_grid[nx][iy], bot_grid[nx][iy], bot_grid[nx][iy + 1]]))
    for f in top_faces:
        f.material_index = mat_index
        f.smooth = True
    for f in other_faces:
        f.material_index = mat_index


def _add_clay_clod(bm, center_s, rad_xyz_s, seed=1.0, subdiv=1, mat_index=0):
    ret = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    verts = ret["verts"]
    rx, ry, rz = (v * STUD for v in rad_xyz_s)
    ctr = Vector(center_s) * STUD
    for v in verts:
        p = v.co.copy()
        k = 1.0 + 0.24 * math.sin(p.x * 3.9 + seed) * math.cos(p.y * 3.3 - seed) + 0.14 * math.cos(p.z * 4.5 + seed)
        if p.z < -0.3:
            p.z = -0.3 + (p.z + 0.3) * 0.45
        v.co = Vector((p.x * rx * k, p.y * ry * k, p.z * rz * k)) + ctr
    _assign_mat(verts, mat_index)


def _add_draped_tikar_bm(bm, x0, x1, y0, y1, nx=8, ny=12, thick=0.048, mat_index=1):
    """Closed-solid weathered tikar pandan mat gently conforming to ground Z = 0 with slightly turned outer edges."""
    top_g = []
    bot_g = []
    for ix in range(nx + 1):
        tx = ix / nx
        tr = []
        br = []
        for iy in range(ny + 1):
            ty = iy / ny
            x = x0 + tx * (x1 - x0)
            y = y0 + ty * (y1 - y0)
            # Slight natural ground wave + outer corner curl + buried inner edge under mound
            curl = 0.055 * max(0.0, tx - 0.75) * max(0.0, ty - 0.72) * 8.0
            edge_sink = -0.05 * (1.0 - tx)
            z_top = 0.042 + 0.018 * math.sin(x * 1.9 + y * 1.5) + curl + edge_sink
            tr.append(bm.verts.new((x * STUD, y * STUD, z_top * STUD)))
            br.append(bm.verts.new((x * STUD, y * STUD, (z_top - thick) * STUD)))
        top_g.append(tr)
        bot_g.append(br)

    faces = []
    for ix in range(nx):
        for iy in range(ny):
            faces.append(bm.faces.new([top_g[ix][iy], top_g[ix + 1][iy], top_g[ix + 1][iy + 1], top_g[ix][iy + 1]]))
            faces.append(bm.faces.new([bot_g[ix][iy + 1], bot_g[ix + 1][iy + 1], bot_g[ix + 1][iy], bot_g[ix][iy]]))
    for ix in range(nx):
        faces.append(bm.faces.new([top_g[ix + 1][0], top_g[ix][0], bot_g[ix][0], bot_g[ix + 1][0]]))
        faces.append(bm.faces.new([top_g[ix][ny], top_g[ix + 1][ny], bot_g[ix + 1][ny], bot_g[ix][ny]]))
    for iy in range(ny):
        faces.append(bm.faces.new([top_g[0][iy], top_g[0][iy + 1], bot_g[0][iy + 1], bot_g[0][iy]]))
        faces.append(bm.faces.new([top_g[nx][iy + 1], top_g[nx][iy], bot_g[nx][iy], bot_g[nx][iy + 1]]))
    for f in faces:
        f.material_index = mat_index


def build_liang_lahat_1996():
    print("\n=== Building Asset 2/2: liang_lahat_1996 ===")
    reset_scene_clean()

    m_clay = make_layered_javanese_clay_mat("LL_LayeredClay")
    m_root = make_root_bark_mat("LL_KambojaRoots")
    m_mound = make_fresh_mound_earth_mat("LL_MoundEarth")
    m_tikar = make_tikar_pandan_mat("LL_TikarPandan")
    m_teak = make_teak_wood_mat("LL_PapanTeak", hi_hex="#725940", mid_hex="#55412E", lo_hex="#3B2C1F", rough=0.90)
    m_doran = make_teak_wood_mat("LL_CangkulDoran", hi_hex="#634B35", mid_hex="#473525", lo_hex="#2F2217", rough=0.84)
    m_steel = make_cangkul_steel_mat("LL_CangkulSteel", mud_top_z_studs=1.35)

    # -----------------------------------------------------------------------
    # 1. liang_lahat_pit (pivot at 0, 0, 0; rim at Z = 0, depth Z = -4.25..+0.08)
    # -----------------------------------------------------------------------
    bm_pit = build_liang_lahat_pit_bm()
    pit_obj = make_obj_with_world_pivot("liang_lahat_pit", bm_pit, [m_clay, m_root], (0.0, 0.0, 0.0))

    # -----------------------------------------------------------------------
    # 2. liang_lahat_gundukan (pivot at 0, 0, 0)
    #    - Left (-X) & right (+X) fresh soil mounds at X = +-2.95, Y = -3.4..+3.4, Z = -0.25..+1.45
    #    - Weathered woven tikar pandan mat beneath right mound (X = +2.15..+4.85, Y = -2.45..+3.35)
    #    - Neat stack of 5 rough-cut teak papan penutup liang boards off to +X/-Y corner
    # -----------------------------------------------------------------------
    bm_gun = bmesh.new()

    # Weathered tikar pandan mat placed along +X side so right mound & teak board stack rest cleanly over it
    _add_draped_tikar_bm(bm_gun, x0=2.28, x1=5.15, y0=-3.35, y1=3.45, nx=8, ny=12, thick=0.048, mat_index=1)

    # Left (-X) and Right (+X) clumpy soil mounds (inner toe at |X| ~ 2.02 -> clear of pit rim!)
    _add_soil_mound_grid(bm_gun, x_center=-2.95, y_min=-3.42, y_max=+3.42, half_w=0.92, peak_h=1.42,
                         base_z=-0.24, nx=8, ny=15, seed=1.3, mat_index=0)
    _add_soil_mound_grid(bm_gun, x_center=+2.96, y_min=-3.25, y_max=+3.38, half_w=0.90, peak_h=1.44,
                         base_z=-0.22, nx=8, ny=15, seed=3.7, mat_index=0)

    # Discrete crumbly wet clay clods snapped directly onto exact mound surface (embedded 0.06 studs -> ZERO floating!)
    left_clods = [
        (-2.82, -2.05, (0.28, 0.24, 0.20), 1.1, 2),
        (-3.02, -0.45, (0.32, 0.27, 0.22), 2.2, 2),
        (-2.80, +1.20, (0.30, 0.25, 0.20), 3.4, 2),
        (-3.55, -1.15, (0.23, 0.20, 0.16), 4.5, 1),
        (-3.58, +0.85, (0.24, 0.20, 0.16), 5.6, 1),
        (-2.32, +2.20, (0.20, 0.18, 0.14), 6.7, 1),
        (-2.35, -2.45, (0.21, 0.18, 0.14), 7.8, 1),
    ]
    for cx, cy, c_rad, c_sd, c_sub in left_clods:
        sz = _eval_mound_z(cx, cy, -2.95, -3.42, +3.42, 0.92, 1.42, base_z=-0.24, seed=1.3)
        _add_clay_clod(bm_gun, (cx, cy, sz - c_rad[2] * 0.28), c_rad, seed=c_sd, subdiv=c_sub, mat_index=0)

    right_clods = [
        (+2.88, -1.55, (0.30, 0.25, 0.20), 8.9, 2),
        (+3.04, +0.35, (0.33, 0.27, 0.22), 9.4, 2),
        (+2.86, +1.80, (0.28, 0.24, 0.19), 10.6, 2),
        (+3.62, +0.65, (0.22, 0.19, 0.15), 11.8, 1),
        (+3.56, +1.95, (0.19, 0.17, 0.13), 12.9, 1),
        (+3.58, -1.25, (0.21, 0.19, 0.14), 14.1, 1),
        (+2.36, +0.95, (0.19, 0.17, 0.13), 15.2, 1),
    ]
    for cx, cy, c_rad, c_sd, c_sub in right_clods:
        sz = _eval_mound_z(cx, cy, +2.96, -3.25, +3.38, 0.90, 1.44, base_z=-0.22, seed=3.7)
        _add_clay_clod(bm_gun, (cx, cy, sz - c_rad[2] * 0.28), c_rad, seed=c_sd, subdiv=c_sub, mat_index=0)

    # Neat stack of 5 rough-cut teak papan penutup liang boards resting lengthwise along outer +X tikar pandan edge!
    stack_cx, stack_cy = +4.42, -1.45
    stack_yaw = math.radians(84.0)  # Lengthwise nearly parallel to pit Y-axis!
    cs_y, sn_y = math.cos(stack_yaw), math.sin(stack_yaw)
    for sl_off in (-1.05, +1.05):
        sx_w = stack_cx + sl_off * cs_y
        sy_w = stack_cy + sl_off * sn_y
        add_box(bm_gun, (0.22, 0.86, 0.18), (sx_w, sy_w, -0.02), rot_euler=(0.0, 0.0, stack_yaw), bevel_s=0.02, mat_index=2)

    board_yaws = [84.0, 86.2, 82.5, 85.0, 87.8]
    board_shifts = [(0.00, 0.00), (0.03, -0.04), (-0.02, 0.03), (0.02, 0.02), (-0.03, -0.03)]
    for b_i in range(5):
        # Strictly separated by 0.006 studs between planks -> crisp individual shadow seams & zero Z-fighting!
        bz = 0.076 + b_i * 0.136 + 0.065
        dx, dy = board_shifts[b_i]
        add_box(
            bm_gun,
            (3.25, 0.72, 0.130),
            (stack_cx + dx, stack_cy + dy, bz),
            rot_euler=(0.0, 0.0, math.radians(board_yaws[b_i])),
            bevel_s=0.016,
            mat_index=2,
        )

    gundukan_obj = make_obj_with_world_pivot("liang_lahat_gundukan", bm_gun, [m_mound, m_tikar, m_teak], (0.0, 0.0, 0.0))

    # -----------------------------------------------------------------------
    # 3. liang_lahat_cangkul (pivot at (-2.90, -0.85, 1.05) studs where blade enters left mound)
    #    Authentic 1996 Javanese steel cangkul (blade + spine + forged eye collar + wedge)
    #    + worn hardwood doran handle (~4.20 studs long) reaching Z ~ +3.46 studs (<= +3.60)!
    # -----------------------------------------------------------------------
    bm_cg = bmesh.new()
    piv_c = Vector((-2.90, -0.85, 1.05))

    # Yaw +148 deg so blade bites down into the left mound (-Y/-X) while the 4.2-stud doran handle
    # leans gracefully toward (+Y, -X, +Z) — full side silhouette readable from front, 3/4, and top views!
    cg_yaw = math.radians(148.0)
    cg_rot = Euler((0.0, 0.0, cg_yaw), "XYZ").to_matrix()

    def c_world(lx, ly, lz):
        p = piv_c + (cg_rot @ Vector((lx, ly, lz)))
        return (p.x, p.y, p.z)

    # Slightly dished forged trapezoidal steel blade (3 vertical panels angled subtly for genuine curved scoop!)
    blade_pitch = math.radians(24.0)
    for pan_w, pan_x, cant in [
        (0.34,  0.00, 0.0),
        (0.27, -0.29, math.radians(7.0)),
        (0.27, +0.29, math.radians(-7.0)),
    ]:
        p_ctr = c_world(pan_x, +0.20, -0.08)
        add_box(
            bm_cg,
            (pan_w, 0.046, 1.00),
            p_ctr,
            rot_euler=(blade_pitch, cant, cg_yaw),
            bevel_s=0.008,
            mat_index=0,
        )

    # Reinforced central spine rib (tulang daun pacul) on back of blade + top shoulder plate
    add_box(
        bm_cg, (0.14, 0.085, 0.60),
        c_world(0.0, +0.08, +0.08),
        rot_euler=(blade_pitch, 0.0, cg_yaw),
        bevel_s=0.010, mat_index=0,
    )
    add_box(
        bm_cg, (0.32, 0.14, 0.16),
        c_world(0.0, -0.02, +0.34),
        rot_euler=(blade_pitch, 0.0, cg_yaw),
        bevel_s=0.012, mat_index=0,
    )

    # Handle axis (~4.20 studs arc length, top reaches Z = 1.05 + 2.38 = 3.43 studs, strictly <= 3.60 studs!)
    h_pts_local = [
        (0.0, +0.10, +0.32),   # protruding front wooden wedge tip through collar eye
        (0.0, -0.06, +0.42),   # inside forged collar eye
        (0.0, -0.72, +0.84),
        (0.0, -1.62, +1.36),   # subtle ergonomic Javanese doran curve
        (0.0, -2.58, +1.88),
        (0.0, -3.50, +2.36),   # top pommel grip end (~4.20 studs total length!)
    ]
    h_pts_world = [c_world(*p) for p in h_pts_local]
    h_rads = [0.082, 0.098, 0.094, 0.085, 0.086, 0.094]
    add_tube_sweep(bm_cg, h_pts_world, h_rads, segs=10, cap_ends=True, mat_index=1)

    # Forged iron socket collar (kolong pacul) wrapping snugly around handle neck + wooden pasak wedge
    collar_p1 = c_world(0.0, +0.06, +0.35)
    collar_p2 = c_world(0.0, -0.24, +0.55)
    add_tube_sweep(bm_cg, [collar_p1, collar_p2], [0.132, 0.126], segs=10, cap_ends=True, mat_index=0)
    add_box(
        bm_cg, (0.09, 0.07, 0.04),
        c_world(0.0, +0.11, +0.34),
        rot_euler=(math.radians(34.0), 0.0, cg_yaw),
        mat_index=1,
    )

    cangkul_obj = make_obj_with_world_pivot("liang_lahat_cangkul", bm_cg, [m_steel, m_doran], tuple(piv_c))

    objs = [pit_obj, gundukan_obj, cangkul_obj]
    smart_unwrap_multi(objs, angle_deg=58.0, margin=0.010)
    total_tris, parts_meta = validate_objects(objs, max_total_tris=4500)
    tex = bake_objects_pbr(objs, "liang_lahat_1996", tex_size=1024)

    glb_path = os.path.join(MESH_DIR, "liang_lahat_1996.glb")
    glb_bytes = export_multi_glb(objs, glb_path)

    # Render multi-angle verification views:
    # 1. 3/4 elevated view with cut-out ground plane at Z=0 showing sunken pit + above-ground mounds, tikar, boards, cangkul
    # 2. Steep interior pit view showing the stepped ceruk liang lahat shelf, layered clay walls, and kamboja roots
    # 3. Full un-occluded side/3q cutaway without ground plane verifying watertight outer pit shell below Z=0
    renders = render_preview_shots(
        objs,
        "liang_lahat_1996",
        [
            ("3q_top", (-11.0, -13.0, 9.8), (0.3, 0.0, 0.2), 42.0),
            ("pit_interior", (-2.6, -6.2, 8.6), (-0.2, 0.1, -2.1), 42.0),
        ],
        add_ground=True,
        ground_hole_xy_s=(1.95, 3.75),
    )
    renders.extend(
        render_preview_shots(
            objs,
            "liang_lahat_1996",
            [("shell_side_z0_check", (-16.0, -11.5, 2.6), (0.0, 0.0, -0.4), 42.0)],
            add_ground=False,
        )
    )

    return {
        "asset": "liang_lahat_1996",
        "glb": glb_path,
        "glbKB": round(glb_bytes / 1024, 1),
        "totalTriangles": total_tris,
        "parts": parts_meta,
        "textures": tex,
        "renders": renders,
    }


def main():
    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(RENDER_DIR)

    info_gate = build_gerbang_makam_modular()
    info_pit = build_liang_lahat_1996()

    manifest = {
        "gerbang_makam_modular_1996": info_gate,
        "liang_lahat_1996": info_pit,
    }
    meta_path = os.path.join(MESH_DIR, "makam_modular_1996.meta.json")
    kl.write_meta(manifest, meta_path)
    print(f"\n=== ALL DONE! Saved metadata to {meta_path} ===")


if __name__ == "__main__":
    main()
