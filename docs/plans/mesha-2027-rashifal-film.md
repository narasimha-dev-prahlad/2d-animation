---
title: "Mesha 2027 Rashifal Film Plan"
status: done
date: 2026-12-21
project: 2d-animation
spec: docs/plans/mesha-2027-rashifal-film-prd.md
---

# Mesha 2027 Rashifal Film — Implementation Plan

## Acceptance criteria
1. `work-mesha-2027/final.mp4` renders from 24 chained scenes (yt1080, vibrant_astro), voice present, no gaps.
2. `sheet.png` QA: all 24 slides inspected, no clipped/overlapping text, no empty frames; two rounds.
3. Devanagari grep on `work-mesha-2027/` returns zero hits (exit 1 from grep).
4. `thumbnail.jpg`, `captions.srt`, `chapters.txt` generated; `qc_sheet.jpg` inspected.
5. Only `work-mesha-2027/`, `docs/plans/mesha-2027-rashifal-film*.md` created/changed; engine untouched.

## Files in scope
- Create: `work-mesha-2027/film.py`, `work-mesha-2027/script.txt`, `work-mesha-2027/voice.mp3` (copy), outputs (`timing.json`, `final.mp4`, `thumbnail.jpg`, `captions.srt`, `chapters.txt`, stills/sheet/qc).
- Create: `docs/plans/mesha-2027-rashifal-film-prd.md`, `docs/plans/mesha-2027-rashifal-film.md` (this file).
- Edit: none in `scripts/`, `examples/`, `references/`.

## Steps
1. `.venv/bin/python scripts/new_film.py astrology work-mesha-2027`; copy audio to `voice.mp3`.
2. Write Roman Hinglish `script.txt` (10 sentences after `.!?` split; ellipsis splits the hook). Run `scripts/align.py` -> `timing.json`; check starts vs silence ends (long pauses 1.95, 14.42, 49.78 s).
3. Write `film.py`: data-driven SLIDES config (24 entries: palette, kind, banner, accent, params), shared scene builder, local helpers (diya, eclipse, month strip, date stamp, tiles, pillar). Sound: cosmic .40 + tanpura .22 beds, pulse on eclipse sentence, whoosh per boundary, chime reveals.
4. `storyboard` + `stills` at every slide; inspect `sheet.png`; fix; round 2.
5. `.venv/bin/python film.py all --out final.mp4`; inspect `qc_sheet.jpg`.
6. `thumb --at <hook sec> --title "MESHA 2027: BADA TURN"`, `srt`, `chapters`; Devanagari grep; set this file `status: done`.

## Slide map (24)
| Slides | Sentence(s) | Content |
|---|---|---|
| 1-3 | S0 hook 3 June | wheel intro, date stamp, saal ka bhagya |
| 4-5 | S1 Shani entry | orbit shani, kundli house 1 |
| 6-7 | S2 Sadesati peak, 20 Oct | pressure meter, vapasi timeline |
| 8-10 | S3 Rahu career | orbit rahu, kundli house 10, mauke/shortcut meters |
| 11-14 | S4 Guru 5th house | kundli house 5, 26 Jun-26 Nov golden, 4 tiles, meters |
| 15-17 | S5 eclipse caution | 2 Aug grahan disc, property warning, neend |
| 18-19 | S6 Jul-Nov best | month strip, best-month meters |
| 20-21 | S7 remedies | til tel diya, Hanuman Chalisa + recap |
| 22-24 | S8 finale | wheel, mazboot pillar, subscribe banner |

## Risks
- Timing drift from Roman weights: verify vs silences, nudge timing.json starts if needed.
- Palette swaps mid-transition: each scene calls `set_palette` first.
- `planet_badge` label clearance: stills check.
