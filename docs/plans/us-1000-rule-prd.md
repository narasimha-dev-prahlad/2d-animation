---
title: "US Business & Finance Short — The $1,000 Rule"
status: done
date: 2026-12-27
project: 2d-animation
spec: docs/plans/us-1000-rule.md
---

# PRD — US Business & Finance Short: The $1,000 Rule

## 1. Status

Owner: project agent. Status: approved. Date: 2026-12-27. Plan: `docs/plans/us-1000-rule.md`. Revision log: created 2026-12-27 from the user's Bengali request (choose a current Business & Finance training topic, make a 9:16 2D animation with audio), two read-only research waves (10 workers), and the channel recipe in `AGENTS.md`. Revision 2 (2026-12-27): user rejected v1 look as not clear; rebuild in `work-us-1000-rule-v2/` with shadow-free, colorful modern 3D vector design, smooth animation, supplied Mike voice (`ElevenLabs_2026-12-27T14_12_17_Mike...mp3`), custom business music bed, no faded colors, no charts/chat bubbles.

## 2. Problem and intent

The user asked the agent to pick a current Business & Finance training topic and produce a 9:16 2D animated video with audio. Chosen topic: where the next $1,000 should go when card debt costs 22.36% and top high-yield savings pay 4.6%. Existing US films cover Fed policy, payrolls, inflation, AI selloff, housing, Bitcoin, and tariff refunds; none covers this personal-finance training lesson.

## 3. Users and jobs

Channel owner gets a finished 1080x1920 Short with voice, music beds, SFX, captions, chapters, thumbnail, and delivery metadata. Viewer gets one practical money rule in about 60 seconds.

## 4. Goals, success metrics, non-goals, anti-goals

- Goals: 130-145 spoken words; 1080x1920; about 60 s; 12 scenes rotating board/stickman/empire/water; measured -14 LUFS / -1.0 dBTP; delivery assets present.
- Non-goals: new engine code; 16:9 version; YouTube upload (not requested); new dependencies.
- Anti-goals: unverified number; presenting 4.6% as typical (it is the top standard rate); real-person likeness; financial-advice claim; duplicate of an existing film.

## 5. Appetite and constraints

One work folder `work-us-1000-rule/`, copied structure from `work-usa-payrolls-inflation/`; no engine edits. American English video and audio (US Business & Finance channel default, `AGENTS.md`). Voice: Mike – Animation, Explainers & Gaming (fallback local TTS only if ElevenLabs fails). 9:16 `Film(preset="shorts", finish="golden_hour")`. No real-person likeness; no deities/prophets; empire beat labeled `SCHEMATIC MAP — NOT TO SCALE`.

## 6. Functional requirements

- FR-1 Script: `work-us-1000-rule/script.txt`, 144 words, American English, digits as spoken words. Verify: `wc -w`, Devanagari/British greps.
- FR-2 Audio: `voice.mp3`, aligned with `scripts/align.py` to `timing.json`. Verify: timing file exists, duration ~55-65 s.
- FR-3 Film: `film.py` uses `Film(preset="shorts", finish="golden_hour")`, 12 scenes, every boundary/mark pinned to `timing.json`, voice + beds + SFX. Verify: stills/storyboard, ffprobe 1080x1920, render exit 0.
- FR-4 QA: inspect `sheet.png` and `qc_sheet.jpg`; report loudness as measured, not heard. Verify: files present and inspected.
- FR-5 Delivery: `captions.srt`, `chapters.txt`, `thumbnail.jpg`, `description.txt`, `sources.md`. Verify: files present; title <=100 chars.
- FR-6 Audio artifact: `audio.wav` delivered beside `final.mp4`. Verify: file exists.

## 7. Quality bar

1080x1920 H.264 High Level 4.2, BT.709, `-14 LUFS` / `-1.0 dBTP` two-pass; labels >=34 px at 1080 width; bottom Shorts UI zone clear above ~y=1620; stickman feet above ~0.85H; board zoom 1.15-1.50 with visible width above card width; empire map disclaimer; no text clipping or overlap.

## 8. Surfaces and flows

Topic -> verified facts -> script -> audio -> align -> film -> storyboard/stills -> render -> qc -> srt/chapters/thumb -> delivery. No UI.

## 9. Data and contracts

Verified facts (2026-12-27):
- Fed G.19 (Dec 7, 2026), Q3 2026 commercial-bank card APR: accounts assessed interest 22.36%, all accounts 21.19%. https://www.federalreserve.gov/releases/g19/20261207/
- Top standard high-yield savings 4.60% APY; median high-yield 3.65% (Dec 27, 2026). https://www.bankrate.com/banking/savings/best-high-yield-interests-savings-accounts/ ; https://bythemath.com/studies/savings-rates-december-2026/
- NY Fed Q3 2026 (Nov 10, 2026): card balances $1.285T; 12.9% of card balances 90+ days delinquent; total household debt $19.105T. https://www.newyorkfed.org/newsevents/news/research/2026/20261110
- BEA (Dec 23, 2026): personal saving rate 4.2% in November 2026. https://www.bea.gov/news/2026/personal-income-and-outlays-november-2026
- Math: $1,000 x 22.36% = $223.60 (~$224/yr); $1,000 x 4.6% = $46/yr; gap 17.76 points.

## 10. Integrations and dependencies

ElevenLabs MCP voice generation (free tier may reject library voices; fallback edge-tts local). No YouTube upload. No engine changes.

## 11. Scope (ambition pass)

- Must: verified 144-word script; audio; 1080x1920 film; 12-scene rotation; QA sheets; SRT/chapters/thumb/description/sources/audio.wav.
- Should: polished thumbnail; title options.
- Could: upload on request.
- Won't (this time): 16:9; new engine style; auto-upload; series expansion; extra videos.

## 12. Risks, rabbit holes, mitigations; alternatives

- Data moves: script pins Q3 2026/Q4 2026 figures with dates in description.
- Free-tier ElevenLabs may fail: try Mike first; if rejected, use local `edge-tts` and state the voice used.
- Portrait clipping: board zooms capped, labels above y=1600, verify stills.
- Alternative topics rejected: housing/credit already scripted; Fed topics duplicate existing films.

## 13. Verification and traceability

| FR | Files or symbols | Check |
|---|---|---|
| FR-1 | `work-us-1000-rule/script.txt` | wc -w 144; greps exit 1 |
| FR-2 | `voice.mp3`, `timing.json` | align.py; duration |
| FR-3 | `film.py`, `final.mp4` | ffprobe 1080x1920; render |
| FR-4 | `sheet.png`, `qc_sheet.jpg` | visual inspection |
| FR-5 | `captions.srt`, `chapters.txt`, `thumbnail.jpg`, `description.txt`, `sources.md` | files exist |
| FR-6 | `audio.wav` | file exists |

## 14. Rollout

Build in `work-us-1000-rule/`; no shared files touched. Rollback: delete work folder and the two plan docs.

## 15. Open questions

None blocking. Defaults: voice Mike; no upload; one Short.

## 16. Implementation contract

1. Do not edit engine files or existing films.
2. Script text is locked; any change re-verifies facts and word count.
3. 1080x1920, 12 scenes, four-style rotation, portrait rules.
4. Inspect both sheets; report loudness as measured.
5. Deliver final.mp4 + audio.wav + assets.
