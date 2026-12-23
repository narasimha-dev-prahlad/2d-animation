---
title: "Mesha 2027 Facebook 3D Version Plan"
status: done
date: 2026-12-22
project: 2d-animation
spec: docs/plans/mesha-2027-facebook-3d-prd.md
---

# Mesha 2027 Facebook 3D Version — Plan

## Acceptance criteria
1. `work-mesha-2027-fb3d/scene.js` renders 24 shots, 1874 frames, 1080x1920@30, no gaps.
2. Board + stills QA rounds show no clipped/overlapping labels, hero props visible, 3D look.
3. `work-mesha-2027-fb3d/final.mp4`: 62.47 s, H.264 High 1080x1920@30, AAC 48 kHz stereo 192k, -14 LUFS audio copied from vertical final.
4. Zero Devanagari in `scene.js`; only `work-mesha-2027-fb3d/` + plan docs created.

## Steps
1. Copy timing.json/script.txt; run `scripts/timing_to_words.py`.
2. Write `scene.js`: B boundaries, 24 shots, sets cosmos/temple/desk, props wheel/kundli/orbit/planets/yantra/diya/scroll, local helpers meters/tiles/month grid/book/warning/eclipse/rising bars.
3. `node tools/render.mjs ../work-mesha-2027-fb3d --board`; inspect board.jpg; fix.
4. `--stills` at 24 mid-times; inspect stills_sheet.jpg; fix; round 2.
5. `--video` silent render; mux audio copy from `work-mesha-2027-vertical/final.mp4` with `-c copy -shortest -movflags +faststart`.
6. Verify with ffmpeg (duration, streams, ebur128), inspect frames; report.

## Outcome
Rendered on Intel Vulkan (3 workers, blur standard, 272 s, 1874 frames) after the RTX 4050 Vulkan device dropped out mid-run; muxed approved AAC copy from `work-mesha-2027-vertical/final.mp4`. `final.mp4`: 62.46 s, 1080x1920 H.264 High 30 fps, AAC 48 kHz stereo 192k, -14.0 LUFS. QA rounds: board + 24 stills + review wave fixes (s23 bar heights, finale two-line disclaimer, s20 scroll/diya overlap, SHADI YOG wording). Cover `cover.jpg` from 1.2 s.

## Shots (24)
1 wheel intro cosmic · 2 temple date scroll · 3 cosmos 4 meters · 4 orbit Shani midnight · 5 temple kundli Shani · 6 Sadesati meters · 7 temple timeline scrolls · 8 orbit Rahu · 9 temple kundli Rahu · 10 growth meters · 11 temple kundli Guru · 12 desk date scroll · 13 cosmos 4 tiles · 14 golden meters · 15 eclipse Surya · 16 warning sign · 17 moon row + sleep meters · 18 month grid · 19 grid + meters · 20 diya trio · 21 book + scroll · 22 wheel finale cosmic · 23 rising bars · 24 finale wheel + subscribe.

## Risks
- 3D label vs prop overlap: stills check; adjust y.
- Render time: measure partial render.
