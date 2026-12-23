---
title: "Mesha 2027 Facebook 2D Version Plan"
status: done
date: 2026-12-22
project: 2d-animation
spec: docs/plans/mesha-2027-facebook-2d-prd.md
---

# Mesha 2027 Facebook 2D Version — Plan

## Acceptance criteria
1. `work-mesha-2027-fb2d/film.py` renders 24 slides, 1874 frames, 1080x1920@30, same audio.
2. Stills rounds show no clipped/overlapping text; new layouts legible.
3. `final.mp4` 62.47 s, H.264 High 1080x1920, AAC 48k stereo 192k, -14.0 LUFS.
4. Zero Devanagari in authored text; only new folder + plan docs touched.

## Changes vs work-mesha-2027-vertical (about 30%)
- New helpers: toran arch, mandala halo, radial gauge, segmented meter, stat card, lotus divider, pill, crescent, tile icons, double-ring eclipse, 3x4 month grid.
- Restyled slides: 3 (radial gauges 2x2), 6/10 (segmented meters + SAVDHAAN stamp), 7 (date cards + arrow), 12 (golden window stat cards), 13 (icon tiles), 15 (double-ring eclipse + pill), 16 (caution card house+key), 17 (crescent + 2 gauges), 18 (3x4 month grid), 19 (3 stat cards), 20 (single lotus diya), 21 (book + flag + mala), 22 (rays wheel), 23 (stepped tower + shield + arrow), 24 (medallion pills).
- Palette swaps: s3 midnight, s5 midnight, s7 cosmic, s9 cosmic, s16 cosmic, s17 cosmic, s18 vedic_gold, s22 midnight, s23 cosmic.
- Unchanged: B boundaries, 24 titles/subs, sound cues/beds, voice.

## Outcome
Rendered in 448 s; 44.6 MB final.mp4; thumbnail 1080x1920 from 3.4 s; captions.srt; chapters.txt; zero Devanagari grep exit 1.
