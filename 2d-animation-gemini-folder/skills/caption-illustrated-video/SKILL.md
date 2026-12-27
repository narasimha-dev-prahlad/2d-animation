---
name: caption-illustrated-video
description: Turn any user-supplied talk/lecture video into a polished 9:16 captioned Short — accurate word-timed burned captions (from supplied text or auto-ASR), frosted white caption pills, rock-steady photo cutaways, original PyCairo 2D explainer animations, and key-point equation cards. Covers the v2 Dharma-talk reference (105s, 1080x1920, 8 photos + 4 animations + 10 cards + 35 caption chunks).
---

# Caption-Illustrated Video (`caption-illustrated-video`)

Project-level skill for taking a **user-supplied video** and returning a new captioned/illustrated MP4. Works with **or without** user caption text. Source files and earlier versions are never modified or overwritten.

- Engine: `scripts/caption_illustrated/` (`asr.py`, `render.py`, `cli.py`) + CLI `scripts/caption_video.py`.
- Reference build: `examples/caption-illustrated/` (`spec.json`, `caption.txt`, `assets/`, `credits.md`).
- Output reference: `Relayvsr 20261226 093611 X2 1080X1920 captioned illustrated 2.mp4` (64.0 MB, 1080x1920, 30 fps, 1:45.10, -16.9 LUFS, TP -1.4 dBFS).

## When to use

- User sends a video and says "add captions", "burn captions", "put caption on top", "make it illustrated / show photos / animate the scene", with or without a caption transcript.
- User sends a video and a caption script: use `--caption-file` so the exact wording (including IAST diacritics like `sādhana`, `śuddha`, `jīva`, `Bhāgavatam`) is preserved and aligned word-by-word.
- User sends a video with no caption script: omit `--caption-file`; ASR builds the caption text and exact word timings automatically.
- Illustrated mode (`--spec`): photos, 2D animations, and key-point cards timed to the spoken beats. Without `--spec`, the same command produces a caption-only video.

## Quick commands

```bash
# Caption-only, from user-supplied caption text (exact wording + diacritics)
.venv/bin/python scripts/caption_video.py \
  --video "input.mp4" \
  --caption-file script.txt \
  --lang en \
  --out "input captioned.mp4"

# Caption-only, NO caption text supplied -> auto-transcribe English
.venv/bin/python scripts/caption_video.py --video "input.mp4" --lang en --out "input captioned.mp4"

# Illustrated reference (photos + 2D animations + key-point cards), exact build of the Dharma talk
.venv/bin/python scripts/caption_video.py \
  --video "Relayvsr 20261226 093611 X2 1080X1920.mp4" \
  --caption-file examples/caption-illustrated/caption.txt \
  --spec examples/caption-illustrated/spec.json \
  --lang en \
  --out "Relayvsr 20261226 093611 X2 1080X1920 captioned illustrated 2.mp4"

# Proof sheet only (fast visual check of every photo/anim/card before full render)
.venv/bin/python scripts/caption_video.py \
  --video "input.mp4" --caption-file script.txt \
  --spec examples/caption-illustrated/spec.json \
  --proof-out /tmp/opencode/proof_sheet.png
```

CLI flags: `--video`, `--out`, `--caption-file`, `--spec`, `--lang` (`en`, etc.), `--model` (default `Systran/faster-whisper-medium`), `--font`, `--proof-out`, `--proof-at`, `--srt-out`, `--keep-temp`. Run with `.venv/bin/python` (has `numpy`, `cairo`, `PIL`, `imageio_ffmpeg`).

## Pipeline

### 1. Inspect source (never edit source)

Probe streams: check coded size, SAR/DAR, duration, audio. **Anamorphic SAR is common** — e.g. `1080x1080 [SAR 45:73 DAR 45:73]` is really a squished portrait frame. `source_filter()` corrects this by cover-scaling in display aspect then center-cropping to `1080x1920` with `setsar=1`. For the reference case: `1080x1080 SAR 45:73` → scale `1184x1920` → crop center `1080x1920`. Never leave capture squished or vertically stretched.

### 2. Word-level timing (`asr.py`)

1. Extract mono 16 kHz WAV with `imageio_ffmpeg`'s ffmpeg.
2. Transcribe with `faster-whisper`: default `Systran/faster-whisper-medium` (fallback `small.en`, `base`). In `.venv` faster-whisper may be absent → script runs it through `uv run --with faster-whisper python <helper>`.
   - Host gotchas baked into `asr.py`:
     - Passing a file path to `transcribe()` fails in modern `av` (`metadata_errors` TypeError); the helper reads WAV with stdlib `wave` + `numpy` and passes a float32 array.
     - CUDA fails here (`libcublas.so.12` missing); use CPU `compute_type="int8"`.
     - Whisper VAD can miss the very last phrase; check last word against duration.
3. **If user supplied caption text:** `align_supplied_text()` normalizes tokens (NFKD strip combining marks, lowercase, strip punctuation), aligns exact user tokens to ASR words with `difflib.SequenceMatcher`, maps replacements proportionally across the ASR span, interpolates interior holes, and **drops unspoken trailing tokens** (returns them; CLI prints a warning). Reference example: the trailing walk sentence was unspoken (audio ends 104.97 s) → dropped 18 tokens; report this to the user.
4. **If no caption text:** use ASR words directly as caption tokens.
5. **ASR total failure:** if caption text exists, fall back to pause-based proportional alignment (`techcm.timing.align`) and clearly label it as lower accuracy; if no caption text, exit with the ASR error.
6. Save SRT beside output (`asr.write_srt`) and word JSON in temp (`--keep-temp` keeps it).

### 3. Captions — always the top layer

- Font: `Noto Sans Bold` (`/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf`); fallback `DejaVu Sans Bold`. Both render full IAST diacritics correctly — never strip accents.
- Style: **small bold black text** `#0E0E12` inside a **soft translucent white rounded pill** (`rgba(255,255,255,218)`, radius 22, subtle drop shadow). Matches user's ask: "সাদার ওপর কালো, হালকা অপাসিটি" (black on white, slight transparency).
- 48 px (auto-shrinks to fit width 900), 2-line max, line height 62, pad 38×22; 1–2 lines centered.
- Placement: overlay band `420 px` tall placed at `y = H - 420`; pill bottom edge `165 px` above bottom edge → clears Shorts/Reels/TikTok bottom UI.
- Chunking: sentences split at `.?!...`; chunks break at punctuation, 4+ words with comma/semicolon, pause > 0.45 s, 6 words, or 38 chars; tiny 1–2 word head/tail merged into neighbor; wrap to 2 lines at ~27 chars; 0.12 s fade in/out; hold end +0.30 s capped before next chunk start −0.04 s.
- **Compositing order:** speaker → photo/2D cutaway → key-point card → gold progress bar → **captions** → constant watermark. Captions never hide behind photos, animations, or cards.
- **Constant watermark (`spec.watermark`):** small pinned bottom-left corner (`left=22`, `bottom=24`), Noto Sans Bengali Bold 34 px with Pillow RAQM shaping, warm cream-gold Bengali text on a frosted dark rounded pill with thin gold border + gold accent bar + soft shadow (`glass_gold` style; also `glass_white`, `glow`). Reference text: `Bhakti Charu Swami` (English, matching the English video; supplied text `ভক্তি চারু স্বামী` was transliterated — use English script for English-language videos). Never fades, never moves; does not collide with the centered caption pill (caption bottom edge is at y=1755, watermark at y≈1825–1896).

### 4. Photo cutaways — rock-steady, never `zoompan`

`zoompan` in ffmpeg rounds crop coordinates to integers per frame → visible micro-jitter on stills. The reference v1 used it; v2 removed it completely.

- Pre-render each photo to a static `1080x1920` RGB array (`make_framed_photo`):
  - `mode: "cover"`: full-bleed LANCZOS crop with focus `[fx, fy]`; top/bottom dark gradient vignette so titles/captions stay readable.
  - `mode: "framed"`: blurred dimmed full-bleed backdrop + sharp centered rounded photo card (max 960×880) + 4 px gold border + soft shadow.
  - Top title banner baked at `y=96` via `make_top_card_rgba`: uppercase gold kicker + bold cream title on translucent pill-colored card with gold border + drop shadow.
- Duration: short beats **1.6–3.2 s** (user asked shorter, matching flow); 0.28 s alpha crossfade in/out.
- Reuse exactly 8 modest reference photos in `examples/caption-illustrated/assets/`.

### 5. Key-point cards & equations — lower chest safe zone

- `keypoints` show only on speaker frames (skipped inside photo/2D cutaways).
- Default `y=1270` (lower chest / garland zone) so the speaker's head, face, glasses, and microphone are never covered. (v1 placed top cards at y≈40 and covered his head; fixed.)
- Types:
  - `"card"` — kicker + title, optional `icon: "check" | "cross"` (green check circle / red cross circle), pill color + gold accent.
  - `"equation"` — `left` (dark bronze pill) + **vector-drawn left arrow** (never rely on Unicode `←` glyph) + `right` (maroon pill), kicker above; proven pairs: `Śuddha Bhakti ← Sādhana Bhakti`, `Prema Bhakti ← Sādhana Bhakti`.
- 0.26 s fade in / 0.24 s out. Reference set: 10 cards (CORE MESSAGE, 2 equations, SWIMMING LESSON, REMEMBER cross, DEFINITION, KEY INSIGHT cross, TRUTH check, ANALOGY, TAKEAWAY check).

### 6. 2D scene animations — how they were made

All four are original PyCairo vector animations in `scripts/caption_illustrated/render.py`. No third-party art, no human figures, no skin, no deities/prophets. Signature: `fn(t_local, dur) -> RGB uint8 (H, W, 3)`.

Shared toolkit & rules:
- Create `cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)`; draw with `cairo.Context`; convert via `surface_to_rgba()` (unpremultiply BGRA→RGBA), drop alpha (`[..., :3].copy()`).
- Easing: `ease_out(t)=1-(1-t)^3`; `ease_io(t)` cubic midway. Wave motion: `sin(t*freq + phase)`; stroke draws: `arc` sweep fraction; dashed circles: `ctx.set_dash([18,16])`.
- Bake top title card using `make_top_card_rgba(...)` and `alpha_blend_rgb(arr, ov, 0, ease_out(t_local/0.35))`.
- In-scene labels: `draw_cairo_pill()` — rounded translucent pill with Noto Sans Bold text (`CAIRO_FAMILY`); scale before `translate` back; guard transforms with `max(0.01, u)` because Cairo rejects zero scale (`invalid matrix`).
- Palette: deep pool teal (`#0F4563` → `#1A7A9E`), luminous gold (`#F0BD4C`), maroon (`#5C1B1B`), emerald (`#2CAE76`), crimson (`#D23A36`).

The four reference scenes:
1. **`armbands`** (25.9–30.4 s, "inflated rubber bags on your arms") — `draw_pool_bg`: vertical teal gradient + 5 sine caustic ribbons + 3 rows of shifting surface shimmer curves. Two vector armbands: rounded cushion `rounded_rect(±95×±118, r=68)` with orange-yellow linear gradient, hollow arm hole (ellipse via scaled arc), white gloss highlight, air valve circles, seam rib. They bob with `sin(2.5t)` phase 1.1, scale in 0.65→1.20, rise arrows above, dashed buoyancy circle behind (345 r). Pill: `TEMPORARY TRAINING SUPPORT`. Top banner: `SWIMMING ANALOGY / Inflated Armbands`.
2. **`free_swim`** (38.8–42.6 s, "then you don't need them") — armbands drift up/outward, shrink, rotate and fade (`ease_io((t-0.25)/1.9)`, alpha `1-1.15p`). Four horizontal white-cyan bezier flow streaks drift across. Green circle + white check blooms with `ease_out((t-1.15)/0.55)`. Pill: `NO SUPPORT NEEDED`. Top banner: `WHEN YOU LEARN TO SWIM / Skill Is Now Your Own`.
3. **`heart_lotus`** (56.0–59.8 s, "bhakti inherent in his heart") — radial maroon-violet aura; 3 expanding golden rings looping; soft radial aura pulsing `1+0.045 sin(3t)`; rotating 12-petal outline mandala (`rotate(t*0.18)`); luminous heart silhouette drawn with cubic beziers (`move_to(0,155)` etc.), gold stroke + warm fill; 8-petal lotus blooms inside: petals rotate around straight-up axis `ang=(k-3.5)*0.38*bloom` (0 rad points UP in Cairo), pink-to-gold linear gradient + gold stroke, 22 r golden seedpod. Pill: `AWAKEN WHAT IS ALREADY WITHIN`. Top banner: `THE JĪVA'S NATURE / Bhakti Lives in the Heart`.
4. **`no_tubes`** (94.0–97.5 s, "swimming because of the rubber tubes") — vector swim ring: even-odd donut (`210 r` outer, `96 r` inner), blue radial gradient, 4 white nautical bands clipped to ring, rim strokes; red prohibition ring sweeps on (`arc(-π/2, -π/2 + 2π·xp)`), then diagonal slash draws on (`-164,-164 → +328·sp`). Pill: `SWIMMING COMES FROM YOUR ABILITY`. Top banner with `icon="cross"`: `NOT EXTERNAL SUPPORT / Not the Rubber Tubes`.

Authoring a NEW scene animation:
1. Read the spoken beat window from `words.json`; pick a concrete visual metaphor (object, diagram, or symbol) with **zero human body/skin** and no deity/prophet imagery.
2. Copy a reference function; keep `(t_local, dur)` signature and return `RGB uint8`.
3. Build 2–4 phases with easing: entrance (0–0.8 s), main motion (0.5–2 s), held payoff (until end). Keep top banner + bottom pill inside the same scene so captions remain clear at the bottom.
4. Guard every `ctx.scale` with `max(0.01, ...)`; call `ctx.new_path()` before separate `arc`/`stroke` operations.
5. Register in `ANIM_REGISTRY` (`render.py`), add `{"start", "end", "kind"}` to the spec, verify with `--proof-out`, then full render.
6. Duration 3–4.5 s; scene ends with bottom caption readable over its background (no busy detail in bottom 350 px).

### 7. Asset sourcing, licences & care

- **Only Wikimedia Commons `commons.wikimedia.org/w/api.php` or Openverse** (`license_type=commercial,modification`); **never** `by-nc`, `by-nc-sa`, `by-nc-nd`. Send a descriptive `User-Agent`. Prefer CC0 / CC BY / CC BY-SA; save credit (author, licence, source page) in `<example>/credits.md` and tell the user to add credit lines to the video description.
- Content care for spiritual/dharmic talks:
  - Keep it modest and respectful: **no women, no bare skin, no swimwear/bikini people, no real-person likeness**. Choose empty pools/water, japa mala, lotus, open books, writing hands (sleeved), temple domes, sunrise, or pure vector icons. (v1 used a Flickr BY-NC photo with a child and a woman; v2 removed all such photos.)
  - Never draw or fetch deities, prophets, or holy figures; show places, books, lamps, beads, lotuses, abstract diagrams.
  - Filter candidate sheets visually before using a single image.
- Copy chosen assets to `<project>/assets/` or `examples/.../assets/`; never depend on `/tmp` for repo examples.

### 8. Spec JSON schema

See `examples/caption-illustrated/spec.json`.
```json
{
  "duration": 105.11,
  "progress_bar": true,
  "watermark": {"text": "ভক্তি চারু স্বামী", "size": 34, "left": 22, "bottom": 24, "style": "glass_gold"},
  "meta": {"fade": 0.28},
  "photos": [{"start": 15.9, "end": 19.15, "file": "assets/x.jpg", "mode": "framed|cover",
              "focus": [0.5, 0.5], "kicker": "SĀDHANA", "title": "Daily Practice", "pill": [92, 27, 27]}],
  "animations": [{"start": 25.9, "end": 30.4, "kind": "armbands"}],
  "keypoints": [
    {"start": 0.3, "end": 4.8, "type": "card", "kicker": "CORE MESSAGE", "title": "Siddhi Requires Sādhana",
     "pill": [74, 22, 26], "accent": [245, 198, 86], "icon": "check|cross", "y": 1270},
    {"start": 7.7, "end": 10.18, "type": "equation", "kicker": "PATH & PERFECTION",
     "left": "Śuddha Bhakti", "right": "Sādhana Bhakti", "pill": [28, 20, 38]}
  ]
}
```
- Relative `file` paths resolve against the spec's folder.
- `pill`, `accent`: RGB 0–255 lists.
- `photos` may point to prebaked 1080x1920 images with `"prebaked": true` (no banner/crop applied).
- `y` defaults to 1270 for cards (lower chest).
- Timings should come from the aligned word timestamps, not guesses.

### 9. Audio

- Re-encode audio with `loudnorm=I=-16:TP=-1.5:LRA=11`, AAC 192k 48 kHz stereo; video H.264 High 4.2, yuv420p, BT.709 tags, CRF 18, +faststart, 30 fps.
- Measure output with `ebur128` and report integrated loudness, true peak, LRA. State that audio was **measured, not heard**.

### 10. QA (mandatory before "done")

1. `--proof-out` proof sheet: inspect every photo framing, 2D anim mid-frame, key-point card, and caption − check no clipped text, no overlap with speaker's face, captions on top, diacritics render.
2. After full render extract 16 frames across the duration (`ffmpeg -ss … -frames:v 1`) into `qc_sheet.jpg`; visually inspect speaker, photo, anim, transition frames.
3. Verify streams: `1080x1920`, `SAR 1:1`, 30 fps, duration, audio 48 kHz.
4. Check proof that SRT exists and the words JSON tokens match the spoken audio; report any dropped unspoken trailing caption sentence.
5. Report file size, loudness numbers, and licence attribution notes.

## Reference build facts (Dec 2026)

- Input: `Relayvsr 20261226 093611 X2 1080X1920.mp4` (coded 1080x1080, `SAR 45:73`, 105.11 s, 30 fps, -18.0 LUFS).
- Output: `Relayvsr 20261226 093611 X2 1080X1920 captioned illustrated 2.mp4` (64.0 MB, 1080x1920, 30 fps, 105.10 s, -16.9 LUFS, TP -1.4 dBFS, LRA 9.9 LU).
- 185 caption words matched (35 caption chunks); 8 steady photos; 4 PyCairo animations; 10 key-point cards. Captions always composited last.
- Earlier files (`captioned.mp4`, `captioned illustrated.mp4`) remain untouched as v1/v2 history.

## Common pitfalls

- `zoompan` → jitter; use static pre-rendered photos + alpha crossfade.
- `ffmpeg -filter_complex_script` not supported by bundled ffmpeg 9.0.2 → pass `-filter_complex` as one string or drive frames through Python (used here).
- `cairo` `invalid matrix` on `ctx.scale(0, …)` → clamp scale to `max(0.01, value)`.
- `PIL.Image.alpha_composite` requires same size; blend cards with numpy `alpha_blend_rgb`.
- Unicode `←` in card text can render as tofu; draw arrows with vector lines.
- `SAR 45:73` left uncorrected stretches the speaker horizontally in any player; always normalize to `setsar=1` with cover-scale + center crop.
- Captions placed at very bottom get hidden by Shorts UI; keep bottom edge ~165 px above bottom.
- Do not cover speaker head/face with top cards; speaker cards go at `y≈1270` (chest/garland zone).
- Caption text may contain lines not present in the audio (audio cut early); alignment drops them — tell the user.
- `.venv` has no pip; use `uv run --with faster-whisper` when importing faster-whisper is unavailable.
- Run `scripts/sync_bundle.py` after editing `skills/`, `references/`, `scripts/`, or `examples/` so `2d-animation-gemini-folder/` stays aligned (`.venv`, media outputs gitignored).

## File map

| Path | Role |
|---|---|
| `skills/caption-illustrated-video/SKILL.md` | This workflow + animation recipes |
| `scripts/caption_video.py` | CLI entry |
| `scripts/caption_illustrated/cli.py` | Orchestration, SRT, loudness |
| `scripts/caption_illustrated/asr.py` | Extract WAV, faster-whisper words, align supplied text, fallback, chunking, SRT |
| `scripts/caption_illustrated/render.py` | Cards, captions, steady photos, 4 PyCairo animations, spec loader, full renderer, proof sheet |
| `examples/caption-illustrated/spec.json` | Reference timeline (8 photos, 4 anims, 10 cards) |
| `examples/caption-illustrated/caption.txt` | Reference exact caption text |
| `examples/caption-illustrated/assets/` + `credits.md` | Reference photos + attribution |
| `make_watermark_patch()` in `render.py` | Constant bottom-left highlighted watermark (`glass_gold` / `glass_white` / `glow`) |
| `docs/plans/caption-illustrated-video-skill-prd.md` / `.md` | PRD + implementation plan |
