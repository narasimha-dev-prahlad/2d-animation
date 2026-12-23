"""Sardi, Khansi aur Immunity — 9:16 Facebook 2D film (Hinglish on-screen, Hindi voiceover).
All-2D mix: documentary board, custom vector diagram, stickman clinic + home, water immunity beat,
pattern cards (mandala, segmented meters, pill chips, stat cards). No 3D, no engine edits.
Run:  .venv/bin/python film.py storyboard | stills 2,8,15 | all --out final.mp4
"""
import sys
from math import sin, cos, pi, radians
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import stick as st, stick_scenes as sc, board as bd, water as wt, astro as az
import techcm.core as C

HERE = Path(__file__).resolve().parent
T = Timing.load(HERE / "timing.json")
film = Film(preset="shorts", finish="golden_hour", fade_in=.4, fade_out=.7)
W_, H_ = C.W, C.H
END = T[-1].end + 1.6
FY = sc.FY()
SPLIT = T.at("virus aasani se") - .18

# palette
CREAM = "#FFF4E0"
GOLD = "#FFD166"
MINT = "#5ED3B4"
ICE = "#9FE3FF"
CORAL = "#FF6B5A"
INK = "#12202B"
DEEP = "#0E2433"


# ================================================================== shared 2D pattern helpers
def bg_fill(ctx, top="#0B2230", bot="#123B4A"):
    ctx.set_source(lin(0, 0, 0, H_, [(0, top), (1, bot)])); ctx.rectangle(0, 0, W_, H_); ctx.fill()


def pat_snow(ctx, t, n=40, c="#FFFFFF", a=.3, seed=5):
    r = rng(seed)
    for i in range(n):
        x0, sp, ph, rr = r.uniform(0, W_), r.uniform(40, 120), r.uniform(0, 6), r.uniform(2.2, 5.2)
        x = (x0 + 22 * sin(t * .8 + ph)) % W_
        y = (r.uniform(0, H_) + t * sp) % H_
        ell(ctx, x, y, rr, rr); fill(ctx, c, a * (.55 + .45 * sin(t * 1.4 + ph)) + .06)


def pat_dots(ctx, t, c="#9FE3FF", a=.10, gap=90, r0=3.0, seed=3):
    rows = int(H_ / gap) + 2; cols = int(W_ / gap) + 2
    for j in range(rows):
        for i in range(cols):
            x = i * gap + (gap * .5 if j % 2 else 0) + 10 * sin(t * .4 + j * .3)
            y = (j * gap + t * 9) % (H_ + gap)
            k = .55 + .45 * sin(t * 1.2 + i * .7 + j * .9)
            ell(ctx, x, y, r0, r0); fill(ctx, c, a * k)


def pat_waves(ctx, t, y0, y1, c="#9FE3FF", a=.14, rows=6, amp=16):
    for j in range(rows):
        yy = lerp(y0, y1, j / max(1, rows - 1))
        pts = [(x, yy + amp * sin(x * .011 + t * 1.1 + j * .8) + 6 * sin(x * .03 - t * .8 + j)) for x in range(-20, W_ + 40, 30)]
        poly(ctx, pts, False); stroke(ctx, c, 2.5, a * (.45 + .55 * (1 - j / max(1, rows))))


def pat_rings(ctx, cx, cy, r, t, c="#E8FCFF", a=.22, n=4):
    for i in range(n):
        rr = r * (i + 1) / n
        ctx.new_path(); ctx.arc(cx, cy, rr + 6 * sin(t * 1.5 + i), 0, TAU); stroke(ctx, c, 3, a * (1 - i / (n + 1)))


def pill_chip(ctx, s, cx, y, fs, bg, fg, u):
    if u <= .01:
        return
    h = int(fs * 1.95); tw = text_w(ctx, s, "cond", fs, bold=True); w = tw + 72
    k = max(.05, back_out(u))
    ctx.save(); ctx.translate(cx, y); ctx.scale(k, k)
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2); fill(ctx, bg, .95)
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2); stroke(ctx, fg, 4)
    text(ctx, s, 0, fs * .34, fs, fg, "cond", align="center", bold=True, max_w=W_ - 80)
    ctx.restore()


def card_pop(ctx, t, t0, x, y, w, h, title, sub, accent=GOLD, tsz=62, ssz=36):
    u = seg(t, t0, t0 + .45)
    if u <= 0:
        return
    k = max(.05, back_out(u))
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    rrect(ctx, -w / 2, -h / 2, w, h, 26); fill(ctx, DEEP, .94)
    rrect(ctx, -w / 2, -h / 2, w, h, 26); stroke(ctx, accent, 5)
    text(ctx, title, 0, 6, tsz, "#FFFFFF", "display", align="center", max_w=w - 44)
    text(ctx, sub, 0, 8 + tsz * .72, ssz, accent, "sans", align="center", bold=True, max_w=w - 44)
    ctx.restore()


def seg_meter(ctx, x, y, w, score, t, u, color=MINT, h=26):
    if u <= .01:
        return
    n = 10; gap = 10; bw = (w - gap * (n - 1)) / n; on = int(round(score / 10))
    for i in range(n):
        uu = seg(t, .05 + i * .045, .35 + i * .045)
        xx = x + i * (bw + gap)
        rrect(ctx, xx, y, bw, h, 8)
        fill(ctx, color if i < on else "#FFFFFF", (.95 * uu if i < on else .13 * uu))
        if i < on:
            rrect(ctx, xx, y, bw, h, 8); stroke(ctx, "#FFFFFF", 2, .4 * uu)


def virus(ctx, x, y, r, t, seed=0, c="#7CFF9B", a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * .8 + seed)
    ctx.new_path(); ctx.arc(0, 0, r, 0, TAU); fill(ctx, c, .92 * a); stroke(ctx, "#0E2433", max(3, r * .14), a)
    for i in range(8):
        ang = i * TAU / 8
        ctx.move_to(cos(ang) * r * .92, sin(ang) * r * .92); ctx.line_to(cos(ang) * r * 1.14, sin(ang) * r * 1.14); stroke(ctx, c, max(4, r * .2), a)
        ell(ctx, cos(ang) * r * 1.32, sin(ang) * r * 1.32, r * .22, r * .22); fill(ctx, c, .95 * a)
    for dx in (-r * .32, r * .32):
        ell(ctx, dx, -r * .08, r * .13, r * .16); fill(ctx, "#0E2433", .85 * a)
    ctx.restore()


def qbez(p0, p1, p2, u):
    a = (1 - u) ** 2; b = 2 * (1 - u) * u; c = u * u
    return (a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1])


# ================================================================== 2D doctor rig
DOC = dict(head="#F3E3C8", top="#F7FAFC", legs="#26364D", hair="short", haircol="#2A2A2A", eye="#1A1622")


def doctor(ctx, x, y, s, t, face=1, mood="happy", hands=None, look=(0, 0), sit=False, talk=False, rim="#FFD9A0", rim_side=1):
    P = st.person(ctx, x, y, s, t, DOC, face, mood, hands=hands, look=look, sit=sit, talk=talk, rim=rim, rim_side=rim_side)
    hx, hy = P["head"]; col = "#26364D"
    ctx.save(); ctx.set_line_cap(1)
    # stethoscope loop
    ctx.new_path()
    ctx.move_to(hx - 26 * s, hy + 44 * s)
    ctx.curve_to(hx - 34 * s, hy + 92 * s, hx - 8 * s, hy + 112 * s, hx + 4 * s, hy + 118 * s)
    ctx.curve_to(hx + 16 * s, hy + 112 * s, hx + 34 * s, hy + 92 * s, hx + 26 * s, hy + 44 * s)
    stroke(ctx, col, max(3, 5.5 * s), .95)
    ell(ctx, hx - 26 * s, hy + 44 * s, 6 * s, 6 * s); fill(ctx, col)
    ell(ctx, hx + 26 * s, hy + 44 * s, 6 * s, 6 * s); fill(ctx, col)
    ell(ctx, hx + 4 * s, hy + 124 * s, 11 * s, 11 * s); fill(ctx, ICE); stroke(ctx, col, max(2, 3 * s))
    # coat lapels
    ctx.move_to(hx - 2 * s, hy + 50 * s); ctx.line_to(hx - 22 * s, hy + 96 * s); stroke(ctx, "#C7D4E0", max(2, 3.5 * s), .95)
    ctx.move_to(hx + 2 * s, hy + 50 * s); ctx.line_to(hx + 22 * s, hy + 96 * s); stroke(ctx, "#C7D4E0", max(2, 3.5 * s), .95)
    # ID badge
    rrect(ctx, hx + 24 * s, hy + 70 * s, 26 * s, 34 * s, 5 * s); fill(ctx, ICE); stroke(ctx, col, max(2, 2.5 * s))
    ctx.restore()
    return P


def cough_puffs(ctx, x, y, t, face=-1, c="#E8F6FF", a=.55):
    for i in range(4):
        ph = (t * 1.35 + i * .27) % 1.0
        px = x + face * (20 + 150 * ph + i * 8)
        py = y + 30 * ph - 46 * ph * ph + i * 10 * sin(ph * 5 + i)
        rr = 10 + 26 * ph
        ell(ctx, px, py, rr, rr); fill(ctx, c, a * (1 - ph))


def homeo_bottle(ctx, cx, cy, s, t, u=1.0):
    if u <= .01:
        return
    k = max(.05, back_out(u))
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s * k, s * k)
    ctx.set_source(rad(0, 0, 40, 360, [(0, GOLD, .35), (1, GOLD, 0)])); ctx.new_path(); ctx.arc(0, 0, 360, 0, TAU); ctx.fill()
    rrect(ctx, -130, -110, 260, 330, 36); fill(ctx, "#C97A2B"); stroke(ctx, "#1A1622", 8)
    rrect(ctx, -112, -92, 28, 250, 14); fill(ctx, "#FFFFFF", .22)
    rrect(ctx, -128, 110, 256, 90, 28); fill(ctx, "#8F4E14", .45)
    rrect(ctx, -58, -200, 116, 96, 14); fill(ctx, "#D18A3A"); stroke(ctx, "#1A1622", 8)
    rrect(ctx, -74, -258, 148, 66, 20); fill(ctx, "#F4F1E8"); stroke(ctx, "#1A1622", 8)
    for i in range(4):
        xx = -50 + i * 33; ctx.move_to(xx, -246); ctx.line_to(xx, -204); stroke(ctx, "#C7D4E0", 4, .8)
    rrect(ctx, -98, -46, 196, 170, 18); fill(ctx, "#FFF6E0"); stroke(ctx, "#1A1622", 6)
    text(ctx, "HOMEOPATHY", 0, 4, 30, "#1A1622", "cond", align="center", bold=True, max_w=170, track=.04)
    text(ctx, "GLOBULES", 0, 44, 24, "#A67414", "mono", align="center", bold=True, max_w=170)
    ctx.new_path(); ctx.move_to(0, 96); ctx.curve_to(-34, 70, -22, 44, 0, 64); ctx.curve_to(22, 44, 34, 70, 0, 96); fill(ctx, CORAL)
    for i in range(6):
        gx = -72 + i * 29 + 4 * sin(t * 2.2 + i); gy = 88 + 6 * sin(t * 1.8 + i * 1.7)
        ell(ctx, gx, gy, 11, 11); fill(ctx, "#FFFDF5"); stroke(ctx, "#1A1622", 3)
    for i in range(7):
        ph = (t * 1.1 + i * .19) % 1.0; bx = -150 + i * 50 + 10 * sin(t * 1.5 + i)
        by = 268 - 110 * abs(sin(ph * pi))
        ell(ctx, bx, by, 13, 13); fill(ctx, "#FFFDF5", .95); stroke(ctx, "#1A1622", 3.5)
    ctx.move_to(-172, 286); ctx.line_to(172, 286); stroke(ctx, GOLD, 4, .7)
    ctx.restore()


def icon(ctx, kind, cx, cy, r, c):
    ctx.save(); ctx.translate(cx, cy)
    if kind == "moon":
        ctx.new_path(); ctx.arc(0, 0, r * .72, radians(60), radians(300)); ctx.arc_negative(r * .35, -r * .05, r * .62, radians(255), radians(105)); ctx.close_path()
        fill(ctx, c, .95)
        ell(ctx, r * .55, -r * .55, r * .1, r * .1); fill(ctx, c, .9)
    elif kind == "drop":
        ctx.new_path(); ctx.move_to(0, -r); ctx.curve_to(r * .85, -r * .15, r * .85, r * .62, 0, r); ctx.curve_to(-r * .85, r * .62, -r * .85, -r * .15, 0, -r); fill(ctx, c, .95)
        ell(ctx, -r * .22, r * .2, r * .12, r * .2); fill(ctx, "#FFFFFF", .55)
    else:
        ctx.new_path(); ctx.arc(0, r * .05, r * .75, 0, pi); ctx.close_path(); fill(ctx, c, .95)
        ctx.new_path(); ctx.arc(0, r * .05, r * .75, pi, TAU); stroke(ctx, c, 6)
        ell(ctx, -r * .25, -r * .22, r * .22, r * .16); fill(ctx, CREAM, .9)
        ell(ctx, r * .25, -r * .14, r * .22, r * .16); fill(ctx, CREAM, .9)
    ctx.restore()


def pillar_card(ctx, cx, cy, w, h, t, t0, kind, label, value, score, accent):
    u = seg(t, t0, t0 + .45)
    if u <= 0:
        return
    k = max(.05, back_out(u))
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    rrect(ctx, -w / 2, -h / 2, w, h, 30); fill(ctx, "#0E2A38", .93)
    rrect(ctx, -w / 2, -h / 2, w, h, 30); stroke(ctx, accent, 5)
    ix = -w / 2 + 130
    ell(ctx, ix, 0, 84, 84); fill(ctx, accent, .18); stroke(ctx, accent, 5)
    icon(ctx, kind, ix, 0, 44, accent)
    text(ctx, label, -w / 2 + 250, -18, 56, CREAM, "cond", bold=True, max_w=w - 320)
    text(ctx, value, -w / 2 + 250, 52, 48, accent, "display", bold=True, max_w=w - 320)
    seg_meter(ctx, -w / 2 + 250, h / 2 - 64, w - 310, score, t, seg(t, t0 + .2, t0 + .7), accent)
    ctx.restore()


# ================================================================== documentary board world
B = bd.Board("slate_teal")

c1 = B.card("news", 2500, 900, 760, rot=-1.5, t0=.25, date="WINTER SEASON", headline="Sardi + Khansi", lines=["Har ghar ki kahani."], h=560, size=42)
c2 = B.card("doc", 2500, 1720, 760, rot=2, t0=T[1].start + .15, title="3 COMMON SIGNS", date="WINTER", lines=["Khansi", "Band naak", "Bukhar"], size=44)
B.string(c1, c2, t0=T[1].start + .2, ua=(0, .46), ub=(0, -.46))
B.circle(c2, 0, t0=T.at("khansi", 1) - .05)
B.circle(c2, 1, t0=T.at("band naak") - .05)
B.circle(c2, 2, t0=T.at("bukhar") - .05)
B.stamp(c1, "HAR GHAR", t0=T.at("har ghar") - .05, angle=-10, size=88, u=(-.05, .30))

c3 = B.card("doc", 2500, 2950, 780, rot=-1.5, t0=T[10].start + .15, title="4 RED FLAGS", date="DOCTOR KO DIKHAO", lines=["3+ din se bukhar", "Saans phoolna", "Seene mein dard", "Khoon aana"], size=46)
B.circle(c3, 0, t0=T.at("teen din") - .05)
B.circle(c3, 1, t0=T.at("saans phoolna") - .05)
B.circle(c3, 2, t0=T.at("seene mein dard") - .05)
B.circle(c3, 3, t0=T.at("khoon") - .05)
B.stamp(c3, "CAUTION", t0=T[10].start + .55, angle=-9, size=86, u=(.34, .30))

c4 = B.card("news", 3480, 3500, 760, rot=1.5, t0=T[14].start + .15, date="DISCLAIMER", headline="Sirf Jankari", lines=["Yeh video salah nahi.", "Dawa se pehle doctor se milein."], h=560, size=38)
B.stamp(c4, "JANKARI ONLY", t0=T[14].start + 1.05, angle=-8, size=54, u=(.28, -.33))

cam1 = B.cam([(0, 2500, 900, 1.32, 0), (2.2, 2500, 960, 1.30, 0), (2.9, 2500, 1370, 1.18, 0, "io"), (T[2].start, 2500, 1410, 1.16, 0)])
cam9 = B.cam([(T[10].start, 2500, 2860, 1.32, 0), (T[10].start + 1.0, 2500, 2910, 1.28, 0), (T[11].start, 2500, 2950, 1.24, 0)])
cam12 = B.cam([(T[14].start, 3480, 3450, 1.34, 0), (T[14].start + 1.1, 3480, 3500, 1.28, 0, "io"), (END, 3480, 3515, 1.26, 0)])


@film.scene(0, T[2].start, name="board: winter hook", trans="fade", td=.5)
def s1(ctx, t, S):
    B.draw(ctx, S.T, cam1)
    ctx.identity_matrix()
    pat_snow(ctx, S.T, 34, "#FFFFFF", .28, seed=9)


# ================================================================== slides 2-3: nose / cilia diagram
@film.scene(T[2].start, SPLIT, name="diagram: thand slows cilia", trans="whip", td=.45)
def s2(ctx, t, S):
    bg_fill(ctx, "#0A2130", "#123F50")
    pat_dots(ctx, t, ICE, .09, gap=92)
    pat_snow(ctx, t, 26, "#FFFFFF", .28, seed=4)
    pill_chip(ctx, "THAND", 540, 190, 46, DEEP, ICE, seg(t, .0, .3))
    text(ctx, "NAAK KE BAAL SUST", 540, 330, 68, CREAM, "cond", align="center", bold=True, max_w=980, track=.04, a=seg(t, .05, .35))

    # stylised side profile (nose drawn behind head, then head over it)
    nose = [(600, 760), (800, 872), (720, 930), (650, 968), (600, 900)]
    blob(ctx, nose, 8); fill(ctx, "#F2D3AE"); stroke(ctx, "#1A1622", 9)
    ell(ctx, 400, 900, 250, 250); fill(ctx, "#F2D3AE"); stroke(ctx, "#1A1622", 9)
    ell(ctx, 240, 940, 44, 56); fill(ctx, "#F2D3AE"); stroke(ctx, "#1A1622", 8)
    ell(ctx, 240, 940, 20, 28); fill(ctx, "#E3B68E", .8)
    # eye
    ell(ctx, 520, 810, 16, 20); fill(ctx, "#1A1622")
    # nostril
    ell(ctx, 712, 884, 26, 16); fill(ctx, "#3A1414"); stroke(ctx, "#1A1622", 5)

    # nasal passage tube
    P0, P1, P2 = (700, 898), (580, 940), (440, 1002)
    tube = [qbez(P0, P1, P2, k / 16) for k in range(17)]
    poly(ctx, tube, False); stroke(ctx, "#1A1622", 74)
    poly(ctx, tube, False); stroke(ctx, "#A6534E", 58)
    poly(ctx, tube, False); stroke(ctx, "#7E3A3A", 20, .55)

    # cilia along both walls, slowing down
    u = seg(t, .3, 2.6)
    amp = lerp(1.0, .16, ease_io(u)); speed = lerp(5.2, 1.4, ease_io(u))
    for i in range(10):
        q = (i + .5) / 10
        pt = qbez(P0, P1, P2, q); nx = qbez(P0, P1, P2, q + .01)
        dx, dy = nx[0] - pt[0], nx[1] - pt[1]; L = math.hypot(dx, dy) or 1
        tx_, ty_ = dx / L, dy / L; nxn, nyn = -ty_, tx_  # normal
        if nyn > 0:
            nxn, nyn = -nxn, -nyn
        for side in (1, -1):
            bx = pt[0] + nxn * 27 * side; by = pt[1] + nyn * 27 * side
            ang = .6 * sin(t * speed + i * .8 + (0 if side > 0 else 1.4)) * amp
            # inward direction = -normal*side, rotated by ang
            ix_, iy_ = -nxn * side, -nyn * side
            vx = ix_ * cos(ang) - iy_ * sin(ang); vy = ix_ * sin(ang) + iy_ * cos(ang)
            ctx.move_to(bx, by); ctx.line_to(bx + vx * 26, by + vy * 26)
            stroke(ctx, "#FFE8B0", 5, .95)

    # cold wind streams from the right
    for i in range(3):
        yy = 760 + i * 92
        pts = [(1070 - k * 70, yy + 26 * sin(k * .8 + t * 2 + i)) for k in range(5)]
        poly(ctx, pts, False); stroke(ctx, ICE, 5, .5)

    # cilia activity meter
    pct = lerp(85, 18, ease_io(seg(t, .45, 2.5)))
    text(ctx, "CILIA ACTIVITY", 130, 1480, 44, CREAM, "cond", bold=True, track=.06, max_w=600)
    text(ctx, f"{int(round(pct))}%", 950, 1480, 46, ICE, "mono", align="right", bold=True)
    seg_meter(ctx, 130, 1520, 820, pct, t, seg(t, .3, 2.2), ICE, 30)
    pill_chip(ctx, "VIRUS KA GATE", 540, 1660, 40, DEEP, CORAL, seg(t, 1.4, 1.8))


@film.scene(SPLIT, T[3].start, name="diagram: virus enters", trans="push", td=.45)
def s3(ctx, t, S):
    bg_fill(ctx, "#0A2130", "#17384A")
    pat_dots(ctx, t, MINT, .08, gap=92)
    pat_rings(ctx, 300, 1030, 360, t, CORAL, .22, 4)
    pill_chip(ctx, "THAND = KHULI INVITE", 540, 190, 42, DEEP, CORAL, seg(t, .0, .3))
    text(ctx, "VIRUS ANDAR", 540, 340, 104, CREAM, "display", align="center", bold=True, max_w=980, a=seg(t, .05, .35), shadow=("#000000", 0, 5, .5))

    # big nostril opening (left)
    ell(ctx, 290, 1040, 112, 142); fill(ctx, "#2A0F14"); stroke(ctx, CORAL, 9)
    ell(ctx, 290, 1040, 74, 102); fill(ctx, "#150709")
    for i in range(9):
        q = i / 8
        ang = radians(200 + q * 140)
        bx, by = 290 + cos(ang) * 104, 1040 + sin(ang) * 134
        ctx.move_to(bx, by); ctx.line_to(bx + cos(ang) * 26 * sin(t * 3 + i), by + sin(ang) * 26 * sin(t * 3 + i))
        stroke(ctx, "#FFE8B0", 5, .8)

    # streaming viruses along a curve into the nostril
    P0, P1, P2 = (1010, 830), (740, 850), (360, 1010)
    pts = [qbez(P0, P1, P2, k / 20) for k in range(21)]
    dashes(ctx, pts, MINT, 5, seg(t, .1, .7), (24, 18), .6)
    arrow(ctx, [qbez(P0, P1, P2, k / 10) for k in range(3, 9)], CORAL, 12, seg(t, .15, .75), 3.2, .9)
    for i in range(8):
        uu = ((t * .34 + i / 8) % 1.0)
        px, py = qbez(P0, P1, P2, uu)
        r = 44 - 14 * uu
        virus(ctx, px, py, r, t, seed=i, c="#7CFF9B" if i % 2 else "#FF8A7A", a=.95)

    # stat cards bottom
    card_pop(ctx, t, .25, 300, 1540, 400, 190, "NAK", "PEHLA GATE", ICE, 84, 32)
    card_pop(ctx, t, .55, 780, 1540, 400, 190, "1000s", "VIRUS PARTICLES", CORAL, 72, 32)


# ================================================================== stickman clinic world (slides 4 + 10)
def clinic_world(ctx, Tf):
    ctx.rectangle(-600, -600, 3400, 2400); fill(ctx, "#234454")
    ctx.rectangle(-600, FY, 3400, 1000); fill(ctx, "#1B3444")
    st.room(ctx, Tf, night=False, wall="#2C5566", floor_y=FY, window=True, window_y=380)
    st.lamp(ctx, 60, FY, True, 330)
    sc.plant(ctx, 990, FY, .9)
    st.table(ctx, 560, FY, 430, 150)
    # small homeopathy bottle on the desk
    rrect(ctx, 505, FY - 246, 44, 70, 10); fill(ctx, "#C97A2B"); stroke(ctx, "#1A1622", 4)
    rrect(ctx, 516, FY - 278, 22, 36, 6); fill(ctx, "#F4F1E8"); stroke(ctx, "#1A1622", 4)
    rrect(ctx, 510, FY - 220, 34, 30, 4); fill(ctx, "#FFF6E0")
    # doctor (left) and coughing patient (right)
    urgent = Tf >= T[11].start
    doctor(ctx, 290, FY, 1.12, Tf, face=1, mood="worried" if urgent else "happy",
           hands=dict(r="wave" if urgent else "point"), look=(.25, -.1), talk=not urgent, rim="#FFD9A0")
    P = st.person(ctx, 810, FY, 1.12, Tf, "woman", -1, st.mood_at("worried", "tired", .5 + .5 * sin(Tf * 1.2)),
                  hands=dict(r="cover"), look=(-.2, .1), rim="#FFD9A0", rim_side=-1)
    cough_puffs(ctx, P["head"][0] - 24, P["head"][1] + 24, Tf, face=-1, c="#E8F6FF", a=.55)


def ov_clinic4(ctx, Tf):
    if Tf < T[4].start:
        card_pop(ctx, Tf, T[3].start + .15, 540, 300, 900, 210, "GARM KAMRA", "VIRUS GHANTON ZINDA", ICE, 64, 36)
    else:
        card_pop(ctx, Tf, T[4].start + .02, 540, 300, 900, 210, "INFECTION", "BAAR BAAR GHOOMTA HAI", CORAL, 64, 36)


def stick_scene(t0, t1, keys, name, overlay=None, trans="cut", world=clinic_world):
    cam = Cam([(k[0] - t0,) + tuple(k[1:]) for k in keys], hand=3)

    @film.scene(t0, t1, name=name, trans=trans, td=.5)
    def s(ctx, t, S):
        cam.apply(ctx, t)
        world(ctx, S.T)
        ctx.identity_matrix()
        if overlay:
            overlay(ctx, S.T)


stick_scene(T[3].start, T[5].start, [(T[3].start, 520, 1180, 1.30, 0), (T[5].start, 540, 1200, 1.42, 0, "io")], "stickman: garm kamra clinic", ov_clinic4, "whip")


# ================================================================== slide 5: water immunity hero
@film.scene(T[5].start, T[6].start, name="water: immunity hero", trans="whip", td=.4)
def s5(ctx, t, S):
    wt.ocean(ctx, t, 0, "tropical")
    wt.particles(ctx, t, 60, seed=4, a=.35)
    wt.seabed(ctx, t, 1780, "reef")
    pat_rings(ctx, 540, 980, 430, t, "#E8FCFF", .22, 4)
    u = seg(t, .05, .5); k = max(.05, back_out(u))
    glow(ctx, 540, 980, 380, MINT, .35)
    ctx.save(); ctx.translate(540, 980); ctx.scale(k, k)
    ell(ctx, 0, 0, 190, 190); fill(ctx, "#FFF1D6"); stroke(ctx, "#1A1622", 9)
    # shield emblem
    ctx.new_path(); ctx.move_to(0, 92); ctx.line_to(-72, 62); ctx.line_to(-72, -6)
    ctx.curve_to(-72, -54, -34, -78, 0, -92); ctx.curve_to(34, -78, 72, -54, 72, -6)
    ctx.line_to(72, 62); ctx.close_path()
    fill(ctx, MINT, .95); stroke(ctx, "#1A1622", 7)
    ctx.new_path(); ctx.move_to(-30, 2); ctx.line_to(-6, 26); ctx.line_to(36, -22)
    stroke(ctx, "#FFFFFF", 12); ctx.set_line_cap(1); ctx.stroke(); ctx.set_line_cap(0)
    # face
    ell(ctx, -62, -70, 16, 20); fill(ctx, "#1A1622"); ell(ctx, 62, -70, 16, 20); fill(ctx, "#1A1622")
    ell(ctx, -68, -78, 5, 6); fill(ctx, "#FFFFFF", .9); ell(ctx, 56, -78, 5, 6); fill(ctx, "#FFFFFF", .9)
    ctx.new_path(); ctx.arc(0, -46, 40, .2, pi - .2); stroke(ctx, "#1A1622", 8); ctx.stroke()
    ctx.restore()
    for i, (vx, vy, ph) in enumerate([(230, 690, 0), (860, 760, .4), (200, 1290, .7), (880, 1310, .2)]):
        b = .5 + .5 * sin(t * 3 + ph)
        virus(ctx, vx + 14 * sin(t * 2 + i), vy + 14 * cos(t * 1.7 + i), 34, t, seed=i, c="#FF8A7A", a=.9)
        ctx.new_path(); ctx.arc(vx, vy, 60 + 30 * b, 0, TAU); stroke(ctx, "#E8FCFF", 4, .25 * (1 - b))
    pill_chip(ctx, "ASLI HERO", 540, 300, 46, DEEP, MINT, seg(t, .02, .3))
    text(ctx, "IMMUNITY", 540, 480, 142, "#FFFFFF", "display", align="center", bold=True, max_w=980, a=seg(t, .05, .35), shadow=("#042C3D", 0, 6, .6))
    pill_chip(ctx, "BODY KI SURAKSHA", 540, 1480, 44, DEEP, GOLD, seg(t, .2, .55))
    wt.bubbles(ctx, 540, 1620, t, t0=.05, n=14, seed=3, rise=190, spread=220)


# ================================================================== slide 6: 3 immunity pillars
@film.scene(T[6].start, T[7].start, name="patterns: 3 immunity pillars", trans="wipe", td=.5)
def s6(ctx, t, S):
    bg_fill(ctx, "#0B2230", "#124556")
    pat_dots(ctx, t, ICE, .09, gap=90)
    pat_waves(ctx, t, 1300, 1850, MINT, .12, 5)
    pill_chip(ctx, "IMMUNITY", 540, 190, 44, DEEP, MINT, seg(t, .0, .3))
    text(ctx, "3 MAZBOOT PILLARS", 540, 330, 84, CREAM, "display", align="center", bold=True, max_w=980, a=seg(t, .05, .35))
    ta = max(.8, T.at("neend") - T[6].start - 1.5)
    tb = max(ta + .5, T.at("paani") - T[6].start - 1.1)
    tc = max(tb + .5, T.at("protein") - T[6].start - 1.0)
    pillar_card(ctx, 540, 570, 920, 300, t, ta, "moon", "NEEND", "7-8 GHANTE", 80, ICE)
    pillar_card(ctx, 540, 915, 920, 300, t, tb, "drop", "PAANI", "8-10 GLASS", 75, MINT)
    pillar_card(ctx, 540, 1260, 920, 300, t, tc, "protein", "PROTEIN", "DAL, EGG, PANEER", 70, GOLD)
    pill_chip(ctx, "HAR DIN KA ROUTINE", 540, 1560, 42, DEEP, CORAL, seg(t, tc + .35, tc + .7))


# ================================================================== slide 7: homeopathy whole person
@film.scene(T[7].start, T[8].start, name="patterns: homeopathy whole person", trans="fade", td=.5)
def s7(ctx, t, S):
    bg_fill(ctx, "#101A38", "#0C2E3A")
    az.yantra_bg(ctx, 540, 1030, 640, t, a=.20, color=GOLD)
    pat_dots(ctx, t, GOLD, .08, gap=92, r0=2.6)
    pill_chip(ctx, "HOMEOPATHY", 540, 190, 46, DEEP, GOLD, seg(t, .0, .3))
    u_whole = seg(t, T.at("poora vyakti") - T[7].start - .15, T.at("poora vyakti") - T[7].start + .25)
    text(ctx, "SIRF SYMPTOM NAHI", 540, 325, 66, CREAM, "cond", align="center", bold=True, max_w=960, track=.04, a=seg(t, .15, .5) * (1 - u_whole))
    if u_whole > .01:
        k = max(.05, back_out(u_whole))
        ctx.save(); ctx.translate(540, 330); ctx.scale(k, k)
        text(ctx, "POORA VYAKTI", 0, 0, 96, GOLD, "display", align="center", bold=True, max_w=960)
        ctx.restore()
    homeo_bottle(ctx, 540, 1030, 1.0, t, seg(t, .15, .6))
    tn = T.at("nature") - T[7].start - .12
    th = T.at("habits") - T[7].start - .12
    tk = T.at("kamzori") - T[7].start - .12
    pill_chip(ctx, "NATURE", 225, 1510, 42, "#123B4A", ICE, seg(t, tn, tn + .3))
    pill_chip(ctx, "HABITS", 540, 1510, 42, "#123B4A", MINT, seg(t, th, th + .3))
    pill_chip(ctx, "KAMZORI", 850, 1510, 42, "#123B4A", "#FF9B7A", seg(t, tk, tk + .3))
    text(ctx, "VYAKTI KE HISAAAB SE", 540, 1690, 44, CREAM, "cond", align="center", bold=True, a=seg(t, 1.0, 1.4), track=.08, max_w=960)


# ================================================================== slide 8: home comfort stickman
def home_world(ctx, Tf):
    sc.draw("living_room", ctx, Tf, night=False)
    bx, by = 640, FY - 118
    ctx.new_path(); ctx.arc(bx, by, 62, 0, pi); ctx.close_path(); fill(ctx, "#F4F1E8"); stroke(ctx, "#1A1622", 6)
    for i in range(3):
        ph = (Tf * .8 + i * .33) % 1.0
        yy = by - 24 - 90 * ph; xx = bx + 16 * sin(Tf * 2 + i * 1.7)
        ell(ctx, xx, yy, 10 + 16 * ph, 8 + 12 * ph); fill(ctx, "#FFFFFF", .35 * (1 - ph))
    mood = st.mood_at("tired", "happy", seg(Tf, T[9].start, T[9].start + .7))
    st.person(ctx, 380, FY, 1.12, Tf, "hero", 1, mood, hands=dict(r="hold_up"), look=(.3, -.05), sit=True,
              hold=lambda c, hx, hy: st.cup(c, hx, hy, Tf), rim="#FFD9A0")


def ov_home8(ctx, Tf):
    pill_chip(ctx, "GARAM PAANI", 240, 270, 38, DEEP, ICE, seg(Tf, T[8].start + .35, T[8].start + .65))
    ts = T.at("steam") - .1
    pill_chip(ctx, "STEAM", 540, 270, 38, DEEP, MINT, seg(Tf, ts, ts + .3))
    ta = T.at("aaram") - .1
    pill_chip(ctx, "AARAM", 830, 270, 38, DEEP, GOLD, seg(Tf, ta, ta + .3))
    card_pop(ctx, Tf, T[9].start + .05, 540, 1480, 920, 200, "DAWA", "DOCTOR KI SALAH SE", GOLD, 60, 36)


stick_scene(T[8].start, T[10].start, [(T[8].start, 500, 1220, 1.30, 0), (T[10].start, 520, 1250, 1.44, 0, "io")], "stickman: home comfort", ov_home8, "fade", world=home_world)


# ================================================================== slide 9: board red flags
@film.scene(T[10].start, T[11].start, name="board: 4 red flags", trans="whip", td=.5)
def s9(ctx, t, S):
    B.draw(ctx, S.T, cam9)


# ================================================================== slide 10: urgent doctor close-up
def ov_urgent(ctx, Tf):
    card_pop(ctx, Tf, T[11].start + .1, 540, 330, 920, 230, "TURANT", "DOCTOR SE MILO", CORAL, 76, 42)


stick_scene(T[11].start, T[12].start, [(T[11].start, 320, 1210, 1.72, 0), (T[12].start, 330, 1225, 1.86, 0, "io")], "stickman: turant doctor", ov_urgent, "push")


# ================================================================== slide 11: follow CTA
@film.scene(T[12].start, T[14].start, name="cta: follow doctor", trans="zoom", td=.5)
def s11(ctx, t, S):
    bg_fill(ctx, "#0B2230", "#123B4A")
    az.yantra_bg(ctx, 540, 760, 520, t, a=.16, color=GOLD)
    pat_dots(ctx, t, GOLD, .09, gap=90, r0=2.6)
    u = seg(t, .0, .4); k = max(.05, back_out(u))
    ctx.save(); ctx.translate(540, 760); ctx.scale(k, k)
    ctx.new_path(); ctx.arc(0, 0, 250, 0, TAU); fill(ctx, "#FFE9C4")
    ctx.save(); ctx.new_path(); ctx.arc(0, 0, 250, 0, TAU); ctx.clip()
    doctor(ctx, 0, 345, 1.62, S.T, face=1, mood="happy", hands=dict(r="wave"), look=(.1, -.05), rim="#FFD9A0")
    ctx.restore()
    ctx.new_path(); ctx.arc(0, 0, 250, 0, TAU); stroke(ctx, GOLD, 10)
    ctx.restore()
    pill_chip(ctx, "HOMEOPATHY | HEALTH TIPS", 540, 1120, 40, DEEP, ICE, seg(t, .15, .45))
    text(ctx, "FOLLOW KARO", 540, 1230, 62, CREAM, "cond", align="center", bold=True, max_w=960, a=seg(t, .2, .5), track=.08)
    text(ctx, "DR. S MAHA PATRA", 540, 1360, 96, GOLD, "display", align="center", bold=True, max_w=980, a=seg(t, .25, .6), shadow=("#000000", 0, 5, .5))
    ub = seg(t, .45, .8); kb = max(.05, back_out(ub))
    ctx.save(); ctx.translate(540, 1540); ctx.scale(kb, kb)
    rrect(ctx, -210, -62, 420, 124, 62); fill(ctx, CORAL); stroke(ctx, "#FFFFFF", 5)
    text(ctx, "+ FOLLOW", 0, 22, 62, "#FFFFFF", "display", align="center", bold=True, max_w=380)
    ctx.restore()


# ================================================================== slide 12: disclaimer board
@film.scene(T[14].start, END, name="board: disclaimer", trans="fade", td=.6)
def s12(ctx, t, S):
    B.draw(ctx, S.T, cam12)
    ctx.identity_matrix()
    pat_snow(ctx, S.T, 26, "#FFFFFF", .22, seed=11)


# ================================================================== sound
film.voice("voice.mp3")
film.bed("wind", 0, T[2].start, .45)
film.bed("room", T[3].start, T[5].start, .55)
film.bed("underwater", T[5].start, T[6].start, .55)
film.bed("room", T[6].start, T[7].start, .35)
film.bed("warm", T[7].start, T[8].start, .28)
film.bed("room", T[8].start, T[10].start, .5)
film.bed("drone", T[10].start, T[11].start, .42)
film.bed("room", T[11].start, T[12].start, .5)
film.bed("warm", T[12].start, END, .28)

for tt in (T[2].start, SPLIT, T[3].start, T[5].start, T[6].start, T[7].start, T[8].start, T[10].start, T[11].start, T[12].start, T[14].start):
    film.cue(tt - .04, "whoosh", gain=.42)
film.cue(T.at("har ghar") - .05, "stamp", gain=.55)
film.cue(T.at("khansi", 1) - .04, "scratch", dur=.4, gain=.4)
film.cue(T.at("band naak") - .04, "scratch", dur=.4, gain=.4)
film.cue(T.at("bukhar") - .04, "scratch", dur=.4, gain=.4)
film.cue(T[5].start + .05, "bubbles", gain=.45)
film.cue(T[6].start + .6, "pop", gain=.4)
film.cue(T.at("neend") - .9, "pop", gain=.35)
film.cue(T.at("paani") - .45, "pop", gain=.35)
film.cue(T.at("protein") - .4, "pop", gain=.35)
film.cue(T[7].start + .3, "chime", gain=.35)
film.cue(T.at("nature") - .05, "ding", gain=.3)
film.cue(T.at("habits") - .05, "ding", gain=.3)
film.cue(T.at("kamzori") - .05, "ding", gain=.3)
film.cue(T[8].start + .4, "pop", gain=.35)
film.cue(T.at("steam") - .05, "whoosh", dur=.3, gain=.3)
film.cue(T[9].start + .05, "ding", gain=.35)
film.cue(T[10].start + .55, "stamp", gain=.55)
film.cue(T[11].start + .1, "impact", weight=.6)
film.cue(T[12].start + .5, "pop", gain=.4)
film.cue(T[14].start + 1.05, "ding", gain=.35)

if __name__ == "__main__":
    film.run()
