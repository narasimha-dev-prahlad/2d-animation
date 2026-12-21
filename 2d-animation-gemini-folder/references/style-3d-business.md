# 3D Business & Finance pack (pro look)

Professional 3D motion-graphics look for the US Business & Finance channel, inside the same Node/three.js kit. Not photoreal; no Blender. Existing cartoon cutout style stays unchanged.

## Look

- Dark navy/charcoal sets: `buildStudio` (anchor desk + LED bars), `buildBoardroom` (table + skyline window), `buildCityFinance` (bank columns + night skyline).
- Data props: `makeCandleChart(data)`, `makeBarChart(values)`, `makeLineChart3D(values)`, `makeTickerTape(text)`, `makeGlobe` (wireframe), `makeCoinStack`, `makeVault`, `makeBadge`, `makeLabel`, `makeChartPanel` (glass grid panel), `makeLaptop`, `makeMic`.
- Presenter: `new ProFigure(cfg, { pose, expr })` with adult proportions, tailored suit with sleeves/lapels/cuffs, clean face and side-part hair, calm sway. Poses: `stand`, `point`, `present`, `think`, `hold`, `walk`. Expressions: `neutral`, `serious`, `smile`.
- Palette tokens: `BIZ` (navy, slate, panel, edge, white, muted, accent amber, green, red, blue, gold).
- Camera: slow dolly / push, no hop, no whip. Grade: `World` interior for studio/boardroom, night for city.

## Channel rules

- American English on-screen text and voice. Digits on screen, words in voice. No financial advice claims; description carries dated educational disclaimer and verified sources.
- No real person likeness, no bank or company logos; generic presenter and facade only.
- 1080x1920@30 only, local Node render. Wordless 10 s sample: `videos/sample-business-10s/`.

## Commands

```bash
python3 scripts/new_film.py 3d-business work-biz
cd 3d-cutout-shorts
node tools/render.mjs ../work-biz --board
node tools/render.mjs ../work-biz --video
```

Use the same voice/timing flow as other 3D films (`align.py` + `scripts/timing_to_words.py`, or kit `tools/words.mjs` for Roman English).
