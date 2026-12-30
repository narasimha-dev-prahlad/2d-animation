"""AI vs. jobs — US Business & Finance Short, 9:16 neon data motion graphics."""
import math, sys
from pathlib import Path
import cairo

SKILL = Path("/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *

T = Timing.load("timing.json")
film = Film(preset="shorts", finish="crisp_astro", fade_in=.2, fade_out=.5)
END = T[-1].end + 1.4
CX = 540

LIME, CYAN, AMBER, CORAL = "#C8FF2E", "#19E3FF", "#FFB000", "#FF3D6E"
VIOLET, GREEN, WHITE = "#8B5CFF", "#00E58A", "#FFFFFF"
SOFT, PLATE = "#C9D4FF", "#0A0F38"


# ---------------------------------------------------------------- flat + neon helpers
def bg(ctx, t, accent=CYAN, seed=0, top="#060A2E", bot="#2B0B5E"):
    ctx.rectangle(0, 0, 1080, 1920)
    ctx.set_source(lin(0, 0, 1080, 1920, [(0, top), (.55, mix(top, bot, .55)), (1, bot)]))
    ctx.fill()
    for i in range(5):
        x = 120 + i * 230 + 55 * math.sin(t * .3 + i * 1.7 + seed)
        y = 200 + (i % 3) * 540 + 45 * math.cos(t * .25 + i + seed)
        r = 220 + i * 50
        ctx.save(); ctx.set_source(rad(x, y, 0, r, [(0, accent, .20), (.5, accent, .08), (1, accent, 0)]))
        ell(ctx, x, y, r, r); ctx.fill(); ctx.restore()
    for gy in range(70, 1900, 104):
        for gx in range(50, 1080, 104):
            a = .085 + .05 * math.sin(t * 1.2 + gx * .012 + gy * .014)
            ell(ctx, gx + ((gy // 104) % 2) * 52, gy, 2.4, 2.4); fill(ctx, "#9FB4FF", a)


def panel(ctx, x, y, w, h, accent=CYAN, a=1.0, r=36):
    if a <= 0: return
    drop_shadow(ctx, x, y - 6, w, h, r, 16, .4 * a, 14)
    rrect(ctx, x, y, w, h, r)
    ctx.set_source(lin(x, y, x, y + h, [(0, "#141D5C", .95 * a), (1, "#080C30", .97 * a)]))
    ctx.fill_preserve(); stroke(ctx, accent, 4, .8 * a)


def top_pill(ctx, label, accent=CYAN, a=1.0):
    if a <= 0: return
    w = 64 + text_w(ctx, label, "sans", 30, True, track=.08)
    rrect(ctx, CX - w / 2, 74, w, 62, 31)
    fill(ctx, PLATE, .92 * a); stroke(ctx, accent, 3, a)
    text(ctx, label, CX, 116, 30, accent, "sans", True, align="center", a=a, track=.08, max_w=w - 30)


def rtext(ctx, s, x, y, size, col, role="display", bold=False, align="center", u=1.0, max_w=None, track=0.0, shadow=None):
    if u <= 0: return
    k = smooth(clamp(u))
    text(ctx, s, x, y + (1 - k) * 28, size, col, role, bold, align=align, a=k, max_w=max_w, track=track, shadow=shadow)


def rcount(ctx, v0, v1, u, x, y, fmt, size, col, role="display", max_w=None):
    if u <= 0: return
    k = smooth(clamp(u))
    text(ctx, count(v0, v1, clamp(u), fmt), x, y + (1 - k) * 26, size, col, role, align="center", a=k, max_w=max_w)


def grid(ctx, x0, y0, x1, y1, n=4, a=.14):
    for i in range(n + 1):
        yy = y0 + (y1 - y0) * i / n
        ctx.move_to(x0, yy); ctx.line_to(x1, yy); stroke(ctx, "#8FA8FF", 2, a)


def area_line(ctx, x, y, w, h, pts, col, u, lw=10, fill_a=.26):
    if u <= 0: return
    sp = spline_pts([(x + px * w, y + py * h) for px, py in pts], 12)
    q = part(sp, clamp(u))
    if len(q) < 2: return
    poly(ctx, q + [(q[-1][0], y + h), (q[0][0], y + h)])
    ctx.set_source(lin(0, y, 0, y + h, [(0, col, fill_a), (1, col, 0)])); ctx.fill()
    poly(ctx, q, False); stroke(ctx, col, lw)
    ell(ctx, q[-1][0], q[-1][1], 26, 26); stroke(ctx, col, 6)
    ell(ctx, q[-1][0], q[-1][1], 13, 13); fill(ctx, "#FFFFFF")


def vbar(ctx, cx, base_y, w, hpx, col, u, down=False, r=18):
    if u <= 0: return
    hh = max(4, hpx * ease_out(clamp(u), 3))
    if down:
        rrect(ctx, cx - w / 2, base_y, w, hh, r)
        ctx.set_source(lin(0, base_y, 0, base_y + hh, [(0, col), (1, shade(col, -.25))]))
    else:
        rrect(ctx, cx - w / 2, base_y - hh, w, hh, r)
        ctx.set_source(lin(0, base_y - hh, 0, base_y, [(0, shade(col, .18)), (1, col)]))
    ctx.fill()


def hbar(ctx, x, y, w, h, col, u, r=None):
    if u <= 0: return
    ww = max(h, w * ease_out(clamp(u), 3))
    rrect(ctx, x, y, ww, h, r if r is not None else h / 2)
    ctx.set_source(lin(x, y, x + w, y, [(0, col), (1, shade(col, .22))])); ctx.fill()


def ring(ctx, cx, cy, r, frac, u, c0, c1, lw=40, track="#FFFFFF"):
    ctx.new_path(); ctx.arc(cx, cy, r, 0, math.tau); stroke(ctx, track, lw, .14)
    p = clamp(frac) * ease_out(clamp(u), 3)
    if p > 0:
        ctx.new_path(); ctx.arc(cx, cy, r, -math.pi / 2, -math.pi / 2 + math.tau * p)
        ctx.set_source(lin(cx - r, cy - r, cx + r, cy + r, [(0, c0), (1, c1)]))
        ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()


# ====================================================================== 1. hook
@film.scene(0, T[3].start, name="hook: jobs fell, profits rose", trans="cut")
def s1(ctx, t, S):
    bg(ctx, t, VIOLET, seed=1)
    top_pill(ctx, "THE AI PARADOX", AMBER, seg(t, .05, .3))
    rtext(ctx, "JOBS FELL.", CX, 340, 138, WHITE, "display", u=seg(t, .05, .55), max_w=960)
    rtext(ctx, "PROFITS ROSE.", CX, 478, 132, LIME, "display", u=seg(t, .86, 1.35), max_w=960)
    x0, y0, w, h = 80, 560, 920, 520
    u_p = seg(t, .25, .7)
    panel(ctx, x0, y0, w, h, CYAN, u_p)
    if u_p > .5:
        grid(ctx, x0 + 40, y0 + 90, x0 + w - 40, y0 + h - 60, 4)
        u_c = seg(t, .55, 2.75)
        area_line(ctx, x0 + 40, y0 + 90, w - 80, h - 150, [(0, .2), (.3, .34), (.55, .5), (.8, .68), (1, .82)], CORAL, u_c, 10, .16)
        area_line(ctx, x0 + 40, y0 + 90, w - 80, h - 150, [(0, .86), (.3, .72), (.55, .55), (.8, .3), (1, .12)], LIME, u_c, 10, .22)
        text(ctx, "JOBS", x0 + 46, y0 + 58, 32, CORAL, "sans", True, track=.08)
        text(ctx, "PROFITS", x0 + w - 46, y0 + 58, 32, LIME, "sans", True, align="right", track=.08)
    u3 = seg(t, 2.09, 2.55)
    if u3 > 0:
        k = max(.04, back_out(u3))
        pw, ph = 860 * k, 230 * k
        drop_shadow(ctx, CX - pw / 2, 1200 - ph / 2, pw, ph, 32, 16, .4 * u3, 14)
        rrect(ctx, CX - pw / 2, 1200 - ph / 2, pw, ph, 32); fill(ctx, "#131B55", .95); stroke(ctx, AMBER, 5)
        if k > .5:
            text(ctx, "EVERYONE BLAMES", CX, 1160, 40, SOFT, "sans", True, align="center", track=.08, max_w=pw - 60)
            text(ctx, "AI", CX, 1282, 88, AMBER, "display", align="center", max_w=pw - 60)


# ====================================================================== 2. payrolls
@film.scene(T[3].start, T[5].start, name="graph: payrolls and the -78,000 revision", trans="whip", td=.45)
def s2(ctx, t, S):
    a4 = T[4].start - T[3].start
    bg(ctx, t, CYAN, seed=2, top="#050D33", bot="#1A0C55")
    top_pill(ctx, "US PAYROLLS  •  NOV 2026", CYAN, seg(t, .05, .3))
    text(ctx, "NOVEMBER PAYROLLS", CX, 250, 44, SOFT, "sans", True, align="center", track=.08, a=seg(t, .05, .35), max_w=940)
    rcount(ctx, 0, -6000, seg(t, .12, 1.4), CX, 430, "{:+,.0f}", 170, CORAL, "display", max_w=960)
    x0, y0, w, h = 70, 520, 940, 640
    u_p = seg(t, .15, .55)
    panel(ctx, x0, y0, w, h, CYAN, u_p)
    if u_p > .5:
        base = y0 + 360
        xs = [x0 + 170, x0 + 470, x0 + 770]
        vals = [3000, 144000, -6000]
        labs = ["SEP", "OCT", "NOV"]
        cols = [CYAN, CYAN, CORAL]
        sc = 250 / 144000
        ctx.move_to(x0 + 40, base); ctx.line_to(x0 + w - 40, base); stroke(ctx, "#FFFFFF", 3, .45)
        for i in range(3):
            ui = stagger(seg(t, .25, 1.9), i, 3, .3)
            v = vals[i]
            if v >= 0:
                bh = max(10, v * sc)
                vbar(ctx, xs[i], base, 170, bh, cols[i], ui)
                text(ctx, f"+{v:,}", xs[i], base - bh - 24, 46, WHITE, "display", align="center", a=clamp(ui * 1.4), max_w=230)
            else:
                bh = max(26, -v * sc)
                vbar(ctx, xs[i], base, 170, bh, cols[i], ui, down=True)
                text(ctx, f"{v:,}", xs[i], base + bh + 50, 48, CORAL, "display", align="center", a=clamp(ui * 1.4), max_w=230)
            text(ctx, labs[i], xs[i], base + 152, 36, SOFT, "sans", True, align="center", track=.08, a=clamp(ui * 1.4))
    u_r = seg(t, a4 + .05, a4 + .5)
    if u_r > 0:
        drop_shadow(ctx, 90, 1200, 900, 290, 34, 16, .4 * u_r, 14)
        rrect(ctx, 90, 1215, 900, 285, 34)
        ctx.set_source(lin(0, 1215, 0, 1500, [(0, "#2A1444", .95), (1, "#140B30", .96)])); ctx.fill_preserve(); stroke(ctx, CORAL, 5, .9)
        text(ctx, "SEP + OCT REVISED DOWN", CX, 1288, 38, SOFT, "sans", True, align="center", track=.07, a=clamp(u_r * 1.5), max_w=800)
        rcount(ctx, 0, -78000, seg(t, a4 + .18, a4 + 1.35), CX, 1405, "{:+,.0f}", 118, CORAL, "display", max_w=820)
        text(ctx, "3-MONTH AVG  +47K   •   PRIOR 12-MONTH AVG  +67K", CX, 1472, 28, "#9FB4FF", "mono", align="center", a=clamp(seg(t, a4 + 1.2, a4 + 1.6)), max_w=850)


# ====================================================================== 3. profits
@film.scene(T[5].start, T[6].start, name="graph: profits hit $4.91 trillion", trans="wipe", td=.5)
def s3(ctx, t, S):
    bg(ctx, t, LIME, seed=3, top="#06132E", bot="#0E3522")
    top_pill(ctx, "CORPORATE PROFITS  •  Q3 2026", LIME, seg(t, .05, .3))
    x0, y0, w, h = 70, 180, 940, 700
    u_p = seg(t, .1, .5)
    panel(ctx, x0, y0, w, h, LIME, u_p)
    if u_p > .5:
        grid(ctx, x0 + 44, y0 + 130, x0 + w - 44, y0 + h - 70, 4)
        area_line(ctx, x0 + 44, y0 + 130, w - 88, h - 200, [(0, .80), (.25, .66), (.5, .54), (.75, .33), (1, .10)], LIME, seg(t, .45, 2.8), 12, .40)
        text(ctx, "CORPORATE PROFITS, US  •  ANNUAL RATE", x0 + 44, y0 + 78, 28, SOFT, "sans", True, track=.08, max_w=w - 130)
        text(ctx, "+21%", x0 + w - 44, y0 + 80, 46, LIME, "display", align="right")
    rtext(ctx, "$4.91T", CX, 1125, 210, LIME, "display", u=seg(t, .25, 1.6), max_w=960, shadow=("#000000", 0, 8, .45))
    text(ctx, "UP 21% FROM A YEAR AGO", CX, 1200, 40, CYAN, "sans", True, align="center", track=.07, a=seg(t, .9, 1.4), max_w=940)
    text(ctx, "AN INCREASE OF $200.9 BILLION IN ONE QUARTER", CX, 1270, 32, SOFT, "sans", True, align="center", track=.05, a=seg(t, 1.5, 2.0), max_w=940)


# ====================================================================== 4. profit share vs wages
@film.scene(T[6].start, T[8].start, name="graph: record profit share vs real wages", trans="push", td=.45)
def s4(ctx, t, S):
    a7 = T[7].start - T[6].start
    bg(ctx, t, AMBER, seed=4)
    top_pill(ctx, "PROFITS VS. PAY", AMBER, seg(t, .05, .3))
    u1 = seg(t, .05, 1.7)
    ring(ctx, 330, 600, 200, .149, u1, LIME, GREEN, 46)
    rcount(ctx, 0, 14.9, u1, 330, 640, "{:.1f}%", 100, WHITE, "display", max_w=310)
    text(ctx, "RECORD", 620, 560, 72, WHITE, "display", align="left", a=seg(t, .4, .9), max_w=390)
    text(ctx, "PROFIT", 620, 640, 72, LIME, "display", align="left", a=seg(t, .55, 1.05), max_w=390)
    text(ctx, "SHARE", 620, 720, 72, LIME, "display", align="left", a=seg(t, .7, 1.2), max_w=390)
    text(ctx, "OF US GDP", 620, 790, 36, SOFT, "sans", True, align="left", track=.08, a=seg(t, .9, 1.4), max_w=390)
    x0, y0, w, h = 80, 900, 920, 600
    u2 = seg(t, a7, a7 + .4)
    if u2 > 0:
        panel(ctx, x0, y0, w, h, CORAL, u2)
        text(ctx, "REAL WAGES  •  YEAR TO NOVEMBER", x0 + 44, y0 + 76, 32, SOFT, "sans", True, track=.08, a=clamp(u2 * 1.5), max_w=w - 88)
        rcount(ctx, 0, -0.7, seg(t, a7 + .1, a7 + 1.4), x0 + 300, y0 + 370, "{:.1f}%", 190, CORAL, "display", max_w=560)
        text(ctx, "AVERAGE HOURLY EARNINGS, INFLATION-ADJUSTED", CX, y0 + 490, 28, "#9FB4FF", "mono", align="center", a=seg(t, a7 + .6, a7 + 1.1), max_w=860)
        area_line(ctx, x0 + 660, y0 + 150, 200, 190, [(0, .15), (.5, .5), (1, .88)], CORAL, seg(t, a7 + .15, a7 + 1.2), 8, .2)


# ====================================================================== 5. layoffs
@film.scene(T[8].start, T[10].start, name="graph: layoffs lowest since 2023", trans="whip", td=.45)
def s5(ctx, t, S):
    a9 = T[9].start - T[8].start
    bg(ctx, t, GREEN, seed=5, top="#06102E", bot="#0A3242")
    top_pill(ctx, "ANNOUNCED LAYOFFS  •  CHALLENGER", GREEN, seg(t, .05, .3))
    rtext(ctx, "SO WHO IS CUTTING?", CX, 300, 88, WHITE, "display", u=seg(t, .02, .6), max_w=960)
    x0, y0, w, h = 70, 380, 940, 800
    u_p = seg(t, a9 - .1, a9 + .3)
    panel(ctx, x0, y0, w, h, GREEN, u_p)
    if u_p > .5:
        base = y0 + 640
        ctx.move_to(x0 + 50, base); ctx.line_to(x0 + w - 50, base); stroke(ctx, "#FFFFFF", 3, .4)
        bars = [(320, 1170821, "2025  JAN–NOV", VIOLET), (760, 692510, "2026  JAN–NOV", GREEN)]
        uh = seg(t, a9 + .05, a9 + 1.7)
        for i, (bx, val, lab, col) in enumerate(bars):
            ui = stagger(uh, i, 2, .22)
            bh = 520 * (val / 1170821)
            vbar(ctx, x0 + bx, base, 240, bh, col, ui)
            text(ctx, f"{val:,}", x0 + bx, base - bh - 26, 54, WHITE, "display", align="center", a=clamp(ui * 1.4), max_w=380)
            text(ctx, lab, x0 + bx, base + 60, 34, SOFT, "sans", True, align="center", track=.07, a=clamp(ui * 1.4))
    u_c = seg(t, a9 + 1.9, a9 + 2.35)
    if u_c > 0:
        k = max(.05, back_out(u_c))
        drop_shadow(ctx, 90, 1230, 900, 260, 34, 16, .4 * u_c, 14)
        rrect(ctx, 90, 1245, 900, 260, 34); fill(ctx, "#0C2340", .95); stroke(ctx, GREEN, 5)
        text(ctx, "LOWEST SINCE 2023", CX, 1340, 76, GREEN, "display", align="center", a=clamp(u_c * 1.4), max_w=820)
        text(ctx, "DOWN 41% FROM THE SAME MONTHS OF 2025", CX, 1415, 34, SOFT, "sans", True, align="center", track=.06, a=clamp(seg(t, a9 + 2.2, a9 + 2.6)), max_w=820)


# ====================================================================== 6. AI-cited cuts
@film.scene(T[10].start, T[12].start, name="graph: 1 in 5 cuts blamed on AI", trans="push", td=.45)
def s6(ctx, t, S):
    a11 = T[11].start - T[10].start
    bg(ctx, t, AMBER, seed=6, top="#0B0A30", bot="#3A1230")
    top_pill(ctx, "AI-CITED LAYOFFS  •  2026", AMBER, seg(t, .05, .3))
    rtext(ctx, "1 IN 5 CUTS BLAMED ON AI", CX, 270, 66, WHITE, "display", u=seg(t, .02, .55), max_w=960)
    rcount(ctx, 0, 142393, seg(t, .15, 1.7), CX, 430, "{:,.0f}", 140, AMBER, "display", max_w=900)
    text(ctx, "ANNOUNCED CUTS CITING AI, JAN–NOV 2026", CX, 492, 32, SOFT, "sans", True, align="center", track=.07, a=seg(t, .5, 1.0), max_w=900)
    for idx in range(100):
        r_, c_ = divmod(idx, 10)
        x = 171 + c_ * 82; y = 570 + r_ * 64
        if idx < 21:
            uu = seg(t, .8 + idx * .045, 1.25 + idx * .045)
            if uu > 0:
                rad_ = 24 * max(.05, back_out(uu))
                ell(ctx, x, y, rad_, rad_); fill(ctx, CORAL if idx < 20 else AMBER, .95)
        else:
            ell(ctx, x, y, 22, 22); fill(ctx, "#FFFFFF", .13)
    text(ctx, "21% OF 692,510 ANNOUNCED CUTS", CX, 1212, 30, SOFT, "sans", True, align="center", track=.06, a=seg(t, 1.6, 2.1), max_w=900)
    u_b = seg(t, a11, a11 + .45)
    if u_b > 0:
        panel(ctx, 80, 1240, 920, 340, CORAL, u_b, 34)
        text(ctx, "AI-CITED CUTS, JAN–NOV", 120, 1312, 30, SOFT, "sans", True, track=.08, a=clamp(u_b * 1.5))
        text(ctx, "+160%", 960, 1320, 66, CORAL, "display", align="right", a=seg(t, a11 + .3, a11 + .8), max_w=380)
        rows = [("2025", 54694, VIOLET), ("2026", 142393, AMBER)]
        ub = seg(t, a11 + .15, a11 + 1.5)
        for i, (lab, val, col) in enumerate(rows):
            ui = stagger(ub, i, 2, .2)
            yy = 1362 + i * 92
            bwid = 420 * val / 142393
            text(ctx, lab, 120, yy + 44, 32, SOFT, "mono", a=clamp(ui * 1.4))
            hbar(ctx, 230, yy, bwid, 58, col, ui)
            text(ctx, f"{val:,}", 250 + bwid, yy + 44, 38, WHITE, "display", a=clamp(ui * 1.4))


# ====================================================================== 7. Oracle
@film.scene(T[12].start, T[13].start, name="graph: Oracle -21,000 and the 10-K", trans="whip", td=.45)
def s7(ctx, t, S):
    tg = T.at("told the SEC") - T[12].start
    bg(ctx, t, CYAN, seed=7, top="#050C30", bot="#2A0B4A")
    top_pill(ctx, "ORACLE  •  10-K FILING", CYAN, seg(t, .05, .3))
    text(ctx, "WORKFORCE, LAST 12 MONTHS", CX, 250, 34, SOFT, "sans", True, align="center", track=.08, a=seg(t, .05, .4), max_w=940)
    rcount(ctx, 162000, 141000, seg(t, .15, 2.3), CX, 420, "{:,.0f}", 150, CYAN, "display", max_w=900)
    text(ctx, "162,000 TO 141,000", CX, 490, 36, "#9FB4FF", "mono", align="center", a=seg(t, .6, 1.2), max_w=900)
    x0, y0, w, h = 70, 540, 940, 500
    u_p = seg(t, .1, .5)
    panel(ctx, x0, y0, w, h, CYAN, u_p)
    if u_p > .5:
        grid(ctx, x0 + 44, y0 + 120, x0 + w - 44, y0 + h - 60, 3)
        area_line(ctx, x0 + 44, y0 + 120, w - 88, h - 180, [(0, .16), (.35, .22), (.7, .5), (1, .8)], CORAL, seg(t, .2, 2.4), 12, .24)
        text(ctx, "HEADCOUNT SLIDING", x0 + 44, y0 + 76, 28, SOFT, "sans", True, track=.08, max_w=500)
        rtext(ctx, "-21,000", x0 + w - 44, y0 + 86, 58, CORAL, "display", align="right", u=seg(t, .7, 1.3), max_w=420)
    u_q = seg(t, tg, tg + .45)
    if u_q > 0:
        panel(ctx, 80, 1080, 920, 470, AMBER, u_q, 34)
        text(ctx, "\u201c", 104, 1205, 130, AMBER, "serif", a=clamp(u_q * 1.5))
        lines = wrap(ctx, "The adoption and deployment of AI technologies ... have resulted, and may continue to result, in reductions to our workforce.", 730, "sans", 34, True)
        for i, ln in enumerate(lines):
            text(ctx, ln, 200, 1150 + i * 46, 34, WHITE, "sans", True, a=clamp(seg(t, tg + .1 + i * .07, tg + .35 + i * .07)), max_w=730)
        text(ctx, "— ORACLE 10-K, JUNE 2026", 200, 1445, 30, CYAN, "mono", a=seg(t, tg + .5, tg + .9))


# ====================================================================== 8. Stanford entry level
@film.scene(T[13].start, T[16].start, name="graph: young workers 19% below trend", trans="whip", td=.45)
def s8(ctx, t, S):
    a14 = T[14].start - T[13].start
    a15 = T[15].start - T[13].start
    bg(ctx, t, VIOLET, seed=8, top="#0A0B36", bot="#2E0B55")
    top_pill(ctx, "STANFORD  •  AGES 22–25", VIOLET, seg(t, .05, .3))
    rtext(ctx, "THE ENTRY-LEVEL SQUEEZE", CX, 280, 66, WHITE, "display", u=seg(t, .02, .5), max_w=960)
    x0, y0, w, h = 70, 340, 940, 690
    u_p = seg(t, a14 - .05, a14 + .3)
    panel(ctx, x0, y0, w, h, VIOLET, u_p)
    if u_p > .5:
        px0, px1 = x0 + 60, x0 + w - 60
        py0, py1 = y0 + 140, y0 + h - 70
        grid(ctx, px0, py0, px1, py1, 4)
        text(ctx, "EMPLOYMENT INDEX — AI-EXPOSED JOBS", px0, y0 + 82, 28, SOFT, "sans", True, track=.07, max_w=w - 140)
        exp = [(0, .60), (.33, .52), (.66, .45), (1, .38)]
        act = [(0, .60), (.33, .65), (.66, .74), (1, .86)]
        M = lambda pts: [(px0 + px * (px1 - px0), py0 + py * (py1 - py0)) for px, py in pts]
        se, sa = spline_pts(M(exp), 14), spline_pts(M(act), 14)
        uc = seg(t, a14 + .1, a14 + 3.6)
        if uc > .02:
            qe = [at(se, uc * k / 36)[0] for k in range(37)]
            qa = [at(sa, uc * k / 36)[0] for k in range(37)]
            poly(ctx, qe + qa[::-1]); fill(ctx, CORAL, .20)
            dashes(ctx, se, CYAN, 7, uc, (24, 16))
            poly(ctx, qa, False); stroke(ctx, CORAL, 11)
            ell(ctx, qa[-1][0], qa[-1][1], 14, 14); fill(ctx, "#FFFFFF")
            ell(ctx, qa[-1][0], qa[-1][1], 26, 26); stroke(ctx, CORAL, 6)
        text(ctx, "EXPECTED TREND", px0 + 20, py0 + 34, 28, CYAN, "sans", True, track=.06, a=seg(t, a14 + .3, a14 + .9), max_w=420)
        text(ctx, "ACTUAL", px1 - 64, py1 - 42, 28, CORAL, "sans", True, align="right", track=.06, a=seg(t, a14 + 1.6, a14 + 2.2), max_w=300)
    u19 = seg(t, a14 + 1.6, a14 + 3.3)
    if u19 > 0:
        text(ctx, f"-{count(0, 19, clamp(u19), '{:.0f}')}%", CX, 1225, 170, CORAL, "display", align="center", a=clamp(u19 * 3), max_w=900)
        text(ctx, "BELOW COUNTERFACTUAL TREND, BY JUNE 2026", CX, 1290, 32, SOFT, "sans", True, align="center", track=.07, a=seg(t, a14 + 2.6, a14 + 3.2), max_w=900)
    for i, (lab, col, x) in enumerate([("FEWER HIRED", LIME, 80), ("NOT FIRED", CORAL, 560)]):
        uu = seg(t, a15 + .05 + i * .45, a15 + .5 + i * .45)
        if uu > 0:
            k = max(.05, back_out(uu))
            cw = 440 * k
            rrect(ctx, x + 220 - cw / 2, 1350, cw, 150, 34); fill(ctx, "#0E1548", .95 * clamp(uu * 2)); stroke(ctx, col, 5, clamp(uu * 2))
            if k > .5:
                text(ctx, lab, x + 220, 1440, 52, col, "display", align="center", max_w=400)


# ====================================================================== 9. Fed counter-evidence
@film.scene(T[16].start, T[18].start, name="counter-evidence: Fed finds no evidence", trans="fade", td=.5)
def s9(ctx, t, S):
    a17 = T[17].start - T[16].start
    bg(ctx, t, CYAN, seed=9, top="#04112F", bot="#0C2A4A")
    top_pill(ctx, "COUNTER-EVIDENCE  •  FEDERAL RESERVE", CYAN, seg(t, .05, .3))
    rtext(ctx, "NO EVIDENCE", CX, 430, 150, LIME, "display", u=seg(t, .1, 1.0), max_w=960)
    u_u = seg(t, .8, 2.0)
    if u_u > 0:
        ctx.move_to(160, 468); ctx.line_to(160 + 760 * ease_out(u_u), 468); stroke(ctx, LIME, 8, .9)
    text(ctx, "STUDY FINDS NO LINK TO FEWER JOB POSTINGS", CX, 560, 40, WHITE, "sans", True, align="center", track=.04, a=seg(t, .9, 1.5), max_w=940)
    text(ctx, "FEDS NOTES, MARCH 2026", CX, 622, 28, "#9FB4FF", "mono", align="center", a=seg(t, 1.3, 1.8))
    u2 = seg(t, a17, a17 + .45)
    if u2 > 0:
        panel(ctx, 70, 690, 940, 850, CYAN, u2)
        text(ctx, "NEW YORK FED SURVEY  •  SERVICE FIRMS", 110, 756, 30, SOFT, "sans", True, track=.08, a=clamp(u2 * 1.5), max_w=860)
        rcount(ctx, 0, 4, seg(t, a17 + .15, a17 + 1.3), 270, 925, "{:.0f}%", 170, CORAL, "display", max_w=380)
        text(ctx, "LAID OFF", 470, 858, 52, WHITE, "display", align="left", a=clamp(u2 * 1.5))
        text(ctx, "BECAUSE OF AI", 470, 918, 34, SOFT, "sans", True, align="left", track=.06, a=clamp(u2 * 1.5))
        rows = [("LAID OFF BECAUSE OF AI", 4, CORAL), ("HIRED FEWER", 15, AMBER), ("HIRED MORE", 13, LIME), ("RETRAINED STAFF", 34, CYAN)]
        ub = seg(t, a17 + .4, a17 + 1.9)
        for i, (lab, pct, col) in enumerate(rows):
            yy = 1040 + i * 112
            ui = stagger(ub, i, 4, .2)
            bwid = 360 * pct / 40
            text(ctx, lab, 110, yy + 38, 28, SOFT, "sans", True, track=.04, max_w=430, a=clamp(ui * 1.4))
            hbar(ctx, 560, yy, bwid, 56, col, ui)
            text(ctx, f"{pct}%", 560 + bwid + 18, yy + 42, 44, WHITE, "display", a=clamp(ui * 1.4))


# ====================================================================== 10. trades and AI pay premium
@film.scene(T[18].start, T[21].start, name="graph: trades and the AI pay premium", trans="push", td=.45)
def s10(ctx, t, S):
    a19 = T[19].start - T[18].start
    a20 = T[20].start - T[18].start
    bg(ctx, t, LIME, seed=10, top="#08122E", bot="#143521")
    top_pill(ctx, "WHERE THE JOBS ARE", LIME, seg(t, .05, .3))
    x0, y0, w, h = 70, 180, 940, 680
    u_p = seg(t, .1, .5)
    panel(ctx, x0, y0, w, h, AMBER, u_p)
    if u_p > .5:
        text(ctx, "HARDEST ROLES TO FILL  •  CONSTRUCTION FIRMS", x0 + 44, y0 + 74, 28, SOFT, "sans", True, track=.07, max_w=w - 88)
        rows = [("ELECTRICIANS", 81), ("MECHANICS", 79), ("HVAC TECHNICIANS", 77), ("CONCRETE WORKERS", 76)]
        ub = seg(t, .3, 2.0)
        for i, (lab, pct) in enumerate(rows):
            yy = y0 + 140 + i * 122
            ui = stagger(ub, i, 4, .2)
            bwid = 300 * pct / 100
            text(ctx, lab, x0 + 44, yy + 40, 32, SOFT, "sans", True, track=.04, max_w=360, a=clamp(ui * 1.4))
            hbar(ctx, x0 + 420, yy, bwid, 58, CORAL if i == 0 else AMBER, ui)
            text(ctx, f"{pct}%", x0 + 420 + bwid + 20, yy + 44, 46, WHITE, "display", a=clamp(ui * 1.4))
    u19 = seg(t, a19, a19 + .45)
    if u19 > 0:
        text(ctx, f"+{count(0, 22.1, clamp(seg(t, a19 + .1, a19 + 1.6)), '{:.1f}')}%", CX, 1060, 140, LIME, "display", align="center", a=clamp(u19 * 3), max_w=900)
        text(ctx, "SKILLED TRADES JOB GROWTH  •  TOP DATA-CENTER MARKETS, 2020–2025", CX, 1125, 26, SOFT, "sans", True, align="center", track=.05, a=clamp(seg(t, a19 + .3, a19 + .9)), max_w=900)
    u20 = seg(t, a20, a20 + .45)
    if u20 > 0:
        ring(ctx, 250, 1400, 110, .62, seg(t, a20 + .1, a20 + 1.6), LIME, CYAN, 30)
        text(ctx, f"{count(0, 62, clamp(seg(t, a20 + .1, a20 + 1.6)), '{:.0f}')}%", 250, 1432, 74, WHITE, "display", align="center", a=clamp(u20 * 3), max_w=200)
        text(ctx, "AI-SKILL", 420, 1378, 74, CYAN, "display", align="left", a=seg(t, a20 + .25, a20 + .7), max_w=560)
        text(ctx, "PAY PREMIUM", 420, 1458, 74, CYAN, "display", align="left", a=seg(t, a20 + .4, a20 + .85), max_w=560)
        text(ctx, "PwC 2026 GLOBAL AI JOBS BAROMETER", 420, 1520, 26, "#9FB4FF", "mono", align="left", a=seg(t, a20 + .7, a20 + 1.1), max_w=580)


# ====================================================================== 11. finale
@film.scene(T[21].start, END, name="finale: not firing, not hiring", trans="zoom", td=.6)
def s11(ctx, t, S):
    a22 = T[22].start - T[21].start
    a23 = T[23].start - T[21].start
    bg(ctx, t, LIME, seed=11, top="#050A28", bot="#1B0B44")
    for i in range(26):
        px = (hash1(i, 3) * 1080 + t * (20 + 40 * hash1(i, 7))) % 1080
        py = (hash1(i, 5) * 1920 - t * (30 + 60 * hash1(i, 9))) % 1920
        rr = 3 + 4 * hash1(i, 11)
        ell(ctx, px, py, rr, rr); fill(ctx, [CYAN, LIME, AMBER][i % 3], .35)
    top_pill(ctx, "THE BOTTOM LINE", LIME, seg(t, .05, .3))
    rtext(ctx, "AI IS NOT", CX, 380, 140, WHITE, "display", u=seg(t, .1, .7), max_w=960)
    rtext(ctx, "FIRING PEOPLE.", CX, 530, 140, LIME, "display", u=seg(t, .7, 1.4), max_w=960)
    rtext(ctx, "IT IS QUIETLY", CX, 760, 104, CYAN, "display", u=seg(t, a22, a22 + .5), max_w=960)
    rtext(ctx, "NOT HIRING THEM.", CX, 890, 104, CORAL, "display", u=seg(t, a22 + .5, a22 + 1.2), max_w=960)
    ud = seg(t, a23 - .2, a23 + .6)
    if ud > 0:
        ctx.move_to(120, 990); ctx.line_to(120 + 840 * ease_io(ud), 990); stroke(ctx, LIME, 8, .9)
    rtext(ctx, "LEARN THE TOOLS.", CX, 1180, 130, LIME, "display", u=seg(t, a23, a23 + .7), max_w=960)
    rtext(ctx, "BEFORE THE TOOLS LEARN YOUR JOB.", CX, 1280, 46, WHITE, "sans", True, track=.05, u=seg(t, a23 + .6, a23 + 1.2), max_w=960)
    su = seg(t, a23 + 1.0, a23 + 1.6)
    text(ctx, "SOURCES: BLS • BEA • CHALLENGER • STANFORD • FED • NY FED", CX, 1468, 28, SOFT, "mono", align="center", a=.85 * su, max_w=920)
    text(ctx, "AGC • AVISON YOUNG • PwC • ING", CX, 1506, 28, SOFT, "mono", align="center", a=.85 * su, max_w=920)


# ---------------------------------------------------------------- sound
film.voice("voice.mp3")
film.bed("drone", 0, T[3].start, .45)
film.bed("pulse", T[3].start, T[5].start, .34)
film.bed("warm", T[5].start, T[6].start, .42)
film.bed("hopeful", T[6].start, T[8].start, .40)
film.bed("pulse", T[8].start, T[10].start, .34)
film.bed("tense", T[10].start, T[12].start, .36)
film.bed("pulse", T[12].start, T[13].start, .34)
film.bed("tense", T[13].start, T[16].start, .40)
film.bed("hopeful", T[16].start, T[18].start, .38)
film.bed("warm", T[18].start, T[19].start, .38)
film.bed("hopeful", T[19].start, T[21].start, .42)
film.bed("warm", T[21].start, END, .46)

film.cue(.15, "whoosh", gain=.5).cue(.3, "paper", gain=.5).cue(2.1, "pop", gain=.55)
film.cue(T[3].start - .05, "whoosh", gain=.5).cue(T[3].start + .15, "impact", weight=.5)
film.cue(T.at("six thousand") - .05, "pop", gain=.5)
film.cue(T[4].start + .1, "stamp", gain=.55)
film.cue(T[5].start - .05, "whoosh", gain=.5).cue(T[5].start + .5, "riser", dur=1.2, gain=.25)
film.cue(T.at("four point nine") - .05, "ding", gain=.45).cue(T[5].start + 2.6, "stamp", weight=.6)
film.cue(T[6].start - .05, "whoosh", gain=.5).cue(T[6].start + .2, "ding", gain=.4)
film.cue(T[7].start - .05, "scratch", dur=.45, gain=.45).cue(T[7].start + .3, "pop", gain=.45)
film.cue(T[8].start - .05, "whoosh", gain=.5).cue(T[8].start + .1, "pop", gain=.5)
film.cue(T[9].start + 1.9, "ding", gain=.45)
film.cue(T[10].start - .05, "whoosh", gain=.5).cue(T[10].start + 1.0, "keys", n=12, gain=.35)
film.cue(T.at("one hundred sixty") - .05, "stamp", gain=.55)
film.cue(T[12].start - .05, "whoosh", gain=.5).cue(T[12].start + .15, "scratch", dur=.4, gain=.4)
film.cue(T.at("told the SEC") - .05, "paper", gain=.5)
film.cue(T[13].start - .05, "whoosh", gain=.5).cue(T[14].start + .1, "riser", dur=1.4, gain=.25)
film.cue(T[15].start - .05, "pop", gain=.5).cue(T[15].start + .35, "ding", gain=.45)
film.cue(T[16].start - .05, "whoosh", gain=.5).cue(T[16].start + .3, "stamp", gain=.55)
film.cue(T[17].start - .05, "pop", gain=.4).cue(T[17].start + .5, "keys", n=10, gain=.3)
film.cue(T[18].start - .05, "whoosh", gain=.5).cue(T[18].start + .4, "keys", n=10, gain=.35)
film.cue(T[19].start - .05, "ding", gain=.45).cue(T[20].start - .05, "pop", gain=.5).cue(T[20].start + .4, "ding", gain=.45)
film.cue(T[21].start - .05, "whoosh", gain=.5).cue(T[22].start - .05, "pop", gain=.45).cue(T[23].start - .05, "impact", weight=.6).cue(T[23].start + .5, "chime", gain=.35)
film.cue(END - .7, "boom", weight=.45)

if __name__ == "__main__":
    film.run()
