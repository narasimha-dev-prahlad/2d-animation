import sys
from math import cos, sin, pi
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL / "scripts"))

from techcm import *
from techcm import astro as az, astro_2d as a2

# Karka (Cancer) 2027 Rashifal — 26 slides, native 9:16 1080x1920, Roman Hinglish + Hindi voice (Maahir).
# crisp_astro finish (bloom=0) keeps text razor sharp; Cancer palettes: moon_tide, pearl_gold, storm_plum, sea_emerald.
# High-retention structure: emotional mirror hook, Aug 2 open loop, DO & DON'T cards, key dates in Hinglish.
T = Timing.load("timing.json")
END = T[-1].end + 0.55
W_, H_ = 1080, 1920

az.PALETTES["moon_tide"] = dict(
    SKY_TOP="#03101F", SKY_MID="#062338", SKY_LOW="#0B3A55",
    NEB_A="#0EA5E9", NEB_B="#14B8A6", NEB_C="#6366F1",
    GOLD="#FDE68A", GOLD_LT="#FFFBEB", GOLD_DK="#B45309",
    ACCENT="#7DD3FC", CYAN="#A5F3FC", TEXT="#F0F9FF", MUTED="#A7C7D9",
    GOOD="#34D399", WARN="#FB7185", CARD_BG="#052030", CARD_LINE="#7DD3FC",
)
az.PALETTES["pearl_gold"] = dict(
    SKY_TOP="#1A0E04", SKY_MID="#321C07", SKY_LOW="#4E2B0C",
    NEB_A="#D97706", NEB_B="#CA8A04", NEB_C="#0D9488",
    GOLD="#FBBF24", GOLD_LT="#FEF3C7", GOLD_DK="#92400E",
    ACCENT="#7DD3FC", CYAN="#67E8F9", TEXT="#FFFBEB", MUTED="#E7C99C",
    GOOD="#A3E635", WARN="#FB7185", CARD_BG="#261506", CARD_LINE="#FBBF24",
)
az.PALETTES["storm_plum"] = dict(
    SKY_TOP="#12060B", SKY_MID="#250C15", SKY_LOW="#3C1421",
    NEB_A="#BE123C", NEB_B="#EA580C", NEB_C="#4F46E5",
    GOLD="#FDE68A", GOLD_LT="#FFFBEB", GOLD_DK="#A16207",
    ACCENT="#FB7185", CYAN="#93C5FD", TEXT="#FFF1F2", MUTED="#E2B4BE",
    GOOD="#34D399", WARN="#FB7185", CARD_BG="#1F0B12", CARD_LINE="#FB7185",
)
az.PALETTES["sea_emerald"] = dict(
    SKY_TOP="#041A18", SKY_MID="#08322E", SKY_LOW="#0E4F48",
    NEB_A="#059669", NEB_B="#06B6D4", NEB_C="#EAB308",
    GOLD="#FDE047", GOLD_LT="#FEF9C3", GOLD_DK="#A16207",
    ACCENT="#5EEAD4", CYAN="#99F6E4", TEXT="#ECFDF5", MUTED="#A7DDD2",
    GOOD="#A3E635", WARN="#FB7185", CARD_BG="#062B27", CARD_LINE="#FDE047",
)


def fr(i, f):
    return T[i].start + f * (T[i].end - T[i].start)


# 27 boundaries -> 26 slides pinned to real RMS-verified timing.json (31 sentences, 133.07 s voice)
B = [
    0.0,
    T[2].start, T[3].start, T[5].start, T[6].start, T[7].start, T[8].start,
    T[9].start, T[10].start, T[11].start, T[12].start, T[13].start, T[15].start,
    T[16].start, T[17].start, T[18].start, T[20].start, T[21].start, T[22].start,
    T[23].start, T[25].start, fr(26, 0.27), fr(26, 0.61), T[27].start, T[29].start,
    T[30].start, END,
]
assert len(B) == 27, len(B)

TRANS = ["fade", "whip", "zoom", "iris", "fade", "wipe", "push", "fade"]


def bg(ctx, t, pal, seed, glow_color=None):
    az.set_palette(pal)
    az.cosmos(ctx, t, pal=pal, seed=seed)
    az.yantra_bg(ctx, W_ / 2, 1000, 430, t, a=0.09, color=glow_color or az.ACCENT)
    for i in range(20):
        x = (i * 163.7 + t * (9 + (i % 5) * 3)) % W_
        y = (i * 199.3 + 42 * sin(t * 0.45 + i * 0.8)) % H_
        a = 0.08 + 0.13 * (0.5 + 0.5 * sin(t * 1.4 + i))
        r = 2.0 + (i % 4) * 1.2
        col = az.GOLD_LT if i % 3 == 0 else (az.CYAN if i % 2 == 0 else az.ACCENT)
        ctx.arc(x, y, r, 0, TAU)
        src(ctx, col, a)
        ctx.fill()


def banner(ctx, t, title, sub, color=None):
    az.transit_banner(ctx, title, sub, u=seg(t, 0.04, 0.80), color=color)


def big(ctx, s, y, size, color, u, x=W_ / 2, role="display"):
    if u > 0.01:
        text(ctx, s, x, y, size, color, role, align="center", bold=True, a=u, max_w=W_ - 76,
             shadow=("#000000", 3, 5, 0.55))


def pill(ctx, cx, cy, w, h, label, fg, bgc, border, u, sz=38):
    if u <= 0.01:
        return
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, h / 2)
    fill(ctx, bgc, 0.90 * u, keep=True)
    stroke(ctx, border, 4, u)
    text(ctx, label, cx, cy + sz * 0.34, sz, fg, "cond", align="center", bold=True, a=u, max_w=w - 36)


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
    elif kind == "rupee":
        ctx.arc(0, 0, 0.72, 0, TAU); ctx.stroke()
        ctx.move_to(-0.28, -0.32); ctx.line_to(0.28, -0.32); ctx.stroke()
        ctx.move_to(-0.28, -0.08); ctx.line_to(0.28, -0.08); ctx.stroke()
        ctx.move_to(-0.08, -0.32); ctx.arc(-0.04, -0.10, 0.22, -pi / 2, pi / 2); ctx.stroke()
        ctx.move_to(-0.22, 0.08); ctx.line_to(0.24, 0.44); ctx.stroke()
    elif kind == "jar":
        rrect(ctx, -0.52, -0.28, 1.04, 0.96, 0.16); ctx.stroke()
        rrect(ctx, -0.40, -0.48, 0.80, 0.18, 0.08); ctx.stroke()
        ctx.arc(0, 0.18, 0.24, 0, TAU); ctx.stroke()
    elif kind == "family":
        for ox, sy, rr in ((-0.44, 0.0, 0.20), (0.44, 0.0, 0.20), (0.0, 0.22, 0.16)):
            ctx.arc(ox, -0.34 + sy, rr, 0, TAU); ctx.stroke()
            ctx.arc(ox, 0.36 + sy * 0.5, rr * 1.45, pi, 2 * pi); ctx.stroke()
    elif kind == "person":
        ctx.arc(0, -0.30, 0.30, 0, TAU); ctx.stroke()
        ctx.arc(0, 0.55, 0.62, pi, 2 * pi); ctx.stroke()
    elif kind == "ring":
        ctx.arc(-0.28, 0.05, 0.42, 0, TAU); ctx.stroke()
        ctx.arc(0.28, 0.05, 0.42, 0, TAU); ctx.stroke()
        ctx.move_to(0, -0.32); ctx.line_to(0.14, -0.56); ctx.line_to(0, -0.76); ctx.line_to(-0.14, -0.56); ctx.close_path(); ctx.fill()
    elif kind == "leaf":
        ctx.move_to(0, 0.76); ctx.curve_to(-0.62, 0.22, -0.52, -0.56, 0, -0.78)
        ctx.curve_to(0.52, -0.56, 0.62, 0.22, 0, 0.76); ctx.stroke()
        ctx.move_to(0, 0.62); ctx.line_to(0, -0.62); ctx.stroke()
        ctx.move_to(0, 0.18); ctx.line_to(-0.26, -0.08); ctx.stroke()
        ctx.move_to(0, -0.08); ctx.line_to(0.26, -0.34); ctx.stroke()
    elif kind == "doc":
        rrect(ctx, -0.56, -0.74, 1.12, 1.48, 0.12); ctx.stroke()
        for yy in (-0.34, -0.06, 0.22, 0.48):
            ctx.move_to(-0.34, yy); ctx.line_to(0.34, yy); ctx.stroke()
    elif kind == "chat":
        rrect(ctx, -0.76, -0.52, 1.52, 0.94, 0.24); ctx.stroke()
        ctx.move_to(-0.28, 0.42); ctx.line_to(-0.46, 0.74); ctx.line_to(0.04, 0.42); ctx.stroke()
        ctx.move_to(-0.38, -0.14); ctx.line_to(0.38, 0.14); ctx.stroke()
        ctx.move_to(0.38, -0.14); ctx.line_to(-0.38, 0.14); ctx.stroke()
    elif kind == "warn":
        ctx.move_to(0, -0.76); ctx.line_to(0.76, 0.64); ctx.line_to(-0.76, 0.64); ctx.close_path(); ctx.stroke()
        ctx.move_to(0, -0.26); ctx.line_to(0, 0.20); ctx.stroke()
        ctx.arc(0, 0.42, 0.08, 0, TAU); ctx.fill()
    elif kind == "shield":
        ctx.move_to(0, -0.82); ctx.line_to(0.66, -0.54); ctx.line_to(0.56, 0.28); ctx.line_to(0, 0.84)
        ctx.line_to(-0.56, 0.28); ctx.line_to(-0.66, -0.54); ctx.close_path(); ctx.stroke()
        ctx.move_to(-0.26, 0.0); ctx.line_to(-0.04, 0.24); ctx.line_to(0.32, -0.22); ctx.stroke()
    elif kind == "check":
        ctx.arc(0, 0, 0.78, 0, TAU); ctx.stroke()
        ctx.move_to(-0.34, 0.02); ctx.line_to(-0.06, 0.30); ctx.line_to(0.38, -0.28); ctx.stroke()
    elif kind == "cross":
        ctx.arc(0, 0, 0.78, 0, TAU); ctx.stroke()
        ctx.move_to(-0.32, -0.32); ctx.line_to(0.32, 0.32); ctx.stroke()
        ctx.move_to(0.32, -0.32); ctx.line_to(-0.32, 0.32); ctx.stroke()
    elif kind == "drop":
        ctx.move_to(0, -0.84)
        ctx.curve_to(0.10, -0.52, 0.62, 0.02, 0.62, 0.36)
        ctx.curve_to(0.62, 0.72, 0.30, 0.92, 0, 0.92)
        ctx.curve_to(-0.30, 0.92, -0.62, 0.72, -0.62, 0.36)
        ctx.curve_to(-0.62, 0.02, -0.10, -0.52, 0, -0.84)
        ctx.close_path(); ctx.stroke()
        ctx.arc(-0.18, 0.34, 0.14, 0, TAU); ctx.stroke()
    elif kind == "moon":
        ctx.arc(-0.08, 0, 0.74, 0.62, 5.66); ctx.stroke()
        ctx.arc(0.20, -0.08, 0.56, 2.25, 4.05); ctx.stroke()
    elif kind == "heart":
        ctx.move_to(0, 0.72)
        ctx.curve_to(-0.95, 0.05, -0.62, -0.72, 0, -0.22)
        ctx.curve_to(0.62, -0.72, 0.95, 0.05, 0, 0.72)
        ctx.stroke()
    elif kind == "home":
        ctx.move_to(-0.82, 0.05); ctx.line_to(0, -0.78); ctx.line_to(0.82, 0.05); ctx.stroke()
        rrect(ctx, -0.60, 0.05, 1.20, 0.72, 0.08); ctx.stroke()
        rrect(ctx, -0.12, 0.32, 0.24, 0.45, 0.04); ctx.stroke()
    elif kind == "book":
        rrect(ctx, -0.78, -0.48, 0.72, 0.96, 0.08); ctx.stroke()
        rrect(ctx, 0.06, -0.48, 0.72, 0.96, 0.08); ctx.stroke()
        for y in (-0.22, 0.02, 0.26):
            ctx.move_to(-0.62, y); ctx.line_to(-0.22, y); ctx.stroke()
            ctx.move_to(0.22, y); ctx.line_to(0.62, y); ctx.stroke()
    elif kind == "spark":
        for i in range(8):
            ang = i * TAU / 8
            r1 = 0.16 if i % 2 == 0 else 0.20
            r2 = 0.80 if i % 2 == 0 else 0.42
            ctx.move_to(cos(ang) * r1, sin(ang) * r1)
            ctx.line_to(cos(ang) * r2, sin(ang) * r2)
        ctx.stroke()
        ctx.arc(0, 0, 0.14, 0, TAU); ctx.fill()
    elif kind == "lotus":
        for ang in (-0.9, -0.45, 0, 0.45, 0.9):
            ctx.save(); ctx.rotate(ang); ell(ctx, 0, -0.38, 0.20, 0.50); ctx.stroke(); ctx.restore()
        ctx.arc(0, 0.22, 0.42, 0.15, pi - 0.15); ctx.stroke()
    elif kind == "refresh":
        ctx.arc(0, 0, 0.66, -0.4, 4.6); ctx.stroke()
        ctx.move_to(0.50, -0.62); ctx.line_to(0.56, -0.16); ctx.line_to(0.10, -0.26); ctx.stroke()
        ctx.arc(0, 0, 0.22, 0, TAU); ctx.fill()
    elif kind == "mala":
        for i in range(18):
            ang = i * TAU / 18 - pi / 2
            ctx.arc(cos(ang) * 0.62, sin(ang) * 0.62 - 0.06, 0.09, 0, TAU)
            src(ctx, col, a * u); ctx.fill()
        ctx.move_to(0, 0.56); ctx.line_to(0, 0.86); ctx.stroke()
        ctx.move_to(-0.12, 0.84); ctx.line_to(0.12, 0.84); ctx.stroke()
    elif kind == "lingam":
        ell(ctx, 0, 0.62, 0.80, 0.18); ctx.stroke()
        ctx.move_to(-0.36, 0.60)
        ctx.curve_to(-0.36, 0.05, -0.28, -0.54, 0, -0.66)
        ctx.curve_to(0.28, -0.54, 0.36, 0.05, 0.36, 0.60)
        ctx.close_path(); ctx.stroke()
        ctx.move_to(0.32, -1.04)
        ctx.curve_to(0.24, -0.92, 0.08, -0.84, 0.04, -0.72)
        ctx.stroke()
        ctx.move_to(-0.32, -1.04)
        ctx.curve_to(-0.24, -0.92, -0.08, -0.84, -0.04, -0.72)
        ctx.stroke()
        for dx, dy, rr in ((-0.48, -0.80, 0.055), (0.48, -0.74, 0.055), (-0.36, -0.50, 0.045)):
            ctx.arc(dx, dy, rr, 0, TAU)
            src(ctx, col, a * u)
            ctx.fill()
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
        fill(ctx, az.CARD_BG, 0.90 * uu, keep=True)
        stroke(ctx, col, 4, uu)
        glyph(ctx, kind, x + w / 2, y + 140, 86, col, uu)
        text(ctx, lbl, x + w / 2, y + 282, 42, az.TEXT, "cond", align="center", bold=True, a=uu, max_w=w - 36)
        text(ctx, sub, x + w / 2, y + 338, 28, col, "cond", align="center", bold=True, a=uu, max_w=w - 36)


def tile_row(ctx, y, w, h, label, sub, kind, col, u, lsz=48, ssz=30):
    if u <= 0.01:
        return
    x = (W_ - w) / 2
    yy = y + (1.0 - ease_out(u, 3)) * 30
    rrect(ctx, x, yy, w, h, 28)
    fill(ctx, az.CARD_BG, 0.90 * u, keep=True)
    stroke(ctx, col, 4, u)
    glyph(ctx, kind, x + 128, yy + h / 2, min(h, 240) * 0.30, col, u)
    text(ctx, label, x + 250, yy + h * 0.46, lsz, az.TEXT, "cond", align="left", bold=True, a=u, max_w=w - 290)
    text(ctx, sub, x + 250, yy + h * 0.73, ssz, col, "cond", align="left", bold=True, a=u, max_w=w - 290)


def draw_slide(idx, cfg):
    def fn(ctx, t, S):
        dur = max(S.dur, 0.1)
        bg(ctx, S.T, cfg["pal"], cfg["seed"], cfg.get("color"))
        banner(ctx, t, cfg["title"], cfg["sub"], cfg.get("color"))
        u1 = ease_out(seg(t, 0.16, 0.90), 3)
        u2 = ease_out(seg(t, 0.42, 1.18), 3)
        k = cfg["kind"]

        if k == "hero_wheel":
            a2.draw_mandala_2d(ctx, 540, 850, 430, S.T, u1, az.GOLD, az.CYAN)
            az.zodiac_wheel(ctx, 540, 850, 330, S.T, active="karka", rot_speed=0.06, u=u1)
            az.rashi_icon(ctx, 540, 850, 118, "karka", t=S.T, u=u2, glow=True)
            big(ctx, "AAP SABKA KHAYAL", 1355, 76, az.GOLD_LT, u2)
            big(ctx, "RAKHTE HO...", 1450, 76, az.TEXT, u2)
            pill(ctx, 540, 1560, 880, 84, "AAPKA KHAYAL KAUN RAKHTA HAI?", az.TEXT, az.CARD_BG, az.CYAN, u2, 32)

        elif k == "shield_good":
            a2.draw_shield_2d(ctx, 540, 665, 160, S.T, u1, "#34D399")
            big(ctx, "NO SADE SATI", 985, 86, az.GOLD_LT, u2)
            big(ctx, "NO DHAIYA", 1085, 86, "#34D399", u2)
            pill(ctx, 540, 1205, 560, 80, "12 SAAL BAAD", az.TEXT, az.CARD_BG, az.GOLD, u2, 38)
            big(ctx, "UCCH KE GURU", 1370, 88, az.GOLD_LT, u2)
            big(ctx, "AAPKI RASHI MEIN", 1465, 54, az.TEXT, u2, role="cond")

        elif k == "planet_hero":
            p = cfg["planet"]
            a2.draw_planet_2d(ctx, p, 540, 790, cfg.get("r", 215), S.T, u1, bob=10)
            if cfg.get("date_big"):
                big(ctx, cfg["date_big"], 1265, cfg.get("dsz", 80), az.GOLD_LT, u2)
            if cfg.get("line1"):
                big(ctx, cfg["line1"], 1365, cfg.get("lsz", 56), az.TEXT, u2, role="cond")
            if cfg.get("line2"):
                big(ctx, cfg["line2"], 1445, cfg.get("l2sz", 56), az.GOLD, u2)
            if cfg.get("badge"):
                pill(ctx, 540, 1530, cfg.get("bw", 760), 84, cfg["badge"], az.TEXT, az.CARD_BG,
                     cfg.get("accent", az.GOLD), u2, cfg.get("bsz", 34))

        elif k == "kundli_bless":
            az.yantra_bg(ctx, 540, 880, 360, S.T, a=0.13, color=az.GOLD)
            az.kundli(ctx, 540, 885, 560, lagna="karka", planets={1: ["Gu"]}, u=u1, highlight_houses=[1], title="")
            big(ctx, "GURU PEHLE BHAAV MEIN", 560, 40, az.GOLD_LT, u1, role="cond")
            for i, (lbl, col) in enumerate((("CONFIDENCE", "#FDE68A"), ("SAMMAAN", "#7DD3FC"), ("BHAROSA", "#34D399"))):
                uu = seg(t, 0.30 + i * 0.12, 0.95 + i * 0.12)
                pill(ctx, 190 + i * 350, 1270, 330, 86, lbl, "#0B1220", col, "#FFFBEB", uu, 36)
            big(ctx, "SAB WAPAS LAUTEGA", 1410, 60, az.GOLD_LT, u2)
            big(ctx, "25 JAN – 26 JUN 2027", 1485, 40, az.TEXT, u2, role="cond")

        elif k == "tiles":
            items = cfg["items"]
            n = len(items)
            if n == 2:
                y0, h, step = 480, 320, 360
            elif n == 3:
                y0, h, step = 380, 255, 290
            else:
                y0, h, step = 360, 230, 255
            for i, (lbl, sub, kind, col) in enumerate(items):
                uu = seg(t, 0.16 + i * 0.16, 0.85 + i * 0.16)
                tile_row(ctx, y0 + i * step, 900, h, lbl, sub, kind, col, uu,
                         lsz=cfg.get("lsz", 46), ssz=cfg.get("ssz", 30))
            if cfg.get("foot"):
                pill(ctx, 540, cfg.get("fy", 1340), cfg.get("fw", 760), 86, cfg["foot"], az.TEXT,
                     az.CARD_BG, cfg.get("accent", az.GOLD), u2, 34)

        elif k == "grid2":
            card_grid_2x2(ctx, cfg["items"], cfg.get("y0", 380), seg(t, 0.14, 1.3), S.T)
            if cfg.get("foot"):
                pill(ctx, 540, cfg.get("fy", 1360), cfg.get("fw", 800), 86, cfg["foot"], az.TEXT,
                     az.CARD_BG, cfg.get("accent", az.GOLD), u2, 32)
            if cfg.get("foot2"):
                big(ctx, cfg["foot2"], cfg.get("f2y", 1450), cfg.get("f2sz", 60), az.GOLD_LT, u2)

        elif k == "reframe":
            a2.draw_shield_2d(ctx, 540, 700, 175, S.T, u1, "#5EEAD4")
            big(ctx, "KETU TOD NAHI", 1070, 84, az.GOLD_LT, u2)
            big(ctx, "RAHA HAI", 1160, 84, az.GOLD_LT, u2)
            big(ctx, "BAS NAKLI BOJH", 1290, 56, az.TEXT, u2, role="cond")
            big(ctx, "HATA RAHA HAI", 1375, 78, "#5EEAD4", u2)
            pill(ctx, 540, 1510, 800, 84, "BHEETAR KI TAAKAT BADHEGI", az.TEXT, az.CARD_BG, az.GOLD, u2, 32)

        elif k == "hero_date":
            rrect(ctx, 110, 480, 860, 600, 36)
            fill(ctx, az.CARD_BG, 0.90 * u1, keep=True)
            stroke(ctx, cfg.get("accent", az.GOLD), 6, u1)
            big(ctx, cfg["d1"], 760, 176, cfg.get("accent", az.GOLD), u1)
            big(ctx, cfg["d2"], 910, 98, az.TEXT, u2)
            big(ctx, cfg["d3"], 1020, 48, az.GOLD_LT, u2, role="cond")
            big(ctx, cfg["line1"], 1210, 72, az.GOLD_LT, u2)
            a2.draw_planet_2d(ctx, cfg.get("planet", "shani"), 540, 1420, 140, S.T, u2, bob=8)

        elif k == "eclipse":
            a2.draw_eclipse_2d(ctx, 540, 740, 190, t, dur, u1)
            big(ctx, "2 AUGUST 2027", 1130, 96, az.GOLD_LT, u2)
            big(ctx, "SOMVAAR · SURYA GRAHAN", 1230, 48, az.TEXT, u2, role="cond")
            big(ctx, "KARKA RASHI · PUSHYA", 1310, 54, az.GOLD, u2)
            pill(ctx, 540, 1450, 920, 88, "KOI BADA FAISLA YA NAYA KAAM NAHI", az.TEXT, az.CARD_BG, "#FB7185", u2, 30)

        elif k == "do_lingam":
            ctx.set_source(rad(540, 700, 40, 340, [(0, az.ACCENT, 0.30 * u1), (1, az.ACCENT, 0)]))
            ctx.arc(540, 700, 340, 0, TAU); ctx.fill()
            glyph(ctx, "lingam", 540, 690, 230, az.GOLD_LT, u1)
            big(ctx, "HAR SOMVAAR", 1130, 86, az.GOLD_LT, u2)
            big(ctx, "SHIVLING PAR", 1260, 54, az.TEXT, u2, role="cond")
            big(ctx, "JAL CHADHAYEIN", 1350, 78, az.GOLD, u2)
            pill(ctx, 540, 1500, 720, 84, "IS SOMVAAR SE SHURU", az.TEXT, az.CARD_BG, az.CYAN, u2, 34)

        elif k == "mantra":
            uu1 = seg(t, 0.14, 0.9)
            rrect(ctx, 90, 430, 900, 400, 28)
            fill(ctx, az.CARD_BG, 0.90 * uu1, keep=True)
            stroke(ctx, az.GOLD, 4, uu1)
            glyph(ctx, "mala", 200, 630, 110, az.GOLD, uu1)
            text(ctx, "ROZ JAAP KAREIN", 340, 555, 52, az.TEXT, "cond", align="left", bold=True, a=uu1, max_w=620)
            text(ctx, "SHIV CHALISA", 340, 650, 44, az.GOLD_LT, "cond", align="left", bold=True, a=uu1, max_w=620)
            text(ctx, "MAHAMRITYUNJAYA", 340, 725, 42, az.GOLD_LT, "cond", align="left", bold=True, a=uu1, max_w=620)
            uu2 = seg(t, 0.45, 1.2)
            rrect(ctx, 90, 900, 900, 340, 28)
            fill(ctx, az.CARD_BG, 0.90 * uu2, keep=True)
            stroke(ctx, "#5EEAD4", 4, uu2)
            glyph(ctx, "lotus", 200, 1070, 110, "#5EEAD4", uu2)
            text(ctx, "DHYAAN LAGAYEIN", 340, 1055, 56, az.TEXT, "cond", align="left", bold=True, a=uu2, max_w=620)
            text(ctx, "MANN SHANT RAKHEIN", 340, 1135, 38, "#5EEAD4", "cond", align="left", bold=True, a=uu2, max_w=620)
            pill(ctx, 540, 1450, 760, 84, "DAILY UPAY · SHANTI AUR TAAKAT", az.TEXT, az.CARD_BG, az.GOLD, u2, 32)

        elif k == "care":
            for i, (lbl, sub, kind, col) in enumerate(cfg["items"]):
                uu = seg(t, 0.14 + i * 0.16, 0.85 + i * 0.16)
                tile_row(ctx, 340 + i * 300, 900, 265, lbl, sub, kind, col, uu, lsz=44, ssz=30)
            big(ctx, "MAA KA AASHIRVAAD", 1330, 62, az.GOLD_LT, u2)
            big(ctx, "AAPKA KAVACH HAI", 1415, 62, az.TEXT, u2)

        elif k == "donts":
            for i, (lbl, sub, col) in enumerate(cfg["items"]):
                uu = seg(t, 0.14 + i * 0.13, 0.80 + i * 0.13)
                y = 330 + i * 265
                yy = y + (1.0 - ease_out(uu, 3)) * 26
                rrect(ctx, 90, yy, 900, 235, 26)
                fill(ctx, az.CARD_BG, 0.90 * uu, keep=True)
                stroke(ctx, col, 4, uu)
                glyph(ctx, "cross", 185, yy + 118, 76, col, uu)
                text(ctx, lbl, 300, yy + 105, 44, az.TEXT, "cond", align="left", bold=True, a=uu, max_w=650)
                text(ctx, sub, 300, yy + 170, 30, col, "cond", align="left", bold=True, a=uu, max_w=650)
            pill(ctx, 540, 1450, 680, 84, "YE LIST SAVE KAR LEIN", az.TEXT, az.CARD_BG, "#FB7185", u2, 34)

        elif k == "disclaimer":
            az.yantra_bg(ctx, 540, 700, 300, S.T, a=0.12, color=az.GOLD)
            az.kundli(ctx, 540, 720, 360, lagna="karka", planets={1: ["Mo"]}, u=u1, highlight_houses=[1], title="")
            big(ctx, "CHANDRA RASHI KE LIYE", 1080, 64, az.GOLD_LT, u2)
            big(ctx, "AAM MARGDARSHAN", 1175, 58, az.TEXT, u2, role="cond")
            big(ctx, "POORI TASVEER AAPKI", 1320, 48, az.TEXT, u2, role="cond")
            big(ctx, "JANMKUNDLI MEIN HAI", 1395, 54, az.GOLD, u2)

        elif k == "finale":
            a2.draw_mandala_2d(ctx, 540, 780, 420, S.T, u1, az.GOLD, az.CYAN)
            az.zodiac_wheel(ctx, 540, 780, 310, S.T, active="karka", rot_speed=-0.045, u=u1)
            az.rashi_icon(ctx, 540, 780, 112, "karka", t=S.T, u=u2, glow=True)
            big(ctx, "KARKA 2027", 1290, 94, az.GOLD_LT, u2)
            big(ctx, "HAR HAR MAHADEV", 1385, 50, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1485, 920, 78, "COMMENT: KARKA · HAR HAR MAHADEV", az.TEXT, az.CARD_BG, az.GOLD, u2, 30)
            big(ctx, "AGLI RASHI KE LIYE FOLLOW KIJIYE", 1560, 34, az.CYAN, u2, role="cond")

    return fn


SLIDES = [
    dict(kind="hero_wheel", pal="moon_tide", seed=3, title="KARKA 2027 RASHIFAL", sub="JAL TATVA · CHANDRA SWAMI"),
    dict(kind="planet_hero", pal="moon_tide", seed=7, title="AASMAAN KI ZIMMEDARI", sub="KARKA RASHI · 2027", planet="chandra",
         date_big="2027", line1="AASMAAN KHUD", line2="ZIMMEDARI LEGA",
         badge="AAPKA WAQT AA GAYA", accent="#7DD3FC"),
    dict(kind="shield_good", pal="sea_emerald", seed=11, title="SABSE BADI KHUSHKHABRI", sub="NO SADE SATI · NO DHAIYA"),
    dict(kind="hero_date", pal="storm_plum", seed=15, title="EK ZARURI CHETAVANI", sub="ANT TAK DEKHIYE",
         d1="1 DATE", d2="2027", d3="EK GALTI POORI MEHNAT BIGAAD SAKTI HAI", line1="ANT MEIN BATAUNGA",
         accent="#FB7185", planet="rahu"),
    dict(kind="planet_hero", pal="pearl_gold", seed=17, title="GURU AAPKI RASHI MEIN", sub="KARKA · PEHLA BHAAV", planet="guru",
         date_big="25 JAN – 26 JUN", line1="GURU PEHLE BHAAV MEIN", line2="UCCH (EXALTED)",
         badge="12 SAAL BAAD WAPSI", accent="#FBBF24"),
    dict(kind="kundli_bless", pal="pearl_gold", seed=23, title="KYA LAUTEGA?", sub="GURU PEHLE BHAAV MEIN"),
    dict(kind="grid2", pal="pearl_gold", seed=29, title="ATKE KAAM CHAL PADENGE", sub="25 JAN – 26 JUN 2027", y0=360, items=[
        ("PADHAI", "ACHHA RESULT", "book", "#FDE047"),
        ("PYAAR", "NAYA SUKOON", "heart", "#FB7185"),
        ("SHAADI", "SHUBH YOG", "ring", "#FBBF24"),
        ("BHAAGYA", "SAATH DEGA", "spark", "#34D399")], foot="PEHLA GOLDEN PHASE", fy=1270, fw=780, accent="#FBBF24"),
    dict(kind="planet_hero", pal="storm_plum", seed=31, title="PAR SAAVDHAAN", sub="KETU POORE SAAL 2027", planet="ketu",
         date_big="KETU 1ST HOUSE", line1="POORE SAAL 2027", line2="MANN KO SAMBHALIYE",
         badge="WARNING · KARKA RASHI", accent="#FB7185", dsz=74, lsz=60),
    dict(kind="grid2", pal="storm_plum", seed=37, title="KETU KA ASAR", sub="KHAASKAR 26 JUNE KE BAAD", y0=360, items=[
        ("AKELAPAN", "MANN UDAAS", "person", "#93C5FD"),
        ("OVERTHINKING", "SOCH ZYAADA", "chat", "#FDE68A"),
        ("NEEND KI DIKKAT", "CHHOTI NEEND", "moon", "#C4B5FD"),
        ("BHEETAR KI LADAI", "SAAVDHAAN RAHEIN", "warn", "#FB7185")], foot="26 JUNE KE BAAD",
         foot2="DHYAAN ZAROORI HAI", fy=1265, f2y=1375, accent="#FB7185"),
    dict(kind="reframe", pal="sea_emerald", seed=41, title="KETU KA ASLI MATLAB", sub="PEHLA BHAAV"),
    dict(kind="planet_hero", pal="storm_plum", seed=43, title="PARTNERSHIP ALERT", sub="RAHU SAATVEIN GHAR MEIN", planet="rahu",
         date_big="RAHU 7TH HOUSE", line1="POORE SAAL 2027", line2="SOCH-SAMAJH KAR BHAROSA",
         badge="RISHTE AUR BUSINESS", accent="#FB7185", dsz=74, lsz=54),
    dict(kind="tiles", pal="storm_plum", seed=47, title="BHAROSE MEIN SAAVDHAANI", sub="RAHU 7TH HOUSE", items=[
        ("AANKH BAND KARKE", "BHAROSA MAT KIJIYE", "warn", "#FB7185"),
        ("ASLI CHEHRA", "SAAMNE AAYEGA", "person", "#FDE68A")], lsz=44),
    dict(kind="tiles", pal="storm_plum", seed=51, title="PEHLE JAANCH KIJIYE", sub="PYAAR YA CONTRACT", items=[
        ("PURANA PYAAR?", "PEHLE JAANCH KIJIYE", "heart", "#FB7185"),
        ("NAYA CONTRACT?", "BIN PADHE SIGN NAHI", "doc", "#FDE68A")], lsz=44),
    dict(kind="planet_hero", pal="moon_tide", seed=53, title="SHANI 9TH HOUSE", sub="1 JAN – 3 JUN 2027", planet="shani",
         date_big="3 JUNE TAK", line1="SHANI NAUVE BHAAV MEIN", line2="BHAAGYA DHEERE PAR PAKKA",
         badge="SABR RAKHIYE", accent="#93C5FD", dsz=76, lsz=52, l2sz=48),
    dict(kind="hero_date", pal="moon_tide", seed=59, title="3 JUNE 2027", sub="SHANI DASVEIN GHAR MEIN",
         d1="3 JUNE", d2="2027", d3="SHANI 10TH HOUSE · 20 OCT TAK", line1="PRESSURE BADHEGA",
         accent="#93C5FD", planet="shani"),
    dict(kind="tiles", pal="moon_tide", seed=61, title="CAREER NIYAM 2027", sub="3 JUN – 20 OCT · SHANI 10TH", items=[
        ("KOI SHORTCUT NAHI", "KAAM MEIN NIYAM 1", "cross", "#FB7185"),
        ("IMAANDAAR MEHNAT", "HI JEETEGI", "up", "#FDE68A"),
        ("PITA KA SWAASTHYA", "DHYAAN RAKHIYE", "heart", "#7DD3FC")], lsz=44),
    dict(kind="grid2", pal="pearl_gold", seed=71, title="GURU 2ND HOUSE", sub="26 JUN – 26 NOV 2027", y0=360, items=[
        ("INCOME UP", "PAISA AAYEGA", "rupee", "#FDE047"),
        ("SAVINGS GROW", "BACHAT BADHEGI", "jar", "#FBBF24"),
        ("PARIVAAR", "KHUSHIYAN", "family", "#34D399"),
        ("GHAR / GAADI", "SHUBH YOG", "home", "#5EEAD4")], foot="MEHNAT KA ASLI INAAM", fy=1270, fw=820, accent="#FBBF24"),
    dict(kind="planet_hero", pal="sea_emerald", seed=73, title="GURU 3RD HOUSE", sub="26 NOV 2027 KE BAAD", planet="guru",
         date_big="26 NOV 2027", line1="NAYI HIMMAT AUR", line2="NAYE MAUKE",
         badge="AAGE BADHNE KA WAQT", accent="#FDE047", dsz=80, lsz=56, l2sz=66),
    dict(kind="hero_date", pal="storm_plum", seed=77, title="AB WO BADA DIN", sub="OPEN LOOP PAYOFF",
         d1="2 AUG", d2="2027", d3="SOMVAAR · KARKA RASHI", line1="SURYA GRAHAN",
         accent="#FB7185", planet="rahu"),
    dict(kind="eclipse", pal="storm_plum", seed=79, title="SURYA GRAHAN ALERT", sub="2 AUGUST 2027 · SOMVAAR"),
    dict(kind="do_lingam", pal="moon_tide", seed=83, title="KYA KAREIN?", sub="UPAY 1 · HAR SOMVAAR"),
    dict(kind="mantra", pal="moon_tide", seed=89, title="KYA KAREIN?", sub="UPAY 2 · ROZ KA ABHYAAS"),
    dict(kind="care", pal="sea_emerald", seed=97, title="KYA KAREIN?", sub="UPAY 3 · DAILY CARE", items=[
        ("KHOOB PAANI PEEJIYE", "CHANDRA SHANTI", "drop", "#5EEAD4"),
        ("PAUDHON KO JAL", "PRAKRITI SEWA", "leaf", "#A3E635"),
        ("MAA KI SEVA", "UNKA AASHIRVAAD", "heart", "#FDE047")]),
    dict(kind="donts", pal="storm_plum", seed=101, title="KYA NA KAREIN?", sub="2027 MEIN INSE BACHEIN", items=[
        ("KAAM MEIN SHORTCUT", "BILKUL NAHI", "#FB7185"),
        ("JALDBAAZI MEIN SIGN", "PEHLE JAANCH KIJIYE", "#FDE68A"),
        ("2 AUGUST KO FAISLA", "NAYA KAAM NAHI", "#93C5FD"),
        ("EMOTION MEIN NIRNAY", "THANDA DIMAAG RAKHEIN", "#C4B5FD")]),
    dict(kind="disclaimer", pal="moon_tide", seed=107, title="AAM MARGDARSHAN", sub="CHANDRA RASHI"),
    dict(kind="finale", pal="moon_tide", seed=113, title="KARKA 2027 RASHIFAL", sub="COMMENT & FOLLOW"),
]

NAMES = [
    "Karka 2027 Hook", "Aasmaan Ki Zimmedari", "No Sade Sati Shield", "1 Date Warning Hook",
    "Guru 1st House", "Kya Lautega", "Atke Kaam Chal Padenge", "Ketu 1st Warning",
    "Ketu Ka Asar Grid", "Ketu Asli Matlab", "Rahu 7th House", "Bharose Mein Saavdhaani",
    "Pehle Jaanch Kijiye", "Shani 9th House", "3 June Shani 10th", "Career Niyam 2027",
    "Guru 2nd House Grid", "Guru 3rd House", "2 August Bada Din", "Surya Grahan Eclipse",
    "Upay Shivling Jal", "Upay Mantra Dhyaan", "Upay Daily Care", "Kya Na Karein",
    "Chandra Rashi Note", "Karka 2027 Finale",
]
assert len(SLIDES) == len(NAMES) == 26

film = Film(preset="shorts", finish="crisp_astro", fade_in=0.45, fade_out=0.65)


def progress_bar(ctx, T_now, fi):
    a2.progress_bar(ctx, T_now, END)


film.overlay(progress_bar)

for i, cfg in enumerate(SLIDES):
    film.scene(B[i], B[i + 1], draw_slide(i, cfg), name=NAMES[i],
               trans=TRANS[i % len(TRANS)] if i else "cut", td=0.28)

film.voice("voice.mp3")
film.bed("cosmic", 0, END, 0.40).bed("tanpura", 0, END, 0.22)
film.bed("pulse", T[9].start, T[15].start, 0.11)
film.bed("pulse", T[17].start, T[20].start, 0.12)
film.bed("fire", T[22].start, T[25].start, 0.09)
for b in B[1:-1]:
    film.cue(max(b - 0.09, 0.0), "whoosh", dur=0.42, gain=0.38)
for idx, freq in [
    (2, 587), (3, 330), (4, 660), (5, 784), (7, 294), (9, 392), (10, 294),
    (13, 392), (14, 262), (16, 660), (17, 740), (19, 262), (20, 528), (23, 330),
    (24, 660), (25, 880),
]:
    film.cue(B[idx] + 0.15, "chime", freq=freq, gain=0.38)
film.cue(B[19] - 0.9, "riser", dur=0.9, gain=0.40)

if __name__ == "__main__":
    film.run()
