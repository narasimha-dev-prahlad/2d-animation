---
title: "US Business & Finance Shorts — Trending Topic Slate"
status: draft
date: 2026-12-22
project: 2d-animation
spec: docs/plans/us-finance-shorts-topic-slate.md
---

# PRD — US Business & Finance Shorts: Trending Topic Slate

## 1. Status

Owner: project agent. Status: draft (awaiting user topic pick and voiceover audio). Date: 2026-12-22. Plan: `docs/plans/us-finance-shorts-topic-slate.md`. Revision log: 2026-12-22 created from user request (9:16, American English, trending US topics, user supplies audio), two read-only research/verification subagent waves (11 workers), and the repo recipe read.

## 2. Problem and intent

User (Bengali, translated): make US-related Business & Finance videos on trending topics, 9:16, full American English; research topics from the web, do the full planning, then start building as soon as the user supplies the audio. Evidence: two existing US films already cover the Dec 9 Fed hike, inflation and November payrolls (`work-usa-payrolls-inflation/script.txt:1-18`, `work-fed-bet/script.txt:1-15`), so the slate must avoid duplicates. Channel recipe: `AGENTS.md:77-85`.

## 3. Users and jobs

Channel owner records voiceover from the paste-ready script, supplies an MP3, and expects a finished 1080x1920 Short with delivery assets. Viewer: US audience on YouTube Shorts wanting one clear money story in 60 seconds.

## 4. Goals, success metrics, non-goals, anti-goals

Goals: four verified, non-duplicate trending topics; one paste-ready script per topic at 130-145 American English words; per-film production steps; build starts on audio arrival with no further research.
Metrics: each script 130-145 words; zero Devanagari and zero British spellings in new folders; 1080x1920; 12 scenes; measured -14 LUFS / -1.0 dBTP.
Non-goals: new engine code; 16:9 cuts; auto-upload without request; new voice/TTS setup; editing `work-fed-bet` or `work-usa-payrolls-inflation`.
Anti-goals: unverified number in a script; duplicate of the Fed/inflation/jobs films; presenting forecasts as actuals.

## 5. Appetite and constraints

Four work folders `work-us-<slug>/` copied from the `work-usa-payrolls-inflation/` recipe; no engine edits; no new dependencies. `scripts/new_film.py:12` has no US style, so copy the recipe manually. Video language and audio language both American English (user stated 2026-12-22; language gate `AGENTS.md:54-65`). Audio supplied by user (ElevenLabs Mike voice web export, `AGENTS.md:83`). No real-person likeness (`AGENTS.md:82`).

## 6. Functional requirements

- FR-1 Slate: four ranked topics with verified facts, hooks and scripts (AI selloff, housing affordability, Bitcoin crash, holiday spending/credit). Verify: fact URLs in §9; no overlap with existing scripts.
- FR-2 Scripts: each 130-145 spoken words, American English, digits as spoken words, no Devanagari, no British spelling. Verify: word count command plus greps `AGENTS.md:117-120`.
- FR-3 Format: `Film(preset="shorts", finish="golden_hour")`, 1080x1920, ~60 s, 12 scenes, style/slide change every 4-7 s rotating board/stickman/empire/water, portrait rules `AGENTS.md:79-82`. Verify: stills, render, ffprobe.
- FR-4 Audio handoff: on MP3 arrival copy to `voice.mp3` (keep original export filename), run `.venv/bin/python scripts/align.py voice.mp3 script.txt --out timing.json`. Verify: timing.json exists, duration about 55-62 s.
- FR-5 Timing: every scene boundary and mark pinned to `timing.json` (`T[i].start`, `T.at(...)`); no word-count timing. Verify: film.py uses T only.
- FR-6 QA: storyboard/stills then inspect `sheet.png`; render `all --out final.mp4` then inspect `qc_sheet.jpg`; report loudness as measured, not heard. Verify: files plus inspection note.
- FR-7 Delivery per film: `captions.srt`, `chapters.txt`, `thumbnail.jpg`, title <=100 chars, description with hook, bullets, chapters, dated educational disclaimer, sources, hashtags. Verify: files present.
- FR-8 Upload only on request: copy `final.mp4` to YouTube MCP base `data/youtube/`; account `default`; `category_id: "27"`, `default_language: "en"`, `made_for_kids: false`, `notify_subscribers: true`, `privacy: "private"` plus `publish_at` UTC `Z` when scheduling. Verify: read-back.

## 7. Quality bar

1080x1920 H.264 youtube profile, -14 LUFS / -1.0 dBTP two-pass, 130-145 spoken words, about 60 s, no text clipping at 1080 width, stickman feet above ~0.85H, board zooms 1.15-1.5 with visible width above card width, empire map labeled `SCHEMATIC MAP — NOT TO SCALE`, no real-person likeness, no Devanagari, American spelling.

## 8. Surfaces and flows

Topic pick -> script (delivered in plan) -> user records or generates MP3 with Mike -> agent copies to `voice.mp3` -> align -> write `film.py` -> storyboard/stills QA -> render -> qc inspection -> srt/chapters/thumb -> optional upload. No UI.

## 9. Data and contracts

Timing JSON: `{"duration", "sentences":[{i,text,start,end,pause_after}], "silences"}` (`scripts/techcm/timing.py:77-78`). Verified fact sheet (wave-2 verifiers):

- Fed Dec 9 2026: +25bp to 4.00-4.25%, 12-0; chair Kevin Warsh; SEP median 2027 4.6% (two more hikes implied), 2028 4.1%. https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm ; https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20261209.htm
- Nov CPI (Dec 10): -0.1% m/m, +3.7% y/y, core +2.9% y/y. https://www.bls.gov/news.release/cpi.nr0.htm ; Oct PCE +3.8% y/y, core +3.3%. https://www.bea.gov/news/2026/personal-income-and-outlays-october-2026 ; Nov PCE and Q3 GDP third estimate due Dec 23 2026. https://www.bea.gov/news/schedule
- Nov jobs (Dec 4): payrolls -6,000, unemployment 4.0%, revisions -78,000, labor force -178,000. https://www.bls.gov/news.release/empsit.nr0.htm
- AI: Oct 6 record closes S&P 500 7,818.93, Nasdaq 27,599.79; Nov 20 S&P 500 6,910.39 (-11.6%), Nasdaq 22,617.73 (-18.1%); Nov worst since 2008 (S&P -3.11%). https://www.fool.com/coverage/stock-market-today/2026/11/30/stock-market-today-nov-30-ai-stocks-rebound-but-s-and-p-500-and-nasdaq-post-worst-november-since-2008/ ; Nvidia record close $239.24, Nov 20 close $125.53 (about -14%), Dec 21 close $141.44; Huang resigned Nov 12, reinstated Nov 23 citing "input from senior levels of the United States government", $1 salary. https://nvidianews.nvidia.com/news/nvidia-announces-ceo-transition ; https://nvidianews.nvidia.com/news/nvidia-board-reinstates-jensen-huang-as-president-ceo-and-board-director ; FactSet Mag 7 Q3 EPS +27.0% vs other 493 +32.6%. https://insight.factset.com/mag-7-reported-lower-earnings-growth-than-other-493-sp-500-companies-for-q3 ; Big Four 2026 capex estimates $725-745B. https://www.tomshardware.com/tech-industry/big-tech/big-techs-ai-spending-plans-reach-725-billion (estimate, Microsoft/Alphabet/Amazon/Meta).
- Housing: 30-year fixed 7.15% week of Dec 17 (prior 7.23%, year ago 6.21%). https://www.freddiemac.com/pmms ; NAR Nov existing sales 3.49M SAAR, -6.2% m/m, -14.7% y/y, lowest since July 2010, median $409,400 (-0.1% y/y). https://www.nar.realtor/newsroom/existing-home-sales-decreased-6-2-percent-in-november
- Bitcoin: Dec 22 about $44,678; Dec 16 low $42,450; 2026 high $97,860 (Jan 14); 2026 spot ETF net outflows $7.55B, Nov $6.2B. https://finance.yahoo.com/quote/BTC-USD/history/ ; https://bitcoinmagazine.com/markets/bitcoin-price-rebounds-to-45800-from ; https://cryptobriefing.com/spot-bitcoin-etfs-net-outflows-2026/
- Consumer: NRF forecast $1.013T, +4.2% (Oct 15); record 219.7M shoppers Thanksgiving-Cyber Monday. https://nrf.com/media-center/press-releases/nrf-forecasts-2026-holiday-sales-growth-as-consumers-remain-resilient ; https://nrf.com/media-center/press-releases/record-219-7-million-consumers-shop-over-thanksgiving-holiday-weekend ; NY Fed Q3 household debt $19.105T, card $1.285T, 12.90% of card balances 90+ days delinquent (Q3 2025: 12.41%). https://www.newyorkfed.org/newsevents/news/research/2026/20261110 ; Oct saving rate 4.1%. https://www.bea.gov/news/2026/personal-income-and-outlays-october-2026
- Rejected or unused: tariff refunds (stale; SCOTUS ruling Feb 20 2026, https://www.supremecourt.gov/opinions/25pdf/24-1287_new_3135.pdf); forward P/E 17.3x (unverified; published 17.7x Nov 5); NAR affordability index 104.3 (single source, dropped); jobs paradox and 2027 Fed outlook (duplicate existing films).

## 10. Integrations and dependencies

User voice generation (ElevenLabs web export, Mike `cBTYF7NiJbR8Bvmdeuse`; fallback Roger `CwhRBWXzGAHq8TQ4Fs17` only if user accepts) — failure: no audio, build waits. YouTube MCP account `default` — failure: local delivery assets still produced. BEA releases Dec 23 2026 may change PCE/GDP wording — refresh before render.

## 11. Scope (ambition pass)

Must: 4-topic slate, verified fact sheet, 4 scripts, PRD and plan. Should: per-topic hooks/titles, scene rotation per script, metadata drafts. Could: thumbnail prompts, upload description drafts. Won't (this time): 16:9 version; new engine/style code; auto-upload; tariff-refund video; jobs-paradox or 2027-outlook videos (duplicates); dollar/oil wildcards; editing existing films; writing `film.py` before audio arrives.

## 12. Risks, rabbit holes, mitigations; alternatives

- Data goes stale after Dec 23 (PCE/GDP) and Jan 8/13 — scripts avoid Nov PCE and Q3 GDP numbers; re-check Dec 23 releases before render.
- Nvidia SEC/DOJ items are reported probes, not charges — scripts use only verified market and board facts.
- Forecasts versus actuals: NRF is a forecast; capex is an estimate; scripts say "forecasts" and "plan".
- Real-person likeness ban — names only in text and voice; no faces drawn; Fed is a generic stick figure.
- `work-fed-bet` is 1920x1080 and off-recipe (`work-fed-bet/film.py:15`) — not a baseline; do not edit.
- Alternative: one video only — rejected; user said "some videos" and the slate gives choice.
- Alternative: add a US style to `new_film.py` — rejected; copy the recipe folder, zero code change.

## 13. Verification and traceability

| FR | Files or symbols | Check |
|---|---|---|
| FR-1 | PRD §9, plan slate | fact URLs present; scripts differ from existing |
| FR-2 | `work-us-*/script.txt` | word count 130-145; Devanagari and British greps |
| FR-3 | `work-us-*/film.py` | `Film(preset="shorts")`; ffprobe 1080x1920; 12 scenes |
| FR-4 | `voice.mp3`, `timing.json` | align.py run; duration check |
| FR-5 | `film.py` | T references only |
| FR-6 | `sheet.png`, `qc_sheet.jpg` | visual inspection |
| FR-7 | `captions.srt`, `chapters.txt`, `thumbnail.jpg` | files exist; title <=100 chars |
| FR-8 | YouTube MCP | read-back on upload |

## 14. Rollout

On audio: create `work-us-<slug>/` from recipe -> write `script.txt` -> copy `voice.mp3` -> align -> `film.py` -> storyboard/stills -> render -> qc -> srt/chapters/thumb -> optional upload. Rollback: delete the work folder; no shared files touched.

## 15. Open questions

- Which topic first? Default: AI selloff first; housing, Bitcoin, holiday credit on request.
- Voice? Default: Mike via ElevenLabs web export; user supplies the MP3.
- Upload or schedule? Default: no upload until user asks; if asked, private plus `publish_at` 22:30 IST = 17:00Z.
- One video or series? Default: each chosen topic gets its own folder and upload.

## 16. Implementation contract

1. Never touch existing films or engine code.
2. Script text is locked in the plan; any change requires re-verifying facts and word count.
3. Build only on user audio; align before writing `film.py`.
4. 1080x1920, 12 scenes, four-style rotation, portrait rules.
5. Inspect both sheets and run both greps before saying done; report loudness as measured.
