"""Shared Blender Python (bpy) library for Desa Wening modular kit recipes.

Enforces every blender-modular-kit-recipe standard:
- 1 Roblox stud = 0.28 meters
- hex_to_linear() sRGB-to-Linear conversion (never pale/washed-out colors!)
- add_beam(p1, p2) exact point-to-point geometry (never reversed braces!)
- Closed-solid (0 non-manifold edges) + per-island outward normal check (0 inside-out faces!)
- Safe selection hygiene before UV unwrapping, Cycles PBR baking, and GLB/FBX export
"""

import json
import math
import os
import bpy
import bmesh
from mathutils import Vector, Euler

STUD = 0.28  # 1 Roblox stud in meters


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear(hex_str: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    """Convert an #RRGGBB sRGB hex color sampled from concept art into Blender Linear RGBA."""
    h = hex_str.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), alpha)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def ensure_dir(path: str):
    if path:
        os.makedirs(path, exist_ok=True)


def select_only(obj):
    """Ensure ONLY target mesh is selected (prevents Cycles 'Light is not a mesh' errors)."""
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def make_matte_material(name: str, hex_or_rgba, roughness: float = 0.90, metallic: float = 0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    rgba = hex_to_linear(hex_or_rgba) if isinstance(hex_or_rgba, str) else hex_or_rgba
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat


def add_box(
    bm: bmesh.types.BMesh,
    size_studs: tuple[float, float, float],
    center_studs: tuple[float, float, float],
    rot_euler: tuple[float, float, float] = (0.0, 0.0, 0.0),
    bevel_studs: float = 0.0,
    mat_index: int = 0,
):
    """Create a closed-solid box in bmesh using Roblox stud coordinates (X, Y=depth, Z=up)."""
    sx, sy, sz = (v * STUD for v in size_studs)
    cx, cy, cz = (v * STUD for v in center_studs)
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    for v in verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        v.co = (rot_m @ p) + Vector((cx, cy, cz))

    edges = list({e for v in verts for e in v.link_edges})
    faces = list({f for v in verts for f in v.link_faces})
    for f in faces:
        f.material_index = mat_index

    if bevel_studs > 0.0:
        bev = bmesh.ops.bevel(
            bm,
            geom=edges,
            offset=bevel_studs * STUD,
            segments=1,
            affect="EDGES",
            clamp_overlap=True,
        )
        for bf in bev.get("faces", []):
            bf.material_index = mat_index


def add_beam(
    bm: bmesh.types.BMesh,
    p1_studs: tuple[float, float, float],
    p2_studs: tuple[float, float, float],
    w_studs: float,
    h_studs: float,
    mat_index: int = 0,
):
    """Create an exact point-to-point closed-solid beam from p1 to p2 (impossible to flip!)."""
    v1 = Vector(p1_studs) * STUD
    v2 = Vector(p2_studs) * STUD
    diff = v2 - v1
    length = diff.length
    if length < 1e-5:
        return
    mid = (v1 + v2) * 0.5
    rot_m = diff.normalized().to_track_quat("Z", "Y").to_matrix()
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    for v in verts:
        p = Vector((v.co.x * w_studs * STUD, v.co.y * h_studs * STUD, v.co.z * length))
        v.co = (rot_m @ p) + mid
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index


def add_cyl(
    bm: bmesh.types.BMesh,
    rad_studs: float,
    height_studs: float,
    center_studs: tuple[float, float, float],
    segs: int = 12,
    rot_euler: tuple[float, float, float] = (0.0, 0.0, 0.0),
    mat_index: int = 0,
):
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=rad_studs * STUD,
        radius2=rad_studs * STUD,
        depth=height_studs * STUD,
    )
    verts = ret["verts"]
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    cx, cy, cz = (v * STUD for v in center_studs)
    for v in verts:
        v.co = (rot_m @ v.co) + Vector((cx, cy, cz))
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_index


def finalize_mesh(name: str, bm: bmesh.types.BMesh, materials: list, island_margin: float = 0.015):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for m in materials:
        obj.data.materials.append(m)

    select_only(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=island_margin)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def _count_inverted_islands(bm: bmesh.types.BMesh) -> tuple[int, int]:
    visited = set()
    islands, inverted = 0, 0
    for f in bm.faces:
        if f in visited:
            continue
        islands += 1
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
        if vol < 0:
            inverted += 1
    return islands, inverted


def validate_piece(obj, max_tris: int, require_closed: bool = True) -> dict:
    select_only(obj)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    non_manifold = [e for e in bm.edges if not e.is_manifold]
    tri_count = sum(len(f.verts) - 2 for f in bm.faces)
    has_uv = len(obj.data.uv_layers) > 0
    signed_vol = bm.calc_volume(signed=True)
    islands, inverted_islands = _count_inverted_islands(bm)
    has_neg_scale = any(s < 0 for s in obj.scale)
    bm.to_mesh(obj.data)
    bm.free()

    errors = []
    if require_closed and len(non_manifold) > 0:
        errors.append(f"Non-manifold edges: {len(non_manifold)}")
    if require_closed and (signed_vol <= 0 or inverted_islands > 0):
        errors.append(f"Inside-out normals detected (signed_vol={signed_vol:.4f}, inverted_islands={inverted_islands})")
    if has_neg_scale:
        errors.append(f"Negative object scale detected: {list(obj.scale)}")
    if tri_count > max_tris:
        errors.append(f"Triangles {tri_count} > budget {max_tris}")
    if not has_uv:
        errors.append("Missing UV layer")
    if errors:
        raise ValueError(f"[{obj.name}] Validation failed: " + "; ".join(errors))

    dims = [round(d / STUD, 2) for d in obj.dimensions]
    return {
        "name": obj.name,
        "triangles": tri_count,
        "islands": islands,
        "invertedIslands": inverted_islands,
        "nonManifoldEdges": len(non_manifold),
        "signedVolumeM3": round(signed_vol, 3),
        "hasUV": has_uv,
        "dimensionsStuds": dims,
    }


def export_roblox_glb(obj, out_path: str):
    ensure_dir(os.path.dirname(out_path))
    select_only(obj)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
    )


def export_roblox_fbx(obj, out_path: str, embed_textures: bool = True):
    ensure_dir(os.path.dirname(out_path))
    select_only(obj)
    bpy.ops.export_scene.fbx(
        filepath=out_path,
        use_selection=True,
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z",
        axis_up="Y",
        use_mesh_modifiers=True,
        mesh_smooth_type="FACE",
        bake_space_transform=True,
        path_mode="COPY" if embed_textures else "AUTO",
        embed_textures=embed_textures,
    )


def write_meta(meta: dict, out_json: str):
    ensure_dir(os.path.dirname(out_json))
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)


def make_procedural_pbr_material(
    name: str,
    base_hex: str,
    roughness: float = 0.90,
    metallic: float = 0.0,
    noise_scale: float = 18.0,
    detail_scale: float = 85.0,
    roughness_var: float = 0.08,
    bump_strength: float = 0.14,
    ao_distance: float = 0.45,
    ao_tint_hex: str = "#3A484F",
    ao_strength: float = 0.32,
    moss_tint_hex: str | None = None,
    moss_strength: float = 0.0,
):
    """Build a matte horror Principled BSDF material with macro/micro procedural noise,
    roughness variation, micro-bump normal, cool-slate/moss crevice AO (never flat black),
    and optional low-Z damp moss tint band.
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out_node = nt.nodes.new("ShaderNodeOutputMaterial")
    out_node.location = (760, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (440, 0)
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(bsdf.outputs["BSDF"], out_node.inputs["Surface"])

    # Object-space coordinates so scale stays consistent across modular pieces
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-860, 0)

    # Macro noise (color breakup + broad weathering)
    macro_noise = nt.nodes.new("ShaderNodeTexNoise")
    macro_noise.location = (-600, 180)
    macro_noise.inputs["Scale"].default_value = noise_scale
    macro_noise.inputs["Detail"].default_value = 6.0
    macro_noise.inputs["Roughness"].default_value = 0.58
    nt.links.new(tex_coord.outputs["Object"], macro_noise.inputs["Vector"])

    # Micro noise (grain + roughness variation + bump)
    micro_noise = nt.nodes.new("ShaderNodeTexNoise")
    micro_noise.location = (-600, -140)
    micro_noise.inputs["Scale"].default_value = detail_scale
    micro_noise.inputs["Detail"].default_value = 8.0
    micro_noise.inputs["Roughness"].default_value = 0.62
    nt.links.new(tex_coord.outputs["Object"], micro_noise.inputs["Vector"])

    base_rgba = hex_to_linear(base_hex)
    dark_rgba = (base_rgba[0] * 0.78, base_rgba[1] * 0.79, base_rgba[2] * 0.81, 1.0)
    light_rgba = (min(1.0, base_rgba[0] * 1.12), min(1.0, base_rgba[1] * 1.11), min(1.0, base_rgba[2] * 1.09), 1.0)

    # Base color breakup via macro noise
    mix_macro = nt.nodes.new("ShaderNodeMix")
    mix_macro.data_type = "RGBA"
    mix_macro.blend_type = "MIX"
    mix_macro.location = (-320, 220)
    mix_macro.inputs[6].default_value = dark_rgba
    mix_macro.inputs[7].default_value = light_rgba
    nt.links.new(macro_noise.outputs["Fac"], mix_macro.inputs[0])

    # Subtle micro grain modulation
    mix_micro = nt.nodes.new("ShaderNodeMix")
    mix_micro.data_type = "RGBA"
    mix_micro.blend_type = "MULTIPLY"
    mix_micro.location = (-120, 220)
    mix_micro.inputs[0].default_value = 0.16
    nt.links.new(mix_macro.outputs[2], mix_micro.inputs[6])
    nt.links.new(micro_noise.outputs["Color"], mix_micro.inputs[7])

    color_out = mix_micro.outputs[2]

    # Optional low-Z damp moss band near bases/plinths
    if moss_tint_hex and moss_strength > 0.0:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        sep.location = (-600, 440)
        nt.links.new(tex_coord.outputs["Object"], sep.inputs["Vector"])

        moss_ramp = nt.nodes.new("ShaderNodeMapRange")
        moss_ramp.location = (-380, 440)
        moss_ramp.clamp = True
        moss_ramp.inputs["From Min"].default_value = 0.0
        moss_ramp.inputs["From Max"].default_value = 0.85
        moss_ramp.inputs["To Min"].default_value = moss_strength
        moss_ramp.inputs["To Max"].default_value = 0.0
        nt.links.new(sep.outputs["Z"], moss_ramp.inputs["Value"])

        mix_moss = nt.nodes.new("ShaderNodeMix")
        mix_moss.data_type = "RGBA"
        mix_moss.blend_type = "MIX"
        mix_moss.location = (60, 320)
        mix_moss.inputs[7].default_value = hex_to_linear(moss_tint_hex)
        nt.links.new(moss_ramp.outputs["Result"], mix_moss.inputs[0])
        nt.links.new(color_out, mix_moss.inputs[6])
        color_out = mix_moss.outputs[2]

    # Crevice Ambient Occlusion tinted cool-slate/moss (never pure flat black)
    ao_node = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao_node.location = (-120, 480)
    ao_node.samples = 16
    ao_node.inputs["Distance"].default_value = ao_distance

    ao_tint = nt.nodes.new("ShaderNodeMix")
    ao_tint.data_type = "RGBA"
    ao_tint.blend_type = "MIX"
    ao_tint.location = (80, 480)
    ao_tint.inputs[6].default_value = hex_to_linear(ao_tint_hex)
    ao_tint.inputs[7].default_value = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao_node.outputs["AO"], ao_tint.inputs[0])

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.location = (240, 260)
    mix_ao.inputs[0].default_value = ao_strength
    nt.links.new(color_out, mix_ao.inputs[6])
    nt.links.new(ao_tint.outputs[2], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    # Procedural roughness variation clamped within matte horror bounds
    r_min = max(0.05, roughness - roughness_var)
    r_max = min(0.98, roughness + roughness_var)
    r_map = nt.nodes.new("ShaderNodeMapRange")
    r_map.location = (120, -40)
    r_map.clamp = True
    r_map.inputs["From Min"].default_value = 0.25
    r_map.inputs["From Max"].default_value = 0.75
    r_map.inputs["To Min"].default_value = r_min
    r_map.inputs["To Max"].default_value = r_max
    nt.links.new(micro_noise.outputs["Fac"], r_map.inputs["Value"])
    nt.links.new(r_map.outputs["Result"], bsdf.inputs["Roughness"])

    # Micro-detail bump normal
    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (160, -240)
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(micro_noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def bake_pbr_maps(obj, out_dir: str, prefix: str, size: int = 1024, samples: int = 32) -> dict[str, str]:
    """Bake procedural Color (albedo + crevice AO, no cast shadows), Roughness, and Normal
    tangent-space PNG maps via Cycles CPU, plus Metallic if any material uses metallic > 0.
    """
    ensure_dir(out_dir)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.render.bake.margin = 8
    scene.render.bake.use_clear = True

    select_only(obj)

    has_metallic = False
    for mat in obj.data.materials:
        if mat and mat.use_nodes:
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf and (bsdf.inputs["Metallic"].default_value > 0.0 or bsdf.inputs["Metallic"].is_linked):
                has_metallic = True
                break

    def _run_bake(suffix: str, bake_type: str, colorspace: str, pass_filter: set[str] | None = None) -> str:
        img_name = f"{prefix}_{suffix}"
        img = bpy.data.images.new(img_name, width=size, height=size, alpha=False)
        img.colorspace_settings.name = colorspace
        temp_nodes = []
        for mat in obj.data.materials:
            if not mat or not mat.use_nodes:
                continue
            nt = mat.node_tree
            tex_node = nt.nodes.new("ShaderNodeTexImage")
            tex_node.image = img
            for n in nt.nodes:
                n.select = False
            tex_node.select = True
            nt.nodes.active = tex_node
            temp_nodes.append((nt, tex_node))

        select_only(obj)
        if pass_filter is not None:
            bpy.ops.object.bake(type=bake_type, pass_filter=pass_filter)
        else:
            bpy.ops.object.bake(type=bake_type)

        out_path = os.path.join(out_dir, f"{prefix}_{suffix}.png")
        img.filepath_raw = out_path
        img.file_format = "PNG"
        img.save()

        for nt, tex_node in temp_nodes:
            nt.nodes.remove(tex_node)
        bpy.data.images.remove(img)
        return out_path

    outputs: dict[str, str] = {
        "color": _run_bake("color", "DIFFUSE", "sRGB", pass_filter={"COLOR"}),
        "roughness": _run_bake("roughness", "ROUGHNESS", "Non-Color"),
        "normal": _run_bake("normal", "NORMAL", "Non-Color"),
    }
    if has_metallic:
        saved_links = []
        temp_emits = []
        for mat in obj.data.materials:
            if not mat or not mat.use_nodes:
                continue
            nt = mat.node_tree
            out_n = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
            bsdf = nt.nodes.get("Principled BSDF")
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
                v = met_in.default_value
                emit.inputs["Color"].default_value = (v, v, v, 1.0)
            nt.links.new(emit.outputs["Emission"], surf_in)
            temp_emits.append((nt, emit))

        outputs["metallic"] = _run_bake("metallic", "EMIT", "Non-Color")

        for nt, surf_in, prev_sock in saved_links:
            for lk in list(surf_in.links):
                nt.links.remove(lk)
            if prev_sock is not None:
                nt.links.new(prev_sock, surf_in)
        for nt, emit in temp_emits:
            nt.nodes.remove(emit)
    return outputs
