---
title: "Stickman Story Upgrade PRD"
status: done
date: 2026-12-21
project: 2d-animation
spec: docs/plans/stickman-story-upgrade.md
---

# Stickman Story Upgrade PRD

## 1. Status
Approved in planning turn 2026-12-21. User verdict: stickman story looks useless, renders badly, too fast, not colorful. Upgrade engine kit, starter, docs; prebuild stories; break nothing existing.

## 2. Problem and intent
`examples/stickman_demo.py:12` is a 25s landscape muted `finish="stick"` demo, 5 shots. Portrait 1080x1920 test shows black bars and tiny character. Raised hands cross faces. Wet reflections draw hard pill columns. `golden` sky gets no lit street.

## 3. Users and jobs
YouTube Shorts viewers. Job: follow a wordless stickman story at a glance in 60 seconds, colorful, readable faces, no rushed cuts.

## 4. Goals / non-goals
Goals: vibrant 9:16 stickman default; additive engine kit; 60s starter with 10-12 scenes; 2 extra prebuilt 60s wordless stories; docs + recipe; automated checks. Non-goals: new dependencies, paid/TTS audio, breaking classic `finish="stick"`, rewriting existing `work-*/` films, 3/6-minute prebuilds.

## 5. Constraints
Offline pycairo only (`scripts/techcm/stick.py`). Existing positional `person()`/`walk()` contracts used by `work-prabhupada/film.py`, `work-usa-payrolls-inflation/film.py`, demo must not change. `.venv/bin/python`.

## 6. Functional requirements
- FR-1 Portrait-safe set defaults derived from `H` (landscape values unchanged within 2px); `golden` lit in street/park; soft wet smears; lift scaled by `s`; clamp `look`.
- FR-2 Face-clear hand poses (`wave`, `up`, `call`, `chin`, `head`, `cover`) plus `reach`, `offer`, `hold_up`; new keys only additive.
- FR-3 Helpers: `mood_at()` blend, `step_cues()` plant-to-cue list, `umbrella()`, `balloon()`, `wallet()` props.
- FR-4 Starter `stickman_demo.py`: `Film(preset="shorts", finish="vibrant_stick")`, 60s, 12 scenes, native portrait layout, rain-friend-room arc.
- FR-5 Prebuilds: `stickman_balloon_demo.py` (Red Balloon), `stickman_wallet_demo.py` (Lost Wallet), each 60s, 12 scenes, wordless, valid beds only (`rain street room wind warm hopeful night`).
- FR-6 `new_film.py stickman <folder> [demo|balloon|wallet]`; default demo for compatibility.
- FR-7 Docs: `references/style-stickman.md`, `SKILL.md`, `AGENTS.md` recipe, `README.md` five styles, `references/motion-craft.md` + `engine.md` finish lists.
- FR-8 `scripts/self_check.py` stickman portrait/hand/helper checks; sync bundle; rebuild tracked zips.

## 7. Quality bar
Two stills QA rounds per story (storyboard is 45% mid-animation; supplement settled stills). Feet on ground line, hands clear of faces, no black edges, audio measured not heard.

## 8. Ambition pass
Must: FR-1..8. Should: mood blend holds. Could: voiced variants (rejected now: wordless prebuilds; user supplies voice per film). Won't: new sets beyond street/park/room use, 3D, browser engine.

## 9. Risks
Default ground shift <=2px landscape. Raised-hand IK bend needs stills proof. Zip layout must keep `SKILL.md` at archive root.

## 10. Verification
`doctor.py`, `self_check.py`, `sync_bundle.py --check`, storyboard+stills per story, demo full render + `qc_sheet.jpg`, unzip listing check.
