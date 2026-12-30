"""Spiritual 2D vector props and backgrounds for the Gita Chapter 6 film."""
import math
from pathlib import Path
import cairo
from techcm.core import (clamp, lerp, smooth, seg, ease_out, ease_io, back_out, elastic_out,
                         TAU, ell, rrect, poly, blob, spline_pts, lin, rad, src, fill, stroke, fs,
                         text, text_w, glow, drop_shadow, hash1, noise1, pulse, layer)
import bn_text as bt

HERE = Path(__file__).resolve().parent
COVER_PATH = HERE / "assets" / "gita_cover_clean.png"
LW, LH = 1080, 1920
STAGE = (540, 590)
GOLD = "#F6D06A"
GOLD_LT = "#FFF0A8"
CREAM = "#FFF6DE"
MAROON = "#5A1220"
SAFFRON = "#F58A2B"
TEAL = "#1FB6B0"
LOTUS_PINK = "#FF7A9A"
LOTUS_LT = "#FFD1DC"

_cover_surf = None
_bg_cache = {}


def rgba(c, a=1.0):
    c = c.lstrip("#")
    return (int(c[0:2], 16) / 255.0, int(c[2:4], 16) / 255.0, int(c[4:6], 16) / 255.0, a)


def set_rgba(ctx, c, a=1.0):
    r, g, b, _ = rgba(c)
    ctx.set_source_rgba(r, g, b, a)


def lin_grad(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for it in stops:
        p, c = it[0], it[1]
        al = it[2] if len(it) > 2 else 1.0
        r, gg, b, _ = rgba(c)
        g.add_color_stop_rgba(p, r, gg, b, al)
    return g


def rad_grad(fx, fy, r0, cx, cy, r1, stops):
    g = cairo.RadialGradient(fx, fy, r0, cx, cy, r1)
    for it in stops:
        p, c = it[0], it[1]
        al = it[2] if len(it) > 2 else 1.0
        r, gg, b, _ = rgba(c)
        g.add_color_stop_rgba(p, r, gg, b, al)
    return g


def fill_grad(ctx, grad, keep=False):
    ctx.set_source(grad)
    ctx.fill_preserve() if keep else ctx.fill()


def grad_ell(ctx, cx, cy, rx, ry, grad, rot=0.0):
    if rot:
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ell(ctx, 0, 0, rx, ry); fill_grad(ctx, grad); ctx.restore()
    else:
        ell(ctx, cx, cy, rx, ry)
        fill_grad(ctx, grad)


def cover_surface():
    global _cover_surf
    if _cover_surf is None:
        _cover_surf = cairo.ImageSurface.create_from_png(str(COVER_PATH))
    return _cover_surf


# ------------------------------------------------------------------ backgrounds
THEMES = {
    "saffron": dict(top="#1B0B2E", mid="#5C1B4A", low="#C9561E", horizon="#FFB347", hill1="#2A1238", hill2="#1A0A24",
                    temple="#1A0A24", sun=(760, 410, 78, "#FFD27A"), stars=24, mandala="#FFD27A"),
    "indigo": dict(top="#050A24", mid="#17114E", low="#3A1E76", horizon="#B45A9E", hill1="#120C3A", hill2="#09061F",
                   temple="#0C0826", sun=(760, 380, 66, "#E8E3FF"), stars=46, mandala="#A9B8FF"),
    "teal": dict(top="#03151E", mid="#083A48", low="#0E5E62", horizon="#F2A24A", hill1="#062B36", hill2="#031820",
                 temple="#03141A", sun=(780, 420, 70, "#FFE1A0"), stars=30, mandala="#6FE7DD"),
    "forest": dict(top="#04150F", mid="#0B3527", low="#1C5C3C", horizon="#F4B34A", hill1="#0B2A20", hill2="#06150F",
                   temple="#05130E", sun=(780, 410, 74, "#FFE4A8"), stars=18, mandala="#FFE08A"),
    "rose": dict(top="#1A0820", mid="#551A45", low="#B43C5C", horizon="#FFC07A", hill1="#2A0E2B", hill2="#16071A",
                 temple="#1B091E", sun=(750, 420, 80, "#FFE0A8"), stars=20, mandala="#FFC7A8"),
    "royal": dict(top="#070B2E", mid="#141C63", low="#382A8A", horizon="#E07A3A", hill1="#0F1245", hill2="#070A24",
                  temple="#0A0C2A", sun=(760, 400, 68, "#FFE6A8"), stars=42, mandala="#FFD27A"),
    "maroon": dict(top="#1B060D", mid="#4D1020", low="#8F2A1E", horizon="#F0A23A", hill1="#260A13", hill2="#12050A",
                   temple="#12050A", sun=(760, 420, 74, "#FFD98A"), stars=18, mandala="#FFD27A"),
    "green": dict(top="#04180F", mid="#083A2A", low="#0F5A3C", horizon="#E7B34A", hill1="#06291D", hill2="#03120C",
                  temple="#03120C", sun=(760, 410, 70, "#FFE2A0"), stars=18, mandala="#8EF0B0"),
}


def _draw_bg(ctx, theme):
    th = THEMES[theme]
    # vertical sky gradient
    ctx.set_source(lin_grad(0, 0, 0, LH, [(0.0, th["top"]), (0.42, th["mid"]), (0.78, th["low"]), (1.0, "#12061A")]))
    ctx.rectangle(0, 0, LW, LH); ctx.fill()
    # horizon light
    sx, sy, sr, sc = th["sun"]
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
    ctx.set_source(rad_grad(sx, sy, 10, sx, sy, 560, [(0.0, sc, 0.72), (0.28, sc, 0.30), (0.62, th["horizon"], 0.12), (1.0, th["horizon"], 0.0)]))
    ctx.rectangle(0, 0, LW, LH); ctx.fill()
    ctx.restore()
    # stars
    for i in range(th["stars"]):
        x = hash1(i, 11 + len(theme)) * LW
        y = 80 + hash1(i, 23 + len(theme)) * 700
        r = 1.6 + 2.8 * hash1(i, 31)
        a = 0.25 + 0.55 * hash1(i, 41)
        if i % 4 == 0:
            _star4(ctx, x, y, r * 2.4, "#FFF4D6", a)
        else:
            ell(ctx, x, y, r, r); fill(ctx, "#FFF4D6", a)
    # sun / moon disc
    ctx.set_source(rad_grad(sx - sr * 0.25, sy - sr * 0.25, 2, sx, sy, sr, [(0.0, "#FFFFFF"), (0.45, sc), (1.0, sc)]))
    ell(ctx, sx, sy, sr, sr); ctx.fill()
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
    ctx.set_source(rad_grad(sx, sy, sr * 0.7, sx, sy, sr * 2.2, [(0.0, sc, 0.38), (1.0, sc, 0.0)]))
    ell(ctx, sx, sy, sr * 2.2, sr * 2.2); ctx.fill(); ctx.restore()
    # soft clouds / light bands
    for i, (cy, cw, al) in enumerate(((330, 520, 0.16), (470, 640, 0.12), (610, 460, 0.10))):
        ctx.save(); ctx.translate(540 + (i - 1) * 120, cy); ctx.scale(cw, 28 + i * 6)
        ctx.set_source(rad_grad(0, 0, 0, 0, 0, 1, [(0.0, "#FFE7C4", al), (0.6, "#FFE7C4", al * 0.4), (1.0, "#FFE7C4", 0.0)]))
        ctx.arc(0, 0, 1, 0, TAU); ctx.fill(); ctx.restore()
    # distant hills (two parallax planes)
    hill1 = [(0, 1030), (120, 940), (260, 990), (410, 900), (560, 960), (720, 880), (880, 950), (1080, 890), (1080, 1300), (0, 1300)]
    blob(ctx, hill1, n=8); fill_grad(ctx, lin_grad(0, 860, 0, 1280, [(0, th["hill1"], 0.96), (1, th["hill2"], 1.0)]))
    # river / yamuna band
    ctx.set_source(lin_grad(0, 1030, 0, 1240, [(0, th["horizon"], 0.30), (0.35, th["low"], 0.55), (1, th["hill2"], 0.92)]))
    blob(ctx, [(-40, 1060), (200, 1040), (430, 1080), (660, 1046), (900, 1072), (1120, 1042), (1120, 1320), (-40, 1320)], n=8)
    ctx.fill()
    # shimmer lines on river
    for i in range(8):
        y = 1088 + i * 17
        x0 = 90 + (i * 137) % 560; w = 160 + (i * 73) % 240
        ctx.new_path(); ctx.move_to(x0, y); ctx.line_to(x0 + w, y + 2)
        set_rgba(ctx, "#FFE7B0", 0.10 + 0.05 * (i % 3)); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # temple silhouette + trees on the horizon
    _temple_sil(ctx, 190, 1070, 0.72, th["temple"])
    _temple_sil(ctx, 880, 1050, 0.86, th["temple"])
    for tx, ts in ((78, 1.0), (1010, 1.15), (650, 0.8)):
        _tree_sil(ctx, tx, 1080, ts, th["temple"])
    # mandala watermark behind stage
    draw_mandala(ctx, 540, 600, 430, 0.0, th["mandala"], 0.10, 16, rings=True)
    # top/bottom depth washes
    ctx.set_source(lin_grad(0, 0, 0, 260, [(0, "#05020A", 0.55), (1, "#05020A", 0.0)])); ctx.rectangle(0, 0, LW, 260); ctx.fill()
    ctx.set_source(lin_grad(0, 1450, 0, LH, [(0, "#05020A", 0.0), (0.6, "#05020A", 0.55), (1, "#05020A", 0.82)])); ctx.rectangle(0, 1450, LW, 470); ctx.fill()
    # faint golden ray shafts from the sun
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
    for k in (-2, -1, 0, 1, 2):
        x1 = sx + k * 95; x2 = sx + k * 260
        poly(ctx, [(sx - 20, sy + 10), (sx + 20, sy + 10), (x2 + 120, 1100), (x2 - 120, 1100)])
        ctx.set_source(lin_grad(sx, sy, x2, 1000, [(0, sc, 0.11), (1, sc, 0.0)])); ctx.fill()
    ctx.restore()


def _star4(ctx, x, y, r, col, a=1.0):
    ctx.new_path()
    for i in range(8):
        ang = i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.26
        px, py = x + math.cos(ang) * rr, y + math.sin(ang) * rr
        ctx.move_to(px, py) if i == 0 else ctx.line_to(px, py)
    ctx.close_path(); fill(ctx, col, a)


def _tree_sil(ctx, x, y, s, col):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-7, -90, 14, 92); fill(ctx, col)
    for ox, oy, rr in ((0, -140, 62), (-44, -112, 42), (42, -108, 44), (-10, -186, 40)):
        ell(ctx, ox, oy, rr, rr * 0.9); fill(ctx, col)
    ctx.restore()


def _temple_sil(ctx, x, y, s, col):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-92, -24, 184, 26); fill(ctx, col)
    ctx.rectangle(-66, -72, 132, 50); fill(ctx, col)
    # curved shikhara
    ctx.new_path(); ctx.move_to(-58, -72); ctx.curve_to(-54, -140, -26, -190, 0, -226)
    ctx.curve_to(26, -190, 54, -140, 58, -72); ctx.close_path(); fill(ctx, col)
    for yy in (-100, -130, -158):
        ww = 44 * (1 - (abs(yy + 72) / 190))
        ctx.new_path(); ctx.move_to(-ww, yy); ctx.line_to(ww, yy); set_rgba(ctx, GOLD, 0.18); ctx.set_line_width(3); ctx.stroke()
    ell(ctx, 0, -232, 15, 9); fill(ctx, col); ell(ctx, 0, -248, 7, 9); fill(ctx, col)
    ctx.new_path(); ctx.move_to(0, -254); ctx.line_to(0, -282); set_rgba(ctx, GOLD, 0.45); ctx.set_line_width(3); ctx.stroke()
    poly(ctx, [(0, -282), (30, -270), (0, -258)]); fill(ctx, "#FF9A4A", 0.75)
    # doorway glow
    ctx.new_path(); ctx.move_to(-17, 0); ctx.line_to(-17, -34); ctx.curve_to(-17, -54, 17, -54, 17, -34); ctx.line_to(17, 0); ctx.close_path()
    fill(ctx, "#FFD27A", 0.55)
    ctx.restore()


def get_bg(theme):
    if theme not in _bg_cache:
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, LW * 2, LH * 2)
        c = cairo.Context(surf); c.scale(2, 2)
        _draw_bg(c, theme); surf.flush()
        _bg_cache[theme] = surf
        while len(_bg_cache) > 2:  # keep worker RSS low on 4K renders
            _bg_cache.pop(next(iter(_bg_cache)))
    return _bg_cache[theme]


def draw_bg(ctx, theme, t=0.0):
    """Blit cached 4K background; caller is in 2x logical context, so reset matrix for 1:1 blit."""
    surf = get_bg(theme)
    ctx.save(); ctx.identity_matrix(); ctx.set_source_surface(surf, 0, 0); ctx.paint(); ctx.restore()
    th = THEMES[theme]
    sx, sy, sr, sc = th["sun"]
    # animated breathing glow over the static sun
    p = 0.82 + 0.18 * math.sin(t * 0.9)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
    ctx.set_source(rad_grad(sx, sy, sr * 0.6, sx, sy, sr * 3.0, [(0.0, sc, 0.18 * p), (0.5, sc, 0.06 * p), (1.0, sc, 0.0)]))
    ell(ctx, sx, sy, sr * 3.0, sr * 3.0); ctx.fill(); ctx.restore()


# ------------------------------------------------------------------ petals & ambient
_PETAL_COLS = [("#FFD1DC", "#FF6F91"), ("#FFE9A8", "#F5A623"), ("#FFF6E8", "#FFB7C8"), ("#FFC38B", "#F0653A")]


def draw_petal(ctx, x, y, sz, rot, cols, alpha=0.9):
    c1, c2 = cols
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sz, sz)
    ctx.new_path()
    ctx.move_to(0, -1.0)
    ctx.curve_to(0.78, -0.56, 0.86, 0.42, 0.0, 1.0)
    ctx.curve_to(-0.86, 0.42, -0.78, -0.56, 0.0, -1.0)
    ctx.close_path()
    ctx.set_source(lin_grad(0, -1, 0, 1, [(0.0, c1, alpha), (0.55, c2, alpha), (1.0, c2, alpha * 0.85)]))
    ctx.fill_preserve()
    set_rgba(ctx, "#FFFFFF", 0.28 * alpha); ctx.set_line_width(0.07); ctx.stroke()
    ctx.new_path(); ctx.move_to(0, -0.86); ctx.line_to(0, 0.78)
    set_rgba(ctx, "#FFFFFF", 0.25 * alpha); ctx.set_line_width(0.055); ctx.stroke()
    ctx.restore()


def petals(ctx, t, n=20, front=False, seed=0):
    for i in range(n):
        k = i + seed + (200 if front else 0)
        speed = 34 + 36 * hash1(k, 1)
        y = (hash1(k, 2) * 2120 + t * speed) % 2120 - 100
        x = hash1(k, 3) * 1180 - 50 + 74 * math.sin(t * (0.45 + 0.35 * hash1(k, 4)) + i * 1.7)
        x += 22 * math.sin(t * 0.23 + i * 0.9)
        rot = t * (0.5 + 0.7 * hash1(k, 5)) + i * 1.3
        sz = (11 + 14 * hash1(k, 6)) * (2.1 if front else 1.0)
        if front and (y > 1580 or (x < 690 and 990 < y < 1360) or (x > 640 and 1000 < y < 1670) or y < 150):
            continue
        col = _PETAL_COLS[(i + seed) % len(_PETAL_COLS)]
        a = (0.50 if front else 0.86) * (0.75 + 0.25 * math.sin(t * 1.1 + i))
        draw_petal(ctx, x, y, sz, rot, col, a)


def sparkles(ctx, cx, cy, r, t, n=12, col=GOLD_LT, seed=0, a=0.8):
    for i in range(n):
        ang = hash1(i, 10 + seed) * TAU + t * (0.25 + 0.3 * hash1(i, 11 + seed))
        rr = r * (0.55 + 0.55 * hash1(i, 12 + seed))
        x = cx + math.cos(ang) * rr; y = cy + math.sin(ang) * rr * 0.82
        tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * (2.0 + 2.0 * hash1(i, 13 + seed)) + i * 2.1))
        _star4(ctx, x, y, 4.5 + 8.0 * hash1(i, 14 + seed), col, a * tw)


# ------------------------------------------------------------------ generic stage helpers
def stage_halo(ctx, cx, cy, r, t, col1="#FFD27A", col2="#FF7A59", a=0.45):
    p = 0.86 + 0.14 * math.sin(t * 1.8)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
    ctx.set_source(rad_grad(cx, cy, r * 0.05, cx, cy, r * 1.35, [(0.0, col1, a * p), (0.38, col2, a * 0.42 * p), (0.72, col2, a * 0.12), (1.0, col2, 0.0)]))
    ell(ctx, cx, cy, r * 1.35, r * 1.35); ctx.fill(); ctx.restore()


def draw_mandala(ctx, cx, cy, r, t, col=GOLD, a=0.3, petals_n=12, rings=False, rot_speed=0.12):
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(t * rot_speed)
    set_rgba(ctx, col, a)
    ctx.set_line_width(max(2.0, r * 0.008))
    for rr in (r, r * 0.88, r * 0.62, r * 0.36):
        ctx.new_path(); ctx.arc(0, 0, rr, 0, TAU); ctx.stroke()
    if rings:
        ctx.new_path(); ctx.arc(0, 0, r * 1.08, 0, TAU); ctx.stroke()
    for i in range(petals_n * 2):
        ang = i * TAU / (petals_n * 2)
        ctx.save(); ctx.rotate(ang)
        ctx.new_path(); ctx.move_to(0, -r * 0.62)
        ctx.curve_to(r * 0.11, -r * 0.72, r * 0.10, -r * 0.86, 0, -r * 0.88)
        ctx.curve_to(-r * 0.10, -r * 0.86, -r * 0.11, -r * 0.72, 0, -r * 0.62)
        ctx.stroke()
        if i % 2 == 0:
            ctx.new_path(); ctx.arc(0, -r * 0.75, r * 0.022, 0, TAU); ctx.fill()
        ctx.restore()
    ctx.restore()


def draw_lotus(ctx, cx, cy, s, t, bloom=1.0, c1="#FFD1DC", c2="#FF5E86", glow_a=0.55, rot=0.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); ctx.rotate(rot)
    if glow_a > 0:
        stage_halo(ctx, 0, 0, 190, t, "#FFD1DC", "#FF5E86", glow_a * 0.55)
    # outer petals
    for ring, (n, rad, plen, pw, off) in enumerate(((10, 0.0, 1.0, 0.40, 0.0), (8, 0.08, 0.82, 0.36, 0.2), (6, 0.16, 0.62, 0.32, 0.0))):
        for i in range(n):
            ang = i * TAU / n + off + 0.12 * math.sin(t * 0.6 + ring)
            ctx.save(); ctx.rotate(ang)
            b = clamp(bloom * (1.0 - 0.14 * ring) + 0.1)
            L = (150 - ring * 22) * b; Wd = 96 * pw * b
            ctx.translate(0, -28 - ring * 8)
            ctx.new_path(); ctx.move_to(0, 0)
            ctx.curve_to(Wd, -L * 0.34, Wd * 0.72, -L * 0.78, 0, -L)
            ctx.curve_to(-Wd * 0.72, -L * 0.78, -Wd, -L * 0.34, 0, 0)
            ctx.close_path()
            ctx.set_source(lin_grad(0, 0, 0, -L, [(0.0, c2, 0.98), (0.55, c2, 0.96), (1.0, c1, 0.98)]))
            ctx.fill_preserve(); set_rgba(ctx, "#FFF2F2", 0.45); ctx.set_line_width(2.4); ctx.stroke()
            ctx.new_path(); ctx.move_to(0, -L * 0.12); ctx.curve_to(6, -L * 0.45, 4, -L * 0.72, 0, -L * 0.9)
            set_rgba(ctx, "#FFFFFF", 0.30); ctx.set_line_width(2.0); ctx.stroke()
            ctx.restore()
    # golden seed pod
    grad_ell(ctx, 0, -34, 46, 30, rad_grad(-14, -44, 2, 0, -34, 54, [(0.0, "#FFF3A8"), (0.5, "#F2C24E"), (1.0, "#9C6A16")]))
    ell(ctx, 0, -34, 46, 30); set_rgba(ctx, "#7A4A0A", 0.6); ctx.set_line_width(2.6); ctx.stroke()
    for i in range(7):
        ang = -math.pi + i * math.pi / 6
        ell(ctx, math.cos(ang) * 26, -36 + math.sin(ang) * 12, 5, 4); fill(ctx, "#7A4A0A", 0.65)
    ctx.restore()


def draw_diya(ctx, cx, cy, s, t, glow_a=0.7):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    fl = 1.0 + 0.12 * math.sin(t * 8.5) + 0.06 * math.sin(t * 19.0)
    if glow_a > 0:
        ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.set_source(rad_grad(0, -44, 4, 0, -44, 190 * fl, [(0.0, "#FFE7A0", glow_a * 0.75), (0.35, "#FFB347", glow_a * 0.32), (1.0, "#FF8A2A", 0.0)]))
        ell(ctx, 0, -44, 190 * fl, 190 * fl); ctx.fill(); ctx.restore()
    # clay bowl
    ctx.new_path(); ctx.move_to(-84, -8); ctx.curve_to(-78, 34, 78, 34, 84, -8)
    ctx.curve_to(46, 8, -46, 8, -84, -8); ctx.close_path()
    fill_grad(ctx, lin_grad(-84, -10, 84, 34, [(0.0, "#D9772A"), (0.45, "#A84A16"), (1.0, "#5A2208")]))
    ctx.new_path(); ctx.move_to(-84, -8); ctx.curve_to(-46, 8, 46, 8, 84, -8)
    set_rgba(ctx, "#FFD27A", 0.8); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.new_path(); ctx.move_to(-88, -8); ctx.curve_to(-42, 12, 42, 12, 88, -8)
    set_rgba(ctx, "#4A1A06", 0.65); ctx.set_line_width(4); ctx.stroke()
    # flame
    ctx.save(); ctx.translate(0, -14); ctx.scale(1.0, fl)
    ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(-24, -18, -18, -52, 0, -78)
    ctx.curve_to(18, -52, 24, -18, 0, 0); ctx.close_path()
    fill_grad(ctx, lin_grad(0, -78, 0, 0, [(0.0, "#FFF7D6"), (0.45, "#FFD05A"), (1.0, "#FF7A1A")]))
    ctx.new_path(); ctx.move_to(0, -8); ctx.curve_to(-11, -22, -8, -42, 0, -56)
    ctx.curve_to(8, -42, 11, -22, 0, -8); ctx.close_path(); fill(ctx, "#FFFBE8", 0.9)
    ctx.restore()
    ctx.restore()


# ------------------------------------------------------------------ Gita book
def draw_gita_book(ctx, cx, cy, w=360, h=596, t=0.0, u=1.0, glow_a=0.7, bob=8.0, rot=0.0, show_ribbon=False):
    if u <= 0.01:
        return
    e = ease_out(clamp(u), 3)
    k = max(0.05, 0.78 + 0.22 * back_out(clamp(u)))
    yoff = bob * math.sin(t * 1.5)
    ctx.save(); ctx.translate(cx, cy + yoff * e); ctx.rotate(rot + 0.018 * math.sin(t * 1.1)); ctx.scale(k, k)
    if glow_a > 0:
        stage_halo(ctx, 0, 0, max(w, h) * 0.62, t, "#FFE08A", "#FF8A3A", glow_a)
        # halo rings behind
        for i, rr in enumerate((max(w, h) * 0.66, max(w, h) * 0.76, max(w, h) * 0.86)):
            ctx.new_path(); ctx.arc(0, -6, rr * (0.96 + 0.04 * math.sin(t * 1.3 + i)), 0, TAU)
            set_rgba(ctx, "#FFE08A", 0.20 - i * 0.045); ctx.set_line_width(3.2); ctx.stroke()
    # page block / 3D thickness (right and bottom)
    rrect(ctx, -w / 2 + 12, -h / 2 + 14, w + 16, h + 10, 20); fill(ctx, "#7A5A2A", 0.55)
    rrect(ctx, -w / 2 + 8, -h / 2 + 8, w + 14, h + 12, 16); fill(ctx, "#E8D8AE")
    for i in range(5):
        ctx.new_path(); ctx.move_to(w / 2 + 2 + i * 3.2, -h / 2 + 22); ctx.line_to(w / 2 + 2 + i * 3.2, h / 2 + 12)
        set_rgba(ctx, "#A88B56", 0.55); ctx.set_line_width(2.0); ctx.stroke()
    for i in range(5):
        ctx.new_path(); ctx.move_to(-w / 2 + 24, h / 2 + 3 + i * 2.6); ctx.line_to(w / 2 + 10, h / 2 + 3 + i * 2.6)
        set_rgba(ctx, "#A88B56", 0.55); ctx.set_line_width(2.0); ctx.stroke()
    # cover base (maroon)
    rrect(ctx, -w / 2, -h / 2, w, h, 18)
    fill_grad(ctx, lin_grad(-w / 2, -h / 2, w / 2, h / 2, [(0.0, "#7A1830"), (0.45, "#4A0D20"), (1.0, "#260612")]), keep=True)
    set_rgba(ctx, "#1A040C", 0.75); ctx.set_line_width(5); ctx.stroke()
    # cover image clipped inside
    img = cover_surface()
    iw, ih = img.get_width(), img.get_height()
    pad = 12
    cw, ch = w - pad * 2, h - pad * 2
    # fit cover image with cover-crop
    sc = max(cw / iw, ch / ih); dw, dh = iw * sc, ih * sc
    ctx.save(); rrect(ctx, -w / 2 + pad, -h / 2 + pad, cw, ch, 10); ctx.clip()
    ctx.translate(-w / 2 + pad + (cw - dw) / 2, -h / 2 + pad + (ch - dh) / 2)
    ctx.scale(sc, sc); ctx.set_source_surface(img, 0, 0); ctx.get_source().set_filter(cairo.FILTER_BILINEAR); ctx.paint()
    ctx.restore()
    # soft inner shadow top/bottom for depth
    rrect(ctx, -w / 2 + pad, -h / 2 + pad, cw, ch, 10)
    ctx.set_source(lin_grad(0, -h / 2, 0, h / 2, [(0.0, "#000000", 0.30), (0.18, "#000000", 0.0), (0.82, "#000000", 0.0), (1.0, "#000000", 0.35)]))
    ctx.fill()
    # gold frame
    rrect(ctx, -w / 2 + 6, -h / 2 + 6, w - 12, h - 12, 14)
    set_rgba(ctx, "#3A1A04", 0.5); ctx.set_line_width(9); ctx.stroke_preserve()
    set_rgba(ctx, GOLD, 1.0); ctx.set_line_width(4.5); ctx.stroke_preserve()
    set_rgba(ctx, GOLD_LT, 0.8); ctx.set_line_width(1.6); ctx.stroke()
    # spine strip with gold ribs
    ctx.new_path(); ctx.move_to(-w / 2 + 22, -h / 2 + 12); ctx.line_to(-w / 2 + 22, h / 2 - 12)
    set_rgba(ctx, "#2A0812", 0.65); ctx.set_line_width(12); ctx.stroke()
    ctx.new_path(); ctx.move_to(-w / 2 + 16, -h / 2 + 12); ctx.line_to(-w / 2 + 16, h / 2 - 12)
    set_rgba(ctx, GOLD_LT, 0.85); ctx.set_line_width(2.6); ctx.stroke()
    # top-right medallion with chapter number
    grad_ell(ctx, w / 2 - 42, -h / 2 + 44, 34, 34, rad_grad(w / 2 - 52, -h / 2 + 34, 2, w / 2 - 42, -h / 2 + 44, 38, [(0.0, "#FFF3B0"), (0.5, "#E8B84A"), (1.0, "#8A5A14")]))
    ell(ctx, w / 2 - 42, -h / 2 + 44, 34, 34); set_rgba(ctx, "#5A3408", 0.8); ctx.set_line_width(3); ctx.stroke()
    text(ctx, "6", w / 2 - 42, -h / 2 + 56, 38, "#3A1A04", "display", align="center")
    # specular sweep
    ctx.save(); rrect(ctx, -w / 2 + pad, -h / 2 + pad, cw, ch, 10); ctx.clip()
    poly(ctx, [(-w * 0.45, -h * 0.5), (-w * 0.1, -h * 0.5), (-w * 0.42, h * 0.5), (-w * 0.78, h * 0.5)])
    set_rgba(ctx, "#FFFFFF", 0.07); ctx.fill(); ctx.restore()
    ctx.restore()


def draw_ribbon(ctx, text_str, cx, cy, u=1.0, col="#F6D06A", w=500, h=72, size=34, fg="#2A0812"):
    """Small gold ribbon with Bengali text surface."""
    if u <= 0.01:
        return
    e = ease_out(clamp(u))
    ctx.save(); ctx.translate(cx, cy + (1 - e) * 18)
    a = clamp(u * 2.2)
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2)
    fill_grad(ctx, lin_grad(0, -h / 2, 0, h / 2, [(0.0, "#FFF2B0"), (0.45, col), (1.0, "#B77A1E")]), keep=True)
    set_rgba(ctx, "#6A3E08", 0.8); ctx.set_line_width(3); ctx.stroke()
    surf, sw, sh = bt.text_surface(text_str, max_w=w - 36, size=size, font_path=bt.SANS_B, fg=rgba(fg, 255), shadow=0.0, max_lines=1, pad=4)
    bt.blit(ctx, surf, 0, 1, anchor="c", alpha=a)
    ctx.restore()


# ------------------------------------------------------------------ flute & peacock feather (Krishna symbols)
def draw_flute_feather(ctx, cx, cy, s, t, rot=-0.55, glow_a=0.7, feather=True):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); ctx.rotate(rot + 0.035 * math.sin(t * 1.4))
    if glow_a > 0:
        stage_halo(ctx, 0, 0, 220, t, "#FFE08A", "#FF8A3A", glow_a)
    # flute body
    L = 560
    rrect(ctx, -L / 2, -16, L, 32, 16)
    fill_grad(ctx, lin_grad(0, -16, 0, 16, [(0.0, "#F6D98A"), (0.35, "#D6A445"), (0.72, "#9A6A22"), (1.0, "#5A3A0C")]), keep=True)
    set_rgba(ctx, "#3A2208", 0.8); ctx.set_line_width(4); ctx.stroke()
    # bamboo node rings
    for nx in (-L / 2 + 28, -L / 2 + 180, -L / 2 + 360, L / 2 - 40):
        ctx.new_path(); ctx.move_to(nx, -17); ctx.line_to(nx, 17); set_rgba(ctx, "#4A2A08", 0.75); ctx.set_line_width(6); ctx.stroke()
        ctx.new_path(); ctx.move_to(nx + 4, -15); ctx.line_to(nx + 4, 15); set_rgba(ctx, "#FFE8A8", 0.55); ctx.set_line_width(2.4); ctx.stroke()
    # holes + red thread
    for hx in (-36, 12, 60, 108, 156, 204):
        grad_ell(ctx, hx, 0, 10, 8, rad_grad(-2, -2, 1, 0, 0, 12, [(0.0, "#1A0A04"), (1.0, "#4A2A0A")]))
        ctx.new_path(); ell(ctx, hx, 0, 10, 8); set_rgba(ctx, "#FFE6A0", 0.55); ctx.set_line_width(2.2); ctx.stroke()
    # red thread near the mouth end
    for k in range(3):
        ctx.new_path(); ctx.move_to(-L / 2 + 54 + k * 9, -17); ctx.curve_to(-L / 2 + 60 + k * 9, -8, -L / 2 + 60 + k * 9, 8, -L / 2 + 54 + k * 9, 17)
        set_rgba(ctx, "#D8382B", 0.9); ctx.set_line_width(4); ctx.stroke()
    # highlight
    ctx.new_path(); ctx.move_to(-L / 2 + 24, -8); ctx.line_to(L / 2 - 24, -8)
    set_rgba(ctx, "#FFF8D8", 0.45); ctx.set_line_width(3.2); ctx.stroke()
    if feather:
        # peacock feather rising from the flute centre
        ctx.save(); ctx.translate(60, 0); ctx.rotate(0.34 + 0.05 * math.sin(t * 1.6 + 0.6))
        ctx.new_path(); ctx.move_to(0, 8); ctx.curve_to(8, -90, 18, -170, 30, -250)
        set_rgba(ctx, "#0E5A46", 0.95); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        # feather vane: many filaments around the tip
        for i in range(26):
            u = i / 25.0
            y0 = -128 - u * 118
            x0 = 16 + u * 14
            Lf = (30 + 96 * math.sin(math.pi * (0.18 + 0.82 * u))) * (0.85 + 0.15 * math.sin(i * 1.7))
            for sign in (-1, 1):
                ang = sign * (0.92 - 0.38 * u) + 0.04 * math.sin(t * 2.0 + i)
                x1 = x0 + math.sin(ang) * Lf * 0.86; y1 = y0 - math.cos(ang) * Lf * 0.86
                ctx.new_path(); ctx.move_to(x0, y0); ctx.curve_to(x0 + math.sin(ang) * Lf * 0.45, y0 - math.cos(ang) * Lf * 0.45, x1, y1 - 4, x1, y1)
                col = "#1FA88E" if i % 3 else "#2AC7A6"
                set_rgba(ctx, col, 0.78); ctx.set_line_width(4.6); ctx.stroke()
                # tiny golden barb at tip
                _star4(ctx, x1, y1, 4.2, "#FFE08A", 0.55)
        # eye of the feather
        grad_ell(ctx, 34, -222, 42, 58, rad_grad(24, -238, 2, 34, -222, 66, [(0.0, "#FFE38A"), (0.28, "#F2B84A"), (0.55, "#1B8E7A"), (1.0, "#0B3F6E")]))
        ell(ctx, 34, -222, 42, 58); set_rgba(ctx, "#062A3A", 0.75); ctx.set_line_width(4); ctx.stroke()
        grad_ell(ctx, 34, -222, 22, 32, rad_grad(28, -232, 1, 34, -222, 36, [(0.0, "#5A1F8A"), (0.55, "#1B3FA0"), (1.0, "#081A4A")]))
        grad_ell(ctx, 34, -222, 9, 14, rad_grad(31, -228, 1, 34, -222, 16, [(0.0, "#FFF7D0"), (1.0, "#F0A83A")]))
        ctx.restore()
    ctx.restore()


# ------------------------------------------------------------------ Sudarshana chakra
def draw_chakra(ctx, cx, cy, r, t, col=GOLD, a=1.0, glow_a=0.5):
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(t * 0.9)
    if glow_a > 0:
        stage_halo(ctx, 0, 0, r * 1.25, t, "#FFE08A", "#FF8A3A", glow_a)
    # blades
    n = 16
    for i in range(n):
        ang = i * TAU / n
        ctx.save(); ctx.rotate(ang)
        ctx.new_path(); ctx.move_to(0, -r * 0.72); ctx.curve_to(r * 0.10, -r * 0.92, r * 0.16, -r * 1.10, 0, -r * 1.28)
        ctx.curve_to(-r * 0.16, -r * 1.10, -r * 0.10, -r * 0.92, 0, -r * 0.72); ctx.close_path()
        fill_grad(ctx, lin_grad(0, -r * 1.28, 0, -r * 0.72, [(0.0, "#FFF6C8", a), (0.45, col, a), (1.0, "#A86A14", a)]), keep=True)
        set_rgba(ctx, "#5A3408", 0.8 * a); ctx.set_line_width(3.2); ctx.stroke()
        ctx.restore()
    # rings
    for rr, lw in ((r * 0.74, 16), (r * 0.52, 8), (r * 0.30, 6)):
        ctx.new_path(); ctx.arc(0, 0, rr, 0, TAU); set_rgba(ctx, "#5A3408", 0.6 * a); ctx.set_line_width(lw + 5); ctx.stroke()
        ctx.new_path(); ctx.arc(0, 0, rr, 0, TAU); set_rgba(ctx, col, a); ctx.set_line_width(lw); ctx.stroke()
    # inner spokes
    for i in range(8):
        ang = i * TAU / 8
        ctx.new_path(); ctx.move_to(math.cos(ang) * r * 0.3, math.sin(ang) * r * 0.3); ctx.line_to(math.cos(ang) * r * 0.74, math.sin(ang) * r * 0.74)
        set_rgba(ctx, "#FFE08A", 0.85 * a); ctx.set_line_width(6); ctx.stroke()
    grad_ell(ctx, 0, 0, r * 0.26, r * 0.26, rad_grad(-r * 0.08, -r * 0.08, 2, 0, 0, r * 0.3, [(0.0, "#FFF8D0"), (0.5, col), (1.0, "#8A4E10")]))
    ctx.new_path(); ctx.arc(0, 0, r * 0.26, 0, TAU); set_rgba(ctx, "#5A3408", 0.8 * a); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


# ------------------------------------------------------------------ heart-lotus with inner light
def draw_heart_lotus(ctx, cx, cy, s, t, u=1.0, glow_a=0.8, show_beam=True):
    if u <= 0.01:
        return
    e = ease_out(clamp(u), 3)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    pulse_k = 1.0 + 0.045 * math.sin(t * 2.8)
    if glow_a > 0:
        stage_halo(ctx, 0, -10, 220 * pulse_k, t, "#FFE08A", "#FF6B8B", glow_a)
        # expanding rings
        for i in range(3):
            rr = 160 + ((t * 55 + i * 95) % 285)
            aa = max(0.0, 1.0 - (rr - 160) / 285.0) * 0.32 * e
            ctx.new_path(); ctx.arc(0, -10, rr, 0, TAU); set_rgba(ctx, "#FFE08A", aa); ctx.set_line_width(4.5); ctx.stroke()
    if show_beam:
        ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
        poly(ctx, [(-46, -40), (46, -40), (120, -430), (-120, -430)])
        ctx.set_source(lin_grad(0, -40, 0, -430, [(0.0, "#FFF2B0", 0.42 * e), (0.55, "#FFD27A", 0.14 * e), (1.0, "#FFD27A", 0.0)]))
        ctx.fill(); ctx.restore()
    ctx.scale(pulse_k, pulse_k)
    # heart silhouette
    ctx.new_path()
    ctx.move_to(0, 138)
    ctx.curve_to(-40, 96, -158, 20, -158, -64)
    ctx.curve_to(-158, -136, -84, -160, -38, -124)
    ctx.curve_to(-16, -106, -4, -84, 0, -64)
    ctx.curve_to(4, -84, 16, -106, 38, -124)
    ctx.curve_to(84, -160, 158, -136, 158, -64)
    ctx.curve_to(158, 20, 40, 96, 0, 138)
    ctx.close_path()
    ctx.set_source(lin_grad(0, -150, 0, 140, [(0.0, "#FF7E9E", 0.98), (0.45, "#C92C5A", 0.98), (1.0, "#7A1238", 0.98)]))
    ctx.fill_preserve()
    set_rgba(ctx, "#3A0818", 0.75); ctx.set_line_width(10); ctx.stroke_preserve()
    set_rgba(ctx, GOLD, 1.0); ctx.set_line_width(5.5); ctx.stroke()
    # inner glow inside heart
    grad_ell(ctx, 0, -24, 96, 84, rad_grad(0, -34, 4, 0, -24, 104, [(0.0, "#FFF6C8", 0.85 * e), (0.5, "#FFD27A", 0.32 * e), (1.0, "#FFD27A", 0.0)]))
    # blooming lotus inside
    for ring, (n, L, Wd, off) in enumerate(((8, 82, 34, 0.0), (6, 56, 28, 0.25))):
        for i in range(n):
            ctx.save(); ctx.translate(0, 4); ctx.rotate(i * TAU / n + off + 0.06 * math.sin(t * 1.2 + ring))
            b = clamp((u - 0.15 - ring * 0.12) / 0.7) * (0.92 + 0.08 * math.sin(t * 2.4 + i))
            LL = L * max(0.15, b); WW = Wd * max(0.15, b)
            ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(WW, -LL * 0.35, WW * 0.7, -LL * 0.8, 0, -LL)
            ctx.curve_to(-WW * 0.7, -LL * 0.8, -WW, -LL * 0.35, 0, 0); ctx.close_path()
            ctx.set_source(lin_grad(0, 0, 0, -LL, [(0.0, "#FFF6D8"), (0.55, "#FFE08A"), (1.0, "#FF9A7A")]))
            ctx.fill_preserve(); set_rgba(ctx, "#FFFBEA", 0.75); ctx.set_line_width(2.6); ctx.stroke()
            ctx.restore()
    grad_ell(ctx, 0, 2, 28, 20, rad_grad(-8, -4, 1, 0, 2, 32, [(0.0, "#FFFFFF"), (0.5, "#FFE08A"), (1.0, "#E88A2A")]))
    # sparkles
    sparkles(ctx, 0, -20, 150, t, 10, "#FFF4C8", seed=4, a=0.85 * e)
    ctx.restore()


# ------------------------------------------------------------------ secluded grove: hut, tree, moon, diya
def draw_grove(ctx, cx, cy, s, t, moon_rise=1.0, diya_glow=1.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    # moon
    my = 10 - 46 * ease_out(clamp(moon_rise))
    stage_halo(ctx, 140, my, 150, t, "#FFF2C0", "#FFD27A", 0.38)
    grad_ell(ctx, 140, my, 74, 74, rad_grad(118, my - 24, 4, 140, my, 82, [(0.0, "#FFFFFF"), (0.55, "#FFF2C8"), (1.0, "#F2D28A")]))
    for ox, oy, rr in ((-22, -18, 12), (20, 10, 17), (-8, 24, 8)):
        ell(ctx, 140 + ox, my + oy, rr, rr); fill(ctx, "#E2C078", 0.30)
    # stars around
    for i in range(10):
        _star4(ctx, -250 + hash1(i, 71) * 620, -220 + hash1(i, 72) * 260, 5 + 5 * hash1(i, 73), "#FFF4D0", 0.45 + 0.35 * math.sin(t * 1.8 + i))
    # ground mound
    blob(ctx, [(-360, 150), (-230, 100), (-60, 122), (120, 96), (300, 124), (380, 160), (380, 240), (-360, 240)], n=7)
    fill_grad(ctx, lin_grad(0, 90, 0, 240, [(0.0, "#1E6A44"), (0.55, "#0F442E"), (1.0, "#062218")]))
    # river strip in front
    ctx.new_path(); ctx.move_to(-380, 196); ctx.curve_to(-180, 168, 120, 214, 380, 182); ctx.line_to(380, 250); ctx.line_to(-380, 250); ctx.close_path()
    fill_grad(ctx, lin_grad(0, 170, 0, 250, [(0.0, "#2E6E8A", 0.85), (1.0, "#0A2A3A", 0.95)]))
    for i in range(5):
        yy = 200 + i * 9; xx = -220 + i * 86
        ctx.new_path(); ctx.move_to(xx, yy); ctx.line_to(xx + 100, yy + 1); set_rgba(ctx, "#BFE8F2", 0.22); ctx.set_line_width(3.5); ctx.stroke()
    # big banyan / kadamba tree
    tx, ty = -150, 118
    ctx.new_path(); ctx.move_to(tx - 22, ty); ctx.curve_to(tx - 14, ty - 60, tx - 26, ty - 130, tx - 8, ty - 190)
    ctx.line_to(tx + 18, ty - 190); ctx.curve_to(tx + 20, ty - 120, tx + 18, ty - 60, tx + 30, ty); ctx.close_path()
    fill_grad(ctx, lin_grad(tx - 30, ty - 190, tx + 30, ty, [(0.0, "#6A4426"), (0.5, "#3E2614"), (1.0, "#1E1008")]))
    for ox, oy, rx, ry in ((-86, -206, 100, 74), (36, -220, 108, 80), (-20, -280, 94, 66), (96, -178, 74, 56), (-132, -164, 66, 50)):
        sw = 5 * math.sin(t * 0.8 + ox * 0.03)
        grad_ell(ctx, tx + ox + sw, ty + oy, rx, ry, rad_grad(tx + ox - rx * 0.3, ty + oy - ry * 0.35, 4, tx + ox, ty + oy, max(rx, ry) * 1.1,
                                                            [(0.0, "#3FA85A"), (0.5, "#1F7A3E"), (1.0, "#0B3A22")]))
    # hanging golden blossoms / leaves
    for i in range(14):
        bx = tx - 120 + (i * 53) % 260; by = ty - 190 + (i * 37) % 90
        ell(ctx, bx + 4 * math.sin(t * 1.1 + i), by, 6, 9); fill(ctx, "#FFC94A" if i % 2 else "#FF8A5A", 0.85)
    # hut
    hx, hy = 150, 120
    ctx.rectangle(hx - 88, hy - 96, 176, 96); fill_grad(ctx, lin_grad(hx - 88, 0, hx + 88, 0, [(0.0, "#A86A3A"), (0.5, "#7A4A24"), (1.0, "#4A2A12")]))
    for i in range(5):
        ctx.new_path(); ctx.move_to(hx - 80 + i * 36, hy - 96); ctx.line_to(hx - 80 + i * 36, hy); set_rgba(ctx, "#3A1E0C", 0.35); ctx.set_line_width(2.6); ctx.stroke()
    # thatched roof
    poly(ctx, [(hx - 122, hy - 92), (hx - 70, hy - 156), (hx, hy - 182), (hx + 70, hy - 156), (hx + 122, hy - 92)])
    fill_grad(ctx, lin_grad(0, hy - 182, 0, hy - 90, [(0.0, "#F2C25A"), (0.5, "#C98A2E"), (1.0, "#7A4A14")]))
    for i in range(8):
        ctx.new_path(); ctx.move_to(hx - 106 + i * 28, hy - 98); ctx.line_to(hx - 60 + i * 16, hy - 170 + abs(i - 4) * 7)
        set_rgba(ctx, "#5A3208", 0.4); ctx.set_line_width(2.6); ctx.stroke()
    # arched doorway with warm glow
    ctx.new_path(); ctx.move_to(hx - 24, hy); ctx.line_to(hx - 24, hy - 54); ctx.curve_to(hx - 24, hy - 80, hx + 24, hy - 80, hx + 24, hy - 54); ctx.line_to(hx + 24, hy); ctx.close_path()
    fill_grad(ctx, lin_grad(0, hy - 80, 0, hy, [(0.0, "#FFF2B0", 0.95 * diya_glow), (1.0, "#F08A2A", 0.9 * diya_glow)]))
    if diya_glow > 0.05:
        ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.set_source(rad_grad(hx, hy - 44, 4, hx, hy - 44, 110, [(0.0, "#FFE08A", 0.42 * diya_glow), (1.0, "#FF8A2A", 0.0)]))
        ell(ctx, hx, hy - 44, 110, 110); ctx.fill(); ctx.restore()
    # small window
    rrect(ctx, hx + 40, hy - 64, 34, 30, 6); fill(ctx, "#FFD27A", 0.85 * diya_glow)
    ctx.new_path(); ctx.move_to(hx + 57, hy - 64); ctx.line_to(hx + 57, hy - 34); ctx.move_to(hx + 40, hy - 49); ctx.line_to(hx + 74, hy - 49)
    set_rgba(ctx, "#5A3208", 0.8); ctx.set_line_width(3); ctx.stroke()
    # diya in front-left
    draw_diya(ctx, -240, 150, 0.52, t, 0.65 * diya_glow)
    # grass tufts
    for i in range(16):
        gx = -340 + i * 45 + 12 * hash1(i, 88); gy = 142 + 26 * hash1(i, 89)
        for k in (-1, 0, 1):
            ctx.new_path(); ctx.move_to(gx, gy); ctx.line_to(gx + k * 8 + 2 * math.sin(t + i), gy - 22 - 6 * abs(k))
            set_rgba(ctx, "#2A8A50" if i % 2 else "#1C6A3E", 0.85); ctx.set_line_width(3.2); ctx.stroke()
    ctx.restore()


def draw_seated(ctx, cx, cy, s, t, col="#140C22", rim=GOLD, a=1.0, label=""):
    """Generic meditating seeker silhouette, back view."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    br = 1.0 + 0.018 * math.sin(t * 1.3)
    ctx.save(); ctx.scale(1.0, br)
    # aura rings behind
    for i, rr in enumerate((176, 206, 240)):
        ctx.new_path(); ctx.arc(0, -70, rr + 4 * math.sin(t * 0.8 + i), 0, TAU)
        set_rgba(ctx, rim, (0.30 - i * 0.07) * a); ctx.set_line_width(4); ctx.stroke()
    # crossed legs
    blob(ctx, [(-156, 88), (-120, 52), (-40, 42), (0, 54), (40, 42), (120, 52), (156, 88), (110, 116), (-110, 116)], n=7)
    fill(ctx, col, a)
    # torso
    ctx.new_path(); ctx.move_to(-72, 62); ctx.curve_to(-68, 10, -58, -34, -40, -62)
    ctx.line_to(40, -62); ctx.curve_to(58, -34, 68, 10, 72, 62); ctx.close_path(); fill(ctx, col, a)
    # arms resting on knees
    for sign in (-1, 1):
        ctx.new_path(); ctx.move_to(sign * 48, -44); ctx.curve_to(sign * 98, -8, sign * 118, 34, sign * 122, 72)
        set_rgba(ctx, col, a); ctx.set_line_width(34); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # head + topknot
    ell(ctx, 0, -98, 46, 52); fill(ctx, col, a)
    ell(ctx, 0, -146, 18, 20); fill(ctx, col, a)
    # rim light along left edge
    ctx.new_path(); ctx.move_to(-44, -126); ctx.curve_to(-52, -96, -48, -66, -34, -52)
    set_rgba(ctx, rim, 0.6 * a); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.new_path(); ctx.move_to(-66, 34); ctx.curve_to(-58, -6, -48, -34, -34, -56)
    set_rgba(ctx, rim, 0.42 * a); ctx.set_line_width(5); ctx.stroke()
    ctx.restore()
    ctx.restore()


# ------------------------------------------------------------------ mind / storm / wind
def draw_whirl_mind(ctx, cx, cy, s, t, chaos=1.0, calm=0.0):
    """Whirl of thoughts turning into a calm glowing mind."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    stage_halo(ctx, 0, 0, 250, t, "#FFE08A" if calm > 0.5 else "#FF9A6A", "#FF5E86", 0.42)
    # central mind orb (glowing brain/cloud-like lotus bud)
    orb_r = 104
    grad_ell(ctx, 0, -10, orb_r, orb_r * 0.92, rad_grad(-32, -48, 6, 0, -10, orb_r * 1.15,
                                                         [(0.0, "#FFF6D8" if calm > 0.5 else "#FFD1C8"), (0.45, "#FFC06A" if calm > 0.5 else "#FF7A8A"), (1.0, "#B03A5A")]))
    ell(ctx, 0, -10, orb_r, orb_r * 0.92); set_rgba(ctx, "#3A0A1A", 0.7); ctx.set_line_width(7); ctx.stroke()
    # calm lotus petals around orb or swirling thought lines
    if calm > 0.02:
        for i in range(10):
            ctx.save(); ctx.translate(0, -6); ctx.rotate(i * TAU / 10 + 0.1 * math.sin(t * 0.6))
            L = 150 * calm; Wd = 42 * calm
            ctx.new_path(); ctx.move_to(0, -84); ctx.curve_to(Wd, -L * 0.62, Wd * 0.6, -L * 0.9, 0, -L)
            ctx.curve_to(-Wd * 0.6, -L * 0.9, -Wd, -L * 0.62, 0, -84); ctx.close_path()
            set_rgba(ctx, "#FFD1DC" if i % 2 else "#FFE9A8", 0.72 * calm); ctx.fill_preserve()
            set_rgba(ctx, "#FFFFFF", 0.5 * calm); ctx.set_line_width(2.5); ctx.stroke()
            ctx.restore()
    if chaos > 0.02:
        # tangled thought ribbons
        for k in range(5):
            rr = 140 + k * 42
            ctx.save(); ctx.rotate(t * (0.35 + 0.18 * k) * (1 if k % 2 == 0 else -1))
            ctx.new_path()
            for i in range(80):
                ang = i * TAU / 80
                r2 = rr * (0.88 + 0.16 * math.sin(ang * 3 + k * 1.7 + t * 1.5)) * chaos
                x = math.cos(ang) * r2; y = math.sin(ang) * r2 * 0.78
                ctx.move_to(x, y) if i == 0 else ctx.line_to(x, y)
            set_rgba(ctx, ["#FFE08A", "#FF9A6A", "#6FE7DD", "#FFD1DC", "#A9B8FF"][k % 5], 0.55 * chaos)
            ctx.set_line_width(8 - k * 0.8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
            ctx.restore()
        # little thought bubbles with glyphs (zigzag, spiral, exclamation) orbiting
        for i in range(7):
            ang = i * TAU / 7 + t * (0.7 if chaos > 0.4 else 0.25)
            rr = 200 + 34 * math.sin(t * 1.4 + i * 1.3)
            bx = math.cos(ang) * rr; by = math.sin(ang) * rr * 0.72
            bs = 30 + 10 * math.sin(i * 2.2)
            grad_ell(ctx, bx, by, bs, bs, rad_grad(bx - bs * 0.3, by - bs * 0.35, 2, bx, by, bs * 1.2, [(0.0, "#FFFFFF", 0.95), (1.0, "#FFE0D0", 0.8)]))
            ell(ctx, bx, by, bs, bs); set_rgba(ctx, "#8A3A4A", 0.5); ctx.set_line_width(3); ctx.stroke()
            set_rgba(ctx, "#8A2A3A", 0.8); ctx.set_line_width(3.6)
            if i % 3 == 0:
                ctx.new_path(); ctx.move_to(bx - 11, by + 7); ctx.line_to(bx - 3, by - 9); ctx.line_to(bx + 4, by + 4); ctx.line_to(bx + 11, by - 8); ctx.stroke()
            elif i % 3 == 1:
                ctx.new_path(); ctx.arc(bx, by, 9, 0, TAU * 1.35); ctx.stroke()
            else:
                ctx.new_path(); ctx.move_to(bx, by - 12); ctx.line_to(bx, by + 3); ctx.stroke(); ell(ctx, bx, by + 11, 2.6, 2.6); ctx.fill()
    # calm check / sparkle
    if calm > 0.5:
        sparkles(ctx, 0, -10, 160, t, 12, "#FFF4C8", seed=8, a=0.85)
    ctx.restore()


def draw_storm_wind(ctx, cx, cy, s, t, calm=0.0, u=1.0):
    """Storm swirl bending a tree on the left; calm petals on the right when calm rises."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    stage_halo(ctx, 0, 0, 260, t, "#9AD8FF" if calm < 0.5 else "#FFE08A", "#5A6AE0" if calm < 0.5 else "#FF8A3A", 0.36)
    # storm cloud
    cloud_y = -140 + 20 * math.sin(t * 0.8) + 30 * calm
    cloud_col = "#3A3F6A" if calm < 0.5 else "#5A6A8A"
    for ox, oy, rr in ((-120, 10, 72), (-50, -26, 92), (40, -12, 86), (118, 16, 66), (0, 26, 78)):
        grad_ell(ctx, ox, cloud_y + oy, rr, rr * 0.78, rad_grad(ox - rr * 0.3, cloud_y + oy - rr * 0.35, 4, ox, cloud_y + oy, rr * 1.1,
                                                                 [(0.0, "#8A94C8" if calm < 0.5 else "#C8D2F0"), (0.5, cloud_col), (1.0, "#1E2040")]))
    # lightning bolts (fading as calm increases)
    if calm < 0.7:
        ba = (1 - calm / 0.7) * (0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * 9.0)))
        for bx, flip in ((-54, 1), (44, -1)):
            pts = [(bx, cloud_y + 52), (bx - 22 * flip, cloud_y + 102), (bx + 6 * flip, cloud_y + 102), (bx - 18 * flip, cloud_y + 162)]
            poly(ctx, pts, False); set_rgba(ctx, "#FFE36A", ba); ctx.set_line_width(11); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
            poly(ctx, pts, False); set_rgba(ctx, "#FFFFFF", ba * 0.7); ctx.set_line_width(4); ctx.stroke()
    # wind swirls
    for k in range(4):
        rr = 150 + k * 46
        ctx.save(); ctx.translate(0, 30); ctx.rotate(t * (0.9 - 0.55 * calm) * (1 if k % 2 == 0 else -1) + k)
        ctx.new_path()
        for i in range(70):
            ang = i * TAU / 70 * 0.86
            r2 = rr * (0.92 + 0.08 * math.sin(ang * 2 + k)) * (1.0 - 0.22 * calm)
            x = math.cos(ang) * r2; y = math.sin(ang) * r2 * 0.68
            ctx.move_to(x, y) if i == 0 else ctx.line_to(x, y)
        set_rgba(ctx, "#BFE6FF" if calm < 0.5 else "#FFE6A8", (0.62 - 0.10 * k) * (1 - 0.55 * calm)); ctx.set_line_width(10 - k * 1.4); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.restore()
    # small mind-butterfly tossed in the wind
    bx = 150 * math.cos(t * (1.2 - 0.7 * calm)); by = 50 + 34 * math.sin(t * 1.7) - 20 * calm
    ctx.save(); ctx.translate(bx, by); ctx.rotate(0.3 * math.sin(t * 2.1))
    for sign in (-1, 1):
        grad_ell(ctx, sign * 20, -8, 24, 20, rad_grad(sign * 20 - 6, -14, 2, sign * 20, -8, 26, [(0.0, "#FFF4C8"), (1.0, "#FF9AB0")]), rot=sign * 0.5)
        grad_ell(ctx, sign * 14, 14, 16, 14, rad_grad(sign * 14 - 4, 10, 1, sign * 14, 14, 18, [(0.0, "#FFE08A"), (1.0, "#FF7A9A")]), rot=-sign * 0.4)
    ell(ctx, 0, 2, 5, 18); fill(ctx, "#3A1A24")
    ctx.restore()
    # tree silhouette bent by wind on lower-left
    ctx.save(); ctx.translate(-230, 180); ctx.rotate(-0.22 * (1 - calm) + 0.03 * math.sin(t * 2.2) * (1 - calm))
    ctx.new_path(); ctx.move_to(-16, 60); ctx.curve_to(-10, 0, -12, -60, 6, -110); ctx.line_to(20, -108); ctx.curve_to(8, -58, 14, 0, 22, 60); ctx.close_path()
    fill_grad(ctx, lin_grad(-20, -110, 24, 60, [(0.0, "#6A4426"), (1.0, "#1E1008")]))
    for ox, oy, rr in ((-30, -130, 52), (34, -142, 54), (4, -184, 44)):
        grad_ell(ctx, ox + 8 * (1 - calm) * math.sin(t * 3 + ox), oy, rr, rr * 0.86, rad_grad(ox - 16, oy - 16, 2, ox, oy, rr * 1.1, [(0.0, "#3FA85A"), (1.0, "#0B3A22")]))
    ctx.restore()
    # calm blossoms drifting
    if calm > 0.05:
        for i in range(10):
            ang = i * 1.9 + t * 0.35
            rr = 120 + i * 13
            draw_petal(ctx, math.cos(ang) * rr, 70 + math.sin(ang * 1.3) * 90, 16 + 6 * (i % 3), ang + t * 0.5, _PETAL_COLS[i % 4], 0.85 * calm)
    ctx.restore()


# ------------------------------------------------------------------ enemy vs friend panels
def draw_friend_enemy(ctx, cx, cy, s, t, mode="enemy", u=1.0):
    if u <= 0.01:
        return
    e = ease_out(clamp(u), 3)
    ctx.save(); ctx.translate(cx, cy + (1 - e) * 24); ctx.scale(s, s)
    enemy = mode == "enemy"
    c1, c2, border = ("#3A0A18", "#1A0410", "#FF6B6B") if enemy else ("#063A2E", "#031A16", "#4CE0A8")
    accent = "#FF7A7A" if enemy else "#FFE08A"
    stage_halo(ctx, 0, 0, 250, t, "#FF6B6B" if enemy else "#8EF0B0", "#B03A5A" if enemy else "#FFB347", 0.36)
    # big central panel
    w, h = 640, 500
    drop_shadow(ctx, -w / 2, -h / 2, w, h, 34, 22, 0.5, 16)
    rrect(ctx, -w / 2, -h / 2, w, h, 34)
    fill_grad(ctx, lin_grad(0, -h / 2, 0, h / 2, [(0.0, c1, 0.96), (1.0, c2, 0.98)]), keep=True)
    set_rgba(ctx, border, 0.9); ctx.set_line_width(5.5); ctx.stroke()
    # inner ring / aura
    ctx.new_path(); ctx.arc(0, -26, 150, 0, TAU); set_rgba(ctx, accent, 0.22); ctx.set_line_width(4); ctx.set_dash([14, 12]); ctx.stroke(); ctx.set_dash([])
    if enemy:
        # jagged dark crown / thorn aura + broken chain links
        for i in range(14):
            ang = i * TAU / 14 + 0.08 * math.sin(t * 1.4 + i)
            r0, r1 = 164, 202 + 20 * math.sin(t * 2.0 + i * 1.3)
            poly(ctx, [(math.cos(ang - 0.11) * r0, -26 + math.sin(ang - 0.11) * r0), (math.cos(ang) * r1, -26 + math.sin(ang) * r1),
                       (math.cos(ang + 0.11) * r0, -26 + math.sin(ang + 0.11) * r0)])
            fill(ctx, "#FF6B6B", 0.68)
        # central jagged heart / storm orb
        grad_ell(ctx, 0, -30, 108, 108, rad_grad(-30, -64, 4, 0, -30, 124, [(0.0, "#FFB0B0"), (0.45, "#E23A4A"), (1.0, "#6A0A1E")]))
        # crack / frown
        set_rgba(ctx, "#2A0410", 0.85); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.move_to(-46, -56); ctx.line_to(-16, -38); ctx.move_to(46, -56); ctx.line_to(16, -38); ctx.stroke()
        ctx.new_path(); ctx.arc(0, 16, 44, math.pi + 0.25, TAU - 0.25); ctx.stroke()
        # broken chain
        for sign in (-1, 1):
            for k in range(3):
                ox = sign * (170 + k * 48); oy = 120 + (k % 2) * 18 - 14 * k
                ell(ctx, ox, oy, 26, 16); set_rgba(ctx, "#FFD1C8", 0.65); ctx.set_line_width(7); ctx.stroke()
        label = "ENEMY MIND"
        sub = "অনিয়ন্ত্রিত মন"
    else:
        # soft rays + petals + heart with smile
        for i in range(18):
            ang = i * TAU / 18 + t * 0.12
            r0, r1 = 170, 218 + 10 * math.sin(t * 1.5 + i)
            ctx.new_path(); ctx.move_to(math.cos(ang) * r0, -26 + math.sin(ang) * r0); ctx.line_to(math.cos(ang) * r1, -26 + math.sin(ang) * r1)
            set_rgba(ctx, "#FFE08A", 0.42); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        # heart shape
        ctx.save(); ctx.translate(0, -30); k = 1.0 + 0.035 * math.sin(t * 2.6); ctx.scale(k, k)
        ctx.new_path(); ctx.move_to(0, 112); ctx.curve_to(-34, 78, -128, 16, -128, -52); ctx.curve_to(-128, -110, -68, -130, -30, -100)
        ctx.curve_to(-12, -86, -4, -68, 0, -52); ctx.curve_to(4, -68, 12, -86, 30, -100); ctx.curve_to(68, -130, 128, -110, 128, -52)
        ctx.curve_to(128, 16, 34, 78, 0, 112); ctx.close_path()
        fill_grad(ctx, lin_grad(0, -120, 0, 115, [(0.0, "#FFF0A8"), (0.45, "#FFB347"), (1.0, "#E86A3A")]), keep=True)
        set_rgba(ctx, "#7A3A08", 0.75); ctx.set_line_width(9); ctx.stroke_preserve(); set_rgba(ctx, "#FFF6D8", 0.9); ctx.set_line_width(4.5); ctx.stroke()
        ctx.restore()
        # smile + closed happy eyes on the heart
        set_rgba(ctx, "#5A2208", 0.9); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for sign in (-1, 1):
            ctx.new_path(); ctx.arc(sign * 34, -38, 17, math.pi + 0.2, TAU - 0.2); ctx.stroke()
        ctx.new_path(); ctx.arc(0, -8, 34, 0.25, math.pi - 0.25); ctx.stroke()
        # little petals
        for i in range(8):
            ang = i * 0.9 + t * 0.4
            draw_petal(ctx, math.cos(ang) * 236, -26 + math.sin(ang) * 170, 17, ang, _PETAL_COLS[i % 4], 0.85)
        label = "FRIEND MIND"
        sub = "নিয়ন্ত্রিত মন"
    # bottom label pill
    surf, sw, sh = bt.text_surface(sub, max_w=420, size=38, font_path=bt.SANS_B, fg=rgba(CREAM, 255), shadow=0.0, max_lines=1, pad=4)
    rrect(ctx, -190, h / 2 - 74, 380, 62, 31); fill(ctx, "#12060E", 0.78, keep=True); set_rgba(ctx, border, 0.85); ctx.set_line_width(3.2); ctx.stroke()
    bt.blit(ctx, surf, 0, h / 2 - 44, anchor="c", alpha=0.98)
    ctx.restore()


# ------------------------------------------------------------------ balance scale (equal vision)
def draw_scale(ctx, cx, cy, s, t, u=1.0, tilt=0.0, left_kind="sun", right_kind="stone"):
    if u <= 0.01:
        return
    e = ease_out(clamp(u), 3)
    ctx.save(); ctx.translate(cx, cy + (1 - e) * 22); ctx.scale(s, s)
    stage_halo(ctx, 0, 0, 260, t, "#FFE08A", "#FF9A5A", 0.42)
    # base + pillar
    poly(ctx, [(-170, 230), (170, 230), (130, 198), (-130, 198)]); fill_grad(ctx, lin_grad(0, 198, 0, 230, [(0.0, "#F6D06A"), (0.5, "#C98A2E"), (1.0, "#6A3E08")]))
    rrect(ctx, -18, -150, 36, 352, 14); fill_grad(ctx, lin_grad(-18, 0, 18, 0, [(0.0, "#FFF0A8"), (0.4, "#E0AE44"), (0.8, "#A86A1E"), (1.0, "#5A3408")]))
    grad_ell(ctx, 0, 204, 42, 22, rad_grad(-10, 196, 2, 0, 204, 46, [(0.0, "#FFF0A8"), (0.5, "#D4A23A"), (1.0, "#7A4A0A")]))
    # beam tilt: slight oscillation settling to level
    ang = tilt + 0.10 * math.sin(t * 1.5) * (1 - 0.65 * e) - 0.05 * math.sin(t * 0.9) * 0.2
    ctx.save(); ctx.translate(0, -140); ctx.rotate(ang)
    rrect(ctx, -250, -15, 500, 30, 15); fill_grad(ctx, lin_grad(0, -15, 0, 15, [(0.0, "#FFF4B8"), (0.45, "#F2C24E"), (1.0, "#8A5A14")]))
    rrect(ctx, -250, -15, 500, 30, 15); set_rgba(ctx, "#5A3408", 0.8); ctx.set_line_width(4); ctx.stroke()
    grad_ell(ctx, 0, 0, 26, 26, rad_grad(-8, -8, 1, 0, 0, 30, [(0.0, "#FFFBE0"), (0.5, "#F2C24E"), (1.0, "#8A5A14")]))
    ctx.restore()
    # pans hang from beam ends (counter-rotate to stay level)
    beam_y = -140
    for sign, kind in ((-1, left_kind), (1, right_kind)):
        px = sign * 232 * math.cos(math.radians(ang * 57.3))
        py = beam_y + sign * 232 * math.sin(ang) + 150
        # chains
        for off in (-52, 0, 52):
            ctx.new_path(); ctx.move_to(sign * 232 * math.cos(ang), beam_y + sign * 232 * math.sin(ang)); ctx.line_to(px + off, py - 14)
            set_rgba(ctx, "#FFE08A", 0.75); ctx.set_line_width(4); ctx.stroke()
        # pan bowl
        ctx.new_path(); ctx.move_to(px - 98, py - 12); ctx.curve_to(px - 86, py + 58, px + 86, py + 58, px + 98, py - 12); ctx.close_path()
        fill_grad(ctx, lin_grad(px - 98, py - 12, px + 98, py + 50, [(0.0, "#FFF4B8"), (0.45, "#E8B64A"), (1.0, "#7A4A0A")]))
        ctx.new_path(); ctx.move_to(px - 98, py - 12); ctx.curve_to(px - 86, py + 58, px + 86, py + 58, px + 98, py - 12)
        set_rgba(ctx, "#5A3408", 0.8); ctx.set_line_width(5); ctx.stroke()
        # items on pan
        iy = py - 18
        if kind == "sun":
            grad_ell(ctx, px, iy - 34, 44, 44, rad_grad(px - 14, iy - 48, 2, px, iy - 34, 50, [(0.0, "#FFFBE0"), (0.45, "#FFD05A"), (1.0, "#E07A1A")]))
            for i in range(12):
                aa = i * TAU / 12 + t * 0.25
                ctx.new_path(); ctx.move_to(px + math.cos(aa) * 54, iy - 34 + math.sin(aa) * 54); ctx.line_to(px + math.cos(aa) * 72, iy - 34 + math.sin(aa) * 72)
                set_rgba(ctx, "#FFE08A", 0.9); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        elif kind == "stone":
            blob(ctx, [(px - 56, iy - 2), (px - 42, iy - 58), (px - 6, iy - 86), (px + 38, iy - 62), (px + 58, iy - 12), (px + 20, iy + 8), (px - 26, iy + 8)], n=5)
            fill_grad(ctx, lin_grad(px - 50, iy - 80, px + 50, iy + 6, [(0.0, "#D8DEE8"), (0.45, "#8A96A8"), (1.0, "#3E4656")]), keep=True)
            set_rgba(ctx, "#2A303A", 0.7); ctx.set_line_width(4); ctx.stroke()
            ctx.new_path(); ctx.move_to(px - 14, iy - 66); ctx.line_to(px + 4, iy - 34); ctx.line_to(px - 10, iy - 10)
            set_rgba(ctx, "#F2F6FF", 0.5); ctx.set_line_width(3.5); ctx.stroke()
        elif kind == "gold":
            for k in range(4):
                grad_ell(ctx, px + (k - 1.5) * 8, iy - 10 - k * 14, 44, 18, rad_grad(px - 14, iy - 18 - k * 14, 1, px, iy - 10 - k * 14, 48, [(0.0, "#FFFBD0"), (0.5, "#FFD05A"), (1.0, "#A86A14")]))
                ell(ctx, px + (k - 1.5) * 8, iy - 10 - k * 14, 44, 18); set_rgba(ctx, "#6A3E08", 0.7); ctx.set_line_width(3.2); ctx.stroke()
        elif kind == "mud":
            blob(ctx, [(px - 62, iy), (px - 40, iy - 44), (px, iy - 64), (px + 42, iy - 44), (px + 64, iy), (px + 24, iy + 14), (px - 28, iy + 14)], n=5)
            fill_grad(ctx, lin_grad(px - 50, iy - 60, px + 50, iy + 10, [(0.0, "#B07A4A"), (0.5, "#7A4A24"), (1.0, "#3A2210")]), keep=True)
            set_rgba(ctx, "#2A1608", 0.7); ctx.set_line_width(4); ctx.stroke()
        elif kind == "cloud":
            for ox, oy, rr in ((-34, iy - 22, 28), (0, iy - 38, 34), (34, iy - 22, 28), (0, iy - 12, 30)):
                grad_ell(ctx, px + ox, iy + oy, rr, rr * 0.86, rad_grad(px + ox - 8, iy + oy - 8, 1, px + ox, iy + oy, rr * 1.1, [(0.0, "#FFFFFF"), (0.55, "#C8D2F0"), (1.0, "#6A78A8")]))
            for k in range(3):
                ctx.new_path(); ctx.move_to(px - 26 + k * 22, iy - 4); ctx.line_to(px - 32 + k * 22, iy + 20); set_rgba(ctx, "#9AD8FF", 0.85); ctx.set_line_width(5); ctx.stroke()
    # small sparkles
    sparkles(ctx, 0, 0, 260, t, 9, "#FFF4C8", seed=12, a=0.8)
    ctx.restore()


# ------------------------------------------------------------------ seed to tree across lives
def draw_seed_tree(ctx, cx, cy, s, t, u=1.0):
    if u <= 0.01:
        return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    stage_halo(ctx, 0, -20, 280, t, "#FFE08A", "#8EF0B0", 0.36)
    # winding path from bottom-left to top-right hill
    path_pts = spline_pts([(-300, 190), (-160, 130), (-40, 150), (80, 80), (190, 70), (270, -10), (330, -80)], 10)
    ctx.new_path(); ctx.move_to(*path_pts[0])
    for p in path_pts[1:]:
        ctx.line_to(*p)
    set_rgba(ctx, "#FFE08A", 0.35); ctx.set_line_width(46); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.new_path(); ctx.move_to(*path_pts[0])
    for p in path_pts[1:]:
        ctx.line_to(*p)
    set_rgba(ctx, "#FFF4C8", 0.75); ctx.set_line_width(8); ctx.set_dash([22, 20]); ctx.stroke(); ctx.set_dash([])
    # hill
    blob(ctx, [(-330, 160), (-160, 120), (20, 140), (190, 60), (340, 40), (340, 250), (-330, 250)], n=8)
    fill_grad(ctx, lin_grad(0, 40, 0, 250, [(0.0, "#2A8A50"), (0.55, "#125A36"), (1.0, "#062418")]))
    # 4 stages: seed, sprout, sapling, full tree
    stages = [(-250, 150), (-80, 140), (110, 120), (255, 100)]
    for i, (gx, gy) in enumerate(stages):
        e = ease_out(seg(u, 0.06 + i * 0.16, 0.48 + i * 0.16), 3)
        if e <= 0.01:
            continue
        ctx.save(); ctx.translate(gx, gy); ctx.scale(max(0.08, 0.55 + 0.45 * e), max(0.08, 0.55 + 0.45 * e))
        if i == 0:
            grad_ell(ctx, 0, -16, 24, 32, rad_grad(-8, -26, 1, 0, -16, 36, [(0.0, "#FFE0A8"), (0.5, "#B8742E"), (1.0, "#5A2E0C")]), rot=0.25)
            ctx.new_path(); ctx.move_to(8, -46); ctx.curve_to(22, -58, 26, -46, 12, -38); set_rgba(ctx, "#4CE0A8", 0.9); ctx.set_line_width(6); ctx.stroke()
        elif i == 1:
            ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(2, -36, -2, -62, 0, -92); set_rgba(ctx, "#4CE0A8", 0.95); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            for sign, yy, L in ((-1, -58, 46), (1, -80, 50)):
                ctx.save(); ctx.translate(0, yy); ctx.rotate(sign * 0.9)
                ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(L * 0.4, -24, L * 0.8, -18, L, 0); ctx.curve_to(L * 0.7, 18, L * 0.3, 16, 0, 0); ctx.close_path()
                fill_grad(ctx, lin_grad(0, -20, L, 16, [(0.0, "#8EF0B0"), (1.0, "#1F8A4A")])); ctx.restore()
        else:
            # trunk
            ctx.new_path(); ctx.move_to(-12, 0); ctx.curve_to(-8, -46, -10, -96, -4, -142); ctx.line_to(10, -142); ctx.curve_to(8, -94, 10, -44, 18, 0); ctx.close_path()
            fill_grad(ctx, lin_grad(-12, -140, 18, 0, [(0.0, "#9A6A3A"), (0.5, "#5A3618"), (1.0, "#2A1408")]))
            for ox, oy, rr in ((-44, -152, 50), (38, -164, 54), (-2, -206, 46), (72, -136, 36), (-78, -128, 34)):
                sw = 4 * math.sin(t * 1.1 + ox * 0.04 + i)
                grad_ell(ctx, ox + sw, oy, rr, rr * 0.86, rad_grad(ox - 14, oy - 14, 2, ox, oy, rr * 1.1, [(0.0, "#8EF0B0" if i == 3 else "#4CC47A"), (0.5, "#1F8A4A"), (1.0, "#0B4426")]))
            for k in range(6):
                fx = -54 + k * 24; fy = -166 + 24 * math.sin(k * 1.7 + i)
                grad_ell(ctx, fx, fy, 9, 9, rad_grad(fx - 3, fy - 3, 1, fx, fy, 11, [(0.0, "#FFFBD0"), (0.6, "#FFD05A"), (1.0, "#E07A1A")]))
            if i == 3:
                sparkles(ctx, 0, -170, 120, t, 8, "#FFF4C8", seed=21, a=0.85)
        ctx.restore()
    # rising petals / light dots along path
    for i in range(12):
        k = (t * 0.12 + i / 12.0) % 1.0
        px = -300 + k * 620; py = 160 - k * 230 + 22 * math.sin(k * 8 + i)
        _star4(ctx, px, py, 6 + 4 * math.sin(i * 2.1), "#FFF4C8", 0.35 + 0.45 * math.sin(k * math.pi))
    ctx.restore()


# ------------------------------------------------------------------ course / WhatsApp cards
def draw_whatsapp_icon(ctx, cx, cy, s, t, glow_a=0.5):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    if glow_a > 0:
        stage_halo(ctx, 0, 0, 110, t, "#8EF0B0", "#1FB67A", glow_a)
    # speech bubble
    ctx.new_path(); ctx.arc(0, 0, 76, 0, TAU); ctx.close_path()
    fill_grad(ctx, lin_grad(0, -76, 0, 76, [(0.0, "#5EF29A"), (0.5, "#1FC96A"), (1.0, "#0A6A36")]))
    ctx.new_path(); ctx.arc(0, 0, 76, 0, TAU); set_rgba(ctx, "#053A1E", 0.8); ctx.set_line_width(6); ctx.stroke()
    # phone handset
    ctx.save(); ctx.rotate(-0.72)
    rrect(ctx, -18, -42, 36, 84, 18); fill_grad(ctx, lin_grad(-18, 0, 18, 0, [(0.0, "#FFFFFF"), (0.5, "#D8F6E4"), (1.0, "#8EDDB0")]))
    rrect(ctx, -18, -42, 36, 84, 18); set_rgba(ctx, "#0A4A28", 0.75); ctx.set_line_width(4); ctx.stroke()
    rrect(ctx, -8, 26, 16, 5, 2.5); fill(ctx, "#0A4A28", 0.7)
    ctx.restore()
    ctx.restore()


def draw_course(ctx, cx, cy, s, t, u=1.0):
    if u <= 0.01:
        return
    e = ease_out(clamp(u), 3)
    ctx.save(); ctx.translate(cx, cy + (1 - e) * 22); ctx.scale(s, s)
    stage_halo(ctx, 0, 0, 280, t, "#FFE08A", "#FF9A4A", 0.42)
    # house outline + roof
    hw = 520
    rrect(ctx, -hw / 2, -120, hw, 320, 30); fill_grad(ctx, lin_grad(0, -120, 0, 200, [(0.0, "#FFF6DE", 0.96), (1.0, "#F0D8A8", 0.96)]))
    poly(ctx, [(-hw / 2 - 42, -116), (0, -232), (hw / 2 + 42, -116)]); fill_grad(ctx, lin_grad(0, -232, 0, -110, [(0.0, "#F58A2B"), (0.5, "#D45A1E"), (1.0, "#8A2A10")]))
    poly(ctx, [(-hw / 2 - 42, -116), (0, -232), (hw / 2 + 42, -116)], False); set_rgba(ctx, "#4A1408", 0.8); ctx.set_line_width(7); ctx.stroke()
    # little gita book inside house
    draw_gita_book(ctx, 0, 12, w=128, h=212, t=t, u=1.0, glow_a=0.35, bob=3.0, rot=-0.05)
    # certificate seal to the right
    grad_ell(ctx, 160, 60, 44, 44, rad_grad(146, 44, 2, 160, 60, 48, [(0.0, "#FFF4B8"), (0.5, "#F2C24E"), (1.0, "#8A5A14")]))
    for i in range(16):
        aa = i * TAU / 16 + t * 0.2
        ell(ctx, 160 + math.cos(aa) * 52, 60 + math.sin(aa) * 52, 9, 9); fill(ctx, "#F2C24E", 0.95)
    grad_ell(ctx, 160, 60, 34, 34, rad_grad(150, 50, 1, 160, 60, 36, [(0.0, "#FFFBE0"), (1.0, "#E8A83A")]))
    # check mark
    ctx.new_path(); ctx.move_to(146, 60); ctx.line_to(157, 72); ctx.line_to(176, 48); set_rgba(ctx, "#2A7A3A", 0.95); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    # ribbon tails
    for sign in (-1, 1):
        poly(ctx, [(160 + sign * 16, 98), (160 + sign * 34, 152), (160 + sign * 12, 136), (160 + sign * 2, 156), (160 + sign * 2, 100)])
        fill(ctx, "#D8382B", 0.95)
    # little home icon left
    ctx.save(); ctx.translate(-176, 42)
    poly(ctx, [(-42, 6), (0, -36), (42, 6), (42, 56), (-42, 56)]); fill_grad(ctx, lin_grad(0, -36, 0, 56, [(0.0, "#FFE08A"), (1.0, "#E89A2E")]), keep=True)
    set_rgba(ctx, "#5A3408", 0.8); ctx.set_line_width(5); ctx.stroke()
    rrect(ctx, -12, 22, 24, 34, 5); fill(ctx, "#5A3408", 0.85)
    ctx.restore()
    # floating petals around
    for i in range(10):
        ang = i * 0.95 + t * 0.3
        draw_petal(ctx, math.cos(ang) * 300, -20 + math.sin(ang) * 190, 15 + 5 * (i % 3), ang + t * 0.4, _PETAL_COLS[i % 4], 0.8)
    ctx.restore()


# ------------------------------------------------------------------ key point card
def draw_key_card(ctx, t, dur, kicker, title, accent="#F6D06A", x=42, y=1040, w=592, icon="◆"):
    """Animated frosted key-point card with shaped Bengali title."""
    u = seg(t, 0.06, 0.58)
    if u <= 0.001:
        return
    e = ease_out(clamp(u), 3)
    a = clamp(u * 1.8)
    surf, tw, th = bt.text_surface(title, max_w=w - 58, size=40, font_path=bt.SANS_B, fg=rgba(CREAM, 255),
                                   align="center", max_lines=4, shadow=0.45, line_spacing=1.3, pad=6)
    card_h = 54 + th + 16
    yy = y + (1 - e) * 26
    ctx.save(); ctx.push_group()
    drop_shadow(ctx, x, yy, w, card_h, 26, 18, 0.42, 10)
    rrect(ctx, x, yy, w, card_h, 26)
    fill_grad(ctx, lin_grad(x, yy, x + w, yy + card_h, [(0.0, "#1E0A26", 0.975), (0.55, "#2C0E2A", 0.975), (1.0, "#3A1220", 0.975)]), keep=True)
    set_rgba(ctx, "#12050E", 0.6); ctx.set_line_width(7); ctx.stroke_preserve()
    set_rgba(ctx, accent, 0.92); ctx.set_line_width(3.2); ctx.stroke()
    # accent bar + corner notches
    rrect(ctx, x + 14, yy + 16, 8, card_h - 32, 4); fill(ctx, accent, 0.95)
    for cy in (yy + 16, yy + card_h - 16):
        ctx.new_path(); ctx.move_to(x + w - 44, cy); ctx.line_to(x + w - 28, cy); set_rgba(ctx, accent, 0.55); ctx.set_line_width(2.6); ctx.stroke()
    # vector diamond icon + kicker in Cairo Latin
    poly(ctx, [(x + 40, yy + 21), (x + 48, yy + 30), (x + 40, yy + 39), (x + 32, yy + 30)])
    fill(ctx, accent, 0.95)
    text(ctx, kicker.upper(), x + 58, yy + 38, 23, accent, "cond", bold=True, track=0.14, max_w=w - 104)
    # divider
    ctx.new_path(); ctx.move_to(x + 38, yy + 48); ctx.line_to(x + w - 38, yy + 48); set_rgba(ctx, accent, 0.25); ctx.set_line_width(2); ctx.stroke()
    bt.blit(ctx, surf, x + w / 2, yy + 54, anchor="tc", alpha=1.0)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()
