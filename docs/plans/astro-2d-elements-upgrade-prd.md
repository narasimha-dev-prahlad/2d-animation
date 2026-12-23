# Astrology 2D Elements & Pre-Made Slides Upgrade — PRD

## Intent
Expand the 2D Vedic astrology toolkit inside `scripts/techcm/` with authentic, zero-bloom flat-2D components, verified Jyotish data registries, reusable pre-made slide templates (portrait 9:16 first, landscape-responsive), custom artwork drop-in slots, and a copy-paste AI image prompt library (`references/astrology-element-prompts.md`) without modifying or breaking any existing engine file or film.

## Non-Breaking Guarantee
- Do **not** edit `scripts/techcm/core.py`, `scripts/techcm/astro.py`, `scripts/techcm/astro_2d.py`, `scripts/techcm/astro_3d.py`, or any `work-*/` project.
- Keep procedural Python/Cairo drawings strictly astronomical, geometric, chart-based, botanical, gemstone, and symbolic (no procedurally drawn deities).
- Support user-supplied artwork (including externally generated deity/graha images requested by the user) strictly through optional image-slot loaders that fall back cleanly to 2D vector art when no image file exists.

## Requirements (MoSCoW)

### Must
- **Data registries (`scripts/techcm/astro_elements.py`):**
  - 27 `NAKSHATRAS` (exact BPHS/Vimshottari sequence, lord cycle, span, symbol).
  - `VIMSHOTTARI_YEARS` (sums to 120 years).
  - `PARASHARI_ASPECTS` (BPHS Ch. 26: all 7th; Mars 4/7/8; Jupiter 5/7/9; Saturn 3/7/10).
  - `DIGNITIES` (BPHS 3.49–3.50: Sun..Saturn exaltation/debilitation sign & degree).
  - `ASHTAKOOTA` (8 koots summing to 36 points).
  - `NAVARATNA` (9 gems with color, planet, metal, finger, weekday) and `GRAHA_META` (9 Navagraha attributes).
- **4 additional dark-editorial palettes** (`royal_temple`, `obsidian_silver`, `sunrise_saffron`, `lotus_plum`) registered via `register_palettes()`.
- **New flat-2D Vedic diagrams & props (`scripts/techcm/astro_elements.py`):**
  - South Indian 4×4 Kundli (`south_kundli_2d`)
  - North Indian Kundli with animated Parashari Drishti rays (`drishti_kundli_2d`)
  - Sudarshana Chakra 3-ring wheel (`sudarshana_chakra_2d`)
  - 27-sector Nakshatra Mandala (`nakshatra_wheel_2d`)
  - Shani Sade Sati & Dhaiya arc (`sade_sati_arc_2d`)
  - Vimshottari Dasha 120-yr timeline (`dasha_timeline_2d`)
  - Panchang 5-limb card + Abhijit/Rahu Kaal timeline (`panchang_card_2d`)
  - Ashtakoota Gun Milan 36-point chart (`gun_milan_2d`)
  - Sarvashtakavarga bindu heatmap grid (`ashtakavarga_2d`)
  - Exaltation/Debilitation dignity gauge (`dignity_gauge_2d`)
  - Retrograde (Vakri) S-loop path diagram (`retrograde_loop_2d`)
  - Kaal Sarp serpent axis wheel (`kaal_sarp_2d`)
  - Lunar phase renderer (`moon_phase_2d`)
  - Faceted Navaratna gemstones (`gemstone_2d`), Rudraksha bead (`rudraksha_2d`), 108-bead mantra counter (`mantra_counter_2d`), Kalash (`kalash_2d`), Palm-leaf scroll (`scroll_2d`), Sacred lotus (`lotus_2d`)
  - Generalized vertical & horizontal timelines (`timeline_v_2d`, `timeline_h_2d`)
  - Extended 20-icon glyph pack (`extra_glyph_2d`, delegating original 16 to `astro_2d.glyph_2d` for 36 total icons)
- **Custom image-slot loaders (`scripts/techcm/astro_elements.py`):**
  - `find_astro_image`, `load_astro_image` (uses `film.ffmpeg()` fallback, cached), `draw_medallion_image`, `draw_arch_portrait` with vector fallback.
- **26 pre-made responsive 2D slide templates (`scripts/techcm/astro_slides.py`):**
  - Config-driven `draw_slide(cfg, ctx, t, S, dur=3.0)` dispatcher reading `core.W, core.H` live, safe portrait bands (`y >= 310`, `y <= 1590`), zero hardcoded film copy or palette branches.
- **Prompt guide (`references/astrology-element-prompts.md`):**
  - Consistent style DNA, drop-in folder layout (`assets/astro_custom/`), clarification of 9 Navagrahas vs 12 Rashis (+ 3 optional modern outer planets), prompts for 9 planetary orbs, 9 Navagraha divine portraits, 13 requested Vedic deities (incl. Yamraj & Shani Dev), 12 Rashi medallions, 9 Navaratna gems, Rudraksha beads, sacred props/yantras, and frames/backdrops.
- **Verification & docs:**
  - `examples/astro_2d_gallery.py` rendering real 1080×1920 PNG stills for visual inspection.
  - Extended `scripts/self_check.py` passing 100%.
  - Updated `references/astro-asset-kits.md` and `AGENTS.md`, plus `scripts/sync_bundle.py`.

### Should
- Visual contact-sheet generation in `examples/astro_2d_gallery.py` to inspect all 26 slide layouts quickly in one turn.
- Verified safe fallback rendering when `assets/astro_custom/` is empty.

### Could / Won't (Deferred)
- Won't modify `astro_3d.py` (user specifically prioritized 2D components & slides).
- Won't add an external ephemeris dependency (Swiss Ephemeris) — charts accept simple Python dicts/ints to stay offline & zero-install.
- Won't auto-generate deity images (user explicitly asked for prompts to generate and supply externally).

## Rejected Options
- **Mutating `astro.py` or `astro_2d.py` directly:** Rejected to keep zero regression risk for existing Rashifal projects (`work-mesha-*`, `work-vrishabh-*`, `work-mithun-*`).
- **Storing hardcoded `W_, H_ = 1080, 1920`:** Rejected per audit findings; reading `core.W, core.H` dynamically supports both `shorts` and `yt1080`.
- **Drawing deity figures procedurally in Cairo:** Rejected (channel guideline + poor visual quality vs user-supplied illustrated artwork in clean gold frames).

## Acceptance Criteria
1. `git diff` touches zero existing engine files (`core.py`, `astro.py`, `astro_2d.py`, `astro_3d.py`).
2. `.venv/bin/python scripts/self_check.py` exits `0` with new `check_astro_elements_and_slides()` assertions passing.
3. Gallery stills render cleanly at `1080×1920` with zero clipping, overlap, halo blur, or missing text, verified by visual inspection via `read_file`.
4. `references/astrology-element-prompts.md` exists with complete copy-paste prompts and Python integration snippet.
5. `python3 scripts/sync_bundle.py --check` exits `0` after syncing.
