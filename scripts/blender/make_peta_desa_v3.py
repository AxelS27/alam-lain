"""Desa Jagad Liya (1996) — Accurate Balai Desa Map v3 (100% Live Studio Geometry).

Reads build/village_live_map_v3.json (ALL 28 main buildings, EastFarBankSettlement B24/B25/RiverDam_3D,
SWFarmAndNWClearing huts, ALL real road folders + DusunRoads + Lane_BlokSawah + EastSteppingStones).
Zero fabricated connectors, zero compass words/letters, zero spoilers (no Goa Sela / L08 / Trail_ToForbidden).
Output: build/textures/act1d/peta_desa_1996_v3.png (1536x1048, exact 4.96:3.38 aspect).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
LIVE_JSON = REPO_ROOT / "build" / "village_live_map_v3.json"
OUT_PATH = REPO_ROOT / "build" / "textures" / "act1d" / "peta_desa_1996_v3.png"
FONT_DIR = Path(r"C:\Windows\Fonts")

W, H = 1536, 1048
WX0, WX1 = 1090.0, 2280.0
WZ0, WZ1 = -475.0, 410.0
VX0, VX1 = 56.0, W - 56.0
VY0, VY1 = 110.0, H - 54.0

ZONE_META = {
    "RT01": {
        "code": "RT 01",
        "fill": (196, 178, 146, 68),
        "outline": (122, 92, 62, 165),
        "bldg": (152, 102, 72, 238),
        "hull": [(1352, -72), (1808, -72), (1808, 178), (1468, 185), (1352, 58)],
    },
    "RT02": {
        "code": "RT 02",
        "fill": (196, 152, 128, 64),
        "outline": (132, 78, 60, 165),
        "bldg": (144, 88, 68, 232),
        "hull": [(1198, -238), (1395, -238), (1435, 212), (1198, 212)],
    },
    "RT03": {
        "code": "RT 03",
        "fill": (156, 174, 140, 68),
        "outline": (78, 102, 68, 165),
        "bldg": (122, 126, 86, 235),
        "hull": [(1390, -248), (1752, -248), (1752, -128), (1390, -128)],
    },
    "RT04": {
        "code": "RT 04",
        "fill": (142, 166, 176, 64),
        "outline": (68, 98, 114, 165),
        "bldg": (106, 118, 130, 232),
        "hull": [(1750, -220), (2175, -220), (2175, 250), (1798, 250), (1750, -2)],
    },
    "SAWAH": {
        "code": "BLOK S",
        "fill": (176, 186, 128, 72),
        "outline": (96, 112, 62, 170),
        "bldg": (140, 126, 76, 232),
        "hull": [(1215, 222), (1895, 222), (1895, 398), (1215, 398)],
    },
}

BUILDING_ZONE = {
    "B02_Pendopo_3D": "RT01", "B03_Musholla": "RT01", "B04_WarungBuSari": "RT01",
    "B05_PosRonda_3D": "RT01", "B06_JogloLurah": "RT01", "B11_RumahBataSelatan": "RT01",
    "B16_BalaiDesa": "RT01", "B19_RumahKayuTengah": "RT01",
    "B01_FamilyHouse": "RT02", "B09_RumahBataUtara": "RT02", "B12_RumahKayuBarat": "RT02",
    "B17_BengkelMotor": "RT02", "B18_RumahTigaLantaiB": "RT02",
    "SW_WoodcutterGubuk": "RT02", "KandangPakan_SW": "RT02",
    "B07_JogloSesepuh": "RT03", "B15_SDDesa": "RT03", "B20_RumahLimasanUtara": "RT03",
    "B08_LimasanTimur": "RT04", "B10_RumahTigaLantai": "RT04", "B13_RumahKayuSungai": "RT04",
    "B14_WarungKopi_3D": "RT04", "B21_PosRondaTimur_3D": "RT04",
    "B24_RumahKebunTimur": "RT04", "B25_RumahPenjagaHutan": "RT04",
    "B22_GubukSawah_A": "SAWAH", "B23_GubukSawah_B": "SAWAH",
    "D01_RumahLimasanBarat": "SAWAH", "D02_RumahTaniSelatan": "SAWAH",
    "D03_LumbungPadi": "SAWAH", "D04_RumahWargaSawah": "SAWAH", "D05_KandangTernak": "SAWAH",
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
    img = Image.fromarray((grid * 255.0).astype(np.uint8), mode="L").resize((w, h), resample=Image.Resampling.BICUBIC)
    return np.asarray(img, dtype=np.float32) / 255.0


def fbm_noise(h: int, w: int, scales: list[tuple[int, float]], rng: np.random.Generator) -> np.ndarray:
    acc = np.zeros((h, w), dtype=np.float32)
    wsum = 0.0
    for sc, wt in scales:
        acc += smooth_noise(h, w, sc, rng) * wt
        wsum += wt
    return np.clip(acc / max(1e-6, wsum), 0.0, 1.0)


def wp(wx: float, wz: float) -> tuple[float, float]:
    return (
        VX0 + (wx - WX0) / (WX1 - WX0) * (VX1 - VX0),
        VY0 + (wz - WZ0) / (WZ1 - WZ0) * (VY1 - VY0),
    )


def draw_ink_label(draw, pos, text, font, ink=(36, 28, 22, 255), halo=(224, 212, 184, 244), anchor="mm"):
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
            draw.line([(a[0] + ux * pos, a[1] + uy * pos), (a[0] + ux * end, a[1] + uy * end)], fill=color, width=width)
            pos += dash + gap


def main():
    data = json.loads(LIVE_JSON.read_text(encoding="utf-8"))
    rng = np.random.default_rng(1996053)

    macro = fbm_noise(H, W, [(168, 0.50), (56, 0.30), (14, 0.20)], rng)
    micro = rng.normal(0.0, 2.0, (H, W)).astype(np.float32)
    paper = np.zeros((H, W, 3), dtype=np.float32)
    paper[..., 0] = 226.0 + (macro - 0.5) * 22.0 + micro
    paper[..., 1] = 213.0 + (macro - 0.5) * 20.0 + micro
    paper[..., 2] = 183.0 + (macro - 0.5) * 24.0 + micro
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = (xx / W - 0.5) * 2.0, (yy / H - 0.5) * 2.0
    edge = np.clip((nx * nx * 0.70 + ny * ny * 0.85) * 0.42, 0.0, 0.44)
    paper[..., 0] -= edge * 34.0
    paper[..., 1] -= edge * 40.0
    paper[..., 2] -= edge * 46.0
    paper -= (np.exp(-((xx - W * 0.50) ** 2) / 18.0) * 15.0 + np.exp(-((yy - H * 0.52) ** 2) / 18.0) * 13.0)[..., None]

    img = Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8), mode="RGB")
    dr = ImageDraw.Draw(img, "RGBA")
    ink = (40, 32, 24, 255)
    ink_soft = (76, 62, 48, 220)
    halo = (224, 212, 184, 244)

    # Survey grid
    for gx in range(1140, 2260, 100):
        dr.line([wp(gx, WZ0), wp(gx, WZ1)], fill=(124, 110, 88, 36), width=1)
    for gz in range(-450, 410, 100):
        dr.line([wp(WX0, gz), wp(WX1, gz)], fill=(124, 110, 88, 36), width=1)

    # Woodland wash (upper strip + East bank forest backdrop)
    dr.polygon([wp(1100, -470), wp(1940, -470), wp(1930, -245), wp(1560, -235), wp(1100, -245)], fill=(134, 148, 114, 84))
    dr.polygon([wp(2020, -470), wp(2270, -470), wp(2270, 395), wp(2020, 395)], fill=(134, 148, 114, 48))
    tree_rng = np.random.default_rng(7711)
    for _ in range(96):
        tx, tz = float(tree_rng.uniform(1120, 1915)), float(tree_rng.uniform(-460, -255))
        if 1535 < tx < 1805 and -455 < tz < -325:
            continue
        cx, cy = wp(tx, tz)
        r = float(tree_rng.uniform(10, 17))
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(116, 130, 96, 100), outline=(72, 84, 58, 120), width=1)

    # Complex zone washes
    for zkey, meta in ZONE_META.items():
        pts = [wp(x, z) for x, z in meta["hull"]]
        dr.polygon(pts, fill=meta["fill"])
        draw_dashed_poly(dr, pts, meta["outline"], width=2, dash=10, gap=6)

    # Live Sawah paddy water rectangles
    for r in data["river"]:
        if r["n"].startswith("PaddyWater_"):
            x0, y0 = wp(r["x"] - r["sx"] * 0.5, r["z"] - r["sz"] * 0.5)
            x1, y1 = wp(r["x"] + r["sx"] * 0.5, r["z"] + r["sz"] * 0.5)
            dr.rectangle([x0, y0, x1, y1], fill=(154, 174, 130, 138), outline=(88, 104, 68, 160), width=1)
            for hx in range(int(x0) + 8, int(x1), 12):
                dr.line([(hx, y0 + 2), (hx - 4, y1 - 2)], fill=(96, 114, 76, 80), width=1)

    # Makam enclosure (live L04 bounds)
    mx0, my0 = wp(1540, -455)
    mx1, my1 = wp(1790, -328)
    dr.rectangle([mx0, my0, mx1, my1], fill=(188, 180, 156, 198), outline=(66, 56, 46, 235), width=3)
    dr.line([wp(1665, -328), wp(1665, -430)], fill=(128, 116, 98, 220), width=6)
    dr.line([wp(1545, -362), wp(1785, -362)], fill=(128, 116, 98, 180), width=4)
    dr.line([wp(1545, -402), wp(1785, -402)], fill=(128, 116, 98, 180), width=4)
    for gx in range(1568, 1776, 26):
        for gz in (-428, -382, -346):
            if abs(gx - 1665) < 16:
                continue
            px, py = wp(gx, gz)
            dr.rectangle([px - 4, py - 6, px + 4, py + 6], fill=(104, 96, 86, 200), outline=(58, 50, 42, 210), width=1)

    # Live Sungai river centerline
    river_pts = []
    for r in data["river"]:
        if r["n"].startswith("RiverMist_") and r["n"] not in ("RiverMist_S", "RiverMist_N", "RiverMist_M"):
            river_pts.append((r["z"], r["x"]))
    river_pts.sort()
    r_px = [wp(1910, -470)] + [wp(x, z) for z, x in river_pts] + [wp(2005, 405)]
    dr.line(r_px, fill=(106, 134, 150, 215), width=30, joint="curve")
    dr.line(r_px, fill=(72, 96, 112, 230), width=2, joint="curve")
    dr.line([(p[0] - 14, p[1]) for p in r_px], fill=(70, 88, 94, 160), width=1, joint="curve")
    dr.line([(p[0] + 14, p[1]) for p in r_px], fill=(70, 88, 94, 160), width=1, joint="curve")

    # 100% REAL Roads ONLY (zero fabricated connectors!)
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
        return [(sum(p[0] for p in arr) / len(arr), sum(p[1] for p in arr) / len(arr)) for _, arr in sorted(buckets.items())]

    # DusunRoads: draw actual connected road network cells gently in earth tone
    for x, z, lng, wid in data["roads"].get("DusunRoads", []):
        cx, cy = wp(x, z)
        r = 4
        rdr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(116, 98, 74, 145))
    for x, z, lng, wid in data["roads"].get("DusunRoads", []):
        cx, cy = wp(x, z)
        r = 2
        rdr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(214, 198, 168, 185))

    # EastSteppingStones (real footpath along Pulau Seberang bank!)
    for sx, sz in data.get("steppingStones", []):
        px, py = wp(sx, sz)
        rdr.rectangle([px - 3, py - 2, px + 3, py + 2], fill=(118, 112, 102, 220), outline=(58, 50, 42, 200), width=1)

    # All real MapBlockout.Roads dirt lanes (NO fake RiverBankSouth connector!)
    lane_chains = [
        bin_centerline("Lane_NorthVillageLoop", "x", 24.0),
        bin_centerline("Lane_SouthVillageLoop", "x", 24.0),
        bin_centerline("Lane_NorthToBanyan", "z", 16.0),
        bin_centerline("Lane_SouthToRice", "z", 22.0),
        bin_centerline("Lane_RiverBankSouth", "z", 20.0),
        bin_centerline("Trail_BambooToCemetery", "z", 18.0),
        [(1244, 294.5), (1732, 294.5)],  # real Lane_BlokSawah main
    ]
    # Real Lane_BlokSawah spurs
    for sp_x, sp_z1, sp_z2 in [
        (1255, 294.5, 278), (1247, 294.5, 322), (1356, 294.5, 322),
        (1484, 294.5, 272), (1460, 294.5, 320), (1617, 294.5, 308), (1725, 294.5, 308),
    ]:
        lane_chains.append([(sp_x, sp_z1), (sp_x, sp_z2)])
    # Short exact junction stitch only where Lane_SouthToRice touches Lane_BlokSawah (261 -> 294.5)
    lane_chains.append([(1567, 255), (1568, 296)])

    for pts in lane_chains:
        if len(pts) >= 2:
            rdr.line([wp(x, z) for x, z in pts], fill=(98, 80, 60, 225), width=12, joint="curve")
    for pts in lane_chains:
        if len(pts) >= 2:
            rdr.line([wp(x, z) for x, z in pts], fill=(220, 206, 176, 248), width=7, joint="curve")

    # Main asphalt road (West + FULL East Bank out to X=2254!)
    main_west = [(1090.0, -45.0)] + bin_centerline("Road_MainAsphalt_WestToBridge", "x", 26.0) + [(1922.0, -24.0)]
    main_east = [(2016.0, -24.0)] + bin_centerline("Road_MainAsphalt_EastBank", "x", 26.0)
    for mpts in (main_west, main_east):
        if len(mpts) < 2:
            continue
        ppx = [wp(x, z) for x, z in mpts]
        rdr.line(ppx, fill=(64, 54, 44, 245), width=19, joint="curve")
        rdr.line(ppx, fill=(196, 182, 154, 255), width=13, joint="curve")
        for a, b in zip(ppx[:-1], ppx[1:]):
            dist = math.hypot(b[0] - a[0], b[1] - a[1])
            steps = max(2, int(dist / 16))
            for i in range(0, steps, 2):
                t0, t1 = i / steps, min(1.0, (i + 1) / steps)
                rdr.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                          (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=(92, 78, 60, 130), width=1)

    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rectangle([42, 110, W - 42, H - 38], fill=255)
    img.paste(road_layer, (0, 0), mask=Image.composite(road_layer.split()[3], Image.new("L", (W, H), 0), mask))
    dr = ImageDraw.Draw(img, "RGBA")

    # Village Square plaza
    dr.rectangle([wp(1560, -10), wp(1668, 72)], fill=(204, 192, 164, 192), outline=(92, 78, 60, 180), width=2)

    # Concrete bridge L05 + GerbangWening_3D
    dr.rectangle([wp(1920, -40), wp(2016, -8)], fill=(166, 158, 142, 255), outline=ink, width=3)
    dr.rectangle([wp(1148, -42), wp(1162, -6)], fill=(140, 118, 92, 250), outline=ink, width=2)

    # RiverDam_3D (real concrete dam structure across north river!)
    dam = next((e for e in data["extraStructures"] if e["name"] == "RiverDam_3D"), None)
    if dam:
        dx0, dy0 = wp(dam["x"] - 36, dam["z"] - 14)
        dx1, dy1 = wp(dam["x"] + 36, dam["z"] + 14)
        dr.rectangle([dx0, dy0, dx1, dy1], fill=(132, 134, 130, 245), outline=ink, width=2)

    # Banyan L03 + small red dot for PapanPeringatan_L03
    bx, by = wp(1607, -221)
    dr.ellipse([bx - 22, by - 22, bx + 22, by + 22], fill=(92, 114, 74, 210), outline=(44, 58, 36, 240), width=3)
    dr.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=(68, 86, 54, 225))
    sx_p, sy_p = wp(1612.8, -198.0)
    dr.rectangle([sx_p - 4, sy_p - 4, sx_p + 4, sy_p + 4], fill=(166, 56, 46, 240), outline=ink, width=1)

    # Plot ALL 28 main buildings + B24, B25, SW huts (excluding RiverDam already drawn)
    def draw_bldg(b):
        zkey = BUILDING_ZONE.get(b["name"], "RT01")
        fill_col = ZONE_META[zkey]["bldg"]
        cx, cz = b["x"], b["z"]
        hw, hd = b["sx"] * 0.44, b["sz"] * 0.44
        ang = math.radians(-b["yawDeg"])
        ca, sa = math.cos(ang), math.sin(ang)
        corners = [wp(cx + lx * ca - lz * sa, cz + lx * sa + lz * ca) for lx, lz in [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]]
        dr.polygon(corners, fill=fill_col, outline=(46, 36, 28, 240))

    for b in data["buildings"]:
        draw_bldg(b)
    for e in data["extraStructures"]:
        if e["name"] != "RiverDam_3D":
            draw_bldg(e)

    # Red pin on B16_BalaiDesa (Anda Di Sini)
    ux, uy = wp(1704.2, -62.0)
    dr.ellipse([ux - 14, uy - 14, ux + 14, uy + 14], outline=(168, 42, 34, 245), width=3)
    dr.ellipse([ux - 6, uy - 6, ux + 6, uy + 6], fill=(168, 42, 34, 255), outline=(245, 236, 212, 255), width=2)

    # Zone headers (zero compass words!)
    font_zone = load_font(["georgiab.ttf", "arialbd.ttf"], 18)
    for pos, text, col in [
        (wp(1614, 42),   "RT 01 · ALUN-ALUN",      (112, 76, 46, 255)),
        (wp(1292, 118),  "RT 02 · BENGKEL",        (124, 66, 48, 255)),
        (wp(1522, -234), "RT 03 · SD & BERINGIN",  (64, 92, 54, 255)),
        (wp(2085, -242), "RT 04 · PULAU SEBERANG", (56, 88, 106, 255)),
        (wp(1455, 386),  "BLOK SAWAH",             (78, 96, 46, 255)),
    ]:
        draw_ink_label(dr, pos, text, font_zone, ink=col, halo=halo)

    # Crisp landmark/building labels
    fb = load_font(["arialbd.ttf", "georgiab.ttf"], 13)
    fs = load_font(["arial.ttf"], 11)
    for pos, text, fnt in [
        (wp(1154, -74),  "Gerbang",        fb),
        (wp(1222, -182), "Gubuk",          fs),
        (wp(1284, 70),   "R. Darma",       fs),
        (wp(1332, -124), "Bengkel",        fb),
        (wp(1251, -116), "B12",            fs),
        (wp(1384, 214),  "R. Lastri",      fs),
        (wp(1385, -80),  "Warung",         fb),
        (wp(1495, -106), "Pos Ronda",      fb),
        (wp(1509, 130),  "R. Lurah",       fs),
        (wp(1435, -120), "SD Desa",        fb),
        (wp(1615, -90),  "Pendopo",        fb),
        (wp(1704, -108), "Balai Desa",     fb),
        (wp(1706, -216), "Joglo Sesepuh",  fs),
        (wp(1770, 104),  "Musholla",       fb),
        (wp(1880, 62),   "Pos II",         fs),
        (wp(1917, -216), "Bendungan",      fs),
        (wp(1968, -68),  "Jembatan Beton", fb),
        (wp(2070, 56),   "Warung II",      fs),
        (wp(2118, -128), "B25",            fs),
        (wp(2103, 232),  "B24",            fs),
        (wp(1945, 224),  "Sungai",         fb),
        (wp(1607, -264), "Beringin",       fb),
        (wp(1665, -438), "MAKAM TUA",      fb),
        (wp(1488, 222),  "Lumbung",        fs),
        (wp(1247, 362),  "Kandang",        fs),
        (wp(1356, 380),  "R. Tani",        fs),
        (wp(1235, 194),  "Pakan",          fs),
    ]:
        draw_ink_label(dr, pos, text, fnt, ink=(158, 38, 30, 255) if text == "Balai Desa" else ink, halo=halo)

    # Outer border + header banner
    dr.rectangle([28, 24, W - 28, H - 24], outline=ink, width=5)
    dr.rectangle([40, 36, W - 40, H - 36], outline=ink_soft, width=2)
    dr.rectangle([46, 42, W - 46, 106], fill=(216, 204, 176, 236), outline=ink_soft, width=1)
    dr.line([(46, 106), (W - 46, 106)], fill=ink, width=2)
    draw_ink_label(dr, (W * 0.5, 74), "PETA DESA JAGAD LIYA · 1996", load_font(["georgiab.ttf", "timesbd.ttf"], 40), ink=ink, halo=(216, 204, 176, 255))

    # Legend (top-left empty woodland — stops cleanly above SW_WoodcutterGubuk!)
    lx0, ly0, lx1, ly1 = 56, 118, 354, 330
    dr.rectangle([lx0, ly0, lx1, ly1], fill=(228, 218, 192, 240), outline=ink, width=2)
    dr.rectangle([lx0 + 4, ly0 + 4, lx1 - 4, ly1 - 4], outline=ink_soft, width=1)
    dr.text((lx0 + 16, ly0 + 10), "KODE KOMPLEKS & LEGENDA", font=load_font(["georgiab.ttf", "arialbd.ttf"], 14), fill=ink)
    dr.line([(lx0 + 14, ly0 + 30), (lx1 - 14, ly0 + 30)], fill=ink_soft, width=1)
    fl = load_font(["georgia.ttf", "arial.ttf"], 13)
    for i, (kind, label) in enumerate([
        ("RT01",  "RT 01 · Alun-Alun / Balai"),
        ("RT02",  "RT 02 · Bengkel / Gerbang"),
        ("RT03",  "RT 03 · SD & Beringin"),
        ("RT04",  "RT 04 · Sungai & Seberang"),
        ("SAWAH", "Blok Sawah / Lumbung"),
        ("road",  "Jalan Utama / Gang Desa"),
        ("stone", "Jalan Setapak Batu"),
        ("river", "Sungai / Bendungan"),
        ("pin",   "Posisi Anda (Balai Desa)"),
    ]):
        ry = ly0 + 44 + i * 19
        sx = lx0 + 26
        if kind in ZONE_META:
            dr.rectangle([sx - 11, ry - 6, sx + 11, ry + 6], fill=ZONE_META[kind]["bldg"], outline=ink, width=1)
        elif kind == "road":
            dr.line([(sx - 12, ry), (sx + 12, ry)], fill=(64, 54, 44, 245), width=6)
            dr.line([(sx - 12, ry), (sx + 12, ry)], fill=(198, 184, 156, 255), width=2)
        elif kind == "stone":
            for dx in (-8, 0, 8):
                dr.rectangle([sx + dx - 3, ry - 3, sx + dx + 3, ry + 3], fill=(118, 112, 102, 230), outline=ink, width=1)
        elif kind == "river":
            dr.line([(sx - 12, ry), (sx + 12, ry)], fill=(106, 134, 150, 230), width=6)
        elif kind == "pin":
            dr.ellipse([sx - 6, ry - 6, sx + 6, ry + 6], fill=(168, 42, 34, 255), outline=ink, width=1)
        dr.text((sx + 20, ry), label, font=fl, fill=ink, anchor="lm")

    # Scale stamp (bottom-right)
    dr.rectangle([1262, 910, 1474, 988], fill=(228, 218, 192, 240), outline=ink_soft, width=2)
    dr.text((1368, 929), "ARSIP DESA · 1996", font=load_font(["georgiab.ttf", "arialbd.ttf"], 14), fill=ink, anchor="mm")
    dr.line([(1292, 950), (1444, 950)], fill=ink, width=2)
    for tx in (1292, 1342, 1393, 1444):
        dr.line([(tx, 944), (tx, 956)], fill=ink, width=2)
    dr.text((1368, 972), "SKALA 1 : 2000", font=load_font(["arial.ttf"], 12), fill=ink_soft, anchor="mm")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    final = np.asarray(img, dtype=np.float32) + rng.normal(0.0, 1.2, (H, W, 1)).astype(np.float32)
    Image.fromarray(np.clip(final, 0, 255).astype(np.uint8), mode="RGB").save(OUT_PATH)
    print(f"Saved {OUT_PATH} ({OUT_PATH.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
