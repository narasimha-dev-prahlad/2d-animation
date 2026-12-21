# Style 2 - Documentary (evidence board)

One continuous camera gliding over a big board of pinned evidence, with red marks that land on the spoken words, plus screen beats and a vintage silent-film insert. Modules: `from techcm import board as bd, vintage as vt`. Worked example: `examples/documentary_demo.py`. Finish: `Film(finish=dict(FINISH["board"], post=bd.glitch_post([end_title_time])))`.

## Grammar (always)

- **One continuous camera** over one board. Pushes, pulls, pans, slight tilts. No hard cuts, except planned world changes: iris into and out of a vintage insert, and the glitch into the end title.
- **One accent colour, red `#D0312D`**, used only for meaning: circles, underlines, strings, pins, stamps, leader lines, the end title.
- **Cards** sit at small angles (2-8 degrees) with soft shadows and cream borders. They slide in, overshoot and settle.
- **Marks are synced to the voice**: a circle or underline draws in 10-15 frames and finishes on the word.
- **Two type voices**: typewriter/mono for labels and the "official story", serif/title for years, names and the truth.
- **Texture**: grain, vignette, a slow hand-held drift.

## Surfaces

| `Board("...")` | Look | Use for |
|---|---|---|
| `map` + `region=(lon0, lat0, lon1, lat1)` | Dark teal with a real map laid in | Events across places; `B.geo(lon, lat)` gives board positions for pins and strings |
| `cork` / `cork_warm` | Classic or brighter sunlit corkboard | Crime, investigations |
| `paper` / `paper_bright` | Cream or crisp warm grid paper | News, politics, business scandals |
| `dossier` / `dossier_navy` | Charcoal or rich midnight navy | Biographies, spy files |
| `chalk` | Green-black | Conspiracies, cold cases |
| `slate_teal` | Luminous teal slate | Global/maritime mysteries |
| `digital` | Near black grid | Tech, cyber, the modern turn |

Use `Film(finish="vibrant_board")` and `grade="warm"` or `"color"` on picture cards for richer YouTube visuals (keep `grade=True` / `"silver"` for strict archival prints). All surfaces include a soft overhead desk-lamp spotlight, and screen-space `tag()` labels auto-clamp inside viewport margins.

## Building the board

The board is a 5000 x 4100 world. Lay it out on paper first: 8-14 cards for a minute, 20-30 for three minutes (spread over the whole world, about 900 units apart), more boards or a second surface for six minutes.

```python
B = bd.Board("cork", finale=T.at("sab jude hue the"))      # finale = when every tag returns for the network reveal
p = B.card("photo", 1300, 1500, 520, rot=-5, t0=..., image="user_photo.jpg")      # or draw=fn(ctx, w, h), or hat="fedora" silhouette
d = B.card("doc", 3350, 1250, 720, rot=3, t0=..., title="CONFIDENTIAL", date="14 AUG 1947", lines=["...", "..."])
n = B.card("news", 3500, 2950, 640, t0=..., date="THE DAILY RECORD", headline="...", lines=["..."], h=600)
s = B.card("note", 1500, 3050, 420, t0=..., lines=["Who had", "the key?"], pin="tape")
B.tag(p, "CODENAME: FOX", t0, offset=(90, -60))            # typed tape label with a red leader line
B.circle(d, 1, t0, phrase="midnight")                      # exact: measured from the card's own text
B.underline(d, 2, t0, phrase="Do not inform Delhi")        # kind="hi" = yellow highlighter swipe
B.string(p, d, t0, ub=(-.5, 0))                            # red thread; ua/ub choose the anchor on each card
B.stamp(n, "UNSOLVED", t0, u=(.1, .27))                    # u = where on the card, -0.5..0.5 each way
B.route([pointA, pointB, pointC], t0, dur)                 # dashed path across the board
cam = B.cam([(t, x, y, zoom, rot_deg, "io"), ...])         # zoom .34 shows the whole board; 1.2-1.5 for a card close-up
# in the scene:  B.draw(ctx, S.T, cam, dim=0..1)
```

Card kinds: `photo`, `polaroid` (with `caption=`), `doc`, `note`, `news`, `map`. Picture cards take `image=` (a file the user supplied or you generated), or `draw=` (a function that paints the picture area: an empire-kit figure, a skyline, a ship, a small map), or nothing (an anonymous silhouette; `hat="fedora"|"cap"|"turban"`). Pictures are graded like old silver prints automatically.

**Precision rule: never guess coordinates for a mark.** Text marks come from `B.circle(card, line, phrase=...)` and `B.underline(...)`, which read the card's real layout. Strings and pins use `card.anchor(u, v)` (`(0, -.46)` top pin, `(.5, 0)` right edge, `(-.5, 0)` left edge) so a thread never crosses a face or a headline. Map pins come from `B.geo(lon, lat)`.

**Real people:** only photos the user supplied and has the right to use. Otherwise a silhouette, an illustrated figure, or a generated period-style image that is not a likeness of a real person. Never fetch a person's photo from the web.

## Beat recipes

| Beat | How |
|---|---|
| YEAR_CARD | `bd.year_card(ctx, 1947, t, t0, dur, sub)` over `B.draw(..., dim=.9)`; sound `boom` + `riser` |
| REVEAL_PHOTO | card `t0` + a camera key that arrives 0.3 s later, then a slow push; `whoosh` + `paper` |
| NAME_TAG | `B.tag(...)`; `keys(n=len(label))` |
| DOC_FOCUS | whip the camera to a document, then `B.circle` on the key phrase; `scratch` |
| HIGHLIGHT_LINE | `B.underline(..., kind="hi")` |
| CONNECT | `B.string(a, b, t0)`; `swish` |
| STAMP | `B.stamp(...)` + `cam.shake(t0, 14, .4)`; `stamp`. One or two per video |
| VINTAGE INSERT | a `@vt.silent()` scene entered with `trans="iris"`, then `vt.intertitle(...)`, then iris back |
| NETWORK_REVEAL | camera pulls out to zoom .34-.4; all tags return at `finale` |
| THESIS | `bd.thesis(ctx, "what people believed", "what was true", t, t0, dur)` |
| TITLE_GLITCH | `bd.end_title(ctx, "TITLE", t, t0, sub)` + `glitch_post([t0])`; `glitch` + `boom` |

Pacing: holds of 3-5 s early, faster toward the climax. Camera keys come in pairs: a short move (0.8-1.2 s, `"io"`) then a long slow drift.

## Vintage silent-film insert

For the dramatic moment no photo exists for. Draw the action with the empire kit (`em.backdrop`, `em.figure`, `em.horse`, `em.ship`, `em.fort`, maps) or stick figures, wrapped in `@vt.silent()`: it plays on twos in sepia with flicker, scratches, dust, gate weave and a heavy vignette. Use `@vt.silent(fps=30)` for one impact moment. Follow it with `vt.intertitle(ctx, ["Line one,", "line two."], t)`. Sound: bed `projector`, other effects at half gain. Keep it non-graphic: a flash, smoke, a silhouette, the intertitle.

## Check on the contact sheet

- [ ] Every circle hugs its words with breathing room; every underline sits just under the baseline.
- [ ] No tag, stamp or string covers a face, a headline or another tag, at the zoom where it appears.
- [ ] Card close-ups fill 40-60% of the frame and their text is readable.
- [ ] Red appears only on marks.
- [ ] The camera is moving in every still pair you compare.
- [ ] Insert boundaries are clean: iris fully closed at the cut.
