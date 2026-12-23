"""Pure flat 2D editorial vector illustration kit for Mithun 2027 (zero 3D objects, zero hazy glow).

Local helper module inside work-mithun-2027-2d only; zero edits to techcm engine files.
Crisp geometric strokes, flat two-tone shading, sacred mandala rings, and razor-sharp silhouettes.
"""
from math import cos, sin, pi
import cairo

TAU = 2.0 * pi


def _hex(c):
    c = c.lstrip("#")
    return (int(c[0:2], 16) / 255.0, int(c[2:4], 16) / 255.0, int(c[4:6], 16) / 255.0)


def _src(ctx, c, a=1.0):
    r, g, b = _hex(c)
    ctx.set_source_rgba(r, g, b, a)


def _rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, pi / 2)
    ctx.arc(x + r, y + h - r, r, pi / 2, pi)
    ctx.arc(x + r, y + r, r, pi, 3 * pi / 2)
    ctx.close_path()


def _spark(ctx, cx, cy, r, col, a=1.0):
    """Crisp flat 4-point editorial star sparkle."""
    ctx.new_path()
    for i in range(8):
        ang = i * pi / 4.0
        rad = r if i % 2 == 0 else r * 0.28
        px, py = cx + cos(ang) * rad, cy + sin(ang) * rad
        if i == 0:
            ctx.move_to(px, py)
        else:
            ctx.line_to(px, py)
    ctx.close_path()
    _src(ctx, col, a)
    ctx.fill()


def draw_mandala_2d(ctx, cx, cy, r, t, u=1.0, col_gold="#FCD34D", col_aqua="#22D3EE"):
    """Pure 2D concentric sacred geometry dial with rotating ticks, lotus arcs & orbital dots."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    sc = 0.85 + 0.15 * u
    ctx.scale(sc, sc)
    # Outer crisp hairline circle + degree ticks
    ctx.arc(0, 0, r, 0, TAU)
    _src(ctx, col_gold, 0.45 * u); ctx.set_line_width(2.5); ctx.stroke()
    ctx.save()
    ctx.rotate(t * 0.06)
    for i in range(48):
        a = i * TAU / 48.0
        r0 = r - (16 if i % 4 == 0 else 8)
        ctx.move_to(r0 * cos(a), r0 * sin(a))
        ctx.line_to(r * cos(a), r * sin(a))
        _src(ctx, col_gold if i % 4 == 0 else col_aqua, (0.55 if i % 4 == 0 else 0.28) * u)
        ctx.set_line_width(2.5 if i % 4 == 0 else 1.5); ctx.stroke()
    ctx.restore()
    # Dashed inner orbital ring
    ctx.save()
    ctx.rotate(-t * 0.08)
    ctx.set_dash([14, 14])
    ctx.arc(0, 0, r * 0.90, 0, TAU)
    _src(ctx, col_aqua, 0.42 * u); ctx.set_line_width(2.2); ctx.stroke()
    ctx.set_dash([])
    for i in range(4):
        a = i * pi / 2.0 + pi / 4.0
        _spark(ctx, r * 0.90 * cos(a), r * 0.90 * sin(a), 11, col_gold, 0.82 * u)
    ctx.restore()
    # Rotating subtle lotus diamond frame
    ctx.save()
    ctx.rotate(t * 0.04)
    for k in range(2):
        ctx.save(); ctx.rotate(k * pi / 4.0)
        sz = r * 0.58
        ctx.rectangle(-sz, -sz, sz * 2, sz * 2)
        _src(ctx, col_aqua if k else col_gold, 0.16 * u)
        ctx.set_line_width(2.0); ctx.stroke()
        ctx.restore()
    ctx.restore()
    ctx.restore()


def draw_gemini_2d(ctx, cx, cy, s, t, u=1.0, col_gold="#FCD34D", col_aqua="#22D3EE"):
    """Pure flat 2D editorial Mithun (Gemini) twin pillars emblem."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    sc = (0.78 + 0.22 * u) * (1.0 + 0.018 * sin(t * 2.0))
    ctx.scale(sc, sc)
    # Soft crisp dark backing disc for separation inside wheel
    ctx.arc(0, 0, s * 1.10, 0, TAU)
    _src(ctx, "#04181E", 0.92 * u); ctx.fill_preserve()
    _src(ctx, col_gold, 0.85 * u); ctx.set_line_width(4.5); ctx.stroke()
    # Top & bottom curved architrave bars (flat two-tone)
    for sign in (-1, 1):
        y = sign * s * 0.62
        _rrect(ctx, -s * 0.68, y - s * 0.11, s * 1.36, s * 0.22, s * 0.11)
        _src(ctx, col_gold, u); ctx.fill_preserve()
        _src(ctx, "#FEF9C3", 0.65 * u); ctx.set_line_width(2.5); ctx.stroke()
        # Flat darker bottom half accent line
        ctx.move_to(-s * 0.50, y + s * 0.04); ctx.line_to(s * 0.50, y + s * 0.04)
        _src(ctx, "#B45309", 0.55 * u); ctx.set_line_width(3); ctx.stroke()
    # Twin vertical pillars (flat split left/right color)
    for px in (-s * 0.30, s * 0.30):
        _rrect(ctx, px - s * 0.13, -s * 0.52, s * 0.26, s * 1.04, s * 0.05)
        _src(ctx, col_aqua, u); ctx.fill()
        # Crisp flat shadow strip on right half of each pillar
        _rrect(ctx, px, -s * 0.52, s * 0.13, s * 1.04, s * 0.03)
        _src(ctx, "#0891B2", 0.85 * u); ctx.fill()
        _rrect(ctx, px - s * 0.13, -s * 0.52, s * 0.26, s * 1.04, s * 0.05)
        _src(ctx, "#CFFAFE", 0.75 * u); ctx.set_line_width(2.5); ctx.stroke()
    # Center crisp diamond star between twins
    _spark(ctx, 0, 0, s * 0.20, "#FEF08A", u)
    ctx.restore()


def draw_planet_2d(ctx, kind, cx, cy, r, t=0.0, u=1.0, bob=8.0):
    """Iconic pure flat 2D vector planet illustrations with sharp lines & two-tone shadows."""
    if u <= 0.01:
        return
    dy = sin(t * 1.5 + (hash(kind) % 7)) * bob
    ctx.save()
    ctx.translate(cx, cy + dy)
    sc = 0.74 + 0.26 * u
    ctx.scale(sc, sc)

    # Subtle crisp flat outer halo rings (no blurry haze)
    ring_col = {
        "shani": "#93C5FD", "guru": "#FBBF24", "budha": "#22D3EE",
        "rahu": "#FB7185", "ketu": "#F59E0B", "mangal": "#F97316",
    }.get(kind, "#22D3EE")
    ctx.arc(0, 0, r * 1.24, 0, TAU)
    _src(ctx, ring_col, 0.22 * u); ctx.set_line_width(2.0); ctx.stroke()
    ctx.set_dash([8, 10])
    ctx.arc(0, 0, r * 1.38, 0, TAU)
    _src(ctx, ring_col, 0.30 * u); ctx.set_line_width(1.8); ctx.stroke()
    ctx.set_dash([])

    # Saturn back ring
    if kind == "shani":
        ctx.save()
        ctx.rotate(-0.28)
        ctx.save(); ctx.scale(1.0, 0.29)
        ctx.arc(0, 0, r * 1.88, pi, TAU)
        _src(ctx, "#FCD34D", 0.90 * u); ctx.set_line_width(22 * (r / 110.0)); ctx.stroke()
        ctx.arc(0, 0, r * 1.62, pi, TAU)
        _src(ctx, "#67E8F9", 0.85 * u); ctx.set_line_width(8 * (r / 110.0)); ctx.stroke()
        ctx.restore()
        ctx.restore()

    # Main planet disc (clipped flat vector bands + flat crescent shadow)
    base_cols = {
        "shani": "#D8C287", "guru": "#F59E0B", "budha": "#14B8A6",
        "rahu": "#2A1224", "ketu": "#3F2112", "mangal": "#EA580C",
    }
    band_cols = {
        "shani": ["#93B4C9", "#FDE68A", "#7A9AB5"],
        "guru": ["#FEF3C7", "#C2410C", "#FBBF24", "#9A3412"],
        "budha": ["#5EEAD4", "#0F766E", "#0D9488"],
        "rahu": ["#881337", "#4C0519", "#BE123C"],
        "ketu": ["#B45309", "#78350F", "#F59E0B"],
        "mangal": ["#FB923C", "#9A3412", "#C2410C"],
    }
    ctx.save()
    ctx.arc(0, 0, r, 0, TAU); ctx.clip()
    _src(ctx, base_cols.get(kind, "#22D3EE"), u); ctx.paint()

    bands = band_cols.get(kind, ["#67E8F9"])
    for i, bc in enumerate(bands):
        by = -r * 0.68 + i * (r * 1.36 / max(1, len(bands) - 1)) if len(bands) > 1 else 0
        bh = r * (0.20 if kind in ("shani", "guru") else 0.16)
        ctx.rectangle(-r * 1.2, by - bh / 2, r * 2.4, bh)
        _src(ctx, bc, 0.85 * u); ctx.fill()

    if kind == "guru":
        # Flat stylized Great Spot oval
        ctx.save(); ctx.translate(r * 0.24, r * 0.24); ctx.scale(1.6, 0.85)
        ctx.arc(0, 0, r * 0.18, 0, TAU); _src(ctx, "#B91C1C", 0.90 * u); ctx.fill(); ctx.restore()
    elif kind == "budha":
        # Crisp flat craters
        for ox, oy, cr in ((-0.32, -0.24, 0.16), (0.28, -0.18, 0.12), (-0.12, 0.34, 0.14)):
            ctx.arc(ox * r, oy * r, cr * r, 0, TAU)
            _src(ctx, "#042F2E", 0.35 * u); ctx.fill()
    elif kind in ("rahu", "ketu"):
        # Bold inner eclipse ring mark
        ctx.arc(0, 0, r * 0.56, 0, TAU)
        _src(ctx, ring_col, 0.80 * u); ctx.set_line_width(4.5); ctx.stroke()
        _spark(ctx, 0, 0, r * 0.28, ring_col, 0.85 * u)

    # Crisp flat crescent shadow on lower-right side (2D editorial cel shadow)
    ctx.new_path()
    ctx.arc(0, 0, r * 1.02, 0, TAU)
    ctx.arc(-r * 0.28, -r * 0.28, r * 0.98, 0, TAU)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    _src(ctx, "#000000", 0.28 * u); ctx.fill()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)

    # Crisp highlight arc on upper-left
    ctx.arc(-r * 0.36, -r * 0.36, r * 0.22, 0, TAU)
    _src(ctx, "#FFFFFF", 0.22 * u); ctx.fill()
    ctx.restore()

    # Crisp vector outline
    ctx.arc(0, 0, r, 0, TAU)
    _src(ctx, "#FFFBEB" if kind not in ("rahu", "ketu") else ring_col, 0.88 * u)
    ctx.set_line_width(4.0); ctx.stroke()

    # Saturn front ring
    if kind == "shani":
        ctx.save()
        ctx.rotate(-0.28)
        ctx.save(); ctx.scale(1.0, 0.29)
        ctx.arc(0, 0, r * 1.88, 0, pi)
        _src(ctx, "#FCD34D", 0.96 * u); ctx.set_line_width(22 * (r / 110.0)); ctx.stroke()
        ctx.arc(0, 0, r * 1.62, 0, pi)
        _src(ctx, "#67E8F9", 0.92 * u); ctx.set_line_width(8 * (r / 110.0)); ctx.stroke()
        ctx.restore()
        ctx.restore()

    # Tiny orbiting dot
    ang = t * 1.1 + (hash(kind) % 5)
    ctx.arc(r * 1.38 * cos(ang), r * 1.38 * sin(ang), max(5, r * 0.085), 0, TAU)
    _src(ctx, "#FEF08A", u); ctx.fill()
    ctx.restore()


def draw_shield_2d(ctx, cx, cy, r, t, u=1.0, col="#34D399"):
    """Crisp flat 2D heraldic shield with two-tone split and bold checkmark."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy + sin(t * 1.8) * 6.0)
    sc = 0.78 + 0.22 * u
    ctx.scale(sc, sc)
    # Outer crisp framing circle
    ctx.arc(0, 0, r * 1.16, 0, TAU)
    _src(ctx, col, 0.25 * u); ctx.set_line_width(3.0); ctx.stroke()

    def path():
        ctx.new_path()
        ctx.move_to(0, -r * 0.88)
        ctx.line_to(r * 0.74, -r * 0.58)
        ctx.line_to(r * 0.64, r * 0.28)
        ctx.line_to(0, r * 0.92)
        ctx.line_to(-r * 0.64, r * 0.28)
        ctx.line_to(-r * 0.74, -r * 0.58)
        ctx.close_path()

    # Solid flat fill
    path(); _src(ctx, col, 0.96 * u); ctx.fill()
    # Flat darker right-half split
    ctx.save(); path(); ctx.clip()
    ctx.rectangle(0, -r, r, r * 2)
    _src(ctx, "#042F2E", 0.24 * u); ctx.fill()
    ctx.restore()
    # Sharp gold rim
    path(); _src(ctx, "#FEF9C3", 0.95 * u); ctx.set_line_width(7); ctx.stroke()
    # Bold checkmark
    ctx.new_path()
    ctx.move_to(-r * 0.30, r * 0.02)
    ctx.line_to(-r * 0.04, r * 0.28)
    ctx.line_to(r * 0.36, -r * 0.24)
    _src(ctx, "#042F2E", 0.95 * u); ctx.set_line_width(22)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    ctx.move_to(-r * 0.30, r * 0.02)
    ctx.line_to(-r * 0.04, r * 0.28)
    ctx.line_to(r * 0.36, -r * 0.24)
    _src(ctx, "#FFFBEB", u); ctx.set_line_width(13); ctx.stroke()
    ctx.restore()


def draw_bars_2d(ctx, x, y, w, h, bars, u=1.0):
    """Pure flat 2D rounded vertical bar chart with dashed gridlines & crisp cap markers."""
    if u <= 0.01:
        return
    n = len(bars)
    gap = 48
    bw = (w - gap * (n - 1)) / n
    ctx.save()
    # Horizontal subtle gridlines
    ctx.set_dash([10, 10])
    for f in (0.25, 0.50, 0.75, 1.0):
        gy = y - h * f
        ctx.move_to(x - 18, gy); ctx.line_to(x + w + 18, gy)
        _src(ctx, "#FFFFFF", 0.14 * u); ctx.set_line_width(2); ctx.stroke()
    ctx.set_dash([])
    # Baseline
    ctx.move_to(x - 24, y); ctx.line_to(x + w + 24, y)
    _src(ctx, "#FDE68A", 0.75 * u); ctx.set_line_width(4); ctx.stroke()
    for i, (lbl, frac, c_main, c_dark) in enumerate(bars):
        uu = min(1.0, max(0.0, (u - i * 0.12) * 1.45))
        uu = 1.0 - (1.0 - uu) ** 3
        bx = x + i * (bw + gap)
        bh = h * frac * uu
        by = y - bh
        _rrect(ctx, bx, by, bw, bh, 22)
        _src(ctx, c_main, 0.96 * uu); ctx.fill()
        # Flat right-side stripe for modern editorial depth
        ctx.save(); _rrect(ctx, bx, by, bw, bh, 22); ctx.clip()
        ctx.rectangle(bx + bw * 0.58, by, bw * 0.45, bh)
        _src(ctx, c_dark, 0.35 * uu); ctx.fill()
        ctx.restore()
        # Crisp bright border & top bar cap
        _rrect(ctx, bx, by, bw, bh, 22)
        _src(ctx, "#FFFBEB", 0.75 * uu); ctx.set_line_width(3.5); ctx.stroke()
        if bh > 12:
            ctx.move_to(bx + 26, by + 22); ctx.line_to(bx + bw - 26, by + 22)
            _src(ctx, "#FFFFFF", 0.65 * uu); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.restore()


def draw_coins_2d(ctx, cx, cy, r, t, u=1.0, count=5, accent="#FBBF24"):
    """Pure flat 2D stacked gold coin bars with clean inner marks & crisp sparkles."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    cw, ch, gap = r * 1.65, r * 0.36, r * 0.10
    for i in range(count):
        uu = min(1.0, max(0.0, (u - i * 0.07) * 1.6))
        if uu <= 0.01:
            continue
        yy = (count - 1 - i) * -(ch + gap) + (1.0 - uu) * 36.0
        _rrect(ctx, -cw / 2, yy, cw, ch, ch * 0.45)
        _src(ctx, accent, 0.96 * uu); ctx.fill()
        # Flat darker right quarter
        ctx.save(); _rrect(ctx, -cw / 2, yy, cw, ch, ch * 0.45); ctx.clip()
        ctx.rectangle(cw * 0.14, yy, cw * 0.40, ch)
        _src(ctx, "#92400E", 0.28 * uu); ctx.fill()
        ctx.restore()
        # Crisp rim & inner horizontal notch marks
        _rrect(ctx, -cw / 2, yy, cw, ch, ch * 0.45)
        _src(ctx, "#FEF3C7", 0.92 * uu); ctx.set_line_width(3.5); ctx.stroke()
        for nx in (-cw * 0.28, -cw * 0.12, cw * 0.04):
            ctx.move_to(nx, yy + ch * 0.25); ctx.line_to(nx, yy + ch * 0.75)
            _src(ctx, "#78350F", 0.55 * uu); ctx.set_line_width(3); ctx.stroke()
    # Top emblem coin standing upright on stack
    ty = (count - 1) * -(ch + gap) - r * 0.48 + sin(t * 2.1) * 5.0
    ctx.arc(0, ty, r * 0.42, 0, TAU)
    _src(ctx, "#FDE047", u); ctx.fill_preserve()
    _src(ctx, "#FFFBEB", 0.95 * u); ctx.set_line_width(4); ctx.stroke()
    ctx.arc(0, ty, r * 0.30, 0, TAU)
    _src(ctx, "#92400E", 0.65 * u); ctx.set_line_width(3); ctx.stroke()
    _spark(ctx, cw * 0.56, ty - r * 0.18, 22, "#FEF9C3", u)
    _spark(ctx, -cw * 0.54, ty + r * 0.55, 14, "#FDE047", u)
    ctx.restore()


def draw_gem_2d(ctx, cx, cy, r, t, u=1.0, col_main="#22D3EE", col_hi="#FEF08A"):
    """Pure flat 2D art-deco geometric diamond emblem (Budh/Mercury intellect icon)."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy + sin(t * 1.8) * 6.0)
    sc = 0.78 + 0.22 * u
    ctx.scale(sc, sc)
    # Outer crisp framing hexagon
    ctx.new_path()
    for i in range(6):
        a = i * pi / 3.0 - pi / 6.0
        px, py = r * 1.15 * cos(a), r * 1.15 * sin(a)
        ctx.move_to(px, py) if i == 0 else ctx.line_to(px, py)
    ctx.close_path()
    _src(ctx, col_main, 0.26 * u); ctx.set_line_width(3.0); ctx.stroke()

    # Flat faceted kite diamond (4 crisp triangles)
    pts = [(0, -r * 0.96), (r * 0.72, -r * 0.10), (0, r * 0.96), (-r * 0.72, -r * 0.10)]
    facets = [
        ((0, 0), pts[0], pts[3], "#67E8F9"),
        ((0, 0), pts[0], pts[1], col_main),
        ((0, 0), pts[3], pts[2], "#0891B2"),
        ((0, 0), pts[1], pts[2], "#0E7490"),
    ]
    for a, b, c, fc in facets:
        ctx.new_path(); ctx.move_to(*a); ctx.line_to(*b); ctx.line_to(*c); ctx.close_path()
        _src(ctx, fc, 0.96 * u); ctx.fill()
        _src(ctx, "#FFFBEB", 0.55 * u); ctx.set_line_width(2.5); ctx.stroke()
    # Center crisp outline
    ctx.new_path(); ctx.move_to(*pts[0]); ctx.line_to(*pts[1]); ctx.line_to(*pts[2]); ctx.line_to(*pts[3]); ctx.close_path()
    _src(ctx, col_hi, 0.95 * u); ctx.set_line_width(5); ctx.stroke()
    _spark(ctx, r * 0.62, -r * 0.68, 20, col_hi, u)
    _spark(ctx, -r * 0.66, r * 0.58, 13, "#67E8F9", u)
    ctx.restore()


def draw_house_2d(ctx, cx, cy, s, t, u=1.0, col_gold="#FCD34D", col_aqua="#22D3EE"):
    """Pure flat 2D architectural home illustration (4th house property & peace)."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy + sin(t * 1.4) * 5.0)
    sc = (0.78 + 0.22 * u) * s
    ctx.scale(sc, sc)
    # Ground line
    ctx.move_to(-1.05, 0.66); ctx.line_to(1.05, 0.66)
    _src(ctx, col_gold, 0.85 * u); ctx.set_line_width(0.035); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # Chimney
    _rrect(ctx, 0.36, -0.74, 0.22, 0.42, 0.03)
    _src(ctx, "#B45309", u); ctx.fill_preserve()
    _src(ctx, col_gold, 0.85 * u); ctx.set_line_width(0.025); ctx.stroke()
    # Main facade wall
    _rrect(ctx, -0.72, -0.10, 1.44, 0.76, 0.05)
    _src(ctx, "#0F766E", u); ctx.fill()
    # Flat darker right side panel
    ctx.rectangle(0.18, -0.10, 0.54, 0.76)
    _src(ctx, "#064E3B", 0.65 * u); ctx.fill()
    _rrect(ctx, -0.72, -0.10, 1.44, 0.76, 0.05)
    _src(ctx, col_gold, 0.90 * u); ctx.set_line_width(0.03); ctx.stroke()
    # Gable roof triangle
    ctx.new_path()
    ctx.move_to(0, -0.86); ctx.line_to(-0.92, -0.06); ctx.line_to(0.92, -0.06); ctx.close_path()
    _src(ctx, col_gold, u); ctx.fill()
    ctx.new_path(); ctx.move_to(0, -0.86); ctx.line_to(0, -0.06); ctx.line_to(0.92, -0.06); ctx.close_path()
    _src(ctx, "#D97706", 0.75 * u); ctx.fill()
    ctx.new_path(); ctx.move_to(0, -0.86); ctx.line_to(-0.92, -0.06); ctx.line_to(0.92, -0.06); ctx.close_path()
    _src(ctx, "#FFFBEB", 0.90 * u); ctx.set_line_width(0.035); ctx.stroke()
    # Arched doorway
    ctx.new_path()
    ctx.move_to(-0.18, 0.66); ctx.line_to(-0.18, 0.28)
    ctx.arc(0, 0.28, 0.18, pi, TAU); ctx.line_to(0.18, 0.66); ctx.close_path()
    _src(ctx, "#FDE047", u); ctx.fill_preserve()
    _src(ctx, "#FFFBEB", 0.8 * u); ctx.set_line_width(0.025); ctx.stroke()
    # Windows
    for wx in (-0.48, 0.36):
        _rrect(ctx, wx - 0.12, 0.12, 0.24, 0.24, 0.03)
        _src(ctx, col_aqua, u); ctx.fill_preserve()
        _src(ctx, "#FFFBEB", 0.85 * u); ctx.set_line_width(0.02); ctx.stroke()
    _spark(ctx, -0.86, -0.58, 0.12, "#FEF08A", u)
    _spark(ctx, 0.86, -0.52, 0.09, col_aqua, u)
    ctx.restore()


def draw_eclipse_2d(ctx, cx, cy, r, t, dur, u=1.0):
    """Crisp flat 2D graphic Solar Eclipse diagram (zero hazy plastic blur)."""
    if u <= 0.01:
        return
    ph = max(0.0, min(1.0, t / max(dur, 0.1)))
    mx = cx + (ph - 0.50) * (r * 0.44)
    ctx.save()
    # Crisp concentric dotted corona rings
    for rr, dash in ((r * 1.32, [12, 12]), (r * 1.56, [6, 14])):
        ctx.set_dash(dash)
        ctx.arc(cx, cy, rr, 0, TAU)
        _src(ctx, "#FDE68A", 0.42 * u); ctx.set_line_width(2.5); ctx.stroke()
    ctx.set_dash([])
    # Clean radial vector sun rays
    for i in range(24):
        a = i * TAU / 24.0 + t * 0.10
        l = r * (1.26 if i % 2 == 0 else 1.14)
        ctx.move_to(cx + r * 1.03 * cos(a), cy + r * 1.03 * sin(a))
        ctx.line_to(cx + l * cos(a), cy + l * sin(a))
        _src(ctx, "#FDE047" if i % 2 == 0 else "#FB7185", (0.85 if i % 2 == 0 else 0.55) * u)
        ctx.set_line_width(5 if i % 2 == 0 else 3); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # Solid flat two-ring solar disc
    ctx.arc(cx, cy, r, 0, TAU); _src(ctx, "#F97316", u); ctx.fill()
    ctx.arc(cx, cy, r * 0.88, 0, TAU); _src(ctx, "#FDE047", u); ctx.fill()
    # Flat matte obsidian moon disc
    ctx.arc(mx, cy, r * 0.92, 0, TAU); _src(ctx, "#0B0609", 0.99 * u); ctx.fill_preserve()
    _src(ctx, "#FEF3C7", 0.95 * u); ctx.set_line_width(5); ctx.stroke()
    # Clean 4-point diamond flare star on right solar limb
    _spark(ctx, cx + r * 0.92 * cos(-0.52), cy + r * 0.92 * sin(-0.52), 34, "#FFFBEB", u)
    ctx.restore()


def draw_heart_2d(ctx, cx, cy, r, t, u=1.0, col="#FB7185"):
    """Crisp flat 2D editorial heart emblem with two-tone split & double border."""
    if u <= 0.01:
        return
    pulse = 1.0 + 0.04 * sin(t * 3.8)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(pulse * (0.78 + 0.22 * u), pulse * (0.78 + 0.22 * u))
    ctx.arc(0, -r * 0.04, r * 1.18, 0, TAU)
    _src(ctx, col, 0.28 * u); ctx.set_line_width(3); ctx.stroke()

    def path():
        ctx.new_path()
        ctx.move_to(0, r * 0.72)
        ctx.curve_to(-r * 1.12, r * 0.06, -r * 0.72, -r * 0.82, 0, -r * 0.24)
        ctx.curve_to(r * 0.72, -r * 0.82, r * 1.12, r * 0.06, 0, r * 0.72)
        ctx.close_path()

    path(); _src(ctx, col, 0.96 * u); ctx.fill()
    ctx.save(); path(); ctx.clip()
    ctx.rectangle(0, -r, r * 1.2, r * 2)
    _src(ctx, "#9F1239", 0.30 * u); ctx.fill()
    ctx.restore()
    path(); _src(ctx, "#FFF1F2", 0.95 * u); ctx.set_line_width(5.5); ctx.stroke()
    # Flat clean highlight tick
    ctx.arc(-r * 0.34, -r * 0.22, r * 0.20, pi * 0.95, pi * 1.55)
    _src(ctx, "#FFF1F2", 0.85 * u); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.restore()


def draw_diya_2d(ctx, cx, cy, r, t, u=1.0):
    """Pure flat 2D traditional diya illustration with layered flat flame & lotus motif."""
    if u <= 0.01:
        return
    fl = 1.0 + 0.11 * sin(t * 6.8)
    sway = 0.06 * sin(t * 4.2)
    ctx.save()
    ctx.translate(cx, cy)
    sc = 0.78 + 0.22 * u
    ctx.scale(sc, sc)
    # Concentric crisp light rings (flat graphic glow — zero haze!)
    for rr, al in ((r * 1.48, 0.18), (r * 1.18, 0.28), (r * 0.90, 0.38)):
        ctx.arc(0, -r * 0.42, rr, 0, TAU)
        _src(ctx, "#FBBF24", al * u); ctx.set_line_width(2.5); ctx.stroke()
    # Outer flat teardrop flame
    ctx.save()
    ctx.translate(0, -r * 0.18)
    ctx.rotate(sway)
    ctx.scale(1.0, fl)
    ctx.new_path()
    ctx.move_to(0, -r * 0.96)
    ctx.curve_to(r * 0.38, -r * 0.42, r * 0.34, 0.02, 0, r * 0.06)
    ctx.curve_to(-r * 0.34, 0.02, -r * 0.38, -r * 0.42, 0, -r * 0.96)
    _src(ctx, "#F97316", u); ctx.fill_preserve()
    _src(ctx, "#FEF3C7", 0.9 * u); ctx.set_line_width(4); ctx.stroke()
    # Mid amber flame
    ctx.new_path()
    ctx.move_to(0, -r * 0.68)
    ctx.curve_to(r * 0.23, -r * 0.28, r * 0.20, 0.02, 0, r * 0.04)
    ctx.curve_to(-r * 0.20, 0.02, -r * 0.23, -r * 0.28, 0, -r * 0.68)
    _src(ctx, "#FDE047", u); ctx.fill()
    # Inner cream core
    ctx.new_path()
    ctx.move_to(0, -r * 0.38)
    ctx.curve_to(r * 0.10, -r * 0.14, r * 0.09, 0.01, 0, r * 0.02)
    ctx.curve_to(-r * 0.09, 0.01, -r * 0.10, -r * 0.14, 0, -r * 0.38)
    _src(ctx, "#FFFBEB", u); ctx.fill()
    ctx.restore()
    # Flat brass diya bowl
    ctx.new_path()
    ctx.move_to(-r * 0.96, -r * 0.04)
    ctx.curve_to(-r * 0.88, r * 0.62, r * 0.88, r * 0.62, r * 0.96, -r * 0.04)
    ctx.close_path()
    _src(ctx, "#D97706", u); ctx.fill()
    # Two-tone lower band
    ctx.save()
    ctx.new_path()
    ctx.move_to(-r * 0.96, -r * 0.04)
    ctx.curve_to(-r * 0.88, r * 0.62, r * 0.88, r * 0.62, r * 0.96, -r * 0.04)
    ctx.close_path(); ctx.clip()
    ctx.rectangle(-r, r * 0.18, r * 2, r * 0.5)
    _src(ctx, "#92400E", 0.72 * u); ctx.fill()
    ctx.restore()
    # Crisp gold rim & dots
    ctx.new_path()
    ctx.move_to(-r * 0.96, -r * 0.04)
    ctx.curve_to(-r * 0.88, r * 0.62, r * 0.88, r * 0.62, r * 0.96, -r * 0.04)
    ctx.close_path()
    _src(ctx, "#FEF3C7", 0.95 * u); ctx.set_line_width(5); ctx.stroke()
    _rrect(ctx, -r * 0.98, -r * 0.12, r * 1.96, r * 0.16, r * 0.08)
    _src(ctx, "#FBBF24", u); ctx.fill_preserve()
    _src(ctx, "#FFFBEB", 0.9 * u); ctx.set_line_width(3.5); ctx.stroke()
    for dx in (-0.52, -0.26, 0, 0.26, 0.52):
        ctx.arc(dx * r, r * 0.20, r * 0.048, 0, TAU)
        _src(ctx, "#FEF3C7", u); ctx.fill()
    ctx.restore()
