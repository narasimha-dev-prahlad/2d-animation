---
title: "AGENTS.md language gate and channel registry"
status: done
date: 2026-12-21
project: 2d-animation
spec: docs/plans/agents-language-channels-update.md
---

# PRD — AGENTS.md language gate and channel registry

## 1. Status

Owner: project agent. Status: done. Date: 2026-12-21. Revision log addition: 2026-12-21 implemented in root AGENTS.md; wave-2 defects (grep escaping, Bengali wording, shaping qualifier) fixed before sign-off. Plan: `docs/plans/agents-language-channels-update.md`. Revision log: 2026-12-21 created from approved planning turn plus wave-1 subagent evidence.

## 2. Problem and intent

The user (in Bengali, translated) requires: the agent must ask video language and audio language; normally both are the same language; if Hinglish is chosen, text is written in English letters with Hindi pronunciation and the voice is fully Hindi; normal Hindi (Devanagari) must never be written; English is always American English; there are two channels now — Astrology in Hinglish and US Business & Finance. Evidence: current rule at `AGENTS.md:37` only says support languages "seamlessly", with no gate, no default, no American English, no channels. Conflicting instructions exist at `SKILL.md:55`, `references/script-playbook.md:23,98`, `references/style-astrology.md:20`.

## 3. Users and jobs

The channel owner commissions films. An agent generating a film must know, before scripting, which language the on-screen/script text uses and which language/pronunciation the voice uses, and which channel defaults apply.

## 4. Goals, success metrics, non-goals, anti-goals

Goals: (1) no film is scripted before video/audio language is asked or known; (2) Hinglish and American English are defined once in `AGENTS.md`; (3) new authored film text contains zero Devanagari. Metrics: `grep -P '[\x{0900}-\x{097F}]'` over a new film's authored files returns no hits; British-spelling grep returns no hits on English-channel text. Non-goals: rewriting `SKILL.md`/`references/`, changing engine code, rewriting existing `work-*/` films. Anti-goal: a second parallel script copy for TTS pronunciation.

## 5. Appetite and constraints

Single root `AGENTS.md` edit. Preserve pre-existing uncommitted astrology changes in the working tree. `scripts/sync_bundle.py:12-13` does not mirror `AGENTS.md`, so no sync run. Engine capability (Devanagari weights `scripts/techcm/timing.py:41-42`, Rashi `hi` strings) stays untouched.

## 6. Functional requirements

- FR-1 Language gate: before scripting, if video or audio language is unspecified, the agent asks both. Verified by text in `AGENTS.md`.
- FR-2 Default: audio language equals video language, except Hinglish (Hindi voice). Verified by text.
- FR-3 Hinglish definition: Roman-script Hindi, English technical words retained and spoken by the Hindi voice, per `references/script-playbook.md:19`. Verified by text.
- FR-4 American English: all authored English uses US spelling and US conventions; English films use Month Day, Year dates. Verified by text plus grep checklist.
- FR-5 Never Devanagari in authored film text (voiceover copy, `script.txt`, on-screen labels, thumbnail, SRT, chapters) for new films. Verified by grep command in `AGENTS.md`.
- FR-6 Single text source: one authored text feeds TTS, timing, labels, SRT, thumbnail. Verified by text.
- FR-7 Precedence: these rules override `SKILL.md`/`references/` on language conflict. Verified by text.
- FR-8 Channel registry: Astrology = Hinglish/Hindi voice, `vibrant_astro` finish; US Business & Finance = American English script and voice, visual style per film. Verified by text.
- FR-9 Legacy exception: pre-existing `work-*/`, `examples/`, engine dictionaries exempt and not rewritten. Verified by text.

## 7. Quality bar

Docs only. Bar: every FR observable in `AGENTS.md`; `.venv/bin/python scripts/self_check.py` still passes (engine untouched); grep checks documented with exact commands.

## 8. Surfaces and flows

Pre-production question flow (ask → confirm channel default → script → TTS → align → render → SRT). No UI surface.

## 9. Data and contracts

None changed. Existing contract kept: `script.txt` → `scripts/align.py` → `timing.json` (`SKILL.md:67`); Roman text uses the vowel-group branch at `scripts/techcm/timing.py:47`, so no code change is needed.

## 10. Integrations and dependencies

TTS voice choice is external (ElevenLabs or similar). Fallback: none in repo; rule states the voice must match the audio language before generation.

## 11. Scope (ambition pass)

Must: FR-1 to FR-9 in `AGENTS.md`. Should: none. Could: sync conflicting `SKILL.md`/`references/` lines — deferred, precedence clause covers it; rejected for this change because user asked for `AGENTS.md`. Won't: scrub engine Devanagari data (`astro.py` `hi` strings) — legacy capability, not authored film text; bring back only if user asks for engine cleanup. Won't: pin one visual style for US Business & Finance — existing US film rotates four styles (`work-usa-payrolls-inflation/film.py:149-161`).

## 12. Risks, alternatives

Risk: Hinglish could mean English sentences with Hindi accent; default taken = Roman Hindi + English terms per `references/script-playbook.md:19`, matching "voice fully Hindi". Risk: `references/style-astrology.md:21` `hi` dictionary used for SRT — ruled legacy engine data, not authored film text. Alternative rejected: edit `SKILL.md`+references instead of `AGENTS.md` — user named `AGENTS.md`, and `AGENTS.md` is the chain every agent reads first.

## 13. Verification and traceability

FR-1..FR-9 → `AGENTS.md` Languages section → wave-2 reviewer diff audit. FR-5 → Devanagari grep over `AGENTS.md` new section itself is exempt (it names the range); run grep on sample new-work files. Engine regression → `scripts/self_check.py`.

## 14. Rollout

Docs change, no migration. Rollback: `git checkout AGENTS.md` restores prior text (working-tree astrology changes preserved separately by git).

## 15. Open questions (decided defaults)

Bengali: remains supported on request, unchanged script rules. Pure Hindi: remains an option, Roman-script authored text, Hindi voice. US dates: Month Day, Year for English-language films. Astrology palette: per film, default `cosmic` (`examples/astrology_demo.py:14`).

## 16. Implementation contract

Edit only root `AGENTS.md`: replace the Narration Languages bullet, add Languages/Channels/Voice section with gate, default, Hinglish, American English, never-Devanagari scope, single-source, precedence, registry, legacy exception, grep QA; add language-check step to Mandatory QA Workflow. Then run wave-2 review and self_check.
