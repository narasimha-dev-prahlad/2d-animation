# Style 1 - 2D Water Animation

Deep-sea documentary look: flat vector animals with a dark outline, lit water, and three "information" modes (amber wireframe, navy blueprint, cream journal). Module: `from techcm import water as wt`. Worked example: `examples/water_demo.py`. Finish preset: `Film(finish="water")`.

## The look (never changes)

- Outline ink `wt.INK`, 2.8 px, on every animal, person and boat. Flat fills with one soft top-light. No gradients on characters beyond that.
- Water palettes: `tropical`, `sunset`, `biolum`, `emerald_river` *(vibrant YouTube set)*, plus `ocean` (default), `deep`, `polar`, `dusk`, `night`, `river` (murky green, for Ganga, Sundarbans, Chambal). Use `Film(finish="vibrant_water")` for richer color pop and lighter vignette.
- Accent amber `#F5C242` = measurement. HUD navy `#081B29` with cyan line art. Journal cream `#F2EAD3` with crimson `#C93B2B` ink.
- Labels: `cond` bold caps with tracking, `mono` for data. Short English or Hinglish, 2-4 words, no bottom subtitles.
- Sound: bubbles, low whooshes, sonar, HUD blips and data ticks, stamp thuds. Bed `underwater` below the surface, `surface` above. No music unless asked.

## The five modes: map every sentence to one

| Mode | Use it for | Build with |
|---|---|---|
| 1 Cross-section | The encounter, behaviour, hunting | `ocean` + `seabed`/`ice` + `particles` + `creature` + `diver`/`floater`/`boat` + `bubbles`/`splash` + `caustics` |
| 2 Top-down | Scale of danger, "it was right below him" | `ocean_top` + `soft(creature(mode="top"))` + `swimmer_top` |
| 3 Size comparison | Any length, height or weight | `ocean(surf_y=-1, "deep")` + `creature` + `wireframe` + `dim_bar` |
| 4 Blueprint HUD | Anatomy, numbers, myth vs fact | `hud_bg` + `creature(mode="blueprint")` + `callout` + `counter` + `donut` + `stages` + `reticle` + `stamp` |
| 5 Journal card | The dated historical hook and the callback | `journal` |

Change mode every one or two sentences. A minute of film uses all five at least once.

## Functions

- `ocean(ctx, t, surf_y=180, pal="ocean", cam_x=0, rays=True, sun=(x, y))` - sky, moving surface, depth gradient, light shafts. `surf_y <= 0` = fully underwater. Returns the surface height function.
- `caustics(ctx, t, y0, y1, a)`, `particles(ctx, t, n, cam_x=, top=)`, `seabed(ctx, t, y, kind="sand"|"rock"|"kelp"|"reef", cam_x=)`, `ice(ctx, t, surf_y, cam_x=)`.
- `bubbles(ctx, x, y, t, t0, n, seed)`, `splash(ctx, x, surf_y, t, t0, size)`, `ripples(ctx, x, y, t, n, period, rmax, squash)`.
- `creature(ctx, kind, x, y, scale, t, angle=0, flip=False, jaw=0..1, speed=3.5, mode="full"|"sil"|"blueprint"|"top", eye_glow=0, amp=1, a=1)`. Kinds: `shark seal orca whale dolphin croc fish`. It returns `P(xn, yf)`: a point on the body in the creature's own coordinates (`xn` +0.5 nose .. -0.5 tail, `yf` 0 back .. 1 belly) for callouts; convert with `x + P(...)[0] * scale` (mirror x if flipped).
  - New animal: add an entry to `wt.SPEC` by copying the closest one and changing the profile points, colours and fins. Do not write a new drawing function.
- `school(ctx, x, y, t, n, seed, scale, flip)`, `jelly(ctx, x, y, t, s, c)`.
- People and boats: `diver(ctx, x, y, t, s, flip)` (returns the mouth point for bubbles), `floater(ctx, x, surf_y, t, s, panic)`, `swimmer_top(ctx, x, y, t, s, heading)`, `boat(ctx, x, surf_y, t, s, kind="fishing"|"dinghy"|"ship"|"canoe", flip)`.
- Size: `wireframe(ctx, kind, x, y, length_px, u, t)` with kinds `autorickshaw car suv bus coach bike human pitch`; real lengths in metres are in `wt.WIRE_M` (verify the one you quote). `dim_bar(ctx, x0, x1, y, label, u)`. Scale the wireframe to the animal: `length_px = object_m / animal_m * animal_px`.
- HUD: `hud_bg(ctx, t, title, sub, u)`, `callout(ctx, point, label_pos, label, sub, u, side=1|-1)`, `counter(ctx, x, y, w, h, title, v0, v1, u, fmt, c, unit)`, `donut(ctx, cx, cy, r, frac, label, u, sub=)`, `stages(ctx, labels, u, y, active)`, `reticle(ctx, x, y, r, t, lock, label=)`, `stamp(ctx, x, y, label, t, t0, c, angle, size)`.
- `journal(ctx, t, lines, u, date=, title=, underline=(line_index, "phrase"), ink_u=, sketch=)` - at most 4 short lines; the phrase to underline must appear exactly in that line.

## Shot rules

- One slow camera per scene: `Cam` push from zoom 1.0 to about 1.15, `hand=6`. Draw the sky/water with `cam.apply(ctx, t, .25)`, particles and ice at `.6`, the action at `1`.
- Animals glide in with `"out"` easing and slow as they arrive; lower `speed` and `amp` when they hover.
- The predator's jaw opens on the spoken word (`jaw=smooth(seg(t, a, b))`), with a low whoosh, never with gore.
- Size comparisons: the wireframe draws on over 1.5-2 s, then the dimension bar, then the label types on.
- HUD scenes: title types on, then one callout at a time (0.8 s apart), then the counter rolls, then the stamp slams. Stamps go in clear space.
- Comparison counters may use an Indian reference (snakebite, road accidents, lightning) only with a verified source, labelled with place and period.

## Check on the contact sheet

- [ ] Body contours are one clean shape; fins and jaw attached, not floating.
- [ ] Creatures, divers and labels do not overlap each other.
- [ ] Wireframe sits directly under the animal at the right relative length; the bar's label fits.
- [ ] HUD text crisp, inside the corner brackets, nothing under a stamp.
- [ ] Journal lines fit the page and the underline sits under the right words.
- [ ] Water is alive in every frame: surface, rays, particles moving.
