import sys
from math import sin, pi
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL / "scripts"))

from techcm import *
from techcm import astro as az, astro_2d as a2

# Makar (Capricorn) 2027 Rashifal — 26 slides, native 9:16 1080x1920, Hinglish text + Hindi voice.
# Voice: Maahir – Clear & Deep Mythology Guide (ElevenLabs, user-supplied, 122.28 s, 22 sentences).
# crisp_astro finish (bloom=0) keeps flat-2D text razor sharp.
a2.register_palettes()
az.PALETTES["makar_night"] = dict(
    SKY_TOP="#05081A", SKY_MID="#101B44", SKY_LOW="#1F2F6B",
    NEB_A="#3B82F6", NEB_B="#06B6D4", NEB_C="#8B5CF6",
    GOLD="#FCD34D", GOLD_LT="#FEF9C3", GOLD_DK="#B45309",
    ACCENT="#38BDF8", CYAN="#7DD3FC", TEXT="#F8FAFC", MUTED="#A5C3E8",
    GOOD="#34D399", WARN="#FB7185", CARD_BG="#0B1440", CARD_LINE="#FCD34D",
)
az.PALETTES["makar_bronze"] = dict(
    SKY_TOP="#160D04", SKY_MID="#2B1A07", SKY_LOW="#45290B",
    NEB_A="#D97706", NEB_B="#CA8A04", NEB_C="#0D9488",
    GOLD="#FBBF24", GOLD_LT="#FEF3C7", GOLD_DK="#92400E",
    ACCENT="#FDE047", CYAN="#67E8F9", TEXT="#FFFBEB", MUTED="#E8CFA5",
    GOOD="#A3E635", WARN="#FB7185", CARD_BG="#211205", CARD_LINE="#FBBF24",
)
az.PALETTES["makar_rose"] = dict(
    SKY_TOP="#12060B", SKY_MID="#250B15", SKY_LOW="#3B1320",
    NEB_A="#BE123C", NEB_B="#EA580C", NEB_C="#4F46E5",
    GOLD="#FDE68A", GOLD_LT="#FFFBEB", GOLD_DK="#A16207",
    ACCENT="#FB7185", CYAN="#93C5FD", TEXT="#FFF1F2", MUTED="#E8BAC4",
    GOOD="#34D399", WARN="#FB7185", CARD_BG="#1B0910", CARD_LINE="#FB7185",
)

T = Timing.load(HERE / "timing.json")
END = 122.95
W_, H_ = 1080, 1920

# 27 boundaries -> 26 slides, pinned to measured speech starts/silence gaps of the voiceover.
B = [
    0.00, T[1].start, 9.10, T[2].start, T[3].start,
    21.15, 25.40, 32.17, 35.15, 40.95, 44.70, 49.45, 53.10,
    56.97, 60.72, 65.42, 69.60, 73.84, 79.29, 84.91,
    88.04, 93.65, 96.83, 102.21, 106.40, 110.95, END,
]
assert len(B) == 27, len(B)
TRANS = ["fade", "whip", "zoom", "iris"]


def bg(ctx, t, pal, seed, glow_color=None):
    az.set_palette(pal)
    az.cosmos(ctx, t, pal=pal, seed=seed)
    az.yantra_bg(ctx, W_ / 2, 960, 430, t, a=0.09, color=glow_color or az.ACCENT)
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


def pill(ctx, cx, cy, w, h, label, fg, bgc, border, u, sz=36):
    if u <= 0.01:
        return
    rrect(ctx, cx - w / 2 + 5, cy - h / 2 + 7, w, h, h / 2)
    src(ctx, "#000000", 0.45 * u); ctx.fill()
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, h / 2)
    fill(ctx, bgc, 0.94 * u, keep=True)
    stroke(ctx, border, 4, u)
    text(ctx, label, cx, cy + sz * 0.34, sz, fg, "cond", align="center", bold=True, a=u, max_w=w - 36,
         shadow=("#000000", 2, 3, 0.50))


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
    elif kind == "shield":
        ctx.move_to(0, -0.82); ctx.line_to(0.66, -0.54); ctx.line_to(0.56, 0.28); ctx.line_to(0, 0.84)
        ctx.line_to(-0.56, 0.28); ctx.line_to(-0.66, -0.54); ctx.close_path(); ctx.stroke()
        ctx.move_to(-0.26, 0.0); ctx.line_to(-0.04, 0.24); ctx.line_to(0.32, -0.22); ctx.stroke()
    elif kind == "spark":
        for i in range(8):
            ang = i * TAU / 8
            r1 = 0.16 if i % 2 == 0 else 0.20
            r2 = 0.80 if i % 2 == 0 else 0.42
            ctx.move_to(sin(ang) * r1, -sin(ang + pi / 2) * r1)
            ctx.line_to(sin(ang) * r2, -sin(ang + pi / 2) * r2)
        ctx.stroke()
        ctx.arc(0, 0, 0.14, 0, TAU); ctx.fill()
    elif kind == "moon":
        ctx.arc(-0.08, 0, 0.74, 0.62, 5.66); ctx.stroke()
        ctx.arc(0.20, -0.08, 0.56, 2.25, 4.05); ctx.stroke()
    elif kind == "doc":
        rrect(ctx, -0.56, -0.74, 1.12, 1.48, 0.12); ctx.stroke()
        for yy in (-0.34, -0.06, 0.22, 0.48):
            ctx.move_to(-0.34, yy); ctx.line_to(0.34, yy); ctx.stroke()
    elif kind == "cross":
        ctx.arc(0, 0, 0.78, 0, TAU); ctx.stroke()
        ctx.move_to(-0.32, -0.32); ctx.line_to(0.32, 0.32); ctx.stroke()
        ctx.move_to(0.32, -0.32); ctx.line_to(-0.32, 0.32); ctx.stroke()
    elif kind == "rupee":
        ctx.arc(0, 0, 0.72, 0, TAU); ctx.stroke()
        ctx.move_to(-0.28, -0.32); ctx.line_to(0.28, -0.32); ctx.stroke()
        ctx.move_to(-0.28, -0.08); ctx.line_to(0.28, -0.08); ctx.stroke()
        ctx.move_to(-0.08, -0.32); ctx.arc(-0.04, -0.10, 0.22, -pi / 2, pi / 2); ctx.stroke()
        ctx.move_to(-0.22, 0.08); ctx.line_to(0.24, 0.44); ctx.stroke()
    elif kind == "heart":
        ctx.move_to(0, 0.72)
        ctx.curve_to(-0.95, 0.05, -0.62, -0.72, 0, -0.22)
        ctx.curve_to(0.62, -0.72, 0.95, 0.05, 0, 0.72)
        ctx.stroke()
    elif kind == "leaf":
        ctx.move_to(0, 0.76); ctx.curve_to(-0.62, 0.22, -0.52, -0.56, 0, -0.78)
        ctx.curve_to(0.52, -0.56, 0.62, 0.22, 0, 0.76); ctx.stroke()
        ctx.move_to(0, 0.62); ctx.line_to(0, -0.62); ctx.stroke()
        ctx.move_to(0, 0.18); ctx.line_to(-0.26, -0.08); ctx.stroke()
        ctx.move_to(0, -0.08); ctx.line_to(0.26, -0.34); ctx.stroke()
    elif kind == "warn":
        ctx.move_to(0, -0.76); ctx.line_to(0.76, 0.64); ctx.line_to(-0.76, 0.64); ctx.close_path(); ctx.stroke()
        ctx.move_to(0, -0.26); ctx.line_to(0, 0.20); ctx.stroke()
        ctx.arc(0, 0.42, 0.08, 0, TAU); ctx.fill()
    elif kind == "lotus":
        for ang in (-0.9, -0.45, 0, 0.45, 0.9):
            ctx.save(); ctx.rotate(ang); ell(ctx, 0, -0.38, 0.20, 0.50); ctx.stroke(); ctx.restore()
        ctx.arc(0, 0.22, 0.42, 0.15, pi - 0.15); ctx.stroke()
    else:
        ctx.arc(0, 0, 0.62, 0, TAU); ctx.stroke()
    ctx.restore()


def card_shadow(ctx, x, y, w, h, r, u, dx=7, dy=9, a=0.45):
    rrect(ctx, x + dx, y + dy, w, h, r)
    src(ctx, "#000000", a * u); ctx.fill()


def tile_row(ctx, y, w, h, label, sub, kind, col, u, lsz=46, ssz=28):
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
    # small animated spark accent on the right edge of each tile
    tw = 0.5 + 0.5 * sin(u * 9.0)
    ctx.arc(x + w - 58, yy + h / 2, 7 + 2 * tw, 0, TAU)
    src(ctx, col, 0.35 + 0.35 * tw * u); ctx.fill()


def draw_eclipse(ctx, cx, cy, r, t, S):
    """Flat 2D solar eclipse: the shadow disc slides across the sun and settles dead center."""
    e = ease_out(seg(t, 0.22, 1.30), 2)
    a2.draw_planet_2d(ctx, "surya", cx, cy, r, S.T, 1.0, bob=4)
    # corona sparks
    for i in range(12):
        ang = i * TAU / 12 + t * 0.25
        rr = r * 1.32 + 6 * sin(t * 2.0 + i)
        a2.spark_2d(ctx, cx + sin(ang) * rr, cy - sin(ang + pi / 2) * rr, 9 + (i % 3) * 4,
                    az.GOLD_LT, 0.35 + 0.25 * sin(t * 2.4 + i))
    # sliding dark disc (moon)
    mx = cx + 300 * (1.0 - e)
    ctx.arc(mx, cy, r * 1.02, 0, TAU)
    src(ctx, "#070912", 0.97); ctx.fill()
    ctx.arc(mx, cy, r * 1.02, 0, TAU)
    src(ctx, az.GOLD, 0.9); ctx.set_line_width(5); ctx.stroke()
    # diamond-ring glint once centered
    if e > 0.9:
        a2.spark_2d(ctx, cx - r * 0.98, cy - r * 0.26, 26 * (e - 0.9) / 0.1, az.GOLD_LT, 0.95)


def draw_slide(idx, cfg):
    def fn(ctx, t, S):
        bg(ctx, S.T, cfg["pal"], cfg["seed"], cfg.get("color"))
        banner(ctx, t, cfg["title"], cfg["sub"], cfg.get("color"))
        u1 = ease_out(seg(t, 0.05, 0.55), 3)
        u2 = ease_out(seg(t, 0.18, 0.80), 3)
        k = cfg["kind"]

        if k == "hero_wheel":
            a2.draw_mandala_2d(ctx, 540, 850, 430, S.T, u1, az.GOLD, az.CYAN)
            az.zodiac_wheel(ctx, 540, 850, 330, S.T, active="makara", rot_speed=0.06, u=u1)
            az.rashi_icon(ctx, 540, 850, 118, "makara", t=S.T, u=u2, glow=True)
            big(ctx, "MAKAR 2027", 1325, 96, az.GOLD_LT, u2)
            big(ctx, "SWAGAT HAI", 1420, 52, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1525, 920, 84, "CHANDRA RASHI MAKAR · SHANI SWAMI", az.TEXT, az.CARD_BG, az.CYAN, u2, 30)

        elif k == "moon_check":
            a2.draw_mandala_2d(ctx, 540, 835, 415, S.T, u1 * 0.9, az.GOLD, az.CYAN)
            a2.draw_planet_2d(ctx, "chandra", 540, 835, 195, S.T, u1, bob=9)
            big(ctx, "AGAR CHANDRA RASHI", 1240, 54, az.TEXT, u2, role="cond")
            big(ctx, cfg.get("headline", "MAKAR HAI?"), 1352, 104, az.GOLD_LT, u2)
            pill(ctx, 540, 1510, 880, 84, cfg["badge"], az.TEXT, az.CARD_BG, az.CYAN, u2, 34)

        elif k == "tiles":
            items = cfg["items"]
            n = len(items)
            if n == 2:
                y0, h, step = 470, 300, 335
            else:
                y0, h, step = 400, 250, 292
            for i, (lbl, sub, gkind, col) in enumerate(items):
                uu = seg(t, 0.08 + i * 0.12, 0.62 + i * 0.12)
                tile_row(ctx, y0 + i * step, 900, h, lbl, sub, gkind, col, uu,
                         lsz=cfg.get("lsz", 44 if n == 2 else 40), ssz=cfg.get("ssz", 30 if n == 2 else 27))
            if cfg.get("h1"):
                big(ctx, cfg["h1"], 1285, cfg.get("h1sz", 84), az.GOLD_LT, u2)
            if cfg.get("h2"):
                big(ctx, cfg["h2"], 1378, 42, az.TEXT, u2, role="cond")
            if cfg.get("foot"):
                pill(ctx, 540, cfg.get("fy", 1500), cfg.get("fw", 880), 84, cfg["foot"], az.TEXT,
                     az.CARD_BG, cfg.get("accent", az.GOLD), u2, cfg.get("bsz", 32))

        elif k == "shield_hero":
            a2.draw_mandala_2d(ctx, 540, 800, 400, S.T, u1 * 0.8, az.GOLD, cfg.get("col", "#34D399"))
            a2.draw_shield_2d(ctx, 540, 800, 195, S.T, u1, cfg.get("col", "#34D399"))
            big(ctx, cfg["headline"], 1225, cfg.get("hsz", 92), cfg.get("col", az.GOLD_LT), u2)
            big(ctx, cfg["note"], 1330, 54, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1505, 900, 84, cfg["badge"], az.TEXT, az.CARD_BG, cfg.get("col", az.GOLD), u2, 32)

        elif k == "glyph_hero":
            col = cfg.get("col", az.GOLD)
            a2.draw_mandala_2d(ctx, 540, 800, 395, S.T, u1 * 0.7, az.GOLD, col)
            # soft flat halo disc then bold vector glyph
            ctx.arc(540, 800, 205, 0, TAU)
            src(ctx, col, 0.10 * u1); ctx.fill()
            glyph(ctx, cfg["glyph"], 540, 800, 155 * (0.86 + 0.14 * u1), col, u1)
            big(ctx, cfg["headline"], 1235, cfg.get("hsz", 72), az.GOLD_LT, u2)
            big(ctx, cfg["note"], 1338, 52, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1500, 900, 84, cfg["badge"], az.TEXT, az.CARD_BG, col, u2, 31)

        elif k == "planet_hero":
            p = cfg["planet"]
            col = cfg.get("accent", az.GOLD)
            a2.draw_mandala_2d(ctx, 540, 800, 395, S.T, u1 * 0.75, az.GOLD, col)
            a2.draw_planet_2d(ctx, p, 540, 795, cfg.get("r", 190), S.T, u1, bob=9)
            big(ctx, cfg["date_big"], 1225, cfg.get("dsz", 76), col, u2)
            big(ctx, cfg["line1"], 1322, cfg.get("lsz", 46), az.TEXT, u2, role="cond")
            big(ctx, cfg["line2"], 1404, cfg.get("l2sz", 46), az.GOLD, u2, role="cond")
            pill(ctx, 540, 1518, cfg.get("bw", 920), 84, cfg["badge"], az.TEXT, az.CARD_BG, col, u2, cfg.get("bsz", 30))

        elif k == "months":
            a2.month_strip(ctx, 430, u1, active=cfg["active"])
            big(ctx, cfg["h1"], 905, 100, az.GOLD_LT, u2)
            big(ctx, cfg["h2"], 1015, 44, az.TEXT, u2, role="cond")
            # animated coin row accent
            for i in range(5):
                cx = 240 + i * 150
                yy = 1160 + 10 * sin(S.T * 2.2 + i * 0.9)
                rr = 34 + 4 * sin(S.T * 2.8 + i)
                ctx.arc(cx, yy, rr, 0, TAU)
                src(ctx, az.GOLD, 0.16 + 0.10 * (i % 2) * u2); ctx.fill()
                ctx.arc(cx, yy, rr, 0, TAU)
                src(ctx, az.GOLD, 0.85); ctx.set_line_width(3); ctx.stroke()
                glyph(ctx, "rupee", cx, yy, rr * 0.85, az.GOLD_LT, u2)
            pill(ctx, 540, 1325, 900, 84, cfg["badge"], "#211205", az.GOLD, az.GOLD_LT, u2, 32)
            big(ctx, "JAN · FEB · MAR · APR · MAY · DEC", 1470, 36, az.GOLD, u2, role="cond")

        elif k == "eclipse":
            a2.draw_mandala_2d(ctx, 540, 800, 400, S.T, u1 * 0.65, az.GOLD, "#FB7185")
            draw_eclipse(ctx, 540, 800, 168, t, S)
            big(ctx, cfg["headline"], 1235, 96, az.GOLD_LT, u2)
            big(ctx, cfg["note"], 1335, 50, az.TEXT, u2, role="cond")
            pill(ctx, 540, 1500, 920, 84, cfg["badge"], az.TEXT, az.CARD_BG, "#FB7185", u2, 31)

        elif k == "finale":
            a2.draw_mandala_2d(ctx, 540, 765, 400, S.T, u1, az.GOLD, az.CYAN)
            az.zodiac_wheel(ctx, 540, 765, 300, S.T, active="makara", rot_speed=0.035, u=u1)
            az.rashi_icon(ctx, 540, 765, 108, "makara", t=S.T, u=u2, glow=True)
            big(ctx, "MAKAR 2027", 1205, 82, az.GOLD_LT, u2)
            big(ctx, "FOR INFORMATION & ENTERTAINMENT", 1278, 32, az.CYAN, u2, role="cond")
            big(ctx, "NOT MEDICAL OR FINANCIAL ADVICE", 1320, 32, az.TEXT, u2, role="cond")
            a2.contact_cta(ctx, 540, 1495, min(W_ - 80, 980), u=u2)

    return fn


SLIDES = [
    dict(kind="hero_wheel", pal="makar_night", seed=3, title="MAKAR 2027 RASHIFAL", sub="CHANDRA RASHI · SHANI SWAMI"),
    dict(kind="moon_check", pal="makar_night", seed=11, title="AAPKI CHANDRA RASHI", sub="PEHLE YEH JANCH LEIN",
         headline="MAKAR HAI?", badge="TO 2027 MILA-JULA SAAL HAI"),
    dict(kind="tiles", pal="makar_bronze", seed=19, title="2027 KA SAAL", sub="EK MILA-JULA SAAL", items=[
         ("MEHNAT KA PHAL", "RANG LAAYEGI", "up", "#FDE047"),
         ("DHAIRYA KI PARAKH", "SABR KI PARIKSHA", "shield", "#67E8F9")],
         h1="MILA-JULA SAAL", h2="ACHHA BHI · SAVDHAANI BHI", foot="MEHNAT + DHAIRYA · DONO ZARURI"),
    dict(kind="shield_hero", pal="makar_night", seed=23, title="KHUSHKHABRI", sub="MAKAR PAR SADE SATI NAHI",
         col="#34D399", headline="NO SADE SATI", note="KHATAM HO CHUKI HAI", badge="RELIEF KA SAAL · 2027"),
    dict(kind="planet_hero", pal="midnight", seed=29, title="SHANI KI CHHOTI DHAIYA", sub="SAAL KE BEECH MEIN",
         planet="shani", date_big="3 JUN–20 OCT", line1="SHANI KI CHHOTI DHAIYA", line2="SAMJHDARI KA SAMAY",
         badge="SAMAY KI DEMAND · SAVDHAANI", accent="#93C5FD", dsz=72, lsz=48, l2sz=46, bsz=30),
    dict(kind="planet_hero", pal="makar_night", seed=31, title="SAAL KI SHURUAAT", sub="SHANI TEESRE BHAV MEIN",
         planet="shani", date_big="SHANI 3RD", line1="TEESRA BHAV · MEEN", line2="MEHNAT RANG LAAYEGI",
         badge="SHURUAAT MEIN MEHNAT KA PHAL", accent="#7DD3FC", dsz=92, lsz=46, l2sz=48, bsz=30),
    dict(kind="planet_hero", pal="makar_bronze", seed=37, title="GURU SAATVEIN BHAV", sub="UCHCH STHAN · KARKA RASHI",
         planet="guru", date_big="25 JAN–26 JUN", line1="VIVAH AUR SAAJHEDARI", line2="SAAL KA SABSE SHUBH SAMAY",
         badge="UCCH GURU · KARKA", accent="#FDE047", dsz=66, lsz=46, l2sz=43, bsz=32),
    dict(kind="glyph_hero", pal="makar_night", seed=41, title="CAREER", sub="2027 MEIN NAYA MAUKA",
         glyph="up", col="#FDE047", headline="NAYI PEHCHAN", note="CAREER MEIN MAUKA",
         badge="AAGE BADHNE KA SAMAY", hsz=82),
    dict(kind="planet_hero", pal="midnight", seed=43, title="RAHU · PEHLA BHAV", sub="POORE SAAL 2027",
         planet="rahu", date_big="RAHU 1ST", line1="MANN BECHAIN RAHEGA", line2="JALDI MEIN BADA FAISLA NAHI",
         badge="PEHLE SOCHEIN · PHIR KADAM", accent="#93C5FD", dsz=92, lsz=48, l2sz=40, bsz=30),
    dict(kind="planet_hero", pal="makar_rose", seed=47, title="SHANI CHAUTHE BHAV", sub="DHAIYA · 3 JUN – 20 OCT",
         planet="shani", date_big="3 JUN–20 OCT", line1="CHAUTHA BHAV · MESH", line2="DHAIYA KA SAMAY",
         badge="DHYAAN DEIN · SABR RAKHEIN", accent="#FB7185", dsz=66, lsz=46, l2sz=46, bsz=30),
    dict(kind="tiles", pal="makar_rose", seed=53, title="SHANI DHAIYA", sub="GHAR AUR MANN PAR DHYAAN", items=[
         ("GHAR & MANN KI SHAANTI", "DHYAAN DEIN", "heart", "#FDE68A"),
         ("KAGAZ JANCH KAR", "AAGE BADHAYEIN", "doc", "#67E8F9")],
         foot="SAMPATTI KE KAGAZ DHYAAN SE", accent="#FDE68A"),
    dict(kind="planet_hero", pal="makar_bronze", seed=59, title="GURU AATHVEIN BHAV", sub="26 JUN – 26 NOV · SIMHA",
         planet="guru", date_big="26 JUN–26 NOV", line1="GURU 8TH · SIMHA MEIN", line2="ACHANAK KHARCHE",
         badge="SAVDHAANI RAKHEIN", accent="#FBBF24", dsz=64, lsz=44, l2sz=46, bsz=34),
    dict(kind="tiles", pal="crimson_slate", seed=61, title="GURU 8TH: SAVDHAANI", sub="PAISA AUR KHARCH", items=[
         ("ACHANAK KHARCHE", "SAVDHAANI RAKHEIN", "warn", "#FB7185"),
         ("PURANE KARZ", "DHYAAN SE NIPTAYEIN", "doc", "#FDE68A"),
         ("BEEMA", "JANCH LEIN", "shield", "#67E8F9")],
         foot="PAISE KE MAMLE MEIN DHYAAN", accent="#FDE68A", fy=1420),
    dict(kind="tiles", pal="makar_rose", seed=67, title="KYA NA KAREIN?", sub="PAISE KE MAMLE MEIN", items=[
         ("BINA SOCHE UDHAAR", "NA DEIN", "cross", "#FB7185"),
         ("BADA NIVESH", "SOCH KAR KAREIN", "rupee", "#FDE68A")],
         foot="SAVDHAANI · SABR", accent="#FDE68A"),
    dict(kind="months", pal="makar_bronze", seed=71, title="PAISA · MAZBOOT SAMAY", sub="FEB–MAY · DECEMBER",
         active=[1, 2, 3, 4, 11], h1="FEB–MAY", h2="SABSE MAZBOOT · DECEMBER BHI SHUBH",
         badge="PAISA KE LIYE SHUBH MAHINE"),
    dict(kind="planet_hero", pal="makar_bronze", seed=79, title="PREM AUR VIVAH", sub="25 JAN – 26 JUN SHUBH SAMAY",
         planet="shukra", date_big="25 JAN–26 JUN", line1="PREM AUR VIVAH KE LIYE", line2="SHUBH SAMAY",
         badge="RISHTE KI BAAT-CHEET · SHUBH", accent="#FBCFE8", dsz=66, lsz=46, l2sz=50, bsz=30),
    dict(kind="planet_hero", pal="makar_rose", seed=83, title="KETU · SAATVEIN BHAV", sub="POORE SAAL 2027",
         planet="ketu", date_big="KETU 7TH", line1="CHHOTI BAATON PAR SHAQ NAHI", line2="SAMPARK BANAYE RAKHEIN",
         badge="SHAQ NA BADHAYEIN · SAMPARK RAKHEIN", accent="#F59E0B", dsz=84, lsz=42, l2sz=44, bsz=29),
    dict(kind="eclipse", pal="crimson_slate", seed=89, title="SURYA GRAHAN", sub="2 AUGUST 2027 · SAATVEIN BHAV",
         headline="2 AUGUST", note="SAATVEIN BHAV MEIN GRAHAN", badge="US HAFTE RISHTE KA BADA FAISLA NAHI"),
    dict(kind="tiles", pal="aqua_jade", seed=97, title="SEHAT", sub="NEEND AUR THAKAAN PAR DHYAAN", items=[
         ("NEEND AUR THAKAAN", "DHYAAN DEIN", "moon", "#67E8F9"),
         ("SAHI SAMAY PAR SONA", "SAIR MADAD KAREGI", "leaf", "#FDE047")],
         foot="NEEND · SONA · SAIR", accent="#67E8F9"),
    dict(kind="shield_hero", pal="jade_champagne", seed=101, title="SEHAT KI SALAH", sub="TAKLEEF LAMBE TAK RAHE TO",
         col="#67E8F9", headline="DOCTOR SE SALAH LEIN", note="DER NAHI KAREIN", badge="SEHAT SABSE PEHLE", hsz=66),
    dict(kind="planet_hero", pal="makar_bronze", seed=103, title="GURU NAUVEIN BHAV", sub="KANYA RASHI · 26 NOV KE BAAD",
         planet="guru", date_big="26 NOV+", line1="BHAGYA · PADHAI", line2="LAMBI YATRA",
         badge="NAYA BHAGYA BHAV SHURU", accent="#FDE047", dsz=92, lsz=44, l2sz=58, bsz=32),
    dict(kind="glyph_hero", pal="makar_bronze", seed=107, title="DECEMBER 2027", sub="AAGE BADHNE KA SAMAY",
         glyph="up", col="#FDE047", headline="KOI BADA KADAM", note="ZAROOR UTHAYEIN",
         badge="DECEMBER · NAYI DISHA", hsz=76),
    dict(kind="tiles", pal="jade_champagne", seed=109, title="UPAY", sub="SHANIVAAR KE LIYE", items=[
         ("SHANIVAAR", "GARIB · BUZURG KI SEVA", "heart", "#FDE047"),
         ("KAAM KI JAGAH", "SAAF RAKHEIN", "leaf", "#67E8F9")],
         foot="SEVA · SAAF JAGAH · SHANIVAAR", accent="#FDE047"),
    dict(kind="glyph_hero", pal="makar_night", seed=113, title="MAKAR KI PEHCHAN", sub="DHEERE LEKIN PAKKA",
         glyph="spark", col="#FCD34D", headline="DHEERE CHALTE HAIN", note="LEKIN PAKKA PAHUNCHTE HAIN",
         badge="SABR · MEHNAT · PAKKI CHAAL", hsz=70),
    dict(kind="shield_hero", pal="makar_rose", seed=127, title="ZARURI BAAT", sub="JAANKARI AUR MANORANJAN",
         col="#FB7185", headline="SIRF JAANKARI", note="AUR MANORANJAN KE LIYE", badge="KOI GUARANTEE NAHI"),
    dict(kind="finale", pal="makar_night", seed=131, title="MAKAR 2027", sub="DHANYAVAAD"),
]

NAMES = [
    "Makar 2027 Hook", "Chandra Rashi Makar", "Mila-Jula Saal", "No Sade Sati", "Shani Dhaiya Dates",
    "Shani 3rd House", "Guru Ucch 7th", "Career Naya Mauka", "Rahu 1st House", "Shani 4th Dhaiya",
    "Ghar Aur Kagaz", "Guru 8th Dates", "Guru 8th Caution", "Kya Na Karein", "Paisa Months",
    "Prem Aur Vivah", "Ketu 7th House", "2 Aug Surya Grahan", "Sehat Neend Thakaan", "Doctor Salah",
    "Guru 9th Kanya", "December Bada Kadam", "Upay Shanivaar", "Makar Ki Pehchan", "Zaruri Baat", "Contact CTA",
]
assert len(SLIDES) == len(NAMES) == len(B) - 1, (len(SLIDES), len(NAMES), len(B))

film = Film(preset="shorts", finish="crisp_astro", fade_in=0.45, fade_out=0.85)


def progress_bar(ctx, T_now, fi):
    a2.progress_bar(ctx, T_now, END)


film.overlay(progress_bar)

for i, cfg in enumerate(SLIDES):
    film.scene(B[i], B[i + 1], draw_slide(i, cfg), name=NAMES[i],
               trans=TRANS[(i - 1) % len(TRANS)] if i else "cut", td=0.26)

film.voice("voice.mp3")
film.bed("cosmic", 0, END, 0.38).bed("tanpura", 0, END, 0.20)
for b in B[1:-1]:
    film.cue(max(b - 0.09, 0.0), "whoosh", dur=0.42, gain=0.36)
freqs = [392, 440, 523, 587, 659, 523, 660, 587, 494, 440, 523, 590, 622, 470, 523, 659,
         622, 494, 587, 523, 660, 740, 587, 523, 440]
for idx, freq in enumerate(freqs, start=1):
    film.cue(B[idx] + 0.15, "chime", freq=freq, gain=0.34)
film.cue(B[-2] - 0.85, "riser", dur=0.85, gain=0.36)
film.cue(B[-1] + 0.12, "chime", freq=784, gain=0.38)

if __name__ == "__main__":
    film.run()
