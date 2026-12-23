import sys
from math import cos, sin, pi
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(HERE))

from techcm import *
from techcm import astro as az
import vec2d as v2

# Mithun (Gemini) 2027 Rashifal — PURE 2D EDITORIAL EDITION (36 slides, native 9:16 1080x1920, 99.78s voice).
# Zero 3D objects, zero blurry bloom behind text (bloom=0.0 custom finish).
# Keeps work-mithun-2027-vertical untouched as the separate 3D-hybrid version.
# Per user instruction: final disclaimer line omitted from audio, script, SRT, and finale slide.
T = Timing.load("timing.json")
END = T[-1].end + 0.50
W_, H_ = 1080, 1920

# Zero-bloom crisp finish: keeps rich vibrant colors and light grain/vignette without haloing ANY text!
MITHUN_2D_FINISH = dict(grain=0.012, vignette=0.22, bloom=0.0, sat=1.18, contrast=1.08, warmth=0.02)

# Custom Mithun 2027 palettes — rich dark grounds for ultra-crisp flat 2D text legibility
az.PALETTES["aqua_jade"] = dict(
    SKY_TOP="#03161B", SKY_MID="#062B34", SKY_LOW="#0A4852",
    NEB_A="#0891B2", NEB_B="#14B8A6", NEB_C="#F59E0B",
    GOLD="#FCD34D", GOLD_LT="#FEF08A", GOLD_DK="#B45309",
    ACCENT="#22D3EE", CYAN="#67E8F9", TEXT="#F0FDFA", MUTED="#A7DFE3",
    GOOD="#34D399", WARN="#FB7185", CARD_BG="#041F26", CARD_LINE="#22D3EE",
)
az.PALETTES["amber_bronze"] = dict(
    SKY_TOP="#180D04", SKY_MID="#2B1806", SKY_LOW="#45260A",
    NEB_A="#D97706", NEB_B="#CA8A04", NEB_C="#0D9488",
    GOLD="#FBBF24", GOLD_LT="#FEF3C7", GOLD_DK="#92400E",
    ACCENT="#BEF264", CYAN="#67E8F9", TEXT="#FFFBEB", MUTED="#E8CFA5",
    GOOD="#A3E635", WARN="#FB7185", CARD_BG="#201105", CARD_LINE="#FBBF24",
)
az.PALETTES["crimson_slate"] = dict(
    SKY_TOP="#12060B", SKY_MID="#220B13", SKY_LOW="#37121E",
    NEB_A="#BE123C", NEB_B="#EA580C", NEB_C="#4F46E5",
    GOLD="#FDE68A", GOLD_LT="#FFFBEB", GOLD_DK="#A16207",
    ACCENT="#FB7185", CYAN="#93C5FD", TEXT="#FFF1F2", MUTED="#E8BAC4",
    GOOD="#34D399", WARN="#FB7185", CARD_BG="#1B0910", CARD_LINE="#FB7185",
)
az.PALETTES["jade_champagne"] = dict(
    SKY_TOP="#041A18", SKY_MID="#08322E", SKY_LOW="#0E4F48",
    NEB_A="#059669", NEB_B="#06B6D4", NEB_C="#EAB308",
    GOLD="#FDE047", GOLD_LT="#FEF9C3", GOLD_DK="#A16207",
    ACCENT="#A3E635", CYAN="#5EEAD4", TEXT="#ECFDF5", MUTED="#B0E2D8",
    GOOD="#A3E635", WARN="#FB7185", CARD_BG="#052420", CARD_LINE="#FDE047",
)


def fr(i, f):
    return T[i].start + f * (T[i].end - T[i].start)


B = [
    0.00,
    fr(0, 0.47),
    T[1].start, fr(1, 0.50),
    T[2].start, fr(2, 0.50),
    T[3].start, fr(3, 0.31), fr(3, 0.66),
    T[4].start, fr(4, 0.50),
    T[5].start,
    T[6].start,
    T[7].start, fr(7, 0.50),
    T[8].start, fr(8, 0.50),
    T[9].start, fr(9, 0.33), fr(9, 0.65),
    T[10].start, fr(10, 0.50),
    T[11].start, fr(11, 0.50),
    T[12].start,
    T[13].start,
    T[14].start, fr(14, 0.50),
    T[15].start, fr(15, 0.50),
    T[16].start,
    T[17].start, fr(17, 0.33), fr(17, 0.66),
    T[18].start, fr(18, 0.50),
    END,
]
assert len(B) == 37, len(B)

TRANS = ["fade", "whip", "zoom", "iris", "fade", "wipe", "push", "fade"]


def bg(ctx, t, pal, seed, glow_color=None):
    az.set_palette(pal)
    az.cosmos(ctx, t, pal=pal, seed=seed)
    az.yantra_bg(ctx, W_ / 2, 960, 440, t, a=0.08, color=glow_color or az.ACCENT)
    # Crisp tiny geometric 2D stars drifting gently (zero hazy circles)
    for i in range(18):
        x = (i * 179.3 + t * (8 + (i % 5) * 3)) % W_
        y = (i * 223.7 + 34 * sin(t * 0.4 + i * 0.9)) % H_
        a = 0.14 + 0.18 * (0.5 + 0.5 * sin(t * 1.6 + i))
        col = az.GOLD_LT if i % 3 == 0 else (az.CYAN if i % 2 == 0 else az.ACCENT)
        r = 3.0 + (i % 3) * 1.5
        ctx.new_path()
        ctx.move_to(x, y - r * 2); ctx.line_to(x + r * 0.55, y - r * 0.55)
        ctx.line_to(x + r * 2, y); ctx.line_to(x + r * 0.55, y + r * 0.55)
        ctx.line_to(x, y + r * 2); ctx.line_to(x - r * 0.55, y + r * 0.55)
        ctx.line_to(x - r * 2, y); ctx.line_to(x - r * 0.55, y - r * 0.55)
        ctx.close_path(); src(ctx, col, a); ctx.fill()


def banner(ctx, t, title, sub, color=None):
    az.transit_banner(ctx, title, sub, u=seg(t, 0.03, 0.62), color=color)


def crisp_text(ctx, s, y, size, color, u, x=W_ / 2, role="display"):
    """Razor-sharp text with NO bloom halo — subtle clean dark drop only for instant readability."""
    if u > 0.01:
        text(ctx, s, x, y, size, color, role, align="center", bold=True, a=u, max_w=W_ - 76,
             shadow=("#000000", 0, 3, 0.36))


def pill(ctx, cx, cy, w, h, label, fg, bgc, border, u, sz=36):
    if u <= 0.01:
        return
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, h / 2)
    fill(ctx, bgc, 0.96 * u, keep=True)
    stroke(ctx, border, 3.5, u)
    text(ctx, label, cx, cy + sz * 0.34, sz, fg, "cond", align="center", bold=True, a=u, max_w=w - 36)


def meters(ctx, t, items, x, y, w, step=195):
    for i, (lbl, val) in enumerate(items):
        az.bhagya_meter(ctx, x, y + i * step, w, lbl, val, t, u=seg(t, 0.25 + i * 0.14, 1.1 + i * 0.14))


def glyph(ctx, kind, cx, cy, s, col, u=1.0, a=1.0):
    if u <= 0.01:
        return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    lw = 5.5 / s
    src(ctx, col, a * u); ctx.set_line_width(lw)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if kind == "up":
        for i, h in enumerate((0.36, 0.62, 0.90)):
            x = -0.58 + i * 0.44
            rrect(ctx, x, 0.55 - h, 0.28, h, 0.06)
            src(ctx, col, a * u); ctx.fill()
        ctx.move_to(-0.56, -0.04); ctx.line_to(0.58, -0.78); ctx.stroke()
        ctx.move_to(0.20, -0.78); ctx.line_to(0.58, -0.78); ctx.line_to(0.58, -0.40); ctx.stroke()
    elif kind == "rupee":
        ctx.arc(0, 0, 0.72, 0, TAU); ctx.stroke()
        ctx.move_to(-0.28, -0.32); ctx.line_to(0.28, -0.32); ctx.stroke()
        ctx.move_to(-0.28, -0.08); ctx.line_to(0.28, -0.08); ctx.stroke()
        ctx.move_to(-0.08, -0.32); ctx.arc(-0.04, -0.10, 0.22, -pi / 2, pi / 2); ctx.stroke()
        ctx.move_to(-0.22, 0.08); ctx.line_to(0.24, 0.44); ctx.stroke()
    elif kind == "family":
        for ox, sy, rr in ((-0.44, 0.0, 0.20), (0.44, 0.0, 0.20), (0.0, 0.22, 0.16)):
            ctx.arc(ox, -0.34 + sy, rr, 0, TAU); ctx.stroke()
            ctx.arc(ox, 0.36 + sy * 0.5, rr * 1.45, pi, 2 * pi); ctx.stroke()
    elif kind == "ring":
        ctx.arc(-0.28, 0.05, 0.42, 0, TAU); ctx.stroke()
        ctx.arc(0.28, 0.05, 0.42, 0, TAU); ctx.stroke()
        ctx.move_to(0, -0.32); ctx.line_to(0.14, -0.56); ctx.line_to(0, -0.76); ctx.line_to(-0.14, -0.56); ctx.close_path(); ctx.fill()
    elif kind == "jar":
        rrect(ctx, -0.52, -0.28, 1.04, 0.96, 0.16); ctx.stroke()
        rrect(ctx, -0.40, -0.48, 0.80, 0.18, 0.08); ctx.stroke()
        ctx.arc(0, 0.18, 0.24, 0, TAU); ctx.stroke()
    elif kind == "media":
        rrect(ctx, -0.78, -0.52, 1.56, 1.04, 0.18); ctx.stroke()
        ctx.move_to(-0.20, -0.28); ctx.line_to(0.32, 0); ctx.line_to(-0.20, 0.28); ctx.close_path(); ctx.fill()
    elif kind == "plane":
        ctx.move_to(-0.80, 0.16); ctx.line_to(0.78, -0.56); ctx.line_to(0.28, 0.44); ctx.line_to(0.02, 0.06); ctx.close_path(); ctx.stroke()
        ctx.move_to(0.02, 0.06); ctx.line_to(-0.80, 0.16); ctx.stroke()
    elif kind == "doc":
        rrect(ctx, -0.56, -0.74, 1.12, 1.48, 0.12); ctx.stroke()
        for yy in (-0.34, -0.06, 0.22, 0.48):
            ctx.move_to(-0.34, yy); ctx.line_to(0.34, yy); ctx.stroke()
    elif kind == "chat":
        rrect(ctx, -0.76, -0.52, 1.52, 0.94, 0.24); ctx.stroke()
        ctx.move_to(-0.28, 0.42); ctx.line_to(-0.46, 0.74); ctx.line_to(0.04, 0.42); ctx.stroke()
        ctx.move_to(-0.38, -0.14); ctx.line_to(0.38, 0.14); ctx.stroke()
        ctx.move_to(0.38, -0.14); ctx.line_to(-0.38, 0.14); ctx.stroke()
    elif kind == "throat":
        ctx.arc(0, -0.34, 0.34, 0, TAU); ctx.stroke()
        ctx.move_to(-0.20, -0.02); ctx.line_to(-0.24, 0.44); ctx.stroke()
        ctx.move_to(0.20, -0.02); ctx.line_to(0.24, 0.44); ctx.stroke()
        ctx.move_to(-0.56, 0.64); ctx.curve_to(-0.34, 0.36, 0.34, 0.36, 0.56, 0.64); ctx.stroke()
    elif kind == "lungs":
        ctx.move_to(0, -0.68); ctx.line_to(0, -0.12); ctx.stroke()
        ell(ctx, -0.38, 0.16, 0.30, 0.50); ctx.stroke()
        ell(ctx, 0.38, 0.16, 0.30, 0.50); ctx.stroke()
    elif kind == "tooth":
        ctx.move_to(-0.42, -0.52)
        ctx.curve_to(0, -0.76, 0.42, -0.52, 0.46, -0.12)
        ctx.curve_to(0.46, 0.36, 0.30, 0.72, 0.18, 0.70)
        ctx.curve_to(0.08, 0.68, 0.08, 0.28, 0, 0.28)
        ctx.curve_to(-0.08, 0.28, -0.08, 0.68, -0.18, 0.70)
        ctx.curve_to(-0.30, 0.72, -0.46, 0.36, -0.46, -0.12)
        ctx.close_path(); ctx.stroke()
    elif kind == "gut":
        ctx.move_to(0, -0.68); ctx.line_to(0, -0.34); ctx.stroke()
        ctx.arc(0, 0.10, 0.56, -pi * 0.45, pi * 1.15); ctx.stroke()
        ctx.arc(0, 0.10, 0.28, 0, pi); ctx.stroke()
    elif kind == "leaf":
        ctx.move_to(0, 0.76); ctx.curve_to(-0.62, 0.22, -0.52, -0.56, 0, -0.78)
        ctx.curve_to(0.52, -0.56, 0.62, 0.22, 0, 0.76); ctx.stroke()
        ctx.move_to(0, 0.62); ctx.line_to(0, -0.62); ctx.stroke()
        ctx.move_to(0, 0.18); ctx.line_to(-0.26, -0.08); ctx.stroke()
        ctx.move_to(0, -0.08); ctx.line_to(0.26, -0.34); ctx.stroke()
    elif kind == "bowl":
        ctx.arc(0, -0.04, 0.68, 0.08, pi - 0.08); ctx.close_path(); ctx.stroke()
        for ox, oy in ((-0.26, -0.22), (0, -0.32), (0.26, -0.22), (-0.12, -0.16), (0.14, -0.16)):
            ctx.arc(ox, oy, 0.11, 0, TAU); ctx.fill()
    elif kind == "warn":
        ctx.move_to(0, -0.76); ctx.line_to(0.76, 0.64); ctx.line_to(-0.76, 0.64); ctx.close_path(); ctx.stroke()
        ctx.move_to(0, -0.26); ctx.line_to(0, 0.20); ctx.stroke()
        ctx.arc(0, 0.42, 0.08, 0, TAU); ctx.fill()
    else:
        ctx.arc(0, 0, 0.62, 0, TAU); ctx.stroke()
    ctx.restore()


def card_grid_2x2(ctx, items, y0, u):
    w, h, gx, gy = 432, 390, 36, 36
    x0 = (W_ - (2 * w + gx)) / 2
    for i, (lbl, sub, kind, col) in enumerate(items):
        uu = seg(u, i * 0.10, i * 0.10 + 0.55)
        if uu <= 0.01:
            continue
        x = x0 + (i % 2) * (w + gx)
        y = y0 + (i // 2) * (h + gy) + (1.0 - ease_out(uu, 3)) * 30
        rrect(ctx, x, y, w, h, 26)
        fill(ctx, az.CARD_BG, 0.95 * uu, keep=True)
        stroke(ctx, col, 3.5, uu)
        glyph(ctx, kind, x + w / 2, y + 140, 86, col, uu)
        text(ctx, lbl, x + w / 2, y + 282, 44, az.TEXT, "cond", align="center", bold=True, a=uu, max_w=w - 36)
        text(ctx, sub, x + w / 2, y + 338, 29, col, "cond", align="center", bold=True, a=uu, max_w=w - 36)


def tile_row(ctx, y, w, h, label, sub, kind, col, u):
    if u <= 0.01:
        return
    x = (W_ - w) / 2
    yy = y + (1.0 - ease_out(u, 3)) * 26
    rrect(ctx, x, yy, w, h, 24)
    fill(ctx, az.CARD_BG, 0.95 * u, keep=True)
    stroke(ctx, col, 3.5, u)
    glyph(ctx, kind, x + 128, yy + h / 2, min(h, 240) * 0.30, col, u)
    text(ctx, label, x + 250, yy + h * 0.45, 50, az.TEXT, "cond", align="left", bold=True, a=u, max_w=w - 290)
    text(ctx, sub, x + 250, yy + h * 0.72, 32, col, "cond", align="left", bold=True, a=u, max_w=w - 290)


def month_strip(ctx, y, u, active=None):
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    if u <= 0.01:
        return
    active = set(active or ())
    w, gap = 142, 16
    x0 = (W_ - (6 * w + 5 * gap)) / 2
    for i, m in enumerate(months):
        uu = ease_out(seg(u, i * 0.03, i * 0.03 + 0.32), 3)
        x = x0 + (i % 6) * (w + gap)
        yy = y + (i // 6) * 124 + (1.0 - uu) * 22
        is_on = i in active
        bgc = "#FDE047" if is_on else az.CARD_BG
        fgc = "#041F26" if is_on else az.TEXT
        bdc = "#FEF9C3" if is_on else az.CARD_LINE
        rrect(ctx, x, yy, w, 96, 16)
        fill(ctx, bgc, uu * (0.98 if is_on else 0.94), keep=True)
        stroke(ctx, bdc, 3.5 if is_on else 2, uu)
        text(ctx, m, x + w / 2, yy + 60, 35, fgc, "display", align="center", bold=True, a=uu)


def draw_slide(idx, cfg):
    def fn(ctx, t, S):
        dur = max(S.dur, 0.1)
        bg(ctx, S.T, cfg["pal"], cfg["seed"], cfg.get("color"))
        banner(ctx, t, cfg["title"], cfg["sub"], cfg.get("color"))
        u1 = ease_out(seg(t, 0.14, 0.85), 3)
        u2 = ease_out(seg(t, 0.35, 1.08), 3)
        k = cfg["kind"]

        if k == "hero_wheel":
            v2.draw_mandala_2d(ctx, 540, 875, 420, S.T, u1, az.GOLD, az.CYAN)
            az.zodiac_wheel(ctx, 540, 875, 325, S.T, active="mithuna", rot_speed=0.055, u=u1)
            v2.draw_gemini_2d(ctx, 540, 875, 128, S.T, u2, az.GOLD, az.CYAN)
            pill(ctx, 540, 1475, 660, 90, "GEMINI · BUDH RULER · AIR SIGN", az.TEXT, az.CARD_BG, az.CYAN, u2, 34)

        elif k == "shield_good":
            v2.draw_mandala_2d(ctx, 540, 800, 340, S.T, u1 * 0.75, az.GOLD, "#34D399")
            v2.draw_shield_2d(ctx, 540, 800, 195, S.T, u1, "#34D399")
            crisp_text(ctx, "NO SADE SATI", 1200, 92, az.GOLD_LT, u2)
            crisp_text(ctx, "NO DHAIYA", 1315, 92, "#34D399", u2)
            pill(ctx, 540, 1465, 560, 86, "100% RELIEF IN 2027", "#042F2E", "#A3E635", "#FEF9C3", u2, 34)

        elif k == "twin_planets":
            v2.draw_mandala_2d(ctx, 540, 855, 415, S.T, u1 * 0.55, az.GOLD, az.CYAN)
            v2.draw_planet_2d(ctx, "shani", 315, 845, 118, S.T, u1, bob=8)
            v2.draw_planet_2d(ctx, "guru", 765, 845, 118, S.T, u1, bob=-8)
            crisp_text(ctx, "SHANI", 1125, 54, "#93C5FD", u2, x=315, role="cond")
            crisp_text(ctx, "GURU", 1125, 54, az.GOLD_LT, u2, x=765, role="cond")
            crisp_text(ctx, "2 BIG PLANETS", 1350, 78, az.GOLD, u2)
            crisp_text(ctx, "ON YOUR SIDE", 1445, 50, az.TEXT, u2, role="cond")

        elif k == "bars_reward":
            v2.draw_bars_2d(ctx, 180, 1210, 720, 610, [
                ("EFFORT", 0.56, "#22D3EE", "#0E7490"),
                ("GROWTH", 0.78, "#FDE047", "#A16207"),
                ("REWARD", 0.98, "#A3E635", "#3F6212"),
            ], u1)
            for i, lbl in enumerate(("EFFORT", "GROWTH", "REWARD")):
                crisp_text(ctx, lbl, 1285, 38, az.TEXT, u2, x=280 + i * 260, role="cond")
            crisp_text(ctx, "INAAM KA SAAL", 1450, 78, az.GOLD_LT, u2)

        elif k == "planet_hero":
            p = cfg["planet"]
            v2.draw_mandala_2d(ctx, 540, 840, 390, S.T, u1 * 0.72, az.GOLD, cfg.get("accent", az.CYAN))
            r_p = 152 if p == "shani" else 172
            v2.draw_planet_2d(ctx, p, 540, 840, r_p, S.T, u1, bob=8)
            if cfg.get("date_big"):
                crisp_text(ctx, cfg["date_big"], 1295, 96, az.GOLD_LT, u2)
            if cfg.get("line2"):
                crisp_text(ctx, cfg["line2"], 1395, 48, az.TEXT, u2, role="cond")
            if cfg.get("badge"):
                pill(ctx, 540, 1510, 620, 84, cfg["badge"], "#041F26", cfg.get("accent", az.GOLD), "#FFFBEB", u2, 32)

        elif k == "kundli_2d":
            pl = {cfg["house"]: [cfg["abbr"]]}
            if cfg.get("extra_planet"):
                pl[cfg["extra_house"]] = [cfg["extra_abbr"]]
            az.yantra_bg(ctx, 540, 1005, 360, S.T, a=0.11, color=cfg.get("accent", az.GOLD))
            az.kundli(ctx, 540, 1005, 620, lagna="mithuna", planets=pl, u=u1,
                      highlight_houses=cfg["hl"], title="")
            crisp_text(ctx, "MITHUN LAGNA KUNDLI", 635, 36, az.GOLD_LT, u1, role="cond")
            if cfg.get("extra_p_kind"):
                v2.draw_planet_2d(ctx, cfg["extra_p_kind"], 345, 440, 66, S.T, u2, bob=-4)
                v2.draw_planet_2d(ctx, cfg["planet"], 735, 440, 66, S.T, u2, bob=4)
            else:
                v2.draw_planet_2d(ctx, cfg["planet"], 540, 440, 62 if cfg["planet"] == "shani" else 68, S.T, u2, bob=4)
            for j, line in enumerate(cfg["side"].split("\n")):
                crisp_text(ctx, line, 1445 + j * 80, 74, az.GOLD_LT, u2)

        elif k == "meters":
            meters(ctx, t, cfg["items"], 105, 580, 870, step=245)
            v2.draw_gem_2d(ctx, 540, 1425, 88, S.T, u2, az.CYAN, az.GOLD_LT)

        elif k == "coins_golden":
            v2.draw_mandala_2d(ctx, 540, 825, 385, S.T, u1 * 0.58, az.GOLD, az.ACCENT)
            v2.draw_coins_2d(ctx, 345, 1065, 118, S.T, u1, count=4, accent="#FBBF24")
            v2.draw_coins_2d(ctx, 735, 1090, 118, S.T, u1, count=6, accent="#FDE047")
            crisp_text(ctx, "SAVINGS & INCOME", 1290, 78, az.GOLD_LT, u2)
            crisp_text(ctx, "5 GOLDEN MONTHS", 1390, 50, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1500, 560, 84, "25 JAN – 26 JUN 2027", "#201105", az.GOLD, "#FFFBEB", u2, 34)

        elif k == "grid_2x2":
            card_grid_2x2(ctx, cfg["items"], 430, seg(t, 0.14, 1.25))
            if cfg.get("foot"):
                pill(ctx, 540, 1465, 680, 86, cfg["foot"], az.TEXT, az.CARD_BG, cfg.get("accent", az.GOLD), u2, 34)

        elif k == "hero_date":
            v2.draw_mandala_2d(ctx, 540, 865, 420, S.T, u1 * 0.72, az.GOLD, az.ACCENT)
            rrect(ctx, 110, 560, 860, 580, 32)
            fill(ctx, az.CARD_BG, 0.96 * u1, keep=True)
            stroke(ctx, cfg.get("accent", az.GOLD), 5, u1)
            crisp_text(ctx, cfg["d1"], 800, 180, cfg.get("accent", az.GOLD), u1)
            crisp_text(ctx, cfg["d2"], 950, 102, az.TEXT, u2)
            crisp_text(ctx, cfg["d3"], 1065, 48, az.GOLD_LT, u2, role="cond")
            v2.draw_planet_2d(ctx, cfg.get("planet", "shani"), 540, 1405, 86, S.T, u2, bob=6)

        elif k == "window_meters":
            crisp_text(ctx, cfg["d1"], 535, 116, az.GOLD_LT, u1)
            crisp_text(ctx, cfg["d2"], 630, 48, az.TEXT, u2, role="cond")
            meters(ctx, t, cfg["items"], 105, 760, 870, step=220)
            pill(ctx, 540, 1495, 600, 84, "SHANI IN 11TH HOUSE", "#042F2E", "#A3E635", "#FEF9C3", u2, 34)

        elif k == "tiles_bars":
            v2.draw_bars_2d(ctx, 175, 975, 730, 460, [
                ("PROMO", 0.72, "#22D3EE", "#0E7490"),
                ("HIKE", 0.88, "#FDE047", "#A16207"),
                ("GAINS", 1.00, "#A3E635", "#3F6212"),
            ], u1)
            for i, (lbl, col) in enumerate((("PROMOTION", "#22D3EE"), ("SALARY HIKE", "#FDE047"), ("INVEST GAINS", "#A3E635"))):
                pill(ctx, 540, 1110 + i * 126, 680, 94, lbl, "#041F26", col, "#FFFBEB", seg(t, 0.32 + i * 0.14, 0.96 + i * 0.14), 40)

        elif k == "timeline_h":
            v2.draw_planet_2d(ctx, "shani", 540, 580, 82, S.T, u1, bob=6)
            y = 955
            ctx.move_to(130, y); ctx.line_to(950, y)
            src(ctx, az.GOLD, 0.95 * u1); ctx.set_line_width(8); ctx.stroke()
            pts = [
                (165, "3 JUN", "11TH ENTRY", "#A3E635"),
                (540, "9 AUG", "RETROGRADE", "#FBBF24"),
                (915, "20 OCT", "BACK TO 10TH", "#FB7185"),
            ]
            for i, (x, d, l, c) in enumerate(pts):
                uu = ease_out(seg(t, 0.18 + i * 0.22, 0.82 + i * 0.22), 3)
                ctx.arc(x, y, 26, 0, TAU); src(ctx, c, uu); ctx.fill_preserve()
                src(ctx, "#FFFBEB", uu); ctx.set_line_width(5); ctx.stroke()
                crisp_text(ctx, d, y - 78, 54, c, uu, x=x)
                crisp_text(ctx, l, y + 78, 30, az.TEXT, uu, x=x, role="cond")
            pill(ctx, 540, 1345, 740, 90, "PEAK GAINS: 3 JUN – 20 OCT", "#041F26", az.GOLD, "#FFFBEB", u2, 34)

        elif k == "months":
            month_strip(ctx, 520, seg(t, 0.12, 1.1), active=cfg.get("active"))
            crisp_text(ctx, cfg["h1"], 985, 96, az.GOLD_LT, u2)
            crisp_text(ctx, cfg["h2"], 1085, 48, az.TEXT, u2, role="cond")
            v2.draw_gem_2d(ctx, 540, 1345, 96, S.T, u2, az.ACCENT, az.GOLD_LT)

        elif k == "tiles":
            for i, (lbl, sub, kind, col) in enumerate(cfg["items"]):
                tile_row(ctx, 410 + i * 315, 900, 275, lbl, sub, kind, col, seg(t, 0.16 + i * 0.14, 0.82 + i * 0.14))
            if cfg.get("foot"):
                pill(ctx, 540, 1475, 680, 84, cfg["foot"], az.TEXT, az.CARD_BG, cfg.get("accent", az.GOLD), u2, 32)

        elif k == "warning_hero":
            v2.draw_planet_2d(ctx, cfg["planet"], 540, 650, 130, S.T, u1, bob=6)
            rrect(ctx, 110, 945, 860, 410, 28)
            fill(ctx, az.CARD_BG, 0.96 * u1, keep=True)
            stroke(ctx, "#FB7185", 4.5, u1)
            crisp_text(ctx, cfg["h1"], 1090, 90, "#FB7185", u2)
            crisp_text(ctx, cfg["h2"], 1195, 54, az.TEXT, u2, role="cond")
            crisp_text(ctx, cfg["h3"], 1280, 42, az.GOLD_LT, u2, role="cond")

        elif k == "house_2d":
            v2.draw_mandala_2d(ctx, 540, 840, 390, S.T, u1 * 0.55, az.GOLD, az.CYAN)
            v2.draw_house_2d(ctx, 540, 835, 250, S.T, u1, az.GOLD, az.CYAN)
            crisp_text(ctx, "26 NOV 2027", 1255, 94, az.GOLD_LT, u2)
            crisp_text(ctx, "HOME & PROPERTY YOG", 1360, 52, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1495, 580, 84, "GURU IN 4TH · VIRGO", "#042F2E", "#A3E635", "#FEF9C3", u2, 34)

        elif k == "rahu_ketu":
            v2.draw_mandala_2d(ctx, 540, 855, 415, S.T, u1 * 0.55, "#FB7185", "#F59E0B")
            v2.draw_planet_2d(ctx, "rahu", 315, 845, 118, S.T, u1, bob=7)
            v2.draw_planet_2d(ctx, "ketu", 765, 845, 118, S.T, u1, bob=-7)
            crisp_text(ctx, "RAHU · 8TH", 1125, 50, "#FB7185", u2, x=315, role="cond")
            crisp_text(ctx, "KETU · 2ND", 1125, 50, "#F59E0B", u2, x=765, role="cond")
            crisp_text(ctx, "ALL YEAR CAUTION", 1355, 76, az.GOLD_LT, u2)
            crisp_text(ctx, "CAPRICORN & CANCER AXIS", 1450, 42, az.TEXT, u2, role="cond")

        elif k == "eclipse":
            v2.draw_eclipse_2d(ctx, 540, 845, 215, t, dur, u1)
            crisp_text(ctx, "2 AUGUST 2027", 1275, 94, az.GOLD_LT, u2)
            crisp_text(ctx, "SURYA GRAHAN · 2ND HOUSE", 1375, 46, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1495, 680, 86, "HOLD BIG MONEY DEALS", "#1B0910", "#FB7185", "#FFFBEB", u2, 34)

        elif k == "gem_hero":
            v2.draw_mandala_2d(ctx, 540, 825, 380, S.T, u1 * 0.72, az.GOLD, az.CYAN)
            v2.draw_gem_2d(ctx, 540, 825, 185, S.T, u1, "#22D3EE", "#FEF08A")
            crisp_text(ctx, "BUDH RETROGRADE", 1245, 82, az.GOLD_LT, u2)
            crisp_text(ctx, "RASHI LORD · 3 WINDOWS", 1345, 48, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1485, 620, 84, "FEB · JUN · OCT 2027", "#041F26", az.CYAN, "#FFFBEB", u2, 34)

        elif k == "retro_cards":
            rows = [
                ("PHASE 1", "9 FEB – 3 MAR", "#22D3EE"),
                ("PHASE 2", "10 JUN – 5 JUL", "#FCD34D"),
                ("PHASE 3", "7 – 28 OCT", "#FB7185"),
            ]
            for i, (p, d, c) in enumerate(rows):
                uu = ease_out(seg(t, 0.14 + i * 0.15, 0.80 + i * 0.15), 3)
                y = 435 + i * 310
                rrect(ctx, 100, y, 880, 255, 24)
                fill(ctx, az.CARD_BG, 0.96 * uu, keep=True)
                stroke(ctx, c, 4.5, uu)
                text(ctx, p, 165, y + 102, 38, c, "cond", align="left", bold=True, a=uu)
                text(ctx, d, 165, y + 188, 66, az.TEXT, "display", align="left", bold=True, a=uu, max_w=750)
            pill(ctx, 540, 1470, 700, 88, "RE-CHECK CONTRACTS & DOCS", "#041F26", az.GOLD, "#FFFBEB", u2, 32)

        elif k == "love_test":
            v2.draw_heart_2d(ctx, 540, 780, 175, S.T, u1, "#FB7185")
            v2.draw_planet_2d(ctx, "mangal", 215, 1030, 68, S.T, u2, bob=5)
            v2.draw_planet_2d(ctx, "shani", 865, 1030, 58, S.T, u2, bob=-5)
            crisp_text(ctx, "24 AUG – 8 OCT", 1265, 88, az.GOLD_LT, u2)
            crisp_text(ctx, "AVOID EGO & ARGUMENTS", 1365, 48, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1495, 650, 84, "MARS–SHANI OPPOSITION", "#1B0910", "#FB7185", "#FFFBEB", u2, 32)

        elif k == "not_breakup":
            v2.draw_shield_2d(ctx, 540, 795, 180, S.T, u1, "#22D3EE")
            crisp_text(ctx, "NOT A BREAKUP", 1185, 90, "#A3E635", u2)
            crisp_text(ctx, "JUST A TEST OF PATIENCE", 1285, 48, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1455, 680, 88, "STRONG BONDS GROW DEEPER", "#041F26", az.GOLD, "#FFFBEB", u2, 32)

        elif k == "diya_mantra":
            v2.draw_diya_2d(ctx, 540, 755, 175, S.T, u1)
            rrect(ctx, 88, 1035, 904, 330, 28)
            fill(ctx, az.CARD_BG, 0.96 * u2, keep=True)
            stroke(ctx, az.GOLD, 4.5, u2)
            crisp_text(ctx, "OM GAM GANAPATAYE", 1168, 70, az.GOLD_LT, u2)
            crisp_text(ctx, "NAMAH", 1268, 84, "#BEF264", u2)
            pill(ctx, 540, 1490, 580, 86, "EVERY WEDNESDAY", "#201105", az.GOLD, "#FFFBEB", u2, 36)

        elif k == "upay_pair":
            for i, (lbl, sub, kind, col) in enumerate(cfg["items"]):
                tile_row(ctx, 490 + i * 380, 900, 320, lbl, sub, kind, col, seg(t, 0.16 + i * 0.18, 0.85 + i * 0.18))
            pill(ctx, 540, 1420, 620, 86, cfg["foot"], "#201105", az.GOLD, "#FFFBEB", u2, 34)

        elif k == "seva":
            v2.draw_diya_2d(ctx, 540, 770, 180, S.T, u1)
            crisp_text(ctx, "FEED THE NEEDY", 1190, 86, az.GOLD_LT, u2)
            crisp_text(ctx, "EVERY SATURDAY", 1295, 56, "#BEF264", u2, role="cond")
            pill(ctx, 540, 1475, 620, 84, "SHANIVAAR SEVA UPAY", "#201105", "#FBBF24", "#FFFBEB", u2, 34)

        elif k == "roadmap_v":
            dates = [
                ("25 JAN", "EXALTED GURU 2ND", "#FBBF24"),
                ("3 JUN", "SHANI 11TH GAINS", "#A3E635"),
                ("2 AUG", "SOLAR ECLIPSE CARE", "#FB7185"),
                ("20 OCT", "SHANI BACK 10TH", "#22D3EE"),
                ("26 NOV", "GURU 4TH HOME", "#FDE047"),
            ]
            x = 240
            ctx.move_to(x, 425); ctx.line_to(x, 1425)
            src(ctx, az.GOLD, 0.90 * u1); ctx.set_line_width(7); ctx.stroke()
            for i, (d, lbl, col) in enumerate(dates):
                uu = ease_out(seg(t, 0.12 + i * 0.10, 0.72 + i * 0.10), 3)
                y = 445 + i * 240
                ctx.arc(x, y, 22, 0, TAU); src(ctx, col, uu); ctx.fill_preserve()
                src(ctx, "#FFFBEB", uu); ctx.set_line_width(4); ctx.stroke()
                text(ctx, d, 310, y + 6, 62, col, "display", align="left", bold=True, a=uu)
                text(ctx, lbl, 310, y + 64, 34, az.TEXT, "cond", align="left", bold=True, a=uu, max_w=680)
            pill(ctx, 540, 1555, 580, 76, "SCREENSHOT & SAVE", "#042F2E", az.GOLD, "#FFFBEB", u2, 32)

        elif k == "finale":
            v2.draw_mandala_2d(ctx, 540, 845, 415, S.T, u1, az.GOLD, az.CYAN)
            az.zodiac_wheel(ctx, 540, 845, 320, S.T, active="mithuna", rot_speed=-0.045, u=u1)
            v2.draw_gemini_2d(ctx, 540, 845, 126, S.T, u2, az.GOLD, az.CYAN)
            crisp_text(ctx, "MITHUN 2027", 1415, 96, az.GOLD_LT, u2)
            crisp_text(ctx, "MEHNAT KA ASLI REWARD", 1510, 48, az.TEXT, u2, role="cond")

    return fn


SLIDES = [
    dict(kind="hero_wheel", pal="aqua_jade", seed=3, title="MITHUN 2027 RASHIFAL", sub="GEMINI | TWINS | AIR SIGN"),
    dict(kind="shield_good", pal="jade_champagne", seed=11, title="SABSE PEHLE KHUSHKHABRI", sub="NO SADE SATI · NO DHAIYA"),
    dict(kind="twin_planets", pal="aqua_jade", seed=17, title="2 BADE GRAH IN FAVOR", sub="SHANI + GURU SUPPORT 2027"),
    dict(kind="bars_reward", pal="jade_champagne", seed=23, title="MEHNAT KA BADA INAAM", sub="HARD WORK PAYS OFF IN 2027"),
    dict(kind="planet_hero", pal="aqua_jade", seed=29, title="SHANI IN 10TH HOUSE", sub="1 JAN – 2 JUN | PISCES", planet="shani", accent="#22D3EE", date_big="10TH HOUSE", line2="CAREER & DISCIPLINE", badge="JAN – MAY BUILD BASE"),
    dict(kind="kundli_2d", pal="aqua_jade", seed=37, title="CAREER HOUSE ACTIVE", sub="10TH BHAV · STEADY PRESSURE", planet="shani", abbr="Sa", house=10, hl=[10], side="CAREER\nFOUNDATION"),
    dict(kind="meters", pal="aqua_jade", seed=41, title="JAN – MAY OUTLOOK", sub="PRESSURE + BIG OPPORTUNITY", items=[("WORK PRESSURE", 84), ("SKILL GROWTH", 88), ("WEALTH SETUP", 80)]),
    dict(kind="planet_hero", pal="amber_bronze", seed=47, title="EXALTED GURU IN 2ND", sub="25 JAN – 26 JUN | CANCER", planet="guru", accent="#FBBF24", date_big="25 JAN – 26 JUN", line2="UCHCHA GURU · WEALTH & FAMILY", badge="FIRST GOLDEN WINDOW"),
    dict(kind="kundli_2d", pal="amber_bronze", seed=53, title="13 APRIL: GURU DIRECT", sub="2ND HOUSE · FULL POWER", planet="guru", abbr="Gu", house=2, hl=[2], side="2ND BHAV\nWEALTH"),
    dict(kind="coins_golden", pal="amber_bronze", seed=61, title="PAANCH GOLDEN MAHINE", sub="SAVINGS · INCOME · FAMILY"),
    dict(kind="grid_2x2", pal="amber_bronze", seed=67, title="FIRST GOLDEN TIME", sub="25 JAN – 26 JUN 2027", foot="BEST MARRIAGE & WEALTH PHASE", accent="#FBBF24", items=[
        ("SAVINGS", "GROWTH", "jar", "#FBBF24"),
        ("INCOME", "BOOST", "rupee", "#A3E635"),
        ("FAMILY", "HARMONY", "family", "#67E8F9"),
        ("MARRIAGE", "PROPOSALS", "ring", "#FDE047")]),
    dict(kind="hero_date", pal="jade_champagne", seed=71, title="SABSE BADI TAAREEKH", sub="SHANI TRANSIT ALERT", d1="3 JUN", d2="2027", d3="SHANI ENTERS 11TH HOUSE", accent="#A3E635", planet="shani"),
    dict(kind="kundli_2d", pal="jade_champagne", seed=79, title="SHANI IN 11TH HOUSE", sub="LAABH BHAV · ARIES", planet="shani", abbr="Sa", house=11, hl=[11], side="LAABH\nBHAV"),
    dict(kind="window_meters", pal="jade_champagne", seed=83, title="PEAK GAINS WINDOW", sub="3 JUN – 20 OCT 2027", d1="3 JUN – 20 OCT", d2="CAREER PAYOFF PHASE", items=[("PROMOTION", 90), ("SALARY HIKE", 88), ("INVEST GAINS", 85)]),
    dict(kind="tiles_bars", pal="jade_champagne", seed=89, title="CAREER PAYOFF 2027", sub="PROMOTION · HIKE · OLD GAINS"),
    dict(kind="timeline_h", pal="aqua_jade", seed=97, title="9 AUG: SHANI RETROGRADE", sub="20 OCT: RETURNS TO 10TH"),
    dict(kind="months", pal="jade_champagne", seed=101, title="PEAK WINDOW LOCKED", sub="BEST 11TH HOUSE MONTHS", active={5, 6, 7, 8, 9}, h1="JUN – OCT", h2="MAKE IT COUNT"),
    dict(kind="kundli_2d", pal="amber_bronze", seed=107, title="26 JUN: GURU IN 3RD", sub="LEO · EFFORT & MEDIA", planet="guru", abbr="Gu", house=3, hl=[3], side="3RD BHAV\nEFFORT"),
    dict(kind="tiles", pal="amber_bronze", seed=113, title="EFFORT & MEDIA REWARDS", sub="GURU 3RD HOUSE | 26 JUN – 26 NOV", foot="SELF-EFFORT WINS BIG", accent="#FBBF24", items=[
        ("EFFORT", "COURAGE & SKILL", "up", "#FBBF24"),
        ("MEDIA", "DIGITAL & VOICE", "media", "#67E8F9"),
        ("TRIPS", "SHORT JOURNEYS", "plane", "#A3E635")]),
    dict(kind="warning_hero", pal="crimson_slate", seed=127, title="GURU ASTA ALERT", sub="16 AUG – 15 SEP | COMBUST", planet="guru", h1="PAUSE LAUNCH", h2="16 AUG – 15 SEP", h3="AVOID BIG DEBUTS"),
    dict(kind="house_2d", pal="jade_champagne", seed=131, title="26 NOV: GURU IN 4TH", sub="VIRGO · HOME & PROPERTY"),
    dict(kind="kundli_2d", pal="jade_champagne", seed=137, title="HOME & WORK RELIEF", sub="4TH HOUSE · ASPECTS 10TH", planet="guru", abbr="Gu", house=4, hl=[4, 10], side="PROPERTY\n& PEACE"),
    dict(kind="rahu_ketu", pal="crimson_slate", seed=139, title="BADA RISK: ALL YEAR", sub="RAHU 8TH · KETU 2ND"),
    dict(kind="kundli_2d", pal="crimson_slate", seed=149, title="8TH – 2ND AXIS ACTIVE", sub="NO SECRET DEALS OR SHORTCUTS", planet="rahu", abbr="Ra", house=8, extra_planet=True, extra_house=2, extra_abbr="Ke", extra_p_kind="ketu", hl=[2, 8], side="STAY\nALERT"),
    dict(kind="tiles", pal="crimson_slate", seed=151, title="AVOID THESE 2 TRAPS", sub="RAHU–KETU RULE 2027", foot="CALM SPEECH & CLEAN MONEY", accent="#FB7185", items=[
        ("NO SHORTCUT", "SHARE MARKET RISK", "warn", "#FB7185"),
        ("CALM SPEECH", "NO HARSH WORDS", "chat", "#FDE68A"),
        ("VERIFY DEALS", "STAY TRANSPARENT", "doc", "#93C5FD")]),
    dict(kind="eclipse", pal="crimson_slate", seed=157, title="2 AUG: SURYA GRAHAN", sub="SOLAR ECLIPSE | 2ND HOUSE"),
    dict(kind="gem_hero", pal="aqua_jade", seed=163, title="BUDH RETROGRADE 2027", sub="YOUR RASHI LORD · 3 PHASES"),
    dict(kind="retro_cards", pal="aqua_jade", seed=167, title="RE-CHECK CONTRACTS", sub="BUDH VAKRI DATES 2027"),
    dict(kind="love_test", pal="crimson_slate", seed=173, title="LOVE LIFE CAUTION", sub="24 AUG – 8 OCT 2027"),
    dict(kind="not_breakup", pal="aqua_jade", seed=179, title="NOT A BREAKUP!", sub="ONLY A RELATIONSHIP TEST"),
    dict(kind="grid_2x2", pal="crimson_slate", seed=181, title="HEALTH FOCUS 2027", sub="DO NOT IGNORE EARLY SIGNS", foot="REST · HYDRATE · CHECKUPS", accent="#FB7185", items=[
        ("THROAT", "CARE", "throat", "#FB7185"),
        ("LUNGS", "BREATHING", "lungs", "#93C5FD"),
        ("TEETH", "HYGIENE", "tooth", "#FDE68A"),
        ("DIGESTION", "LIGHT DIET", "gut", "#F59E0B")]),
    dict(kind="diya_mantra", pal="amber_bronze", seed=191, title="WEDNESDAY UPAY", sub="LORD GANESHA MANTRA"),
    dict(kind="upay_pair", pal="amber_bronze", seed=193, title="BUDHVAAR OFFERING", sub="DURVA & GREEN MOONG", foot="EVERY WEDNESDAY", items=[
        ("DURVA GRASS", "OFFER TO GANESHA", "leaf", "#A3E635"),
        ("GREEN MOONG", "DONATE DAL", "bowl", "#FBBF24")]),
    dict(kind="seva", pal="amber_bronze", seed=197, title="SATURDAY UPAY", sub="COMPASSION & SERVICE"),
    dict(kind="roadmap_v", pal="jade_champagne", seed=199, title="MITHUN 2027 KEY DATES", sub="SAVE THIS ROADMAP"),
    dict(kind="finale", pal="aqua_jade", seed=211, title="MITHUN 2027", sub="ASLI REWARD KA SAAL"),
]

NAMES = [
    "Mithun 2027 Hook", "No Sade Sati Shield", "2 Big Planets", "Mehnat Ka Inaam",
    "Shani 10th Hero", "Career House Kundli", "Jan May Outlook", "Guru 2nd Exalted",
    "13 Apr Guru Direct", "Savings Income Coins", "First Golden Time", "3 June Big Date",
    "Shani 11th Kundli", "Peak Gains Meters", "Career Payoff Bars", "9 Aug Retro Timeline",
    "Jun Oct Peak Months", "26 Jun Guru 3rd", "Effort Media Trips", "Guru Asta Warning",
    "26 Nov Guru 4th", "Home Peace Kundli", "Rahu Ketu All Year", "8th 2nd Axis Kundli",
    "Avoid Traps", "2 Aug Solar Eclipse", "Budh Retro Gem", "3 Retro Windows",
    "Love Life Caution", "Not A Breakup", "Health Focus Grid", "Wednesday Mantra",
    "Durva Green Moong", "Saturday Seva", "Key Dates Roadmap", "Mithun 2027 Finale",
]
assert len(SLIDES) == len(NAMES) == 36

film = Film(preset="shorts", finish=MITHUN_2D_FINISH, fade_in=0.45, fade_out=0.65)


def progress_bar(ctx, T_now, fi):
    p = clamp(T_now / max(END, 0.1), 0.0, 1.0)
    rrect(ctx, 40, 26, W_ - 80, 6, 3)
    fill(ctx, "#FFFFFF", 0.20)
    if p > 0.005:
        rrect(ctx, 40, 26, (W_ - 80) * p, 6, 3)
        ctx.set_source(lin(40, 0, W_ - 40, 0, [(0, "#22D3EE", 0.98), (0.5, "#FDE047", 0.98), (1, "#A3E635", 0.98)]))
        ctx.fill()


film.overlay(progress_bar)

for i, cfg in enumerate(SLIDES):
    film.scene(B[i], B[i + 1], draw_slide(i, cfg), name=NAMES[i],
               trans=TRANS[i % len(TRANS)] if i else "cut", td=0.28)

film.voice("voice.mp3")
film.bed("cosmic", 0, END, 0.38).bed("tanpura", 0, END, 0.20)
film.bed("pulse", T[11].start, T[13].end, 0.13)
film.bed("pulse", T[15].start, T[16].end, 0.09)
film.bed("fire", T[17].start, T[17].end, 0.10)
for b in B[1:-1]:
    film.cue(max(b - 0.09, 0.0), "whoosh", dur=0.42, gain=0.38)
for idx, freq in [
    (1, 587), (7, 660), (8, 784), (11, 880), (13, 660),
    (15, 330), (20, 740), (22, 262), (25, 294), (29, 528),
    (31, 660), (34, 784), (35, 880),
]:
    film.cue(B[idx] + 0.15, "chime", freq=freq, gain=0.38)
film.cue(B[11] - 0.85, "riser", dur=0.85, gain=0.38)

if __name__ == "__main__":
    film.run()
