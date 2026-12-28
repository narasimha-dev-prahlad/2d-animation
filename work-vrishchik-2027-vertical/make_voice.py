#!/usr/bin/env python3
"""Build Hindi male voice for the Vrishchik 2027 film with edge-tts (hi-IN-MadhurNeural).

Reads the Devanagari TTS lines (audio-production asset outside the repo) and the Roman
Hinglish script.txt (single authored text source), synthesizes one clip per sentence,
stitches them with fixed pauses, writes voice.wav + voice.mp3 and timing.json.
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL / "scripts"))
from techcm.film import ffmpeg  # noqa: E402

TTS_JSON = Path("/tmp/opencode/vrishchik_tts_hi.json")
VOICE = "hi-IN-MadhurNeural"
RATE = "+32%"
SR = 24000
PAUSE_DEFAULT = 0.44
PAUSE_HOOK = 0.52
PAUSE_LAST = 0.60
PARTS = HERE / "voice_parts"


def synth(text, out):
    cmd = ["edge-tts", "--voice", VOICE, f"--rate={RATE}", "--text", text,
           "--write-media", str(out), "--no-progress"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not out.exists():
        raise SystemExit(f"edge-tts failed: {r.stderr[-400:]}")


def decode(p):
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", str(p), "-f", "s16le", "-ac", "1",
                          "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return raw


def trim_silence(raw, thresh=260, pad=0.04):
    n = len(raw) // 2
    import array
    a = array.array("h"); a.frombytes(raw)
    s = 0
    while s < n and abs(a[s]) < thresh:
        s += 1
    e = n - 1
    while e > s and abs(a[e]) < thresh:
        e -= 1
    p = int(pad * SR)
    s = max(0, s - p); e = min(n - 1, e + p)
    return raw[s * 2:(e + 1) * 2]


def main():
    roman = [l.strip() for l in (HERE / "script.txt").read_text(encoding="utf-8").split("\n") if l.strip()]
    hindi = json.loads(TTS_JSON.read_text(encoding="utf-8"))
    assert len(roman) == len(hindi), f"script {len(roman)} vs tts {len(hindi)}"
    PARTS.mkdir(exist_ok=True)
    clips = []
    for i, h in enumerate(hindi):
        mp3 = PARTS / f"s{i:02d}.mp3"
        synth(h, mp3)
        pcm = trim_silence(decode(mp3))
        clips.append(pcm)
    out = bytearray()
    sentences = []
    silences = []
    t = 0.0
    for i, pcm in enumerate(clips):
        dur = len(pcm) / 2 / SR
        start, end = round(t, 2), round(t + dur, 2)
        pause = PAUSE_HOOK if i == 0 else (PAUSE_LAST if i == len(clips) - 1 else PAUSE_DEFAULT)
        sentences.append(dict(i=i, text=roman[i], start=start, end=end, pause_after=pause))
        out += pcm
        silences.append(dict(start=end, end=round(end + pause, 2)))
        out += b"\x00\x00" * int(pause * SR)
        t = end + pause
    total = round(len(out) / 2 / SR, 2)
    wav = HERE / "voice.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(bytes(out))
    subprocess.run([ffmpeg(), "-y", "-v", "error", "-i", str(wav), "-b:a", "192k", str(HERE / "voice.mp3")], check=True)
    json.dump(dict(duration=total, sentences=sentences, silences=silences),
              open(HERE / "timing.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"voice {total}s, {len(sentences)} sentences")
    for s in sentences:
        print(f"{s['i']:>2} | {s['start']:6.2f} - {s['end']:6.2f} | {s['text'][:70]}")


if __name__ == "__main__":
    main()
