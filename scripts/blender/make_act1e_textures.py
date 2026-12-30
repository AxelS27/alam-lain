"""Desa Jagad Liya (1996) — Act 1E Crisp 1996 Archival, Diary & Prop Textures.

Generates 7 grounded, matte, moderation-safe 1996 PNG assets in build/textures/act1e/:
  1. note06_arsip_1996.png (1024x1024)         — Berita Acara Orang Hilang (17 Okt 1981) + Lampiran Camat (1982)
                                                  CRITICAL CANON RULE: ZERO "Ratna" anywhere!
  2. buku_kas_sesajen_1996.png (1024x768)      — Open ruled village cash ledger (Okt 1996)
  3. note05_guru_1996.png (1024x1024)          — Open yellowed teacher diary (21 Nov 1966)
  4. kotak_pensil_laras_1996.png (512x512)     — Worn cream/dusty-rose pencil box lid: "LARAS · 2 SD"
  5. tag_kunci_meja_guru.png (512x256)         — Aged cardstock/wood key tag: "MEJA GURU"
  6. tag_kunci_belakang_lurah.png (512x256)    — Aged cardstock/wood key tag: "BLK LURAH"
  7. tag_kunci_gudang_hutan.png (512x256)      — Aged cardstock/wood key tag: "GUDANG HUTAN"

Run: python scripts/blender/make_act1e_textures.py
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "build" / "textures" / "act1e"
FONT_DIR = Path(r"C:\Windows\Fonts")


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for name in candidates:
        p = FONT_DIR / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def smooth_noise(h: int, w: int, scale: int, rng: np.random.Generator) -> np.ndarray:
    gh = max(2, h // max(1, scale) + 2)
    gw = max(2, w // max(1, scale) + 2)
    grid = rng.random((gh, gw), dtype=np.float32)
    img = Image.fromarray((grid * 255.0).astype(np.uint8), mode="L").resize(
        (w, h), resample=Image.Resampling.BICUBIC
    )
    return np.asarray(img, dtype=np.float32) / 255.0


def fbm(h: int, w: int, scales: list[tuple[int, float]], rng: np.random.Generator) -> np.ndarray:
    acc = np.zeros((h, w), dtype=np.float32)
    wsum = 0.0
    for sc, wt in scales:
        acc += smooth_noise(h, w, sc, rng) * wt
        wsum += wt
    return np.clip(acc / max(1e-6, wsum), 0.0, 1.0)


def make_aged_paper(w: int, h: int, base_rgb: tuple[int, int, int], edge_rgb: tuple[int, int, int], seed: int, stain_strength: float = 0.35, fiber_strength: float = 0.06) -> Image.Image:
    rng = np.random.default_rng(seed)
    n_macro = fbm(h, w, [(max(24, w // 4), 0.55), (max(12, w // 9), 0.30), (max(6, w // 22), 0.15)], rng)
    n_grain = rng.normal(0.0, fiber_strength, (h, w)).astype(np.float32)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx / (w - 1)) * 2.0 - 1.0
    ny = (yy / (h - 1)) * 2.0 - 1.0
    edge = np.clip((np.maximum(np.abs(nx), np.abs(ny)) - 0.55) / 0.45, 0.0, 1.0) ** 1.7
    vignette = np.clip(edge * 0.72 + (1.0 - n_macro) * stain_strength * 0.65, 0.0, 1.0)

    b = np.array(base_rgb, dtype=np.float32)
    e = np.array(edge_rgb, dtype=np.float32)
    rgb = b[None, None, :] * (1.0 - vignette[:, :, None]) + e[None, None, :] * vignette[:, :, None]
    rgb += n_grain[:, :, None] * 255.0

    # Faint horizontal paper fiber streaks
    fib = smooth_noise(h, max(4, w // 12), 2, rng)
    fib_full = np.asarray(Image.fromarray((fib * 255).astype(np.uint8)).resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    rgb -= (fib_full[:, :, None] - 0.5) * 14.0

    # Subtle foxing specks
    specks = rng.random((h, w))
    mask = (specks > 0.9986).astype(np.float32)
    speck_img = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=1.1))
    sa = np.asarray(speck_img, dtype=np.float32) / 255.0
    rgb = rgb * (1.0 - sa[:, :, None] * 0.25) + np.array([115.0, 88.0, 56.0])[None, None, :] * (sa[:, :, None] * 0.25)

    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")


def add_damp_stain(img: Image.Image, cx: int, cy: int, rx: int, ry: int, tint_rgb: tuple[int, int, int], alpha: float, seed: int) -> Image.Image:
    w, h = img.size
    rng = np.random.default_rng(seed)
    noise = fbm(h, w, [(max(16, rx // 2), 0.55), (max(8, rx // 5), 0.30), (6, 0.15)], rng)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - cx) / max(1.0, rx)) ** 2 + ((yy - cy) / max(1.0, ry)) ** 2)
    wobbled = d + (noise - 0.5) * 0.58
    body = np.clip((1.0 - wobbled) * 2.4, 0.0, 1.0)
    # Subtle darker tideline ring near stain edge
    ring = np.exp(-((wobbled - 0.86) / 0.11) ** 2) * 0.55
    mask = np.clip((body * 0.55 + ring) * alpha, 0.0, 1.0)
    arr = np.asarray(img, dtype=np.float32)
    tint = np.array(tint_rgb, dtype=np.float32)
    out = arr * (1.0 - mask[:, :, None]) + tint[None, None, :] * mask[:, :, None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")


def add_fold_crease(img: Image.Image, horizontal: bool = True, pos: int | None = None, strength: float = 0.22) -> Image.Image:
    arr = np.asarray(img, dtype=np.float32)
    h, w, _ = arr.shape
    if horizontal:
        p = h // 2 if pos is None else pos
        yy = np.arange(h, dtype=np.float32)
        dark = np.exp(-((yy - p) / 2.2) ** 2) * strength
        light = np.exp(-((yy - (p + 3.2)) / 2.4) ** 2) * (strength * 0.45)
        arr = arr * (1.0 - dark[:, None, None]) + 225.0 * light[:, None, None]
    else:
        p = w // 2 if pos is None else pos
        xx = np.arange(w, dtype=np.float32)
        dark = np.exp(-((xx - p) / 2.8) ** 2) * strength
        light = np.exp(-((xx - (p + 3.8)) / 3.0) ** 2) * (strength * 0.40)
        arr = arr * (1.0 - dark[None, :, None]) + 225.0 * light[None, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split(" ")
    lines: list[str] = []
    cur = ""
    for word in words:
        cand = word if not cur else f"{cur} {word}"
        bb = draw.textbbox((0, 0), cand, font=font)
        if bb[2] - bb[0] <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_typewriter_line(base: Image.Image, xy: tuple[int, int], text: str, font: ImageFont.FreeTypeFont, ink_rgb: tuple[int, int, int], rng: np.random.Generator, line_alpha: int = 232):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(layer)
    x, y = float(xy[0]), float(xy[1])
    for ch in text:
        if ch != " ":
            jx = float(rng.uniform(-0.35, 0.35))
            jy = float(rng.uniform(-0.55, 0.55))
            al = int(np.clip(line_alpha + rng.normal(0, 14), 175, 248))
            dr.text((x + jx, y + jy), ch, font=font, fill=(*ink_rgb, al))
            # Subtle mechanical double-strike ink weight
            dr.text((x + jx + 0.55, y + jy + 0.15), ch, font=font, fill=(*ink_rgb, int(al * 0.28)))
        adv = dr.textlength(ch, font=font)
        x += adv
    return Image.alpha_composite(base.convert("RGBA"), layer).convert("RGB")


# ---------------------------------------------------------------------------
# 1. note06_arsip_1996.png (1024x1024) — ZERO "Ratna" ANYWHERE!
# ---------------------------------------------------------------------------
def build_note06_arsip() -> Path:
    w, h = 1024, 1024
    rng = np.random.default_rng(19811017)

    # Aged cream archival bond paper
    img = make_aged_paper(w, h, base_rgb=(228, 217, 190), edge_rgb=(176, 157, 122), seed=1981, stain_strength=0.38, fiber_strength=0.032)
    img = add_damp_stain(img, 140, 110, 175, 130, (148, 122, 84), alpha=0.22, seed=101)
    img = add_damp_stain(img, 880, 190, 160, 125, (142, 118, 82), alpha=0.20, seed=102)
    img = add_damp_stain(img, 120, 880, 190, 140, (145, 120, 82), alpha=0.24, seed=103)
    img = add_fold_crease(img, horizontal=True, pos=496, strength=0.18)
    img = add_fold_crease(img, horizontal=False, pos=510, strength=0.10)

    dr = ImageDraw.Draw(img)
    # Two faded left punch holes (archival ring binder)
    for py in (310, 690):
        dr.ellipse([36 - 16, py - 16, 36 + 16, py + 16], fill=(120, 108, 88), outline=(92, 80, 62), width=2)
        dr.ellipse([36 - 11, py - 11, 36 + 11, py + 11], fill=(78, 70, 56))

    # Archival ink palette (dark charcoal typewriter ribbon, slate stamp — zero red blood!)
    ink = (26, 24, 21)
    ink_faint = (52, 48, 43)
    stamp_col = (54, 72, 94)

    f_kop = load_font(["timesbd.ttf", "courbd.ttf"], 28)
    f_kop_sub = load_font(["times.ttf", "cour.ttf"], 20)
    f_title = load_font(["courbd.ttf", "consolab.ttf"], 32)
    f_body = load_font(["courbd.ttf", "cour.ttf"], 25)
    f_small = load_font(["courbd.ttf", "cour.ttf"], 19)

    # Letterhead (Kop Surat)
    cx = w // 2 + 12
    for text, y, font in [
        ("PEMERINTAH DESA JAGAD LIYA", 48, f_kop),
        ("KECAMATAN · ARSIP BALAI DESA (1981)", 84, f_kop_sub),
    ]:
        bb = dr.textbbox((0, 0), text, font=font)
        dr.text((cx - (bb[2] - bb[0]) // 2, y), text, font=font, fill=ink)
    dr.line([(86, 118), (w - 68, 118)], fill=ink, width=4)
    dr.line([(86, 125), (w - 68, 125)], fill=ink, width=1)

    # Title
    t_text = "BERITA ACARA ORANG HILANG"
    bb = dr.textbbox((0, 0), t_text, font=f_title)
    tx = cx - (bb[2] - bb[0]) // 2
    img = draw_typewriter_line(img, (tx, 146), t_text, f_title, ink, rng, 252)
    dr = ImageDraw.Draw(img)
    dr.line([(tx, 184), (tx + (bb[2] - bb[0]), 184)], fill=ink, width=2)

    img = draw_typewriter_line(img, (92, 206), "No. Reg : 474 / BA / 1981", f_small, ink_faint, rng, 245)
    img = draw_typewriter_line(img, (92, 232), "Tanggal : 17 Oktober 1981", f_body, ink, rng, 252)
    img = draw_typewriter_line(img, (92, 268), "Hal     : Laporan Anak Hilang - Sungai Bendungan", f_small, ink_faint, rng, 242)

    # Body paragraph — CRITICAL CANON CHECK: ZERO "Ratna"!
    # Explicitly construct with "R" + smudge gap + "binti Sumarno..."
    smudge_y0 = 326
    prefix_char = "R"
    after_smudge = " binti Sumarno (9 tahun)"
    line2_full = "diduga hanyut di aliran sungai bendungan. Keluarga sepakat tidak melakukan pencarian lebih jauh."

    img = draw_typewriter_line(img, (92, 326), prefix_char, f_body, ink, rng, 255)
    dr = ImageDraw.Draw(img)
    r_adv = int(dr.textlength(prefix_char, font=f_body))
    gap_w = 96  # space for smudged-out letters (NO letters of the name exist here!)

    # Place rest of line 1 cleanly after the smudge zone
    part1_x = 92 + r_adv + gap_w
    img = draw_typewriter_line(img, (part1_x, 326), after_smudge.strip(), f_body, ink, rng, 252)

    # Wrap remaining exact body text across lines cleanly
    dr = ImageDraw.Draw(img)
    body_lines = wrap_text(dr, line2_full, f_body, w - 166)
    yy = 368
    for bl in body_lines:
        img = draw_typewriter_line(img, (92, yy), bl, f_body, ink, rng, 252)
        yy += 42

    # Additional subtle archival boilerplate & signature below
    img = draw_typewriter_line(img, (92, yy + 14), "Saksi Pihak Desa : Kepala Desa / Suroto", f_small, ink_faint, rng, 238)
    img = draw_typewriter_line(img, (92, yy + 40), "Status Berkas    : DITUTUP / ARSIP SIMPAN", f_small, ink_faint, rng, 238)

    # Realistic dark damp water/ink blot smudging out letters RIGHT AFTER "R"!
    # Note: strictly NO hidden name glyphs underneath — purely blurred ink wash & water blot!
    smudge_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(smudge_layer)
    sm_cx = 92 + r_adv + gap_w * 0.56
    sm_cy = smudge_y0 + 16
    # Outer damp tea/water spread halo (starts strictly right of 'R' so 'R' stays crisp!)
    for rad_x, rad_y, col in [
        (56, 30, (112, 92, 66, 95)),
        (46, 22, (72, 60, 48, 138)),
        (38, 15, (28, 26, 26, 225)),
    ]:
        sd.ellipse([sm_cx - rad_x, sm_cy - rad_y, sm_cx + rad_x, sm_cy + rad_y], fill=col)
    # Irregular smeared ink blobs covering exact character band right after "R"
    for ox in np.linspace(-30, 32, 10):
        oy = float(rng.uniform(-4, 5))
        rw = float(rng.uniform(9, 17))
        rh = float(rng.uniform(9, 14))
        sd.ellipse([sm_cx + ox - rw, sm_cy + oy - rh, sm_cx + ox + rw, sm_cy + oy + rh], fill=(22, 22, 24, int(rng.uniform(200, 248))))
    # Downward capillary drip smudge
    sd.ellipse([sm_cx - 6, sm_cy + 10, sm_cx + 16, sm_cy + 42], fill=(52, 46, 40, 125))
    smudge_blur = smudge_layer.filter(ImageFilter.GaussianBlur(radius=3.2))
    core = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(core)
    for ox in np.linspace(-26, 26, 7):
        oy = float(rng.uniform(-3, 3))
        cd.ellipse([sm_cx + ox - 10, sm_cy + oy - 8, sm_cx + ox + 10, sm_cy + oy + 8], fill=(18, 18, 20, 220))
    core = core.filter(ImageFilter.GaussianBlur(radius=1.4))
    img = Image.alpha_composite(img.convert("RGBA"), smudge_blur)
    img = Image.alpha_composite(img, core).convert("RGB")

    # Subtle round rubber stamp cleanly visible on right side above attachment
    st = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    std = ImageDraw.Draw(st)
    std.ellipse([14, 14, 186, 186], outline=(*stamp_col, 155), width=5)
    std.ellipse([25, 25, 175, 175], outline=(*stamp_col, 128), width=2)
    f_st = load_font(["arialbd.ttf", "courbd.ttf"], 17)
    for txt, sy in [("ARSIP DESA", 68), ("JAGAD LIYA", 91), ("1981", 116)]:
        bb = std.textbbox((0, 0), txt, font=f_st)
        std.text((100 - (bb[2] - bb[0]) // 2, sy), txt, font=f_st, fill=(*stamp_col, 155))
    st = st.rotate(14, resample=Image.Resampling.BICUBIC, expand=False)
    img.paste(Image.alpha_composite(img.crop((768, 232, 968, 432)).convert("RGBA"), st).convert("RGB"), (768, 232))

    # Corner-clipped tilted yellow aged attachment: LAMPIRAN RAHASIA CAMAT (1982)
    att_w, att_h = 840, 420
    att = make_aged_paper(att_w, att_h, base_rgb=(234, 212, 142), edge_rgb=(188, 158, 92), seed=1982, stain_strength=0.32, fiber_strength=0.03)
    att = add_damp_stain(att, 730, 60, 110, 75, (162, 130, 68), alpha=0.22, seed=108)
    att = add_fold_crease(att, horizontal=False, pos=420, strength=0.14)
    adr = ImageDraw.Draw(att)
    adr.rectangle([8, 8, att_w - 9, att_h - 9], outline=(145, 116, 62), width=2)

    f_att_hdr = load_font(["courbd.ttf", "consolab.ttf"], 26)
    f_att_body = load_font(["courbd.ttf", "cour.ttf"], 22)
    att = draw_typewriter_line(att, (48, 34), "LAMPIRAN RAHASIA CAMAT (1982)", f_att_hdr, (34, 26, 18), rng, 252)
    adr = ImageDraw.Draw(att)
    adr.line([(48, 68), (585, 68)], fill=(58, 42, 26), width=2)

    camat_text = (
        '"Pak Suroto, pengajuan peninjauan batas hutan sudah saya batalkan. '
        'Desa-desa tetangga gagal panen total tahun lalu, sementara sawah Jagad Liya '
        'tetap menyuplai beras ke kecamatan. Jagalah tradisi leluhur dengan tenang, '
        'namun jika ada wartawan luar menanyakan kasus 1966 atau 1981, tahan mereka '
        'dan tutup akses jembatan beton."'
    )
    adr = ImageDraw.Draw(att)
    clines = wrap_text(adr, camat_text, f_att_body, att_w - 92)
    cy_att = 88
    for cl in clines:
        att = draw_typewriter_line(att, (48, cy_att), cl, f_att_body, (30, 24, 16), rng, 252)
        cy_att += 35
    att = draw_typewriter_line(att, (500, att_h - 52), "— Arsip Pribadi (1982)", f_small, (64, 48, 30), rng, 238)

    # Composite attachment with subtle soft contact shadow & slight natural angle
    att_rgba = att.convert("RGBA")
    ang = -2.0
    att_rot = att_rgba.rotate(ang, resample=Image.Resampling.BICUBIC, expand=True)
    alpha_mask = att_rot.split()[3]
    shadow = Image.new("RGBA", att_rot.size, (32, 26, 18, 95))
    shadow.putalpha(alpha_mask.filter(ImageFilter.GaussianBlur(radius=7.5)).point(lambda a: int(a * 0.42)))

    paste_x, paste_y = 88, 542
    canvas = img.convert("RGBA")
    canvas.alpha_composite(shadow, (paste_x + 7, paste_y + 10))
    canvas.alpha_composite(att_rot, (paste_x, paste_y))

    # Metallic paperclip clipped cleanly at FAR UPPER-LEFT CORNER (zero text overlap!)
    cd = ImageDraw.Draw(canvas)
    px, py = paste_x + 12, paste_y - 16
    for off, col, w_px in [(3, (35, 28, 20, 95), 7), (0, (142, 146, 150, 255), 5), (-1, (205, 208, 210, 255), 2)]:
        cd.rounded_rectangle([px + off, py + off, px + 24 + off, py + 70 + off], radius=12, outline=col, width=w_px)
        cd.rounded_rectangle([px + 6 + off, py + 14 + off, px + 18 + off, py + 56 + off], radius=6, outline=col, width=max(1, w_px - 1))

    final = canvas.convert("RGB")

    # Safety assertion on exact strings used
    rendered_strings = [t_text, prefix_char, after_smudge, line2_full, camat_text]
    for s in rendered_strings:
        assert "ratna" not in s.lower(), f"CANON VIOLATION: 'ratna' found in {s!r}"

    out = OUT_DIR / "note06_arsip_1996.png"
    final.save(out, format="PNG")
    return out


# ---------------------------------------------------------------------------
# 2. buku_kas_sesajen_1996.png (1024x768) — Open ruled cream/green ledger
# ---------------------------------------------------------------------------
def build_buku_kas_sesajen() -> Path:
    w, h = 1024, 768
    rng = np.random.default_rng(199610)

    img = make_aged_paper(w, h, base_rgb=(228, 224, 198), edge_rgb=(174, 166, 130), seed=19961, stain_strength=0.28, fiber_strength=0.028)
    img = add_damp_stain(img, 910, 650, 145, 110, (146, 128, 88), alpha=0.20, seed=201)
    img = add_damp_stain(img, 140, 120, 120, 90, (150, 140, 102), alpha=0.16, seed=202)

    dr = ImageDraw.Draw(img)
    # Pale sage-green & muted brick accounting rules across double-page spread
    line_green = (122, 152, 128)
    line_red = (158, 104, 92)
    ink = (28, 38, 62)       # aged blue-black ballpoint pen
    ink_hdr = (32, 58, 42)   # dark forest green printed header

    # Double top margin rules on both left (x: 34..486) and right (x: 538..990) pages
    for x0, x1 in [(34, 486), (538, 990)]:
        dr.line([(x0, 98), (x1, 98)], fill=line_red, width=2)
        dr.line([(x0, 104), (x1, 104)], fill=line_red, width=1)
        dr.line([(x0, 142), (x1, 142)], fill=line_green, width=2)
        for ry in range(182, h - 42, 40):
            dr.line([(x0, ry), (x1, ry)], fill=line_green, width=1)

    # Vertical column dividers (widened TGL columns so dates NEVER kiss item text!)
    for cx in [114, 404, 622, 902]:
        dr.line([(cx, 104), (cx, h - 42)], fill=line_green, width=1)

    # Center open book binding gutter shading (subtle cream-to-brown crease + stitched threads)
    arr = np.asarray(img, dtype=np.float32)
    xx = np.arange(w, dtype=np.float32)
    gutter = np.exp(-((xx - w * 0.5) / 26.0) ** 2) * 0.42
    crease = np.exp(-((xx - w * 0.5) / 2.6) ** 2) * 0.35
    arr = arr * (1.0 - gutter[None, :, None] - crease[None, :, None])
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    dr = ImageDraw.Draw(img)
    for sy in (140, 290, 440, 590):
        dr.line([(w // 2, sy), (w // 2, sy + 28)], fill=(195, 186, 158), width=2)

    f_hdr = load_font(["arialbd.ttf", "courbd.ttf"], 25)
    f_sub = load_font(["courbd.ttf", "arialbd.ttf"], 20)
    f_col = load_font(["courbd.ttf", "consolab.ttf"], 15)
    f_pen = load_font(["segoeprb.ttf", "segoepr.ttf", "Inkfree.ttf"], 21)
    f_pen_sm = load_font(["segoepr.ttf", "Inkfree.ttf"], 18)
    f_date = load_font(["segoepr.ttf", "Inkfree.ttf"], 16)

    # Left Page — Printed title + routine early October entries
    dr.text((54, 42), "REKAP PENGELUARAN", font=f_hdr, fill=ink_hdr)
    dr.text((54, 70), "KAS DESA · OKTOBER 1996", font=f_sub, fill=ink_hdr)
    dr.text((48, 116), "TGL", font=f_col, fill=ink_hdr)
    dr.text((132, 116), "URAIAN", font=f_col, fill=ink_hdr)
    dr.text((418, 116), "KET", font=f_col, fill=ink_hdr)

    left_rows = [
        ("02/10", "Kertas folio & tinta", "Arsip"),
        ("05/10", "Solar pompa air", "Lunas"),
        ("09/10", "Cat papan balai", "Lunas"),
        ("12/10", "Perbaikan lampu jalan", "Lunas"),
    ]
    ry = 149
    for dt, desc, ket in left_rows:
        dr.text((40, ry + 3), dt, font=f_date, fill=(58, 66, 82))
        dr.text((124, ry), desc, font=f_pen_sm, fill=(58, 66, 82))
        dr.text((414, ry), ket, font=f_pen_sm, fill=(58, 66, 82))
        ry += 40

    # Summary reference on left page bottom (avoids ugly duplication of right page)
    dr.line([(54, 400), (466, 400)], fill=(120, 134, 116), width=2)
    dr.text((60, 426), "POS RUTIN TAHUNAN — OKT 1996", font=f_col, fill=ink_hdr)
    dr.text((60, 464), "Nota belanja khusus dititipkan", font=f_pen_sm, fill=(48, 56, 72))
    dr.text((60, 504), "dan diselesaikan di buku kanan.", font=f_pen_sm, fill=(48, 56, 72))
    dr.text((60, 564), "Disetujui: Bendahara & Kades", font=f_pen_sm, fill=(52, 62, 80))

    # Muted blue-slate LUNAS stamp on lower-left
    st = Image.new("RGBA", (220, 76), (0, 0, 0, 0))
    std = ImageDraw.Draw(st)
    std.rounded_rectangle([6, 6, 214, 70], radius=6, outline=(58, 76, 98, 155), width=4)
    f_st = load_font(["arialbd.ttf"], 26)
    bb = std.textbbox((0, 0), "LUNAS", font=f_st)
    std.text((110 - (bb[2] - bb[0]) // 2, 22), "LUNAS", font=f_st, fill=(58, 76, 98, 155))
    st = st.rotate(-8, resample=Image.Resampling.BICUBIC, expand=True)
    base_rgba = img.convert("RGBA")
    base_rgba.alpha_composite(st, (230, 624))
    img = base_rgba.convert("RGB")
    dr = ImageDraw.Draw(img)

    # Right Page — The key incriminating ritual supply entries (LARGE & CRISP, zero overlap!)
    dr.text((552, 42), "BUKU KAS DESA", font=f_hdr, fill=ink_hdr)
    dr.text((552, 70), "URUSAN KHUSUS · OKT 1996", font=f_sub, fill=ink_hdr)
    dr.text((550, 116), "TGL", font=f_col, fill=ink_hdr)
    dr.text((634, 116), "RINCIAN BELANJA", font=f_col, fill=ink_hdr)
    dr.text((914, 116), "PARAF", font=f_col, fill=ink_hdr)

    clean_entries = [
        ("16/10", "Kemenyan putih", "OK"),
        ("",      "  2 bungkus", ""),
        ("16/10", "Kembang tujuh rupa", "OK"),
        ("",      "  12 keranjang", ""),
        ("17/10", "Kain mori 10 meter", "OK"),
        ("17/10", "Minyak tanah 15 liter", "OK"),
    ]
    ry = 149
    for dt, item, chk in clean_entries:
        if dt:
            dr.text((544, ry + 3), dt, font=f_date, fill=ink)
        dr.text((632, ry - 2), item, font=f_pen, fill=ink)
        if chk:
            dr.text((922, ry + 1), chk, font=f_pen_sm, fill=(42, 70, 52))
        ry += 40 if not dt else 45
        if chk:
            ry += 4

    # Underline & summary box directly repeating exact phrase clearly
    ry = 486
    dr.line([(552, ry - 12), (978, ry - 12)], fill=(70, 86, 72), width=2)
    dr.text((560, ry + 10), "Melalui Warung Bu Sari -", font=f_pen, fill=ink)
    dr.text((560, ry + 52), "Keperluan rutin tahunan", font=f_pen, fill=ink)
    dr.text((560, ry + 114), "Catatan: Diambil sore sebelum gelap.", font=f_pen_sm, fill=(58, 66, 80))
    dr.text((560, ry + 160), "Kas Desa - Pak Suroto", font=f_pen_sm, fill=(44, 52, 68))

    out = OUT_DIR / "buku_kas_sesajen_1996.png"
    img.save(out, format="PNG")
    return out


# ---------------------------------------------------------------------------
# 3. note05_guru_1996.png (1024x1024) — Aged yellowed teacher diary (21 Nov 1966)
# ---------------------------------------------------------------------------
def build_note05_guru() -> Path:
    w, h = 1024, 1024
    rng = np.random.default_rng(19661121)

    img = make_aged_paper(w, h, base_rgb=(226, 206, 158), edge_rgb=(156, 128, 82), seed=1966, stain_strength=0.45, fiber_strength=0.04)
    img = add_damp_stain(img, 180, 840, 220, 150, (132, 102, 60), alpha=0.30, seed=301)
    img = add_damp_stain(img, 860, 160, 180, 120, (138, 108, 64), alpha=0.25, seed=302)
    img = add_damp_stain(img, 760, 760, 170, 130, (124, 96, 58), alpha=0.22, seed=303)

    dr = ImageDraw.Draw(img)
    rule_col = (146, 132, 102)
    margin_col = (158, 112, 92)

    # Double-page lined diary spread
    for x0, x1 in [(44, 486), (538, 980)]:
        dr.line([(x0 + 36, 68), (x0 + 36, h - 56)], fill=margin_col, width=2)
        for ry in range(132, h - 52, 48):
            dr.line([(x0, ry), (x1, ry)], fill=rule_col, width=1)

    # Subtle center binding crease + dark sewn thread
    arr = np.asarray(img, dtype=np.float32)
    xx = np.arange(w, dtype=np.float32)
    gutter = np.exp(-((xx - w * 0.5) / 28.0) ** 2) * 0.48
    crease = np.exp(-((xx - w * 0.5) / 2.6) ** 2) * 0.36
    arr = arr * (1.0 - gutter[None, :, None] - crease[None, :, None])
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    dr = ImageDraw.Draw(img)
    for sy in (150, 340, 530, 720, 890):
        dr.line([(w // 2, sy), (w // 2, sy + 32)], fill=(78, 62, 42), width=3)

    # Dark sepia fountain-pen ink
    ink = (42, 31, 22)
    f_date = load_font(["segoescb.ttf", "segoeprb.ttf", "Inkfree.ttf"], 31)
    f_body = load_font(["segoepr.ttf", "Inkfree.ttf"], 25)

    # Exact text from docs/story-master.md NOTE 05
    p1 = (
        "Anakku belum kembali sejak kemarin sore. Anehnya, seluruh wali murid hari ini "
        "tidak ada yang mengantar anak ke sekolah. Malam harinya aku menyusup keluar "
        "melihat semua rumah kosong, lalu mengikuti cahaya obor menuju hutan utara."
    )
    p2 = (
        "Dari balik rumpun bambu, kulihat hampir seluruh warga berdiri menghadap "
        "reruntuhan batu... lalu serempak berbalik badan sambil menangis. "
        "Mereka bukan mencarinya. Mereka sedang mengucapkan selamat tinggal agar "
        "gerbang itu tertutup lagi. Aku harus ke sumur tua sekarang. "
        "Aku tahu dia masih memanggilku dari sana."
    )

    dr.text((90, 74), "21 November 1966", font=f_date, fill=ink)
    dr.line([(90, 122), (430, 122)], fill=ink, width=2)

    left_lines = wrap_text(dr, p1, f_body, 386)
    ly = 142
    for ln in left_lines:
        dr.text((88 + float(rng.uniform(-1.0, 1.0)), ly + float(rng.uniform(-1.0, 1.0))), ln, font=f_body, fill=ink)
        ly += 48

    # Right page continuation
    right_lines = wrap_text(dr, p2, f_body, 390)
    ry = 142
    for ln in right_lines:
        dr.text((582 + float(rng.uniform(-1.0, 1.0)), ry + float(rng.uniform(-1.0, 1.0))), ln, font=f_body, fill=ink)
        ry += 48

    # Subtle dried tear / fountain-pen smudge near bottom right
    sm = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    smd = ImageDraw.Draw(sm)
    smd.ellipse([660, 810, 730, 858], fill=(64, 48, 34, 65))
    smd.ellipse([685, 822, 718, 845], fill=(42, 30, 20, 85))
    sm = sm.filter(ImageFilter.GaussianBlur(radius=6.0))
    img = Image.alpha_composite(img.convert("RGBA"), sm).convert("RGB")

    out = OUT_DIR / "note05_guru_1996.png"
    img.save(out, format="PNG")
    return out


# ---------------------------------------------------------------------------
# 4. kotak_pensil_laras_1996.png (512x512) — Worn cream/dusty-rose pencil box lid
# ---------------------------------------------------------------------------
def build_kotak_pensil_laras() -> Path:
    w, h = 512, 512
    rng = np.random.default_rng(199606)

    # Muted worn cream body with subtle dusty-rose vintage trim band (matte, zero neon!)
    img = make_aged_paper(w, h, base_rgb=(218, 202, 188), edge_rgb=(172, 146, 134), seed=19966, stain_strength=0.22, fiber_strength=0.025)
    dr = ImageDraw.Draw(img)

    rose = (168, 114, 112)
    rose_dark = (126, 82, 82)
    trim_cream = (224, 212, 198)

    # Outer dusty-rose tin border band
    dr.rectangle([0, 0, w, h], outline=rose_dark, width=18)
    dr.rectangle([20, 20, w - 21, h - 21], outline=rose, width=14)
    dr.rectangle([42, 42, w - 43, h - 43], outline=rose_dark, width=3)

    # Top & bottom horizontal dusty-rose vintage stripes
    dr.rectangle([38, 60, w - 38, 108], fill=rose)
    dr.rectangle([38, h - 108, w - 38, h - 60], fill=rose)
    dr.line([(38, 114), (w - 38, 114)], fill=rose_dark, width=2)
    dr.line([(38, h - 114), (w - 38, h - 114)], fill=rose_dark, width=2)

    # Simple tiny scalloped dots along top/bottom dusty-rose band (period-authentic 1996 stationery)
    for dx in range(62, w - 58, 36):
        dr.ellipse([dx - 5, 79, dx + 5, 89], fill=trim_cream)
        dr.ellipse([dx - 5, h - 89, dx + 5, h - 79], fill=trim_cream)

    # Tilted aged masking-tape label strip across middle
    lbl_w, lbl_h = 372, 128
    lbl = make_aged_paper(lbl_w, lbl_h, base_rgb=(228, 218, 190), edge_rgb=(194, 178, 144), seed=611, stain_strength=0.20, fiber_strength=0.03)
    ldr = ImageDraw.Draw(lbl)
    ldr.rectangle([4, 4, lbl_w - 5, lbl_h - 5], outline=(168, 152, 122), width=2)
    f_lbl = load_font(["segoescb.ttf", "segoeprb.ttf", "comicbd.ttf"], 46)
    f_tiny = load_font(["segoepr.ttf", "Inkfree.ttf"], 18)

    label_text = "LARAS · 2 SD"
    bb = ldr.textbbox((0, 0), label_text, font=f_lbl)
    tx = (lbl_w - (bb[2] - bb[0])) // 2 - bb[0]
    ty = (lbl_h - (bb[3] - bb[1])) // 2 - bb[1] - 6
    # Slightly faded child's blue-slate marker ink
    ldr.text((tx, ty), label_text, font=f_lbl, fill=(48, 62, 88))
    ldr.line([(46, lbl_h - 24), (lbl_w - 46, lbl_h - 24)], fill=(78, 92, 114), width=2)

    lbl_rot = lbl.convert("RGBA").rotate(-2.2, resample=Image.Resampling.BICUBIC, expand=True)
    sh = Image.new("RGBA", lbl_rot.size, (46, 36, 30, 80))
    sh.putalpha(lbl_rot.split()[3].filter(ImageFilter.GaussianBlur(radius=3.0)).point(lambda a: int(a * 0.35)))
    canvas = img.convert("RGBA")
    px = (w - lbl_rot.width) // 2
    py = (h - lbl_rot.height) // 2
    canvas.alpha_composite(sh, (px + 3, py + 4))
    canvas.alpha_composite(lbl_rot, (px, py))

    # Subtle edge wear / tin scratches exposing dull grey steel along corners
    wd = ImageDraw.Draw(canvas)
    for _ in range(28):
        x0 = float(rng.uniform(4, w - 4))
        y0 = float(rng.uniform(4, 24) if rng.random() < 0.5 else rng.uniform(h - 24, h - 4))
        ln = float(rng.uniform(8, 28))
        ang = float(rng.uniform(-0.35, 0.35))
        wd.line([(x0, y0), (x0 + math.cos(ang) * ln, y0 + math.sin(ang) * ln)], fill=(128, 126, 122, 110), width=1)

    out = OUT_DIR / "kotak_pensil_laras_1996.png"
    canvas.convert("RGB").save(out, format="PNG")
    return out


# ---------------------------------------------------------------------------
# 5–7. Key Tags (512x256) — Aged brown cardstock/wood hanging tags
# ---------------------------------------------------------------------------
def build_key_tag(filename: str, label: str, code: str, seed: int) -> Path:
    w, h = 512, 256
    rng = np.random.default_rng(seed)

    img = make_aged_paper(w, h, base_rgb=(176, 142, 98), edge_rgb=(112, 82, 52), seed=seed, stain_strength=0.40, fiber_strength=0.045)
    img = add_damp_stain(img, 420, 195, 110, 75, (92, 68, 42), alpha=0.25, seed=seed + 1)

    dr = ImageDraw.Draw(img)
    # Recessed dark ink border
    dr.rounded_rectangle([14, 14, w - 15, h - 15], radius=18, outline=(72, 50, 32), width=4)
    dr.rounded_rectangle([24, 24, w - 25, h - 25], radius=12, outline=(96, 68, 44), width=2)

    # Reinforced brass/dark eyelet ring at left edge (x=62, y=128)
    ex, ey = 62, h // 2
    dr.ellipse([ex - 30, ey - 30, ex + 30, ey + 30], fill=(124, 86, 48), outline=(66, 46, 26), width=3)
    dr.ellipse([ex - 21, ey - 21, ex + 21, ey + 21], fill=(158, 128, 72), outline=(88, 66, 36), width=2)
    dr.ellipse([ex - 13, ey - 13, ex + 13, ey + 13], fill=(44, 34, 24))

    # Crisp stamped/hand-inked label centered in remaining tag area (x: 108..486)
    cx = 296
    font_size = 48 if len(label) <= 10 else 40
    f_main = load_font(["arialbd.ttf", "consolab.ttf", "courbd.ttf"], font_size)
    f_code = load_font(["courbd.ttf", "consola.ttf"], 22)

    bb = dr.textbbox((0, 0), label, font=f_main)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = cx - tw // 2 - bb[0]
    ty = h // 2 - th // 2 - bb[1] - 12
    dr.text((tx, ty), label, font=f_main, fill=(32, 24, 18))
    # Slight second ink offset for worn rubber-stamp character
    dr.text((tx + 1, ty + 1), label, font=f_main, fill=(46, 34, 24))

    bb_c = dr.textbbox((0, 0), code, font=f_code)
    dr.text((cx - (bb_c[2] - bb_c[0]) // 2, h // 2 + 36), code, font=f_code, fill=(68, 50, 34))

    # Subtle grime specks kept cleanly outside the text band
    for _ in range(28):
        sx = int(rng.integers(18, w - 18))
        sy = int(rng.integers(18, h - 18))
        if 108 <= sx <= 486 and 66 <= sy <= 198:
            continue
        sr = int(rng.integers(1, 3))
        dr.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(82, 60, 38))

    out = OUT_DIR / filename
    img.save(out, format="PNG")
    return out


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outputs = [
        build_note06_arsip(),
        build_buku_kas_sesajen(),
        build_note05_guru(),
        build_kotak_pensil_laras(),
        build_key_tag("tag_kunci_meja_guru.png", "MEJA GURU", "SD · 01", 701),
        build_key_tag("tag_kunci_belakang_lurah.png", "BLK LURAH", "BD · 02", 702),
        build_key_tag("tag_kunci_gudang_hutan.png", "GUDANG HUTAN", "HT · 03", 703),
    ]
    for p in outputs:
        im = Image.open(p)
        print(f"[TEXTURE OK] {p.name} ({im.size[0]}x{im.size[1]}, {p.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
