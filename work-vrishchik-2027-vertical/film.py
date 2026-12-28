import sys
from math import cos, sin, pi
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL / "scripts"))

from techcm import *
from techcm import astro as az, astro_2d as a2

# Vrishchik (Scorpio) 2027 Rashifal - 33 slides, native 9:16 1080x1920, Roman Hinglish + Hindi voice (edge-tts hi-IN-MadhurNeural).
# crisp_astro finish (bloom=0) keeps text razor sharp; solid offset drop shadows only (no blurry glow).
# Structure: no Sade Sati hook, 2 Aug open loop, Shani 5-6-5, Rahu/Ketu, Guru 10-9-10-11, Shukra ucch/own, Budh retro, Mangal, DO/DON'T, best months.
a2.register_palettes()
az.PALETTES["vrishchik_plum"] = dict(
    SKY_TOP="#0B0A1F", SKY_MID="#1B1240", SKY_LOW="#33164A",
    NEB_A="#7C3AED", NEB_B="#0EA5E9", NEB_C="#F43F5E",
    GOLD="#FCD34D", GOLD_LT="#FEF3C7", GOLD_DK="#B45309",
    ACCENT="#FB7185", CYAN="#67E8F9", TEXT="#FFF1F5", MUTED="#E3C7E0",
    GOOD="#34D399", WARN="#FB7185", CARD_BG="#180F30", CARD_LINE="#FB7185",
)

T = Timing.load(HERE / "timing.json")
assert len(T) == 17, f"expected 17 aligned sentences, got {len(T)}"
VOICE_END = T[-1].end + 0.55
END = VOICE_END + 8.0
W_, H_ = 1080, 1920


def fr(i, f):
    return T[i].start + f * (T[i].end - T[i].start)


# 34 boundaries -> 33 slides pinned to timing.json (17 sentences)
B = [
    0.0, T[1].start, fr(1, .45), T[2].start, T[3].start, fr(3, .50),
    T[4].start, T[5].start, fr(5, .50), T[6].start, T[7].start, fr(7, .45),
    fr(7, .75), T[8].start, T[9].start, fr(9, .55), T[10].start, fr(10, .50),
    T[11].start, fr(11, .55), T[12].start, fr(12, .50), T[13].start, fr(13, .50),
    T[14].start, fr(14, .50), T[15].start, fr(15, .50), T[16].start, fr(16, .42),
    fr(16, .72), VOICE_END, VOICE_END + 2.6, END,
]
assert len(B) == 34, len(B)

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
             shadow=("#000000", 4, 6, 0.70))


def pill(ctx, cx, cy, w, h, label, fg, bgc, border, u, sz=38):
    if u <= 0.01:
        return
    rrect(ctx, cx - w / 2 + 5, cy - h / 2 + 7, w, h, h / 2)
    src(ctx, "#000000", 0.45 * u); ctx.fill()
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, h / 2)
    fill(ctx, bgc, 0.94 * u, keep=True)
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
    elif kind == "family":
        for ox, sy, rr in ((-0.44, 0.0, 0.20), (0.44, 0.0, 0.20), (0.0, 0.22, 0.16)):
            ctx.arc(ox, -0.34 + sy, rr, 0, TAU); ctx.stroke()
            ctx.arc(ox, 0.36 + sy * 0.5, rr * 1.45, pi, 2 * pi); ctx.stroke()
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
    elif kind == "cross":
        ctx.arc(0, 0, 0.78, 0, TAU); ctx.stroke()
        ctx.move_to(-0.32, -0.32); ctx.line_to(0.32, 0.32); ctx.stroke()
        ctx.move_to(0.32, -0.32); ctx.line_to(-0.32, 0.32); ctx.stroke()
    elif kind == "moon":
        ctx.arc(-0.08, 0, 0.74, 0.62, 5.66); ctx.stroke()
        ctx.arc(0.20, -0.08, 0.56, 2.25, 4.05); ctx.stroke()
    elif kind == "heart":
        ctx.move_to(0, 0.72)
        ctx.curve_to(-0.95, 0.05, -0.62, -0.72, 0, -0.22)
        ctx.curve_to(0.62, -0.72, 0.95, 0.05, 0, 0.72)
        ctx.stroke()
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
    elif kind == "leaf":
        ctx.move_to(0, 0.76); ctx.curve_to(-0.62, 0.22, -0.52, -0.56, 0, -0.78)
        ctx.curve_to(0.52, -0.56, 0.62, 0.22, 0, 0.76); ctx.stroke()
        ctx.move_to(0, 0.62); ctx.line_to(0, -0.62); ctx.stroke()
        ctx.move_to(0, 0.18); ctx.line_to(-0.26, -0.08); ctx.stroke()
        ctx.move_to(0, -0.08); ctx.line_to(0.26, -0.34); ctx.stroke()
    elif kind == "flame":
        ctx.move_to(0, -0.84)
        ctx.curve_to(0.30, -0.38, 0.52, -0.06, 0.40, 0.34)
        ctx.curve_to(0.28, 0.70, -0.28, 0.70, -0.40, 0.34)
        ctx.curve_to(-0.52, -0.06, -0.30, -0.38, 0, -0.84)
        ctx.close_path(); ctx.stroke()
        ctx.move_to(0, -0.10); ctx.curve_to(0.18, 0.14, 0.12, 0.44, 0, 0.46)
        ctx.curve_to(-0.12, 0.44, -0.18, 0.14, 0, -0.10); ctx.stroke()
    else:
        ctx.arc(0, 0, 0.62, 0, TAU); ctx.stroke()
    ctx.restore()


def card_shadow(ctx, x, y, w, h, r, u, dx=7, dy=9, a=0.45):
    rrect(ctx, x + dx, y + dy, w, h, r)
    src(ctx, "#000000", a * u); ctx.fill()


def tile_row(ctx, y, w, h, label, sub, kind, col, u, lsz=48, ssz=30):
    if u <= 0.01:
        return
    x = (W_ - w) / 2
    yy = y + (1.0 - ease_out(u, 3)) * 30
    card_shadow(ctx, x, yy, w, h, 28, u)
    rrect(ctx, x, yy, w, h, 28)
    fill(ctx, az.CARD_BG, 0.94 * u, keep=True)
    stroke(ctx, col, 4, u)
    glyph(ctx, kind, x + 128, yy + h / 2, min(h, 240) * 0.30, col, u)
    text(ctx, label, x + 250, yy + h * 0.46, lsz, az.TEXT, "cond", align="left", bold=True, a=u, max_w=w - 290,
         shadow=("#000000", 3, 4, 0.60))
    text(ctx, sub, x + 250, yy + h * 0.73, ssz, col, "cond", align="left", bold=True, a=u, max_w=w - 290)


def draw_scorpion_2d(ctx, cx, cy, s, t, u=1.0, col_gold="#FCD34D", col_aqua="#67E8F9"):
    """Crisp flat 2D Vrishchik (Scorpio) emblem: curved tail arc, stinger, pincers, orbit rings."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    sc = (0.86 + 0.14 * u) * s
    ctx.scale(sc, sc)
    for rr, al in ((1.46, 0.22), (1.82, 0.11)):
        ctx.new_path(); ctx.arc(0, 0, rr, 0, TAU)
        src(ctx, col_aqua, al * u); ctx.set_line_width(0.022); ctx.stroke()
    # Tail: curling arc from bottom center up and over the right side
    ctx.new_path()
    ctx.move_to(0.10, 0.62)
    ctx.curve_to(0.86, 0.52, 1.02, -0.30, 0.42, -0.82)
    src(ctx, col_gold, 0.98 * u); ctx.set_line_width(0.16); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.new_path()
    ctx.move_to(0.10, 0.62)
    ctx.curve_to(0.86, 0.52, 1.02, -0.30, 0.42, -0.82)
    src(ctx, "#FFFBEB", 0.72 * u); ctx.set_line_width(0.045); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # Stinger at the tail tip
    ctx.new_path(); ctx.move_to(0.42, -0.82); ctx.line_to(0.02, -0.96); ctx.line_to(0.22, -0.58); ctx.close_path()
    src(ctx, col_aqua, 0.98 * u); ctx.fill_preserve()
    src(ctx, "#FFFBEB", 0.85 * u); ctx.set_line_width(0.028); ctx.stroke()
    # Body segments
    for i, (bx, by, br) in enumerate(((0.0, 0.52, 0.30), (-0.08, 0.14, 0.36), (-0.06, -0.24, 0.28))):
        ctx.new_path(); ctx.arc(bx, by, br, 0, TAU)
        src(ctx, col_gold if i % 2 == 0 else col_aqua, 0.96 * u); ctx.fill_preserve()
        src(ctx, "#FFFBEB", 0.85 * u); ctx.set_line_width(0.032); ctx.stroke()
    # Pincers (left and right)
    for sx in (-1, 1):
        ctx.new_path()
        ctx.move_to(-0.06 + sx * 0.24, -0.36)
        ctx.curve_to(-0.06 + sx * 0.62, -0.50, -0.06 + sx * 0.86, -0.30, -0.06 + sx * 0.80, -0.04)
        src(ctx, col_aqua, 0.96 * u); ctx.set_line_width(0.12); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.new_path()
        ctx.move_to(-0.06 + sx * 0.80, -0.04); ctx.line_to(-0.06 + sx * 0.62, 0.06); ctx.line_to(-0.06 + sx * 0.70, -0.18); ctx.close_path()
        src(ctx, col_gold, 0.95 * u); ctx.fill_preserve()
        src(ctx, "#FFFBEB", 0.82 * u); ctx.set_line_width(0.026); ctx.stroke()
    # Eyes glow dots
    for sx in (-0.14, 0.14):
        ctx.new_path(); ctx.arc(sx, 0.30, 0.05, 0, TAU)
        src(ctx, "#FFFBEB", 0.95 * u); ctx.fill()
    a2.spark_2d(ctx, -0.94, -0.70, 0.10, col_gold, 0.90 * u)
    a2.spark_2d(ctx, 0.96, 0.60, 0.08, col_aqua, 0.85 * u)
    a2.spark_2d(ctx, -0.62, 0.78, 0.06, col_gold, 0.80 * u)
    ctx.restore()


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
            az.zodiac_wheel(ctx, 540, 850, 330, S.T, active="vrishchika", rot_speed=0.06, u=u1)
            az.rashi_icon(ctx, 540, 850, 118, "vrishchika", t=S.T, u=u2, glow=True)
            big(ctx, "NO SADE SATI", 1355, 76, az.GOLD_LT, u2)
            big(ctx, "GURU TRIPLE BONUS?", 1450, 70, az.TEXT, u2)
            pill(ctx, 540, 1510, 900, 84, "CAREER PEAK · 2 AUG ALERT · NO DHAIYA", az.TEXT, az.CARD_BG, az.CYAN, u2, 30)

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
                pill(ctx, 540, 1530, cfg.get("bw", 780), 84, cfg["badge"], az.TEXT, az.CARD_BG,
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
                pill(ctx, 540, cfg.get("fy", 1340), cfg.get("fw", 800), 86, cfg["foot"], az.TEXT,
                     az.CARD_BG, cfg.get("accent", az.GOLD), u2, 34)

        elif k == "kundli_guru9":
            az.yantra_bg(ctx, 540, 880, 360, S.T, a=0.13, color=az.GOLD)
            az.kundli(ctx, 540, 885, 560, lagna="vrishchika", planets={9: ["Gu"]}, u=u1, highlight_houses=[9], title="")
            big(ctx, "GURU 9TH MEIN", 560, 40, az.GOLD_LT, u1, role="cond")
            for i, (lbl, col) in enumerate((("BHAGYA", "#FDE047"), ("VIDYA", "#67E8F9"), ("VIDESH YATRA", "#FB7185"))):
                uu = seg(t, 0.30 + i * 0.12, 0.95 + i * 0.12)
                pill(ctx, 200 + i * 340, 1270, 310, 86, lbl, "#0B1220", col, "#FFFBEB", uu, 32)
            big(ctx, "BHAGYA YOG", 1410, 60, az.GOLD_LT, u2)
            big(ctx, "KARKA (9) = 9TH HOUSE · 25 JAN–26 JUN", 1485, 36, az.TEXT, u2, role="cond")

        elif k == "hero_date":
            card_shadow(ctx, 110, 480, 860, 600, 36, u1)
            rrect(ctx, 110, 480, 860, 600, 36)
            fill(ctx, az.CARD_BG, 0.94 * u1, keep=True)
            stroke(ctx, cfg.get("accent", az.GOLD), 6, u1)
            big(ctx, cfg["d1"], 760, 176, cfg.get("accent", az.GOLD), u1)
            big(ctx, cfg["d2"], 910, 98, az.TEXT, u2)
            big(ctx, cfg["d3"], 1020, 48, az.GOLD_LT, u2, role="cond")
            big(ctx, cfg["line1"], 1210, 72, az.GOLD_LT, u2)
            a2.draw_planet_2d(ctx, cfg.get("planet", "shani"), 540, 1420, 140, S.T, u2, bob=8)

        elif k == "do_mangal":
            ctx.set_source(rad(540, 690, 40, 340, [(0, az.ACCENT, 0.30 * u1), (1, az.ACCENT, 0)]))
            ctx.arc(540, 690, 340, 0, TAU); ctx.fill()
            a2.draw_planet_2d(ctx, "mangal", 540, 680, 190, S.T, u1, bob=10)
            glyph(ctx, "flame", 540, 950, 70, az.GOLD, u2)
            big(ctx, "HAR MANGALVAAR", 1140, 84, az.GOLD_LT, u2)
            big(ctx, "HANUMAN JI KI PUJA", 1255, 54, az.TEXT, u2, role="cond")
            big(ctx, "MASOOR DAL · GUD DAAN", 1345, 60, az.GOLD, u2)
            pill(ctx, 540, 1500, 900, 84, "MANGALVAAR PUJA · MASOOR DAAN", az.TEXT, az.CARD_BG, az.CYAN, u2, 28)

        elif k == "care":
            for i, (lbl, sub, kind, col) in enumerate(cfg["items"]):
                uu = seg(t, 0.14 + i * 0.16, 0.85 + i * 0.16)
                tile_row(ctx, 340 + i * 300, 900, 265, lbl, sub, kind, col, uu, lsz=44, ssz=30)
            big(ctx, "GURUVAAR + SHANIVAAR", 1330, 62, az.GOLD_LT, u2)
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
                card_shadow(ctx, 90, yy, 900, h, 26, uu)
                rrect(ctx, 90, yy, 900, h, 26)
                fill(ctx, az.CARD_BG, 0.94 * uu, keep=True)
                stroke(ctx, col, 4, uu)
                glyph(ctx, "cross", 185, yy + h / 2, 76, col, uu)
                text(ctx, lbl, 300, yy + h * 0.44, 44, az.TEXT, "cond", align="left", bold=True, a=uu, max_w=650,
                     shadow=("#000000", 3, 4, 0.60))
                text(ctx, sub, 300, yy + h * 0.72, 30, col, "cond", align="left", bold=True, a=uu, max_w=650)
            pill(ctx, 540, 1450, 720, 84, cfg.get("foot", "YE LIST SAVE KAR LEIN"), az.TEXT, az.CARD_BG, "#FB7185", u2, 34)

        elif k == "months":
            a2.month_strip(ctx, 420, u1, active=[3, 6, 11])
            big(ctx, "APR · JUL · DEC", 860, 86, az.GOLD_LT, u2)
            big(ctx, "SABSE SUPPORTIVE MAHINE", 965, 48, az.TEXT, u2, role="cond")
            for i, (lbl, col) in enumerate((("APR: GURU UCCH + SHUKRA UCCH", "#5EEAD4"), ("JUL: GURU 10TH + SHANI 6TH", "#FDE047"), ("DEC: GURU 11TH DHAN YOG", "#F472B6"))):
                uu = seg(t, 0.35 + i * 0.18, 1.05 + i * 0.18)
                pill(ctx, 540, 1120 + i * 130, 920, 84, lbl, az.TEXT, az.CARD_BG, col, uu, 30)
            big(ctx, "26 NOV KE BAAD INCOME WINDOW", 1540, 46, az.GOLD, u2, role="cond")

        elif k == "disclaimer":
            az.yantra_bg(ctx, 540, 700, 380, S.T, a=0.12, color=az.GOLD)
            az.kundli(ctx, 540, 700, 470, lagna="vrishchika", planets={1: ["Mo"]}, u=u1, highlight_houses=[1], title="")
            big(ctx, "8 = VRISHCHIK · CHANDRA RASHI", 1015, 34, az.CYAN, u2, role="cond")
            big(ctx, "CHANDRA RASHI KE LIYE", 1095, 60, az.GOLD_LT, u2)
            big(ctx, "AAM MARGDARSHAN", 1175, 54, az.TEXT, u2, role="cond")
            big(ctx, "POORI TASVEER", 1305, 60, az.GOLD_LT, u2)
            big(ctx, "JANAM KUNDLI MEIN HAI", 1385, 50, az.TEXT, u2, role="cond")
            big(ctx, "LAGNA · DASHA · GRAH", 1460, 40, az.GOLD, u2, role="cond")

        elif k == "disclaimer2":
            a2.draw_shield_2d(ctx, 540, 720, 190, S.T, u1, az.CYAN)
            big(ctx, "SIRF JAANKARI KE LIYE", 1130, 76, az.GOLD_LT, u2)
            big(ctx, "MANORANJAN KE LIYE", 1235, 52, az.TEXT, u2, role="cond")
            big(ctx, "KOI GUARANTEE NAHI", 1350, 64, az.GOLD, u2)
            big(ctx, "MEDICAL · LEGAL · FINANCIAL SALAAH NAHI", 1440, 38, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1535, 900, 84, "POORI TASVEER JANAM KUNDLI MEIN", az.TEXT, az.CARD_BG, az.CYAN, u2, 30)

        elif k == "finale":
            a2.draw_mandala_2d(ctx, 540, 780, 420, S.T, u1, az.GOLD, az.CYAN)
            az.zodiac_wheel(ctx, 540, 780, 310, S.T, active="vrishchika", rot_speed=0.0, u=u1)
            az.rashi_icon(ctx, 540, 780, 112, "vrishchika", t=S.T, u=u2, glow=True)
            big(ctx, "VRISHCHIK 2027", 1290, 86, az.GOLD_LT, u2)
            big(ctx, "JAI HANUMAN", 1385, 50, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1485, 940, 78, "COMMENT MEIN LIKHIYE: VRISHCHIK", az.TEXT, az.CARD_BG, az.GOLD, u2, 30)

        elif k == "follow":
            a2.draw_mandala_2d(ctx, 540, 820, 400, S.T, u1, az.GOLD, az.CYAN)
            az.zodiac_wheel(ctx, 540, 820, 300, S.T, active="vrishchika", rot_speed=0.0, u=u1)
            az.rashi_icon(ctx, 540, 820, 108, "vrishchika", t=S.T, u=u2, glow=True)
            big(ctx, "AGLI RASHI KE LIYE", 1300, 64, az.GOLD_LT, u2)
            big(ctx, "FOLLOW KIJIYE", 1400, 88, az.TEXT, u2)
            pill(ctx, 540, 1520, 880, 80, "VEDA ASTRO · VRISHCHIK 2027", az.TEXT, az.CARD_BG, az.GOLD, u2, 30)

        elif k == "consult":
            az.yantra_bg(ctx, 540, 1020, 380, S.T, a=0.10, color=az.GOLD)
            big(ctx, "LIKE · SHARE · SUBSCRIBE", 560, 66, az.GOLD_LT, u1)
            big(ctx, "PRIVATE CONSULTATION", 860, 72, az.TEXT, u2)
            big(ctx, "KE LIYE CALL KIJIYE", 955, 46, az.GOLD, u2, role="cond")
            for i, num in enumerate(("8918477611", "8910308012")):
                uu = seg(t, 0.35 + i * 0.22, 1.10 + i * 0.22)
                card_shadow(ctx, 190, 1060 + i * 190, 700, 140, 30, uu)
                rrect(ctx, 190, 1060 + i * 190, 700, 140, 30)
                fill(ctx, az.CARD_BG, 0.94 * uu, keep=True)
                stroke(ctx, az.GOLD if i == 0 else az.CYAN, 5, uu)
                text(ctx, num, 540, 1159 + i * 190, 86, az.GOLD_LT if i == 0 else az.TEXT,
                     "display", align="center", bold=True, a=uu, max_w=640,
                     shadow=("#000000", 4, 6, 0.70))
            pill(ctx, 540, 1525, 880, 84, "APPOINTMENT KE LIYE CALL KIJIYE", az.TEXT, az.CARD_BG, az.GOLD, u2, 32)

    return fn


SLIDES = [
    dict(kind="hero_wheel", pal="vrishchik_plum", seed=3, title="VRISHCHIK 2027 RASHIFAL", sub="JAL TATVA · MANGAL SWAMI"),
    dict(kind="hero_date", pal="crimson_slate", seed=7, title="EK ZARURI CHETAVANI", sub="ANT TAK DEKHIYE",
         d1="2 AUG", d2="2027", d3="SOMVAAR · KARKA MEIN GRAHAN", line1="NAUVEIN GHAR KA BADA DIN",
         accent="#FB7185", planet="surya"),
    dict(kind="tiles", pal="vrishchik_plum", seed=11, title="VRISHCHIK 2027: 3 BADI BAATEIN", sub="EK NAZAR MEIN", items=[
         ("NO SADE SATI", "NO DHAIYA · NO ASHTAMA SHANI", "shield", "#5EEAD4"),
         ("GURU 9-10-11", "BHAGYA · CAREER · DHAN YOG", "up", "#FDE047"),
         ("2 AUG ALERT", "SURYA GRAHAN · 9TH HOUSE", "warn", "#FB7185")], lsz=42, ssz=28,
         foot="BHAGYA + CAREER + INCOME: TRIPLE BONUS", accent="#FDE047", fy=1340),
    dict(kind="planet_hero", pal="aqua_jade", seed=17, title="SHANI 5TH HOUSE", sub="1 JAN – 3 JUN 2027", planet="shani",
         date_big="1 JAN – 3 JUN", line1="SHANI 5TH HOUSE", line2="PADHAI · PREM · SANTAN",
         badge="SABR RAKHIYE · JALDBAZI NAHI", accent="#5EEAD4", dsz=70, lsz=54, l2sz=48, bsz=32),
    dict(kind="hero_date", pal="aqua_jade", seed=23, title="SHANI 6TH HOUSE", sub="3 JUN – 20 OCT 2027",
         d1="3 JUN", d2="20 OCT 2027", d3="SHANI 6TH · MESHA MEIN", line1="COMPETITION · KARZ · SEHAT",
         accent="#5EEAD4", planet="shani"),
    dict(kind="tiles", pal="aqua_jade", seed=29, title="SHANI 6TH HOUSE", sub="3 JUN – 20 OCT 2027", items=[
         ("COMPETITION", "DUSHMAN PAR BHARI", "shield", "#5EEAD4"),
         ("KARZ", "UDHAAR SE RAHAT", "rupee", "#FDE047"),
         ("SEHAT", "ROUTINE MAZBOOT", "heart", "#FB7185")], lsz=44, ssz=30,
         foot="SABSE ACHHA STHAAN · SABR RAKHIYE", accent="#5EEAD4"),
    dict(kind="planet_hero", pal="amber_bronze", seed=31, title="SHANI KI WAPSI", sub="20 OCT 2027 SE", planet="shani",
         date_big="20 OCT 2027", line1="SHANI WAPAS 5TH HOUSE", line2="VAKRI 9 AUG – 24 DEC",
         badge="ROUTINE STHIR RAKHIYE", accent="#FBBF24", dsz=66, lsz=48, l2sz=46, bsz=32),
    dict(kind="planet_hero", pal="vrishchik_plum", seed=37, title="RAHU 3RD · KETU 9TH", sub="POORE SAAL 2027", planet="rahu",
         date_big="RAHU 3RD", line1="HIMMAT · COMMUNICATION", line2="KETU 9TH: MATBHED POSSIBLE",
         badge="POORE SAAL · EK HI AXIS", accent="#93C5FD", dsz=72, lsz=50, l2sz=44, bsz=32),
    dict(kind="tiles", pal="vrishchik_plum", seed=41, title="RAHU 3RD · KETU 9TH", sub="POORE SAAL 2027", items=[
         ("RAHU 3RD", "HIMMAT · MEDIA · SIBLINGS", "chat", "#93C5FD"),
         ("KETU 9TH", "GURU / FATHER SE MATBHED", "warn", "#C4B5FD")], lsz=46, ssz=30,
         foot="GHABRAAYE NAHI · PLAN KIJIYE", accent="#93C5FD"),
    dict(kind="planet_hero", pal="amber_bronze", seed=43, title="GURU 10TH HOUSE", sub="1 – 25 JAN 2027", planet="guru",
         date_big="1 – 25 JAN", line1="GURU 10TH · SIMHA MEIN", line2="CAREER PAR POORA FOCUS",
         badge="SHURUAAT MEIN HI SPEED", accent="#FBBF24", dsz=78, lsz=48, l2sz=46, bsz=32),
    dict(kind="planet_hero", pal="jade_champagne", seed=47, title="GURU 9TH HOUSE", sub="25 JAN – 26 JUN 2027", planet="guru",
         date_big="25 JAN – 26 JUN", line1="GURU 9TH · KARKA MEIN UCCH", line2="BHAGYA YOG · VIDESH YATRA",
         badge="SAAL KA SABSE SHUBH SAMAY", accent="#FDE047", dsz=64, lsz=46, l2sz=44, bsz=30),
    dict(kind="kundli_guru9", pal="jade_champagne", seed=53, title="KUNDLI: GURU 9TH", sub="GURU 9TH MEIN · 25 JAN–26 JUN"),
    dict(kind="tiles", pal="jade_champagne", seed=59, title="GURU 9TH KA ASAR", sub="25 JAN – 26 JUN 2027", items=[
         ("BHAGYA", "LUCK AAPKE SAATH", "spark", "#FDE047"),
         ("HIGHER EDUCATION", "PADHAI MEIN BADA KADAM", "book", "#67E8F9"),
         ("VIDESH YATRA", "SAFAR · VISA · FOREIGN LINK", "refresh", "#F472B6")], lsz=40, ssz=28,
         foot="UCCH GURU · BHAGYA YOG", accent="#FDE047"),
    dict(kind="planet_hero", pal="amber_bronze", seed=61, title="GURU 10TH HOUSE", sub="26 JUN – 26 NOV 2027", planet="guru",
         date_big="26 JUN – 26 NOV", line1="GURU 10TH · SIMHA MEIN", line2="PROMOTION · PEHCHAAN",
         badge="CAREER KI BADI WINDOW", accent="#FBBF24", dsz=64, lsz=48, l2sz=46, bsz=30),
    dict(kind="planet_hero", pal="jade_champagne", seed=67, title="GURU 11TH HOUSE", sub="26 NOV 2027 SE", planet="guru",
         date_big="26 NOV 2027+", line1="GURU 11TH · KANYA MEIN", line2="DHAN YOG · INCOME · NETWORK",
         badge="MANN KI MURAD PURI HOGI", accent="#FDE047", dsz=66, lsz=48, l2sz=44, bsz=30),
    dict(kind="tiles", pal="jade_champagne", seed=71, title="DHAN YOG", sub="26 NOV 2027 KE BAAD", items=[
         ("INCOME", "PAISA AUR MAUKE", "rupee", "#FDE047"),
         ("NETWORK", "DOST · SENIOR · CLIENTS", "family", "#5EEAD4"),
         ("WISHES", "MANN KI BAAT PURI", "spark", "#F472B6")], lsz=46, ssz=30,
         foot="GURU 11TH · SABSE BADI REWARD WINDOW", accent="#FDE047"),
    dict(kind="planet_hero", pal="vrishchik_plum", seed=73, title="SHUKRA UCCH MEENA MEIN", sub="15 APR – 10 MAY 2027", planet="shukra",
         date_big="15 APR – 10 MAY", line1="SHUKRA UCCH · 5TH HOUSE", line2="PREM · CREATIVITY · SANTAN",
         badge="RISHTON MEIN MADHUR SAMAY", accent="#F472B6", dsz=62, lsz=46, l2sz=44, bsz=30),
    dict(kind="planet_hero", pal="vrishchik_plum", seed=79, title="SHUKRA OWN SIGN", sub="4 – 28 JUN 2027", planet="shukra",
         date_big="4 – 28 JUN", line1="SHUKRA 7TH · VRISHABH MEIN", line2="RISHTE · PARTNERSHIP",
         badge="SHAADI KI BAAT AAGE BADH SAKTI HAI", accent="#F472B6", dsz=78, lsz=46, l2sz=44, bsz=28),
    dict(kind="tiles", pal="aqua_jade", seed=83, title="BUDH 3 BAAR VAKRI", sub="KAGZAAT · SIGNATURE NAHI", items=[
         ("9 FEB – 3 MAR", "PEHLA VAKRI", "doc", "#67E8F9"),
         ("10 JUN – 5 JUL", "DOOSRA VAKRI", "refresh", "#93C5FD"),
         ("7 – 28 OCT", "TEESRA VAKRI", "warn", "#FDE047")], lsz=42, ssz=30,
         foot="KAGZAAT TAB MAT SIGN KIJIYE", accent="#67E8F9"),
    dict(kind="tiles", pal="aqua_jade", seed=89, title="KAGZAAT SAMBHAALIYE", sub="BUDH VAKRI KE DAURAAN", items=[
         ("SIGNATURE", "BINA PADHE SIGN NAHI", "doc", "#FDE047"),
         ("KAGZAAT", "DO BAAR CHECK KIJIYE", "warn", "#FB7185")], lsz=44, ssz=30,
         foot="PEHLE PADHIYE · PHIR SIGN KIJIYE", accent="#FDE047"),
    dict(kind="planet_hero", pal="crimson_slate", seed=97, title="MANGAL VAKRI", sub="10 JAN – 1 APR 2027", planet="mangal",
         date_big="10 JAN – 1 APR", line1="MANGAL VAKRI · RASHI SWAMI", line2="JALDBAZI NAHI · SABR",
         badge="CAREER MEIN JALDBAZI NAHI", accent="#FB7185", dsz=66, lsz=46, l2sz=44, bsz=32),
    dict(kind="planet_hero", pal="crimson_slate", seed=101, title="MANGAL APNI RASHI MEIN", sub="8 OCT 2027 SE", planet="mangal",
         date_big="8 OCT 2027+", line1="MANGAL 1ST · VRISHCHIK MEIN", line2="HIMMAT · ENERGY DOUBLE",
         badge="APNA SAMAY · APNA DUM", accent="#FBBF24", dsz=66, lsz=46, l2sz=44, bsz=32),
    dict(kind="do_mangal", pal="vrishchik_plum", seed=103, title="KYA KAREIN?", sub="UPAY 1 · HAR MANGALVAAR"),
    dict(kind="care", pal="jade_champagne", seed=107, title="KYA KAREIN?", sub="UPAY 2 · GURUVAAR + SHANIVAAR", items=[
         ("GURUVAAR", "PEELE PHOOL · CHANA DAL", "leaf", "#FDE047"),
         ("SHANIVAAR", "HANUMAN CHALISA · TIL DEEPAK", "book", "#67E8F9"),
         ("SEVA AUR DAAN", "ZAROORATMAND KI MADAD", "heart", "#A3E635")]),
    dict(kind="donts", pal="crimson_slate", seed=109, title="KYA NA KAREIN?", sub="2027 MEIN INSE BACHEIN", items=[
         ("SATTA YA SPECULATIVE NIVESH", "RISKY NIVESH NAHI", "#FB7185"),
         ("BINA PADHE SIGN", "KAGZAAT PEHLE PADHIYE", "#FDE68A")], foot="YE LIST SAVE KAR LEIN"),
    dict(kind="donts", pal="crimson_slate", seed=113, title="KYA NA KAREIN?", sub="AUR BHI SAAVDHAANI", items=[
         ("2 AUG KO BADA CAREER / VIDESH FAISLA", "US DIN BILKUL NAHI", "#FB7185"),
         ("GUSSE MEIN BADA KADAM", "SHANT RAHIYE · SOCHIYE", "#FDE68A")], foot="YE LIST SAVE KAR LEIN"),
    dict(kind="months", pal="jade_champagne", seed=127, title="BEST MONTHS", sub="APR · JUL · DEC"),
    dict(kind="tiles", pal="jade_champagne", seed=131, title="SAAL KA SAAR", sub="3 WINDOWS YAAD RAKHIYE", items=[
         ("BHAGYA", "25 JAN – 26 JUN · GURU 9TH", "spark", "#FDE047"),
         ("CAREER", "26 JUN – 26 NOV · GURU 10TH", "up", "#FBBF24"),
         ("DHAN", "26 NOV KE BAAD · GURU 11TH", "rupee", "#5EEAD4")], lsz=44, ssz=28,
         foot="SHANI 6TH: 3 JUN – 20 OCT", accent="#FDE047"),
    dict(kind="disclaimer", pal="vrishchik_plum", seed=137, title="AAM MARGDARSHAN", sub="CHANDRA RASHI"),
    dict(kind="disclaimer2", pal="vrishchik_plum", seed=139, title="ZARURI BAAT", sub="JAANKARI · MANORANJAN"),
    dict(kind="finale", pal="vrishchik_plum", seed=149, title="VRISHCHIK 2027 RASHIFAL", sub="COMMENT & FOLLOW"),
    dict(kind="follow", pal="vrishchik_plum", seed=151, title="VRISHCHIK 2027 RASHIFAL", sub="AGLI RASHI"),
    dict(kind="consult", pal="vrishchik_plum", seed=157, title="VEDA ASTRO", sub="PRIVATE CONSULTATION"),
]

NAMES = [
    "Vrishchik 2027 Hook", "2 Aug Open Loop", "Three Big Points", "Shani 5th Jan-Jun",
    "Shani 6th Jun-Oct", "Shani 6th Benefits", "Shani Back 5th Oct", "Rahu 3rd Ketu 9th",
    "Rahu Ketu Axis", "Guru 10th Jan", "Guru 9th Jan-Jun", "Kundli Guru 9th",
    "Guru 9th Effect", "Guru 10th Jun-Nov", "Guru 11th Nov", "Dhan Yog Tiles",
    "Shukra Exalted", "Shukra Own Sign Jun", "Budh 3 Retro", "Documents Caution",
    "Mangal Retro", "Mangal Own Sign Oct", "Upay Mangalvaar Hanuman", "Upay Guruvaar Shanivaar",
    "Kya Na Karein A", "Kya Na Karein B", "Best Months Apr Jul Dec", "Saal Ka Saar",
    "Chandra Rashi Note", "Zaruri Baat Disclaimer", "Vrishchik 2027 Finale", "Agli Rashi Follow", "Private Consultation",
]
assert len(SLIDES) == len(NAMES) == 33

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
film.bed("pulse", T[11].start, T[12].start, 0.11)
film.bed("fire", T[13].start, T[14].start, 0.09)
for b in B[1:-1]:
    film.cue(max(b - 0.09, 0.0), "whoosh", dur=0.42, gain=0.38)
for idx, freq in [
    (1, 392), (2, 523), (3, 660), (4, 587), (5, 330), (6, 660), (7, 587), (8, 440), (9, 523),
    (10, 660), (11, 740), (12, 784), (13, 880), (14, 660), (15, 587), (16, 660),
    (17, 740), (18, 587), (19, 440), (20, 330), (21, 294), (22, 330), (23, 660),
    (24, 587), (25, 392), (26, 392), (27, 660), (28, 784), (29, 392), (30, 528), (31, 880), (32, 660),
]:
    film.cue(B[idx] + 0.15, "chime", freq=freq, gain=0.38)
film.cue(B[11] - 0.9, "riser", dur=0.9, gain=0.40)

if __name__ == "__main__":
    film.run()
