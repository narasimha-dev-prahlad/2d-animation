---
title: "Kanya 2027 Rashifal Film Plan"
status: done
date: 2026-12-26
project: 2d-animation
spec: docs/plans/kanya-2027-rashifal-film-prd.md
---

# Kanya 2027 Rashifal Film Plan

## Steps
1. Verify 2027 Lahiri transit dates and eclipse facts via web research. Done: Saturn Pisces 7th Jan 1–Jun 3, Aries 8th Jun 3–Oct 20 (Ashtama Shani/Dhaiya; retro Aug 9), Pisces 7th from Oct 20 (direct Dec 24; Dhaiya resumes Feb 23 2028); no Sade Sati; Jupiter Leo 12th Jan 1–25, Cancer 11th exalted Jan 25–Jun 26 (direct Apr 13), Leo 12th Jun 26–Nov 26, Kanya 1st from Nov 26; Rahu Capricorn 5th / Ketu Cancer 11th all 2027; Budh retrograde Feb 9–Mar 3, Jun 10–Jul 5, Oct 7–Oct 28; Aug 2 total solar eclipse at Cancer 15°40′ Pushya, Monday, partial in India (Delhi 3:53–5:02 pm, Mumbai 3:47–5:31 pm); Shukra exalted 7th Apr 15–May 9.
2. Write Roman Hinglish script (188 words, 15 sentences; provisional 86 s at Maahir pace) with hook, open loop, DO/DON'T, disclaimer, CTA. Verify: word count and sentence count.
3. Create work folder + script.txt + sources.md + PRD + plan.
4. Build 23-slide `film.py` reusing jade_champagne / aqua_jade / amber_bronze / crimson_slate palettes and local helpers; provisional timing only for visual QA. Verify: storyboard renders 23 scenes.
5. Stills QA round 1 and 2: inspect sheet.png for clipping, overlap, readability, contrast. Verify: no overflow, text >= 30 px.
6. Build `thumbnail.jpg` via `thumb.py`; inspect.
7. Deliver script + audio prompt + thumbnail prompt in chat; wait for user `voice.mp3`.
8. Done: ran `scripts/align.py` -> 81.55 s, 15 sentences, 39 pauses. Added 24th slide `Private Consultation` (5.2 s end card, total 87.3 s): LIKE · SHARE · SUBSCRIBE then numbers 8918477611 / 8910308012. Resized user Gemini thumbnail to 1080x1920 `thumbnail.jpg`. Rendered `final.mp4` (87.3 s, 42 MB, 1080x1920, 30 fps, h264 High + AAC 48 kHz, -14.1 LUFS / -0.8 dBTP), qc_sheet inspected, generated `captions.srt` + `chapters.txt` + `description.txt`, Devanagari grep 0 hits. Copied files to `mcp-router/data/youtube/`, uploaded to VedaAstro as `uy02HNai2Ys`, private + `publish_at` 2026-12-26T12:30:00Z (18:00 IST), category 22, language hi, thumbnail set (`hasCustomThumbnail: true`), description fixed and verified (includes consultation numbers).

## Slide map (24 slides)
1 Hook wheel (T0); 2 Open loop 1 date (T1); 3 Shani Dhaiya Jun 3–Oct 20 (T2); 4 Dhaiya pause Oct 20 (T3); 5 Rahu 5th (T4); 6 Rahu 5th + Ketu 11th tiles (T4 mid); 7 Guru 12th Jan 1–25 (T5); 8 Ucch Guru 11th Jan 25–Jun 26 (T5 mid); 9 Guru 12th Jun 26–Nov 26 (T6); 10 Guru in Kanya Nov 26 (T7); 11 Kundli Guru 1st (T7 mid); 12 Budh 3 baar vakri tiles (T8); 13 2 Aug date (T9); 14 Eclipse (T9 mid); 15 2 Aug don't tiles (T10); 16 Budhvaar Ganesh (T11); 17 Shanivaar seva (T11 mid); 18 Don't A satta/sign (T12); 19 Don't B 2 Aug/kadvi baat (T12 mid); 20 Disclaimer kundli (T13); 21 Janmkundli note (T13 mid); 22 Finale CTA (T14); 23 Follow card (T14 mid); 24 Private Consultation end card (82.10–87.30).

## Verification commands
- `cd work-kanya-2027-vertical && ../../.venv/bin/python film.py storyboard`
- `cd work-kanya-2027-vertical && ../../.venv/bin/python film.py stills 2,5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80`
- `cd work-kanya-2027-vertical && ../../.venv/bin/python film.py all --jobs 10 --profile youtube --out final.mp4`
- `grep -rnP --include='*.txt' --include='*.srt' --include='film.py' '[\x{0900}-\x{097F}]' work-kanya-2027-vertical/`
