# Motion craft: what makes these videos look designed

These are the habits a motion designer uses to lift flat shapes into something that feels alive and expensive. The engine already implements each one; this page says when to reach for which. Read it before writing scenes, and use the checklist at the end before every render.

## 1. Easing: nothing moves at constant speed

| Situation | Use | Why |
|---|---|---|
| Something enters and settles (card, label, creature gliding in) | `ease_out` / `kf(..., "out")` | Fast start, soft landing: it arrives |
| Something leaves | `ease_in` | It gathers speed and goes |
| Camera move between two framings | `"io"` (ease in-out) or `smooth` | Starts and stops like a real head |
| A pop: stamp, badge, pin, icon | `back_out` or `spring(t)` | Overshoots, then settles: weight |
| A counter or year rolling up | `count()` (ease-out inside) | Rushes, then lands on the number |
| A drift that never stops | `noise1` / `fbm`, or a slow `sin` | Organic, never mechanical |
| Linear | only for rotation of wheels, scrolling textures, a typed line | |

`kf(t, [(time, value, ease), ...])` is the main tool: every animated value is a keyframe list of numbers or tuples. Do not nest `lerp` calls.

## 2. Timing in frames (30 fps)

- Pop-in: 8-14 frames. Stamp slam: 5 frames in, 12 to settle.
- Marker circle or underline: 10-15 frames, landing on the spoken word.
- Whip or push between scenes: 12-15 frames. Fade: 15-24. Iris: 24.
- Label type-on: 22 characters a second.
- Hold after a reveal: at least 1 second early in the film, shorter toward the climax.
- Camera: a short move (0.8-1.2 s) then a long slow drift (3-6 s). Never a camera that is perfectly still.

## 3. The principles, as rules

1. **Anticipation and overshoot.** Before a big move, a small move the other way; after it, a little too far and back. `back_out`, `spring`, `elastic_out`.
2. **Stagger.** Several things never arrive together. `stagger(u, i, n, lag)` gives each its own delayed 0..1.
3. **Follow-through.** When a body stops, something on it keeps going: a tail, a flag, a cape, bubbles, a swinging card. The kits do this (body waves, card swing, flag ripple); do not switch it off.
4. **Secondary motion always.** Breathing, blinks, drifting particles, flicker, a slow push. If a frame could be a screenshot of the previous one, add life. The stickman and creature rigs breathe on their own.
5. **Arcs.** Hands, heads and thrown things travel on curves, not straight lines. Use `spline_pts` for paths.
6. **Draw-on, do not appear.** Lines, arrows, routes, circles, underlines, wireframes and text are revealed along their length (`u` parameter everywhere, `part`, `typed`).
7. **Hand-made marks.** Annotations wobble like a real pen (`hand_line`, `hand_circle`) and ink has thick-and-thin (`brush`, `arrow`). Ruler-straight red lines look like software.
8. **Squash the pop.** Scale pops from 5% (never 0: a zero scale crashes cairo) and overshoot to ~105%.
9. **One event per beat.** One thing changes, the viewer reads it, then the next. Two reveals at once means neither lands.

## 4. Camera language

- **Push-in** (zoom 1.0 -> 1.12 over a scene) for attention. **Pull-out** to reveal scale or the whole network.
- **Parallax** makes depth: draw the far layer with `cam.apply(ctx, t, 0.3)`, mid with `0.6`, the action with `1.0`.
- **Hand-held** (`Cam(..., hand=4..8)`) adds a human operator. Keep it small.
- **Shake** only on impacts (`cam.shake(t, amp, dur)`), and pair it with a low hit sound.
- **One world per sequence.** Fix every position once; each shot is only a camera on that world. Things must not jump between shots.
- The camera never leaves its world: `Cam` keeps the view inside `bounds`, so plan zoom >= 1 on a 1920x1080 scene.

## 5. Depth, light and finish

- **Three planes** in every scene: far (low contrast, lighter or bluer), mid, near. Far things move less and are simpler.
- **Soft focus for depth:** `soft(ctx, draw, blur=2)` for things deep in water or far behind.
- **Light has a source.** Sun, lamp, window, screen: put a `glow()` on it and a rim or shaft from it. Stickman `rim=` and water sunbeams exist for this.
- **Bloom, vignette and grain** come from the style's finish preset (`Film(finish="vibrant_water" | "vibrant_board" | "vibrant_stick" | "vibrant_empire" | "vibrant_astro" | "golden_hour")` by default; classic `water|board|stick|empire|astro` only for archival requests). Do not change them per video: they are what makes two videos look like one channel.
- **Flash** on impacts (`flash(ctx, pulse(t, t0, .03, .25))`), 1-3 frames of white or warm.

## 6. Colour and type

- **One accent colour per style** and it means something: amber = measurement (water), red = evidence (documentary), warm light = hope (stickman), red ink = power on the map (empire). Do not spend it on decoration.
- Roughly 60% background, 30% subject, 10% accent.
- **Two type roles per frame at most.** Use the bundled roles: `cond` and `display` for HUD and stamps, `mono` for data, `serif`/`sc`/`title` for history and journals, `type` for documents, `hand` for notes, `sans` for anything else.
- Minimum 34 px for anything meant to be read, 60 px+ for a headline. Capitals get tracking (`track=.05`..`.25`).
- Fit text with `max_w=` or `fit()`: shrink the font, never let it spill out of a card.
- Keep text inside a 96 px safe margin. Never put text over a face, another label or a busy area.

## 7. Sound is half the motion

- Every visible event has a sound on the same clock: whoosh for moves, tick/keys for typing, scratch for pen marks, a low hit under slams.
- Place the sound 1-2 frames **before** the visual contact, not after.
- A riser into a reveal should end exactly on the reveal frame; drop the bed just before a big moment.
- Details and names are in `voiceover-and-sound.md`.

## 8. Pacing by length

| Length | Scene length | Rule |
|---|---|---|
| 1 minute | 4-7 s | Every scene is a new visual mode or framing. No scene repeats |
| 3 minutes | 5-8 s | Group scenes into 4-5 sequences; change the visual mode at each sequence |
| 6 minutes | 6-9 s | 4 chapters; each chapter opens with a title or year beat and has one stand-out set piece |

Longer videos need more variety, not longer scenes. Reuse sets, never reuse a framing back to back.

## 9. Checklist before rendering

- [ ] No scene opens on a static frame: something is already moving at its first frame.
- [ ] Every value that changes uses an ease; no linear slides.
- [ ] Each reveal is drawn on or popped with overshoot, and has a sound cue.
- [ ] Marks land on the spoken word (`T.at("...")`), checked on stills.
- [ ] No text clipped, overlapping, under 34 px or outside the safe margin.
- [ ] The accent colour appears only where it carries meaning.
- [ ] Three depth planes, a light source, and a camera that moves in every scene.
- [ ] Positions match across cuts; nothing teleports.
- [ ] The finish preset is the style's own, unchanged.
