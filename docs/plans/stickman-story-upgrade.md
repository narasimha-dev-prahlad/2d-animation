---
title: "Stickman Story Upgrade Plan"
status: done
date: 2026-12-21
project: 2d-animation
spec: docs/plans/stickman-story-upgrade-prd.md
---

# Stickman Story Upgrade — Implementation Plan

## Scope
- `scripts/techcm/stick.py` (additive), `examples/stickman_demo.py`, `examples/stickman_balloon_demo.py`, `examples/stickman_wallet_demo.py`
- `scripts/new_film.py`, `scripts/self_check.py`, `scripts/sync_bundle.py` (only if needed for new examples dir copy — examples already copied)
- `references/style-stickman.md`, `SKILL.md`, `AGENTS.md`, `README.md`, `references/motion-craft.md`, `references/engine.md`
- `2d-animation-gemini-folder/` via `sync_bundle.py`; `2d-animation.zip`, `2d-animation-gemini.zip`, `2d-animation-gemini-lite.zip`

## Steps
1. Engine: portrait defaults, golden dark, soft wet smears, face-clear HANDS, mood_at/step_cues, umbrella/balloon/wallet props. Verify: self_check + portrait stills.
2. Stories: 3x 60s native-portrait wordless films, 12 scenes each. Verify: storyboard + stills per story.
3. Wiring: new_film story arg; self_check stickman checks. Verify: scaffold smoke test.
4. Docs + AGENTS recipe + README/SKILL fixes. Verify: grep stale claims.
5. Sync bundle, rebuild zips, demo full render, final checks. Verify: doctor/self_check/sync --check exit 0, unzip -l root layout.

## Acceptance
- [x] All FR-1..8 in PRD
- [x] Existing callers unchanged: `work-prabhupada`, `work-usa-payrolls-inflation` still import/render one frame
- [x] No unrelated files changed
