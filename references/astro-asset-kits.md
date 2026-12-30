# Reusable Astrology Asset Kits (`astro_2d` & `astro_3d`)

Canonical shared prop libraries for **VedaAstro** 9:16 Rashifal Shorts (and any future astrology film).
Both live directly in `scripts/techcm/`, need zero external downloads, and support all 9 Navagraha slugs
(`shani`, `guru`, `budha`, `rahu`, `ketu`, `mangal`, `surya`, `chandra`, `shukra`).

## Choosing Finish & Style

| Edition | Import | Finish preset | When to use |
|---|---|---|---|
| **Pure flat 2D (crisp text)** | `from techcm import astro as az, astro_2d as a2` | `Film(preset="shorts", finish="crisp_astro")` | Zero 3D, zero blurry halo behind text (`bloom=0.0`), sharp editorial vectors |
| **2D + ray-shaded 3D hybrid** | `from techcm import astro as az, astro_3d as a3` | `crisp_astro` (sharp text) or `vibrant_astro` (soft glow) | Ray-shaded planets, split Saturn rings, perspective armillary/props |

> **Why `crisp_astro` exists:** `FINISH["vibrant_astro"]` sets `bloom=0.30`, which runs on the whole frame *after* text is drawn and smears a hazy glow behind bright letters. `FINISH["crisp_astro"]` sets `bloom=0.0` while keeping vibrant saturation (`1.18`), light contrast (`1.08`), gentle vignette (`0.22`), and subtle grain (`0.012`).

## Extra High-Contrast Palettes (`a2.register_palettes()`)

Call `a2.register_palettes()` once at the top of `film.py` to add these four palettes to `az.PALETTES` without altering the classic `cosmic`, `vedic_gold`, or `midnight` presets:

- `aqua_jade` — peacock teal + turquoise + champagne gold (air/Mercury signs, Mithun primary)
- `amber_bronze` — dark royal bronze + marigold gold + lime-jade (exalted Guru, wealth, remedies)
- `crimson_slate` — obsidian-plum + coral-red + silver-gold (Rahu/Ketu, eclipse, caution beats)
- `jade_champagne` — deep sea-jade + chartreuse-emerald + bright gold (peak 11th gains, finale)

## Pure 2D Kit (`scripts/techcm/astro_2d.py`)

- **UI helpers:** `crisp_card(ctx, x, y, w, h, bgc, border, r, lw, u, alpha)`, `pill(ctx, cx, cy, w, h, label, fg, bgc, border, u, sz)`, `progress_bar(ctx, t_now, end_t, width=1080, y=26, pad=40)`, `card_grid_2x2(ctx, items, y0, u, canvas_w=1080)`, `tile_row(ctx, y, w, h, label, sub, kind, col, u, canvas_w=1080)`, `month_strip(ctx, y, u, active, canvas_w=1080)`, `glyph_2d(ctx, kind, cx, cy, s, col, u, a)`, `spark_2d(ctx, cx, cy, r, col, a)`
- **Hero props:** `draw_mandala_2d(ctx, cx, cy, r, t, u, col_gold, col_aqua)`, `draw_gemini_2d(ctx, cx, cy, s, t, u, col_gold, col_aqua)`, `draw_planet_2d(ctx, kind, cx, cy, r, t, u, bob)`, `draw_shield_2d(ctx, cx, cy, r, t, u, col)`, `draw_bars_2d(ctx, x, y, w, h, bars, u)`, `draw_coins_2d(ctx, cx, cy, r, t, u, count, accent)`, `draw_gem_2d(ctx, cx, cy, r, t, u, col_main, col_hi)`, `draw_house_2d(ctx, cx, cy, s, t, u, col_gold, col_aqua)`, `draw_eclipse_2d(ctx, cx, cy, r, t, dur, u)`, `draw_heart_2d(ctx, cx, cy, r, t, u, col)`, `draw_diya_2d(ctx, cx, cy, r, t, u)`
- **Line icons (`glyph_2d`):** `up`, `rupee`, `family`, `ring`, `jar`, `media`, `plane`, `doc`, `chat`, `throat`, `lungs`, `tooth`, `gut`, `leaf`, `bowl`, `warn`

## 3D-Hybrid Kit (`scripts/techcm/astro_3d.py`)

- **Cached ray-shaded sprites:** `planet_surface(kind, size=420)` (cached `BGRA` `ImageSurface`), `draw_planet_3d(ctx, kind, cx, cy, size, t, u, bob, tilt_amp)` — Saturn splits back ring (with planet shadow) behind sphere and front ring in front.
- **Perspective 3D props:** `draw_armillary_3d`, `draw_gemini_3d`, `draw_crystal_3d`, `draw_coins_3d`, `draw_bar_chart_3d`, `draw_diya_3d`, `draw_eclipse_3d` (matte lunar disc, no shiny plastic highlight), `draw_house_3d`, `draw_heart_3d`, `draw_shield_3d`.

## Quick Dynamic Example

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path("/home/lnp/PROJECTS/2d-animation/scripts")))
from techcm import Film, astro as az, astro_2d as a2

a2.register_palettes()
film = Film(preset="shorts", finish="crisp_astro", fade_in=0.45, fade_out=0.65)

def hook(ctx, t, S):
    az.set_palette("aqua_jade")
    az.cosmos(ctx, S.T, pal="aqua_jade", seed=3)
    az.transit_banner(ctx, "MITHUN 2027", "GEMINI | AIR SIGN", u=min(1, t / 0.6))
    a2.draw_mandala_2d(ctx, 540, 875, 420, S.T, 1.0)
    az.zodiac_wheel(ctx, 540, 875, 325, S.T, active="mithuna", u=1.0)
    a2.draw_gemini_2d(ctx, 540, 875, 128, S.T, 1.0)
    a2.pill(ctx, 540, 1475, 620, 88, "BUDH RULER", az.TEXT, az.CARD_BG, az.CYAN, 1.0)
```

## Verified Pitfalls & Render Notes

1. **`fill()` consumes the path:** `techcm.core.fill(ctx, c, a, keep=False)` defaults to `keep=False`. Calling `stroke()` after it draws nothing. Always pass `keep=True` (or use `a2.crisp_card(...)` / `a2.pill(...)`).
2. **`kundli` title overlap:** When floating planet orbs above `az.kundli(...)`, pass `title=""` and draw the title text separately between the orb (`y ~ 435`) and the diamond top (`y ~ 635` centered).
3. **Clean thumbnails:** Do not run `film.thumb` on a frame where a bottom pill has already faded in behind the lower-third headline. Render a clean hero frame without the pill before overlaying headline text.
4. **GPU vs parallel CPU rendering:** Test `h264_nvenc` before assuming GPU encoding works. On this host the bundled `imageio_ffmpeg` 9.0.2 requires NVENC API `13.1` (driver `610.00+`), while the host driver reports `13.0`. Use parallel CPU rendering: `.venv/bin/python film.py all --jobs 10 --profile youtube --out final.mp4` (~258–272 s for 3008 frames on 12 cores).
5. **Reference films:**
   - Pure 2D zero-bloom: `work-mithun-2027-2d/` (`50 MB`, crisp borders, `bloom=0.0`)
   - 2D + 3D hybrid: `work-mithun-2027-vertical/` (`61 MB`, ray-shaded 3D sprites)
   - Both retain the trimmed `voice.mp3` (`99.78 s`, trailing disclaimer removed per explicit per-film instruction).

## Extended 2D Vedic Kit (`astro_elements.py`) & Pre-Made Slides (`astro_slides.py`)

Added without modifying `core.py`, `astro.py`, `astro_2d.py`, or `astro_3d.py`. Reads `core.W, core.H` live for both `shorts` (9:16) and `yt1080` (16:9).

- **Extra palettes (`ae.register_palettes()`):** adds `royal_temple`, `obsidian_silver`, `sunrise_saffron`, and `lotus_plum` (plus all 4 `astro_2d` palettes — 11 total).
- **Verified BPHS data registries:** `NAKSHATRAS` (27), `VIMSHOTTARI_YEARS` (sums to 120), `PARASHARI_ASPECTS` (`surya`..`shani`), `DIGNITIES` (exaltation/debilitation signs & degrees), `ASHTAKOOTA` (8 koots, 36 pts), `NAVARATNA` (9 gems), `GRAHA_META` (9 Navagrahas), `nakshatra_span(idx)`.
- **New flat-2D Vedic diagrams & props:** `south_kundli_2d`, `drishti_kundli_2d` (curved 7th-house opposite ray clears center numerals), `sudarshana_chakra_2d`, `nakshatra_wheel_2d`, `sade_sati_arc_2d` (+ Dhaiya mode), `dasha_timeline_2d`, `panchang_card_2d` (accurate Thursday Rahu Kaal default), `gun_milan_2d`, `ashtakavarga_2d` (classical BPHS sum `337`), `dignity_gauge_2d`, `retrograde_loop_2d`, `kaal_sarp_2d`, `moon_phase_2d`, `choghadiya_wheel_2d`, `yoga_combo_2d`, `mangal_dosha_2d`, `rashi_match_2d`, `tattva_balance_2d`, `energy_radar_2d`, `shimmer_pill`, `gemstone_2d`, `rudraksha_2d`, `mantra_counter_2d`, `kalash_2d`, `scroll_2d`, `lotus_2d`, `timeline_v_2d`, `timeline_h_2d`, `extra_glyph_2d` (20 extra icons + 16 delegated to `astro_2d.glyph_2d` = **36 total icons**).
- **Optional custom artwork slot loader:** `find_astro_image` (traversal-safe), `load_astro_image` (preserves ARGB32 alpha, atomic cache via `film.ffmpeg()` fallback), `draw_medallion_image`, `draw_arch_portrait` — drop user-supplied PNG/JPG/WEBP files into `assets/astro_custom/{planets,deities,rashis,gems,props,frames,backgrounds}/` (or `<work-folder>/custom/`) and they render inside gold medallion/temple-arch frames with graceful vector fallback when missing.
- **32 pre-made animated slide templates (`scripts/techcm/astro_slides.py`):** mobile-first Shorts font sizes + animated shimmer badges. `SLIDE_TYPES` + `draw_slide(cfg, ctx, t, S, dur=3.0)` + `make_scene(cfg, dur=3.0)`. `finale_cta` draws the mandatory contact CTA (`astro_2d.contact_cta`, constants `CONTACT_NUMBERS` / `CONTACT_LABEL` / `CONTACT_LINE`) — see the Contact CTA rule in `AGENTS.md`, required on every astrology and numerology film. Kinds: `hook_wheel`, `planet_transit`, `dual_planet`, `big_date`, `kundli_focus`, `south_kundli`, `drishti_focus`, `sudarshana`, `nakshatra`, `sade_sati`, `dasha`, `panchang`, `gun_milan`, `ashtakavarga`, `dignity`, `retrograde`, `kaal_sarp`, `moon_phases`, `choghadiya`, `yoga_combo`, `mangal_dosha`, `rashi_match`, `tattva_balance`, `energy_radar`, `mantra_remedy`, `ratna_guide`, `grid_2x2`, `meters`, `months_peak`, `timeline_v`, `portrait_feature`, `finale_cta`.
- **AI image prompt library:** [astrology-element-prompts.md](astrology-element-prompts.md) — ready-to-copy prompts matching `crisp_astro` style (9 Navagraha orbs + 3 optional outer planets, 9 Navagraha divine portraits, 13 Vedic deities incl. Yamraj & Shani Dev, 12 Rashi medallions, 9 Navaratna gems, 7 Rudraksha beads, 8 sacred props, 2 transparent frames, and 6 9:16 backdrops).
- **Gallery preview:** `.venv/bin/python examples/astro_2d_gallery.py --out /tmp/astro_2d_gallery` renders 4 HD contact sheets (`hd_sheet_1..4.png`) + hero 1080×1920 stills covering all 32 templates.
