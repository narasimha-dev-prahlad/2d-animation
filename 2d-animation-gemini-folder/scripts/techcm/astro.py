"""Style 5 - ASTROLOGY (Vedic & Cosmic Rashifal): rotating zodiac chakra mandala, deep twinkling cosmos,
custom vector illustrations for all 12 Rashis, North Indian diamond Kundli chart, Navagraha orbit system,
constellation star-maps, destiny/bhagya meters, and cosmic YouTube/Shorts cards.

Built to compose cleanly with documentary (board), water, stickman, and empire styles.
On-screen labels default to Hinglish (Roman-script Hindi) for crisp shaping everywhere; Devanagari strings
are stored on every Rashi for scripts, SRT captions, and Pango-shaped text_shaped() when `gi` is present.
"""
import math

from .core import *  # noqa: F401,F403
from .core import cairo

# Module globals synced by core.set_canvas()
# (W, H imported from core)

PALETTES = dict(
    cosmic=dict(
        SKY_TOP="#07051A", SKY_MID="#160F3F", SKY_LOW="#2B1454",
        NEB_A="#5B2CE0", NEB_B="#0EA5E9", NEB_C="#EC4899",
        GOLD="#F5C542", GOLD_LT="#FFE899", GOLD_DK="#A67414",
        ACCENT="#FF8C32", CYAN="#6BE5FF", TEXT="#FFF6E5", MUTED="#B9AFE0",
        GOOD="#2EE59D", WARN="#FF5C7A", CARD_BG="#120C30", CARD_LINE="#F5C542",
    ),
    vedic_gold=dict(
        SKY_TOP="#180509", SKY_MID="#360B16", SKY_LOW="#5B1B12",
        NEB_A="#C2410C", NEB_B="#9D174D", NEB_C="#D97706",
        GOLD="#FFD166", GOLD_LT="#FFF1B8", GOLD_DK="#9E620C",
        ACCENT="#FF7A33", CYAN="#7DD3FC", TEXT="#FFF8EB", MUTED="#DFBFB8",
        GOOD="#4ADE80", WARN="#FB7185", CARD_BG="#240810", CARD_LINE="#FFD166",
    ),
    midnight=dict(
        SKY_TOP="#040814", SKY_MID="#0B1730", SKY_LOW="#162A52",
        NEB_A="#2563EB", NEB_B="#06B6D4", NEB_C="#6366F1",
        GOLD="#E6C677", GOLD_LT="#FAF0C8", GOLD_DK="#8A6E29",
        ACCENT="#60A5FA", CYAN="#93C5FD", TEXT="#F1F5F9", MUTED="#94A3B8",
        GOOD="#34D399", WARN="#F87171", CARD_BG="#0A1428", CARD_LINE="#E6C677",
    ),
)

SKY_TOP = SKY_MID = SKY_LOW = NEB_A = NEB_B = NEB_C = ""
GOLD = GOLD_LT = GOLD_DK = ACCENT = CYAN = TEXT = MUTED = ""
GOOD = WARN = CARD_BG = CARD_LINE = ""
_ACTIVE_PAL = "cosmic"


def set_palette(name="cosmic"):
    """Switch astrology palette globally ('cosmic', 'vedic_gold', 'midnight')."""
    global _ACTIVE_PAL
    if name not in PALETTES:
        raise KeyError(f"unknown astro palette '{name}'. Have: {sorted(PALETTES)}")
    _ACTIVE_PAL = name
    globals().update(PALETTES[name])
    return PALETTES[name]


set_palette("cosmic")

# ------------------------------------------------------------------ 12 Rashis & Navagraha registries
RASHIS = [
    dict(num=1, slug="mesha", name="Mesha", hi="मेष", en="Aries", symbol="Ram",
         planet="Mangal", planet_en="Mars", element="Agni", element_en="Fire",
         color="#FF4D4D", color_alt="#FF944D", lucky_nums="1, 8, 9", lucky_day="Mangalwar", quality="Char"),
    dict(num=2, slug="vrishabha", name="Vrishabha", hi="वृषभ", en="Taurus", symbol="Bull",
         planet="Shukra", planet_en="Venus", element="Prithvi", element_en="Earth",
         color="#34D399", color_alt="#FDE68A", lucky_nums="2, 6, 7", lucky_day="Shukrawar", quality="Sthir"),
    dict(num=3, slug="mithuna", name="Mithuna", hi="मिथुन", en="Gemini", symbol="Twins",
         planet="Budha", planet_en="Mercury", element="Vayu", element_en="Air",
         color="#22D3EE", color_alt="#A3E635", lucky_nums="3, 5, 6", lucky_day="Budhwar", quality="Dwiswabhav"),
    dict(num=4, slug="karka", name="Karka", hi="कर्क", en="Cancer", symbol="Crab",
         planet="Chandra", planet_en="Moon", element="Jal", element_en="Water",
         color="#93C5FD", color_alt="#E0F2FE", lucky_nums="2, 7, 9", lucky_day="Somwar", quality="Char"),
    dict(num=5, slug="simha", name="Simha", hi="सिंह", en="Leo", symbol="Lion",
         planet="Surya", planet_en="Sun", element="Agni", element_en="Fire",
         color="#FBBF24", color_alt="#F97316", lucky_nums="1, 4, 5", lucky_day="Raviwar", quality="Sthir"),
    dict(num=6, slug="kanya", name="Kanya", hi="कन्या", en="Virgo", symbol="Wheat",
         planet="Budha", planet_en="Mercury", element="Prithvi", element_en="Earth",
         color="#4ADE80", color_alt="#FDE047", lucky_nums="3, 5, 8", lucky_day="Budhwar", quality="Dwiswabhav"),
    dict(num=7, slug="tula", name="Tula", hi="तुला", en="Libra", symbol="Scales",
         planet="Shukra", planet_en="Venus", element="Vayu", element_en="Air",
         color="#F472B6", color_alt="#C4B5FD", lucky_nums="2, 6, 9", lucky_day="Shukrawar", quality="Char"),
    dict(num=8, slug="vrishchika", name="Vrishchika", hi="वृश्चिक", en="Scorpio", symbol="Scorpion",
         planet="Mangal", planet_en="Mars", element="Jal", element_en="Water",
         color="#E11D48", color_alt="#FB923C", lucky_nums="1, 4, 9", lucky_day="Mangalwar", quality="Sthir"),
    dict(num=9, slug="dhanu", name="Dhanu", hi="धनु", en="Sagittarius", symbol="Bow",
         planet="Guru", planet_en="Jupiter", element="Agni", element_en="Fire",
         color="#F59E0B", color_alt="#A78BFA", lucky_nums="3, 6, 9", lucky_day="Guruwar", quality="Dwiswabhav"),
    dict(num=10, slug="makara", name="Makara", hi="मकर", en="Capricorn", symbol="Sea-Goat",
         planet="Shani", planet_en="Saturn", element="Prithvi", element_en="Earth",
         color="#60A5FA", color_alt="#94A3B8", lucky_nums="4, 6, 8", lucky_day="Shaniwar", quality="Char"),
    dict(num=11, slug="kumbha", name="Kumbha", hi="कुंभ", en="Aquarius", symbol="Kalash",
         planet="Shani", planet_en="Saturn", element="Vayu", element_en="Air",
         color="#38BDF8", color_alt="#818CF8", lucky_nums="3, 7, 8", lucky_day="Shaniwar", quality="Sthir"),
    dict(num=12, slug="meena", name="Meena", hi="मीन", en="Pisces", symbol="Twin Fish",
         planet="Guru", planet_en="Jupiter", element="Jal", element_en="Water",
         color="#2DD4BF", color_alt="#FDE68A", lucky_nums="3, 7, 9", lucky_day="Guruwar", quality="Dwiswabhav"),
]

_RASHI_BY_KEY = {}
for _r in RASHIS:
    for _k in (_r["slug"], _r["name"].lower(), _r["en"].lower(), _r["hi"], str(_r["num"]), _r["num"]):
        _RASHI_BY_KEY[_k] = _r
for _alias, _slug in (
    ("mesh", "mesha"), ("vrishabh", "vrishabha"), ("vrish", "vrishabha"),
    ("mithun", "mithuna"), ("kark", "karka"), ("sinh", "simha"), ("singh", "simha"),
    ("vrishchik", "vrishchika"), ("vrischika", "vrishchika"), ("makar", "makara"),
    ("kumbh", "kumbha"), ("meen", "meena"),
):
    _RASHI_BY_KEY[_alias] = _RASHI_BY_KEY[_slug]

ELEM_COLOR = dict(Agni="#FF6B35", Prithvi="#4ADE80", Vayu="#38BDF8", Jal="#60A5FA")

PLANETS = [
    dict(slug="surya", name="Surya", abbr="Su", en="Sun", color="#FFD166", glow="#FF8C00", r=1.25, orbit=0.0, speed=0.0, ring=False),
    dict(slug="chandra", name="Chandra", abbr="Ch", en="Moon", color="#E2E8F0", glow="#93C5FD", r=0.80, orbit=0.22, speed=0.72, ring=False),
    dict(slug="budha", name="Budha", abbr="Bu", en="Mercury", color="#4ADE80", glow="#22D3EE", r=0.68, orbit=0.33, speed=0.58, ring=False),
    dict(slug="shukra", name="Shukra", abbr="Sk", en="Venus", color="#FBCFE8", glow="#F472B6", r=0.84, orbit=0.45, speed=0.44, ring=False),
    dict(slug="mangal", name="Mangal", abbr="Ma", en="Mars", color="#FF5A4E", glow="#DC2626", r=0.78, orbit=0.57, speed=0.34, ring=False),
    dict(slug="guru", name="Guru", abbr="Gu", en="Jupiter", color="#FBBF24", glow="#F59E0B", r=1.18, orbit=0.70, speed=0.23, ring=False),
    dict(slug="shani", name="Shani", abbr="Sa", en="Saturn", color="#93C5FD", glow="#6366F1", r=1.02, orbit=0.84, speed=0.16, ring=True),
    dict(slug="rahu", name="Rahu", abbr="Ra", en="North Node", color="#818CF8", glow="#4338CA", r=0.72, orbit=0.95, speed=-0.12, ring=False, node=True),
    dict(slug="ketu", name="Ketu", abbr="Ke", en="South Node", color="#FB923C", glow="#7C2D12", r=0.66, orbit=0.95, speed=-0.12, ring=False, node=True, opp=True),
]
_PLANET_BY_KEY = {k: p for p in PLANETS for k in (p["slug"], p["name"].lower(), p["en"].lower(), p["abbr"].lower())}


def get_rashi(key):
    """Resolve a Rashi by slug, Hinglish alias, English name, Devanagari name, or 1..12 number."""
    if isinstance(key, dict):
        return key
    lk = key.strip().lower() if isinstance(key, str) else key
    if lk in _RASHI_BY_KEY:
        return _RASHI_BY_KEY[lk]
    if isinstance(key, str) and key.strip() in _RASHI_BY_KEY:
        return _RASHI_BY_KEY[key.strip()]
    raise KeyError(f"unknown rashi '{key}'. Expected 1..12 or mesha..meena / aries..pisces")


def get_planet(key):
    """Resolve a Navagraha planet by slug, Hinglish name, English name, or abbr."""
    if isinstance(key, dict):
        return key
    lk = key.strip().lower()
    if lk not in _PLANET_BY_KEY:
        raise KeyError(f"unknown planet '{key}'. Have: {[p['slug'] for p in PLANETS]}")
    return _PLANET_BY_KEY[lk]


# Normalized star maps (x, y in -0.78..0.78) + edges for constellation()
_CONSTELLATIONS = {
    "mesha": ([(-0.62, -0.08), (-0.18, -0.22), (0.34, -0.04), (0.58, 0.28)], [(0, 1), (1, 2), (2, 3)]),
    "vrishabha": ([(-0.65, -0.45), (-0.12, -0.06), (0.04, 0.14), (0.28, 0.08), (0.64, -0.32), (0.16, 0.48), (-0.36, 0.46)], [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (1, 6)]),
    "mithuna": ([(-0.34, -0.56), (-0.28, -0.10), (-0.24, 0.50), (0.30, -0.52), (0.26, -0.06), (0.34, 0.52)], [(0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (1, 4)]),
    "karka": ([(0.0, -0.02), (-0.06, -0.54), (-0.42, 0.42), (0.44, 0.34), (0.02, 0.18)], [(0, 1), (0, 4), (4, 2), (4, 3)]),
    "simha": ([(-0.48, -0.28), (-0.28, -0.54), (-0.02, -0.42), (-0.14, -0.12), (-0.42, 0.12), (0.22, 0.06), (0.58, 0.32), (0.26, 0.44)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 4), (3, 5)]),
    "kanya": ([(-0.56, -0.16), (-0.22, -0.28), (-0.06, 0.04), (0.26, -0.18), (0.56, -0.38), (0.18, 0.36), (-0.34, 0.42)], [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6), (6, 0)]),
    "tula": ([(0.0, -0.50), (-0.48, -0.08), (0.48, -0.06), (-0.26, 0.50), (0.28, 0.48)], [(0, 1), (0, 2), (1, 2), (1, 3), (2, 4)]),
    "vrishchika": ([(-0.46, -0.44), (-0.36, -0.18), (-0.44, 0.08), (-0.16, -0.14), (0.10, 0.02), (0.28, 0.32), (0.52, 0.46), (0.62, 0.24), (0.50, 0.08)], [(0, 1), (1, 2), (1, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8)]),
    "dhanu": ([(-0.52, 0.16), (-0.18, -0.32), (0.22, -0.26), (0.46, 0.16), (0.18, 0.46), (-0.20, 0.42), (0.04, -0.56)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (1, 6), (2, 6)]),
    "makara": ([(-0.56, -0.24), (-0.10, -0.16), (0.56, -0.30), (0.26, 0.28), (-0.08, 0.48), (-0.44, 0.16)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]),
    "kumbha": ([(-0.58, -0.28), (-0.28, -0.46), (-0.02, -0.14), (0.30, -0.22), (0.58, 0.02), (0.28, 0.38), (-0.18, 0.44)], [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6)]),
    "meena": ([(-0.54, -0.38), (-0.32, -0.14), (-0.06, 0.12), (0.22, 0.42), (0.48, 0.18), (0.30, -0.16), (0.04, -0.38)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)]),
}


# ====================================================================== COSMIC BACKGROUNDS
def cosmos(ctx, t, pal=None, stars=160, nebula=True, seed=7, shooting=True):
    """Deep animated cosmic sky with soft nebula clouds, twinkling stars, and optional shooting star."""
    p = PALETTES[pal] if pal else PALETTES[_ACTIVE_PAL]
    ctx.set_source(lin(0, 0, 0, H, [(0, p["SKY_TOP"]), (0.55, p["SKY_MID"]), (1, p["SKY_LOW"])]))
    ctx.rectangle(0, 0, W, H); ctx.fill()

    if nebula:
        sway = math.sin(t * 0.18) * W * 0.03
        for cx, cy, rr, col, al in (
            (W * 0.24 + sway, H * 0.30, max(W, H) * 0.42, p["NEB_A"], 0.26),
            (W * 0.78 - sway, H * 0.62, max(W, H) * 0.40, p["NEB_B"], 0.20),
            (W * 0.50, H * 0.85, max(W, H) * 0.35, p["NEB_C"], 0.14),
        ):
            ctx.set_source(rad(cx, cy, 0, rr, [(0, col, al), (0.55, col, al * 0.35), (1, col, 0)]))
            ctx.rectangle(0, 0, W, H); ctx.fill()

    # Deterministic starfield with subtle drift & twinkle
    r = rng(seed)
    for i in range(stars):
        sx = (r.random() * W + t * (0.8 + (i % 5) * 0.35)) % W
        sy = r.random() * H
        sr = 0.8 + (r.random() ** 2.4) * 3.0
        tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * (1.2 + r.random() * 2.4) + i * 1.7))
        col = p["GOLD_LT"] if i % 7 == 0 else (p["CYAN"] if i % 11 == 0 else "#FFFFFF")
        src(ctx, col, tw * (0.55 + 0.45 * min(1, sr / 2.6)))
        ctx.arc(sx, sy, sr, 0, TAU); ctx.fill()
        if sr > 2.6 and tw > 0.78:
            ctx.save(); ctx.set_line_width(1.2)
            fl = sr * 3.2 * tw
            ctx.move_to(sx - fl, sy); ctx.line_to(sx + fl, sy)
            ctx.move_to(sx, sy - fl); ctx.line_to(sx, sy + fl)
            ctx.stroke(); ctx.restore()

    if shooting:
        cyc = (t + 2.2) % 7.5
        if cyc < 1.1:
            k = cyc / 1.1
            hx = lerp(W * 0.12, W * 0.86, k)
            hy = lerp(H * 0.14, H * 0.38, k)
            tx, ty = hx - W * 0.10, hy - H * 0.032
            al = math.sin(k * math.pi) * 0.85
            ctx.save()
            ctx.set_source(lin(tx, ty, hx, hy, [(0, p["CYAN"], 0), (0.7, p["GOLD_LT"], al * 0.5), (1, "#FFFFFF", al)]))
            ctx.set_line_width(3.0); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(tx, ty); ctx.line_to(hx, hy); ctx.stroke()
            ctx.restore()


def yantra_bg(ctx, cx, cy, r, t, a=0.14, color=None, rot_speed=-0.035):
    """Slowly rotating sacred geometry backdrop (lotus rings + interlocking triangles)."""
    col = color or GOLD
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(t * rot_speed)
    ctx.set_line_width(max(1.2, r * 0.004))
    for k in (1.0, 0.82, 0.62, 0.42):
        src(ctx, col, a * (0.9 if k == 1.0 else 0.65))
        ctx.arc(0, 0, r * k, 0, TAU); ctx.stroke()
    # 12 lotus petals
    src(ctx, col, a * 0.65)
    for i in range(12):
        ang = i * TAU / 12
        ctx.save(); ctx.rotate(ang)
        ctx.move_to(0, -r * 0.62)
        ctx.curve_to(r * 0.13, -r * 0.72, r * 0.10, -r * 0.80, 0, -r * 0.82)
        ctx.curve_to(-r * 0.10, -r * 0.80, -r * 0.13, -r * 0.72, 0, -r * 0.62)
        ctx.stroke(); ctx.restore()
    # Two interlocking triangles (Shatkona)
    for sign in (1, -1):
        src(ctx, col, a * 0.85)
        for j in range(3):
            ang = sign * (-math.pi / 2) + j * TAU / 3
            px, py = math.cos(ang) * r * 0.56, math.sin(ang) * r * 0.56
            if j == 0: ctx.move_to(px, py)
            else: ctx.line_to(px, py)
        ctx.close_path(); ctx.stroke()
    ctx.restore()


# ====================================================================== 12 CUSTOM VECTOR RASHI ICONS
def _stroke_glow(ctx, col, lw, glow=True, a=1.0):
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if glow:
        src(ctx, col, 0.24 * a); ctx.set_line_width(lw * 3.4); ctx.stroke_preserve()
    src(ctx, col, a); ctx.set_line_width(lw); ctx.stroke()


def rashi_icon(ctx, cx, cy, r, rashi, t=0.0, u=1.0, color=None, glow=True, fill_alpha=0.22):
    """Draw a crisp classical vector emblem for any of the 12 Rashis (Mesha..Meena).
    All human-named signs use respectful symbolic iconography (no deity depictions)."""
    if u <= 0.01 or r <= 1:
        return
    R = get_rashi(rashi)
    slug = R["slug"]
    col = color or R["color"]
    alt = R["color_alt"]
    sc = back_out(u)
    lw = max(1.8, r * 0.055)
    pulse_a = 0.86 + 0.14 * math.sin(t * 2.4)

    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(sc, sc)

    if glow:
        ctx.set_source(rad(0, 0, r * 0.05, r * 1.15, [(0, col, 0.28 * pulse_a * u), (0.6, col, 0.09 * u), (1, col, 0)]))
        ctx.arc(0, 0, r * 1.15, 0, TAU); ctx.fill()

    # Scale normalized unit [-1..1] to r * 0.88
    s = r * 0.88
    ctx.scale(s, s)
    nlw = lw / s

    if slug == "mesha":
        # Charging Ram (Bheda) side silhouette with spiral horns & curled fleece
        ctx.move_to(-0.78, 0.14)
        ctx.curve_to(-0.78, -0.18, -0.50, -0.34, -0.12, -0.26)
        ctx.curve_to(0.16, -0.22, 0.30, -0.44, 0.44, -0.42)
        ctx.curve_to(0.62, -0.40, 0.78, -0.20, 0.80, -0.06)   # snout
        ctx.curve_to(0.76, 0.08, 0.56, 0.12, 0.42, 0.10)      # jaw
        ctx.curve_to(0.36, 0.30, 0.26, 0.44, 0.24, 0.68)      # front leg forward
        ctx.line_to(0.10, 0.68); ctx.line_to(0.14, 0.36)
        ctx.curve_to(-0.04, 0.34, -0.28, 0.34, -0.42, 0.30)   # belly
        ctx.line_to(-0.34, 0.68); ctx.line_to(-0.48, 0.68); ctx.line_to(-0.56, 0.28)  # back leg
        ctx.curve_to(-0.68, 0.36, -0.82, 0.34, -0.88, 0.22)   # tail curl
        ctx.close_path()
        src(ctx, col, fill_alpha * u); ctx.fill_preserve()
        _stroke_glow(ctx, col, nlw, glow, u)
        # Signature spiral ram horn
        ctx.new_path()
        ctx.move_to(0.46, -0.40)
        ctx.curve_to(0.28, -0.78, -0.18, -0.74, -0.16, -0.36)
        ctx.curve_to(-0.14, -0.10, 0.14, -0.06, 0.20, -0.24)
        ctx.curve_to(0.24, -0.36, 0.10, -0.44, 0.04, -0.34)
        _stroke_glow(ctx, alt, nlw * 1.15, glow, u)
        # Eye dot
        src(ctx, GOLD_LT, u); ctx.arc(0.54, -0.22, 0.045, 0, TAU); ctx.fill()

    elif slug == "vrishabha":
        # Powerful Bull head with wide crescent horns & nose ring
        ctx.move_to(-0.38, -0.16)
        ctx.curve_to(-0.42, 0.24, -0.28, 0.54, 0.0, 0.60)
        ctx.curve_to(0.28, 0.54, 0.42, 0.24, 0.38, -0.16)
        ctx.curve_to(0.20, -0.28, -0.20, -0.28, -0.38, -0.16)
        ctx.close_path()
        src(ctx, col, fill_alpha * u); ctx.fill_preserve()
        _stroke_glow(ctx, col, nlw, glow, u)
        # Wide sweeping bull horns
        for side in (-1, 1):
            ctx.new_path()
            ctx.move_to(side * 0.28, -0.22)
            ctx.curve_to(side * 0.72, -0.28, side * 0.88, -0.58, side * 0.62, -0.82)
            ctx.curve_to(side * 0.58, -0.56, side * 0.46, -0.40, side * 0.20, -0.28)
            _stroke_glow(ctx, alt, nlw * 1.05, glow, u)
        # Ears
        for side in (-1, 1):
            ctx.new_path()
            ctx.move_to(side * 0.38, -0.10); ctx.line_to(side * 0.62, -0.02); ctx.line_to(side * 0.40, 0.12)
            _stroke_glow(ctx, col, nlw * 0.8, False, u)
        # Nose ring
        ctx.new_path(); ctx.arc(0, 0.56, 0.14, -0.35 * math.pi, 1.35 * math.pi)
        _stroke_glow(ctx, GOLD_LT, nlw * 0.9, glow, u)
        src(ctx, GOLD_LT, u)
        ctx.arc(-0.16, 0.08, 0.045, 0, TAU); ctx.arc(0.16, 0.08, 0.045, 0, TAU); ctx.fill()

    elif slug == "mithuna":
        # Symmetrical Twin Pillars joined by curved celestial arches & twin stars
        for y in (-0.56, 0.56):
            ctx.new_path()
            ctx.move_to(-0.62, y)
            ctx.curve_to(-0.22, y + (-0.16 if y < 0 else 0.16), 0.22, y + (-0.16 if y < 0 else 0.16), 0.62, y)
            _stroke_glow(ctx, col, nlw * 1.25, glow, u)
        for x in (-0.28, 0.28):
            ctx.new_path()
            ctx.move_to(x, -0.58); ctx.line_to(x, 0.58)
            _stroke_glow(ctx, alt, nlw * 1.3, glow, u)
        # Mirror orbit stars
        for x in (-0.28, 0.28):
            src(ctx, GOLD_LT, u); ctx.arc(x, 0.0, 0.09, 0, TAU); ctx.fill()
        ctx.new_path(); ctx.arc(0, 0, 0.44, 0.22, math.pi - 0.22)
        _stroke_glow(ctx, GOLD_LT, nlw * 0.7, False, 0.65 * u)
        ctx.new_path(); ctx.arc(0, 0, 0.44, math.pi + 0.22, TAU - 0.22)
        _stroke_glow(ctx, GOLD_LT, nlw * 0.7, False, 0.65 * u)

    elif slug == "karka":
        # Crab shell + curved pincer claws + 3 pairs of segmented legs
        ctx.save(); ctx.scale(1.0, 0.74)
        ctx.arc(0, 0.22, 0.46, 0, TAU)
        src(ctx, col, fill_alpha * 1.2 * u); ctx.fill_preserve()
        _stroke_glow(ctx, col, nlw * 1.1, glow, u)
        ctx.restore()
        # Raised pincers
        for side in (-1, 1):
            ctx.new_path()
            ctx.move_to(side * 0.34, -0.02)
            ctx.curve_to(side * 0.64, -0.22, side * 0.62, -0.58, side * 0.32, -0.68)
            ctx.curve_to(side * 0.16, -0.62, side * 0.18, -0.44, side * 0.34, -0.46)
            ctx.curve_to(side * 0.28, -0.34, side * 0.44, -0.30, side * 0.46, -0.46)
            _stroke_glow(ctx, alt, nlw * 1.05, glow, u)
            # 3 side legs
            for j in range(3):
                ly = 0.10 + j * 0.16
                ctx.new_path()
                ctx.move_to(side * 0.44, ly)
                ctx.line_to(side * (0.76 - j * 0.05), ly + 0.10)
                ctx.line_to(side * (0.82 - j * 0.08), ly + 0.28)
                _stroke_glow(ctx, col, nlw * 0.85, False, u)
        src(ctx, GOLD_LT, u)
        ctx.arc(-0.14, -0.10, 0.045, 0, TAU); ctx.arc(0.14, -0.10, 0.045, 0, TAU); ctx.fill()

    elif slug == "simha":
        # Lion head with radiant golden mane starburst
        for i in range(12):
            ang = i * TAU / 12 + math.sin(t * 1.5 + i) * 0.02
            ctx.new_path()
            r0, r1 = 0.48, 0.86 if i % 2 == 0 else 0.72
            ctx.move_to(math.cos(ang - 0.16) * r0, math.sin(ang - 0.16) * r0)
            ctx.line_to(math.cos(ang) * r1, math.sin(ang) * r1)
            ctx.line_to(math.cos(ang + 0.16) * r0, math.sin(ang + 0.16) * r0)
            src(ctx, alt, 0.22 * u); ctx.fill_preserve()
            _stroke_glow(ctx, alt, nlw * 0.75, glow, u)
        # Inner proud face shield
        ctx.new_path()
        ctx.move_to(-0.34, -0.26); ctx.curve_to(0, -0.44, 0, -0.44, 0.34, -0.26)
        ctx.curve_to(0.42, 0.14, 0.26, 0.42, 0, 0.52)
        ctx.curve_to(-0.26, 0.42, -0.42, 0.14, -0.34, -0.26)
        ctx.close_path()
        src(ctx, col, fill_alpha * 1.2 * u); ctx.fill_preserve()
        _stroke_glow(ctx, col, nlw * 1.05, glow, u)
        # Nose & eyes
        src(ctx, GOLD_LT, u)
        ctx.arc(-0.15, -0.02, 0.045, 0, TAU); ctx.arc(0.15, -0.02, 0.045, 0, TAU); ctx.fill()
        ctx.new_path(); ctx.move_to(-0.08, 0.16); ctx.line_to(0.08, 0.16); ctx.line_to(0, 0.26); ctx.close_path()
        src(ctx, GOLD_LT, u); ctx.fill()

    elif slug == "kanya":
        # Golden Wheat Sheaf tied with ribbon + bright star above
        ctx.move_to(0, 0.70); ctx.line_to(0, -0.64)
        _stroke_glow(ctx, col, nlw * 1.15, glow, u)
        for k in range(5):
            yy = 0.28 - k * 0.19
            for side in (-1, 1):
                ctx.new_path()
                ctx.save(); ctx.translate(side * 0.16, yy); ctx.rotate(side * 0.55)
                ctx.scale(0.14, 0.065); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
                src(ctx, alt, 0.28 * u); ctx.fill_preserve()
                _stroke_glow(ctx, alt, nlw * 0.72, glow, u)
        # Flaring stems left/right
        for side in (-1, 1):
            ctx.new_path()
            ctx.move_to(0, 0.34); ctx.curve_to(side * 0.34, 0.12, side * 0.52, -0.18, side * 0.58, -0.52)
            _stroke_glow(ctx, col, nlw * 0.85, False, u)
        # Ribbon tie
        ctx.new_path()
        ctx.move_to(-0.24, 0.34); ctx.line_to(0.24, 0.34)
        _stroke_glow(ctx, GOLD_LT, nlw * 1.2, glow, u)
        # Star crest
        src(ctx, GOLD_LT, u)
        for j in range(4):
            a = j * math.pi / 2
            ctx.move_to(math.cos(a) * 0.02, -0.78 + math.sin(a) * 0.02)
            ctx.line_to(math.cos(a) * 0.15, -0.78 + math.sin(a) * 0.15)
        ctx.set_line_width(nlw * 0.9); ctx.stroke()

    elif slug == "tula":
        # Balanced brass scales (Taraju) with gentle sway
        sw = math.sin(t * 1.2) * 0.06
        ctx.move_to(0, -0.64); ctx.line_to(0, 0.66)
        ctx.move_to(-0.34, 0.66); ctx.line_to(0.34, 0.66)
        _stroke_glow(ctx, col, nlw * 1.15, glow, u)
        ctx.save(); ctx.translate(0, -0.46); ctx.rotate(sw)
        ctx.new_path(); ctx.move_to(-0.68, 0); ctx.line_to(0.68, 0)
        _stroke_glow(ctx, alt, nlw * 1.25, glow, u)
        for side in (-1, 1):
            px = side * 0.62
            ctx.new_path()
            ctx.move_to(px, 0); ctx.line_to(px - 0.18, 0.50)
            ctx.move_to(px, 0); ctx.line_to(px + 0.18, 0.50)
            _stroke_glow(ctx, col, nlw * 0.72, False, u)
            ctx.new_path(); ctx.arc(px, 0.50, 0.22, 0, math.pi)
            src(ctx, alt, 0.26 * u); ctx.fill_preserve()
            _stroke_glow(ctx, alt, nlw * 1.0, glow, u)
        ctx.restore()
        src(ctx, GOLD_LT, u); ctx.arc(0, -0.46, 0.08, 0, TAU); ctx.fill()

    elif slug == "vrishchika":
        # Crisp Scorpion with sleek body, symmetrical pincers, 3 pairs of legs & high arched stinger
        ctx.new_path()
        ctx.move_to(0.0, -0.22)
        ctx.curve_to(0.20, -0.22, 0.24, 0.10, 0.14, 0.34)
        ctx.curve_to(0.04, 0.46, -0.04, 0.46, -0.14, 0.34)
        ctx.curve_to(-0.24, 0.10, -0.20, -0.22, 0.0, -0.22)
        ctx.close_path()
        src(ctx, col, fill_alpha * 1.4 * u); ctx.fill_preserve()
        _stroke_glow(ctx, col, nlw * 1.0, glow, u)
        # Segmented arched tail curling gracefully right & up
        ctx.new_path()
        ctx.move_to(0.0, 0.42)
        ctx.curve_to(0.18, 0.68, 0.62, 0.56, 0.66, 0.12)
        ctx.curve_to(0.68, -0.22, 0.50, -0.48, 0.28, -0.58)
        _stroke_glow(ctx, col, nlw * 1.4, glow, u)
        # Sharp stinger tip
        ctx.new_path()
        ctx.move_to(0.30, -0.58); ctx.line_to(0.10, -0.74); ctx.line_to(0.36, -0.46); ctx.close_path()
        src(ctx, alt, u); ctx.fill()
        # Symmetrical front pincers
        for side in (-1, 1):
            ctx.new_path()
            ctx.move_to(side * 0.12, -0.18)
            ctx.curve_to(side * 0.44, -0.34, side * 0.50, -0.60, side * 0.28, -0.74)
            ctx.move_to(side * 0.28, -0.74)
            ctx.curve_to(side * 0.22, -0.58, side * 0.34, -0.52, side * 0.42, -0.64)
            _stroke_glow(ctx, alt, nlw * 1.0, glow, u)
            # 3 side legs
            for j in range(3):
                ly = -0.02 + j * 0.16
                ctx.new_path()
                ctx.move_to(side * 0.18, ly)
                ctx.line_to(side * (0.42 + j * 0.03), ly + 0.06)
                ctx.line_to(side * (0.50 + j * 0.02), ly + 0.20)
                _stroke_glow(ctx, col, nlw * 0.72, False, u)

    elif slug == "dhanu":
        # Drawn Bow & Arrow pointed boldly up-right toward destiny
        ctx.save(); ctx.rotate(-math.pi / 4)
        # Curved bow arc
        ctx.new_path(); ctx.arc(-0.24, 0, 0.68, -1.08, 1.08)
        _stroke_glow(ctx, col, nlw * 1.45, glow, u)
        # Bowstring
        sx0, sy0 = -0.24 + math.cos(-1.08) * 0.68, math.sin(-1.08) * 0.68
        sx1, sy1 = -0.24 + math.cos(1.08) * 0.68, math.sin(1.08) * 0.68
        ctx.new_path(); ctx.move_to(sx0, sy0); ctx.line_to(-0.46, 0); ctx.line_to(sx1, sy1)
        _stroke_glow(ctx, GOLD_LT, nlw * 0.68, False, 0.8 * u)
        # Arrow shaft
        ctx.new_path(); ctx.move_to(-0.58, 0); ctx.line_to(0.76, 0)
        _stroke_glow(ctx, alt, nlw * 1.15, glow, u)
        # Arrowhead
        ctx.new_path(); ctx.move_to(0.86, 0); ctx.line_to(0.60, -0.16); ctx.line_to(0.64, 0); ctx.line_to(0.60, 0.16); ctx.close_path()
        src(ctx, GOLD_LT, u); ctx.fill()
        # Fletching
        for sgn in (-1, 1):
            ctx.new_path(); ctx.move_to(-0.46, 0); ctx.line_to(-0.66, sgn * 0.14)
            _stroke_glow(ctx, alt, nlw * 0.75, False, u)
        ctx.restore()

    elif slug == "makara":
        # Makara (Sea-Goat): horned goat forebody sweeping into curled fish tail
        ctx.new_path()
        ctx.move_to(-0.56, -0.34)
        ctx.curve_to(-0.34, -0.44, -0.12, -0.30, -0.02, -0.06)
        ctx.curve_to(0.10, 0.22, 0.26, 0.44, 0.56, 0.34)
        ctx.curve_to(0.76, 0.26, 0.82, -0.06, 0.60, -0.20)
        ctx.curve_to(0.42, -0.30, 0.30, -0.10, 0.42, 0.08)
        _stroke_glow(ctx, col, nlw * 1.35, glow, u)
        # Goat horns
        ctx.new_path()
        ctx.move_to(-0.38, -0.34); ctx.curve_to(-0.28, -0.74, -0.62, -0.78, -0.72, -0.52)
        _stroke_glow(ctx, alt, nlw * 1.05, glow, u)
        # Tail fin fan
        ctx.new_path()
        ctx.move_to(0.54, -0.16); ctx.line_to(0.84, -0.42); ctx.line_to(0.78, -0.12); ctx.close_path()
        src(ctx, alt, 0.55 * u); ctx.fill_preserve()
        _stroke_glow(ctx, alt, nlw * 0.85, glow, u)
        # Front goat chest/leg
        ctx.new_path(); ctx.move_to(-0.52, -0.28); ctx.line_to(-0.74, -0.10); ctx.line_to(-0.48, 0.02); ctx.line_to(-0.44, 0.42)
        _stroke_glow(ctx, col, nlw * 1.05, glow, u)
        src(ctx, GOLD_LT, u); ctx.arc(-0.48, -0.24, 0.045, 0, TAU); ctx.fill()

    elif slug == "kumbha":
        # Ornate Water Pitcher (Kalash/Kumbh) pouring shimmering wave streams
        ctx.save(); ctx.translate(-0.14, -0.18); ctx.rotate(0.42)
        ctx.new_path()
        ctx.move_to(-0.24, -0.44); ctx.line_to(0.24, -0.44)
        ctx.line_to(0.18, -0.26)
        ctx.curve_to(0.48, -0.06, 0.44, 0.42, 0.0, 0.48)
        ctx.curve_to(-0.44, 0.42, -0.48, -0.06, -0.18, -0.26)
        ctx.close_path()
        src(ctx, col, fill_alpha * 1.3 * u); ctx.fill_preserve()
        _stroke_glow(ctx, col, nlw * 1.15, glow, u)
        ctx.restore()
        # Flowing water wave streams pouring rightward & below
        for j in range(3):
            yy = 0.24 + j * 0.20
            ctx.new_path()
            for k in range(24):
                xx = -0.68 + k * (1.36 / 23)
                wy = yy + math.sin(xx * 6.5 - t * 3.2 + j * 1.1) * 0.075
                if k == 0: ctx.move_to(xx, wy)
                else: ctx.line_to(xx, wy)
            _stroke_glow(ctx, alt if j == 1 else col, nlw * (1.0 - j * 0.16), glow and j == 0, u * (0.95 - j * 0.15))

    elif slug == "meena":
        # Twin Fishes (Meen) swimming gracefully in a yin-yang circle with connecting cord
        for ang_off, fcol in ((0.0, col), (math.pi, alt)):
            ctx.save(); ctx.rotate(ang_off + math.sin(t * 1.8) * 0.05)
            # Curved fish body along upper arc
            ctx.new_path()
            ctx.move_to(-0.44, -0.24)
            ctx.curve_to(-0.14, -0.62, 0.34, -0.58, 0.50, -0.22)
            ctx.curve_to(0.24, -0.28, -0.10, -0.28, -0.44, -0.24)
            ctx.close_path()
            src(ctx, fcol, fill_alpha * 1.3 * u); ctx.fill_preserve()
            _stroke_glow(ctx, fcol, nlw * 1.1, glow, u)
            # Tail fork
            ctx.new_path()
            ctx.move_to(-0.42, -0.24); ctx.line_to(-0.68, -0.44); ctx.line_to(-0.56, -0.14); ctx.line_to(-0.74, 0.02); ctx.close_path()
            src(ctx, fcol, 0.35 * u); ctx.fill_preserve()
            _stroke_glow(ctx, fcol, nlw * 0.8, False, u)
            # Eye
            src(ctx, GOLD_LT, u); ctx.arc(0.30, -0.34, 0.045, 0, TAU); ctx.fill()
            ctx.restore()
        # Connecting silver-gold cord between tails
        ctx.new_path()
        ctx.move_to(-0.54, -0.14)
        ctx.curve_to(-0.10, 0.08, 0.10, -0.08, 0.54, 0.14)
        _stroke_glow(ctx, GOLD_LT, nlw * 0.72, glow, 0.78 * u)

    ctx.restore()


# ====================================================================== ROTATING ZODIAC WHEEL
def zodiac_wheel(ctx, cx, cy, r, t, active=None, rot_speed=0.04, u=1.0, show_labels=True, show_icons=True):
    """Rotating 12-sector Rashi Chakra mandala with degree ticks, lotus center, icons, and active highlight."""
    if u <= 0.01 or r <= 10:
        return
    act_num = get_rashi(active)["num"] if active is not None else None
    sc = 0.88 + 0.12 * ease_out(u, 3)

    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(sc, sc)

    # Outer aura glow
    ctx.set_source(rad(0, 0, r * 0.55, r * 1.18, [(0, GOLD, 0.18 * u), (0.65, NEB_A, 0.10 * u), (1, GOLD, 0)]))
    ctx.arc(0, 0, r * 1.18, 0, TAU); ctx.fill()

    rot = t * rot_speed
    ctx.save(); ctx.rotate(rot)

    # Concentric ring structure
    r_out, r_mid, r_in, r_core = r, r * 0.76, r * 0.48, r * 0.24
    ctx.set_source(rad(0, 0, 0, r_out, [(0, CARD_BG, 0.82 * u), (0.78, SKY_MID, 0.62 * u), (1, CARD_BG, 0.88 * u)]))
    ctx.arc(0, 0, r_out, 0, TAU); ctx.fill()

    # Degree tick marks (every 5° and bold every 30°)
    for deg in range(0, 360, 5):
        ang = math.radians(deg)
        major = deg % 30 == 0
        ln = r * (0.045 if major else 0.022)
        src(ctx, GOLD_LT if major else GOLD, (0.85 if major else 0.36) * u)
        ctx.set_line_width(max(1.0, r * (0.005 if major else 0.0024)))
        ctx.move_to(math.cos(ang) * (r_out - ln), math.sin(ang) * (r_out - ln))
        ctx.line_to(math.cos(ang) * r_out, math.sin(ang) * r_out)
        ctx.stroke()

    # 12 Rashi sectors
    step = TAU / 12
    for i, R in enumerate(RASHIS):
        a0 = -math.pi / 2 + i * step - step / 2
        a1 = a0 + step
        am = (a0 + a1) / 2
        is_act = R["num"] == act_num
        ctx.new_path()
        ctx.arc(0, 0, r_out * 0.96, a0, a1)
        ctx.arc_negative(0, 0, r_in, a1, a0)
        ctx.close_path()
        fill_c = R["color"] if is_act else ELEM_COLOR[R["element"]]
        src(ctx, fill_c, (0.34 if is_act else 0.065) * u); ctx.fill_preserve()
        src(ctx, GOLD_LT if is_act else GOLD, (0.95 if is_act else 0.32) * u)
        ctx.set_line_width(max(1.2, r * (0.007 if is_act else 0.0026)))
        ctx.stroke()

        # Icon inside ring
        if show_icons:
            ix = math.cos(am) * ((r_mid + r_in) * 0.50)
            iy = math.sin(am) * ((r_mid + r_in) * 0.50)
            ctx.save(); ctx.translate(ix, iy); ctx.rotate(am + math.pi / 2)
            rashi_icon(ctx, 0, 0, r * (0.11 if is_act else 0.088), R, t, u=u,
                       color=GOLD_LT if is_act else R["color"], glow=is_act, fill_alpha=0.25 if is_act else 0.16)
            ctx.restore()

        # Hinglish name near outer band (auto-flipped upright on lower half of wheel)
        if show_labels:
            lx = math.cos(am) * (r_out * 0.858)
            ly = math.sin(am) * (r_out * 0.858)
            disp_ang = (am + rot) % TAU
            flip = math.pi * 0.06 < disp_ang < math.pi * 0.94
            ctx.save(); ctx.translate(lx, ly); ctx.rotate(am + math.pi / 2 + (math.pi if flip else 0))
            lfs = max(13, r * 0.044)
            text(ctx, R["name"].upper(), 0, lfs * 0.34, lfs,
                 GOLD_LT if is_act else TEXT, "cond", align="center", bold=True, a=u * (1.0 if is_act else 0.90))
            ctx.restore()

    # Gold framing circles
    for rr, lw, al in ((r_out, 0.008, 0.92), (r_out * 0.96, 0.003, 0.55), (r_mid, 0.0035, 0.45), (r_in, 0.006, 0.85), (r_core, 0.004, 0.65)):
        src(ctx, GOLD, al * u); ctx.set_line_width(max(1.2, r * lw))
        ctx.arc(0, 0, rr, 0, TAU); ctx.stroke()

    # Counter-rotating inner lotus core
    ctx.restore()
    ctx.save(); ctx.rotate(-rot * 1.4)
    src(ctx, GOLD, 0.55 * u); ctx.set_line_width(max(1.1, r * 0.0035))
    for i in range(8):
        ang = i * TAU / 8
        ctx.save(); ctx.rotate(ang)
        ctx.move_to(0, -r_core)
        ctx.curve_to(r_core * 0.48, -r_core * 0.88, r_core * 0.42, -r_in * 0.85, 0, -r_in * 0.94)
        ctx.curve_to(-r_core * 0.42, -r_in * 0.85, -r_core * 0.48, -r_core * 0.88, 0, -r_core)
        src(ctx, GOLD, 0.10 * u); ctx.fill_preserve()
        src(ctx, GOLD_LT, 0.55 * u); ctx.stroke()
        ctx.restore()
    ctx.restore()

    # Glowing center bindu
    ctx.set_source(rad(0, 0, 0, r_core * 0.92, [(0, GOLD_LT, 0.9 * u), (0.35, ACCENT, 0.45 * u), (1, ACCENT, 0)]))
    ctx.arc(0, 0, r_core * 0.92, 0, TAU); ctx.fill()

    ctx.restore()


# ====================================================================== PLANETARY ORBITS & CONSTELLATION
def orbit_system(ctx, cx, cy, r, t, highlight=None, u=1.0, show_labels=True):
    """Animated Navagraha planetary system orbiting Surya with Saturn rings, Rahu/Ketu node arcs,
    and legible pill-backed labels kept strictly inside radius r."""
    if u <= 0.01 or r <= 10:
        return
    hl = get_planet(highlight)["slug"] if highlight else None
    max_o = r * 0.84   # keep 16% margin inside r so outer planets & labels never clip
    ey = 0.60
    # Well-separated starting angles (radians) so planets never bunch up
    start_ang = [0.0, 2.55, 0.95, 4.15, 5.18, 0.35, 1.98, 3.55, 3.55 + math.pi]

    ctx.save(); ctx.translate(cx, cy)
    for P in PLANETS:
        if P["orbit"] <= 0 or P.get("opp"):
            continue
        rx = max_o * P["orbit"]
        is_hl = P["slug"] == hl
        ctx.save()
        if P.get("node"):
            ctx.set_dash([6, 8])
        src(ctx, P["color"] if is_hl else GOLD, (0.70 if is_hl else 0.22) * u)
        ctx.set_line_width(max(1.1, r * (0.006 if is_hl else 0.0025)))
        ctx.save(); ctx.scale(1, ey); ctx.arc(0, 0, rx, 0, TAU); ctx.restore(); ctx.stroke()
        ctx.restore()

    # Draw planets & collect pill-backed labels
    lfs = max(16, min(24, r * 0.056))
    for i, P in enumerate(PLANETS):
        is_hl = P["slug"] == hl
        if P["orbit"] <= 0:
            px, py = 0.0, 0.0
        else:
            ang = t * P["speed"] + start_ang[i]
            px = math.cos(ang) * max_o * P["orbit"]
            py = math.sin(ang) * max_o * P["orbit"] * ey
        pr = max(7.0, r * 0.044 * P["r"] * (1.24 if is_hl else 1.0))
        ctx.set_source(rad(px, py, pr * 0.2, pr * 2.6, [(0, P["glow"], (0.65 if is_hl else 0.35) * u), (1, P["glow"], 0)]))
        ctx.arc(px, py, pr * 2.6, 0, TAU); ctx.fill()
        if P.get("ring"):
            ctx.save(); ctx.translate(px, py); ctx.rotate(-0.30); ctx.scale(1, 0.32)
            src(ctx, GOLD_LT, 0.85 * u); ctx.set_line_width(max(2.0, pr * 0.30))
            ctx.arc(0, 0, pr * 1.85, 0, TAU); ctx.stroke(); ctx.restore()
        src(ctx, P["color"], u)
        ctx.arc(px, py, pr, 0, TAU); ctx.fill()
        if P.get("node"):
            ctx.save(); src(ctx, CARD_BG, 0.85 * u)
            ctx.arc(px + pr * 0.32, py - pr * 0.14, pr * 0.74, 0, TAU); ctx.fill(); ctx.restore()
        if show_labels:
            lbl = P["name"].upper()
            tw = text_w(ctx, lbl, "cond", lfs, bold=True)
            pw, ph = tw + 16, lfs + 8
            # Keep labels outward away from Surya; flip above at the bottom rim so nothing clips
            above = (py < -6 and py > -max_o * ey * 0.85) or (py > max_o * ey * 0.56)
            ly_top = (py - pr - ph - 6) if above else (py + pr + 6)
            lx_left = clamp(px - pw / 2, -r * 0.96, r * 0.96 - pw)
            rrect(ctx, lx_left, ly_top, pw, ph, ph / 2)
            src(ctx, CARD_BG, 0.86 * u); ctx.fill_preserve()
            src(ctx, P["color"] if is_hl else GOLD, (0.85 if is_hl else 0.35) * u); ctx.set_line_width(1.2); ctx.stroke()
            text(ctx, lbl, lx_left + pw / 2, ly_top + ph - 6, lfs,
                 GOLD_LT if is_hl else TEXT, "cond", align="center", bold=True, a=u)
    ctx.restore()


def constellation(ctx, cx, cy, r, t, rashi="mesha", u=1.0, color=None):
    """Draw glowing star-map constellation lines for any of the 12 Rashis."""
    if u <= 0.01:
        return
    R = get_rashi(rashi)
    pts, edges = _CONSTELLATIONS[R["slug"]]
    col = color or R["color_alt"]
    ctx.save(); ctx.translate(cx, cy)
    # Edges draw-on progressively with u
    total = max(1, len(edges))
    for i, (a, b) in enumerate(edges):
        k = seg(u, i / total * 0.75, (i + 1) / total * 0.75 + 0.15)
        if k <= 0:
            continue
        x0, y0 = pts[a][0] * r, pts[a][1] * r
        x1, y1 = lerp(x0, pts[b][0] * r, k), lerp(y0, pts[b][1] * r, k)
        src(ctx, col, 0.25 * u); ctx.set_line_width(max(3.5, r * 0.025))
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.stroke()
        src(ctx, col, 0.82 * u); ctx.set_line_width(max(1.4, r * 0.008))
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.stroke()
    # Star nodes
    for i, (nx, ny) in enumerate(pts):
        px, py = nx * r, ny * r
        tw = 0.72 + 0.28 * math.sin(t * 2.8 + i * 1.4)
        sr = max(3.5, r * 0.026 * (1.2 if i == 0 else 1.0))
        ctx.set_source(rad(px, py, 0, sr * 3.8, [(0, "#FFFFFF", tw * u), (0.35, col, 0.55 * tw * u), (1, col, 0)]))
        ctx.arc(px, py, sr * 3.8, 0, TAU); ctx.fill()
        src(ctx, "#FFFFFF", u); ctx.arc(px, py, sr * 0.7, 0, TAU); ctx.fill()
    ctx.restore()


# ====================================================================== NORTH INDIAN KUNDLI CHART
def kundli(ctx, cx, cy, size, lagna=1, planets=None, u=1.0, highlight_houses=None, title=None):
    """Exact North Indian diamond Vedic birth chart (12 counter-clockwise fixed houses, rotating Rashi nums).
    planets: optional dict mapping house 1..12 -> list of planet keys/labels, e.g. {1: ['Su', 'Gu'], 7: ['Sa']}."""
    if u <= 0.01 or size <= 20:
        return
    lagna_num = get_rashi(lagna)["num"] if not isinstance(lagna, int) else ((lagna - 1) % 12) + 1
    hl_set = set(highlight_houses or ())
    half = size / 2
    x0, y0 = cx - half, cy - half
    q = size / 4
    sc = 0.90 + 0.10 * ease_out(u, 3)

    # Exact house polygons in normalized [0..4] grid coordinates
    # (0,0)=TL, (4,0)=TR, (4,4)=BR, (0,4)=BL, (2,2)=center
    polys = {
        1:  [(2, 0), (1, 1), (2, 2), (3, 1)],
        2:  [(0, 0), (2, 0), (1, 1)],
        3:  [(0, 0), (1, 1), (0, 2)],
        4:  [(0, 2), (1, 1), (2, 2), (1, 3)],
        5:  [(0, 2), (1, 3), (0, 4)],
        6:  [(0, 4), (1, 3), (2, 4)],
        7:  [(2, 4), (1, 3), (2, 2), (3, 3)],
        8:  [(2, 4), (3, 3), (4, 4)],
        9:  [(4, 4), (3, 3), (4, 2)],
        10: [(4, 2), (3, 3), (2, 2), (3, 1)],
        11: [(4, 2), (3, 1), (4, 0)],
        12: [(4, 0), (3, 1), (2, 0)],
    }
    # Approximate clean text anchor centers for each house in [0..4] (pulled slightly inward for triangle padding)
    centers = {
        1: (2.0, 1.0), 2: (1.0, 0.42), 3: (0.42, 1.0), 4: (1.0, 2.0),
        5: (0.42, 3.0), 6: (1.0, 3.58), 7: (2.0, 3.0), 8: (3.0, 3.58),
        9: (3.58, 3.0), 10: (3.0, 2.0), 11: (3.58, 1.0), 12: (3.0, 0.42),
    }
    rashi_pos = {
        1: (2.0, 1.62), 2: (1.0, 0.72), 3: (0.72, 1.0), 4: (1.62, 2.0),
        5: (0.72, 3.0), 6: (1.0, 3.28), 7: (2.0, 2.38), 8: (3.0, 3.28),
        9: (3.28, 3.0), 10: (2.38, 2.0), 11: (3.28, 1.0), 12: (3.0, 0.72),
    }

    ctx.save(); ctx.translate(cx, cy); ctx.scale(sc, sc); ctx.translate(-cx, -cy)

    # Outer backing card with glow
    pad = max(14, size * 0.04)
    rrect(ctx, x0 - pad, y0 - pad, size + pad * 2, size + pad * 2, 16)
    src(ctx, CARD_BG, 0.90 * u); ctx.fill_preserve()
    src(ctx, GOLD, 0.45 * u); ctx.set_line_width(2.5); ctx.stroke()

    # Fill highlighted houses
    for h in range(1, 13):
        pts = [(x0 + gx * q, y0 + gy * q) for gx, gy in polys[h]]
        ctx.new_path()
        for idx, (px, py) in enumerate(pts):
            if idx == 0: ctx.move_to(px, py)
            else: ctx.line_to(px, py)
        ctx.close_path()
        if h in hl_set:
            src(ctx, GOLD, 0.24 * u); ctx.fill()
        elif h in (1, 4, 7, 10):
            src(ctx, NEB_A, 0.08 * u); ctx.fill()

    # Frame & diamond geometry lines
    lw = max(2.2, size * 0.0065)
    src(ctx, GOLD, 0.95 * u); ctx.set_line_width(lw)
    ctx.rectangle(x0, y0, size, size); ctx.stroke()
    ctx.set_line_width(lw * 0.85)
    ctx.move_to(x0, y0); ctx.line_to(x0 + size, y0 + size)
    ctx.move_to(x0 + size, y0); ctx.line_to(x0, y0 + size)
    ctx.move_to(cx, y0); ctx.line_to(x0 + size, cy)
    ctx.line_to(cx, y0 + size); ctx.line_to(x0, cy); ctx.close_path()
    ctx.stroke()

    # Rashi numbers + planets
    num_fs = max(14, size * 0.044)
    pl_fs = max(16, size * 0.050)
    for h in range(1, 13):
        rnum = ((lagna_num - 1 + h - 1) % 12) + 1
        rx_, ry_ = x0 + rashi_pos[h][0] * q, y0 + rashi_pos[h][1] * q
        text(ctx, str(rnum), rx_, ry_ + num_fs * 0.32, num_fs, GOLD_LT if h in hl_set else MUTED, "mono", align="center", bold=True, a=u)
        if planets and h in planets:
            items = planets[h]
            label = " ".join(str(x) for x in items) if isinstance(items, (list, tuple)) else str(items)
            px_, py_ = x0 + centers[h][0] * q, y0 + centers[h][1] * q
            text(ctx, label, px_, py_ + pl_fs * 0.32, pl_fs, GOOD if h in hl_set else TEXT, "cond", align="center", bold=True, a=u,
                 shadow=("#000000", 0, 2, 0.55))

    if title:
        tfs = max(26, size * 0.068)
        text(ctx, title.upper(), cx, y0 - pad - max(22, size * 0.055), tfs, GOLD_LT, "display", align="center", track=0.05, a=u,
             shadow=("#000000", 0, 3, 0.55))
    ctx.restore()


# ====================================================================== YOUTUBE / SHORTS CARDS & METERS
def transit_banner(ctx, title, sub="", u=1.0, y=None, color=None):
    """Bold, high-legibility golden header banner for Gochar, Dashas, or Aaj Ka Rashifal hooks.
    Uses generous vertical padding + Anton display type + divider line so text never crowds or clips."""
    if u <= 0.01:
        return
    col = color or GOLD
    portrait = H > W
    bh = (156 if sub else 100) if not portrait else (164 if sub else 106)
    min_y = bh / 2 + (32 if portrait else 24)
    by = max(min_y, y if y is not None else (H * 0.095 if portrait else H * 0.105))
    bw = min(W * 0.90, 1280 if not portrait else 960)
    slide = (1 - ease_out(u, 3)) * -24
    ctx.save(); ctx.translate(0, slide)
    rrect(ctx, W / 2 - bw / 2, by - bh / 2, bw, bh, 20)
    src(ctx, CARD_BG, 0.90 * u); ctx.fill_preserve()
    src(ctx, col, 0.90 * u); ctx.set_line_width(3.2); ctx.stroke()
    # Accent diamond corners
    for dx in (-bw / 2 + 30, bw / 2 - 30):
        src(ctx, col, u)
        ctx.move_to(W / 2 + dx, by - 10); ctx.line_to(W / 2 + dx + 10, by)
        ctx.line_to(W / 2 + dx, by + 10); ctx.line_to(W / 2 + dx - 10, by); ctx.close_path(); ctx.fill()
    t_fs = min(56 if not portrait else 50, max(30, int(bw * 0.056)))
    if sub:
        text(ctx, title.upper(), W / 2, by - 10, t_fs, GOLD_LT, "display", align="center",
             track=0.04, max_w=bw - 150, a=u, shadow=("#000000", 0, 3, 0.55))
        # Subtle center divider rule
        div_w = min(bw * 0.52, 520)
        ctx.set_source(lin(W / 2 - div_w / 2, by + 12, W / 2 + div_w / 2, by + 12,
                           [(0, col, 0), (0.5, col, 0.72 * u), (1, col, 0)]))
        ctx.set_line_width(1.6); ctx.move_to(W / 2 - div_w / 2, by + 12); ctx.line_to(W / 2 + div_w / 2, by + 12); ctx.stroke()
        text(ctx, sub.upper(), W / 2, by + 48, min(28 if not portrait else 26, max(20, int(t_fs * 0.48))),
             TEXT, "cond", align="center", bold=True, track=0.06, max_w=bw - 150, a=0.95 * u)
    else:
        text(ctx, title.upper(), W / 2, by + t_fs * 0.34, t_fs, GOLD_LT, "display", align="center",
             track=0.04, max_w=bw - 150, a=u, shadow=("#000000", 0, 3, 0.55))
    ctx.restore()


def rashi_card(ctx, rashi, t, u=1.0, headline=None, sub=None, tags=None, lucky=True, x=None, y=None, w=None):
    """Responsive cosmic info card showing a Rashi emblem, accurately measured pills, wrapped Hinglish text, and lucky strip."""
    if u <= 0.01:
        return
    R = get_rashi(rashi)
    portrait = H > W
    cw = w or (W * 0.88 if portrait else min(860, W * 0.46))
    ch = 680 if portrait else 510
    cx0 = (W - cw) / 2 if x is None else x
    cy0 = (H * 0.56 - ch / 2) if y is None else y
    lift = (1 - ease_out(u, 3)) * 26

    ctx.save(); ctx.translate(0, lift)
    rrect(ctx, cx0, cy0, cw, ch, 24)
    src(ctx, CARD_BG, 0.90 * u); ctx.fill_preserve()
    src(ctx, R["color"], 0.88 * u); ctx.set_line_width(3.2); ctx.stroke()
    ctx.set_source(lin(cx0, cy0, cx0 + cw, cy0, [(0, R["color"], 0), (0.5, R["color_alt"], u), (1, R["color"], 0)]))
    ctx.set_line_width(4.5); ctx.move_to(cx0 + 40, cy0 + 2); ctx.line_to(cx0 + cw - 40, cy0 + 2); ctx.stroke()

    # Emblem badge
    ir = min(106, cw * 0.15)
    ix = cx0 + cw / 2 if portrait else cx0 + ir + 52
    iy = cy0 + ir + 42 if portrait else cy0 + ir + 52
    rashi_icon(ctx, ix, iy, ir, R, t, u=u, glow=True)

    # Titles
    if portrait:
        tx, ty, al = cx0 + cw / 2, iy + ir + 72, "center"
        tw = cw - 72
    else:
        tx, ty, al = ix + ir + 40, cy0 + 118, "left"
        tw = cw - (ix - cx0 + ir + 76)

    tfs = min(56 if portrait else 52, int(cw * 0.070))
    text(ctx, f"{R['name'].upper()} RASHI", tx, ty, tfs, GOLD_LT, "display", align=al, track=0.04, max_w=tw, a=u,
         shadow=("#000000", 0, 3, 0.50))
    text(ctx, (headline or f"{R['en'].upper()}  |  {R['symbol'].upper()}").upper(), tx, ty + 42, 26, R["color_alt"],
         "cond", align=al, bold=True, track=0.04, max_w=tw, a=0.95 * u)

    # Pills sized from exact rendered text width so padding is balanced
    pills = tags or [f"GRAHA: {R['planet'].upper()}", f"TATTVA: {R['element'].upper()}", R["quality"].upper()]
    pfs = 20
    pill_ws = [max(96, text_w(ctx, p, "cond", pfs, bold=True) + 34) for p in pills]
    gap = 12
    total_w = sum(pill_ws) + gap * (len(pills) - 1)
    py = ty + 68
    px = (cx0 + (cw - total_w) / 2) if portrait else tx
    for ptxt, pw in zip(pills, pill_ws):
        if px + pw > cx0 + cw - 24:
            break
        rrect(ctx, px, py, pw, 40, 20)
        src(ctx, R["color"], 0.22 * u); ctx.fill_preserve()
        src(ctx, R["color"], 0.78 * u); ctx.set_line_width(1.6); ctx.stroke()
        text(ctx, ptxt, px + pw / 2, py + 27, pfs, TEXT, "cond", align="center", bold=True, a=u)
        px += pw + gap

    if sub:
        lines = wrap(ctx, sub, cw - 92, "sans", 26)[:3]
        sy0 = py + (92 if portrait else 96)
        for li, line in enumerate(lines):
            text(ctx, line, cx0 + cw / 2, sy0 + li * 36, 26, TEXT, "sans", align="center", max_w=cw - 84, a=0.94 * u)

    if lucky:
        ly = cy0 + ch - 82
        src(ctx, GOLD, 0.32 * u); ctx.set_line_width(1.4)
        ctx.move_to(cx0 + 36, ly - 16); ctx.line_to(cx0 + cw - 36, ly - 16); ctx.stroke()
        strip = f"SHUBH ANK: {R['lucky_nums']}    |    SHUBH DIN: {R['lucky_day'].upper()}"
        text(ctx, strip, cx0 + cw / 2, ly + 26, 24, GOLD_LT, "cond", align="center", bold=True, max_w=cw - 64, a=u)
    ctx.restore()


def bhagya_meter(ctx, x, y, w, label, score, t, u=1.0, color=None, h=30):
    """Animated fortune/destiny meter bar (0..100%) with glowing head and crisp shadowed labels."""
    if u <= 0.01:
        return
    pct = clamp(score, 0, 100)
    k = ease_out(u, 3)
    cur = pct * k
    col = color or (GOOD if pct >= 75 else GOLD if pct >= 50 else WARN)
    text(ctx, label.upper(), x, y - 14, 26, TEXT, "cond", align="left", bold=True, a=u, shadow=("#000000", 0, 2, 0.5))
    text(ctx, f"{int(round(cur))}%", x + w, y - 14, 28, col, "mono", align="right", bold=True, a=u, shadow=("#000000", 0, 2, 0.5))
    rrect(ctx, x, y, w, h, h / 2)
    src(ctx, "#FFFFFF", 0.12 * u); ctx.fill_preserve()
    src(ctx, GOLD, 0.35 * u); ctx.set_line_width(1.5); ctx.stroke()
    fw = max(h, w * (cur / 100.0)) if cur > 1 else 0
    if fw > 0:
        rrect(ctx, x, y, fw, h, h / 2)
        ctx.set_source(lin(x, y, x + w, y, [(0, shade(col, -0.25), u), (1, col, u)]))
        ctx.fill()
        ctx.set_source(rad(x + fw - h / 2, y + h / 2, 0, h * 0.95, [(0, "#FFFFFF", 0.65 * u), (1, col, 0)]))
        ctx.arc(x + fw - h / 2, y + h / 2, h * 0.95, 0, TAU); ctx.fill()


def planet_badge(ctx, cx, cy, r, planet, t, u=1.0):
    """Glowing circular Navagraha badge (great for Gochar / transit callouts)."""
    if u <= 0.01:
        return
    P = get_planet(planet)
    sc = back_out(u)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(sc, sc)
    ctx.set_source(rad(0, 0, r * 0.2, r * 1.45, [(0, P["glow"], 0.45 * u), (1, P["glow"], 0)]))
    ctx.arc(0, 0, r * 1.45, 0, TAU); ctx.fill()
    src(ctx, CARD_BG, 0.92 * u); ctx.arc(0, 0, r, 0, TAU); ctx.fill()
    src(ctx, P["color"], u); ctx.set_line_width(3.0); ctx.arc(0, 0, r, 0, TAU); ctx.stroke()
    # Planet orb
    if P.get("ring"):
        ctx.save(); ctx.translate(0, -r * 0.14); ctx.rotate(-0.3); ctx.scale(1, 0.34)
        src(ctx, GOLD_LT, 0.85 * u); ctx.set_line_width(max(2.0, r * 0.10))
        ctx.arc(0, 0, r * 0.56, 0, TAU); ctx.stroke(); ctx.restore()
    src(ctx, P["color"], u); ctx.arc(0, -r * 0.14, r * 0.32, 0, TAU); ctx.fill()
    if P.get("node"):
        src(ctx, CARD_BG, 0.85 * u); ctx.arc(r * 0.10, -r * 0.18, r * 0.25, 0, TAU); ctx.fill()
    text(ctx, P["name"].upper(), 0, r * 0.54, max(12, r * 0.29), TEXT, "cond", align="center", bold=True, a=u)
    ctx.restore()
