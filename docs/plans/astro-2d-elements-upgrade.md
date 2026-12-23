# Astrology 2D Elements & Pre-Made Slides Upgrade — Plan

1. **Create `scripts/techcm/astro_elements.py`**
   - Import `core`, `astro`, `astro_2d`, and read `core.W, core.H` dynamically.
   - Define 4 extra palettes (`royal_temple`, `obsidian_silver`, `sunrise_saffron`, `lotus_plum`) + `register_palettes()`.
   - Add verified Jyotish data constants (`NAKSHATRAS`, `VIMSHOTTARI_YEARS`, `PARASHARI_ASPECTS`, `DIGNITIES`, `ASHTAKOOTA`, `NAVARATNA`, `GRAHA_META`).
   - Add custom image-slot loader (`find_astro_image`, `load_astro_image`, `draw_medallion_image`, `draw_arch_portrait`).
   - Implement 16+ pure flat-2D Vedic diagrams/props + timelines + 20 extra icons (`extra_glyph_2d`).
2. **Create `scripts/techcm/astro_slides.py`**
   - Implement 26 config-driven, responsive slide functions + `SLIDE_TYPES` + `draw_slide(cfg, ctx, t, S, dur=3.0)`.
   - Honor portrait safe bands (`y >= 310`, `y <= 1590`), `max_w` on all labels, zero hardcoded palette branches.
3. **Create `references/astrology-element-prompts.md`**
   - Document folder layout, 9 Navagrahas vs 12 Rashis note, style DNA lock, negative prompt, and prompts for planets, Navagraha divine portraits, Vedic deities, 12 Rashis, Navaratna gems, Rudraksha, sacred props/yantras, backdrops/frames, plus Python drop-in example.
4. **Create `examples/astro_2d_gallery.py` & extend `scripts/self_check.py`**
   - Add `check_astro_elements_and_slides()` covering data integrity, image loader + fallback, components, and all 26 slide kinds in `shorts` and `yt1080`.
   - Render portrait `1080×1920` showcase contact sheets into `/tmp/astro_2d_gallery/` and inspect visually via `read_file`; fix any clipping or overlap found.
5. **Independent review & verification**
   - Run read-only `reviewer` subagent on new modules + docs for bugs, edge cases, and non-breaking compliance.
   - Re-run `self_check.py` after any fixes.
6. **Update docs & sync bundle**
   - Link new modules and prompt library from `references/astro-asset-kits.md` and `AGENTS.md`.
   - Run `python3 scripts/sync_bundle.py` and verify `--check` exits `0`.
