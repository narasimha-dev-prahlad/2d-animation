# Stickman scene and action catalog

Prebuilt 2D sets, props and acting helpers for varied 9:16 Shorts. Module: `from techcm import stick_scenes as sc` (uses the live `stick` canvas). Build `Film(preset="shorts", finish="vibrant_stick")` before drawing or creating `Cam`.

```python
import techcm.stick_scenes as sc
FY = sc.FY()                         # int(H * .82) interior floor
GY = sc.GY()                         # int(H * .79) exterior feet line
sc.draw("study_desk", ctx, T, night=True)
st.person(ctx, 380, FY, 1.12, T, "hero", 1, "happy", **sc.act_typing(T), rim=sc.info("study_desk")["rim"])
```

`sc.info(name)` returns `kind` (`interior`/`exterior`), `rim`, valid `beds`, and `anchors` (world coordinates for the current canvas).

## Sets

| Name | Kind | Key anchors | Best beats | Beds |
|---|---|---|---|---|
| `bedroom` | interior | `seat`, `bed`, `center`, `left`, `right` | waking up, night talk, packing | `room`, `warm`, `night` |
| `study_desk` | interior | `seat` (380), `desk` (560, FY-180), `screen`, `exit` | typing, coding, online call, study | `room`, `warm` |
| `kitchen` | interior | `cook` (330), `counter` (430, FY-200), `fridge`, `center` | cooking, steam, family talk | `room`, `warm` |
| `living_room` | interior | `seat` (360), `tv` (860), `table`, `exit` | sofa talk, TV, reading, walk-by | `room`, `warm` |
| `cafe` | interior | `sit1` (300), `sit2` (700), `table1`, `table2`, `counter` | dates, interviews, dialogue | `room`, `warm` |
| `office_cubicle` | interior | `seat` (430), `desk`, `screen`, `exit` | work, chart review, boss talk | `room`, `warm` |
| `classroom` | interior | `teach` (840), `sit1` (300), `sit2` (620), `board` | lessons, exam worry, teaching | `room`, `warm` |
| `bus_stop` | exterior | `stand` (540), `bench`, `sign`, `exit` | waiting, arrival, goodbye | `street`, `wind` |
| `rooftop` | exterior | `stand` (540), `tank`, `door`, `edge` | thinking, sunset talk, city view | `wind`, `night` |
| `market_stall` | exterior | `vendor` (420), `buyer` (760), `stall` | festival shopping, bargaining, gifts | `street`, `warm` |

Interiors take `night=True|False`; exterior sets take `time="golden"|"festival"|"dusk"|"night"|...`. Props available inside sets: `monitor(mode="code"|"chart"|"call"|"off")`, `keyboard`, `pot`, `steam`, `pendant`, `shelf`, `plant`, `sofa`, `fridge`, `clock`, `tv`, `rug`.

## Actions (`sc.act_*`)

Actions return keyword dicts for `st.person(...)`. Caller keeps control of `mood`, `face`, `rim` and `hold`.

| Action | Returns | Use |
|---|---|---|
| `act_typing(t, seed=0)` | `sit`, alternating hands, `look` | desk work at `study_desk` / `office_cubicle` |
| `act_cook(t, seed=0)` | stirring near-side hand, look at pot | `kitchen` counter |
| `act_read(t, seed=0)` | `sit`, both hands up, look down | sofa/bed reading |
| `act_talk(t, mouth=None, seed=0)` | gesturing near hand, `mouth` | lip-synced speech |
| `act_listen(t, seed=0)` | subtle look drift, relaxed hand | listener in dialogue |
| `act_pace(t, t0=0, t1=4, x0=100, x1=300, steps=6)` | `x`, `walk` back and forth (pass `x=a["x"]` separately) | waiting, worry |
| `act_look_around(t, amp=.8, speed=1.3)` | `look` sweep | looking around a place |
| `act_wave(t)` | raised waving hand | hello/goodbye |
| `act_sit(t=None)` / `act_stand(t=None)` | `sit` bool | pose switches |
| `act_pickup(t, u=1.0)` | crouch + reach blend (`u` 0..1) | picking an object |
| `act_phone_call(t)` | `phone` hand + `hold=st.phone` | calls |

## Rig additions (`techcm.stick`)

- `person(..., mouth=None)`: `0..1` mouth openness override for audio lip sync; mood smile stays when closed. `talk=True` remains the procedural fallback.
- `umbrella(ctx, hx, hy, t, c, tilt, open_u=1.0)`: `open_u` 0 folded → 1 open. Animate with `ease_io(seg(t, t0, t1))` and raise the hand with `hand_pose`.
- `hand_pose(a, b, u)`: blend two `HANDS` keys or `(x, y)` offsets. Example smooth umbrella raise:
  `dict(r=st.hand_pose((70, 60), "hold_up", ease_io(seg(T, 10.7, 12.0))))`
- `walk_multi(t, [(t0, t1, x0, x1, steps), ...])`: multi-leg walk; `plants` merged for `step_cues`.
- `look_at(x, y, tx, ty, reach=260)`: clamped look vector toward a world point.
- `screen_glow(ctx, x, y, r, c, a, t)`: deterministic monitor/TV flicker.

## Lip sync workflow

```bash
python3 scripts/make_lipsync.py voice.mp3 --out lipsync.json   # or SKILL/scripts/... inside a bundle
```

`lipsync.json` holds `fps`, `duration`, `frame_count` and a normalized `mouth` array (RMS envelope, noise-gated, 3-frame smoothed). In a film:

```python
from techcm.lipsync import LipSync
LS = LipSync.load("lipsync.json")              # optional: guard with Path(...).exists()
t0 = 0.0                                       # time passed to film.voice(..., at=t0)
m = LS.at(T - t0) if 0 <= T - t0 < LS.duration else 0.0
st.person(ctx, x, FY, 1.12, T, "hero", 1, "happy", **sc.act_talk(T, mouth=m))
```

- Voice offset: `film.voice("voice.mp3", at=t0)` and `LS.at(T - t0)`.
- Multi-speaker: multiply by a speaker window with `m = LS.at(T) * speaker_curve(T, [(a, b), ...])` or `LS.at(T, window=[(a, b)])`.
- Fallback: when no voice exists, `talk=True` flaps procedurally.

## Camera and portrait rules

- Feet screen y = `960 + (foot_y - cy) * zoom`; keep ≤ ~1632 (0.85H) for Shorts UI.
- Interior wide/push: `cy 1120→1160`, `zoom 1.25→1.45`. Close-up: `cy 1200→1230`, `zoom 1.7→1.9`.
- Exterior wide/push: `cy 1080→1120`, `zoom 1.05→1.4`; close `cy 1130→1180`, `zoom 1.55→1.85`.
- Use `sc.info(name)["anchors"]` rather than hardcoding positions; keep `face` fixed per shot unless a cut changes it.
