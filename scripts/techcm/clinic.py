"""Reusable Dr. S Maha Patra Medical & Homeopathy 2D Editorial Asset Kit.

Flat-vector, crisp low-glow illustrations designed for 9:16 portrait Shorts (1080x1920)
and future health/homeopathy explainer videos on the DR. S MAHA PATRA channel.
Zero external dependencies beyond techcm.core.
"""
import math
from math import sin, cos, pi, radians
from .core import (
    TAU, clamp, lerp, seg, ease_io, back_out, rng,
    poly, spline_pts, rrect, ell, fill, stroke, lin, rad,
    text, text_w, wrap,
)
from . import core as C

# Crisp modern medical editorial palette (clean, warm, trustworthy)
PAL = dict(
    navy="#0D2538",
    navy_deep="#081A28",
    navy_mid="#143A52",
    teal="#1B7F86",
    teal_d="#125B61",
    teal_l="#48B3B5",
    mint="#5CD6B8",
    ice="#7FD3F7",
    ice_l="#D9F3FF",
    gold="#F2B84B",
    gold_d="#C48A20",
    cream="#FCF7ED",
    paper="#FFFDF8",
    coral="#EE6352",
    coral_d="#C44132",
    rose="#F2A49E",
    wall_top="#EFF6F3",
    wall_bot="#DCEBE6",
    sage="#82A99D",
    sage_l="#6CA584",
    sage_d="#4B7B5F",
    wood="#A57249",
    wood_d="#7A4F30",
    wood_l="#C9996F",
    ink="#1E2830",
    skin="#E2AE88",
    skin_d="#C48960",
    skin_l="#F0C5A4",
    blush="#E98F78",
    lips="#BA5B55",
    hair="#241915",
    hair_hi="#4E382E",
    coat="#FFFFFF",
    coat_sh="#E3ECF0",
    pat_kurta="#C96D51",
    pat_kurta_d="#9E4F37",
    pat_dupatta="#F7E5C8",
    trousers="#263747",
    glasses="#3A2820",
    bindi="#9B2335",
)


# ------------------------------------------------------------------ shared helpers
def clean_bg(ctx, top=PAL["navy_deep"], bot=PAL["navy_mid"]):
    ctx.set_source(lin(0, 0, 0, C.H, [(0, top), (1, bot)]))
    ctx.rectangle(0, 0, C.W, C.H)
    ctx.fill()


def dot_grid(ctx, t, color=PAL["ice"], a=0.06, gap=92, r0=2.6):
    rows = int(C.H / gap) + 2
    cols = int(C.W / gap) + 2
    for j in range(rows):
        for i in range(cols):
            x = i * gap + (gap * 0.5 if j % 2 else 0) + 5 * sin(t * 0.4 + j * 0.35)
            y = (j * gap + t * 6) % (C.H + gap)
            k = 0.6 + 0.4 * sin(t * 1.1 + i * 0.65 + j * 0.85)
            ell(ctx, x, y, r0, r0)
            fill(ctx, color, a * k)


def soft_rings(ctx, cx, cy, r, t, color=PAL["ice"], a=0.14, n=4):
    for i in range(n):
        rr = r * (i + 1) / n + 4 * sin(t * 1.3 + i)
        ctx.new_path()
        ctx.arc(cx, cy, rr, 0, TAU)
        stroke(ctx, color, 2.5, a * (1 - i / (n + 1.2)))


def snow_drift(ctx, t, n=26, color="#FFFFFF", a=0.26, seed=5):
    r = rng(seed)
    for i in range(n):
        x0, sp, ph, rr = r.uniform(0, C.W), r.uniform(28, 72), r.uniform(0, 6.2), r.uniform(1.8, 4.2)
        x = (x0 + 16 * sin(t * 0.7 + ph)) % C.W
        y = (r.uniform(0, C.H) + t * sp) % C.H
        ell(ctx, x, y, rr, rr)
        fill(ctx, color, a * (0.55 + 0.45 * sin(t * 1.2 + ph)))


def botanic_ring(ctx, cx, cy, r, t, color=PAL["gold"], a=0.14, petals=12):
    """Subtle refined geometric-botanical emblem for homeopathy / brand slides."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(t * 0.04)
    ctx.new_path(); ctx.arc(0, 0, r, 0, TAU); stroke(ctx, color, 2.5, a)
    ctx.new_path(); ctx.arc(0, 0, r * 0.86, 0, TAU); stroke(ctx, color, 1.5, a * 0.7)
    for i in range(petals):
        ang = i * TAU / petals
        ctx.save()
        ctx.rotate(ang)
        ctx.move_to(0, -r * 0.56)
        ctx.curve_to(r * 0.14, -r * 0.74, r * 0.12, -r * 0.90, 0, -r * 0.98)
        ctx.curve_to(-r * 0.12, -r * 0.90, -r * 0.14, -r * 0.74, 0, -r * 0.56)
        stroke(ctx, color, 2.0, a * 0.85)
        ell(ctx, 0, -r * 1.04, 3.5, 3.5)
        fill(ctx, color, a * 0.8)
        ctx.restore()
    ctx.restore()


# ------------------------------------------------------------------ crisp vector icons
def med_icon(ctx, kind, cx, cy, r, color=PAL["teal"]):
    """Clean editorial vector icon set centered at (cx, cy) inside radius r."""
    ctx.save()
    ctx.translate(cx, cy)
    ink = PAL["ink"]
    if kind == "moon":
        ctx.new_path()
        ctx.arc(0, 0, r * 0.74, radians(45), radians(315))
        ctx.arc_negative(r * 0.36, -r * 0.06, r * 0.62, radians(258), radians(102))
        ctx.close_path()
        fill(ctx, color)
        for sx, sy, sr in ((r * 0.52, -r * 0.52, r * 0.12), (r * 0.74, -r * 0.12, r * 0.08)):
            ell(ctx, sx, sy, sr, sr); fill(ctx, color, 0.9)
    elif kind == "drop":
        ctx.new_path()
        ctx.move_to(0, -r * 0.88)
        ctx.curve_to(r * 0.76, -r * 0.08, r * 0.78, r * 0.66, 0, r * 0.86)
        ctx.curve_to(-r * 0.78, r * 0.66, -r * 0.76, -r * 0.08, 0, -r * 0.88)
        ctx.close_path()
        fill(ctx, color)
        ell(ctx, -r * 0.22, r * 0.18, r * 0.12, r * 0.24)
        fill(ctx, "#FFFFFF", 0.55)
    elif kind == "protein":
        # balanced bowl with dal, egg half, paneer cube
        ctx.new_path()
        ctx.arc(0, r * 0.14, r * 0.74, 0, pi)
        ctx.close_path()
        fill(ctx, color)
        rrect(ctx, -r * 0.78, r * 0.04, r * 1.56, r * 0.14, r * 0.07)
        fill(ctx, PAL["cream"])
        # egg half
        ell(ctx, -r * 0.26, -r * 0.14, r * 0.28, r * 0.22); fill(ctx, "#FFFFFF")
        ell(ctx, -r * 0.26, -r * 0.12, r * 0.13, r * 0.11); fill(ctx, PAL["gold"])
        # paneer cubes
        rrect(ctx, r * 0.12, -r * 0.34, r * 0.30, r * 0.26, r * 0.05); fill(ctx, PAL["cream"])
        rrect(ctx, r * 0.26, -r * 0.16, r * 0.28, r * 0.22, r * 0.05); fill(ctx, "#F3E5C8")
        # dal spoon handle
        ctx.move_to(r * 0.42, -r * 0.12); ctx.line_to(r * 0.68, -r * 0.56); stroke(ctx, PAL["cream"], r * 0.11)
    elif kind == "thermo":
        rrect(ctx, -r * 0.20, -r * 0.78, r * 0.40, r * 1.18, r * 0.20)
        fill(ctx, "#FFFFFF"); stroke(ctx, color, max(3, r * 0.11))
        ell(ctx, 0, r * 0.46, r * 0.36, r * 0.36)
        fill(ctx, color)
        rrect(ctx, -r * 0.08, -r * 0.34, r * 0.16, r * 0.80, r * 0.08)
        fill(ctx, color)
        for ty in (-r * 0.50, -r * 0.26, -r * 0.02):
            ctx.move_to(r * 0.22, ty); ctx.line_to(r * 0.42, ty); stroke(ctx, color, max(2.5, r * 0.09))
    elif kind == "lungs":
        # trachea + two rounded lungs
        rrect(ctx, -r * 0.09, -r * 0.76, r * 0.18, r * 0.56, r * 0.08); fill(ctx, color)
        for sgn in (-1, 1):
            ctx.new_path()
            ctx.move_to(sgn * r * 0.08, -r * 0.24)
            ctx.curve_to(sgn * r * 0.44, -r * 0.46, sgn * r * 0.82, -r * 0.16, sgn * r * 0.76, r * 0.42)
            ctx.curve_to(sgn * r * 0.70, r * 0.78, sgn * r * 0.26, r * 0.74, sgn * r * 0.14, r * 0.48)
            ctx.curve_to(sgn * r * 0.08, r * 0.26, sgn * r * 0.08, -r * 0.02, sgn * r * 0.08, -r * 0.24)
            ctx.close_path()
            fill(ctx, color, 0.92)
    elif kind == "heart_pulse":
        ctx.new_path()
        ctx.move_to(0, r * 0.70)
        ctx.curve_to(-r * 0.82, r * 0.16, -r * 0.86, -r * 0.58, -r * 0.36, -r * 0.62)
        ctx.curve_to(-r * 0.12, -r * 0.64, -r * 0.02, -r * 0.44, 0, -r * 0.32)
        ctx.curve_to(r * 0.02, -r * 0.44, r * 0.12, -r * 0.64, r * 0.36, -r * 0.62)
        ctx.curve_to(r * 0.86, -r * 0.58, r * 0.82, r * 0.16, 0, r * 0.70)
        ctx.close_path()
        fill(ctx, color)
        pts = [(-r * 0.58, 0), (-r * 0.26, 0), (-r * 0.12, -r * 0.30), (r * 0.08, r * 0.26), (r * 0.24, 0), (r * 0.58, 0)]
        poly(ctx, pts, False)
        stroke(ctx, "#FFFFFF", max(3, r * 0.12))
    elif kind == "alert_drop":
        ctx.new_path()
        ctx.move_to(0, -r * 0.80)
        ctx.curve_to(r * 0.72, -r * 0.06, r * 0.72, r * 0.68, 0, r * 0.82)
        ctx.curve_to(-r * 0.72, r * 0.68, -r * 0.72, -r * 0.06, 0, -r * 0.80)
        ctx.close_path()
        fill(ctx, color)
        rrect(ctx, -r * 0.09, -r * 0.22, r * 0.18, r * 0.52, r * 0.09); fill(ctx, "#FFFFFF")
        ell(ctx, 0, r * 0.48, r * 0.10, r * 0.10); fill(ctx, "#FFFFFF")
    elif kind == "leaf":
        ctx.new_path()
        ctx.move_to(0, r * 0.76)
        ctx.curve_to(-r * 0.76, r * 0.34, -r * 0.68, -r * 0.48, r * 0.38, -r * 0.78)
        ctx.curve_to(r * 0.76, -r * 0.08, r * 0.60, r * 0.62, 0, r * 0.76)
        ctx.close_path()
        fill(ctx, color)
        ctx.move_to(-r * 0.10, r * 0.62); ctx.curve_to(0, r * 0.10, r * 0.12, -r * 0.28, r * 0.32, -r * 0.62)
        stroke(ctx, "#FFFFFF", max(2.5, r * 0.09), 0.75)
    elif kind == "clock":
        ctx.new_path(); ctx.arc(0, 0, r * 0.76, 0, TAU); stroke(ctx, color, max(3.5, r * 0.13))
        ctx.move_to(0, -r * 0.44); ctx.line_to(0, 0); ctx.line_to(r * 0.32, r * 0.18)
        stroke(ctx, color, max(3.5, r * 0.13))
    elif kind == "shield":
        ctx.new_path()
        ctx.move_to(0, -r * 0.80); ctx.line_to(r * 0.68, -r * 0.48); ctx.line_to(r * 0.56, r * 0.20)
        ctx.curve_to(r * 0.42, r * 0.58, r * 0.16, r * 0.76, 0, r * 0.86)
        ctx.curve_to(-r * 0.16, r * 0.76, -r * 0.42, r * 0.58, -r * 0.56, r * 0.20)
        ctx.line_to(-r * 0.68, -r * 0.48); ctx.close_path()
        fill(ctx, color)
        ctx.move_to(-r * 0.24, r * 0.02); ctx.line_to(-r * 0.05, r * 0.22); ctx.line_to(r * 0.30, -r * 0.20)
        stroke(ctx, "#FFFFFF", max(3.5, r * 0.14))
    elif kind == "heart":
        ctx.new_path()
        ctx.move_to(0, r * 0.66)
        ctx.curve_to(-r * 0.82, r * 0.12, -r * 0.84, -r * 0.58, -r * 0.36, -r * 0.60)
        ctx.curve_to(-r * 0.10, -r * 0.62, 0, -r * 0.38, 0, -r * 0.26)
        ctx.curve_to(0, -r * 0.38, r * 0.10, -r * 0.62, r * 0.36, -r * 0.60)
        ctx.curve_to(r * 0.84, -r * 0.58, r * 0.82, r * 0.12, 0, r * 0.66)
        ctx.close_path()
        fill(ctx, color)
    elif kind == "plus":
        rrect(ctx, -r * 0.18, -r * 0.68, r * 0.36, r * 1.36, r * 0.12); fill(ctx, color)
        rrect(ctx, -r * 0.68, -r * 0.18, r * 1.36, r * 0.36, r * 0.12); fill(ctx, color)
    elif kind == "chat":
        rrect(ctx, -r * 0.72, -r * 0.54, r * 1.44, r * 0.94, r * 0.28); fill(ctx, color)
        poly(ctx, [(-r * 0.36, r * 0.34), (-r * 0.46, r * 0.72), (-r * 0.04, r * 0.36)]); fill(ctx, color)
        for dx in (-r * 0.30, 0, r * 0.30):
            ell(ctx, dx, -r * 0.07, r * 0.10, r * 0.10); fill(ctx, PAL["navy_deep"])
    elif kind == "check":
        ctx.new_path(); ctx.arc(0, 0, r * 0.78, 0, TAU); fill(ctx, color)
        ctx.move_to(-r * 0.32, r * 0.04); ctx.line_to(-r * 0.06, r * 0.28); ctx.line_to(r * 0.36, -r * 0.24)
        stroke(ctx, "#FFFFFF", max(3.5, r * 0.16))
    elif kind == "steam":
        for i, dx in enumerate((-r * 0.36, 0, r * 0.36)):
            ctx.move_to(dx, r * 0.42)
            ctx.curve_to(dx - r * 0.18, r * 0.06, dx + r * 0.18, -r * 0.22, dx, -r * 0.62)
            stroke(ctx, color, max(3.0, r * 0.12))
    elif kind == "cup":
        rrect(ctx, -r * 0.52, -r * 0.22, r * 0.96, r * 0.88, r * 0.18); fill(ctx, color)
        ctx.new_path(); ctx.arc(r * 0.44, r * 0.22, r * 0.24, -pi / 2, pi / 2); stroke(ctx, color, max(3.5, r * 0.14))
        for dx in (-r * 0.22, r * 0.06):
            ctx.move_to(dx, -r * 0.38); ctx.curve_to(dx - r * 0.10, -r * 0.54, dx + r * 0.10, -r * 0.68, dx, -r * 0.82)
            stroke(ctx, color, max(2.5, r * 0.09), 0.75)
    elif kind == "bed":
        rrect(ctx, -r * 0.76, r * 0.02, r * 1.52, r * 0.42, r * 0.12); fill(ctx, color)
        rrect(ctx, -r * 0.76, -r * 0.38, r * 0.20, r * 0.92, r * 0.08); fill(ctx, color)
        rrect(ctx, r * 0.56, -r * 0.14, r * 0.20, r * 0.68, r * 0.08); fill(ctx, color)
        rrect(ctx, -r * 0.48, -r * 0.20, r * 0.42, r * 0.24, r * 0.10); fill(ctx, PAL["cream"])
    ctx.restore()


# ------------------------------------------------------------------ clean UI components (zero glow clutter)
def ui_pill(ctx, s, cx, y, fs, bg, fg, u=1.0, border=None, icon_kind=None, pad_x=34):
    if u <= 0.01:
        return
    h = int(fs * 1.88)
    tw = text_w(ctx, s, "cond", fs, bold=True, track=0.04)
    iw = fs * 1.15 if icon_kind else 0
    w = tw + pad_x * 2 + iw
    k = max(0.05, back_out(clamp(u)))
    ctx.save()
    ctx.translate(cx, y)
    ctx.scale(k, k)
    rrect(ctx, -w / 2, -h / 2 + 5, w, h, h / 2); fill(ctx, "#000000", 0.18)
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2); fill(ctx, bg, 0.98)
    if border:
        rrect(ctx, -w / 2, -h / 2, w, h, h / 2); stroke(ctx, border, 3.5)
    tx = iw * 0.5
    if icon_kind:
        med_icon(ctx, icon_kind, -w / 2 + pad_x + fs * 0.36, 0, fs * 0.48, fg)
    text(ctx, s, tx, fs * 0.34, fs, fg, "cond", align="center", bold=True, track=0.04, max_w=C.W - 100)
    ctx.restore()


def ui_card(ctx, x, y, w, h, u=1.0, bg=PAL["navy_deep"], accent=PAL["gold"], radius=28, stroke_lw=4, shadow_a=0.22):
    """Draw a clean rounded panel; returns True if visible so caller can render content."""
    if u <= 0.01:
        return False
    k = max(0.05, back_out(clamp(u)))
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    rrect(ctx, -w / 2, -h / 2 + 8, w, h, radius); fill(ctx, "#000000", shadow_a)
    rrect(ctx, -w / 2, -h / 2, w, h, radius); fill(ctx, bg, 0.98)
    if accent:
        rrect(ctx, -w / 2, -h / 2, w, h, radius); stroke(ctx, accent, stroke_lw)
    ctx.restore()
    return True


def ui_header_card(ctx, t, t0, cx, cy, w, h, title, sub, accent=PAL["gold"], bg=PAL["navy_deep"], fg="#FFFFFF"):
    u = seg(t, t0, t0 + 0.40)
    if u <= 0.01:
        return
    k = max(0.05, back_out(clamp(u)))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    rrect(ctx, -w / 2, -h / 2 + 8, w, h, 30); fill(ctx, "#000000", 0.22)
    rrect(ctx, -w / 2, -h / 2, w, h, 30); fill(ctx, bg, 0.98)
    rrect(ctx, -w / 2, -h / 2, w, h, 30); stroke(ctx, accent, 4)
    # slim accent bar top center
    rrect(ctx, -90, -h / 2 + 18, 180, 7, 3.5); fill(ctx, accent)
    text(ctx, title, 0, 8, 76, fg, "display", align="center", bold=True, max_w=w - 64)
    text(ctx, sub, 0, 56, 31, accent, "cond", align="center", bold=True, track=0.09, max_w=w - 64)
    ctx.restore()


def seg_meter(ctx, x, y, w, score, t, u=1.0, color=PAL["mint"], h=24, bg_track="#FFFFFF"):
    if u <= 0.01:
        return
    n = 10
    gap = 9
    bw = (w - gap * (n - 1)) / n
    on = int(round(clamp(score / 100.0) * n))
    for i in range(n):
        uu = clamp(u * 1.4 - i * 0.06)
        xx = x + i * (bw + gap)
        rrect(ctx, xx, y, bw, h, h * 0.32)
        if i < on:
            fill(ctx, color, 0.95 * uu)
        else:
            fill(ctx, bg_track, 0.14 * uu)


# ------------------------------------------------------------------ crisp virus orb
def virus_orb(ctx, x, y, r, t, seed=0, palette="coral", a=1.0):
    if palette == "coral":
        body, hi, dark = "#F06455", "#FF9A8B", "#B3372A"
    else:
        body, hi, dark = "#4CC9A4", "#98F0D2", "#227D63"
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(t * 0.55 + seed * 1.3)
    # spikes first so body overlaps cleanly
    for i in range(10):
        ang = i * TAU / 10
        x1, y1 = cos(ang) * r * 0.85, sin(ang) * r * 0.85
        x2, y2 = cos(ang) * r * 1.24, sin(ang) * r * 1.24
        ctx.move_to(x1, y1); ctx.line_to(x2, y2); stroke(ctx, dark, max(3.5, r * 0.18), a)
        ell(ctx, x2, y2, r * 0.17, r * 0.17); fill(ctx, body, a)
        ell(ctx, x2 - r * 0.04, y2 - r * 0.04, r * 0.07, r * 0.07); fill(ctx, hi, a * 0.85)
    # body with subtle sphere shading
    ctx.new_path(); ctx.arc(0, 0, r, 0, TAU)
    ctx.set_source(rad(-r * 0.24, -r * 0.24, r * 0.08, r * 1.15, [(0, hi, a), (0.52, body, a), (1, dark, a)]))
    ctx.fill()
    ctx.new_path(); ctx.arc(0, 0, r, 0, TAU); stroke(ctx, dark, max(2.0, r * 0.09), a * 0.85)
    # tiny surface dots
    for dx, dy, dr in ((-0.32, -0.22, 0.16), (0.28, -0.10, 0.12), (-0.08, 0.32, 0.14)):
        ell(ctx, dx * r, dy * r, dr * r, dr * r); fill(ctx, dark, 0.28 * a)
    ctx.restore()


# ------------------------------------------------------------------ Dr. S Maha Patra (redesigned female doctor!)
def _ik2(S, T, l1, l2, bend=1):
    dx, dy = T[0] - S[0], T[1] - S[1]
    dist = math.hypot(dx, dy) or 1e-6
    dd = min(dist, l1 + l2 - 0.5)
    a = math.acos(clamp((l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd), -1, 1))
    base = math.atan2(dy, dx) + a * bend
    elbow = (S[0] + cos(base) * l1, S[1] + sin(base) * l1)
    hand = (S[0] + dx / dist * dd, S[1] + dy / dist * dd)
    return elbow, hand


def _graceful_hand(ctx, x, y, ang, mode="open", scale=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(scale, scale)
    sk = "#FCE6D7"
    sk_d = "#EBC3AE"
    out = "#9A6A5B"
    rrect(ctx, -6, -8, 16, 16, 6); fill(ctx, sk)
    if mode == "point":
        # soft dainty pointing hand matching reference
        ell(ctx, 12, 2, 13, 10); fill(ctx, sk, keep=True); stroke(ctx, out, 2.4)
        rrect(ctx, 14, -9, 25, 8.5, 4.2); fill(ctx, sk, keep=True); stroke(ctx, out, 2.2)
        ell(ctx, 16, 9, 8, 5); fill(ctx, sk_d, keep=True); stroke(ctx, out, 2.0)
        rrect(ctx, 5, -11, 13, 7.5, 3.8); fill(ctx, sk, keep=True); stroke(ctx, out, 2.0)
    elif mode in ("wave", "open", "explain"):
        ctx.save(); ctx.translate(6, -8); ctx.rotate(-0.65)
        rrect(ctx, -2, -4.5, 18, 8.5, 4.2); fill(ctx, sk, keep=True); stroke(ctx, out, 2.2); ctx.restore()
        for ang_f, ln in ((-0.26, 21), (-0.06, 24), (0.14, 22), (0.34, 17)):
            ctx.save(); ctx.translate(14, ang_f * 15); ctx.rotate(ang_f)
            rrect(ctx, 0, -4.2, ln, 8.0, 4.0); fill(ctx, sk, keep=True); stroke(ctx, out, 2.0); ctx.restore()
        ell(ctx, 11, 0, 14, 11.5); fill(ctx, sk, keep=True); stroke(ctx, out, 2.4)
    else:
        ell(ctx, 11, 0, 13, 10.5); fill(ctx, sk, keep=True); stroke(ctx, out, 2.4)
    ctx.restore()


def _dr_arm(ctx, S, T, bend, pose="rest", t=0.0):
    out = "#8C8580"
    sleeve_sh = "#C4DDF0"
    E, Hd = _ik2(S, T, 78, 76, bend)
    # white coat sleeve with soft taupe outline & sky-blue inner cuff shadow (reference style!)
    for a, b in ((S, E), (E, Hd)):
        ctx.move_to(*a); ctx.line_to(*b); stroke(ctx, out, 40)
    for a, b in ((S, E), (E, Hd)):
        ctx.move_to(*a); ctx.line_to(*b); stroke(ctx, "#FFFFFF", 33)
    # soft light-blue inner sleeve shading on forearm
    ctx.move_to(E[0], E[1] + 5); ctx.line_to(Hd[0], Hd[1] + 5); stroke(ctx, sleeve_sh, 10, 0.72)
    # neat sleeve cuff edge
    dx, dy = Hd[0] - E[0], Hd[1] - E[1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    cx, cy = Hd[0] - ux * 10, Hd[1] - uy * 10
    ctx.move_to(cx + px * 16, cy + py * 16); ctx.line_to(cx - px * 16, cy - py * 16); stroke(ctx, out, 3.0)
    ang = math.atan2(dy, dx)
    if pose == "wave":
        ang += -0.22 + 0.16 * sin(t * 4.8)
    mode = "point" if pose == "point" else ("wave" if pose == "wave" else ("open" if pose in ("explain", "open", "heart") else "rest"))
    _graceful_hand(ctx, Hd[0], Hd[1], ang, mode=mode, scale=0.96)


def _dr_pose_target(pose, side, t):
    if side < 0:
        if pose == "clipboard":
            return (-46, -342)
        if pose == "heart":
            return (-24, -402)
        if pose == "explain":
            return (-124, -360)
        return (-98, -318)
    # right/front arm
    if pose == "explain":
        return (156 + 5 * sin(t * 1.6), -376 + 4 * cos(t * 1.4))
    if pose == "point":
        return (168, -438 + 3 * sin(t * 1.6))
    if pose == "wave":
        return (132 + 7 * sin(t * 4.8), -496 + 4 * cos(t * 4.8))
    if pose == "heart":
        return (14, -402)
    if pose == "clipboard":
        return (44, -342)
    return (98, -318)


def _dr_head(ctx, t, mood="happy", mouth=0.0, blink_at=None, look=(0, 0), bindi=False, glasses=False):
    """Upper-half portrait inspired by user's reference: bigger charming face, short neck,
    warm chestnut wavy shoulder-length bob, expressive sparkling brown eyes, soft warm lines.
    """
    hair_c = "#8A4A3D"
    hair_d = "#5C2E25"
    hair_l = "#B46D5E"
    skin = "#FCE6D7"
    skin_d = "#EBC4AF"
    skin_out = "#825447"
    lip_c = "#D1716D"

    if blink_at is not None:
        bt = 0.08 if any(0 <= t - b < 0.13 for b in blink_at) else 1.0
    else:
        ph = (t + 0.7) % 3.8
        bt = 0.08 if ph < 0.11 else 1.0

    # calm gentle poise (zero pot-shaking!)
    tilt = 0.018 * sin(t * 0.75) + (0.010 * sin(t * 2.2) if mouth > 0.25 else 0)
    bob = 0.8 * sin(t * 1.7)
    ctx.save()
    # Positioned slightly above collar so short natural neck & blue shirt collar show cleanly!
    ctx.translate(0, -562 + bob)
    ctx.rotate(tilt)

    # ---- BACK WAVY CHESTNUT BOB (sits softly along jaw/shoulders without covering blue collar!)
    bob_back = [
        (-66, -16), (-72, -52), (-50, -86), (0, -96), (50, -86), (72, -52), (68, -14),
        (78, 16), (92, 42), (82, 62), (60, 68), (38, 56),
        (26, 48), (-26, 48), (-38, 56), (-60, 68), (-82, 62), (-92, 42), (-78, 16),
    ]
    poly(ctx, spline_pts(bob_back, 10, True))
    fill(ctx, "#72392F", keep=True)
    stroke(ctx, hair_d, 3.6)

    # ---- ears (tucked cleanly beneath hair curls, subtle rosy inner ear!)
    for sgn in (-1, 1):
        ell(ctx, sgn * 56, 12, 11, 16); fill(ctx, skin, keep=True); stroke(ctx, skin_out, 2.8)
        ell(ctx, sgn * 56, 13, 5.5, 8.5); fill(ctx, "#F3C3B5", 0.7)

    # ---- LARGER, SOFT, FULLER FACE (matches reference face-to-shoulder proportion!)
    face_pts = [
        (-56, -24), (-52, -56), (0, -70), (52, -56), (56, -24),
        (54, 16), (40, 44), (16, 60), (0, 63), (-16, 60), (-40, 44), (-54, 16),
    ]
    poly(ctx, spline_pts(face_pts, 12, True))
    ctx.set_source(rad(-10, -18, 6, 78, [(0, "#FFF2E8"), (0.72, skin), (1, skin_d)]))
    ctx.fill()
    poly(ctx, spline_pts(face_pts, 12, True)); stroke(ctx, skin_out, 3.0)

    # soft rosy peach cheek blush
    for sgn in (-1, 1):
        ell(ctx, sgn * 32, 22, 14, 7.5); fill(ctx, "#F2AFA1", 0.30)

    # ---- delicate tiny nose shadow (reference style)
    ctx.move_to(0, 14); ctx.curve_to(2.5, 21, 3, 24, -1.5, 25.5)
    stroke(ctx, "#C78D75", 2.4)

    # ---- BIG SPARKLING EXPRESSIVE BROWN EYES with delicate eyelashes!
    for sgn in (-1, 1):
        ex = sgn * 23.5
        ey = 1.5
        if bt > 0.35:
            # sclera almond
            ctx.new_path()
            ctx.move_to(ex - 16, ey + 2)
            ctx.curve_to(ex - 8, ey - 13 * bt, ex + 8, ey - 13 * bt, ex + 16, ey + 2)
            ctx.curve_to(ex + 8, ey + 11.5 * bt, ex - 8, ey + 11.5 * bt, ex - 16, ey + 2)
            ctx.close_path()
            fill(ctx, "#FFFFFF")
            # large warm brown iris + soft amber lower crescent + dark pupil + twin sparkles
            ix, iy = ex + look[0] * 3.0, ey + 1.0 + look[1] * 1.8
            ell(ctx, ix, iy, 10.2, 10.5); fill(ctx, "#4A271B")
            ell(ctx, ix, iy + 3.2, 7.2, 5.2); fill(ctx, "#8A4F38", 0.85)
            ell(ctx, ix, iy, 5.0, 5.0); fill(ctx, "#1E0F0A")
            # bright catchlights!
            ell(ctx, ix - 3.6, iy - 3.8, 3.0, 3.0); fill(ctx, "#FFFFFF")
            ell(ctx, ix + 3.4, iy + 3.2, 1.5, 1.5); fill(ctx, "#FFFFFF", 0.92)
            # soft lower lid arc
            ctx.new_path()
            ctx.move_to(ex - 11, ey + 10.5)
            ctx.curve_to(ex - 3, ey + 12.8, ex + 3, ey + 12.8, ex + 11, ey + 10.5)
            stroke(ctx, "#9E6A58", 1.8, 0.7)
            # rich upper lash arc + fanned outer lashes!
            ctx.new_path()
            ctx.move_to(ex - 17, ey + 1)
            ctx.curve_to(ex - 8, ey - 14.0 * bt, ex + 8, ey - 14.0 * bt, ex + 17, ey + 0.5)
            stroke(ctx, "#3A1E16", 4.6)
            for k_l in (0.0, 0.45, 0.9):
                lx0 = ex + sgn * (12.5 + k_l * 4.0)
                ly0 = ey - 6.5 + k_l * 5.0
                ctx.move_to(lx0, ly0)
                ctx.line_to(lx0 + sgn * 6.0, ly0 - 4.8 + k_l * 2.2)
                stroke(ctx, "#3A1E16", 2.4)
        else:
            # smooth gentle closed eyelid blink
            ctx.new_path()
            ctx.move_to(ex - 15, ey + 2)
            ctx.curve_to(ex - 6, ey + 9, ex + 6, ey + 9, ex + 15, ey + 2)
            stroke(ctx, "#3A1E16", 3.4)

    # ---- soft natural brown eyebrows
    if mood in ("worried", "caring"):
        ctx.move_to(-38, -19); ctx.curve_to(-26, -26, -15, -25, -9, -20); stroke(ctx, hair_d, 3.2)
        ctx.move_to(38, -19); ctx.curve_to(26, -26, 15, -25, 9, -20); stroke(ctx, hair_d, 3.2)
    else:
        ctx.move_to(-39, -20); ctx.curve_to(-26, -29, -15, -28, -9, -22); stroke(ctx, hair_d, 3.2)
        ctx.move_to(39, -20); ctx.curve_to(26, -29, 15, -28, 9, -22); stroke(ctx, hair_d, 3.2)

    # optional thin glasses (off by default to match reference)
    if glasses:
        for sgn in (-1, 1):
            ex = sgn * 23.5
            ell(ctx, ex, 1.5, 20, 15.5); fill(ctx, "#FFFFFF", 0.06); stroke(ctx, "#5A382C", 2.8)
        ctx.move_to(-3.5, 0); ctx.curve_to(0, -3, 3.5, -3, 3.5, 0); stroke(ctx, "#5A382C", 2.5)
    if bindi:
        ell(ctx, 0, -24, 3.0, 3.0); fill(ctx, PAL["bindi"])

    # ---- sweet warm smile with real lip-sync!
    m = clamp(mouth)
    my = 41
    if mood == "worried":
        if m > 0.14:
            ell(ctx, 0, my + 2, 10 + m * 3, 3.8 + m * 6.5); fill(ctx, "#8A3A36"); stroke(ctx, lip_c, 2.8)
        else:
            ctx.move_to(-11, my + 3); ctx.curve_to(-3, my - 1, 3, my - 1, 11, my + 3); stroke(ctx, lip_c, 3.4)
    elif m > 0.16:
        ctx.new_path()
        ctx.move_to(-14, my - 1)
        ctx.curve_to(-5, my + 1.5, 5, my + 1.5, 14, my - 1)
        ctx.curve_to(10, my + 7 + m * 9, -10, my + 7 + m * 9, -14, my - 1)
        ctx.close_path()
        fill(ctx, "#9E4643")
        rrect(ctx, -8.5, my - 0.5, 17, min(4.2, 2.2 + m * 2.2), 1.6); fill(ctx, "#FFFFFF", 0.94)
        stroke(ctx, lip_c, 2.4)
    else:
        ctx.move_to(-14, my - 1.5); ctx.curve_to(-5, my + 7.5, 5, my + 7.5, 14, my - 1.5)
        stroke(ctx, lip_c, 3.6)

    # ---- FRONT SIDE-PARTED WAVY CHESTNUT BANGS (exact signature sweep from reference!)
    bang_l = [
        (-58, 12), (-68, -22), (-60, -64), (-22, -92), (16, -94), (20, -76),
        (2, -52), (-24, -28), (-44, -10), (-52, 12),
    ]
    bang_r = [
        (16, -94), (56, -78), (72, -36), (64, 14), (56, -6), (44, -30), (26, -56), (16, -72),
    ]
    for pts in (bang_l, bang_r):
        poly(ctx, spline_pts(pts, 12, True))
        fill(ctx, hair_c, keep=True)
        stroke(ctx, hair_d, 3.0)

    # glossy warm highlight sweeps on crown & angled dash shine marks (reference charm!)
    ctx.move_to(-48, -50); ctx.curve_to(-26, -78, 8, -86, 36, -74)
    stroke(ctx, hair_l, 5.0, 0.72)
    for hx, hy, ang_h in ((-34, -46, -0.55), (-22, -56, -0.55), (-10, -62, -0.55), (28, -56, 0.45), (38, -46, 0.45)):
        ctx.move_to(hx, hy)
        ctx.line_to(hx + cos(ang_h) * 8, hy + sin(ang_h) * 8)
        stroke(ctx, "#E4B2A5", 3.2, 0.75)

    ctx.restore()


def dr_mahapatra(ctx, x, y, s=1.0, t=0.0, mood="happy", pose="explain", pose_l="rest",
                 face=1, look=(0, 0), mouth=0.0, blink_at=None, bust=False, bindi=False, glasses=False):
    """Draw Dr. S Maha Patra — upper half matched to user reference, lower body preserved.

    - Full body (`bust=False`): anchor (x, y) is feet-center on floor. Total height ~650 * s.
    - Bust portrait (`bust=True`): anchor (x, y) is mid-chest/clip center for avatar cards.
    """
    ink_coat = "#8C8580"
    ink_dark = "#3A312E"
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * face, s)

    if bust:
        ctx.translate(0, 468)
    else:
        ell(ctx, 0, 4, 86, 14); fill(ctx, "#000000", 0.16)

    br = 1.2 * sin(t * 1.8)

    if not bust:
        # LOWER BODY kept exactly the same! (slim dark trousers + neat flats)
        for sx, fx in ((-28, -32), (28, 32)):
            ctx.move_to(sx, -196); ctx.line_to(fx, -22); stroke(ctx, PAL["ink"], 42)
            ctx.move_to(sx, -196); ctx.line_to(fx, -22); stroke(ctx, PAL["trousers"], 34)
            ell(ctx, fx + 9, -12, 32, 13); fill(ctx, "#1B242E"); stroke(ctx, PAL["ink"], 3.5)

    ctx.save()
    ctx.translate(0, br)
    l_bend = -1 if pose_l in ("explain", "rest") else 1
    _dr_arm(ctx, (-78, -464), _dr_pose_target(pose_l, -1, t), l_bend, pose_l, t)

    # ---- tailored white lab coat (soft cool sky shadows & warm taupe outline matching reference!)
    coat_pts = [
        (-84, -474), (-52, -490), (0, -494), (52, -490), (84, -474),
        (78, -365), (98, -172), (22, -162), (0, -168), (-22, -162), (-98, -172), (-78, -365),
    ]
    poly(ctx, spline_pts(coat_pts, 8, True))
    fill(ctx, "#FFFFFF")
    ctx.save()
    poly(ctx, spline_pts(coat_pts, 8, True)); ctx.clip()
    ctx.set_source(lin(-100, 0, 100, 0, [(0, "#DCEBF5", 0.65), (0.3, "#FFFFFF", 0), (0.8, "#FFFFFF", 0), (1, "#DCEBF5", 0.50)]))
    ctx.rectangle(-120, -510, 240, 360); ctx.fill()
    ctx.restore()
    poly(ctx, spline_pts(coat_pts, 8, True)); stroke(ctx, ink_coat, 3.8)

    # ---- LIGHT SKY-BLUE COLLARED SHIRT + SLATE-BLUE NECKTIE (matching reference!)
    poly(ctx, [(-38, -492), (38, -492), (0, -354)])
    fill(ctx, "#C2E6F7")
    stroke(ctx, ink_coat, 2.8)
    # crisp shirt collar flaps hugging the short neck
    poly(ctx, [(-32, -494), (-4, -472), (-16, -456), (-42, -478)]); fill(ctx, "#D6EFFB", keep=True); stroke(ctx, "#7DA4BA", 2.4)
    poly(ctx, [(32, -494), (4, -472), (16, -456), (42, -478)]); fill(ctx, "#D6EFFB", keep=True); stroke(ctx, "#7DA4BA", 2.4)
    # neat slate-blue necktie
    poly(ctx, [(-8, -472), (8, -472), (6, -454), (-6, -454)]); fill(ctx, "#3A5F7D")
    poly(ctx, [(-6, -454), (6, -454), (12, -372), (0, -350), (-12, -372)]); fill(ctx, "#3F6787")
    ctx.move_to(0, -452); ctx.line_to(0, -356); stroke(ctx, "#5683A6", 1.8, 0.5)

    # crisp notched coat lapels
    lap_l = [(-38, -492), (-68, -452), (-40, -424), (-52, -406), (-2, -346)]
    lap_r = [(38, -492), (68, -452), (40, -424), (52, -406), (2, -346)]
    for lp in (lap_l, lap_r):
        poly(ctx, lp, False); stroke(ctx, ink_coat, 3.6)

    # center button placket + 2 subtle taupe buttons + pocket lines
    ctx.move_to(0, -346); ctx.line_to(0, -168); stroke(ctx, ink_coat, 2.6, 0.7)
    for by in (-320, -264):
        ell(ctx, 8, by, 4.6, 4.6); fill(ctx, "#B6B0AC", keep=True); stroke(ctx, ink_coat, 1.8)
    ctx.move_to(-74, -264); ctx.line_to(-40, -262); stroke(ctx, ink_coat, 2.8, 0.75)
    ctx.move_to(40, -262); ctx.line_to(74, -264); stroke(ctx, ink_coat, 2.8, 0.75)

    # ---- sleek BLACK STETHOSCOPE with silver tips over shoulders (matching reference!)
    for sgn in (-1, 1):
        ctx.move_to(sgn * 56, -482)
        ctx.curve_to(sgn * 74, -442, sgn * 56, -392, sgn * 44, -366)
        stroke(ctx, "#232830", 8.0)
        # silver ear tips / yoke hint
        rrect(ctx, sgn * 48 - 4, -368, 8, 22, 3); fill(ctx, "#C9D3DC", keep=True); stroke(ctx, "#52606C", 1.8)

    # ---- SHORT, NATURAL, GRACEFUL NECK (ONLY ~20 px visible below chin — matches reference!)
    rrect(ctx, -20, -508, 40, 34, 10); fill(ctx, "#F3CEB9")
    ctx.move_to(-20, -506); ctx.line_to(-20, -482); stroke(ctx, "#825447", 2.6)
    ctx.move_to(20, -506); ctx.line_to(20, -482); stroke(ctx, "#825447", 2.6)

    # ---- gorgeous redesigned head (matching user's reference!)
    _dr_head(ctx, t, mood=mood, mouth=mouth, blink_at=blink_at, look=look, bindi=bindi, glasses=glasses)

    # ---- near/right arm
    r_bend = -1 if pose == "heart" else 1
    _dr_arm(ctx, (78, -464), _dr_pose_target(pose, 1, t), r_bend, pose, t)

    # ---- sleek slate-blue medical clipboard (matching reference!)
    if pose == "clipboard" or pose_l == "clipboard":
        ctx.save()
        ctx.translate(-52, -334)
        ctx.rotate(-0.10)
        rrect(ctx, -40, -52, 80, 104, 10); fill(ctx, "#5E93B8", keep=True); stroke(ctx, "#3A5F7A", 3.2)
        rrect(ctx, -31, -40, 62, 82, 5); fill(ctx, "#F4FAFE")
        rrect(ctx, -18, -58, 36, 14, 5); fill(ctx, "#B8CAD8", keep=True); stroke(ctx, "#526675", 2.2)
        for ly in (-22, -6, 10, 26):
            ctx.move_to(-20, ly); ctx.line_to(20 if ly < 26 else 8, ly); stroke(ctx, "#8FB8D4", 3.0)
        ctx.restore()

    ctx.restore()
    ctx.restore()


# ------------------------------------------------------------------ matching flat-vector female patient!
def patient_woman(ctx, x, y, s=1.0, t=0.0, mood="worried", pose="cough", face=-1, sit=False):
    """Same flat-vector editorial style as Dr. S Maha Patra so clinic & home scenes stay cohesive."""
    ink = PAL["ink"]
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * face, s)

    if not sit:
        ell(ctx, 0, 4, 72, 12); fill(ctx, "#000000", 0.15)
        for sx, fx in ((-22, -26), (22, 26)):
            ctx.move_to(sx, -172); ctx.line_to(fx, -18); stroke(ctx, ink, 34)
            ctx.move_to(sx, -172); ctx.line_to(fx, -18); stroke(ctx, "#2C3542", 26)
            ell(ctx, fx + 8, -10, 26, 11); fill(ctx, "#3E3430", keep=True); stroke(ctx, ink, 3.0)
        torso_dy = 0
    else:
        # TWO neat parallel seated legs resting squarely on the floor in front of sofa!
        torso_dy = 26
        ell(ctx, 4, 4, 62, 10); fill(ctx, "#000000", 0.16)
        for sx, fx, shoe_x in ((-26, -24, -14), (24, 28, 38)):
            ctx.move_to(sx, -142); ctx.line_to(fx, -18); stroke(ctx, ink, 34)
            ctx.move_to(sx, -142); ctx.line_to(fx, -18); stroke(ctx, "#2C3542", 26)
            ell(ctx, shoe_x, -10, 24, 11); fill(ctx, "#3E3430", keep=True); stroke(ctx, ink, 3.0)

    br = 1.6 * sin(t * 2.1 + 0.8)
    ctx.save()
    ctx.translate(0, torso_dy + br)

    # back/far arm resting softly so patient looks complete
    ctx.move_to(-52, -432); ctx.line_to(-76, -342); ctx.line_to(-58, -264); stroke(ctx, ink, 32)
    ctx.move_to(-52, -432); ctx.line_to(-76, -342); ctx.line_to(-58, -264); stroke(ctx, PAL["pat_kurta_d"], 24)
    ell(ctx, -56, -260, 11, 9); fill(ctx, PAL["skin_d"]); stroke(ctx, ink, 2.4)

    # warm terracotta kurta silhouette
    kurta = [
        (-68, -444), (-44, -460), (0, -465), (44, -460), (68, -444),
        (66, -335), (84, -158), (-84, -158), (-66, -335),
    ]
    poly(ctx, spline_pts(kurta, 8, True))
    fill(ctx, PAL["pat_kurta"])
    stroke(ctx, ink, 3.6)
    # cream dupatta draped neatly across front
    ctx.move_to(-46, -456); ctx.curve_to(-10, -408, 34, -366, 62, -296)
    stroke(ctx, PAL["pat_dupatta"], 28, 0.92)
    ctx.move_to(-46, -456); ctx.curve_to(-10, -408, 34, -366, 62, -296)
    stroke(ctx, "#D4BA93", 3.0, 0.8)

    # ---- SHORT, NATURAL neck (NO giraffe neck!)
    rrect(ctx, -18, -478, 36, 26, 9); fill(ctx, "#EAC1AA")
    ctx.move_to(-18, -476); ctx.line_to(-18, -456); stroke(ctx, "#7A4E41", 2.4)
    ctx.move_to(18, -476); ctx.line_to(18, -456); stroke(ctx, "#7A4E41", 2.4)

    # ---- BIGGER, PRETTIER, PROPORTIONED HEAD matching redesigned doctor style!
    ph = (t + 1.8) % 4.1
    bt = 0.08 if ph < 0.12 else 1.0
    skin_p = "#FBE2D2"
    hair_p = "#3E2620"
    hair_pd = "#291814"
    out_p = "#6E463A"
    ctx.save()
    ctx.translate(0, -528)
    # fuller soft wavy dark-brown shoulder-length hair behind (tucked at jaw so short neck shows!)
    bh = [
        (-62, -14), (-68, -48), (-46, -80), (0, -88), (46, -80), (68, -48), (62, -14),
        (72, 20), (78, 48), (58, 60), (34, 52), (24, 44), (-24, 44), (-34, 52), (-58, 60), (-78, 48), (-72, 20),
    ]
    poly(ctx, spline_pts(bh, 10, True)); fill(ctx, hair_p, keep=True); stroke(ctx, hair_pd, 3.2)
    # ears
    for sgn in (-1, 1):
        ell(ctx, sgn * 50, 10, 10, 14); fill(ctx, skin_p, keep=True); stroke(ctx, out_p, 2.4)
    # fuller oval-heart face
    fp = [
        (-51, -22), (-47, -50), (0, -63), (47, -50), (51, -22),
        (49, 14), (36, 40), (14, 54), (0, 57), (-14, 54), (-36, 40), (-49, 14),
    ]
    poly(ctx, spline_pts(fp, 12, True)); fill(ctx, skin_p, keep=True); stroke(ctx, out_p, 2.8)
    for sgn in (-1, 1):
        ell(ctx, sgn * 28, 20, 12, 6.5); fill(ctx, "#F0ACA0", 0.28)
    # delicate tiny nose
    ctx.move_to(0, 13); ctx.curve_to(2.2, 19, 2.5, 22, -1.2, 23); stroke(ctx, "#C78B74", 2.2)
    # big expressive warm brown eyes
    for sgn in (-1, 1):
        ex = sgn * 20.5
        ey = 1.5
        if bt > 0.3:
            ctx.new_path()
            ctx.move_to(ex - 13.5, ey + 2)
            ctx.curve_to(ex - 6, ey - 10.5 * bt, ex + 6, ey - 10.5 * bt, ex + 13.5, ey + 2)
            ctx.curve_to(ex + 6, ey + 9.5 * bt, ex - 6, ey + 9.5 * bt, ex - 13.5, ey + 2)
            ctx.close_path(); fill(ctx, "#FFFFFF")
            ell(ctx, ex, iy := ey + 1.0, 8.2, 8.4); fill(ctx, "#3E2219")
            ell(ctx, ex, iy, 4.0, 4.0); fill(ctx, "#180C08")
            ell(ctx, ex - 2.6, iy - 2.8, 2.4, 2.4); fill(ctx, "#FFFFFF")
            ctx.new_path()
            ctx.move_to(ex - 14.5, ey + 1)
            ctx.curve_to(ex - 6, ey - 11.5 * bt, ex + 6, ey - 11.5 * bt, ex + 14.5, ey + 0.5)
            stroke(ctx, "#2C1611", 3.8)
        else:
            ctx.move_to(ex - 12, ey + 2); ctx.curve_to(ex - 4, ey + 7, ex + 4, ey + 7, ex + 12, ey + 2)
            stroke(ctx, "#2C1611", 3.0)
    # expressive soft brows & mouth
    if mood in ("worried", "tired"):
        ctx.move_to(-32, -16); ctx.curve_to(-22, -20, -12, -19, -7, -15); stroke(ctx, hair_pd, 3.0)
        ctx.move_to(32, -16); ctx.curve_to(22, -20, 12, -19, 7, -15); stroke(ctx, hair_pd, 3.0)
        ctx.move_to(-10, 39); ctx.curve_to(-3, 33, 3, 33, 10, 39); stroke(ctx, "#C76B67", 3.0)
    else:
        ctx.move_to(-32, -18); ctx.curve_to(-22, -25, -12, -24, -7, -19); stroke(ctx, hair_pd, 3.0)
        ctx.move_to(32, -18); ctx.curve_to(22, -25, 12, -24, 7, -19); stroke(ctx, hair_pd, 3.0)
        ctx.move_to(-12, 35); ctx.curve_to(-4, 43, 4, 43, 12, 35); stroke(ctx, "#C76B67", 3.2)
    # soft side-parted front hair bangs
    fb_l = [(-54, 10), (-62, -24), (-52, -62), (-16, -86), (14, -86), (16, -68), (-18, -32), (-46, -8)]
    fb_r = [(14, -86), (50, -72), (62, -32), (56, 12), (46, -14), (28, -46), (14, -68)]
    for pts in (fb_l, fb_r):
        poly(ctx, spline_pts(pts, 10, True)); fill(ctx, hair_p, keep=True); stroke(ctx, hair_pd, 2.4)
    ctx.move_to(-38, -50); ctx.curve_to(-16, -74, 10, -78, 30, -68); stroke(ctx, "#6E4A40", 3.8, 0.7)
    ctx.restore()

    # front arm pose
    if pose == "cough":
        pts_a = [(52, -432), (82, -384), (30, -496)]
        ctx.move_to(*pts_a[0]); ctx.line_to(*pts_a[1]); ctx.line_to(*pts_a[2]); stroke(ctx, ink, 34)
        ctx.move_to(*pts_a[0]); ctx.line_to(*pts_a[1]); ctx.line_to(*pts_a[2]); stroke(ctx, PAL["pat_kurta"], 26)
        # white folded tissue held gently by mouth
        rrect(ctx, 18, -518, 28, 22, 5); fill(ctx, "#FFFFFF", keep=True); stroke(ctx, ink, 2.2)
        ell(ctx, 30, -498, 12, 10); fill(ctx, "#FBE2D2", keep=True); stroke(ctx, "#8A5E4F", 2.4)
    elif pose == "tea":
        pts_a = [(52, -432), (96, -372), (66, -456)]
        ctx.move_to(*pts_a[0]); ctx.line_to(*pts_a[1]); ctx.line_to(*pts_a[2]); stroke(ctx, ink, 34)
        ctx.move_to(*pts_a[0]); ctx.line_to(*pts_a[1]); ctx.line_to(*pts_a[2]); stroke(ctx, PAL["pat_kurta"], 26)
        # warm ceramic mug
        rrect(ctx, 56, -488, 36, 40, 8); fill(ctx, PAL["cream"], keep=True); stroke(ctx, ink, 2.8)
        ctx.new_path(); ctx.arc(92, -468, 10, -pi / 2, pi / 2); stroke(ctx, ink, 3.0)
        ell(ctx, 64, -456, 12, 10); fill(ctx, "#FBE2D2", keep=True); stroke(ctx, "#8A5E4F", 2.4)
        # gentle warm steam
        for i in range(3):
            ph_s = (t * 0.9 + i * 0.33) % 1.0
            sx = 74 + 6 * sin(t * 2.5 + i * 1.6)
            sy = -494 - 50 * ph_s
            ell(ctx, sx, sy, 5 + 7 * ph_s, 4 + 5 * ph_s); fill(ctx, "#FFFFFF", 0.38 * (1 - ph_s))
    else:
        pts_a = [(52, -432), (76, -342), (32, -298)]
        ctx.move_to(*pts_a[0]); ctx.line_to(*pts_a[1]); ctx.line_to(*pts_a[2]); stroke(ctx, ink, 34)
        ctx.move_to(*pts_a[0]); ctx.line_to(*pts_a[1]); ctx.line_to(*pts_a[2]); stroke(ctx, PAL["pat_kurta"], 26)
        ell(ctx, 30, -296, 12, 10); fill(ctx, PAL["skin"]); stroke(ctx, ink, 2.6)

    ctx.restore()
    ctx.restore()


# ------------------------------------------------------------------ Clinic room (9:16 portrait framed cleanly!)
def clinic_room(ctx, t, floor_y=1540):
    """Warm modern Indian homeopathy clinic. Top y=0..460 stays calm for header banner."""
    ink = PAL["ink"]
    # upper calm sage-cream wall with subtle lower wainscoting panel
    ctx.set_source(lin(0, 0, 0, floor_y, [(0, "#F2F8F6"), (0.58, "#E3F0EC"), (1, "#D2E4DF")]))
    ctx.rectangle(-100, -100, C.W + 200, floor_y + 100); ctx.fill()
    # subtle wall paneling below y=1040 (gives cozy grounded interior depth!)
    ctx.rectangle(-100, 1080, C.W + 200, floor_y - 1080); fill(ctx, "#C7DDD6", 0.65)
    ctx.move_to(-100, 1080); ctx.line_to(C.W + 100, 1080); stroke(ctx, "#99BCB2", 4)
    for px in range(60, C.W, 180):
        rrect(ctx, px, 1110, 140, 360, 10); stroke(ctx, "#A5C4BB", 2.5, 0.55)

    # warm oak floor + subtle perspective plank lines
    ctx.set_source(lin(0, floor_y, 0, C.H, [(0, "#B48358"), (1, "#825836")]))
    ctx.rectangle(-100, floor_y, C.W + 200, C.H - floor_y + 200); ctx.fill()
    ctx.rectangle(-100, floor_y - 18, C.W + 200, 22); fill(ctx, "#F7FBF9")
    ctx.move_to(-100, floor_y - 18); ctx.line_to(C.W + 100, floor_y - 18); stroke(ctx, "#99BCB2", 3)
    for i in range(6):
        yy = floor_y + 40 + i * 62
        ctx.move_to(-100, yy); ctx.line_to(C.W + 100, yy); stroke(ctx, "#6F492C", 2.5, 0.35)
    # neat centered soft teal rug (proportional, NOT swallowing the whole bottom!)
    ell(ctx, 540, floor_y + 105, 360, 58); fill(ctx, "#2B7A78", 0.52)
    ell(ctx, 540, floor_y + 105, 325, 45); stroke(ctx, "#9CD8D4", 3.0, 0.45)

    # ---- MID-WALL PROPS (all cleanly BELOW header zone y=460 — ZERO overlap!)
    # framed certificate (left)
    rrect(ctx, 84, 560, 260, 190, 14); fill(ctx, "#2F4852"); stroke(ctx, ink, 5)
    rrect(ctx, 102, 578, 224, 154, 6); fill(ctx, PAL["cream"])
    text(ctx, "DR. S MAHA PATRA", 214, 634, 24, ink, "cond", align="center", bold=True, max_w=200)
    text(ctx, "HOMEOPATHY", 214, 666, 18, PAL["teal"], "cond", align="center", bold=True, track=0.06)
    ell(ctx, 214, 702, 14, 14); fill(ctx, PAL["gold"])
    ell(ctx, 214, 702, 8, 8); stroke(ctx, "#FFFFFF", 2, 0.8)

    # sleek wall clock (center, clear space)
    ckx, cky = 500, 650
    ell(ctx, ckx, cky, 54, 54); fill(ctx, "#FFFFFF"); stroke(ctx, "#2F4852", 7)
    for k in range(12):
        a_ = k * TAU / 12
        ctx.move_to(ckx + cos(a_) * 41, cky + sin(a_) * 41)
        ctx.line_to(ckx + cos(a_) * 46, cky + sin(a_) * 46)
        stroke(ctx, "#2F4852", 3.0)
    ctx.move_to(ckx, cky); ctx.line_to(ckx + cos(t * 0.04 - 1.3) * 26, cky + sin(t * 0.04 - 1.3) * 26); stroke(ctx, ink, 5)
    ctx.move_to(ckx, cky); ctx.line_to(ckx + cos(t * 0.35 - 0.5) * 36, cky + sin(t * 0.35 - 0.5) * 36); stroke(ctx, PAL["teal"], 3.5)
    ell(ctx, ckx, cky, 5, 5); fill(ctx, ink)

    # cozy apothecary shelf with amber bottles (left below certificate)
    sx, sy = 76, 945
    rrect(ctx, sx, sy, 286, 20, 8); fill(ctx, PAL["wood"]); stroke(ctx, ink, 3.8)
    for bx, hh, col in ((sx + 28, 92, "#C97A2B"), (sx + 104, 114, "#B5641E"), (sx + 186, 86, "#D68E3E")):
        rrect(ctx, bx, sy - hh, 48, hh, 11); fill(ctx, col); stroke(ctx, ink, 3.2)
        rrect(ctx, bx + 9, sy - hh - 22, 30, 24, 6); fill(ctx, PAL["cream"]); stroke(ctx, ink, 2.8)
        rrect(ctx, bx + 8, sy - hh + 24, 32, 36, 4); fill(ctx, "#FFF8E8")
        ell(ctx, bx + 16, sy - hh + 16, 4, 24); fill(ctx, "#FFFFFF", 0.25)

    # modern arched winter window (right)
    wx, wy, ww, wh = 684, 540, 316, 420
    rrect(ctx, wx - 14, wy - 14, ww + 28, wh + 28, 22); fill(ctx, "#FFFFFF"); stroke(ctx, "#6A8D87", 6)
    ctx.save()
    rrect(ctx, wx, wy, ww, wh, 12); ctx.clip()
    ctx.set_source(lin(0, wy, 0, wy + wh, [(0, "#8BC6E6"), (0.65, "#CBE9F7"), (1, "#F0F8FC")]))
    ctx.rectangle(wx, wy, ww, wh); ctx.fill()
    # soft snowy hills & subtle pine trees
    ctx.new_path()
    ctx.move_to(wx, wy + wh); ctx.curve_to(wx + 90, wy + wh - 95, wx + 220, wy + wh - 65, wx + ww, wy + wh - 115)
    ctx.line_to(wx + ww, wy + wh); ctx.close_path(); fill(ctx, "#FFFFFF", 0.94)
    for px, ps in ((wx + 80, 0.9), (wx + 240, 1.15)):
        by = wy + wh - 74
        poly(ctx, [(px, by - 95 * ps), (px - 32 * ps, by), (px + 32 * ps, by)]); fill(ctx, "#4A7D7F", 0.75)
        poly(ctx, [(px, by - 125 * ps), (px - 24 * ps, by - 45 * ps), (px + 24 * ps, by - 45 * ps)]); fill(ctx, "#3A686B", 0.85)
    # gentle falling snow
    r = rng(19)
    for i in range(18):
        fx = wx + (r.uniform(0, ww) + 8 * sin(t * 0.8 + i)) % ww
        fy = wy + ((r.uniform(0, wh) + t * r.uniform(22, 42)) % wh)
        ell(ctx, fx, fy, r.uniform(2.0, 3.8), r.uniform(2.0, 3.8)); fill(ctx, "#FFFFFF", 0.9)
    ctx.restore()
    ctx.move_to(wx + ww / 2, wy); ctx.line_to(wx + ww / 2, wy + wh); stroke(ctx, "#FFFFFF", 10)
    ctx.move_to(wx, wy + wh * 0.52); ctx.line_to(wx + ww, wy + wh * 0.52); stroke(ctx, "#FFFFFF", 10)
    rrect(ctx, wx - 20, wy + wh + 6, ww + 40, 20, 9); fill(ctx, "#FFFFFF"); stroke(ctx, "#6A8D87", 4)

    # consultation desk in midground (center-right)
    dx, dy, dw = 560, 1292, 408
    rrect(ctx, dx - dw / 2, dy, dw, 28, 10); fill(ctx, PAL["wood_l"]); stroke(ctx, ink, 4.0)
    rrect(ctx, dx - dw / 2 + 12, dy + 28, dw - 24, floor_y - dy - 42, 4); fill(ctx, PAL["wood_d"], 0.14)
    for lx in (dx - dw / 2 + 28, dx + dw / 2 - 28):
        rrect(ctx, lx - 14, dy + 26, 28, floor_y - dy - 26, 6); fill(ctx, PAL["wood"]); stroke(ctx, ink, 3.8)
    # desk props: amber bottle, open notebook, potted plant
    rrect(ctx, dx - 160, dy - 22, 118, 22, 5); fill(ctx, PAL["cream"]); stroke(ctx, ink, 3.0)
    ctx.move_to(dx - 134, dy - 12); ctx.line_to(dx - 66, dy - 12); stroke(ctx, PAL["teal"], 4)
    rrect(ctx, dx - 10, dy - 84, 52, 84, 12); fill(ctx, "#C97A2B"); stroke(ctx, ink, 3.2)
    rrect(ctx, dx + 2, dy - 108, 28, 26, 6); fill(ctx, PAL["cream"]); stroke(ctx, ink, 2.8)
    rrect(ctx, dx - 2, dy - 62, 36, 40, 5); fill(ctx, "#FFF8E8")
    # potted plant
    rrect(ctx, dx + 114, dy - 48, 52, 48, 9); fill(ctx, "#C96D51"); stroke(ctx, ink, 3.2)
    for ang_p, len_p in ((-0.45, 72), (-0.08, 86), (0.32, 74)):
        ctx.save()
        ctx.translate(dx + 140, dy - 48)
        ctx.rotate(ang_p)
        ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(-18, -len_p * 0.45, -14, -len_p * 0.85, 0, -len_p)
        ctx.curve_to(14, -len_p * 0.85, 18, -len_p * 0.45, 0, 0); ctx.close_path()
        fill(ctx, "#4A9165"); stroke(ctx, ink, 2.2)
        ctx.restore()


# ------------------------------------------------------------------ Cozy home care room (matching flat vector!)
def living_room_care(ctx, t, floor_y=1410):
    ink = PAL["ink"]
    dy = floor_y - 1540
    # warm evening cozy cream-amber wall
    ctx.set_source(lin(0, 0, 0, floor_y, [(0, "#1E3142"), (0.55, "#2C455A"), (1, "#3A556C")]))
    ctx.rectangle(-100, -100, C.W + 200, floor_y + 100); ctx.fill()
    # cozy baseboard & wood floor
    ctx.set_source(lin(0, floor_y, 0, C.H, [(0, "#7D5436"), (1, "#52321B")]))
    ctx.rectangle(-100, floor_y, C.W + 200, C.H - floor_y + 200); ctx.fill()
    ctx.rectangle(-100, floor_y - 16, C.W + 200, 18); fill(ctx, "#B6A48C")
    ell(ctx, 540, floor_y + 52, 390, 42); fill(ctx, "#5A8D8A", 0.36)

    # winter night window (right upper-mid)
    wx, wy, ww, wh = 656, 480 + dy * 0.65, 344, 360
    rrect(ctx, wx - 14, wy - 14, ww + 28, wh + 28, 18); fill(ctx, "#E9EEF2"); stroke(ctx, ink, 5)
    ctx.save(); rrect(ctx, wx, wy, ww, wh, 10); ctx.clip()
    ctx.set_source(lin(0, wy, 0, wy + wh, [(0, "#10283E"), (1, "#2A5270")]))
    ctx.rectangle(wx, wy, ww, wh); ctx.fill()
    ell(ctx, wx + 250, wy + 86, 32, 32); fill(ctx, "#FFF4CE")
    r = rng(42)
    for i in range(22):
        sx = wx + (r.uniform(0, ww) + 8 * sin(t * 0.9 + i)) % ww
        sy = wy + ((r.uniform(0, wh) + t * r.uniform(22, 46)) % wh)
        ell(ctx, sx, sy, r.uniform(1.8, 3.6), r.uniform(1.8, 3.6)); fill(ctx, "#FFFFFF", 0.85)
    ctx.restore()
    ctx.move_to(wx + ww / 2, wy); ctx.line_to(wx + ww / 2, wy + wh); stroke(ctx, "#E9EEF2", 9)
    ctx.move_to(wx, wy + wh / 2); ctx.line_to(wx + ww, wy + wh / 2); stroke(ctx, "#E9EEF2", 9)

    # warm floor lamp (left)
    ctx.move_to(146, floor_y - 4); ctx.line_to(146, 860 + dy); stroke(ctx, "#D4A843", 10)
    ell(ctx, 146, floor_y - 2, 56, 13); fill(ctx, "#9E7827"); stroke(ctx, ink, 3)
    poly(ctx, [(86, 860 + dy), (206, 860 + dy), (182, 745 + dy), (110, 745 + dy)]); fill(ctx, "#F9E2AE"); stroke(ctx, ink, 3.5)
    ell(ctx, 146, 940 + dy, 175, 190); fill(ctx, PAL["gold"], 0.08)

    # cozy sage sofa
    rrect(ctx, 165, 1140 + dy, 460, 260, 38); fill(ctx, "#4A7D7D"); stroke(ctx, ink, 4.5)
    rrect(ctx, 130, 1255 + dy, 58, 220, 24); fill(ctx, "#3E6B6B"); stroke(ctx, ink, 4.2)
    rrect(ctx, 595, 1255 + dy, 58, 220, 24); fill(ctx, "#3E6B6B"); stroke(ctx, ink, 4.2)
    rrect(ctx, 172, 1348 + dy, 438, 125, 22); fill(ctx, "#5E9696"); stroke(ctx, ink, 4.2)
    for lx in (190, 595):
        rrect(ctx, lx, 1468 + dy, 24, floor_y - (1468 + dy), 6); fill(ctx, PAL["wood_d"]); stroke(ctx, ink, 3.5)
    # comfy mustard cushion
    rrect(ctx, 200, 1190 + dy, 112, 122, 24); fill(ctx, PAL["gold"], 0.92); stroke(ctx, ink, 3.5)

    # wooden side table + steaming inhalation bowl (right foreground)
    tx, ty = 780, 1320 + dy
    rrect(ctx, tx - 108, ty, 216, 26, 8); fill(ctx, PAL["wood_l"]); stroke(ctx, ink, 4)
    for lx in (tx - 78, tx + 78):
        rrect(ctx, lx - 10, ty + 24, 20, floor_y - (ty + 24), 4); fill(ctx, PAL["wood"]); stroke(ctx, ink, 3.5)
    # ceramic steam bowl
    ctx.new_path(); ctx.arc(tx, ty - 34, 62, 0, pi); ctx.close_path(); fill(ctx, PAL["cream"]); stroke(ctx, ink, 4)
    rrect(ctx, tx - 66, ty - 42, 132, 16, 8); fill(ctx, "#E4DCCB"); stroke(ctx, ink, 3.2)
    for i in range(4):
        ph = (t * 0.85 + i * 0.25) % 1.0
        sx = tx - 26 + i * 18 + 14 * sin(t * 2.2 + i * 1.4)
        sy = ty - 62 - 115 * ph
        ell(ctx, sx, sy, 12 + 16 * ph, 8 + 11 * ph); fill(ctx, "#E6FAFF", 0.34 * (1 - ph))


# ------------------------------------------------------------------ Nasal Cilia Microscope Loupe (NO demon teeth!!)
def nasal_loupe(ctx, ox, oy, s, t, activity=0.85, show_virus=False):
    """Dignified clean profile silhouette + circular magnified cilia epithelium cross-section.

    ZERO open slits on the face! ZERO teeth-like lines!
    """
    ink = PAL["ink"]
    ctx.save()
    ctx.translate(ox, oy)
    ctx.scale(s, s)

    # ---- LEFT: clean minimalist human side-profile (soft silhouette, serene closed lips)
    ctx.save()
    ctx.translate(-265, 25)
    # shoulder & smooth neck column (seamless under jawline!)
    neck_sh = [(-175, 290), (-150, 175), (-76, 132), (-62, 56), (48, 72), (52, 148), (94, 205), (104, 290)]
    poly(ctx, spline_pts(neck_sh, 10, True))
    fill(ctx, "#2B566E")
    stroke(ctx, "#528BA8", 3.5)
    # warm skin neck cylinder seamlessly joining jaw & collar
    rrect(ctx, -64, 58, 102, 118, 22); fill(ctx, PAL["skin_d"]); stroke(ctx, ink, 3.4)
    # collar rim hugging neck naturally inside shirt silhouette
    ctx.move_to(-60, 140); ctx.curve_to(-20, 166, 22, 166, 52, 136); stroke(ctx, "#66A5C2", 12)

    # clean anatomically smooth human side-profile (NO dark notch under nose!)
    ctx.new_path()
    ctx.move_to(-108, 42)
    ctx.curve_to(-134, -20, -124, -122, -56, -164)
    ctx.curve_to(12, -198, 86, -148, 88, -74)   # forehead
    ctx.curve_to(88, -42, 96, -12, 124, 22)     # smooth nose bridge to tip
    ctx.curve_to(130, 32, 122, 42, 98, 42)      # soft rounded nostril base
    ctx.curve_to(90, 42, 90, 56, 98, 66)        # smooth philtrum to upper lip
    ctx.curve_to(102, 72, 98, 80, 90, 82)       # gentle lips
    ctx.curve_to(96, 96, 86, 122, 44, 126)      # graceful chin
    ctx.curve_to(-12, 130, -76, 104, -108, 42)  # soft jaw back to ear
    ctx.close_path()
    ctx.set_source(lin(-125, -170, 120, 120, [(0, "#C9936D"), (0.55, PAL["skin"]), (1, "#F2CAB0")]))
    ctx.fill_preserve()
    stroke(ctx, ink, 4.0)

    # neat natural swept hair (soft organic silhouette, no helmet block!)
    ctx.new_path()
    ctx.move_to(-108, 36)
    ctx.curve_to(-138, -28, -128, -128, -56, -172)
    ctx.curve_to(14, -206, 84, -158, 82, -112)
    ctx.curve_to(50, -138, -2, -142, -46, -116)
    ctx.curve_to(-82, -94, -84, -38, -78, 8)
    ctx.curve_to(-82, 26, -98, 38, -108, 36)
    ctx.close_path()
    fill(ctx, PAL["hair"])
    ctx.move_to(-66, -146); ctx.curve_to(-18, -172, 34, -162, 62, -134); stroke(ctx, PAL["hair_hi"], 4.0, 0.7)

    # soft ear + calm serene closed eye / brow + gentle lip line
    ell(ctx, -46, -4, 13, 21); fill(ctx, PAL["skin_d"], 0.35); stroke(ctx, ink, 2.5, 0.7)
    ctx.move_to(38, -44); ctx.curve_to(48, -38, 60, -38, 70, -42); stroke(ctx, ink, 3.6)
    ctx.move_to(34, -60); ctx.curve_to(48, -70, 68, -70, 80, -60); stroke(ctx, PAL["hair"], 4.2)
    ctx.move_to(72, 74); ctx.curve_to(82, 75, 90, 75, 96, 74); stroke(ctx, PAL["lips"], 3.0)

    # subtle airflow curves drifting cleanly toward nostril tip
    for i in range(3):
        yy = 12 + i * 16
        ph = (t * 0.9 + i * 0.35) % 1.0
        ctx.move_to(184 - 44 * ph, yy + 6 * sin(t * 2 + i))
        ctx.curve_to(156 - 44 * ph, yy - 6, 134 - 44 * ph, yy + 6, 118, 30)
        stroke(ctx, PAL["ice"], 3.2, 0.72 * (1 - 0.35 * ph))

    # clean magnifying target ring positioned squarely on nostril tip (NO background hole!)
    nx, ny = 112, 31
    ell(ctx, nx, ny, 22, 22); fill(ctx, PAL["ice"], 0.22); stroke(ctx, PAL["ice"], 4.0)
    ell(ctx, nx, ny, 7, 7); fill(ctx, PAL["ice"])
    ctx.restore()

    # connector rays from nostril ring (-161, 57) to microscope loupe circle (175, -10, r=235)
    lx, ly, lr = 175, -10, 232
    for dy_ray in (-lr * 0.80, lr * 0.80):
        ctx.move_to(-144, 57); ctx.line_to(lx - lr * 0.56, ly + dy_ray)
        stroke(ctx, PAL["ice"], 2.8, 0.55, dash=[12, 10])

    # ---- RIGHT: circular magnified microscope cross-section of nasal mucosa & cilia!
    ctx.save()
    ctx.translate(lx, ly)
    # outer frame ring
    ctx.new_path(); ctx.arc(0, 0, lr + 12, 0, TAU); fill(ctx, PAL["navy_deep"])
    ctx.new_path(); ctx.arc(0, 0, lr, 0, TAU); ctx.clip()

    # microscope background gradient (cool icy if sluggish, fresh teal if active)
    cold_k = clamp(1.0 - activity)
    top_c = "#0F2F45" if cold_k > 0.4 else "#0E3C4C"
    bot_c = "#173C54" if cold_k > 0.4 else "#1A5662"
    ctx.set_source(lin(0, -lr, 0, lr, [(0, top_c), (1, bot_c)]))
    ctx.rectangle(-lr, -lr, lr * 2, lr * 2); ctx.fill()

    # soft cold frost wisps entering top when cold
    if cold_k > 0.3:
        for i in range(5):
            fx = -lr + ((t * 58 + i * 98) % (lr * 2 + 60))
            fy = -lr * 0.55 + (i % 3) * 44 + 10 * sin(t * 2 + i)
            ell(ctx, fx, fy, 4.5, 4.5); fill(ctx, PAL["ice_l"], 0.55 * cold_k)

    # ---- cilia stalks rising gracefully UP from mucosal floor ONLY (like calm sea-grass!)
    floor_y = lr * 0.36
    speed = lerp(1.1, 4.8, clamp(activity))
    sway = lerp(0.18, 0.58, clamp(activity))
    droop = lerp(0.58, 0.0, clamp(activity))
    n_cilia = 16
    for i in range(n_cilia):
        cx_ = -lr * 0.84 + i * (lr * 1.68 / (n_cilia - 1))
        wave = sin(t * speed - i * 0.48)
        bend = sway * wave + droop * (0.45 + 0.15 * sin(i))
        h_c = 112 * lerp(0.68, 1.0, clamp(activity))
        tip_x = cx_ + bend * h_c * 0.92
        tip_y = floor_y - h_c * (1.0 - 0.16 * abs(bend))
        mid_x = cx_ + bend * h_c * 0.34
        mid_y = floor_y - h_c * 0.54
        c_col = "#8EE3F5" if cold_k > 0.45 else "#6AE0C5"
        ctx.move_to(cx_, floor_y + 6)
        ctx.curve_to(mid_x, mid_y, mid_x + bend * 18, tip_y + 18, tip_x, tip_y)
        stroke(ctx, c_col, 11.5)
        ctx.move_to(cx_, floor_y + 6)
        ctx.curve_to(mid_x, mid_y, mid_x + bend * 18, tip_y + 18, tip_x, tip_y)
        stroke(ctx, "#E8FFFD", 4.0, 0.7)

    # soft translucent mucus blanket gliding on top of cilia tips
    muc_y = floor_y - lerp(74, 126, clamp(activity))
    pts_muc = []
    for k in range(18):
        mx = -lr + k * (lr * 2 / 17)
        my = muc_y + 9 * sin(t * speed * 0.7 - k * 0.55)
        pts_muc.append((mx, my))
    ctx.new_path()
    ctx.move_to(*pts_muc[0])
    for p in pts_muc[1:]:
        ctx.line_to(*p)
    ctx.line_to(lr, muc_y + 26); ctx.line_to(-lr, muc_y + 26); ctx.close_path()
    fill(ctx, PAL["ice"], 0.22)
    poly(ctx, pts_muc, False); stroke(ctx, PAL["ice_l"], 4.0, 0.58)

    # virus particles drifting down when sluggish
    if show_virus:
        for i in range(4):
            ph = (t * 0.28 + i * 0.25) % 1.0
            vx = -120 + i * 82 + 16 * sin(t * 1.4 + i * 2)
            vy = -lr * 0.86 + ph * (lr * 0.92)
            virus_orb(ctx, vx, vy, 24 - 3 * (i % 2), t, seed=i, palette="coral" if i % 2 else "mint")
    else:
        # gentle trapped dust specks being swept safely away!
        for i in range(3):
            dx = -lr * 0.6 + ((t * lerp(18, 95, clamp(activity)) + i * 110) % (lr * 1.4))
            dy = muc_y + 2 + 5 * sin(t * 3 + i)
            ell(ctx, dx, dy, 8, 8); fill(ctx, PAL["gold"], 0.85)

    # smooth layered pink-coral mucosal epithelium cells along BOTTOM edge ONLY
    rrect(ctx, -lr - 4, floor_y, lr * 2 + 8, lr, 0); fill(ctx, "#D97F7C")
    for i in range(10):
        ex = -lr * 0.90 + i * (lr * 1.80 / 9)
        rrect(ctx, ex - 22, floor_y - 4, 44, 62, 16); fill(ctx, "#F0A5A0"); stroke(ctx, "#C76D6A", 3.0)
        ell(ctx, ex, floor_y + 28, 10, 14); fill(ctx, "#BA5C5B", 0.72)
    rrect(ctx, -lr - 4, floor_y + 62, lr * 2 + 8, lr, 0); fill(ctx, "#B65B5B")

    # glass sheen arc
    ctx.new_path(); ctx.arc(0, 0, lr - 18, radians(210), radians(265)); stroke(ctx, "#FFFFFF", 8, 0.16)
    ctx.restore()

    # crisp double rim border around microscope loupe
    ctx.new_path(); ctx.arc(lx, ly, lr, 0, TAU); stroke(ctx, PAL["ice"], 7.5)
    ctx.new_path(); ctx.arc(lx, ly, lr + 11, 0, TAU); stroke(ctx, PAL["navy_mid"], 3.0)
    # lens label badge inside top arc
    ui_pill(ctx, "MICROSCOPIC VIEW", lx, ly - lr + 48, 22, PAL["navy_deep"], PAL["ice_l"], 1.0, PAL["ice"], pad_x=22)

    ctx.restore()


# ------------------------------------------------------------------ Homeopathy Amber Bottle (clean editorial)
def homeo_bottle(ctx, cx, cy, s, t, u=1.0, label="HOMEOPATHY", sub="GLOBULES"):
    if u <= 0.01:
        return
    ink = PAL["ink"]
    k = max(0.05, back_out(clamp(u)))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s * k, s * k)

    # subtle shadow under bottle
    ell(ctx, 0, 212, 134, 22); fill(ctx, "#000000", 0.24)
    # amber glass body
    rrect(ctx, -118, -104, 236, 304, 42)
    ctx.set_source(lin(-118, 0, 118, 0, [(0, "#9E5317"), (0.28, "#D4842E"), (0.72, "#C47020"), (1, "#8C4612")]))
    ctx.fill()
    rrect(ctx, -118, -104, 236, 304, 42); stroke(ctx, ink, 6.0)
    # vertical glass specular highlight
    rrect(ctx, -92, -76, 22, 238, 11); fill(ctx, "#FFFFFF", 0.28)
    # bottle neck & white ribbed cap
    rrect(ctx, -50, -172, 100, 74, 10); fill(ctx, "#D18232"); stroke(ctx, ink, 5.5)
    rrect(ctx, -64, -228, 128, 62, 16); fill(ctx, PAL["cream"]); stroke(ctx, ink, 5.5)
    for dx in (-38, -12, 14, 40):
        ctx.move_to(dx, -216); ctx.line_to(dx, -178); stroke(ctx, "#D8CFC0", 3.5)

    # cream apothecary label
    rrect(ctx, -96, -34, 192, 164, 16); fill(ctx, PAL["paper"]); stroke(ctx, PAL["gold_d"], 4.0)
    rrect(ctx, -84, -22, 168, 140, 10); stroke(ctx, PAL["gold"], 1.8, 0.7)
    text(ctx, label, 0, 16, 26, ink, "cond", align="center", bold=True, track=0.05, max_w=156)
    text(ctx, sub, 0, 48, 20, PAL["teal"], "mono", align="center", bold=True, max_w=156)
    # neat little botanical leaf mark
    med_icon(ctx, "leaf", 0, 86, 22, PAL["sage_l"])

    # sparkling sugar globules gently floating at base
    for i in range(6):
        gx = -126 + i * 50 + 6 * sin(t * 1.4 + i)
        gy = 208 - 10 * abs(sin(t * 1.3 + i * 0.9))
        ell(ctx, gx, gy, 14, 14); fill(ctx, "#FFFFFF"); stroke(ctx, ink, 3.0)
        ell(ctx, gx - 4, gy - 4, 4.5, 4.5); fill(ctx, "#E4EEF2")
    ctx.restore()


# ------------------------------------------------------------------ Immune Shield Hero (NO awkward smiley eyes!)
def immune_shield(ctx, cx, cy, s, t, u=1.0):
    ink = PAL["ink"]
    k = max(0.05, back_out(clamp(u)))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s * k, s * k)

    # outer pulse ring
    p = (t * 0.55) % 1.0
    ctx.new_path(); ctx.arc(0, 0, 165 + 75 * p, 0, TAU); stroke(ctx, PAL["mint"], 4.5, 0.45 * (1 - p))
    ctx.new_path(); ctx.arc(0, 0, 165, 0, TAU); fill(ctx, PAL["mint"], 0.14); stroke(ctx, PAL["mint"], 4.5, 0.65)

    # layered shield silhouette
    def shield_path(sc_):
        ctx.new_path()
        ctx.move_to(0, -148 * sc_)
        ctx.line_to(122 * sc_, -92 * sc_)
        ctx.line_to(104 * sc_, 32 * sc_)
        ctx.curve_to(82 * sc_, 108 * sc_, 34 * sc_, 146 * sc_, 0, 164 * sc_)
        ctx.curve_to(-34 * sc_, 146 * sc_, -82 * sc_, 108 * sc_, -104 * sc_, 32 * sc_)
        ctx.line_to(-122 * sc_, -92 * sc_)
        ctx.close_path()

    shield_path(1.0)
    ctx.set_source(lin(-120, -140, 120, 160, [(0, "#6CE5C8"), (0.55, PAL["teal"]), (1, "#125E66")]))
    ctx.fill()
    shield_path(1.0); stroke(ctx, "#E4FFF9", 6.5)
    shield_path(0.84); stroke(ctx, "#FFFFFF", 2.5, 0.35)

    # crisp check mark center
    ctx.move_to(-44, 4); ctx.line_to(-10, 38); ctx.line_to(52, -32)
    stroke(ctx, "#FFFFFF", 22)
    ctx.restore()


# ------------------------------------------------------------------ Warm Closed Room Circulation (Scene 4)
def warm_room_airflow(ctx, t):
    """Distinct editorial cutaway illustrating why viruses linger inside warm closed rooms."""
    ink = PAL["ink"]
    clean_bg(ctx, "#1B283A", "#2C3B50")
    # cutaway room box
    rx, ry, rw, rh = 100, 465, 880, 905
    rrect(ctx, rx, ry, rw, rh, 36); fill(ctx, "#F3EAE0"); stroke(ctx, PAL["gold"], 5.0)
    ctx.save()
    rrect(ctx, rx + 4, ry + 4, rw - 8, rh - 8, 32); ctx.clip()
    # warm amber ambient interior
    ctx.set_source(lin(rx, ry, rx, ry + rh, [(0, "#F9E9D2"), (0.7, "#F2D5B3"), (1, "#E6BE94")]))
    ctx.rectangle(rx, ry, rw, rh); ctx.fill()
    # floor strip
    ctx.rectangle(rx, ry + rh - 120, rw, 120); fill(ctx, "#A7744B")
    ctx.move_to(rx, ry + rh - 120); ctx.line_to(rx + rw, ry + rh - 120); stroke(ctx, ink, 3.5)

    # closed window with cold frost outside (clearly SHUT!)
    wx, wy, ww, wh = rx + 62, ry + 115, 244, 265
    rrect(ctx, wx - 10, wy - 10, ww + 20, wh + 20, 12); fill(ctx, "#FFFFFF"); stroke(ctx, ink, 4)
    ctx.set_source(lin(0, wy, 0, wy + wh, [(0, "#5C98C2"), (1, "#A8D4EC")]))
    ctx.rectangle(wx, wy, ww, wh); ctx.fill()
    ctx.move_to(wx + ww / 2, wy); ctx.line_to(wx + ww / 2, wy + wh); stroke(ctx, "#FFFFFF", 8)
    ctx.move_to(wx, wy + wh / 2); ctx.line_to(wx + ww, wy + wh / 2); stroke(ctx, "#FFFFFF", 8)
    # BAND badge placed cleanly ABOVE window — never overlaps circulating virus!
    ui_pill(ctx, "BAND", wx + ww / 2, wy - 44, 24, PAL["navy"], PAL["ice"], 1.0, PAL["ice"], pad_x=22)

    # sleek room heater radiating warm waves (right side floor)
    hx, hy = rx + rw - 210, ry + rh - 245
    rrect(ctx, hx, hy, 146, 125, 16); fill(ctx, "#FFFFFF"); stroke(ctx, ink, 4)
    for dx in (26, 56, 86, 116):
        rrect(ctx, hx + dx - 6, hy + 22, 12, 82, 6); fill(ctx, PAL["coral"], 0.85)
    for i in range(3):
        ph = (t * 0.9 + i * 0.33) % 1.0
        wy_h = hy - 22 - 80 * ph
        ctx.move_to(hx + 34 + i * 40, wy_h + 24)
        ctx.curve_to(hx + 22 + i * 40, wy_h + 8, hx + 46 + i * 40, wy_h - 6, hx + 34 + i * 40, wy_h - 24)
        stroke(ctx, PAL["coral"], 4.5, 0.72 * (1 - ph))

    # circular stagnant airflow loop arrow
    cx_a, cy_a, ra = rx + rw * 0.52, ry + 510, 198
    for k in range(3):
        a0 = t * 0.85 + k * TAU / 3
        a1 = a0 + 1.25
        ctx.new_path(); ctx.arc(cx_a, cy_a, ra, a0, a1)
        stroke(ctx, PAL["coral"], 7.5, 0.45)
        tx_, ty_ = cx_a + cos(a1) * ra, cy_a + sin(a1) * ra
        ang_h = a1 + pi / 2
        poly(ctx, [
            (tx_ + cos(ang_h) * 18, ty_ + sin(ang_h) * 18),
            (tx_ + cos(ang_h + 2.3) * 18, ty_ + sin(ang_h + 2.3) * 18),
            (tx_ + cos(ang_h - 2.3) * 18, ty_ + sin(ang_h - 2.3) * 18),
        ])
        fill(ctx, PAL["coral"], 0.68)

    # circulating virus orbs trapped inside loop!
    for i in range(7):
        ang = t * 0.62 + i * TAU / 7
        rr = ra + 28 * sin(i * 1.9 + t * 1.2)
        vx = cx_a + cos(ang) * rr * 1.05
        vy = cy_a + sin(ang) * rr * 0.85
        virus_orb(ctx, vx, vy, 26 if i % 2 else 20, t, seed=i, palette="coral" if i % 2 else "mint")

    ctx.restore()


# ------------------------------------------------------------------ Red-Flag Checklist Row (uncluttered, 100% readable!)
def red_flag_row(ctx, cx, cy, w, h, kind, label, u=1.0, active=False, accent=PAL["coral"]):
    if u <= 0.01:
        return
    k = max(0.05, back_out(clamp(u)))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    bg = "#FFF1EE" if active else PAL["paper"]
    rrect(ctx, -w / 2, -h / 2 + 5, w, h, 24); fill(ctx, "#000000", 0.14)
    rrect(ctx, -w / 2, -h / 2, w, h, 24); fill(ctx, bg)
    rrect(ctx, -w / 2, -h / 2, w, h, 24); stroke(ctx, accent if active else "#E2DDD2", 4.5 if active else 2.5)
    # icon circle left
    ell(ctx, -w / 2 + 78, 0, 48, 48); fill(ctx, accent, 0.16 if not active else 0.95)
    med_icon(ctx, kind, -w / 2 + 78, 0, 26, "#FFFFFF" if active else accent)
    # clear readable label (NEVER obscured by ovals or stamps!)
    text(ctx, label, -w / 2 + 154, 15, 44, PAL["ink"], "cond", align="left", bold=True, max_w=w - 230)
    # right status dot
    ell(ctx, w / 2 - 48, 0, 14, 14); fill(ctx, accent if active else "#D8D2C5")
    ctx.restore()
