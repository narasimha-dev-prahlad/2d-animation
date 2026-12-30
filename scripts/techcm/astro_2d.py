"""Shared pure flat-2D editorial vector astrology kit (zero 3D, zero blurry bloom).

Import as:
    from techcm import astro as az, astro_2d as a2
    a2.register_palettes()   # adds aqua_jade, amber_bronze, crimson_slate, jade_champagne

Use with Film(preset="shorts", finish="crisp_astro") so bloom=0.0 keeps every letter razor sharp.
All props are pure 2D Cairo vectors with flat two-tone shadows and crisp outlines.
"""
from math import cos, sin, pi
from .core import cairo, rrect, ell, fill, stroke, text, lin, clamp, ease_out, seg
from . import astro as az

TAU = 2.0 * pi

# Mandatory closing contact CTA for every astrology / numerology film (see AGENTS.md).
CONTACT_NUMBERS = "+91 89184 77611 / +91 89103 08012"
CONTACT_LABEL = "TO CONTACT DIRECTLY, CALL"
CONTACT_LINE = "To contact directly, call: " + CONTACT_NUMBERS

EXTRA_PALETTES = dict(
    aqua_jade=dict(
        SKY_TOP="#03161B", SKY_MID="#062B34", SKY_LOW="#0A4852",
        NEB_A="#0891B2", NEB_B="#14B8A6", NEB_C="#F59E0B",
        GOLD="#FCD34D", GOLD_LT="#FEF08A", GOLD_DK="#B45309",
        ACCENT="#22D3EE", CYAN="#67E8F9", TEXT="#F0FDFA", MUTED="#A7DFE3",
        GOOD="#34D399", WARN="#FB7185", CARD_BG="#041F26", CARD_LINE="#22D3EE",
    ),
    amber_bronze=dict(
        SKY_TOP="#180D04", SKY_MID="#2B1806", SKY_LOW="#45260A",
        NEB_A="#D97706", NEB_B="#CA8A04", NEB_C="#0D9488",
        GOLD="#FBBF24", GOLD_LT="#FEF3C7", GOLD_DK="#92400E",
        ACCENT="#BEF264", CYAN="#67E8F9", TEXT="#FFFBEB", MUTED="#E8CFA5",
        GOOD="#A3E635", WARN="#FB7185", CARD_BG="#201105", CARD_LINE="#FBBF24",
    ),
    crimson_slate=dict(
        SKY_TOP="#12060B", SKY_MID="#220B13", SKY_LOW="#37121E",
        NEB_A="#BE123C", NEB_B="#EA580C", NEB_C="#4F46E5",
        GOLD="#FDE68A", GOLD_LT="#FFFBEB", GOLD_DK="#A16207",
        ACCENT="#FB7185", CYAN="#93C5FD", TEXT="#FFF1F2", MUTED="#E8BAC4",
        GOOD="#34D399", WARN="#FB7185", CARD_BG="#1B0910", CARD_LINE="#FB7185",
    ),
    jade_champagne=dict(
        SKY_TOP="#041A18", SKY_MID="#08322E", SKY_LOW="#0E4F48",
        NEB_A="#059669", NEB_B="#06B6D4", NEB_C="#EAB308",
        GOLD="#FDE047", GOLD_LT="#FEF9C3", GOLD_DK="#A16207",
        ACCENT="#A3E635", CYAN="#5EEAD4", TEXT="#ECFDF5", MUTED="#B0E2D8",
        GOOD="#A3E635", WARN="#FB7185", CARD_BG="#052420", CARD_LINE="#FDE047",
    ),
)


def register_palettes():
    """Register extra high-contrast editorial palettes into techcm.astro.PALETTES."""
    for name, pal in EXTRA_PALETTES.items():
        az.PALETTES.setdefault(name, dict(pal))
    return sorted(EXTRA_PALETTES)


def _hex(c):
    c = c.lstrip("#")
    return (int(c[0:2], 16) / 255.0, int(c[2:4], 16) / 255.0, int(c[4:6], 16) / 255.0)


def _src(ctx, c, a=1.0):
    r, g, b = _hex(c)
    ctx.set_source_rgba(r, g, b, a)


def spark_2d(ctx, cx, cy, r, col, a=1.0):
    """Crisp flat 4-point editorial star sparkle."""
    ctx.new_path()
    for i in range(8):
        ang = i * pi / 4.0
        rad = r if i % 2 == 0 else r * 0.28
        px, py = cx + cos(ang) * rad, cy + sin(ang) * rad
        ctx.move_to(px, py) if i == 0 else ctx.line_to(px, py)
    ctx.close_path()
    _src(ctx, col, a)
    ctx.fill()


def crisp_card(ctx, x, y, w, h, bgc=None, border=None, r=26, lw=3.5, u=1.0, alpha=0.95):
    """Rounded card that preserves path for stroke (avoids fill(keep=False) missing-border pitfall)."""
    rrect(ctx, x, y, w, h, r)
    fill(ctx, bgc or az.CARD_BG, alpha * u, keep=True)
    stroke(ctx, border or az.CARD_LINE, lw, u)


def pill(ctx, cx, cy, w, h, label, fg, bgc, border, u=1.0, sz=36):
    """Crisp outlined pill badge with preserved border stroke."""
    if u <= 0.01:
        return
    crisp_card(ctx, cx - w / 2, cy - h / 2, w, h, bgc, border, r=h / 2, lw=3.5, u=u, alpha=0.96)
    text(ctx, label, cx, cy + sz * 0.34, sz, fg, "cond", align="center", bold=True, a=u, max_w=w - 36)


def contact_cta(ctx, cx, cy, w, u=1.0, label=None, numbers=None):
    """Closing contact block: label pill over a large gold numbers pill (mobile legible)."""
    if u <= 0.01:
        return
    pill(ctx, cx, cy - 56, min(w, 880), 72, label or CONTACT_LABEL, az.TEXT, az.CARD_BG, az.GOLD, u=u, sz=30)
    pill(ctx, cx, cy + 46, min(w, 980), 104, numbers or CONTACT_NUMBERS, "#04181E", az.GOLD, az.GOLD_LT, u=u, sz=46)


def progress_bar(ctx, t_now, end_t, width=1080, y=26, pad=40):
    """Thin top-edge gradient progress bar overlay safe from Shorts bottom UI."""
    p = clamp(t_now / max(end_t, 0.1), 0.0, 1.0)
    rrect(ctx, pad, y, width - pad * 2, 6, 3)
    fill(ctx, "#FFFFFF", 0.20)
    if p > 0.005:
        rrect(ctx, pad, y, (width - pad * 2) * p, 6, 3)
        ctx.set_source(lin(pad, 0, width - pad, 0, [(0, "#22D3EE", 0.98), (0.5, "#FDE047", 0.98), (1, "#A3E635", 0.98)]))
        ctx.fill()


def draw_mandala_2d(ctx, cx, cy, r, t, u=1.0, col_gold="#FCD34D", col_aqua="#22D3EE"):
    """Pure 2D concentric sacred geometry dial with rotating ticks, lotus arcs & orbital dots."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    sc = 0.85 + 0.15 * u
    ctx.scale(sc, sc)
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
    ctx.save()
    ctx.rotate(-t * 0.08)
    ctx.set_dash([14, 14])
    ctx.arc(0, 0, r * 0.90, 0, TAU)
    _src(ctx, col_aqua, 0.42 * u); ctx.set_line_width(2.2); ctx.stroke()
    ctx.set_dash([])
    for i in range(4):
        a = i * pi / 2.0 + pi / 4.0
        spark_2d(ctx, r * 0.90 * cos(a), r * 0.90 * sin(a), 11, col_gold, 0.82 * u)
    ctx.restore()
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
    ctx.arc(0, 0, s * 1.10, 0, TAU)
    _src(ctx, "#04181E", 0.92 * u); ctx.fill_preserve()
    _src(ctx, col_gold, 0.85 * u); ctx.set_line_width(4.5); ctx.stroke()
    for sign in (-1, 1):
        y = sign * s * 0.62
        rrect(ctx, -s * 0.68, y - s * 0.11, s * 1.36, s * 0.22, s * 0.11)
        _src(ctx, col_gold, u); ctx.fill_preserve()
        _src(ctx, "#FEF9C3", 0.65 * u); ctx.set_line_width(2.5); ctx.stroke()
        ctx.move_to(-s * 0.50, y + s * 0.04); ctx.line_to(s * 0.50, y + s * 0.04)
        _src(ctx, "#B45309", 0.55 * u); ctx.set_line_width(3); ctx.stroke()
    for px in (-s * 0.30, s * 0.30):
        rrect(ctx, px - s * 0.13, -s * 0.52, s * 0.26, s * 1.04, s * 0.05)
        _src(ctx, col_aqua, u); ctx.fill()
        rrect(ctx, px, -s * 0.52, s * 0.13, s * 1.04, s * 0.03)
        _src(ctx, "#0891B2", 0.85 * u); ctx.fill()
        rrect(ctx, px - s * 0.13, -s * 0.52, s * 0.26, s * 1.04, s * 0.05)
        _src(ctx, "#CFFAFE", 0.75 * u); ctx.set_line_width(2.5); ctx.stroke()
    spark_2d(ctx, 0, 0, s * 0.20, "#FEF08A", u)
    ctx.restore()


_PLANET_SPEC_2D = dict(
    shani=("#D8C287", ["#93B4C9", "#FDE68A", "#7A9AB5"], "#93C5FD"),
    guru=("#F59E0B", ["#FEF3C7", "#C2410C", "#FBBF24", "#9A3412"], "#FBBF24"),
    budha=("#14B8A6", ["#5EEAD4", "#0F766E", "#0D9488"], "#22D3EE"),
    rahu=("#2A1224", ["#881337", "#4C0519", "#BE123C"], "#FB7185"),
    ketu=("#3F2112", ["#B45309", "#78350F", "#F59E0B"], "#F59E0B"),
    mangal=("#EA580C", ["#FB923C", "#9A3412", "#C2410C"], "#F97316"),
    surya=("#FBBF24", ["#FEF08A", "#F97316", "#FDE047"], "#FDE047"),
    chandra=("#CBD5E1", ["#F8FAFC", "#94A3B8", "#E2E8F0"], "#E2E8F0"),
    shukra=("#F472B6", ["#FBCFE8", "#DB2777", "#F9A8D4"], "#FBCFE8"),
)


def draw_planet_2d(ctx, kind, cx, cy, r, t=0.0, u=1.0, bob=8.0):
    """Flat 2D vector planet illustration (all 9 Navagraha slugs supported)."""
    if u <= 0.01:
        return
    base_c, bands, ring_col = _PLANET_SPEC_2D.get(kind, _PLANET_SPEC_2D["budha"])
    dy = sin(t * 1.5 + (sum(map(ord, kind)) % 7)) * bob
    ctx.save()
    ctx.translate(cx, cy + dy)
    sc = 0.74 + 0.26 * u
    ctx.scale(sc, sc)
    ctx.arc(0, 0, r * 1.24, 0, TAU)
    _src(ctx, ring_col, 0.22 * u); ctx.set_line_width(2.0); ctx.stroke()
    ctx.set_dash([8, 10])
    ctx.arc(0, 0, r * 1.38, 0, TAU)
    _src(ctx, ring_col, 0.30 * u); ctx.set_line_width(1.8); ctx.stroke()
    ctx.set_dash([])
    if kind == "shani":
        ctx.save(); ctx.rotate(-0.28); ctx.scale(1.0, 0.29)
        ctx.arc(0, 0, r * 1.88, pi, TAU); _src(ctx, "#FCD34D", 0.90 * u); ctx.set_line_width(22 * (r / 110.0)); ctx.stroke()
        ctx.arc(0, 0, r * 1.62, pi, TAU); _src(ctx, "#67E8F9", 0.85 * u); ctx.set_line_width(8 * (r / 110.0)); ctx.stroke()
        ctx.restore()
    ctx.save()
    ctx.arc(0, 0, r, 0, TAU); ctx.clip()
    _src(ctx, base_c, u); ctx.paint()
    for i, bc in enumerate(bands):
        by = -r * 0.68 + i * (r * 1.36 / max(1, len(bands) - 1)) if len(bands) > 1 else 0
        bh = r * (0.20 if kind in ("shani", "guru") else 0.16)
        ctx.rectangle(-r * 1.2, by - bh / 2, r * 2.4, bh)
        _src(ctx, bc, 0.85 * u); ctx.fill()
    if kind == "guru":
        ctx.save(); ctx.translate(r * 0.24, r * 0.24); ctx.scale(1.6, 0.85)
        ctx.arc(0, 0, r * 0.18, 0, TAU); _src(ctx, "#B91C1C", 0.90 * u); ctx.fill(); ctx.restore()
    elif kind in ("budha", "chandra"):
        for ox, oy, cr in ((-0.32, -0.24, 0.16), (0.28, -0.18, 0.12), (-0.12, 0.34, 0.14)):
            ctx.arc(ox * r, oy * r, cr * r, 0, TAU)
            _src(ctx, "#042F2E" if kind == "budha" else "#475569", 0.32 * u); ctx.fill()
    elif kind in ("rahu", "ketu"):
        ctx.arc(0, 0, r * 0.56, 0, TAU); _src(ctx, ring_col, 0.80 * u); ctx.set_line_width(4.5); ctx.stroke()
        spark_2d(ctx, 0, 0, r * 0.28, ring_col, 0.85 * u)
    if kind != "surya":
        ctx.new_path()
        ctx.arc(0, 0, r * 1.02, 0, TAU)
        ctx.arc(-r * 0.28, -r * 0.28, r * 0.98, 0, TAU)
        ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        _src(ctx, "#000000", 0.28 * u); ctx.fill()
        ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.arc(-r * 0.36, -r * 0.36, r * 0.22, 0, TAU)
    _src(ctx, "#FFFFFF", 0.22 * u); ctx.fill()
    ctx.restore()
    ctx.arc(0, 0, r, 0, TAU)
    _src(ctx, "#FFFBEB" if kind not in ("rahu", "ketu") else ring_col, 0.88 * u)
    ctx.set_line_width(4.0); ctx.stroke()
    if kind == "shani":
        ctx.save(); ctx.rotate(-0.28); ctx.scale(1.0, 0.29)
        ctx.arc(0, 0, r * 1.88, 0, pi); _src(ctx, "#FCD34D", 0.96 * u); ctx.set_line_width(22 * (r / 110.0)); ctx.stroke()
        ctx.arc(0, 0, r * 1.62, 0, pi); _src(ctx, "#67E8F9", 0.92 * u); ctx.set_line_width(8 * (r / 110.0)); ctx.stroke()
        ctx.restore()
    ang = t * 1.1 + (sum(map(ord, kind)) % 5)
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
    ctx.arc(0, 0, r * 1.16, 0, TAU)
    _src(ctx, col, 0.25 * u); ctx.set_line_width(3.0); ctx.stroke()

    def path():
        ctx.new_path()
        ctx.move_to(0, -r * 0.88); ctx.line_to(r * 0.74, -r * 0.58)
        ctx.line_to(r * 0.64, r * 0.28); ctx.line_to(0, r * 0.92)
        ctx.line_to(-r * 0.64, r * 0.28); ctx.line_to(-r * 0.74, -r * 0.58)
        ctx.close_path()

    path(); _src(ctx, col, 0.96 * u); ctx.fill()
    ctx.save(); path(); ctx.clip()
    ctx.rectangle(0, -r, r, r * 2); _src(ctx, "#042F2E", 0.24 * u); ctx.fill(); ctx.restore()
    path(); _src(ctx, "#FEF9C3", 0.95 * u); ctx.set_line_width(7); ctx.stroke()
    ctx.new_path(); ctx.move_to(-r * 0.30, r * 0.02); ctx.line_to(-r * 0.04, r * 0.28); ctx.line_to(r * 0.36, -r * 0.24)
    _src(ctx, "#042F2E", 0.95 * u); ctx.set_line_width(22)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    ctx.move_to(-r * 0.30, r * 0.02); ctx.line_to(-r * 0.04, r * 0.28); ctx.line_to(r * 0.36, -r * 0.24)
    _src(ctx, "#FFFBEB", u); ctx.set_line_width(13); ctx.stroke()
    ctx.restore()


def draw_bars_2d(ctx, x, y, w, h, bars, u=1.0):
    """Pure flat 2D rounded vertical bar chart: bars = [(label, frac, c_main, c_dark), ...]."""
    if u <= 0.01:
        return
    n = len(bars)
    gap = 48
    bw = (w - gap * (n - 1)) / n
    ctx.save()
    ctx.set_dash([10, 10])
    for f in (0.25, 0.50, 0.75, 1.0):
        gy = y - h * f
        ctx.move_to(x - 18, gy); ctx.line_to(x + w + 18, gy)
        _src(ctx, "#FFFFFF", 0.14 * u); ctx.set_line_width(2); ctx.stroke()
    ctx.set_dash([])
    ctx.move_to(x - 24, y); ctx.line_to(x + w + 24, y)
    _src(ctx, "#FDE68A", 0.75 * u); ctx.set_line_width(4); ctx.stroke()
    for i, (_lbl, frac, c_main, c_dark) in enumerate(bars):
        uu = min(1.0, max(0.0, (u - i * 0.12) * 1.45))
        uu = 1.0 - (1.0 - uu) ** 3
        bx = x + i * (bw + gap)
        bh = h * frac * uu
        by = y - bh
        rrect(ctx, bx, by, bw, bh, 22); _src(ctx, c_main, 0.96 * uu); ctx.fill()
        ctx.save(); rrect(ctx, bx, by, bw, bh, 22); ctx.clip()
        ctx.rectangle(bx + bw * 0.58, by, bw * 0.45, bh); _src(ctx, c_dark, 0.35 * uu); ctx.fill(); ctx.restore()
        rrect(ctx, bx, by, bw, bh, 22); _src(ctx, "#FFFBEB", 0.75 * uu); ctx.set_line_width(3.5); ctx.stroke()
        if bh > 12:
            ctx.move_to(bx + 26, by + 22); ctx.line_to(bx + bw - 26, by + 22)
            _src(ctx, "#FFFFFF", 0.65 * uu); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.restore()


def draw_coins_2d(ctx, cx, cy, r, t, u=1.0, count=5, accent="#FBBF24"):
    """Pure flat 2D stacked gold coin bars with sparkles."""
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
        rrect(ctx, -cw / 2, yy, cw, ch, ch * 0.45); _src(ctx, accent, 0.96 * uu); ctx.fill()
        ctx.save(); rrect(ctx, -cw / 2, yy, cw, ch, ch * 0.45); ctx.clip()
        ctx.rectangle(cw * 0.14, yy, cw * 0.40, ch); _src(ctx, "#92400E", 0.28 * uu); ctx.fill(); ctx.restore()
        rrect(ctx, -cw / 2, yy, cw, ch, ch * 0.45); _src(ctx, "#FEF3C7", 0.92 * uu); ctx.set_line_width(3.5); ctx.stroke()
        for nx in (-cw * 0.28, -cw * 0.12, cw * 0.04):
            ctx.move_to(nx, yy + ch * 0.25); ctx.line_to(nx, yy + ch * 0.75)
            _src(ctx, "#78350F", 0.55 * uu); ctx.set_line_width(3); ctx.stroke()
    ty = (count - 1) * -(ch + gap) - r * 0.48 + sin(t * 2.1) * 5.0
    ctx.arc(0, ty, r * 0.42, 0, TAU); _src(ctx, "#FDE047", u); ctx.fill_preserve()
    _src(ctx, "#FFFBEB", 0.95 * u); ctx.set_line_width(4); ctx.stroke()
    ctx.arc(0, ty, r * 0.30, 0, TAU); _src(ctx, "#92400E", 0.65 * u); ctx.set_line_width(3); ctx.stroke()
    spark_2d(ctx, cw * 0.56, ty - r * 0.18, 22, "#FEF9C3", u)
    spark_2d(ctx, -cw * 0.54, ty + r * 0.55, 14, "#FDE047", u)
    ctx.restore()


def draw_gem_2d(ctx, cx, cy, r, t, u=1.0, col_main="#22D3EE", col_hi="#FEF08A"):
    """Pure flat 2D art-deco geometric diamond emblem."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy + sin(t * 1.8) * 6.0)
    sc = 0.78 + 0.22 * u
    ctx.scale(sc, sc)
    ctx.new_path()
    for i in range(6):
        a = i * pi / 3.0 - pi / 6.0
        px, py = r * 1.15 * cos(a), r * 1.15 * sin(a)
        ctx.move_to(px, py) if i == 0 else ctx.line_to(px, py)
    ctx.close_path(); _src(ctx, col_main, 0.26 * u); ctx.set_line_width(3.0); ctx.stroke()
    pts = [(0, -r * 0.96), (r * 0.72, -r * 0.10), (0, r * 0.96), (-r * 0.72, -r * 0.10)]
    for a, b, c, fc in (
        ((0, 0), pts[0], pts[3], "#67E8F9"),
        ((0, 0), pts[0], pts[1], col_main),
        ((0, 0), pts[3], pts[2], "#0891B2"),
        ((0, 0), pts[1], pts[2], "#0E7490"),
    ):
        ctx.new_path(); ctx.move_to(*a); ctx.line_to(*b); ctx.line_to(*c); ctx.close_path()
        _src(ctx, fc, 0.96 * u); ctx.fill(); _src(ctx, "#FFFBEB", 0.55 * u); ctx.set_line_width(2.5); ctx.stroke()
    ctx.new_path(); ctx.move_to(*pts[0]); ctx.line_to(*pts[1]); ctx.line_to(*pts[2]); ctx.line_to(*pts[3]); ctx.close_path()
    _src(ctx, col_hi, 0.95 * u); ctx.set_line_width(5); ctx.stroke()
    spark_2d(ctx, r * 0.62, -r * 0.68, 20, col_hi, u)
    spark_2d(ctx, -r * 0.66, r * 0.58, 13, "#67E8F9", u)
    ctx.restore()


def draw_house_2d(ctx, cx, cy, s, t, u=1.0, col_gold="#FCD34D", col_aqua="#22D3EE"):
    """Pure flat 2D architectural home illustration."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy + sin(t * 1.4) * 5.0)
    sc = (0.78 + 0.22 * u) * s
    ctx.scale(sc, sc)
    ctx.move_to(-1.05, 0.66); ctx.line_to(1.05, 0.66)
    _src(ctx, col_gold, 0.85 * u); ctx.set_line_width(0.035); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    rrect(ctx, 0.36, -0.74, 0.22, 0.42, 0.03)
    _src(ctx, "#B45309", u); ctx.fill_preserve(); _src(ctx, col_gold, 0.85 * u); ctx.set_line_width(0.025); ctx.stroke()
    rrect(ctx, -0.72, -0.10, 1.44, 0.76, 0.05); _src(ctx, "#0F766E", u); ctx.fill()
    ctx.rectangle(0.18, -0.10, 0.54, 0.76); _src(ctx, "#064E3B", 0.65 * u); ctx.fill()
    rrect(ctx, -0.72, -0.10, 1.44, 0.76, 0.05); _src(ctx, col_gold, 0.90 * u); ctx.set_line_width(0.03); ctx.stroke()
    ctx.new_path(); ctx.move_to(0, -0.86); ctx.line_to(-0.92, -0.06); ctx.line_to(0.92, -0.06); ctx.close_path()
    _src(ctx, col_gold, u); ctx.fill()
    ctx.new_path(); ctx.move_to(0, -0.86); ctx.line_to(0, -0.06); ctx.line_to(0.92, -0.06); ctx.close_path()
    _src(ctx, "#D97706", 0.75 * u); ctx.fill()
    ctx.new_path(); ctx.move_to(0, -0.86); ctx.line_to(-0.92, -0.06); ctx.line_to(0.92, -0.06); ctx.close_path()
    _src(ctx, "#FFFBEB", 0.90 * u); ctx.set_line_width(0.035); ctx.stroke()
    ctx.new_path(); ctx.move_to(-0.18, 0.66); ctx.line_to(-0.18, 0.28)
    ctx.arc(0, 0.28, 0.18, pi, TAU); ctx.line_to(0.18, 0.66); ctx.close_path()
    _src(ctx, "#FDE047", u); ctx.fill_preserve(); _src(ctx, "#FFFBEB", 0.8 * u); ctx.set_line_width(0.025); ctx.stroke()
    for wx in (-0.48, 0.36):
        rrect(ctx, wx - 0.12, 0.12, 0.24, 0.24, 0.03)
        _src(ctx, col_aqua, u); ctx.fill_preserve(); _src(ctx, "#FFFBEB", 0.85 * u); ctx.set_line_width(0.02); ctx.stroke()
    spark_2d(ctx, -0.86, -0.58, 0.12, "#FEF08A", u)
    spark_2d(ctx, 0.86, -0.52, 0.09, col_aqua, u)
    ctx.restore()


def draw_eclipse_2d(ctx, cx, cy, r, t, dur, u=1.0):
    """Crisp flat 2D graphic Solar Eclipse diagram."""
    if u <= 0.01:
        return
    ph = max(0.0, min(1.0, t / max(dur, 0.1)))
    mx = cx + (ph - 0.50) * (r * 0.44)
    ctx.save()
    for rr, dash in ((r * 1.32, [12, 12]), (r * 1.56, [6, 14])):
        ctx.set_dash(dash); ctx.arc(cx, cy, rr, 0, TAU)
        _src(ctx, "#FDE68A", 0.42 * u); ctx.set_line_width(2.5); ctx.stroke()
    ctx.set_dash([])
    for i in range(24):
        a = i * TAU / 24.0 + t * 0.10
        l = r * (1.26 if i % 2 == 0 else 1.14)
        ctx.move_to(cx + r * 1.03 * cos(a), cy + r * 1.03 * sin(a))
        ctx.line_to(cx + l * cos(a), cy + l * sin(a))
        _src(ctx, "#FDE047" if i % 2 == 0 else "#FB7185", (0.85 if i % 2 == 0 else 0.55) * u)
        ctx.set_line_width(5 if i % 2 == 0 else 3); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.arc(cx, cy, r, 0, TAU); _src(ctx, "#F97316", u); ctx.fill()
    ctx.arc(cx, cy, r * 0.88, 0, TAU); _src(ctx, "#FDE047", u); ctx.fill()
    ctx.arc(mx, cy, r * 0.92, 0, TAU); _src(ctx, "#0B0609", 0.99 * u); ctx.fill_preserve()
    _src(ctx, "#FEF3C7", 0.95 * u); ctx.set_line_width(5); ctx.stroke()
    spark_2d(ctx, cx + r * 0.92 * cos(-0.52), cy + r * 0.92 * sin(-0.52), 34, "#FFFBEB", u)
    ctx.restore()


def draw_heart_2d(ctx, cx, cy, r, t, u=1.0, col="#FB7185"):
    """Crisp flat 2D editorial heart emblem."""
    if u <= 0.01:
        return
    pulse = 1.0 + 0.04 * sin(t * 3.8)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(pulse * (0.78 + 0.22 * u), pulse * (0.78 + 0.22 * u))
    ctx.arc(0, -r * 0.04, r * 1.18, 0, TAU)
    _src(ctx, col, 0.28 * u); ctx.set_line_width(3); ctx.stroke()

    def path():
        ctx.new_path(); ctx.move_to(0, r * 0.72)
        ctx.curve_to(-r * 1.12, r * 0.06, -r * 0.72, -r * 0.82, 0, -r * 0.24)
        ctx.curve_to(r * 0.72, -r * 0.82, r * 1.12, r * 0.06, 0, r * 0.72); ctx.close_path()

    path(); _src(ctx, col, 0.96 * u); ctx.fill()
    ctx.save(); path(); ctx.clip()
    ctx.rectangle(0, -r, r * 1.2, r * 2); _src(ctx, "#9F1239", 0.30 * u); ctx.fill(); ctx.restore()
    path(); _src(ctx, "#FFF1F2", 0.95 * u); ctx.set_line_width(5.5); ctx.stroke()
    ctx.arc(-r * 0.34, -r * 0.22, r * 0.20, pi * 0.95, pi * 1.55)
    _src(ctx, "#FFF1F2", 0.85 * u); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.restore()


def draw_diya_2d(ctx, cx, cy, r, t, u=1.0):
    """Pure flat 2D traditional diya illustration with layered flat flame."""
    if u <= 0.01:
        return
    fl = 1.0 + 0.11 * sin(t * 6.8)
    sway = 0.06 * sin(t * 4.2)
    ctx.save()
    ctx.translate(cx, cy)
    sc = 0.78 + 0.22 * u
    ctx.scale(sc, sc)
    for rr, al in ((r * 1.48, 0.18), (r * 1.18, 0.28), (r * 0.90, 0.38)):
        ctx.arc(0, -r * 0.42, rr, 0, TAU)
        _src(ctx, "#FBBF24", al * u); ctx.set_line_width(2.5); ctx.stroke()
    ctx.save()
    ctx.translate(0, -r * 0.18); ctx.rotate(sway); ctx.scale(1.0, fl)
    ctx.new_path(); ctx.move_to(0, -r * 0.96)
    ctx.curve_to(r * 0.38, -r * 0.42, r * 0.34, 0.02, 0, r * 0.06)
    ctx.curve_to(-r * 0.34, 0.02, -r * 0.38, -r * 0.42, 0, -r * 0.96)
    _src(ctx, "#F97316", u); ctx.fill_preserve(); _src(ctx, "#FEF3C7", 0.9 * u); ctx.set_line_width(4); ctx.stroke()
    ctx.new_path(); ctx.move_to(0, -r * 0.68)
    ctx.curve_to(r * 0.23, -r * 0.28, r * 0.20, 0.02, 0, r * 0.04)
    ctx.curve_to(-r * 0.20, 0.02, -r * 0.23, -r * 0.28, 0, -r * 0.68)
    _src(ctx, "#FDE047", u); ctx.fill()
    ctx.new_path(); ctx.move_to(0, -r * 0.38)
    ctx.curve_to(r * 0.10, -r * 0.14, r * 0.09, 0.01, 0, r * 0.02)
    ctx.curve_to(-r * 0.09, 0.01, -r * 0.10, -r * 0.14, 0, -r * 0.38)
    _src(ctx, "#FFFBEB", u); ctx.fill()
    ctx.restore()
    ctx.new_path(); ctx.move_to(-r * 0.96, -r * 0.04)
    ctx.curve_to(-r * 0.88, r * 0.62, r * 0.88, r * 0.62, r * 0.96, -r * 0.04); ctx.close_path()
    _src(ctx, "#D97706", u); ctx.fill()
    ctx.save()
    ctx.new_path(); ctx.move_to(-r * 0.96, -r * 0.04)
    ctx.curve_to(-r * 0.88, r * 0.62, r * 0.88, r * 0.62, r * 0.96, -r * 0.04); ctx.close_path(); ctx.clip()
    ctx.rectangle(-r, r * 0.18, r * 2, r * 0.5); _src(ctx, "#92400E", 0.72 * u); ctx.fill(); ctx.restore()
    ctx.new_path(); ctx.move_to(-r * 0.96, -r * 0.04)
    ctx.curve_to(-r * 0.88, r * 0.62, r * 0.88, r * 0.62, r * 0.96, -r * 0.04); ctx.close_path()
    _src(ctx, "#FEF3C7", 0.95 * u); ctx.set_line_width(5); ctx.stroke()
    rrect(ctx, -r * 0.98, -r * 0.12, r * 1.96, r * 0.16, r * 0.08)
    _src(ctx, "#FBBF24", u); ctx.fill_preserve(); _src(ctx, "#FFFBEB", 0.9 * u); ctx.set_line_width(3.5); ctx.stroke()
    for dx in (-0.52, -0.26, 0, 0.26, 0.52):
        ctx.arc(dx * r, r * 0.20, r * 0.048, 0, TAU); _src(ctx, "#FEF3C7", u); ctx.fill()
    ctx.restore()


def glyph_2d(ctx, kind, cx, cy, s, col, u=1.0, a=1.0):
    """Crisp flat line icon glyph (up, rupee, family, ring, jar, media, plane, doc, chat, throat, lungs, tooth, gut, leaf, bowl, warn)."""
    if u <= 0.01:
        return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    _src(ctx, col, a * u); ctx.set_line_width(5.5 / s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if kind == "up":
        for i, h in enumerate((0.36, 0.62, 0.90)):
            rrect(ctx, -0.58 + i * 0.44, 0.55 - h, 0.28, h, 0.06); _src(ctx, col, a * u); ctx.fill()
        ctx.move_to(-0.56, -0.04); ctx.line_to(0.58, -0.78); ctx.stroke()
        ctx.move_to(0.20, -0.78); ctx.line_to(0.58, -0.78); ctx.line_to(0.58, -0.40); ctx.stroke()
    elif kind == "rupee":
        ctx.arc(0, 0, 0.72, 0, TAU); ctx.stroke()
        ctx.move_to(-0.28, -0.32); ctx.line_to(0.28, -0.32); ctx.stroke()
        ctx.move_to(-0.28, -0.08); ctx.line_to(0.28, -0.08); ctx.stroke()
        ctx.move_to(-0.08, -0.32); ctx.arc(-0.04, -0.10, 0.22, -pi / 2, pi / 2); ctx.stroke()
        ctx.move_to(-0.22, 0.08); ctx.line_to(0.24, 0.44); ctx.stroke()
    elif kind == "family":
        for ox, sy, rr in ((-0.44, 0.0, 0.20), (0.44, 0.0, 0.20), (0.0, 0.22, 0.16)):
            ctx.arc(ox, -0.34 + sy, rr, 0, TAU); ctx.stroke()
            ctx.arc(ox, 0.36 + sy * 0.5, rr * 1.45, pi, 2 * pi); ctx.stroke()
    elif kind == "ring":
        ctx.arc(-0.28, 0.05, 0.42, 0, TAU); ctx.stroke()
        ctx.arc(0.28, 0.05, 0.42, 0, TAU); ctx.stroke()
        ctx.move_to(0, -0.32); ctx.line_to(0.14, -0.56); ctx.line_to(0, -0.76); ctx.line_to(-0.14, -0.56); ctx.close_path(); ctx.fill()
    elif kind == "jar":
        rrect(ctx, -0.52, -0.28, 1.04, 0.96, 0.16); ctx.stroke()
        rrect(ctx, -0.40, -0.48, 0.80, 0.18, 0.08); ctx.stroke()
        ctx.arc(0, 0.18, 0.24, 0, TAU); ctx.stroke()
    elif kind == "media":
        rrect(ctx, -0.78, -0.52, 1.56, 1.04, 0.18); ctx.stroke()
        ctx.move_to(-0.20, -0.28); ctx.line_to(0.32, 0); ctx.line_to(-0.20, 0.28); ctx.close_path(); ctx.fill()
    elif kind == "plane":
        ctx.move_to(-0.80, 0.16); ctx.line_to(0.78, -0.56); ctx.line_to(0.28, 0.44); ctx.line_to(0.02, 0.06); ctx.close_path(); ctx.stroke()
        ctx.move_to(0.02, 0.06); ctx.line_to(-0.80, 0.16); ctx.stroke()
    elif kind == "doc":
        rrect(ctx, -0.56, -0.74, 1.12, 1.48, 0.12); ctx.stroke()
        for yy in (-0.34, -0.06, 0.22, 0.48):
            ctx.move_to(-0.34, yy); ctx.line_to(0.34, yy); ctx.stroke()
    elif kind == "chat":
        rrect(ctx, -0.76, -0.52, 1.52, 0.94, 0.24); ctx.stroke()
        ctx.move_to(-0.28, 0.42); ctx.line_to(-0.46, 0.74); ctx.line_to(0.04, 0.42); ctx.stroke()
        ctx.move_to(-0.38, -0.14); ctx.line_to(0.38, 0.14); ctx.stroke()
        ctx.move_to(0.38, -0.14); ctx.line_to(-0.38, 0.14); ctx.stroke()
    elif kind == "throat":
        ctx.arc(0, -0.34, 0.34, 0, TAU); ctx.stroke()
        ctx.move_to(-0.20, -0.02); ctx.line_to(-0.24, 0.44); ctx.stroke()
        ctx.move_to(0.20, -0.02); ctx.line_to(0.24, 0.44); ctx.stroke()
        ctx.move_to(-0.56, 0.64); ctx.curve_to(-0.34, 0.36, 0.34, 0.36, 0.56, 0.64); ctx.stroke()
    elif kind == "lungs":
        ctx.move_to(0, -0.68); ctx.line_to(0, -0.12); ctx.stroke()
        ell(ctx, -0.38, 0.16, 0.30, 0.50); ctx.stroke()
        ell(ctx, 0.38, 0.16, 0.30, 0.50); ctx.stroke()
    elif kind == "tooth":
        ctx.move_to(-0.42, -0.52)
        ctx.curve_to(0, -0.76, 0.42, -0.52, 0.46, -0.12)
        ctx.curve_to(0.46, 0.36, 0.30, 0.72, 0.18, 0.70)
        ctx.curve_to(0.08, 0.68, 0.08, 0.28, 0, 0.28)
        ctx.curve_to(-0.08, 0.28, -0.08, 0.68, -0.18, 0.70)
        ctx.curve_to(-0.30, 0.72, -0.46, 0.36, -0.46, -0.12)
        ctx.close_path(); ctx.stroke()
    elif kind == "gut":
        ctx.move_to(0, -0.68); ctx.line_to(0, -0.34); ctx.stroke()
        ctx.arc(0, 0.10, 0.56, -pi * 0.45, pi * 1.15); ctx.stroke()
        ctx.arc(0, 0.10, 0.28, 0, pi); ctx.stroke()
    elif kind == "leaf":
        ctx.move_to(0, 0.76); ctx.curve_to(-0.62, 0.22, -0.52, -0.56, 0, -0.78)
        ctx.curve_to(0.52, -0.56, 0.62, 0.22, 0, 0.76); ctx.stroke()
        ctx.move_to(0, 0.62); ctx.line_to(0, -0.62); ctx.stroke()
        ctx.move_to(0, 0.18); ctx.line_to(-0.26, -0.08); ctx.stroke()
        ctx.move_to(0, -0.08); ctx.line_to(0.26, -0.34); ctx.stroke()
    elif kind == "bowl":
        ctx.arc(0, -0.04, 0.68, 0.08, pi - 0.08); ctx.close_path(); ctx.stroke()
        for ox, oy in ((-0.26, -0.22), (0, -0.32), (0.26, -0.22), (-0.12, -0.16), (0.14, -0.16)):
            ctx.arc(ox, oy, 0.11, 0, TAU); ctx.fill()
    elif kind == "warn":
        ctx.move_to(0, -0.76); ctx.line_to(0.76, 0.64); ctx.line_to(-0.76, 0.64); ctx.close_path(); ctx.stroke()
        ctx.move_to(0, -0.26); ctx.line_to(0, 0.20); ctx.stroke()
        ctx.arc(0, 0.42, 0.08, 0, TAU); ctx.fill()
    else:
        ctx.arc(0, 0, 0.62, 0, TAU); ctx.stroke()
    ctx.restore()


def card_grid_2x2(ctx, items, y0, u, canvas_w=1080):
    """2x2 portrait card grid: items = [(label, sub, glyph_kind, color), ...]."""
    w, h, gx, gy = 432, 390, 36, 36
    x0 = (canvas_w - (2 * w + gx)) / 2
    for i, (lbl, sub, kind, col) in enumerate(items):
        uu = seg(u, i * 0.10, i * 0.10 + 0.55)
        if uu <= 0.01:
            continue
        x = x0 + (i % 2) * (w + gx)
        y = y0 + (i // 2) * (h + gy) + (1.0 - ease_out(uu, 3)) * 30
        crisp_card(ctx, x, y, w, h, az.CARD_BG, col, r=26, lw=3.5, u=uu, alpha=0.95)
        glyph_2d(ctx, kind, x + w / 2, y + 140, 86, col, uu)
        text(ctx, lbl, x + w / 2, y + 282, 44, az.TEXT, "cond", align="center", bold=True, a=uu, max_w=w - 36)
        text(ctx, sub, x + w / 2, y + 338, 29, col, "cond", align="center", bold=True, a=uu, max_w=w - 36)


def tile_row(ctx, y, w, h, label, sub, kind, col, u, canvas_w=1080):
    """Full-width horizontal portrait info tile with crisp border."""
    if u <= 0.01:
        return
    x = (canvas_w - w) / 2
    yy = y + (1.0 - ease_out(u, 3)) * 26
    crisp_card(ctx, x, yy, w, h, az.CARD_BG, col, r=24, lw=3.5, u=u, alpha=0.95)
    glyph_2d(ctx, kind, x + 128, yy + h / 2, min(h, 240) * 0.30, col, u)
    text(ctx, label, x + 250, yy + h * 0.45, 50, az.TEXT, "cond", align="left", bold=True, a=u, max_w=w - 290)
    text(ctx, sub, x + 250, yy + h * 0.72, 32, col, "cond", align="left", bold=True, a=u, max_w=w - 290)


def month_strip(ctx, y, u, active=None, canvas_w=1080):
    """2x6 portrait month pill strip (0-indexed months highlighted)."""
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    if u <= 0.01:
        return
    active = set(active or ())
    w, gap = 142, 16
    x0 = (canvas_w - (6 * w + 5 * gap)) / 2
    for i, m in enumerate(months):
        uu = ease_out(seg(u, i * 0.03, i * 0.03 + 0.32), 3)
        x = x0 + (i % 6) * (w + gap)
        yy = y + (i // 6) * 124 + (1.0 - uu) * 22
        is_on = i in active
        bgc = "#FDE047" if is_on else az.CARD_BG
        fgc = "#041F26" if is_on else az.TEXT
        bdc = "#FEF9C3" if is_on else az.CARD_LINE
        crisp_card(ctx, x, yy, w, 96, bgc, bdc, r=16, lw=3.5 if is_on else 2.0, u=uu, alpha=0.98 if is_on else 0.94)
        text(ctx, m, x + w / 2, yy + 60, 35, fgc, "display", align="center", bold=True, a=uu)
