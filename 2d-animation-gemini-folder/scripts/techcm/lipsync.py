"""Frame-level mouth openness from a voice track. Needs numpy + ffmpeg only.

  python3 scripts/make_lipsync.py voice.mp3 --out lipsync.json
  In a film:  LS = lip.LipSync.load("lipsync.json");  person(..., mouth=LS.at(T - t0))
"""
import json, subprocess
import numpy as np
from .film import ffmpeg

SR = 16000
OPEN_RMS = 0.06


def decode(path, sr=SR):
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float), sr


def mouth_curve(x, sr=SR, fps=30, open_rms=OPEN_RMS):
    hop = max(1, int(round(sr / fps))); n = len(x) // hop
    if n == 0: return []
    r = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1))
    floor = float(np.percentile(r, 10)); hi = float(np.percentile(r, 90)); span = hi - floor
    if span < .01: floor = 0.0; span = max(open_rms, hi)       # constant-level audio still opens
    m = np.clip((r - floor) / max(open_rms, span, 1e-6), 0.0, 1.0)
    m = np.convolve(np.pad(m, 1, mode="edge"), np.ones(3) / 3, "valid")
    return np.round(m, 3).tolist()


def speaker_curve(t, windows, ramp=0.12):
    """Speaker presence 0..1 at time t for [(t0, t1), ...] windows; linear ramps."""
    best = 0.0
    for a, b in windows:
        if a <= t <= b:
            best = max(best, 1.0 if ramp <= 0 else min(1.0, min(t - a, b - t) / ramp))
    return round(best, 3)


def build(path, fps=30, open_rms=OPEN_RMS, sr=SR):
    x, sr = decode(path, sr); mouth = mouth_curve(x, sr, fps, open_rms)
    return dict(fps=fps, duration=round(len(x) / sr, 2), frame_count=len(mouth), sr=sr, mouth=mouth)


class LipSync:
    """Loaded lipsync.json: ls.at(t) -> 0..1 mouth openness at time t."""
    def __init__(self, data):
        self.fps = int(data.get("fps", 30)); self.duration = float(data.get("duration", 0)); self.mouth = list(data.get("mouth", []))
    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f: return cls(json.load(f))
    def at(self, t, window=None):
        if not self.mouth: return 0.0
        dur = self.duration or len(self.mouth) / self.fps
        if t < 0 or t >= dur: return 0.0
        v = self.mouth[min(len(self.mouth) - 1, int(round(t * self.fps)))]
        if window is not None: v *= speaker_curve(t, window)
        return v


def windows_from_timing(timing_path):
    d = json.load(open(timing_path, encoding="utf-8"))
    return [(s["start"], s["end"]) for s in d["sentences"]]


def main():
    import sys
    a = sys.argv
    if len(a) < 2: sys.exit("usage: make_lipsync.py voice.mp3 [--out lipsync.json] [--fps 30] [--open 0.06] [--sr 16000]")
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    r = build(a[1], int(opt("--fps", 30)), float(opt("--open", OPEN_RMS)), int(opt("--sr", SR)))
    out = opt("--out", "lipsync.json"); json.dump(r, open(out, "w", encoding="utf-8"), indent=1)
    print(f"voiceover {r['duration']}s, {r['frame_count']} frames -> {out}")
