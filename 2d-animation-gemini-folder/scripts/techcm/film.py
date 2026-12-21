"""Film: scenes on a timeline -> stills, storyboard, chunked parallel render, sound mix and final MP4.

A film file builds a Film, adds scenes and sound cues, then calls film.run(). Commands:
  python film.py stills 2,5.5,9        -> stills/*.png + sheet.png   (check before rendering)
  python film.py storyboard            -> one frame per scene + storyboard.png
  python film.py render [--jobs N] [--chunk 8] [--redo 12-20] [--fresh] [--crf 19] [--profile youtube|fast|small] -> silent.mp4
  python film.py audio                 -> audio.wav
  python film.py thumb [--at SEC] [--title "TITLE"] [--sub "SUB"] [--out thumbnail.jpg]
  python film.py srt [--timing timing.json] [--out captions.srt]
  python film.py chapters [--out chapters.txt]
  python film.py all [--out x.mp4]     -> render + audio + final MP4 + qc_sheet.jpg
Rendering is resumable: every chunk is its own file, so running the same command again continues.
"""
import json, math, os, re, shutil, subprocess, sys, time
from multiprocessing import get_context
from pathlib import Path

from . import core as C
from .core import W, H, cairo


def ffmpeg():
    f = shutil.which("ffmpeg")
    if f: return f
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        sys.exit("ffmpeg not found")


class Scene:
    def __init__(self, t0, t1, fn, name, trans, td):
        self.t0, self.t1, self.fn, self.name, self.trans, self.td = t0, t1, fn, name, trans, td
        self.dur = t1 - t0; self.u = 0.0; self.T = 0.0; self.fi = 0


PROFILES = dict(
    youtube=dict(preset="medium", crf=19, maxrate="12M", bufsize="24M",
                 vf="scale=out_color_matrix=bt709",
                 extra=("-profile:v", "high", "-bf", "2", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709")),
    fast=dict(preset="veryfast", crf=22, maxrate="6M", bufsize="12M", vf=None, extra=()),
    small=dict(preset="veryfast", crf=26, maxrate="4M", bufsize="8M", vf=None, extra=()),
)


class Film:
    def __init__(self, dur=None, fps=30, finish="clean", bg="#000000", fade_in=0.4, fade_out=0.6, workdir=None, preset=None, size=None):
        if preset:
            if preset not in C.CANVAS_PRESETS: raise KeyError(f"unknown preset '{preset}'. Have: {sorted(C.CANVAS_PRESETS)}")
            C.set_canvas(*C.CANVAS_PRESETS[preset], fps=fps)
        elif size:
            C.set_canvas(size[0], size[1], fps=fps)
        self.fps, self.bg, self.fade_in, self.fade_out = fps, bg, fade_in, fade_out
        self.finish = dict(C.FINISH[finish]) if isinstance(finish, str) else dict(finish)
        self.scenes, self.overlays, self.cues, self.beds, self.voice_file = [], [], [], [], None
        self._dur = dur; self.music = None; self.voice_at = 0.0; self.voice_gain = 0.0; self.crf = 19; self.profile = "youtube"
        self.dir = Path(workdir or Path(sys.argv[0]).resolve().parent)

    # ---- building
    def scene(self, t0, t1, fn=None, name=None, trans="cut", td=0.5):
        """Add a scene. fn(ctx, t, S): t = seconds since the scene began, S.u = 0..1, S.T = film time.
        trans is how this scene ARRIVES: cut | fade | dip | white | whip | whipr | push | wipe | iris | zoom."""
        def add(f):
            self.scenes.append(Scene(t0, t1, f, name or f.__name__, trans, td)); self.scenes.sort(key=lambda s: s.t0); return f
        return add(fn) if fn else add

    def overlay(self, fn):
        """fn(ctx, T, fi) drawn over every frame before the finish (HUD chrome, watermark-free labels)."""
        self.overlays.append(fn); return fn

    def cue(self, t, name, **kw):
        """Sound effect on the picture's clock. Names are the recipes in audio.py (whoosh, impact, stamp, ...)."""
        self.cues.append((t, name, kw)); return self

    def bed(self, name, t0=0.0, t1=None, gain=1.0, **kw):
        """Ambience or music bed between t0 and t1."""
        self.beds.append((name, t0, t1, gain, kw)); return self

    def voice(self, path, at=0.0, gain_db=0.0):
        self.voice_file, self.voice_at, self.voice_gain = str(path), at, gain_db; return self

    def music_file(self, path, t0=0.0, gain=0.25):
        """A music track the user uploaded, mixed under everything."""
        self.music = (str(path), t0, gain); return self

    @property
    def dur(self):
        return self._dur if self._dur else max(s.t1 for s in self.scenes)

    @property
    def frames(self):
        return int(round(self.dur * self.fps))

    # ---- drawing one frame
    def _draw_scene(self, ctx, s, T, fi):
        s.T, s.fi = T, fi; lt = T - s.t0; s.u = C.clamp(lt / s.dur) if s.dur else 0
        ctx.save(); s.fn(ctx, lt, s); ctx.restore()

    def frame(self, fi):
        T = fi / self.fps
        surf, ctx = C.layer(W, H, alpha=False)
        C.src(ctx, self.bg); ctx.paint()
        idx = max((i for i, s in enumerate(self.scenes) if s.t0 <= T), default=0)
        s = self.scenes[idx]; lt = T - s.t0
        if idx > 0 and s.trans != "cut" and lt < s.td:
            p = self.scenes[idx - 1]; u = lt / s.td
            a_s, a = C.layer(W, H, alpha=False); C.src(a, self.bg); a.paint(); self._draw_scene(a, s, T, fi)
            b_s, b = C.layer(W, H, alpha=False); C.src(b, self.bg); b.paint(); self._draw_scene(b, p, T, fi)
            self._transition(ctx, s.trans, u, b_s, a_s)
        else:
            self._draw_scene(ctx, s, T, fi)
        for o in self.overlays:
            ctx.save(); o(ctx, T, fi); ctx.restore()
        f = self.finish
        if f.get("bloom"): C.bloom(ctx, surf, f["bloom"])
        if f.get("tint"): C.grade(ctx, *f["tint"])
        if f.get("vignette"): C.vignette(ctx, f["vignette"])
        if f.get("grain"): C.grain(ctx, fi, f["grain"])
        if f.get("post"): f["post"](ctx, surf, T, fi)
        if any(f.get(k, d) != d for k, d in (("sat", 1.0), ("contrast", 1.0), ("brightness", 0.0), ("warmth", 0.0))):
            C.color_grade(surf, f.get("sat", 1.0), f.get("contrast", 1.0), f.get("brightness", 0.0), f.get("warmth", 0.0))
        k = min(C.seg(T, 0, self.fade_in) if self.fade_in else 1, C.seg(self.dur - T, 0, self.fade_out) if self.fade_out else 1)
        if k < 1: C.flash(ctx, 1 - C.smooth(k), "#000000")
        return surf

    def _transition(self, ctx, kind, u, B, A):
        e = C.ease_io(u, 3)
        if kind == "fade":
            C.paint(ctx, B); C.paint(ctx, A, a=C.smooth(u))
        elif kind in ("dip", "white"):
            col = "#000000" if kind == "dip" else "#ffffff"
            C.paint(ctx, B if u < .5 else A); C.flash(ctx, 1 - abs(2 * u - 1) ** 1.5, col)
        elif kind in ("whip", "whipr", "push"):
            d = -1 if kind == "whipr" else 1; off = e * W * d
            for k in range(1 if kind == "push" else 5):       # stacked offsets = motion smear
                sm = (k - 2) * 26 * math.sin(math.pi * u) if kind != "push" else 0
                al = 1 if k == 0 else .32
                C.paint(ctx, B, -off + sm, 0, al); C.paint(ctx, A, (W * d) - off + sm, 0, al)
        elif kind == "wipe":
            C.paint(ctx, B); x = -200 + (W + 400) * e
            ctx.save(); ctx.set_source_surface(A, 0, 0)
            ctx.mask(C.lin(x - 200, 0, x, 0, [(0, "#000", 1), (1, "#000", 0)])); ctx.restore()
        elif kind == "iris":
            R = math.hypot(W, H) / 2
            if u < .5:
                C.paint(ctx, B); r = R * (1 - C.ease_io(u * 2))
            else:
                C.paint(ctx, A); r = R * C.ease_io(u * 2 - 1)
            ctx.save(); ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ctx.rectangle(0, 0, W, H)
            C.ell(ctx, W / 2, H / 2, max(r, .5), max(r, .5)); C.fill(ctx, "#000000"); ctx.restore()
        elif kind == "zoom":
            ctx.save(); k = 1 + e * .5; ctx.translate(W / 2, H / 2); ctx.scale(k, k); ctx.translate(-W / 2, -H / 2); C.paint(ctx, B); ctx.restore()
            ctx.save(); k = .8 + .2 * e; ctx.translate(W / 2, H / 2); ctx.scale(k, k); ctx.translate(-W / 2, -H / 2); C.paint(ctx, A, a=C.smooth(u)); ctx.restore()
        else:
            C.paint(ctx, A)

    # ---- outputs
    def stills(self, times, folder="stills", sheet="sheet.png", cols=3):
        out = self.dir / folder; out.mkdir(exist_ok=True); surfs = []
        for t in times:
            fi = min(self.frames - 1, max(0, int(round(t * self.fps)))); s = self.frame(fi)
            s.write_to_png(str(out / f"t{t:07.2f}.png")); surfs.append((t, s))
        self._sheet(surfs, self.dir / sheet, cols); print("sheet:", self.dir / sheet)

    def _sheet(self, surfs, path, cols=3):
        cols = min(cols, len(surfs)); rows = math.ceil(len(surfs) / cols); tw = 1920 // cols; th = int(tw * H / W)
        S, c = C.layer(tw * cols, th * rows, alpha=False); C.src(c, "#111111"); c.paint()
        bw = max(180, min(tw - 16, int(tw * 0.56)))
        for i, (t, s) in enumerate(surfs):
            x, y = (i % cols) * tw, (i // cols) * th
            c.save(); c.translate(x, y); c.scale(tw / W, th / H); c.set_source_surface(s, 0, 0); c.paint(); c.restore()
            C.rrect(c, x + 8, y + 8, bw, 34, 6); C.fill(c, "#000000", .72)
            sc = self._scene_at(t)
            C.text(c, f"{t:.2f}s  {sc.name[:24]}", x + 16, y + 32, 20, "#ffffff", "mono", max_w=bw - 16)
        S.write_to_png(str(path))

    def _scene_at(self, T):
        return self.scenes[max((i for i, s in enumerate(self.scenes) if s.t0 <= T), default=0)]

    def storyboard(self):
        self.stills([s.t0 + s.dur * .45 for s in self.scenes], "storyboard", "storyboard.png", cols=4 if len(self.scenes) > 9 else 3)
        for i, s in enumerate(self.scenes):
            print(f"{i + 1:>2} | {s.t0:6.2f}-{s.t1:6.2f} | {s.name} | arrives by {s.trans}")

    def _render_range(self, a, b, path):
        tmp = str(path) + ".tmp.mp4"   # chunks are encoded once at delivery quality; the final step only joins them
        pf = PROFILES.get(self.profile, PROFILES["youtube"])
        cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}",
               "-r", str(self.fps), "-i", "-"]
        if pf.get("vf"): cmd += ["-vf", pf["vf"]]
        cmd += ["-c:v", "libx264", "-preset", pf["preset"], "-crf", str(self.crf),
                "-maxrate", pf["maxrate"], "-bufsize", pf["bufsize"], *pf["extra"], "-pix_fmt", "yuv420p", "-g", str(self.fps), tmp]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for fi in range(a, b):
            p.stdin.write(bytes(self.frame(fi).get_data()))
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, path)

    def render(self, out="silent.mp4", jobs=0, chunk=8.0, redo=None, fresh=False, crf=None, profile="youtube"):
        parts = self.dir / "parts"
        if profile not in PROFILES: raise KeyError(f"unknown profile '{profile}'. Have: {sorted(PROFILES)}")
        self.profile = profile
        self.crf = PROFILES[profile]["crf"] if crf is None else crf
        sig = f"{profile}:{self.crf}:{W}x{H}:{self.fps}"
        if (parts / "crf.txt").exists() and (parts / "crf.txt").read_text() != sig: fresh = True
        if fresh and parts.exists(): shutil.rmtree(parts)
        parts.mkdir(exist_ok=True); (parts / "crf.txt").write_text(sig)
        n = self.frames; step = max(1, int(chunk * self.fps)); todo = []; files = []
        for a in range(0, n, step):
            b = min(n, a + step); f = parts / f"c_{a:06d}_{b:06d}.mp4"; files.append(f)
            if redo and a / self.fps < redo[1] and b / self.fps > redo[0]: f.unlink(missing_ok=True)
            if not f.exists(): todo.append((a, b, f))
        for f in parts.glob("c_*.mp4"):
            if f not in files: f.unlink()          # stale chunk from an older timeline
        jobs = jobs or max(1, min(os.cpu_count() or 2, 8, len(todo) or 1)); t0 = time.time()
        print(f"render: {n} frames, {len(todo)}/{len(files)} chunks to do, {jobs} jobs", flush=True)
        if todo:
            ctx = get_context("fork"); running = []
            for job in todo:
                while len(running) >= jobs:
                    running = [p for p in running if p.is_alive()]; time.sleep(.05)
                p = ctx.Process(target=self._render_range, args=job); p.start(); running.append(p)
            for p in running: p.join()
        missing = [f.name for f in files if not f.exists()]
        if missing: sys.exit(f"chunks failed: {missing}. Run the same command again to resume.")
        lst = parts / "list.txt"; lst.write_text("".join(f"file '{f.name}'\n" for f in files))
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                        str(self.dir / out)], check=True)
        print(f"rendered {self.dir / out} in {time.time() - t0:.0f}s", flush=True)

    def audio(self, out="audio.wav"):
        from .audio import Mix
        m = Mix(self.dur)
        for name, t0, t1, gain, kw in self.beds: m.bed(name, t0, self.dur if t1 is None else t1, gain, **kw)
        for t, name, kw in sorted(self.cues, key=lambda c: c[0]): m.play(name, t, **kw)
        if self.music: m.music_file(*self.music)
        if self.voice_file: m.voice(self.voice_file if Path(self.voice_file).is_absolute() else self.dir / self.voice_file, self.voice_at, self.voice_gain)
        m.export(self.dir / out); print(m.report())
        return self.dir / out

    def _loudnorm_filter(self, audio_path, lufs=-14, tp=-1.0, lra=11):
        """Measure audio with ffmpeg loudnorm pass 1, returning a linear two-pass filter string (or single-pass fallback)."""
        p1 = subprocess.run([ffmpeg(), "-y", "-i", str(audio_path), "-af", f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:print_format=json",
                             "-f", "null", "-"], capture_output=True, text=True)
        m = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p1.stderr)
        if not m: return f"loudnorm=I={lufs}:TP={tp}:LRA={lra}"
        try:
            d = json.loads(m.group(0))
            keys = ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")
            vals = [float(d[k]) for k in keys]
            if not all(math.isfinite(v) for v in vals):
                return f"loudnorm=I={lufs}:TP={tp}:LRA={lra}"
            return (f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:measured_I={d['input_i']}:measured_TP={d['input_tp']}:"
                    f"measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true")
        except Exception:
            return f"loudnorm=I={lufs}:TP={tp}:LRA={lra}"

    def mux(self, silent="silent.mp4", audio="audio.wav", out="final.mp4", lufs=-14):
        af = self._loudnorm_filter(self.dir / audio, lufs=lufs, tp=-1.0, lra=11)
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(self.dir / silent), "-i", str(self.dir / audio),
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart", str(self.dir / out)], check=True)
        mb = (self.dir / out).stat().st_size / 1e6
        n = min(24, max(8, int(self.dur // 5)))
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(self.dir / out), "-vf",
                        f"fps={n}/{self.dur:.3f},scale=640:-1,tile={4}x{math.ceil(n / 4)}", "-frames:v", "1", str(self.dir / "qc_sheet.jpg")])
        print(f"FINAL {self.dir / out} | {self.dur:.1f}s, {mb:.0f} MB | QC sheet: {self.dir / 'qc_sheet.jpg'}", flush=True)

    def thumb(self, at=None, title=None, sub=None, out="thumbnail.jpg", accent="#FFD23F"):
        """Render a high-contrast YouTube thumbnail (1280x720 landscape, or 1080x1920 portrait) from a real frame."""
        t = self.dur * 0.35 if at is None else float(at)
        fi = min(self.frames - 1, max(0, int(round(t * self.fps))))
        s = self.frame(fi); c = cairo.Context(s)
        if title:
            c.set_source(C.lin(0, H * 0.45, 0, H, [(0, "#000000", 0), (0.65, "#000000", 0.65), (1, "#000000", 0.88)]))
            c.rectangle(0, H * 0.45, W, H * 0.55); c.fill()
            sz = int(min(W, H) * 0.145)
            ty = H * (0.80 if sub else 0.85)
            tx = W / 2
            C.text(c, title.upper(), tx, ty, sz, accent, "display", align="center", max_w=W * 0.90, shadow=("#000000", 6, 8, 0.92))
            if sub:
                C.text(c, sub.upper(), tx, ty + int(sz * 0.55), int(sz * 0.38), "#FFFFFF", "cond", bold=True, align="center",
                       track=0.14, max_w=W * 0.85, shadow=("#000000", 3, 4, 0.85))
        tmp_png = self.dir / ".thumb_tmp.png"
        s.write_to_png(str(tmp_png))
        tw, th = (1280, 720) if W >= H else (1080, 1920)
        out_path = self.dir / out
        try:
            subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(tmp_png), "-vf", f"scale={tw}:{th}",
                            "-q:v", "2", str(out_path)], check=True)
        finally:
            tmp_png.unlink(missing_ok=True)
        print(f"thumb: {out_path} ({tw}x{th} from {t:.2f}s)", flush=True)
        return out_path

    def srt(self, timing="timing.json", out="captions.srt"):
        from .timing import Timing
        t_path = Path(timing) if Path(timing).is_absolute() else self.dir / timing
        out_path = Path(out) if Path(out).is_absolute() else self.dir / out
        Timing.load(t_path).export_srt(out_path)
        print(f"srt: {out_path}", flush=True)
        return out_path

    def chapters(self, out="chapters.txt"):
        lines, seen_ts = [], set()
        for s in self.scenes:
            sec = max(0, int(round(s.t0)))
            hh, rem = divmod(sec, 3600); mm, ss = divmod(rem, 60)
            ts = f"{hh}:{mm:02d}:{ss:02d}" if hh else f"{mm:02d}:{ss:02d}"
            if ts in seen_ts: continue
            seen_ts.add(ts)
            label = s.name.replace("_", " ").strip().title() or "Scene"
            lines.append(f"{ts} {label}")
        if not lines or not (lines[0].startswith("00:00 ") or lines[0].startswith("0:00:00 ")):
            lines.insert(0, "00:00 Intro")
        out_path = self.dir / out
        out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"chapters: {out_path}\n" + "\n".join(lines), flush=True)
        return out_path

    def run(self, argv=None):
        a = list(sys.argv[1:] if argv is None else argv); cmd = a[0] if a else "storyboard"
        def opt(k, d=None, cast=str):
            return cast(a[a.index(k) + 1]) if k in a else d
        out = opt("--out", "final.mp4")
        redo = tuple(float(x) for x in opt("--redo").split("-")) if "--redo" in a else None
        if cmd == "stills": self.stills([float(x) for x in a[1].split(",")])
        elif cmd == "storyboard": self.storyboard()
        elif cmd == "audio": self.audio()
        elif cmd == "thumb": self.thumb(opt("--at", None, float), opt("--title", None), opt("--sub", None), opt("--out", "thumbnail.jpg"))
        elif cmd == "srt": self.srt(opt("--timing", "timing.json"), opt("--out", "captions.srt"))
        elif cmd == "chapters": self.chapters(opt("--out", "chapters.txt"))
        elif cmd in ("render", "all"):
            self.render("silent.mp4", opt("--jobs", 0, int), opt("--chunk", 8.0, float), redo, "--fresh" in a, opt("--crf", None, int), opt("--profile", "youtube"))
            if cmd == "all":
                self.audio(); self.mux(out=out)
        elif cmd == "mux": self.audio(); self.mux(out=out)
        else: sys.exit(__doc__)
