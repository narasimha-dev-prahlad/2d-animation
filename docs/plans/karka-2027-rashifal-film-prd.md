---
title: "Karka 2027 Rashifal Film PRD"
status: draft
date: 2026-12-24
project: 2d-animation
spec: docs/plans/karka-2027-rashifal-film.md
---

# Karka 2027 Rashifal Film PRD

## 1. Status
Owner: lead agent (Build mode). Status: draft, script approved by research; voice.mp3 pending from user. Plan: `docs/plans/karka-2027-rashifal-film.md`. Revision log: r1 created 2026-12-24 from user request and 9-video research summary.

## 2. Problem and intent
User wants the Cancer (Karka) 2027 rashifal video in English (video and voiceover), 1–2 minutes, built from the supplied 9-video research summary, with extra web research. It must clearly state the important points and what to do and what not to do. Follow the previous Mesha, Vrishabh, and Mithun films. Mithun underperformed, so this film must be clearer and more readable: fewer slides, bigger type, explicit DO and DON'T slides, sharper finish.

## 3. Users and jobs
VedaAstro viewers who follow Vedic rashifal by Moon sign. Job: understand Cancer 2027 in under two minutes: key transit dates, what helps, what hurts, what to do, what to avoid.

## 4. Goals, metrics, non-goals
Goals: (a) 23 slides in ~110–120 s (~5 s per slide, up from Mithun's 2.8 s); (b) readable 1080p text (headlines >= 60 px, labels >= 34 px); (c) explicit DO slide and DON'T slide; (d) crisp_astro finish (bloom=0) so text stays sharp; (e) verified Lahiri 2027 dates. Non-goals: engine edits, new dependencies, YouTube upload unless asked, Hinglish labels (this film is English). Failure even if it renders: clipped or overlapping text, Devanagari in authored text, missing voice, deity depictions.

## 5. Appetite and constraints
Stack: existing `techcm` engine only (`astro`, `astro_2d`, `astro_3d`, `astro_elements`); `.venv/bin/python`; local helpers inside `film.py`. Language: American English video, on-screen text, thumbnail, SRT; English voiceover. This is an explicit per-film override of the Astrology channel Hinglish/Hindi default (AGENTS.md language gate). Voiceover is generated externally by the user (no API key in repo).

## 6. Functional requirements
- FR-1: `Film(preset="shorts", finish="crisp_astro")`, 1080x1920, 23 scenes chained with no gaps, boundaries pinned to `timing.json` sentence starts/fractions. Verify: storyboard scene count = 23.
- FR-2: English script, 1–2 minutes (305 words, 40 sentences, ~117 s). Verify: word count and align timing.
- FR-3: Verified facts only: Jupiter Cancer Jan 25 – Jun 26 2027 (exalted, direct Apr 13), Leo Jun 26 – Nov 26, Virgo from Nov 26; Saturn Pisces 9th to Jun 3, Aries 10th Jun 3 – Oct 20 (debilitated, retro Aug 9), back to 9th Oct 20; Rahu Capricorn 7th and Ketu Cancer 1st all 2027; Aug 2 2027 total solar eclipse at Cancer 15°41' Pushya, Monday, partial in India; no Sade Sati or Dhaiya for Cancer in 2027.
- FR-4: Explicit DO slide (Shiva lingam water Mondays, Shiva Chalisa / Mahamrityunjaya / Shri Krishna Ashtakam, meditation, water, plants, mother's care) and DON'T slide (no shortcuts, no hasty marriage or business signatures, no big decisions Aug 2, never let emotions decide).
- FR-5: English on-screen labels, US dates (JAN 25, JUN 3, AUG 2, NOV 26, 2027). Zero Devanagari in authored text.
- FR-6: Sound: voice at 0 s/0 dB; cosmic + tanpura beds; whoosh per boundary; chime on reveals; pulse on caution beats; fire on remedy beat.
- FR-7: Deliverables: `script.txt`, `film.py`, `timing.json`, `voice.mp3` (user), `final.mp4`, `thumbnail.jpg`, `captions.srt`, `chapters.txt`, `qc_sheet.jpg`.

## 7. Quality bar
1080p, mobile-readable text, 96 px safe margins, no static first frames, eased reveals, two stills QA rounds, loudnorm -14 LUFS / -1.0 dBTP via engine.

## 8. Surfaces and flows
Single video surface. States: script -> voice (user) -> align -> storyboard -> stills QA -> render -> qc_sheet -> delivery assets. Provisional timing is used only for pre-QA of visuals and is replaced by the aligned audio timing.

## 9. Data and contracts
`script.txt` = exact spoken English script, single text source for TTS, timing, SRT, labels, thumbnail. `timing.json` from `scripts/align.py` (40 sentences). Scene fn signature `(ctx, t, S)`.

## 10. Integrations and dependencies
`imageio_ffmpeg` fallback binary present; no network; no new packages. CBM has no 2d-animation project indexed (opt-in only); API verified against source.

## 11. Scope (ambition pass)
Must: 23 varied slides, timing-pinned scenes, DO and DON'T slides, sound cues, QA rounds, delivery pack. Should: custom Cancer palettes (moon blue/pearl, amber gold, storm plum, sea emerald), local glyphs (water drop, lingam, mala, check, cross). Could: burned-in captions (rejected: SRT preferred). Won't: engine edits, style mixing, Hindi/Hinglish copy, upload.

## 12. Risks and alternatives
R1 voice.mp3 pending -> provisional timing only for visual QA; re-align on arrival. R2 align sentence count must stay 40 -> script fixed with periods only; verify after align. R3 crisp finish vs vibrant -> crisp_astro chosen for text legibility; verify on stills. R4 23 slides vs Mithun 36 -> fewer, larger slides; verify readability on stills.

## 13. Verification and traceability
FR-1 -> film.py scenes -> storyboard. FR-2 -> wc -w + align timing. FR-3 -> web sources (Shiv Panchang, Astroscorpio, Astromitra, Science of Light, Satmarg Astro, Drik Panchang). FR-4 -> stills of slides 18–21. FR-5 -> grep Devanagari. FR-6 -> mix report. FR-7 -> files exist + qc_sheet.jpg.

## 14. Rollout
Local render only; user uploads to YouTube. Rollback: delete `work-karka-2027-vertical/`; engine untouched.

## 15. Open questions
None blocking. Defaults: English voice (any natural narrator voice the user chooses); thumbnail hook `CANCER 2027: JUPITER IS BACK`; beds cosmic .40 / tanpura .22.

## 16. Implementation contract
Create `work-karka-2027-vertical/`; write English `script.txt`; write PRD + plan; generate provisional `timing.json` for visual QA only; write 23-scene data-driven `film.py` with local helpers; run storyboard + stills; fix; after user supplies `voice.mp3`, run align, re-run storyboard/stills, render `all --out final.mp4`, generate thumb/srt/chapters; Devanagari grep; mark plan done.
