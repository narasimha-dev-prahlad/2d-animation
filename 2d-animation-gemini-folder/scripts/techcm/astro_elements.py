"""Extended pure flat-2D Vedic astrology component library, verified Jyotish registries,
extra dark-editorial palettes, animated Shorts-readable charts, and optional user-supplied artwork slots.

Import as:
    from techcm import astro as az, astro_2d as a2, astro_elements as ae
    ae.register_palettes()   # registers astro_2d + 4 more high-contrast palettes (11 total)

Non-breaking by design: never edits core.py, astro.py, astro_2d.py, or astro_3d.py.
Reads canvas dimensions dynamically from core.W, core.H so shorts (9:16) and yt1080 (16:9) both work.
All procedural drawings stay strictly astronomical, geometric, chart-based, gemstone, and symbolic
(no procedurally drawn deities). User-supplied artwork drops into assets/astro_custom/ (or a film's
custom/ folder) and renders inside crisp gold medallion/temple-arch frames with vector fallback.
Mobile-first typography: sized so labels stay comfortably legible on 6-inch YouTube Shorts screens.
"""
import hashlib
import math
import os
import subprocess
import tempfile
from math import cos, pi, sin
from pathlib import Path

from . import astro as az, astro_2d as a2, core
from .core import cairo, clamp, ease_out, ell, fill, lerp, lin, rrect, seg, src, stroke, text

TAU = 2.0 * pi
CUSTOM_ASSET_DIR = Path(__file__).resolve().parent.parent.parent / "assets" / "astro_custom"
_IMG_CACHE = {}
_ALLOWED_IMG_EXTS = (".png", ".webp", ".jpg", ".jpeg")

# ------------------------------------------------------------------ 4 extra dark-editorial palettes
EXTRA_PALETTES = dict(
    royal_temple=dict(
        SKY_TOP="#14040C", SKY_MID="#2A091B", SKY_LOW="#471321",
        NEB_A="#B91C1C", NEB_B="#C2410C", NEB_C="#7E22CE",
        GOLD="#FACC15", GOLD_LT="#FEF08A", GOLD_DK="#A16207",
        ACCENT="#FB923C", CYAN="#FDE047", TEXT="#FFF8EB", MUTED="#E8C7BE",
        GOOD="#4ADE80", WARN="#FB7185", CARD_BG="#1F0712", CARD_LINE="#FACC15",
    ),
    obsidian_silver=dict(
        SKY_TOP="#05080F", SKY_MID="#0D1626", SKY_LOW="#17253D",
        NEB_A="#334155", NEB_B="#1D4ED8", NEB_C="#475569",
        GOLD="#E2E8F0", GOLD_LT="#F8FAFC", GOLD_DK="#64748B",
        ACCENT="#93C5FD", CYAN="#7DD3FC", TEXT="#F8FAFC", MUTED="#B6C4D8",
        GOOD="#34D399", WARN="#F87171", CARD_BG="#0A1220", CARD_LINE="#93C5FD",
    ),
    sunrise_saffron=dict(
        SKY_TOP="#190B04", SKY_MID="#361808", SKY_LOW="#5C2A0C",
        NEB_A="#EA580C", NEB_B="#D97706", NEB_C="#BE123C",
        GOLD="#FDE047", GOLD_LT="#FEF9C3", GOLD_DK="#B45309",
        ACCENT="#FB923C", CYAN="#FDBA74", TEXT="#FFFBEB", MUTED="#F0D0AD",
        GOOD="#86EFAC", WARN="#FDA4AF", CARD_BG="#241005", CARD_LINE="#FBBF24",
    ),
    lotus_plum=dict(
        SKY_TOP="#120518", SKY_MID="#240D32", SKY_LOW="#3B1650",
        NEB_A="#A21CAF", NEB_B="#E11D48", NEB_C="#4F46E5",
        GOLD="#F9A8D4", GOLD_LT="#FCE7F3", GOLD_DK="#9D174D",
        ACCENT="#F472B6", CYAN="#C4B5FD", TEXT="#FDF4FF", MUTED="#DFBBE6",
        GOOD="#6EE7B7", WARN="#FB7185", CARD_BG="#1B0827", CARD_LINE="#F472B6",
    ),
)


def register_palettes():
    """Register astro_2d + astro_elements palettes into techcm.astro.PALETTES."""
    names = set(a2.register_palettes())
    for name, pal in EXTRA_PALETTES.items():
        az.PALETTES.setdefault(name, dict(pal))
        names.add(name)
    return sorted(names)


# ------------------------------------------------------------------ Verified BPHS Jyotish registries
NAKSHATRAS = (
    ("Ashvini", "ketu", "Horse Head"),
    ("Bharani", "shukra", "Vessel"),
    ("Krittika", "surya", "Flame"),
    ("Rohini", "chandra", "Chariot"),
    ("Mrigashira", "mangal", "Deer Head"),
    ("Ardra", "rahu", "Teardrop"),
    ("Punarvasu", "guru", "Bow Quiver"),
    ("Pushya", "shani", "Lotus"),
    ("Ashlesha", "budha", "Coiled Serpent"),
    ("Magha", "ketu", "Royal Throne"),
    ("Purva Phalguni", "shukra", "Hammock"),
    ("Uttara Phalguni", "surya", "Bed Legs"),
    ("Hasta", "chandra", "Hand"),
    ("Chitra", "mangal", "Bright Jewel"),
    ("Swati", "rahu", "Plant Shoot"),
    ("Vishakha", "guru", "Triumphal Arch"),
    ("Anuradha", "shani", "Gateway"),
    ("Jyeshtha", "budha", "Amulet"),
    ("Mula", "ketu", "Tied Roots"),
    ("Purva Ashadha", "shukra", "Fan"),
    ("Uttara Ashadha", "surya", "Elephant Tusk"),
    ("Shravana", "chandra", "Ear"),
    ("Dhanishta", "mangal", "Drum"),
    ("Shatabhisha", "rahu", "Empty Circle"),
    ("Purva Bhadrapada", "guru", "Sword"),
    ("Uttara Bhadrapada", "shani", "Twins"),
    ("Revati", "budha", "Twin Fish"),
)

# BPHS Ch. 46 — sums to 120 years
VIMSHOTTARI_YEARS = (
    ("ketu", 7),
    ("shukra", 20),
    ("surya", 6),
    ("chandra", 10),
    ("mangal", 7),
    ("rahu", 18),
    ("guru", 16),
    ("shani", 19),
    ("budha", 17),
)

# BPHS Ch. 26 — forward whole-sign count (self = 1)
PARASHARI_ASPECTS = dict(
    surya=(7,),
    chandra=(7,),
    mangal=(4, 7, 8),
    budha=(7,),
    guru=(5, 7, 9),
    shukra=(7,),
    shani=(3, 7, 10),
)

# BPHS 3.49-3.50 — (exaltation_sign, deep_deg, debilitation_sign, deep_deg)
DIGNITIES = dict(
    surya=("Aries", 10, "Libra", 10),
    chandra=("Taurus", 3, "Scorpio", 3),
    mangal=("Capricorn", 28, "Cancer", 28),
    budha=("Virgo", 15, "Pisces", 15),
    guru=("Cancer", 5, "Capricorn", 5),
    shukra=("Pisces", 27, "Virgo", 27),
    shani=("Libra", 20, "Aries", 20),
)

# Ashtakoota Gun Milan — sums to 36 points
ASHTAKOOTA = (
    ("Varna", 1, "Ego & Work"),
    ("Vashya", 2, "Attraction"),
    ("Tara", 3, "Star Harmony"),
    ("Yoni", 4, "Instinct"),
    ("Graha Maitri", 5, "Mind Bond"),
    ("Gana", 6, "Temperament"),
    ("Bhakoot", 7, "Emotional Flow"),
    ("Nadi", 8, "Health & Gene"),
)

# Navaratna — 9 classical Vedic gemstones
NAVARATNA = dict(
    manik=dict(name="Ruby (Manik)", planet="surya", color="#E11D48", hi="#FDA4AF", dk="#881337", metal="Gold", finger="Ring", day="Sunday"),
    moti=dict(name="Pearl (Moti)", planet="chandra", color="#E2E8F0", hi="#FFFFFF", dk="#94A3B8", metal="Silver", finger="Little", day="Monday"),
    moonga=dict(name="Red Coral (Moonga)", planet="mangal", color="#EA580C", hi="#FDBA74", dk="#9A3412", metal="Copper / Gold", finger="Ring", day="Tuesday"),
    panna=dict(name="Emerald (Panna)", planet="budha", color="#10B981", hi="#6EE7B7", dk="#065F46", metal="Gold", finger="Little", day="Wednesday"),
    pukhraj=dict(name="Yellow Sapphire", planet="guru", color="#FBBF24", hi="#FEF08A", dk="#B45309", metal="Gold", finger="Index", day="Thursday"),
    heera=dict(name="Diamond (Heera)", planet="shukra", color="#E0F2FE", hi="#FFFFFF", dk="#7DD3FC", metal="Platinum / Silver", finger="Middle / Ring", day="Friday"),
    neelam=dict(name="Blue Sapphire", planet="shani", color="#2563EB", hi="#93C5FD", dk="#1E3A8A", metal="Iron / Silver", finger="Middle", day="Saturday"),
    gomedh=dict(name="Hessonite (Gomedh)", planet="rahu", color="#C2410C", hi="#FB923C", dk="#7C2D12", metal="Silver / Ashtadhatu", finger="Middle", day="Saturday"),
    lehsunia=dict(name="Cat's Eye (Lehsunia)", planet="ketu", color="#A3A357", hi="#FEF08A", dk="#525224", metal="Silver / Gold", finger="Middle / Ring", day="Tuesday"),
)

# Navagraha metadata (symbolic reference only; zero procedural deity rendering)
GRAHA_META = dict(
    surya=dict(name="Surya", abbr="Su", color="#FBBF24", day="Sunday", gem="manik", metal="Gold", dir="East", deity_ref="Surya / Agni"),
    chandra=dict(name="Chandra", abbr="Ch", color="#E2E8F0", day="Monday", gem="moti", metal="Silver", dir="Northwest", deity_ref="Chandra / Parvati"),
    mangal=dict(name="Mangal", abbr="Ma", color="#F97316", day="Tuesday", gem="moonga", metal="Copper", dir="South", deity_ref="Kartikeya / Hanuman"),
    budha=dict(name="Budha", abbr="Bu", color="#22D3EE", day="Wednesday", gem="panna", metal="Brass", dir="North", deity_ref="Vishnu"),
    guru=dict(name="Guru", abbr="Gu", color="#FACC15", day="Thursday", gem="pukhraj", metal="Gold", dir="Northeast", deity_ref="Brihaspati / Brahma"),
    shukra=dict(name="Shukra", abbr="Sk", color="#F472B6", day="Friday", gem="heera", metal="Silver", dir="Southeast", deity_ref="Lakshmi"),
    shani=dict(name="Shani", abbr="Sa", color="#60A5FA", day="Saturday", gem="neelam", metal="Iron", dir="West", deity_ref="Shani Dev / Yama"),
    rahu=dict(name="Rahu", abbr="Ra", color="#818CF8", day="Saturday", gem="gomedh", metal="Lead / Alloy", dir="Southwest", deity_ref="Durga"),
    ketu=dict(name="Ketu", abbr="Ke", color="#FB923C", day="Tuesday", gem="lehsunia", metal="Iron / Alloy", dir="Zenith", deity_ref="Ganesha"),
)

_PLANET_COL = {k: v["color"] for k, v in GRAHA_META.items()}
_SOUTH_ABBR = {
    1: "MES", 2: "VRI", 3: "MIT", 4: "KAR", 5: "SIM", 6: "KAN",
    7: "TUL", 8: "VSC", 9: "DHA", 10: "MAK", 11: "KUM", 12: "MEE",
}
_SOUTH_CELLS = {
    1: (1, 0), 2: (2, 0), 3: (3, 0),
    4: (3, 1), 5: (3, 2), 6: (3, 3),
    7: (2, 3), 8: (1, 3), 9: (0, 3),
    10: (0, 2), 11: (0, 1), 12: (0, 0),
}
_NORTH_CENTERS = {
    1: (2.0, 1.0), 2: (1.0, 0.42), 3: (0.42, 1.0), 4: (1.0, 2.0),
    5: (0.42, 3.0), 6: (1.0, 3.58), 7: (2.0, 3.0), 8: (3.0, 3.58),
    9: (3.58, 3.0), 10: (3.0, 2.0), 11: (3.58, 1.0), 12: (3.0, 0.42),
}


def nakshatra_span(index):
    """Return formatted zodiac span for 0-indexed Nakshatra (0=Ashvini .. 26=Revati)."""
    i = int(index) % 27
    start_m = i * 800
    end_m = start_m + 800
    s_sign = az.RASHIS[(start_m // 1800) % 12]["name"]
    s_rem = start_m % 1800
    e_rem = ((end_m - 1) % 1800) + 1
    e_sign = az.RASHIS[((end_m - 1) // 1800) % 12]["name"]
    if s_sign == e_sign:
        return f"{s_sign} {s_rem // 60}°{s_rem % 60:02d}'-{e_rem // 60}°{e_rem % 60:02d}'"
    return f"{s_sign} {s_rem // 60}°{s_rem % 60:02d}'-{e_sign} {e_rem // 60}°{e_rem % 60:02d}'"


# ------------------------------------------------------------------ Animated Shimmer Pill (Shorts-sized)
def shimmer_pill(ctx, cx, cy, w, h, label, fg, bgc, border, t=0.0, u=1.0, sz=36):
    """Crisp outlined pill badge with subtle gliding light sheen (zero bloom blur)."""
    if u <= 0.01:
        return
    x0, y0 = cx - w / 2.0, cy - h / 2.0
    rrect(ctx, x0, y0, w, h, h / 2.0)
    fill(ctx, bgc, 0.97 * u, keep=True)
    ctx.save()
    ctx.clip()
    # Gentle diagonal sheen sweeping once every ~3.4 s
    sweep = ((t * 0.42) % 1.4) - 0.2
    sx = x0 + sweep * w
    ctx.new_path()
    ctx.move_to(sx - 56, y0); ctx.line_to(sx + 8, y0)
    ctx.line_to(sx - 34, y0 + h); ctx.line_to(sx - 98, y0 + h); ctx.close_path()
    src(ctx, "#FFFFFF", 0.24 * u); ctx.fill()
    ctx.restore()
    rrect(ctx, x0, y0, w, h, h / 2.0)
    stroke(ctx, border, 3.8, u)
    text(ctx, label, cx, cy + sz * 0.34, sz, fg, "cond", align="center", bold=True, a=u, max_w=w - 42)


# ------------------------------------------------------------------ Optional custom artwork slot loader
def find_astro_image(slug_or_path, search_dirs=None, allow_explicit_path=False):
    """Locate a user-supplied image safely inside allowed directories (no path traversal)."""
    if not slug_or_path:
        return None
    raw = str(slug_or_path).strip()
    if not raw:
        return None
    if allow_explicit_path:
        p = Path(raw)
        if p.is_file() and p.suffix.lower() in _ALLOWED_IMG_EXTS:
            return p
    # Reject path separators/parent refs for slug lookup
    if "/" in raw or "\\" in raw or ".." in raw:
        return None
    dirs = list(search_dirs or ()) + [
        Path.cwd() / "custom",
        CUSTOM_ASSET_DIR,
        CUSTOM_ASSET_DIR / "deities",
        CUSTOM_ASSET_DIR / "planets",
        CUSTOM_ASSET_DIR / "rashis",
        CUSTOM_ASSET_DIR / "gems",
        CUSTOM_ASSET_DIR / "props",
        CUSTOM_ASSET_DIR / "frames",
        CUSTOM_ASSET_DIR / "backgrounds",
    ]
    stem = Path(raw).stem if Path(raw).suffix.lower() in _ALLOWED_IMG_EXTS else raw
    for d in dirs:
        try:
            d_res = d.resolve()
        except OSError:
            continue
        if not d_res.is_dir():
            continue
        for ext in _ALLOWED_IMG_EXTS:
            cand = (d_res / f"{stem}{ext}")
            try:
                c_res = cand.resolve()
            except OSError:
                continue
            if c_res.is_relative_to(d_res) and c_res.is_file():
                return c_res
    return None


def load_astro_image(path, w, h, fit="cover"):
    """Load PNG/JPG/WEBP into a Cairo ARGB32 ImageSurface preserving alpha (atomic cached PNG)."""
    from .film import ffmpeg

    p = Path(path)
    st_ = p.stat()
    w, h = max(1, int(w)), max(1, int(h))
    key = (str(p.resolve()), st_.st_mtime_ns, st_.st_size, w, h, fit)
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    if fit == "contain":
        vf = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x00000000"
    else:
        vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
    hkey = hashlib.blake2b("|".join(map(str, key)).encode(), digest_size=12).hexdigest()
    cache_dir = Path(tempfile.gettempdir()) / f"techcm_astro_cache_{os.getuid()}"
    cache_dir.mkdir(parents=True, exist_ok=True)
    target = cache_dir / f"{hkey}.png"
    if not target.exists():
        fd, tmp_name = tempfile.mkstemp(prefix="astro_", suffix=".png", dir=cache_dir)
        os.close(fd)
        try:
            subprocess.run(
                [ffmpeg(), "-y", "-v", "error", "-i", str(p), "-vf", vf, "-pix_fmt", "rgba", "-frames:v", "1", tmp_name],
                check=True,
            )
            os.replace(tmp_name, target)
        except Exception:
            if os.path.exists(tmp_name):
                os.unlink(tmp_name)
            raise
    surf = cairo.ImageSurface.create_from_png(str(target))
    _IMG_CACHE[key] = surf
    return surf


def draw_medallion_image(ctx, path_or_slug, cx, cy, r, t=0.0, u=1.0, border=None, fallback=None,
                         search_dirs=None, fit="cover", allow_explicit_path=False):
    """Crisp circular gold medallion with optional image slot + graceful vector fallback."""
    if u <= 0.01 or r <= 4:
        return False
    bd_col = border or az.GOLD
    found = find_astro_image(path_or_slug, search_dirs=search_dirs, allow_explicit_path=allow_explicit_path)
    ctx.save()
    ctx.translate(cx, cy)
    sc = (0.84 + 0.16 * ease_out(u, 3)) * (1.0 + 0.012 * sin(t * 2.1))
    ctx.scale(sc, sc)
    ctx.save()
    ctx.rotate(t * 0.12)
    ctx.set_dash([12, 10])
    ctx.arc(0, 0, r * 1.14, 0, TAU)
    stroke(ctx, bd_col, 3.0, 0.50 * u)
    ctx.set_dash([])
    ctx.restore()
    ctx.arc(0, 0, r, 0, TAU)
    fill(ctx, az.CARD_BG, 0.96 * u, keep=True)
    ctx.save()
    ctx.clip()
    used_img = False
    if found is not None:
        try:
            surf = load_astro_image(found, int(r * 2.02), int(r * 2.02), fit=fit)
            ctx.set_source_surface(surf, -surf.get_width() / 2.0, -surf.get_height() / 2.0)
            ctx.paint_with_alpha(u)
            used_img = True
        except Exception:
            used_img = False
    if not used_img:
        if callable(fallback):
            fallback(ctx, 0, 0, r * 0.72, t, u)
        else:
            a2.draw_mandala_2d(ctx, 0, 0, r * 0.82, t, u, bd_col, az.CYAN)
    ctx.restore()
    ctx.arc(0, 0, r, 0, TAU)
    stroke(ctx, bd_col, 5.5, u)
    ctx.arc(0, 0, r * 0.94, 0, TAU)
    stroke(ctx, az.GOLD_LT, 2.2, 0.65 * u)
    for k in range(4):
        a = k * pi / 2.0 + pi / 4.0 + t * 0.10
        a2.spark_2d(ctx, r * 1.14 * cos(a), r * 1.14 * sin(a), max(10, r * 0.08), az.GOLD_LT, 0.88 * u)
    ctx.restore()
    return used_img


_PLANET_ORB_SLUGS = dict(
    surya="surya_orb", sun="surya_orb",
    chandra="chandra_orb", moon="chandra_orb",
    mangal="mangal_orb", mars="mangal_orb",
    budha="budha_orb", mercury="budha_orb",
    guru="guru_orb", jupiter="guru_orb",
    shukra="shukra_orb", venus="shukra_orb",
    shani="shani_orb", saturn="shani_orb",
    rahu="rahu_orb",
    ketu="ketu_orb",
    arun="arun_uranus_orb", uranus="arun_uranus_orb", arun_uranus="arun_uranus_orb",
    varun="varun_neptune_orb", neptune="varun_neptune_orb", varun_neptune="varun_neptune_orb",
    yam="yam_pluto_orb", pluto="yam_pluto_orb", yam_pluto="yam_pluto_orb",
)


def draw_planet_art_2d(ctx, slug, cx, cy, r, t=0.0, u=1.0, mode="cutout", bob=6.0, border=None, search_dirs=None):
    """Render any of the 12 planet orbs using transparent cutout PNG, framed original PNG, or vector fallback.

    mode: 'cutout' (floating transparent PNG + subtle dashed orbit halo),
          'framed' (full original PNG inside antique-gold medallion frame),
          'vector' (pure flat-2D Cairo vector planet via astro_2d.draw_planet_2d).
    """
    if u <= 0.01 or r <= 4:
        return False
    key = str(slug).strip().lower()
    orb_stem = _PLANET_ORB_SLUGS.get(key, f"{key}_orb" if not key.endswith("_orb") else key)
    if mode == "vector":
        a2.draw_planet_2d(ctx, key, cx, cy, r, t, u, bob=bob)
        return False
    if mode == "framed":
        orig_dirs = list(search_dirs or ()) + [CUSTOM_ASSET_DIR / "planets" / "originals"]
        return draw_medallion_image(
            ctx, orb_stem, cx, cy, r, t=t, u=u, border=border or az.GOLD,
            fallback=lambda c, x, y, rr, tt, uu: a2.draw_planet_2d(c, key, x, y, rr, tt, uu, bob=0.0),
            search_dirs=orig_dirs, fit="cover",
        )
    # mode == "cutout"
    found = find_astro_image(orb_stem, search_dirs=list(search_dirs or ()) + [CUSTOM_ASSET_DIR / "planets"])
    if found is None:
        a2.draw_planet_2d(ctx, key, cx, cy, r, t, u, bob=bob)
        return False
    dy = sin(t * 1.5 + (sum(map(ord, key)) % 7)) * bob
    sc = (0.80 + 0.20 * ease_out(u, 3)) * (1.0 + 0.015 * sin(t * 2.0))
    ctx.save()
    ctx.translate(cx, cy + dy)
    ctx.scale(sc, sc)
    ctx.save()
    ctx.rotate(t * 0.10)
    ctx.set_dash([10, 10])
    ctx.arc(0, 0, r * 1.16, 0, TAU)
    stroke(ctx, border or az.GOLD, 2.2, 0.36 * u)
    ctx.set_dash([])
    ctx.restore()
    try:
        box = max(8, int(r * 2.48))
        surf = load_astro_image(found, box, box, fit="contain")
        ctx.set_source_surface(surf, -surf.get_width() / 2.0, -surf.get_height() / 2.0)
        ctx.paint_with_alpha(u)
    except Exception:
        ctx.restore()
        a2.draw_planet_2d(ctx, key, cx, cy, r, t, u, bob=bob)
        return False
    ctx.restore()
    return True


def draw_arch_portrait(ctx, path_or_slug, cx, cy, w, h, t=0.0, u=1.0, border=None, label=None,
                       sub=None, fallback=None, search_dirs=None, fit="cover", allow_explicit_path=False):
    """Pointed temple-arch portrait frame for user-supplied artwork (or graceful vector fallback)."""
    if u <= 0.01:
        return False
    bd_col = border or az.GOLD
    hw, hh = w / 2.0, h / 2.0
    arch_y = -hh + w * 0.42
    found = find_astro_image(path_or_slug, search_dirs=search_dirs, allow_explicit_path=allow_explicit_path)

    def _arch_path(pad=0.0):
        x0, y0, x1, y1 = -hw - pad, -hh - pad, hw + pad, hh + pad
        ay = arch_y - pad * 0.4
        ctx.new_path()
        ctx.move_to(x0, y1)
        ctx.line_to(x0, ay)
        ctx.curve_to(x0, y0 + h * 0.14, -w * 0.18, y0 + h * 0.04, 0, y0)
        ctx.curve_to(w * 0.18, y0 + h * 0.04, x1, y0 + h * 0.14, x1, ay)
        ctx.line_to(x1, y1)
        ctx.close_path()

    ctx.save()
    ctx.translate(cx, cy + (1.0 - ease_out(u, 3)) * 22.0)
    _arch_path(16)
    stroke(ctx, bd_col, 2.8, (0.36 + 0.12 * sin(t * 2.2)) * u)
    _arch_path(0)
    fill(ctx, az.CARD_BG, 0.96 * u, keep=True)
    ctx.save()
    ctx.clip()
    used_img = False
    if found is not None:
        try:
            surf = load_astro_image(found, int(w + 4), int(h + 4), fit=fit)
            ctx.set_source_surface(surf, -surf.get_width() / 2.0, -surf.get_height() / 2.0)
            ctx.paint_with_alpha(u)
            used_img = True
        except Exception:
            used_img = False
    if not used_img:
        if callable(fallback):
            fallback(ctx, 0, -h * 0.05, min(w, h) * 0.34, t, u)
        else:
            a2.draw_mandala_2d(ctx, 0, -h * 0.05, min(w, h) * 0.36, t, u, bd_col, az.CYAN)
            a2.draw_diya_2d(ctx, 0, h * 0.08, min(w, h) * 0.18, t, u)
    ctx.restore()
    _arch_path(0)
    stroke(ctx, bd_col, 6.0, u)
    _arch_path(-10)
    stroke(ctx, az.GOLD_LT, 2.0, 0.58 * u)
    a2.spark_2d(ctx, 0, -hh - 2, 18 + 3 * sin(t * 3.0), az.GOLD_LT, u)
    if label:
        ry = hh - 26
        a2.crisp_card(ctx, -hw + 20, ry - 58, w - 40, 126 if sub else 86, az.CARD_BG, bd_col, r=20, lw=3.8, u=u, alpha=0.98)
        text(ctx, label.upper(), 0, ry - (10 if sub else -4), 44, az.GOLD_LT, "display", align="center", bold=True, a=u, max_w=w - 76)
        if sub:
            text(ctx, sub.upper(), 0, ry + 42, 28, az.TEXT, "cond", align="center", bold=True, a=u, max_w=w - 76)
    ctx.restore()
    return used_img


# ------------------------------------------------------------------ 1. South Indian 4x4 Kundli (Mobile-Readable)
def south_kundli_2d(ctx, cx, cy, size, lagna=1, planets=None, highlight_rashis=None, u=1.0, title="RASHI D1"):
    """Authentic South Indian 4x4 fixed-sign chart with Shorts-readable sign & planet sizes."""
    if u <= 0.01 or size <= 40:
        return
    lagna_num = az.get_rashi(lagna)["num"] if not isinstance(lagna, int) else ((lagna - 1) % 12) + 1
    hl = {az.get_rashi(r)["num"] if not isinstance(r, int) else r for r in (highlight_rashis or ())}
    planets = planets if planets is not None else {}
    x0, y0 = cx - size / 2.0, cy - size / 2.0
    cell = size / 4.0

    ctx.save()
    ctx.translate(cx, cy)
    sc = 0.88 + 0.12 * ease_out(u, 3)
    ctx.scale(sc, sc)
    ctx.translate(-cx, -cy)
    a2.crisp_card(ctx, x0 - 16, y0 - 16, size + 32, size + 32, az.CARD_BG, az.GOLD, r=22, lw=4.2, u=u, alpha=0.96)

    for rnum in range(1, 13):
        gx, gy = _SOUTH_CELLS[rnum]
        rx, ry = x0 + gx * cell, y0 + gy * cell
        is_hl = rnum in hl
        is_lg = rnum == lagna_num
        if is_hl or is_lg:
            ctx.rectangle(rx, ry, cell, cell)
            fill(ctx, az.GOLD if is_hl else az.ACCENT, (0.26 if is_hl else 0.14) * u)
        ctx.rectangle(rx, ry, cell, cell)
        stroke(ctx, az.GOLD, 3.0, (0.94 if is_hl else 0.62) * u)
        if is_lg:
            ctx.move_to(rx, ry + 28); ctx.line_to(rx + 28, ry); stroke(ctx, az.GOLD_LT, 3.2, u)
            ctx.move_to(rx, ry + 42); ctx.line_to(rx + 42, ry); stroke(ctx, az.GOLD_LT, 2.4, 0.82 * u)
        text(ctx, f"{rnum} {_SOUTH_ABBR[rnum]}", rx + cell / 2.0, ry + 40, max(20, cell * 0.15),
             az.GOLD_LT if is_hl else az.MUTED, "cond", align="center", bold=True, a=u, max_w=cell - 16)
        plist = planets.get(rnum)
        if plist:
            lbl = " ".join(str(v) for v in plist) if isinstance(plist, (list, tuple)) else str(plist)
            text(ctx, lbl, rx + cell / 2.0, ry + cell * 0.69, max(24, cell * 0.25),
                 az.GOOD if is_hl else az.TEXT, "display", align="center", bold=True, a=u, max_w=cell - 16)

    ctx.rectangle(x0 + cell, y0 + cell, cell * 2, cell * 2)
    fill(ctx, az.SKY_TOP, 0.92 * u, keep=True)
    stroke(ctx, az.GOLD, 3.2, 0.88 * u)
    text(ctx, (title or "RASHI D1").upper(), cx, cy - 12, max(28, size * 0.072), az.GOLD_LT, "display", align="center", bold=True, a=u, max_w=cell * 1.84)
    text(ctx, f"LAGNA: {az.RASHIS[lagna_num - 1]['name'].upper()}", cx, cy + 40, max(22, size * 0.044), az.CYAN, "cond", align="center", bold=True, a=u, max_w=cell * 1.84)
    ctx.restore()


# ------------------------------------------------------------------ 2. North Indian Kundli with Drishti Rays
def drishti_kundli_2d(ctx, cx, cy, size, lagna=1, from_house=1, planet="guru", planets=None, u=1.0, title=None, t=0.0):
    """North Indian Kundli with animated Parashari Drishti rays (curved opposite ray clears center numerals)."""
    if u <= 0.01:
        return
    fh = ((int(from_house) - 1) % 12) + 1
    P = az.get_planet(planet)
    slug = P["slug"]
    aspects = PARASHARI_ASPECTS.get(slug, (7,))
    targets = [((fh - 1 + a - 1) % 12) + 1 for a in aspects]
    pl_map = dict(planets if planets is not None else {})
    pl_map.setdefault(fh, [P["abbr"]])
    az.kundli(ctx, cx, cy, size, lagna=lagna, planets=pl_map, u=u, highlight_houses=[fh] + targets, title=title)
    q = size / 4.0
    x0, y0 = cx - size / 2.0, cy - size / 2.0
    fx, fy = x0 + _NORTH_CENTERS[fh][0] * q, y0 + _NORTH_CENTERS[fh][1] * q
    col = _PLANET_COL.get(slug, az.GOLD)
    pulse = 1.0 + 0.14 * sin(t * 4.0)
    for i, th in enumerate(targets):
        k = ease_out(seg(u, 0.15 + i * 0.12, 0.72 + i * 0.12), 3)
        if k <= 0.01:
            continue
        tx, ty = x0 + _NORTH_CENTERS[th][0] * q, y0 + _NORTH_CENTERS[th][1] * q
        ang = math.atan2(ty - fy, tx - fx)
        tx_e, ty_e = tx - 30.0 * cos(ang), ty - 30.0 * sin(ang)
        is_opp = (th - fh) % 12 == 6
        ctx.set_dash([12, 8])
        if is_opp:
            nx_p, ny_p = -sin(ang) * (size * 0.095), cos(ang) * (size * 0.095)
            cpx, cpy = (fx + tx_e) / 2.0 + nx_p, (fy + ty_e) / 2.0 + ny_p
            ex = (1 - k) ** 2 * fx + 2 * (1 - k) * k * cpx + k ** 2 * tx_e
            ey = (1 - k) ** 2 * fy + 2 * (1 - k) * k * cpy + k ** 2 * ty_e
            dx_t = 2 * (1 - k) * (cpx - fx) + 2 * k * (tx_e - cpx)
            dy_t = 2 * (1 - k) * (cpy - fy) + 2 * k * (ty_e - cpy)
            a_tip = math.atan2(dy_t, dx_t)
            ctx.new_path()
            for st_i in range(25):
                tt = (st_i / 24.0) * k
                px_c = (1 - tt) ** 2 * fx + 2 * (1 - tt) * tt * cpx + tt ** 2 * tx_e
                py_c = (1 - tt) ** 2 * fy + 2 * (1 - tt) * tt * cpy + tt ** 2 * ty_e
                ctx.move_to(px_c, py_c) if st_i == 0 else ctx.line_to(px_c, py_c)
        else:
            ex, ey = lerp(fx, tx_e, k), lerp(fy, ty_e, k)
            a_tip = ang
            ctx.new_path(); ctx.move_to(fx, fy); ctx.line_to(ex, ey)
        stroke(ctx, col, 5.5, 0.94 * u)
        ctx.set_dash([])
        if k > 0.35:
            ah = 20.0
            ctx.new_path()
            ctx.move_to(ex, ey)
            ctx.line_to(ex - ah * cos(a_tip - 0.45), ey - ah * sin(a_tip - 0.45))
            ctx.line_to(ex - ah * cos(a_tip + 0.45), ey - ah * sin(a_tip + 0.45))
            ctx.close_path(); fill(ctx, col, u)
        if k > 0.9:
            ctx.arc(tx, ty, 24 * pulse, 0, TAU); stroke(ctx, az.GOLD_LT, 3.5, 0.92 * u)
    ctx.arc(fx, fy, 18, 0, TAU); fill(ctx, col, u, keep=True); stroke(ctx, "#FFFFFF", 3.5, u)


# ------------------------------------------------------------------ 3. Sudarshana Chakra (3-Ring Wheel)
def sudarshana_chakra_2d(ctx, cx, cy, r, t, lagna=1, moon=1, sun=1, active_house=None, u=1.0):
    """Triple concentric Sudarshana Chakra with mobile-readable numerals."""
    if u <= 0.01 or r <= 20:
        return
    l0 = az.get_rashi(lagna)["num"] if not isinstance(lagna, int) else lagna
    m0 = az.get_rashi(moon)["num"] if not isinstance(moon, int) else moon
    s0 = az.get_rashi(sun)["num"] if not isinstance(sun, int) else sun
    rings = [
        ("LAGNA", r, r * 0.77, l0, az.GOLD),
        ("MOON", r * 0.77, r * 0.54, m0, az.CYAN),
        ("SUN", r * 0.54, r * 0.31, s0, az.ACCENT),
    ]
    ctx.save()
    ctx.translate(cx, cy)
    sc = 0.85 + 0.15 * ease_out(u, 3)
    ctx.scale(sc, sc)
    step = TAU / 12.0
    for r_idx, (_lbl, ro, ri, base_rashi, col) in enumerate(rings):
        rot = t * (0.025 if r_idx % 2 == 0 else -0.020)
        ctx.save()
        ctx.rotate(rot)
        for i in range(12):
            a0 = -pi / 2.0 + i * step - step / 2.0
            a1 = a0 + step
            am = (a0 + a1) / 2.0
            is_act = (active_house is not None and (i + 1) == active_house)
            ctx.new_path()
            ctx.arc(0, 0, ro, a0, a1); ctx.arc_negative(0, 0, ri, a1, a0); ctx.close_path()
            fill(ctx, col if is_act else az.CARD_BG, (0.44 if is_act else 0.90) * u, keep=True)
            stroke(ctx, col if is_act else az.GOLD, 3.2 if is_act else 2.0, (1.0 if is_act else 0.56) * u)
            rnum = ((base_rashi - 1 + i) % 12) + 1
            rm = (ro + ri) / 2.0
            fs = max(16, (ro - ri) * 0.42)
            text(ctx, str(rnum), rm * cos(am), rm * sin(am) + fs * 0.35, fs,
                 az.GOLD_LT if is_act else az.TEXT, "display", align="center", bold=True, a=u)
        ctx.restore()
    ctx.arc(0, 0, r * 0.31, 0, TAU)
    fill(ctx, az.CARD_BG, 0.98 * u, keep=True); stroke(ctx, az.GOLD, 4.0, u)
    cfs = max(14, r * 0.068)
    text(ctx, "LAGNA", 0, -r * 0.095, cfs, az.GOLD, "cond", align="center", bold=True, a=u)
    text(ctx, "MOON", 0, r * 0.015, cfs, az.CYAN, "cond", align="center", bold=True, a=u)
    text(ctx, "SUN", 0, r * 0.125, cfs, az.ACCENT, "cond", align="center", bold=True, a=u)
    ctx.restore()


# ------------------------------------------------------------------ 4. 27 Nakshatra Mandala (Mobile-Readable)
def _nak_short(name):
    parts = name.split()
    if len(parts) == 2 and parts[0] in ("Purva", "Uttara"):
        return f"{parts[0][0]}.{parts[1][:3].upper()}"
    return parts[0][:4].upper()


def nakshatra_wheel_2d(ctx, cx, cy, r, t, active=0, u=1.0, show_labels=True):
    """27-sector lunar mansion mandala with boosted mobile-legible wedge labels."""
    if u <= 0.01 or r <= 20:
        return
    act = int(active) % 27
    step = TAU / 27.0
    ctx.save()
    ctx.translate(cx, cy)
    sc = 0.86 + 0.14 * ease_out(u, 3)
    ctx.scale(sc, sc)
    rot = t * 0.018
    ctx.save()
    ctx.rotate(rot)
    for i, (nm, lord, _sym) in enumerate(NAKSHATRAS):
        a0 = -pi / 2.0 + i * step
        a1 = a0 + step
        am = (a0 + a1) / 2.0
        col = _PLANET_COL.get(lord, az.GOLD)
        is_act = i == act
        ctx.new_path()
        ctx.arc(0, 0, r * (1.04 if is_act else 1.0), a0, a1)
        ctx.arc_negative(0, 0, r * 0.50, a1, a0)
        ctx.close_path()
        fill(ctx, col, (0.85 if is_act else 0.22) * u, keep=True)
        stroke(ctx, "#FFFBEB" if is_act else col, 3.2 if is_act else 1.5, (1.0 if is_act else 0.60) * u)
        if show_labels:
            lr = r * 0.77
            disp = (am + rot) % TAU
            flip = pi * 0.5 < disp < pi * 1.5
            ctx.save()
            ctx.translate(lr * cos(am), lr * sin(am))
            ctx.rotate(am + (pi if flip else 0))
            lfs = max(14, r * 0.044)
            text(ctx, _nak_short(nm), 0, lfs * 0.34, lfs, "#04181E" if is_act else az.TEXT, "cond", align="center", bold=True, a=u)
            ctx.restore()
    ctx.restore()
    ctx.arc(0, 0, r * 0.47, 0, TAU)
    fill(ctx, az.CARD_BG, 0.98 * u, keep=True)
    nm, lord, sym = NAKSHATRAS[act]
    lcol = _PLANET_COL.get(lord, az.GOLD)
    stroke(ctx, lcol, 5.0, u)
    text(ctx, f"#{act + 1} / 27", 0, -r * 0.20, max(20, r * 0.072), lcol, "mono", align="center", bold=True, a=u)
    text(ctx, nm.upper(), 0, -r * 0.02, max(26, r * 0.105), az.GOLD_LT, "display", align="center", bold=True, a=u, max_w=r * 0.80)
    text(ctx, f"LORD: {lord.upper()}", 0, r * 0.14, max(18, r * 0.068), az.TEXT, "cond", align="center", bold=True, a=u, max_w=r * 0.76)
    text(ctx, sym.upper(), 0, r * 0.27, max(16, r * 0.058), az.CYAN, "cond", align="center", bold=True, a=u, max_w=r * 0.74)
    ctx.restore()


# ------------------------------------------------------------------ 5. Shani Sade Sati & Dhaiya Arc
def sade_sati_arc_2d(ctx, cx, cy, r, t, phase=2, u=1.0, dhaiya=None):
    """7.5-year Shani Sade Sati arc (12th/1st/2nd) or 2.5-year Dhaiya (4th/8th) with crisp Shorts text."""
    if u <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    sc = 0.86 + 0.14 * ease_out(u, 3)
    ctx.scale(sc, sc)
    if dhaiya in (4, 8):
        a2.draw_planet_2d(ctx, "chandra", -r * 0.56, -20, r * 0.28, t, u, bob=4)
        a2.draw_planet_2d(ctx, "shani", r * 0.52, -20, r * 0.25, t, u, bob=-4)
        ctx.set_dash([12, 8]); ctx.move_to(-r * 0.22, -20); ctx.line_to(r * 0.18, -20)
        stroke(ctx, "#FB7185", 5.5, u); ctx.set_dash([])
        text(ctx, "NATAL MOON", -r * 0.56, r * 0.44, 34, az.CYAN, "display", align="center", bold=True, a=u, max_w=r * 0.90)
        text(ctx, "CHANDRA RASHI", -r * 0.56, r * 0.58, 26, az.MUTED, "cond", align="center", bold=True, a=u, max_w=r * 0.90)
        text(ctx, f"{dhaiya}TH HOUSE", r * 0.52, r * 0.44, 34, "#FB7185", "display", align="center", bold=True, a=u, max_w=r * 0.90)
        text(ctx, "DHAIYA · 2.5 YRS", r * 0.52, r * 0.58, 26, az.TEXT, "cond", align="center", bold=True, a=u, max_w=r * 0.90)
        ctx.restore()
        return
    segs = [
        (1, "PHASE 1", "12TH · RISING", pi * 1.04, pi * 1.33, "#60A5FA"),
        (2, "PHASE 2", "1ST · PEAK", pi * 1.36, pi * 1.64, "#FB7185"),
        (3, "PHASE 3", "2ND · SETTING", pi * 1.67, pi * 1.96, "#FBBF24"),
    ]
    for pnum, head, sub, a0, a1, col in segs:
        act = pnum == phase
        ctx.new_path()
        ctx.arc(0, r * 0.28, r, a0, a1)
        stroke(ctx, col, 48 if act else 30, (1.0 if act else 0.36) * u, cap="round")
        am = (a0 + a1) / 2.0
        tx, ty = (r + 118) * cos(am), r * 0.28 + (r + 118) * sin(am)
        text(ctx, head, tx, ty - 20, 36 if act else 30, col if act else az.MUTED, "display", align="center", bold=True, a=u)
        text(ctx, sub, tx, ty + 20, 26, az.TEXT if act else az.MUTED, "cond", align="center", bold=True, a=u)
        if act:
            a2.draw_planet_2d(ctx, "shani", r * cos(am), r * 0.28 + r * sin(am), 50, t, u, bob=3)
    a2.draw_planet_2d(ctx, "chandra", 0, r * 0.24, 72, t, u, bob=4)
    text(ctx, "NATAL MOON", 0, r * 0.24 + 116, 34, az.CYAN, "cond", align="center", bold=True, a=u)
    text(ctx, "TOTAL: 7.5 YEARS", 0, r * 0.24 + 168, 44, az.GOLD_LT, "display", align="center", bold=True, a=u)
    ctx.restore()


# ------------------------------------------------------------------ 6. Vimshottari Dasha Timeline
def dasha_timeline_2d(ctx, x, y, w, h, periods=None, now_frac=0.42, title="VIMSHOTTARI DASHA (120 YRS)", u=1.0, t=0.0):
    """Proportional horizontal Gantt timeline with Shorts-readable labels for all 9 planets."""
    if u <= 0.01:
        return
    periods = list(VIMSHOTTARI_YEARS if periods is None else periods)
    if not periods:
        return
    total = float(sum(yrs for _, yrs in periods)) or 1.0
    a2.crisp_card(ctx, x - 22, y - 92, w + 44, h + 216, az.CARD_BG, az.GOLD, r=24, lw=3.8, u=u, alpha=0.96)
    text(ctx, title.upper(), x + w / 2.0, y - 34, 42, az.GOLD_LT, "display", align="center", bold=True, a=u, max_w=w)
    cur_x = x
    active_info = None
    now_x = x + clamp(now_frac, 0.0, 1.0) * w
    for i, (slug, yrs) in enumerate(periods):
        bw = w * (yrs / total)
        col = _PLANET_COL.get(slug, az.GOLD)
        uu = ease_out(seg(u, i * 0.05, 0.50 + i * 0.05), 3)
        is_now = (cur_x <= now_x < cur_x + bw) or (i == len(periods) - 1 and abs(now_x - (x + w)) < 0.5)
        if is_now:
            active_info = (slug, yrs)
        rrect(ctx, cur_x + 2, y, max(4, bw - 4), h, 10)
        fill(ctx, col, (0.98 if is_now else 0.74) * uu, keep=True)
        stroke(ctx, "#FFFBEB" if is_now else az.SKY_TOP, 4.5 if is_now else 2.0, uu)
        if bw >= 34:
            abbr = GRAHA_META.get(slug, {}).get("abbr", slug[:2].title())
            fs_a = 34 if bw >= 68 else 26
            fs_y = 24 if bw >= 68 else 19
            text(ctx, abbr.upper(), cur_x + bw / 2.0, y + h * 0.43, fs_a, "#04181E", "display", align="center", bold=True, a=uu)
            text(ctx, f"{yrs}Y", cur_x + bw / 2.0, y + h * 0.76, fs_y, "#04181E", "mono", align="center", bold=True, a=uu)
        cur_x += bw
    ctx.move_to(now_x, y - 16); ctx.line_to(now_x, y + h + 18)
    stroke(ctx, "#FFFBEB", 5.5, u)
    ctx.arc(now_x, y - 16, 11 + 2 * sin(t * 4.5), 0, TAU); fill(ctx, "#FDE047", u)
    lbl = f"ACTIVE: {active_info[0].upper()} ({active_info[1]} YRS)" if active_info else "CURRENT PERIOD"
    shimmer_pill(ctx, x + w / 2.0, y + h + 74, min(w, 640), 74, lbl, "#04181E", "#FDE047", "#FFFBEB", t=t, u=u, sz=32)


# ------------------------------------------------------------------ 7. Panchang 5-Limb Card + Muhurat Bar
def panchang_card_2d(ctx, x, y, w, h, items=None, abhijit="11:45 - 12:33", rahu_kaal="13:30 - 15:00",
                     abhijit_span=(0.48, 0.55), rahu_span=(0.625, 0.75), u=1.0):
    """5-limb Panchang table (default Guruwar/Thursday Rahu Kaal accurate!) with Shorts-readable type."""
    if u <= 0.01:
        return
    rows = list(items if items is not None else [
        ("TITHI", "Shukla Ekadashi"),
        ("VARA", "Guruwar (Thursday)"),
        ("NAKSHATRA", "Pushya"),
        ("YOGA", "Siddha Yoga"),
        ("KARANA", "Bava"),
    ])
    a2.crisp_card(ctx, x, y, w, h, az.CARD_BG, az.GOLD, r=26, lw=4.0, u=u, alpha=0.96)
    row_h = (h - 245) / max(1, len(rows))
    for i, (k, v) in enumerate(rows):
        uu = ease_out(seg(u, i * 0.07, 0.45 + i * 0.07), 3)
        ry = y + 32 + i * row_h
        if i:
            ctx.move_to(x + 36, ry - 4); ctx.line_to(x + w - 36, ry - 4)
            stroke(ctx, az.GOLD, 1.8, 0.30 * uu)
        text(ctx, k.upper(), x + 44, ry + row_h * 0.58, 32, az.GOLD_LT, "cond", align="left", bold=True, a=uu, max_w=w * 0.36)
        text(ctx, v, x + w - 44, ry + row_h * 0.58, 38, az.TEXT, "display", align="right", bold=True, a=uu, max_w=w * 0.58)
    bx, by, bw, bh = x + 42, y + h - 134, w - 84, 38
    text(ctx, "06:00 SUNRISE", bx, by - 16, 24, az.MUTED, "mono", align="left", bold=True, a=u)
    text(ctx, "18:00 SUNSET", bx + bw, by - 16, 24, az.MUTED, "mono", align="right", bold=True, a=u)
    rrect(ctx, bx, by, bw, bh, bh / 2.0)
    fill(ctx, "#FFFFFF", 0.14 * u, keep=True); stroke(ctx, az.GOLD, 2.0, 0.5 * u)
    for (s0, s1), col in ((rahu_span, "#FB7185"), (abhijit_span, "#34D399")):
        rrect(ctx, bx + bw * clamp(s0, 0, 1), by, max(10, bw * clamp(s1 - s0, 0, 1)), bh, bh / 2.0)
        fill(ctx, col, 0.96 * u)
    text(ctx, f"ABHIJIT: {abhijit}", bx, by + bh + 44, 27, "#34D399", "cond", align="left", bold=True, a=u, max_w=bw * 0.49)
    text(ctx, f"RAHU: {rahu_kaal}", bx + bw, by + bh + 44, 27, "#FB7185", "cond", align="right", bold=True, a=u, max_w=bw * 0.49)


# ------------------------------------------------------------------ 8. Ashtakoota Gun Milan 36-Pt Chart
def gun_milan_2d(ctx, x, y, w, h, scores=None, u=1.0, t=0.0):
    """8-row Ashtakoota Gun Milan compatibility chart (clamped accurately to 0..36)."""
    if u <= 0.01:
        return
    vals = list(scores if scores is not None else [1, 2, 3, 3, 4, 5, 6, 4])
    clamped = [clamp(vals[i] if i < len(vals) else 0, 0, mx) for i, (_, mx, _) in enumerate(ASHTAKOOTA)]
    total = int(sum(clamped))
    verdict, vcol = (
        ("EXCELLENT", "#34D399") if total >= 32 else
        ("VERY GOOD", "#A3E635") if total >= 24 else
        ("AVERAGE", "#FBBF24") if total >= 18 else
        ("CAUTION", "#FB7185")
    )
    a2.crisp_card(ctx, x, y, w, h, az.CARD_BG, vcol, r=26, lw=4.2, u=u, alpha=0.96)
    text(ctx, f"{int(round(total * ease_out(u, 3)))} / 36", x + 44, y + 92, 74, vcol, "display", align="left", bold=True, a=u)
    shimmer_pill(ctx, x + w - 184, y + 68, 284, 64, verdict, "#04181E", vcol, "#FFFBEB", t=t, u=u, sz=30)
    row_h = (h - 154) / 8.0
    for i, (nm, mx, _desc) in enumerate(ASHTAKOOTA):
        sc_val = clamped[i]
        uu = ease_out(seg(u, i * 0.06, 0.50 + i * 0.06), 3)
        ry = y + 132 + i * row_h
        text(ctx, nm.upper(), x + 40, ry + row_h * 0.56, 30, az.TEXT, "cond", align="left", bold=True, a=uu, max_w=236)
        bx, bw, bh = x + 286, w - 422, max(20, row_h * 0.44)
        by = ry + (row_h - bh) / 2.0
        rrect(ctx, bx, by, bw, bh, bh / 2.0); fill(ctx, "#FFFFFF", 0.12 * uu)
        fw = max(bh if sc_val > 0 else 0, bw * (sc_val / mx) * uu)
        if fw > 0:
            rrect(ctx, bx, by, fw, bh, bh / 2.0)
            fill(ctx, "#34D399" if sc_val / mx >= 0.75 else "#FBBF24" if sc_val / mx >= 0.5 else "#FB7185", 0.96 * uu)
        text(ctx, f"{int(sc_val)}/{mx}", x + w - 36, ry + row_h * 0.56, 30, az.GOLD_LT, "mono", align="right", bold=True, a=uu)


# ------------------------------------------------------------------ 9. Sarvashtakavarga Heatmap (Sum = 337)
def ashtakavarga_2d(ctx, cx, cy, size, bindus=None, lagna=1, u=1.0, title="SARVASHTAKAVARGA"):
    """4x4 South-style 12-sign heatmap grid (default classical BPHS total = 337 bindus)."""
    if u <= 0.01:
        return
    lagna_num = az.get_rashi(lagna)["num"] if not isinstance(lagna, int) else ((lagna - 1) % 12) + 1
    vals = dict(bindus if bindus is not None else {
        1: 31, 2: 26, 3: 29, 4: 24, 5: 30, 6: 22, 7: 33, 8: 25, 9: 28, 10: 32, 11: 27, 12: 30
    })
    x0, y0 = cx - size / 2.0, cy - size / 2.0
    cell = size / 4.0
    a2.crisp_card(ctx, x0 - 16, y0 - 16, size + 32, size + 32, az.CARD_BG, az.GOLD, r=22, lw=4.2, u=u, alpha=0.96)
    for rnum in range(1, 13):
        gx, gy = _SOUTH_CELLS[rnum]
        rx, ry = x0 + gx * cell, y0 + gy * cell
        b = int(vals.get(rnum, 28))
        bg_c = "#059669" if b >= 28 else "#D97706" if b >= 25 else "#BE123C"
        ctx.rectangle(rx + 2, ry + 2, cell - 4, cell - 4)
        fill(ctx, bg_c, 0.78 * u, keep=True); stroke(ctx, az.GOLD_LT, 2.5, 0.84 * u)
        if rnum == lagna_num:
            ctx.move_to(rx + 2, ry + 28); ctx.line_to(rx + 28, ry + 2); stroke(ctx, "#FFFBEB", 3.2, u)
        text(ctx, _SOUTH_ABBR[rnum], rx + cell / 2.0, ry + 42, max(20, cell * 0.15), "#FFFBEB", "cond", align="center", bold=True, a=u)
        text(ctx, str(b), rx + cell / 2.0, ry + cell * 0.71, max(36, cell * 0.37), "#FFFFFF", "display", align="center", bold=True, a=u)
    ctx.rectangle(x0 + cell, y0 + cell, cell * 2, cell * 2)
    fill(ctx, az.SKY_TOP, 0.94 * u, keep=True); stroke(ctx, az.GOLD, 3.2, 0.88 * u)
    text(ctx, title.upper(), cx, cy - 38, max(22, size * 0.052), az.GOLD_LT, "display", align="center", bold=True, a=u, max_w=cell * 1.84)
    text(ctx, "28+ STRONG · 25-27 AVG", cx, cy + 16, max(18, size * 0.032), "#6EE7B7", "cond", align="center", bold=True, a=u, max_w=cell * 1.84)
    text(ctx, "<25 NEEDS EFFORT", cx, cy + 56, max(18, size * 0.032), "#FDA4AF", "cond", align="center", bold=True, a=u, max_w=cell * 1.84)


# ------------------------------------------------------------------ 10. Dignity Gauge (Neecha -> Uchcha)
def dignity_gauge_2d(ctx, x, y, w, h, planet="guru", level=0.88, sign_label=None, u=1.0):
    """Horizontal Neecha -> Neutral -> Uchcha gauge with bold Shorts-readable labels."""
    if u <= 0.01:
        return
    P = az.get_planet(planet)
    ex_s, ex_d, db_s, db_d = DIGNITIES.get(P["slug"], ("-", 0, "-", 0))
    lv = clamp(level, 0.0, 1.0) * ease_out(u, 3)
    a2.crisp_card(ctx, x, y, w, h, az.CARD_BG, az.GOLD, r=24, lw=3.8, u=u, alpha=0.96)
    bx, bw, bh = x + 48, w - 96, 40
    by = y + h * 0.44
    rrect(ctx, bx, by, bw, bh, bh / 2.0)
    ctx.set_source(lin(bx, by, bx + bw, by, [(0, "#FB7185", u), (0.5, "#FBBF24", u), (1, "#34D399", u)]))
    ctx.fill()
    mx = bx + bw * lv
    ctx.arc(mx, by + bh / 2.0, 28, 0, TAU); fill(ctx, "#FFFBEB", u, keep=True); stroke(ctx, "#04181E", 5.5, u)
    text(ctx, f"NEECHA ({db_s[:3].upper()} {db_d}°)", bx, by + bh + 50, 26, "#FB7185", "cond", align="left", bold=True, a=u)
    text(ctx, "NEUTRAL", bx + bw / 2.0, by + bh + 50, 26, "#FBBF24", "cond", align="center", bold=True, a=u)
    text(ctx, f"UCHCHA ({ex_s[:3].upper()} {ex_d}°)", bx + bw, by + bh + 50, 26, "#34D399", "cond", align="right", bold=True, a=u)
    head = f"{P['name'].upper()} DIGNITY" + (f" · {sign_label.upper()}" if sign_label else "")
    text(ctx, head, x + w / 2.0, y + 58, 38, az.GOLD_LT, "display", align="center", bold=True, a=u, max_w=w - 72)


# ------------------------------------------------------------------ 11. Retrograde (Vakri) S-Loop
def retrograde_loop_2d(ctx, x, y, w, h, t, planet="budha", progress=0.55, labels=("DIRECT", "VAKRI", "DIRECT"), u=1.0):
    """Animated apparent retrograde S-loop with Shorts-legible station labels."""
    if u <= 0.01:
        return
    lbls = tuple(labels) + ("DIRECT", "VAKRI", "DIRECT")
    P = az.get_planet(planet)
    pts = []
    n = 90
    for i in range(n + 1):
        s = i / n
        if s < 0.34:
            k = s / 0.34
            px, py = x + w * (0.06 + k * 0.60), y + h * (0.72 - k * 0.34)
        elif s < 0.68:
            k = (s - 0.34) / 0.34
            px, py = x + w * (0.66 - k * 0.32), y + h * (0.38 - sin(k * pi) * 0.24 + k * 0.14)
        else:
            k = (s - 0.68) / 0.32
            px, py = x + w * (0.34 + k * 0.60), y + h * (0.52 - k * 0.34)
        pts.append((px, py))
    ctx.new_path()
    for i, (px, py) in enumerate(pts):
        ctx.move_to(px, py) if i == 0 else ctx.line_to(px, py)
    stroke(ctx, az.CYAN, 4.5, 0.38 * u, dash=[10, 10])
    ctx.new_path()
    for i in range(int(n * 0.34), int(n * 0.68) + 1):
        px, py = pts[i]
        ctx.move_to(px, py) if i == int(n * 0.34) else ctx.line_to(px, py)
    stroke(ctx, "#FB7185", 9.0, 0.96 * u)
    for idx, lbl, lc, ox_l, oy_l in (
        (int(n * 0.34), "STATION R", "#FB7185", 58, 52),
        (int(n * 0.68), "DIRECT D", "#34D399", -46, 52),
    ):
        sx, sy = pts[idx]
        ctx.arc(sx, sy, 14, 0, TAU); fill(ctx, lc, u, keep=True); stroke(ctx, "#FFFBEB", 3.5, u)
        text(ctx, lbl, sx + ox_l, sy + oy_l, 28, lc, "cond", align="center", bold=True, a=u)
    ox, oy = pts[int(clamp(progress, 0.0, 1.0) * n)]
    a2.draw_planet_2d(ctx, P["slug"], ox, oy, 42, t, u, bob=0.0)
    text(ctx, lbls[0], x + w * 0.14, y + h * 0.84, 34, "#34D399", "cond", align="center", bold=True, a=u)
    text(ctx, lbls[1], x + w * 0.50, y + h * 0.02, 46, "#FB7185", "display", align="center", bold=True, a=u)
    text(ctx, lbls[2], x + w * 0.86, y + h * 0.10, 34, "#34D399", "cond", align="center", bold=True, a=u)


# ------------------------------------------------------------------ 12. Kaal Sarp Serpent Axis Wheel
def kaal_sarp_2d(ctx, cx, cy, r, t, rahu_house=1, planets=None, u=1.0):
    """12-house circle with animated serpent arc trapping planets (uses canonical Ch/Sk)."""
    if u <= 0.01:
        return
    planets = list(planets if planets is not None else [
        ("Su", 0.10), ("Ch", 0.23), ("Ma", 0.36), ("Bu", 0.50), ("Gu", 0.64), ("Sk", 0.77), ("Sa", 0.90)
    ])
    a_start = -pi / 2.0 + ((rahu_house - 1) % 12) * (TAU / 12.0)
    a_end = a_start + pi
    ctx.save()
    ctx.translate(cx, cy)
    ctx.arc(0, 0, r, 0, TAU); fill(ctx, az.CARD_BG, 0.92 * u, keep=True); stroke(ctx, az.GOLD, 3.2, 0.48 * u)
    for i in range(12):
        a = -pi / 2.0 + i * (TAU / 12.0)
        ctx.move_to(r * 0.40 * cos(a), r * 0.40 * sin(a)); ctx.line_to(r * cos(a), r * sin(a))
        stroke(ctx, az.GOLD, 1.8, 0.30 * u)
    segs = 18
    for i in range(segs):
        k = i / segs
        ang = lerp(a_start, a_end, k)
        rad_p = r * 0.92 + sin(k * pi * 6 + t * 2.4) * 5.5
        ctx.arc(rad_p * cos(ang), rad_p * sin(ang), 25.0 * (1.0 - 0.55 * k), 0, TAU)
        fill(ctx, "#BE123C" if i % 2 == 0 else "#F59E0B", 0.92 * u)
    a2.draw_planet_2d(ctx, "rahu", r * 0.94 * cos(a_start), r * 0.94 * sin(a_start), 46, t, u, bob=0.0)
    a2.draw_planet_2d(ctx, "ketu", r * 0.94 * cos(a_end), r * 0.94 * sin(a_end), 42, t, u, bob=0.0)
    for abbr, frac in planets:
        ang = lerp(a_start + 0.16, a_end - 0.16, frac)
        px, py = r * 0.63 * cos(ang), r * 0.63 * sin(ang)
        ctx.arc(px, py, 30, 0, TAU); fill(ctx, az.SKY_MID, 0.98 * u, keep=True); stroke(ctx, az.GOLD_LT, 3.0, u)
        text(ctx, str(abbr).upper(), px, py + 9, 26, az.GOLD_LT, "mono", align="center", bold=True, a=u)
    text(ctx, "RAHU-KETU AXIS", 0, 12, max(26, r * 0.105), "#FDA4AF", "display", align="center", bold=True, a=u, max_w=r * 0.72)
    ctx.restore()


# ------------------------------------------------------------------ 13. Lunar Phase Renderer
def moon_phase_2d(ctx, cx, cy, r, phase=0.5, t=0.0, u=1.0, label=None):
    """Flat 2D lunar phase disc with crisp Shorts-legible caption."""
    if u <= 0.01:
        return
    ph = phase % 1.0
    ctx.save()
    ctx.translate(cx, cy + sin(t * 1.4) * 4.0)
    ctx.arc(0, 0, r * 1.18, 0, TAU); stroke(ctx, az.CYAN, 2.8, 0.30 * u)
    ctx.arc(0, 0, r, 0, TAU); fill(ctx, "#0F172A", 0.98 * u)
    ctx.save(); ctx.arc(0, 0, r, 0, TAU); ctx.clip()
    lit_col = "#F1F5F9"
    if 0.01 < ph < 0.99:
        waxing = ph <= 0.5
        ctx.arc(0, 0, r, -pi / 2.0, pi / 2.0) if waxing else ctx.arc(0, 0, r, pi / 2.0, 3 * pi / 2.0)
        fill(ctx, lit_col, u)
        k = cos((ph if waxing else (1.0 - ph)) * 2.0 * pi)
        ell(ctx, 0, 0, abs(k) * r, r); fill(ctx, "#0F172A" if k > 0 else lit_col, u)
    ctx.restore()
    ctx.arc(0, 0, r, 0, TAU); stroke(ctx, "#E2E8F0", 4.5, 0.92 * u)
    if label:
        text(ctx, label.upper(), 0, r + 52, max(28, r * 0.28), az.TEXT, "cond", align="center", bold=True, a=u)
    ctx.restore()


# ------------------------------------------------------------------ 14. NEW! 6 High-Retention Animated Vedic Widgets
def choghadiya_wheel_2d(ctx, cx, cy, r, t, active=0, is_night=False, u=1.0):
    """Animated 8-slice Choghadiya Muhurat wheel with ticking pointer needle."""
    if u <= 0.01 or r <= 20:
        return
    slices = (
        [("AMRIT", "#10B981"), ("SHUBH", "#34D399"), ("LABH", "#22D3EE"), ("CHAL", "#FBBF24"),
         ("UDVEG", "#FB7185"), ("KAAL", "#E11D48"), ("ROG", "#F97316"), ("AMRIT", "#10B981")]
        if not is_night else
        [("SHUBH", "#34D399"), ("AMRIT", "#10B981"), ("CHAL", "#FBBF24"), ("ROG", "#F97316"),
         ("KAAL", "#E11D48"), ("LABH", "#22D3EE"), ("UDVEG", "#FB7185"), ("SHUBH", "#34D399")]
    )
    act = int(active) % 8
    step = TAU / 8.0
    ctx.save()
    ctx.translate(cx, cy)
    sc = 0.86 + 0.14 * ease_out(u, 3)
    ctx.scale(sc, sc)
    for i, (nm, col) in enumerate(slices):
        a0 = -pi / 2.0 + i * step
        a1 = a0 + step
        am = (a0 + a1) / 2.0
        on = i == act
        ctx.new_path()
        ctx.arc(0, 0, r * (1.04 if on else 1.0), a0, a1)
        ctx.arc_negative(0, 0, r * 0.44, a1, a0)
        ctx.close_path()
        fill(ctx, col, (0.94 if on else 0.34) * u, keep=True)
        stroke(ctx, "#FFFBEB" if on else az.SKY_TOP, 4.5 if on else 2.5, u)
        lr = r * 0.72
        text(ctx, nm, lr * cos(am), lr * sin(am) + 10, max(22, r * 0.082),
             "#04181E" if on else "#FFFBEB", "display", align="center", bold=True, a=u)
    # Animated needle targeting active slice with subtle settle wiggle
    tgt = -pi / 2.0 + act * step + step / 2.0 + sin(t * 3.0) * 0.03
    na = lerp(-pi / 2.0 - 1.2, tgt, ease_out(u, 3))
    ctx.move_to(0, 0); ctx.line_to(r * 0.56 * cos(na), r * 0.56 * sin(na))
    stroke(ctx, "#FFFBEB", 9.0, u)
    ctx.arc(0, 0, r * 0.40, 0, TAU); fill(ctx, az.CARD_BG, 0.98 * u, keep=True)
    nm_a, col_a = slices[act]
    stroke(ctx, col_a, 5.5, u)
    text(ctx, "BEST NOW" if col_a in ("#10B981", "#34D399", "#22D3EE") else "ACTIVE", 0, -r * 0.11, max(20, r * 0.068), az.MUTED, "cond", align="center", bold=True, a=u)
    text(ctx, nm_a, 0, r * 0.10, max(30, r * 0.14), col_a, "display", align="center", bold=True, a=u)
    ctx.restore()


def yoga_combo_2d(ctx, cx, cy, size, lagna=1, houses=(1, 4), planets=None, yoga_name="GAJAKESARI YOGA", t=0.0, u=1.0):
    """North Indian Kundli with glowing pulsing triangle/beam linking planets forming a Yoga."""
    if u <= 0.01:
        return
    hs = [((int(h_) - 1) % 12) + 1 for h_ in houses]
    az.kundli(ctx, cx, cy, size, lagna=lagna, planets=planets or {}, u=u, highlight_houses=hs, title="")
    q = size / 4.0
    x0, y0 = cx - size / 2.0, cy - size / 2.0
    pts = [(x0 + _NORTH_CENTERS[h_][0] * q, y0 + _NORTH_CENTERS[h_][1] * q) for h_ in hs]
    pulse = 0.72 + 0.28 * sin(t * 4.2)
    if len(pts) >= 2:
        pairs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if len(pts) >= 3 else [])
        for (ax, ay), (bx, by) in pairs:
            dist = math.hypot(bx - ax, by - ay)
            if dist <= 84:
                continue
            ang = math.atan2(by - ay, bx - ax)
            p0 = (ax + 40 * cos(ang), ay + 40 * sin(ang))
            p1 = (bx - 40 * cos(ang), by - 40 * sin(ang))
            ctx.new_path(); ctx.move_to(*p0); ctx.line_to(*p1); stroke(ctx, "#FDE047", 9.0, 0.36 * pulse * u)
            ctx.new_path(); ctx.move_to(*p0); ctx.line_to(*p1); stroke(ctx, "#FFFBEB", 4.5, 0.96 * u)
    for px, py in pts:
        ctx.arc(px, py, 36 + 5 * pulse, 0, TAU); stroke(ctx, "#FDE047", 4.5, u)
    text(ctx, yoga_name.upper(), cx, y0 - 44, 44, az.GOLD_LT, "display", align="center", bold=True, a=u, max_w=size)


def mangal_dosha_2d(ctx, cx, cy, size, lagna=1, active_house=7, cancelled=False, t=0.0, u=1.0):
    """Manglik check Kundli spotlighting houses 1, 4, 7, 8, 12 with animated verdict seal."""
    if u <= 0.01:
        return
    m_houses = [1, 4, 7, 8, 12]
    ah = ((int(active_house) - 1) % 12) + 1
    az.kundli(ctx, cx, cy, size, lagna=lagna, planets={ah: ["Ma"]}, u=u, highlight_houses=m_houses, title="")
    q = size / 4.0
    x0, y0 = cx - size / 2.0, cy - size / 2.0
    px, py = x0 + _NORTH_CENTERS[ah][0] * q, y0 + _NORTH_CENTERS[ah][1] * q
    col = "#34D399" if cancelled else "#FB7185"
    ctx.arc(px, py, 34 + 6 * sin(t * 4.0), 0, TAU); stroke(ctx, col, 6.0, u)
    text(ctx, "HOUSES: 1 · 4 · 7 · 8 · 12", cx, y0 - 42, 34, az.GOLD_LT, "cond", align="center", bold=True, a=u, max_w=size)
    stamp_txt = "DOSHA CANCELLED" if cancelled else "MANGAL DOSHA ACTIVE"
    shimmer_pill(ctx, cx, cy + size / 2.0 + 104, min(size, 640), 82, stamp_txt, "#04181E", col, "#FFFBEB", t=t, u=u, sz=34)


def rashi_match_2d(ctx, cx, cy, rashi_a="mesha", rashi_b="tula", pct=84, t=0.0, u=1.0):
    """Animated compatibility duel with two Rashi medallions and live-counting % ring."""
    if u <= 0.01:
        return
    ra, rb = az.get_rashi(rashi_a), az.get_rashi(rashi_b)
    dx = 290
    pulse = 1.0 + 0.05 * sin(t * 3.4)
    # Connecting energy arc
    ctx.new_path()
    ctx.move_to(cx - dx + 130, cy - 20)
    ctx.curve_to(cx - 80, cy - 220, cx + 80, cy - 220, cx + dx - 130, cy - 20)
    stroke(ctx, "#F472B6", 8.0, 0.72 * u)
    # Left & Right Rashi medallions
    for rx, R, sgn in ((cx - dx, ra, -1), (cx + dx, rb, 1)):
        ctx.save(); ctx.translate(rx, cy - 20 + sin(t * 2.0 + sgn) * 6.0)
        ctx.arc(0, 0, 150, 0, TAU); fill(ctx, az.CARD_BG, 0.96 * u, keep=True); stroke(ctx, R["color"], 6.0, u)
        az.rashi_icon(ctx, 0, 0, 96, R, t=t, u=u, glow=False)
        text(ctx, R["name"].upper(), 0, 206, 42, az.GOLD_LT, "display", align="center", bold=True, a=u)
        ctx.restore()
    # Center % badge
    val = int(round(clamp(pct, 0, 100) * ease_out(u, 3)))
    vc = "#34D399" if pct >= 75 else "#FBBF24" if pct >= 50 else "#FB7185"
    ctx.save(); ctx.translate(cx, cy - 150); ctx.scale(pulse, pulse)
    ctx.arc(0, 0, 86, 0, TAU); fill(ctx, az.CARD_BG, 0.98 * u, keep=True); stroke(ctx, vc, 6.0, u)
    text(ctx, f"{val}%", 0, 18, 56, vc, "display", align="center", bold=True, a=u)
    ctx.restore()


def tattva_balance_2d(ctx, x, y, w, h, values=None, t=0.0, u=1.0):
    """Animated 4-Tattva element balance (Agni, Prithvi, Vayu, Jal) vertical columns."""
    if u <= 0.01:
        return
    items = list(values if values is not None else [
        ("AGNI", 82, "#F97316"), ("PRITHVI", 64, "#34D399"),
        ("VAYU", 91, "#22D3EE"), ("JAL", 55, "#60A5FA"),
    ])
    gap = 34
    bw = (w - gap * (len(items) - 1)) / max(1, len(items))
    base_y = y + h - 86
    max_bh = h - 180
    for i, (nm, val, col) in enumerate(items):
        uu = ease_out(seg(u, i * 0.09, 0.65 + i * 0.09), 3)
        bx = x + i * (bw + gap)
        bh = max(24, max_bh * (clamp(val, 0, 100) / 100.0) * uu)
        rrect(ctx, bx, base_y - max_bh, bw, max_bh, 22); fill(ctx, "#FFFFFF", 0.08 * uu)
        rrect(ctx, bx, base_y - bh, bw, bh, 22)
        fill(ctx, col, 0.94 * uu, keep=True); stroke(ctx, "#FFFBEB", 3.5, uu)
        text(ctx, f"{int(round(val * uu))}%", bx + bw / 2.0, base_y - bh - 20, 42, col, "display", align="center", bold=True, a=uu)
        text(ctx, nm.upper(), bx + bw / 2.0, base_y + 46, 30, az.TEXT, "cond", align="center", bold=True, a=uu, max_w=bw)


def energy_radar_2d(ctx, cx, cy, r, metrics=None, t=0.0, u=1.0, col="#22D3EE"):
    """Animated hexagonal cosmic radar chart with bold Shorts-readable axis labels."""
    if u <= 0.01:
        return
    data = list(metrics if metrics is not None else [
        ("CAREER", 90), ("WEALTH", 84), ("LOVE", 74),
        ("HEALTH", 78), ("WISDOM", 88), ("LUCK", 92),
    ])
    n = len(data)
    k = ease_out(u, 3)
    ctx.save()
    ctx.translate(cx, cy)
    for ring_f in (0.33, 0.66, 1.0):
        ctx.new_path()
        for i in range(n):
            a = -pi / 2.0 + i * (TAU / n)
            px, py = r * ring_f * cos(a), r * ring_f * sin(a)
            ctx.move_to(px, py) if i == 0 else ctx.line_to(px, py)
        ctx.close_path(); stroke(ctx, az.GOLD, 2.0, (0.45 if ring_f == 1.0 else 0.22) * u)
    for i in range(n):
        a = -pi / 2.0 + i * (TAU / n)
        ctx.move_to(0, 0); ctx.line_to(r * cos(a), r * sin(a)); stroke(ctx, az.GOLD, 1.6, 0.22 * u)
    # Animated data polygon
    ctx.new_path()
    pts = []
    for i, (_lbl, val) in enumerate(data):
        a = -pi / 2.0 + i * (TAU / n)
        vr = r * (clamp(val, 0, 100) / 100.0) * k
        pts.append((vr * cos(a), vr * sin(a)))
        ctx.move_to(*pts[-1]) if i == 0 else ctx.line_to(*pts[-1])
    ctx.close_path()
    fill(ctx, col, 0.34 * u, keep=True); stroke(ctx, "#FFFBEB", 4.5, u)
    for i, ((lbl, val), (px, py)) in enumerate(zip(data, pts)):
        ctx.arc(px, py, 10 + 2 * sin(t * 3.5 + i), 0, TAU); fill(ctx, "#FDE047", u)
        a = -pi / 2.0 + i * (TAU / n)
        lx, ly = (r + 74) * cos(a), (r + 74) * sin(a)
        text(ctx, lbl.upper(), lx, ly - 6, 28, az.TEXT, "cond", align="center", bold=True, a=u)
        text(ctx, f"{int(round(val * k))}%", lx, ly + 28, 30, "#FDE047", "display", align="center", bold=True, a=u)
    ctx.restore()


# ------------------------------------------------------------------ 15. Sacred Props (Shorts-readable)
def gemstone_2d(ctx, cx, cy, r, key="pukhraj", t=0.0, u=1.0):
    if u <= 0.01:
        return
    G = NAVARATNA.get(key, NAVARATNA["pukhraj"])
    c_main, c_hi, c_dk = G["color"], G["hi"], G["dk"]
    ctx.save(); ctx.translate(cx, cy + sin(t * 1.6) * 5.0)
    sc = 0.80 + 0.20 * ease_out(u, 3); ctx.scale(sc, sc)
    ctx.arc(0, 0, r * 1.18, 0, TAU); stroke(ctx, c_main, 2.8, 0.38 * u)
    if key == "moti":
        ctx.arc(0, 0, r * 0.86, 0, TAU); fill(ctx, c_main, u, keep=True); stroke(ctx, "#FFFFFF", 5.0, u)
        ctx.arc(-r * 0.28, -r * 0.28, r * 0.22, 0, TAU); fill(ctx, "#FFFFFF", 0.72 * u)
    else:
        outer = [(r * 0.82 * cos(i * pi / 4.0 + pi / 8.0), r * 0.96 * sin(i * pi / 4.0 + pi / 8.0)) for i in range(8)]
        inner = [(px * 0.56, py * 0.56) for px, py in outer]
        for i in range(8):
            j = (i + 1) % 8
            fc = c_hi if i in (0, 7, 6) else c_dk if i in (2, 3, 4) else c_main
            ctx.new_path(); ctx.move_to(*outer[i]); ctx.line_to(*outer[j]); ctx.line_to(*inner[j]); ctx.line_to(*inner[i]); ctx.close_path()
            fill(ctx, fc, 0.96 * u, keep=True); stroke(ctx, "#FFFBEB", 2.0, 0.55 * u)
        ctx.new_path()
        for i, p in enumerate(inner):
            ctx.move_to(*p) if i == 0 else ctx.line_to(*p)
        ctx.close_path(); fill(ctx, c_main, 0.96 * u, keep=True); stroke(ctx, c_hi, 2.5, 0.85 * u)
        ctx.new_path()
        for i, p in enumerate(outer):
            ctx.move_to(*p) if i == 0 else ctx.line_to(*p)
        ctx.close_path(); stroke(ctx, "#FFFBEB", 4.5, 0.92 * u)
    a2.spark_2d(ctx, r * 0.56, -r * 0.62, max(14, r * 0.17), "#FFFBEB", u)
    ctx.restore()


def rudraksha_2d(ctx, cx, cy, r, mukhi=5, t=0.0, u=1.0):
    if u <= 0.01:
        return
    m = max(1, min(14, int(mukhi)))
    ctx.save(); ctx.translate(cx, cy + sin(t * 1.4) * 4.0)
    sc = 0.82 + 0.18 * ease_out(u, 3); ctx.scale(sc, sc)
    for sgn in (-1, 1):
        rrect(ctx, -r * 0.34, sgn * r * 0.82 - r * 0.10, r * 0.68, r * 0.20, r * 0.08)
        fill(ctx, "#FBBF24", u, keep=True); stroke(ctx, "#FEF3C7", 3.0, u)
    ctx.arc(0, 0, r * 0.86, 0, TAU); fill(ctx, "#78350F", u, keep=True); stroke(ctx, "#FDE68A", 4.0, u)
    ctx.save(); ctx.arc(0, 0, r * 0.84, 0, TAU); ctx.clip()
    for i in range(m):
        fx = -0.68 + (i + 0.5) * (1.36 / m)
        ctx.new_path(); ctx.move_to(fx * r * 0.35, -r * 0.86)
        ctx.curve_to(fx * r * 1.25, -r * 0.28, fx * r * 1.25, r * 0.28, fx * r * 0.35, r * 0.86)
        stroke(ctx, "#451A03", 5.0, 0.85 * u)
    ctx.restore()
    ctx.arc(0, 0, r * 0.86, 0, TAU); stroke(ctx, "#F59E0B", 3.5, 0.8 * u)
    text(ctx, f"{m} MUKHI", 0, r + 52, 34, az.GOLD_LT, "display", align="center", bold=True, a=u)
    ctx.restore()


def mantra_counter_2d(ctx, cx, cy, r, t, count=108, total=108, mantra="OM NAMAH SHIVAYA", u=1.0):
    if u <= 0.01:
        return
    tot = max(1, int(total))
    n_beads = min(36, tot)
    lit = int(round(clamp(count / tot, 0.0, 1.0) * n_beads * ease_out(u, 3)))
    ctx.save(); ctx.translate(cx, cy)
    for i in range(n_beads):
        a = -pi / 2.0 + i * (TAU / n_beads)
        on = i < lit
        pulse_b = 11.5 if on and i == int(t * 6) % max(1, lit) else (10.5 if on else 7.5)
        ctx.arc(r * cos(a), r * sin(a), pulse_b, 0, TAU)
        fill(ctx, "#FDE047" if on else "#475569", (0.98 if on else 0.55) * u)
    ctx.arc(0, 0, r * 0.84, 0, TAU); fill(ctx, az.CARD_BG, 0.94 * u, keep=True); stroke(ctx, az.GOLD, 3.5, 0.82 * u)
    text(ctx, f"{int(round(count * ease_out(u, 3)))}", 0, -4, max(54, r * 0.48), az.GOLD_LT, "display", align="center", bold=True, a=u)
    text(ctx, f"/ {tot} JAAP", 0, r * 0.25, max(24, r * 0.14), az.CYAN, "cond", align="center", bold=True, a=u)
    if mantra:
        text(ctx, mantra.upper(), 0, r + 66, 38, az.GOLD_LT, "display", align="center", bold=True, a=u, max_w=core.W - 96)
    ctx.restore()


def kalash_2d(ctx, cx, cy, r, t, u=1.0):
    if u <= 0.01:
        return
    ctx.save(); ctx.translate(cx, cy + sin(t * 1.4) * 4.0)
    sc = 0.82 + 0.18 * ease_out(u, 3); ctx.scale(sc, sc)
    for ang in (-0.85, -0.42, 0.0, 0.42, 0.85):
        ctx.save(); ctx.rotate(ang)
        ctx.move_to(0, -r * 0.28); ctx.curve_to(r * 0.20, -r * 0.62, r * 0.16, -r * 0.86, 0, -r * 0.96)
        ctx.curve_to(-r * 0.16, -r * 0.86, -r * 0.20, -r * 0.62, 0, -r * 0.28)
        fill(ctx, "#10B981", u, keep=True); stroke(ctx, "#A7F3D0", 2.5, u); ctx.restore()
    ell(ctx, 0, -r * 0.46, r * 0.26, r * 0.30); fill(ctx, "#92400E", u, keep=True); stroke(ctx, "#FDE68A", 3.0, u)
    ctx.new_path(); ctx.move_to(-r * 0.30, -r * 0.24); ctx.line_to(r * 0.30, -r * 0.24)
    ctx.curve_to(r * 0.86, r * 0.12, r * 0.72, r * 0.86, 0, r * 0.88)
    ctx.curve_to(-r * 0.72, r * 0.86, -r * 0.86, r * 0.12, -r * 0.30, -r * 0.24); ctx.close_path()
    fill(ctx, "#EA580C", u, keep=True); stroke(ctx, "#FEF3C7", 4.5, u)
    ctx.move_to(-r * 0.56, r * 0.32); ctx.line_to(r * 0.56, r * 0.32); stroke(ctx, "#FDE047", 6.0, u)
    rrect(ctx, -r * 0.34, -r * 0.32, r * 0.68, r * 0.14, r * 0.06); fill(ctx, "#FBBF24", u, keep=True); stroke(ctx, "#FFFBEB", 3.0, u)
    ctx.restore()


def scroll_2d(ctx, cx, cy, w, h, lines=None, title="SHUBH VACHAN", u=1.0):
    if u <= 0.01:
        return
    rows = list(lines if lines is not None else ["Dharma Rakshati Rakshitah"])
    ctx.save(); ctx.translate(cx, cy + (1.0 - ease_out(u, 3)) * 22.0)
    a2.crisp_card(ctx, -w / 2.0, -h / 2.0, w, h, "#3B1E08", "#FBBF24", r=18, lw=4.5, u=u, alpha=0.96)
    for sx in (-w / 2.0 - 10, w / 2.0 - 18):
        rrect(ctx, sx, -h / 2.0 - 18, 28, h + 36, 14); fill(ctx, "#D97706", u, keep=True); stroke(ctx, "#FEF3C7", 3.5, u)
    top_y = -h / 2.0 + 62
    if title:
        text(ctx, title.upper(), 0, top_y, 34, "#FDE047", "cond", align="center", bold=True, a=u, max_w=w - 64)
        top_y += 66
    avail = h / 2.0 - top_y - 26
    step = min(56, avail / max(1, len(rows))) if rows else 48
    for i, ln in enumerate(rows[:4]):
        text(ctx, ln, 0, top_y + i * step, 42 if len(rows) <= 2 else 34, "#FFFBEB", "display", align="center", bold=True, a=u, max_w=w - 84)
    ctx.restore()


def lotus_2d(ctx, cx, cy, r, t, u=1.0, col="#F472B6", hi="#FCE7F3"):
    if u <= 0.01:
        return
    ctx.save(); ctx.translate(cx, cy + sin(t * 1.4) * 4.0)
    sc = (0.82 + 0.18 * ease_out(u, 3)) * (1.0 + 0.025 * sin(t * 2.5)); ctx.scale(sc, sc)
    for ang, ln, wd, fc in (
        (-1.15, 0.90, 0.30, "#BE185D"), (1.15, 0.90, 0.30, "#BE185D"),
        (-0.62, 0.98, 0.32, col), (0.62, 0.98, 0.32, col), (0.0, 1.05, 0.34, hi),
    ):
        ctx.save(); ctx.rotate(ang)
        ctx.new_path(); ctx.move_to(0, r * 0.38)
        ctx.curve_to(r * wd, 0, r * wd * 0.72, -r * ln * 0.78, 0, -r * ln)
        ctx.curve_to(-r * wd * 0.72, -r * ln * 0.78, -r * wd, 0, 0, r * 0.38); ctx.close_path()
        fill(ctx, fc, 0.95 * u, keep=True); stroke(ctx, "#FFF1F2", 3.0, 0.85 * u); ctx.restore()
    ctx.arc(0, r * 0.34, r * 0.22, 0, TAU); fill(ctx, "#FDE047", u, keep=True); stroke(ctx, "#FFFBEB", 3.0, u)
    ctx.restore()


# ------------------------------------------------------------------ 16. Timelines & 36-Icon Glyph Pack
def timeline_v_2d(ctx, x, y0, y1, events, u=1.0):
    if u <= 0.01 or not events:
        return
    cw = core.W
    ctx.move_to(x, y0); ctx.line_to(x, lerp(y0, y1, ease_out(u, 3))); stroke(ctx, az.GOLD, 8.0, 0.92 * u)
    step = (y1 - y0) / max(1, len(events) - 1) if len(events) > 1 else 0
    for i, (dt, lbl, col) in enumerate(events):
        uu = ease_out(seg(u, i * 0.09, 0.55 + i * 0.09), 3)
        yy = y0 + i * step
        ctx.arc(x, yy, 22, 0, TAU); fill(ctx, col, uu, keep=True); stroke(ctx, "#FFFBEB", 4.5, uu)
        text(ctx, dt, x + 56, yy + 4, 62, col, "display", align="left", bold=True, a=uu, max_w=cw - x - 96)
        text(ctx, lbl, x + 56, yy + 60, 36, az.TEXT, "cond", align="left", bold=True, a=uu, max_w=cw - x - 96)


def timeline_h_2d(ctx, x0, x1, y, milestones, u=1.0):
    if u <= 0.01 or not milestones:
        return
    ctx.move_to(x0, y); ctx.line_to(lerp(x0, x1, ease_out(u, 3)), y); stroke(ctx, az.GOLD, 9.0, 0.92 * u)
    for i, (frac, dt, lbl, col) in enumerate(milestones):
        uu = ease_out(seg(u, i * 0.10, 0.55 + i * 0.10), 3)
        mx = lerp(x0, x1, clamp(frac, 0.0, 1.0))
        align = "left" if frac <= 0.12 else ("right" if frac >= 0.88 else "center")
        ctx.arc(mx, y, 22, 0, TAU); fill(ctx, col, uu, keep=True); stroke(ctx, "#FFFBEB", 4.0, uu)
        text(ctx, dt, mx, y - 46, 46, col, "display", align=align, bold=True, a=uu, max_w=(x1 - x0) * 0.45)
        text(ctx, lbl, mx, y + 64, 30, az.TEXT, "cond", align=align, bold=True, a=uu, max_w=(x1 - x0) * 0.45)


def extra_glyph_2d(ctx, kind, cx, cy, s, col, u=1.0, a=1.0):
    """20 extra flat line icons (delegates original 16 to astro_2d.glyph_2d = 36 total)."""
    if u <= 0.01 or s <= 0:
        return
    extra = {
        "coin", "brief", "moon", "lock", "home", "car", "heart", "cap", "cart", "sweet",
        "book", "clock", "globe", "shield", "vault", "calendar", "lotus", "mountain", "scale", "crown",
    }
    if kind not in extra:
        return a2.glyph_2d(ctx, kind, cx, cy, s, col, u, a)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    src(ctx, col, a * u); ctx.set_line_width(5.5 / s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if kind == "coin":
        ctx.arc(0, 0, 0.72, 0, TAU); ctx.stroke(); ctx.arc(0, 0, 0.48, 0, TAU); ctx.stroke()
        ctx.move_to(0, -0.26); ctx.line_to(0, 0.26); ctx.stroke(); ctx.move_to(-0.20, 0); ctx.line_to(0.20, 0); ctx.stroke()
    elif kind == "brief":
        rrect(ctx, -0.74, -0.34, 1.48, 0.96, 0.14); ctx.stroke(); rrect(ctx, -0.28, -0.60, 0.56, 0.26, 0.08); ctx.stroke()
        ctx.move_to(-0.74, 0.08); ctx.line_to(0.74, 0.08); ctx.stroke()
    elif kind == "moon":
        ctx.arc(0.08, 0, 0.66, 0.55, TAU - 0.55); ctx.arc_negative(0.32, 0, 0.50, TAU - 0.70, 0.70); ctx.close_path(); ctx.stroke()
    elif kind == "lock":
        rrect(ctx, -0.54, -0.10, 1.08, 0.80, 0.14); ctx.stroke(); ctx.arc(0, -0.10, 0.34, pi, TAU); ctx.stroke(); ctx.arc(0, 0.28, 0.10, 0, TAU); ctx.fill()
    elif kind == "home":
        ctx.move_to(-0.74, 0.04); ctx.line_to(0, -0.68); ctx.line_to(0.74, 0.04); ctx.stroke()
        ctx.move_to(-0.54, -0.14); ctx.line_to(-0.54, 0.68); ctx.line_to(0.54, 0.68); ctx.line_to(0.54, -0.14); ctx.stroke()
    elif kind == "car":
        ctx.move_to(-0.78, 0.18); ctx.line_to(-0.62, -0.22); ctx.line_to(-0.34, -0.46); ctx.line_to(0.34, -0.46); ctx.line_to(0.62, -0.22); ctx.line_to(0.78, 0.18); ctx.close_path(); ctx.stroke()
        ctx.arc(-0.44, 0.34, 0.18, 0, TAU); ctx.stroke(); ctx.arc(0.44, 0.34, 0.18, 0, TAU); ctx.stroke()
    elif kind == "heart":
        ctx.move_to(0, 0.64); ctx.curve_to(-0.92, 0.08, -0.64, -0.68, 0, -0.18); ctx.curve_to(0.64, -0.68, 0.92, 0.08, 0, 0.64); ctx.stroke()
    elif kind == "cap":
        ctx.move_to(-0.82, -0.10); ctx.line_to(0, -0.54); ctx.line_to(0.82, -0.10); ctx.line_to(0, 0.34); ctx.close_path(); ctx.stroke()
        ctx.move_to(-0.46, 0.12); ctx.line_to(-0.46, 0.48); ctx.curve_to(-0.18, 0.66, 0.18, 0.66, 0.46, 0.48); ctx.line_to(0.46, 0.12); ctx.stroke()
    elif kind == "cart":
        ctx.move_to(-0.78, -0.52); ctx.line_to(-0.56, -0.52); ctx.line_to(-0.38, 0.24); ctx.line_to(0.58, 0.24); ctx.line_to(0.76, -0.32); ctx.line_to(-0.48, -0.32); ctx.stroke()
        ctx.arc(-0.26, 0.56, 0.12, 0, TAU); ctx.fill(); ctx.arc(0.48, 0.56, 0.12, 0, TAU); ctx.fill()
    elif kind == "sweet":
        ctx.arc(0, 0, 0.50, 0, TAU); ctx.stroke(); ctx.move_to(-0.50, 0); ctx.line_to(-0.78, -0.26); ctx.line_to(-0.78, 0.26); ctx.close_path(); ctx.stroke()
        ctx.move_to(0.50, 0); ctx.line_to(0.78, -0.26); ctx.line_to(0.78, 0.26); ctx.close_path(); ctx.stroke()
    elif kind == "book":
        rrect(ctx, -0.60, -0.68, 1.20, 1.36, 0.10); ctx.stroke(); ctx.move_to(-0.34, -0.68); ctx.line_to(-0.34, 0.68); ctx.stroke()
        ctx.move_to(-0.12, -0.24); ctx.line_to(0.38, -0.24); ctx.move_to(-0.12, 0.08); ctx.line_to(0.38, 0.08); ctx.stroke()
    elif kind == "clock":
        ctx.arc(0, 0, 0.72, 0, TAU); ctx.stroke(); ctx.move_to(0, 0); ctx.line_to(0, -0.44); ctx.move_to(0, 0); ctx.line_to(0.34, 0.18); ctx.stroke()
    elif kind == "globe":
        ctx.arc(0, 0, 0.72, 0, TAU); ctx.stroke(); ell(ctx, 0, 0, 0.34, 0.72); ctx.stroke(); ctx.move_to(-0.72, 0); ctx.line_to(0.72, 0); ctx.stroke()
    elif kind == "shield":
        ctx.move_to(0, -0.74); ctx.line_to(0.62, -0.48); ctx.line_to(0.54, 0.24); ctx.line_to(0, 0.76); ctx.line_to(-0.54, 0.24); ctx.line_to(-0.62, -0.48); ctx.close_path(); ctx.stroke()
    elif kind == "vault":
        rrect(ctx, -0.68, -0.62, 1.36, 1.24, 0.16); ctx.stroke(); ctx.arc(0, 0, 0.30, 0, TAU); ctx.stroke()
        for ang in (0, pi / 2, pi, 1.5 * pi):
            ctx.move_to(0, 0); ctx.line_to(0.30 * cos(ang), 0.30 * sin(ang)); ctx.stroke()
    elif kind == "calendar":
        rrect(ctx, -0.68, -0.52, 1.36, 1.18, 0.14); ctx.stroke(); ctx.move_to(-0.68, -0.18); ctx.line_to(0.68, -0.18); ctx.stroke()
        ctx.move_to(-0.34, -0.72); ctx.line_to(-0.34, -0.36); ctx.move_to(0.34, -0.72); ctx.line_to(0.34, -0.36); ctx.stroke()
    elif kind == "lotus":
        ctx.move_to(0, 0.42); ctx.curve_to(0.34, 0, 0.24, -0.58, 0, -0.76); ctx.curve_to(-0.24, -0.58, -0.34, 0, 0, 0.42); ctx.stroke()
        ctx.move_to(0, 0.42); ctx.curve_to(-0.68, 0.30, -0.82, -0.18, -0.60, -0.44); ctx.stroke()
        ctx.move_to(0, 0.42); ctx.curve_to(0.68, 0.30, 0.82, -0.18, 0.60, -0.44); ctx.stroke()
    elif kind == "mountain":
        ctx.move_to(-0.78, 0.56); ctx.line_to(-0.18, -0.54); ctx.line_to(0.22, 0.14); ctx.line_to(0.46, -0.24); ctx.line_to(0.80, 0.56); ctx.close_path(); ctx.stroke()
    elif kind == "scale":
        ctx.move_to(0, -0.62); ctx.line_to(0, 0.62); ctx.move_to(-0.34, 0.62); ctx.line_to(0.34, 0.62); ctx.stroke()
        ctx.move_to(-0.66, -0.34); ctx.line_to(0.66, -0.34); ctx.stroke(); ctx.arc(-0.56, 0.16, 0.20, 0, pi); ctx.stroke(); ctx.arc(0.56, 0.16, 0.20, 0, pi); ctx.stroke()
    elif kind == "crown":
        ctx.move_to(-0.72, 0.48); ctx.line_to(-0.62, -0.34); ctx.line_to(-0.22, 0.06); ctx.line_to(0, -0.52)
        ctx.line_to(0.22, 0.06); ctx.line_to(0.62, -0.34); ctx.line_to(0.72, 0.48); ctx.close_path(); ctx.stroke()
    ctx.restore()
