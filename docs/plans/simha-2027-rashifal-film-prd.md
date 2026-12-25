---
title: "Simha 2027 Rashifal Film PRD"
status: done
date: 2026-12-25
project: 2d-animation
spec: docs/plans/simha-2027-rashifal-film.md
---

# Simha 2027 Rashifal Film PRD

## 1. Status
Owner: lead agent (Build mode). Status: done — aligned 86.52 s (14 sentences), rendered 87.1 s, uploaded to VedaAstro and scheduled 2026-12-25 18:00 IST (video `dJkGjrcCYdM`). Plan: `docs/plans/simha-2027-rashifal-film.md`. Revision log: r1 created 2026-12-25 from user request (next rashi after Karka) and web research; r2 2026-12-25 final align, render, upload and schedule recorded.

## 2. Problem and intent
User wants the next VedaAstro rashifal film after Karka (Cancer): Simha (Leo) 2027. Hinglish on-screen text, Hindi voiceover (Maahir), 1–1.5 minutes. Deliver script + audio prompt + thumbnail first; user supplies `voice.mp3`; then align, render and upload.

## 3. Users and jobs
VedaAstro viewers who follow Vedic rashifal by Moon sign. Job: understand Simha 2027 in about 80–90 seconds: Ashtama Shani, relief window, Jupiter windows, eclipse date, money turn, remedies, do/don't.

## 4. Goals, metrics, non-goals
Goals: (a) 26 slides in ~87 s (~3.3 s per slide); (b) readable 1080p text (headlines >= 60 px, labels >= 30 px); (c) explicit DO and DON'T slides; (d) crisp_astro finish (bloom=0); (e) verified Lahiri 2027 dates; (f) thumbnail delivered before audio. Non-goals: engine edits, new dependencies, Devanagari authored text.

## 5. Appetite and constraints
Stack: existing `techcm` engine only (`astro`, `astro_2d`); `.venv/bin/python`; local helpers inside `film.py`. Language: Hinglish (Roman script) video/on-screen/SRT; Hindi voice (Maahir — Clear & Deep Mythology Guide, v4, stability 50, similarity 75). Voice generated externally by user (no API key in repo).

## 6. Functional requirements
- FR-1: `Film(preset="shorts", finish="crisp_astro")`, 1080x1920, 26 scenes chained with no gaps, boundaries pinned to `timing.json` sentence starts/fractions. Verify: storyboard scene count = 26.
- FR-2: Roman Hinglish script, 1–1.5 minutes (187 words, 14 sentences; aligned 86.52 s, final 87.1 s). Verify: word count and align timing.
- FR-3: Verified facts only: Saturn Pisces 8th Jan 1–Jun 3, Aries 9th Jun 3–Oct 20, Pisces 8th from Oct 20 (Dhaiya ends Feb 23 2028); no Sade Sati; Jupiter Leo 1st Jan 1–Jan 25, Cancer 12th exalted Jan 25–Jun 26, Leo 1st Jun 26–Nov 26, Virgo 2nd from Nov 26; Rahu Capricorn 6th and Ketu Cancer 12th all year; Aug 2 2027 total solar eclipse in Cancer/Pushya, 12th house from Simha, partial in India; December best money month.
- FR-4: Explicit DO slide (Ravivaar Surya jal arghya, Aditya Hridayam; Shanivaar Hanuman Chalisa, til ka deepak, seva) and DON'T slide (no shortcut, jaldbaazi, 2 Aug big decision, satta/risky loan).
- FR-5: Hinglish on-screen labels, dates as 25 JAN, 3 JUN, 26 JUN, 2 AUG, 20 OCT, 26 NOV, 2027. Zero Devanagari in authored text.
- FR-6: Sound: voice at 0 s/0 dB; cosmic + tanpura beds; whoosh per boundary; chime on reveals; pulse on eclipse caution; fire on remedy beats.
- FR-7: Deliverables: `script.txt`, `film.py`, `thumb.py`, `thumbnail.jpg` (user Gemini image resized 1080x1920), `timing.json` (aligned 86.52 s), `voice.mp3` (user), `final.mp4`, `captions.srt`, `chapters.txt`, `qc_sheet.jpg`.
## 7. Quality bar
1080p, mobile-readable text, 96 px safe margins, no static first frames, eased reveals, two stills QA rounds, loudnorm -14 LUFS / -1.0 dBTP via engine.

## 8. Surfaces and flows
Single video surface. States: script -> voice (user) -> align -> storyboard -> stills QA -> render -> qc_sheet -> delivery assets. Provisional timing is used only for pre-QA of visuals and is replaced by aligned audio timing.

## 9. Data and contracts
`script.txt` = exact spoken Roman Hinglish script, single text source for TTS, timing, SRT, labels, thumbnail. `timing.json` from `scripts/align.py` (14 sentences). Scene fn signature `(ctx, t, S)`.

## 10. Integrations and dependencies
`imageio_ffmpeg` fallback binary present; no network; no new packages. CBM has no 2d-animation project indexed (opt-in only); API verified against source.

## 11. Scope (ambition pass)
Must: 26 varied slides, timing-pinned scenes, DO and DON'T slides, sound cues, QA rounds, delivery pack. Should: custom Simha palettes (solar_flame, royal_amber, eclipse_plum, temple_emerald), local glyphs, thumbnail before audio. Could: burned-in captions (rejected: SRT preferred). Won't: engine edits, style mixing, Devanagari copy, upload before audio.

## 12. Risks and alternatives
R1 resolved: voice.mp3 supplied 2026-12-25, aligned 86.52 s. R2 resolved: align stayed at 14 sentences. R3 resolved: 86.52 s fits 60–90 s, no trim. R4 resolved: 26 slides, rebalanced boundaries after real align so shortest slide is 2.06 s; stills and qc_sheet inspected.

## 13. Verification and traceability
FR-1 -> film.py scenes -> storyboard. FR-2 -> wc -w + align timing. FR-3 -> web sources (Vedicephemeris, Astroscorpio, NASA, Timeanddate, Jyotish.live). FR-4 -> stills of slides 17–22. FR-5 -> grep Devanagari. FR-6 -> mix report. FR-7 -> files exist + qc_sheet.jpg.

## 14. Rollout
Rendered locally and uploaded to VedaAstro (`dJkGjrcCYdM`) on 2026-12-25: private + `publish_at` 2026-12-25T12:30:00Z (18:00 IST), custom thumbnail set, category 22, language hi. Rollback: delete the YouTube video; delete `work-simha-2027-vertical/`; engine untouched.

## 15. Open questions
None. User supplied `ElevenLabs_2026-12-25T11_01_21_Maahir – Clear & Deep Mythology Guide_pvc_s50_sim75_v4.mp3` and `Gemini_Generated_Image_8d0565ffd7d11fe7.png`; thumbnail resized 1080x1920; scheduled at 18:00 IST per user (5:30 or 6:00 preference). Beds cosmic .40 / tanpura .22; rashi Simha.

## 16. Implementation contract
Done: created `work-simha-2027-vertical/`; wrote Roman Hinglish `script.txt`; wrote PRD + plan; wrote 26-scene data-driven `film.py`; delivered script + prompt + thumbnail; after user supplied `voice.mp3` and thumbnail image, ran align (86.52 s, 14 sentences), rebalanced slide boundaries, re-ran storyboard/stills, resized thumbnail 1080x1920, rendered `final.mp4` (87.1 s), generated srt/chapters, ran Devanagari grep (0 hits), uploaded to VedaAstro and scheduled 18:00 IST.
