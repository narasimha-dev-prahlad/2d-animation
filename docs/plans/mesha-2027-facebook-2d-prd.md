---
title: "Mesha 2027 Facebook 2D Version PRD"
status: done
date: 2026-12-22
project: 2d-animation
spec: docs/plans/mesha-2027-facebook-2d.md
---

# Mesha 2027 Facebook 2D Version PRD

## 1. Status
Owner: lead agent (Build mode). Status: done, 2026-12-22. Supersedes the 3D attempt `work-mesha-2027-fb3d/` (user requested 2D). Plan: `docs/plans/mesha-2027-facebook-2d.md`.

## 2. Problem and intent
User wants the Facebook version in 2D (not 3D): same Hindi audio, 9:16 like the previous vertical film, many different slides, and about 20-30% visual change compared with `work-mesha-2027-vertical/`.

## 3. Users and jobs
Facebook Reels/feed mobile viewers; same 62 s Mesha 2027 rashifal with a refreshed 2D look.

## 4. Goals and non-goals
Goals: 24 slides on the same timing boundaries, same approved audio mix, 2D `techcm` astro engine only, ~30% of slides restyled with new local helpers and palette swaps. Non-goals: 3D, re-voicing, script changes, Facebook upload.

## 5. Constraints
`Film(preset="shorts", finish="vibrant_astro")`, 1080x1920; no engine edits; Roman Hinglish only; no deity figures.

## 6. Functional requirements
- FR-1: 24 slides, same B boundaries, same sound cues/beds.
- FR-2: new local helpers (toran, mandala, radial_gauge, seg_meter, stat_card, lotus_divider, pill, crescent, tile_icon, eclipse2, month_grid) and restyled kinds: gauges, seg_meters, date_cards, date_window, warning card, sleep crescent+gauges, months 3x4 grid, stat_cards, diya lotus, chalisa flag, wheel rays, tower.
- FR-3: palette swaps (gauges midnight, Shani kundli midnight, date_cards cosmic, Rahu kundli cosmic, warning cosmic, sleep cosmic, months vedic_gold, wheel-22 midnight, tower cosmic).
- FR-4: final.mp4 9:16 H.264/AAC, thumbnail, captions, chapters, zero Devanagari.

## 7. Quality bar
Readable text >=34px main labels, no clipping, two stills QA rounds, qc_sheet inspect, audio measured not heard.

## 8. Verification
`film.py storyboard`, stills x2, `all --out final.mp4`, ffprobe/ebur128, grep, review wave.

## 9. Outcome
Rendered 1874 frames in 448 s; final.mp4 44.6 MB, 62.47 s, 1080x1920@30, H.264 High, AAC 48k stereo 192k, -14.0 LUFS. QA fixes: crescent path, diya flame, tower steps, gauge/seg label sizes, stat card color.
