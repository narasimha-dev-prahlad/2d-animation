# Style 4 - Empire (Ottoman-Empire kind history videos)

A living parchment map with real coastlines, where territory spreads like ink, armies march along arrows, battles slam down and the year rolls, cut with flat illustrated scenes of rulers, armies, forts, ships and cities in the same ink-and-wash palette. Modules: `from techcm import empire as em, geo`. Worked example: `examples/empire_demo.py`. Finish: `Film(finish="empire")`.

## The look (never changes)

- Aged paper, brown-black ink outlines (`em.INK`). Call `em.set_palette("vibrant")` *(default for YouTube)* for rich sapphire sea, sunlit parchment, royal crimson/emerald/gold, or `em.set_palette("classic")` for muted archival wash. Finish preset: `Film(finish="vibrant_empire")` (or `"empire"`).
- `basemap()` adds a subtle shallow turquoise coastal shelf glow for sharp mobile contrast. `title_card()` and `medallion()` include soft rim glow and portrait clamping.
- Type: `title` (Cinzel Decorative) for years and titles, `sc` small caps for places, italic `serif` for seas and dates.
- Every map frame has the atlas `em.frame`, and usually the `em.year_plate` top-left. Add `em.compass` on wide maps.
- Figures are paper cut-outs: simple shapes, one eye dot, clothing tells who they are. No portraits of real faces.
- Sound: `ink` as territory spreads, `pop` for cities, `swords` + `impact` for battles, `hooves`, `drums`, `horn`, `cannon`, bed `epic` low under everything, `wind` on maps, `battle` in fights.

## Map scenes

```python
cam = em.MapCam([(0, 31, 40, 26), (4, 30, 40.3, 15, "io")])      # (t, lon, lat, width in degrees, ease)

def scene(ctx, t, S):
    P = cam.proj(t)                                    # the projection for this frame
    em.parchment(ctx); em.basemap(ctx, P, t)           # paper, sea, real land, rivers
    em.sea_label(ctx, P, 34, 43.4, "BLACK SEA", 44)
    em.territory(ctx, P, RINGS, em.RED, u, origin=(lon, lat), t=t)     # u 0..1 spreads the ink from origin
    em.city(ctx, P, lon, lat, "Bursa", u, kind="dot"|"capital"|"fort", side="r"|"l"|"t"|"b")
    pts = em.route(ctx, P, [(lon, lat), ...], em.INK, u)               # campaign arrow; kind="dash" for sea routes / retreats
    em.marcher(ctx, pts, u, t, "horse"|"ship"|"banner")                # rides the tip of the arrow
    em.battle(ctx, P, lon, lat, t, t0, "VIENNA", 1683)
    em.frame(ctx); em.year_plate(ctx, int(lerp(1299, 1453, ease_io(u, 2))), label="BORDERS APPROXIMATE")
```

**Territory shapes (`RINGS`)** are lists of lon/lat polygons. Two ways, often mixed:
- Hand-made: `[[(lon, lat), (lon, lat), ...]]` with 6-15 points. Be generous over the sea: the fill is clipped to real land, so coasts are always exact. Look up the real extent first.
- From modern borders: `geo.region(["Turkey", "Greece", "Maharashtra", ...])` accepts country names and Indian state names (`geo.names()`, `geo.names("india_states")`). Good for a quick, recognisable shape; historical borders were never the same as modern ones, so always show `BORDERS APPROXIMATE`.
- Growth: draw the earlier stage fully and spread the next one over it from the conquering direction (`origin`). Decline: run `u` backwards, or spread a rival's colour over it.
- India is drawn with its official outline; `"Jammu and Kashmir and Ladakh"` is one state shape. Never redraw India's border by hand.

Other map parts: `em.title_card(ctx, title, sub, u, y, c)`, `em.medallion(ctx, x, y, r, u, role, name, sub, t)` (ruler portrait in a round frame), `em.compass`, `geo.rivers(P, names=["Ganges", "Indus"])`, `P.xy(lon, lat)`, `P.km(km)`.

Map camera: start wide to place the viewer (width 40-60 degrees), push in to the action (10-18), pull out for the peak. Moves ease `"io"`. One move per 4-6 seconds.

## Illustrated scenes

- `em.backdrop(ctx, t, mood="day"|"dawn"|"dusk"|"night"|"storm"|"interior", ground_y, ground, hills, cam_x)`.
- `em.figure(ctx, x, y, s, t, role, pose, flip, arm, skin, **overrides)` - feet at `(x, y)`, 260 px tall at `s=1`.
  - Roles: `sultan janissary soldier archer mughal maratha rajput chola british king knight mongol queen scholar peasant merchant`. Override any part: `coat="#..."`, `hat="turban"|"turban_big"|"pagri"|"bork"|"helmet"|"helm"|"crown"|"shako"|"fur"|"veil"|"cap"`, `weapon="spear"|"sword"|"musket"|"bow"|"scroll"|None`, `shield=True`, `beard="full"|"mous"|None`, `sash=`, `cape=`. New role: `em.ROLES["name"] = dict(...)`.
  - Poses: `stand walk raise point sit ride bow`. For `sit`, draw `em.throne(ctx, x, y)` first.
- `em.horse(ctx, x, y, s, t, gallop=0..1, flip, c, rider=dict(role=..., coat=...))`.
- `em.army(ctx, x, y, n, t, role, rows, gap, s, march, flip, banner=colour)`.
- `em.ship(ctx, x, y, s, t, kind="galley"|"dhow"|"galleon", flip)`, `em.cannon(ctx, x, y, s, t, fire_t, flip)`, `em.smoke(ctx, x, y, t, t0, s, drift, c)`.
- `em.fort(ctx, x, y, w, h, style="stone"|"red"|"desert"|"dark", towers, gate)`, `em.skyline(ctx, x, y, s, style="ottoman"|"mughal"|"temple"|"europe"|"town", c, a)`, `em.tent`, `em.throne`.
- `em.flag(ctx, x, y, s, t, c, emblem=None|"crescent"|"sun"|"stripe", shape="rect"|"swallow")`. No religious text on flags.

Scene staging: three depth planes with parallax (`backdrop` at `cam.apply(ctx, t, .3)`, skyline and fort at `.6`, figures at `1`), a slow push-in, and one event on a beat (the cannon fires, the gate opens, the rider arrives). Make the main figure large: `s` 0.8-1.3. Armies behind at 0.5-0.65.

## Structure and rhythm

- Alternate: map (where and when) -> scene (who and how) -> map (what changed). Never more than about 12 seconds on a map without a new event, and never two scenes in a row without returning to the map.
- 1 minute: 3 map sequences, 2 scenes. 3 minutes: 8-10 map sequences, 6-8 scenes, 2-3 medallions. 6 minutes: four chapters (origin, rise, peak, fall), each opening with a `title_card`.
- Every conquest follows the same four-step pattern so the viewer learns the grammar: arrow draws -> marcher rides -> battle slams -> ink spreads.
- Transitions between map and scene: `wipe` or `fade`. `iris` only for flashbacks.

## Care

- Dates, rulers, battles and extents are verified by search and sourced. Where historians disagree, say so in the narration.
- Never draw prophets, deities or holy figures as characters. Show places, objects, architecture, maps.
- Be even-handed about conquests and communities. No caricature; the same neutral figure style for every side.
- Casualties and massacres are stated soberly in the voice and never illustrated graphically.

## Check on the contact sheet

- [ ] Territory matches the researched extent for that year; `BORDERS APPROXIMATE` is on screen.
- [ ] City labels do not overlap each other, the year plate, a battle marker or a medallion.
- [ ] One colour per power, used consistently.
- [ ] Figures are large enough to read; nobody floats above the ground line.
- [ ] The year on screen equals the year being spoken.
- [ ] Something moves in every frame: ink edge, waves, flags, the camera.
