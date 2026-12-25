---
title: "Simha 2027 Rashifal Film Plan"
status: done
date: 2026-12-25
project: 2d-animation
spec: docs/plans/simha-2027-rashifal-film-prd.md
---

# Simha 2027 Rashifal Film Plan

## Steps
1. Verify 2027 Lahiri transit dates and eclipse facts via web research. Done: Jupiter Leo 1st Jan 1–25, Cancer 12th exalted Jan 25–Jun 26 (direct Apr 13), Leo 1st Jun 26–Nov 26, Virgo 2nd from Nov 26; Saturn Pisces 8th Jan 1–Jun 3, Aries 9th Jun 3–Oct 20 (retro Aug 9), Pisces 8th from Oct 20 (direct Dec 24; Dhaiya ends Feb 23 2028); Rahu Capricorn 6th / Ketu Cancer 12th all 2027; no Sade Sati; Aug 2 total solar eclipse at Cancer 15°40′ Pushya, Monday, partial in India (Delhi 3:53–5:02 pm, Mumbai 3:47–5:31 pm).
2. Write Roman Hinglish script (187 words, 14 sentences; aligned 86.52 s at Maahir pace) with hook, open loop, DO/DON'T, disclaimer, CTA. Verify: word count and sentence count.
3. Create work folder + script.txt + sources.md + PRD + plan.
4. Build 26-slide `film.py` with custom Simha palettes and local helpers; provisional timing only for visual QA. Verify: storyboard renders 26 scenes.
5. Stills QA round 1 and 2: inspect sheet.png for clipping, overlap, readability, contrast. Verify: no overflow, text >= 30 px.
6. Build `thumbnail.jpg` via `thumb.py`; inspect.
7. Deliver script + audio prompt + thumbnail in chat; wait for user `voice.mp3`.
8. Done: user supplied `voice.mp3` (Maahir, v4, s50, sim75) and Gemini thumbnail image. Ran `scripts/align.py` -> 86.52 s, 14 sentences, 41 pauses. Rebalanced boundaries for real timing (eclipse/2 Aug tiles and disclaimer/kundli/finale/follow); shortest slide 2.06 s. Regenerated 26 storyboard frames + 26 settled stills; inspected sheet.png and key stills. Resized user image to 1080x1920 `thumbnail.jpg`. Rendered `film.py all --jobs 10 --profile youtube --out final.mp4` -> 87.1 s, 44 MB; qc_sheet.jpg inspected. Measured loudness: -13.96 LUFS integrated, -0.98 dBTP; 1080x1920 h264 30 fps + AAC 48 kHz.
9. Done: generated `captions.srt` and `chapters.txt`; Devanagari grep 0 hits; copied `simha-2027-9x16.mp4` + `simha-2027-thumbnail.jpg` into `data/youtube/`; uploaded to VedaAstro via YouTube MCP as video `dJkGjrcCYdM`, private with `publish_at` 2026-12-25T12:30:00Z (18:00 IST), category 22, language hi, custom thumbnail set; metadata verified by read-back. Audio measured, not heard.

## Slide map (26 slides)
1 Hook wheel (0–1); 2 Ashtama Shani Jan 1–Jun 3 (2); 3 Open loop 1 date (2); 4 Dhaiya pause Jun 3–Oct 20 (3); 5 Dhaiya returns Oct 20 (3); 6 Rahu 6th (4); 7 Rahu 6th + Ketu 12th tiles (4); 8 Guru 1st Jan 1–25 (5); 9 Ucch Guru 12th Jan 25–Jun 26 (5); 10 Guru back Simha Jun 26–Nov 26 (6); 11 Kya Lautega kundli (6); 12 Golden window grid (6); 13 Guru 2nd Nov 26 (7); 14 Money grid (7); 15 2 Aug date (8); 16 Eclipse (8); 17 2 Aug don't tiles (9); 18 Surya arghya (10); 19 Aditya Hridayam (10); 20 Shanivaar seva (10); 21 Don't A shortcut/jaldbaazi (11); 22 Don't B 2 Aug/satta (11); 23 Disclaimer kundli (12); 24 Janmkundli note (12); 25 Finale CTA (13); 26 Follow card (13).

## Verification commands
- `.venv/bin/python work-simha-2027-vertical/film.py storyboard` (run from work folder)
- `.venv/bin/python film.py stills 2.5,6.5,10.5,15,19.5,22,26,30,33.5,37.5,39.5,42,45,48.5,52.5,55,57.5,60,63.5,66.5,70,73.5,76,78.5`
- `.venv/bin/python film.py all --jobs 10 --profile youtube --out final.mp4`
- `grep -rnP --include='*.txt' --include='*.srt' --include='film.py' '[\x{0900}-\x{097F}]' work-simha-2027-vertical/`
