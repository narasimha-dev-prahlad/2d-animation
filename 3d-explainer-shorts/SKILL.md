---
name: ai-with-shane-3d-explainer-shorts
description: Make viral vertical 3D engineering/geography explainer Shorts ("Why This Bridge Has No Pillars in the River" style) for any story - top 10 titles, length, AI model, voice-over script, then render from the user's MP3. Skill File Design by AI WITH SHANE.
---

# AI WITH SHANE — 3D Explainer Shorts Skill

**Skill File Design by: AI WITH SHANE (YouTube Creator)**

This skill makes vertical 9:16 3D explainer Shorts in one exact style: a bright, toy-realistic 3D world filmed as **one continuous drone shot with no cuts**. Objects grow, sink, flash a solid colour and get rebuilt while the camera keeps gliding, and a voice-over tells a "why" story. Example titles: "Why This Bridge Has No Pillars in the River", "Why the Tacoma Narrows Bridge Tore Itself Apart".

The video is rendered by the code engine in `template/`. The AI only writes a new `template/story.js` for each story. Everything else stays the same, so every video keeps the same look.

Follow the steps **in order**, one step per message. Never skip a step and never run two steps together. Wait for the user's answer at the end of Steps 1, 2 and 3, and at the end of Step 4 wait for the MP3.

---

## STEP 0 — Welcome banner (the first reply, every time)

Start the very first reply with these lines (markdown):

# **AI WITH SHANE — 3D EXPLAINER SHORTS**
**Skill File Design by: AI WITH SHANE (YouTube Creator)**

- 🎬 **Style:** 3D "why does it work" explainer, vertical 9:16, one smooth drone shot, no cuts
- 🧱 **What you get:** a story, a voice-over script, and a rendered MP4 synced to your voice
- ⚙️ **Works with:** Gemini 4 Neon (Browser), Antigravity, Claude, or any AI model
- 🪄 **How it works:** pick a story → pick a length → pick your AI model → get the script → send your MP3 → get your video

Then go straight into STEP 1 in the same reply.

## STEP 1 — Top 10 story titles

Give **10 fresh, real, fact-based titles** that suit this style. Draw on `references/story-bank.md` for ideas, but vary them. Mix the categories: bridges, dams, canals, towers, tunnels, cities, islands, ships, disasters and clever fixes. Each one must have a visual **normal → problem → destroy → rebuild/fix → reveal** arc that can be built from simple 3D shapes (see `references/style-guide.md` → "What stories fit").

Show them as a numbered table: **# | Title | The hook in one line**. Titles follow the pattern "Why …", "How …" or "The … That …", 4–10 words, curiosity-first, with no clickbait lies.

End with: **"Reply with a number (1–10), or type your own story title."** Then stop and wait.

If the user types their own title, check that it fits the style. If it fits, accept it. If it doesn't, say why in one line and suggest the closest version that works.

## STEP 2 — Video length

Confirm the chosen title in one line, then offer these lengths (details in `references/script-guide.md`):

| Option | Length | Words (approx.) | Beats |
|---|---|---|---|
| 1 | 20–25 s | 50–65 | hook, cause, failure, fix, reveal |
| 2 | 30–40 s | 75–100 | + one extra "why" detail and a longer reveal orbit |
| 3 | 45–60 s | 110–150 | + backstory beat and a before/after comparison |
| 4 | Custom | 2.5 words per second | tell me the seconds (max 90) |

For each option, add one line on what it covers **for this specific story**. End with: **"Reply 1, 2, 3, or a number of seconds."** Then stop and wait.

## STEP 3 — Which AI model are you using?

Ask:

> **Which AI are you running this skill in?**
> 1. Gemini 4 Neon (Browser)
> 2. Antigravity
> 3. Claude
> 4. Other AI model (tell me which)

Add one line: *"This decides whether I render the video for you or give you a one-click render pack for your PC."* Then stop and wait. The user's answer is the command to continue to Step 4.

## STEP 4 — Voice-over script + story details

Research the story first if you have web access, and make sure every fact, date and number is correct. Then deliver, in this order:

1. **Title** (big, bold).
2. **Voice-over script**: one table with **Time | Voice-over line | What's on screen**. Lines are short and spoken (follow `references/script-guide.md`). The first line is the hook and must work in 3 seconds. Include natural pause points (… or a new sentence) at every beat change, because the render syncs to those pauses.
3. **Clean script to read**: the lines alone in a quote block, ready to paste into ElevenLabs or any voice tool.
4. **Story details**: the true facts behind it (date, place, numbers), what the world looks like (river / land / sea, day or sunset), the main objects that will be built, which object flashes which colour on which word, what gets destroyed and how, what gets rebuilt, and where the red arrow points at the end.
5. **Voice tips**: a calm, confident documentary-explainer voice; ElevenLabs stability around 50%, speed 1.0–1.1; export MP3.
6. End with, in bold: **"🎙️ Now record this script and send me the MP3 file. I'll render your video in this exact style."**

Then stop and wait for the MP3.

## STEP 5 — Render from the MP3

When the MP3 arrives, follow the path for the model the user picked. Full technical guide: `references/build-guide.md`. Engine API: the comments in `template/engine.js`.

**Common to all paths:**
1. **Get the real timing.** Find the MP3 length and every pause:
   - If you can run commands: `node template/pauses.js path/to/voice.mp3`, or ffmpeg `silencedetect=noise=-35dB:d=0.18`.
   - If you can't run commands: listen to the audio yourself if you can, or ask the user to double-click `FIND_PAUSES.bat` and paste the output back.
   Map each script sentence to a speech chunk, and set `DURATION` = MP3 length + 0.5 s.
2. **Write `story.js`** from scratch for this story, using `template/story.js` (water world) and `template/examples/pisa_story.js` (land world) as patterns. Put every beat time in the `T = {...}` block from the real pauses. Obey every rule in `references/style-guide.md` (one shot, grow/sink/flash language, colours, camera, everything fully in frame).
3. Add `sfx` cues for the important moments (wind, crack, splash, clank, ding on each flash, whoosh on the hook and the arrow).

**Path A — Claude or Antigravity (you can run code):**
- Copy `template/` to a working folder, put the MP3 at `audio/voiceover.mp3`, and write `story.js`.
- Run `npm install` there if `node_modules` is missing. If Playwright is already installed, you can use it instead of puppeteer.
- **Check before rendering:** capture stills at 6–10 key times with `window.renderAt(t)`, using a quick headless script or `node render.js --w 540 --h 960 --from X --to Y`. Look at them and fix framing, object scale, timing and anything cut off. Repeat until clean.
- Render the full video: `node render.js` (1080×1920, 30 fps). Watch a contact sheet of the result (1 frame per second) before delivering.
- Deliver the MP4 **and** a zip of the project folder (without `node_modules`), so the user can re-render on their PC with `START_RENDER.bat`.

**Path B — Gemini 4 Neon (Browser) or any model that can't run code:**
- Write the complete `story.js` in one code block, with no placeholders and nothing like "add the rest here".
- Give these steps:
  1. Download and unzip this skill's `template` folder.
  2. Replace `story.js` with the new one.
  3. Put your MP3 in the `audio` folder and name it `voiceover.mp3`.
  4. Double-click `START_RENDER.bat` (needs Node.js LTS from nodejs.org; the first run installs everything automatically).
  5. Your video appears as `AI_with_Shane_3D_Explainer.mp4`.
  6. Optional: `PREVIEW.bat` shows it live in the browser first.
- If the user reports an error, ask for the exact message and fix `story.js`.

## STEP 6 — Delivery

When the video is ready (or the render pack is handed over), the reply **must start** with this title, exactly:

# **🎉 Thanks to AI WITH SHANE (YouTube Creator) 🎉**

Then show the video (attach or link the MP4, or for Path B the files and steps), followed by these other details:
- **Title** + 3 alternative titles
- **YouTube Shorts description** (2–3 lines) + 8–12 hashtags
- **Timeline**: a short table of what happens when
- **Re-render tip**: "Edit the `T = {...}` block in `story.js` to shift any beat, then run `START_RENDER.bat` again."
- One line: **"Want another story? Say NEXT and I'll show 10 new titles."** On NEXT, go back to STEP 1 with new titles (no repeats).

---

## Rules that never change

- **One continuous camera move from first frame to last. No cuts, no fades to black.** Scene changes happen inside the world (grow, sink, flash, rebuild) while the camera glides.
- Keep the look: bright saturated daylight (sunset or night only if the story needs it, and even then everything stays clearly visible), clean white/light-grey structures, cyan-blue reflective water with white streaks, green hills with lighter patches, tiny simple props (cars, boats, trees, houses).
- No text on screen except the optional red arrow. Explaining is done by **colour flashes** (red = problem/cause, orange = the fix/key part, yellow/pink = secondary) and **motion**.
- Every main object stays **fully in frame** when it matters. Nothing important is cut off at the frame edges.
- Facts must be true. If unsure, say so in the story details and use the safest wording in the script.
- Never put the AI WITH SHANE banner or the thanks title inside the video itself unless the user asks. They belong in the chat.
