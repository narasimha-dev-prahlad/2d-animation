---
title: Caption-Illustrated Video Skill Implementation Plan
status: done
date: 2026-12-26
project: 2d-animation
prd: docs/plans/caption-illustrated-video-skill-prd.md
---

# Plan — Caption-Illustrated Video Skill

| Step | Action | Verification |
|---|---|---|
| 1 | Build `scripts/caption_illustrated/asr.py`: WAV extract, faster-whisper (uv fallback), difflib verbatim alignment + dropped tail report, fallback pause align, caption chunker, SRT | Import module; run on reference WAV, verify 185 words and caption chunks |
| 2 | Build `scripts/caption_illustrated/render.py`: cards/equations, frosted caption pill, steady photos, 4 PyCairo animations, spec loader, source SAR cover filter, full frame renderer, proof sheet | `--proof-out` renders proof sheet; full render reproduces reference timeline |
| 3 | Add `scripts/caption_illustrated/cli.py` + `scripts/caption_video.py` | `--help`; full CLI run on reference video; caption-only ASR test |
| 4 | Persist reference assets/spec/caption/credits in `examples/caption-illustrated/` | 8 photos copied, spec JSON valid, credits match Wikimedia API metadata |
| 5 | Write `skills/caption-illustrated-video/SKILL.md` (workflow, animation recipes, pitfalls, spec schema, QA) | Read through vs actual implementation |
| 6 | Update `AGENTS.md`, root `SKILL.md`, `references/credits.md`, and `scripts/sync_bundle.py` (include `skills/`). Add PRD/plan docs | `scripts/sync_bundle.py --check` in sync |
| 7 | Save durable piece to OpenChamber memory | `memory.save` ok; confirm title/body |
| 8 | Final QA: run CLI proof + caption-only auto ASR smoke test; verify existing files untouched | Commands exit 0; inspect frames |
