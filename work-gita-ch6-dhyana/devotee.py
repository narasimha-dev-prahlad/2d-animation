"""3D-shaded Vaishnava devotee narrator drawn in pure PyCairo vectors.

Origin = head centre. Local units match 1080x1920 logical pixels at s=1.
Rendered with layered gradients, occlusion shadows and rim light so the flat
vector shapes read as a soft 3D clay character. Tilak (Urdhva Pundra) on the
forehead, shikha, tulsi kanthi mala, saffron/cream kurta, lip-synced mouth.
"""
import math
import cairo
from techcm.core import clamp, lerp, smooth, seg, TAU, ell, rrect, poly, spline_pts, blob, lin, rad, src

SKIN_STOPS = [(0.0, "#FFF0DC"), (0.28, "#FFD9B8"), (0.62, "#F2BB91"), (0.86, "#DC9B70"), (1.0, "#BE7B54")]
SKIN_SHADE = [(0.0, "#F7C7A0"), (0.55, "#DD9E75"), (1.0, "#B6724E")]
CREAM_STOPS = [(0.0, "#FFF8E6"), (0.35, "#F8E9C9"), (0.72, "#EAD3A6"), (1.0, "#C9A875")]
SAFFRON_STOPS = [(0.0, "#FFB04A"), (0.35, "#F58A2B"), (0.72, "#E06A18"), (1.0, "#A94A0C")]
GOLD_STOPS = [(0.0, "#FFF0A8"), (0.35, "#F4CE63"), (0.7, "#D4A23A"), (1.0, "#8F641A")]
HAIR_STOPS = [(0.0, "#4A3427"), (0.35, "#2A1B13"), (0.75, "#150D09"), (1.0, "#080504")]


def _rgba(c, a=1.0):
    c = c.lstrip("#")
    return (int(c[0:2], 16) / 255.0, int(c[2:4], 16) / 255.0, int(c[4:6], 16) / 255.0, a)


def _lin(x0, y0, x1, y1, stops, a=1.0):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for item in stops:
        p, c = item[0], item[1]
        al = item[2] if len(item) > 2 else 1.0
        r, gg, b, _ = _rgba(c)
        g.add_color_stop_rgba(p, r, gg, b, a * al)
    return g


def _rad(fx, fy, r0, cx, cy, r1, stops, a=1.0):
    g = cairo.RadialGradient(fx, fy, r0, cx, cy, r1)
    for item in stops:
        p, c = item[0], item[1]
        al = item[2] if len(item) > 2 else 1.0
        r, gg, b, _ = _rgba(c)
        g.add_color_stop_rgba(p, r, gg, b, a * al)
    return g


def _fill_grad(ctx, grad, keep=False):
    ctx.set_source(grad)
    ctx.fill_preserve() if keep else ctx.fill()


def _stroke_path(ctx, col, lw, a=1.0, cap="round"):
    r, g, b, _ = _rgba(col)
    ctx.set_source_rgba(r, g, b, a)
    ctx.set_line_width(lw)
    ctx.set_line_cap({"round": cairo.LINE_CAP_ROUND, "butt": cairo.LINE_CAP_BUTT}[cap])
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()


def _ell_grad(ctx, cx, cy, rx, ry, grad, rot=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    if rot:
        ctx.rotate(rot)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _fill_grad(ctx, grad)


def _rrect_grad(ctx, x, y, w, h, r, grad):
    rrect(ctx, x, y, w, h, r)
    _fill_grad(ctx, grad)


def _bez(p0, p1, p2, u):
    v = 1 - u
    return (v * v * p0[0] + 2 * v * u * p1[0] + u * u * p2[0],
            v * v * p0[1] + 2 * v * u * p1[1] + u * u * p2[1])


def _sleeve(ctx, pts, width, stops):
    """Thick rounded sleeve with a soft outer shadow, gradient body and edge highlight."""
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for col, lw, al in (("#5A2A08", width + 12, 0.42), (None, width, 1.0)):
        ctx.new_path()
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        if col is None:
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            ctx.set_source(_lin(min(xs) - width / 2, min(ys), max(xs) + width / 2, max(ys), stops))
            ctx.set_line_width(lw)
            ctx.stroke()
        else:
            _stroke_path(ctx, col, lw, al)
    # soft highlight along the upper/left edge
    ctx.new_path()
    ctx.move_to(pts[0][0] - width * 0.16, pts[0][1] - width * 0.12)
    for p in pts[1:]:
        ctx.line_to(p[0] - width * 0.16, p[1] - width * 0.12)
    _stroke_path(ctx, "#FFD58A", width * 0.16, 0.38)


def _torso(ctx, t):
    """Cream kurta with saffron side panels, gold V-neck and buttons."""
    body = [(-196, 206), (-230, 300), (-244, 470), (-252, 780), (252, 780), (244, 470), (230, 300), (196, 206), (92, 172), (0, 162), (-92, 172)]
    ctx.save()
    blob(ctx, body, n=6)
    ctx.clip()
    # base cream volume, lit from upper-left
    ctx.set_source(_lin(-250, 180, 260, 720, CREAM_STOPS))
    ctx.rectangle(-280, 150, 560, 660)
    ctx.fill()
    # saffron side panels
    for sign in (-1, 1):
        ctx.new_path()
        ctx.move_to(sign * 232, 185)
        ctx.curve_to(sign * 188, 290, sign * 170, 520, sign * 176, 790)
        ctx.line_to(sign * 300, 790)
        ctx.line_to(sign * 300, 185)
        ctx.close_path()
        ctx.set_source(_lin(sign * 180, 200, sign * 270, 720, SAFFRON_STOPS))
        ctx.fill()
        # panel inner gold piping
        ctx.new_path()
        ctx.move_to(sign * 228, 188)
        ctx.curve_to(sign * 185, 292, sign * 168, 520, sign * 174, 790)
        _stroke_path(ctx, "#FFE08A", 5, 0.9)
        ctx.new_path()
        ctx.move_to(sign * 241, 190)
        ctx.curve_to(sign * 198, 294, sign * 182, 520, sign * 188, 790)
        _stroke_path(ctx, "#8E3E08", 4, 0.45)
    # central placket and folds
    ctx.new_path(); ctx.move_to(0, 300); ctx.line_to(0, 790)
    _stroke_path(ctx, "#C9A875", 4, 0.55)
    for sign in (-1, 1):
        for k in (0.38, 0.62):
            ctx.new_path()
            ctx.move_to(sign * (60 + 50 * k), 420 + 80 * k)
            ctx.curve_to(sign * (40 + 40 * k), 540 + 60 * k, sign * (52 + 40 * k), 660, sign * (36 + 44 * k), 790)
            _stroke_path(ctx, "#B8945F", 3.2, 0.30)
    # bottom occlusion shadow
    ctx.set_source(_lin(0, 560, 0, 800, [(0, "#4A2B0C", 0.0), (1, "#4A2B0C", 0.38)]))
    ctx.rectangle(-280, 540, 560, 270); ctx.fill()
    ctx.restore()

    # shoulder rim light
    ctx.new_path()
    ctx.move_to(-196, 212); ctx.curve_to(-150, 178, -86, 164, -20, 160)
    _stroke_path(ctx, "#FFF4D8", 8, 0.55)
    ctx.new_path()
    ctx.move_to(20, 160); ctx.curve_to(90, 166, 154, 180, 198, 214)
    _stroke_path(ctx, "#FFD27A", 6, 0.42)

    # V-neck opening (skin + shadow) and gold trim
    ctx.new_path()
    ctx.move_to(-78, 196); ctx.curve_to(-40, 246, -18, 286, 0, 318)
    ctx.curve_to(18, 286, 40, 246, 78, 196); ctx.close_path()
    ctx.set_source(_lin(0, 190, 0, 325, [(0, "#D18F66"), (0.55, "#F0B68C"), (1, "#F8CBA6")]))
    ctx.fill()
    ctx.new_path()
    ctx.move_to(-82, 194); ctx.curve_to(-42, 250, -18, 292, 0, 326)
    ctx.curve_to(18, 292, 42, 250, 82, 194)
    _stroke_path(ctx, "#7A3A0A", 13, 0.42)
    ctx.new_path()
    ctx.move_to(-82, 194); ctx.curve_to(-42, 250, -18, 292, 0, 326)
    ctx.curve_to(18, 292, 42, 250, 82, 194)
    _stroke_path(ctx, "#F6D06A", 8, 1.0)
    ctx.new_path()
    ctx.move_to(-82, 194); ctx.curve_to(-42, 250, -18, 292, 0, 326)
    ctx.curve_to(18, 292, 42, 250, 82, 194)
    _stroke_path(ctx, "#FFF4BE", 2.6, 0.85)

    # buttons
    for by in (368, 438, 508, 578):
        _ell_grad(ctx, 0, by, 10, 10, _rad(-3, by - 3, 1, 0, by, 12, [(0, "#FFF3B0"), (0.55, "#E3B34A"), (1, "#8C5F16")]))
        ctx.new_path(); ell(ctx, 0, by, 10, 10); _stroke_path(ctx, "#7B4A0B", 2.2, 0.6)


def _mala(ctx, t):
    """Two strands of tulsi kanthi mala with a golden centre bead."""
    for strand, (ctrl_y, n, r) in enumerate(((478, 23, 10.5), (512, 25, 10.0))):
        p0, p1, p2 = (-112, 212 + strand * 8), (0, ctrl_y), (112, 212 + strand * 8)
        for i in range(n):
            u = (i + 0.5) / n
            x, y = _bez(p0, p1, p2, u)
            x += 2.2 * math.sin(t * 1.4 + i * 0.7 + strand)
            y += 2.0 * math.cos(t * 1.1 + i * 0.5)
            rr = r * (1.0 if i not in (n // 2,) else 1.22)
            _ell_grad(ctx, x, y, rr + 2.2, rr + 2.2, _rad(x - rr * 0.5, y - rr * 0.55, 0.5, x, y, rr + 2.6,
                                                          [(0, "#C08A52"), (0.5, "#8A5526"), (1, "#3E2110")]))
            _ell_grad(ctx, x, y, rr, rr, _rad(x - rr * 0.42, y - rr * 0.45, 0.5, x, y, rr + 1.2,
                                              [(0, "#E3B47A"), (0.45, "#9A612D"), (1, "#4A2812")]))
            _ell_grad(ctx, x - rr * 0.3, y - rr * 0.35, rr * 0.34, rr * 0.28, _rad(0, 0, 0, 0, 0, rr * 0.5,
                                                                                    [(0, "#FFF0D0", 0.75), (1, "#FFF0D0", 0.0)]))
    # centre bead + gold cap + tassel
    cx, cy = 0, 474
    _ell_grad(ctx, cx, cy, 17, 17, _rad(cx - 6, cy - 7, 1, cx, cy, 20, [(0, "#FFE9A8"), (0.5, "#E8B34A"), (1, "#8A5A14")]))
    _ell_grad(ctx, cx - 5, cy - 6, 5, 4, _rad(0, 0, 0, 0, 0, 7, [(0, "#FFFFFF", 0.85), (1, "#FFFFFF", 0.0)]))
    rrect(ctx, cx - 11, cy - 26, 22, 12, 4); _fill_grad(ctx, _lin(cx - 11, cy - 26, cx + 11, cy - 14, GOLD_STOPS))
    ctx.new_path(); ctx.move_to(cx, cy + 18); ctx.curve_to(cx + 5, cy + 34, cx - 4, cy + 44, cx + 2, cy + 58)
    _stroke_path(ctx, "#E7B34B", 5, 0.95)
    ctx.new_path(); ctx.move_to(cx - 5, cy + 22); ctx.curve_to(cx - 7, cy + 36, cx - 2, cy + 46, cx - 4, cy + 56)
    _stroke_path(ctx, "#B7771C", 3, 0.8)


def _neck(ctx):
    _rrect_grad(ctx, -44, 118, 88, 98, 28, _lin(-44, 118, 44, 216, [(0, "#C98660"), (0.45, "#E6AA80"), (1, "#F8CBA6")]))
    # shadow under the chin
    ctx.save()
    rrect(ctx, -44, 118, 88, 98, 28); ctx.clip()
    ctx.set_source(_lin(0, 118, 0, 176, [(0, "#6E361E", 0.55), (0.65, "#8C4A2C", 0.16), (1, "#8C4A2C", 0.0)]))
    ctx.rectangle(-50, 112, 100, 74); ctx.fill()
    ctx.restore()


def _ear(ctx, sign):
    cx = sign * 126
    _ell_grad(ctx, cx, 16, 23, 37, _rad(cx - sign * 4, 4, 2, cx, 16, 44, [(0, "#FFE1C2"), (0.55, "#F0B68C"), (1, "#C27E58")]))
    ctx.new_path(); ell(ctx, cx + sign * 3, 18, 11, 22); _stroke_path(ctx, "#A96242", 4.2, 0.6)
    # gold earring stud
    _ell_grad(ctx, cx + sign * 2, 47, 8, 8, _rad(cx - 2, 42, 1, cx + sign * 2, 47, 10, [(0, "#FFF3B0"), (0.5, "#E3B34A"), (1, "#8C5F16")]))


def _head(ctx, t, mouth, blink, brow_raise=0.0):
    # head shape: slightly wider at cheeks, tapered chin
    ctx.save()
    ctx.new_path()
    ctx.move_to(-124, -28)
    ctx.curve_to(-132, -106, -74, -160, 0, -160)
    ctx.curve_to(74, -160, 132, -106, 124, -28)
    ctx.curve_to(128, 42, 104, 112, 54, 146)
    ctx.curve_to(30, 162, -30, 162, -54, 146)
    ctx.curve_to(-104, 112, -128, 42, -124, -28)
    ctx.close_path()
    ctx.clip()
    # base skin with top-left light
    ctx.set_source(_rad(-46, -56, 12, 0, 10, 208, SKIN_STOPS))
    ctx.rectangle(-150, -180, 300, 360); ctx.fill()
    # side/chin shading for roundness
    ctx.set_source(_lin(20, 40, 136, 130, [(0, "#B56A44", 0.0), (0.65, "#B56A44", 0.26), (1, "#8F4A2A", 0.42)]))
    ctx.rectangle(0, 0, 160, 180); ctx.fill()
    ctx.set_source(_rad(0, 160, 20, 0, 150, 110, [(0, "#8B4A2C", 0.32), (0.65, "#8B4A2C", 0.1), (1, "#8B4A2C", 0.0)]))
    ctx.rectangle(-150, 60, 300, 120); ctx.fill()
    # warm cheek blush
    for sign in (-1, 1):
        _ell_grad(ctx, sign * 74, 36, 34, 22, _rad(0, 0, 0, 0, 0, 38, [(0, "#F27D6B", 0.24), (1, "#F27D6B", 0.0)]))
    # forehead highlight
    _ell_grad(ctx, -34, -92, 52, 28, _rad(0, 0, 0, 0, 0, 56, [(0, "#FFF6E8", 0.34), (1, "#FFF6E8", 0.0)]))
    ctx.restore()

    # face outline + rim light
    ctx.new_path()
    ctx.move_to(-124, -28)
    ctx.curve_to(-132, -106, -74, -160, 0, -160)
    ctx.curve_to(74, -160, 132, -106, 124, -28)
    ctx.curve_to(128, 42, 104, 112, 54, 146)
    ctx.curve_to(30, 162, -30, 162, -54, 146)
    ctx.curve_to(-104, 112, -128, 42, -124, -28)
    ctx.close_path()
    _stroke_path(ctx, "#8A4A2C", 4.5, 0.45)
    # rim light on the lit side
    ctx.new_path()
    ctx.move_to(-118, -62); ctx.curve_to(-108, -120, -64, -154, -8, -158)
    _stroke_path(ctx, "#FFF7E6", 7, 0.5)
    ctx.new_path()
    ctx.move_to(-122, -12); ctx.curve_to(-124, 34, -110, 82, -80, 118)
    _stroke_path(ctx, "#FFE8C8", 4.5, 0.32)

    # hair cap
    ctx.save()
    ctx.new_path()
    ctx.move_to(-134, -26)
    ctx.curve_to(-146, -120, -86, -186, 0, -186)
    ctx.curve_to(86, -186, 146, -120, 134, -26)
    ctx.curve_to(132, -62, 118, -92, 96, -108)
    ctx.curve_to(64, -128, 34, -122, 8, -116)
    ctx.curve_to(-22, -108, -62, -128, -98, -108)
    ctx.curve_to(-118, -94, -132, -64, -134, -26)
    ctx.close_path()
    ctx.set_source(_lin(-130, -190, 130, -80, HAIR_STOPS))
    ctx.fill()
    ctx.clip()
    # hair sheen
    _ell_grad(ctx, -42, -152, 70, 24, _rad(0, 0, 0, 0, 0, 74, [(0, "#9A7356", 0.5), (1, "#9A7356", 0.0)]), rot=-0.32)
    _ell_grad(ctx, 56, -140, 32, 12, _rad(0, 0, 0, 0, 0, 36, [(0, "#8A654A", 0.35), (1, "#8A654A", 0.0)]), rot=0.4)
    ctx.restore()
    # hairline edge
    ctx.new_path()
    ctx.move_to(-132, -34); ctx.curve_to(-130, -66, -116, -94, -98, -108)
    ctx.curve_to(-62, -128, -22, -108, 8, -116)
    ctx.curve_to(34, -122, 64, -128, 96, -108)
    ctx.curve_to(118, -92, 132, -62, 132, -34)
    _stroke_path(ctx, "#100A07", 4, 0.75)
    # sideburns
    for sign in (-1, 1):
        ctx.new_path()
        ctx.move_to(sign * 122, -48); ctx.curve_to(sign * 128, -18, sign * 127, 2, sign * 122, 20)
        _stroke_path(ctx, "#1A110C", 12, 0.95)

    # shikha tuft
    ctx.save()
    ctx.translate(0, -182)
    ctx.rotate(0.04 * math.sin(t * 1.3))
    ctx.new_path()
    ctx.move_to(-26, 8); ctx.curve_to(-32, -26, -16, -54, 0, -66)
    ctx.curve_to(18, -52, 32, -24, 26, 8); ctx.close_path()
    ctx.set_source(_lin(-26, -60, 26, 10, HAIR_STOPS)); ctx.fill()
    ctx.new_path(); ctx.move_to(-14, -22); ctx.curve_to(-8, -40, 2, -52, 10, -58)
    _stroke_path(ctx, "#8A6248", 4, 0.5)
    # gold band
    rrect(ctx, -28, -8, 56, 14, 6); _fill_grad(ctx, _lin(-28, -8, 28, 6, GOLD_STOPS))
    ctx.new_path(); rrect(ctx, -28, -8, 56, 14, 6); _stroke_path(ctx, "#7C520E", 2.2, 0.6)
    ctx.restore()

    # tilak (Urdhva Pundra): two cream lines + red centre + red dot
    for sign in (-1, 1):
        x = sign * 14
        ctx.new_path(); ctx.move_to(x, -108); ctx.line_to(x, -38)
        _stroke_path(ctx, "#7E5A36", 14, 0.35)
        ctx.new_path(); ctx.move_to(x, -108); ctx.line_to(x, -38)
        _stroke_path(ctx, "#FFF6DA", 10.5, 1.0)
        ctx.new_path(); ctx.move_to(x - 1.5, -106); ctx.line_to(x - 1.5, -40)
        _stroke_path(ctx, "#FFFFFF", 2.4, 0.65)
    ctx.new_path(); ctx.move_to(0, -108); ctx.line_to(0, -40)
    _stroke_path(ctx, "#B3261E", 5.2, 1.0)
    _ell_grad(ctx, 0, -24, 6.2, 6.2, _rad(-1.5, -26, 0.4, 0, -24, 8, [(0, "#FF8A70"), (0.5, "#D8382B"), (1, "#8C160F")]))

    # eyebrows
    for sign in (-1, 1):
        bx = sign * 50
        by = -42 - 5 * brow_raise
        ctx.new_path()
        ctx.move_to(bx - 34, by + 6); ctx.curve_to(bx - 12, by - 4, bx + 16, by - 4, bx + 34, by + 5)
        _stroke_path(ctx, "#2B1911", 7.0, 0.95)
        ctx.new_path()
        ctx.move_to(bx - 30, by + 3); ctx.curve_to(bx - 10, by - 6, bx + 14, by - 6, bx + 30, by + 2)
        _stroke_path(ctx, "#5A3826", 2.2, 0.5)

    # eyes
    b = clamp(blink)
    for sign in (-1, 1):
        cx, cy = sign * 50, -4
        if b > 0.86:
            ctx.new_path()
            ctx.move_to(cx - 31, cy + 2); ctx.curve_to(cx - 14, cy + 13, cx + 14, cy + 13, cx + 31, cy + 2)
            _stroke_path(ctx, "#2A1710", 6.2, 0.95)
            ctx.new_path()
            ctx.move_to(cx - 24, cy + 10); ctx.curve_to(cx - 8, cy + 17, cx + 8, cy + 17, cx + 24, cy + 10)
            _stroke_path(ctx, "#8B4A2C", 2.6, 0.55)
            continue
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(1.0, max(0.10, 1.0 - 0.92 * b))
        # eye socket shadow
        _ell_grad(ctx, 0, -2, 39, 28, _rad(0, 0, 2, 0, 0, 36, [(0, "#7A3A22", 0.22), (1, "#7A3A22", 0.0)]))
        # sclera
        ctx.new_path()
        ctx.move_to(-31, 2); ctx.curve_to(-22, -18, 20, -20, 32, 0)
        ctx.curve_to(22, 18, -18, 20, -31, 2); ctx.close_path()
        ctx.save(); ctx.clip()
        ctx.set_source(_rad(-6, -8, 2, 0, 2, 34, [(0, "#FFFFFF"), (0.65, "#F6EFE6"), (1, "#CDB9A8")]))
        ctx.paint()
        # iris
        _ell_grad(ctx, 1.5, 0, 14, 14, _rad(-4, -5, 1, 1, 0, 16, [(0, "#D6954A"), (0.45, "#9A5A26"), (0.82, "#5A2F14"), (1, "#2E1609")]))
        _ell_grad(ctx, 1.5, 0, 7.2, 7.2, _rad(0, 0, 0, 1.5, 0, 8, [(0, "#160B06"), (1, "#000000")]))
        _ell_grad(ctx, -3.8, -5.2, 4.2, 4.2, _rad(0, 0, 0, 0, 0, 5, [(0, "#FFFFFF", 0.95), (1, "#FFFFFF", 0.0)]))
        _ell_grad(ctx, 5.2, 5.0, 2.4, 2.2, _rad(0, 0, 0, 0, 0, 3, [(0, "#FFE0B0", 0.65), (1, "#FFE0B0", 0.0)]))
        ctx.restore()
        # upper lid + lash line
        ctx.new_path()
        ctx.move_to(-33, 3); ctx.curve_to(-23, -20, 21, -22, 34, 0)
        _stroke_path(ctx, "#23120C", 6.4, 1.0)
        ctx.new_path()
        ctx.move_to(-33, 3); ctx.curve_to(-36, -2, -37, -8, -36, -12)
        _stroke_path(ctx, "#23120C", 3.6, 0.9)
        # lower lid
        ctx.new_path()
        ctx.move_to(-29, 5); ctx.curve_to(-16, 20, 18, 19, 32, 2)
        _stroke_path(ctx, "#8A4A2C", 2.4, 0.5)
        ctx.restore()

    # nose
    ctx.new_path()
    ctx.move_to(-13, 4); ctx.curve_to(-15, 20, -18, 32, -22, 40)
    ctx.curve_to(-12, 50, 12, 50, 22, 40)
    _stroke_path(ctx, "#B36A46", 4.6, 0.72)
    _ell_grad(ctx, -2, 32, 10, 18, _rad(0, 0, 0, 0, 0, 20, [(0, "#FFF3E2", 0.5), (1, "#FFF3E2", 0.0)]), rot=0.08)
    _ell_grad(ctx, 0, 42, 16, 10, _rad(-3, 39, 1, 0, 42, 18, [(0, "#FFD9B8", 0.8), (0.6, "#E0A47C", 0.25), (1, "#C07A54", 0.0)]))
    ctx.new_path(); ctx.move_to(-13, 43); ctx.curve_to(-7, 49, -3, 49, 0, 46)
    _stroke_path(ctx, "#8E4A2C", 3.0, 0.55)
    ctx.new_path(); ctx.move_to(13, 43); ctx.curve_to(7, 49, 3, 49, 0, 46)
    _stroke_path(ctx, "#8E4A2C", 3.0, 0.55)

    # mouth (lip-synced)
    m = clamp(mouth)
    mx, my = 0, 78
    if m < 0.07:
        ctx.new_path(); ctx.move_to(-40, my - 1); ctx.curve_to(-18, my + 11, 18, my + 11, 40, my - 1)
        _stroke_path(ctx, "#7E352A", 6.2, 0.95)
        ctx.new_path(); ctx.move_to(-24, my + 13); ctx.curve_to(-10, my + 20, 10, my + 20, 24, my + 13)
        _stroke_path(ctx, "#D4836E", 4.0, 0.55)
    else:
        ry = 3.0 + 23.0 * m
        # shadow under lower lip
        _ell_grad(ctx, 0, my + ry + 15, 32, 9, _rad(0, 0, 0, 0, 0, 34, [(0, "#8C4A2C", 0.3), (1, "#8C4A2C", 0.0)]))
        # cavity
        ctx.save()
        ctx.new_path(); ell(ctx, mx, my + 2, 33, ry + 2)
        ctx.set_source(_lin(0, my - ry, 0, my + ry + 6, [(0, "#2E0E0C"), (0.6, "#5A1D18"), (1, "#7A2A22")]))
        ctx.fill_preserve(); ctx.clip()
        # teeth
        rrect(ctx, -27, my - ry - 1, 54, max(3.0, 7.0 * m), 3.0)
        ctx.set_source(_lin(0, my - ry, 0, my - ry + 9, [(0, "#FFFDF6"), (1, "#E5D8C4")]))
        ctx.fill()
        # tongue
        if m > 0.35:
            _ell_grad(ctx, 0, my + ry * 0.55, 19, 9 * m, _rad(0, 0, 0, 0, 0, 20, [(0, "#E06A60"), (1, "#A53B35")]))
        ctx.restore()
        # upper lip
        ctx.new_path(); ctx.move_to(-37, my - 2); ctx.curve_to(-20, my - ry - 7, 20, my - ry - 7, 37, my - 2)
        _stroke_path(ctx, "#6E2A22", 6.2, 0.95)
        # lower lip
        ctx.new_path(); ctx.move_to(-33, my + 1); ctx.curve_to(-18, my + ry + 9, 18, my + ry + 9, 33, my + 1)
        _stroke_path(ctx, "#8A332A", 6.4, 0.95)
        ctx.new_path(); ctx.move_to(-16, my + ry + 7); ctx.curve_to(-7, my + ry + 11, 7, my + ry + 11, 16, my + ry + 7)
        _stroke_path(ctx, "#E09A88", 3.0, 0.55)
    # chin dimple / smile corners
    _ell_grad(ctx, 0, 124, 22, 10, _rad(0, 0, 0, 0, 0, 24, [(0, "#FFF0DC", 0.3), (1, "#FFF0DC", 0.0)]))


def _talk_arm(ctx, t, gesture=0.0, energy=0.0):
    """Raised explaining arm (viewer-left after flip=-1)."""
    sway = 0.055 * math.sin(t * 1.55) + 0.035 * gesture * math.sin(t * 3.2) + 0.05 * energy * math.sin(t * 5.1)
    ctx.save()
    ctx.translate(150, 250)
    ctx.rotate(sway)
    S = (0, 0); E = (108, 174); W = (176, -46)
    # sleeve with shadow + gradient
    _sleeve(ctx, [S, E, W], 78, SAFFRON_STOPS)
    # gold cuff near wrist
    dx, dy = W[0] - E[0], W[1] - E[1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    c0 = (W[0] - ux * 18, W[1] - uy * 18)
    ctx.new_path(); ctx.move_to(c0[0] - uy * 34, c0[1] + ux * 34); ctx.line_to(c0[0] + uy * 34, c0[1] - ux * 34)
    _stroke_path(ctx, "#7A3A08", 18, 0.55)
    ctx.new_path(); ctx.move_to(c0[0] - uy * 31, c0[1] + ux * 31); ctx.line_to(c0[0] + uy * 31, c0[1] - ux * 31)
    _stroke_path(ctx, "#F6D06A", 13, 1.0)
    ctx.new_path(); ctx.move_to(c0[0] - uy * 31, c0[1] + ux * 31); ctx.line_to(c0[0] + uy * 31, c0[1] - ux * 31)
    _stroke_path(ctx, "#FFF2B0", 3.5, 0.8)
    # open explaining palm, fingers gently fanned upward
    ctx.save()
    ctx.translate(W[0] + 8, W[1] - 32)
    ctx.rotate(-0.10 + 0.035 * math.sin(t * 2.2) + 0.03 * energy * math.sin(t * 4.6))
    # palm
    _ell_grad(ctx, 0, 2, 42, 48, _rad(-14, -14, 2, 0, 2, 56, SKIN_STOPS))
    ctx.new_path(); ell(ctx, 0, 2, 42, 48); _stroke_path(ctx, "#9A5A3A", 3.6, 0.55)
    # four fingers (pinky to index), slightly fanned
    for i, (fx, tipx, tipy, lw) in enumerate(((-29, -36, -62, 18), (-10, -14, -86, 20), (10, 12, -88, 20), (28, 34, -70, 18))):
        ctx.new_path(); ctx.move_to(fx, -28); ctx.line_to(tipx, tipy)
        _stroke_path(ctx, "#9A5A3A", lw + 6, 0.55)
        ctx.new_path(); ctx.move_to(fx, -28); ctx.line_to(tipx, tipy)
        ctx.set_source(_lin(fx - 12, tipy, fx + 12, -20, [(0, "#FFD9B8"), (0.55, "#F2BB91"), (1, "#D9986E")]))
        ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # thumb pointing outward
    ctx.new_path(); ctx.move_to(30, 14); ctx.line_to(64, -4)
    _stroke_path(ctx, "#9A5A3A", 27, 0.55)
    ctx.new_path(); ctx.move_to(30, 14); ctx.line_to(64, -4)
    ctx.set_source(_lin(26, -12, 66, 16, [(0, "#FFD9B8"), (0.6, "#F2BB91"), (1, "#D9986E")]))
    ctx.set_line_width(21); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # soft palm highlight and gentle crease
    _ell_grad(ctx, -10, -8, 24, 26, _rad(0, 0, 0, 0, 0, 28, [(0, "#FFF2E0", 0.45), (1, "#FFF2E0", 0.0)]))
    ctx.new_path(); ctx.move_to(-20, 12); ctx.curve_to(-4, 26, 14, 24, 26, 8)
    _stroke_path(ctx, "#B36A46", 2.8, 0.42)
    ctx.new_path(); ctx.move_to(-16, -2); ctx.curve_to(-4, 6, 10, 6, 22, -2)
    _stroke_path(ctx, "#B36A46", 2.4, 0.34)
    # gold bangle at wrist
    _ell_grad(ctx, -2, 44, 34, 10, _rad(-8, 40, 1, -2, 44, 36, [(0, "#FFF0A8"), (0.5, "#E8B64A"), (1, "#8C5F16")]))
    ctx.restore()
    ctx.restore()


def _namaste_arms(ctx, t):
    """Both hands folded at the chest in namaste."""
    sway = 0.02 * math.sin(t * 1.4)
    for sign in (-1, 1):
        ctx.save()
        ctx.translate(sign * 166, 252)
        ctx.rotate(sign * 0.02 + sign * sway)
        _sleeve(ctx, [(0, 0), (-sign * 78, 120), (-sign * 150, 138)], 74, SAFFRON_STOPS)
        # gold cuff
        ctx.new_path(); ctx.move_to(-sign * 116, 126); ctx.line_to(-sign * 156, 138)
        _stroke_path(ctx, "#7A3A08", 16, 0.5)
        ctx.new_path(); ctx.move_to(-sign * 116, 126); ctx.line_to(-sign * 156, 138)
        _stroke_path(ctx, "#F6D06A", 11, 1.0)
        ctx.restore()
    # folded palms
    ctx.save(); ctx.translate(0, 380); ctx.rotate(-0.03)
    for sign in (-1, 1):
        _ell_grad(ctx, sign * 11, 0, 24, 54, _rad(sign * 5, -18, 2, sign * 11, 0, 60, SKIN_STOPS), rot=sign * 0.22)
        ctx.new_path(); ell(ctx, sign * 11, 0, 24, 54); _stroke_path(ctx, "#9A5A3A", 3.2, 0.5)
    ctx.new_path(); ctx.move_to(0, -42); ctx.line_to(0, 42); _stroke_path(ctx, "#B36A46", 3.0, 0.5)
    _ell_grad(ctx, 0, -46, 13, 10, _rad(-4, -50, 1, 0, -46, 14, [(0, "#FFE6CC"), (1, "#E2A47A")]))
    ctx.restore()


def devotee(ctx, x, y, s=0.58, t=0.0, mouth=0.0, blink=0.0, flip=-1, gesture=0.0, pose="talk", energy=0.0, aura=True):
    """Draw the devotee narrator. (x,y) = head centre in logical screen coordinates."""
    ctx.save()
    ctx.translate(x, y + 5 * math.sin(t * 1.25))
    ctx.scale(s * flip, s)
    # soft aura behind for separation from backgrounds
    if aura:
        pulse = 0.82 + 0.18 * math.sin(t * 1.7)
        ctx.save(); ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.set_source(_rad(-10, 110, 40, 0, 160, 470, [(0, "#FFE08A", 0.26 * pulse), (0.45, "#FF9E4A", 0.12 * pulse), (1, "#FF9E4A", 0.0)]))
        ell(ctx, 0, 160, 480, 520); ctx.fill(); ctx.restore()
    # ground shadow glow
    _ell_grad(ctx, 0, 770, 250, 46, _rad(0, 0, 4, 0, 0, 250, [(0, "#1A0A04", 0.38), (0.65, "#1A0A04", 0.14), (1, "#1A0A04", 0.0)]))

    # back hair volume
    _ell_grad(ctx, 0, -44, 146, 150, _rad(-46, -100, 10, 0, -44, 170, [(0, "#3B281C"), (0.6, "#1A110C"), (1, "#0A0605")]))
    # resting arm behind torso
    ctx.save()
    ctx.translate(-176, 250)
    _sleeve(ctx, [(0, 0), (-34, 190), (-46, 350)], 76, SAFFRON_STOPS)
    _ell_grad(ctx, -48, 394, 36, 42, _rad(-60, 380, 2, -48, 394, 46, SKIN_STOPS))
    ctx.new_path(); ell(ctx, -48, 394, 36, 42); _stroke_path(ctx, "#9A5A3A", 3.4, 0.5)
    ctx.restore()

    _torso(ctx, t)
    _neck(ctx)
    _ear(ctx, -1)
    _ear(ctx, 1)
    _head(ctx, t, mouth, blink, brow_raise=0.5 * energy)
    _mala(ctx, t)

    if pose == "namaste":
        _namaste_arms(ctx, t)
    else:
        _talk_arm(ctx, t, gesture=gesture, energy=energy)
    ctx.restore()
