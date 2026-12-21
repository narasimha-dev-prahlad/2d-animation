---
title: "Plan: AGENTS.md language gate and channel registry"
status: done
date: 2026-12-21
project: 2d-animation
spec: docs/plans/agents-language-channels-update-prd.md
---

# Plan — AGENTS.md language gate and channel registry

PRD: `docs/plans/agents-language-channels-update-prd.md`.

## Steps

1. Preserve dirty tree. Confirm `git status` pre-existing astrology changes stay untouched.
2. Edit root `AGENTS.md` only:
   - Replace Narration Languages bullet (`AGENTS.md:37`) with pointer to new section.
   - Add `## Languages, Channels & Voice` after Video Defaults & Consistency: gate, default rule, Hinglish definition, American English, never-Devanagari scope, single text source, precedence, channel registry table, legacy exception, QA greps.
   - Add language-check step to Mandatory QA Workflow.
3. Verify: `git diff AGENTS.md` audit, `.venv/bin/python scripts/self_check.py`, Devanagari grep returns no hits on new authored sample, British-spelling grep list documented.
4. Wave-2 subagents: diff reviewer, verifier, conflict reviewer, sync verifier.
5. Set PRD and plan frontmatter `status: done`.

## Out of scope

`SKILL.md`, `references/`, engine code, existing `work-*/` films, `scripts/sync_bundle.py` mirroring (does not cover `AGENTS.md`, `scripts/sync_bundle.py:12`).
