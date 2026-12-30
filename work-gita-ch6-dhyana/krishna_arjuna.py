"""Reverent 2D vector illustrations: Krishna, Arjuna and Kurukshetra battlefield.

Original stylised devotional art drawn in PyCairo. No real-person likeness, no gore.
Used for occasional full-scene cutaways in the Gita Chapter 6 film.
"""
import math
from collections import OrderedDict
import cairo
from techcm.core import clamp, lerp, smooth, seg, ease_out, ease_io, back_out, TAU, ell, rrect, poly, blob, spline_pts, lin, rad, fill, stroke, hash1
import props as P

LW, LH = 1080, 1920
_bg_cache = OrderedDict()

# ---------------------------------------------------------------- palette helpers
def _rgba(c, a=1.0):
    c = c.lstrip("#")
    return (int(c[0:2], 16) / 255.0, int(c[2:4], 16) / 255.0, int(c[4:6], 16) / 255.0, a)


def _lin(x0, y0, x1, y1, stops, a=1.0):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for it in stops:
        p, c = it[0], it[1]; al = it[2] if len(it) > 2 else 1.0
        r, gg, b, _ = _rgba(c); g.add_color_stop_rgba(p, r, gg, b, a * al)
    return g


def _rad(fx, fy, r0, cx, cy, r1, stops, a=1.0):
    g = cairo.RadialGradient(fx, fy, r0, cx, cy, r1)
    for it in stops:
        p, c = it[0], it[1]; al = it[2] if len(it) > 2 else 1.0
        r, gg, b, _ = _rgba(c); g.add_color_stop_rgba(p, r, gg, b, a * al)
    return g


def _fill(ctx, grad, keep=False):
    ctx.set_source(grad); ctx.fill_preserve() if keep else ctx.fill()


def _stroke(ctx, col, lw, a=1.0, cap="round"):
    r, g, b, _ = _rgba(col); ctx.set_source_rgba(r, g, b, a)
    ctx.set_line_width(lw); ctx.set_line_cap({"round": cairo.LINE_CAP_ROUND, "butt": cairo.LINE_CAP_BUTT}[cap])
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()


def _ell_grad(ctx, cx, cy, rx, ry, grad, rot=0.0):
    ctx.save(); ctx.translate(cx, cy)
    if rot: ctx.rotate(rot)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3)); ctx.new_sub_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _fill(ctx, grad)


def _glow(ctx, cx, cy, r, c1, c2, a=0.6):
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
    ctx.set_source(_rad(cx, cy, 4, cx, cy, r, [(0.0, c1, a), (0.4, c2, a * 0.42), (0.75, c2, a * 0.12), (1.0, c2, 0.0)]))
    ell(ctx, cx, cy, r, r); ctx.fill(); ctx.restore()


def _star4(ctx, x, y, r, col, a=1.0):
    ctx.new_path()
    for i in range(8):
        ang = i * math.pi / 4; rr = r if i % 2 == 0 else r * 0.26
        px, py = x + math.cos(ang) * rr, y + math.sin(ang) * rr
        ctx.move_to(px, py) if i == 0 else ctx.line_to(px, py)
    ctx.close_path(); ctx.set_source_rgba(*_rgba(col, a)); ctx.fill()


# ---------------------------------------------------------------- battlefield backgrounds
MODES = {
    "dawn": dict(top="#130B38", mid="#5A2258", low="#D9662E", horizon="#FFD27A", ground1="#7A3A2A", ground2="#1A0A1E",
                 sun=(760, 700, 96, "#FFE0A0"), dust="#FFD0A0", army_a="#2A1648", army_b="#1B1038", flag_a="#F58A2B", flag_b="#1FB6B0"),
    "storm": dict(top="#070D26", mid="#1E2850", low="#4A3A66", horizon="#C97A6A", ground1="#3A2438", ground2="#0B0818",
                  sun=(760, 690, 70, "#E8E0FF"), dust="#B8B0D8", army_a="#161C3A", army_b="#0C1028", flag_a="#FF6B6B", flag_b="#6A7AE0"),
    "golden": dict(top="#2A1240", mid="#7A3048", low="#E08A3A", horizon="#FFE0A0", ground1="#8A4A2A", ground2="#1E0A1E",
                   sun=(540, 640, 120, "#FFF0B0"), dust="#FFE0B0", army_a="#3A1A40", army_b="#24102E", flag_a="#F58A2B", flag_b="#FFD05A"),
    "dusk": dict(top="#120A30", mid="#431A4A", low="#9A3440", horizon="#F0A24A", ground1="#5A2A32", ground2="#140818",
                 sun=(720, 700, 86, "#FFD08A"), dust="#E8B090", army_a="#241438", army_b="#140C24", flag_a="#FF8A4A", flag_b="#6FE7DD"),
    "sunset": dict(top="#1A0A2E", mid="#601A3E", low="#C94E2A", horizon="#FFD27A", ground1="#6A3426", ground2="#160818",
                   sun=(540, 690, 110, "#FFE4A0"), dust="#FFD0A0", army_a="#2E1438", army_b="#180C22", flag_a="#F58A2B", flag_b="#1FB6B0"),
}


def _army(ctx, side, y, t, col, flag_col, flag_col2):
    """Distant army silhouettes: soldiers, spears, flags, elephants, chariots."""
    x0 = 80 if side == "left" else 1000
    d = 1 if side == "left" else -1
    # ground haze behind army
    ctx.set_source(_lin(0, y - 80, 0, y + 60, [(0, col, 0.0), (0.5, col, 0.85), (1, col, 0.95)]))
    ctx.rectangle(0 if side == "left" else 600, y - 90, 480, 150); ctx.fill()
    # chariots / elephants / soldiers rows
    for i in range(16):
        px = x0 + d * (i * 27 + 12 * hash1(i, 11 + (0 if side == "left" else 7)))
        h = 70 + 26 * hash1(i, 23)
        py = y + 10 * hash1(i, 31)
        if i % 6 == 0:
            # elephant silhouette
            _ell_grad(ctx, px, py - 44, 44, 32, _lin(px - 44, py - 70, px + 44, py - 10, [(0, col), (1, "#05030A")]))
            _ell_grad(ctx, px + d * 36, py - 56, 22, 24, _lin(px + d * 20, py - 80, px + d * 50, py - 30, [(0, col), (1, "#05030A")]))
            ctx.new_path(); ctx.move_to(px + d * 46, py - 44); ctx.curve_to(px + d * 62, py - 26, px + d * 56, py - 2, px + d * 64, py + 10)
            _stroke(ctx, col, 12, 0.95)
            for k in (-1, 1):
                ctx.new_path(); ctx.move_to(px + k * 22, py - 16); ctx.line_to(px + k * 22, py + 14); _stroke(ctx, col, 10, 0.95)
            # howdah flag
            ctx.new_path(); ctx.move_to(px, py - 74); ctx.line_to(px, py - 128); _stroke(ctx, col, 4, 0.95)
            _flag(ctx, px, py - 128, 0.55, col2=flag_col if i % 12 == 0 else flag_col2, t=t, simple=True)
        elif i % 5 == 1:
            # chariot silhouette with flag
            _ell_grad(ctx, px, py - 24, 34, 16, _lin(px - 30, py - 40, px + 30, py - 10, [(0, col), (1, "#05030A")]))
            ctx.new_path(); ctx.arc(px - 14, py - 4, 17, 0, TAU); ctx.arc(px + 16, py - 4, 17, 0, TAU); _stroke(ctx, col, 5, 0.95)
            ctx.new_path(); ctx.move_to(px, py - 32); ctx.line_to(px, py - 96); _stroke(ctx, col, 4, 0.95)
            _flag(ctx, px, py - 96, 0.7, col2=flag_col if i % 2 == 0 else flag_col2, t=t, simple=True)
        else:
            # soldier: head, torso, spear, shield
            ell(ctx, px, py - h + 10, 9, 10); ctx.set_source_rgba(*_rgba(col, 0.95)); ctx.fill()
            rrect(ctx, px - 10, py - h + 20, 20, h - 28, 7); ctx.set_source_rgba(*_rgba(col, 0.95)); ctx.fill()
            ctx.new_path(); ctx.move_to(px + d * 14, py - h - 8); ctx.line_to(px + d * 12, py + 14); _stroke(ctx, col, 3.5, 0.9)
            poly(ctx, [(px + d * 14, py - h - 20), (px + d * 6, py - h - 4), (px + d * 22, py - h - 4)]); ctx.set_source_rgba(*_rgba(col, 0.9)); ctx.fill()
            if i % 3 == 0:
                ell(ctx, px - d * 12, py - h + 44, 11, 14); ctx.set_source_rgba(*_rgba(col, 0.8)); ctx.fill()


def _flag(ctx, x, y, s, col2="#F58A2B", t=0.0, simple=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(40, -8 + 6 * math.sin(t * 2.2 + x * 0.01), 78, 8 + 8 * math.sin(t * 2.0 + x * 0.02 + 1), 128, -4)
    ctx.line_to(112, 44); ctx.curve_to(76, 52, 40, 38, 0, 50); ctx.close_path()
    ctx.set_source(_lin(0, 0, 120, 50, [(0, col2), (1, "#8A2A1A")])); ctx.fill_preserve()
    _stroke(ctx, "#FFE0A0", 4, 0.75)
    if not simple:
        _star4(ctx, 58, 22, 16, "#FFF2C8", 0.85)
    ctx.restore()


def _draw_battlefield_bg(ctx, mode):
    th = MODES[mode]
    # sky
    ctx.set_source(_lin(0, 0, 0, 1150, [(0.0, th["top"]), (0.38, th["mid"]), (0.70, th["low"]), (0.86, th["horizon"]), (1.0, th["ground2"])]))
    ctx.rectangle(0, 0, LW, 1300); ctx.fill()
    sx, sy, sr, sc = th["sun"]
    # sun glow
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
    ctx.set_source(_rad(sx, sy, 10, sx, sy, 620, [(0.0, sc, 0.8), (0.3, sc, 0.34), (0.65, th["horizon"], 0.14), (1.0, th["horizon"], 0.0)]))
    ctx.rectangle(0, 0, LW, 1300); ctx.fill(); ctx.restore()
    # sun disc
    _ell_grad(ctx, sx, sy, sr, sr, _rad(sx - sr * 0.3, sy - sr * 0.3, 4, sx, sy, sr * 1.1, [(0.0, "#FFFFFF"), (0.5, sc), (1.0, th["horizon"])]))
    # clouds
    for i, (cx, cy, cw, ch, al) in enumerate(((210, 640, 360, 38, 0.34), (820, 590, 420, 44, 0.28), (500, 520, 320, 30, 0.20), (150, 760, 440, 30, 0.26), (930, 730, 360, 26, 0.22))):
        ctx.save(); ctx.translate(cx + 18 * math.sin(i * 1.7), cy); ctx.scale(cw, ch)
        ctx.set_source(_rad(0, 0, 0, 0, 0, 1, [(0.0, th["dust"], al), (0.6, th["dust"], al * 0.42), (1.0, th["dust"], 0.0)]))
        ctx.arc(0, 0, 1, 0, TAU); ctx.fill(); ctx.restore()
    # birds
    for i in range(7):
        bx = 180 + i * 110 + 20 * hash1(i, 3); by = 470 + 50 * hash1(i, 4) + 8 * math.sin(i)
        ctx.new_path(); ctx.move_to(bx - 14, by); ctx.curve_to(bx - 6, by - 8, bx - 2, by - 8, bx, by); ctx.curve_to(bx + 2, by - 8, bx + 6, by - 8, bx + 14, by)
        _stroke(ctx, "#1A0A20", 3.5, 0.55)
    # distant hills / treeline
    blob(ctx, [(-40, 830), (120, 770), (290, 800), (470, 760), (680, 790), (880, 750), (1120, 790), (1120, 980), (-40, 980)], n=8)
    ctx.set_source(_lin(0, 740, 0, 960, [(0, th["army_b"], 0.9), (1, th["ground2"], 1.0)])); ctx.fill()
    # Kurukshetra plain
    ctx.set_source(_lin(0, 820, 0, 1920, [(0.0, th["ground1"]), (0.22, th["ground1"]), (0.55, th["ground2"]), (1.0, "#07030C")]))
    ctx.rectangle(0, 820, LW, 1100); ctx.fill()
    # sun reflection / dust band on horizon
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
    ctx.set_source(_lin(0, 800, 0, 980, [(0, th["horizon"], 0.34), (0.4, th["horizon"], 0.12), (1, th["horizon"], 0.0)]))
    ctx.rectangle(0, 800, LW, 200); ctx.fill(); ctx.restore()
    # armies left & right
    _army(ctx, "left", 850, 0.0, th["army_a"], th["flag_a"], th["flag_b"])
    _army(ctx, "right", 860, 0.0, th["army_b"], th["flag_b"], th["flag_a"])
    # ground streaks / chariot tracks
    for i in range(10):
        yy = 900 + i * 42; xx = 120 + (i * 173) % 520
        ctx.new_path(); ctx.move_to(xx, yy); ctx.curve_to(xx + 100, yy - 8, xx + 220, yy + 8, xx + 330, yy)
        _stroke(ctx, th["dust"], 4, 0.10 + 0.04 * (i % 3))
    # dark bottom wash for cards
    ctx.set_source(_lin(0, 1250, 0, LH, [(0, "#07030C", 0.0), (0.45, "#07030C", 0.62), (1, "#05020A", 0.92)]))
    ctx.rectangle(0, 1250, LW, 670); ctx.fill()


def get_battle_bg(mode):
    if mode not in _bg_cache:
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, LW * 2, LH * 2)
        c = cairo.Context(surf); c.scale(2, 2); _draw_battlefield_bg(c, mode); surf.flush()
        _bg_cache[mode] = surf
        while len(_bg_cache) > 2:
            _bg_cache.popitem(last=False)
    return _bg_cache[mode]


def battlefield(ctx, t, mode="dawn"):
    """Blit cached 4K battlefield background; caller is in 2x logical context."""
    surf = get_battle_bg(mode)
    ctx.save(); ctx.identity_matrix(); ctx.set_source_surface(surf, 0, 0); ctx.paint(); ctx.restore()
    th = MODES[mode]
    sx, sy, sr, sc = th["sun"]
    p = 0.85 + 0.15 * math.sin(t * 1.1)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
    ctx.set_source(_rad(sx, sy, sr * 0.6, sx, sy, sr * 3.2, [(0.0, sc, 0.22 * p), (0.5, sc, 0.08 * p), (1.0, sc, 0.0)]))
    ell(ctx, sx, sy, sr * 3.2, sr * 3.2); ctx.fill(); ctx.restore()
    # slow drifting dust / petals
    for i in range(14):
        k = (t * (0.035 + 0.025 * hash1(i, 5)) + hash1(i, 6)) % 1.0
        x = 100 + hash1(i, 7) * 900 + 40 * math.sin(t * 0.5 + i)
        y = 820 - k * 220 + 18 * math.sin(t * 0.8 + i * 1.3)
        _star4(ctx, x, y, 4 + 4 * hash1(i, 8), th["dust"], 0.22 + 0.22 * math.sin(k * math.pi))
    for i in range(8):
        # small flags fluttering in mid-ground
        fx = 80 + i * 130 + 30 * math.sin(i * 1.9); fy = 815 + 12 * (i % 3)
        _flag(ctx, fx, fy, 0.42, col2=th["flag_a"] if i % 2 else th["flag_b"], t=t, simple=True)


# ---------------------------------------------------------------- horses & chariot
def _horse(ctx, x, y, s, col, t, phase=0.0, flip=1, tack="#D4A23A", plume="#1FB6B0"):
    """Stylised white horse in profile facing +x (flip=-1 faces left). y = ground."""
    ctx.save(); ctx.translate(x, y + 3 * math.sin(t * 2.0 + phase)); ctx.scale(s * flip, s)
    # legs (4, simple tapered strokes)
    for i, (lx, lw, ph) in enumerate(((-38, 15, 0.0), (-20, 13, 0.6), (34, 15, 0.3), (52, 13, 0.9))):
        sw = 5 * math.sin(t * 2.2 + phase + ph)
        ctx.new_path(); ctx.move_to(lx, -62); ctx.curve_to(lx + sw, -34, lx - sw, -12, lx + sw * 0.6, 0)
        _stroke(ctx, "#8A6A4A", lw + 4, 0.45); ctx.new_path(); ctx.move_to(lx, -62); ctx.curve_to(lx + sw, -34, lx - sw, -12, lx + sw * 0.6, 0)
        _stroke(ctx, col, lw, 1.0)
    # tail
    ctx.new_path(); ctx.move_to(-62, -116); ctx.curve_to(-98, -104 + 8 * math.sin(t * 2 + phase), -104, -66, -92, -40 + 6 * math.sin(t * 2.4 + phase))
    _stroke(ctx, "#C8B8A0", 18, 0.95); ctx.new_path(); ctx.move_to(-62, -116); ctx.curve_to(-92, -100, -96, -70, -88, -48)
    _stroke(ctx, "#FFFFFF", 8, 0.8)
    # body
    _ell_grad(ctx, 0, -100, 78, 46, _rad(-24, -122, 4, 0, -100, 96, [(0.0, "#FFFFFF"), (0.45, "#F2EAD8"), (0.82, col), (1.0, "#B8A888")]))
    # neck
    ctx.new_path(); ctx.move_to(42, -124); ctx.curve_to(64, -166, 82, -192, 96, -208)
    ctx.line_to(126, -186); ctx.curve_to(106, -152, 92, -116, 70, -86); ctx.close_path()
    ctx.set_source(_lin(40, -200, 112, -90, [(0.0, "#FFFFFF"), (0.55, "#F0E6D2"), (1.0, col)])); ctx.fill_preserve()
    _stroke(ctx, "#8A7458", 3.5, 0.45)
    # head
    _ell_grad(ctx, 126, -202, 38, 23, _rad(116, -212, 2, 126, -202, 42, [(0.0, "#FFFFFF"), (0.6, "#F0E6D2"), (1.0, col)]), rot=0.55)
    ctx.new_path(); ctx.move_to(154, -182); ctx.curve_to(172, -172, 176, -158, 164, -150); ctx.curve_to(150, -158, 144, -166, 140, -174); ctx.close_path()
    ctx.set_source(_lin(140, -180, 172, -150, [(0.0, "#F8F0E0"), (1.0, col)])); ctx.fill_preserve(); _stroke(ctx, "#8A7458", 3, 0.45)
    # ear + eye + nostril
    poly(ctx, [(98, -222), (104, -246), (116, -224)]); _fill(ctx, _lin(100, -246, 116, -222, [(0, "#FFFFFF"), (1, col)]))
    ell(ctx, 128, -210, 5.5, 6.5); ctx.set_source_rgba(*_rgba("#2A160C")); ctx.fill()
    ell(ctx, 126.5, -212, 2, 2.2); ctx.set_source_rgba(1, 1, 1, 0.85); ctx.fill()
    ell(ctx, 162, -168, 4, 3); ctx.set_source_rgba(*_rgba("#5A3A2A", 0.8)); ctx.fill()
    # mane
    for k in range(7):
        mx = 58 + k * 7; my = -150 - k * 10
        ctx.new_path(); ctx.move_to(mx, my); ctx.curve_to(mx - 12, my - 12, mx - 22, my - 4, mx - 26, my + 8 + 4 * math.sin(t * 3 + k))
        _stroke(ctx, "#E8DCC8", 10, 0.95)
    # golden harness
    ctx.new_path(); ctx.move_to(64, -150); ctx.curve_to(82, -120, 90, -104, 84, -84); _stroke(ctx, "#5A3408", 12, 0.5)
    ctx.new_path(); ctx.move_to(64, -150); ctx.curve_to(82, -120, 90, -104, 84, -84); _stroke(ctx, tack, 7, 1.0)
    ctx.new_path(); ctx.move_to(110, -208); ctx.curve_to(124, -196, 136, -184, 146, -178); _stroke(ctx, "#5A3408", 10, 0.5)
    ctx.new_path(); ctx.move_to(110, -208); ctx.curve_to(124, -196, 136, -184, 146, -178); _stroke(ctx, tack, 6, 1.0)
    # saddle cloth
    rrect(ctx, -28, -132, 56, 50, 12); _fill(ctx, _lin(0, -132, 0, -82, [(0, "#F58A2B"), (1, "#9A2A16")]), keep=True); _stroke(ctx, "#FFE08A", 4, 0.9)
    # peacock plume on head
    ctx.save(); ctx.translate(108, -232); ctx.rotate(0.25 + 0.05 * math.sin(t * 2 + phase))
    ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(6, -26, 16, -40, 26, -52); _stroke(ctx, "#0E7A62", 5, 0.95)
    _ell_grad(ctx, 28, -54, 14, 20, _rad(24, -60, 1, 28, -54, 22, [(0.0, "#FFE08A"), (0.35, "#1FB6B0"), (1.0, "#0B3F6E")]), rot=0.3)
    ctx.restore()
    ctx.restore()


def _chariot_base(ctx, t, glow_col="#FFE08A"):
    # flag pole at back
    ctx.new_path(); ctx.move_to(-188, -120); ctx.line_to(-188, -548); _stroke(ctx, "#3A1E08", 9, 0.85)
    ctx.new_path(); ctx.move_to(-188, -548); ctx.line_to(-188, -524); _stroke(ctx, "#F6D06A", 5, 1.0)
    # peacock flag
    ctx.save(); ctx.translate(-188, -540)
    for k in range(3):
        ctx.save(); ctx.rotate(-0.12 + k * 0.16)
        ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(40, -14 + 6 * math.sin(t * 2.4 + k), 78, 6 + 8 * math.sin(t * 2.1 + k), 120, -2)
        ctx.line_to(106, 46); ctx.curve_to(74, 52, 38, 36, 0, 50); ctx.close_path()
        ctx.set_source(_lin(0, 0, 120, 50, [(0, ["#1FB6B0", "#F58A2B", "#1B8E7A"][k]), (1, ["#0B3F6E", "#9A2A16", "#0B3A2A"][k])]))
        ctx.fill_preserve(); _stroke(ctx, "#FFE08A", 4, 0.8)
        _star4(ctx, 56, 22, 13, "#FFF2C8", 0.85)
        ctx.restore()
    ctx.restore()
    # back wheel
    for wx, r, lw, hub in ((-108, 78, 12, 20), (112, 86, 14, 22)):
        ctx.save(); ctx.translate(wx, -r)
        # tire
        ctx.new_path(); ctx.arc(0, 0, r, 0, TAU); _stroke(ctx, "#3A1E08", lw + 8, 0.75)
        ctx.new_path(); ctx.arc(0, 0, r, 0, TAU); ctx.set_source(_lin(-r, -r, r, r, [(0, "#FFF0A8"), (0.45, "#E0AE44"), (1, "#7A4A0A")])); ctx.set_line_width(lw); ctx.stroke()
        # spokes
        rot = t * 0.55
        for k in range(12):
            aa = rot + k * TAU / 12
            ctx.new_path(); ctx.move_to(math.cos(aa) * 14, math.sin(aa) * 14); ctx.line_to(math.cos(aa) * (r - 8), math.sin(aa) * (r - 8))
            _stroke(ctx, "#FFE08A", 5, 0.92)
        # inner rim + hub
        ctx.new_path(); ctx.arc(0, 0, r * 0.72, 0, TAU); _stroke(ctx, "#B77A1E", 4, 0.8)
        _ell_grad(ctx, 0, 0, hub, hub, _rad(-hub * 0.3, -hub * 0.3, 2, 0, 0, hub * 1.1, [(0.0, "#FFF6C8"), (0.5, "#E8B64A"), (1.0, "#7A4A0A")]))
        ctx.new_path(); ctx.arc(0, 0, hub, 0, TAU); _stroke(ctx, "#5A3408", 4, 0.75)
        ctx.restore()
    # axle / pole to horses
    ctx.new_path(); ctx.move_to(60, -92); ctx.line_to(370, -78); _stroke(ctx, "#3A1E08", 15, 0.8)
    ctx.new_path(); ctx.move_to(60, -92); ctx.line_to(370, -78); _stroke(ctx, "#D4A23A", 9, 1.0)
    # chariot body
    ctx.new_path(); ctx.move_to(-162, -142); ctx.curve_to(-140, -182, -70, -196, 0, -196); ctx.curve_to(74, -196, 146, -180, 172, -140)
    ctx.line_to(166, -112); ctx.curve_to(90, -132, -90, -132, -166, -112); ctx.close_path()
    _fill(ctx, _lin(0, -196, 0, -110, [(0.0, "#FFE08A"), (0.35, "#D4A23A"), (0.75, "#9A5A14"), (1.0, "#5A2E08")]), keep=True)
    _stroke(ctx, "#3A1C04", 5, 0.8)
    # red cloth drape
    ctx.new_path(); ctx.move_to(-150, -136); ctx.curve_to(-90, -158, 90, -158, 150, -136); ctx.line_to(146, -96); ctx.curve_to(80, -116, -80, -116, -146, -96); ctx.close_path()
    _fill(ctx, _lin(0, -158, 0, -96, [(0.0, "#B3261E"), (0.6, "#7A1420"), (1.0, "#3A0812")]), keep=True)
    _stroke(ctx, "#FFD27A", 4, 0.85)
    # gold rails & front ornament
    for yy in (-176, -160):
        ctx.new_path(); ctx.move_to(-140, yy); ctx.curve_to(-60, yy - 18, 70, yy - 18, 146, yy); _stroke(ctx, "#FFF0A8", 5, 0.9)
    for k in range(7):
        xx = -110 + k * 36
        ctx.new_path(); ctx.move_to(xx, -182); ctx.line_to(xx, -140); _stroke(ctx, "#FFE08A", 4, 0.75)
    # little bells
    for bx in (-60, 0, 60):
        _ell_grad(ctx, bx, -122, 9, 11, _rad(bx - 3, -126, 1, bx, -122, 12, [(0, "#FFF6C8"), (0.6, "#E8B64A"), (1, "#7A4A0A")]))
    # glow
    if glow_col:
        _glow(ctx, -40, -360, 240, "#FFF0B0", "#FFB347", 0.35)


def _krishna_small(ctx, t, pose="advice", x=-48, y=-148):
    """Krishna standing on chariot; feet at (x,y)."""
    ctx.save(); ctx.translate(x, y)
    # aura / chakra behind
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
    ctx.set_source(_rad(0, -270, 10, 0, -270, 190, [(0.0, "#FFF6C8", 0.5), (0.45, "#FFD27A", 0.22), (1.0, "#FFD27A", 0.0)]))
    ell(ctx, 0, -270, 190, 190); ctx.fill(); ctx.restore()
    # chakra disc behind right shoulder
    ctx.save(); ctx.translate(74, -330); ctx.rotate(t * 0.45)
    for k in range(12):
        aa = k * TAU / 12
        ctx.save(); ctx.rotate(aa)
        poly(ctx, [(0, -62), (12, -84), (0, -108), (-12, -84)]); _fill(ctx, _lin(0, -108, 0, -62, [(0, "#FFF6C8"), (0.5, "#F2C24E"), (1, "#A86A14")]), keep=True); _stroke(ctx, "#5A3408", 2.6, 0.7)
        ctx.restore()
    ctx.new_path(); ctx.arc(0, 0, 62, 0, TAU); _stroke(ctx, "#FFE08A", 9, 0.95)
    ctx.new_path(); ctx.arc(0, 0, 42, 0, TAU); _stroke(ctx, "#F2C24E", 5, 0.9)
    _ell_grad(ctx, 0, 0, 20, 20, _rad(-6, -6, 1, 0, 0, 24, [(0, "#FFFBE0"), (0.5, "#F2C24E"), (1, "#8A5A14")]))
    ctx.restore()
    # legs / dhoti (yellow silk)
    for sign in (-1, 1):
        _ell_grad(ctx, sign * 15, -20, 17, 22, _lin(sign * 15 - 14, -40, sign * 15 + 14, 0, [(0, "#FFE08A"), (0.5, "#F0A83A"), (1, "#B85A14")]))
    ctx.new_path(); ctx.move_to(-38, -44); ctx.curve_to(-46, -92, -40, -146, -32, -176); ctx.line_to(32, -176)
    ctx.curve_to(40, -146, 46, -92, 38, -44); ctx.close_path()
    _fill(ctx, _lin(-40, -176, 40, -44, [(0.0, "#FFF0A8"), (0.35, "#FFC94A"), (0.75, "#E88A1E"), (1.0, "#9A4A0C")]), keep=True)
    _stroke(ctx, "#FFE9A8", 4, 0.9)
    # dhoti folds + gold hem
    for k in (-16, 0, 16):
        ctx.new_path(); ctx.move_to(k, -160); ctx.curve_to(k * 1.3, -120, k * 1.4, -80, k * 1.1, -48); _stroke(ctx, "#B85A14", 3.2, 0.45)
    ctx.new_path(); ctx.move_to(-38, -58); ctx.curve_to(-12, -48, 12, -48, 38, -58); _stroke(ctx, "#FFF2B0", 7, 0.9)
    # torso (blue skin, yellow sash)
    ctx.new_path(); ctx.move_to(-40, -172); ctx.curve_to(-48, -210, -46, -246, -34, -270); ctx.line_to(34, -270)
    ctx.curve_to(46, -246, 48, -210, 40, -172); ctx.close_path()
    _fill(ctx, _rad(-18, -246, 4, 0, -214, 76, [(0.0, "#D6F0FF"), (0.35, "#8CC4F0"), (0.7, "#4A86C8"), (1.0, "#1E4A8A")]), keep=True)
    _stroke(ctx, "#173A6A", 4, 0.55)
    # yellow sash across chest
    ctx.new_path(); ctx.move_to(-34, -252); ctx.curve_to(-10, -218, 16, -196, 42, -186); ctx.line_to(38, -168); ctx.curve_to(8, -180, -20, -204, -42, -238); ctx.close_path()
    _fill(ctx, _lin(-34, -250, 40, -170, [(0.0, "#FFF2B0"), (0.5, "#FFC94A"), (1.0, "#C9741A")]))
    _stroke(ctx, "#FFE9A8", 3, 0.8)
    # neck
    rrect(ctx, -15, -292, 30, 34, 10); _fill(ctx, _lin(-15, -292, 15, -258, [(0, "#4A86C8"), (1, "#8CC4F0")]))
    # head (blue, serene)
    _ell_grad(ctx, 0, -326, 44, 48, _rad(-14, -344, 3, 0, -326, 56, [(0.0, "#D6F0FF"), (0.35, "#8CC4F0"), (0.72, "#4A86C8"), (1.0, "#1E4A8A")]))
    # hair + crown
    ctx.new_path(); ctx.arc(0, -344, 46, math.pi * 1.02, math.pi * 1.98); ctx.line_to(44, -330); ctx.curve_to(20, -346, -20, -346, -44, -330); ctx.close_path()
    _fill(ctx, _lin(-44, -392, 44, -330, [(0, "#3A2A20"), (0.6, "#1A110C"), (1, "#080504")]))
    # golden crown
    ctx.new_path(); ctx.move_to(-42, -350); ctx.curve_to(-40, -388, -18, -404, 0, -414); ctx.curve_to(18, -404, 40, -388, 42, -350)
    ctx.curve_to(20, -362, -20, -362, -42, -350); ctx.close_path()
    _fill(ctx, _lin(-42, -414, 42, -350, [(0.0, "#FFF6C8"), (0.4, "#F2C24E"), (0.8, "#B77A1E"), (1.0, "#6A3E08")]), keep=True)
    _stroke(ctx, "#5A3408", 3, 0.75)
    # crown jewels
    for k, col in ((-24, "#D8382B"), (0, "#1FB6B0"), (24, "#D8382B")):
        _ell_grad(ctx, k, -376, 6, 6, _rad(k - 2, -378, 0.5, k, -376, 8, [(0, "#FFFFFF"), (0.4, col), (1, "#4A0A12")]))
    # peacock feather rising from crown
    ctx.save(); ctx.translate(10, -410); ctx.rotate(0.22 + 0.04 * math.sin(t * 1.6))
    ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(6, -34, 20, -56, 38, -74); _stroke(ctx, "#0E7A62", 6, 0.95)
    for k in range(8):
        u = k / 7.0; y0 = -30 - u * 44; x0 = 8 + u * 28
        for sign in (-1, 1):
            ang = sign * (0.85 - 0.25 * u); L = 26 + 22 * math.sin(math.pi * (0.2 + 0.7 * u))
            ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x0 + math.sin(ang) * L, y0 - math.cos(ang) * L); _stroke(ctx, "#1FB6A0", 4.2, 0.8)
    _ell_grad(ctx, 38, -76, 20, 28, _rad(32, -84, 1, 38, -76, 32, [(0.0, "#FFE38A"), (0.3, "#F2B84A"), (0.58, "#1B8E7A"), (1.0, "#0B3F6E")]), rot=0.3)
    _ell_grad(ctx, 38, -76, 9, 13, _rad(35, -82, 0.5, 38, -76, 15, [(0.0, "#5A1F8A"), (1.0, "#081A4A")]), rot=0.3)
    ctx.restore()
    # tilak
    for sign in (-1, 1):
        ctx.new_path(); ctx.move_to(sign * 5, -352); ctx.line_to(sign * 5, -332); _stroke(ctx, "#FFF6DA", 5.5, 1.0)
    ctx.new_path(); ctx.move_to(0, -352); ctx.line_to(0, -332); _stroke(ctx, "#B3261E", 3.2, 1.0)
    _ell_grad(ctx, 0, -327, 3.2, 3.2, _rad(-1, -328, 0.2, 0, -327, 4, [(0, "#FF8A70"), (1, "#8C160F")]))
    # eyes (serene, looking toward Arjuna)
    for sign in (-1, 1):
        ex = sign * 17
        ctx.new_path(); ctx.move_to(ex - 12, -322); ctx.curve_to(ex - 5, -329, ex + 5, -329, ex + 12, -322); ctx.curve_to(ex + 5, -316, ex - 5, -316, ex - 12, -322); ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.95); ctx.fill()
        _ell_grad(ctx, ex + 2, -322, 5.5, 6.2, _rad(ex, -324, 0.5, ex + 2, -322, 7, [(0.0, "#3A1A08"), (0.7, "#8A4A1A"), (1.0, "#1A0A04")]))
        ctx.new_path(); ctx.move_to(ex - 13, -322); ctx.curve_to(ex - 5, -330, ex + 5, -330, ex + 13, -322); _stroke(ctx, "#132A4A", 3.6, 0.95)
        ctx.new_path(); ctx.move_to(ex - 13, -338); ctx.curve_to(ex - 5, -344, ex + 6, -344, ex + 14, -338); _stroke(ctx, "#173A6A", 3.8, 0.85)
    # gentle smile + nose hint
    ctx.new_path(); ctx.move_to(-5, -306); ctx.curve_to(-2, -300, 2, -300, 5, -306); _stroke(ctx, "#2A5A8A", 2.8, 0.6)
    ctx.new_path(); ctx.move_to(-12, -297); ctx.curve_to(-4, -290, 6, -290, 13, -297); _stroke(ctx, "#7A2A22", 3.8, 0.9)
    # earrings
    for sign in (-1, 1):
        _ell_grad(ctx, sign * 45, -318, 8, 10, _rad(sign * 45 - 2, -322, 0.5, sign * 45, -318, 11, [(0, "#FFF6C8"), (0.5, "#F2C24E"), (1, "#8A5A14")]))
        _ell_grad(ctx, sign * 45, -302, 5, 6, _rad(sign * 45 - 1, -304, 0.5, sign * 45, -302, 7, [(0, "#FFE08A"), (1, "#B77A1E")]))
    # garland (white/red/yellow flowers)
    for strand, cy0 in enumerate((-252, -236)):
        for k in range(13):
            u = (k + 0.5) / 13.0; ang = math.pi * u
            gx = math.cos(ang) * 32; gy = cy0 + math.sin(ang) * 38 + strand * 4
            col = ["#FFF6E8", "#FFE08A", "#FF8A7A"][k % 3]
            _ell_grad(ctx, gx, gy, 6.5, 6.5, _rad(gx - 2, gy - 2, 0.5, gx, gy, 8, [(0, "#FFFFFF"), (0.45, col), (1, "#A84A3A")]))
    # arms: left arm holds reins, right arm raised in advice/blessing
    # left arm (viewer left)
    ctx.new_path(); ctx.move_to(-36, -262); ctx.curve_to(-66, -236, -82, -202, -70, -176)
    _stroke(ctx, "#173A6A", 22, 0.5); ctx.new_path(); ctx.move_to(-36, -262); ctx.curve_to(-66, -236, -82, -202, -70, -176)
    _stroke(ctx, "#6AAAE0", 15, 1.0)
    _ell_grad(ctx, -68, -170, 11, 12, _rad(-72, -174, 1, -68, -170, 14, [(0, "#D6F0FF"), (0.6, "#6AAAE0"), (1, "#1E4A8A")]))
    # right arm (viewer right): raised blessing/advice hand
    raise_k = 1.0 if pose in ("advice", "bless", "reassure", "namaste") else 0.85
    ctx.save(); ctx.translate(34, -262); ctx.rotate(-0.16 + 0.05 * math.sin(t * 1.6) - (1 - raise_k) * 0.3)
    ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(30, 6, 48, -28, 58, -74)
    _stroke(ctx, "#173A6A", 23, 0.5); ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(30, 6, 48, -28, 58, -74)
    _stroke(ctx, "#7AB6E8", 16, 1.0)
    # gold armlet
    ctx.new_path(); ctx.arc(22, -12, 12, 0, TAU); _stroke(ctx, "#FFE08A", 5, 0.9)
    # open palm
    _ell_grad(ctx, 62, -90, 18, 22, _rad(56, -98, 2, 62, -90, 26, [(0, "#D6F0FF"), (0.6, "#6AAAE0"), (1, "#1E4A8A")]))
    for k, (fx, tx, ty) in enumerate(((52, 46, -122), (59, 58, -130), (66, 70, -128), (72, 80, -118))):
        ctx.new_path(); ctx.move_to(fx, -100); ctx.line_to(tx, ty); _stroke(ctx, "#6AAAE0", 7.5, 1.0)
    ctx.new_path(); ctx.move_to(74, -84); ctx.line_to(88, -94); _stroke(ctx, "#6AAAE0", 8, 1.0)
    # blessing rays from palm
    for k in range(5):
        aa = -1.9 + k * 0.42 + 0.08 * math.sin(t * 2 + k)
        ctx.new_path(); ctx.move_to(62 + math.cos(aa) * 28, -92 + math.sin(aa) * 28); ctx.line_to(62 + math.cos(aa) * 48, -92 + math.sin(aa) * 48)
        _stroke(ctx, "#FFF0A8", 3.5, 0.55 + 0.25 * math.sin(t * 3 + k))
    ctx.restore()
    ctx.restore()


def _arjuna_small(ctx, t, mode="advice", x=92, y=-148):
    """Arjuna on chariot; feet/knees at (x,y). Modes: advice, doubt, listen, namaste, reassure."""
    ctx.save(); ctx.translate(x, y)
    # aura / armor glow
    # quiver on back (behind torso)
    ctx.save(); ctx.translate(-34, -230); ctx.rotate(-0.35)
    rrect(ctx, -12, -70, 24, 112, 10); _fill(ctx, _lin(-12, -70, 12, 42, [(0, "#8A4A1E"), (0.5, "#5A2E12"), (1, "#2A1408")]), keep=True); _stroke(ctx, "#FFD27A", 3, 0.8)
    for k in range(3):
        ctx.new_path(); ctx.move_to(-6 + k * 6, -70); ctx.line_to(-8 + k * 6, -96); _stroke(ctx, "#FFE08A", 4, 0.9)
        poly(ctx, [(-8 + k * 6, -96), (-14 + k * 6, -84), (-2 + k * 6, -84)]); ctx.set_source_rgba(*_rgba("#FF8A5A", 0.9)); ctx.fill()
    ctx.restore()
    # legs / golden dhoti (seated stance, knees bent)
    ctx.new_path(); ctx.move_to(-36, -40); ctx.curve_to(-52, -92, -40, -140, -28, -166); ctx.line_to(28, -166)
    ctx.curve_to(42, -140, 52, -92, 42, -40); ctx.close_path()
    _fill(ctx, _lin(-40, -166, 42, -40, [(0.0, "#FFE08A"), (0.35, "#F2B84A"), (0.72, "#C97A22"), (1.0, "#7A3E0A")]), keep=True); _stroke(ctx, "#FFE9A8", 4, 0.85)
    for k in (-18, 0, 18):
        ctx.new_path(); ctx.move_to(k, -154); ctx.curve_to(k * 1.3, -112, k * 1.2, -76, k, -46); _stroke(ctx, "#8A4A12", 3.2, 0.45)
    # torso: golden armor
    ctx.new_path(); ctx.move_to(-42, -164); ctx.curve_to(-52, -206, -48, -246, -34, -272); ctx.line_to(34, -272)
    ctx.curve_to(48, -246, 52, -206, 42, -164); ctx.close_path()
    _fill(ctx, _lin(-46, -272, 46, -164, [(0.0, "#FFF0B0"), (0.35, "#F2B84A"), (0.7, "#C9781E"), (1.0, "#7A3E0A")]), keep=True)
    _stroke(ctx, "#4A2208", 4.2, 0.65)
    # armor chest plate lines
    ctx.new_path(); ctx.move_to(-26, -246); ctx.curve_to(-10, -228, 10, -228, 26, -246); _stroke(ctx, "#FFF2C0", 5, 0.8)
    ctx.new_path(); ctx.move_to(-30, -218); ctx.curve_to(-12, -200, 12, -200, 30, -218); _stroke(ctx, "#7A3E0A", 4, 0.5)
    ctx.new_path(); ctx.move_to(0, -268); ctx.line_to(0, -168); _stroke(ctx, "#7A3E0A", 3.2, 0.5)
    # shoulder guards
    for sign in (-1, 1):
        _ell_grad(ctx, sign * 44, -252, 28, 22, _rad(sign * 44 - 6, -258, 2, sign * 44, -252, 32, [(0.0, "#FFF6C8"), (0.4, "#F2B84A"), (1.0, "#8A4A12")]))
        _stroke(ctx, "#4A2208", 3.4, 0.55)
    # neck
    rrect(ctx, -14, -294, 28, 34, 9); _fill(ctx, _lin(-14, -294, 14, -260, [(0, "#B87A4A"), (0.6, "#E0A878"), (1, "#F6C89A")]))
    # head (warm fair skin, prince)
    _ell_grad(ctx, 0, -328, 41, 46, _rad(-14, -346, 3, 0, -328, 54, [(0.0, "#FFE6C8"), (0.35, "#F6C89A"), (0.72, "#D89A68"), (1.0, "#A86A40")]))
    # hair / crown
    ctx.new_path(); ctx.arc(0, -344, 44, math.pi * 1.0, math.pi * 2.0); ctx.line_to(42, -330); ctx.curve_to(20, -348, -20, -348, -42, -330); ctx.close_path()
    _fill(ctx, _lin(-44, -392, 44, -330, [(0, "#3A2A1E"), (0.6, "#1A110C"), (1, "#080504")]))
    # golden crown (smaller, prince)
    ctx.new_path(); ctx.move_to(-36, -352); ctx.curve_to(-34, -384, -14, -398, 0, -404); ctx.curve_to(14, -398, 34, -384, 36, -352)
    ctx.curve_to(18, -362, -18, -362, -36, -352); ctx.close_path()
    _fill(ctx, _lin(-36, -404, 36, -352, [(0.0, "#FFF6C8"), (0.4, "#F2C24E"), (0.8, "#B77A1E"), (1.0, "#6A3E08")]), keep=True)
    _stroke(ctx, "#5A3408", 3, 0.75)
    _ell_grad(ctx, 0, -374, 7, 8, _rad(-2, -377, 0.5, 0, -374, 10, [(0, "#FFFFFF"), (0.4, "#D8382B"), (1, "#4A0A12")]))
    # tilak (small)
    for sign in (-1, 1):
        ctx.new_path(); ctx.move_to(sign * 5, -354); ctx.line_to(sign * 5, -338); _stroke(ctx, "#FFF6DA", 4.5, 0.95)
    ctx.new_path(); ctx.move_to(0, -354); ctx.line_to(0, -338); _stroke(ctx, "#B3261E", 2.8, 0.95)
    # eyes & brows depend on mode
    doubt = mode == "doubt"
    closed = mode == "namaste"
    for sign in (-1, 1):
        ex = sign * 16
        if closed:
            ctx.new_path(); ctx.move_to(ex - 11, -324); ctx.curve_to(ex - 4, -318, ex + 4, -318, ex + 11, -324); _stroke(ctx, "#2A170E", 3.8, 0.95)
        else:
            ctx.new_path(); ctx.move_to(ex - 11, -324); ctx.curve_to(ex - 4, -332, ex + 4, -332, ex + 11, -324); ctx.curve_to(ex + 4, -317, ex - 4, -317, ex - 11, -324); ctx.close_path()
            ctx.set_source_rgba(1, 1, 1, 0.95); ctx.fill()
            _ell_grad(ctx, ex + (3 if mode != "doubt" else -1), -324, 5.2, 6, _rad(ex, -326, 0.5, ex + 3, -324, 7, [(0.0, "#3A1A08"), (0.7, "#8A4A1A"), (1.0, "#1A0A04")]))
            ctx.new_path(); ctx.move_to(ex - 12, -324); ctx.curve_to(ex - 4, -332, ex + 4, -332, ex + 12, -324); _stroke(ctx, "#23120C", 3.6, 0.95)
        # brows
        by = -341
        if doubt:
            ctx.new_path(); ctx.move_to(ex - 13, by + (4 if sign < 0 else -2)); ctx.curve_to(ex - 4, by - 2, ex + 5, by - 2, ex + 13, by + (-2 if sign < 0 else 4)); _stroke(ctx, "#2A170E", 4.2, 0.95)
        else:
            ctx.new_path(); ctx.move_to(ex - 13, by + 2); ctx.curve_to(ex - 4, by - 4, ex + 5, by - 4, ex + 13, by + 2); _stroke(ctx, "#2A170E", 4.0, 0.9)
    # nose + mouth
    ctx.new_path(); ctx.move_to(-4, -310); ctx.curve_to(-2, -304, 2, -304, 4, -310); _stroke(ctx, "#B37A52", 2.6, 0.55)
    if doubt:
        ctx.new_path(); ctx.move_to(-10, -296); ctx.curve_to(-3, -300, 3, -300, 10, -296); _stroke(ctx, "#7A2A22", 3.8, 0.9)
    else:
        ctx.new_path(); ctx.move_to(-10, -297); ctx.curve_to(-3, -291, 4, -291, 11, -297); _stroke(ctx, "#7A2A22", 3.8, 0.9)
    # earring
    for sign in (-1, 1):
        _ell_grad(ctx, sign * 42, -318, 7, 9, _rad(sign * 42 - 2, -321, 0.5, sign * 42, -318, 10, [(0, "#FFF6C8"), (0.5, "#F2C24E"), (1, "#8A5A14")]))
    # arms + bow / poses
    if mode == "namaste":
        # both hands folded at chest
        for sign in (-1, 1):
            ctx.new_path(); ctx.move_to(sign * 38, -262); ctx.curve_to(sign * 28, -224, sign * 10, -196, sign * 4, -186)
            _stroke(ctx, "#4A2208", 21, 0.5); ctx.new_path(); ctx.move_to(sign * 38, -262); ctx.curve_to(sign * 28, -224, sign * 10, -196, sign * 4, -186)
            _stroke(ctx, "#F2B84A", 14, 1.0)
        _ell_grad(ctx, 0, -180, 15, 28, _rad(-4, -190, 1, 0, -180, 30, [(0, "#FFE6C8"), (0.6, "#E0A878"), (1, "#A86A40")]))
    elif mode == "reassure":
        # one hand on chest, looking up
        ctx.new_path(); ctx.move_to(-38, -262); ctx.curve_to(-26, -224, -4, -204, 14, -206)
        _stroke(ctx, "#4A2208", 21, 0.5); ctx.new_path(); ctx.move_to(-38, -262); ctx.curve_to(-26, -224, -4, -204, 14, -206)
        _stroke(ctx, "#F2B84A", 14, 1.0)
        _ell_grad(ctx, 18, -204, 11, 12, _rad(14, -208, 1, 18, -204, 14, [(0, "#FFE6C8"), (0.6, "#E0A878"), (1, "#A86A40")]))
    elif mode == "doubt":
        # one hand raised to head (worry), bow lowered in other
        ctx.new_path(); ctx.move_to(-38, -262); ctx.curve_to(-56, -296, -44, -330, -30, -344)
        _stroke(ctx, "#4A2208", 21, 0.5); ctx.new_path(); ctx.move_to(-38, -262); ctx.curve_to(-56, -296, -44, -330, -30, -344)
        _stroke(ctx, "#F2B84A", 14, 1.0)
        _ell_grad(ctx, -28, -346, 11, 12, _rad(-32, -350, 1, -28, -346, 14, [(0, "#FFE6C8"), (0.6, "#E0A878"), (1, "#A86A40")]))
    # bow (Gandiva) held on viewer-right
    bow_down = mode == "doubt"
    ctx.save(); ctx.translate(58, -220 if not bow_down else -170); ctx.rotate(0.18 if not bow_down else 0.75 + 0.05 * math.sin(t * 2))
    # bow arc
    ctx.new_path(); ctx.arc(-18, 0, 128, -1.02, 1.02); _stroke(ctx, "#3A1A08", 18, 0.6)
    ctx.new_path(); ctx.arc(-18, 0, 128, -1.02, 1.02); ctx.set_source(_lin(-140, -130, 20, 130, [(0, "#FFF0A8"), (0.45, "#E0A83A"), (1, "#8A4E10")])); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # string
    ctx.new_path(); ctx.move_to(-18 + 128 * math.cos(-1.02), 128 * math.sin(-1.02)); ctx.line_to(-18 + 128 * math.cos(1.02), 128 * math.sin(1.02)); _stroke(ctx, "#FFF6D8", 3.2, 0.9)
    # hand on bow
    _ell_grad(ctx, -6, 0, 12, 14, _rad(-10, -4, 1, -6, 0, 16, [(0, "#FFE6C8"), (0.6, "#E0A878"), (1, "#A86A40")]))
    ctx.restore()
    # arm to bow
    ty = -208 if not bow_down else -170
    ctx.new_path(); ctx.move_to(38, -258); ctx.curve_to(62, -244, 66, -226, 58, ty)
    _stroke(ctx, "#4A2208", 21, 0.5); ctx.new_path(); ctx.move_to(38, -258); ctx.curve_to(62, -244, 66, -226, 58, ty)
    _stroke(ctx, "#F2B84A", 14, 1.0)
    ctx.restore()


def draw_chariot(ctx, cx, ground_y, s, t, mode="advice", show_horses=True, glow_col="#FFE08A"):
    """Krishna standing & advising Arjuna on the chariot; ground contact at (cx, ground_y)."""
    ctx.save(); ctx.translate(cx, ground_y); ctx.scale(s, s)
    # ground shadow + dust
    _ell_grad(ctx, 0, 8, 360, 46, _rad(0, 0, 4, 0, 8, 380, [(0.0, "#12060A", 0.55), (0.6, "#12060A", 0.24), (1.0, "#12060A", 0.0)]))
    for i in range(8):
        k = (t * 0.25 + i * 0.13) % 1.0
        _glow(ctx, 200 + i * 34 + 20 * math.sin(t + i), -16 - k * 18, 50 + 20 * (i % 3), "#FFD9A8", "#C98A5A", 0.16 * (1 - k))
    if show_horses:
        for i, (hx, hs, flip, col) in enumerate(((392, 0.82, 1, "#E8E0D0"), (332, 0.86, 1, "#F2EAD8"), (272, 0.84, 1, "#E0D8C8"), (212, 0.80, 1, "#F6EFE0"))):
            _horse(ctx, hx + 6 * math.sin(t * 1.8 + i * 0.9), 0, hs, col, t, phase=i * 0.8, flip=flip)
        # reins from Krishna's hand to horses
        ctx.new_path(); ctx.move_to(-66, -350); ctx.curve_to(40, -300, 180, -230, 320, -206); _stroke(ctx, "#FFE08A", 4, 0.75)
    _chariot_base(ctx, t, glow_col)
    # characters
    _krishna_small(ctx, t, pose=mode)
    _arjuna_small(ctx, t, mode=mode)
    # foreground petals / sparks
    for i in range(7):
        k = (t * 0.18 + i * 0.17) % 1.0
        _star4(ctx, -240 + i * 86 + 24 * math.sin(t * 0.8 + i), -60 - k * 420, 7 + 4 * (i % 3), "#FFF0B0", 0.35 + 0.35 * math.sin(k * math.pi))
    ctx.restore()


# ---------------------------------------------------------------- Krishna close-up (hero shot)
BLUE = [(0.0, "#E6F6FF"), (0.25, "#B4DDF8"), (0.55, "#6FB0E6"), (0.82, "#3A74BC"), (1.0, "#1A3E7A")]
GOLD_ST = [(0.0, "#FFF6C8"), (0.3, "#F6D06A"), (0.65, "#D49A32"), (1.0, "#7A4A0A")]
YELLOW_ST = [(0.0, "#FFF4B8"), (0.35, "#FFD05A"), (0.72, "#E88A1E"), (1.0, "#9A4A0C")]


def draw_krishna_closeup(ctx, cx, cy, s, t, pose="bless", flip=-1, glow_a=0.7):
    """Large standing Krishna, origin = head centre, local units like devotee.py. flip=-1 puts raised hand on viewer-left."""
    ctx.save(); ctx.translate(cx, cy + 5 * math.sin(t * 1.2)); ctx.scale(s * flip, s)
    # radiant aura + chakra halo behind
    _glow(ctx, 0, 120, 480, "#FFF2B0", "#FF9A4A", 0.42 * (0.85 + 0.15 * math.sin(t * 1.7)))
    ctx.save(); ctx.translate(0, 20); ctx.rotate(t * 0.22)
    for k in range(16):
        aa = k * TAU / 16
        ctx.save(); ctx.rotate(aa)
        poly(ctx, [(0, -226), (22, -268), (0, -318), (-22, -268)]); _fill(ctx, _lin(0, -318, 0, -226, [(0.0, "#FFF6C8", 0.9), (0.45, "#F2C24E", 0.85), (1.0, "#A86A14", 0.7)]), keep=True); _stroke(ctx, "#6A3E08", 4, 0.55)
        ctx.restore()
    for rr, lw, al in ((224, 10, 0.8), (188, 6, 0.65)):
        ctx.new_path(); ctx.arc(0, 0, rr, 0, TAU); _stroke(ctx, "#FFE08A", lw, al)
    ctx.restore()
    # torso: yellow silk garment with gold border
    body = [(-196, 206), (-230, 300), (-244, 470), (-252, 780), (252, 780), (244, 470), (230, 300), (196, 206), (92, 172), (0, 162), (-92, 172)]
    ctx.save(); blob(ctx, body, n=6); ctx.clip()
    ctx.set_source(_lin(-250, 180, 260, 720, YELLOW_ST)); ctx.rectangle(-280, 150, 560, 660); ctx.fill()
    # silk folds
    for sign in (-1, 1):
        for k in (0.34, 0.58):
            ctx.new_path(); ctx.move_to(sign * (60 + 50 * k), 410 + 80 * k); ctx.curve_to(sign * (40 + 40 * k), 540 + 60 * k, sign * (52 + 40 * k), 660, sign * (36 + 44 * k), 790)
            _stroke(ctx, "#B85A14", 4, 0.30)
    # gold embroidered side panels
    for sign in (-1, 1):
        ctx.new_path(); ctx.move_to(sign * 230, 190); ctx.curve_to(sign * 186, 294, sign * 170, 520, sign * 176, 790); ctx.line_to(sign * 300, 790); ctx.line_to(sign * 300, 190); ctx.close_path()
        ctx.set_source(_lin(sign * 180, 200, sign * 270, 720, [(0.0, "#1FB6B0"), (0.5, "#0E7A62"), (1.0, "#063A34")])); ctx.fill()
        ctx.new_path(); ctx.move_to(sign * 226, 190); ctx.curve_to(sign * 183, 294, sign * 168, 520, sign * 174, 790); _stroke(ctx, "#FFE08A", 6, 0.95)
    # dark bottom occlusion
    ctx.set_source(_lin(0, 560, 0, 800, [(0, "#4A2A0C", 0.0), (1, "#4A2A0C", 0.34)])); ctx.rectangle(-280, 540, 560, 270); ctx.fill()
    ctx.restore()
    # shoulder rim light
    ctx.new_path(); ctx.move_to(-196, 212); ctx.curve_to(-150, 178, -86, 164, -20, 160); _stroke(ctx, "#FFF8E0", 9, 0.6)
    # neck
    rrect(ctx, -44, 118, 88, 98, 28); _fill(ctx, _lin(-44, 118, 44, 216, [(0, "#2A5A9A"), (0.45, "#6AAAE0"), (1, "#B4DDF8")]))
    ctx.save(); rrect(ctx, -44, 118, 88, 98, 28); ctx.clip(); ctx.set_source(_lin(0, 118, 0, 176, [(0, "#0E2248", 0.55), (0.65, "#173A6A", 0.16), (1, "#173A6A", 0.0)])); ctx.rectangle(-50, 112, 100, 74); ctx.fill(); ctx.restore()
    # V-neck + gold necklaces
    ctx.new_path(); ctx.move_to(-78, 196); ctx.curve_to(-40, 246, -18, 286, 0, 318); ctx.curve_to(18, 286, 40, 246, 78, 196); ctx.close_path()
    ctx.set_source(_lin(0, 190, 0, 325, [(0, "#1E4A8A"), (0.55, "#4A86C8"), (1, "#8CC4F0")])); ctx.fill()
    for lw, col, al in ((14, "#7A3A0A", 0.45), (9, "#F6D06A", 1.0), (3, "#FFF6D8", 0.9)):
        ctx.new_path(); ctx.move_to(-82, 194); ctx.curve_to(-42, 250, -18, 292, 0, 326); ctx.curve_to(18, 292, 42, 250, 82, 194); _stroke(ctx, col, lw, al)
    # vanamala (long flower garland) down to waist
    for strand, (cy0, n) in enumerate(((470, 25), (520, 27), (568, 29))):
        for k in range(n):
            u = (k + 0.5) / n; ang = math.pi * u
            gx = math.cos(ang) * (118 - strand * 6); gy = 210 + math.sin(ang) * (cy0 - 200) + strand * 10
            col = ["#FFF6E8", "#FFE08A", "#FF8A7A"][k % 3]
            _ell_grad(ctx, gx, gy, 12, 12, _rad(gx - 4, gy - 4, 0.5, gx, gy, 15, [(0, "#FFFFFF"), (0.45, col), (1, "#A84A3A")]))
    # ears + earrings
    for sign in (-1, 1):
        _ell_grad(ctx, sign * 126, 16, 23, 37, _rad(sign * 126 - sign * 4, 4, 2, sign * 126, 16, 44, [(0, "#D6F0FF"), (0.55, "#6FB0E6"), (1, "#1E4A8A")]))
        ctx.new_path(); ell(ctx, sign * 126 + sign * 3, 18, 11, 22); _stroke(ctx, "#173A6A", 4.2, 0.6)
        _ell_grad(ctx, sign * 126, 56, 13, 15, _rad(sign * 126 - 4, 50, 1, sign * 126, 56, 18, [(0, "#FFF6C8"), (0.5, "#F2C24E"), (1, "#8A5A14")]))
        _ell_grad(ctx, sign * 126, 80, 9, 11, _rad(sign * 126 - 3, 76, 1, sign * 126, 80, 13, [(0, "#FFE08A"), (1, "#B77A1E")]))
    # head
    ctx.save(); ctx.new_path()
    ctx.move_to(-124, -28); ctx.curve_to(-132, -106, -74, -160, 0, -160); ctx.curve_to(74, -160, 132, -106, 124, -28)
    ctx.curve_to(128, 42, 104, 112, 54, 146); ctx.curve_to(30, 162, -30, 162, -54, 146); ctx.curve_to(-104, 112, -128, 42, -124, -28); ctx.close_path(); ctx.clip()
    ctx.set_source(_rad(-46, -56, 12, 0, 10, 208, BLUE)); ctx.rectangle(-150, -180, 300, 360); ctx.fill()
    ctx.set_source(_lin(20, 40, 136, 130, [(0, "#0E2248", 0.0), (0.65, "#0E2248", 0.26), (1, "#081A3A", 0.42)])); ctx.rectangle(0, 0, 160, 180); ctx.fill()
    _ell_grad(ctx, -34, -92, 52, 28, _rad(0, 0, 0, 0, 0, 56, [(0, "#FFFFFF", 0.34), (1, "#FFFFFF", 0.0)]))
    ctx.restore()
    # face outline + rim light
    ctx.new_path(); ctx.move_to(-124, -28); ctx.curve_to(-132, -106, -74, -160, 0, -160); ctx.curve_to(74, -160, 132, -106, 124, -28)
    ctx.curve_to(128, 42, 104, 112, 54, 146); ctx.curve_to(30, 162, -30, 162, -54, 146); ctx.curve_to(-104, 112, -128, 42, -124, -28); ctx.close_path()
    _stroke(ctx, "#0E2A5A", 4.5, 0.5)
    ctx.new_path(); ctx.move_to(-118, -62); ctx.curve_to(-108, -120, -64, -154, -8, -158); _stroke(ctx, "#FFFFFF", 7, 0.55)
    # hair + golden crown
    ctx.new_path(); ctx.move_to(-136, -30); ctx.curve_to(-146, -120, -86, -184, 0, -184); ctx.curve_to(86, -184, 146, -120, 136, -30)
    ctx.curve_to(132, -64, 118, -92, 96, -108); ctx.curve_to(64, -128, 34, -122, 8, -116); ctx.curve_to(-22, -108, -62, -128, -98, -108); ctx.curve_to(-118, -94, -132, -64, -136, -30); ctx.close_path()
    ctx.set_source(_lin(-130, -190, 130, -80, [(0, "#3A2A20"), (0.5, "#1B120C"), (1, "#080504")])); ctx.fill()
    # ornate crown
    ctx.new_path(); ctx.move_to(-128, -112); ctx.curve_to(-126, -168, -66, -208, 0, -232); ctx.curve_to(66, -208, 126, -168, 128, -112)
    ctx.curve_to(74, -146, -74, -146, -128, -112); ctx.close_path()
    _fill(ctx, _lin(-128, -232, 128, -112, GOLD_ST), keep=True); _stroke(ctx, "#4A2A08", 4.5, 0.75)
    # crown tiers + jewels
    ctx.new_path(); ctx.move_to(-114, -132); ctx.curve_to(-60, -164, 60, -164, 114, -132); _stroke(ctx, "#FFF6C8", 5, 0.85)
    for k, col in ((-74, "#1FB6B0"), (-36, "#D8382B"), (0, "#1FB6B0"), (36, "#D8382B"), (74, "#1FB6B0")):
        _ell_grad(ctx, k, -166 - (10 if k == 0 else 0), 10, 10, _rad(k - 3, -170, 0.5, k, -166, 13, [(0, "#FFFFFF"), (0.4, col), (1, "#3A0812")]))
    # peacock feather crest
    ctx.save(); ctx.translate(18, -224); ctx.rotate(0.2 + 0.04 * math.sin(t * 1.5))
    ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(10, -56, 34, -96, 68, -130); _stroke(ctx, "#0E7A62", 10, 0.95)
    for k in range(12):
        u = k / 11.0; y0 = -52 - u * 72; x0 = 14 + u * 48
        for sign in (-1, 1):
            ang = sign * (0.92 - 0.30 * u); L = 44 + 36 * math.sin(math.pi * (0.18 + 0.74 * u))
            ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x0 + math.sin(ang) * L, y0 - math.cos(ang) * L); _stroke(ctx, "#1FB6A0" if k % 3 else "#2AD0B2", 7, 0.82)
    _ell_grad(ctx, 68, -132, 34, 48, _rad(56, -148, 2, 68, -132, 56, [(0.0, "#FFE38A"), (0.28, "#F2B84A"), (0.56, "#1B8E7A"), (1.0, "#0B3F6E")]), rot=0.32)
    _ell_grad(ctx, 68, -132, 16, 23, _rad(62, -142, 1, 68, -132, 27, [(0.0, "#5A1F8A"), (0.6, "#1B3FA0"), (1.0, "#081A4A")]), rot=0.32)
    _ell_grad(ctx, 68, -132, 6, 9, _rad(65, -136, 0.5, 68, -132, 11, [(0.0, "#FFF7D0"), (1.0, "#F0A83A")]), rot=0.32)
    ctx.restore()
    # tilak (Urdhva Pundra) on blue forehead
    for sign in (-1, 1):
        x = sign * 14
        ctx.new_path(); ctx.move_to(x, -102); ctx.line_to(x, -40); _stroke(ctx, "#0E2A5A", 14, 0.35)
        ctx.new_path(); ctx.move_to(x, -102); ctx.line_to(x, -40); _stroke(ctx, "#FFF6DA", 10.5, 1.0)
    ctx.new_path(); ctx.move_to(0, -102); ctx.line_to(0, -40); _stroke(ctx, "#C22A22", 5.4, 1.0)
    _ell_grad(ctx, 0, -26, 6.5, 6.5, _rad(-2, -28, 0.4, 0, -26, 9, [(0, "#FF9A80"), (0.5, "#D8382B"), (1, "#7A120C")]))
    # brows (calm, compassionate)
    for sign in (-1, 1):
        bx = sign * 50; by = -45
        ctx.new_path(); ctx.move_to(bx - 34, by + 5); ctx.curve_to(bx - 12, by - 5, bx + 16, by - 5, bx + 34, by + 4); _stroke(ctx, "#12284A", 7.0, 0.95)
    # eyes: serene, half-lidded, looking gently toward viewer-left
    for sign in (-1, 1):
        ex, ey = sign * 50, -4
        ctx.save()
        ctx.new_path(); ctx.move_to(ex - 32, ey + 2); ctx.curve_to(ex - 22, ey - 17, ex + 20, ey - 18, ex + 32, ey); ctx.curve_to(ex + 20, ey + 14, ex - 18, ey + 15, ex - 32, ey + 2); ctx.close_path()
        ctx.set_source(_lin(0, ey - 18, 0, ey + 16, [(0, "#FFFFFF"), (0.7, "#F2F8FF"), (1, "#C8DCF0")])); ctx.fill_preserve(); ctx.clip()
        _ell_grad(ctx, ex - 3, ey - 1, 14, 14, _rad(ex - 7, ey - 6, 1, ex - 3, ey - 1, 16, [(0.0, "#F2C078"), (0.45, "#A86A2A"), (0.82, "#5A3012"), (1.0, "#2A1408")]))
        _ell_grad(ctx, ex - 3, ey - 1, 7.2, 7.2, _rad(0, 0, 0, ex - 3, ey - 1, 8.2, [(0, "#120804"), (1, "#000000")]))
        _ell_grad(ctx, ex - 8, ey - 6, 4.2, 4.2, _rad(0, 0, 0, 0, 0, 5, [(0, "#FFFFFF", 0.95), (1, "#FFFFFF", 0.0)]))
        ctx.restore()
        # upper lid
        ctx.new_path(); ctx.move_to(ex - 34, ey + 2); ctx.curve_to(ex - 23, ey - 19, ex + 21, ey - 20, ex + 34, ey); _stroke(ctx, "#0E2248", 6.6, 1.0)
        ctx.new_path(); ctx.move_to(ex - 34, ey + 2); ctx.curve_to(ex - 37, ey - 4, ex - 38, ey - 10, ex - 37, ey - 14); _stroke(ctx, "#0E2248", 3.8, 0.9)
        ctx.new_path(); ctx.move_to(ex - 29, ey + 6); ctx.curve_to(ex - 16, ey + 19, ex + 18, ey + 18, ex + 32, ey + 3); _stroke(ctx, "#173A6A", 2.6, 0.55)
    # nose
    ctx.new_path(); ctx.move_to(-12, 4); ctx.curve_to(-14, 20, -18, 32, -22, 40); ctx.curve_to(-12, 50, 12, 50, 22, 40); _stroke(ctx, "#1E4A8A", 4.6, 0.72)
    _ell_grad(ctx, -2, 32, 10, 18, _rad(0, 0, 0, 0, 0, 20, [(0, "#FFFFFF", 0.4), (1, "#FFFFFF", 0.0)]), rot=0.08)
    ctx.new_path(); ctx.move_to(-12, 43); ctx.curve_to(-6, 49, -3, 49, 0, 46); _stroke(ctx, "#0E2A5A", 3.0, 0.6)
    ctx.new_path(); ctx.move_to(12, 43); ctx.curve_to(6, 49, 3, 49, 0, 46); _stroke(ctx, "#0E2A5A", 3.0, 0.6)
    # gentle smile
    ctx.new_path(); ctx.move_to(-38, 74); ctx.curve_to(-16, 90, 18, 90, 40, 72); _stroke(ctx, "#6E2A22", 6.4, 0.95)
    ctx.new_path(); ctx.move_to(-22, 88); ctx.curve_to(-8, 96, 10, 96, 24, 86); _stroke(ctx, "#D4836E", 4.0, 0.55)
    _ell_grad(ctx, 0, 124, 22, 10, _rad(0, 0, 0, 0, 0, 24, [(0, "#D6F0FF", 0.3), (1, "#D6F0FF", 0.0)]))
    # raised blessing/advice arm (on +x side before flip)
    _krishna_arm(ctx, t, pose)
    # resting arm with reins
    ctx.save(); ctx.translate(-176, 250)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for col, lw, al in (("#7A3A08", 88, 0.45), (None, 76, 1.0)):
        ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(-24, 90, -34, 190, -46, 330)
        if col is None:
            ctx.set_source(_lin(-84, 0, -8, 330, YELLOW_ST)); ctx.set_line_width(lw); ctx.stroke()
        else:
            _stroke(ctx, col, lw, al)
    ctx.new_path(); ctx.move_to(-30, 300); ctx.line_to(-44, 336); _stroke(ctx, "#7A3A08", 18, 0.5)
    ctx.new_path(); ctx.move_to(-30, 300); ctx.line_to(-44, 336); _stroke(ctx, "#FFE08A", 13, 1.0)
    _ell_grad(ctx, -46, 366, 34, 40, _rad(-58, 352, 2, -46, 366, 44, BLUE))
    ctx.restore()
    ctx.restore()


def _krishna_arm(ctx, t, pose):
    sway = 0.05 * math.sin(t * 1.5)
    ctx.save(); ctx.translate(158, 252); ctx.rotate(sway)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    S, E, W = (0, 0), (108, 176), (178, -44)
    for col, lw, al in (("#7A3A08", 90, 0.45), (None, 78, 1.0)):
        ctx.new_path(); ctx.move_to(*S); ctx.line_to(*E); ctx.line_to(*W)
        if col is None:
            ctx.set_source(_lin(-20, 0, 200, 120, YELLOW_ST)); ctx.set_line_width(lw); ctx.stroke()
        else:
            _stroke(ctx, col, lw, al)
    # gold cuff
    dx, dy = W[0] - E[0], W[1] - E[1]; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L
    c0 = (W[0] - ux * 16, W[1] - uy * 16)
    for col, lw, al in (("#7A3A08", 20, 0.5), ("#F6D06A", 14, 1.0), ("#FFF6C8", 4, 0.8)):
        ctx.new_path(); ctx.move_to(c0[0] - uy * 32, c0[1] + ux * 32); ctx.line_to(c0[0] + uy * 32, c0[1] - ux * 32); _stroke(ctx, col, lw, al)
    # open blessing palm
    ctx.save(); ctx.translate(W[0] + 8, W[1] - 34); ctx.rotate(-0.08 + 0.03 * math.sin(t * 2.0))
    _ell_grad(ctx, 0, 2, 42, 48, _rad(-14, -14, 2, 0, 2, 56, BLUE)); ctx.new_path(); ell(ctx, 0, 2, 42, 48); _stroke(ctx, "#173A6A", 3.6, 0.55)
    for fx, tipx, tipy, lw in ((-29, -36, -62, 18), (-10, -14, -86, 20), (10, 12, -88, 20), (28, 34, -70, 18)):
        ctx.new_path(); ctx.move_to(fx, -28); ctx.line_to(tipx, tipy); _stroke(ctx, "#173A6A", lw + 6, 0.5)
        ctx.new_path(); ctx.move_to(fx, -28); ctx.line_to(tipx, tipy); ctx.set_source(_lin(fx - 12, tipy, fx + 12, -20, [(0, "#D6F0FF"), (0.55, "#6FB0E6"), (1, "#1E4A8A")])); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.new_path(); ctx.move_to(30, 14); ctx.line_to(64, -4); _stroke(ctx, "#173A6A", 27, 0.5)
    ctx.new_path(); ctx.move_to(30, 14); ctx.line_to(64, -4); ctx.set_source(_lin(26, -12, 66, 16, [(0, "#D6F0FF"), (0.6, "#6FB0E6"), (1, "#1E4A8A")])); ctx.set_line_width(21); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    _ell_grad(ctx, -10, -8, 24, 26, _rad(0, 0, 0, 0, 0, 28, [(0, "#FFFFFF", 0.35), (1, "#FFFFFF", 0.0)]))
    # gold bangle
    _ell_grad(ctx, -2, 44, 34, 10, _rad(-8, 40, 1, -2, 44, 36, [(0, "#FFF6C8"), (0.5, "#F2C24E"), (1, "#8A5A14")]))
    # blessing rays
    for k in range(6):
        aa = -2.3 + k * 0.36 + 0.07 * math.sin(t * 2.2 + k)
        ctx.new_path(); ctx.move_to(math.cos(aa) * 80, -30 + math.sin(aa) * 80); ctx.line_to(math.cos(aa) * 112, -30 + math.sin(aa) * 112)
        _stroke(ctx, "#FFF2B0", 4.2, 0.35 + 0.3 * (0.5 + 0.5 * math.sin(t * 3 + k)))
    ctx.restore(); ctx.restore()


def draw_arjuna_listener(ctx, cx, cy, s, t, flip=1, mood="listen"):
    """Arjuna in three-quarter back view, looking up toward Krishna; origin near head centre."""
    ctx.save(); ctx.translate(cx, cy + 4 * math.sin(t * 1.1)); ctx.scale(s * flip, s)
    # shoulder / golden armor
    blob(ctx, [(-150, 250), (-100, 150), (-20, 118), (60, 130), (132, 190), (168, 330), (120, 560), (-160, 560)], n=6)
    _fill(ctx, _lin(-150, 120, 160, 520, [(0.0, "#FFF0B0"), (0.32, "#F2B84A"), (0.68, "#C9781E"), (1.0, "#6A3408")]), keep=True)
    _stroke(ctx, "#3E1C06", 5, 0.7)
    # armor plates
    for k in range(3):
        ctx.new_path(); ctx.move_to(-120 + k * 8, 250 + k * 46); ctx.curve_to(-40, 210 + k * 46, 60, 220 + k * 46, 140 - k * 6, 280 + k * 46)
        _stroke(ctx, "#FFE9A8", 6, 0.55)
    # maroon sash across the shoulder
    ctx.new_path(); ctx.move_to(92, 168); ctx.curve_to(40, 270, -40, 420, -136, 530)
    _stroke(ctx, "#4A1A08", 38, 0.55); ctx.new_path(); ctx.move_to(92, 168); ctx.curve_to(40, 270, -40, 420, -136, 530)
    _stroke(ctx, "#8A2A1E", 28, 0.95); ctx.new_path(); ctx.move_to(96, 170); ctx.curve_to(44, 272, -36, 422, -132, 532)
    _stroke(ctx, "#FFD27A", 4.5, 0.8)
    # neck
    rrect(ctx, -34, 96, 72, 84, 24); _fill(ctx, _lin(-34, 96, 38, 180, [(0, "#A86A40"), (0.5, "#D89A68"), (1, "#F6C89A")]))
    # head (3/4 back-left, looking up-right)
    _ell_grad(ctx, 0, 0, 92, 106, _rad(-26, -34, 4, 0, 0, 124, [(0.0, "#FFE6C8"), (0.35, "#F6C89A"), (0.72, "#D89A68"), (1.0, "#A86A40")]))
    # dark hair covering the back of the head (three-quarter back view)
    ctx.new_path(); ctx.move_to(-98, -8); ctx.curve_to(-106, -82, -60, -130, 4, -126); ctx.curve_to(40, -124, 66, -104, 76, -76)
    ctx.curve_to(46, -62, 22, -36, 14, 4); ctx.curve_to(10, 42, -8, 74, -38, 86); ctx.curve_to(-76, 74, -96, 38, -98, -8); ctx.close_path()
    _fill(ctx, _lin(-100, -130, 80, 80, [(0.0, "#4A3628"), (0.45, "#241810"), (1.0, "#0A0605")]), keep=True)
    _stroke(ctx, "#120A06", 4, 0.7)
    # hair sheen + curls
    _ell_grad(ctx, -36, -70, 46, 20, _rad(0, 0, 0, 0, 0, 50, [(0, "#8A6248", 0.42), (1, "#8A6248", 0.0)]), rot=-0.35)
    for k in range(5):
        ctx.new_path(); ctx.move_to(-78 + k * 16, -26 + k * 8); ctx.curve_to(-66 + k * 16, -6 + k * 8, -70 + k * 16, 24 + k * 4, -84 + k * 14, 44 + k * 2)
        _stroke(ctx, "#0E0906", 5, 0.55)
    # golden crown
    ctx.new_path(); ctx.move_to(-86, -66); ctx.curve_to(-84, -122, -42, -152, 6, -162); ctx.curve_to(56, -150, 92, -114, 92, -64)
    ctx.curve_to(48, -96, -40, -100, -86, -66); ctx.close_path()
    _fill(ctx, _lin(-86, -162, 92, -64, GOLD_ST), keep=True); _stroke(ctx, "#4A2A08", 4.5, 0.75)
    for k, col in ((-46, "#D8382B"), (-4, "#1FB6B0"), (40, "#D8382B")):
        _ell_grad(ctx, k, -108, 9, 9, _rad(k - 3, -112, 0.5, k, -108, 12, [(0, "#FFFFFF"), (0.4, col), (1, "#3A0812")]))
    # ear + earring
    _ell_grad(ctx, 78, 18, 20, 32, _rad(74, 8, 2, 78, 18, 38, [(0, "#FFE6C8"), (0.55, "#D89A68"), (1, "#A86A40")]))
    _ell_grad(ctx, 80, 54, 12, 14, _rad(76, 48, 1, 80, 54, 17, [(0, "#FFF6C8"), (0.5, "#F2C24E"), (1, "#8A5A14")]))
    # soft face features in three-quarter view, looking up toward Krishna
    _ell_grad(ctx, 0, 24, 62, 62, _rad(0, 0, 0, 0, 0, 70, [(0, "#FFE6C8", 0.22), (1, "#FFE6C8", 0.0)]))
    # nose bridge + tip
    _ell_grad(ctx, 94, 24, 17, 19, _rad(88, 16, 2, 94, 24, 22, [(0.0, "#FFE6C8"), (0.55, "#E8B080"), (1.0, "#B87850")]), rot=0.25)
    ctx.new_path(); ctx.move_to(84, -12); ctx.curve_to(96, 0, 104, 12, 106, 24); _stroke(ctx, "#C98A60", 4.0, 0.55)
    _ell_grad(ctx, 101, 34, 4.5, 3.2, _rad(0, 0, 0, 0, 0, 5, [(0, "#8A4A2C", 0.8), (1, "#8A4A2C", 0.0)]))
    # gentle lips + chin shade
    ctx.new_path(); ctx.move_to(78, 48); ctx.curve_to(86, 52, 94, 50, 100, 44); _stroke(ctx, "#7A2A22", 5.0, 0.9)
    ctx.new_path(); ctx.move_to(80, 58); ctx.curve_to(86, 62, 92, 60, 96, 56); _stroke(ctx, "#D4836E", 3.2, 0.55)
    # eye looking up-right
    ctx.save()
    ctx.new_path(); ctx.move_to(56, -6); ctx.curve_to(64, -18, 78, -18, 88, -8); ctx.curve_to(78, 0, 64, 0, 56, -6); ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, 0.96); ctx.fill_preserve(); ctx.clip()
    _ell_grad(ctx, 78, -9, 6.5, 7.2, _rad(76, -12, 0.5, 78, -9, 8.5, [(0, "#3A1A08"), (0.7, "#8A4A1A"), (1, "#1A0A04")]))
    _ell_grad(ctx, 75.5, -12, 2.2, 2.2, _rad(0, 0, 0, 0, 0, 2.6, [(0, "#FFFFFF", 0.9), (1, "#FFFFFF", 0.0)]))
    ctx.restore()
    ctx.new_path(); ctx.move_to(54, -7); ctx.curve_to(64, -20, 78, -20, 90, -8); _stroke(ctx, "#23120C", 4.4, 0.95)
    ctx.new_path(); ctx.move_to(54, -25); ctx.curve_to(64, -33, 78, -33, 90, -24); _stroke(ctx, "#2A170E", 4.6, 0.9)
    # small tilak on forehead
    for sign in (-1, 1):
        ctx.new_path(); ctx.move_to(68 + sign * 4, -48); ctx.line_to(68 + sign * 4, -34); _stroke(ctx, "#FFF6DA", 4.2, 0.95)
    ctx.new_path(); ctx.move_to(68, -48); ctx.line_to(68, -34); _stroke(ctx, "#B3261E", 2.6, 0.95)
    # bow arc in foreground
    ctx.save(); ctx.translate(-104, 380); ctx.rotate(0.12)
    ctx.new_path(); ctx.arc(0, 0, 200, -1.0, 0.85); _stroke(ctx, "#3A1A08", 22, 0.55)
    ctx.new_path(); ctx.arc(0, 0, 200, -1.0, 0.85); ctx.set_source(_lin(-140, -160, 120, 160, [(0, "#FFF0A8"), (0.45, "#E0A83A"), (1, "#8A4E10")])); ctx.set_line_width(15); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.restore()
    ctx.restore()
