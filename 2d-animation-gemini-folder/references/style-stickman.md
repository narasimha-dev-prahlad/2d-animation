# Style 3 - Stickman story videos

Flat 2D stick characters that act, in lit sets, shot like a short film. Module: `from techcm import stick as st`. Worked examples (60 s wordless 9:16 Shorts, 12 scenes each): `examples/stickman_demo.py` (Umbrella Friend), `examples/stickman_balloon_demo.py` (Red Balloon), `examples/stickman_wallet_demo.py` (Lost Wallet). More templates: `stickman_talk_demo.py` (lip-synced talk), `stickman_scene_gallery.py` (10-set tour), `stickman_scene_sampler.py` (20 s 4-beat showcase). Prebuilt sets/actions catalog: `references/stickman-scene-catalog.md`. Scaffold: `python3 scripts/new_film.py stickman <folder> [demo|balloon|wallet|talk|gallery|sampler]`. Finish: `Film(preset="shorts", finish="vibrant_stick")` by default; `finish="stick"` is classic/archival only.

## The look (never bends)

- Warm and vibrant: `SKY` includes `golden` (vivid sunset), `festival` (indigo/magenta/marigold), and `neon_night` (electric cyan/pink accents) alongside `dusk`, `day`, `night`, `dawn`, and `storm`. Use `Film(finish="vibrant_stick")` for stronger glow and lighter vignette.
- Trees render with ground contact shadows, forked trunks, multi-tier shaded foliage, and optional rim highlight. Streetlamps and room lamps cast warm floor bounce pools.
- Characters: round head, hoodie body, thick stick limbs with a dark outline. Hero = cream face, coral hoodie. Friend = black head with light eyes, mustard hoodie. Others in `st.CHARS` (`woman stranger boss kid elder villain`). Add one by copying a colour entry; never change proportions.
- No decorative circles: no bokeh, sparkles, floating dots or glowing balls. Reflections are long soft smears.
- Depth from layers, light shafts, glow on real light sources, and wet-floor reflections.
- No speech text and no subtitles. Thought/idea icons go in `st.bubble`. Short on-screen words only when the script needs a label.

## Motion rules

- Always moving: breathing and blinks are built in; add a slow camera move to every shot.
- **Walks use planted feet** (`st.walk`). Feet never slide. A walk accelerates, cruises and settles.
- Change `face` only at a cut.
- Hands: an idle arm just hangs (no hand drawn). A hand doing something gets a target and is drawn. Raised poses use the face-clear keys (`wave`, `up`, `wave_low`, `hold_up`, `reach`, `offer`); never reuse old custom offsets like `(60, -112)` — they cross the face. Check every raised hand on a still.
- Props are driven from the hand: pass `hold=` so the object stays in the grip.
- A door opens first, then the character walks through.
- Faces must read: check every mood on the first contact sheet.

## One world, one timeline

Fix every position once. Write one function per character that returns their state at film time `t`, and one `world(ctx, t)` that draws the set and everyone in it. Every shot is then only a camera on that world, so nothing jumps between cuts. Keep screen direction fixed and include one wide shot that shows where everyone is.

```python
GY = 930                                                    # ground line
def hero(t):
    w = st.walk(t, 0.4, 4.6, 260, 1010, steps=7)            # planted-foot walk from x=260 to x=1010
    return dict(x=w["x"], walk=w if w["moving"] else None, mood="sad" if t < 15 else "happy")

def world(ctx, t):
    st.street(ctx, t, "dusk")
    def people(c):
        h = hero(t); st.person(c, h["x"], GY, 1.0, t, "hero", 1, h["mood"], walk=h["walk"], rim="#FFD49A")
    st.reflect(ctx, people, GY + 6); people(ctx)            # wet-floor reflection, then the real thing
    st.rain(ctx, t)

def shot(t0, t1, keys, name, trans="cut"):
    cam = Cam([(k[0] - t0,) + tuple(k[1:]) for k in keys], hand=4)
    @film.scene(t0, t1, name=name, trans=trans)
    def s(ctx, t, S): cam.apply(ctx, t); world(ctx, S.T)
```

## Functions

- `person(ctx, x, y, s, t, char, face=1|-1, mood, hands, walk, look=(dx, dy), lean, sit, crouch, talk, blink_at, rim, rim_side, a, hold, shadow, mouth=None)` - feet on `y`, about 300 px tall at `s=1`. Returns points: `head`, `hand_r`, `hand_l`, `hip`, `top`. `mouth=0..1` overrides mouth openness for lip sync.
  - `mood`: `neutral happy laugh sad shock angry worried smirk tired think cry`, or a tuple `(mouth -1..1, open 0..1, brow -1..1, eye size)`.
  - `hands=dict(r=..., l=...)`: a name (`down hip up wave point chin head phone call chest front back pocket cover table reach offer hold_up wave_low`) or an `(x, y)` offset from the shoulder, x = forward. `r` is the near arm.
  - `talk=True` moves the mouth while the narrator speaks for that character. `look` turns the eyes and head.
- `walk(t, t0, t1, x0, x1, steps)` -> dict for `person(walk=...)`, with `x` and `plants` (foot-down times: use them for `step` sounds).
- Sets: `street(ctx, t, time="dusk"|"day"|"night"|"dawn"|"storm"|"golden"|"festival"|"neon_night", cam_x=, ground=None)` (scroll long walks with `cam_x`), `room(ctx, t, night, wall, floor_y, window, door_x, door_u, window_y=190)`, `office(ctx, t, night)`, `park(ctx, t, time, cam_x)`, `void(ctx, t)` for symbolic beats, `sky(...)`. 10 more prebuilt sets live in `techcm.stick_scenes`.
- Props: `table chair laptop phone cup door lamp bed tree bench car bubble umbrella balloon wallet`. `phone`, `cup`, `umbrella`, `wallet` are made to pass as `hold=` (`hold=st.phone`, `hold=lambda c, x, y: st.cup(c, x, y, t)`, `hold=lambda c, x, y: st.umbrella(c, x, y, t)`). `balloon(ctx, x, y, t)` anchors on a hand point.
- Acting helpers: `mood_at(a, b, u)` blends two moods; `hand_pose(a, b, u)` blends two hand targets (smooth umbrella raise); `walk_multi(t, legs)` chains walks; `look_at(x, y, tx, ty)`; `screen_glow(...)`; `step_cues(walk_dict, surface, gain, pitch, pan)` returns `[(t-0.03, kw)]` for `film.cue`.
- Scene kit: `from techcm import stick_scenes as sc` adds 10 prebuilt sets (`bedroom study_desk kitchen living_room cafe office_cubicle classroom bus_stop rooftop market_stall`), 12 action helpers (`sc.act_typing`, `act_cook`, `act_talk`, `act_listen`, ...), `sc.info(name)` anchors/rim/beds, and `sc.draw(name, ctx, t, ...)`. See `references/stickman-scene-catalog.md`.
- Lip sync: `person(..., mouth=0..1)` overrides mouth openness; `python3 scripts/make_lipsync.py voice.mp3 --out lipsync.json` then `LipSync.load("lipsync.json").at(T)`; multiply by `speaker_curve` windows for multi-speaker scenes. `talk=True` stays the no-audio fallback.
- Umbrella: `umbrella(..., open_u=0..1)` folds/unfolds the canopy. Raise the hand with `hand_pose` and animate `open_u` with `ease_io(seg(t, t0, t1))`; never pop open instantly.
- Sets default their ground/floor/horizon from canvas height (`street ground=int(H*.76)`, `room floor_y=int(H*.777)`, `void horizon=int(H*.796)`), so landscape compositions stay put and portrait fills the frame. Explicit `ground=`/`floor_y=`/`horizon=` still win. `reflect(..., max_h=)` caps reflection height in portrait.
- Light and weather: `rim=` on `person`, `shaft(ctx, quad, c, a)`, `reflect(ctx, draw_fn, ground_y)`, `rain(ctx, t, amount)`.
- New props and sets: draw them with the core helpers in the same palette and outline (`st.OUT`, 4-5 px). Add sets; do not restyle the existing ones.

## Portrait Shorts (default)

- Build native portrait: `Film(preset="shorts", finish="vibrant_stick")` **before** any `Cam` (bounds snapshot the canvas at construction). Read sizes from `techcm.core` (`C.W`, `C.H`) after that call; never star-imported `W`/`H`.
- Compose for 1080 wide: characters at `s=1.1-1.15`, feet line `GY=int(H*.79)` on street, room floor `FY=int(H*.82)`. Wide shot = zoom 1.0 (view locks to canvas centre — compose for it), push 1.1-1.5, close-up 1.7-2.0. Camera keys: centre near `(540, 980-1100)`. Feet must land above the Shorts UI zone (screen y <= ~0.85H); verify on stills, not from key numbers (bounds clamp silently).
- One world per set: fix positions once, every scene is a camera on that world. Prefill nothing — native portrait sets paint the full 1080 width.

## Shots and length

- 60 s = 10-12 scenes of ~5 s. Never rush: one beat per scene, hold the reaction. Vary wide, medium and close on the same world; close-up zoom 1.7-2.0 in portrait (1.8-2.3 only in landscape).
- Plan in this order before any code: one sentence a distracted viewer would understand; a beat sheet (action, feeling, camera, sound per beat); the world's fixed positions; the shot list with times from the voiceover.
- **Symbolic beats** (the set falls away into `st.void` and the feeling is shown as one image: a path, two doors, falling leaves): none under a minute; at most one per minute after that; 3-8 s each; only where the line already contains the image.
- 1 minute = one location. 3 minutes = two or three locations. 6 minutes = four or five, returning to the first for the ending.

## Sound

Real footsteps from `st.walk(...)["plants"]`, placed 0.03 s early: `film.cue(p - .03, "step", surface="concrete", i=i, pitch=.8)`. Valid surfaces: `concrete`, `wood`, `carpet`, `grass`. The set's own ambience bed (`street`, `rain`, `room`, `night`, `wind`; no `park` bed). Doors, cloth, cups and impacts from `sfx(file=...)`. No music unless the user asks; then `warm`, `sad` or `hopeful` at low gain. No bright sounds in tense scenes.

For speaking characters, drive `mouth=` from `make_lipsync.py` output (`lipsync.json`); see `references/voiceover-and-sound.md` and `references/stickman-scene-catalog.md`. `examples/stickman_scene_sampler.py` shows smooth umbrella open + lip sync in one 20 s clip.

## Check on the contact sheet

- [ ] Faces read as the intended emotion; brows not accidentally angry.
- [ ] Hands touch what they hold; nothing crosses a face.
- [ ] Legs and arms bend the right way in every walk frame; feet on the ground line.
- [ ] Characters keep the same distance from objects from shot to shot.
- [ ] No black edge at any frame border; the camera stayed inside the set.
- [ ] Portrait: feet above ~0.85H on screen, faces clear of raised hands, no pill-shaped wet smears.
- [ ] No decorative circles anywhere.
