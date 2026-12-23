import sys
from math import cos, sin, pi
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(HERE))

from techcm import *
from techcm import astro as az
import obj3d as o3

# Mithun (Gemini) 2027 Rashifal — 36 slides, native 9:16 1080x1920, 99.78s trimmed voice.
# Signature Mithun Air/Mercury palettes (distinct from Mesha violet/blue & Vrishabh emerald/rose-gold).
# Combines 2D techcm vector astrology with ray-shaded 3D spheres & perspective 3D props (obj3d.py).
# Per user instruction: final disclaimer line omitted from audio, script, SRT, and finale slide.
T = Timing.load("timing.json")
END = T[-1].end + 0.50
W_, H_ = 1080, 1920

# Custom Mithun 2027 palettes — luminous peacock-aqua, royal amber-bronze, crimson-obsidian, jade-champagne
az.PALETTES["aqua_jade"] = dict(
    SKY_TOP="#03181D", SKY_MID="#06323C", SKY_LOW="#0B5560",
    NEB_A="#0891B2", NEB_B="#14B8A6", NEB_C="#F59E0B",
    GOLD="#FCD34D", GOLD_LT="#FEF08A", GOLD_DK="#B45309",
    ACCENT="#22D3EE", CYAN="#67E8F9", TEXT="#F0FDFA", MUTED="#99D5D9",
    GOOD="#34D399", WARN="#FB7185", CARD_BG="#05262E", CARD_LINE="#22D3EE",
)
az.PALETTES["amber_bronze"] = dict(
    SKY_TOP="#1A0E04", SKY_MID="#321C07", SKY_LOW="#4E2B0C",
    NEB_A="#D97706", NEB_B="#CA8A04", NEB_C="#0D9488",
    GOLD="#FBBF24", GOLD_LT="#FEF3C7", GOLD_DK="#92400E",
    ACCENT="#BEF264", CYAN="#67E8F9", TEXT="#FFFBEB", MUTED="#E7C99C",
    GOOD="#A3E635", WARN="#FB7185", CARD_BG="#261506", CARD_LINE="#FBBF24",
)
az.PALETTES["crimson_slate"] = dict(
    SKY_TOP="#12060B", SKY_MID="#250C15", SKY_LOW="#3C1421",
    NEB_A="#BE123C", NEB_B="#EA580C", NEB_C="#4F46E5",
    GOLD="#FDE68A", GOLD_LT="#FFFBEB", GOLD_DK="#A16207",
    ACCENT="#FB7185", CYAN="#93C5FD", TEXT="#FFF1F2", MUTED="#E2B4BE",
    GOOD="#34D399", WARN="#FB7185", CARD_BG="#1F0B12", CARD_LINE="#FB7185",
)
az.PALETTES["jade_champagne"] = dict(
    SKY_TOP="#041E1C", SKY_MID="#0A3A35", SKY_LOW="#115E55",
    NEB_A="#059669", NEB_B="#06B6D4", NEB_C="#EAB308",
    GOLD="#FDE047", GOLD_LT="#FEF9C3", GOLD_DK="#A16207",
    ACCENT="#A3E635", CYAN="#5EEAD4", TEXT="#ECFDF5", MUTED="#A7DDD2",
    GOOD="#A3E635", WARN="#FB7185", CARD_BG="#062B27", CARD_LINE="#FDE047",
)


def fr(i, f):
    return T[i].start + f * (T[i].end - T[i].start)


# 37 boundaries -> 36 crisp slides tightly pinned to timing.json (19 sentences)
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
    az.yantra_bg(ctx, W_ / 2, 980, 440, t, a=0.09, color=glow_color or az.ACCENT)
    # Floating luminous bokeh dust matching Mithun air-element energy
    for i in range(22):
        x = (i * 157.3 + t * (10 + (i % 5) * 4)) % W_
        y = (i * 211.7 + 46 * sin(t * 0.45 + i * 0.8)) % H_
        a = 0.08 + 0.14 * (0.5 + 0.5 * sin(t * 1.4 + i))
        r = 2.0 + (i % 4) * 1.3
        col = az.GOLD_LT if i % 3 == 0 else (az.CYAN if i % 2 == 0 else az.ACCENT)
        ctx.arc(x, y, r, 0, TAU)
        src(ctx, col, a)
        ctx.fill()


def banner(ctx, t, title, sub, color=None):
    az.transit_banner(ctx, title, sub, u=seg(t, 0.03, 0.65), color=color)


def big(ctx, s, y, size, color, u, x=W_ / 2, role="display"):
    if u > 0.01:
        text(ctx, s, x, y, size, color, role, align="center", bold=True, a=u, max_w=W_ - 76,
             shadow=("#000000", 3, 5, 0.55))


def pill(ctx, cx, cy, w, h, label, fg, bgc, border, u, sz=38):
    if u <= 0.01:
        return
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, h / 2)
    fill(ctx, bgc, 0.90 * u)
    stroke(ctx, border, 4)
    text(ctx, label, cx, cy + sz * 0.34, sz, fg, "cond", align="center", bold=True, a=u, max_w=w - 36)


def meters(ctx, t, items, x, y, w, step=195):
    for i, (lbl, val) in enumerate(items):
        az.bhagya_meter(ctx, x, y + i * step, w, lbl, val, t, u=seg(t, 0.30 + i * 0.15, 1.15 + i * 0.15))


def glyph(ctx, kind, cx, cy, s, col, u=1.0, a=1.0):
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s, s)
    lw = 5.5 / s
    src(ctx, col, a * u)
    ctx.set_line_width(lw)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if kind == "up":
        for i, h in enumerate((0.36, 0.62, 0.90)):
            x = -0.58 + i * 0.44
            rrect(ctx, x, 0.55 - h, 0.28, h, 0.06)
            src(ctx, col, a * u); ctx.fill()
        ctx.move_to(-0.56, -0.04); ctx.line_to(0.58, -0.78); ctx.stroke()
        ctx.move_to(0.20, -0.78); ctx.line_to(0.58, -0.78); ctx.line_to(0.58, -0.40); ctx.stroke()
    elif kind == "coin":
        ctx.arc(0, 0, 0.72, 0, TAU); ctx.stroke()
        ctx.arc(0, 0, 0.48, 0, TAU); ctx.stroke()
        text(ctx, "$", 0, 0.22, 0.72, col, "display", align="center", bold=True, a=a * u)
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
    elif kind == "shield":
        ctx.move_to(0, -0.82); ctx.line_to(0.66, -0.54); ctx.line_to(0.56, 0.28); ctx.line_to(0, 0.84)
        ctx.line_to(-0.56, 0.28); ctx.line_to(-0.66, -0.54); ctx.close_path(); ctx.stroke()
        ctx.move_to(-0.26, 0.0); ctx.line_to(-0.04, 0.24); ctx.line_to(0.32, -0.22); ctx.stroke()
    else:
        ctx.arc(0, 0, 0.62, 0, TAU); ctx.stroke()
    ctx.restore()


def card_grid_2x2(ctx, items, y0, u, t):
    w, h, gx, gy = 432, 390, 36, 36
    x0 = (W_ - (2 * w + gx)) / 2
    for i, (lbl, sub, kind, col) in enumerate(items):
        uu = seg(u, i * 0.10, i * 0.10 + 0.55)
        if uu <= 0.01:
            continue
        x = x0 + (i % 2) * (w + gx)
        y = y0 + (i // 2) * (h + gy) + (1.0 - ease_out(uu, 3)) * 34
        rrect(ctx, x, y, w, h, 30)
        fill(ctx, az.CARD_BG, 0.90 * uu)
        stroke(ctx, col, 4)
        glyph(ctx, kind, x + w / 2, y + 140, 86, col, uu)
        text(ctx, lbl, x + w / 2, y + 282, 42, az.TEXT, "cond", align="center", bold=True, a=uu, max_w=w - 36)
        text(ctx, sub, x + w / 2, y + 338, 28, col, "cond", align="center", bold=True, a=uu, max_w=w - 36)


def tile_row(ctx, y, w, h, label, sub, kind, col, u):
    if u <= 0.01:
        return
    x = (W_ - w) / 2
    yy = y + (1.0 - ease_out(u, 3)) * 30
    rrect(ctx, x, yy, w, h, 28)
    fill(ctx, az.CARD_BG, 0.90 * u)
    stroke(ctx, col, 4)
    glyph(ctx, kind, x + 128, yy + h / 2, min(h, 240) * 0.30, col, u)
    text(ctx, label, x + 250, yy + h * 0.45, 50, az.TEXT, "cond", align="left", bold=True, a=u, max_w=w - 290)
    text(ctx, sub, x + 250, yy + h * 0.72, 32, col, "cond", align="left", bold=True, a=u, max_w=w - 290)


def month_strip(ctx, y, u, active=None, warn=None):
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    if u <= 0.01:
        return
    active = set(active or ())
    warn = set(warn or ())
    w, gap = 142, 16
    x0 = (W_ - (6 * w + 5 * gap)) / 2
    for i, m in enumerate(months):
        uu = ease_out(seg(u, i * 0.03, i * 0.03 + 0.32), 3)
        x = x0 + (i % 6) * (w + gap)
        yy = y + (i // 6) * 124 + (1.0 - uu) * 24
        is_on = i in active
        is_w = i in warn
        bgc = "#FDE047" if is_on else ("#FB7185" if is_w else az.CARD_BG)
        fgc = "#05262E" if (is_on or is_w) else az.TEXT
        bdc = "#FEF9C3" if is_on else ("#FFF1F2" if is_w else az.CARD_LINE)
        rrect(ctx, x, yy, w, 96, 18)
        fill(ctx, bgc, uu * (0.95 if (is_on or is_w) else 0.85))
        stroke(ctx, bdc, 4 if (is_on or is_w) else 2)
        text(ctx, m, x + w / 2, yy + 60, 34, fgc, "display", align="center", bold=True, a=uu)


def draw_slide(idx, cfg):
    def fn(ctx, t, S):
        dur = max(S.dur, 0.1)
        bg(ctx, S.T, cfg["pal"], cfg["seed"], cfg.get("color"))
        banner(ctx, t, cfg["title"], cfg["sub"], cfg.get("color"))
        u1 = ease_out(seg(t, 0.16, 0.90), 3)
        u2 = ease_out(seg(t, 0.40, 1.15), 3)
        k = cfg["kind"]

        if k == "hero_wheel":
            o3.draw_armillary_3d(ctx, 540, 880, 415, S.T, u1, az.GOLD, az.CYAN)
            az.zodiac_wheel(ctx, 540, 880, 325, S.T, active="mithuna", rot_speed=0.06, u=u1)
            o3.draw_gemini_3d(ctx, 540, 880, 126, S.T, u2, az.GOLD, az.CYAN)
            pill(ctx, 540, 1475, 650, 92, "GEMINI · BUDH RULER · AIR SIGN", az.TEXT, az.CARD_BG, az.CYAN, u2, 34)

        elif k == "shield_good":
            o3.draw_armillary_3d(ctx, 540, 820, 370, S.T, u1 * 0.7, az.GOLD, az.GOOD)
            o3.draw_shield_3d(ctx, 540, 820, 210, S.T, u1, "#34D399")
            big(ctx, "NO SADE SATI", 1210, 88, az.GOLD_LT, u2)
            big(ctx, "NO DHAIYA", 1320, 88, "#34D399", u2)
            pill(ctx, 540, 1465, 560, 88, "100% RELIEF IN 2027", "#042F2E", "#A3E635", "#FEF9C3", u2, 34)

        elif k == "twin_planets":
            o3.draw_armillary_3d(ctx, 540, 920, 440, S.T, u1 * 0.55, az.GOLD, az.CYAN)
            o3.draw_planet_3d(ctx, "shani", 335, 840, 450, S.T, u1, bob=11)
            o3.draw_planet_3d(ctx, "guru", 745, 840, 390, S.T, u1, bob=-11)
            big(ctx, "SHANI", 1185, 54, "#93C5FD", u2, x=335, role="cond")
            big(ctx, "GURU", 1185, 54, az.GOLD_LT, u2, x=745, role="cond")
            big(ctx, "2 BIG PLANETS", 1365, 76, az.GOLD, u2)
            big(ctx, "ON YOUR SIDE", 1460, 50, az.TEXT, u2, role="cond")

        elif k == "bars_reward":
            o3.draw_bar_chart_3d(ctx, 180, 1230, 720, 620, [
                ("EFFORT", 0.58, "#22D3EE", "#0E7490"),
                ("LUCK", 0.78, "#FDE047", "#A16207"),
                ("REWARD", 0.98, "#A3E635", "#3F6212"),
            ], S.T, u1)
            for i, lbl in enumerate(("EFFORT", "GROWTH", "REWARD")):
                big(ctx, lbl, 1300, 38, az.TEXT, u2, x=280 + i * 260, role="cond")
            big(ctx, "INAAM KA SAAL", 1460, 72, az.GOLD_LT, u2)

        elif k == "planet_hero":
            p = cfg["planet"]
            o3.draw_armillary_3d(ctx, 540, 860, 415, S.T, u1 * 0.75, az.GOLD, cfg.get("accent", az.CYAN))
            sz = 640 if p == "shani" else 510
            o3.draw_planet_3d(ctx, p, 540, 860, sz, S.T, u1, bob=12)
            if cfg.get("date_big"):
                big(ctx, cfg["date_big"], 1300, 96, az.GOLD_LT, u2)
            if cfg.get("line2"):
                big(ctx, cfg["line2"], 1410, 48, az.TEXT, u2, role="cond")
            if cfg.get("badge"):
                pill(ctx, 540, 1515, 620, 84, cfg["badge"], "#05262E", cfg.get("accent", az.GOLD), "#FFFBEB", u2, 32)

        elif k == "kundli_3d":
            pl = {cfg["house"]: [cfg["abbr"]]}
            if cfg.get("extra_planet"):
                pl[cfg["extra_house"]] = [cfg["extra_abbr"]]
            az.yantra_bg(ctx, 540, 995, 365, S.T, a=0.13, color=cfg.get("accent", az.GOLD))
            az.kundli(ctx, 540, 995, 625, lagna="mithuna", planets=pl, u=u1,
                      highlight_houses=cfg["hl"], title="")
            big(ctx, "MITHUN LAGNA KUNDLI", 625, 36, az.GOLD_LT, u1, role="cond")
            if cfg.get("extra_p_kind"):
                o3.draw_planet_3d(ctx, cfg["extra_p_kind"], 340, 435, 175, S.T, u2, bob=-5)
                o3.draw_planet_3d(ctx, cfg["planet"], 740, 435, 175, S.T, u2, bob=5)
            else:
                o3.draw_planet_3d(ctx, cfg["planet"], 540, 435, 225 if cfg["planet"] == "shani" else 175, S.T, u2, bob=5)
            for j, line in enumerate(cfg["side"].split("\n")):
                big(ctx, line, 1435 + j * 80, 72, az.GOLD_LT, u2)

        elif k == "meters":
            meters(ctx, t, cfg["items"], 105, 580, 870, step=245)
            o3.draw_crystal_3d(ctx, 540, 1440, 95, S.T, u2, az.CYAN, az.GOLD_LT)

        elif k == "coins_golden":
            o3.draw_armillary_3d(ctx, 540, 820, 390, S.T, u1 * 0.65, az.GOLD, az.ACCENT)
            o3.draw_coins_3d(ctx, 355, 1020, 145, S.T, u1, count=4, accent="#FBBF24")
            o3.draw_coins_3d(ctx, 725, 1040, 145, S.T, u1, count=6, accent="#FDE047")
            big(ctx, "SAVINGS & INCOME", 1290, 74, az.GOLD_LT, u2)
            big(ctx, "5 GOLDEN MONTHS", 1390, 52, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1500, 560, 84, "25 JAN – 26 JUN 2027", "#261506", az.GOLD, "#FFFBEB", u2, 34)

        elif k == "grid_2x2":
            card_grid_2x2(ctx, cfg["items"], 430, seg(t, 0.14, 1.3), S.T)
            if cfg.get("foot"):
                pill(ctx, 540, 1465, 680, 86, cfg["foot"], az.TEXT, az.CARD_BG, cfg.get("accent", az.GOLD), u2, 34)

        elif k == "hero_date":
            o3.draw_armillary_3d(ctx, 540, 880, 420, S.T, u1 * 0.85, az.GOLD, az.ACCENT)
            rrect(ctx, 110, 560, 860, 600, 36)
            fill(ctx, az.CARD_BG, 0.88 * u1)
            stroke(ctx, cfg.get("accent", az.GOLD), 6)
            big(ctx, cfg["d1"], 815, 178, cfg.get("accent", az.GOLD), u1)
            big(ctx, cfg["d2"], 970, 104, az.TEXT, u2)
            big(ctx, cfg["d3"], 1085, 48, az.GOLD_LT, u2, role="cond")
            o3.draw_planet_3d(ctx, cfg.get("planet", "shani"), 540, 1425, 395, S.T, u2, bob=8)

        elif k == "window_meters":
            big(ctx, cfg["d1"], 535, 116, az.GOLD_LT, u1)
            big(ctx, cfg["d2"], 635, 48, az.TEXT, u2, role="cond")
            meters(ctx, t, cfg["items"], 105, 760, 870, step=220)
            pill(ctx, 540, 1495, 600, 84, "SHANI IN 11TH HOUSE", "#042F2E", "#A3E635", "#FEF9C3", u2, 34)

        elif k == "tiles_bars":
            o3.draw_bar_chart_3d(ctx, 170, 960, 740, 450, [
                ("PROMO", 0.72, "#22D3EE", "#0E7490"),
                ("HIKE", 0.88, "#FDE047", "#A16207"),
                ("GAINS", 1.00, "#A3E635", "#3F6212"),
            ], S.T, u1)
            for i, (lbl, col) in enumerate((("PROMOTION", "#22D3EE"), ("SALARY HIKE", "#FDE047"), ("INVEST GAINS", "#A3E635"))):
                pill(ctx, 540, 1105 + i * 126, 680, 96, lbl, "#042F2E", col, "#FFFBEB", seg(t, 0.35 + i * 0.14, 1.0 + i * 0.14), 40)

        elif k == "timeline_h":
            y = 920
            ctx.move_to(130, y); ctx.line_to(950, y)
            src(ctx, az.GOLD, 0.9 * u1); ctx.set_line_width(9); ctx.stroke()
            pts = [
                (165, "3 JUN", "11TH ENTRY", "#A3E635"),
                (540, "9 AUG", "RETROGRADE", "#FBBF24"),
                (915, "20 OCT", "BACK TO 10TH", "#FB7185"),
            ]
            for i, (x, d, l, c) in enumerate(pts):
                uu = ease_out(seg(t, 0.18 + i * 0.22, 0.85 + i * 0.22), 3)
                ctx.arc(x, y, 28, 0, TAU); src(ctx, c, uu); ctx.fill_preserve()
                src(ctx, "#FFFBEB", uu); ctx.set_line_width(5); ctx.stroke()
                big(ctx, d, y - 78, 54, c, uu, x=x)
                big(ctx, l, y + 78, 30, az.TEXT, uu, x=x, role="cond")
            o3.draw_planet_3d(ctx, "shani", 540, 560, 340, S.T, u1, bob=8)
            pill(ctx, 540, 1340, 740, 92, "PEAK GAINS: 3 JUN – 20 OCT", "#042F2E", az.GOLD, "#FFFBEB", u2, 34)

        elif k == "months":
            month_strip(ctx, 520, seg(t, 0.12, 1.15), active=cfg.get("active"), warn=cfg.get("warn"))
            big(ctx, cfg["h1"], 980, 94, az.GOLD_LT, u2)
            big(ctx, cfg["h2"], 1085, 50, az.TEXT, u2, role="cond")
            o3.draw_crystal_3d(ctx, 540, 1355, 110, S.T, u2, az.ACCENT, az.GOLD_LT)

        elif k == "tiles":
            for i, (lbl, sub, kind, col) in enumerate(cfg["items"]):
                tile_row(ctx, 410 + i * 315, 900, 275, lbl, sub, kind, col, seg(t, 0.16 + i * 0.14, 0.85 + i * 0.14))
            if cfg.get("foot"):
                pill(ctx, 540, 1475, 680, 84, cfg["foot"], az.TEXT, az.CARD_BG, cfg.get("accent", az.GOLD), u2, 32)

        elif k == "warning_hero":
            o3.draw_planet_3d(ctx, cfg["planet"], 540, 680, 360, S.T, u1, bob=8)
            rrect(ctx, 110, 940, 860, 420, 32)
            fill(ctx, az.CARD_BG, 0.92 * u1)
            stroke(ctx, "#FB7185", 5)
            big(ctx, cfg["h1"], 1090, 90, "#FB7185", u2)
            big(ctx, cfg["h2"], 1200, 54, az.TEXT, u2, role="cond")
            big(ctx, cfg["h3"], 1285, 42, az.GOLD_LT, u2, role="cond")

        elif k == "house_3d":
            o3.draw_armillary_3d(ctx, 540, 860, 410, S.T, u1 * 0.55, az.GOLD, az.CYAN)
            o3.draw_house_3d(ctx, 540, 830, 260, S.T, u1, az.GOLD, az.CYAN)
            big(ctx, "26 NOV 2027", 1255, 92, az.GOLD_LT, u2)
            big(ctx, "HOME & PROPERTY YOG", 1360, 52, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1495, 580, 84, "GURU IN 4TH · VIRGO", "#042F2E", "#A3E635", "#FEF9C3", u2, 34)

        elif k == "rahu_ketu":
            o3.draw_armillary_3d(ctx, 540, 890, 425, S.T, u1 * 0.5, "#FB7185", "#F59E0B")
            o3.draw_planet_3d(ctx, "rahu", 315, 840, 380, S.T, u1, bob=10)
            o3.draw_planet_3d(ctx, "ketu", 765, 840, 380, S.T, u1, bob=-10)
            big(ctx, "RAHU · 8TH", 1165, 50, "#FB7185", u2, x=315, role="cond")
            big(ctx, "KETU · 2ND", 1165, 50, "#F59E0B", u2, x=765, role="cond")
            big(ctx, "ALL YEAR CAUTION", 1370, 74, az.GOLD_LT, u2)
            big(ctx, "CAPRICORN & CANCER AXIS", 1465, 42, az.TEXT, u2, role="cond")

        elif k == "eclipse":
            o3.draw_eclipse_3d(ctx, 540, 855, 225, t, dur, u1)
            big(ctx, "2 AUGUST 2027", 1270, 92, az.GOLD_LT, u2)
            big(ctx, "SURYA GRAHAN · 2ND HOUSE", 1370, 46, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1495, 680, 86, "HOLD BIG MONEY DEALS", "#1F0B12", "#FB7185", "#FFFBEB", u2, 34)

        elif k == "crystal_hero":
            o3.draw_armillary_3d(ctx, 540, 830, 395, S.T, u1 * 0.85, az.GOLD, az.CYAN)
            o3.draw_crystal_3d(ctx, 540, 830, 195, S.T, u1, "#22D3EE", "#FEF08A")
            big(ctx, "BUDH RETROGRADE", 1245, 78, az.GOLD_LT, u2)
            big(ctx, "RASHI LORD · 3 WINDOWS", 1345, 48, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1485, 620, 84, "FEB · JUN · OCT 2027", "#05262E", az.CYAN, "#FFFBEB", u2, 34)

        elif k == "retro_cards":
            rows = [
                ("PHASE 1", "9 FEB – 3 MAR", "#22D3EE"),
                ("PHASE 2", "10 JUN – 5 JUL", "#FCD34D"),
                ("PHASE 3", "7 – 28 OCT", "#FB7185"),
            ]
            for i, (p, d, c) in enumerate(rows):
                uu = ease_out(seg(t, 0.14 + i * 0.15, 0.82 + i * 0.15), 3)
                y = 435 + i * 310
                rrect(ctx, 100, y, 880, 255, 28)
                fill(ctx, az.CARD_BG, 0.90 * uu)
                stroke(ctx, c, 5)
                text(ctx, p, 165, y + 102, 38, c, "cond", align="left", bold=True, a=uu)
                text(ctx, d, 165, y + 188, 66, az.TEXT, "display", align="left", bold=True, a=uu, max_w=750)
            pill(ctx, 540, 1470, 700, 88, "RE-CHECK CONTRACTS & DOCS", "#05262E", az.GOLD, "#FFFBEB", u2, 32)

        elif k == "love_test":
            o3.draw_heart_3d(ctx, 540, 795, 195, S.T, u1, "#FB7185")
            o3.draw_planet_3d(ctx, "mangal", 225, 1045, 200, S.T, u2, bob=6)
            o3.draw_planet_3d(ctx, "shani", 855, 1045, 240, S.T, u2, bob=-6)
            big(ctx, "24 AUG – 8 OCT", 1255, 86, az.GOLD_LT, u2)
            big(ctx, "AVOID EGO & ARGUMENTS", 1360, 48, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1495, 650, 84, "MARS–SHANI OPPOSITION", "#1F0B12", "#FB7185", "#FFFBEB", u2, 32)

        elif k == "not_breakup":
            o3.draw_shield_3d(ctx, 540, 805, 190, S.T, u1, "#22D3EE")
            big(ctx, "NOT A BREAKUP", 1185, 88, "#A3E635", u2)
            big(ctx, "JUST A TEST OF PATIENCE", 1285, 48, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1455, 680, 88, "STRONG BONDS GROW DEEPER", "#05262E", az.GOLD, "#FFFBEB", u2, 32)

        elif k == "diya_mantra":
            o3.draw_diya_3d(ctx, 540, 760, 190, S.T, u1)
            rrect(ctx, 90, 1030, 900, 340, 32)
            fill(ctx, az.CARD_BG, 0.90 * u2)
            stroke(ctx, az.GOLD, 5)
            big(ctx, "OM GAM GANAPATAYE", 1165, 68, az.GOLD_LT, u2)
            big(ctx, "NAMAH", 1265, 82, "#BEF264", u2)
            pill(ctx, 540, 1490, 580, 86, "EVERY WEDNESDAY", "#261506", az.GOLD, "#FFFBEB", u2, 36)

        elif k == "upay_pair":
            card_grid_2x2(ctx, cfg["items"], 560, seg(t, 0.14, 1.1), S.T) if len(cfg["items"]) == 4 else None
            if len(cfg["items"]) == 2:
                for i, (lbl, sub, kind, col) in enumerate(cfg["items"]):
                    tile_row(ctx, 490 + i * 380, 900, 320, lbl, sub, kind, col, seg(t, 0.16 + i * 0.18, 0.85 + i * 0.18))
            pill(ctx, 540, 1420, 620, 86, cfg["foot"], "#261506", az.GOLD, "#FFFBEB", u2, 34)

        elif k == "seva":
            o3.draw_diya_3d(ctx, 540, 775, 195, S.T, u1)
            big(ctx, "FEED THE NEEDY", 1190, 84, az.GOLD_LT, u2)
            big(ctx, "EVERY SATURDAY", 1295, 56, "#BEF264", u2, role="cond")
            pill(ctx, 540, 1475, 620, 84, "SHANIVAAR SEVA UPAY", "#261506", "#FBBF24", "#FFFBEB", u2, 34)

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
            src(ctx, az.GOLD, 0.88 * u1); ctx.set_line_width(7); ctx.stroke()
            for i, (d, lbl, col) in enumerate(dates):
                uu = ease_out(seg(t, 0.12 + i * 0.10, 0.72 + i * 0.10), 3)
                y = 445 + i * 240
                ctx.arc(x, y, 22, 0, TAU); src(ctx, col, uu); ctx.fill_preserve()
                src(ctx, "#FFFBEB", uu); ctx.set_line_width(4); ctx.stroke()
                text(ctx, d, 310, y + 6, 62, col, "display", align="left", bold=True, a=uu)
                text(ctx, lbl, 310, y + 64, 34, az.TEXT, "cond", align="left", bold=True, a=uu, max_w=680)
            pill(ctx, 540, 1555, 580, 76, "SCREENSHOT & SAVE", "#042F2E", az.GOLD, "#FFFBEB", u2, 32)

        elif k == "finale":
            o3.draw_armillary_3d(ctx, 540, 845, 405, S.T, u1, az.GOLD, az.CYAN)
            az.zodiac_wheel(ctx, 540, 845, 320, S.T, active="mithuna", rot_speed=-0.045, u=u1)
            o3.draw_gemini_3d(ctx, 540, 845, 126, S.T, u2, az.GOLD, az.CYAN)
            big(ctx, "MITHUN 2027", 1415, 92, az.GOLD_LT, u2)
            big(ctx, "MEHNAT KA ASLI REWARD", 1510, 48, az.TEXT, u2, role="cond")
            # Intentionally NO disclaimer line per user request for this film.

    return fn


SLIDES = [
    dict(kind="hero_wheel", pal="aqua_jade", seed=3, title="MITHUN 2027 RASHIFAL", sub="GEMINI | TWINS | AIR SIGN"),
    dict(kind="shield_good", pal="jade_champagne", seed=11, title="SABSE PEHLE KHUSHKHABRI", sub="NO SADE SATI · NO DHAIYA"),
    dict(kind="twin_planets", pal="aqua_jade", seed=17, title="2 BADE GRAH IN FAVOR", sub="SHANI + GURU SUPPORT 2027"),
    dict(kind="bars_reward", pal="jade_champagne", seed=23, title="MEHNAT KA BADA INAAM", sub="HARD WORK PAYS OFF IN 2027"),
    dict(kind="planet_hero", pal="aqua_jade", seed=29, title="SHANI IN 10TH HOUSE", sub="1 JAN – 2 JUN | PISCES", planet="shani", accent="#22D3EE", date_big="10TH HOUSE", line2="CAREER & DISCIPLINE", badge="JAN – MAY BUILD BASE"),
    dict(kind="kundli_3d", pal="aqua_jade", seed=37, title="CAREER HOUSE ACTIVE", sub="10TH BHAV · STEADY PRESSURE", planet="shani", abbr="Sa", house=10, hl=[10], side="CAREER\nFOUNDATION"),
    dict(kind="meters", pal="aqua_jade", seed=41, title="JAN – MAY OUTLOOK", sub="PRESSURE + BIG OPPORTUNITY", items=[("WORK PRESSURE", 84), ("SKILL GROWTH", 88), ("WEALTH SETUP", 80)]),
    dict(kind="planet_hero", pal="amber_bronze", seed=47, title="EXALTED GURU IN 2ND", sub="25 JAN – 26 JUN | CANCER", planet="guru", accent="#FBBF24", date_big="25 JAN – 26 JUN", line2="UCHCHA GURU · WEALTH & FAMILY", badge="FIRST GOLDEN WINDOW"),
    dict(kind="kundli_3d", pal="amber_bronze", seed=53, title="13 APRIL: GURU DIRECT", sub="2ND HOUSE · FULL POWER", planet="guru", abbr="Gu", house=2, hl=[2], side="2ND BHAV\nWEALTH"),
    dict(kind="coins_golden", pal="amber_bronze", seed=61, title="PAANCH GOLDEN MAHINE", sub="SAVINGS · INCOME · FAMILY"),
    dict(kind="grid_2x2", pal="amber_bronze", seed=67, title="FIRST GOLDEN TIME", sub="25 JAN – 26 JUN 2027", foot="BEST MARRIAGE & WEALTH PHASE", accent="#FBBF24", items=[
        ("SAVINGS", "GROWTH", "jar", "#FBBF24"),
        ("INCOME", "BOOST", "rupee", "#A3E635"),
        ("FAMILY", "HARMONY", "family", "#67E8F9"),
        ("MARRIAGE", "PROPOSALS", "ring", "#FDE047")]),
    dict(kind="hero_date", pal="jade_champagne", seed=71, title="SABSE BADI TAAREEKH", sub="SHANI TRANSIT ALERT", d1="3 JUN", d2="2027", d3="SHANI ENTERS 11TH HOUSE", accent="#A3E635", planet="shani"),
    dict(kind="kundli_3d", pal="jade_champagne", seed=79, title="SHANI IN 11TH HOUSE", sub="LAABH BHAV · ARIES", planet="shani", abbr="Sa", house=11, hl=[11], side="LAABH\nBHAV"),
    dict(kind="window_meters", pal="jade_champagne", seed=83, title="PEAK GAINS WINDOW", sub="3 JUN – 20 OCT 2027", d1="3 JUN – 20 OCT", d2="CAREER PAYOFF PHASE", items=[("PROMOTION", 90), ("SALARY HIKE", 88), ("INVEST GAINS", 85)]),
    dict(kind="tiles_bars", pal="jade_champagne", seed=89, title="CAREER PAYOFF 2027", sub="PROMOTION · HIKE · OLD GAINS"),
    dict(kind="timeline_h", pal="aqua_jade", seed=97, title="9 AUG: SHANI RETROGRADE", sub="20 OCT: RETURNS TO 10TH"),
    dict(kind="months", pal="jade_champagne", seed=101, title="PEAK WINDOW LOCKED", sub="BEST 11TH HOUSE MONTHS", active={5, 6, 7, 8, 9}, h1="JUN – OCT", h2="MAKE IT COUNT"),
    dict(kind="kundli_3d", pal="amber_bronze", seed=107, title="26 JUN: GURU IN 3RD", sub="LEO · EFFORT & MEDIA", planet="guru", abbr="Gu", house=3, hl=[3], side="3RD BHAV\nEFFORT"),
    dict(kind="tiles", pal="amber_bronze", seed=113, title="EFFORT & MEDIA REWARDS", sub="GURU 3RD HOUSE | 26 JUN – 26 NOV", foot="SELF-EFFORT WINS BIG", accent="#FBBF24", items=[
        ("EFFORT", "COURAGE & SKILL", "up", "#FBBF24"),
        ("MEDIA", "DIGITAL & VOICE", "media", "#67E8F9"),
        ("TRIPS", "SHORT JOURNEYS", "plane", "#A3E635")]),
    dict(kind="warning_hero", pal="crimson_slate", seed=127, title="GURU ASTA ALERT", sub="16 AUG – 15 SEP | COMBUST", planet="guru", h1="PAUSE LAUNCH", h2="16 AUG – 15 SEP", h3="AVOID BIG DEBUTS"),
    dict(kind="house_3d", pal="jade_champagne", seed=131, title="26 NOV: GURU IN 4TH", sub="VIRGO · HOME & PROPERTY"),
    dict(kind="kundli_3d", pal="jade_champagne", seed=137, title="HOME & WORK RELIEF", sub="4TH HOUSE · ASPECTS 10TH", planet="guru", abbr="Gu", house=4, hl=[4, 10], side="PROPERTY\n& PEACE"),
    dict(kind="rahu_ketu", pal="crimson_slate", seed=139, title="BADA RISK: ALL YEAR", sub="RAHU 8TH · KETU 2ND"),
    dict(kind="kundli_3d", pal="crimson_slate", seed=149, title="8TH – 2ND AXIS ACTIVE", sub="NO SECRET DEALS OR SHORTCUTS", planet="rahu", abbr="Ra", house=8, extra_planet=True, extra_house=2, extra_abbr="Ke", extra_p_kind="ketu", hl=[2, 8], side="STAY\nALERT"),
    dict(kind="tiles", pal="crimson_slate", seed=151, title="AVOID THESE 2 TRAPS", sub="RAHU–KETU RULE 2027", foot="CALM SPEECH & CLEAN MONEY", accent="#FB7185", items=[
        ("NO SHORTCUT", "SHARE MARKET RISK", "warn", "#FB7185"),
        ("CALM SPEECH", "NO HARSH WORDS", "chat", "#FDE68A"),
        ("VERIFY DEALS", "STAY TRANSPARENT", "doc", "#93C5FD")]),
    dict(kind="eclipse", pal="crimson_slate", seed=157, title="2 AUG: SURYA GRAHAN", sub="SOLAR ECLIPSE | 2ND HOUSE"),
    dict(kind="crystal_hero", pal="aqua_jade", seed=163, title="BUDH RETROGRADE 2027", sub="YOUR RASHI LORD · 3 PHASES"),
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
    "Avoid Traps", "2 Aug Solar Eclipse", "Budh Retro Crystal", "3 Retro Windows",
    "Love Life Caution", "Not A Breakup", "Health Focus Grid", "Wednesday Mantra",
    "Durva Green Moong", "Saturday Seva", "Key Dates Roadmap", "Mithun 2027 Finale",
]
assert len(SLIDES) == len(NAMES) == 36

film = Film(preset="shorts", finish="vibrant_astro", fade_in=0.45, fade_out=0.65)


def progress_bar(ctx, T_now, fi):
    p = clamp(T_now / max(END, 0.1), 0.0, 1.0)
    rrect(ctx, 40, 26, W_ - 80, 6, 3)
    fill(ctx, "#FFFFFF", 0.18)
    if p > 0.005:
        pw = (W_ - 80) * p
        rrect(ctx, 40, 26, pw, 6, 3)
        ctx.set_source(lin(40, 0, W_ - 40, 0, [(0, "#22D3EE", 0.95), (0.5, "#FDE047", 0.95), (1, "#A3E635", 0.95)]))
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
