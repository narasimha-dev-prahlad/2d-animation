"""Sardi, Khansi aur Immunity — v2, 9:16 Facebook 2D film with a custom female 2D doctor.
Hinglish on-screen text, Hindi female voiceover. All 2D, no 3D, no engine edits.
Run:  ../.venv/bin/python film.py storyboard | stills 2,9,16 | all --out final.mp4
"""
import sys, math
from math import sin, cos, pi, radians
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *
from techcm import stick as st, stick_scenes as sc, board as bd, water as wt, astro as az
import techcm.core as C

HERE = Path(__file__).resolve().parent
T = Timing.load(HERE / "timing.json")
film = Film(preset="shorts", finish="vibrant_board", fade_in=.35, fade_out=.7)
W_, H_ = C.W, C.H
END = T[-1].end + 1.8
FY = sc.FY()
SPLIT = T.at("virus aasani se") - .18

# palette
CREAM = "#FFF4E0"
GOLD = "#FFD166"
MINT = "#5ED3B4"
ICE = "#9FE3FF"
CORAL = "#FF6B5A"
DEEP = "#0E2433"
SKIN = "#C98F63"; SKIN_D = "#A96F47"; SKIN_L = "#DBA77C"
OUTL = "#231A16"
COAT = "#F8FAFC"; COAT_D = "#DCE6EE"
CAPC = "#8FD8EA"; CAPD = "#5FB9CF"; CAPL = "#C4EEF8"
MASKC = "#B9E4F0"; MASKD = "#8EC8DA"
SCARF = "#77993F"; SCARF_D = "#5E7C30"
NAVY = "#24364D"


# ================================================================== pattern helpers (crisp, low glow)
def bg_fill(ctx, top="#0B2230", bot="#123B4A"):
    ctx.set_source(lin(0, 0, 0, H_, [(0, top), (1, bot)])); ctx.rectangle(0, 0, W_, H_); ctx.fill()


def pat_snow(ctx, t, n=36, c="#FFFFFF", a=.28, seed=5):
    r = rng(seed)
    for i in range(n):
        x0, sp, ph, rr = r.uniform(0, W_), r.uniform(40, 115), r.uniform(0, 6), r.uniform(2.0, 5.0)
        x = (x0 + 20 * sin(t * .8 + ph)) % W_
        y = (r.uniform(0, H_) + t * sp) % H_
        ell(ctx, x, y, rr, rr); fill(ctx, c, a * (.55 + .45 * sin(t * 1.4 + ph)) + .05)


def pat_dots(ctx, t, c="#9FE3FF", a=.09, gap=92, r0=2.8, seed=3):
    rows = int(H_ / gap) + 2; cols = int(W_ / gap) + 2
    for j in range(rows):
        for i in range(cols):
            x = i * gap + (gap * .5 if j % 2 else 0) + 8 * sin(t * .4 + j * .3)
            y = (j * gap + t * 8) % (H_ + gap)
            k = .55 + .45 * sin(t * 1.2 + i * .7 + j * .9)
            ell(ctx, x, y, r0, r0); fill(ctx, c, a * k)


def pat_waves(ctx, t, y0, y1, c="#9FE3FF", a=.12, rows=6, amp=14):
    for j in range(rows):
        yy = lerp(y0, y1, j / max(1, rows - 1))
        pts = [(x, yy + amp * sin(x * .011 + t * 1.1 + j * .8) + 5 * sin(x * .03 - t * .8 + j)) for x in range(-20, W_ + 40, 30)]
        poly(ctx, pts, False); stroke(ctx, c, 2.4, a * (.45 + .55 * (1 - j / max(1, rows))))


def pat_rings(ctx, cx, cy, r, t, c="#E8FCFF", a=.20, n=4):
    for i in range(n):
        rr = r * (i + 1) / n
        ctx.new_path(); ctx.arc(cx, cy, rr + 5 * sin(t * 1.5 + i), 0, TAU); stroke(ctx, c, 3, a * (1 - i / (n + 1)))


def pill_chip(ctx, s, cx, y, fs, bg, fg, u, border=None):
    if u <= .01:
        return
    h = int(fs * 1.95); tw = text_w(ctx, s, "cond", fs, bold=True); w = tw + 68
    k = max(.05, back_out(u))
    ctx.save(); ctx.translate(cx, y); ctx.scale(k, k)
    rrect(ctx, -w / 2, -h / 2 + 4, w, h, h / 2); fill(ctx, "#000000", .18)
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2); fill(ctx, bg, .97)
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2); stroke(ctx, border or fg, 4)
    text(ctx, s, 0, fs * .34, fs, fg, "cond", align="center", bold=True, max_w=W_ - 80)
    ctx.restore()


def card_pop(ctx, t, t0, x, y, w, h, title, sub, accent=GOLD, tsz=62, ssz=36):
    u = seg(t, t0, t0 + .42)
    if u <= 0:
        return
    k = max(.05, back_out(u))
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    rrect(ctx, -w / 2, -h / 2 + 6, w, h, 26); fill(ctx, "#000000", .20)
    rrect(ctx, -w / 2, -h / 2, w, h, 26); fill(ctx, DEEP, .96)
    rrect(ctx, -w / 2, -h / 2, w, h, 26); stroke(ctx, accent, 5)
    rrect(ctx, -w / 2 + 22, -h / 2 + 18, w - 44, 8, 4); fill(ctx, accent, .85)
    text(ctx, title, 0, 10, tsz, "#FFFFFF", "display", align="center", max_w=w - 44)
    text(ctx, sub, 0, 14 + tsz * .72, ssz, accent, "sans", align="center", bold=True, max_w=w - 44)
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
            rrect(ctx, xx, y, bw, h, 8); stroke(ctx, "#FFFFFF", 2, .35 * uu)


def virus(ctx, x, y, r, t, seed=0, c="#7CFF9B", a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * .8 + seed)
    ctx.new_path(); ctx.arc(0, 0, r, 0, TAU); fill(ctx, c, .92 * a); stroke(ctx, "#14323E", max(3, r * .14), a)
    for i in range(8):
        ang = i * TAU / 8
        ctx.move_to(cos(ang) * r * .92, sin(ang) * r * .92); ctx.line_to(cos(ang) * r * 1.14, sin(ang) * r * 1.14); stroke(ctx, c, max(4, r * .2), a)
        ell(ctx, cos(ang) * r * 1.32, sin(ang) * r * 1.32, r * .22, r * .22); fill(ctx, c, .95 * a)
    for dx in (-r * .32, r * .32):
        ell(ctx, dx, -r * .08, r * .13, r * .16); fill(ctx, "#14323E", .85 * a)
    ctx.restore()


def qbez(p0, p1, p2, u):
    a = (1 - u) ** 2; b = 2 * (1 - u) * u; c = u * u
    return (a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1])


# ================================================================== custom 2D female doctor (from reference)
def _ik2(S, T, l1, l2, bend=1):
    dx, dy = T[0] - S[0], T[1] - S[1]; dist = math.hypot(dx, dy) or 1e-6
    dd = min(dist, l1 + l2 - .5)
    a = math.acos(clamp((l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd), -1, 1))
    base = math.atan2(dy, dx) + a * bend
    elbow = (S[0] + math.cos(base) * l1, S[1] + math.sin(base) * l1)
    hand = (S[0] + dx / dist * dd, S[1] + dy / dist * dd)
    return elbow, hand


def _hand(ctx, x, y, r, mode, ang):
    if mode == "point":
        fx, fy = math.cos(ang), math.sin(ang)
        ctx.move_to(x, y); ctx.line_to(x + fx * (r + 30), y + fy * (r + 30)); stroke(ctx, OUTL, 16)
        ctx.move_to(x, y); ctx.line_to(x + fx * (r + 30), y + fy * (r + 30)); stroke(ctx, SKIN, 10)
    elif mode in ("open", "wave"):
        for k in (-.55, 0, .55):
            a2 = ang + k
            px, py = x + math.cos(a2) * r * .5, y + math.sin(a2) * r * .5
            qx, qy = x + math.cos(a2) * (r + 16), y + math.sin(a2) * (r + 16)
            ctx.move_to(px, py); ctx.line_to(qx, qy); stroke(ctx, OUTL, 16)
            ctx.move_to(px, py); ctx.line_to(qx, qy); stroke(ctx, SKIN, 10)
    ctx.new_path(); ctx.arc(x, y, r, 0, TAU); fill(ctx, SKIN); stroke(ctx, OUTL, 5)


def _arm(ctx, S, T, bend, pose="down", t=0.0):
    E, Hd = _ik2(S, T, 88, 88, bend)
    for a, b in ((S, E), (E, Hd)):
        ctx.move_to(*a); ctx.line_to(*b); stroke(ctx, OUTL, 56)
    for a, b in ((S, E), (E, Hd)):
        ctx.move_to(*a); ctx.line_to(*b); stroke(ctx, COAT, 46)
    dx, dy = Hd[0] - E[0], Hd[1] - E[1]; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L
    cx, cy = Hd[0] - ux * 18, Hd[1] - uy * 18
    px, py = -uy, ux
    ctx.move_to(cx + px * 25, cy + py * 25); ctx.line_to(cx - px * 25, cy - py * 25); stroke(ctx, OUTL, 12)
    ctx.move_to(cx + px * 22, cy + py * 22); ctx.line_to(cx - px * 22, cy - py * 22); stroke(ctx, COAT_D, 6)
    ang = math.atan2(dy, dx)
    mode = "point" if pose == "point" else ("open" if pose in ("explain", "open", "wave") else "down")
    _hand(ctx, Hd[0], Hd[1], 21, mode, ang)


def _pose_target(pose, side, t):
    if side < 0:
        if pose == "hip": return (-132, -300)
        if pose == "explain": return (-188, -360)
        if pose == "chest": return (-30, -360)
        return (-122, -252)
    if pose == "explain": return (205, -365)
    if pose == "open": return (200, -335)
    if pose == "point": return (215, -445)
    if pose == "wave": return (168 + 22 * math.sin(t * 7), -565 + 10 * math.cos(t * 7))
    if pose == "chest": return (36, -362)
    if pose == "chin": return (64, -505)
    return (124, -252)


def fdoctor(ctx, x, y, s, t, mood="happy", pose="explain", pose_l="hip", face=1, look=(0, 0), talk=False, blink_at=None):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * face, s)
    ell(ctx, 0, 6, 122, 18); fill(ctx, "#000000", .18)
    if blink_at is not None:
        bt = .15 if any(0 <= t - b < .12 for b in blink_at) else 1.0
    else:
        bt = .12 if ((t + .6) % 3.6) < .12 else 1.0
    # far arm
    _arm(ctx, (-100, -450), _pose_target(pose_l, -1, t), -1, pose_l, t)
    # legs
    for sx, footx in ((-36, -46), (36, 46)):
        ctx.move_to(sx, -282); ctx.line_to(footx, -36); stroke(ctx, OUTL, 62)
        ctx.move_to(sx, -282); ctx.line_to(footx, -36); stroke(ctx, "#2E3A52", 52)
        ell(ctx, footx + 10, -16, 46, 20); fill(ctx, "#20242E"); stroke(ctx, OUTL, 6)
    br = 2.0 * sin(t * 1.9) + (2.0 * sin(t * 8.5) if talk else 0)
    ctx.save(); ctx.translate(0, br)
    # coat
    coat = [(-112, -458), (-138, -150), (-60, -138), (0, -146), (60, -138), (138, -150), (112, -458)]
    poly(ctx, spline_pts(coat, 8, True)); fill(ctx, COAT); stroke(ctx, OUTL, 6)
    ctx.save(); poly(ctx, spline_pts(coat, 8, True)); ctx.clip()
    ctx.set_source(lin(-140, 0, 140, 0, [(0, COAT_D, .55), (.35, COAT_D, 0), (1, COAT_D, .22)])); ctx.rectangle(-160, -470, 320, 360); ctx.fill(); ctx.restore()
    # shirt V + lapels
    poly(ctx, [(-42, -480), (42, -480), (0, -382)]); fill(ctx, "#3B6EA5"); stroke(ctx, OUTL, 5)
    ctx.move_to(-42, -480); ctx.line_to(-8, -395); stroke(ctx, OUTL, 5)
    ctx.move_to(42, -480); ctx.line_to(8, -395); stroke(ctx, OUTL, 5)
    for by in (-342, -282, -222):
        ell(ctx, 8, by, 7, 7); fill(ctx, "#2E3E55")
    ctx.move_to(0, -146); ctx.line_to(0, -230); stroke(ctx, OUTL, 4, .7)
    ctx.move_to(-104, -246); ctx.line_to(-62, -242); stroke(ctx, OUTL, 4, .8)
    rrect(ctx, 54, -402, 40, 54, 8); fill(ctx, ICE); stroke(ctx, OUTL, 4)
    ctx.move_to(62, -380); ctx.line_to(86, -380); stroke(ctx, "#2E3E55", 3)
    ctx.move_to(62, -366); ctx.line_to(82, -366); stroke(ctx, "#2E3E55", 3)
    # scarf tail + wrap
    tail = [(-70, -470), (-98, -445), (-104, -300), (-78, -270), (-56, -296), (-58, -450)]
    poly(ctx, spline_pts(tail, 8, True)); fill(ctx, SCARF); stroke(ctx, OUTL, 5)
    for k in range(3):
        yy = -420 + k * 42
        ctx.move_to(-96, yy); ctx.line_to(-60, yy + 8); stroke(ctx, SCARF_D, 4, .7)
    wrap_ = [(-100, -506), (-70, -520), (0, -524), (70, -520), (100, -506), (96, -450), (58, -424), (0, -430), (-58, -424), (-96, -450)]
    poly(ctx, spline_pts(wrap_, 10, True)); fill(ctx, SCARF); stroke(ctx, OUTL, 6)
    for k in range(3):
        ctx.move_to(-78 + k * 52, -500); ctx.curve_to(-66 + k * 52, -476, -64 + k * 52, -450, -72 + k * 52, -432); stroke(ctx, SCARF_D, 4, .65)
    # stethoscope
    for sgn in (-1, 1):
        ctx.move_to(sgn * 74, -498); ctx.curve_to(sgn * 92, -400, sgn * 44, -336, sgn * 3, -300); stroke(ctx, OUTL, 15)
        ctx.move_to(sgn * 74, -498); ctx.curve_to(sgn * 92, -400, sgn * 44, -336, sgn * 3, -300); stroke(ctx, NAVY, 9)
    ell(ctx, 4, -282, 24, 24); fill(ctx, "#D9E2EA"); stroke(ctx, OUTL, 5)
    ell(ctx, 4, -282, 11, 11); fill(ctx, "#AAB8C6")
    # neck
    rrect(ctx, -22, -540, 44, 54, 14); fill(ctx, SKIN_D); stroke(ctx, OUTL, 5)
    # head
    nod = sin(t * 8.5) * 2.5 if talk else 0
    ctx.save(); ctx.translate(0, nod); ctx.rotate((.02 * sin(t * 7)) if talk else 0)
    ell(ctx, 0, -594, 84, 90); fill(ctx, "#2A211C")
    ell(ctx, 0, -578, 72, 80); fill(ctx, SKIN); stroke(ctx, OUTL, 6)
    ell(ctx, -34, -552, 22, 12); fill(ctx, "#E0A57A", .35)
    ell(ctx, -74, -586, 12, 19); fill(ctx, SKIN); stroke(ctx, OUTL, 5)
    ell(ctx, -74, -564, 4.5, 4.5); fill(ctx, GOLD)
    # brows
    if mood == "worried":
        ctx.move_to(-62, -642); ctx.curve_to(-50, -650, -34, -652, -20, -644); stroke(ctx, "#2A211C", 7)
        ctx.move_to(62, -642); ctx.curve_to(50, -650, 34, -652, 20, -644); stroke(ctx, "#2A211C", 7)
    else:
        ctx.move_to(-62, -640); ctx.curve_to(-50, -652, -32, -652, -18, -642); stroke(ctx, "#2A211C", 7)
        ctx.move_to(62, -640); ctx.curve_to(50, -652, 32, -652, 18, -642); stroke(ctx, "#2A211C", 7)
    # eyes
    for ex in (-38, 38):
        ell(ctx, ex, -592, 15, 12 * bt); fill(ctx, "#FFFFFF"); stroke(ctx, OUTL, 3)
        if bt > .5:
            ix, iy = ex + look[0] * 4, -592 + look[1] * 2.5
            ell(ctx, ix, iy, 8, 8); fill(ctx, "#5A3A22")
            ell(ctx, ix, iy, 4, 4); fill(ctx, "#14100E")
            ell(ctx, ix - 3, iy - 3, 2.2, 2.2); fill(ctx, "#FFFFFF")
        else:
            ctx.move_to(ex - 12, -592); ctx.line_to(ex + 12, -592); stroke(ctx, OUTL, 4)
    # glasses
    for ex in (-38, 38):
        rrect(ctx, ex - 30, -618, 60, 50, 12); fill(ctx, "#FFFFFF", .10); stroke(ctx, "#2B211B", 7)
        ctx.move_to(ex - 22, -608); ctx.line_to(ex - 8, -608); stroke(ctx, "#FFFFFF", 3, .45)
    ctx.move_to(-8, -594); ctx.line_to(8, -594); stroke(ctx, "#2B211B", 7)
    ctx.move_to(-68, -598); ctx.line_to(-76, -592); stroke(ctx, "#2B211B", 6)
    ctx.move_to(68, -598); ctx.line_to(76, -592); stroke(ctx, "#2B211B", 6)
    # surgical mask
    mask_pts = [(-72, -584), (-36, -590), (0, -592), (36, -590), (72, -584), (80, -548), (58, -512), (0, -500), (-58, -512), (-80, -548)]
    poly(ctx, spline_pts(mask_pts, 10, True)); fill(ctx, MASKC); stroke(ctx, "#2E5E6E", 5)
    ctx.save(); poly(ctx, spline_pts(mask_pts, 10, True)); ctx.clip()
    ctx.set_source(lin(0, -560, 0, -500, [(0, MASKD, 0), (1, MASKD, .55)])); ctx.rectangle(-90, -560, 180, 70); ctx.fill(); ctx.restore()
    for yy in (-566, -546, -526):
        ctx.move_to(-66, yy); ctx.curve_to(-22, yy + 8, 22, yy + 8, 66, yy); stroke(ctx, "#7FB9CC", 3.5)
    ctx.move_to(-72, -584); ctx.line_to(-78, -588); stroke(ctx, "#2E5E6E", 4)
    ctx.move_to(72, -584); ctx.line_to(78, -588); stroke(ctx, "#2E5E6E", 4)
    # cap
    cap_pts = [(-128, -626), (-124, -688), (-74, -724), (0, -734), (74, -724), (124, -688), (128, -626), (96, -610), (0, -618), (-96, -610)]
    poly(ctx, spline_pts(cap_pts, 12, True)); fill(ctx, CAPC); stroke(ctx, OUTL, 6)
    ctx.save(); poly(ctx, spline_pts(cap_pts, 12, True)); ctx.clip()
    ctx.set_source(lin(-120, -730, 120, -610, [(0, CAPL, .55), (.5, CAPL, 0), (1, CAPD, .35)])); ctx.rectangle(-140, -740, 280, 140); ctx.fill()
    for k in range(4):
        x0 = -90 + k * 60
        ctx.move_to(x0, -706); ctx.curve_to(x0 + 14, -690, x0 + 10, -666, x0 - 4, -646); stroke(ctx, CAPD, 3.5, .55)
    ctx.restore()
    rrect(ctx, -88, -632, 176, 26, 13); fill(ctx, "#6EC4DA"); stroke(ctx, OUTL, 5)
    for k in range(9):
        ell(ctx, -72 + k * 18, -619, 2.2, 2.2); fill(ctx, CAPD, .7)
    ctx.restore()
    # near arm
    _arm(ctx, (100, -450), _pose_target(pose, 1, t), 1, pose, t)
    ctx.restore()
    ctx.restore()


# ================================================================== clinic set (detailed 2D)
def clinic_bg(ctx, Tf):
    # wall + faint pattern
    ctx.set_source(lin(0, 0, 0, FY, [(0, "#EAF5F2"), (.7, "#D7E8E4"), (1, "#C3D9D4")]))
    ctx.rectangle(-200, -200, W_ + 400, FY + 200); ctx.fill()
    for j in range(11):
        for i in range(9):
            x = 40 + i * 130 + (65 if j % 2 else 0); y = 60 + j * 140
            ell(ctx, x, y, 3.2, 3.2); fill(ctx, "#8FB9B2", .28)
    # floor
    ctx.set_source(lin(0, FY, 0, H_, [(0, "#A57B54"), (1, "#7E5B3C")]))
    ctx.rectangle(-200, FY, W_ + 400, H_ - FY + 200); ctx.fill()
    for i in range(8):
        yy = FY + 30 + i * 52
        ctx.move_to(-100, yy); ctx.line_to(W_ + 100, yy); stroke(ctx, "#6F4E32", 3, .5)
    for i in range(7):
        xx = -40 + i * 190
        ctx.move_to(xx, FY); ctx.line_to(xx - 40, H_); stroke(ctx, "#6F4E32", 3, .35)
    ctx.rectangle(-100, FY - 22, W_ + 200, 24); fill(ctx, "#8FA9A4")
    # rug
    ell(ctx, 560, FY + 120, 430, 90); fill(ctx, "#2F6B73", .55)
    ell(ctx, 560, FY + 120, 370, 70); stroke(ctx, ICE, 4, .35)
    # window (right) with winter outside
    wx, wy, ww, wh = 690, 500, 320, 360
    rrect(ctx, wx - 14, wy - 14, ww + 28, wh + 28, 14); fill(ctx, "#F7FAFC"); stroke(ctx, "#5A716E", 8)
    ctx.save(); ctx.rectangle(wx, wy, ww, wh); ctx.clip()
    ctx.set_source(lin(0, wy, 0, wy + wh, [(0, "#A9D8EE"), (.7, "#D8EEF8"), (1, "#F2FAFD")])); ctx.paint()
    ctx.new_path(); ctx.move_to(wx, wy + wh); ctx.curve_to(wx + 80, wy + wh - 70, wx + 190, wy + wh - 50, wx + ww, wy + wh - 95); ctx.line_to(wx + ww, wy + wh); ctx.close_path(); fill(ctx, "#FFFFFF", .9)
    ctx.move_to(wx + 220, wy + wh - 70); ctx.line_to(wx + 236, wy + wh - 240); stroke(ctx, "#5B4636", 12)
    for (bx, by, br) in ((wx + 206, wy + wh - 250, 34), (wx + 250, wy + wh - 220, 28), (wx + 230, wy + wh - 290, 26)):
        ctx.new_path(); ctx.arc(bx, by, br, 0, TAU); stroke(ctx, "#5B4636", 6, .9)
    r = rng(21)
    for i in range(20):
        sx = wx + (r.uniform(0, ww) + 10 * math.sin(Tf * .9 + i)) % ww
        sy = wy + ((r.uniform(0, wh) + Tf * r.uniform(22, 46)) % wh)
        ell(ctx, sx, sy, r.uniform(2, 4), r.uniform(2, 4)); fill(ctx, "#FFFFFF", .9)
    ctx.restore()
    ctx.move_to(wx + ww / 2, wy); ctx.line_to(wx + ww / 2, wy + wh); stroke(ctx, "#F7FAFC", 12)
    ctx.move_to(wx, wy + wh / 2); ctx.line_to(wx + ww, wy + wh / 2); stroke(ctx, "#F7FAFC", 12)
    rrect(ctx, wx - 20, wy + wh + 10, ww + 40, 18, 9); fill(ctx, "#FFFFFF"); stroke(ctx, "#5A716E", 5)
    # certificate frame
    rrect(ctx, 80, 500, 210, 150, 10); fill(ctx, "#3A4A52"); stroke(ctx, "#1F2A30", 7)
    rrect(ctx, 94, 514, 182, 122, 4); fill(ctx, "#FFF8E8")
    text(ctx, "DR. S MAHA PATRA", 185, 562, 20, "#2A2118", "cond", align="center", bold=True, max_w=168)
    text(ctx, "HOMEOPATHY", 185, 590, 16, "#8A6A1E", "cond", align="center", bold=True, max_w=168, track=.06)
    ctx.new_path(); ctx.arc(185, 618, 10, 0, TAU); fill(ctx, "#D4A843")
    # shelf with bottles
    sx0, sy0 = 70, 760
    rrect(ctx, sx0, sy0, 250, 18, 6); fill(ctx, "#8A6240"); stroke(ctx, "#4A3320", 5)
    for i, (bx, col, hh) in enumerate([(sx0 + 34, "#C97A2B", 96), (sx0 + 100, "#B56822", 118), (sx0 + 176, "#D18A3A", 84)]):
        rrect(ctx, bx, sy0 - hh, 48, hh, 12); fill(ctx, col); stroke(ctx, "#3A2A18", 4)
        rrect(ctx, bx + 8, sy0 - hh - 24, 32, 28, 8); fill(ctx, "#F4F1E8"); stroke(ctx, "#3A2A18", 4)
        rrect(ctx, bx + 8, sy0 - hh + 22, 32, 36, 5); fill(ctx, "#FFF6E0")
    # wall clock (center)
    ckx, cky = 560, 880
    ell(ctx, ckx, cky, 58, 58); fill(ctx, "#F7FAFC"); stroke(ctx, "#3A4A52", 9)
    for k in range(12):
        a_ = k * TAU / 12
        ctx.move_to(ckx + cos(a_) * 44, cky + sin(a_) * 44); ctx.line_to(ckx + cos(a_) * 50, cky + sin(a_) * 50); stroke(ctx, "#3A4A52", 4)
    ctx.move_to(ckx, cky); ctx.line_to(ckx + cos(Tf * .06 - 1.2) * 28, cky + sin(Tf * .06 - 1.2) * 28); stroke(ctx, "#3A4A52", 6)
    ctx.move_to(ckx, cky); ctx.line_to(ckx + cos(Tf * .5) * 40, cky + sin(Tf * .5) * 40); stroke(ctx, "#3A4A52", 4)
    ell(ctx, ckx, cky, 5, 5); fill(ctx, "#3A4A52")
    # desk
    dx, dy = 560, 1310
    rrect(ctx, dx - 200, dy, 400, 26, 8); fill(ctx, "#8A6240"); stroke(ctx, "#4A3320", 6)
    for lx in (dx - 168, dx + 168):
        rrect(ctx, lx - 14, dy + 24, 28, FY - dy - 24, 4); fill(ctx, "#7A5638"); stroke(ctx, "#4A3320", 5)
    # homeopathy bottle (center-right)
    rrect(ctx, dx + 20, dy - 96, 54, 96, 12); fill(ctx, "#C97A2B"); stroke(ctx, "#3A2A18", 5)
    rrect(ctx, dx + 34, dy - 124, 26, 32, 8); fill(ctx, "#F4F1E8"); stroke(ctx, "#3A2A18", 4)
    rrect(ctx, dx + 28, dy - 70, 38, 42, 5); fill(ctx, "#FFF6E0"); stroke(ctx, "#3A2A18", 3)
    # notebook + pen
    rrect(ctx, dx - 160, dy - 22, 120, 20, 4); fill(ctx, "#F4F1E8"); stroke(ctx, "#4A3320", 4)
    ctx.move_to(dx - 148, dy - 10); ctx.line_to(dx - 56, dy - 10); stroke(ctx, ICE, 5)
    ctx.move_to(dx - 118, dy - 28); ctx.line_to(dx - 80, dy - 20); stroke(ctx, "#E8553F", 7)
    # plant (far right of desk)
    rrect(ctx, dx + 138, dy - 44, 44, 44, 8); fill(ctx, "#C96A4A"); stroke(ctx, "#4A2A1E", 4)
    for k in (-1, 0, 1):
        ctx.move_to(dx + 160, dy - 44); ctx.curve_to(dx + 160 + k * 20, dy - 84, dx + 160 + k * 26, dy - 102, dx + 160 + k * 32, dy - 112); stroke(ctx, "#4E8A4E", 7)


def cough_puffs(ctx, x, y, t, face=-1, c="#E8F6FF", a=.55):
    for i in range(4):
        ph = (t * 1.35 + i * .27) % 1.0
        px = x + face * (20 + 150 * ph + i * 8)
        py = y + 30 * ph - 46 * ph * ph + i * 10 * sin(ph * 5 + i)
        rr = 10 + 26 * ph
        ell(ctx, px, py, rr, rr); fill(ctx, c, a * (1 - ph))


def clinic_world(ctx, Tf, mood="happy", pose="explain", talk=True, show_virus=False):
    clinic_bg(ctx, Tf)
    if show_virus:
        for i, (vx, vy, ph) in enumerate([(430, 620, 0), (610, 760, 1.4), (930, 900, 2.1), (520, 980, .7), (860, 1040, 2.8)]):
            virus(ctx, vx + 26 * sin(Tf * .9 + ph), vy + 20 * cos(Tf * .7 + ph), 26, Tf, seed=i, c="#FF8A7A", a=.55)
    fdoctor(ctx, 270, FY, 0.66, Tf, mood=mood, pose=pose, pose_l="hip", face=1, look=(.2, 0), talk=talk)
    P = st.person(ctx, 815, FY, 1.16, Tf, "woman", -1, st.mood_at("worried", "tired", .5 + .5 * sin(Tf * 1.2)),
                  hands=dict(r="cover"), look=(-.25, .05), rim=None, rim_side=-1)
    cough_puffs(ctx, P["head"][0] - 24, P["head"][1] + 24, Tf, face=-1, c="#E8F6FF", a=.55)


# ================================================================== improved nose / cilia diagram
def nose_profile(ctx, ox, oy, sc_, t, u, cilia=True):
    """Side-profile head facing right with cutaway nasal cavity, turbinates and cilia."""
    ctx.save(); ctx.translate(ox, oy); ctx.scale(sc_, sc_)
    # profile silhouette (face right)
    prof = [(-260, -240), (-120, -300), (40, -300), (150, -250), (210, -160), (225, -70), (205, -15),
            (240, 40), (295, 95), (318, 140), (292, 168), (252, 172), (246, 200), (258, 224),
            (236, 246), (240, 290), (196, 326), (110, 350), (10, 360), (-90, 340), (-170, 290),
            (-230, 200), (-265, 90), (-270, -80)]
    poly(ctx, spline_pts(prof, 18, True)); fill(ctx, "#F2D3AE"); stroke(ctx, OUTL, 9)
    # hair on top/back
    hair = [(-270, -70), (-262, -220), (-170, -292), (-40, -312), (60, -300), (150, -258), (140, -218),
            (40, -238), (-80, -218), (-180, -160), (-240, -70), (-252, 20), (-264, 60), (-272, 10)]
    poly(ctx, spline_pts(hair, 12, True)); fill(ctx, "#3A2A22"); stroke(ctx, OUTL, 6)
    # ear
    ell(ctx, -100, 30, 28, 40); fill(ctx, "#F2D3AE"); stroke(ctx, OUTL, 7)
    ctx.move_to(-108, 14); ctx.curve_to(-88, 18, -88, 46, -108, 50); stroke(ctx, OUTL, 4, .8)
    # eye + brow
    ell(ctx, 128, -48, 27, 20); fill(ctx, "#FFFFFF"); stroke(ctx, OUTL, 5)
    ell(ctx, 134, -46, 13, 13); fill(ctx, "#5A3A22"); ell(ctx, 134, -46, 6, 6); fill(ctx, "#14100E")
    ell(ctx, 129, -51, 4, 4); fill(ctx, "#FFFFFF")
    ctx.move_to(94, -84); ctx.curve_to(120, -98, 152, -98, 178, -84); stroke(ctx, OUTL, 8)
    ctx.move_to(98, -76); ctx.line_to(160, -78); stroke(ctx, OUTL, 5, .5)
    # nasal cavity cutaway (slender passage from nostril back and down)
    cav = [(290, 142), (240, 124), (170, 118), (100, 126), (52, 144), (100, 166), (170, 178), (240, 172), (282, 160)]
    poly(ctx, spline_pts(cav, 12, True)); fill(ctx, "#8C3F3F"); stroke(ctx, OUTL, 6)
    # turbinates (two slim curved shelves)
    for (x0, y0, x1, y1) in ((70, 132, 210, 130), (80, 162, 200, 160)):
        ctx.move_to(x0, y0); ctx.curve_to(x0 + 45, y0 - 8, x1 - 35, y0 + 8, x1, y1); stroke(ctx, "#B35C57", 9)
        ctx.move_to(x0, y0); ctx.curve_to(x0 + 45, y0 - 8, x1 - 35, y0 + 8, x1, y1); stroke(ctx, OUTL, 2.5, .5)
    # nostril
    ell(ctx, 288, 146, 20, 14); fill(ctx, "#2A0F14"); stroke(ctx, OUTL, 6)
    # cilia along cavity walls, slowing with u
    if cilia:
        amp = lerp(1.0, .18, ease_io(u)); speed = lerp(5.0, 1.5, ease_io(u))
        for i in range(10):
            x = 60 + i * 18
            for side, ywall, dy in ((1, 122, 1), (-1, 174, -1)):
                yy = ywall + (4 if side > 0 else -4) * (1 - abs(x - 145) / 180)
                ang = .55 * sin(t * speed + i * .8 + (0 if side > 0 else 1.3)) * amp
                L = 18
                tx = sin(ang) * L; ty = dy * cos(ang) * L
                ctx.move_to(x, yy); ctx.line_to(x + tx, yy + ty); stroke(ctx, "#FFE8B0", 4.2)
    ctx.restore()


# ================================================================== board world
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
B.stamp(c3, "CAUTION", t0=T[10].start + .55, angle=-9, size=86, u=(.24, .30))

c4 = B.card("news", 3480, 3500, 760, rot=1.5, t0=T[14].start + .15, date="DISCLAIMER", headline="Sirf Jankari", lines=["Yeh video salah nahi.", "Dawa se pehle doctor se milein."], h=560, size=38)
B.stamp(c4, "JANKARI ONLY", t0=T[14].start + 1.05, angle=-8, size=54, u=(.28, -.33))

cam1 = B.cam([(0, 2500, 900, 1.32, 0), (2.2, 2500, 960, 1.30, 0), (2.9, 2500, 1370, 1.18, 0, "io"), (T[2].start, 2500, 1410, 1.16, 0)])
cam9 = B.cam([(T[10].start, 2500, 2860, 1.32, 0), (T[10].start + 1.0, 2500, 2910, 1.28, 0), (T[11].start, 2500, 2950, 1.24, 0)])
cam12 = B.cam([(T[14].start, 3480, 3450, 1.34, 0), (T[14].start + 1.1, 3480, 3500, 1.28, 0, "io"), (END, 3480, 3515, 1.26, 0)])


# ================================================================== scenes
@film.scene(0, T[2].start, name="clinic: winter hook", trans="fade", td=.5)
def s1(ctx, t, S):
    Tf = S.T
    cam = Cam([(0, 520, 1120, 1.22, 0), (T[2].start, 540, 1150, 1.34, 0, "io")], hand=3)
    cam.apply(ctx, t)
    clinic_world(ctx, Tf, mood="happy", pose="explain", talk=True)
    ctx.identity_matrix()
    card_pop(ctx, Tf, .1, 540, 245, 940, 250, "SARDI + KHANSI", "WINTER SEASON", GOLD, 86, 34)
    pill_chip(ctx, "KHANSI", 220, 475, 40, DEEP, ICE, seg(Tf, T.at("khansi", 1) - .1, T.at("khansi", 1) + .2))
    pill_chip(ctx, "BAND NAAK", 540, 475, 40, DEEP, CORAL, seg(Tf, T.at("band naak") - .1, T.at("band naak") + .2))
    pill_chip(ctx, "BUKHAR", 860, 475, 40, DEEP, GOLD, seg(Tf, T.at("bukhar") - .1, T.at("bukhar") + .2))


@film.scene(T[2].start, SPLIT, name="diagram: thand slows cilia", trans="whip", td=.45)
def s2(ctx, t, S):
    bg_fill(ctx, "#0A2130", "#123F50")
    pat_dots(ctx, t, ICE, .08, gap=94)
    pat_snow(ctx, t, 24, "#FFFFFF", .24, seed=4)
    pill_chip(ctx, "THAND", 540, 180, 44, DEEP, ICE, seg(t, .0, .3))
    text(ctx, "NAAK KE BAAL SUST", 540, 310, 66, CREAM, "cond", align="center", bold=True, max_w=980, track=.04, a=seg(t, .05, .35))
    u = seg(t, .3, 2.4)
    nose_profile(ctx, 400, 900, 1.0, t, u, True)
    # cold wind streams from right
    for i in range(3):
        yy = 700 + i * 84
        pts = [(1050 - k * 62, yy + 22 * sin(k * .8 + t * 2 + i)) for k in range(4)]
        poly(ctx, pts, False); stroke(ctx, ICE, 5, .5)
        for k in range(2):
            sx = 1020 - ((t * 90 + i * 70 + k * 120) % 220)
            ell(ctx, sx, yy - 16 + 10 * sin(t * 3 + k + i), 4, 4); fill(ctx, "#FFFFFF", .65)
    # callout to cilia
    cx_, cy_ = 400 + 150 * 1.0, 900 + 126 * 1.0
    ctx.move_to(cx_, cy_); ctx.line_to(840, 1060); stroke(ctx, ICE, 4, .8)
    ell(ctx, cx_, cy_, 7, 7); fill(ctx, ICE)
    pill_chip(ctx, "CILIA", 880, 1090, 38, DEEP, ICE, seg(t, .5, .8))
    # meter
    pct = lerp(85, 18, ease_io(seg(t, .45, 2.3)))
    text(ctx, "CILIA ACTIVITY", 130, 1470, 42, CREAM, "cond", bold=True, track=.06, max_w=600)
    text(ctx, f"{int(round(pct))}%", 950, 1470, 44, ICE, "mono", align="right", bold=True)
    seg_meter(ctx, 130, 1510, 820, pct, t, seg(t, .3, 2.1), ICE, 30)
    pill_chip(ctx, "VIRUS KA GATE", 540, 1650, 38, DEEP, CORAL, seg(t, 1.4, 1.8))


@film.scene(SPLIT, T[3].start, name="diagram: virus enters", trans="push", td=.45)
def s3(ctx, t, S):
    bg_fill(ctx, "#0A2130", "#17384A")
    pat_dots(ctx, t, MINT, .07, gap=94)
    pat_rings(ctx, 690, 1215, 420, t, CORAL, .18, 4)
    pill_chip(ctx, "THAND = KHULI INVITE", 540, 180, 40, DEEP, CORAL, seg(t, .0, .3))
    text(ctx, "VIRUS ANDAR", 540, 320, 100, CREAM, "display", align="center", bold=True, max_w=980, a=seg(t, .05, .35))
    nose_profile(ctx, 280, 1020, 1.35, t, .55, True)
    # virus stream into nostril
    P0, P1, P2 = (1030, 980), (880, 1010), (700, 1180)
    pts = [qbez(P0, P1, P2, k / 20) for k in range(21)]
    dashes(ctx, pts, MINT, 5, seg(t, .1, .7), (24, 18), .6)
    arrow(ctx, [qbez(P0, P1, P2, k / 10) for k in range(3, 9)], CORAL, 12, seg(t, .15, .75), 3.2, .9)
    for i in range(8):
        uu = ((t * .34 + i / 8) % 1.0)
        px, py = qbez(P0, P1, P2, uu)
        virus(ctx, px, py, 40 - 12 * uu, t, seed=i, c="#7CFF9B" if i % 2 else "#FF8A7A", a=.95)
    card_pop(ctx, t, .25, 300, 1670, 400, 180, "NAK", "PEHLA GATE", ICE, 78, 30)
    card_pop(ctx, t, .55, 780, 1670, 400, 180, "1000s", "VIRUS PARTICLES", CORAL, 68, 30)


def clinic_scene(t0, t1, name, overlay=None, trans="whip", cam_keys=None, mood="happy", pose="explain", show_virus=False):
    cam = Cam([(k[0] - t0,) + tuple(k[1:]) for k in cam_keys], hand=3)

    @film.scene(t0, t1, name=name, trans=trans, td=.5)
    def s(ctx, t, S):
        cam.apply(ctx, t)
        clinic_world(ctx, S.T, mood=mood, pose=pose, talk=True, show_virus=show_virus)
        ctx.identity_matrix()
        if overlay:
            overlay(ctx, S.T)


def ov_clinic4(ctx, Tf):
    if Tf < T[4].start:
        card_pop(ctx, Tf, T[3].start + .12, 540, 245, 920, 240, "GARM KAMRA", "VIRUS GHANTON ZINDA", ICE, 66, 36)
    else:
        card_pop(ctx, Tf, T[4].start + .02, 540, 245, 920, 240, "INFECTION", "BAAR BAAR GHOOMTA HAI", CORAL, 66, 36)


clinic_scene(T[3].start, T[5].start, "clinic: garm kamra", ov_clinic4, "whip",
             [(T[3].start, 525, 1140, 1.26, 0), (T[5].start, 540, 1155, 1.36, 0, "io")], show_virus=True)


@film.scene(T[5].start, T[6].start, name="water: immunity hero", trans="whip", td=.4)
def s5(ctx, t, S):
    wt.ocean(ctx, t, 0, "tropical")
    wt.particles(ctx, t, 55, seed=4, a=.30)
    wt.seabed(ctx, t, 1780, "reef")
    pat_rings(ctx, 540, 980, 430, t, "#E8FCFF", .18, 4)
    u = seg(t, .05, .5); k = max(.05, back_out(u))
    ctx.save(); ctx.translate(540, 980); ctx.scale(k, k)
    ell(ctx, 0, 0, 190, 190); fill(ctx, "#FFF1D6"); stroke(ctx, OUTL, 9)
    ctx.new_path(); ctx.move_to(0, 92); ctx.line_to(-72, 62); ctx.line_to(-72, -6)
    ctx.curve_to(-72, -54, -34, -78, 0, -92); ctx.curve_to(34, -78, 72, -54, 72, -6)
    ctx.line_to(72, 62); ctx.close_path()
    fill(ctx, MINT, .95); stroke(ctx, OUTL, 7)
    ctx.new_path(); ctx.move_to(-30, 2); ctx.line_to(-6, 26); ctx.line_to(36, -22)
    stroke(ctx, "#FFFFFF", 12); ctx.set_line_cap(1); ctx.stroke(); ctx.set_line_cap(0)
    ell(ctx, -62, -70, 16, 20); fill(ctx, OUTL); ell(ctx, 62, -70, 16, 20); fill(ctx, OUTL)
    ell(ctx, -68, -78, 5, 6); fill(ctx, "#FFFFFF", .9); ell(ctx, 56, -78, 5, 6); fill(ctx, "#FFFFFF", .9)
    ctx.new_path(); ctx.arc(0, -46, 40, .2, pi - .2); stroke(ctx, OUTL, 8); ctx.stroke()
    ctx.restore()
    for i, (vx, vy, ph) in enumerate([(230, 690, 0), (860, 760, .4), (200, 1290, .7), (880, 1310, .2)]):
        b = .5 + .5 * sin(t * 3 + ph)
        virus(ctx, vx + 14 * sin(t * 2 + i), vy + 14 * cos(t * 1.7 + i), 32, t, seed=i, c="#FF8A7A", a=.9)
        ctx.new_path(); ctx.arc(vx, vy, 58 + 28 * b, 0, TAU); stroke(ctx, "#E8FCFF", 4, .22 * (1 - b))
    pill_chip(ctx, "ASLI HERO", 540, 290, 44, DEEP, MINT, seg(t, .02, .3))
    text(ctx, "IMMUNITY", 540, 460, 132, "#FFFFFF", "display", align="center", bold=True, max_w=980, a=seg(t, .05, .35))
    pill_chip(ctx, "BODY KI SURAKSHA", 540, 1460, 42, DEEP, GOLD, seg(t, .2, .55))
    wt.bubbles(ctx, 540, 1600, t, t0=.05, n=12, seed=3, rise=180, spread=220)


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
    rrect(ctx, -w / 2, -h / 2 + 5, w, h, 30); fill(ctx, "#000000", .18)
    rrect(ctx, -w / 2, -h / 2, w, h, 30); fill(ctx, "#0E2A38", .95)
    rrect(ctx, -w / 2, -h / 2, w, h, 30); stroke(ctx, accent, 5)
    ix = -w / 2 + 130
    ell(ctx, ix, 0, 84, 84); fill(ctx, accent, .16); stroke(ctx, accent, 5)
    icon(ctx, kind, ix, 0, 44, accent)
    text(ctx, label, -w / 2 + 250, -18, 56, CREAM, "cond", bold=True, max_w=w - 320)
    text(ctx, value, -w / 2 + 250, 52, 48, accent, "display", bold=True, max_w=w - 320)
    seg_meter(ctx, -w / 2 + 250, h / 2 - 64, w - 310, score, t, seg(t, t0 + .2, t0 + .7), accent)
    ctx.restore()


@film.scene(T[6].start, T[7].start, name="patterns: 3 immunity pillars", trans="wipe", td=.5)
def s6(ctx, t, S):
    bg_fill(ctx, "#0B2230", "#124556")
    pat_dots(ctx, t, ICE, .08, gap=92)
    pat_waves(ctx, t, 1300, 1850, MINT, .10, 5)
    pill_chip(ctx, "IMMUNITY", 540, 190, 44, DEEP, MINT, seg(t, .0, .3))
    text(ctx, "3 MAZBOOT PILLARS", 540, 330, 84, CREAM, "display", align="center", bold=True, max_w=980, a=seg(t, .05, .35))
    ta = max(.8, T.at("neend") - T[6].start - 1.5)
    tb = max(ta + .5, T.at("paani") - T[6].start - 1.1)
    tc = max(tb + .5, T.at("protein") - T[6].start - 1.0)
    pillar_card(ctx, 540, 570, 920, 300, t, ta, "moon", "NEEND", "7-8 GHANTE", 80, ICE)
    pillar_card(ctx, 540, 915, 920, 300, t, tb, "drop", "PAANI", "8-10 GLASS", 75, MINT)
    pillar_card(ctx, 540, 1260, 920, 300, t, tc, "protein", "PROTEIN", "DAL, EGG, PANEER", 70, GOLD)
    pill_chip(ctx, "HAR DIN KA ROUTINE", 540, 1560, 42, DEEP, CORAL, seg(t, tc + .35, tc + .7))


def homeo_bottle(ctx, cx, cy, s, t, u=1.0):
    if u <= .01:
        return
    k = max(.05, back_out(u))
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s * k, s * k)
    rrect(ctx, -130, -110, 260, 330, 36); fill(ctx, "#C97A2B"); stroke(ctx, OUTL, 8)
    rrect(ctx, -112, -92, 28, 250, 14); fill(ctx, "#FFFFFF", .20)
    rrect(ctx, -128, 110, 256, 90, 28); fill(ctx, "#8F4E14", .42)
    rrect(ctx, -58, -200, 116, 96, 14); fill(ctx, "#D18A3A"); stroke(ctx, OUTL, 8)
    rrect(ctx, -74, -258, 148, 66, 20); fill(ctx, "#F4F1E8"); stroke(ctx, OUTL, 8)
    for i in range(4):
        xx = -50 + i * 33; ctx.move_to(xx, -246); ctx.line_to(xx, -204); stroke(ctx, "#C7D4E0", 4, .8)
    rrect(ctx, -98, -46, 196, 170, 18); fill(ctx, "#FFF6E0"); stroke(ctx, OUTL, 6)
    text(ctx, "HOMEOPATHY", 0, 4, 30, OUTL, "cond", align="center", bold=True, max_w=170, track=.04)
    text(ctx, "GLOBULES", 0, 44, 24, "#A67414", "mono", align="center", bold=True, max_w=170)
    ctx.new_path(); ctx.move_to(0, 96); ctx.curve_to(-34, 70, -22, 44, 0, 64); ctx.curve_to(22, 44, 34, 70, 0, 96); fill(ctx, CORAL)
    for i in range(6):
        gx = -72 + i * 29 + 4 * sin(t * 2.2 + i); gy = 88 + 6 * sin(t * 1.8 + i * 1.7)
        ell(ctx, gx, gy, 11, 11); fill(ctx, "#FFFDF5"); stroke(ctx, OUTL, 3)
    for i in range(7):
        ph = (t * 1.1 + i * .19) % 1.0; bx = -150 + i * 50 + 10 * sin(t * 1.5 + i)
        by = 268 - 110 * abs(sin(ph * pi))
        ell(ctx, bx, by, 13, 13); fill(ctx, "#FFFDF5", .95); stroke(ctx, OUTL, 3.5)
    ctx.move_to(-172, 286); ctx.line_to(172, 286); stroke(ctx, GOLD, 4, .7)
    ctx.restore()


@film.scene(T[7].start, T[8].start, name="clinic: homeopathy whole person", trans="fade", td=.5)
def s7(ctx, t, S):
    Tf = S.T
    bg_fill(ctx, "#101A38", "#0C2E3A")
    az.yantra_bg(ctx, 600, 1080, 560, t, a=.13, color=GOLD)
    pat_dots(ctx, t, GOLD, .07, gap=94, r0=2.5)
    pill_chip(ctx, "HOMEOPATHY", 540, 185, 44, DEEP, GOLD, seg(t, .0, .3))
    u_whole = seg(t, T.at("poora vyakti") - T[7].start - .15, T.at("poora vyakti") - T[7].start + .25)
    text(ctx, "SIRF SYMPTOM NAHI", 540, 315, 62, CREAM, "cond", align="center", bold=True, max_w=960, track=.04, a=seg(t, .15, .5) * (1 - u_whole))
    if u_whole > .01:
        k = max(.05, back_out(u_whole))
        ctx.save(); ctx.translate(540, 320); ctx.scale(k, k)
        text(ctx, "POORA VYAKTI", 0, 0, 92, GOLD, "display", align="center", bold=True, max_w=960)
        ctx.restore()
    # doctor presenting the homeopathy bottle
    ctx.new_path(); ctx.arc(690, 1120, 292, 0, TAU); stroke(ctx, GOLD, 3, .32)
    ctx.new_path(); ctx.arc(690, 1120, 336, 0, TAU); stroke(ctx, GOLD, 2, .18)
    fdoctor(ctx, 225, 1610, 0.70, Tf, mood="happy", pose="explain", pose_l="hip", face=1, look=(.35, -.05), talk=True)
    homeo_bottle(ctx, 690, 1120, 0.90, t, seg(t, .15, .6))
    tn = T.at("nature") - T[7].start - .12
    th = T.at("habits") - T[7].start - .12
    tk = T.at("kamzori") - T[7].start - .12
    pill_chip(ctx, "NATURE", 365, 1520, 40, "#123B4A", ICE, seg(t, tn, tn + .3))
    pill_chip(ctx, "HABITS", 600, 1520, 40, "#123B4A", MINT, seg(t, th, th + .3))
    pill_chip(ctx, "KAMZORI", 835, 1520, 40, "#123B4A", "#FF9B7A", seg(t, tk, tk + .3))


def home_world(ctx, Tf):
    sc.draw("living_room", ctx, Tf, night=False)
    # snow in the living-room window (window rect approx 610..1020 x 480..840)
    ctx.save(); ctx.rectangle(614, 484, 404, 352); ctx.clip()
    r = rng(31)
    for i in range(20):
        sx = 614 + (r.uniform(0, 404) + 9 * math.sin(Tf * .9 + i)) % 404
        sy = 484 + ((r.uniform(0, 352) + Tf * r.uniform(22, 44)) % 352)
        ell(ctx, sx, sy, r.uniform(2, 4), r.uniform(2, 4)); fill(ctx, "#FFFFFF", .9)
    ctx.restore()
    bx, by = 640, FY - 118
    ctx.new_path(); ctx.arc(bx, by, 62, 0, pi); ctx.close_path(); fill(ctx, "#F4F1E8"); stroke(ctx, OUTL, 6)
    for i in range(3):
        ph = (Tf * .8 + i * .33) % 1.0
        yy = by - 24 - 90 * ph; xx = bx + 16 * sin(Tf * 2 + i * 1.7)
        ell(ctx, xx, yy, 10 + 16 * ph, 8 + 12 * ph); fill(ctx, "#FFFFFF", .35 * (1 - ph))
    mood = st.mood_at("tired", "happy", seg(Tf, T[9].start, T[9].start + .7))
    st.person(ctx, 380, FY, 1.12, Tf, "hero", 1, mood, hands=dict(r="hold_up"), look=(.3, -.05), sit=True,
              hold=lambda c, hx, hy: st.cup(c, hx, hy, Tf), rim=None)


def ov_home8(ctx, Tf):
    pill_chip(ctx, "GARAM PAANI", 240, 270, 38, DEEP, ICE, seg(Tf, T[8].start + .35, T[8].start + .65))
    ts = T.at("steam") - .1
    pill_chip(ctx, "STEAM", 540, 270, 38, DEEP, MINT, seg(Tf, ts, ts + .3))
    ta = T.at("aaram") - .1
    pill_chip(ctx, "AARAM", 830, 270, 38, DEEP, GOLD, seg(Tf, ta, ta + .3))
    card_pop(ctx, Tf, T[9].start + .05, 540, 1470, 920, 200, "DAWA", "DOCTOR KI SALAH SE", GOLD, 60, 36)


def home_scene(t0, t1, name, trans):
    cam = Cam([(0, 500, 1220, 1.28, 0), (t1 - t0, 520, 1250, 1.42, 0, "io")], hand=3)

    @film.scene(t0, t1, name=name, trans=trans, td=.5)
    def s(ctx, t, S):
        cam.apply(ctx, t)
        home_world(ctx, S.T)
        ctx.identity_matrix()
        ov_home8(ctx, S.T)


home_scene(T[8].start, T[10].start, "stickman: home comfort", "fade")


@film.scene(T[10].start, T[11].start, name="board: 4 red flags", trans="whip", td=.5)
def s9(ctx, t, S):
    B.draw(ctx, S.T, cam9)


def ov_urgent(ctx, Tf):
    card_pop(ctx, Tf, T[11].start + .08, 540, 250, 920, 240, "TURANT", "DOCTOR SE MILO", CORAL, 74, 40)


clinic_scene(T[11].start, T[12].start, "clinic: turant doctor", ov_urgent, "push",
             [(T[11].start, 295, 1130, 1.50, 0), (T[12].start, 310, 1150, 1.64, 0, "io")],
             mood="worried", pose="point")


@film.scene(T[12].start, T[14].start, name="cta: follow like dm", trans="zoom", td=.5)
def s11(ctx, t, S):
    Tf = S.T
    bg_fill(ctx, "#0B2230", "#123B4A")
    az.yantra_bg(ctx, 540, 700, 470, t, a=.12, color=GOLD)
    pat_dots(ctx, t, GOLD, .08, gap=92, r0=2.5)
    # platform
    ell(ctx, 540, 1120, 250, 44); fill(ctx, "#0A1E2B", .85); stroke(ctx, GOLD, 4, .7)
    fdoctor(ctx, 540, 1120, 0.78, Tf, mood="happy", pose="wave", pose_l="hip", face=1, look=(0, -.05), talk=False)
    pill_chip(ctx, "FOLLOW KARO", 540, 1215, 42, DEEP, GOLD, seg(Tf, T.at("follow karo") - .05, T.at("follow karo") + .25))
    text(ctx, "DR. S MAHA PATRA", 540, 1330, 88, GOLD, "display", align="center", bold=True, max_w=980, a=seg(Tf, T.at("follow karo") + .1, T.at("follow karo") + .45))
    pill_chip(ctx, "LIKE KARO", 320, 1435, 38, DEEP, ICE, seg(Tf, T.at("like karo") - .08, T.at("like karo") + .22))
    pill_chip(ctx, "FOLLOW", 700, 1435, 38, DEEP, MINT, seg(Tf, T.at("like karo") + .25, T.at("like karo") + .55))
    pill_chip(ctx, "PERSONAL CONSULTATION? DM KARO", 540, 1535, 36, DEEP, CORAL, seg(Tf, T.at("personal consultation") - .15, T.at("personal consultation") + .2))


@film.scene(T[14].start, END, name="board: disclaimer", trans="fade", td=.6)
def s12(ctx, t, S):
    B.draw(ctx, S.T, cam12)
    ctx.identity_matrix()
    pat_snow(ctx, S.T, 24, "#FFFFFF", .20, seed=11)


# ================================================================== sound
film.voice("voice.mp3")
film.bed("wind", 0, T[2].start, .40)
film.bed("room", T[3].start, T[5].start, .50)
film.bed("underwater", T[5].start, T[6].start, .50)
film.bed("room", T[6].start, T[7].start, .32)
film.bed("warm", T[7].start, T[8].start, .25)
film.bed("room", T[8].start, T[10].start, .45)
film.bed("drone", T[10].start, T[11].start, .38)
film.bed("room", T[11].start, T[12].start, .45)
film.bed("warm", T[12].start, END, .25)

for tt in (T[2].start, SPLIT, T[3].start, T[5].start, T[6].start, T[7].start, T[8].start, T[10].start, T[11].start, T[12].start, T[14].start):
    film.cue(tt - .04, "whoosh", gain=.40)
film.cue(T.at("har ghar") - .05, "stamp", gain=.55)
film.cue(T.at("khansi", 1) - .05, "scratch", dur=.4, gain=.38)
film.cue(T.at("band naak") - .05, "scratch", dur=.4, gain=.38)
film.cue(T.at("bukhar") - .05, "scratch", dur=.4, gain=.38)
film.cue(T[5].start + .05, "bubbles", gain=.42)
film.cue(T[6].start + .6, "pop", gain=.38)
film.cue(T.at("neend") - .9, "pop", gain=.34)
film.cue(T.at("paani") - .45, "pop", gain=.34)
film.cue(T.at("protein") - .4, "pop", gain=.34)
film.cue(T[7].start + .3, "chime", gain=.32)
film.cue(T.at("nature") - .05, "ding", gain=.28)
film.cue(T.at("habits") - .05, "ding", gain=.28)
film.cue(T.at("kamzori") - .05, "ding", gain=.28)
film.cue(T[8].start + .4, "pop", gain=.32)
film.cue(T.at("steam") - .05, "whoosh", dur=.3, gain=.28)
film.cue(T[9].start + .05, "ding", gain=.32)
film.cue(T[10].start + .55, "stamp", gain=.52)
film.cue(T[11].start + .08, "impact", weight=.58)
film.cue(T.at("follow karo") - .05, "pop", gain=.38)
film.cue(T.at("like karo") - .05, "pop", gain=.36)
film.cue(T.at("personal consultation") - .12, "ding", gain=.34)
film.cue(T[14].start + 1.05, "ding", gain=.32)

if __name__ == "__main__":
    film.run()
