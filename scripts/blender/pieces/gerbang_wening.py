"""Blender Python recipe for Desa Wening Hero Landmark #1: Gerbang Wening.

Reference: docs/concept/ref_3d_pendopo_gerbang_bendungan.jpg (Center)
Palette:   docs/art-style-spec.md (Mossy Concrete + Weathered Teak)
Budgets:   High <= 4,500 tris | Low <= 1,500 tris | Closed solid (0 non-manifold edges)

Run headlessly:
  blender --background --python scripts/blender/pieces/gerbang_wening.py
"""

import os
import sys
import bmesh

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT_DIR, "scripts", "blender"))

import kit_lib as kl  # noqa: E402


def build_gerbang(detail: str = "high"):
    bm = bmesh.new()
    bev = 0.14 if detail == "high" else 0.0

    # Material indices: 0 = Mossy Concrete, 1 = Darker Plinth Concrete, 2 = Weathered Teak Frame, 3 = Sign Panel Concrete
    pillar_xs = (-16.0, 16.0)

    for px in pillar_xs:
        # Stepped concrete plinth base (3 tiers on High, 2 tiers on Low)
        kl.add_box(bm, (5.8, 5.8, 1.4), (px, 0.0, 0.7), bevel_studs=bev, mat_index=1)
        kl.add_box(bm, (4.8, 4.8, 1.4), (px, 0.0, 2.1), bevel_studs=bev, mat_index=1)
        if detail == "high":
            kl.add_box(bm, (4.2, 4.2, 0.8), (px, 0.0, 3.2), bevel_studs=bev * 0.7, mat_index=0)

        # Main square concrete shaft
        kl.add_box(bm, (3.6, 3.6, 13.8), (px, 0.0, 10.5), bevel_studs=bev, mat_index=0)

        # Mid decorative concrete molding band (High only)
        if detail == "high":
            kl.add_box(bm, (4.2, 4.2, 0.9), (px, 0.0, 13.6), bevel_studs=bev * 0.6, mat_index=1)

        # Upper capital & overhanging concrete cap
        kl.add_box(bm, (4.5, 4.5, 1.2), (px, 0.0, 18.0), bevel_studs=bev, mat_index=0)
        kl.add_box(bm, (5.4, 5.4, 1.4), (px, 0.0, 19.3), bevel_studs=bev, mat_index=1)
        if detail == "high":
            kl.add_box(bm, (4.0, 4.0, 0.7), (px, 0.0, 20.35), bevel_studs=bev * 0.6, mat_index=0)

    # Top overhead teak-framed concrete blank sign beam (NO text — Roblox moderation safe)
    # Upper & lower teak timber rails spanning between the two pillars
    kl.add_box(bm, (29.2, 2.4, 1.1), (0.0, 0.0, 17.6), bevel_studs=bev * 0.7, mat_index=2)
    kl.add_box(bm, (29.2, 2.4, 1.1), (0.0, 0.0, 13.0), bevel_studs=bev * 0.7, mat_index=2)
    # Recessed weathered concrete sign slab (blank)
    kl.add_box(bm, (28.6, 1.4, 3.6), (0.0, 0.0, 15.3), bevel_studs=0.0, mat_index=3)

    # Subtle side timber vertical frame trim (High only)
    if detail == "high":
        kl.add_box(bm, (0.9, 2.2, 3.6), (-13.9, 0.0, 15.3), bevel_studs=bev * 0.5, mat_index=2)
        kl.add_box(bm, (0.9, 2.2, 3.6), (13.9, 0.0, 15.3), bevel_studs=bev * 0.5, mat_index=2)

    mats = [
        kl.make_matte_material("Concrete_Mossy", (0.48, 0.50, 0.47, 1.0), roughness=0.92),
        kl.make_matte_material("Concrete_PlinthDark", (0.37, 0.40, 0.35, 1.0), roughness=0.95),
        kl.make_matte_material("Wood_WeatheredTeak", (0.31, 0.24, 0.18, 1.0), roughness=0.90),
        kl.make_matte_material("Concrete_SignBlank", (0.55, 0.56, 0.54, 1.0), roughness=0.90),
    ]
    return kl.finalize_mesh(f"gerbang_wening_{detail}", bm, mats)


def main():
    kl.reset_scene()
    high_obj = build_gerbang("high")
    high_stats = kl.validate_piece(high_obj, max_tris=4500, require_closed=True)
    kl.export_roblox_fbx(high_obj, os.path.join(ROOT_DIR, "build", "meshes", "gerbang_wening_high.fbx"))
    kl.render_preview(high_obj, os.path.join(ROOT_DIR, "build", "previews", "gerbang_wening_preview.png"))

    kl.reset_scene()
    low_obj = build_gerbang("low")
    low_stats = kl.validate_piece(low_obj, max_tris=1500, require_closed=True)
    kl.export_roblox_fbx(low_obj, os.path.join(ROOT_DIR, "build", "meshes", "gerbang_wening_low.fbx"))

    kl.write_meta(
        {"pieceId": "gerbang_wening", "high": high_stats, "low": low_stats},
        os.path.join(ROOT_DIR, "build", "meshes", "gerbang_wening_meta.json"),
    )
    print("SUCCESS:", high_stats, low_stats)


if __name__ == "__main__":
    main()
