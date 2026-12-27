---
title: "Tula 2027 Rashifal Film PRD"
status: done
date: 2026-12-27
project: 2d-animation
spec: docs/plans/tula-2027-rashifal-film.md
---

# Tula 2027 Rashifal Film PRD

## 1. Status
Owner: lead agent (Build mode). Status: done — aligned 122.83 s (17 sentences), rendered 128.6 s, uploaded to VedaAstro as `ssZQpjGZJcI`, custom thumbnail set, scheduled 2026-12-27 18:00 IST (12:30Z). Plan: `docs/plans/tula-2027-rashifal-film.md`. Revision log: r1 created 2026-12-27 from user request (next rashi after Kanya = Tula, 9:16, Hindi male voice, detailed 2027 transits) and web research; r2 2026-12-27 review fixes: 33 slides, split disclaimer, wording/visual corrections, silent preview rendered; r3 2026-12-27 user supplied Maahir voice, aligned 122.83 s, rendered final 128.6 s, QA done, uploaded and scheduled (5:30 PM slot had passed, so scheduled 6:00 PM IST).

## 2. Problem and intent
User wants the next VedaAstro rashifal film after Kanya: Tula (Libra) 2027, 9:16 vertical, detailed transit coverage, beautiful 2D astrology animation, Hindi male voiceover. Video text and SRT stay Roman Hinglish; voice is fully Hindi. User supplies `voice.mp3` externally (ElevenLabs Maahir — Clear & Deep Mythology Guide, or another Hindi male voice); then align, render, QA and deliver.

## 3. Users and jobs
VedaAstro viewers who follow Vedic rashifal by Moon sign. Job: understand Tula 2027 in about two minutes: no Sade Sati/Dhaiya; Shani 6th → 7th → 6th; Guru 11th → 10th → 11th → 12th; Rahu 4th/Ketu 10th; Shukra own-sign window; three Budh retrogrades; 2 Aug solar eclipse in 10th; remedies; do/don't; best months.

## 4. Goals, metrics, non-goals
Goals: (a) 33 slides in ~125–131 s (~3.9 s per slide); (b) readable 1080p text (headlines >= 60 px, labels >= 30 px); (c) explicit DO and DON'T slides; (d) `crisp_astro` finish (bloom=0); (e) verified Lahiri 2027 dates; (f) clean thumbnail; (g) no Devanagari in authored text. Non-goals: engine edits, new dependencies, 16:9, Devanagari authored text, auto-upload without user audio.

## 5. Appetite and constraints
Stack: existing `techcm` engine only (`astro`, `astro_2d`); `.venv/bin/python`; local helpers inside `film.py`. Language: Hinglish (Roman script) video/on-screen/SRT; Hindi male voice (Maahir — Clear & Deep Mythology Guide reference). Voice generated externally by user (no API key in repo).

## 6. Functional requirements
- FR-1: `Film(preset="shorts", finish="crisp_astro")`, 1080x1920, 33 scenes chained with no gaps, boundaries pinned to `timing.json` sentence starts/fractions. Verify: storyboard scene count = 33.
- FR-2: Roman Hinglish script, ~2 minutes (316 words, 17 aligned sentences; provisional 125.8 s, total 131.25 s with end card). Verify: word count and align timing.
- FR-3: Verified facts only: Saturn Pisces 6th Jan 1–Jun 3, Aries 7th Jun 3–Oct 20 (debilitated; retro Aug 9–Dec 24), Pisces 6th from Oct 20; no Sade Sati/Dhaiya; Jupiter Leo 11th Jan 1–Jan 25, Cancer 10th exalted Jan 25–Jun 26 (direct Apr 13), Leo 11th Jun 26–Nov 26, Virgo 12th from Nov 26; Rahu Capricorn 4th and Ketu Cancer 10th all year; Shukra own sign Tula (1st) Oct 3–27; Budh retrograde Feb 9–Mar 3, Jun 10–Jul 5, Oct 7–Oct 28; Aug 2 2027 total solar eclipse in Cancer/Pushya, 10th house from Tula, Monday, partial in India (Delhi 3:53–5:02 pm); Feb 6 annular solar eclipse in Capricorn (4th house, not visible in India) noted in sources/description only.
- FR-4: Explicit DO slides (Shukravaar Lakshmi puja, safed mithai/chawal daan; Shanivaar Hanuman Chalisa, til deepak, seva) and DON'T slides (satta/speculative nivesh, bina padhe sign, partner se kadvi baat, 2 Aug big career decision).
- FR-5: Hinglish on-screen labels, dates as 1 JAN, 25 JAN, 3 JUN, 26 JUN, 2 AUG, 20 OCT, 26 NOV, 2027. Zero Devanagari in authored text.
- FR-6: Sound: voice at 0 s/0 dB; cosmic + tanpura beds; whoosh per boundary; chime on reveals; pulse on Shani 7th and eclipse caution; fire on remedy beats.
- FR-7: Deliverables: `script.txt`, `film.py`, `thumb.py`, `thumbnail.jpg`, `timing.json` (aligned), `sources.md`, PRD/plan; `final.mp4`, `captions.srt`, `chapters.txt`, `description.txt`, `qc_sheet.jpg`.
- FR-8: Final consultation slide (5.2 s end card): `LIKE · SHARE · SUBSCRIBE` first, then `PRIVATE CONSULTATION KE LIYE CALL KIJIYE` with numbers `8918477611` and `8910308012`; same CTA and numbers in YouTube description.

## 7. Quality bar
1080p, mobile-readable text, 96 px safe margins, no static first frames, eased reveals, two stills QA rounds, loudnorm -14 LUFS / -1.0 dBTP via engine.

## 8. Surfaces and flows
Single video surface. States: script -> voice (user) -> align -> storyboard -> stills QA -> render -> qc_sheet -> delivery assets. Provisional timing is used only for pre-QA of visuals and is replaced by aligned audio timing.

## 9. Data and contracts
`script.txt` = exact spoken Roman Hinglish script, single text source for TTS, timing, SRT, labels, thumbnail. `timing.json` from `scripts/align.py` (17 sentences). Scene fn signature `(ctx, t, S)`.

## 10. Integrations and dependencies
`imageio_ffmpeg` fallback binary present; no network; no new packages. Engine API verified against source.

## 11. Scope (ambition pass)
Must: 33 varied slides, timing-pinned scenes, DO and DON'T slides, sound cues, QA rounds, delivery pack. Should: reuse existing astro palettes plus a Tula rose-indigo palette; local Tula balance-scale hero; thumbnail before audio. Could: Feb 6 eclipse and Shukra exaltation in sources/description only. Won't: engine edits, style mixing, Devanagari copy, upload before audio.

## 12. Risks and alternatives
R1: real Maahir audio may run past 125 s — trim one line and re-align. R2: align sentence count may differ from 17 — update `film.py` assert and boundaries. R3: long labels in portrait may clip — storyboard/stills QA before delivery. R4: eclipse visibility timings must stay sourced; Delhi 3:53–5:02 pm IST from timeanddate.

## 13. Verification and traceability
FR-1 -> film.py scenes -> storyboard. FR-2 -> wc -w + align timing. FR-3 -> web sources (AstroScorpio, Sanatani, Divyachakra, NASA, timeanddate, Vedicephemeris, AstroSutra). FR-4 -> stills of remedy/don't slides. FR-5 -> grep Devanagari. FR-6 -> mix report. FR-7 -> files exist + qc_sheet.jpg.

## 14. Rollout
Rendered locally and uploaded to VedaAstro (`ssZQpjGZJcI`) on 2026-12-27: private + `publish_at` 2026-12-27T12:30:00Z (18:00 IST; 5:30 PM slot had passed during render), category 22, language hi, made_for_kids false, custom thumbnail set. Rollback: delete the YouTube video; delete `work-tula-2027-vertical/`; engine untouched.

## 15. Open questions
None. User supplied `voice.mp3` (Maahir — Clear & Deep Mythology Guide); local thumbnail used; 5:30 PM schedule slot had already passed, so the video is scheduled for 6:00 PM IST today.

## 16. Implementation contract
Create `work-tula-2027-vertical/`; write Roman Hinglish `script.txt` (316 words, 17 sentences); write PRD + plan + `sources.md`; build 33-scene data-driven `film.py` using existing palettes plus `tula_rose`; align user `voice.mp3`; render `final.mp4`, generate srt/chapters/description; upload only after confirmation.
