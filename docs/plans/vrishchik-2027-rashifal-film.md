---
title: "Vrishchik 2027 Rashifal Film Plan"
status: done
date: 2026-12-28
project: 2d-animation
spec: docs/plans/vrishchik-2027-rashifal-film-prd.md
---

# Vrishchik 2027 Rashifal Film Plan

## Steps
1. Verify 2027 Lahiri transit dates via web research. Done: no Sade Sati/Dhaiya; Shani 5th (Meena) 1 Jan–3 Jun, 6th (Mesha) 3 Jun–20 Oct, 5th from 20 Oct (retro 9 Aug–24 Dec); Guru 10th (Simha) 1–25 Jan, 9th (Karka, ucch) 25 Jan–26 Jun (direct 13 Apr), 10th (Simha) 26 Jun–26 Nov, 11th (Kanya) from 26 Nov; Rahu 3rd (Makara) / Ketu 9th (Karka) all year; Shukra ucch Meena 5th 15 Apr–10 May, own sign Vrishabh 7th 4–28 Jun; Budh retro 9 Feb–3 Mar, 10 Jun–5 Jul, 7–28 Oct; Mangal retro 10 Jan–1 Apr, own sign Vrishchik 1st from 8 Oct; 2 Aug total solar eclipse Karka 15°40′ Pushya, 9th house, Monday, partial in India (Delhi 3:53–5:02 pm); 6 Feb annular eclipse Makara 3rd, not visible India; best months April, July, December.
2. Write Roman Hinglish script (17 sentences, ~330 words) with hook, open loop, DO/DON'T, disclaimer, CTA. Verify: sentence count 17.
3. Create work folder + script.txt + sources.md + PRD + plan.
4. Generate Hindi male voice with edge-tts hi-IN-MadhurNeural (+32%) per sentence, stitch with pauses, write voice.mp3 + timing.json. Verify: 113.2 s, 17 sentences.
5. Build 33-slide `film.py` reusing `aqua_jade`, `amber_bronze`, `crimson_slate`, `jade_champagne` plus a custom `vrishchik_plum` palette, crisp drop shadows, local scorpion helper. Verify: storyboard renders 33 scenes.
6. Stills QA: inspect sheet.png for clipping, overlap, readability, contrast; fixed 3 JUN–20 OCT hero_date overflow. Verify: no overflow, text >= 30 px.
7. Build `thumbnail.jpg` via `thumb.py`; inspect.
8. Render `final.mp4` (`--jobs 10 --profile youtube`), inspect `qc_sheet.jpg`, measure loudness (-14.0 LUFS, TP -1.2 dBFS), generate `captions.srt`, `chapters.txt`, `description.txt`; grep Devanagari = 0 hits.
9. Done: copied `final.mp4` to `mcp-router/data/youtube/vrishchik-2027-9x16.mp4`, uploaded to VedaAstro as `0mc7cRhMGeM`, custom thumbnail set, scheduled 2026-12-28T12:30:00Z (18:00 IST).
10. Superseded: user supplied ElevenLabs Maahir voice (`voice.mp3`), ran `scripts/align.py` (146.13 s, 19 pieces merged back to 17 script sentences), fresh re-render with `--fresh` (154.7 s), limiter to TP -1.6 dBFS, re-uploaded as `iSoNukDs7pk`, scheduled 2026-12-28T12:30:00Z; old upload `0mc7cRhMGeM` rescheduled to 2027-01-01 pending deletion.

## Slide map (33 slides)
1 Hook wheel (T0); 2 Open loop 2 Aug (T1 start); 3 Three big points (T1 mid); 4 Shani 5th 1 Jan–3 Jun (T2); 5 Shani 6th 3 Jun–20 Oct (T3 start); 6 Shani 6th benefits (T3 mid); 7 Shani back 5th 20 Oct + vakri (T4); 8 Rahu 3rd Ketu 9th (T5 start); 9 Rahu/Ketu axis tiles (T5 mid); 10 Guru 10th 1–25 Jan (T6); 11 Guru 9th 25 Jan–26 Jun (T7 start); 12 Kundli Guru 9th (T7 mid); 13 Guru 9th effect tiles (T7 late); 14 Guru 10th 26 Jun–26 Nov (T8); 15 Guru 11th 26 Nov+ (T9 start); 16 Dhan yog tiles (T9 mid); 17 Shukra ucch 15 Apr–10 May (T10 start); 18 Shukra own sign 4–28 Jun (T10 mid); 19 Budh 3 vakri (T11 start); 20 Documents caution (T11 mid); 21 Mangal retro 10 Jan–1 Apr (T12 start); 22 Mangal own sign 8 Oct+ (T12 mid); 23 Upay Mangalvaar Hanuman (T13 start); 24 Upay Guruvaar Shanivaar (T13 mid); 25 Kya na karein A (T14 start); 26 Kya na karein B (T14 mid); 27 Best months Apr Jul Dec (T15 start); 28 Saal ka saar (T15 mid); 29 Chandra rashi note (T16 start); 30 Zaruri baat disclaimer (T16 mid); 31 Finale (T16 late); 32 Follow card (VOICE_END); 33 Private consultation end card (VOICE_END+2.6–END).

## Verification commands
- `cd work-vrishchik-2027-vertical && ../.venv/bin/python film.py storyboard`
- `cd work-vrishchik-2027-vertical && ../.venv/bin/python film.py stills 2,9.6,12.2,15.5,19.0,21.5,25.0,30.0,33.2,37.0,40.5,42.8,44.6,47.0,51.0,53.6,56.5,60.0,64.0,68.0,72.0,76.0,79.5,83.0,87.5,90.5,94.2,96.8,101.0,106.0,110.0,114.2,118.0`
- `cd work-vrishchik-2027-vertical && ../.venv/bin/python film.py all --jobs 10 --profile youtube --out final.mp4`
- `grep -rnP --include='*.txt' --include='*.srt' --include='*.py' '[\x{0900}-\x{097F}]' work-vrishchik-2027-vertical/`
