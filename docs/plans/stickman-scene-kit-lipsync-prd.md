---
title: "Stickman Scene Kit and Lip Sync PRD"
status: approved
date: 2026-12-21
project: 2d-animation
spec: docs/plans/stickman-scene-kit-lipsync.md
---

# Stickman Scene Kit and Lip Sync PRD

## 1. Status
Approved in planning turn 2026-12-21. User wants many prebuilt varied backgrounds/scenes (room, computer work, moving around), smooth umbrella raise, audio-driven lip sync, AI-friendly scene catalog, repo update, 20s sample. 3D untouched.

## 2. Problem and intent
Stickman kit has 5 sets and 16 props. `talk=True` flaps procedurally; `umbrella()` is instantly open; no scene catalog for AI composition.

## 3. Goals / non-goals
Goals: new `stick_scenes.py` with 10 prebuilt sets + actions + anchors; additive rig upgrades (`umbrella(open_u)`, `hand_pose`, `person(mouth=)`, `walk_multi`, `look_at`); ffmpeg RMS lip sync -> `lipsync.json`; catalog + gallery/talk examples; 20s showcase sample; docs/sync/zips. Non-goals: 3D edits, new dependencies, TTS install, baked PNG background packs, breaking existing stories.

## 4. Functional requirements
- FR-1 `stick_scenes.py`: bedroom, study_desk, kitchen, living_room, cafe, office_cubicle, classroom, bus_stop, rooftop, market_stall; each draws full portrait set, exposes ground/anchors/rim/beds.
- FR-2 Actions: typing, cook, read, talk, listen, pace, look_around, wave, sit, stand, pickup, phone_call; state helpers compatible with `person()`.
- FR-3 `stick.py` additive: `umbrella(open_u)`, `hand_pose(a,b,u)`, `person(..., mouth=None)`, `walk_multi(t, legs)`, `look_at`, `screen_glow` helper; defaults unchanged.
- FR-4 `lipsync.py` + `scripts/make_lipsync.py`: decode audio via ffmpeg, RMS envelope at fps, normalized `mouth` array, `speaker_curve` windows; `lipsync.json` loadable.
- FR-5 `examples/stickman_scene_gallery.py`, `examples/stickman_talk_demo.py`, `examples/stickman_scene_sampler.py` (20s, 4 beats: desk typing, kitchen/living, smooth umbrella street, lip-sync close-up).
- FR-6 `new_film.py stickman <folder> [demo|balloon|wallet|talk|gallery|sampler]`.
- FR-7 Docs: `references/stickman-scene-catalog.md`, update `style-stickman.md`, `SKILL.md`, `AGENTS.md`, `voiceover-and-sound.md`; mirror + zips rebuilt; 3D excluded.
- FR-8 `self_check.py` checks scene library, actions, umbrella open_u, walk_multi, lipsync on synthetic WAV.
- FR-9 20s sample rendered with voice segment from existing `work-prabhupada-2min/voice.mp3`, GIF preview + QC sheet.

## 5. Quality bar
Two stills QA rounds for sample; feet on ground, faces clear, no clipped text, valid beds/surfaces only. Audio measured not heard.

## 6. Risks
Amplitude lipsync not phoneme-accurate; sample uses existing voice clip; scene library additive; sync_bundle stays unchanged excluding 3D.

## 7. Verification
`doctor.py`, `self_check.py`, `sync_bundle.py --check`, storyboard/stills for gallery/talk/sampler, full 20s render, unzip layout check.
