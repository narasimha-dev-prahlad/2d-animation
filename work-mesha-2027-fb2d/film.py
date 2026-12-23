import sys
from math import cos, sin, radians
from pathlib import Path
SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import astro as az

# Mesha 2027 Rashifal — Facebook 2D edition (9:16, 24 slides, same Hindi audio as work-mesha-2027-vertical).
# ~30% visual change vs the previous vertical film: toran arches, mandala halos, radial gauges, segmented meters,
# stat cards, lotus dividers, caution card, crescent moon, stepped tower, plus palette swaps and new layouts.
# On-screen text: short Roman Hinglish only. No engine edits; helpers below are local.
T = Timing.load("timing.json")
END = T[-1].end + 0.5
W_, H_ = 1080, 1920

def fr(i, f):
    return T[i].start + f * (T[i].end - T[i].start)

B = [0.0,
     T[1].start, fr(1, .55),
     T[2].start, fr(2, .5),
     T[3].start, fr(3, .5),
     T[4].start, fr(4, .34), fr(4, .67),
     T[5].start, fr(5, .26), fr(5, .52), fr(5, .76),
     T[6].start, fr(6, .36), fr(6, .68),
     T[7].start, fr(7, .5),
     T[8].start, fr(8, .5),
     T[9].start, fr(9, .34), fr(9, .67),
     END]
assert len(B) == 25, len(B)

TRANS = ["fade", "whip", "zoom", "iris", "fade", "wipe", "push", "fade"]


def bg(ctx, t, pal, seed, glow_color=None):
    az.set_palette(pal)
    az.cosmos(ctx, t, pal=pal, seed=seed)
    az.yantra_bg(ctx, W_ / 2, 1050, 520, t, a=0.10, color=glow_color)


def banner(ctx, t, title, sub, color=None):
    az.transit_banner(ctx, title, sub, u=seg(t, .05, .85), color=color)


def big(ctx, s, y, size, color, u, x=W_ / 2, role="display"):
    if u > 0.01:
        text(ctx, s, x, y, size, color, role, align="center", bold=True, a=u, max_w=W_ - 60)


def meters(ctx, t, items, x, y, w, step=128):
    for i, (lbl, val) in enumerate(items):
        az.bhagya_meter(ctx, x, y + i * step, w, lbl, val, t, u=seg(t, .45 + i * .2, 1.5 + i * .2))


# ---------- new local helpers (2D Facebook variant) ----------
def toran(ctx, cx, y, w, t, u, color=None, n=9):
    if u <= 0.01:
        return
    col = color or az.GOLD_LT
    x0 = cx - w / 2
    ctx.save()
    for i in range(n):
        fx = x0 + (i + .5) * w / n
        sw = .30 * w / n * (0.8 + 0.2 * sin(t * 2.2 + i * .7))
        ctx.new_path()
        ctx.move_to(fx - sw, y)
        ctx.curve_to(fx - sw * 1.5, y + 46, fx + sw * 1.5, y + 46, fx + sw, y)
        src(ctx, col, .8 * u); ctx.set_line_width(4); ctx.stroke()
        ctx.new_path(); ctx.arc(fx, y + 54, 6, 0, TAU)
        src(ctx, "#FF8C32" if i % 2 else col, .95 * u); ctx.fill()
    rrect(ctx, x0, y - 18, w, 20, 10); fill(ctx, "#120C30", .85 * u); stroke(ctx, col, 3, .9 * u)
    for i in range(12):
        px = x0 + 14 + i * (w - 28) / 11
        ctx.new_path(); ctx.arc(px, y - 8, 5, 0, TAU); src(ctx, col, .95 * u); ctx.fill()
    ctx.restore()


def mandala(ctx, cx, cy, r, t, u, color=None, petals=16, a=.32):
    if u <= 0.01:
        return
    col = color or az.GOLD_LT
    ctx.save(); ctx.translate(cx, cy)
    for ring, (rr, rot, n) in enumerate([(r, t * .06, petals), (r * .82, -t * .09, max(8, petals // 2))]):
        for i in range(n):
            ctx.save(); ctx.rotate(i * TAU / n + rot)
            ctx.new_path()
            ctx.move_to(0, -rr * .6)
            ctx.curve_to(rr * .22, -rr * .78, rr * .22, -rr * .98, 0, -rr)
            ctx.curve_to(-rr * .22, -rr * .98, -rr * .22, -rr * .78, 0, -rr * .6)
            src(ctx, col, a * u * (.75 if ring else 1)); ctx.set_line_width(3); ctx.stroke()
            ctx.restore()
    for rr in (r * .6, r * 1.05):
        ctx.new_path(); ctx.arc(0, 0, rr, 0, TAU); src(ctx, col, a * .7 * u); ctx.set_line_width(2.5); ctx.stroke()
    ctx.restore()


def radial_gauge(ctx, cx, cy, r, val, label, color, t, u):
    if u <= 0.01:
        return
    cur = val * ease_out(u, 3)
    a0, a1 = radians(135), radians(405)
    ctx.save(); ctx.translate(cx, cy)
    ctx.new_path(); ctx.arc(0, 0, r, a0, a1)
    src(ctx, "#FFFFFF", .16 * u); ctx.set_line_width(24); ctx.set_line_cap(1); ctx.stroke()
    ctx.new_path(); ctx.arc(0, 0, r, a0, a0 + (a1 - a0) * cur / 100)
    src(ctx, color, .95 * u); ctx.set_line_width(24); ctx.stroke(); ctx.set_line_cap(0)
    text(ctx, f"{int(round(cur))}%", 0, 18, r * .5, color, "display", align="center", bold=True, a=u)
    lines = wrap(ctx, label.upper(), r * 2.1, "cond", 32)[:2]
    for i, ln in enumerate(lines):
        text(ctx, ln, 0, r + 54 + i * 34, 32, az.TEXT, "cond", align="center", bold=True, a=u, max_w=r * 2.2)
    ctx.restore()


def seg_meter(ctx, x, y, w, label, score, t, u, color=None):
    if u <= 0.01:
        return
    col = color or az.GOLD
    text(ctx, label.upper(), x, y - 16, 34, az.TEXT, "cond", align="left", bold=True, a=u, max_w=w - 150,
         shadow=("#000000", 0, 2, .5))
    text(ctx, f"{int(round(score * ease_out(u, 3)))}%", x + w, y - 16, 36, col, "mono", align="right", bold=True, a=u)
    n = 10; gap = 10; bw = (w - gap * (n - 1)) / n; on = int(round(score / 10))
    for i in range(n):
        uu = seg(t, .15 + i * .055, .45 + i * .055)
        xx = x + i * (bw + gap)
        rrect(ctx, xx, y, bw, 30, 8)
        fill(ctx, col if i < on else "#FFFFFF", (.95 * uu if i < on else .12 * uu))
        if i < on:
            rrect(ctx, xx, y, bw, 30, 8); stroke(ctx, "#FFFFFF", 2, .45 * uu)


def stat_card(ctx, x, y, w, h, value, label, color, u, bar=None):
    if u <= 0.01:
        return
    rrect(ctx, x, y, w, h, 26); fill(ctx, "#120C30", .92 * u)
    rrect(ctx, x, y, w, h, 26); stroke(ctx, color, 5, .95 * u)
    rrect(ctx, x + 20, y + 20, w - 40, 12, 6); fill(ctx, color, .9 * u)
    text(ctx, value, x + w / 2, y + h * .53, min(100, int(h * .38)), color, "display", align="center", bold=True, a=u,
         max_w=w - 50, shadow=("#000000", 0, 3, .5))
    text(ctx, label.upper(), x + w / 2, y + h * .78, 34, az.TEXT, "cond", align="center", bold=True, a=u, max_w=w - 40)
    if bar is not None:
        by = y + h - 46; bx = x + 40; bw = w - 80
        rrect(ctx, bx, by, bw, 16, 8); fill(ctx, "#FFFFFF", .12 * u)
        rrect(ctx, bx, by, max(16, bw * bar / 100 * ease_out(u, 3)), 16, 8); fill(ctx, color, .95 * u)


def lotus_divider(ctx, cx, y, w, u, color=None):
    if u <= 0.01:
        return
    col = color or az.GOLD_LT
    ctx.save()
    for i in range(5):
        L = 46 - abs(i - 2) * 6
        ctx.save(); ctx.translate(cx, y); ctx.rotate((i - 2) * .42)
        ctx.new_path(); ctx.move_to(0, 0)
        ctx.curve_to(-18, -L * .55, -14, -L, 0, -L)
        ctx.curve_to(14, -L, 18, -L * .55, 0, 0); ctx.close_path()
        src(ctx, col, .22 * u); ctx.fill_preserve(); src(ctx, col, .85 * u); ctx.set_line_width(3); ctx.stroke()
        ctx.restore()
    for s in (-1, 1):
        ctx.new_path(); ctx.move_to(cx + s * 54, y - 8); ctx.line_to(cx + s * w / 2, y - 8)
        src(ctx, col, .55 * u); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()


def pill(ctx, s, cx, y, fs, bg, fg, u):
    if u <= 0.01:
        return
    h = int(fs * 1.9); tw = text_w(ctx, s, "cond", fs, bold=True); w = tw + 68
    rrect(ctx, cx - w / 2, y - h / 2, w, h, h / 2); fill(ctx, bg, .95 * u)
    rrect(ctx, cx - w / 2, y - h / 2, w, h, h / 2); stroke(ctx, fg, 3, .95 * u)
    text(ctx, s, cx, y + fs * .34, fs, fg, "cond", align="center", bold=True, a=u, max_w=W_ - 80)


def crescent(ctx, cx, cy, r, t, u, color=None):
    if u <= 0.01:
        return
    col = color or az.CYAN
    ctx.set_source(rad(cx, cy, r * .2, r * 1.65, [(0, col, .35 * u), (1, col, 0)]))
    ctx.new_path(); ctx.arc(cx, cy, r * 1.65, 0, TAU); ctx.fill()
    ctx.new_path()
    ctx.arc(cx, cy, r, radians(90), radians(270))
    ctx.arc_negative(cx + r * .42, cy, r * .9, radians(247), radians(113))
    ctx.close_path()
    ctx.set_source(rad(cx - r * .35, cy, 0, r * 1.25, [(0, "#FFF6D8", .98 * u), (.7, "#FFE899", .95 * u), (1, "#FFD166", .9 * u)]))
    ctx.fill()
    for i in range(8):
        a_ = i * 1.3 + t * .35; rr = r * (1.32 + .18 * sin(i * 2.1 + t))
        ctx.new_path(); ctx.arc(cx + rr * cos(a_), cy + rr * sin(a_), 5 + (i % 3) * 2, 0, TAU)
        src(ctx, col, .85 * u); ctx.fill()


def tile_icon(ctx, kind, cx, cy, r, col, u):
    if u <= 0.01:
        return
    ctx.save(); ctx.translate(cx, cy)
    ctx.new_path(); ctx.arc(0, 0, r, 0, TAU); fill(ctx, col, .18 * u); stroke(ctx, col, 4, .9 * u)
    src(ctx, col, .95 * u); ctx.set_line_width(5)
    if kind == "coin":
        ctx.new_path(); ctx.arc(0, 0, r * .5, 0, TAU); ctx.stroke()
        ctx.new_path(); ctx.arc(0, 0, r * .24, 0, TAU); ctx.stroke()
    elif kind == "heart":
        ctx.new_path(); ctx.move_to(0, r * .5)
        ctx.curve_to(-r * .7, 0, -r * .45, -r * .55, 0, -r * .18)
        ctx.curve_to(r * .45, -r * .55, r * .7, 0, 0, r * .5); ctx.stroke()
    elif kind == "ring":
        ctx.new_path(); ctx.arc(0, r * .12, r * .38, 0, TAU); ctx.stroke()
        ctx.new_path(); ctx.move_to(-r * .22, -r * .28); ctx.line_to(0, -r * .58); ctx.line_to(r * .22, -r * .28); ctx.stroke()
    else:
        for i, hh in enumerate((.28, .5, .74)):
            ctx.new_path(); ctx.move_to(-r * .5 + i * r * .38, r * .5); ctx.line_to(-r * .5 + i * r * .38, r * (.5 - hh))
            ctx.stroke()
        ctx.new_path(); ctx.move_to(-r * .5, r * .05); ctx.line_to(r * .5, -r * .45); ctx.stroke()
    ctx.restore()


def diya(ctx, cx, cy, r, t, u):
    if u <= 0.01:
        return
    fl = 1 + 0.14 * noise1(t * 3.1, 7)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(max(.05, u), max(.05, u))
    ctx.set_source(rad(0, -r * .35, 0, r * 1.5, [(0, "#FFB84D", .55 * u), (1, "#FFB84D", 0)]))
    ctx.new_path(); ctx.arc(0, -r * .35, r * 1.5, 0, TAU); ctx.fill()
    ctx.save(); ctx.scale(1, .42); ctx.new_path(); ctx.arc(0, 0, r, 0, TAU); ctx.restore()
    src(ctx, "#7C2D12", u); ctx.fill_preserve(); src(ctx, az.GOLD_LT, u); ctx.set_line_width(5); ctx.stroke()
    ctx.save(); ctx.translate(0, -r * .44); ctx.scale(.72, 1.45 * fl)
    ctx.set_source(rad(0, 0, 0, r * .42, [(0, "#FFF3C4", .95 * u), (.55, "#FF8C32", u), (1, "#FF8C32", 0)]))
    ctx.new_path(); ctx.arc(0, 0, r * .34, 0, TAU); ctx.fill()
    ctx.set_source(rad(0, r * .1, 0, r * .2, [(0, "#FFFFFF", .95 * u), (1, "#FFE899", 0)]))
    ctx.new_path(); ctx.arc(0, r * .08, r * .16, 0, TAU); ctx.fill(); ctx.restore()
    ctx.restore()


def eclipse2(ctx, cx, cy, r, t, dur, u):
    if u <= 0.01:
        return
    ph = clamp(t / max(dur, .1), 0, 1)
    mx = cx + (0.5 - ph) * -2 * r * 1.2
    ctx.save()
    for i in range(20):
        a = i * TAU / 20 + t * .15
        ctx.new_path()
        ctx.move_to(cx + r * 1.18 * cos(a), cy + r * 1.18 * sin(a))
        ctx.line_to(cx + r * (1.42 + .05 * sin(i * 2.3 + t * 3)), cy + r * 1.42 * sin(a))
        src(ctx, az.GOLD_LT, .7 * u); ctx.set_line_width(5); ctx.stroke()
    for rr, col, lw in ((r * 1.14, az.CYAN, 4), (r * 1.05, az.GOLD_LT, 6)):
        ctx.new_path(); ctx.arc(cx, cy, rr, 0, TAU); src(ctx, col, .8 * u); ctx.set_line_width(lw); ctx.stroke()
    ctx.set_source(rad(cx, cy, 0, r * 1.12, [(0, "#FFE899", u), (.78, "#FF8C32", u), (1, "#FF8C32", .25 * u)]))
    ctx.new_path(); ctx.arc(cx, cy, r, 0, TAU); ctx.fill()
    ctx.new_path(); ctx.arc(mx, cy, r * .95, 0, TAU); src(ctx, "#0B0B1E", .97 * u); ctx.fill_preserve()
    src(ctx, az.CYAN, .9 * u); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def month_grid(ctx, y, t, u):
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    if u <= 0.01:
        return
    w, h, gx, gy = 240, 112, 16, 18
    x0 = (W_ - (4 * w + 3 * gx)) / 2
    ctx.save()
    for i, m in enumerate(months):
        best = 6 <= i <= 10
        x = x0 + (i % 4) * (w + gx)
        yy = y + (i // 4) * (h + gy) + (1 - ease_out(seg(u, i * .04, i * .04 + .3), 3)) * 24
        rrect(ctx, x, yy, w, h, 20)
        fill(ctx, "#FF8C32" if best else "#120C30", u * (.94 if best else .86))
        stroke(ctx, "#FFD166" if best else "#5B2CE0", 4 if best else 2)
        text(ctx, m, x + w / 2, yy + h * .58, 38, "#1A0E00" if best else "#FFF6E5", "display",
             align="center", bold=True, a=u)
        if best:
            text(ctx, "*", x + w - 26, yy + 30, 28, "#FFD166", "sans", align="center", a=u)
    ctx.restore()


# ---------- slide config: 24 slides, same beats; restyled layouts + palette swaps ----------
SLIDES = [
 dict(kind="wheel", pal="cosmic", seed=3, title="MESHA 2027 RASHIFAL", sub="12 RASHIYON KA BHAGYA CHAKRA"),
 dict(kind="date", pal="vedic_gold", seed=11, title="3 JUNE 2027", sub="AAPKI ZINDAGI KA BADA TURN"),
 dict(kind="gauges", pal="midnight", seed=23, title="POORE SAAL KA BHAGYA", sub="MESHA RASHI | ARIES"),
 dict(kind="orbit", pal="midnight", seed=31, title="SHANI DEV: MESHA MEIN ENTRY", sub="GRAHA: SHANI | PEAK PHASE SHURU", planet="shani", color="#60A5FA", side="right"),
 dict(kind="kundli", pal="midnight", seed=41, title="SHANI LAGNA MEIN", sub="1ST HOUSE | SADHESATI PEAK", planet="shani", house=1, hl=[1], side="SADHESATI\nPEAK PHASE", hx=0, hy=-160, color="#60A5FA"),
 dict(kind="seg_meters", pal="vedic_gold", seed=53, title="SADHESATI PRESSURE", sub="GHABRAO MAT — RAASTA KHULEGA", color="#FFD166",
      items=[("SADHESATI PRESSURE", 90, "#FF8C32"), ("DHAIRYA / SABR", 78, "#FFD166"), ("MEHNAT KA FAL", 72, "#2EE59D")]),
 dict(kind="date_cards", pal="cosmic", seed=61, title="20 OCTOBER: SHANI VAPAS", sub="PEAK KE BAAD RELIEF"),
 dict(kind="orbit", pal="cosmic", seed=71, title="RAHU IN CAREER HOUSE", sub="GRAHA: RAHU | POORE SAAL", planet="rahu", color="#A78BFA", side="left"),
 dict(kind="kundli", pal="cosmic", seed=83, title="RAHU: 10TH HOUSE", sub="CAREER HOUSE | MAUKE AUR GROWTH", planet="rahu", house=10, hl=[10], side="CAREER\nGROWTH", hx=160, hy=0, color="#A78BFA"),
 dict(kind="seg_meters", pal="midnight", seed=97, title="MAUKE + GROWTH", sub="SHORTCUT MAT LO", color="#A78BFA", stamp="SAVDHAAN",
      items=[("CAREER MAUKE", 88, "#60A5FA"), ("GROWTH", 84, "#2EE59D"), ("SHORTCUT RISK", 30, "#FF5C7A")]),
 dict(kind="kundli", pal="vedic_gold", seed=103, title="GURU IN 5TH HOUSE", sub="PAANCHVEIN BHAAT | GOLDEN TIME", planet="guru", house=5, hl=[5], side="GOLDEN\nTIME", hx=-253, hy=160, color="#FFD166"),
 dict(kind="date_window", pal="vedic_gold", seed=109, title="26 JUN – 26 NOV 2027", sub="GURU KA GOLDEN PERIOD"),
 dict(kind="tiles", pal="cosmic", seed=113, title="GOLDEN TIME KHULEGA", sub="PAISA · LOVE · SHADI · INVESTMENT"),
 dict(kind="meters", pal="midnight", seed=127, title="GOLDEN TIME METERS", sub="JUN – NOV: SABSE BADHIYA", color="#F5C542",
      items=[("PAISA & DHAN", 92), ("LOVE LIFE", 88), ("SHADI YOG", 90), ("INVESTMENT", 86)]),
 dict(kind="eclipse", pal="midnight", seed=131, title="SURYA GRAHAN: 2 AUG 2027", sub="GRAHAN KE AASPAAS SAVDHAAN", color="#60A5FA"),
 dict(kind="warning", pal="cosmic", seed=139, title="PROPERTY DEAL SE BACHO", sub="2 AUG KE AASPAAS RUKO"),
 dict(kind="sleep", pal="cosmic", seed=149, title="NEEND KA ROUTINE THEEK", sub="REST = TAAKAT", color="#6BE5FF"),
 dict(kind="months", pal="vedic_gold", seed=157, title="JUL – NOV: BEST MAHINE", sub="2027 KE SABSE SHUBH MAHINE"),
 dict(kind="stat_cards", pal="vedic_gold", seed=163, title="JULY SE NOVEMBER", sub="HAR KAAM MEIN TEZI", color="#FFD166",
      items=[("94", "BHAGYA SAATH", 94, "#FFD166"), ("89", "KAAM MEIN TEZI", 89, "#2EE59D"), ("91", "LABH", 91, "#FFB347")]),
 dict(kind="diya", pal="vedic_gold", seed=167, title="HAR SHANIVAR DIYA JALAO", sub="TIL KE TEL KA DEEPAK"),
 dict(kind="chalisa", pal="cosmic", seed=173, title="MANGALVAR: HANUMAN CHALISA", sub="PADHO — MAN KO SHAKTI MILEGI", color="#FF8C32"),
 dict(kind="wheel", pal="midnight", seed=179, title="2027: TOOTEGA NAHI", sub="PEHLE SE ZYADA MAZBOOT", rays=True, bottom="PEHLE SE ZYADA MAZBOOT"),
 dict(kind="tower", pal="cosmic", seed=181, title="MAZBOOT BANO", sub="PEHLE SE ZYADA MAZBOOT"),
 dict(kind="finale", pal="cosmic", seed=191, title="MESHA 2027", sub="ROZ RASHIFAL KE LIYE SUBSCRIBE KAREIN"),
]

film = Film(preset="shorts", finish="vibrant_astro", fade_in=.5, fade_out=.8)


def draw_slide(idx, cfg):
    def fn(ctx, t, S):
        dur = max(S.dur if hasattr(S, "dur") else (B[idx + 1] - B[idx]), .1)
        bg(ctx, S.T, cfg["pal"], cfg["seed"], cfg.get("color"))
        banner(ctx, t, cfg["title"], cfg["sub"], cfg.get("color"))
        u1, u2 = seg(t, .3, 1.3), seg(t, .6, 1.7)
        k = cfg["kind"]
        if k == "wheel":
            toran(ctx, 540, 330, 760, S.T, u1)
            mandala(ctx, 540, 1040, 430, S.T, u1, a=.26)
            if cfg.get("rays"):
                for i in range(20):
                    a = i * TAU / 20 + S.T * .12
                    ctx.new_path()
                    ctx.move_to(540 + 386 * cos(a), 1040 + 386 * sin(a))
                    ctx.line_to(540 + 436 * cos(a), 1040 + 436 * sin(a))
                    src(ctx, "#FFD166", .8 * u1); ctx.set_line_width(6); ctx.stroke()
            az.zodiac_wheel(ctx, 540, 1040, 340, S.T, active="mesha", rot_speed=.05 if idx < 20 else -.045, u=u1)
            if cfg.get("bottom"):
                pill(ctx, cfg["bottom"], 540, 1560, 42, "#120C30", az.GOLD_LT, u2)
        elif k == "finale":
            mandala(ctx, 540, 900, 430, S.T, u1, a=.28)
            az.zodiac_wheel(ctx, 540, 900, 340, S.T, active="mesha", rot_speed=-.04, u=u1)
            pill(ctx, "MESHA 2027", 540, 1400, 56, "#120C30", az.GOLD_LT, u2)
            pill(ctx, "ROZ RASHIFAL KE LIYE SUBSCRIBE KAREIN", 540, 1500, 34, "#1A0E00", "#FFD166", u2)
            big(ctx, "PARAMPARIK MARGDARSHAN — MANORANJAN KE LIYE", 1620, 32, az.MUTED, u2, role="cond")
        elif k == "date":
            toran(ctx, 540, 330, 760, S.T, u1)
            for i in range(14):  # soft sun rays behind the date
                a = radians(-90 + (i - 6.5) * 13)
                ctx.new_path()
                ctx.move_to(540 + 150 * cos(a), 690 + 150 * sin(a)); ctx.line_to(540 + 250 * cos(a), 690 + 250 * sin(a))
                src(ctx, "#FFD166", .28 * u1); ctx.set_line_width(6); ctx.stroke()
            big(ctx, "3 JUNE", 660, 150, "#FFD166", u2)
            big(ctx, "2027", 790, 112, az.TEXT, u2)
            az.rashi_card(ctx, "mesha", S.T, u=u1, y=840,
                          sub="Teen June ko aapki zindagi mein ek bada turn aane waala hai.")
            az.constellation(ctx, 540, 1710, 110, S.T, "mesha", u=u2)
        elif k == "gauges":
            mandala(ctx, 540, 560, 230, S.T, u1, a=.34)
            az.rashi_icon(ctx, 540, 560, 125, "mesha", t=S.T, u=u1, glow=True)
            g = [("CAREER & VYAPAR", 88, "#FFD166", 290, 985), ("DHAN & PAISA", 82, "#6BE5FF", 790, 985),
                 ("PREM & SAMBANDH", 76, "#FF8FB8", 290, 1395), ("SEHAT & URJA", 80, "#2EE59D", 790, 1395)]
            for i, (lbl, val, col, gx, gy) in enumerate(g):
                radial_gauge(ctx, gx, gy, 150, val, lbl, col, S.T, seg(t, .35 + i * .15, 1.3 + i * .15))
        elif k == "orbit":
            mandala(ctx, 540, 1030, 430, S.T, u1, a=.26)
            az.orbit_system(ctx, 540, 1030, 400, S.T, highlight=cfg["planet"], u=u1, show_labels=False)
            bx = 895 if cfg.get("side") == "right" else 185
            az.planet_badge(ctx, bx, 510, 100, cfg["planet"], S.T, u=u2)
        elif k == "kundli":
            toran(ctx, 540, 330, 760, S.T, u1)
            pl = {cfg["house"]: [{"shani": "Sa", "rahu": "Ra", "guru": "Gu"}[cfg["planet"]]]}
            az.kundli(ctx, 540, 820, 640, lagna="mesha", planets=pl, u=u1,
                      highlight_houses=cfg["hl"], title="LAGNA KUNDLI")
            px, py = 540 + cfg["hx"], 820 + cfg["hy"]
            pr = 40 + 8 * sin(S.T * 5)
            ctx.new_path(); ctx.arc(px, py, pr, 0, TAU)
            src(ctx, cfg.get("color") or az.GOLD_LT, .85 * u2); ctx.set_line_width(5); ctx.stroke()
            az.planet_badge(ctx, 540, 1300, 115, cfg["planet"], S.T, u=u2)
            for j, line in enumerate(cfg["side"].split("\n")):
                big(ctx, line, 1510 + j * 82, 78, cfg.get("color") or "#FFD166", u2)
        elif k == "seg_meters":
            toran(ctx, 540, 330, 760, S.T, u1)
            for i, (lbl, val, col) in enumerate(cfg["items"]):
                seg_meter(ctx, 110, 600 + i * 210, 860, lbl, val, S.T, seg(t, .3 + i * .18, 1.1 + i * .18), col)
            lotus_divider(ctx, 540, 1290, 760, u2)
            mandala(ctx, 540, 1540, 250, S.T, u1, a=.26, color=cfg.get("color"))
            if cfg.get("stamp"):
                ctx.save(); ctx.translate(760, 1460); ctx.rotate(-.16)
                ctx.new_path(); ctx.arc(0, 0, 96, 0, TAU); src(ctx, "#FF5C7A", .9 * u2); ctx.set_line_width(8); ctx.stroke()
                ctx.new_path(); ctx.arc(0, 0, 78, 0, TAU); src(ctx, "#FF5C7A", .6 * u2); ctx.set_line_width(3); ctx.stroke()
                text(ctx, cfg["stamp"], 0, 14, 34, "#FF5C7A", "display", align="center", bold=True, a=u2)
                ctx.restore()
        elif k == "date_cards":
            mandala(ctx, 540, 1000, 430, S.T, u1, a=.24)
            stat_card(ctx, 140, 430, 800, 250, "3 JUN", "SHANI ENTRY", "#FF5C7A", seg(t, .3, 1.0))
            # downward arrow
            ctx.new_path(); ctx.move_to(540, 710); ctx.line_to(540, 800)
            src(ctx, az.GOLD_LT, .9 * u2); ctx.set_line_width(10); ctx.stroke()
            ctx.new_path(); ctx.move_to(505, 790); ctx.line_to(540, 840); ctx.line_to(575, 790); ctx.close_path()
            src(ctx, az.GOLD_LT, .9 * u2); ctx.fill()
            stat_card(ctx, 140, 860, 800, 250, "20 OCT", "SHANI VAPAS", "#2EE59D", seg(t, .45, 1.15))
            big(ctx, "SHANI VAPAS LAUTEGE", 1290, 66, az.GOLD_LT, u2)
            pill(ctx, "PEAK KE BAAD RELIEF", 540, 1400, 42, "#120C30", "#2EE59D", u2)
        elif k == "meters":
            lotus_divider(ctx, 540, 400, 760, u1)
            meters(ctx, t, cfg["items"], 110, 560, 860, step=180)
            mandala(ctx, 540, 1440, 280, S.T, u1, a=.26, color=cfg.get("color"))
        elif k == "date_window":
            toran(ctx, 540, 330, 760, S.T, u1)
            stat_card(ctx, 60, 440, 450, 250, "26 JUN", "GOLDEN START", "#FFD166", seg(t, .3, 1.0))
            stat_card(ctx, 570, 440, 450, 250, "26 NOV", "GOLDEN END", "#FFD166", seg(t, .45, 1.15))
            rrect(ctx, 110, 760, 860, 84, 42)
            ctx.set_source(lin(110, 0, 970, 0, [(0, "#FF8C32", .9 * u2), (1, "#FFD166", .95 * u2)])); ctx.fill_preserve()
            src(ctx, "#FFF1B8", u2); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "GOLDEN WINDOW · 5 MAHINE", 540, 814, 40, "#1A0E00", "display", align="center", bold=True, a=u2)
            big(ctx, "GURU: 5TH HOUSE", 1010, 78, "#FFD166", u2)
            lotus_divider(ctx, 540, 1130, 760, u2)
            mandala(ctx, 540, 1420, 270, S.T, u1, a=.26)
        elif k == "tiles":
            tiles = [("PAISA", "DHAN LABH", "#F5C542", 92, "coin"), ("LOVE LIFE", "PREM MEIN TEZI", "#EC4899", 88, "heart"),
                     ("SHADI", "SHADI YOG", "#FF8C32", 90, "ring"), ("INVESTMENT", "SAMJHDARI SE LABH", "#2EE59D", 86, "chart")]
            for i, (a_, b_, c_, v_, ic) in enumerate(tiles):
                uu = seg(t, .35 + i * .18, 1.2 + i * .18)
                if uu <= .01:
                    continue
                x = 60 + (i % 2) * 490; y0 = 420 + (i // 2) * 450
                rrect(ctx, x, y0, 470, 410, 28); fill(ctx, "#120C30", .92 * uu)
                rrect(ctx, x, y0, 470, 410, 28); stroke(ctx, c_, 5, .95 * uu)
                rrect(ctx, x + 22, y0 + 22, 426, 10, 5); fill(ctx, c_, .9 * uu)
                tile_icon(ctx, ic, x + 235, y0 + 105, 52, c_, uu)
                big(ctx, a_, y0 + 240, 60, c_, uu, x=x + 235)
                big(ctx, b_, y0 + 300, 34, az.TEXT, uu, x=x + 235, role="cond")
                big(ctx, f"{v_}%", y0 + 372, 58, c_, uu, x=x + 235)
        elif k == "eclipse":
            mandala(ctx, 540, 880, 420, S.T, u1, a=.22)
            eclipse2(ctx, 540, 880, 240, t, dur, u1)
            pill(ctx, "2 AUGUST 2027", 540, 1330, 52, "#120C30", "#FFD166", u2)
        elif k == "warning":
            x0, y0, cw, ch = 100, 520, 880, 640
            rrect(ctx, x0, y0, cw, ch, 32); fill(ctx, "#120C30", .92 * u1)
            rrect(ctx, x0, y0, cw, ch, 32); stroke(ctx, "#FF5C7A", 6, .95 * u1)
            for i in range(8):  # striped caution band
                sx = x0 + 26 + i * 104
                ctx.new_path(); ctx.move_to(sx, y0 + 18); ctx.line_to(sx + 54, y0 + 18)
                ctx.line_to(sx + 30, y0 + 54); ctx.line_to(sx - 24, y0 + 54); ctx.close_path()
                src(ctx, "#FFD166" if i % 2 else "#FF5C7A", .85 * u1); ctx.fill()
            # house outline + key icon
            hx, hy = 540, 830
            ctx.new_path(); ctx.move_to(hx - 150, hy + 20); ctx.line_to(hx, hy - 110); ctx.line_to(hx + 150, hy + 20)
            src(ctx, "#FFD166", .95 * u1); ctx.set_line_width(10); ctx.stroke()
            ctx.new_path(); ctx.rectangle(hx - 110, hy + 20, 220, 170); ctx.stroke()
            ctx.new_path(); ctx.rectangle(hx - 34, hy + 90, 68, 100); ctx.stroke()
            ctx.new_path(); ctx.arc(hx + 230, hy + 100, 34, 0, TAU); ctx.stroke()
            ctx.new_path(); ctx.move_to(hx + 262, hy + 100); ctx.line_to(hx + 350, hy + 100); ctx.stroke()
            ctx.new_path(); ctx.move_to(hx + 320, hy + 100); ctx.line_to(hx + 320, hy + 138); ctx.stroke()
            big(ctx, "PROPERTY DEAL", 1290, 76, "#FFD166", u2)
            big(ctx, "2 AUG KE AASPAAS RUKO", 1380, 48, az.TEXT, u2, role="cond")
            pill(ctx, "SAVDHAAN", 540, 1480, 42, "#FF5C7A", "#FFF6E5", u2)
        elif k == "sleep":
            crescent(ctx, 540, 800, 170, S.T, u1)
            radial_gauge(ctx, 300, 1280, 140, 80, "NEEND ROUTINE", "#6BE5FF", S.T, seg(t, .4, 1.3))
            radial_gauge(ctx, 780, 1280, 140, 76, "REST & TAAKAT", "#FFD166", S.T, seg(t, .55, 1.45))
        elif k == "months":
            toran(ctx, 540, 330, 760, S.T, u1)
            month_grid(ctx, 470, S.T, u1)
            big(ctx, "2027 KE BEST MAHINE", 990, 82, "#FFD166", u2)
            big(ctx, "JULY · AUGUST · SEPTEMBER · OCTOBER · NOVEMBER", 1090, 44, az.TEXT, u2, role="cond")
            lotus_divider(ctx, 540, 1210, 760, u2)
            pill(ctx, "5 GOLDEN MAHINE", 540, 1340, 44, "#1A0E00", "#FFD166", u2)
        elif k == "stat_cards":
            for i, (val, lbl, sc, col) in enumerate(cfg["items"]):
                stat_card(ctx, 100, 420 + i * 380, 880, 330, f"{val}%", lbl, col, seg(t, .2 + i * .14, 1.0 + i * .14), bar=sc)
        elif k == "diya":
            mandala(ctx, 540, 900, 370, S.T, u1, a=.28)
            for i in range(9):  # marigold arc
                a = radians(200 + i * 17.5)
                ctx.new_path(); ctx.arc(540 + 330 * cos(a), 960 + 330 * sin(a), 22, 0, TAU)
                src(ctx, "#FF8C32" if i % 2 else "#FFD166", .85 * u1); ctx.fill()
            # lotus base petals
            for i in range(5):
                ctx.save(); ctx.translate(540, 1090); ctx.rotate((i - 2) * .32)
                ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(-42, -30, -34, -84, 0, -104); ctx.curve_to(34, -84, 42, -30, 0, 0)
                src(ctx, "#FF8FB8", .22 * u1); ctx.fill_preserve(); src(ctx, "#FFD166", .8 * u1); ctx.set_line_width(3); ctx.stroke()
                ctx.restore()
            diya(ctx, 540, 960, 230, S.T, u1)
            pill(ctx, "SHANIVAR", 540, 1270, 46, "#120C30", "#FFD166", u2)
            big(ctx, "TIL TEL KA DIYA", 1450, 72, "#FFD166", u2)
        elif k == "chalisa":
            mandala(ctx, 540, 800, 420, S.T, u1, a=.24)
            for sgn in (-1, 1):  # open book with glow
                rrect(ctx, 50 if sgn < 0 else 562, 560, 468, 380, 18)
                fill(ctx, "#FFF6E5", .96 * u1); stroke(ctx, "#FF8C32", 5)
            for ln in range(4):
                ctx.new_path(); ctx.move_to(110, 660 + ln * 60); ctx.line_to(460, 660 + ln * 60)
                ctx.move_to(622, 660 + ln * 60); ctx.line_to(972, 660 + ln * 60)
                src(ctx, "#B45309", .95 * u1); ctx.set_line_width(9); ctx.stroke()
            for i in range(18):  # mala beads
                a_ = i * TAU / 18
                ctx.new_path(); ctx.arc(540 + 330 * cos(a_), 1180 + 80 * sin(a_), 13, 0, TAU)
                src(ctx, "#FF8C32", .9 * u2); ctx.fill()
            # saffron flag
            ctx.new_path(); ctx.move_to(860, 380); ctx.line_to(860, 540)
            src(ctx, "#FFD166", .9 * u1); ctx.set_line_width(6); ctx.stroke()
            ctx.new_path(); ctx.move_to(860, 380); ctx.line_to(960, 412); ctx.line_to(860, 444); ctx.close_path()
            src(ctx, "#FF8C32", .95 * u1); ctx.fill()
            big(ctx, "HANUMAN CHALISA PADHO", 1420, 64, "#FFD166", u2)
        elif k == "tower":
            tiers = [(600, "#FF8C32"), (470, "#FF9A3C"), (340, "#FFB347"), (210, "#FFD166")]
            base = 1400
            for i, (tw, col) in enumerate(tiers):
                uu = seg(t, .2 + i * .13, .9 + i * .13)
                if uu > .01:
                    h = 136 * uu
                    rrect(ctx, 540 - tw / 2, base - i * 150 - h, tw, h, 18)
                    fill(ctx, col, .95 * uu); stroke(ctx, "#FFF1B8", 4, .9 * uu)
            # upward arrow (right of the tower)
            ctx.new_path(); ctx.move_to(885, 980); ctx.line_to(885, 760)
            src(ctx, "#2EE59D", .95 * u2); ctx.set_line_width(12); ctx.stroke()
            ctx.new_path(); ctx.move_to(838, 780); ctx.line_to(885, 700); ctx.line_to(932, 780); ctx.close_path()
            src(ctx, "#2EE59D", .95 * u2); ctx.fill()
            # shield sitting on the top tier
            ctx.new_path(); ctx.move_to(540, 580); ctx.line_to(624, 614); ctx.line_to(618, 720)
            ctx.line_to(540, 776); ctx.line_to(462, 720); ctx.line_to(456, 614); ctx.close_path()
            src(ctx, "#120C30", .94 * u2); ctx.fill_preserve(); src(ctx, "#FFD166", u2); ctx.set_line_width(7); ctx.stroke()
            ctx.new_path(); ctx.move_to(502, 672); ctx.line_to(532, 704); ctx.line_to(584, 640)
            src(ctx, "#2EE59D", u2); ctx.set_line_width(11); ctx.stroke()
            big(ctx, "PEHLE SE ZYADA MAZBOOT", 1560, 60, "#FFD166", u2)
    return fn


NAMES = ["Mesha 2027 Rashifal", "3 June 2027 Bada Turn", "Poore Saal Ka Bhagya", "Shani Dev Entry",
          "Shani Lagna Peak Phase", "Sadesati Pressure", "20 October Shani Vapas", "Rahu Career House",
          "Rahu Dasham Bhaav", "Mauke Aur Growth", "Guru Paanchva Bhaav", "Golden Period Dates",
          "Golden Time Benefits", "Golden Time Meters", "Surya Grahan 2 August", "Property Deal Warning",
          "Neend Routine", "July November Best Months", "Best Months Meters", "Shanivar Til Tel Diya",
          "Mangalvar Hanuman Chalisa", "2027 Mazboot Bano", "Pehle Se Zyada Mazboot", "Mesha 2027 Subscribe"]

for i, cfg in enumerate(SLIDES):
    film.scene(B[i], B[i + 1], draw_slide(i, cfg), name=NAMES[i],
               trans=TRANS[i % len(TRANS)] if i else "cut", td=.3)

film.voice("voice.mp3")
film.bed("cosmic", 0, END, .40).bed("tanpura", 0, END, .22)
film.bed("pulse", T[6].start, T[7].start, .16).bed("fire", T[8].start, T[9].start, .12)
for b in B[1:-1]:
    film.cue(max(b - .1, 0), "whoosh", dur=.45, gain=.45)
for idx, freq in [(2, 660), (4, 392), (8, 330), (12, 784), (15, 262), (20, 528), (22, 880)]:
    film.cue(B[idx] + .2, "chime", freq=freq, gain=.42)
film.cue(B[15] - .9, "riser", dur=.9, gain=.4)

if __name__ == "__main__":
    film.run()
