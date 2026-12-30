"""Desa Jagad Liya (1996) — Accurate Balai Desa Map v2 (Live Studio Geometry).

Reads build/village_live_map.json (dumped straight from Workspace.MapBlockout)
and renders build/textures/act1d/peta_desa_1996_v2.png at 1468x1000
(matching papan_peta_desa_canvas aspect ratio 4.96 : 3.38 = 1.467).

Ground Rules:
  - ZERO cardinal compass words/letters (Utara/Selatan/Timur/Barat, N/S/E/W, U/S/T/B).
  - ZERO story spoilers (no Goa Sela, no L08 Forbidden Ruins, no Trail_ToForbidden, no Ratna/rituals).
  - Authentic 1996 Javanese village RT/Blok complex coding matching roadside signposts.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
LIVE_JSON = REPO_ROOT / "build" / "village_live_map.json"
OUT_PATH = REPO_ROOT / "build" / "textures" / "act1d" / "peta_desa_1996_v2.png"
FONT_DIR = Path(r"C:\Windows\Fonts")

# Exact world -> canvas mapping (aspect 1468x1000 matches 4.96x3.38)
W, H = 1468, 1000
WX0, WX1 = 1090.0, 2145.0
WZ0, WZ1 = -475.0, 405.0
VX0, VX1 = 58.0, W - 58.0
VY0, VY1 = 108.0, H - 56.0

# Complex coding (shared single source of truth with Studio signposts & RT plaques!)
ZONE_META = {
    "RT01": {
        "code": "RT 01",
        "name": "ALUN-ALUN",
        "fill": (196, 178, 146, 72),
        "outline": (122, 92, 62, 165),
        "bldg": (152, 102, 72, 238),
        "hull": [(1352, -72), (1808, -72), (1808, 178), (1468, 185), (1352, 58)],
    },
    "RT02": {
        "code": "RT 02",
        "name": "BENGKEL",
        "fill": (196, 152, 128, 66),
        "outline": (132, 78, 60, 165),
        "bldg": (144, 88, 68, 232),
        "hull": [(1198, -198), (1395, -198), (1435, 212), (1198, 212)],
    },
    "RT03": {
        "code": "RT 03",
        "name": "SD & BERINGIN",
        "fill": (156, 174, 140, 70),
        "outline": (78, 102, 68, 165),
        "bldg": (122, 126, 86, 235),
        "hull": [(1390, -248), (1748, -248), (1748, -128), (1390, -128)],
    },
    "RT04": {
        "code": "RT 04",
        "name": "SUNGAI",
        "fill": (142, 166, 176, 68),
        "outline": (68, 98, 114, 165),
        "bldg": (106, 118, 130, 232),
        "hull": [(1745, -142), (2102, -142), (2102, 180), (1798, 180), (1745, -2)],
    },
    "SAWAH": {
        "code": "BLOK S",
        "name": "SAWAH",
        "fill": (176, 186, 128, 76),
        "outline": (96, 112, 62, 170),
        "bldg": (140, 126, 76, 232),
        "hull": [(1215, 222), (1895, 222), (1895, 396), (1215, 396)],
    },
}

BUILDING_ZONE = {
    "B02_Pendopo_3D": "RT01",
    "B03_Musholla": "RT01",
    "B04_WarungBuSari": "RT01",
    "B05_PosRonda_3D": "RT01",
    "B06_JogloLurah": "RT01",
    "B11_RumahBataSelatan": "RT01",
    "B16_BalaiDesa": "RT01",
    "B19_RumahKayuTengah": "RT01",
    "B01_FamilyHouse": "RT02",
    "B09_RumahBataUtara": "RT02",
    "B12_RumahKayuBarat": "RT02",
    "B17_BengkelMotor": "RT02",
    "B18_RumahTigaLantaiB": "RT02",
    "B07_JogloSesepuh": "RT03",
    "B15_SDDesa": "RT03",
    "B20_RumahLimasanUtara": "RT03",
    "B08_LimasanTimur": "RT04",
    "B10_RumahTigaLantai": "RT04",
    "B13_RumahKayuSungai": "RT04",
    "B14_WarungKopi_3D": "RT04",
    "B21_PosRondaTimur_3D": "RT04",
    "B22_GubukSawah_A": "SAWAH",
    "B23_GubukSawah_B": "SAWAH",
    "D01_RumahLimasanBarat": "SAWAH",
    "D02_RumahTaniSelatan": "SAWAH",
    "D03_LumbungPadi": "SAWAH",
    "D04_RumahWargaSawah": "SAWAH",
    "D05_KandangTernak": "SAWAH",
}

KEY_SHORT_LABEL = {
    "B01_FamilyHouse": "R. Lastri",
    "B02_Pendopo_3D": "Pendopo",
    "B03_Musholla": "Musholla",
    "B04_WarungBuSari": "Warung",
    "B05_PosRonda_3D": "Pos Ronda",
    "B06_JogloLurah": "R. Lurah",
    "B07_JogloSesepuh": "Joglo",
    "B14_WarungKopi_3D": "Warung II",
    "B15_SDDesa": "SD Desa",
    "B16_BalaiDesa": "Balai Desa",
    "B17_BengkelMotor": "Bengkel",
    "B21_PosRondaTimur_3D": "Pos II",
    "D03_LumbungPadi": "Lumbung",
    "D05_KandangTernak": "Kandang",
}


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for name in candidates:
        p = FONT_DIR / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def smooth_noise(h: int, w: int, scale: int, rng: np.random.Generator) -> np.ndarray:
    gh = max(2, h // scale + 2)
    gw = max(2, w // scale + 2)
    grid = rng.random((gh, gw), dtype=np.float32)
    img = Image.fromarray((grid * 255.0).astype(np.uint8), mode="L").resize(
        (w, h), resample=Image.Resampling.BICUBIC
    )
    return np.asarray(img, dtype=np.float32) / 255.0


def fbm_noise(h: int, w: int, scales: list[tuple[int, float]], rng: np.random.Generator) -> np.ndarray:
    acc = np.zeros((h, w), dtype=np.float32)
    wsum = 0.0
    for sc, wt in scales:
        acc += smooth_noise(h, w, sc, rng) * wt
        wsum += wt
    return np.clip(acc / max(1e-6, wsum), 0.0, 1.0)


def wp(wx: float, wz: float) -> tuple[float, float]:
    px = VX0 + (wx - WX0) / (WX1 - WX0) * (VX1 - VX0)
    py = VY0 + (wz - WZ0) / (WZ1 - WZ0) * (VY1 - VY0)
    return (px, py)


def draw_ink_label(draw, pos, text, font, ink=(36, 28, 22, 255), halo=(224, 212, 184, 240), anchor="mm"):
    x, y = pos
    for ox, oy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)]:
        draw.text((x + ox, y + oy), text, font=font, fill=halo, anchor=anchor)
    draw.text((x, y), text, font=font, fill=ink, anchor=anchor)


def draw_dashed_poly(draw, pts, color, width=2, dash=10, gap=6):
    for a, b in zip(pts, pts[1:] + [pts[0]]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        dist = math.hypot(dx, dy)
        if dist < 1:
            continue
        ux, uy = dx / dist, dy / dist
        pos = 0.0
        while pos < dist:
            end = min(dist, pos + dash)
            draw.line(
                [(a[0] + ux * pos, a[1] + uy * pos), (a[0] + ux * end, a[1] + uy * end)],
                fill=color,
                width=width,
            )
            pos += dash + gap


def main():
    data = json.loads(LIVE_JSON.read_text(encoding="utf-8"))
    rng = np.random.default_rng(1996052)

    # 1. Aged 1996 yellowed drafting paper base
    macro = fbm_noise(H, W, [(160, 0.50), (54, 0.30), (14, 0.20)], rng)
    micro = rng.normal(0.0, 2.0, (H, W)).astype(np.float32)
    paper = np.zeros((H, W, 3), dtype=np.float32)
    paper[..., 0] = 226.0 + (macro - 0.5) * 22.0 + micro
    paper[..., 1] = 213.0 + (macro - 0.5) * 20.0 + micro
    paper[..., 2] = 183.0 + (macro - 0.5) * 24.0 + micro

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx / W - 0.5) * 2.0
    ny = (yy / H - 0.5) * 2.0
    edge = np.clip((nx * nx * 0.70 + ny * ny * 0.85) * 0.42, 0.0, 0.44)
    paper[..., 0] -= edge * 34.0
    paper[..., 1] -= edge * 40.0
    paper[..., 2] -= edge * 46.0

    # Faint paper fold creases
    vc = np.exp(-((xx - W * 0.50) ** 2) / 18.0) * 16.0
    hc = np.exp(-((yy - H * 0.52) ** 2) / 18.0) * 14.0
    paper -= (vc + hc)[..., None]

    img = Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8), mode="RGB")
    dr = ImageDraw.Draw(img, "RGBA")

    ink = (40, 32, 24, 255)
    ink_soft = (76, 62, 48, 220)
    halo = (224, 212, 184, 242)

    # 2. Subtle survey grid
    for gx in range(1140, 2140, 100):
        dr.line([wp(gx, WZ0), wp(gx, WZ1)], fill=(124, 110, 88, 38), width=1)
    for gz in range(-450, 400, 100):
        dr.line([wp(WX0, gz), wp(WX1, gz)], fill=(124, 110, 88, 38), width=1)

    # 3. Woodland wash behind Beringin & Makam (upper strip)
    hutan_poly = [wp(1100, -470), wp(1940, -470), wp(1930, -245), wp(1560, -235), wp(1100, -245)]
    dr.polygon(hutan_poly, fill=(134, 148, 114, 88))
    tree_rng = np.random.default_rng(7711)
    for _ in range(96):
        tx = float(tree_rng.uniform(1120, 1915))
        tz = float(tree_rng.uniform(-460, -255))
        if 1535 < tx < 1805 and -455 < tz < -325:
            continue
        cx, cy = wp(tx, tz)
        r = float(tree_rng.uniform(10, 18))
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(116, 130, 96, 105), outline=(72, 84, 58, 125), width=1)

    # 4. Exact Complex Zone washes & dashed borders (RT 01..04 + BLOK SAWAH)
    for zkey, meta in ZONE_META.items():
        pts = [wp(x, z) for x, z in meta["hull"]]
        dr.polygon(pts, fill=meta["fill"])
        draw_dashed_poly(dr, pts, meta["outline"], width=2, dash=10, gap=6)

    # 5. Live Sawah paddy water rectangles straight from Studio
    for r in data["river"]:
        if r["n"].startswith("PaddyWater_"):
            x0, y0 = wp(r["x"] - r["sx"] * 0.5, r["z"] - r["sz"] * 0.5)
            x1, y1 = wp(r["x"] + r["sx"] * 0.5, r["z"] + r["sz"] * 0.5)
            dr.rectangle([x0, y0, x1, y1], fill=(154, 174, 130, 135), outline=(88, 104, 68, 160), width=1)
            for hx in range(int(x0) + 8, int(x1), 12):
                dr.line([(hx, y0 + 2), (hx - 4, y1 - 2)], fill=(96, 114, 76, 85), width=1)

    # 6. Exact Makam walled graveyard footprint from L04_OldCemetery
    l04 = next((l for l in data["landmarks"] if l["name"] == "L04_OldCemetery"), None)
    if l04:
        mx0, my0 = wp(1540, -455)
        mx1, my1 = wp(1790, -328)
        dr.rectangle([mx0, my0, mx1, my1], fill=(188, 180, 156, 195), outline=(66, 56, 46, 235), width=3)
        # Main cobble center walk
        dr.line([wp(1665, -328), wp(1665, -430)], fill=(128, 116, 98, 220), width=7)
        dr.line([wp(1545, -362), wp(1785, -362)], fill=(128, 116, 98, 180), width=4)
        dr.line([wp(1545, -402), wp(1785, -402)], fill=(128, 116, 98, 180), width=4)
        for gx in range(1568, 1776, 26):
            for gz in (-428, -382, -346):
                if abs(gx - 1665) < 16:
                    continue
                px, py = wp(gx, gz)
                dr.rectangle([px - 4, py - 6, px + 4, py + 6], fill=(104, 96, 86, 200), outline=(58, 50, 42, 210), width=1)

    # 7. Exact live Sungai river centerline (sorted RiverMist_* parts!)
    river_pts = []
    for r in data["river"]:
        if r["n"].startswith("RiverMist_") or r["n"] == "Mist_RiverBridge":
            # Skip duplicate mid markers so curve stays smooth
            if r["n"] in ("RiverMist_S", "RiverMist_N", "RiverMist_M", "Mist_RiverBridge"):
                continue
            river_pts.append((r["z"], r["x"]))
    river_pts.sort()
    r_px = [wp(x, z) for z, x in river_pts]
    r_px.insert(0, wp(1910, -470))
    r_px.append(wp(2005, 400))
    dr.line(r_px, fill=(106, 134, 150, 215), width=32, joint="curve")
    dr.line(r_px, fill=(72, 96, 112, 230), width=2, joint="curve")
    dr.line([(p[0] - 15, p[1]) for p in r_px], fill=(70, 88, 94, 160), width=1, joint="curve")
    dr.line([(p[0] + 15, p[1]) for p in r_px], fill=(70, 88, 94, 160), width=1, joint="curve")

    # 8. Exact live Roads directly from Workspace.MapBlockout.Roads (excluding Trail_ToForbidden!)
    # Bin road parts along each road's dominant axis to collapse parallel curb/shoulder parts
    # into a single razor-sharp architectural centerline matching live Studio geometry.
    road_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rdr = ImageDraw.Draw(road_layer, "RGBA")

    def bin_centerline(folder_name: str, axis: str = "x", bin_sz: float = 22.0):
        raw = data["roads"].get(folder_name, [])
        if not raw:
            return []
        buckets: dict[int, list[tuple[float, float]]] = {}
        for x, z, _, _ in raw:
            k = int(round((x if axis == "x" else z) / bin_sz))
            buckets.setdefault(k, []).append((float(x), float(z)))
        pts = []
        for k in sorted(buckets.keys()):
            arr = buckets[k]
            pts.append((sum(p[0] for p in arr) / len(arr), sum(p[1] for p in arr) / len(arr)))
        return pts

    def stroke_pts(pts_world, outer_w: int, inner_w: int, outer_col, inner_col):
        if len(pts_world) < 2:
            return
        gpx = [wp(x, z) for x, z in pts_world]
        rdr.line(gpx, fill=outer_col, width=outer_w, joint="curve")
        rdr.line(gpx, fill=inner_col, width=inner_w, joint="curve")

    lane_specs = [
        ("Lane_NorthVillageLoop",  "x", 24.0),
        ("Lane_SouthVillageLoop",  "x", 24.0),
        ("Lane_NorthToBanyan",     "z", 18.0),
        ("Lane_SouthToRice",       "z", 22.0),
        ("Lane_RiverBankSouth",    "z", 22.0),
        ("Trail_BambooToCemetery", "z", 20.0),
    ]
    lane_chains = [(bin_centerline(n, ax, bs), n) for n, ax, bs in lane_specs]
    # Add short connectors where curved loops meet main road / banyan / sawah + real Lane_BlokSawah!
    lane_chains.append(([(1610, -205), (1618, -222), (1665, -330)], "conn_banyan_makam"))
    lane_chains.append(([(1912, -16), (1910, 250)], "conn_riverbank"))
    # Real Lane_BlokSawah main east-west lane + building spurs connecting D01..D05 & B22..B23!
    lane_chains.append(([(1568, 150), (1568, 294.5)], "conn_south_to_rice"))
    lane_chains.append(([(1244, 294.5), (1732, 294.5)], "lane_blok_sawah"))
    for sp_x, sp_z1, sp_z2 in [
        (1255, 294.5, 272), (1247, 294.5, 326), (1356, 294.5, 326),
        (1484, 294.5, 266), (1460, 294.5, 326), (1617, 294.5, 314), (1725, 294.5, 314),
    ]:
        lane_chains.append(([(sp_x, sp_z1), (sp_x, sp_z2)], f"spur_{sp_x}_{sp_z2}"))
    # Outer dark outline pass first, then inner cream fill pass so intersections merge seamlessly!
    for pts, _ in lane_chains:
        if len(pts) >= 2:
            rdr.line([wp(x, z) for x, z in pts], fill=(100, 82, 62, 225), width=13, joint="curve")
    for pts, _ in lane_chains:
        if len(pts) >= 2:
            rdr.line([wp(x, z) for x, z in pts], fill=(220, 206, 176, 248), width=8, joint="curve")

    main_west = bin_centerline("Road_MainAsphalt_WestToBridge", "x", 26.0)
    main_west = [(1090.0, main_west[0][1])] + main_west + [(1924.0, -24.0)]
    main_east = [(2014.0, -24.0)] + bin_centerline("Road_MainAsphalt_EastBank", "x", 26.0) + [(2145.0, -24.0)]
    for mpts in (main_west, main_east):
        rdr.line([wp(x, z) for x, z in mpts], fill=(64, 54, 44, 245), width=20, joint="curve")
        rdr.line([wp(x, z) for x, z in mpts], fill=(196, 182, 154, 255), width=14, joint="curve")
        ppx = [wp(x, z) for x, z in mpts]
        for a, b in zip(ppx[:-1], ppx[1:]):
            dist = math.hypot(b[0] - a[0], b[1] - a[1])
            steps = max(2, int(dist / 16))
            for i in range(0, steps, 2):
                t0, t1 = i / steps, min(1.0, (i + 1) / steps)
                rdr.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                          (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)],
                         fill=(92, 78, 60, 130), width=1)

    # Mask road_layer strictly inside inner frame [42, 106, W - 42, H - 38]
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rectangle([42, 106, W - 42, H - 38], fill=255)
    img.paste(road_layer, (0, 0), mask=Image.composite(road_layer.split()[3], Image.new("L", (W, H), 0), mask))
    dr = ImageDraw.Draw(img, "RGBA")

    # Village Square plaza around Pendopo [1613, 29]
    sq0, sq1 = wp(1560, -10), wp(1668, 72)
    dr.rectangle([sq0, sq1], fill=(204, 192, 164, 195), outline=(92, 78, 60, 185), width=2)

    # 9. Concrete bridge (L05) & GerbangWening_3D
    jb0, jb1 = wp(1920, -40), wp(2016, -8)
    dr.rectangle([jb0, jb1], fill=(166, 158, 142, 255), outline=(42, 34, 26, 255), width=3)
    dr.line([wp(1920, -40), wp(2016, -40)], fill=ink, width=3)
    dr.line([wp(1920, -8), wp(2016, -8)], fill=ink, width=3)

    # Gerbang entrance marker
    g0, g1 = wp(1148, -42), wp(1162, -6)
    dr.rectangle([g0, g1], fill=(140, 118, 92, 250), outline=ink, width=2)

    # Prominent Banyan tree symbol at live L03_OldBanyan [1607, -221]
    bx, by = wp(1607, -221)
    dr.ellipse([bx - 24, by - 24, bx + 24, by + 24], fill=(92, 114, 74, 210), outline=(44, 58, 36, 240), width=3)
    dr.ellipse([bx - 10, by - 10, bx + 10, by + 10], fill=(68, 86, 54, 225))
    # Tiny warning board dot at [1612.8, -198]
    sx_p, sy_p = wp(1612.8, -198.0)
    dr.rectangle([sx_p - 4, sy_p - 4, sx_p + 4, sy_p + 4], fill=(166, 56, 46, 240), outline=ink, width=1)

    # 10. All 28 LIVE buildings plotted at exact Studio coords + footprints
    font_bldg = load_font(["arialbd.ttf", "georgiab.ttf"], 13)
    font_bldg_sm = load_font(["arial.ttf"], 11)
    for b in data["buildings"]:
        name = b["name"]
        zkey = BUILDING_ZONE.get(name, "RT01")
        fill_col = ZONE_META[zkey]["bldg"]
        cx, cz = b["x"], b["z"]
        hw, hd = b["sx"] * 0.44, b["sz"] * 0.44
        ang = math.radians(-b["yawDeg"])
        ca, sa = math.cos(ang), math.sin(ang)
        corners = []
        for lx, lz in [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]:
            rx = cx + lx * ca - lz * sa
            rz = cz + lx * sa + lz * ca
            corners.append(wp(rx, rz))
        dr.polygon(corners, fill=fill_col, outline=(46, 36, 28, 240))
        if name in KEY_SHORT_LABEL:
            # Subtle roof ridge line for public/key buildings
            dr.line(
                [(corners[0][0] + corners[3][0]) * 0.5, (corners[0][1] + corners[3][1]) * 0.5,
                 (corners[1][0] + corners[2][0]) * 0.5, (corners[1][1] + corners[2][1]) * 0.5],
                fill=(46, 36, 28, 175), width=1,
            )

    # Highlight "ANDA DI SINI" pin on B16_BalaiDesa (1704.2, -62.0)
    ux, uy = wp(1704.2, -62.0)
    dr.ellipse([ux - 14, uy - 14, ux + 14, uy + 14], outline=(168, 42, 34, 240), width=3)
    dr.ellipse([ux - 6, uy - 6, ux + 6, uy + 6], fill=(168, 42, 34, 255), outline=(245, 236, 212, 255), width=2)

    # 11. Complex Zone Banner Badges (RT 01 .. RT 04 + BLOK SAWAH)
    font_zone = load_font(["georgiab.ttf", "arialbd.ttf"], 18)
    zone_badges = [
        (wp(1614, 42),   "RT 01 · ALUN-ALUN",     (112, 76, 46, 255)),
        (wp(1292, 118),  "RT 02 · BENGKEL",       (124, 66, 48, 255)),
        (wp(1522, -234), "RT 03 · SD & BERINGIN", (64, 92, 54, 255)),
        (wp(1856, -158), "RT 04 · SUNGAI",        (56, 88, 106, 255)),
        (wp(1455, 384),  "BLOK SAWAH",            (78, 96, 46, 255)),
    ]
    for pos, text, col in zone_badges:
        draw_ink_label(dr, pos, text, font_zone, ink=col, halo=halo, anchor="mm")

    # 12. Key Building & Landmark Labels (carefully offset, zero tofu glyphs!)
    labels = [
        (wp(1154, -72),  "Gerbang",       font_bldg),
        (wp(1284, 70),   "R. Darma",      font_bldg_sm),
        (wp(1332, -124), "Bengkel",       font_bldg),
        (wp(1251, -116), "B12",           font_bldg_sm),
        (wp(1384, 214),  "R. Lastri",     font_bldg_sm),
        (wp(1385, -80),  "Warung",        font_bldg),
        (wp(1495, -106), "Pos Ronda",     font_bldg),
        (wp(1509, 130),  "R. Lurah",      font_bldg_sm),
        (wp(1435, -120), "SD Desa",       font_bldg),
        (wp(1615, -90),  "Pendopo",       font_bldg),
        (wp(1704, -108), "Balai Desa",    font_bldg),
        (wp(1706, -216), "Joglo Sesepuh", font_bldg_sm),
        (wp(1770, 104),  "Musholla",      font_bldg),
        (wp(1880, 62),   "Pos II",        font_bldg_sm),
        (wp(1968, -68),  "Jembatan Beton", font_bldg),
        (wp(2069, 54),   "Warung II",     font_bldg_sm),
        (wp(1945, 212),  "Sungai",        font_bldg),
        (wp(1607, -264), "Beringin",      font_bldg),
        (wp(1665, -438), "MAKAM TUA",     font_bldg),
        (wp(1488, 222),  "Lumbung",       font_bldg_sm),
        (wp(1247, 362),  "Kandang",       font_bldg_sm),
        (wp(1356, 380),  "R. Tani",       font_bldg_sm),
    ]
    for pos, text, fnt in labels:
        col = (158, 38, 30, 255) if text == "Balai Desa" else ink
        draw_ink_label(dr, pos, text, fnt, ink=col, halo=halo, anchor="mm")

    # 13. Outer drafting frame & header
    dr.rectangle([28, 24, W - 28, H - 24], outline=ink, width=5)
    dr.rectangle([40, 36, W - 40, H - 36], outline=ink_soft, width=2)
    dr.rectangle([46, 42, W - 46, 104], fill=(216, 204, 176, 232), outline=ink_soft, width=1)
    dr.line([(46, 104), (W - 46, 104)], fill=ink, width=2)
    font_title = load_font(["georgiab.ttf", "timesbd.ttf"], 38)
    draw_ink_label(dr, (W * 0.5, 73), "PETA DESA JAGAD LIYA · 1996", font_title, ink=ink, halo=(216, 204, 176, 255))

    # 14. Legend Box (top-left empty woodland margin — reveals ALL 7 Blok Sawah buildings!)
    lx0, ly0, lx1, ly1 = 56, 120, 360, 358
    dr.rectangle([lx0, ly0, lx1, ly1], fill=(228, 218, 192, 238), outline=ink, width=2)
    dr.rectangle([lx0 + 5, ly0 + 5, lx1 - 5, ly1 - 5], outline=ink_soft, width=1)
    font_lh = load_font(["georgiab.ttf", "arialbd.ttf"], 16)
    font_l = load_font(["georgia.ttf", "arial.ttf"], 15)
    dr.text((lx0 + 18, ly0 + 14), "KODE KOMPLEKS & LEGENDA", font=font_lh, fill=ink)
    dr.line([(lx0 + 16, ly0 + 38), (lx1 - 16, ly0 + 38)], fill=ink_soft, width=1)

    lrows = [
        ("RT01",  "RT 01 · Alun-Alun / Balai"),
        ("RT02",  "RT 02 · Bengkel / Gerbang"),
        ("RT03",  "RT 03 · SD & Beringin"),
        ("RT04",  "RT 04 · Tepi Sungai"),
        ("SAWAH", "Blok Sawah / Lumbung"),
        ("road",  "Jalan Utama / Gang Desa"),
        ("river", "Sungai & Jembatan Beton"),
        ("pin",   "Posisi Anda (Balai Desa)"),
    ]
    for i, (kind, label) in enumerate(lrows):
        ry = ly0 + 56 + i * 22
        sx = lx0 + 28
        if kind in ZONE_META:
            dr.rectangle([sx - 11, ry - 6, sx + 11, ry + 6], fill=ZONE_META[kind]["bldg"], outline=ink, width=1)
        elif kind == "road":
            dr.line([(sx - 12, ry), (sx + 12, ry)], fill=(66, 56, 46, 240), width=6)
            dr.line([(sx - 12, ry), (sx + 12, ry)], fill=(198, 184, 156, 255), width=2)
        elif kind == "river":
            dr.line([(sx - 12, ry), (sx + 12, ry)], fill=(106, 134, 150, 230), width=6)
        elif kind == "pin":
            dr.ellipse([sx - 6, ry - 6, sx + 6, ry + 6], fill=(168, 42, 34, 255), outline=ink, width=1)
        dr.text((sx + 20, ry), label, font=font_l, fill=ink, anchor="lm")

    # 15. Administrative scale stamp bottom-right (ZERO compass words/letters!)
    dr.rectangle([1198, 868, 1408, 944], fill=(228, 218, 192, 238), outline=ink_soft, width=2)
    font_sm = load_font(["georgiab.ttf", "arialbd.ttf"], 14)
    dr.text((1303, 886), "ARSIP DESA · 1996", font=font_sm, fill=ink, anchor="mm")
    dr.line([(1228, 906), (1378, 906)], fill=ink, width=2)
    for tx in (1228, 1278, 1328, 1378):
        dr.line([(tx, 900), (tx, 912)], fill=ink, width=2)
    dr.text((1303, 928), "SKALA 1 : 2000", font=load_font(["arial.ttf"], 12), fill=ink_soft, anchor="mm")

    # 16. Save PNG
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    final = np.asarray(img, dtype=np.float32) + rng.normal(0.0, 1.2, (H, W, 1)).astype(np.float32)
    Image.fromarray(np.clip(final, 0, 255).astype(np.uint8), mode="RGB").save(OUT_PATH)
    print(f"Saved {OUT_PATH} ({OUT_PATH.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
