#!/usr/bin/env python3
"""timing.json (scripts/align.py) -> kit words.json/words.js for 3D Cutout Shorts.

  python3 scripts/timing_to_words.py timing.json <video-folder>
Per sentence: tokens from sentence text only, weighted by techcm.timing.weight
(akshara for Bengali/Devanagari, vowel groups for Roman, digits spoken), spread
over speech stretches inside the sentence so words never land in pauses.
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from techcm.timing import weight


def tokens(text):
    text = re.sub(r"<[^>]+>|\[[^\]]+\]", " ", text)
    return [t for t in text.split() if re.search(r"\w", t, re.UNICODE)]


def convert(data):
    D = data["duration"]
    sil = [(float(a), float(b)) for a, b in data.get("silences", [])]
    speech, t = [], 0.0
    for a, b in sil:
        if a > t + 0.02: speech.append((t, a))
        t = max(t, b)
    if D > t + 0.02: speech.append((t, D))
    if not speech: speech = [(0.0, D)]
    out = []
    for s in data["sentences"]:
        toks = tokens(s["text"])
        if not toks: continue
        dur = s["end"] - s["start"]
        eff_end = s["end"] - min(s.get("pause_after", 0), 0.5 * dur)
        eff_end = max(eff_end, s["start"] + 0.05)
        segs = [(max(a, s["start"]), min(b, eff_end)) for a, b in speech if min(b, eff_end) > max(a, s["start"])]
        if not segs: segs = [(s["start"], eff_end)]
        tot = sum(b - a for a, b in segs)
        wts = [max(weight(tok), 1) + (0.6 if re.search(r"[,;:—-]", tok) else 0) for tok in toks]
        wts[-1] *= 1.2  # phrase-final drawl, matches kit aligner
        TW = sum(wts)

        def spot(fr):
            x = fr * tot
            for a, b in segs:
                if x <= b - a: return a + x
                x -= b - a
            return segs[-1][1]

        c = 0
        starts = []
        for w in wts:
            starts.append(spot(c / TW)); c += w
        for k, tok in enumerate(toks):
            st = starts[k]
            en = starts[k + 1] if k + 1 < len(toks) else eff_end
            en = max(en, st + 0.05)
            out.append({"i": len(out), "w": tok, "start": round(st, 3), "end": round(min(en, D), 3)})
    for k in range(1, len(out)):
        if out[k]["start"] < out[k - 1]["start"]: out[k]["start"] = out[k - 1]["start"]
        if out[k]["end"] <= out[k]["start"]: out[k]["end"] = round(out[k]["start"] + 0.05, 3)
    return out


def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    folder = Path(sys.argv[2]); folder.mkdir(parents=True, exist_ok=True)
    words = convert(data)
    (folder / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    (folder / "words.js").write_text("// Word timings from timing.json via scripts/timing_to_words.py.\nexport default " + json.dumps(words, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"{len(words)} words, {words[0]['start']:.2f}–{words[-1]['end']:.2f} s -> {folder}/words.json, words.js")


if __name__ == "__main__":
    main()
