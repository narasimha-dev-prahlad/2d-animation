import sys
from math import cos, sin, pi
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL / "scripts"))

from techcm import *
from techcm import astro as az, astro_2d as a2

# Dhanu (Sagittarius) 2027 Rashifal - 31 slides, native 9:16 1080x1920, Roman Hinglish + Hindi voice (Maahir, ElevenLabs; 2:58 target voice_258.mp3).
# crisp_astro finish (bloom=0) keeps text razor sharp; solid offset drop shadows only (no blurry glow).
# Structure: no Sade Sati hook, 2 Aug open loop, Shani 5-6-5, Rahu/Ketu, Guru 10-9-10-11, Shukra ucch/own, Budh retro, Mangal, DO/DON'T, best months.
a2.register_palettes()
az.PALETTES["dhanu_plum"] = dict(
    SKY_TOP="#140A1F", SKY_MID="#2A1240", SKY_LOW="#4A1A2E",
    NEB_A="#FB923C", NEB_B="#F43F5E", NEB_C="#0EA5E9",
    GOLD="#FBBF24", GOLD_LT="#FEF3C7", GOLD_DK="#B45309",
    ACCENT="#FDBA74", CYAN="#67E8F9", TEXT="#FFF7ED", MUTED="#E7C9D8",
    GOOD="#34D399", WARN="#FB7185", CARD_BG="#221030", CARD_LINE="#FDBA74",
)

T = Timing.load(HERE / "timing_258.json")
assert len(T) == 37, f"expected 37 aligned sentences, got {len(T)}"
VOICE_END = T[-1].end + 0.55
END = VOICE_END
W_, H_ = 1080, 1920


def fr(i, f):
    return T[i].start + f * (T[i].end - T[i].start)


# 32 boundaries -> 31 slides pinned to timing_258.json (37 sentences, 177.99 s voice)
B = [
    0.0, T[1].start, T[2].start, T[4].start, T[6].start, T[7].start, T[8].start,
    T[9].start, T[11].start, T[12].start, T[14].start, T[15].start, T[16].start,
    T[17].start, T[18].start, fr(18, .55), T[19].start, T[20].start, T[22].start,
    T[23].start, T[25].start, T[27].start, T[28].start, T[29].start, T[31].start,
    fr(32, .55), T[33].start, T[34].start, fr(34, .5), T[35].start, T[36].start, END,
]
assert len(B) == 32, len(B)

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
            az.zodiac_wheel(ctx, 540, 850, 330, S.T, active="dhanu", rot_speed=0.06, u=u1)
            az.rashi_icon(ctx, 540, 850, 118, "dhanu", t=S.T, u=u2, glow=True)
            big(ctx, "NO SADE SATI", 1355, 76, az.GOLD_LT, u2)
            big(ctx, "MAHA BHAGYA YOG?", 1450, 70, az.TEXT, u2)
            pill(ctx, 540, 1510, 900, 84, "26 JUN LUCKY · 2 AUG ALERT · NO DHAIYA", az.TEXT, az.CARD_BG, az.CYAN, u2, 30)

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
            az.kundli(ctx, 540, 885, 560, lagna="dhanu", planets={9: ["Gu"]}, u=u1, highlight_houses=[9], title="")
            big(ctx, "GURU 9TH MEIN", 560, 40, az.GOLD_LT, u1, role="cond")
            for i, (lbl, col) in enumerate((("BHAGYA", "#FDE047"), ("VIDYA", "#67E8F9"), ("VIDESH YATRA", "#FB7185"))):
                uu = seg(t, 0.30 + i * 0.12, 0.95 + i * 0.12)
                pill(ctx, 200 + i * 340, 1270, 310, 86, lbl, "#0B1220", col, "#FFFBEB", uu, 32)
            big(ctx, "BHAGYA YOG", 1410, 60, az.GOLD_LT, u2)
            big(ctx, "SIMHA (9) = 9TH HOUSE · 26 JUN–26 NOV", 1485, 36, az.TEXT, u2, role="cond")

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
            az.kundli(ctx, 540, 700, 470, lagna="dhanu", planets={1: ["Mo"]}, u=u1, highlight_houses=[1], title="")
            big(ctx, "9 = DHANU · CHANDRA RASHI", 1015, 34, az.CYAN, u2, role="cond")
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
            az.zodiac_wheel(ctx, 540, 780, 310, S.T, active="dhanu", rot_speed=0.0, u=u1)
            az.rashi_icon(ctx, 540, 780, 112, "dhanu", t=S.T, u=u2, glow=True)
            big(ctx, "DHANU 2027", 1290, 86, az.GOLD_LT, u2)
            big(ctx, "JAI GURU DEV", 1385, 50, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1485, 940, 78, "COMMENT MEIN LIKHIYE: DHANU", az.TEXT, az.CARD_BG, az.GOLD, u2, 30)

        elif k == "follow":
            a2.draw_mandala_2d(ctx, 540, 820, 400, S.T, u1, az.GOLD, az.CYAN)
            az.zodiac_wheel(ctx, 540, 820, 300, S.T, active="dhanu", rot_speed=0.0, u=u1)
            az.rashi_icon(ctx, 540, 820, 108, "dhanu", t=S.T, u=u2, glow=True)
            big(ctx, "AGLI RASHI KE LIYE", 1300, 64, az.GOLD_LT, u2)
            big(ctx, "FOLLOW KIJIYE", 1400, 88, az.TEXT, u2)
            pill(ctx, 540, 1520, 880, 80, "VEDA ASTRO · DHANU 2027", az.TEXT, az.CARD_BG, az.GOLD, u2, 30)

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
    dict(kind="hero_wheel", pal="dhanu_plum", seed=3, title="DHANU 2027 RASHIFAL", sub="AGNI TATVA \u00b7 GURU SWAMI"),
    dict(kind="hero_date", pal="amber_bronze", seed=7, title="EK BADI KHUSHKHABRI", sub="ANT TAK DEKHIYE",
         d1="26 JUN", d2="2027", d3="GURU 9TH \u00b7 SIMHA MEIN", line1="MAHA BHAGYA YOG SHURU",
         accent="#FDE047", planet="guru"),
    dict(kind="tiles", pal="dhanu_plum", seed=11, title="DHANU 2027: 3 BADI BAATEIN", sub="EK NAZAR MEIN", items=[
         ("NO SADE SATI", "NO DHAIYA \u00b7 RELIEF", "shield", "#5EEAD4"),
         ("GURU 9TH YOG", "26 JUN \u2013 26 NOV BHAGYA", "spark", "#FDE047"),
         ("2 AUG ALERT", "SURYA GRAHAN \u00b7 8TH HOUSE", "warn", "#FB7185")], lsz=42, ssz=28,
         foot="DHO DATE YAAD RAKHIYE", accent="#FDE047", fy=1340),
    dict(kind="planet_hero", pal="aqua_jade", seed=17, title="SHANI 4TH HOUSE", sub="1 JAN \u2013 3 JUN 2027", planet="shani",
         date_big="1 JAN\u20133 JUN", line1="SHANI 4TH \u00b7 MEENA MEIN", line2="GHAR \u00b7 MAA \u00b7 PROPERTY",
         badge="KAGZAAT SAMBHAALIYE", accent="#5EEAD4", dsz=70, lsz=54, l2sz=48, bsz=32),
    dict(kind="tiles", pal="aqua_jade", seed=19, title="SHANI 4TH HOUSE", sub="1 JAN \u2013 3 JUN 2027", items=[
         ("GHAR AUR MAA", "ZIMMEDARI BADHEGI", "lotus", "#5EEAD4"),
         ("KAGZAAT", "SAMBHAL KE RAKHIYE", "doc", "#FDE047"),
         ("LOAN / REGISTRY", "JALDBAZI MEIN FAISLA NAHI", "warn", "#FB7185")], lsz=42, ssz=28,
         foot="GHAR KE FAISLE SABR SE", accent="#5EEAD4"),
    dict(kind="hero_date", pal="aqua_jade", seed=23, title="SHANI 5TH HOUSE", sub="3 JUN \u2013 20 OCT 2027",
         d1="3 JUN", d2="20 OCT 2027", d3="SHANI 5TH \u00b7 MESHA MEIN", line1="PADHAI \u00b7 SANTAN \u00b7 PREM",
         accent="#5EEAD4", planet="shani"),
    dict(kind="tiles", pal="aqua_jade", seed=29, title="SHANI 5TH HOUSE", sub="JUNE SE OCTOBER TAK", items=[
         ("PADHAI", "MEHNAT LAGEGI", "book", "#67E8F9"),
         ("SANTAN", "SABR AUR DHYAN", "heart", "#FB7185"),
         ("ROMANCE", "RISHTON MEIN SABR", "spark", "#FDE047")], lsz=44, ssz=30,
         foot="JUNE\u2013OCTOBER: MEHNAT KA SAMAY", accent="#5EEAD4"),
    dict(kind="planet_hero", pal="amber_bronze", seed=31, title="SHANI VAKRI \u00b7 WAPSI", sub="9 AUG SE VAKRI \u00b7 20 OCT WAPSI", planet="shani",
         date_big="20 OCT 2027", line1="SHANI WAPAS 4TH HOUSE", line2="AUGUST SE VAKRI",
         badge="AAKHRI MAHINE GHAR MEIN SAVDHAANI", accent="#FBBF24", dsz=64, lsz=48, l2sz=46, bsz=28),
    dict(kind="tiles", pal="aqua_jade", seed=37, title="NO SADE SATI", sub="DHAIYA BHI NAHI", items=[
         ("NO SADE SATI", "DHANU PAR YE NAHI HAI", "shield", "#34D399"),
         ("NO DHAIYA", "RELIEF KE SAATH AAGE", "spark", "#67E8F9"),
         ("NEEV MAZBOOT", "SHANI TOD NAHI RAHA", "up", "#FDE047")], lsz=44, ssz=30,
         foot="DISCIPLINE \u00b7 NO SHORTCUT", accent="#34D399"),
    dict(kind="planet_hero", pal="amber_bronze", seed=41, title="GURU 9TH HOUSE", sub="1 \u2013 25 JAN 2027", planet="guru",
         date_big="1 \u2013 25 JAN", line1="GURU 9TH \u00b7 SIMHA MEIN", line2="BHAGYA KA PEHLA SUPPORT",
         badge="SAAL KI SHURUAAT MEIN RAHAT", accent="#FBBF24", dsz=78, lsz=50, l2sz=44, bsz=32),
    dict(kind="planet_hero", pal="jade_champagne", seed=43, title="GURU UCCH \u00b7 8TH HOUSE", sub="25 JAN \u2013 26 JUN 2027", planet="guru",
         date_big="25 JAN\u201326 JUN", line1="UCCH GURU \u00b7 KARKA MEIN", line2="ACHANAK LAABH KE YOG",
         badge="PAISA MILEGA \u00b7 KHARCH BHI", accent="#FDE047", dsz=64, lsz=48, l2sz=46, bsz=32),
    dict(kind="tiles", pal="jade_champagne", seed=47, title="GURU 8TH HOUSE", sub="ACHANAK LAABH + SAVDHAANI", items=[
         ("ACHANAK LAABH", "PURANI VASOO / INSURANCE", "rupee", "#FDE047"),
         ("KHARCH", "IN-LAWS PAR NAZAR", "warn", "#FB7185"),
         ("SEHAT", "CHECKUP MAT TALTE", "heart", "#5EEAD4")], lsz=42, ssz=28,
         foot="LAABH BHI \u00b7 SAVDHAANI BHI", accent="#FDE047"),
    dict(kind="hero_date", pal="jade_champagne", seed=53, title="MAHA BHAGYA YOG", sub="26 JUN \u2013 26 NOV 2027",
         d1="26 JUN", d2="2027", d3="GURU 9TH \u00b7 SIMHA MEIN", line1="KISMAT KA TAALA KHULEGA",
         accent="#FDE047", planet="guru"),
    dict(kind="kundli_guru9", pal="jade_champagne", seed=59, title="KUNDLI: GURU 9TH", sub="GURU 9TH MEIN \u00b7 26 JUN\u201326 NOV"),
    dict(kind="planet_hero", pal="amber_bronze", seed=61, title="GURU 9TH HOUSE", sub="26 JUN \u2013 26 NOV 2027", planet="guru",
         date_big="26 JUN\u201326 NOV", line1="GURU 9TH \u00b7 SIMHA MEIN", line2="CAREER MEIN NAYI PEHCHAAN",
         badge="SAAL KA SABSE SHUBH SAMAY", accent="#FBBF24", dsz=64, lsz=48, l2sz=44, bsz=30),
    dict(kind="tiles", pal="jade_champagne", seed=67, title="GURU 9TH KA PHAL", sub="26 JUN \u2013 26 NOV 2027", items=[
         ("CAREER", "NAYI PEHCHAAN", "up", "#FDE047"),
         ("HIGHER EDUCATION", "GURU KA SAATH", "book", "#67E8F9"),
         ("VIDESH YATRA", "BADE FAISLE KA SAMAY", "refresh", "#F472B6")], lsz=38, ssz=28,
         foot="YE SABSE BADI WINDOW HAI", accent="#FDE047"),
    dict(kind="planet_hero", pal="amber_bronze", seed=71, title="GURU 10TH HOUSE", sub="26 NOV 2027 SE", planet="guru",
         date_big="26 NOV 2027+", line1="GURU 10TH \u00b7 KANYA MEIN", line2="PROMOTION \u00b7 ZIMMEDARI",
         badge="KAAM MEIN BADHOTTARI HOGI", accent="#FBBF24", dsz=66, lsz=48, l2sz=44, bsz=30),
    dict(kind="tiles", pal="amber_bronze", seed=73, title="GURU 10TH KA PHAL", sub="DECEMBER MEIN PHAL", items=[
         ("PROMOTION", "MEHNAT KA PHAL", "up", "#FBBF24"),
         ("ZIMMEDARI", "BADI JIMMEWARI MILEGI", "shield", "#5EEAD4"),
         ("DECEMBER", "MEHNAT RANG LAAYEGI", "spark", "#FDE047")], lsz=44, ssz=28,
         foot="BOSS SE EGO CLASH NAHI", accent="#FBBF24"),
    dict(kind="planet_hero", pal="dhanu_plum", seed=79, title="RAHU 2ND \u00b7 KETU 8TH", sub="POORE SAAL 2027", planet="rahu",
         date_big="RAHU 2ND", line1="RAHU 2ND \u00b7 KETU 8TH", line2="PAISA \u00b7 KHARCH \u00b7 SANTULAN",
         badge="POORE SAAL EK HI AXIS", accent="#93C5FD", dsz=72, lsz=50, l2sz=44, bsz=32),
    dict(kind="tiles", pal="dhanu_plum", seed=83, title="RAHU 2ND \u00b7 KETU 8TH", sub="POORE SAAL 2027", items=[
         ("PAISA AAYEGA", "PAR KHARCH BHI BADHEGA", "rupee", "#93C5FD"),
         ("PARTNER SE BAAT", "PAISE KI BAAT KHULKAR", "chat", "#5EEAD4"),
         ("SEHAT CHECKUP", "TALTE MAT", "heart", "#FB7185")], lsz=42, ssz=28,
         foot="FAMILY MEIN SANTULAN RAKHIYE", accent="#93C5FD"),
    dict(kind="hero_date", pal="crimson_slate", seed=89, title="2 AUGUST CHETAVANI", sub="ANT TAK DHYAN SE SUNIYE",
         d1="2 AUG", d2="2027", d3="SOMVAAR \u00b7 KARKA MEIN GRAHAN", line1="8TH HOUSE KA BADA DIN",
         accent="#FB7185", planet="surya"),
    dict(kind="tiles", pal="crimson_slate", seed=97, title="2 AUGUST KO KYA NAHI", sub="SURYA GRAHAN \u00b7 8TH HOUSE", items=[
         ("INSURANCE", "US DIN BADA KADAM NAHI", "shield", "#FB7185"),
         ("JOINT MONEY", "JOINT PAISA MAT LAGAIYE", "rupee", "#FDE68A"),
         ("BADA NIVESH", "2 AUG KO BILKUL NAHI", "warn", "#FB7185")], lsz=44, ssz=28,
         foot="US DIN SABR HI SURAKSHA", accent="#FB7185"),
    dict(kind="tiles", pal="aqua_jade", seed=101, title="BUDH 3 BAAR VAKRI", sub="CONTRACTS DHYAN SE PADHIYE", items=[
         ("FEBRUARY", "BUDH VAKRI KA DAUR", "doc", "#67E8F9"),
         ("JUNE", "CONTRACTS PHIR PADHIYE", "refresh", "#93C5FD"),
         ("OCTOBER", "SIGN SE PEHLE JAANCH", "warn", "#FDE047")], lsz=44, ssz=30,
         foot="KAGZAAT BINA PADHE SIGN NAHI", accent="#67E8F9"),
    dict(kind="care", pal="jade_champagne", seed=103, title="KYA KAREIN?", sub="UPAY \u00b7 GURUVAAR + SHANIVAAR", items=[
         ("GURUVAAR", "VISHNU JI \u00b7 PEELE PHOOL", "leaf", "#FDE047"),
         ("SHANIVAAR", "HANUMAN CHALISA \u00b7 TIL DEEPAK", "book", "#67E8F9"),
         ("CHANE KI DAL", "GURUVAAR KO DAAN", "heart", "#A3E635")]),
    dict(kind="donts", pal="crimson_slate", seed=107, title="KYA NA KAREIN?", sub="2027 MEIN INSE BACHEIN", items=[
         ("SATTA / SPECULATION", "RISKY NIVESH BILKUL NAHI", "#FB7185"),
         ("SHORTCUT", "SHORTCUT SE DOOR RAHIYE", "#FDE68A")], foot="YE LIST SAVE KAR LEIN"),
    dict(kind="donts", pal="crimson_slate", seed=109, title="KYA NA KAREIN?", sub="AUR BHI SAAVDHAANI", items=[
         ("BINA PADHE SIGN", "KAGZAAT PEHLE PADHIYE", "#FB7185"),
         ("2 AUG BADA NIRNAY", "US DIN BILKUL NAHI", "#FDE68A")], foot="YE LIST SAVE KAR LEIN"),
    dict(kind="disclaimer", pal="dhanu_plum", seed=113, title="AAM MARGDARSHAN", sub="CHANDRA RASHI"),
    dict(kind="finale", pal="dhanu_plum", seed=127, title="DHANU 2027 RASHIFAL", sub="COMMENT & FOLLOW"),
    dict(kind="follow", pal="dhanu_plum", seed=131, title="DHANU 2027 RASHIFAL", sub="AGLI RASHI"),
    dict(kind="disclaimer2", pal="dhanu_plum", seed=137, title="ZARURI BAAT", sub="JAANKARI \u00b7 MANORANJAN"),
    dict(kind="consult", pal="dhanu_plum", seed=139, title="VEDA ASTRO", sub="PRIVATE CONSULTATION"),
]

NAMES = [
    "Dhanu 2027 Hook", "26 Jun Khushkhabri", "Three Big Points", "Shani 4th Jan-Jun",
    "Shani 4th Effects", "Shani 5th Jun-Oct", "Shani 5th Mehnat", "Shani Vakri Wapsi",
    "No Sade Sati", "Guru 9th Jan", "Guru Ucch 8th", "Guru 8th Effects",
    "Maha Bhagya Yog 26 Jun", "Kundli Guru 9th", "Guru 9th Simha", "Guru 9th Phal",
    "Guru 10th Nov", "Guru 10th December", "Rahu 2nd Ketu 8th", "Nodes Effects",
    "2 Aug Grahan Alert", "2 Aug Donts", "Budh 3 Vakri", "Upay Guruvaar Shanivaar",
    "Kya Na Karein A", "Kya Na Karein B", "Chandra Rashi Note", "Dhanu 2027 Finale",
    "Agli Rashi Follow", "Zaruri Baat Disclaimer", "Private Consultation",
]
assert len(SLIDES) == len(NAMES) == 31

film = Film(preset="shorts", finish="crisp_astro", fade_in=0.45, fade_out=0.65)


def progress_bar(ctx, T_now, fi):
    a2.progress_bar(ctx, T_now, END)


film.overlay(progress_bar)

for i, cfg in enumerate(SLIDES):
    film.scene(B[i], B[i + 1], draw_slide(i, cfg), name=NAMES[i],
               trans=TRANS[i % len(TRANS)] if i else "cut", td=0.28)

film.voice("voice_258.mp3")
film.bed("cosmic", 0, END, 0.40).bed("tanpura", 0, END, 0.22)
film.bed("pulse", T[25].start, T[27].start, 0.10)
film.bed("pulse", T[14].start, T[15].start, 0.11)
film.bed("fire", T[29].start, T[31].start, 0.09)
for b in B[1:-1]:
    film.cue(max(b - 0.09, 0.0), "whoosh", dur=0.42, gain=0.38)
for idx, freq in enumerate([392,523,660,587,330,660,587,440,523,660,740,784,880,660,587,660,740,587,440,330,294,330,660,587,392,392,660,784,392,528], start=1):
    film.cue(B[idx] + 0.15, "chime", freq=freq, gain=0.38)
film.cue(B[11] - 0.9, "riser", dur=0.9, gain=0.40)

if __name__ == "__main__":
    film.run()
