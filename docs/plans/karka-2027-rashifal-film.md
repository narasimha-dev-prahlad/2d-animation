---
title: "Karka 2027 Rashifal Film Plan"
status: draft
date: 2026-12-24
project: 2d-animation
spec: docs/plans/karka-2027-rashifal-film-prd.md
---

# Karka 2027 Rashifal Film Plan

## Steps
1. Verify 2027 Lahiri transit dates and eclipse facts via web research. Done: Jupiter Cancer Jan 25 – Jun 26 (direct Apr 13), Leo Jun 26 – Nov 26, Virgo Nov 26; Saturn Pisces 9th to Jun 3, Aries 10th Jun 3 – Oct 20, back to 9th Oct 20; Rahu Capricorn 7th / Ketu Cancer 1st all 2027; Aug 2 total solar eclipse at Cancer 15°41' Pushya, Monday, partial in India; no Sade Sati/Dhaiya for Cancer.
2. Write English script (American English, 1–2 min, explicit DO and DON'T). Verify: 305 words, 40 sentences.
3. Create work folder + script.txt + PRD + plan.
4. Build 23-slide `film.py` with custom Cancer palettes and local helpers; provisional timing only for visual QA. Verify: storyboard renders 23 scenes.
5. Stills QA round 1 and 2: inspect sheet.png for clipping, overlap, readability, contrast. Verify: no overflow, text >= 34 px.
6. When user supplies `voice.mp3`: run `.venv/bin/python scripts/align.py voice.mp3 script.txt --out timing.json`; confirm 40 sentences and duration 1–2 min; re-run storyboard/stills; render `.venv/bin/python film.py all --jobs 10 --profile youtube --out final.mp4`; inspect qc_sheet.jpg.
7. Delivery assets: `film.py thumb`, `film.py srt`, `film.py chapters`; Devanagari grep; loudness report measured not heard.

## Slide map (23 slides)
1 Hook wheel (0–1); 2 No Sade Sati + Jupiter back (2–3); 3 Jupiter 1st house hero (4); 4 Kundli 1st + confidence/respect/trust + blessings (5–6); 5 Stuck work + home dreams (7); 6 Ketu 1st house warning (8); 7 Ketu effects grid + after Jun 26 (9–10); 8 Ketu reframe (11); 9 Rahu 7th house (12); 10 Love and partnership tiles (13–14); 11 Saturn 9th house (15); 12 Jun 3 Saturn 10th date (16–17); 13 Career rule tiles (18); 14 Jupiter 2nd house (19); 15 Money grid (20–21); 16 Jupiter 3rd house (22); 17 Eclipse (23–25); 18 DO: Monday lingam (26–27); 19 DO: mantras + meditate (28–29); 20 DO: daily care + mother (30); 21 DON'T list (31–35); 22 Disclaimer (36–37); 23 Finale CTA (38–39).

## Verification commands
- `.venv/bin/python work-karka-2027-vertical/film.py storyboard`
- `.venv/bin/python work-karka-2027-vertical/film.py stills 1.5,4,8,12,16,20,24,28,32,36,40,44,48,52,56,60,64,68,72,76,80,84,88,92,96,100,104,108,112,116`
- `.venv/bin/python work-karka-2027-vertical/film.py all --jobs 10 --profile youtube --out final.mp4`
- `grep -rnP --include='*.txt' --include='*.srt' --include='film.py' '[\x{0900}-\x{097F}]' work-karka-2027-vertical/`
