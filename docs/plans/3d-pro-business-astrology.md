---
title: 3D pro packs — plan
status: done
date: 2026-12-21
project: 2d-animation
spec: docs/plans/3d-pro-business-astrology-prd.md
---

# Plan

1. Kit pro modules: themes, ProFigure, business sets/props, astro sets/props; re-export from `kit/index.js`. Verify: `node --check`, stills.
2. Samples: business 10 s and astro 10 s scenes; visual QA stills, fix framing. Verify: `--video` renders.
3. Scaffolds: `new_film.py` adds `3d-business`, `3d-astrology`; existing `3d` unchanged. Verify: scaffold to `/tmp`.
4. Docs: AGENTS.md, SKILL.md, style-3d-cutout.md, new style-3d-business.md and style-3d-astrology.md. Verify: sync_bundle --check.
5. Regression: re-render old glow-cube sample; self_check.py.

Status: done 2026-12-21.
