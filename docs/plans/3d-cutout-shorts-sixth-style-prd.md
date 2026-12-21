---
title: 3D Cutout Shorts sixth style
status: done
date: 2026-12-21
project: 2d-animation
spec: chat-approved plan 2026-12-21
---

# PRD — 3D Cutout Shorts as sixth style

## Intent
Add zip kit `3d-cutout-shorts.zip` (three.js, Node, headless Chrome) as sixth style beside water, documentary, stickman, empire, astrology. Existing five Python styles unchanged.

## Acceptance
- Kit vendored at `3d-cutout-shorts/`; `node_modules/`, `.chrome/`, `videos/*/out/` gitignored.
- `SKILL.md`, `README.md`, `AGENTS.md` list six styles; style 6 marked local Node-only, excluded from Gemini zip sync.
- `references/style-3d-cutout.md` states language gate, voice flow, render/QA commands, limits (1080x1920@30 only, no SFX/beds/thumbnail/SRT in kit).
- `scripts/new_film.py 3d <folder>` scaffolds example `scene.js`/`props.js`/`script.txt`/`words.*`.
- `scripts/timing_to_words.py` converts `timing.json` (from `scripts/align.py`) to kit `words.json`/`words.js` for Bengali/Hinglish/Hindi/English.
- 15 s sample rendered from bundled NASA example (`--from 0 --to 15.2` to avoid clipping last word) and inspected.
- Licences recorded: Montserrat OFL, shuttle CC BY 3.0 credit, deps MIT/Apache-2.0, ffmpeg-static GPL not redistributed, kit code licence unstated — ask author before public redistribution.

## Non-goals
No true rigged 3D stickman, no 16:9 3D, no Gemini support, no SFX mix (voice mux only in v1), no engine changes to `scripts/techcm/`.

## Revision log
- 2026-12-21: approved in chat; implemented same day.
