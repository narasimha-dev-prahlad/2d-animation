---
title: "Tula 2027 Rashifal Film Plan"
status: done
date: 2026-12-27
project: 2d-animation
spec: docs/plans/tula-2027-rashifal-film-prd.md
---

# Tula 2027 Rashifal Film Plan

## Steps
1. Verify 2027 Lahiri transit dates and eclipse facts via web research. Done: no Sade Sati/Dhaiya; Saturn Pisces 6th Jan 1–Jun 3, Aries 7th Jun 3–Oct 20 (debilitated; retro Aug 9–Dec 24), Pisces 6th from Oct 20; Jupiter Leo 11th Jan 1–Jan 25, Cancer 10th exalted Jan 25–Jun 26 (direct Apr 13), Leo 11th Jun 26–Nov 26, Virgo 12th from Nov 26; Rahu Capricorn 4th / Ketu Cancer 10th all 2027; Shukra own sign Tula Oct 3–27; Budh retrograde Feb 9–Mar 3, Jun 10–Jul 5, Oct 7–Oct 28; Aug 2 total solar eclipse at Cancer 15°40′ Pushya, Monday, 10th house, partial in India (Delhi 3:53–5:02 pm); Feb 6 annular solar eclipse Capricorn 4th, not visible India.
2. Write Roman Hinglish script (316 words, 17 aligned sentences; provisional 125.8 s at Maahir pace) with hook, open loop, DO/DON'T, disclaimer, CTA. Verify: word count and sentence count.
3. Create work folder + script.txt + sources.md + PRD + plan.
4. Build 33-slide `film.py` reusing `aqua_jade`, `amber_bronze`, `jade_champagne`, `crimson_slate` plus a custom `tula_rose` palette and local Tula balance-scale helper; provisional timing only for visual QA. Verify: storyboard renders 33 scenes.
5. Stills QA round 1 and 2: inspect sheet.png for clipping, overlap, readability, contrast. Verify: no overflow, text >= 30 px.
6. Build `thumbnail.jpg` via `thumb.py`; inspect.
7. Deliver script + audio prompt + thumbnail prompt in chat; wait for user `voice.mp3`.
8. Done: user supplied Maahir `voice.mp3`; ran `scripts/align.py` -> 122.83 s, 17 sentences, 57 pauses; rendered `final.mp4` (128.6 s, 59 MB, 1080x1920, 30 fps, H.264 High + AAC 48 kHz), generated `captions.srt` + `chapters.txt` + `description.txt`, inspected `qc_sheet.jpg`, copied to `mcp-router/data/youtube/tula-2027-9x16.mp4`, uploaded to VedaAstro as `ssZQpjGZJcI`, custom thumbnail set, scheduled 2026-12-27T12:30:00Z (18:00 IST; 5:30 PM slot had passed).

## Slide map (33 slides)
1 Hook wheel (T0); 2 Open loop 2 Aug (T1 start); 3 Three big points (T1 mid); 4 No Sade Sati/Dhaiya (T2 start); 5 Shani 7th Jun 3–Oct 20 (T2 mid); 6 Shani back 6th Oct 20 (T3 start); 7 Shani 6th benefits (T3 mid); 8 Rahu 4th (T4 start); 9 Rahu/Ketu axis (T4 mid); 10 Guru 10th Jan 25–Jun 26 (T5 start); 11 Kundli Guru 10th (T5 mid); 12 Guru 11th Jun 26–Nov 26 (T6 start); 13 Dhan/network tiles (T6 mid); 14 Guru 12th Nov 26+ (T7 start); 15 Budget/rest tiles (T7 mid); 16 Shukra own sign Oct 3–27 (T8 start); 17 Balance scales hero (T8 mid); 18 Budh 3 vakri tiles (T9 start); 19 Documents caution (T9 mid); 20 2 Aug hero date (T10 start); 21 Eclipse (T10 mid); 22 2 Aug career don't (T11); 23 Shukravaar Lakshmi (T12 start); 24 Shanivaar Hanuman (T12 mid); 25 Don't A satta/sign (T13 start); 26 Don't B partner/2 Aug (T13 mid); 27 Best months Jan/Nov + reward window (T14 start); 28 Year summary (T14 mid); 29 Disclaimer kundli (T15 start); 30 Disclaimer info/entertainment (T15 mid); 31 Finale CTA (T16 start); 32 Follow card (T16 mid); 33 Private Consultation end card (VOICE_END–END).

## Verification commands
- `cd work-tula-2027-vertical && ../.venv/bin/python film.py storyboard`
- `cd work-tula-2027-vertical && ../.venv/bin/python film.py stills 2,5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95,100,105,110`
- `cd work-tula-2027-vertical && ../.venv/bin/python film.py all --jobs 10 --profile youtube --out final.mp4`
- `grep -rnP --include='*.txt' --include='*.srt' --include='film.py' '[\x{0900}-\x{097F}]' work-tula-2027-vertical/`
