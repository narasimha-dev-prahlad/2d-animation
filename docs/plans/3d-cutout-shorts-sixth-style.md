---
title: 3D Cutout Shorts sixth style — plan
status: done
date: 2026-12-21
project: 2d-animation
spec: docs/plans/3d-cutout-shorts-sixth-style-prd.md
---

# Plan

1. Vendor zip → `3d-cutout-shorts/`, gitignore install/render outputs. Verify: `du`, `.gitignore` contents.
2. Docs: `SKILL.md` row 6 + counts, `README.md`, `AGENTS.md`, `references/style-3d-cutout.md`, `references/credits.md`. Verify: grep five/six counts.
3. Scaffold: `scripts/new_film.py` gains `3d` branch copying example scene files. Verify: scaffold to `/tmp/opencode/test3d`, files exist.
4. Bridge: `scripts/timing_to_words.py` timing.json → words.json/words.js reusing `techcm.timing.weight`. Verify: synthetic + real `work-mesha-2027/timing.json` conversion, monotonic times, word count matches sentence tokens.
5. Sample: `npm install && npm run setup` in kit, render `--video --from 0 --to 15.2`, inspect stills/board sheet. Verify: mp4 exists, probe duration/resolution/fps with ffmpeg-static.
6. Sync + checks: run `scripts/sync_bundle.py`, `.venv/bin/python scripts/self_check.py`. Verify exit 0.

Status: done 2026-12-21.
