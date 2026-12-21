# 3D Astrology pack (pro look)

Professional 3D cosmic look for the VedaAstro channel, inside the same Node/three.js kit. Existing 2D astrology style and cartoon cutout style stay unchanged.

## Look

- Palettes rotate per beat: `ASTRO.cosmic` (indigo/violet/cyan), `ASTRO.vedic_gold` (maroon/saffron/gold), `ASTRO.midnight` (navy/silver).
- Sets: `buildCosmos(w, { palette })` (starfield + nebula), `buildTempleNight(w, { palette })` (pillars, arch, diya pools), `buildJyotishDesk(w, { palette })` (table, parchment, hanging lamp).
- Props: `makeZodiacWheel3D({ palette, radius })` (12 rashi sectors, Roman names), `makeKundli3D({ palette, size })` (North Indian diamond chart), `makePlanet(name, { radius })` (Navagraha colours, Shani ring), `makeOrbitSystem({ palette, radius, names })`, `makeYantra`, `makeDiya`, `makeScroll({ text })`, `makeConstellation(points)`.
- Labels: `makeLabel` / `makeScroll`, Roman Hinglish only. No Devanagari in authored text.
- Camera: slow orbit/push, strong bloom via night grade, no whip.

## Channel rules

- Short Roman Hinglish on-screen labels (`AAJ KA RASHIFAL`, `SHUBH ANK: 1, 8, 9`). Keep hero text above bottom Shorts UI zone.
- Disclaimer: traditional-jyotish guidance for information/entertainment, not guaranteed prediction or financial/medical advice. Finale slide line: `PARAMPARIK MARGDARSHAN — MANORANJAN KE LIYE`. Description carries full disclaimer.
- Never draw deities, prophets, or holy figures. Planets, zodiac emblems, kundli, yantra, diyas, scrolls, books, places only.
- 1080x1920@30 only, local Node render. Wordless 10 s sample: `videos/sample-astro-10s/`.

## Commands

```bash
python3 scripts/new_film.py 3d-astrology work-astro
cd 3d-cutout-shorts
node tools/render.mjs ../work-astro --board
node tools/render.mjs ../work-astro --video
```

Voice/timing: save the Hindi audio as `voice.mp3`, run `scripts/align.py voice.mp3 script.txt --out timing.json`, then `scripts/timing_to_words.py timing.json <video-folder>` (Bengali/Hinglish/Hindi/English weights).
