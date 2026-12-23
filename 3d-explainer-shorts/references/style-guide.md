# Style Guide — "Three D Series" 3D explainer look (analysed frame by frame)

Reference: "Why This Bridge Has No Pillars in the River (3D Animation)", a 24 s vertical Short, 720×1280, 30 fps, with **zero cuts**.

## 1. Story structure (5 beats)
| Beat | Share of video | What happens |
|---|---|---|
| Hook | first 2–4 s | Something impossible or dramatic is ALREADY happening (pillars hanging in the sky, a bridge twisting). The camera tilts or pushes into it. |
| Normal | ~15% | The ordinary version works: a bridge with cars, a tower standing, ships sailing. |
| Problem | ~20% | The cause appears (a boat, wind, soft soil, a flood). The guilty part **flashes red**. |
| Destroy | ~15% | The weak version fails: shrinks, sinks, snaps, falls into foam, or the boat sinks. Then a short calm pause on the empty scene. |
| Fix + reveal | ~35% | The better design **grows in piece by piece** with a little overshoot, the key part **flashes orange**, then a slow reveal orbit and a final angle with the **red arrow** sliding along the key detail. |

## 2. Camera (the most important part)
- One virtual drone that **never stops and never cuts**. Speed is slow and smooth, easing in and out between keyframes (Hermite spline in `engine.js cameraPath`).
- It combines three moves:
  - **tilt** (sky → subject at the start)
  - **truck/pan** (follow the moving thing, e.g. the boat or the falling piece)
  - **orbit** (circle the finished structure during the reveal)
- Height: usually a little above the structure (deck height ×1.5 to ×4), looking slightly down at a 3/4 angle. The final shot often drops LOW and to the side, close to the key detail.
- Vertical frame: the subject sits in the middle band, water/ground fills the bottom 40–55%, sky and hills the top.
- Use `pol(distance, angle°, height)` keyframes around the subject. Distance 110–170 for big structures (span ~100 units), 50–90 for single buildings. Angle 0° = front (+Z); move 20–60° between keyframes for a gentle orbit.
- Hard rule: every important object is fully in frame at its key moment, never cut in half by the frame edge.

## 3. How things move (the animation language)
| Effect | How | Engine tool |
|---|---|---|
| Grow in | scale 0 → 1 with a ~10% overshoot over 0.3–0.5 s, piece by piece outward from a source (a tower, the ground, one end) | `popIn(t, t0, dur)`, `beams().update(growFn)`, `growClipX()` |
| Shrink away / sink | scale → 0 or slide down into the water/ground over 0.3–0.7 s, with white foam | `popOut()`, move `position.y`, `setFoam()` |
| Colour flash | the whole object turns ONE solid colour for 0.25–0.3 s, then back. No text needed. | `flash(mat, t, [[t0, RED]], baseHex)` |
| Snap / fall | hinge rotation plus gravity drop, then a splash burst and foam patch | matrix per piece, `splashes()` |
| Wiggle props | cars slide along lanes, a boat rocks and leaves a wake, waves keep moving | `cars()`, `makeBoat()`, water shader |
| Flow | white streaks show wind or water current, bending around obstacles | `windStreaks().update(t, level, bendFn)` |
| Pointer | a red 2D arrow slides along a 3D path and fades out at the end | `drawArrow()` |
| Rewind | after the hook: a white flash, motion runs backwards fast, then calm | `whiteFlash()`, time-reversed phase |

## 4. Design of everything
- **Light:** clear midday sun from the upper left, soft shadows, a sky gradient from deep blue at the top to pale blue at the horizon. Neutral tone mapping (saturated, not washed out).
- **Water:** bright cyan-blue to deep blue, soft reflections of white structures, white wispy streaks along the current, a sun glint. Foam patches where things hit the water.
- **Land:** grassy green with lighter dry patches, one big hill behind the subject, distant hills with a gap of open sea on the horizon.
- **Structures:** clean white or light-grey "concrete", simple shapes (boxes, cylinders, tubes), flared caps on pillars, thin railings. No grime, no text, no logos.
- **Props:** tiny and simplified. Low-detail cars in red/blue/white/black/yellow, a steamboat (brown hull, white cabin, yellow funnel), cone trees, box houses with red roofs.
- **Colours with meaning:** RED = the problem or cause, ORANGE = the fix or key part, YELLOW/PINK = a secondary thing to notice. Use one flash per idea, timed to the word in the voice-over.
- **Audio:** the voice-over drives everything. Under it sits a soft bed (wind or water) plus hits (crack, thump, splash) and small dings on flashes. The SFX stay clearly quieter than the voice.

## 5. What stories fit
A good story has a **physical cause you can show with shapes** and a **clever design answer**:
- Engineering "why" stories: bridges, dams, canals, locks, tunnels, towers, skyscrapers, lighthouses, harbours, roads, railways.
- Geography "why" stories: a city built on water, an island that moved, a river that changed course, a border drawn on a river.
- Disasters and their fixes: collapses, floods, sinkings, and the redesign that followed.

Stories that DON'T fit: anything that needs faces, talking characters, text-heavy data or charts, or abstract topics. Turn those into the closest physical "why" version instead.

## 6. Do / Don't
- DO keep one world for the whole video and change things inside it.
- DO time every flash and every collapse to the exact word.
- DO leave a 0.5–1 s calm moment after the destruction, before the rebuild.
- DON'T cut, fade to black, add captions or titles, or add music that fights the voice.
- DON'T let the camera fly through objects or the ground, or show the edge of the world.
- DON'T make it night-only. Day is the default; sunset or night only if the story needs it, and keep everything clearly visible.
