---
title: 3D pro packs for Business & Finance and Astrology
status: done
date: 2026-12-21
project: 2d-animation
spec: chat-approved plan 2026-12-21
---

# PRD — Professional 3D packs (Business & Finance, Astrology)

## Intent
Keep existing 2D styles and cartoon 3D cutout untouched. Add professional 3D looks inside `3d-cutout-shorts/kit/pro/` for the US Business & Finance and Astrology channels: dark studio / boardroom / night city sets and data props; cosmic / temple-night / jyotish desk sets with 3D zodiac wheel, kundli, Navagraha planets, orbit system, yantra, diya, scroll, constellation. Adult-proportion `ProFigure` replaces chibi cards in pro looks.

## Acceptance
- `kit/pro/themes.js`, `figures.js`, `business.js`, `astro.js` added; `kit/index.js` re-exports them.
- `videos/sample-business-10s/scene.js` and `videos/sample-astro-10s/scene.js` render 10 s each (1080x1920@30, wordless, on-screen Roman labels).
- Business sample: American English labels, dark studio/boardroom/city, 3D bar/candle/line charts, ticker, globe, coins, ProFigure.
- Astrology sample: cosmic / vedic_gold / midnight rotation, 3D zodiac wheel, kundli, orbit system, diyas, scroll; Roman Hinglish labels; disclaimer line `PARAMPARIK MARGDARSHAN — MANORANJAN KE LIYE`; no deity figures.
- `scripts/new_film.py 3d-business|3d-astrology <folder>` scaffolds sample scene.
- Docs updated: `AGENTS.md`, `SKILL.md`, `references/style-3d-cutout.md`, new `references/style-3d-business.md`, `references/style-3d-astrology.md`.
- Existing glow-cube and NASA samples still render; `self_check.py` and `sync_bundle.py --check` pass.

## Non-goals
No photoreal/Blender pipeline, no 16:9 3D, no new fonts, no SFX/voice in the 10 s samples.

## Revision log
- 2026-12-21: approved in chat; implemented same day.
