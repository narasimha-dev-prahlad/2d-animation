---
title: "Mesha 2027 Rashifal Film PRD"
status: done
date: 2026-12-21
project: 2d-animation
spec: docs/plans/mesha-2027-rashifal-film.md
---

# Mesha 2027 Rashifal Film PRD

## 1. Status
Owner: lead agent (Build mode). Status: approved (user confirmed Hinglish + Hindi pair and supplied the exact script in chat, 2026-12-21). Plan: `docs/plans/mesha-2027-rashifal-film.md`. Revision log: r1 initial approval from chat plan.

## 2. Problem and intent
User recorded Hindi voiceover (Maahir) for a Mesha (Aries) 2027 rashifal video and wants a complete, beautiful, highly colorful Indian-style video built only from the existing astrology template, with very frequent slide changes. Audio: `Astro/ElevenLabs_2026-12-21T09_37_18_Maahir – Clear & Deep Mythology Guide_pvc_s50_sim75_v4.mp3`, measured 61.96 s.

## 3. Users and jobs
Indian YouTube viewers following Vedic rashifal content. Job: understand the 2027 Mesha forecast (Shani transit/Sadesati, Rahu career, Guru golden period, eclipse caution, remedies) from a fast, attractive slide video.

## 4. Goals, metrics, non-goals
Goals: (a) 24 scenes in ~62 s (change every ~2.6 s); (b) every frame colorful and readable at 1080p (text >=34 px, headlines 60 px+); (c) chunked YouTube-ready render profile. Non-goals: new engine features, external images, voice changes, length edits. Failure even if it renders: clipped/overlapping text, Devanagari authored text, silent or missing voice, deity depictions.

## 5. Appetite and constraints
Stack: existing `techcm` engine only (`scripts/techcm/astro.py`); `.venv/bin/python` (Python 3.13, doctor READY, gi no). Budget: one film file + one alignment run + one render. No paid calls, no downloads.

## 6. Functional requirements
- FR-1: `Film(preset="yt1080", finish="vibrant_astro")`, 24 scenes chained with no gaps from 0 to voice end + tail, boundaries pinned to `timing.json` sentence starts. Verify: storyboard scene table = 24.
- FR-2: Slide content follows the 10 aligned sentences (hook split by ellipsis) (hook, Shani, Rahu, Guru, eclipse, best months, remedies, finale). Verify: stills per slide.
- FR-3: Palettes rotate by beat (`cosmic`, `vedic_gold`, `midnight`) via `az.set_palette`/`cosmos(pal=)`; Indian motifs (mandala, diya, kalash-gold arcs, month strip) as local helpers in `film.py` only. Verify: sheet.png.
- FR-4: Voice `voice.mp3` at 0.0 s/0 dB, `cosmic` + `tanpura` beds, whoosh per boundary, chime on reveals, dark pitch for Shani/eclipse. Verify: mix report + qc_sheet.
- FR-5: Zero Devanagari in authored text (`script.txt`, `film.py`, SRT, chapters, thumbnail). Verify: AGENTS.md grep returns no hits.
- FR-6: Deliverables: `final.mp4` (youtube profile), `thumbnail.jpg`, `captions.srt`, `chapters.txt`, loudness reported as measured not heard.

## 7. Quality bar
1080p, >=34 px readable text, 96 px safe margins, no static first frames, eased reveals, two stills QA rounds (SKILL.md:74-80). Loudnorm -14 LUFS/-1.0 dBTP via engine.

## 8. Surfaces and flows
Single video surface. States: storyboard -> stills QA round 1 -> fixes -> round 2 -> full render -> qc_sheet from encoded MP4 -> delivery assets. Error state: render timeout -> rerun same command (chunked resume, engine.md:25-28).

## 9. Data and contracts
`script.txt` = word-for-word Roman Hinglish transliteration of the user's Devanagari script (single text source, AGENTS.md:54). `timing.json` from `scripts/align.py` (timing.py:51-78). Scene fn signature `(ctx, t, S)`, transitions from engine list (film.py:62-67).

## 10. Integrations and dependencies
`imageio_ffmpeg` fallback binary present; no network. `gi` absent -> Roman labels only (doctor output). CBM has no 2d-animation project indexed; repo not auto-indexed (opt-in only), so ASTRO API verified against source directly.

## 11. Scope (ambition pass)
Must: 24 varied slides, timing-pinned scenes, sound cues, QA rounds, delivery pack. Should: per-beat palette rotation, local diya/eclipse/month-strip helpers. Could: burned-in captions (rejected: SRT preferred, unused unless asked). Won't: engine edits, extra styles mixing, Shorts cut, voice re-record, thumbnail upload to YouTube.

## 12. Risks and alternatives
R1 Roman transliteration skews `weight()` (timing research: glide/small schwa drift) -> verify starts against silence ends, adjust `timing.json` if a start lands mid-phrase. R2 Palette-per-slide vs one-palette rule -> rotate per beat via `set_palette` at scene start, confirmed by stills. R3 `planet_badge` undemoed vertical clearance -> stills check. Alternative rejected: 8 hand-written slow scenes (user demanded frequent change); ASR transcription (script supplied).

## 13. Verification and traceability
FR-1 -> film.py scenes -> storyboard. FR-2/3 -> slide config -> sheet.png stills x24. FR-4 -> cues/beds -> mix report. FR-5 -> grep. FR-6 -> files exist + qc_sheet.jpg.

## 14. Rollout
Local render only; user uploads to YouTube. Rollback: delete `work-mesha-2027/` (media gitignored); engine untouched.

## 15. Open questions
None blocking. Defaults taken: thumbnail hook `MESHA 2027: BADA TURN`; bed gains cosmic .40 / tanpura .22.

## 16. Implementation contract
New folder `work-mesha-2027/` via `new_film.py astrology`; copy audio as `voice.mp3`; write Roman `script.txt`; run align; write data-driven 24-scene `film.py` with local helpers only; two stills rounds; `all --out final.mp4`; thumb/srt/chapters; Devanagari grep; mark plan done.
