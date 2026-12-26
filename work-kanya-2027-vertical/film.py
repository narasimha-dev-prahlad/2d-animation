import sys
from math import cos, sin, pi
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL / "scripts"))

from techcm import *
from techcm import astro as az, astro_2d as a2

# Kanya (Virgo) 2027 Rashifal — 23 slides, native 9:16 1080x1920, Roman Hinglish + Hindi voice (Maahir).
# crisp_astro finish (bloom=0) keeps text razor sharp; palettes: jade_champagne, aqua_jade, amber_bronze, crimson_slate.
# High-retention structure: detail/hisaab hook, 2 Aug open loop, short Dhaiya pause/return, Jupiter windows, Budh retro, DO & DON'T cards.
a2.register_palettes()

T = Timing.load("timing.json")
assert len(T) == 15, f"expected 15 aligned sentences, got {len(T)}"
VOICE_END = T[-1].end + 0.55
END = VOICE_END + 5.2
W_, H_ = 1080, 1920


def fr(i, f):
    return T[i].start + f * (T[i].end - T[i].start)


# 24 boundaries -> 23 slides pinned to timing.json (15 sentences)
B = [
    0.0, T[1].start, T[2].start, T[3].start, T[4].start, fr(4, .50),
    T[5].start, fr(5, .38), T[6].start, T[7].start, fr(7, .52),
    T[8].start, T[9].start, fr(9, .55), T[10].start, T[11].start,
    fr(11, .50), T[12].start, fr(12, .52), T[13].start, fr(13, .55),
    T[14].start, fr(14, .55), VOICE_END, END,
]
assert len(B) == 25, len(B)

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
    else:
        ctx.arc(0, 0, 0.62, 0, TAU); ctx.stroke()
    ctx.restore()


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
            az.zodiac_wheel(ctx, 540, 850, 330, S.T, active="kanya", rot_speed=0.06, u=u1)
            az.rashi_icon(ctx, 540, 850, 118, "kanya", t=S.T, u=u2, glow=True)
            big(ctx, "HISAAB KA SAAL", 1355, 76, az.GOLD_LT, u2)
            big(ctx, "EK DATE ALERT?", 1450, 76, az.TEXT, u2)
            pill(ctx, 540, 1560, 880, 84, "DETAIL SE JEET · 2 AUG ALERT", az.TEXT, az.CARD_BG, az.CYAN, u2, 32)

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

        elif k == "kundli_bless":
            az.yantra_bg(ctx, 540, 880, 360, S.T, a=0.13, color=az.GOLD)
            az.kundli(ctx, 540, 885, 560, lagna="kanya", planets={1: ["Gu"]}, u=u1, highlight_houses=[1], title="")
            big(ctx, "GURU PEHLE BHAAV MEIN", 560, 40, az.GOLD_LT, u1, role="cond")
            for i, (lbl, col) in enumerate((("SHURUAAT", "#FDE047"), ("CONFIDENCE", "#7DD3FC"), ("NAYE MAUKE", "#FB7185"))):
                uu = seg(t, 0.30 + i * 0.12, 0.95 + i * 0.12)
                pill(ctx, 210 + i * 330, 1270, 300, 86, lbl, "#0B1220", col, "#FFFBEB", uu, 34)
            big(ctx, "NAYA CYCLE SHURU", 1410, 60, az.GOLD_LT, u2)
            big(ctx, "26 NOV 2027", 1485, 40, az.TEXT, u2, role="cond")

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
            big(ctx, "KANYA SE 11TH HOUSE · PUSHYA", 1310, 48, az.GOLD, u2)
            pill(ctx, 540, 1450, 940, 88, "INDIA MEIN PARTIAL · DELHI 3:53–5:02 PM", az.TEXT, az.CARD_BG, "#FB7185", u2, 28)

        elif k == "do_ganesh":
            ctx.set_source(rad(540, 690, 40, 340, [(0, az.ACCENT, 0.30 * u1), (1, az.ACCENT, 0)]))
            ctx.arc(540, 690, 340, 0, TAU); ctx.fill()
            a2.draw_planet_2d(ctx, "budha", 540, 680, 190, S.T, u1, bob=10)
            glyph(ctx, "leaf", 540, 950, 70, az.CYAN, u2)
            big(ctx, "HAR BUDHVAAR", 1140, 84, az.GOLD_LT, u2)
            big(ctx, "GANESH JI KO", 1255, 54, az.TEXT, u2, role="cond")
            big(ctx, "DOORVA CHADHAIYE", 1345, 70, az.GOLD, u2)
            pill(ctx, 540, 1500, 880, 84, "HARE MOONG KA DAAN · OM BUDHAYA NAMAH", az.TEXT, az.CARD_BG, az.CYAN, u2, 28)

        elif k == "care":
            for i, (lbl, sub, kind, col) in enumerate(cfg["items"]):
                uu = seg(t, 0.14 + i * 0.16, 0.85 + i * 0.16)
                tile_row(ctx, 340 + i * 300, 900, 265, lbl, sub, kind, col, uu, lsz=44, ssz=30)
            big(ctx, "SHANI KI SHANTI", 1330, 62, az.GOLD_LT, u2)
            big(ctx, "SEVA AAPKA KAVACH", 1415, 62, az.TEXT, u2)

        elif k == "donts":
            items = cfg["items"]
            n = len(items)
            if n == 2:
                y0, h, step = 520, 300, 360
            else:
                y0, h, step = 330, 235, 265
            for i, (lbl, sub, col) in enumerate(items):
                uu = seg(t, 0.14 + i * 0.13, 0.80 + i * 0.13)
                y = y0 + i * step
                yy = y + (1.0 - ease_out(uu, 3)) * 26
                rrect(ctx, 90, yy, 900, h, 26)
                fill(ctx, az.CARD_BG, 0.90 * uu, keep=True)
                stroke(ctx, col, 4, uu)
                glyph(ctx, "cross", 185, yy + h / 2, 76, col, uu)
                text(ctx, lbl, 300, yy + h * 0.44, 44, az.TEXT, "cond", align="left", bold=True, a=uu, max_w=650)
                text(ctx, sub, 300, yy + h * 0.72, 30, col, "cond", align="left", bold=True, a=uu, max_w=650)
            pill(ctx, 540, 1450, 680, 84, "YE LIST SAVE KAR LEIN", az.TEXT, az.CARD_BG, "#FB7185", u2, 34)

        elif k == "disclaimer":
            az.yantra_bg(ctx, 540, 700, 300, S.T, a=0.12, color=az.GOLD)
            az.kundli(ctx, 540, 720, 360, lagna="kanya", planets={1: ["Mo"]}, u=u1, highlight_houses=[1], title="")
            big(ctx, "CHANDRA RASHI KE LIYE", 1080, 64, az.GOLD_LT, u2)
            big(ctx, "AAM MARGDARSHAN", 1175, 58, az.TEXT, u2, role="cond")
            big(ctx, "NA SADE SATI · MIXED SAAL", 1320, 46, az.TEXT, u2, role="cond")
            big(ctx, "AAPKI JANMKUNDLI MEIN HAI", 1395, 46, az.GOLD, u2)

        elif k == "kundli_note":
            az.yantra_bg(ctx, 540, 700, 300, S.T, a=0.12, color=az.CYAN)
            az.kundli(ctx, 540, 720, 360, lagna="kanya", planets={1: ["Mo"], 8: ["Sa"]}, u=u1, highlight_houses=[1, 8], title="")
            big(ctx, "POORI TASVEER", 1080, 68, az.GOLD_LT, u2)
            big(ctx, "AAPKI JANMKUNDLI MEIN", 1175, 50, az.TEXT, u2, role="cond")
            big(ctx, "LAGNA, DASHA AUR GRAH", 1320, 46, az.TEXT, u2, role="cond")
            big(ctx, "SAB BADAL DETE HAIN", 1395, 50, az.GOLD, u2)

        elif k == "finale":
            a2.draw_mandala_2d(ctx, 540, 780, 420, S.T, u1, az.GOLD, az.CYAN)
            az.zodiac_wheel(ctx, 540, 780, 310, S.T, active="kanya", rot_speed=0.0, u=u1)
            az.rashi_icon(ctx, 540, 780, 112, "kanya", t=S.T, u=u2, glow=True)
            big(ctx, "KANYA 2027", 1290, 94, az.GOLD_LT, u2)
            big(ctx, "JAI GANESH DEV", 1385, 50, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1485, 920, 78, "COMMENT MEIN LIKHIYE: KANYA", az.TEXT, az.CARD_BG, az.GOLD, u2, 30)

        elif k == "follow":
            a2.draw_mandala_2d(ctx, 540, 820, 400, S.T, u1, az.GOLD, az.CYAN)
            az.zodiac_wheel(ctx, 540, 820, 300, S.T, active="kanya", rot_speed=0.0, u=u1)
            az.rashi_icon(ctx, 540, 820, 108, "kanya", t=S.T, u=u2, glow=True)
            big(ctx, "AGLI RASHI KE LIYE", 1300, 64, az.GOLD_LT, u2)
            big(ctx, "FOLLOW KIJIYE", 1400, 88, az.TEXT, u2)
            pill(ctx, 540, 1520, 860, 80, "VEDA ASTRO · KANYA 2027", az.TEXT, az.CARD_BG, az.GOLD, u2, 30)

        elif k == "consult":
            az.yantra_bg(ctx, 540, 1020, 380, S.T, a=0.10, color=az.GOLD)
            big(ctx, "LIKE · SHARE · SUBSCRIBE", 560, 66, az.GOLD_LT, u1)
            big(ctx, "PRIVATE CONSULTATION", 860, 72, az.TEXT, u2)
            big(ctx, "KE LIYE CALL KIJIYE", 955, 46, az.GOLD, u2, role="cond")
            for i, num in enumerate(("8918477611", "8910308012")):
                uu = seg(t, 0.35 + i * 0.22, 1.10 + i * 0.22)
                rrect(ctx, 190, 1060 + i * 190, 700, 140, 30)
                fill(ctx, az.CARD_BG, 0.90 * uu, keep=True)
                stroke(ctx, az.GOLD if i == 0 else az.CYAN, 5, uu)
                text(ctx, num, 540, 1159 + i * 190, 86, az.GOLD_LT if i == 0 else az.TEXT,
                     "display", align="center", bold=True, a=uu, max_w=640)
            pill(ctx, 540, 1525, 860, 84, "APPOINTMENT KE LIYE CALL KIJIYE", az.TEXT, az.CARD_BG, az.GOLD, u2, 32)

    return fn


SLIDES = [
    dict(kind="hero_wheel", pal="jade_champagne", seed=3, title="KANYA 2027 RASHIFAL", sub="PRITHVI TATVA · BUDH SWAMI"),
    dict(kind="hero_date", pal="crimson_slate", seed=7, title="EK ZARURI CHETAVANI", sub="ANT TAK DEKHIYE",
         d1="1 DATE", d2="2027", d3="EK DATE POORA SAAL BADAL DEGI", line1="ANT MEIN BATAUNGA",
         accent="#FB7185", planet="rahu"),
    dict(kind="planet_hero", pal="amber_bronze", seed=11, title="SHANI KI DHAIYA", sub="3 JUN – 20 OCT 2027", planet="shani",
         date_big="3 JUN – 20 OCT", line1="SHANI 8TH HOUSE", line2="ASHTAMA SHANI · DHAIYA",
         badge="SEHAT · KAGZAAT PAR NAZAR", accent="#FDBA74", dsz=70, lsz=54, l2sz=46, bsz=32),
    dict(kind="hero_date", pal="crimson_slate", seed=13, title="DHAIYA PAUSE", sub="20 OCT 2027 SE",
         d1="20 OCT", d2="2027", d3="23 FEB 2028 TAK · PHIR WAPAS", line1="SHANI WAPAS 7TH HOUSE",
         accent="#FB7185", planet="shani"),
    dict(kind="planet_hero", pal="aqua_jade", seed=17, title="RAHU 5TH HOUSE", sub="POORE SAAL 2027", planet="rahu",
         date_big="RAHU 5TH HOUSE", line1="SPECULATION SE DOOR", line2="PADHAI · CREATIVITY",
         badge="JALDBAAZI KE PAISE NAHI", accent="#93C5FD", dsz=70, lsz=52, l2sz=48),
    dict(kind="tiles", pal="aqua_jade", seed=19, title="RAHU AUR KETU", sub="5TH AUR 11TH GHAR · POORE SAAL", items=[
         ("RAHU 5TH", "SPECULATION · PADHAI · CREATIVITY", "up", "#93C5FD"),
         ("KETU 11TH", "DOST · INCOME · DETACHMENT", "moon", "#C4B5FD")], lsz=44,
         foot="RAHU 5TH · KETU 11TH", accent="#93C5FD"),
    dict(kind="planet_hero", pal="amber_bronze", seed=23, title="GURU 12TH HOUSE", sub="1 JAN – 25 JAN 2027", planet="guru",
         date_big="1 JAN – 25 JAN", line1="GURU 12TH HOUSE", line2="KHARCH · SAFAR · AARAM",
         badge="25 JAN SE KARKA", accent="#FBBF24", dsz=68, lsz=54, l2sz=48, bsz=32),
    dict(kind="planet_hero", pal="jade_champagne", seed=29, title="UCCH GURU 11TH", sub="25 JAN – 26 JUN 2027", planet="guru",
         date_big="25 JAN – 26 JUN", line1="GURU 11TH HOUSE", line2="KARKA MEIN UCCH",
         badge="INCOME · DOST · NETWORK", accent="#FDE047", dsz=68, lsz=54, l2sz=54, bsz=32),
    dict(kind="planet_hero", pal="amber_bronze", seed=31, title="GURU WAPAS 12TH", sub="26 JUN – 26 NOV 2027", planet="guru",
         date_big="26 JUN – 26 NOV", line1="GURU 12TH HOUSE", line2="KHARCH · SAFAR · AARAM",
         badge="MANN KO AARAM CHAHIYE", accent="#FBBF24", dsz=68, lsz=54, l2sz=48, bsz=32),
    dict(kind="planet_hero", pal="jade_champagne", seed=37, title="GURU AAPKI RASHI MEIN", sub="26 NOV 2027 SE", planet="guru",
         date_big="26 NOV 2027", line1="GURU 1ST HOUSE", line2="NAYI SHURUAAT · CONFIDENCE",
         badge="DECEMBER BEST MAHINA", accent="#FDE047", dsz=78, lsz=54, l2sz=46, bsz=32),
    dict(kind="kundli_bless", pal="jade_champagne", seed=41, title="KYA LAUTEGA?", sub="GURU PEHLE BHAAV MEIN"),
    dict(kind="tiles", pal="aqua_jade", seed=43, title="BUDH 3 BAAR VAKRI", sub="KAGZAAT · SIGNATURE NAHI", items=[
         ("9 FEB – 3 MAR", "PEHLA VAKRI", "doc", "#67E8F9"),
         ("10 JUN – 5 JUL", "DOOSRA VAKRI", "refresh", "#93C5FD"),
         ("7 – 28 OCT", "TEESRA VAKRI", "warn", "#FDE047")], lsz=42, ssz=30,
         foot="KAGZAAT TAB MAT KIJIYE", accent="#67E8F9"),
    dict(kind="hero_date", pal="crimson_slate", seed=47, title="AB WO BADA DIN", sub="OPEN LOOP PAYOFF",
         d1="2 AUG", d2="2027", d3="SOMVAAR · KARKA RASHI", line1="POORA SURYA GRAHAN",
         accent="#FB7185", planet="rahu"),
    dict(kind="eclipse", pal="crimson_slate", seed=53, title="SURYA GRAHAN ALERT", sub="2 AUGUST 2027 · SOMVAAR"),
    dict(kind="tiles", pal="crimson_slate", seed=59, title="2 AUGUST KO NA KAREIN", sub="SURYA GRAHAN · 11TH HOUSE", items=[
         ("BADA PAISA", "US DIN BILKUL NAHI", "cross", "#FB7185"),
         ("GROUP FAISLA", "AUR SIGN NAHI", "doc", "#FDE68A")], lsz=44,
         foot="SHANT RAHIYE · BUFFER RAKHIYE", accent="#FB7185"),
    dict(kind="do_ganesh", pal="jade_champagne", seed=61, title="KYA KAREIN?", sub="UPAY 1 · HAR BUDHVAAR"),
    dict(kind="care", pal="jade_champagne", seed=67, title="KYA KAREIN?", sub="UPAY 2 · HAR SHANIVAAR", items=[
         ("HANUMAN CHALISA", "SHANI KI SHANTI", "book", "#FDE047"),
         ("TIL DEEPAK", "SHANIVAAR SHAAM", "spark", "#FBBF24"),
         ("SEVA AUR DAAN", "ZAROORATMAND KI MADAD", "heart", "#A3E635")]),
    dict(kind="donts", pal="crimson_slate", seed=71, title="KYA NA KAREIN?", sub="2027 MEIN INSE BACHEIN", items=[
         ("SATTA YA RISKY NIVESH", "GUARANTEE MAT DIJIYE", "#FB7185"),
         ("JALDBAAZI MEIN SIGN", "PEHLE PADHIYE", "#FDE68A")]),
    dict(kind="donts", pal="crimson_slate", seed=73, title="KYA NA KAREIN?", sub="AUR BHI SAAVDHAANI", items=[
         ("DO AUGUST KO FAISLA", "BADA NIRNAY NAHI", "#93C5FD"),
         ("KADVI BAAT YA GHAMAND", "SHAANT RAHIYE", "#C4B5FD")]),
    dict(kind="disclaimer", pal="jade_champagne", seed=79, title="AAM MARGDARSHAN", sub="CHANDRA RASHI"),
    dict(kind="kundli_note", pal="jade_champagne", seed=83, title="POORI TASVEER", sub="JANMKUNDLI"),
    dict(kind="finale", pal="jade_champagne", seed=89, title="KANYA 2027 RASHIFAL", sub="COMMENT & FOLLOW"),
    dict(kind="follow", pal="jade_champagne", seed=97, title="KANYA 2027 RASHIFAL", sub="AGLI RASHI"),
    dict(kind="consult", pal="jade_champagne", seed=101, title="VEDA ASTRO", sub="PRIVATE CONSULTATION"),
]

NAMES = [
    "Kanya 2027 Hook", "1 Date Open Loop", "Shani Dhaiya", "Dhaiya Pause", "Rahu 5th House",
    "Rahu Ketu Grid", "Guru 12th Jan", "Ucch Guru 11th", "Guru 12th Jun", "Guru In Kanya",
    "Kundli Bless", "Budh 3 Retro", "2 August Bada Din", "Surya Grahan Eclipse", "2 Aug Na Karein",
    "Upay Budhvaar Ganesh", "Upay Shanivaar Seva", "Kya Na Karein A", "Kya Na Karein B",
    "Chandra Rashi Note", "Janmkundli Note", "Kanya 2027 Finale", "Agli Rashi Follow",
    "Private Consultation",
]
assert len(SLIDES) == len(NAMES) == 24

film = Film(preset="shorts", finish="crisp_astro", fade_in=0.45, fade_out=0.65)


def progress_bar(ctx, T_now, fi):
    a2.progress_bar(ctx, T_now, END)


film.overlay(progress_bar)

for i, cfg in enumerate(SLIDES):
    film.scene(B[i], B[i + 1], draw_slide(i, cfg), name=NAMES[i],
               trans=TRANS[i % len(TRANS)] if i else "cut", td=0.28)

film.voice("voice.mp3")
film.bed("cosmic", 0, END, 0.40).bed("tanpura", 0, END, 0.22)
film.bed("pulse", T[2].start, T[3].start, 0.10)
film.bed("pulse", T[9].start, T[10].start, 0.11)
film.bed("fire", T[11].start, T[12].start, 0.09)
for b in B[1:-1]:
    film.cue(max(b - 0.09, 0.0), "whoosh", dur=0.42, gain=0.38)
for idx, freq in [
    (1, 392), (3, 587), (4, 440), (6, 660), (7, 740), (8, 784), (9, 880), (10, 660),
    (11, 660), (12, 330), (13, 294), (15, 528), (16, 587), (17, 660), (20, 392),
    (21, 660), (22, 880), (23, 660),
]:
    film.cue(B[idx] + 0.15, "chime", freq=freq, gain=0.38)
film.cue(B[13] - 0.9, "riser", dur=0.9, gain=0.40)

if __name__ == "__main__":
    film.run()
