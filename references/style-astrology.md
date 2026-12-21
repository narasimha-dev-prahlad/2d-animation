# Style 5 — Astrology (`techcm.astro`)

Cosmic Vedic *Jyotish* and *Rashifal* videos for Indian YouTube & Shorts audiences. Combines a rotating 12-sector Rashi Chakra mandala, deep twinkling cosmos, custom vector icons for all 12 Rashis, North Indian diamond Kundli chart, Navagraha planetary orbits, constellation star-maps, and animated destiny (*bhagya*) meters.

Also mixes cleanly with `techcm.board` (evidence-board Kundli breakdowns), `techcm.water` (deep mystical ocean/Jal tattva scenes), `techcm.stick` (daily life storytelling), and `techcm.empire` (historical transit maps).

## Palettes (`az.set_palette(name)`)

| Palette | Best for | Mood |
|---|---|---|
| `cosmic` *(default)* | Daily/Weekly Rashifal, YouTube & Shorts | Royal indigo/violet sky, gold rings, cyan starlight, vibrant sign accents |
| `vedic_gold` | Gochar, festivals, temple-style astrology | Deep maroon-saffron night, bright gold, vermilion accents |
| `midnight` | Calm midnight readings, Shani/Rahu/Ketu explainers | Obsidian-navy sky, silver-blue, pale gold |

Use `finish="vibrant_astro"` on `Film(...)` for YouTube punch, or `finish="astro"` for softer grain/bloom.

## On-screen text & language (India / Hindi target)

- Default on-screen labels to **Hinglish** (Roman-script Hindi pronunciation, e.g. `AAJ KA RASHIFAL`, `MESHA RASHI | ARIES`, `SHUBH ANK: 1, 8, 9`, `SHUBH DIN: MANGALWAR`). This renders sharply in Cairo with zero shaping issues.
- Voiceover scripts can be written in **Hindi (Devanagari)** or **Hinglish** for TTS, and aligned with `scripts/align.py` (Devanagari akshara weighting is built in).
- Every Rashi dictionary also stores `hi` (Devanagari, e.g. `"मेष"`) for scripts, SRT captions, and `core.text_shaped()` when `gi`/Pango is installed (`Noto Sans Devanagari` / `Noto Serif Devanagari`).

## All 12 Rashis (`az.RASHIS`, `az.get_rashi(key)`)

`get_rashi()` accepts 1–12 number, Hinglish slug/alias (`"mesha"`, `"mesh"`, `"singh"`, `"meen"`), English name (`"aries"`..`"pisces"`), or Devanagari (`"मेष"`..`"मीन"`).

| # | Slug | Hinglish | English | Emblem | Graha | Tattva |
|---|---|---|---|---|---|---|
| 1 | `mesha` | Mesha | Aries | Charging Ram (Bheda) | Mangal | Agni |
| 2 | `vrishabha` | Vrishabha | Taurus | Bull head & horns | Shukra | Prithvi |
| 3 | `mithuna` | Mithuna | Gemini | Twin pillars & stars | Budha | Vayu |
| 4 | `karka` | Karka | Cancer | Crab with pincers | Chandra | Jal |
| 5 | `simha` | Simha | Leo | Lion with radiant mane | Surya | Agni |
| 6 | `kanya` | Kanya | Virgo | Golden wheat sheaf | Budha | Prithvi |
| 7 | `tula` | Tula | Libra | Balanced brass scales | Shukra | Vayu |
| 8 | `vrishchika` | Vrishchika | Scorpio | Arched scorpion | Mangal | Jal |
| 9 | `dhanu` | Dhanu | Sagittarius | Drawn bow & arrow | Guru | Agni |
| 10 | `makara` | Makara | Capricorn | Sea-goat (Makara) | Shani | Prithvi |
| 11 | `kumbha` | Kumbha | Aquarius | Pouring Kalash pitcher | Shani | Vayu |
| 12 | `meena` | Meena | Pisces | Twin swimming fish | Guru | Jal |

All human-named signs use respectful classical symbolic iconography (no deity depictions).

## Engine API cheat-sheet

```python
from techcm import *
from techcm import astro as az

az.set_palette("cosmic")  # cosmic | vedic_gold | midnight

# Backgrounds
az.cosmos(ctx, t, pal=None, stars=160, nebula=True, seed=7, shooting=True)
az.yantra_bg(ctx, cx, cy, r, t, a=0.14, color=None, rot_speed=-0.035)

# Core visuals
az.zodiac_wheel(ctx, cx, cy, r, t, active="mesha", rot_speed=0.04, u=1.0, show_labels=True, show_icons=True)
az.rashi_icon(ctx, cx, cy, r, "meena", t=t, u=1.0, glow=True)
az.orbit_system(ctx, cx, cy, r, t, highlight="guru", u=1.0, show_labels=True)
az.constellation(ctx, cx, cy, r, t, rashi="mesha", u=1.0)
az.kundli(ctx, cx, cy, size, lagna="mesha", planets={1: ["Su", "Gu"], 7: ["Sa"]}, u=1.0, highlight_houses=[1, 5, 9], title="LAGNA KUNDLI")

# Overlays & cards (auto-responsive for 16:9 yt1080 and 9:16 shorts)
az.transit_banner(ctx, "AAJ KA RASHIFAL", "12 RASHIYON KA BHAGYA", u=u)
az.rashi_card(ctx, "mesha", t, u=u, sub="Aaj urja aur aatmavishwas uchch rahega.")
az.bhagya_meter(ctx, x, y, w, "CAREER & VYAPAR", 88, t, u=u)
az.planet_badge(ctx, cx, cy, r, "shani", t, u=u)
```

## Sound design

- Beds: `film.bed("cosmic", 0, dur, 0.45)` + subtle `film.bed("tanpura", 0, dur, 0.25)`
- Reveal SFX: `film.cue(t, "chime", freq=660, gain=0.45)` and `film.cue(t - 0.1, "whoosh", dur=0.5)`

## Safety & care

- Frame astrology as traditional cultural guidance/entertainment, never as guaranteed medical, legal, or financial advice.
- Never draw deities or holy figures as characters; use yantras, planets, constellations, lamps, and classical zodiac emblems.
