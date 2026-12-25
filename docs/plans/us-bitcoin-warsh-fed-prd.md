---
title: "US Business & Finance Short — Bitcoin's Lost Year + Warsh vs Trump"
status: draft
date: 2026-12-25
project: 2d-animation
spec: docs/plans/us-bitcoin-warsh-fed.md
---

# PRD — US Business & Finance Short: Bitcoin's Lost Year + Warsh vs Trump

## 1. Status

Owner: project agent. Date: 2026-12-25. Plan: `docs/plans/us-bitcoin-warsh-fed.md`. Revision log: created from user request (choose one or two topics, 1–1.5 min, American English, user supplies audio + thumbnail, auto-schedule).

## 2. Problem and intent

User (Bengali, translated): pick one or two US Business & Finance topics, write the English script and thumbnail prompt, then build the video after ElevenLabs audio arrives; schedule it automatically. Two unbuilt topics were combined into one 9:16 Short: Bitcoin's lost year and Warsh vs Trump (Fed independence).

## 3. Goals and success metrics

- 231 spoken words, 93.39 s voiceover, ~1:35 final film (within 1–1.5 min).
- 1080x1920, `Film(preset="shorts", finish="golden_hour")`, 14 scenes, two-story format.
- American English, zero Devanagari, zero British spellings.
- Measured -14 LUFS / -1.0 dBTP; QA sheets inspected.
- Uploaded and scheduled automatically after QA; user thumbnail set.

## 4. Constraints

- Reuse `work-us-housing-debt-stories/` two-story recipe; no engine edits.
- No real-person likeness; Fed/Trump/Warsh are generic stick figures.
- No financial-advice claims; dated educational disclaimer in description.
- Facts verified 2026-12-25 against sources in `work-us-bitcoin-warsh/sources.md`.

## 5. Functional requirements

- FR-1 Script locked in `work-us-bitcoin-warsh/script.txt`; audio aligned with `scripts/align.py` to `timing.json`.
- FR-2 `film.py` pins every scene and mark to `timing.json`; story 1 Bitcoin (0–36.40 s), story 2 Fed (36.40–END).
- FR-3 QA: storyboard/stills → `sheet.png`; render `all --out final.mp4` → `qc_sheet.jpg`.
- FR-4 Delivery: `thumbnail.jpg` (user image, 1080x1920), `captions.srt`, `chapters.txt`, title <=100 chars, description with bullets/chapters/disclaimer/sources/hashtags.
- FR-5 Auto-schedule: YouTube MCP `server_name: "youtube"`, account `default`, private + `publish_at` 17:00Z (22:30 IST), category 27, default_language en, made_for_kids false, notify_subscribers true; custom thumbnail set; read-back verified.
- FR-6 AGENTS.md updated: full voice name at top of every script; automatic scheduling.

## 6. Verification

| FR | Check |
|---|---|
| FR-1 | timing.json duration 93.39 s, 25 sentences |
| FR-2 | film.py uses T only; 14 scenes |
| FR-3 | sheet.png and qc_sheet.jpg inspected |
| FR-4 | files exist; title <=100 chars |
| FR-5 | YouTube read-back confirms publishAt |
| FR-6 | AGENTS.md lines updated |
