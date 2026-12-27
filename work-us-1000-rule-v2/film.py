import math
import sys
from pathlib import Path

import cairo

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *

T = Timing.load("timing.json")
film = Film(preset="shorts", finish="crisp_astro", fade_in=.2, fade_out=.5)
END = T[-1].end + 1.4
CX = 540

BG0, BG1 = "#07105A", "#0B1F8F"
SURF, RAISED, DEEP, EDGE = "#1226C7", "#2746FF", "#050B2E", "#5B7CFF"
WHITE, INK, PLATE = "#FFFFFF", "#050B2E", "#0A1238"
LIME, AMBER, CORAL = "#C8FF2E", "#FFB000", "#FF3D6E"
CYAN, VIOLET, GREEN = "#19E3FF", "#7C4DFF", "#00E58A"
PINK, ORANGE = "#FF2D9E", "#FF6B1A"


# ---------------------------------------------------------------- flat + gradient helpers
def grr(ctx, x, y, w, h, r, a, b, vertical=True):
    rrect(ctx, x, y, w, h, r)
    ctx.set_source(lin(x, y, x, y + h, [(0, a), (1, b)]) if vertical else lin(x, y, x + w, y, [(0, a), (1, b)]))
    ctx.fill()


def gell(ctx, cx, cy, rx, ry, c0, c1, a=1.0):
    ell(ctx, cx, cy, rx, ry)
    ctx.set_source(rad(cx - rx * .35, cy - ry * .45, 0, max(rx, ry) * 1.35, [(0, c0, a), (.45, c0, a), (1, c1, a)]))
    ctx.fill()


def plate(ctx, x, y, w, h, r, accent=LIME, lw=5, a=1.0):
    rrect(ctx, x, y, w, h, r)
    ctx.set_source(lin(x, y, x, y + h, [(0, "#111D55", .95 * a), (1, "#070D2E", .96 * a)]))
    ctx.fill()
    rrect(ctx, x, y, w, h, r)
    stroke(ctx, accent, lw, a)


def bg(ctx, t, c0, c1, accent, seed=0):
    ctx.rectangle(0, 0, 1080, 1920)
    ctx.set_source(lin(0, 0, 1080, 1920, [(0, c0), (.55, mix(c0, c1, .5)), (1, c1)]))
    ctx.fill()
    for i in range(4):
        x = 120 + i * 280 + 42 * math.sin(t * .32 + i * 1.7 + seed)
        y = 210 + (i % 3) * 560 + 34 * math.cos(t * .27 + i + seed)
        r = 230 + i * 55
        ctx.save()
        ctx.set_source(rad(x, y, 0, r, [(0, accent, .20), (.55, accent, .10), (1, accent, 0)]))
        ell(ctx, x, y, r, r)
        ctx.fill()
        ctx.restore()
    for i in range(3):
        x = 850 - i * 270 + 30 * math.sin(t * .25 + i)
        y = 1480 - i * 390 + 26 * math.cos(t * .21 + i * 2)
        ell(ctx, x, y, 150 + i * 30, 150 + i * 30)
        stroke(ctx, WHITE, 4, .10)


def rtext(ctx, s, x, y, size, col, role="sans", bold=False, align="center", u=1.0, max_w=None, track=0.0):
    if u <= 0:
        return
    k = smooth(clamp(u))
    text(ctx, s, x, y + (1 - k) * 26, size, col, role, bold, align=align, a=k, max_w=max_w, track=track)


def rcount(ctx, v0, v1, u, x, y, fmt, size, col, role="display", max_w=None):
    if u <= 0:
        return
    k = smooth(clamp(u))
    text(ctx, count(v0, v1, clamp(u), fmt), x, y + (1 - k) * 26, size, col, role, align="center", a=k, max_w=max_w)


# ---------------------------------------------------------------- 3D vector objects
def card3d(ctx, cx, cy, w, h, rot, u, c0=RAISED, c1=CYAN, accent=AMBER, label="CREDIT CARD", number="•••• 2240", scale=1.0):
    if u <= 0:
        return
    k = max(.02, back_out(u)) * scale
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(rot))
    ctx.scale(k, k)
    R = w * .075
    for i in range(8, 0, -1):
        rrect(ctx, -w / 2 + i * 2.4, -h / 2 + i * 3.0, w, h, R)
        fill(ctx, mix(c1, DEEP, .45 + .04 * i))
    rrect(ctx, -w / 2, -h / 2, w, h, R)
    ctx.set_source(lin(-w / 2, -h / 2, w / 2, h / 2, [(0, c0), (.55, shade(c1, -.05)), (1, c1)]))
    ctx.fill_preserve()
    stroke(ctx, "#FFFFFF", 5, .55)
    ctx.save()
    rrect(ctx, -w / 2, -h / 2, w, h, R)
    ctx.clip()
    poly(ctx, [(-w * .48, -h * .48), (-w * .05, -h * .48), (-w * .28, h * .48), (-w * .48, h * .48)], True)
    fill(ctx, "#FFFFFF", .14)
    ell(ctx, -w * .28, -h * .28, w * .28, h * .22)
    fill(ctx, "#FFFFFF", .10)
    ctx.restore()
    grr(ctx, -w * .4, -h * .3, w * .19, h * .24, w * .02, "#FFE066", accent)
    stroke(ctx, "#5A3A00", 3, .65)
    for j in range(3):
        ctx.move_to(-w * .37, -h * .22 + j * h * .055)
        ctx.line_to(-w * .24, -h * .22 + j * h * .055)
        stroke(ctx, "#5A3A00", 2.5, .5)
    for j in range(3):
        ctx.new_path()
        ctx.arc(w * .18, -h * .12, w * .03 + j * w * .035, -0.65, 0.65)
        stroke(ctx, "#E6F4FF", 6, .9)
    for j in range(4):
        grr(ctx, -w * .42 + j * w * .16, h * .14, w * .12, h * .07, 8, "#E6F4FF", "#9FD8FF")
    text(ctx, label, -w * .42, h * .40, h * .085, WHITE, "sans", True, max_w=w * .7)
    text(ctx, number, w * .42, h * .40, h * .075, INK, "mono", align="right", max_w=w * .45)
    ctx.restore()


def coin3d(ctx, cx, cy, rx, ry, th, u=1.0, c0="#FFE066", c1=AMBER, symbol="$", scale=1.0):
    if u <= 0:
        return
    k = max(.02, back_out(u)) * scale
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    ell(ctx, 0, th, rx, ry)
    fill(ctx, shade(c1, -.35))
    ctx.rectangle(-rx, 0, 2 * rx, th)
    ctx.set_source(lin(-rx, 0, rx, 0, [(0, shade(c1, -.4)), (.3, c1), (.65, c0), (1, shade(c1, -.35))]))
    ctx.fill()
    ell(ctx, 0, 0, rx, ry)
    ctx.set_source(rad(-rx * .35, -ry * .45, 0, max(rx, ry) * 1.35,
                       [(0, "#FFF9D0"), (.35, c0), (.75, c1), (1, shade(c1, -.3))]))
    ctx.fill_preserve()
    stroke(ctx, "#FFF2A6", 5, .9)
    ell(ctx, 0, 0, rx * .72, ry * .72)
    stroke(ctx, shade(c1, -.25), 4, .55)
    if symbol:
        text(ctx, symbol, 0, ry * .36, ry * 1.15, "#5A3200", "display", align="center", max_w=rx * 1.3)
    ctx.restore()


def stack3d(ctx, cx, base_y, n, rx, ry, th, u, c0="#FFE066", c1=AMBER):
    for i in range(n):
        kk = stagger(u, i, n, .32)
        if kk <= 0:
            continue
        coin3d(ctx, cx, base_y - i * th * kk, rx, ry, th, max(.02, kk), c0, c1, "$" if i == n - 1 else None)


def vault3d(ctx, cx, cy, s, u, c0=SURF, c1=CYAN, accent=LIME, dial_u=0.0):
    if u <= 0:
        return
    k = max(.02, back_out(u))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    dx, dy = s * .34, -s * .26
    poly(ctx, [(s, -s), (s + dx, -s + dy), (s + dx, s + dy), (s, s)], True)
    fill(ctx, shade(c0, -.42))
    poly(ctx, [(-s, -s), (-s + dx, -s + dy), (s + dx, -s + dy), (s, -s)], True)
    fill(ctx, shade(c1, .04))
    grr(ctx, -s, -s, 2 * s, 2 * s, s * .16, c0, shade(c1, -.25))
    stroke(ctx, accent, 8)
    rrect(ctx, -s * .74, -s * .74, 1.48 * s, 1.48 * s, s * .12)
    fill(ctx, "#07103A", .55)
    stroke(ctx, accent, 4, .7)
    ell(ctx, 0, 0, s * .34, s * .34)
    ctx.set_source(rad(-s * .1, -s * .12, 0, s * .45, [(0, "#FFFFFF"), (.3, accent), (1, shade(GREEN, -.2))]))
    ctx.fill_preserve()
    stroke(ctx, "#07103A", 5, .6)
    ctx.save()
    ctx.rotate(dial_u * math.tau)
    for ang in (0, math.tau / 3, 2 * math.tau / 3):
        ctx.move_to(0, 0)
        ctx.line_to(math.cos(ang) * s * .26, math.sin(ang) * s * .26)
        stroke(ctx, "#07103A", 6, .75)
    ctx.restore()
    ell(ctx, 0, 0, s * .09, s * .09)
    fill(ctx, "#07103A")
    ell(ctx, -s * .55, -s * .55, s * .06, s * .06)
    fill(ctx, accent)
    poly(ctx, [(-s * .9, -s * .9), (-s * .35, -s * .9), (-s * .75, -s * .15), (-s * .9, -s * .15)], True)
    fill(ctx, "#FFFFFF", .12)
    ctx.restore()


def phone3d(ctx, cx, cy, w, h, rot, u, alert_u=0.0, accent=CORAL):
    if u <= 0:
        return
    k = max(.02, back_out(u))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(rot))
    ctx.scale(k, k)
    for i in range(6, 0, -1):
        rrect(ctx, -w / 2 + i * 2.2, -h / 2 + i * 2.8, w, h, 44)
        fill(ctx, mix(DEEP, BG0, .15 + .04 * i))
    grr(ctx, -w / 2, -h / 2, w, h, 44, "#1B2A9E", "#07105A")
    stroke(ctx, "#FFFFFF", 5, .55)
    grr(ctx, -w / 2 + 14, -h / 2 + 14, w - 28, h - 28, 34, "#07102E", "#1226C7")
    rrect(ctx, -w * .17, -h / 2 + 26, w * .34, 16, 8)
    fill(ctx, "#050B2E", .85)
    ell(ctx, 0, -h * .28, w * .13, w * .13)
    fill(ctx, accent, .95)
    text(ctx, "!", 0, -h * .25, w * .19, WHITE, "display", align="center", max_w=w * .2)
    text(ctx, "CARD ALERT", 0, -h * .12, w * .08, "#DCEBFF", "sans", True, align="center", track=.08, max_w=w * .72)
    if alert_u > 0:
        kk = max(.02, back_out(alert_u))
        ctx.save()
        ctx.translate(0, h * .14)
        ctx.scale(kk, kk)
        grr(ctx, -w * .38, -h * .15, w * .76, h * .30, 26, CORAL, PINK)
        stroke(ctx, "#FFFFFF", 4, .6)
        text(ctx, "90+", 0, -h * .04, w * .22, WHITE, "display", align="center", max_w=w * .62)
        text(ctx, "DAYS LATE", 0, h * .04, w * .075, WHITE, "sans", True, align="center", track=.08, max_w=w * .62)
        ctx.restore()
    poly(ctx, [(-w * .46, -h * .46), (-w * .12, -h * .46), (-w * .36, h * .08), (-w * .46, h * .08)], True)
    fill(ctx, "#FFFFFF", .12)
    ctx.restore()


def shield3d(ctx, cx, cy, s, u, c0=LIME, c1=CYAN):
    if u <= 0:
        return
    k = max(.02, back_out(u))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)

    def path(sc):
        ctx.new_path()
        ctx.move_to(-.72 * sc, -.78 * sc)
        ctx.line_to(0, -sc)
        ctx.line_to(.72 * sc, -.78 * sc)
        ctx.curve_to(.8 * sc, -.08 * sc, .6 * sc, .5 * sc, 0, sc)
        ctx.curve_to(-.6 * sc, .5 * sc, -.8 * sc, -.08 * sc, -.72 * sc, -.78 * sc)
        ctx.close_path()

    for i in range(4, 0, -1):
        ctx.save()
        ctx.translate(i * 3.5, i * 4.5)
        path(s)
        fill(ctx, mix(c1, DEEP, .5 + .05 * i))
        ctx.restore()
    path(s)
    ctx.set_source(lin(-s, -s, s, s, [(0, c0), (.5, GREEN), (1, c1)]))
    ctx.fill_preserve()
    stroke(ctx, "#FFFFFF", 7, .55)
    path(s * .72)
    ctx.set_source(lin(-s * .7, -s * .7, s * .7, s * .7, [(0, SURF), (1, RAISED)]))
    ctx.fill_preserve()
    stroke(ctx, "#FFFFFF", 4, .35)
    ctx.move_to(-s * .3, 0)
    ctx.line_to(-s * .05, s * .26)
    ctx.line_to(s * .36, -s * .26)
    stroke(ctx, LIME, s * .12)
    poly(ctx, [(-s * .62, -s * .68), (-s * .2, -s * .82), (-s * .5, -s * .08), (-s * .64, -s * .08)], True)
    fill(ctx, "#FFFFFF", .15)
    ctx.restore()


def cube3d(ctx, cx, cy, s, u, c0, c1):
    if u <= 0:
        return
    k = max(.02, back_out(u))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    dx, dy = s * .42, -s * .34
    poly(ctx, [(s, -s), (s + dx, -s + dy), (s + dx, s + dy), (s, s)], True)
    fill(ctx, shade(c0, -.4))
    poly(ctx, [(-s, -s), (-s + dx, -s + dy), (s + dx, -s + dy), (s, -s)], True)
    fill(ctx, shade(c1, .1))
    grr(ctx, -s, -s, 2 * s, 2 * s, s * .16, c0, c1)
    stroke(ctx, "#FFFFFF", 4, .45)
    poly(ctx, [(-s * .8, -s * .8), (-s * .35, -s * .8), (-s * .65, -s * .1), (-s * .8, -s * .1)], True)
    fill(ctx, "#FFFFFF", .14)
    ctx.restore()


def ring(ctx, cx, cy, r, frac, u, c0=CYAN, c1=LIME, lw=24, start=-math.pi / 2):
    if u <= 0:
        return
    ctx.new_path()
    ctx.arc(cx, cy, r, 0, math.tau)
    stroke(ctx, "#FFFFFF", lw, .18)
    p = clamp(frac) * ease_out(clamp(u))
    if p > 0:
        ctx.new_path()
        ctx.arc(cx, cy, r, start, start + math.tau * p)
        ctx.set_source(lin(cx - r, cy - r, cx + r, cy + r, [(0, c0), (1, c1)]))
        ctx.set_line_width(lw)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()


def arrow3d(ctx, x0, y0, x1, y1, u, col, w=18):
    if u <= 0:
        return
    k = ease_io(clamp(u))
    xe, ye = lerp(x0, x1, k), lerp(y0, y1, k)
    ctx.move_to(x0, y0)
    ctx.line_to(xe, ye)
    stroke(ctx, col, w)
    if k > .12:
        ang = math.atan2(y1 - y0, x1 - x0)
        hd = 34
        p1 = (xe - hd * math.cos(ang - .55), ye - hd * math.sin(ang - .55))
        p2 = (xe - hd * math.cos(ang + .55), ye - hd * math.sin(ang + .55))
        poly(ctx, [(xe, ye), p1, p2], True)
        fill(ctx, col)


def top_pill(ctx, label, accent=LIME, a=1.0):
    w = 58 + text_w(ctx, label, "sans", 30, True, track=.08)
    rrect(ctx, CX - w / 2, 70, w, 62, 31)
    fill(ctx, PLATE, .92 * a)
    stroke(ctx, accent, 3, a)
    text(ctx, label, CX, 112, 30, accent, "sans", True, align="center", a=a, track=.08, max_w=w - 30)


# ====================================================================== 1. hook
@film.scene(0, T[1].start, name="hook: 1000 dollar question", trans="cut", td=.15)
def s1(ctx, t, S):
    bg(ctx, t, "#07105A", "#3A0B8C", CYAN, seed=1)
    top_pill(ctx, "THE $1,000 QUESTION", LIME, seg(t, .05, .3))
    rtext(ctx, "$1,000", CX, 430, 250, WHITE, "display", u=seg(t, .05, .55), max_w=936)
    rrect(ctx, 220, 500, 640, 14, 7)
    fill(ctx, LIME, .95 * seg(t, .2, .6))
    coin3d(ctx, 170, 350, 68, 35, 23, seg(t, .2, .65), "#FFE066", AMBER, "$")
    coin3d(ctx, 910, 320, 62, 32, 22, seg(t, .3, .75), "#FFE066", AMBER, "$")
    card3d(ctx, 270, 980, 500, 315, -8 + 2 * math.sin(t * .8), seg(t, 2.35, 2.95), CORAL, PINK, AMBER, "CREDIT CARD", "22.36% APR", .96)
    vault3d(ctx, 790, 1010, 128, seg(t, 3.85, 4.45), SURF, CYAN, LIME, t * .25)
    arrow3d(ctx, CX, 720, 320, 790, seg(t, 2.5, 3.1), CORAL, 14)
    arrow3d(ctx, CX, 720, 760, 790, seg(t, 3.95, 4.5), LIME, 14)
    if t > 2.5:
        plate(ctx, 72, 1320, 430, 120, 28, CORAL, 4, seg(t, 2.5, 2.85))
        rtext(ctx, "PAY IT OFF", 287, 1398, 56, WHITE, "display", u=seg(t, 2.55, 2.9), max_w=380)
    if t > 3.95:
        plate(ctx, 578, 1320, 430, 120, 28, LIME, 4, seg(t, 3.95, 4.3))
        rtext(ctx, "PARK IN SAVINGS", 793, 1398, 48, WHITE, "display", u=seg(t, 4.0, 4.35), max_w=390)


# ====================================================================== 2. 22.36% card rate
@film.scene(T[1].start, T[2].start, name="card rate 22.36", trans="fade", td=.2)
def s2(ctx, t, S):
    bg(ctx, t, "#2A075E", "#B0105E", CYAN, seed=2)
    top_pill(ctx, "AVERAGE CARD APR", CORAL, 1.0)
    plate(ctx, 72, 300, 936, 360, 44, CORAL, 5)
    rcount(ctx, 0, 22.36, seg(t, 1.1, 2.7), CX, 560, "{:.2f}%", 240, WHITE, "display", 840)
    rtext(ctx, "ACCOUNTS ASSESSED INTEREST · Q3 2026", CX, 624, 36, "#FFD9E4", "sans", True, u=seg(t, .4, .8), max_w=860, track=.06)
    ring(ctx, CX, 1090, 390, .72, seg(t, .3, 1.6), CYAN, VIOLET, 18)
    card3d(ctx, CX, 1090, 680, 420, -7 + 2 * math.sin(t * .9), seg(t, .05, .55), RAISED, CYAN, AMBER, "CREDIT CARD", "AVERAGE APR")
    coin3d(ctx, 170, 760, 70, 36, 24, seg(t, 1.3, 1.8), "#FFE066", AMBER, "$")
    coin3d(ctx, 910, 1390, 62, 32, 22, seg(t, 1.6, 2.1), "#FFE066", AMBER, "$")


# ====================================================================== 3. savings 4.60% + 18 point gap
@film.scene(T[2].start, T[4].start, name="savings 4.60 and 18 point gap", trans="cut", td=.15)
def s3(ctx, t, S):
    bg(ctx, t, "#003B3A", "#006B5A", LIME, seed=3)
    top_pill(ctx, "TOP HIGH-YIELD SAVINGS", LIME, 1.0)
    plate(ctx, 72, 300, 936, 330, 44, LIME, 5)
    rcount(ctx, 0, 4.60, seg(t, .35, 1.35), CX, 545, "{:.2f}%", 220, LIME, "display", 800)
    rtext(ctx, "APY · TOP STANDARD OFFERS", CX, 610, 36, "#E8FFD0", "sans", True, u=seg(t, .4, .8), max_w=860, track=.06)
    card3d(ctx, 215, 1080, 310, 196, -8, seg(t, .15, .6), CORAL, PINK, AMBER, "CARD", "22.36%", .9)
    vault3d(ctx, 840, 1100, 105, seg(t, .25, .75), SURF, CYAN, LIME, t * .2)
    ring(ctx, CX, 1080, 145, .62, seg(t, 1.2, 2.2), AMBER, LIME, 18)
    plate(ctx, 380, 985, 320, 190, 36, AMBER, 5, seg(t, 1.35, 1.75))
    rtext(ctx, "18", CX, 1105, 140, AMBER, "display", u=seg(t, 1.4, 1.8), max_w=260)
    rtext(ctx, "POINTS APART", CX, 1150, 32, WHITE, "sans", True, u=seg(t, 1.5, 1.9), max_w=280, track=.08)
    plate(ctx, 72, 1390, 936, 130, 32, LIME, 4, seg(t, 1.7, 2.05))
    rtext(ctx, "NEARLY 18 POINTS APART", CX, 1472, 58, WHITE, "display", u=seg(t, 1.75, 2.15), max_w=860)


# ====================================================================== 4. $224 cost on $1,000
@film.scene(T[4].start, T[5].start, name="224 dollar card cost", trans="fade", td=.2)
def s4(ctx, t, S):
    bg(ctx, t, "#1A0B5A", "#C01F58", AMBER, seed=4)
    top_pill(ctx, "$1,000 ON A CARD", AMBER, 1.0)
    plate(ctx, 72, 300, 936, 370, 44, AMBER, 5)
    rtext(ctx, "≈$224", CX, 590, 280, "#FFE066", "display", u=seg(t, 1.4, 1.95), max_w=820)
    rtext(ctx, "A YEAR IN INTEREST", CX, 632, 38, "#FFF1C0", "sans", True, u=seg(t, 1.6, 2.0), max_w=820, track=.08)
    card3d(ctx, CX, 1080, 700, 430, -6 + 2 * math.sin(t * .8), seg(t, .05, .55), RAISED, CYAN, AMBER, "CREDIT CARD", "$1,000 BALANCE")
    for i in range(5):
        ph = ((t * .28 + i * .2) % 1.0)
        x = 180 + i * 180 + 28 * math.sin(t * .8 + i)
        y = 720 + ph * 340
        coin3d(ctx, x, y, 46, 24, 16, seg(t, 1.5 + i * .18, 1.85 + i * .18), "#FFE066", AMBER, "$", 1.0 - .15 * ph)
    plate(ctx, 72, 1400, 936, 120, 30, CORAL, 4, seg(t, 1.8, 2.15))
    rtext(ctx, "ON $1,000 AT 22.36% APR", CX, 1478, 46, WHITE, "sans", True, u=seg(t, 1.85, 2.2), max_w=860, track=.05)


# ====================================================================== 5. $46 savings + 22.36% tax-free return
@film.scene(T[5].start, T[7].start, name="46 dollars then 22.36 percent return", trans="cut", td=.15)
def s5(ctx, t, S):
    bg(ctx, t, "#07105A", "#007A9E", LIME, seed=5)
    top_pill(ctx, "THE COMPARISON", LIME, 1.0)
    # first beat: savings earns $46
    a1 = 1 - seg(t, 1.72, 2.05)
    if a1 > 0:
        plate(ctx, 72, 300, 936, 350, 44, LIME, 5, a1)
        rtext(ctx, "≈$46", CX, 575, 270, LIME, "display", u=seg(t, .35, .9) * a1, max_w=820)
        rtext(ctx, "EARNED IN SAVINGS · 4.60% APY", CX, 625, 38, "#E8FFD0", "sans", True, u=seg(t, .45, .85) * a1, max_w=860, track=.06)
        vault3d(ctx, CX, 1110, 160, seg(t, .05, .55), SURF, CYAN, LIME, t * .4)
        coin3d(ctx, 260, 850, 70, 36, 24, seg(t, .35, .8), "#FFE066", AMBER, "$")
        coin3d(ctx, 830, 880, 62, 32, 22, seg(t, .5, .95), "#FFE066", AMBER, "$")
        plate(ctx, 72, 1410, 936, 110, 30, LIME, 4, seg(t, .55, .9) * a1)
        rtext(ctx, "SAVINGS EARN ABOUT $46", CX, 1482, 46, WHITE, "sans", True, u=seg(t, .6, .95) * a1, max_w=860)
    # second beat: paying card = 22.36% tax-free equivalent return, no market risk
    a2 = seg(t, 1.95, 2.35)
    if a2 > 0:
        plate(ctx, 72, 300, 936, 350, 44, CORAL, 5, a2)
        rtext(ctx, "22.36%", CX, 575, 270, "#FFE066", "display", u=seg(t, 2.0, 2.6) * a2, max_w=820)
        rtext(ctx, "TAX-FREE EQUIVALENT RETURN", CX, 625, 38, "#FFE0E8", "sans", True, u=seg(t, 2.15, 2.55) * a2, max_w=860, track=.06)
        card3d(ctx, 290, 1080, 430, 270, -9, seg(t, 1.95, 2.45), CORAL, PINK, AMBER, "CARD", "22.36%", .95)
        shield3d(ctx, 740, 1090, 180, seg(t, 2.25, 2.8), LIME, CYAN)
        plate(ctx, 72, 1390, 936, 130, 32, CYAN, 4, seg(t, 2.8, 3.15) * a2)
        rtext(ctx, "NO MARKET RISK", CX, 1472, 58, WHITE, "display", u=seg(t, 2.85, 3.25) * a2, max_w=860)


# ====================================================================== 6. the catch
@film.scene(T[7].start, T[8].start, name="the catch", trans="cut", td=.12)
def s6(ctx, t, S):
    bg(ctx, t, "#26064E", "#5B1BC7", AMBER, seed=6)
    top_pill(ctx, "THE CATCH", AMBER, 1.0)
    rtext(ctx, "THE CATCH", CX, 450, 170, WHITE, "display", u=seg(t, .05, .45), max_w=936)
    card3d(ctx, CX, 1030, 690, 420, -6 + 3 * math.sin(t * 2.1), seg(t, .05, .5), RAISED, CYAN, AMBER, "CREDIT CARD", "DUE SOON")
    ring(ctx, CX, 1030, 360, .82, seg(t, .2, .9), AMBER, CORAL, 24)
    coin3d(ctx, 190, 820, 64, 33, 22, seg(t, .35, .8), "#FFE066", AMBER, "$")
    coin3d(ctx, 900, 1260, 60, 31, 22, seg(t, .45, .9), "#FFE066", AMBER, "$")
    plate(ctx, 72, 1400, 936, 120, 30, CORAL, 4, seg(t, .5, .85))
    rtext(ctx, "ONE EMERGENCY CAN SPREAD", CX, 1478, 48, WHITE, "sans", True, u=seg(t, .55, .95), max_w=860, track=.05)


# ====================================================================== 7. NY Fed 12.9% delinquent
@film.scene(T[8].start, T[9].start, name="12.9 percent delinquent", trans="fade", td=.2)
def s7(ctx, t, S):
    bg(ctx, t, "#1A075A", "#5B1BC7", CORAL, seed=7)
    top_pill(ctx, "NEW YORK FED · Q3 2026", CORAL, 1.0)
    plate(ctx, 72, 290, 936, 340, 44, CORAL, 5)
    rcount(ctx, 0, 12.9, seg(t, .75, 2.1), CX, 545, "{:.1f}%", 250, WHITE, "display", 800)
    rtext(ctx, "OF CARD BALANCES", CX, 605, 40, "#FFD9E4", "sans", True, u=seg(t, .55, .95), max_w=860, track=.08)
    ring(ctx, CX, 1110, 355, .64, seg(t, .4, 1.6), CYAN, CORAL, 20)
    phone3d(ctx, CX, 1110, 350, 620, -4 + 1.5 * math.sin(t * .8), seg(t, .05, .55), seg(t, 3.6, 4.1), CORAL)
    plate(ctx, 72, 1430, 936, 112, 30, AMBER, 4, seg(t, 3.6, 3.95))
    rtext(ctx, "90+ DAYS DELINQUENT", CX, 1502, 52, WHITE, "display", u=seg(t, 3.65, 4.05), max_w=860)


# ====================================================================== 8. saving rate 4.2% then trap
@film.scene(T[9].start, T[11].start, name="4.2 percent saving rate then trap", trans="cut", td=.15)
def s8(ctx, t, S):
    bg(ctx, t, "#003B2E", "#007A55", LIME, seed=8)
    top_pill(ctx, "U.S. PERSONAL SAVING RATE", LIME, 1.0)
    a1 = 1 - seg(t, 2.9, 3.05)
    if a1 > 0:
        plate(ctx, 72, 300, 936, 350, 44, LIME, 5, a1)
        rcount(ctx, 0, 4.2, seg(t, 1.2, 2.4), CX, 570, "{:.1f}%", 250, LIME, "display", 820)
        rtext(ctx, "BEA · NOVEMBER 2026", CX, 626, 38, "#E8FFD0", "sans", True, u=seg(t, .45, .85) * a1, max_w=860, track=.08)
        vault3d(ctx, CX, 1110, 160, seg(t, .05, .55), SURF, CYAN, LIME, t * .35)
        coin3d(ctx, 250, 900, 66, 34, 22, seg(t, .45, .9), "#FFE066", AMBER, "$")
        coin3d(ctx, 840, 1320, 58, 30, 20, seg(t, .6, 1.05), "#FFE066", AMBER, "$")
        plate(ctx, 72, 1410, 936, 110, 30, LIME, 4, seg(t, .6, .95) * a1)
        rtext(ctx, "PERSONAL SAVING RATE 4.2%", CX, 1482, 46, WHITE, "sans", True, u=seg(t, .65, 1.0) * a1, max_w=860)
    a2 = seg(t, 3.02, 3.35)
    if a2 > 0:
        plate(ctx, 72, 300, 936, 260, 44, CORAL, 5, a2)
        rtext(ctx, "THE TRAP", CX, 500, 150, "#FFE066", "display", u=seg(t, 3.06, 3.4) * a2, max_w=820)
        card3d(ctx, CX, 980, 620, 380, -7 + 2 * math.sin(t * 1.8), seg(t, 3.02, 3.4), RAISED, CYAN, CORAL, "CREDIT CARD", "EMERGENCY")
        ring(ctx, CX, 980, 315, .78, seg(t, 3.15, 3.8), CORAL, AMBER, 22)
        plate(ctx, 72, 1370, 936, 150, 34, CORAL, 4, seg(t, 3.2, 3.5) * a2)
        rtext(ctx, "ONE EMERGENCY", CX, 1442, 52, WHITE, "display", u=seg(t, 3.25, 3.6) * a2, max_w=860)
        rtext(ctx, "CAN TURN A CARD INTO A TRAP", CX, 1496, 40, "#FFE0E8", "sans", True, u=seg(t, 3.35, 3.7) * a2, max_w=860, track=.04)


# ====================================================================== 9. build $1,000 starter buffer
@film.scene(T[11].start, T[12].start, name="build 1000 dollar buffer", trans="fade", td=.2)
def s9(ctx, t, S):
    bg(ctx, t, "#07105A", "#0066C7", LIME, seed=9)
    top_pill(ctx, "STEP 1 · STARTER BUFFER", LIME, 1.0)
    plate(ctx, 72, 300, 936, 350, 44, LIME, 5)
    rcount(ctx, 0, 1000, seg(t, .5, 2.4), CX, 570, "${:,.0f}", 240, WHITE, "display", 820)
    rtext(ctx, "KEEP IT SAFE", CX, 624, 38, "#E8FFD0", "sans", True, u=seg(t, .55, .95), max_w=860, track=.10)
    ring(ctx, CX, 1090, 295, 1.0, seg(t, .3, 2.3), CYAN, LIME, 24)
    vault3d(ctx, CX, 1090, 165, seg(t, .05, .55), SURF, CYAN, LIME, t * .55)
    for i in range(4):
        coin3d(ctx, 250 + i * 180, 820 - 24 * math.sin(t * 2 + i), 58, 30, 20, seg(t, .55 + i * .2, .95 + i * .2), "#FFE066", AMBER, "$")
    plate(ctx, 72, 1420, 936, 112, 30, CYAN, 4, seg(t, 1.4, 1.75))
    rtext(ctx, "STARTER BUFFER · $1,000", CX, 1494, 48, WHITE, "sans", True, u=seg(t, 1.45, 1.85), max_w=860, track=.05)


# ====================================================================== 10. minimums then attack top rate, 3-6 months
@film.scene(T[12].start, T[14].start, name="minimums then top rate then 3-6 months", trans="fade", td=.2)
def s10(ctx, t, S):
    bg(ctx, t, "#2A075E", "#6B1FC7", AMBER, seed=10)
    top_pill(ctx, "STEP 2 · PAYMENT PLAN", AMBER, 1.0)
    # beat A: pay every minimum (local 0 - 1.3s)
    a1 = 1 - seg(t, 1.12, 1.28)
    if a1 > 0:
        plate(ctx, 72, 300, 936, 220, 40, AMBER, 5, a1)
        rtext(ctx, "PAY EVERY MINIMUM", CX, 450, 96, WHITE, "display", u=seg(t, .08, .4) * a1, max_w=860)
        for i in range(3):
            x = 250 + i * 290
            card3d(ctx, x, 1020 + 18 * math.sin(t * 1.3 + i), 250, 158, -10 + i * 8, seg(t, .08 + i * .1, .45 + i * .1) * a1, [CORAL, VIOLET, SURF][i], [PINK, CYAN, CYAN][i], LIME, "CARD", "MIN", .95)
            coin3d(ctx, x, 760, 44, 23, 16, seg(t, .45 + i * .14, .75 + i * .14) * a1, "#FFE066", AMBER, "$")
        plate(ctx, 72, 1370, 936, 140, 34, LIME, 4, seg(t, .4, .7) * a1)
        rtext(ctx, "ON TIME · EVERY CARD", CX, 1456, 52, WHITE, "display", u=seg(t, .45, .8) * a1, max_w=860)
    # beat B: every extra dollar to highest-rate card (local 1.3 - 4.4s)
    a2 = seg(t, 1.24, 1.42) * (1 - seg(t, 4.2, 4.45))
    if a2 > 0:
        plate(ctx, 72, 300, 936, 220, 40, CORAL, 5, a2)
        rtext(ctx, "ATTACK TOP RATE", CX, 450, 96, "#FFE066", "display", u=seg(t, 1.3, 1.55) * a2, max_w=860)
        card3d(ctx, 300, 990, 280, 176, -9, seg(t, 1.35, 1.75) * a2, SURF, CYAN, LIME, "CARD", "MIN", .9)
        card3d(ctx, 780, 930, 320, 200, 8, seg(t, 1.45, 1.9) * a2, CORAL, PINK, AMBER, "TOP RATE", "EXTRA $", 1.0)
        ring(ctx, 780, 930, 215, .85, seg(t, 1.7, 2.4) * a2, AMBER, LIME, 18)
        for i in range(4):
            uu = seg(t, 1.75 + i * .16, 2.15 + i * .16) * a2
            if uu > 0:
                x0, y0 = 220 + i * 34, 1180 + i * 24
                x1, y1 = 690, 990
                arrow3d(ctx, x0, y0, x1, y1, uu, AMBER, 10)
                coin3d(ctx, lerp(x0, x1, ease_io(uu)), lerp(y0, y1, ease_io(uu)) - 40, 38, 20, 14, uu, "#FFE066", AMBER, "$", .9)
        plate(ctx, 72, 1370, 936, 140, 34, AMBER, 4, seg(t, 1.45, 1.75) * a2)
        rtext(ctx, "EVERY EXTRA DOLLAR TO TOP CARD", CX, 1456, 44, WHITE, "sans", True, u=seg(t, 1.5, 1.85) * a2, max_w=860, track=.03)
    # beat C: 3-6 months expenses (local 4.5 - 8s)
    a3 = seg(t, 4.45, 4.85)
    if a3 > 0:
        plate(ctx, 72, 300, 936, 260, 40, LIME, 5, a3)
        rtext(ctx, "3–6 MONTHS", CX, 470, 150, LIME, "display", u=seg(t, 4.55, 4.95) * a3, max_w=860)
        rtext(ctx, "OF EXPENSES", CX, 522, 38, "#E8FFD0", "sans", True, u=seg(t, 4.65, 5.05) * a3, max_w=860, track=.10)
        cols = [VIOLET, RAISED, CYAN, GREEN, LIME, AMBER]
        for i in range(6):
            cx = 200 + (i % 3) * 290
            cy = 900 + (i // 3) * 250
            cube3d(ctx, cx, cy, 78, seg(t, 5.25 + i * .1, 5.65 + i * .1) * a3, cols[i], cols[(i + 2) % 6])
            text(ctx, str(i + 1), cx, cy + 24, 62, WHITE if i < 2 else INK, "display", align="center", a=clamp(seg(t, 5.45 + i * .1, 5.75 + i * .1)) * a3)
        plate(ctx, 72, 1370, 936, 140, 34, LIME, 4, seg(t, 4.55, 4.9) * a3)
        rtext(ctx, "AFTER HIGH-RATE DEBT IS GONE", CX, 1456, 46, WHITE, "sans", True, u=seg(t, 4.6, 5.0) * a3, max_w=860)


# ====================================================================== 11. safety first then 22.36% return
@film.scene(T[14].start, T[16].start, name="safety first then 22.36 percent", trans="cut", td=.12)
def s11(ctx, t, S):
    bg(ctx, t, "#07105A", "#006B5A", LIME, seed=11)
    top_pill(ctx, "THE ORDER", LIME, 1.0)
    plate(ctx, 72, 300, 936, 220, 40, LIME, 5)
    rtext(ctx, "SAFETY FIRST", CX, 450, 130, WHITE, "display", u=seg(t, .02, .35), max_w=860)
    shield3d(ctx, 300, 1040, 175, seg(t, .02, .4), LIME, CYAN)
    a2 = seg(t, .45, .9)
    if a2 > 0:
        coin3d(ctx, 760, 1040, 190, 190, 34, seg(t, .5, 1.05), "#FFE066", AMBER, "22%", 1.0)
        plate(ctx, 560, 735, 400, 110, 28, AMBER, 4, seg(t, .65, 1.0) * a2)
        rtext(ctx, "22.36% RETURN", 760, 805, 46, WHITE, "display", u=seg(t, .7, 1.05) * a2, max_w=360)
        plate(ctx, 72, 1400, 936, 130, 32, AMBER, 4, seg(t, .9, 1.25) * a2)
        rtext(ctx, "TAX-FREE · NO MARKET RISK", CX, 1482, 50, WHITE, "display", u=seg(t, .95, 1.35) * a2, max_w=860)


# ====================================================================== 12. the $1,000 rule finale
@film.scene(T[16].start, END, name="the 1000 dollar rule", trans="cut", td=.12)
def s12(ctx, t, S):
    bg(ctx, t, "#2A075E", "#07105A", LIME, seed=12)
    top_pill(ctx, "RECAP", LIME, 1.0)
    rtext(ctx, "THE $1,000 RULE", CX, 440, 150, WHITE, "display", u=seg(t, .05, .5), max_w=936)
    ring(ctx, CX, 1040, 350, .84, seg(t, .25, 1.2), CYAN, LIME, 22)
    coin3d(ctx, CX, 1040, 250, 250, 42, seg(t, .1, .65), "#FFE066", AMBER, "$1,000", 1.0)
    card3d(ctx, 210, 1260, 250, 158, -10, seg(t, .35, .85), CORAL, PINK, AMBER, "CARD", "PAID", .9)
    shield3d(ctx, 870, 1240, 115, seg(t, .45, .95), LIME, CYAN)
    vault3d(ctx, 870, 830, 90, seg(t, .55, 1.05), SURF, CYAN, LIME, t * .4)
    card3d(ctx, 210, 810, 230, 145, 8, seg(t, .6, 1.1), VIOLET, CYAN, LIME, "BUFFER", "$1,000", .9)
    plate(ctx, 72, 1430, 936, 120, 30, LIME, 4, seg(t, .7, 1.1))
    rtext(ctx, "BUFFER · TOP-RATE DEBT · 3–6 MONTHS", CX, 1508, 42, WHITE, "sans", True, u=seg(t, .75, 1.2), max_w=860, track=.03)


# ====================================================================== sound
film.voice("voice.mp3")
film.music_file("business_bed.wav", gain=1.25)

film.cue(.15, "whoosh", gain=.35)
film.cue(2.45, "swish", gain=.4)
film.cue(3.95, "ding", gain=.35)
film.cue(T[1].start - .02, "swish", gain=.35)
film.cue(T[1].start + 1.15, "data", dur=1.4, gain=.35)
film.cue(T[2].start - .02, "pop", gain=.4)
film.cue(T[2].start + .4, "ding", gain=.35)
film.cue(T[3].start - .02, "impact", weight=.55)
film.cue(T[4].start - .02, "swish", gain=.35)
film.cue(T[4].start + 1.5, "data", dur=1.4, gain=.35)
film.cue(T[5].start - .02, "pop", gain=.4)
film.cue(T[5].start + .45, "ding", gain=.35)
film.cue(T[6].start - .02, "swish", gain=.35)
film.cue(T[6].start + 2.25, "lock", gain=.35)
film.cue(T[7].start - .02, "whoosh", gain=.35)
film.cue(T[7].start + .35, "impact", weight=.5)
film.cue(T[8].start - .02, "swish", gain=.35)
film.cue(T[8].start + .85, "data", dur=1.3, gain=.35)
film.cue(T[8].start + 3.6, "pop", gain=.4)
film.cue(T[9].start - .02, "pop", gain=.4)
film.cue(T[9].start + 1.25, "data", dur=1.2, gain=.35)
film.cue(T[10].start - .02, "impact", weight=.55)
film.cue(T[11].start - .02, "pop", gain=.4)
film.cue(T[11].start + .55, "data", dur=1.6, gain=.35)
film.cue(T[11].start + 1.4, "chime", gain=.3)
film.cue(T[12].start - .02, "tick", gain=.35)
film.cue(T[13].start - .02, "swish", gain=.35)
film.cue(T[13].start + 1.2, "pop", gain=.4)
film.cue(T[14].start - .02, "lock", gain=.35)
film.cue(T[15].start - .02, "ding", gain=.35)
film.cue(T[16].start - .02, "whoosh", gain=.35)
film.cue(T[16].start + .9, "stamp", gain=.45)
film.cue(END - 1.0, "chime", gain=.3)

if __name__ == "__main__":
    film.run()
