---
title: "Kanya 2027 Rashifal Film PRD"
status: done
date: 2026-12-26
project: 2d-animation
spec: docs/plans/kanya-2027-rashifal-film.md
---

# Kanya 2027 Rashifal Film PRD

## 1. Status
Owner: lead agent (Build mode). Status: done — aligned 81.55 s (15 sentences), rendered 87.3 s, uploaded to VedaAstro as `uy02HNai2Ys` and scheduled 2026-12-26 18:00 IST. Plan: `docs/plans/kanya-2027-rashifal-film.md`. Revision log: r1 created 2026-12-26 from user request (next rashi after Simha) and web research; r2 2026-12-26 user supplied `voice.mp3` + Gemini thumbnail, added final consultation slide (like/share/subscribe + 8918477611 / 8910308012); r3 2026-12-26 rendered, QA done, custom thumbnail set, uploaded and scheduled.

## 2. Problem and intent
User wants the next VedaAstro rashifal film after Simha (Leo): Kanya (Virgo) 2027. Hinglish on-screen text, Hindi voiceover (Maahir), 1–1.5 minutes. Deliver script + audio prompt + thumbnail prompt first; user supplies `voice.mp3` and thumbnail image; then align, render and upload.

## 3. Users and jobs
VedaAstro viewers who follow Vedic rashifal by Moon sign. Job: understand Kanya 2027 in about 80–90 seconds: short Ashtama Shani (Dhaiya) Jun 3–Oct 20 and its Oct 20 pause, Guru windows (exalted 11th Jan 25–Jun 26, 12th Jun 26–Nov 26, Kanya 1st from Nov 26), Rahu 5th/Ketu 11th, three Budh retrogrades, Aug 2 solar eclipse in 11th, remedies, do/don't.

## 4. Goals, metrics, non-goals
Goals: (a) 23 slides in ~86 s (~3.7 s per slide); (b) readable 1080p text (headlines >= 60 px, labels >= 30 px); (c) explicit DO and DON'T slides; (d) crisp_astro finish (bloom=0); (e) verified Lahiri 2027 dates; (f) thumbnail prompt delivered before audio. Non-goals: engine edits, new dependencies, Devanagari authored text.

## 5. Appetite and constraints
Stack: existing `techcm` engine only (`astro`, `astro_2d`); `.venv/bin/python`; local helpers inside `film.py`. Language: Hinglish (Roman script) video/on-screen/SRT; Hindi voice (Maahir — Clear & Deep Mythology Guide, v4, stability 50, similarity 75). Voice generated externally by user (no API key in repo).

## 6. Functional requirements
- FR-1: `Film(preset="shorts", finish="crisp_astro")`, 1080x1920, 23 scenes chained with no gaps, boundaries pinned to `timing.json` sentence starts/fractions. Verify: storyboard scene count = 23.
- FR-2: Roman Hinglish script, 1–1.5 minutes (188 words, 15 sentences; aligned 81.55 s, total film ~87.3 s with consultation card). Verify: word count and align timing.
- FR-3: Verified facts only: Saturn Pisces 7th Jan 1–Jun 3, Aries 8th Jun 3–Oct 20 (Ashtama Shani/Dhaiya; retro Aug 9), Pisces 7th from Oct 20 (direct Dec 24; Dhaiya resumes Feb 23 2028); no Sade Sati; Jupiter Leo 12th Jan 1–Jan 25, Cancer 11th exalted Jan 25–Jun 26 (direct Apr 13), Leo 12th Jun 26–Nov 26, Kanya 1st from Nov 26; Rahu Capricorn 5th and Ketu Cancer 11th all year; Budh retrograde Feb 9–Mar 3, Jun 10–Jul 5, Oct 7–Oct 28; Aug 2 2027 total solar eclipse in Cancer/Pushya, 11th house from Kanya, Monday, partial in India (Delhi 3:53–5:02 pm, Mumbai 3:47–5:31 pm); Shukra exalted 7th Apr 15–May 9.
- FR-4: Explicit DO slide (Budhvaar Ganesh ji ko doorva, hare moong ka daan; Shanivaar Hanuman Chalisa, til deepak, seva) and DON'T slides (satta/risky nivesh, jaldbaazi mein sign, 2 Aug big decision, harsh words).
- FR-5: Hinglish on-screen labels, dates as 1 JAN, 25 JAN, 3 JUN, 26 JUN, 2 AUG, 20 OCT, 26 NOV, 2027. Zero Devanagari in authored text.
- FR-6: Sound: voice at 0 s/0 dB; cosmic + tanpura beds; whoosh per boundary; chime on reveals; pulse on eclipse caution; fire on remedy beats.
- FR-7: Deliverables: `script.txt`, `film.py`, `thumb.py`, `thumbnail.jpg` (user Gemini image resized 1080x1920), `timing.json` (aligned), `sources.md`, PRD/plan; `final.mp4`, `captions.srt`, `chapters.txt`, `description.txt`, `qc_sheet.jpg`.
- FR-8: Final consultation slide (5.2 s end card): `LIKE · SHARE · SUBSCRIBE` first, then `PRIVATE CONSULTATION KE LIYE CALL KIJIYE` with numbers `8918477611` and `8910308012`; same CTA and numbers in YouTube description. Verify: still at 85 s + description text.

## 7. Quality bar
1080p, mobile-readable text, 96 px safe margins, no static first frames, eased reveals, two stills QA rounds, loudnorm -14 LUFS / -1.0 dBTP via engine.

## 8. Surfaces and flows
Single video surface. States: script -> voice (user) -> align -> storyboard -> stills QA -> render -> qc_sheet -> delivery assets. Provisional timing is used only for pre-QA of visuals and is replaced by aligned audio timing.

## 9. Data and contracts
`script.txt` = exact spoken Roman Hinglish script, single text source for TTS, timing, SRT, labels, thumbnail. `timing.json` from `scripts/align.py` (15 sentences). Scene fn signature `(ctx, t, S)`.

## 10. Integrations and dependencies
`imageio_ffmpeg` fallback binary present; no network; no new packages. CBM has no 2d-animation project indexed (opt-in only); API verified against source.

## 11. Scope (ambition pass)
Must: 23 varied slides, timing-pinned scenes, DO and DON'T slides, sound cues, QA rounds, delivery pack. Should: reuse existing jade/aqua/amber/crimson astro palettes, local glyphs, thumbnail before audio. Could: Shukra exalted window slide (kept in sources/description only; voice cut for 90 s limit). Won't: engine edits, style mixing, Devanagari copy, upload before audio.

## 12. Risks and alternatives
R1: real Maahir audio may run past 90 s — trim one line and re-align. R2: align sentence count may differ from 15 — update `film.py` assert and boundaries. R3: eclipse visibility timings taken from verified Simha sources; re-check before upload. R4: long labels in portrait may clip — storyboard/stills QA before delivery.

## 13. Verification and traceability
FR-1 -> film.py scenes -> storyboard. FR-2 -> wc -w + align timing. FR-3 -> web sources (Vedicephemeris, Astroscorpio, NASA, Mitram, Divine Hindu, Bhanu Astro, Sri Mandir). FR-4 -> stills of slides 15–19. FR-5 -> grep Devanagari. FR-6 -> mix report. FR-7 -> files exist + qc_sheet.jpg.

## 14. Rollout
Rendered locally and uploaded to VedaAstro (`uy02HNai2Ys`) on 2026-12-26: private + `publish_at` 2026-12-26T12:30:00Z (18:00 IST), category 22, language hi, made_for_kids false, custom thumbnail set (`hasCustomThumbnail: true`), description includes LIKE/SHARE/SUBSCRIBE and consultation numbers 8918477611 / 8910308012. Rollback: delete the YouTube video; delete `work-kanya-2027-vertical/`; engine untouched.

## 15. Open questions
None. Assumed Kanya (Virgo) is the next rashi after Simha. Voice: Maahir — Clear & Deep Mythology Guide (v4, s50, sim75). User will supply audio and thumbnail image; local `thumbnail.jpg` is generated as fallback/preview.

## 16. Implementation contract
Created `work-kanya-2027-vertical/`; wrote Roman Hinglish `script.txt` (188 words, 15 sentences); wrote PRD + plan + `sources.md`; wrote 24-scene data-driven `film.py` using existing jade/aqua/amber/crimson palettes; aligned user `voice.mp3` (81.55 s); resized user Gemini thumbnail to 1080x1920 `thumbnail.jpg`; added consultation end card; render `final.mp4`, generate srt/chapters/description, upload to VedaAstro with thumbnail and 18:00 IST schedule.
