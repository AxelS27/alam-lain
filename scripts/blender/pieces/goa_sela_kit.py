"""Desa Jagad Liya (1996) — Map 3 Goa Sela 1996/1978 Matte PBR Asset Kit.

Builds 6 bespoke, closed-solid, outward-normal, Cycles-PBR-baked GLB assets under build/meshes/:
  1. goa_sela_gate1_kit.glb      — 1978 rusted steel bar gate frame, sliding barred grate, winch box,
                                   + separate removable pickup parts: batang_tuas_1978 & roda_gigi_1978
  2. goa_sela_valve_stand.glb    — 1978 cast-iron dam drainage standpipe + separate red-oxide valve_wheel
  3. goa_sela_pasak_batu.glb     — Ancient mossy volcanic-stone seal plinth + separate tapered pasak_peg
  4. goa_sela_watu_sela_gate.glb — Monumental candi-inspired volcanic andesite monolith portal (~22x21 studs,
                                   open doorway 9x15 studs, 4 recessed plaque niches for 1951/1966/1981/1996)
  5. goa_sela_sesajen_kit.glb    — Rural 1996 offerings (NO gore): tampah_sesajen, wadah_dupa, kain_mori_bundle
  6. goa_sela_lentera_minyak.glb — 1978 rusted tin/brass hurricane oil lantern + separate lentera_glass

Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD). Front faces -Y, Z up, base at Z = 0.
Export uses export_apply=False so every moving/pickup part retains its exact clean pivot origin!

Run headless (verify no Blender GUI is open first):
  "D:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background --python scripts/blender/pieces/goa_sela_kit.py
Optional filter:
  ... --python scripts/blender/pieces/goa_sela_kit.py -- --only gate1,lentera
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
TEX_DIR = os.path.join(ROOT_DIR, "build", "textures", "goa_sela")
MESH_DIR = os.path.join(ROOT_DIR, "build", "meshes")
RENDER_DIR = os.path.join(ROOT_DIR, "build", "renders", "goa_sela")


# ===========================================================================
# Shared Scene, Geometry & Validation Helpers (all coordinates in Roblox studs)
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


def add_cone(bm, r1_s, r2_s, h_s, center_s, segs=12, rot_euler=(0.0, 0.0, 0.0), mat_index=0, bevel_s=0.0):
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
    if bevel_s > 0.0:
        cap_edges = [e for e in {e for v in verts for e in v.link_edges} if abs(e.verts[0].co.z - e.verts[1].co.z) < h_s * STUD * 0.2]
        if cap_edges:
            bev = bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel_s * STUD, segments=1, affect="EDGES", clamp_overlap=True)
            for bf in bev.get("faces", []):
                bf.material_index = mat_index
    return verts


def add_pipe(bm, p1_s, p2_s, r1_s, r2_s=None, segs=8, mat_index=0):
    if r2_s is None:
        r2_s = r1_s
    v1 = Vector(p1_s) * STUD
    v2 = Vector(p2_s) * STUD
    diff = v2 - v1
    length = diff.length
    if length < 1e-5:
        return
    mid = (v1 + v2) * 0.5
    rot_m = diff.normalized().to_track_quat("Z", "Y").to_matrix()
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=r1_s * STUD, radius2=r2_s * STUD, depth=length,
    )
    for v in ret["verts"]:
        v.co = (rot_m @ v.co) + mid
    _assign_mat(ret["verts"], mat_index)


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
        bev = bmesh.ops.bevel(bm, geom=edges, offset=bevel_s * STUD, segments=1, affect="EDGES", clamp_overlap=True)
        for bf in bev.get("faces", []):
            bf.material_index = mat_index


def add_torus(bm, center_s, maj_r, min_r, maj_segs=18, min_segs=6, rot_euler=(0.0, 0.0, 0.0), mat_index=0):
    c = Vector(center_s) * STUD
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    R = maj_r * STUD
    r = min_r * STUD
    rings = []
    for i in range(maj_segs):
        th = 2.0 * math.pi * i / maj_segs
        ct, st = math.cos(th), math.sin(th)
        ring = []
        for j in range(min_segs):
            ph = 2.0 * math.pi * j / min_segs
            cp, sp = math.cos(ph), math.sin(ph)
            p = Vector(((R + r * cp) * ct, (R + r * cp) * st, r * sp))
            ring.append(bm.verts.new((rot_m @ p) + c))
        rings.append(ring)
    for i in range(maj_segs):
        ni = (i + 1) % maj_segs
        for j in range(min_segs):
            nj = (j + 1) % min_segs
            f = bm.faces.new([rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]])
            f.material_index = mat_index


def add_tube_sweep(bm, pts_s, radii_s, segs=8, cap_ends=True, mat_index=0):
    """Build a watertight swept circular tube along a 3D polyline (studs)."""
    pts = [Vector(p) * STUD for p in pts_s]
    if isinstance(radii_s, (int, float)):
        rads = [radii_s * STUD] * len(pts)
    else:
        rads = [r * STUD for r in radii_s]

    n = len(pts)
    if n < 2:
        return
    # Parallel transport frames for twist-free bends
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


def add_lathe_closed(bm, profile_rz_s, center_s=(0.0, 0.0, 0.0), segs=16, mat_index=0, angle_offset=0.0):
    """Revolve a closed 2D loop [(r, z), ...] in studs around Z axis to make a watertight solid."""
    cx, cy, cz = (v * STUD for v in center_s)
    m = len(profile_rz_s)
    rings = []
    for i in range(segs):
        th = angle_offset + 2.0 * math.pi * i / segs
        ct, st = math.cos(th), math.sin(th)
        ring = []
        for r_s, z_s in profile_rz_s:
            r = r_s * STUD
            z = z_s * STUD + cz
            ring.append(bm.verts.new((cx + r * ct, cy + r * st, z)))
        rings.append(ring)
    faces = []
    for i in range(segs):
        ni = (i + 1) % segs
        for j in range(m):
            nj = (j + 1) % m
            faces.append(bm.faces.new([rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]]))
    for f in faces:
        f.material_index = mat_index


def add_lathe_capped(bm, profile_rz_s, center_s=(0.0, 0.0, 0.0), segs=16, mat_index=0, angle_offset=0.0):
    """Revolve an open 2D profile [(r, z), ...] where first and last radii are >0 and get flat caps."""
    cx, cy, cz = (v * STUD for v in center_s)
    m = len(profile_rz_s)
    rings = []
    for i in range(segs):
        th = angle_offset + 2.0 * math.pi * i / segs
        ct, st = math.cos(th), math.sin(th)
        ring = [bm.verts.new((cx + r_s * STUD * ct, cy + r_s * STUD * st, z_s * STUD + cz)) for r_s, z_s in profile_rz_s]
        rings.append(ring)
    faces = []
    for i in range(segs):
        ni = (i + 1) % segs
        for j in range(m - 1):
            faces.append(bm.faces.new([rings[i][j], rings[ni][j], rings[ni][j + 1], rings[i][j + 1]]))
    # Bottom cap & top cap
    faces.append(bm.faces.new([rings[i][0] for i in reversed(range(segs))]))
    faces.append(bm.faces.new([rings[i][-1] for i in range(segs)]))
    for f in faces:
        f.material_index = mat_index


def add_extruded_poly_y(bm, pts_xz_s, y0_s, y1_s, center_s=(0.0, 0.0, 0.0), mat_index=0):
    """Extrude a closed 2D polygon [(x, z), ...] along Y from y0 to y1 (studs)."""
    cx, cy, cz = (v * STUD for v in center_s)
    f_verts = [bm.verts.new((cx + x * STUD, cy + y0_s * STUD, cz + z * STUD)) for x, z in pts_xz_s]
    b_verts = [bm.verts.new((cx + x * STUD, cy + y1_s * STUD, cz + z * STUD)) for x, z in pts_xz_s]
    n = len(pts_xz_s)
    faces = [bm.faces.new(f_verts), bm.faces.new(list(reversed(b_verts)))]
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new([f_verts[j], f_verts[i], b_verts[i], b_verts[j]]))
    for f in faces:
        f.material_index = mat_index


def add_extruded_ring_y(bm, outer_xz_s, inner_xz_s, y0_s, y1_s, mat_index=0):
    """Build a watertight hollow ring/gear extruded along Y (equal vertex counts outer & inner)."""
    assert len(outer_xz_s) == len(inner_xz_s)
    n = len(outer_xz_s)
    of = [bm.verts.new((x * STUD, y0_s * STUD, z * STUD)) for x, z in outer_xz_s]
    ob = [bm.verts.new((x * STUD, y1_s * STUD, z * STUD)) for x, z in outer_xz_s]
    inf = [bm.verts.new((x * STUD, y0_s * STUD, z * STUD)) for x, z in inner_xz_s]
    inb = [bm.verts.new((x * STUD, y1_s * STUD, z * STUD)) for x, z in inner_xz_s]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        # Outer rim, inner bore, front face, back face
        faces.append(bm.faces.new([of[i], of[j], ob[j], ob[i]]))
        faces.append(bm.faces.new([inf[j], inf[i], inb[i], inb[j]]))
        faces.append(bm.faces.new([of[j], of[i], inf[i], inf[j]]))
        faces.append(bm.faces.new([ob[i], ob[j], inb[j], inb[i]]))
    for f in faces:
        f.material_index = mat_index


def make_obj(name, bm, materials, location_s=(0.0, 0.0, 0.0), smooth_angle_deg=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = (location_s[0] * STUD, location_s[1] * STUD, location_s[2] * STUD)
    for m in materials:
        obj.data.materials.append(m)

    if smooth_angle_deg is not None:
        # Smooth faces gently on curved props while keeping sharp angles crisp via edge split/smooth flags
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj


def smart_unwrap_multi(objs, angle_deg=55.0, margin=0.012):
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


def validate_objects(objs, max_total_tris):
    results = []
    total_tris = 0
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        # Ensure every closed connected island individually has positive signed volume (outward normals)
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
            # Signed volume of this closed island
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

        dims = [round(d / STUD, 2) for d in o.dimensions]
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
            "signedVolumeM3": round(vol, 4),
            "dimensionsStuds": dims,
            "pivotStuds": [round(v / STUD, 2) for v in o.location],
        }
        results.append(info)
        print(
            f"  [OK] {o.name:24s} tris={tris:4d} islands={isl:3d} nm={nm} inv={inv} dims={dims}"
        )
    if total_tris > max_total_tris:
        raise ValueError(f"Combined tris {total_tris} > budget {max_total_tris}")
    print(f"  TOTAL TRIS: {total_tris} / {max_total_tris}")
    return total_tris, results


# ===========================================================================
# Grounded Matte 1996/1978 Procedural Materials (sRGB -> Linear!)
# ===========================================================================
def _wire_ao(nt, col_sock, ao_dist_m=0.25, ao_strength=0.45):
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
    ao.only_local = True
    ao.inputs["Distance"].default_value = ao_dist_m
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(ramp.color_ramp, [
        (0.0, (1.0 - ao_strength, 1.0 - ao_strength, 1.0 - ao_strength, 1.0)),
        (0.86, (1.0, 1.0, 1.0, 1.0)),
    ])
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 1.0
    nt.links.new(col_sock, mx.inputs[6])
    nt.links.new(ramp.outputs["Color"], mx.inputs[7])
    return mx.outputs[2]


def make_rusted_iron_mat(name, base_hex="#3F3A36", rust_dark="#5A3929", rust_mid="#7A4C33",
                         rough_lo=0.72, rough_hi=0.93, metallic=0.22, rust_bias=0.52,
                         streak_scale_z=0.35, ao_dist_m=0.28):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.4, 2.4, streak_scale_z * 2.4)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    n_patch = nt.nodes.new("ShaderNodeTexNoise")
    n_patch.inputs["Scale"].default_value = 3.2
    n_patch.inputs["Detail"].default_value = 8.0
    n_patch.inputs["Roughness"].default_value = 0.72
    n_patch.inputs["Distortion"].default_value = 0.25
    nt.links.new(mp.outputs["Vector"], n_patch.inputs["Vector"])

    n_fine = nt.nodes.new("ShaderNodeTexNoise")
    n_fine.inputs["Scale"].default_value = 22.0
    n_fine.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_fine.inputs["Vector"])

    rc_steel = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc_steel.color_ramp, [
        (0.20, kl.hex_to_linear("#2E2C2B")),
        (0.58, kl.hex_to_linear(base_hex)),
        (0.88, kl.hex_to_linear("#5B5853")),
    ])
    nt.links.new(n_fine.outputs["Fac"], rc_steel.inputs["Fac"])

    rc_rust = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc_rust.color_ramp, [
        (0.25, kl.hex_to_linear(rust_dark)),
        (0.68, kl.hex_to_linear(rust_mid)),
        (0.92, kl.hex_to_linear("#8D5B3C")),
    ])
    nt.links.new(n_patch.outputs["Fac"], rc_rust.inputs["Fac"])

    r_mask = nt.nodes.new("ShaderNodeValToRGB")
    lo = max(0.05, rust_bias - 0.14)
    hi = min(0.95, rust_bias + 0.16)
    set_ramp_stops(r_mask.color_ramp, [
        (lo, (0.0, 0.0, 0.0, 1.0)),
        (hi, (0.92, 0.92, 0.92, 1.0)),
    ])
    nt.links.new(n_patch.outputs["Fac"], r_mask.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(r_mask.outputs["Color"], mx.inputs["Factor"])
    nt.links.new(rc_steel.outputs["Color"], mx.inputs[6])
    nt.links.new(rc_rust.outputs["Color"], mx.inputs[7])

    col_ao = _wire_ao(nt, mx.outputs[2], ao_dist_m=ao_dist_m, ao_strength=0.52)
    nt.links.new(col_ao, bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.25
    mr.inputs["From Max"].default_value = 0.80
    mr.inputs["To Min"].default_value = rough_lo
    mr.inputs["To Max"].default_value = rough_hi
    nt.links.new(n_patch.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(n_fine.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_painted_oxide_metal_mat(name, paint_hex="#73392E", chip_hex="#3F3631", rust_hex="#5C3D2D",
                                 rough_lo=0.78, rough_hi=0.95, metallic=0.14):
    """Chipped weathered red-oxide cast-iron paint (strictly matte, muted rural oxide — zero bright red!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 9.0
    n1.inputs["Detail"].default_value = 8.0
    n1.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 26.0
    n2.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.28, kl.hex_to_linear(chip_hex)),
        (0.45, kl.hex_to_linear(rust_hex)),
        (0.60, kl.hex_to_linear(paint_hex)),
        (0.88, kl.hex_to_linear("#834538")),
    ])
    nt.links.new(n1.outputs["Fac"], rc.inputs["Fac"])

    col_ao = _wire_ao(nt, rc.outputs["Color"], ao_dist_m=0.18, ao_strength=0.45)
    nt.links.new(col_ao, bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.25
    mr.inputs["From Max"].default_value = 0.80
    mr.inputs["To Min"].default_value = rough_hi
    mr.inputs["To Max"].default_value = rough_lo
    nt.links.new(n1.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.20
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(n2.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_aged_brass_mat(name, hi_hex="#8C7448", lo_hex="#4A3F2B", rough_lo=0.58, rough_hi=0.80, metallic=0.45):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 18.0
    n.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.28, kl.hex_to_linear(lo_hex)),
        (0.75, kl.hex_to_linear(hi_hex)),
    ])
    nt.links.new(n.outputs["Fac"], rc.inputs["Fac"])
    nt.links.new(_wire_ao(nt, rc.outputs["Color"], 0.12, 0.40), bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough_lo
    mr.inputs["To Max"].default_value = rough_hi
    nt.links.new(n.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def make_mossy_volcanic_stone_mat(name, max_h_studs=6.0, base_hi="#7A7972", base_mid="#5E5D57", base_lo="#42423D",
                                  moss_dark="#38442C", moss_light="#4F5E3C", moss_strength=0.68, ao_dist_m=0.55):
    """Ancient Central Javanese volcanic andesite with vertical rainwater grime & height-biased damp moss."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])

    # Volcanic porous rock grain
    n_macro = nt.nodes.new("ShaderNodeTexNoise")
    n_macro.inputs["Scale"].default_value = 1.6
    n_macro.inputs["Detail"].default_value = 8.0
    n_macro.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n_macro.inputs["Vector"])

    n_pores = nt.nodes.new("ShaderNodeTexVoronoi")
    n_pores.inputs["Scale"].default_value = 22.0
    nt.links.new(tc.outputs["Object"], n_pores.inputs["Vector"])

    n_grit = nt.nodes.new("ShaderNodeTexNoise")
    n_grit.inputs["Scale"].default_value = 14.0
    n_grit.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n_grit.inputs["Vector"])

    rc_stone = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc_stone.color_ramp, [
        (0.20, kl.hex_to_linear(base_lo)),
        (0.55, kl.hex_to_linear(base_mid)),
        (0.86, kl.hex_to_linear(base_hi)),
    ])
    nt.links.new(n_macro.outputs["Fac"], rc_stone.inputs["Fac"])

    # Vertical damp streak moss noise
    mp_st = nt.nodes.new("ShaderNodeMapping")
    mp_st.inputs["Scale"].default_value = (1.6, 1.6, 0.45)
    nt.links.new(tc.outputs["Object"], mp_st.inputs["Vector"])

    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 2.6
    n_moss.inputs["Detail"].default_value = 9.0
    n_moss.inputs["Roughness"].default_value = 0.78
    n_moss.inputs["Distortion"].default_value = 0.35
    nt.links.new(mp_st.outputs["Vector"], n_moss.inputs["Vector"])

    # Stronger moss near floor AND on upward-facing ledges
    z_mr = nt.nodes.new("ShaderNodeMapRange")
    z_mr.clamp = True
    z_mr.inputs["From Min"].default_value = 0.0
    z_mr.inputs["From Max"].default_value = max_h_studs * STUD
    z_mr.inputs["To Min"].default_value = 1.05
    z_mr.inputs["To Max"].default_value = 0.38
    nt.links.new(sep.outputs["Z"], z_mr.inputs["Value"])

    up_mr = nt.nodes.new("ShaderNodeMapRange")
    up_mr.clamp = True
    up_mr.inputs["From Min"].default_value = 0.25
    up_mr.inputs["From Max"].default_value = 0.85
    up_mr.inputs["To Min"].default_value = 0.72
    up_mr.inputs["To Max"].default_value = 1.25
    nt.links.new(sep_n.outputs["Z"], up_mr.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    nt.links.new(z_mr.outputs["Result"], m1.inputs[0])
    nt.links.new(up_mr.outputs["Result"], m1.inputs[1])

    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(n_moss.outputs["Fac"], m2.inputs[1])

    rm_mask = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rm_mask.color_ramp, [
        (0.28, (0.0, 0.0, 0.0, 1.0)),
        (0.46, (moss_strength, moss_strength, moss_strength, 1.0)),
        (0.68, (min(0.95, moss_strength + 0.18), min(0.95, moss_strength + 0.18), min(0.95, moss_strength + 0.18), 1.0)),
    ])
    nt.links.new(m2.outputs["Value"], rm_mask.inputs["Fac"])

    rc_moss = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc_moss.color_ramp, [
        (0.25, kl.hex_to_linear(moss_dark)),
        (0.76, kl.hex_to_linear(moss_light)),
    ])
    nt.links.new(n_grit.outputs["Fac"], rc_moss.inputs["Fac"])

    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(rm_mask.outputs["Color"], mx.inputs["Factor"])
    nt.links.new(rc_stone.outputs["Color"], mx.inputs[6])
    nt.links.new(rc_moss.outputs["Color"], mx.inputs[7])

    col_ao = _wire_ao(nt, mx.outputs[2], ao_dist_m=ao_dist_m, ao_strength=0.58)
    nt.links.new(col_ao, bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.87
    mr.inputs["To Max"].default_value = 0.96
    nt.links.new(n_grit.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    # Combine coarse grit & porous stone bump
    mb = nt.nodes.new("ShaderNodeMath"); mb.operation = "MULTIPLY_ADD"
    mb.inputs[1].default_value = 0.65
    nt.links.new(n_grit.outputs["Fac"], mb.inputs[0])
    nt.links.new(n_pores.outputs["Distance"], mb.inputs[2])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.34
    bmp.inputs["Distance"].default_value = 0.018
    nt.links.new(mb.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_wood_mat(name, hi_hex="#68513B", mid_hex="#4D3B2B", lo_hex="#33261C", rough=0.90):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (12.0, 2.5, 2.5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 3.5
    n.inputs["Detail"].default_value = 8.0
    n.inputs["Distortion"].default_value = 0.8
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.20, kl.hex_to_linear(lo_hex)),
        (0.55, kl.hex_to_linear(mid_hex)),
        (0.86, kl.hex_to_linear(hi_hex)),
    ])
    nt.links.new(n.outputs["Fac"], rc.inputs["Fac"])
    nt.links.new(_wire_ao(nt, rc.outputs["Color"], 0.14, 0.42), bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.18
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(n.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_woven_bamboo_mat(name, hi_hex="#9B8257", lo_hex="#635035"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.90
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    w1 = nt.nodes.new("ShaderNodeTexWave")
    w1.wave_type = "BANDS"
    w1.bands_direction = "X"
    w1.inputs["Scale"].default_value = 26.0
    w1.inputs["Distortion"].default_value = 0.6
    nt.links.new(mp.outputs["Vector"], w1.inputs["Vector"])

    w2 = nt.nodes.new("ShaderNodeTexWave")
    w2.wave_type = "BANDS"
    w2.bands_direction = "Y"
    w2.inputs["Scale"].default_value = 26.0
    w2.inputs["Distortion"].default_value = 0.6
    nt.links.new(mp.outputs["Vector"], w2.inputs["Vector"])

    mxw = nt.nodes.new("ShaderNodeMath"); mxw.operation = "MULTIPLY"
    nt.links.new(w1.outputs["Fac"], mxw.inputs[0])
    nt.links.new(w2.outputs["Fac"], mxw.inputs[1])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.18, kl.hex_to_linear(lo_hex)),
        (0.75, kl.hex_to_linear(hi_hex)),
    ])
    nt.links.new(mxw.outputs["Value"], rc.inputs["Fac"])
    nt.links.new(_wire_ao(nt, rc.outputs["Color"], 0.14, 0.44), bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.30
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(mxw.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_mottled_matte_mat(name, hi_hex, mid_hex, lo_hex, scale=14.0, rough=0.92, bump_str=0.18, ao_dist=0.15):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 7.0
    n.inputs["Roughness"].default_value = 0.68
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    rc = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(rc.color_ramp, [
        (0.20, kl.hex_to_linear(lo_hex)),
        (0.55, kl.hex_to_linear(mid_hex)),
        (0.85, kl.hex_to_linear(hi_hex)),
    ])
    nt.links.new(n.outputs["Fac"], rc.inputs["Fac"])
    nt.links.new(_wire_ao(nt, rc.outputs["Color"], ao_dist, 0.44), bsdf.inputs["Base Color"])

    if bump_str > 0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.008
        nt.links.new(n.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_aged_glass_mat(name, tint_hex="#D9C39B", alpha=0.26, rough=0.09):
    """Translucent smoky-amber hurricane glass (BLENDED, Transmission=0 for crisp clean renders!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = kl.hex_to_linear(tint_hex)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Alpha"].default_value = alpha
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.0
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.48
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    return mat


# ===========================================================================
# Cycles PBR Baker & GLB Exporter (Multi-Part Pivot-Safe!)
# ===========================================================================
def bake_objects_pbr(objs, atlas_name, tex_size=1024, metallic_val=0.0, bake_metallic=False,
                     hide_others=None, normal_strength=0.90):
    kl.ensure_dir(TEX_DIR)
    col_path = os.path.join(TEX_DIR, f"{atlas_name}_color.png")
    rgh_path = os.path.join(TEX_DIR, f"{atlas_name}_roughness.png")
    nrm_path = os.path.join(TEX_DIR, f"{atlas_name}_normal.png")

    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 8
    sc.cycles.use_denoising = False
    sc.render.bake.margin = max(4, tex_size // 128)
    sc.render.bake.use_clear = True
    sc.render.bake.use_pass_direct = False
    sc.render.bake.use_pass_indirect = False
    sc.render.bake.use_pass_color = True

    hidden_saved = []
    if hide_others:
        for ho in hide_others:
            hidden_saved.append((ho, ho.hide_render))
            ho.hide_render = True

    def _run_bake(btype, path, cs):
        img = bpy.data.images.new(f"tmp_{atlas_name}_{btype}", tex_size, tex_size, alpha=False)
        img.colorspace_settings.name = cs
        used_mats = set()
        for o in objs:
            for m in o.data.materials:
                if m and m.use_nodes:
                    used_mats.add(m)
        temp_nodes = []
        for m in used_mats:
            nt = m.node_tree
            tn = nt.nodes.new("ShaderNodeTexImage")
            tn.image = img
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

    print(f"  Baking {atlas_name} ({tex_size}x{tex_size})...")
    _run_bake("DIFFUSE", col_path, "sRGB")
    _run_bake("ROUGHNESS", rgh_path, "Non-Color")
    _run_bake("NORMAL", nrm_path, "Non-Color")

    for ho, prev in hidden_saved:
        ho.hide_render = prev

    # Bind single baked PBR material across objs
    bmat = bpy.data.materials.new(f"Mat_{atlas_name}")
    bmat.use_nodes = True
    nt = bmat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic_val
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    ic = bpy.data.images.load(col_path, check_existing=False); ic.colorspace_settings.name = "sRGB"
    tc_n = nt.nodes.new("ShaderNodeTexImage"); tc_n.image = ic
    nt.links.new(tc_n.outputs["Color"], bsdf.inputs["Base Color"])

    ir = bpy.data.images.load(rgh_path, check_existing=False); ir.colorspace_settings.name = "Non-Color"
    tr_n = nt.nodes.new("ShaderNodeTexImage"); tr_n.image = ir
    nt.links.new(tr_n.outputs["Color"], bsdf.inputs["Roughness"])

    inrm = bpy.data.images.load(nrm_path, check_existing=False); inrm.colorspace_settings.name = "Non-Color"
    tn_n = nt.nodes.new("ShaderNodeTexImage"); tn_n.image = inrm
    nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = normal_strength
    nt.links.new(tn_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(bmat)

    return {"color": col_path, "roughness": rgh_path, "normal": nrm_path}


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
        export_apply=False,   # Preserve exact local origins/pivots for Luau animation & pickups!
        export_yup=True,
    )
    return os.path.getsize(out_path)


# ===========================================================================
# Neutral Overcast Softbox Studio Preview Renderer
# ===========================================================================
def setup_studio_render(center_m, radius_m, res_x=960, res_y=720, samples=24):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.25

    # Neutral cool overcast backdrop matching Desa Jagad Liya mood (readable silhouettes, zero harsh black!)
    world = bpy.data.worlds.get("GS_PreviewWorld") or bpy.data.worlds.new("GS_PreviewWorld")
    sc.world = world
    world.use_nodes = True
    wnt = world.node_tree; wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    bg = wnt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = kl.hex_to_linear("#6F7E86")
    bg.inputs["Strength"].default_value = 0.95
    wnt.links.new(bg.outputs["Background"], wout.inputs["Surface"])

    # Clean matte neutral studio ground plane strictly below Z = -0.002m
    bpy.ops.mesh.primitive_plane_add(size=max(24.0, radius_m * 16.0), location=(center_m.x, center_m.y, -0.002))
    gnd = bpy.context.active_object
    gnd.name = "_PreviewGround"
    gm = kl.make_matte_material("_PreviewGroundMat", "#474B4C", roughness=0.95, metallic=0.0)
    gnd.data.materials.append(gm)

    # Soft 3-point neutral studio lights (key warm overcast + cool fill + gentle rim)
    def _add_area(name, loc, target, energy, size, col_hex):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = kl.hex_to_linear(col_hex)[:3]
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc
        direction = (target - lo.location).normalized()
        lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return lo

    scale_e = max(1.0, (radius_m / 1.5) ** 2)
    l_key = _add_area("_Key", center_m + Vector((-radius_m * 2.2, -radius_m * 2.6, radius_m * 2.5)), center_m, 260.0 * scale_e, radius_m * 2.2, "#F6E9D6")
    l_fill = _add_area("_Fill", center_m + Vector((radius_m * 2.8, -radius_m * 1.6, radius_m * 1.4)), center_m, 115.0 * scale_e, radius_m * 2.8, "#C6D8E4")
    l_rim = _add_area("_Rim", center_m + Vector((radius_m * 0.6, radius_m * 3.0, radius_m * 2.2)), center_m, 150.0 * scale_e, radius_m * 2.0, "#DDE6EC")

    cam_d = bpy.data.cameras.new("_PreviewCam")
    cam_d.lens = 45.0
    cam_o = bpy.data.objects.new("_PreviewCam", cam_d)
    bpy.context.collection.objects.link(cam_o)
    sc.camera = cam_o
    return cam_o, [gnd, l_key, l_fill, l_rim, cam_o]


def render_views(objs, asset_slug, views, res_x=960, res_y=720, samples=24):
    """Render list of views: [(suffix, dir_vec, dist_mult, ortho_bool, look_offset_s), ...]."""
    kl.ensure_dir(RENDER_DIR)
    # Compute combined world bbox in meters
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for corner in o.bound_box:
            wc = o.matrix_world @ Vector(corner)
            mn.x = min(mn.x, wc.x); mn.y = min(mn.y, wc.y); mn.z = min(mn.z, wc.z)
            mx.x = max(mx.x, wc.x); mx.y = max(mx.y, wc.y); mx.z = max(mx.z, wc.z)
    center = (mn + mx) * 0.5
    ext = mx - mn
    radius = max(ext.length * 0.5, 0.25)

    cam_o, tmp_objs = setup_studio_render(center, radius, res_x, res_y, samples)
    sc = bpy.context.scene
    rendered = []
    for suffix, dir_v, dist_mult, is_ortho, off_s in views:
        target = center + Vector(off_s) * STUD
        vdir = Vector(dir_v).normalized()
        if is_ortho:
            cam_o.data.type = "ORTHO"
            cam_o.data.ortho_scale = max(ext.x, ext.y, ext.z) * dist_mult
            cam_o.location = target + vdir * (radius * 4.5)
        else:
            cam_o.data.type = "PERSP"
            cam_o.data.lens = 45.0
            cam_o.location = target + vdir * (radius * dist_mult)
        look_dir = (target - cam_o.location).normalized()
        cam_o.rotation_euler = look_dir.to_track_quat("-Z", "Y").to_euler()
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
# ASSET 1: goa_sela_gate1_kit
# Tunnel opening ~12.0W x 13.0H studs; frame + sliding grate + winch box
# + separate removable pickup parts: batang_tuas_1978 & roda_gigi_1978
# ===========================================================================
def build_gate1_kit():
    print("\n=== Building 1/6: goa_sela_gate1_kit ===")
    reset_scene_clean()
    mat_frame = make_rusted_iron_mat("G1_Frame", base_hex="#36322E", rust_dark="#543627", rust_mid="#734730", metallic=0.22, rust_bias=0.50)
    mat_bars = make_rusted_iron_mat("G1_Bars", base_hex="#3E3A36", rust_dark="#5E3C2A", rust_mid="#7C4E35", metallic=0.26, rust_bias=0.45)
    mat_wood = make_wood_mat("G1_HandleWood", hi_hex="#5E4632", mid_hex="#433122", lo_hex="#2B1F16", rough=0.90)
    mat_bolt = make_rusted_iron_mat("G1_DarkIron", base_hex="#2D2A28", rust_dark="#4B3123", rust_mid="#62402C", metallic=0.30, rust_bias=0.38)

    OPEN_W = 12.0
    OPEN_H = 13.0
    JAMB_X = OPEN_W * 0.5 + 0.42   # inner clear = 12.0 studs!
    FRAME_DEPTH = 1.65

    # --- Part A: gate_frame ---
    bm_f = bmesh.new()
    # Heavy concrete/iron bottom threshold sill track (13.6W x 1.75D x 0.36H)
    add_box(bm_f, (OPEN_W + 1.85, FRAME_DEPTH + 0.14, 0.36), (0.0, 0.0, 0.18), bevel_s=0.04, mat_index=3)
    # Recessed twin guide rails atop threshold sill
    for ry in (-0.34, 0.34):
        add_box(bm_f, (OPEN_W + 0.40, 0.18, 0.18), (0.0, ry, 0.44), bevel_s=0.02, mat_index=0)

    # Left & right vertical steel C-channel / H-beam jambs
    jamb_h = OPEN_H + 0.45
    jamb_cz = 0.36 + jamb_h * 0.5
    for sx in (-1.0, 1.0):
        jx = sx * JAMB_X
        # Outer web plate
        add_box(bm_f, (0.28, FRAME_DEPTH - 0.10, jamb_h), (jx + sx * 0.24, 0.0, jamb_cz), mat_index=0)
        # Front & rear channel flanges forming sliding track slot
        add_box(bm_f, (0.76, 0.24, jamb_h), (jx, -0.58, jamb_cz), bevel_s=0.03, mat_index=0)
        add_box(bm_f, (0.76, 0.24, jamb_h), (jx, +0.58, jamb_cz), bevel_s=0.03, mat_index=0)
        # Heavy base anchor footplate + 4 bolt heads
        add_box(bm_f, (1.25, 2.05, 0.24), (jx + sx * 0.16, 0.0, 0.12), bevel_s=0.03, mat_index=3)
        for bx in (-0.36, 0.48):
            for by in (-0.74, 0.74):
                add_cone(bm_f, 0.09, 0.09, 0.14, (jx + sx * bx, by, 0.30), segs=6, mat_index=3)
        # Side mounting flange ears every 3.8 studs for bolting into cave rock!
        for ez in (2.8, 6.6, 10.4):
            add_box(bm_f, (0.72, 0.90, 0.52), (jx + sx * 0.62, 0.0, ez), bevel_s=0.03, mat_index=3)
            add_cone(bm_f, 0.08, 0.08, 0.16, (jx + sx * 0.84, -0.32, ez), segs=6, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=3)

    # Top heavy riveted double lintel beam (clear head height = OPEN_H = 13.0 studs)
    lintel_w = OPEN_W + 2.35
    lintel_z = OPEN_H + 0.62
    add_box(bm_f, (lintel_w, 0.30, 1.05), (0.0, -0.60, lintel_z), bevel_s=0.03, mat_index=0)
    add_box(bm_f, (lintel_w, 0.30, 1.05), (0.0, +0.60, lintel_z), bevel_s=0.03, mat_index=0)
    add_box(bm_f, (lintel_w + 0.16, FRAME_DEPTH + 0.10, 0.24), (0.0, 0.0, lintel_z + 0.62), bevel_s=0.03, mat_index=3)
    # Center bearing block & gusset brackets under lintel top
    for gx in (-5.6, 0.0, 5.6):
        add_box(bm_f, (0.48, 0.98, 0.42), (gx, 0.0, lintel_z - 0.15), mat_index=3)
    # Diagonal top corner knee gussets (kept clear of 90% doorway head clearance!)
    for sx in (-1.0, 1.0):
        add_beam(bm_f, (sx * (JAMB_X - 0.32), -0.58, OPEN_H - 1.15), (sx * (JAMB_X - 1.55), -0.58, OPEN_H + 0.18), 0.20, 0.20, mat_index=3)
        add_beam(bm_f, (sx * (JAMB_X - 0.32), +0.58, OPEN_H - 1.15), (sx * (JAMB_X - 1.55), +0.58, OPEN_H + 0.18), 0.20, 0.20, mat_index=3)
    # Front lintel rivet heads
    for rx in (-5.8, -4.0, -2.2, -0.4, 1.4, 3.2, 5.0):
        add_cone(bm_f, 0.075, 0.075, 0.10, (rx, -0.78, lintel_z + 0.24), segs=6, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=3)
        add_cone(bm_f, 0.075, 0.075, 0.10, (rx, -0.78, lintel_z - 0.24), segs=6, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=3)

    # Overhead chain/cable rack sheave housing above lintel
    for sx in (-3.2, 3.2):
        add_box(bm_f, (0.68, 0.72, 0.62), (sx, -0.22, lintel_z + 1.04), bevel_s=0.04, mat_index=3)
        add_cone(bm_f, 0.34, 0.34, 0.22, (sx, -0.22, lintel_z + 1.15), segs=10, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=0)

    gate_frame = make_obj("gate_frame", bm_f, [mat_frame, mat_bars, mat_wood, mat_bolt])

    # --- Part B: gate_bars (sliding barred grate, pivot at bottom-center of leaf) ---
    bm_b = bmesh.new()
    leaf_w = OPEN_W - 0.26
    leaf_h = OPEN_H - 0.72
    # Heavy outer vertical slide shoes (ride inside C-channels!)
    for sx in (-1.0, 1.0):
        add_box(bm_b, (0.44, 0.42, leaf_h), (sx * (leaf_w * 0.5 - 0.22), 0.0, leaf_h * 0.5), bevel_s=0.03, mat_index=3)
    # 4 heavy horizontal riveted lock-bars
    for hz in (0.28, 3.85, 7.65, leaf_h - 0.28):
        add_box(bm_b, (leaf_w - 0.06, 0.48, 0.42), (0.0, 0.0, hz), bevel_s=0.03, mat_index=3)
    # 13 sturdy vertical steel prison bars with collar rings where they pass through mid bars
    num_bars = 13
    for i in range(num_bars):
        bx = -leaf_w * 0.5 + 0.90 + i * ((leaf_w - 1.80) / (num_bars - 1))
        add_cone(bm_b, 0.125, 0.125, leaf_h - 0.36, (bx, 0.0, leaf_h * 0.5), segs=8, mat_index=1)
        for cz in (3.85, 7.65):
            add_cone(bm_b, 0.19, 0.19, 0.24, (bx, 0.0, cz), segs=8, mat_index=3)
    # Top lifting yoke lugs & vertical hoist rack stub bars
    for lx in (-3.2, 3.2):
        add_box(bm_b, (0.56, 0.56, 0.65), (lx, 0.0, leaf_h + 0.26), bevel_s=0.03, mat_index=3)
        add_cone(bm_b, 0.095, 0.095, 1.85, (lx, 0.0, leaf_h + 1.15), segs=6, mat_index=1)
    # Subtle lower X-kick braces in bottom panel for period industrial look
    add_beam(bm_b, (-leaf_w * 0.44, -0.18, 0.52), (-leaf_w * 0.12, -0.18, 3.60), 0.14, 0.10, mat_index=3)
    add_beam(bm_b, (leaf_w * 0.44, -0.18, 0.52), (leaf_w * 0.12, -0.18, 3.60), 0.14, 0.10, mat_index=3)

    gate_bars = make_obj("gate_bars", bm_b, [mat_frame, mat_bars, mat_wood, mat_bolt], location_s=(0.0, 0.0, 0.42))

    # --- Part C: winch_box (mounted on right jamb face, facing -Y!) ---
    bm_w = bmesh.new()
    # Heavy bolted cast-iron mounting backplate
    add_box(bm_w, (1.85, 0.24, 2.75), (0.0, 0.22, 0.0), bevel_s=0.03, mat_index=0)
    # Side flanged gearbox cheeks forming recessed open bay where roda_gigi_1978 seats!
    for cx in (-0.72, 0.72):
        add_box(bm_w, (0.28, 1.05, 2.35), (cx, -0.32, 0.0), bevel_s=0.03, mat_index=3)
    # Top & bottom housing cowls
    add_box(bm_w, (1.72, 1.08, 0.26), (0.0, -0.32, 1.14), bevel_s=0.03, mat_index=3)
    add_box(bm_w, (1.72, 1.08, 0.26), (0.0, -0.32, -1.14), bevel_s=0.03, mat_index=3)
    # Center exposed keyed gear shaft (pointing forward -Y so roda_gigi_1978 slips onto it!)
    add_cone(bm_w, 0.20, 0.20, 0.92, (0.0, -0.45, 0.25), segs=10, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=1)
    add_box(bm_w, (0.12, 0.45, 0.09), (0.0, -0.68, 0.42), mat_index=3)
    # Lower lever socket boss + hinged ratchet pawl stub
    add_cone(bm_w, 0.26, 0.26, 0.52, (0.48, -0.62, -0.62), segs=8, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=3)
    add_beam(bm_w, (-0.52, -0.68, 0.85), (-0.12, -0.68, 0.65), 0.16, 0.20, mat_index=3)
    # Vertical steel conduit/cable rod from winch box up to lintel sheave
    add_cone(bm_w, 0.08, 0.08, 8.20, (0.0, -0.05, 5.10), segs=6, mat_index=1)
    # Corner anchor bolts
    for bx in (-0.72, 0.72):
        for bz in (-1.14, 1.14):
            add_cone(bm_w, 0.085, 0.085, 0.14, (bx, -0.88, bz), segs=6, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=3)

    winch_box = make_obj("winch_box", bm_w, [mat_frame, mat_bars, mat_wood, mat_bolt], location_s=(JAMB_X + 1.05, -0.58, 4.45))

    # --- Part D: batang_tuas_1978 (separate removable pickup part!) ---
    # Local origin centered at socket pivot so players/Luau slot it directly onto winch_box!
    bm_l = bmesh.new()
    # Forged square-to-round slotted mounting tang/collar at base (Z = -0.35..0.45)
    add_box(bm_l, (0.42, 0.42, 0.68), (0.0, 0.0, 0.02), bevel_s=0.04, mat_index=3)
    add_cone(bm_l, 0.22, 0.17, 0.34, (0.0, 0.0, 0.48), segs=8, mat_index=3)
    # Subtle pin hole boss on tang
    add_cone(bm_l, 0.11, 0.11, 0.54, (0.0, 0.0, -0.06), segs=8, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=1)
    # Forged tapered lever shaft (~3.1 studs total length!)
    add_cone(bm_l, 0.13, 0.10, 1.85, (0.0, 0.0, 1.50), segs=8, mat_index=1)
    # Slight dog-leg shoulder collar transitioning to grip
    add_cone(bm_l, 0.155, 0.14, 0.22, (0.0, 0.0, 2.48), segs=8, mat_index=3)
    # Worn hardwood/wrapped ergonomic handle grip + end pommel cap
    add_cone(bm_l, 0.165, 0.185, 0.52, (0.0, 0.0, 2.82), segs=10, mat_index=2)
    add_cone(bm_l, 0.185, 0.155, 0.48, (0.0, 0.0, 3.30), segs=10, mat_index=2)
    add_cone(bm_l, 0.175, 0.13, 0.16, (0.0, 0.0, 3.58), segs=10, mat_index=3)

    batang_tuas = make_obj("batang_tuas_1978", bm_l, [mat_frame, mat_bars, mat_wood, mat_bolt],
                           location_s=(JAMB_X + 3.15, -1.65, 0.36))

    # --- Part E: roda_gigi_1978 (separate removable spoked cast-iron gear wheel!) ---
    # Local origin dead-center on gear axis (axis along Y in Blender -> rotates around Z/front!)
    bm_gr = bmesh.new()
    n_teeth = 14
    r_bore = 0.22
    r_hub = 0.42
    r_web_in = 0.40
    r_rim_in = 0.94
    r_root = 1.16
    r_tip = 1.44
    thick_rim = 0.24  # half = 0.12
    hy = thick_rim

    # Central raised keyed hub collar
    add_cone(bm_gr, r_hub, r_hub, thick_rim * 1.9, (0.0, 0.0, 0.0), segs=12, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=3)
    # 4 chamfered spokes connecting hub to inner rim
    for i in range(4):
        ang = i * (math.pi * 0.5) + math.pi * 0.25
        p1 = (r_hub * 0.72 * math.cos(ang), 0.0, r_hub * 0.72 * math.sin(ang))
        p2 = ((r_rim_in + 0.08) * math.cos(ang), 0.0, (r_rim_in + 0.08) * math.sin(ang))
        add_beam(bm_gr, p1, p2, 0.24, thick_rim * 0.78, mat_index=1, bevel_s=0.02)

    # Outer toothed rim ring (hollow extruded ring with 14 crisp involute-style trapezoidal teeth!)
    pts_out = []
    pts_in = []
    segs_per_tooth = 4
    total_pts = n_teeth * segs_per_tooth
    for k in range(total_pts):
        ti = k // segs_per_tooth
        sub = k % segs_per_tooth
        base_a = 2.0 * math.pi * ti / n_teeth
        step_a = 2.0 * math.pi / n_teeth
        if sub == 0:
            a, r = base_a + step_a * 0.06, r_root
        elif sub == 1:
            a, r = base_a + step_a * 0.22, r_tip
        elif sub == 2:
            a, r = base_a + step_a * 0.50, r_tip
        else:
            a, r = base_a + step_a * 0.66, r_root
        pts_out.append((r * math.cos(a), r * math.sin(a)))
        pts_in.append((r_rim_in * math.cos(a), r_rim_in * math.sin(a)))
    add_extruded_ring_y(bm_gr, pts_out, pts_in, -hy, +hy, mat_index=1)

    # Subtle recessed hub bore flange ring on both sides
    for sy in (-1.0, 1.0):
        add_torus(bm_gr, (0.0, sy * (hy + 0.10), 0.0), maj_r=0.31, min_r=0.055,
                  maj_segs=12, min_segs=6, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=3)

    roda_gigi = make_obj("roda_gigi_1978", bm_gr, [mat_frame, mat_bars, mat_wood, mat_bolt],
                         location_s=(JAMB_X + 3.15, -3.05, r_tip))

    objs = [gate_frame, gate_bars, winch_box, batang_tuas, roda_gigi]
    smart_unwrap_multi(objs, angle_deg=55.0, margin=0.010)
    total_tris, parts_meta = validate_objects(objs, max_total_tris=5200)
    tex = bake_objects_pbr(objs, "goa_sela_gate1_kit", tex_size=1024, metallic_val=0.22)

    glb_path = os.path.join(MESH_DIR, "goa_sela_gate1_kit.glb")
    glb_bytes = export_multi_glb(objs, glb_path)
    renders = render_views(objs, "goa_sela_gate1_kit", [
        ("3q", (-0.58, -1.0, 0.34), 1.55, False, (0.9, 0.0, -0.3)),
        ("front", (0.0, -1.0, 0.04), 1.18, True, (0.8, 0.0, 0.0)),
        ("detail", (0.45, -1.0, 0.25), 0.72, False, (JAMB_X + 1.85, -1.4, -3.2)),
    ], res_x=960, res_y=720, samples=20)
    return {
        "asset": "goa_sela_gate1_kit",
        "glb": glb_path,
        "glbKB": round(glb_bytes / 1024, 1),
        "totalTriangles": total_tris,
        "parts": parts_meta,
        "textures": tex,
        "renders": renders,
    }


# ===========================================================================
# ASSET 2: goa_sela_valve_stand
# 1978 heavy cast-iron dam drainage standpipe + separate red-oxide valve_wheel
# Height ~4.2 studs (1.18m), centered pivot on wheel for Luau rotation!
# ===========================================================================
def build_valve_stand():
    print("\n=== Building 2/6: goa_sela_valve_stand ===")
    reset_scene_clean()
    mat_iron = make_rusted_iron_mat("VS_CastIron", base_hex="#3A3835", rust_dark="#543828", rust_mid="#6E4730",
                                    metallic=0.24, rust_bias=0.54, ao_dist_m=0.18)
    mat_red = make_painted_oxide_metal_mat("VS_RedOxide", paint_hex="#73392E", chip_hex="#3F3631", rust_hex="#5A3C2C",
                                           rough_lo=0.76, rough_hi=0.94, metallic=0.14)
    mat_brass = make_aged_brass_mat("VS_Brass", hi_hex="#8C7448", lo_hex="#4B3E2A", metallic=0.45)

    # --- Part A: valve_pipe_base (base flange -> tapered cast-iron column -> bonnet & gland nut) ---
    bm_p = bmesh.new()
    # Heavy bolted base flange (1.92 dia octagonal/12-seg chamfered flange, Z=0..0.24)
    add_lathe_capped(bm_p, [
        (0.96, 0.0), (0.98, 0.16), (0.90, 0.24), (0.64, 0.24), (0.58, 0.44),
    ], segs=12, mat_index=0)
    # 6 anchor flange hex bolts
    for i in range(6):
        ang = 2.0 * math.pi * i / 6.0 + math.pi / 6.0
        bx, by = 0.78 * math.cos(ang), 0.78 * math.sin(ang)
        add_cone(bm_p, 0.095, 0.095, 0.16, (bx, by, 0.30), segs=6, mat_index=0)
    # 4 vertical cast-iron gusset ribs buttressing pedestal base
    for i in range(4):
        ang = i * (math.pi * 0.5)
        cx, cy = 0.60 * math.cos(ang), 0.60 * math.sin(ang)
        add_box(bm_p, (0.34, 0.14, 0.72), (cx, cy, 0.58), rot_euler=(0.0, 0.0, ang), bevel_s=0.02, mat_index=0)

    # Main tapered standpipe pedestal with mid reinforcement collar flange (Z=0.40..3.15)
    add_lathe_capped(bm_p, [
        (0.56, 0.40), (0.48, 0.60), (0.40, 1.80), (0.52, 1.86), (0.52, 2.04),
        (0.39, 2.10), (0.35, 3.00), (0.49, 3.10), (0.49, 3.26), (0.42, 3.32),
    ], segs=12, mat_index=0)
    # Side drain inspection bung & cast boss plate
    add_cone(bm_p, 0.22, 0.20, 0.28, (0.0, -0.44, 1.15), segs=8, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=0)
    add_cone(bm_p, 0.12, 0.12, 0.16, (0.0, -0.58, 1.15), segs=6, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=2)
    # Upper brass packing gland nut & bonnet sleeve
    add_cone(bm_p, 0.31, 0.28, 0.28, (0.0, 0.0, 3.44), segs=6, mat_index=2)
    add_cone(bm_p, 0.19, 0.19, 0.38, (0.0, 0.0, 3.68), segs=10, mat_index=0)

    valve_base = make_obj("valve_pipe_base", bm_p, [mat_iron, mat_red, mat_brass], location_s=(0.0, 0.0, 0.0))

    # --- Part B: valve_wheel (5-spoke weathered red-oxide cast-iron wheel, origin dead-center!) ---
    WHEEL_Z = 3.88
    bm_wh = bmesh.new()
    maj_r = 0.96
    add_torus(bm_wh, (0.0, 0.0, 0.0), maj_r=maj_r, min_r=0.115, maj_segs=20, min_segs=8, mat_index=1)
    # Raised central hub boss
    add_lathe_capped(bm_wh, [
        (0.28, -0.14), (0.31, -0.06), (0.31, 0.12), (0.24, 0.20),
    ], segs=12, mat_index=1)
    # 5 sturdy cast spokes with subtle upward dish
    for i in range(5):
        ang = 2.0 * math.pi * i / 5.0
        p1 = (0.24 * math.cos(ang), 0.24 * math.sin(ang), 0.02)
        p2 = ((maj_r - 0.07) * math.cos(ang), (maj_r - 0.07) * math.sin(ang), 0.0)
        add_pipe(bm_wh, p1, p2, 0.088, 0.072, segs=6, mat_index=1)
    # Top retaining brass hex nut & protruding threaded spindle tip (overall height ~4.20 studs!)
    add_cone(bm_wh, 0.17, 0.17, 0.14, (0.0, 0.0, 0.22), segs=6, mat_index=2)
    add_cone(bm_wh, 0.11, 0.095, 0.20, (0.0, 0.0, 0.30), segs=8, mat_index=0)

    valve_wheel = make_obj("valve_wheel", bm_wh, [mat_iron, mat_red, mat_brass], location_s=(0.0, 0.0, WHEEL_Z))

    objs = [valve_base, valve_wheel]
    smart_unwrap_multi(objs, angle_deg=55.0, margin=0.015)
    total_tris, parts_meta = validate_objects(objs, max_total_tris=1800)
    tex = bake_objects_pbr(objs, "goa_sela_valve_stand", tex_size=1024, metallic_val=0.18)

    glb_path = os.path.join(MESH_DIR, "goa_sela_valve_stand.glb")
    glb_bytes = export_multi_glb(objs, glb_path)
    renders = render_views(objs, "goa_sela_valve_stand", [
        ("3q", (-0.65, -1.0, 0.42), 1.95, False, (0.0, 0.0, 0.0)),
        ("front", (0.0, -1.0, 0.08), 1.25, True, (0.0, 0.0, 0.0)),
        ("top3q", (0.42, -0.75, 0.92), 1.75, False, (0.0, 0.0, 0.3)),
    ], res_x=960, res_y=720, samples=22)
    return {
        "asset": "goa_sela_valve_stand",
        "glb": glb_path,
        "glbKB": round(glb_bytes / 1024, 1),
        "totalTriangles": total_tris,
        "parts": parts_meta,
        "textures": tex,
        "renders": renders,
    }


# ===========================================================================
# ASSET 3: goa_sela_pasak_batu
# Ancient mossy Javanese carved volcanic-stone seal peg (~4.8 studs tall)
# Separate pasak_plinth (cracked socket base) + pasak_peg (tapered carved pin)
# ===========================================================================
def build_pasak_batu():
    print("\n=== Building 3/6: goa_sela_pasak_batu ===")
    reset_scene_clean()
    mat_stone = make_mossy_volcanic_stone_mat("PB_Andesite", max_h_studs=4.8,
                                              base_hi="#7B7B73", base_mid="#595A54", base_lo="#3D3E3A",
                                              moss_dark="#344229", moss_light="#4C5E39", moss_strength=0.72, ao_dist_m=0.32)
    mat_dark = make_mossy_volcanic_stone_mat("PB_CarvedDark", max_h_studs=4.8,
                                             base_hi="#5F605A", base_mid="#434440", base_lo="#2F302D",
                                             moss_dark="#2D3A24", moss_light="#435334", moss_strength=0.60, ao_dist_m=0.28)

    # --- Part A: pasak_plinth (cracked stepped volcanic-stone socket base, height ~1.72 studs) ---
    bm_pl = bmesh.new()
    # Lower stepped broad base split slightly into 4 weathered fractured stone blocks!
    add_box(bm_pl, (1.42, 1.38, 0.56), (-0.74, -0.71, 0.28), rot_euler=(0.0, 0.0, 0.025), bevel_s=0.06, mat_index=0)
    add_box(bm_pl, (1.36, 1.44, 0.54), (0.72, -0.68, 0.27), rot_euler=(0.015, 0.0, -0.02), bevel_s=0.06, mat_index=0)
    add_box(bm_pl, (1.46, 1.34, 0.58), (-0.68, 0.72, 0.29), rot_euler=(-0.01, 0.015, -0.018), bevel_s=0.06, mat_index=0)
    add_box(bm_pl, (1.32, 1.38, 0.52), (0.74, 0.70, 0.26), rot_euler=(0.0, -0.02, 0.03), bevel_s=0.06, mat_index=0)
    # Recessed stone core slab sealing crack seams so zero light peeks through bottom
    add_box(bm_pl, (2.30, 2.30, 0.42), (0.0, 0.0, 0.21), bevel_s=0.04, mat_index=1)

    # Middle chamfered stepped plinth tier (candi molding!)
    add_box(bm_pl, (2.32, 2.32, 0.46), (0.0, 0.0, 0.76), bevel_s=0.06, mat_index=0)
    add_box(bm_pl, (1.96, 1.96, 0.22), (0.0, 0.0, 1.08), bevel_s=0.05, mat_index=1)
    # Subtle corner antefix nubs around socket base (authentic Javanese stone altar cue!)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            add_cone(bm_pl, 0.20, 0.09, 0.36, (sx * 0.94, sy * 0.94, 1.16), segs=4,
                     rot_euler=(0.0, 0.0, math.pi * 0.25), mat_index=0)

    # Hollow octagonal collared stone socket ring (real cavity for pasak_peg!)
    add_lathe_closed(bm_pl, [
        (0.50, 1.08), (0.86, 1.08), (0.90, 1.24), (0.80, 1.46),
        (0.84, 1.62), (0.74, 1.72), (0.52, 1.72), (0.46, 1.60),
    ], segs=8, mat_index=0, angle_offset=math.pi / 8.0)

    pasak_plinth = make_obj("pasak_plinth", bm_pl, [mat_stone, mat_dark], location_s=(0.0, 0.0, 0.0))

    # --- Part B: pasak_peg (tapered carved octagonal stone seal spike, total assembly ~4.80 studs!) ---
    # Origin at bottom seating center (Z=1.12) so pulling upward along Z & twisting rotates smoothly!
    bm_pg = bmesh.new()
    # Tapered carved octagonal pin profile (height 3.68 studs -> 1.12 + 3.68 = 4.80 studs!)
    add_lathe_capped(bm_pg, [
        (0.28, 0.00),   # bottom seating spike hidden inside socket
        (0.39, 0.45),
        (0.45, 0.95),   # rim exit collar
        (0.50, 1.06),   # carved lower lotus band
        (0.41, 1.20),
        (0.38, 1.56),   # recessed grip groove band
        (0.47, 1.70),   # stepped candi shoulder ring
        (0.47, 1.92),
        (0.36, 2.04),   # upper carving neck
        (0.34, 2.40),
        (0.52, 2.54),   # broad crown base molding (hand-pullable grip!)
        (0.52, 2.86),
        (0.40, 3.04),
        (0.28, 3.30),
        (0.14, 3.56),
        (0.05, 3.68),   # weathered flat-chipped crown tip
    ], segs=8, mat_index=0, angle_offset=math.pi / 8.0)

    # 4 carved vertical stone lug ribs on upper crown collar for unmistakable ancient key-peg silhouette
    for i in range(4):
        ang = i * (math.pi * 0.5)
        add_box(bm_pg, (0.24, 0.18, 0.44), (0.48 * math.cos(ang), 0.48 * math.sin(ang), 2.70),
                rot_euler=(0.0, 0.0, ang), bevel_s=0.03, mat_index=1)
    # 4 diamond tumpal studs around mid band
    for i in range(4):
        ang = i * (math.pi * 0.5) + math.pi * 0.25
        add_cone(bm_pg, 0.14, 0.07, 0.18, (0.44 * math.cos(ang), 0.44 * math.sin(ang), 1.81),
                 segs=4, rot_euler=(math.pi * 0.5 * math.sin(ang), -math.pi * 0.5 * math.cos(ang), 0.0), mat_index=1)

    pasak_peg = make_obj("pasak_peg", bm_pg, [mat_stone, mat_dark], location_s=(0.0, 0.0, 1.12))

    objs = [pasak_plinth, pasak_peg]
    smart_unwrap_multi(objs, angle_deg=55.0, margin=0.015)
    total_tris, parts_meta = validate_objects(objs, max_total_tris=1800)
    tex = bake_objects_pbr(objs, "goa_sela_pasak_batu", tex_size=1024, metallic_val=0.0)

    glb_path = os.path.join(MESH_DIR, "goa_sela_pasak_batu.glb")
    glb_bytes = export_multi_glb(objs, glb_path)
    renders = render_views(objs, "goa_sela_pasak_batu", [
        ("3q", (-0.62, -1.0, 0.36), 1.85, False, (0.0, 0.0, 0.0)),
        ("front", (0.0, -1.0, 0.06), 1.25, True, (0.0, 0.0, 0.0)),
        ("side", (1.0, -0.15, 0.25), 1.30, True, (0.0, 0.0, 0.0)),
    ], res_x=960, res_y=720, samples=22)
    return {
        "asset": "goa_sela_pasak_batu",
        "glb": glb_path,
        "glbKB": round(glb_bytes / 1024, 1),
        "totalTriangles": total_tris,
        "parts": parts_meta,
        "textures": tex,
        "renders": renders,
    }


# ===========================================================================
# ASSET 4: goa_sela_watu_sela_gate
# Monumental ancient Javanese volcanic andesite portal (~22W x 21H studs)
# Open doorway ~9.0W x 15.0H studs, 4 recessed flat plaque niches (1951/1966/1981/1996)
# Split into 4 solid parts (pillar_L, pillar_R, lintel, threshold) so Roblox
# collision NEVER bridges an invisible hull across the 9x15 doorway!
# ===========================================================================
def build_watu_sela_gate():
    print("\n=== Building 4/6: goa_sela_watu_sela_gate ===")
    reset_scene_clean()
    mat_stone = make_mossy_volcanic_stone_mat("WS_Andesite", max_h_studs=21.0,
                                              base_hi="#7A7972", base_mid="#595953", base_lo="#3B3B37",
                                              moss_dark="#334128", moss_light="#4C5E39", moss_strength=0.66, ao_dist_m=0.85)
    mat_dark = make_mossy_volcanic_stone_mat("WS_CarvedTrim", max_h_studs=21.0,
                                             base_hi="#62625B", base_mid="#454540", base_lo="#2F2F2C",
                                             moss_dark="#2E3B25", moss_light="#445435", moss_strength=0.58, ao_dist_m=0.70)
    mat_niche = make_mossy_volcanic_stone_mat("WS_NicheBack", max_h_studs=18.0,
                                              base_hi="#53534D", base_mid="#3F3F3A", base_lo="#31312D",
                                              moss_dark="#303B27", moss_light="#414F34", moss_strength=0.35, ao_dist_m=0.55)

    DOOR_HW = 4.50     # Open doorway = 9.0 studs wide!
    DOOR_H = 15.00     # Open doorway = 15.0 studs tall!
    PILLAR_W = 5.40    # Outer shaft ~19.8W, stepped base ~22.0W!
    PILLAR_D = 4.60    # Depth along Y (-2.3..+2.3)

    def _build_pillar(side_sign, name):
        bm = bmesh.new()
        sx = side_sign
        cx = sx * (DOOR_HW + PILLAR_W * 0.5)   # center X = ±7.20 (inner = ±4.50, outer = ±9.90)

        # Stepped broad candi base plinth (outermost reaches ±11.0 -> 22.0 studs wide!)
        add_box(bm, (6.50, 5.75, 1.30), (cx + sx * 0.55, 0.0, 0.65), bevel_s=0.10, mat_index=0)
        add_box(bm, (6.05, 5.30, 0.85), (cx + sx * 0.34, 0.0, 1.72), bevel_s=0.08, mat_index=1)
        add_box(bm, (5.75, 4.98, 0.55), (cx + sx * 0.18, 0.0, 2.40), bevel_s=0.06, mat_index=0)

        # Main vertical stone monolith pier core (inner face exact at ±DOOR_HW = ±4.50!)
        # Build front niche pier recessed cleanly by constructing solid back + side + center-bar piers
        # so recessed niches are REAL 3D carved pockets (0.38 studs deep)!
        shaft_bot = 2.65
        shaft_top = DOOR_H + 0.05
        shaft_h = shaft_top - shaft_bot
        shaft_cz = shaft_bot + shaft_h * 0.5
        # Solid rear/main body (Y = -1.92 .. +2.30)
        add_box(bm, (PILLAR_W, 4.22, shaft_h), (cx, 0.19, shaft_cz), bevel_s=0.06, mat_index=0)
        # Front face left/right side rails around recessed plaque niches (Y = -2.32 .. -1.90)
        # Outer niche frame border widths: inner rail 1.15, outer rail 1.35, niche window = 2.90W!
        inner_x = sx * (DOOR_HW + 0.56)
        outer_x = sx * (DOOR_HW + PILLAR_W - 0.66)
        add_box(bm, (1.12, 0.44, shaft_h), (inner_x, -2.10, shaft_cz), bevel_s=0.05, mat_index=0)
        add_box(bm, (1.32, 0.44, shaft_h), (outer_x, -2.10, shaft_cz), bevel_s=0.05, mat_index=0)

        # Horizontal front face bands creating TWO stacked crisp flat recessed niches per pillar!
        # Left pillar niches: 1951 (upper) / 1966 (lower); Right pillar: 1981 (upper) / 1996 (lower)
        niche_x = sx * (DOOR_HW + 1.12 + 1.48)  # center of 2.96W opening
        niche_w = 2.98
        # Bottom band below lower niche (2.65 -> 5.20)
        add_box(bm, (niche_w, 0.44, 2.55), (niche_x, -2.10, 3.925), bevel_s=0.04, mat_index=0)
        # Mid divider band between lower & upper niche (8.50 -> 9.65)
        add_box(bm, (niche_w, 0.48, 1.15), (niche_x, -2.12, 9.075), bevel_s=0.05, mat_index=1)
        # Top band above upper niche (12.95 -> 15.05)
        add_box(bm, (niche_w, 0.44, 2.10), (niche_x, -2.10, 14.00), bevel_s=0.04, mat_index=0)
        # Flat darkened plaque backing plates seated flush against pocket rear (ready for plaque SurfaceGui/decals!)
        for nz in (6.85, 11.30):
            add_box(bm, (2.78, 0.14, 3.12), (niche_x, -1.87, nz), bevel_s=0.02, mat_index=2)
            # Subtle projecting stone sill lip beneath each niche
            add_box(bm, (3.20, 0.64, 0.28), (niche_x, -2.20, nz - 1.72), bevel_s=0.04, mat_index=1)

        # Stepped outer shoulder pilasters & Javanese horizontal pelipit molding belts
        for mz in (5.05, 9.08, 13.35, 14.62):
            add_box(bm, (PILLAR_W + 0.56, PILLAR_D + 0.52, 0.42), (cx + sx * 0.22, 0.0, mz), bevel_s=0.06, mat_index=1)
        # Corner stepped outer flanking wing block (classic Paduraksa stepped silhouette!)
        add_box(bm, (1.10, 3.60, 10.60), (sx * (DOOR_HW + PILLAR_W + 0.42), 0.10, 7.95), bevel_s=0.08, mat_index=0)
        # Small corner pinnacle antefix atop flanking wing block
        add_cone(bm, 0.72, 0.22, 1.85, (sx * (DOOR_HW + PILLAR_W + 0.42), 0.10, 14.15), segs=4,
                 rot_euler=(0.0, 0.0, math.pi * 0.25), mat_index=1)

        # Rear stepped decorative bands so back view looks equally crafted!
        for nz in (6.85, 11.30):
            add_box(bm, (2.60, 0.26, 3.00), (niche_x, 2.38, nz), bevel_s=0.05, mat_index=1)

        return make_obj(name, bm, [mat_stone, mat_dark, mat_niche])

    pillar_L = _build_pillar(-1.0, "watu_sela_pillar_L")
    pillar_R = _build_pillar(+1.0, "watu_sela_pillar_R")

    # --- Part C: watu_sela_threshold (low worn stone step sill spanning doorway floor) ---
    bm_th = bmesh.new()
    add_box(bm_th, (DOOR_HW * 2.0 + 0.30, 5.45, 0.34), (0.0, 0.0, 0.17), bevel_s=0.06, mat_index=0)
    # Two slight bevel entry stepping stones front & back
    add_box(bm_th, (DOOR_HW * 2.0 - 0.80, 0.90, 0.18), (0.0, -2.92, 0.09), bevel_s=0.04, mat_index=1)
    add_box(bm_th, (DOOR_HW * 2.0 - 0.80, 0.90, 0.18), (0.0, +2.92, 0.09), bevel_s=0.04, mat_index=1)
    threshold = make_obj("watu_sela_threshold", bm_th, [mat_stone, mat_dark])

    # --- Part D: watu_sela_lintel (stepped candi-inspired monolith lintel & crown up to Z=21.0!) ---
    bm_ln = bmesh.new()
    # Heavy solid monolithic soffit lintel spanning both piers (Z = 15.0 .. 16.55)
    add_box(bm_ln, (21.60, 5.20, 1.55), (0.0, 0.0, 15.775), bevel_s=0.10, mat_index=0)
    # Projecting wide overhanging cornice eaves (classic Javanese Paduraksa profile, Z = 16.50..17.35)
    add_box(bm_ln, (22.20, 5.85, 0.82), (0.0, 0.0, 16.92), bevel_s=0.10, mat_index=1)
    # Stepped candi roof tier 1 (Z = 17.30..18.45)
    add_box(bm_ln, (18.40, 4.90, 1.15), (0.0, 0.0, 17.875), bevel_s=0.10, mat_index=0)
    add_box(bm_ln, (19.00, 5.25, 0.42), (0.0, 0.0, 18.55), bevel_s=0.06, mat_index=1)
    # Stepped candi roof tier 2 (Z = 18.70..19.75)
    add_box(bm_ln, (13.40, 4.20, 1.05), (0.0, 0.0, 19.225), bevel_s=0.09, mat_index=0)
    add_box(bm_ln, (14.00, 4.55, 0.36), (0.0, 0.0, 19.86), bevel_s=0.05, mat_index=1)
    # Central crown tier 3 + beveled pyramidal peak reaching exact ~21.0 studs!
    add_box(bm_ln, (7.60, 3.40, 0.72), (0.0, 0.0, 20.28), bevel_s=0.08, mat_index=0)
    add_cone(bm_ln, 2.30, 0.90, 0.56, (0.0, 0.0, 20.82), segs=4, rot_euler=(0.0, 0.0, math.pi * 0.25), mat_index=1)

    # Central stepped Kala-brow relief keystone over doorway (abstract carved geometry, NO gore/skull!)
    add_box(bm_ln, (5.80, 0.92, 1.48), (0.0, -2.68, 15.80), bevel_s=0.08, mat_index=1)
    add_box(bm_ln, (3.80, 0.74, 0.92), (0.0, -2.86, 16.58), bevel_s=0.08, mat_index=0)
    add_box(bm_ln, (5.80, 0.92, 1.48), (0.0, +2.68, 15.80), bevel_s=0.08, mat_index=1)

    # 4 corner antefix candi turrets flanking roof tiers
    for sx in (-1.0, 1.0):
        add_cone(bm_ln, 0.92, 0.25, 1.90, (sx * 9.35, 0.0, 18.25), segs=4, rot_euler=(0.0, 0.0, math.pi * 0.25), mat_index=1)
        add_cone(bm_ln, 0.74, 0.20, 1.45, (sx * 6.50, 0.0, 19.65), segs=4, rot_euler=(0.0, 0.0, math.pi * 0.25), mat_index=1)
        # Front & rear subtle vertical pilaster bosses along soffit edge
        for fx in (-3.6, -1.2, 1.2, 3.6):
            add_box(bm_ln, (0.62, 0.28, 0.75), (fx, -2.68, 15.42), bevel_s=0.04, mat_index=1)

    lintel = make_obj("watu_sela_lintel", bm_ln, [mat_stone, mat_dark])

    objs = [pillar_L, pillar_R, threshold, lintel]
    smart_unwrap_multi(objs, angle_deg=55.0, margin=0.008)
    total_tris, parts_meta = validate_objects(objs, max_total_tris=4500)
    tex = bake_objects_pbr(objs, "goa_sela_watu_sela_gate", tex_size=1024, metallic_val=0.0)

    glb_path = os.path.join(MESH_DIR, "goa_sela_watu_sela_gate.glb")
    glb_bytes = export_multi_glb(objs, glb_path)
    renders = render_views(objs, "goa_sela_watu_sela_gate", [
        ("3q", (-0.52, -1.0, 0.28), 1.72, False, (0.0, 0.0, 0.0)),
        ("front", (0.0, -1.0, 0.02), 1.18, True, (0.0, 0.0, 0.0)),
        ("back3q", (0.58, 1.0, 0.30), 1.75, False, (0.0, 0.0, 0.0)),
        ("niche_detail", (-0.28, -1.0, 0.08), 0.78, False, (-7.1, -1.5, -1.4)),
    ], res_x=960, res_y=720, samples=22)
    return {
        "asset": "goa_sela_watu_sela_gate",
        "glb": glb_path,
        "glbKB": round(glb_bytes / 1024, 1),
        "totalTriangles": total_tris,
        "parts": parts_meta,
        "textures": tex,
        "renders": renders,
    }


# ===========================================================================
# ASSET 5: goa_sela_sesajen_kit
# Grounded rural Java 1996 offerings (STRICTLY ZERO gore / blood tones!):
#   - tampah_sesajen   (woven bamboo tray + muted faded flower petals)
#   - wadah_dupa       (cracked clay censer bowl + ash mound + 3 burnt sticks)
#   - kain_mori_bundle (bamboo crossbar + knotted hemp cord stub + tattered cloth)
# ===========================================================================
def build_sesajen_kit():
    print("\n=== Building 5/6: goa_sela_sesajen_kit ===")
    reset_scene_clean()
    mat_bamboo = make_woven_bamboo_mat("SJ_Bamboo", hi_hex="#977F55", lo_hex="#5E4C32")
    mat_bamboo_rim = make_wood_mat("SJ_Rim", hi_hex="#7C633F", mid_hex="#5B462C", lo_hex="#3B2E1E", rough=0.90)
    mat_leaf = make_mottled_matte_mat("SJ_BananaLeaf", "#485636", "#374329", "#28301F", scale=12.0, rough=0.88, bump_str=0.14)
    mat_clay = make_mottled_matte_mat("SJ_CrackedClay", "#725241", "#573C30", "#3D2B22", scale=16.0, rough=0.94, bump_str=0.30)
    mat_ash = make_mottled_matte_mat("SJ_Ash", "#7D7A74", "#5F5D59", "#42413E", scale=28.0, rough=0.96, bump_str=0.22)
    mat_cloth = make_mottled_matte_mat("SJ_KainMori", "#B8AF9B", "#9A917D", "#726B59", scale=10.0, rough=0.95, bump_str=0.22)
    mat_hemp = make_mottled_matte_mat("SJ_HempRope", "#7E6C4D", "#605139", "#423726", scale=24.0, rough=0.95, bump_str=0.28)
    # Strictly muted faded petals (off-white melati, dusty ochre kenanga, dull dry rose-taupe — NO red!)
    mat_p_white = make_mottled_matte_mat("SJ_PetalWhite", "#C9C2AC", "#AEA793", "#8F8773", scale=20.0, rough=0.92, bump_str=0.06)
    mat_p_ochre = make_mottled_matte_mat("SJ_PetalOchre", "#A08B55", "#857143", "#685833", scale=20.0, rough=0.92, bump_str=0.06)
    mat_p_mauve = make_mottled_matte_mat("SJ_PetalMauve", "#775B58", "#5F4644", "#493533", scale=20.0, rough=0.94, bump_str=0.06)
    mats = [mat_bamboo, mat_bamboo_rim, mat_leaf, mat_clay, mat_ash, mat_cloth, mat_hemp, mat_p_white, mat_p_ochre, mat_p_mauve]

    # --- Part A: tampah_sesajen (woven bamboo tray ~2.25 studs dia, seated at Z=0!) ---
    bm_t = bmesh.new()
    # Closed concave thin-walled woven tray
    add_lathe_closed(bm_t, [
        (0.05, 0.00), (0.94, 0.00), (1.06, 0.08), (1.12, 0.24),
        (1.06, 0.26), (1.00, 0.12), (0.90, 0.06), (0.05, 0.06),
    ], segs=20, mat_index=0)
    # Lashed thicker outer bamboo hoop rim + 8 rattan lashing ties
    add_torus(bm_t, (0.0, 0.0, 0.23), maj_r=1.09, min_r=0.058, maj_segs=20, min_segs=6, mat_index=1)
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        add_cone(bm_t, 0.078, 0.078, 0.055, (1.09 * math.cos(ang), 1.09 * math.sin(ang), 0.23),
                 segs=6, rot_euler=(0.0, math.pi * 0.5, ang + math.pi * 0.5), mat_index=6)
    # Aged folded banana-leaf liner disc inside tray
    add_cone(bm_t, 0.84, 0.82, 0.032, (0.0, 0.0, 0.08), segs=12, mat_index=2)
    # Small folded square takir banana-leaf offering cup in one side
    add_box(bm_t, (0.48, 0.44, 0.22), (-0.32, 0.24, 0.19), rot_euler=(0.0, 0.0, 0.28), bevel_s=0.03, mat_index=2)
    add_box(bm_t, (0.38, 0.34, 0.06), (-0.32, 0.24, 0.28), rot_euler=(0.0, 0.0, 0.28), bevel_s=0.02, mat_index=4)

    # Clusters of muted faded flower petals (kembang layu — flat beveled ovals/discs, closed solids!)
    petals = [
        (0.28, -0.18, 0.11, 0.18, 0.10, 0.4, 7),
        (0.45, -0.05, 0.115, 0.16, 0.10, 1.1, 8),
        (0.18, 0.12, 0.112, 0.15, 0.09, -0.5, 9),
        (0.36, 0.26, 0.11, 0.19, 0.10, 0.8, 7),
        (0.56, 0.18, 0.11, 0.15, 0.09, 1.7, 9),
        (-0.08, -0.34, 0.11, 0.17, 0.10, -0.9, 8),
        (0.12, -0.44, 0.11, 0.15, 0.09, 0.3, 7),
        (-0.36, -0.22, 0.115, 0.16, 0.10, 2.0, 9),
        (-0.18, -0.08, 0.11, 0.14, 0.09, 0.6, 8),
        (0.44, -0.36, 0.112, 0.16, 0.09, -1.2, 8),
        (-0.52, -0.06, 0.11, 0.15, 0.09, 0.2, 7),
        (0.05, 0.42, 0.11, 0.16, 0.09, -0.4, 9),
        (0.26, 0.44, 0.11, 0.14, 0.09, 1.4, 7),
        (-0.04, -0.52, 0.112, 0.14, 0.08, 0.9, 7),
    ]
    for px, py, pz, sx, sy, rotz, midx in petals:
        add_box(bm_t, (sx, sy, 0.036), (px, py, pz), rot_euler=(0.06, -0.04, rotz), bevel_s=0.012, mat_index=midx)

    tampah = make_obj("tampah_sesajen", bm_t, mats, location_s=(-1.65, -0.20, 0.0))

    # --- Part B: wadah_dupa (cracked clay censer bowl ~1.16 studs dia x 0.68 tall + incense sticks!) ---
    bm_d = bmesh.new()
    add_lathe_closed(bm_d, [
        (0.04, 0.00), (0.36, 0.00), (0.39, 0.12), (0.33, 0.18),
        (0.50, 0.28), (0.58, 0.46), (0.55, 0.60), (0.59, 0.68),
        (0.52, 0.70), (0.48, 0.60), (0.46, 0.44), (0.38, 0.30), (0.04, 0.26),
    ], segs=16, mat_index=3)
    # Sculpted hairline crack notches / weathered chip bumps on rim
    add_box(bm_d, (0.06, 0.12, 0.24), (0.52, -0.18, 0.52), rot_euler=(0.15, 0.10, -0.34), mat_index=4)
    add_box(bm_d, (0.05, 0.10, 0.18), (-0.40, -0.34, 0.56), rot_euler=(0.10, -0.12, 0.70), mat_index=4)
    # Packed matte ash mound inside bowl
    add_lathe_capped(bm_d, [
        (0.45, 0.44), (0.42, 0.54), (0.24, 0.62), (0.04, 0.65),
    ], segs=12, mat_index=4)
    # 3 slender angled burnt incense sticks (dupa) with pale ash tips
    stick_specs = [
        ((-0.05, 0.02, 0.58), (-0.18, -0.12, 1.38)),
        ((0.04, -0.04, 0.58), (0.14, 0.06, 1.30)),
        ((0.01, 0.05, 0.58), (-0.02, 0.20, 1.44)),
    ]
    for p1, p2 in stick_specs:
        add_pipe(bm_d, p1, p2, 0.018, 0.015, segs=5, mat_index=1)
        # Tiny ash cap near tip
        v1 = Vector(p1); v2 = Vector(p2)
        dir_v = (v2 - v1).normalized()
        add_pipe(bm_d, tuple(v2 - dir_v * 0.14), tuple(v2), 0.020, 0.017, segs=5, mat_index=4)

    wadah_dupa = make_obj("wadah_dupa", bm_d, mats, location_s=(0.45, -0.45, 0.0))

    # --- Part C: kain_mori_bundle (bamboo crossbar + knotted hemp cord stub + tattered cloth strip) ---
    # Origin centered near top crossbar middle so ceiling/hanging placement in Studio is effortless!
    bm_k = bmesh.new()
    bar_w = 2.45
    bar_z = 2.65
    # Segmented bamboo crossbar with real node rings
    add_cone(bm_k, 0.11, 0.105, bar_w, (0.0, 0.0, bar_z), segs=10, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=0)
    for nx in (-0.82, 0.0, 0.82):
        add_torus(bm_k, (nx, 0.0, bar_z), maj_r=0.112, min_r=0.022, maj_segs=10, min_segs=5,
                  rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=1)
    # Hemp rope suspension V-sling + central knot + vertical hanging cord stub extending up
    for sx in (-1.0, 1.0):
        # 2 wrap rings on bamboo ends
        for wx in (-0.06, 0.06):
            add_torus(bm_k, (sx * 0.96 + wx, 0.0, bar_z), maj_r=0.125, min_r=0.026, maj_segs=8, min_segs=5,
                      rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=6)
        add_pipe(bm_k, (sx * 0.96, 0.0, bar_z + 0.08), (0.0, 0.0, bar_z + 0.82), 0.036, 0.034, segs=6, mat_index=6)
    # Knot clump + upper ceiling cord stub
    add_cone(bm_k, 0.11, 0.095, 0.18, (0.0, 0.0, bar_z + 0.84), segs=8, mat_index=6)
    add_pipe(bm_k, (0.0, 0.0, bar_z + 0.90), (0.0, 0.0, bar_z + 1.55), 0.038, 0.034, segs=6, mat_index=6)

    # Watertight double-sided draped tattered kain mori cloth strip hanging from crossbar!
    # Build cloth grid (cols=9 across X, rows=12 down Z) with sinusoidal soft folds & uneven notched hem
    cols = 9
    rows = 12
    cloth_w = 1.65
    cloth_h = 2.45
    thick = 0.042
    hem_drop = [0.00, -0.22, -0.06, -0.34, -0.10, -0.28, -0.04, -0.24, -0.08]
    front_grid = []
    back_grid = []
    for r in range(rows):
        t = r / (rows - 1)
        f_row = []
        b_row = []
        for c in range(cols):
            u = c / (cols - 1) - 0.5
            x = u * cloth_w * (1.0 - 0.08 * t + 0.03 * math.sin(t * 4.5 + u * 3.0))
            z_bot = bar_z - cloth_h + hem_drop[c]
            z = bar_z * (1.0 - t) + z_bot * t
            # Wrap gently over bamboo bar at row 0, drape waves downward!
            wave_y = 0.10 * math.sin(u * 14.0 + 0.4) * (0.35 + 0.65 * t) + 0.06 * math.sin(t * 6.0)
            y_wrap = 0.12 if r == 0 else wave_y
            f_row.append(bm_k.verts.new((x * STUD, (y_wrap - thick * 0.5) * STUD, z * STUD)))
            b_row.append(bm_k.verts.new((x * STUD, (y_wrap + thick * 0.5) * STUD, z * STUD)))
        front_grid.append(f_row)
        back_grid.append(b_row)

    # Wrap top fold cuff around bamboo bar
    add_torus(bm_k, (0.0, 0.0, bar_z), maj_r=0.122, min_r=0.04, maj_segs=10, min_segs=6,
              rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=5)
    add_box(bm_k, (cloth_w, 0.25, 0.24), (0.0, 0.0, bar_z + 0.01), bevel_s=0.04, mat_index=5)

    for r in range(rows - 1):
        for c in range(cols - 1):
            f1 = bm_k.faces.new([front_grid[r][c], front_grid[r][c + 1], front_grid[r + 1][c + 1], front_grid[r + 1][c]])
            f2 = bm_k.faces.new([back_grid[r][c + 1], back_grid[r][c], back_grid[r + 1][c], back_grid[r + 1][c + 1]])
            f1.material_index = 5
            f2.material_index = 5
    # Stitch all 4 perimeter edges closed so cloth is 100% watertight solid!
    for c in range(cols - 1):
        bm_k.faces.new([front_grid[0][c + 1], front_grid[0][c], back_grid[0][c], back_grid[0][c + 1]]).material_index = 5
        bm_k.faces.new([front_grid[-1][c], front_grid[-1][c + 1], back_grid[-1][c + 1], back_grid[-1][c]]).material_index = 5
    for r in range(rows - 1):
        bm_k.faces.new([front_grid[r][0], front_grid[r + 1][0], back_grid[r + 1][0], back_grid[r][0]]).material_index = 5
        bm_k.faces.new([front_grid[r + 1][-1], front_grid[r][-1], back_grid[r][-1], back_grid[r + 1][-1]]).material_index = 5

    kain_mori = make_obj("kain_mori_bundle", bm_k, mats, location_s=(2.15, 0.25, 0.0))

    objs = [tampah, wadah_dupa, kain_mori]
    smart_unwrap_multi(objs, angle_deg=55.0, margin=0.012)
    total_tris, parts_meta = validate_objects(objs, max_total_tris=3600)
    tex = bake_objects_pbr(objs, "goa_sela_sesajen_kit", tex_size=1024, metallic_val=0.0)

    glb_path = os.path.join(MESH_DIR, "goa_sela_sesajen_kit.glb")
    glb_bytes = export_multi_glb(objs, glb_path)
    renders = render_views(objs, "goa_sela_sesajen_kit", [
        ("3q", (-0.42, -1.0, 0.45), 1.65, False, (0.15, 0.0, 0.0)),
        ("front", (0.0, -1.0, 0.08), 1.25, True, (0.15, 0.0, 0.0)),
        ("tray_detail", (-0.20, -0.78, 0.72), 0.78, False, (-1.10, -0.25, -1.35)),
    ], res_x=960, res_y=720, samples=22)
    return {
        "asset": "goa_sela_sesajen_kit",
        "glb": glb_path,
        "glbKB": round(glb_bytes / 1024, 1),
        "totalTriangles": total_tris,
        "parts": parts_meta,
        "textures": tex,
        "renders": renders,
    }


# ===========================================================================
# ASSET 6: goa_sela_lentera_minyak
# Weathered rusted tin/brass 1978 hurricane oil lantern (~1.30 studs body height, 0.36m!)
# Separate lentera_glass chimney for soft warm amber light in Roblox Studio!
# ===========================================================================
def build_lentera_minyak():
    print("\n=== Building 6/6: goa_sela_lentera_minyak ===")
    reset_scene_clean()
    mat_tin = make_rusted_iron_mat("LM_RustedTin", base_hex="#47423B", rust_dark="#5C3C2A", rust_mid="#7A4D33",
                                   rough_lo=0.72, rough_hi=0.92, metallic=0.28, rust_bias=0.50, ao_dist_m=0.08)
    mat_brass = make_aged_brass_mat("LM_AgedBrass", hi_hex="#8C7448", lo_hex="#4A3F2B", metallic=0.48)
    mat_glass = make_aged_glass_mat("LM_ChimneyGlass", tint_hex="#DFC597", alpha=0.28, rough=0.08)

    # --- Part A: lentera_body (tank + burner + air arms + wire cage + vented dome cap + bail) ---
    bm = bmesh.new()
    # 1. Stepped cylindrical fuel fount/tank with crimp bead rim (Z = 0.00 .. 0.31)
    add_lathe_capped(bm, [
        (0.28, 0.00), (0.31, 0.03), (0.32, 0.08), (0.30, 0.14),
        (0.27, 0.24), (0.20, 0.30), (0.14, 0.33),
    ], segs=14, mat_index=0)
    # Fuel filler neck + brass knurled cap
    add_cone(bm, 0.045, 0.045, 0.075, (0.14, -0.14, 0.28), segs=8, rot_euler=(0.35, 0.35, 0.0), mat_index=1)
    # Brass burner collar cone & wick adjuster stem + thumbwheel
    add_lathe_capped(bm, [
        (0.16, 0.32), (0.18, 0.38), (0.16, 0.44), (0.12, 0.46),
    ], segs=12, mat_index=1)
    add_pipe(bm, (0.0, -0.14, 0.38), (0.0, -0.32, 0.38), 0.018, 0.018, segs=6, mat_index=1)
    add_cone(bm, 0.042, 0.042, 0.018, (0.0, -0.33, 0.38), segs=8, rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=1)
    # Tiny dark flat wick stub inside burner cone
    add_box(bm, (0.06, 0.016, 0.08), (0.0, 0.0, 0.50), mat_index=0)

    # 2. Twin gracefully curved cold-blast tubular side air arms (left & right -X/+X!)
    for sx in (-1.0, 1.0):
        pts = [
            (sx * 0.26, 0.0, 0.22),
            (sx * 0.36, 0.0, 0.30),
            (sx * 0.40, 0.0, 0.52),
            (sx * 0.38, 0.0, 0.78),
            (sx * 0.30, 0.0, 0.96),
            (sx * 0.19, 0.0, 1.05),
        ]
        add_tube_sweep(bm, pts, 0.036, segs=6, cap_ends=True, mat_index=0)
        # Tube shoulder flange ring on tank & upper hood
        add_torus(bm, (sx * 0.26, 0.0, 0.23), maj_r=0.045, min_r=0.012, maj_segs=8, min_segs=5,
                  rot_euler=(0.0, sx * 0.85, 0.0), mat_index=1)

    # 3. Upper vented chimney dome cap & top lifting crown (Z = 0.90 .. 1.32)
    add_lathe_capped(bm, [
        (0.18, 0.89), (0.24, 0.94), (0.22, 1.00), (0.16, 1.02),
        (0.17, 1.08), (0.21, 1.12), (0.18, 1.18), (0.12, 1.24), (0.05, 1.27),
    ], segs=12, mat_index=0)
    # Recessed lower brass heat deflector skirt above glass
    add_torus(bm, (0.0, 0.0, 0.90), maj_r=0.17, min_r=0.018, maj_segs=12, min_segs=5, mat_index=1)
    # Top lifting eyelet ring
    add_torus(bm, (0.0, 0.0, 1.32), maj_r=0.068, min_r=0.015, maj_segs=10, min_segs=5,
              rot_euler=(math.pi * 0.5, 0.0, 0.0), mat_index=1)

    # 4. Protective wire cage: 4 vertical bowed struts + mid retaining hoop ring
    add_torus(bm, (0.0, 0.0, 0.65), maj_r=0.295, min_r=0.014, maj_segs=16, min_segs=5, mat_index=0)
    for i in range(4):
        ang = i * (math.pi * 0.5) + math.pi * 0.25
        ca, sa = math.cos(ang), math.sin(ang)
        wire_pts = [
            (0.20 * ca, 0.20 * sa, 0.42),
            (0.295 * ca, 0.295 * sa, 0.54),
            (0.300 * ca, 0.300 * sa, 0.65),
            (0.275 * ca, 0.275 * sa, 0.80),
            (0.20 * ca, 0.20 * sa, 0.92),
        ]
        add_tube_sweep(bm, wire_pts, 0.014, segs=5, cap_ends=True, mat_index=0)

    # 5. Sweeping curved handle bail attached at air-arm shoulder lugs (tilted slightly back 22 deg!)
    bail_ang = math.radians(-22.0)
    bm_rot = Euler((bail_ang, 0.0, 0.0), "XYZ").to_matrix()
    pivot_z = 0.89
    bail_pts = []
    segs_b = 12
    for i in range(segs_b + 1):
        th = math.pi * i / segs_b
        lp = Vector((0.35 * math.cos(th), 0.0, 0.66 * math.sin(th)))
        wp = bm_rot @ lp + Vector((0.0, 0.0, pivot_z))
        bail_pts.append(tuple(wp))
    add_tube_sweep(bm, bail_pts, 0.018, segs=5, cap_ends=True, mat_index=0)
    # Shoulder hinge lugs pinning bail cleanly into side air arms
    for sx in (-1.0, 1.0):
        add_cone(bm, 0.036, 0.036, 0.08, (sx * 0.35, 0.0, pivot_z), segs=6, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=1)

    lentera_body = make_obj("lentera_body", bm, [mat_tin, mat_brass])

    # --- Part B: lentera_glass (closed thick-walled bulged hurricane chimney globe!) ---
    bm_gl = bmesh.new()
    add_lathe_closed(bm_gl, [
        (0.145, 0.44), (0.195, 0.54), (0.215, 0.66), (0.185, 0.79), (0.145, 0.89),
        (0.128, 0.89), (0.168, 0.79), (0.196, 0.66), (0.178, 0.54), (0.128, 0.44),
    ], segs=14, mat_index=0)
    lentera_glass = make_obj("lentera_glass", bm_gl, [mat_glass], smooth_angle_deg=50.0)

    # Unwrap & bake ONLY opaque body at 512x512 (small prop budget per docs/budgets.md!), hiding glass!
    smart_unwrap_multi([lentera_body], angle_deg=55.0, margin=0.015)
    smart_unwrap_multi([lentera_glass], angle_deg=55.0, margin=0.015)
    total_tris, parts_meta = validate_objects([lentera_body, lentera_glass], max_total_tris=2000)
    tex = bake_objects_pbr([lentera_body], "goa_sela_lentera_minyak", tex_size=512,
                           metallic_val=0.30, hide_others=[lentera_glass])

    glb_path = os.path.join(MESH_DIR, "goa_sela_lentera_minyak.glb")
    glb_bytes = export_multi_glb([lentera_body, lentera_glass], glb_path)
    renders = render_views([lentera_body, lentera_glass], "goa_sela_lentera_minyak", [
        ("3q", (-0.65, -1.0, 0.35), 1.95, False, (0.0, 0.0, 0.0)),
        ("front", (0.0, -1.0, 0.06), 1.25, True, (0.0, 0.0, 0.0)),
        ("side", (1.0, -0.25, 0.25), 1.32, True, (0.0, 0.0, 0.0)),
    ], res_x=960, res_y=720, samples=26)
    return {
        "asset": "goa_sela_lentera_minyak",
        "glb": glb_path,
        "glbKB": round(glb_bytes / 1024, 1),
        "totalTriangles": total_tris,
        "parts": parts_meta,
        "textures": tex,
        "renders": renders,
    }


def _add_fractured_boulder(bm, radius_xyz_s, center_s, rot_euler=(0.0, 0.0, 0.0), seed=1.0, mat_index=0):
    """Create a closed-solid faceted limestone/basalt boulder (icosphere subdiv=2 + planar rock cleavage)."""
    ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    verts = ret["verts"]
    rx, ry, rz = (v * STUD for v in radius_xyz_s)
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    ctr = Vector(center_s) * STUD
    for v in verts:
        p = v.co.copy()
        # Deterministic angular rock fracture planes (never bubbly/spherical)
        f1 = math.sin(p.x * 3.7 + seed * 1.9) * math.cos(p.y * 3.1 - seed * 0.7)
        f2 = math.cos(p.z * 4.3 + seed * 2.3) * math.sin((p.x + p.y) * 2.6 + seed)
        # Flatten top/side cleavage facets slightly
        cleave = 1.0 + 0.22 * f1 + 0.14 * f2
        if p.z < -0.35:
            p.z = -0.35 + (p.z + 0.35) * 0.42  # heavier flat-ish resting base
        local = Vector((p.x * rx * cleave, p.y * ry * cleave, p.z * rz * cleave))
        v.co = (rot_m @ local) + ctr
    _assign_mat(verts, mat_index)
    return verts


def build_runtuhan_batu():
    print("\n--- [7/7] Building goa_sela_runtuhan_batu ---")
    reset_scene_clean()

    mat_stone = make_mossy_volcanic_stone_mat(
        "Mat_RuntuhanLimestone", max_h_studs=8.8,
        base_hi="#6E6D66", base_mid="#50504B", base_lo="#343430",
        moss_dark="#2F3826", moss_light="#445036", moss_strength=0.42, ao_dist_m=0.65,
    )
    mat_wood = make_wood_mat("Mat_Shoring1978", hi_hex="#5E4833", mid_hex="#433223", lo_hex="#281D14", rough=0.93)

    # Part A: Jagged collapsed limestone & slate boulder pile (~10.8 x 6.6 x 8.5 studs, base near Z=0)
    bm_rock = bmesh.new()
    boulders = [
        # Heavy base boulders wedged across cave floor (Z ~ 1.1..2.4)
        ((2.35, 1.95, 1.75), (-3.10, -0.45, 1.35), (0.18, -0.12, 0.42), 1.1),
        ((2.55, 2.15, 1.90), ( 0.15, -0.65, 1.50), (-0.14, 0.22, -0.35), 2.4),
        ((2.30, 1.90, 1.70), ( 3.15, -0.35, 1.30), (0.10, 0.16, 0.85), 3.7),
        ((1.55, 1.40, 1.15), (-1.65, -1.95, 0.90), (0.25, -0.18, 1.15), 4.9),
        ((1.65, 1.45, 1.20), ( 1.85, -1.85, 0.95), (-0.20, 0.14, -0.75), 6.2),
        ((1.20, 1.05, 0.85), (-0.10, -2.35, 0.65), (0.12, 0.28, 0.30), 7.5),
        ((1.10, 0.95, 0.78), (-3.95, -1.75, 0.62), (-0.15, -0.22, 1.40), 8.8),
        ((1.15, 1.00, 0.80), ( 3.85, -1.65, 0.64), (0.22, -0.10, -1.10), 9.9),
        # Mid-tier wedged slabs & fallen blocks (Z ~ 3.2..5.4)
        ((2.15, 1.85, 1.80), (-2.05,  0.20, 3.55), (-0.28, 0.18, 0.65), 11.3),
        ((2.40, 1.95, 1.95), ( 1.45,  0.10, 3.75), (0.22, -0.24, -0.52), 12.7),
        ((1.85, 1.60, 1.55), (-0.25, -0.85, 4.45), (0.32, 0.12, 0.18), 14.1),
        ((1.70, 1.50, 1.45), ( 3.35,  0.45, 3.30), (-0.18, -0.26, 0.92), 15.6),
        # Upper crown boulders choking the upper throat while leaving rough natural crevices (Z ~ 5.8..7.9)
        ((2.05, 1.75, 1.70), (-1.35,  0.75, 6.25), (0.20, 0.25, -0.40), 17.2),
        ((2.10, 1.80, 1.75), ( 1.55,  0.80, 6.45), (-0.24, -0.18, 0.58), 18.9),
        ((1.65, 1.45, 1.35), ( 0.05,  0.95, 7.55), (0.15, -0.20, 1.05), 20.4),
    ]
    for rad, ctr, rot, sd in boulders:
        _add_fractured_boulder(bm_rock, rad, ctr, rot_euler=rot, seed=sd, mat_index=0)

    runtuhan_obj = make_obj("runtuhan_batu_1978", bm_rock, [mat_stone])

    # Part B: Snapped 1978 timber shoring beams pinned inside the rockfall
    bm_wood = bmesh.new()
    # Left angled broken upright post + splintered shards
    add_box(bm_wood, (0.58, 0.58, 5.40), (-2.65, -1.25, 2.75),
            rot_euler=(math.radians(16.0), math.radians(22.0), math.radians(-12.0)), bevel_s=0.03, mat_index=0)
    # Crossbeam snapped in half and wedged diagonally under mid-tier slab
    add_box(bm_wood, (4.80, 0.54, 0.54), (0.65, -1.35, 2.85),
            rot_euler=(math.radians(-8.0), math.radians(-19.0), math.radians(11.0)), bevel_s=0.03, mat_index=0)
    add_box(bm_wood, (3.20, 0.50, 0.48), (2.45, -1.65, 1.35),
            rot_euler=(math.radians(12.0), math.radians(27.0), math.radians(-18.0)), bevel_s=0.025, mat_index=0)
    balok_obj = make_obj("balok_patah_1978", bm_wood, [mat_wood])

    objs = [runtuhan_obj, balok_obj]
    smart_unwrap_multi(objs, angle_deg=58.0, margin=0.010)
    total_tris, parts_meta = validate_objects(objs, max_total_tris=3800)
    tex = bake_objects_pbr(objs, "goa_sela_runtuhan_batu", tex_size=1024, metallic_val=0.0)

    glb_path = os.path.join(MESH_DIR, "goa_sela_runtuhan_batu.glb")
    glb_bytes = export_multi_glb(objs, glb_path)
    renders = render_views(objs, "goa_sela_runtuhan_batu", [
        ("3q", (-0.58, -1.0, 0.36), 1.32, False, (0.0, 0.0, 0.0)),
        ("front", (0.0, -1.0, 0.10), 1.18, True, (0.0, 0.0, 0.0)),
        ("side", (1.0, -0.20, 0.18), 1.25, True, (0.0, 0.0, 0.0)),
    ], res_x=960, res_y=720, samples=26)
    return {
        "asset": "goa_sela_runtuhan_batu",
        "glb": glb_path,
        "glbKB": round(glb_bytes / 1024, 1),
        "totalTriangles": total_tris,
        "parts": parts_meta,
        "textures": tex,
        "renders": renders,
    }


# ===========================================================================
# Main CLI Dispatcher
# ===========================================================================
BUILDERS = {
    "gate1": build_gate1_kit,
    "valve": build_valve_stand,
    "pasak": build_pasak_batu,
    "watu_sela": build_watu_sela_gate,
    "sesajen": build_sesajen_kit,
    "lentera": build_lentera_minyak,
    "runtuhan": build_runtuhan_batu,
}


def main():
    only = None
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        for i, a in enumerate(args):
            if a == "--only" and i + 1 < len(args):
                only = {k.strip() for k in args[i + 1].split(",") if k.strip()}

    kl.ensure_dir(MESH_DIR)
    kl.ensure_dir(TEX_DIR)
    kl.ensure_dir(RENDER_DIR)

    manifest = {}
    for key, fn in BUILDERS.items():
        if only is not None and key not in only:
            continue
        info = fn()
        manifest[info["asset"]] = info

    manifest_path = os.path.join(MESH_DIR, "goa_sela_kit.meta.json")
    existing = {}
    if os.path.isfile(manifest_path):
        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                existing = json.load(f)
        except Exception:
            existing = {}
    existing.update(manifest)
    kl.write_meta(existing, manifest_path)
    print(f"\n=== ALL DONE! Manifest saved to {manifest_path} ===")


if __name__ == "__main__":
    main()
