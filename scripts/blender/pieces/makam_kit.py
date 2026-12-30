"""Desa Wening — 24. Old Cemetery 3D Kit (Makam Tua & Gerbang Makam).

Reference: docs/concept/zone3_makam_tua_cungkup.jpg & docs/art-style-spec.md
Builds 4 closed-solid, outward-normal, Cycles-PBR-baked GLB assets in build/meshes/:
1. makam_kijing_high.glb   — Javanese 3-tier mossy stone kijing grave + arched headstone & footstone
2. makam_rusak_high.glb    — Ancient sunken/tilted cracked grave w/ chipped nisan & fallen stone slab
3. makam_keramat_high.glb  — Grand 4-tier sacred tomb (for inside CungkupMakam_3D) w/ draped kain mori
4. gerbang_makam_high.glb  — Mossy concrete gate pillars, brick wall stubs & open rusted wrought-iron gates

Scale: 1 Roblox stud = 0.28 meters (kit_lib.STUD)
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


def reset_working_scene():
    for obj in list(bpy.data.objects):
        if obj.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("MKM_"):
            bpy.data.materials.remove(mat)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0


def set_ramp_stops(cr, stops):
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = stops[0][1]
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = col


def make_mossy_stone_mat(name: str, base_hex: str, dark_hex: str, moss_hex: str, roughness: float = 0.92):
    """Procedural weathered mossy concrete/stone material with height-based damp moss & AO crevices."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    texcoord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(texcoord.outputs["Object"], sep.inputs["Vector"])

    # Stone grain noise
    n_stone = nt.nodes.new("ShaderNodeTexNoise")
    n_stone.inputs["Scale"].default_value = 7.5
    n_stone.inputs["Detail"].default_value = 6.0
    n_stone.inputs["Roughness"].default_value = 0.65
    nt.links.new(texcoord.outputs["Object"], n_stone.inputs["Vector"])

    cr_stone = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(cr_stone.color_ramp, [
        (0.25, kl.hex_to_linear(dark_hex)),
        (0.75, kl.hex_to_linear(base_hex)),
    ])
    nt.links.new(n_stone.outputs["Fac"], cr_stone.inputs["Fac"])

    # Moss patch noise (stronger near base Z)
    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 4.2
    n_moss.inputs["Detail"].default_value = 5.0
    nt.links.new(texcoord.outputs["Object"], n_moss.inputs["Vector"])

    map_z = nt.nodes.new("ShaderNodeMapRange")
    map_z.inputs["From Min"].default_value = 0.0
    map_z.inputs["From Max"].default_value = 1.6
    map_z.inputs["To Min"].default_value = 0.82
    map_z.inputs["To Max"].default_value = 0.18
    nt.links.new(sep.outputs["Z"], map_z.inputs["Value"])

    mul_moss = nt.nodes.new("ShaderNodeMath")
    mul_moss.operation = "MULTIPLY"
    nt.links.new(n_moss.outputs["Fac"], mul_moss.inputs[0])
    nt.links.new(map_z.outputs["Result"], mul_moss.inputs[1])

    cr_moss = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(cr_moss.color_ramp, [
        (0.22, (0, 0, 0, 1)),
        (0.48, (1, 1, 1, 1)),
    ])
    nt.links.new(mul_moss.outputs["Value"], cr_moss.inputs["Fac"])

    mix_moss = nt.nodes.new("ShaderNodeMix")
    mix_moss.data_type = "RGBA"
    mix_moss.inputs["B"].default_value = kl.hex_to_linear(moss_hex)
    nt.links.new(cr_moss.outputs["Color"], mix_moss.inputs["Factor"])
    nt.links.new(cr_stone.outputs["Color"], mix_moss.inputs["A"])

    # Subtle AO crevice darkening
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.35
    nt.links.new(mix_moss.outputs["Result"], ao.inputs["Color"])

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.45
    nt.links.new(mix_moss.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Subtle stone bump
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(n_stone.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def make_brick_mat(name: str):
    """Weathered old Javanese red-brown brick with dark mortar & moss."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.93
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Color1"].default_value = kl.hex_to_linear("#6B4435")
    brick.inputs["Color2"].default_value = kl.hex_to_linear("#56362A")
    brick.inputs["Mortar"].default_value = kl.hex_to_linear("#52544D")
    brick.inputs["Scale"].default_value = 4.2
    brick.inputs["Mortar Size"].default_value = 0.025
    brick.inputs["Brick Width"].default_value = 0.48
    brick.inputs["Row Height"].default_value = 0.22
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])

    # Moss overlay
    n_moss = nt.nodes.new("ShaderNodeTexNoise")
    n_moss.inputs["Scale"].default_value = 3.5
    nt.links.new(tc.outputs["Object"], n_moss.inputs["Vector"])

    cr_m = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(cr_m.color_ramp, [(0.48, (0, 0, 0, 1)), (0.72, (1, 1, 1, 1))])
    nt.links.new(n_moss.outputs["Fac"], cr_m.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = kl.hex_to_linear("#4B5B44")
    nt.links.new(cr_m.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_rust_iron_mat(name: str):
    """Rusted wrought iron for cemetery gate bars (matte dark brown-rust)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.78
    bsdf.inputs["Metallic"].default_value = 0.25
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 8.0
    n.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    set_ramp_stops(cr.color_ramp, [
        (0.25, kl.hex_to_linear("#3C2D25")),
        (0.65, kl.hex_to_linear("#6D4A38")),
        (0.85, kl.hex_to_linear("#7F543D")),
    ])
    nt.links.new(n.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def add_arched_nisan(
    bm: bmesh.types.BMesh,
    center_x: float,
    center_y: float,
    base_z: float,
    width: float,
    thickness: float,
    height: float,
    rot_euler=(0.0, 0.0, 0.0),
    mat_index: int = 0,
    chipped: bool = False,
):
    """Build a closed-solid traditional arched Javanese stone headstone (Batu Nisan)."""
    # Profile in local (x, z) plane, extruded along local y in [-t/2, +t/2]
    hw = width * 0.5
    ht = thickness * 0.5
    sh_z = height * 0.62  # shoulder height where arch begins

    pts = [
        (-hw, 0.0),
        (hw, 0.0),
        (hw, sh_z),
    ]
    # Arch top with 7 segments
    arch_r = hw * 0.94
    arch_h = height - sh_z
    segs = 8
    for i in range(1, segs):
        ang = math.pi * (i / segs)
        px = math.cos(ang) * arch_r
        pz = sh_z + math.sin(ang) * arch_h
        if chipped and i <= 2:
            # Jagged broken right shoulder
            px *= 0.72
            pz = sh_z + arch_h * 0.25 + (i - 1) * 0.12
        pts.append((px, pz))
    pts.append((-hw, sh_z))

    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    origin = Vector((center_x, center_y, base_z)) * STUD

    front_verts = []
    back_verts = []
    for px, pz in pts:
        vf = rot_m @ (Vector((px, -ht, pz)) * STUD) + origin
        vb = rot_m @ (Vector((px, +ht, pz)) * STUD) + origin
        front_verts.append(bm.verts.new(vf))
        back_verts.append(bm.verts.new(vb))

    n = len(pts)
    faces = []
    # Front face (-Y normal) & back face (+Y normal)
    faces.append(bm.faces.new(front_verts))
    faces.append(bm.faces.new(list(reversed(back_verts))))
    # Perimeter side quads
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new([front_verts[j], front_verts[i], back_verts[i], back_verts[j]]))

    for f in faces:
        f.material_index = mat_index


def bake_and_export(obj, asset_name: str, tex_size: int = 1024, max_tris: int = 2200):
    """Validate, Cycles-bake Color/Roughness/Normal, bind baked PBR, and export GLB."""
    meta = kl.validate_piece(obj, max_tris=max_tris, require_closed=True)

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False

    os.makedirs(TEX_DIR, exist_ok=True)
    os.makedirs(MESH_DIR, exist_ok=True)

    col_path = os.path.join(TEX_DIR, f"{asset_name}_color.png")
    rgh_path = os.path.join(TEX_DIR, f"{asset_name}_roughness.png")
    nrm_path = os.path.join(TEX_DIR, f"{asset_name}_normal.png")

    def bake_pass(bake_type: str, out_path: str, colorspace: str):
        img = bpy.data.images.new(f"Bake_{asset_name}_{bake_type}", width=tex_size, height=tex_size, alpha=False)
        img.colorspace_settings.name = colorspace

        bake_nodes = []
        for slot in obj.material_slots:
            mat = slot.material
            if not mat or not mat.use_nodes:
                continue
            nt = mat.node_tree
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = img
            for n in nt.nodes:
                n.select = False
            node.select = True
            nt.nodes.active = node
            bake_nodes.append((nt, node))

        kl.select_only(obj)
        scene.render.bake.margin = 8
        scene.render.bake.use_clear = True
        if bake_type == "DIFFUSE":
            scene.render.bake.use_pass_direct = False
            scene.render.bake.use_pass_indirect = False
            scene.render.bake.use_pass_color = True
        bpy.ops.object.bake(type=bake_type)

        img.filepath_raw = out_path
        img.file_format = "PNG"
        img.save()

        for nt, node in bake_nodes:
            nt.nodes.remove(node)
        bpy.data.images.remove(img)

    bake_pass("DIFFUSE", col_path, "sRGB")
    bake_pass("ROUGHNESS", rgh_path, "Non-Color")
    bake_pass("NORMAL", nrm_path, "Non-Color")

    # Replace material slots with single clean baked PBR material
    baked_mat = bpy.data.materials.new(name=f"MKM_Baked_{asset_name}")
    baked_mat.use_nodes = True
    nt = baked_mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    t_col = nt.nodes.new("ShaderNodeTexImage")
    t_col.image = bpy.data.images.load(col_path, check_existing=False)
    t_col.image.colorspace_settings.name = "sRGB"
    nt.links.new(t_col.outputs["Color"], bsdf.inputs["Base Color"])

    t_rgh = nt.nodes.new("ShaderNodeTexImage")
    t_rgh.image = bpy.data.images.load(rgh_path, check_existing=False)
    t_rgh.image.colorspace_settings.name = "Non-Color"
    nt.links.new(t_rgh.outputs["Color"], bsdf.inputs["Roughness"])

    t_nrm = nt.nodes.new("ShaderNodeTexImage")
    t_nrm.image = bpy.data.images.load(nrm_path, check_existing=False)
    t_nrm.image.colorspace_settings.name = "Non-Color"
    nrm_map = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(t_nrm.outputs["Color"], nrm_map.inputs["Color"])
    nt.links.new(nrm_map.outputs["Normal"], bsdf.inputs["Normal"])

    obj.data.materials.clear()
    obj.data.materials.append(baked_mat)

    glb_path = os.path.join(MESH_DIR, f"{asset_name}.glb")
    kl.export_roblox_glb(obj, glb_path)
    meta["glb"] = glb_path
    meta["textures"] = {"color": col_path, "roughness": rgh_path, "normal": nrm_path}
    kl.write_meta(meta, os.path.join(MESH_DIR, f"{asset_name}.meta.json"))
    return meta


# ===========================================================================
# 1. MAKAM KIJING (Classic 3-Tier Javanese Mossy Stone Grave)
# ===========================================================================
def build_makam_kijing():
    m_stone = make_mossy_stone_mat("MKM_KijingStone", "#838780", "#5C615B", "#4B5D44", 0.92)
    m_nisan = make_mossy_stone_mat("MKM_NisanStone", "#8E918A", "#646862", "#4E6047", 0.90)
    m_soil  = make_mossy_stone_mat("MKM_GraveSoil", "#4B3F33", "#362C23", "#3E4D36", 0.96)

    bm = bmesh.new()
    # Ground skirt (-0.50 .. 0.0) so sloped hills never show floating gaps
    kl.add_box(bm, (4.70, 8.60, 0.55), (0.0, 0.0, -0.275), mat_index=0)
    # Tier 1: Wide mossy stone base plinth
    kl.add_box(bm, (4.55, 8.40, 0.62), (0.0, 0.0, 0.31), bevel_studs=0.06, mat_index=0)
    # Tier 2: Stepped middle kijing tier
    kl.add_box(bm, (3.85, 7.65, 0.56), (0.0, 0.0, 0.90), bevel_studs=0.05, mat_index=0)
    # Tier 3: Top kijing border walls (4 butt-jointed stone curbs leaving recessed soil bed)
    curb_z = 1.44
    curb_h = 0.52
    # Left & Right curbs
    kl.add_box(bm, (0.48, 6.90, curb_h), (-1.42, 0.0, curb_z), bevel_studs=0.04, mat_index=0)
    kl.add_box(bm, (0.48, 6.90, curb_h), (+1.42, 0.0, curb_z), bevel_studs=0.04, mat_index=0)
    # Head (+Y) & Foot (-Y) curbs (strictly between left & right curbs -> zero Z-fighting!)
    kl.add_box(bm, (2.32, 0.52, curb_h), (0.0, +3.18, curb_z), bevel_studs=0.04, mat_index=0)
    kl.add_box(bm, (2.32, 0.52, curb_h), (0.0, -3.18, curb_z), bevel_studs=0.04, mat_index=0)
    # Mounded dark grave soil inside the curb
    kl.add_box(bm, (2.28, 5.76, 0.36), (0.0, 0.0, 1.36), bevel_studs=0.14, mat_index=2)

    # Headstone (+Y end): stepped pedestal + tall arched Batu Nisan + recessed frame molding
    kl.add_box(bm, (2.35, 1.12, 0.42), (0.0, +2.85, 1.91), bevel_studs=0.04, mat_index=1)
    add_arched_nisan(bm, 0.0, +2.85, 2.12, width=1.95, thickness=0.66, height=2.45, mat_index=1)
    # Decorative proud shoulder trim block on headstone face
    kl.add_box(bm, (1.35, 0.08, 1.30), (0.0, +2.49, 3.05), bevel_studs=0.02, mat_index=0)

    # Footstone (-Y end): shorter matching arched Batu Nisan
    kl.add_box(bm, (1.90, 0.92, 0.34), (0.0, -2.85, 1.87), bevel_studs=0.04, mat_index=1)
    add_arched_nisan(bm, 0.0, -2.85, 2.04, width=1.45, thickness=0.54, height=1.65, mat_index=1)

    obj = kl.finalize_mesh("makam_kijing_high", bm, [m_stone, m_nisan, m_soil])
    return obj


# ===========================================================================
# 2. MAKAM RUSAK (Ancient Broken / Tilted Cracked Grave)
# ===========================================================================
def build_makam_rusak():
    m_stone = make_mossy_stone_mat("MKM_RusakStone", "#767A73", "#50554E", "#46593F", 0.94)
    m_nisan = make_mossy_stone_mat("MKM_RusakNisan", "#80847D", "#585D56", "#4A5C43", 0.93)
    m_soil  = make_mossy_stone_mat("MKM_RusakSoil", "#463B30", "#30271F", "#3A4933", 0.96)

    bm = bmesh.new()
    # Buried ground skirt
    kl.add_box(bm, (4.55, 8.20, 0.55), (0.0, 0.0, -0.275), mat_index=0)
    # Sunken base tier (slightly tilted in roll)
    kl.add_box(bm, (4.35, 7.95, 0.55), (0.0, 0.0, 0.25), rot_euler=(0.02, -0.04, 0.01), bevel_studs=0.06, mat_index=0)
    # Broken/split upper curbs (gap on left side where stone crumbled)
    kl.add_box(bm, (0.46, 3.10, 0.50), (-1.45, +1.85, 0.78), rot_euler=(0.0, -0.08, 0.04), bevel_studs=0.04, mat_index=0)
    kl.add_box(bm, (0.46, 2.40, 0.46), (-1.52, -2.15, 0.72), rot_euler=(0.05, -0.14, -0.06), bevel_studs=0.04, mat_index=0)
    kl.add_box(bm, (0.46, 6.70, 0.50), (+1.45, 0.0, 0.76), rot_euler=(0.0, 0.05, 0.0), bevel_studs=0.04, mat_index=0)
    kl.add_box(bm, (2.30, 0.50, 0.50), (0.0, +3.10, 0.78), bevel_studs=0.04, mat_index=0)
    kl.add_box(bm, (2.30, 0.50, 0.48), (0.0, -3.10, 0.72), bevel_studs=0.04, mat_index=0)
    # Sunken soil mound
    kl.add_box(bm, (2.35, 5.70, 0.44), (0.0, 0.0, 0.70), bevel_studs=0.16, mat_index=2)

    # Leaning, chipped arched headstone (+Y)
    kl.add_box(bm, (2.20, 1.02, 0.36), (0.04, +2.75, 1.18), rot_euler=(0.08, -0.09, 0.04), bevel_studs=0.04, mat_index=1)
    add_arched_nisan(
        bm, 0.06, +2.78, 1.32, width=1.88, thickness=0.62, height=2.35,
        rot_euler=(math.radians(9), math.radians(-11), math.radians(4)), mat_index=1, chipped=True
    )

    # Fallen broken footstone / slab lying half-buried on the left side (like zone3 concept!)
    kl.add_box(bm, (1.55, 0.52, 1.65), (-2.10, -0.55, 0.38), rot_euler=(math.radians(68), math.radians(16), math.radians(24)), bevel_studs=0.05, mat_index=1)
    # Stub of broken footstone at -Y
    kl.add_box(bm, (1.20, 0.50, 0.75), (0.12, -2.75, 1.25), rot_euler=(math.radians(-12), math.radians(7), math.radians(-8)), bevel_studs=0.04, mat_index=1)

    obj = kl.finalize_mesh("makam_rusak_high", bm, [m_stone, m_nisan, m_soil])
    return obj


# ===========================================================================
# 3. MAKAM KERAMAT (Grand Sacred Tomb for inside CungkupMakam_3D)
# ===========================================================================
def build_makam_keramat():
    m_stone = make_mossy_stone_mat("MKM_KeramatStone", "#7D8079", "#555952", "#4B5E44", 0.90)
    m_teak  = make_mossy_stone_mat("MKM_KeramatTeak", "#4E3D2E", "#36291E", "#3E4A36", 0.88)
    m_cloth = make_mossy_stone_mat("MKM_KeramatCloth", "#C8C3B4", "#9E998B", "#7F8272", 0.95)

    bm = bmesh.new()
    # Ground skirt
    kl.add_box(bm, (6.90, 12.20, 0.50), (0.0, 0.0, -0.25), mat_index=0)
    # Tier 1: Grand carved stone base platform
    kl.add_box(bm, (6.70, 11.90, 0.78), (0.0, 0.0, 0.39), bevel_studs=0.08, mat_index=0)
    # Tier 2: Stepped stone plinth
    kl.add_box(bm, (5.55, 10.65, 0.72), (0.0, 0.0, 1.14), bevel_studs=0.07, mat_index=0)
    # Tier 3: Dark weathered teak wood carved framing band
    kl.add_box(bm, (4.60, 9.50, 0.65), (0.0, 0.0, 1.825), bevel_studs=0.05, mat_index=1)
    # Tier 4: Upper sacred sarcophagus cap
    kl.add_box(bm, (3.80, 8.40, 0.62), (0.0, 0.0, 2.46), bevel_studs=0.08, mat_index=0)

    # Draped sacred faded white cloth (kain mori) across center of upper sarcophagus
    kl.add_box(bm, (3.92, 3.60, 0.14), (0.0, 0.0, 2.82), bevel_studs=0.04, mat_index=2)
    kl.add_box(bm, (0.14, 3.50, 0.95), (-1.98, 0.0, 2.38), rot_euler=(0.0, math.radians(-5), 0.0), bevel_studs=0.03, mat_index=2)
    kl.add_box(bm, (0.14, 3.50, 0.95), (+1.98, 0.0, 2.38), rot_euler=(0.0, math.radians(5), 0.0), bevel_studs=0.03, mat_index=2)

    # Tall ornate Headstone (+Y) & Footstone (-Y) maesan with stepped lotus finials
    for sy, h_scale in [(+3.45, 1.0), (-3.45, 0.82)]:
        kl.add_box(bm, (2.45, 1.25, 0.45), (0.0, sy, 2.98), bevel_studs=0.05, mat_index=1)
        add_arched_nisan(bm, 0.0, sy, 3.20, width=2.10 * h_scale, thickness=0.72, height=2.55 * h_scale, mat_index=0)
        # Crown finial cap on top of arch
        fin_z = 3.20 + 2.55 * h_scale + 0.18
        kl.add_box(bm, (0.72, 0.56, 0.36), (0.0, sy, fin_z), bevel_studs=0.06, mat_index=1)

    # Front stone offering ledge (-Y front step) for sesajen / kendi
    kl.add_box(bm, (3.40, 1.35, 0.52), (0.0, -6.58, 0.26), bevel_studs=0.05, mat_index=0)

    obj = kl.finalize_mesh("makam_keramat_high", bm, [m_stone, m_teak, m_cloth])
    return obj


# ===========================================================================
# 4. GERBANG MAKAM (Mossy Pillars + Brick Stubs + Open Rusted Wrought-Iron Gate)
# ===========================================================================
def build_gerbang_makam():
    m_stone = make_mossy_stone_mat("MKM_GateStone", "#7D8179", "#545952", "#4B5D44", 0.92)
    m_brick = make_brick_mat("MKM_GateBrick")
    m_iron  = make_rust_iron_mat("MKM_GateIron")

    bm = bmesh.new()
    # Two heavy mossy concrete gate pillars at X = -7.2 and X = +7.2 (clear opening = 11.4 studs!)
    for sx in (-7.2, +7.2):
        # Buried footing skirt
        kl.add_box(bm, (3.20, 3.20, 0.80), (sx, 0.0, -0.40), mat_index=0)
        # Lower pillar plinth
        kl.add_box(bm, (3.10, 3.10, 1.60), (sx, 0.0, 0.80), bevel_studs=0.06, mat_index=0)
        # Main pillar shaft
        kl.add_box(bm, (2.65, 2.65, 6.80), (sx, 0.0, 5.00), bevel_studs=0.05, mat_index=0)
        # 3-tier beveled capstone (matches zone3_makam_tua_cungkup.jpg!)
        kl.add_box(bm, (3.25, 3.25, 0.62), (sx, 0.0, 8.71), bevel_studs=0.05, mat_index=0)
        kl.add_box(bm, (2.85, 2.85, 0.45), (sx, 0.0, 9.25), bevel_studs=0.05, mat_index=0)
        kl.add_box(bm, (2.15, 2.15, 0.38), (sx, 0.0, 9.67), bevel_studs=0.06, mat_index=0)

        # Flanking weathered brick wall stub extending outward 5.5 studs
        dir_x = -1.0 if sx < 0 else 1.0
        wx = sx + dir_x * (1.35 + 2.75)
        kl.add_box(bm, (5.40, 1.55, 0.70), (wx, 0.0, -0.35), mat_index=0)
        kl.add_box(bm, (5.40, 1.45, 5.10), (wx, 0.0, 2.55), bevel_studs=0.03, mat_index=1)
        kl.add_box(bm, (5.60, 1.85, 0.55), (wx, 0.0, 5.38), bevel_studs=0.05, mat_index=0)

        # Open swung rusted wrought-iron gate leaf (hinged on inner pillar face, swung inward +Y ~72 deg!)
        hinge_x = sx - dir_x * 1.38
        hinge_y = 0.0
        leaf_len = 5.40
        angle = math.radians(72.0) if sx < 0 else math.radians(108.0)
        ux, uy = math.cos(angle), math.sin(angle)

        def lp(dist, z):
            return (hinge_x + ux * dist, hinge_y + uy * dist, z)

        # Hinge & outer stile posts
        kl.add_beam(bm, lp(0.08, 0.65), lp(0.08, 7.60), 0.24, 0.24, mat_index=2)
        kl.add_beam(bm, lp(leaf_len, 0.65), lp(leaf_len, 9.10), 0.24, 0.24, mat_index=2)
        # Bottom & mid horizontal rails
        kl.add_beam(bm, lp(0.08, 0.85), lp(leaf_len, 0.85), 0.20, 0.22, mat_index=2)
        kl.add_beam(bm, lp(0.08, 4.10), lp(leaf_len, 4.10), 0.18, 0.18, mat_index=2)
        # Sweeping arched top rail (rises gracefully toward center meeting edge like concept art!)
        segs = 6
        for i in range(segs):
            t0 = i / segs
            t1 = (i + 1) / segs
            z0 = 7.45 + 1.65 * (t0 ** 1.35)
            z1 = 7.45 + 1.65 * (t1 ** 1.35)
            kl.add_beam(bm, lp(0.08 + t0 * (leaf_len - 0.08), z0), lp(0.08 + t1 * (leaf_len - 0.08), z1), 0.20, 0.20, mat_index=2)

        # Vertical wrought-iron spear bars
        num_bars = 8
        for b in range(1, num_bars):
            tb = b / num_bars
            d = 0.08 + tb * (leaf_len - 0.08)
            z_top = 7.45 + 1.65 * (tb ** 1.35) + 0.55
            kl.add_beam(bm, lp(d, 0.85), lp(d, z_top), 0.12, 0.12, mat_index=2)

    obj = kl.finalize_mesh("gerbang_makam_high", bm, [m_stone, m_brick, m_iron])
    return obj


def main():
    reset_working_scene()
    results = []

    builders = [
        ("makam_kijing_high", build_makam_kijing, 1800),
        ("makam_rusak_high", build_makam_rusak, 1800),
        ("makam_keramat_high", build_makam_keramat, 2200),
        ("gerbang_makam_high", build_gerbang_makam, 2600),
    ]

    for name, fn, max_tris in builders:
        reset_working_scene()
        obj = fn()
        meta = bake_and_export(obj, name, tex_size=1024, max_tris=max_tris)
        results.append(meta)
        print(f"BUILT {name}: tris={meta['triangles']} dims={meta['dimensionsStuds']} nonManifold={meta['nonManifoldEdges']} inv={meta['invertedIslands']}")

    # Assemble all 4 side-by-side in Blender scene for quick visual preview via `look`!
    reset_working_scene()
    offsets = [-4.2, -2.0, 0.6, 5.2]
    for (name, _, _), ox in zip(builders, offsets):
        glb = os.path.join(MESH_DIR, f"{name}.glb")
        bpy.ops.import_scene.gltf(filepath=glb)
        for o in bpy.context.selected_objects:
            if o.parent is None:
                o.location.x += ox
    print("ALL 4 CEMETERY 3D MODELS BUILT & PREVIEWED!")


if __name__ == "__main__":
    main()
