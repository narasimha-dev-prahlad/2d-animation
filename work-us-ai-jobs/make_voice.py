#!/usr/bin/env python3
"""English voice for the AI-vs-jobs film with edge-tts en-US-AndrewNeural.

Reads script.txt, synthesizes one clip per sentence, stitches with short pauses,
writes voice.wav + voice.mp3 + timing.json. ElevenLabs Mike can replace voice.mp3 later.
"""
import array
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

SKILL = Path("/home/lnp/PROJECTS/2d-animation")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL / "scripts"))
from techcm.film import ffmpeg  # noqa: E402

VOICE = "en-US-AndrewNeural"
RATE = "+8%"
SR = 24000
PAUSE_DEFAULT = 0.30
PAUSE_HOOK = 0.24
PAUSE_LAST = 0.55
PARTS = HERE / "voice_parts"


def synth(text, out):
    cmd = ["edge-tts", "--voice", VOICE, f"--rate={RATE}", "--text", text,
           "--write-media", str(out), "--no-progress"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not out.exists():
        raise SystemExit(f"edge-tts failed: {r.stderr[-400:]}")


def decode(p):
    return subprocess.run([ffmpeg(), "-v", "error", "-i", str(p), "-f", "s16le", "-ac", "1",
                           "-ar", str(SR), "-"], capture_output=True, check=True).stdout


def trim_silence(raw, thresh=260, pad=0.04):
    n = len(raw) // 2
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
    text = (HERE / "script.txt").read_text(encoding="utf-8")
    sents = [p.strip() for p in re.split(r"(?<=[.!?])\s+|\n+", text) if p.strip()]
    PARTS.mkdir(exist_ok=True)
    clips = []
    for i, s in enumerate(sents):
        mp3 = PARTS / f"s{i:02d}.mp3"
        synth(s, mp3)
        clips.append(trim_silence(decode(mp3)))
    out = bytearray(); sentences = []; silences = []; t = 0.0
    for i, pcm in enumerate(clips):
        dur = len(pcm) / 2 / SR
        start, end = round(t, 2), round(t + dur, 2)
        pause = PAUSE_HOOK if i < 3 else (PAUSE_LAST if i == len(clips) - 1 else PAUSE_DEFAULT)
        sentences.append(dict(i=i, text=sents[i], start=start, end=end, pause_after=pause))
        out += pcm
        silences.append([end, round(end + pause, 2)])
        out += b"\x00\x00" * int(pause * SR)
        t = end + pause
    total = round(t, 2)
    wav = HERE / "voice.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(out))
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(wav), "-ar", "48000", "-b:a", "192k",
                    str(HERE / "voice.mp3")], check=True)
    (HERE / "timing.json").write_text(json.dumps(dict(duration=total, sentences=sentences, silences=silences),
                                                  ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"voice {total}s, {len(sentences)} sentences, {len(sents)} clips")
    for s in sentences:
        print(f"{s['i']:>3} | {s['start']:6.2f}-{s['end']:6.2f} | {s['text'][:80]}")


if __name__ == "__main__":
    main()
