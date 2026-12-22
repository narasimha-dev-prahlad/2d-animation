import sys
from math import cos, sin, pi
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import astro as az

# Vrishabha (Taurus) 2027 Rashifal — 40 fast slides over the Hindi voiceover (115.41 s).
# On-screen text: short Roman Hinglish only. No engine edits; helpers below are local.
T = Timing.load("timing.json")
END = T[-1].end + 0.5
W_, H_ = 1920, 1080

# Custom palettes injected at runtime (no engine file edit).
az.PALETTES["emerald"] = dict(
    SKY_TOP="#03140F", SKY_MID="#06281F", SKY_LOW="#0B3D2E",
    NEB_A="#0F766E", NEB_B="#14B8A6", NEB_C="#D97706",
    GOLD="#F5C542", GOLD_LT="#FFF1B8", GOLD_DK="#A67414",
    ACCENT="#FF8C32", CYAN="#6BE5FF", TEXT="#FFF6E5", MUTED="#A7C4B5",
    GOOD="#34D399", WARN="#FB7185", CARD_BG="#06231B", CARD_LINE="#F5C542",
)
az.PALETTES["indigo"] = dict(
    SKY_TOP="#050814", SKY_MID="#0B1730", SKY_LOW="#162A52",
    NEB_A="#2563EB", NEB_B="#06B6D4", NEB_C="#6366F1",
    GOLD="#E6C677", GOLD_LT="#FAF0C8", GOLD_DK="#8A6E29",
    ACCENT="#F59E0B", CYAN="#93C5FD", TEXT="#F1F5F9", MUTED="#94A3B8",
    GOOD="#34D399", WARN="#F87171", CARD_BG="#0A1428", CARD_LINE="#E6C677",
)
az.PALETTES["rose_gold"] = dict(
    SKY_TOP="#1A0710", SKY_MID="#2B0F1D", SKY_LOW="#431A2B",
    NEB_A="#BE185D", NEB_B="#F59E0B", NEB_C="#10B981",
    GOLD="#F5C542", GOLD_LT="#FFE4C4", GOLD_DK="#A67414",
    ACCENT="#E8A598", CYAN="#FBCFE8", TEXT="#FFF6E5", MUTED="#D8B4C0",
    GOOD="#34D399", WARN="#FB7185", CARD_BG="#2A1020", CARD_LINE="#E8A598",
)


def fr(i, f):
    return T[i].start + f * (T[i].end - T[i].start)


# 21 aligned sentences -> 41 boundaries -> 40 slides (~2.9 s each)
B = [0.0,
     fr(0, .48), T[1].start,
     T[2].start, fr(2, .34), fr(2, .68),
     T[3].start, fr(3, .36), fr(3, .68),
     T[4].start,
     T[5].start, fr(5, .52),
     T[6].start,
     T[7].start, fr(7, .34), fr(7, .68),
     T[8].start, fr(8, .50),
     T[9].start,
     T[10].start, fr(10, .36), fr(10, .68),
     T[11].start, fr(11, .50),
     T[12].start,
     T[13].start, fr(13, .34), fr(13, .68),
     T[14].start,
     T[15].start, fr(15, .50),
     T[16].start, fr(16, .50),
     T[17].start, fr(17, .50),
     T[18].start, fr(18, .50),
     T[19].start,
     T[20].start, fr(20, .55),
     END]
assert len(B) == 41, len(B)

TRANS = ["fade", "whip", "zoom", "iris", "fade", "wipe", "push", "fade"]


def bg(ctx, t, pal, seed, glow_color=None):
    az.set_palette(pal)
    az.cosmos(ctx, t, pal=pal, seed=seed)
    az.yantra_bg(ctx, W_ / 2, 650, 520, t, a=0.09, color=glow_color)
    # emerald-gold dust
    for i in range(22):
        x = (i * 173.7 + t * (8 + (i % 5) * 3)) % W_
        y = (i * 97.3 + 40 * sin(t * .4 + i)) % H_
        a = .10 + .12 * (.5 + .5 * sin(t * 1.3 + i))
        ctx.arc(x, y, 2.2 + (i % 3), 0, TAU)
        src(ctx, "#FFE899" if i % 3 else "#6EE7B7", a); ctx.fill()


def banner(ctx, t, title, sub, color=None):
    az.transit_banner(ctx, title, sub, u=seg(t, .05, .85), color=color)


def big(ctx, s, y, size, color, u, x=W_ / 2, role="display"):
    if u > 0.01:
        text(ctx, s, x, y, size, color, role, align="center", bold=True, a=u, max_w=1720)


def meters(ctx, t, items, x, y, w, step=128):
    for i, (lbl, val) in enumerate(items):
        az.bhagya_meter(ctx, x, y + i * step, w, lbl, val, t, u=seg(t, .45 + i * .2, 1.5 + i * .2))


def diya(ctx, cx, cy, r, t, u):
    if u <= 0.01:
        return
    fl = 1 + 0.14 * noise1(t * 3.1, 7)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(max(.05, u), max(.05, u))
    ctx.set_source(rad(0, -r * .35, 0, r * 1.5, [(0, "#FFB84D", .55 * u), (1, "#FFB84D", 0)]))
    ctx.arc(0, -r * .35, r * 1.5, 0, TAU); ctx.fill()
    ctx.save(); ctx.scale(1, .42); ctx.arc(0, 0, r, 0, TAU); ctx.restore()
    src(ctx, "#7C2D12", u); ctx.fill_preserve(); src(ctx, az.GOLD_LT, u); ctx.set_line_width(5); ctx.stroke()
    ctx.save(); ctx.translate(0, -r * .38); ctx.scale(1, 1.35 * fl)
    ctx.set_source(rad(0, 0, 0, r * .42, [(0, "#FFF3C4", .95 * u), (.55, "#FF8C32", u), (1, "#FF8C32", 0)]))
    ctx.arc(0, 0, r * .34, 0, TAU); ctx.fill(); ctx.restore()
    ctx.restore()


def eclipse(ctx, cx, cy, r, t, dur, u):
    if u <= 0.01:
        return
    ph = clamp(t / max(dur, .1), 0, 1)
    mx = cx + (0.5 - ph) * -2 * r * 1.25
    ctx.save()
    for i in range(24):
        a = i * TAU / 24 + t * .15
        ctx.move_to(cx + r * 1.12 * cos(a), cy + r * 1.12 * sin(a))
        ctx.line_to(cx + r * 1.38 * cos(a), cy + r * 1.38 * sin(a))
    src(ctx, az.GOLD_LT, .7 * u); ctx.set_line_width(5); ctx.stroke()
    ctx.set_source(rad(cx, cy, 0, r * 1.15, [(0, "#FFE899", u), (.8, "#FF8C32", u), (1, "#FF8C32", .25 * u)]))
    ctx.arc(cx, cy, r, 0, TAU); ctx.fill()
    ctx.arc(mx, cy, r * .96, 0, TAU); src(ctx, "#0B0B1E", .97 * u); ctx.fill_preserve()
    src(ctx, az.CYAN, .9 * u); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def month_strip(ctx, y, t, u, active=None):
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    if u <= 0.01:
        return
    active = set(active or ())
    w, gap = 122, 16
    x0 = (W_ - (12 * w + 11 * gap)) / 2
    ctx.save()
    for i, m in enumerate(months):
        x = x0 + i * (w + gap)
        yy = y + (1 - ease_out(seg(u, i * .04, i * .04 + .3), 3)) * 26
        on = i in active
        rrect(ctx, x, yy, w, 86, 18)
        fill(ctx, "#F5C542" if on else "#06231B", u * (.92 if on else .85))
        stroke(ctx, "#FFE899" if on else az.CARD_LINE, 4 if on else 2)
        text(ctx, m, x + w / 2, yy + 54, 36, "#06231B" if on else "#FFF6E5", "display",
             align="center", bold=True, a=u)
    ctx.restore()


def glyph(ctx, kind, cx, cy, s, col, u=1.0, a=1.0):
    """Small vector glyphs; no deity or human figures."""
    if u <= 0.01:
        return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    lw = max(3, 6 * s)
    src(ctx, col, a * u); ctx.set_line_width(lw)
    if kind == "up":
        for i, h in enumerate((.38, .62, .90)):
            x = -0.55 + i * .42
            rrect(ctx, x, .55 - h, .28, h, .06); src(ctx, col, a * u); ctx.fill()
        ctx.move_to(-.55, -.05); ctx.line_to(.58, -.78); ctx.stroke()
        ctx.move_to(.20, -.78); ctx.line_to(.58, -.78); ctx.line_to(.58, -.40); ctx.stroke()
    elif kind == "coin":
        ctx.arc(0, 0, .72, 0, TAU); ctx.stroke()
        ctx.arc(0, 0, .50, 0, TAU); ctx.stroke()
        text(ctx, "R", 0, .14, .72, col, "display", align="center", bold=True, a=a * u)
    elif kind == "brief":
        rrect(ctx, -.82, -.42, 1.64, 1.10, .14); ctx.stroke()
        ctx.arc(0, -.48, .34, pi, 2 * pi); ctx.stroke()
        ctx.move_to(-.82, .10); ctx.line_to(.82, .10); ctx.stroke()
    elif kind == "moon":
        ctx.arc(-.12, 0, .72, .55, 5.75); ctx.stroke()
        ctx.arc(.12, -.06, .55, 2.2, 4.2); ctx.stroke()
    elif kind == "lock":
        rrect(ctx, -.55, -.10, 1.10, .86, .12); ctx.stroke()
        ctx.arc(0, -.18, .34, pi, 2 * pi); ctx.stroke()
        ctx.arc(0, .25, .10, 0, TAU); ctx.fill()
    elif kind == "home":
        ctx.move_to(-.82, .05); ctx.line_to(0, -.78); ctx.line_to(.82, .05); ctx.stroke()
        rrect(ctx, -.60, .05, 1.20, .72, .08); ctx.stroke()
        rrect(ctx, -.12, .32, .24, .45, .04); ctx.stroke()
    elif kind == "car":
        rrect(ctx, -.78, -.10, 1.56, .52, .14); ctx.stroke()
        ctx.move_to(-.48, -.10); ctx.line_to(-.28, -.55); ctx.line_to(.28, -.55); ctx.line_to(.48, -.10); ctx.stroke()
        for x in (-.42, .42):
            ctx.arc(x, .50, .20, 0, TAU); ctx.stroke()
    elif kind == "heart":
        ctx.move_to(0, .72)
        ctx.curve_to(-.95, .05, -.62, -.72, 0, -.22)
        ctx.curve_to(.62, -.72, .95, .05, 0, .72)
        ctx.stroke()
    elif kind == "cap":
        ctx.move_to(-.86, -.12); ctx.line_to(0, -.58); ctx.line_to(.86, -.12); ctx.line_to(0, .34); ctx.close_path(); ctx.stroke()
        ctx.move_to(.48, .12); ctx.line_to(.48, .52); ctx.stroke()
        ctx.arc(.48, .56, .08, 0, TAU); ctx.fill()
    elif kind == "plane":
        ctx.move_to(-.82, .18); ctx.line_to(.80, -.58); ctx.line_to(.30, .42); ctx.line_to(.02, .06); ctx.close_path(); ctx.stroke()
        ctx.move_to(.02, .06); ctx.line_to(-.82, .18); ctx.stroke()
    elif kind == "ring":
        ctx.arc(-.30, 0, .42, 0, TAU); ctx.stroke()
        ctx.arc(.30, 0, .42, 0, TAU); ctx.stroke()
    elif kind == "cart":
        ctx.move_to(-.78, -.58); ctx.line_to(-.50, -.58); ctx.line_to(-.22, .32); ctx.line_to(.58, .32); ctx.stroke()
        rrect(ctx, -.28, -.24, .96, .54, .08); ctx.stroke()
        for x in (-.05, .48):
            ctx.arc(x, .58, .14, 0, TAU); ctx.stroke()
    elif kind == "sweet":
        ell(ctx, 0, .30, .82, .26); ctx.stroke()
        for x in (-.36, 0, .36):
            ctx.arc(x, -.05, .22, 0, TAU); ctx.fill()
    elif kind == "book":
        rrect(ctx, -.78, -.48, .72, .96, .08); ctx.stroke()
        rrect(ctx, .06, -.48, .72, .96, .08); ctx.stroke()
        for y in (-.22, .02, .26):
            ctx.move_to(-.62, y); ctx.line_to(-.22, y); ctx.stroke()
            ctx.move_to(.22, y); ctx.line_to(.62, y); ctx.stroke()
    elif kind == "clock":
        ctx.arc(0, 0, .72, 0, TAU); ctx.stroke()
        ctx.move_to(0, 0); ctx.line_to(0, -.46); ctx.stroke()
        ctx.move_to(0, 0); ctx.line_to(.34, .12); ctx.stroke()
    elif kind == "globe":
        ctx.arc(0, 0, .72, 0, TAU); ctx.stroke()
        ell(ctx, 0, 0, .32, .72); ctx.stroke()
        ctx.move_to(-.72, 0); ctx.line_to(.72, 0); ctx.stroke()
        ctx.move_to(-.58, -.34); ctx.line_to(.58, -.34); ctx.stroke()
        ctx.move_to(-.58, .34); ctx.line_to(.58, .34); ctx.stroke()
    elif kind == "shield":
        ctx.move_to(0, -.82); ctx.line_to(.66, -.54); ctx.line_to(.56, .28); ctx.line_to(0, .84)
        ctx.line_to(-.56, .28); ctx.line_to(-.66, -.54); ctx.close_path(); ctx.stroke()
        ctx.move_to(-.28, 0); ctx.line_to(-.04, .26); ctx.line_to(.34, -.22); ctx.stroke()
    elif kind == "jar":
        rrect(ctx, -.52, -.28, 1.04, .96, .16); ctx.stroke()
        rrect(ctx, -.40, -.46, .80, .18, .08); ctx.stroke()
        ctx.arc(0, .18, .22, 0, TAU); ctx.stroke()
    elif kind == "vault":
        rrect(ctx, -.76, -.72, 1.52, 1.44, .14); ctx.stroke()
        ctx.arc(0, 0, .36, 0, TAU); ctx.stroke()
        for i in range(8):
            a = i * TAU / 8
            ctx.move_to(.36 * cos(a), .36 * sin(a)); ctx.line_to(.52 * cos(a), .52 * sin(a)); ctx.stroke()
    elif kind == "calendar":
        rrect(ctx, -.72, -.62, 1.44, 1.30, .12); ctx.stroke()
        ctx.move_to(-.72, -.20); ctx.line_to(.72, -.20); ctx.stroke()
        for x in (-.42, .42):
            ctx.move_to(x, -.82); ctx.line_to(x, -.50); ctx.stroke()
        for i in range(3):
            for j in range(2):
                ctx.arc(-.34 + i * .34, .10 + j * .30, .07, 0, TAU); ctx.fill()
    elif kind == "lotus":
        for a in (-.9, -.45, 0, .45, .9):
            ctx.save(); ctx.rotate(a); ell(ctx, 0, -.38, .20, .50); ctx.stroke(); ctx.restore()
        ctx.arc(0, .22, .42, .15, pi - .15); ctx.stroke()
    elif kind == "mountain":
        ctx.move_to(-.86, .68); ctx.line_to(-.30, -.42); ctx.line_to(.02, .08); ctx.line_to(.38, -.78); ctx.line_to(.90, .68); ctx.stroke()
        ctx.move_to(-.48, .68); ctx.line_to(.10, .68); ctx.stroke()
    else:
        ctx.arc(0, 0, .62, 0, TAU); ctx.stroke()
    ctx.restore()


def tile(ctx, x, y, w, h, label, sub, color, u, kind, big_text=None):
    if u <= 0.01:
        return
    rrect(ctx, x, y, w, h, 24)
    fill(ctx, "#06231B" if az._ACTIVE_PAL == "emerald" else "#0A1428", .88 * u)
    stroke(ctx, color, 4)
    glyph(ctx, kind, x + w / 2, y + h * .34, min(w, h) * .22, color, u)
    text(ctx, label.upper(), x + w / 2, y + h * .66, 40, az.TEXT, "cond", align="center", bold=True, a=u, max_w=w - 40)
    if sub:
        text(ctx, sub.upper(), x + w / 2, y + h * .78, 26, color, "cond", align="center", bold=True, a=u, max_w=w - 40)
    if big_text:
        text(ctx, big_text, x + w / 2, y + h * .94, 30, az.GOLD_LT, "mono", align="center", bold=True, a=u)


def slide_wheel(ctx, t, S, cfg, idx):
    az.yantra_bg(ctx, 960, 650, 430, S.T, a=.14)
    az.zodiac_wheel(ctx, 960, 650, 340, S.T, active="vrishabha", rot_speed=.05 if idx < 30 else -.045, u=seg(t, .25, 1.3))
    if cfg.get("bottom"):
        big(ctx, cfg["bottom"], 1000, 58, az.GOLD_LT, seg(t, .7, 1.6))


def draw_slide(idx, cfg):
    def fn(ctx, t, S):
        dur = max(S.dur if hasattr(S, "dur") else (B[idx + 1] - B[idx]), .1)
        bg(ctx, S.T, cfg["pal"], cfg["seed"], cfg.get("color"))
        banner(ctx, t, cfg["title"], cfg["sub"], cfg.get("color"))
        u1, u2 = seg(t, .25, 1.15), seg(t, .55, 1.55)
        k = cfg["kind"]
        if k == "wheel":
            slide_wheel(ctx, t, S, cfg, idx)
        elif k == "finale":
            az.yantra_bg(ctx, 960, 650, 450, S.T, a=.16)
            az.zodiac_wheel(ctx, 960, 650, 340, S.T, active="vrishabha", rot_speed=-.04, u=u1)
            big(ctx, "2027", 985, 60, az.GOLD_LT, u2)
            big(ctx, "PARAMPARIK MARGDARSHAN — MANORANJAN KE LIYE", 1042, 34, az.MUTED, u2, role="cond")
        elif k == "money_leak":
            # leaking jar + bars
            for i in range(3):
                x = 250 + i * 300
                h = (220, 320, 190)[i]
                uu = seg(t, .3 + i * .15, 1.2 + i * .15)
                rrect(ctx, x, 820 - h * uu, 160, h * uu, 18)
                fill(ctx, ("#F5C542", "#34D399", "#FF8C32")[i], .88 * uu)
                text(ctx, ("MEHNAT", "KHARCH", "BACHAT")[i], x + 80, 870, 34, az.TEXT, "cond", align="center", bold=True, a=uu)
            for i in range(6):
                xx = 1190 + (i % 3) * 130 + 18 * sin(t * 2 + i)
                yy = 430 + i * 62 + 22 * cos(t * 1.7 + i)
                ctx.arc(xx, yy, 26, 0, TAU); src(ctx, "#F5C542", .85 * u1); ctx.fill()
                ctx.arc(xx - 7, yy - 7, 7, 0, TAU); src(ctx, "#FFF1B8", .9 * u1); ctx.fill()
            big(ctx, "KHARCH > BACHAT?", 940, 76, "#FFE899", u2)
        elif k == "turn":
            big(ctx, "2027", 560, 230, "#F5C542", u1)
            big(ctx, "3 BIG WINDOWS", 760, 84, az.TEXT, u2)
            for i, (txt, col) in enumerate((("KAMAAI", "#F5C542"), ("SAVDHAANI", "#FF8C32"), ("TEZI", "#E8A598"))):
                x = 430 + i * 380
                uu = seg(t, .5 + i * .16, 1.3 + i * .16)
                rrect(ctx, x, 840, 300, 92, 46); fill(ctx, col, .18 * uu); stroke(ctx, col, 4)
                text(ctx, txt, x + 150, 899, 42, col, "cond", align="center", bold=True, a=uu)
        elif k == "roadmap":
            cards = [("JAN–MAY", "KAMAAI", "#F5C542", "1 JAN – 2 JUN"),
                     ("JUN–OCT", "SAVDHAANI", "#FF8C32", "3 JUN – 20 OCT"),
                     ("NOV–DEC", "TEZI", "#E8A598", "26 NOV ONWARD")]
            for i, (a_, b_, c_, d_) in enumerate(cards):
                uu = seg(t, .3 + i * .16, 1.15 + i * .16)
                x = 130 + i * 580
                rrect(ctx, x, 390, 500, 440, 28)
                fill(ctx, "#06231B", .90 * uu); stroke(ctx, c_, 5)
                text(ctx, a_, x + 250, 520, 86, c_, "display", align="center", bold=True, a=uu)
                text(ctx, b_, x + 250, 640, 58, az.TEXT, "cond", align="center", bold=True, a=uu)
                text(ctx, d_, x + 250, 750, 34, az.MUTED, "cond", align="center", bold=True, a=uu)
                if i < 2:
                    ctx.move_to(x + 512, 600); ctx.line_to(x + 560, 600)
                    src(ctx, c_, .8 * uu); ctx.set_line_width(6); ctx.stroke()
        elif k == "window_card":
            rrect(ctx, 120, 300, 780, 560, 28); fill(ctx, "#06231B", .90 * u1); stroke(ctx, "#F5C542", 5)
            big(ctx, "JAN–MAY", 520, 160, "#F5C542", u1, x=510)
            big(ctx, "KAMAAI KA SEASON", 680, 68, az.TEXT, u2, x=510)
            big(ctx, "1 JAN – 2 JUN", 800, 54, az.GOLD_LT, u2, x=510, role="cond")
            meters(ctx, t, [("LABH & INCOME", 90), ("CAREER", 86), ("NETWORK", 82)], 1010, 430, 760, step=160)
        elif k == "window_split":
            for i, (a_, b_, c_, d_, e_) in enumerate((("JUN–OCT", "SAVDHAANI", "#FF8C32", "EXPENSE + SLEEP", "NO BIG LOAN"),
                                                      ("NOV–DEC", "TEZI", "#E8A598", "LOVE + STUDIES", "GURU 5TH"))):
                uu = seg(t, .3 + i * .2, 1.2 + i * .2)
                x = 150 + i * 860
                rrect(ctx, x, 330, 760, 520, 28)
                fill(ctx, "#06231B", .90 * uu); stroke(ctx, c_, 5)
                text(ctx, a_, x + 380, 500, 120, c_, "display", align="center", bold=True, a=uu)
                text(ctx, b_, x + 380, 620, 66, az.TEXT, "cond", align="center", bold=True, a=uu)
                text(ctx, d_, x + 380, 740, 42, az.MUTED, "cond", align="center", bold=True, a=uu)
                text(ctx, e_, x + 380, 810, 40, c_, "cond", align="center", bold=True, a=uu)
        elif k == "kundli":
            pl = {cfg["house"]: [cfg.get("abbr", {"shani": "Sa", "guru": "Gu", "rahu": "Ra", "shukra": "Sh"}[cfg["planet"]])]}
            az.kundli(ctx, 540, 650, 620, lagna="vrishabha", planets=pl, u=u1,
                      highlight_houses=cfg["hl"], title="LAGNA KUNDLI")
            az.planet_badge(ctx, 1420, 450, 145, cfg["planet"], S.T, u=u2)
            for j, line in enumerate(cfg["side"].split("\n")):
                big(ctx, line, 700 + j * 92, 88, "#FFE899", u2, x=1420)
        elif k == "icons":
            items = cfg["items"]
            for i, (lbl, sub, kind, col) in enumerate(items):
                uu = seg(t, .3 + i * .16, 1.15 + i * .16)
                x = 130 + i * 570
                tile(ctx, x, 370, 520, 460, lbl, sub, col, uu, kind)
        elif k == "meters":
            meters(ctx, t, cfg["items"], 360, 380, 1200, step=170)
            az.yantra_bg(ctx, 1620, 880, 230, S.T, a=.12, color=cfg.get("color"))
        elif k == "seal":
            cx, cy = 960, 620
            uu = seg(t, .3, 1.2)
            ctx.set_source(rad(cx, cy, 40, 360, [(0, "#F5C542", .35 * uu), (1, "#F5C542", 0)]))
            ctx.arc(cx, cy, 360, 0, TAU); ctx.fill()
            for r in (260, 230):
                ctx.arc(cx, cy, r, 0, TAU); src(ctx, "#F5C542", .85 * uu); ctx.set_line_width(5 if r == 260 else 2); ctx.stroke()
            az.planet_badge(ctx, cx, cy - 20, 135, "shani", S.T, u=uu)
            big(ctx, "YOGAKARAKA", 920, 86, "#FFE899", u2)
            big(ctx, "MEHNAT KA POORA FAL", 1000, 52, az.TEXT, u2, role="cond")
        elif k == "orbit":
            az.orbit_system(ctx, 820, 650, 430, S.T, highlight=cfg["planet"], u=u1)
            az.planet_badge(ctx, 1580, 600, 145, cfg["planet"], S.T, u=u2)
            if cfg.get("side"):
                for j, line in enumerate(cfg["side"].split("\n")):
                    big(ctx, line, 800 + j * 74, 64, "#FFE899", u2, x=1580)
        elif k == "tiles":
            items = cfg["items"]
            for i, (lbl, sub, kind, col) in enumerate(items):
                uu = seg(t, .3 + i * .16, 1.15 + i * .16)
                x = 130 + i * 570
                tile(ctx, x, 390, 520, 420, lbl, sub, col, uu, kind)
        elif k == "beams":
            # 3rd -> 7th and 11th aspect beams
            nodes = [("3RD", "GURU", 330, "#F5C542"), ("7TH", "RELATIONSHIPS", 960, "#E8A598"), ("11TH", "INCOME", 1590, "#34D399")]
            for i, (h, lbl, x, col) in enumerate(nodes):
                uu = seg(t, .25 + i * .14, 1.1 + i * .14)
                ctx.arc(x, 590, 115, 0, TAU); fill(ctx, "#06231B", .9 * uu); stroke(ctx, col, 5)
                text(ctx, h, x, 585, 52, col, "display", align="center", bold=True, a=uu)
                text(ctx, lbl, x, 730, 34, az.TEXT, "cond", align="center", bold=True, a=uu)
            for x2, col in ((960, "#E8A598"), (1590, "#34D399")):
                uu = seg(t, .65, 1.5)
                ctx.move_to(450, 560); ctx.line_to(x2 - 125, 560)
                src(ctx, col, .8 * uu); ctx.set_line_width(6); ctx.stroke()
                ctx.move_to(x2 - 160, 535); ctx.line_to(x2 - 125, 560); ctx.line_to(x2 - 160, 585); ctx.stroke()
            big(ctx, "GURU KI NAZAR", 900, 74, "#FFE899", u2)
        elif k == "date_range":
            big(ctx, "15 APR", 470, 180, "#F5C542", u1, x=520)
            big(ctx, "10 MAY", 470, 180, "#F5C542", u1, x=1400)
            big(ctx, "2027  ·  GOLDEN WINDOW", 650, 74, az.TEXT, u2)
            big(ctx, "SWAMI SHUKRA EXALTED", 850, 74, "#FFE899", u2)
            az.yantra_bg(ctx, 960, 880, 280, S.T, a=.14)
        elif k == "date_turn":
            uu = seg(t, .25, 1.1)
            rrect(ctx, 520, 310, 880, 540, 30); fill(ctx, "#0A1428", .92 * uu); stroke(ctx, "#F87171", 6)
            big(ctx, "3 JUNE", 550, 180, "#F87171", uu)
            big(ctx, "2027", 700, 96, az.GOLD_LT, u2)
            big(ctx, "SHANI → 12TH HOUSE", 820, 58, az.TEXT, u2, role="cond")
            az.planet_badge(ctx, 340, 760, 120, "shani", S.T, u=u2)
            az.planet_badge(ctx, 1580, 760, 120, "shani", S.T, u=u2)
        elif k == "timeline":
            y = 620
            ctx.move_to(280, y); ctx.line_to(1640, y)
            src(ctx, az.GOLD, .9 * u1); ctx.set_line_width(8); ctx.stroke()
            for mx in (600, 960, 1320):
                ctx.arc(mx, y, 13, 0, TAU); src(ctx, az.GOLD_LT, .85 * u1); ctx.fill()
            for x, d, c in ((280, "3 JUN", "#FF8C32"), (1640, "20 OCT", "#34D399")):
                ctx.arc(x, y, 26, 0, TAU); src(ctx, c, u2); ctx.fill()
                big(ctx, d, y - 76, 76, c, u2, x=x)
            big(ctx, "SHANI VAPAS LAUTENGE", 820, 72, "#FFE899", u2)
            big(ctx, "SADESATI PREVIEW BREAK", 930, 52, az.TEXT, u2, role="cond")
        elif k == "warning":
            x, y = 420, 620
            ctx.new_path(); ctx.move_to(x, y - 170); ctx.line_to(x - 190, y + 150); ctx.line_to(x + 190, y + 150); ctx.close_path()
            src(ctx, "#F87171", .9 * u1); ctx.fill_preserve(); src(ctx, "#FFE899", u1); ctx.set_line_width(6); ctx.stroke()
            big(ctx, "!", y + 110, 190, "#1A0E00", u1, x=x)
            meters(ctx, t, [("EXPENSE PRESSURE", 82), ("SLEEP ROUTINE", 64), ("BUDGET CONTROL", 78)], 800, 460, 880, step=160)
        elif k == "loan":
            az.planet_badge(ctx, 340, 620, 130, "shani", S.T, u=u1)
            ctx.arc(960, 620, 190, 0, TAU); src(ctx, "#F87171", .22 * u1); ctx.fill_preserve(); src(ctx, "#F87171", u1); ctx.set_line_width(7); ctx.stroke()
            ctx.move_to(830, 490); ctx.line_to(1090, 750); src(ctx, "#F87171", u1); ctx.set_line_width(12); ctx.stroke()
            big(ctx, "NO BIG LOAN", 900, 76, "#FFE899", u2)
            big(ctx, "NO NEW CREDIT", 990, 54, az.TEXT, u2, role="cond")
        elif k == "jar":
            uu = seg(t, .3, 1.2)
            glyph(ctx, "jar", 480, 610, 190, "#F5C542", uu)
            for i in range(5):
                yy = 740 - i * 34
                rrect(ctx, 390, yy, 180, 28, 8); fill(ctx, "#F5C542", .75 * uu)
            big(ctx, "SAVE 10%", 760, 120, "#F5C542", u2, x=1250)
            big(ctx, "PEHLE HI ALAG", 870, 62, az.TEXT, u2, x=1250, role="cond")
            big(ctx, "KAMAAI KA DAS PERCENT", 960, 48, az.MUTED, u2, x=1250, role="cond")
        elif k == "dim_star":
            cx, cy = 960, 600
            for i in range(16):
                a = i * TAU / 16 + S.T * .08
                r1, r2 = 120, 170 if i % 2 == 0 else 145
                ctx.move_to(cx + r1 * cos(a), cy + r1 * sin(a)); ctx.line_to(cx + r2 * cos(a), cy + r2 * sin(a))
            src(ctx, "#FAF0C8", .55 * u1); ctx.set_line_width(4); ctx.stroke()
            ctx.arc(cx, cy, 90, 0, TAU); src(ctx, "#FBCFE8", .35 * u1); ctx.fill()
            ctx.arc(cx, cy, 90, 0, TAU); src(ctx, "#FBCFE8", .8 * u1); ctx.set_line_width(4); ctx.stroke()
            big(ctx, "SHUKRA ASTA", 920, 76, "#FFE899", u2)
            big(ctx, "DIM VENUS · AVOID BIG MOVES", 1000, 48, az.TEXT, u2, role="cond")
        elif k == "eclipse":
            eclipse(ctx, 960, 600, 210, t, dur, u1)
            big(ctx, "SURYA GRAHAN", 940, 78, "#FFE899", u2)
            big(ctx, "SIDEREAL CANCER · 3RD HOUSE", 1020, 46, az.TEXT, u2, role="cond")
        elif k == "pause":
            uu = seg(t, .3, 1.15)
            for i, (lbl, kind) in enumerate((("WEDDING", "ring"), ("BIG BUY", "cart"), ("CONTRACT", "book"))):
                x = 240 + i * 480
                tile(ctx, x, 390, 420, 360, lbl, "PAUSE", "#FF8C32", seg(t, .25 + i * .15, 1.1 + i * .15), kind)
            big(ctx, "21 JUL – 9 SEP  ·  AROUND 2 AUG", 860, 58, "#FFE899", u2, role="cond")
        elif k == "globe":
            glyph(ctx, "globe", 520, 620, 240, "#F5C542", u1)
            for i in range(3):
                a = S.T * .35 + i * 1.4
                ctx.arc(520, 620, 250 + i * 36, a, a + 1.5)
                src(ctx, "#34D399" if i % 2 else "#FFE899", .75 * u1); ctx.set_line_width(5); ctx.stroke()
            big(ctx, "FOREIGN YOG", 800, 110, "#FFE899", u2, x=1320)
            big(ctx, "VIDESH YATRA", 900, 64, az.TEXT, u2, x=1320, role="cond")
            big(ctx, "LONG DISTANCE GAINS", 980, 46, az.MUTED, u2, x=1320, role="cond")
        elif k == "speech":
            cx, cy = 620, 600
            uu = seg(t, .3, 1.2)
            rrect(ctx, cx - 300, cy - 150, 600, 300, 36); fill(ctx, "#06231B", .9 * uu); stroke(ctx, "#F5C542", 5)
            ctx.move_to(cx - 60, cy + 140); ctx.line_to(cx - 120, cy + 230); ctx.line_to(cx + 20, cy + 145)
            src(ctx, "#06231B", .9 * uu); ctx.fill_preserve(); src(ctx, "#F5C542", 5); ctx.stroke()
            big(ctx, "SHANTI", 600, 84, "#FFE899", uu, x=cx)
            big(ctx, "NO BAHAS", 690, 54, az.TEXT, uu, x=cx, role="cond")
            big(ctx, "ELDERS SE", 820, 74, "#F5C542", u2, x=1330)
            big(ctx, "BAHAS MAT", 900, 74, "#FFE899", u2, x=1330)
        elif k == "home":
            glyph(ctx, "home", 380, 560, 190, "#F5C542", u1)
            glyph(ctx, "car", 960, 560, 190, "#34D399", seg(t, .45, 1.3))
            glyph(ctx, "lotus", 1540, 560, 190, "#E8A598", seg(t, .6, 1.5))
            for x, lbl in ((380, "HOME"), (960, "CAR"), (1540, "PEACE")):
                big(ctx, lbl, 800, 58, az.TEXT, u2, x=x, role="cond")
            big(ctx, "GURU 4TH · CAREER SUPPORT", 920, 62, "#FFE899", u2, role="cond")
        elif k == "relief":
            big(ctx, "20 OCT", 560, 210, "#34D399", u1)
            big(ctx, "SADESATI BREAK", 740, 84, "#FFE899", u2)
            big(ctx, "SHANI BACK IN 11TH", 860, 60, az.TEXT, u2, role="cond")
            for i in range(8):
                a = i * TAU / 8 + S.T * .2
                ctx.arc(960 + 480 * cos(a), 600 + 250 * sin(a), 16, 0, TAU)
                src(ctx, "#F5C542", .7 * u2); ctx.fill()
        elif k == "vault":
            glyph(ctx, "vault", 520, 600, 200, "#F5C542", u1)
            big(ctx, "SAVE 10%", 760, 120, "#F5C542", u2, x=1280)
            big(ctx, "FIRST DAY RULE", 870, 62, az.TEXT, u2, x=1280, role="cond")
            big(ctx, "EARLY INCOME", 960, 48, az.MUTED, u2, x=1280, role="cond")
        elif k == "calendar":
            glyph(ctx, "calendar", 480, 600, 200, "#F5C542", u1)
            glyph(ctx, "shield", 1350, 600, 200, "#34D399", seg(t, .5, 1.4))
            big(ctx, "BEFORE JUNE", 820, 74, "#FFE899", u2)
            big(ctx, "EMERGENCY FUND TAYYAR", 920, 58, az.TEXT, u2, role="cond")
        elif k == "sweet":
            uu = seg(t, .3, 1.2)
            glyph(ctx, "sweet", 520, 610, 210, "#FFF6E5", uu)
            glyph(ctx, "lotus", 1390, 610, 190, "#E8A598", u2)
            big(ctx, "FRIDAY", 840, 92, "#F5C542", u2, x=960)
            big(ctx, "WHITE SWEET · MAA LAKSHMI", 930, 52, az.TEXT, u2, role="cond")
        elif k == "diya":
            diya(ctx, 500, 640, 210, S.T, u1)
            glyph(ctx, "book", 1370, 610, 180, "#F5C542", u2)
            big(ctx, "SATURDAY", 840, 92, "#F5C542", u2, x=960)
            big(ctx, "SESAME OIL DIYA + HANUMAN CHALISA", 930, 46, az.TEXT, u2, role="cond")
        elif k == "calendar_rem":
            month_strip(ctx, 460, S.T, u1, active={0, 5, 6, 7, 8, 9})
            big(ctx, "START 1 JAN  ·  NEVER MISS 3 JUN–20 OCT", 760, 62, "#FFE899", u2, role="cond")
            meters(ctx, t, [("DISCIPLINE", 92), ("CONSISTENCY", 88)], 420, 860, 1080, step=140)
        elif k == "remedy_grid":
            tile(ctx, 180, 360, 720, 470, "FRIDAY", "WHITE SWEET", "#E8A598", seg(t, .25, 1.15), "sweet")
            tile(ctx, 1020, 360, 720, 470, "SATURDAY", "SESAME DIYA", "#F5C542", seg(t, .45, 1.35), "lotus")
            big(ctx, "3 JUN – 20 OCT: NEVER MISS", 920, 62, "#FFE899", u2, role="cond")
        elif k == "grip":
            az.rashi_icon(ctx, 520, 600, 220, "vrishabha", t=S.T, u=u1, glow=True)
            glyph(ctx, "mountain", 1380, 620, 230, "#F5C542", u2)
            big(ctx, "GRIP", 840, 130, "#FFE899", u2, x=960)
            big(ctx, "NOT SPEED", 940, 58, az.TEXT, u2, role="cond")
        elif k == "timeline_dates":
            dates = [("25 JAN", "GURU 3RD", "#F5C542"), ("3 JUN", "SHANI 12TH", "#FF8C32"),
                     ("20 OCT", "RELIEF", "#34D399"), ("26 NOV", "GURU 5TH", "#E8A598")]
            y = 620
            ctx.move_to(240, y); ctx.line_to(1680, y)
            src(ctx, az.GOLD, .85 * u1); ctx.set_line_width(7); ctx.stroke()
            for i, (d, lbl, col) in enumerate(dates):
                uu = seg(t, .25 + i * .12, 1.05 + i * .12)
                x = 300 + i * 440
                ctx.arc(x, y, 24, 0, TAU); src(ctx, col, uu); ctx.fill()
                big(ctx, d, y - 78, 76, col, uu, x=x)
                big(ctx, lbl, y + 86, 38, az.TEXT, uu, x=x, role="cond")
            big(ctx, "SCREENSHOT KAR LO", 880, 64, "#FFE899", u2, role="cond")
        elif k == "money":
            pass
    return fn


SLIDES = [
    dict(kind="wheel", pal="emerald", seed=3, title="VRISHABH 2027 RASHIFAL", sub="TAURUS | BULL | EARTH SIGN", bottom="EMERALD PROSPERITY"),
    dict(kind="money_leak", pal="emerald", seed=11, title="PAISA HAATH MEIN RUKTA NAHI?", sub="MEHNAT ZYADA · BACHAT KAM"),
    dict(kind="turn", pal="emerald", seed=17, title="2027: TURN AANE WALA HAI", sub="DO HAZAAR SATTAIS"),
    dict(kind="roadmap", pal="emerald", seed=23, title="3 BIG WINDOWS", sub="JAN–MAY · JUN–OCT · NOV–DEC"),
    dict(kind="window_card", pal="emerald", seed=29, title="JAN–MAY · KAMAAI", sub="1 JAN – 2 JUN | SHANI 11TH"),
    dict(kind="window_split", pal="emerald", seed=37, title="JUN–OCT SAVDHAANI", sub="NOV–DEC TEZI"),
    dict(kind="kundli", pal="emerald", seed=41, title="SHANI IN 11TH HOUSE", sub="1 JAN – 2 JUN 2027 | LABH BHAV", planet="shani", house=11, hl=[11], side="LABH\nBHAV"),
    dict(kind="icons", pal="emerald", seed=47, title="PROMOTION · DEALS · PAISA WAPAS", sub="MEHNAT KA HISAAB", items=[
        ("PROMOTION", "CAREER GROWTH", "up", "#F5C542"),
        ("NEW DEALS", "BUSINESS", "brief", "#34D399"),
        ("MONEY BACK", "STUCK PAISA", "coin", "#FF8C32")]),
    dict(kind="meters", pal="emerald", seed=53, title="LABH BHAV ACTIVE", sub="GAINS · NETWORK · INCOME", color="#F5C542",
         items=[("GAINS & INCOME", 90), ("CAREER GROWTH", 86), ("NETWORK SUPPORT", 82)]),
    dict(kind="seal", pal="emerald", seed=61, title="SHANI: YOGAKARAKA", sub="VRISHABH KE LIYE SHUBH"),
    dict(kind="orbit", pal="emerald", seed=67, title="EXALTED GURU IN 3RD", sub="25 JAN – 26 JUN 2027", planet="guru", side="3RD\nHOUSE"),
    dict(kind="tiles", pal="emerald", seed=71, title="HIMAT · SPEECH · SHORT TRIPS", sub="GURU IN 3RD HOUSE", items=[
        ("HIMAT", "COURAGE", "up", "#F5C542"),
        ("SPEECH", "TAKAT", "brief", "#34D399"),
        ("TRIPS", "SHORT YATRA", "plane", "#FF8C32")]),
    dict(kind="beams", pal="emerald", seed=79, title="GURU ASPECTS 7TH & 11TH", sub="RELATIONSHIPS + INCOME GROWTH"),
    dict(kind="date_range", pal="emerald", seed=83, title="15 APR – 10 MAY", sub="GOLDEN WINDOW | VENUS EXALTED"),
    dict(kind="orbit", pal="emerald", seed=89, title="SHUKRA EXALTED IN 11TH", sub="15 APR – 10 MAY 2027", planet="shukra", side="11TH\nLABH"),
    dict(kind="icons", pal="emerald", seed=97, title="DEAL · CAREER MOVE · SIGNING", sub="SABSE GOLDEN TIME", items=[
        ("BIG DEAL", "SIGNING", "brief", "#F5C542"),
        ("CAREER MOVE", "PROMOTION", "up", "#34D399"),
        ("GOLDEN WINDOW", "15 APR–10 MAY", "clock", "#FF8C32")]),
    dict(kind="date_turn", pal="indigo", seed=101, title="3 JUNE: SHANI IN 12TH", sub="SADE SATI PREVIEW SHURU", color="#F87171"),
    dict(kind="kundli", pal="indigo", seed=107, title="SADE SATI: FIRST GLIMPSE", sub="3 JUN – 20 OCT 2027 | 12TH HOUSE", planet="shani", house=12, hl=[12], side="PREVIEW\nONLY"),
    dict(kind="timeline", pal="indigo", seed=113, title="ONLY TILL 20 OCTOBER", sub="SHANI RETURNS TO 11TH", color="#F87171"),
    dict(kind="warning", pal="indigo", seed=127, title="EXPENSES UP · SLEEP DISTURBED", sub="JUN–OCT | WATCH BUDGET", color="#F87171"),
    dict(kind="loan", pal="indigo", seed=131, title="NO BIG LOAN OR CREDIT", sub="CASH FLOW CONTROL", color="#F87171"),
    dict(kind="jar", pal="indigo", seed=137, title="SAVE 10% EARLY", sub="KAMAAI KA DAS PERCENT", color="#E6C677"),
    dict(kind="dim_star", pal="indigo", seed=139, title="21 JUL – 9 SEP: SHUKRA ASTA", sub="VENUS COMBUST | AVOID BIG MOVES", color="#F87171"),
    dict(kind="eclipse", pal="indigo", seed=149, title="2 AUGUST: SURYA GRAHAN", sub="SIDEREAL CANCER | 3RD HOUSE", color="#F87171"),
    dict(kind="pause", pal="indigo", seed=151, title="PAUSE BIG DECISIONS", sub="WEDDING · BIG BUY · CONTRACT", color="#F87171"),
    dict(kind="orbit", pal="emerald", seed=157, title="RAHU IN 9TH HOUSE", sub="ALL YEAR | FOREIGN YOG", planet="rahu", side="9TH\nFOREIGN"),
    dict(kind="globe", pal="emerald", seed=163, title="RAHU: FOREIGN YOG", sub="VIDESH YATRA · LONG DISTANCE GAINS"),
    dict(kind="speech", pal="emerald", seed=167, title="DON'T ARGUE WITH ELDERS", sub="RAHU 9TH | PATIENCE WINS"),
    dict(kind="home", pal="emerald", seed=173, title="26 JUNE: GURU IN 4TH", sub="HOME · CAR · PEACE · CAREER SUPPORT"),
    dict(kind="relief", pal="rose_gold", seed=179, title="20 OCT: SADE SATI BREAK", sub="SHANI BACK IN 11TH"),
    dict(kind="orbit", pal="rose_gold", seed=181, title="26 NOV: GURU IN 5TH", sub="LOVE · STUDIES · CREATIVITY", planet="guru", side="5TH\nLOVE"),
    dict(kind="vault", pal="rose_gold", seed=191, title="SAVE 10% OF EARLY INCOME", sub="FIRST DAY RULE"),
    dict(kind="calendar", pal="rose_gold", seed=193, title="EMERGENCY FUND BEFORE JUNE", sub="JUN–OCT SAFETY NET"),
    dict(kind="sweet", pal="rose_gold", seed=197, title="FRIDAY: WHITE SWEET", sub="MAA LAKSHMI | SHUKRAWAR"),
    dict(kind="diya", pal="rose_gold", seed=199, title="SATURDAY: SESAME OIL DIYA", sub="HANUMAN CHALISA | SHANIVAR"),
    dict(kind="calendar_rem", pal="rose_gold", seed=211, title="START 1 JANUARY", sub="DON'T MISS 3 JUN – 20 OCT"),
    dict(kind="remedy_grid", pal="rose_gold", seed=223, title="3 JUN – 20 OCT: NEVER MISS", sub="FRIDAY + SATURDAY ROUTINE"),
    dict(kind="grip", pal="emerald", seed=227, title="BULL STRENGTH = GRIP", sub="NOT SPEED | HOLD THE RIGHT TIME"),
    dict(kind="timeline_dates", pal="emerald", seed=229, title="2027: HOLD THE RIGHT TIME", sub="25 JAN · 3 JUN · 20 OCT · 26 NOV"),
    dict(kind="finale", pal="emerald", seed=233, title="VRISHABH 2027", sub="GRIP MAZBOOT KARO"),
]

NAMES = [
    "Vrishabh 2027 Hook", "Paisa Rukta Nahi", "2027 Turn", "3 Big Windows", "Jan-May Kamaai", "Jun-Oct vs Nov-Dec",
    "Shani 11th House", "Promotion Deals Paisa", "Labh Bhav Meters", "Shani Yogakaraka", "Guru 3rd Orbit",
    "Himat Speech Trips", "Guru Aspects 7th 11th", "15 Apr 10 May", "Shukra Exalted 11th", "Deal Career Signing",
    "3 June Shani 12th", "Sade Sati Preview", "Only Till 20 Oct", "Expenses Sleep", "No Big Loan", "Save 10 Early",
    "Shukra Asta", "2 Aug Eclipse", "Pause Big Decisions", "Rahu 9th Orbit", "Rahu Foreign Yog", "No Elder Argument",
    "Guru 4th Home", "20 Oct Relief", "Guru 5th Orbit", "Save 10 Vault", "Emergency Fund", "Friday White Sweet",
    "Saturday Diya", "Start 1 Jan", "Never Miss Routine", "Bull Grip", "Key Dates Timeline", "Vrishabh 2027 Finale",
]

film = Film(preset="yt1080", finish="vibrant_astro", fade_in=.5, fade_out=.8)

for i, cfg in enumerate(SLIDES):
    film.scene(B[i], B[i + 1], draw_slide(i, cfg), name=NAMES[i],
               trans=TRANS[i % len(TRANS)] if i else "cut", td=.3)

film.voice("voice.mp3")
film.bed("cosmic", 0, END, .40).bed("tanpura", 0, END, .22)
film.bed("pulse", T[8].start, T[15].start, .14).bed("fire", T[17].start, T[18].end, .10)
for b in B[1:-1]:
    film.cue(max(b - .1, 0), "whoosh", dur=.45, gain=.45)
for idx, freq in [(2, 660), (4, 392), (9, 330), (13, 784), (16, 262), (23, 392), (29, 528), (33, 660), (37, 880)]:
    film.cue(B[idx] + .2, "chime", freq=freq, gain=.42)
film.cue(B[16] - .9, "riser", dur=.9, gain=.4)

if __name__ == "__main__":
    film.run()
