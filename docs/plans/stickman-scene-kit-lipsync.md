---
title: "Stickman Scene Kit and Lip Sync Plan"
status: done
date: 2026-12-21
project: 2d-animation
spec: docs/plans/stickman-scene-kit-lipsync-prd.md
---

# Stickman Scene Kit and Lip Sync — Implementation Plan

## Scope
- New: `scripts/techcm/stick_scenes.py`, `scripts/techcm/lipsync.py`, `scripts/make_lipsync.py`, `references/stickman-scene-catalog.md`, `examples/stickman_scene_gallery.py`, `examples/stickman_talk_demo.py`, `examples/stickman_scene_sampler.py`.
- Edit: `scripts/techcm/stick.py`, `scripts/new_film.py`, `scripts/self_check.py`, `references/style-stickman.md`, `references/voiceover-and-sound.md`, `SKILL.md`, `AGENTS.md`, `README.md`.
- Sync: `2d-animation-gemini-folder/`, zips. Do not touch `3d-cutout-shorts/`, `references/style-3d-cutout.md`, `scripts/timing_to_words.py`, `.gitignore`.

## Steps
1. Rig additions in `stick.py` (umbrella open_u, hand_pose, mouth override, walk_multi, look_at). Verify: self_check + stills.
2. Lipsync module + CLI. Verify: synthetic WAV envelope test; real voice clip.
3. Scene kit module + actions. Verify: scene gallery stills.
4. Examples: gallery, talk, sampler; new_film wiring. Verify: storyboard/stills.
5. Docs catalog + style/SKILL/AGENTS updates; sync bundle; zips. Verify: sync --check, grep stale.
6. Render 20s sampler + GIF + QC; final checks. Verify: doctor/self_check exit 0, sample 20.0s.

## Acceptance
- [x] FR-1..9 in PRD
- [x] Existing 3 stickman stories still render one frame each
- [x] 3D files untouched (pre-existing concurrent 3D pro-pack work left as-is)
- [x] No unrelated files changed
