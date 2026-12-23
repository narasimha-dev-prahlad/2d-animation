# Build Guide — writing story.js for a new story

`template/` is a complete render project:

```
index.html        loads story.js (do not change)
engine.js         the 3D engine: world, water, camera, effects, capture (do not change)
story.js          THE ONLY FILE YOU WRITE per story
examples/pisa_story.js   second example (land world)
render.js         mixes SFX under the voice-over and renders the MP4
pauses.js         prints voice-over length and speech chunks
audio/voiceover.mp3      the user's MP3 (an example is included)
START_RENDER.bat / PREVIEW.bat / FIND_PAUSES.bat   one-click tools for Windows
vendor/           three.js (offline, no CDN needed)
```

## 1. Timing from the MP3
Run `node pauses.js` (or `FIND_PAUSES.bat`). You get the length and the speech chunks, e.g.:
```
VOICE-OVER LENGTH: 30.93 s -> use DURATION = 31.4
chunk 1: 0.00 - 1.11   ("In 1940,")
chunk 2: 1.32 - 3.15   ("this bridge tore itself apart…")
...
```
Match the script sentences to the chunks in order (one sentence can span 2 chunks where it has a comma or "…"). Then put a beat time in `T` for:
- every flash: the START of the word it refers to (estimate inside the chunk at ~2.5 words/s)
- every destruction: on the verb ("snapped", "sank", "collapsed")
- every build: start right after the sentence begins and finish before it ends
- the arrow: during the last sentence, fading out 0.5 s before the end.

## 2. story.js skeleton
```js
import { THREE, clamp, smooth, ease, lerp, popIn, popOut, scene, buildWorld, riverValley, meadow, seaIslands,
  setFoam, MAT, shadowed, box, cyl, add, beams, beam, HIDE, unitBox, makeStripGeo, deformStrip, growClipX,
  flash, RED, ORANGE, YELLOW, PINK, cars, makeBoat, makeTree, makeHouse, windStreaks, splashes,
  cameraPath, pol, drawArrow, whiteFlash, start, setMood, terrainHeight } from './engine.js';

const DURATION = 0;                 // MP3 length + 0.5
const T = { HOOK_END: 0, ... };     // beat times from the pauses

buildWorld({ terrain: riverValley({ shoreX: 86 }) });   // or meadow() / seaIslands({islands:[...]}), water:false for dry land
// build objects here (y = up, water surface at y = 0; riverValley land is at about y = 2–9)
cameraPath([[0, pol(150, 40, 20), [0, 12, 0]], /* ... */ [DURATION, pol(60, -30, 6), [0, 8, 0]]]);
function update(t) { /* set every object's state as a pure function of t */ }
function overlay(t) { whiteFlash(t, T.HOOK_END); drawArrow(t, k => new THREE.Vector3(...), T.ARROW_IN, T.ARROW_OUT); }
start({ duration: DURATION, update, overlay, sfx: [ /* cues */ ] });
```

## 3. Engine cheat-sheet
| Need | Use |
|---|---|
| World with a river along Z | `riverValley({ shoreX, road, roadY, mountains })`, land at \|x\| > shoreX |
| Dry land / meadow | `meadow({ flatRadius, baseY })` + `buildWorld({ water:false })`, ground at y = 3 |
| Sea with islands | `seaIslands({ islands: [[x, z, radius, height]] })` |
| Sunset / night | `buildWorld({ mood: 'sunset' })`; keep it bright enough to read |
| Box / cylinder at a spot | `add(box(w,h,d,MAT.concrete), x, yCenter, z)`, `add(cyl(rTop,rBot,h,mat), x,y,z)` |
| Material you can flash | `const m = MAT.color('#eef0f1')`, then in update `flash(m, t, [[T.X, RED]], '#eef0f1')` |
| Road / deck / wall / canal profile | `makeStripGeo(x0, x1, segs, strips, baseY)` + `deformStrip(mesh, fn)` to bend or twist |
| Many thin parts (truss, scaffold, cables) | `beams([[p0, p1, thick], ...]).update((b,i) => grow0to1)` |
| Grow a surface outward from points | `const g = growClipX(mat, [x1, x2]); g.value = radius` |
| Grow / remove a whole object | `obj.scale.setScalar(Math.max(0.001, popIn(t, t0) * popOut(t, t1)))` |
| Sink | `obj.position.y = baseY - 15 * ease((t - t0) / 0.7)`, plus `setFoam(x, z, amount)` |
| Fall with a hinge | build the matrix: translate(hinge) · rotZ(a) · translate(-hinge) · drop (see story.js `pieceMatrix`) |
| Splash / dust | `const s = splashes([{ t, x0, x1, n: 400, y: 0 }]); s.update(t)` |
| Traffic | `const c = cars({ y: (x, t) => deckY }); c.update(t, scale)` |
| Ship | `const b = makeBoat(); b.position.set(x, 0, z); b.rotation.y = ...` (rock it with a small sin) |
| Wind / current | `const w = windStreaks({...}); w.update(t, level, (x, y, z, t) => bentY)` |
| Red arrow | `drawArrow(t, k => pointOnPath, tIn, tOut, size)` in overlay |
| Ground height under a point | `terrainHeight(x, z)` |

Units: 1 unit ≈ 1 m-ish (toy scale). A car is 3.2 long, a big bridge span about 100, towers about 45 tall. Keep the main subject within about 120 × 60 units so the camera can frame it.

## 4. Camera recipe
1. Hook keyframe: close or low, looking at the dramatic thing (often up at towers against the sky), then tilt or push in within 2 s.
2. Normal beat: a 3/4 view, distance about 1.3 × the subject size.
3. Problem beat: the angle that shows the cause best (end-on for wind, low over the water for a boat, high for a flood).
4. Destroy beat: follow the falling part, aim slightly below it, keep the camera moving.
5. Rebuild beat: WIDE, so every growth point is in frame.
6. Reveal: orbit 40–90° around the result.
7. Final: low side close-up on the key detail, where the arrow appears.
Keyframes every 2–3 s. Each keyframe changes the angle by 10–40° and the distance by under 30%. Last keyframe time = DURATION.

## 5. SFX cue list (mixed automatically under the MP3)
`wind {from,to,level}` · `groan {from,to}` (metal stress) · `rumble {at,dur}` · `crack {at}` · `thump {at}` · `splash {at}` · `whoosh {at}` · `ding {at}` (on every flash) · `clank {from,to}` (building)

## 6. Quality checklist (check stills before the full render)
- [ ] The first frame is already interesting (no empty sky, no blank water).
- [ ] The subject is fully in frame at every beat; the camera never goes inside an object or under the ground.
- [ ] Every flash lands on its word; every destruction lands on its verb.
- [ ] No pop-in of objects unless it's a deliberate grow; nothing floats.
- [ ] Old parts are hidden after they're destroyed; new parts are hidden before they grow.
- [ ] Water reflections and white streaks are visible; colours are bright, not washed out.
- [ ] `DURATION` ≥ MP3 length; the last 0.5 s is calm.
- [ ] Render time on PC: about 1 frame per 0.1–0.5 s with a GPU (30 s video ≈ 2–8 min).
