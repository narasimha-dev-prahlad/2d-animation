---
title: Caption-Illustrated Video Skill & Reusable Pipeline PRD
status: done
date: 2026-12-26
project: 2d-animation
spec: docs/plans/caption-illustrated-video-skill.md
---

# PRD — Caption-Illustrated Video Skill

## Problem

The 105 s Dharma-talk video (`Relayvsr 20261226 093611 X2 1080X1920.mp4`) was captioned and illustrated ad hoc with scripts in `/tmp`. Future requests must redo this reliably from any user-supplied video, with or without caption text, without repeating known mistakes (proportional-only timing drift, jittery `zoompan` photos, stretched SAR, accidental head overlap, non-modest or NC-licenced photos).

## Goal

Project-level skill + reusable engine that turns any user video into a polished 9:16 captioned/illustrated MP4, preserving source files, with documented scene-animation recipes and reference assets.

## Users / triggers

- User supplies a video + optional caption script → burn accurate captions (optional illustrations).
- User supplies a video only → auto-transcribe via ASR and burn word-timed captions.
- User asks for explanatory visuals / 2D animations / key-point cards timed to speech.

## Requirements

1. Word-level timings via faster-whisper (medium, CPU int8, uv-managed), verbatim alignment of supplied caption text with diacritics, ASR-only mode when no caption text is given.
2. Captions: Noto Sans Bold black text on soft translucent white rounded pill, bottom above Shorts UI zone (165 px), max 2 lines, always composited on top.
3. Output: 1080x1920, 30 fps, SAR 1:1, H.264 High 4.2, BT.709, CRF 18, +faststart; loudnorm -16 LUFS / TP -1.5 dBTP / LRA 11.
4. Anamorphic SAR correction (1080x1080 SAR 45:73 → scale 1184x1920, center crop 1080x1920).
5. Illustrated layer via JSON spec: steady photo cutaways (cover/framed, 0.28 s crossfade, 1.6–3.2 s), original PyCairo 2D animations, key-point cards in lower chest zone (y=1270).
6. Respectful content policy for spiritual talks: no women, no bare skin, no deity/prophet figures, no real-person likeness; commercial-safe Wikimedia Commons/Openverse licences (CC0/CC BY/CC BY-SA only) with credits.
7. Documentation: project-level SKILL.md with animation recipes, AGENTS.md update, memory save, reference example assets/spec/caption under `examples/caption-illustrated/`.
8. QA: proof sheet before render, 16-frame QC sheet after, loudness measurement, dropped-token reporting.

## Non-goals

- Editing/overwriting the original video or older outputs.
- Auto-selecting imagery or auto-designing the spec (agent authors the spec per video).
- General aspect ratios beyond 1080x1920 cover-crop.
- Talking-head re-edit, voice cloning, or TTS.

## Success criteria

- CLI runs end-to-end on the reference video with supplied caption text and reproduces the reference illustrated timeline.
- CLI runs caption-only auto-ASR without `--caption-file` and produces valid word-timed chunks + SRT.
- Skill + AGENTS + memory + examples committed to repo and sync_bundle passes.
