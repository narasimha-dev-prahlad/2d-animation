#!/usr/bin/env python3
"""Word-level speech timing: faster-whisper ASR, optional verbatim caption alignment, safe fallback."""
from __future__ import annotations

import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import wave
from pathlib import Path

DEFAULT_MODEL = "Systran/faster-whisper-medium"
FALLBACK_MODELS = ("Systran/faster-whisper-small.en", "Systran/faster-whisper-base")

_HELPER = r'''
import json, sys, wave
import numpy as np
from faster_whisper import WhisperModel
wav, out, model_name, lang = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] or None
with wave.open(wav, "rb") as wf:
    sr = wf.getframerate()
    raw = wf.readframes(wf.getnframes())
audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
last_err = None
for model_id in [model_name, "Systran/faster-whisper-small.en", "Systran/faster-whisper-base"]:
    try:
        model = WhisperModel(model_id, device="cpu", compute_type="int8")
        segs, info = model.transcribe(audio, language=lang, word_timestamps=True, vad_filter=True, beam_size=5)
        words = []
        for s in segs:
            for w in (s.words or []):
                tok = (w.word or "").strip()
                if tok:
                    words.append({"w": tok, "s": round(float(w.start), 2), "e": round(float(w.end), 2)})
        json.dump({"model": model_id, "language": info.language, "words": words}, open(out, "w", encoding="utf-8"), ensure_ascii=False)
        print(json.dumps({"model": model_id, "language": info.language, "count": len(words)}))
        raise SystemExit(0)
    except Exception as exc:
        last_err = exc
print("ASR failed:", repr(last_err), file=sys.stderr)
raise SystemExit(1)
'''


def ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        exe = shutil.which("ffmpeg")
        if not exe:
            raise RuntimeError("ffmpeg not found (install imageio-ffmpeg or ffmpeg)")
        return exe


def extract_audio(video: str, wav_path: str) -> str:
    cmd = [ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(video),
           "-vn", "-ac", "1", "-ar", "16000", str(wav_path)]
    subprocess.run(cmd, check=True)
    return wav_path


def transcribe_words(wav_path: str, model: str = DEFAULT_MODEL, lang: str | None = None) -> list[dict]:
    """Return [{'w','s','e'}]. Uses faster_whisper if present, else `uv run --with faster-whisper`."""
    out_json = tempfile.NamedTemporaryFile(suffix=".json", delete=False).name
    helper = tempfile.NamedTemporaryFile("w", suffix=".py", delete=False)
    helper.write(_HELPER)
    helper.close()
    try:
        try:
            import faster_whisper  # noqa: F401
            cmd = [sys.executable, helper.name, wav_path, out_json, model, lang or ""]
        except Exception:
            uv = shutil.which("uv")
            if not uv:
                raise RuntimeError("faster-whisper not installed and `uv` not found; cannot transcribe audio")
            cmd = [uv, "run", "--with", "faster-whisper", "python", helper.name,
                   wav_path, out_json, model, lang or ""]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not Path(out_json).exists():
            raise RuntimeError(f"ASR failed: {res.stderr[-500:]}")
        data = json.load(open(out_json, encoding="utf-8"))
        words = [x for x in data.get("words", []) if x.get("w")]
        if not words:
            raise RuntimeError("ASR returned no words")
        return words
    finally:
        for p in (out_json, helper.name):
            try:
                os.unlink(p)
            except OSError:
                pass


def norm_token(tok: str) -> str:
    s = unicodedata.normalize("NFKD", tok)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z']", "", s.lower().strip("'"))


def align_supplied_text(text: str, asr_words: list[dict]) -> tuple[list[dict], list[str]]:
    """Map exact user caption tokens (diacritics kept) to ASR word times.
    Returns (words, dropped_tail_tokens). Words after the last matched spoken token are dropped.
    """
    toks = text.split()
    if not toks:
        return [], []
    us = [norm_token(t) for t in toks]
    an = [norm_token(x["w"]) for x in asr_words]
    # compare only non-empty normalized keys, keep an index map back to asr word positions
    u_keys = [(i, k) for i, k in enumerate(us) if k]
    a_keys = [(j, k) for j, k in enumerate(an) if k]
    sm = difflib.SequenceMatcher(a=[k for _, k in u_keys], b=[k for _, k in a_keys], autojunk=False)
    times: list[tuple[float, float] | None] = [None] * len(toks)
    matched_u = set()
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                ui = u_keys[i1 + k][0]
                aj = a_keys[j1 + k][0]
                w = asr_words[aj]
                times[ui] = (float(w["s"]), float(w["e"]))
                matched_u.add(ui)
        elif tag in ("replace", "insert"):
            if j2 > j1 and i2 > i1:
                a = float(asr_words[a_keys[j1][0]]["s"])
                b = float(asr_words[a_keys[j2 - 1][0]]["e"])
                n = i2 - i1
                for k in range(n):
                    ui = u_keys[i1 + k][0]
                    times[ui] = (round(a + (b - a) * k / n, 2), round(a + (b - a) * (k + 1) / n, 2))
                    matched_u.add(ui)
    if not matched_u:
        raise RuntimeError("supplied caption text did not match ASR transcript; check language/text or use no --caption-file")
    last = max(matched_u)
    dropped = toks[last + 1:]
    toks = toks[:last + 1]
    times = times[:last + 1]
    # fill leading/interior holes by neighbor interpolation
    known = [i for i, t in enumerate(times) if t is not None]
    first, final = known[0], known[-1]
    for i in range(first):
        t0 = times[first]
        times[i] = (max(0.0, t0[0] - 0.15 * (first - i)), max(0.0, t0[0] - 0.15 * (first - i - 1)))
    for i in range(first + 1, final):
        if times[i] is None:
            p = max(times[j][1] for j in range(i - 1, -1, -1) if times[j])
            n = min(times[j][0] for j in range(i + 1, len(times)) if times[j])
            mid = max(p, min(n, (p + n) / 2))
            times[i] = (mid, mid)
    # monotonic safety
    for i in range(1, len(times)):
        if times[i][0] < times[i - 1][0]:
            times[i] = (times[i - 1][0], max(times[i][1], times[i][0] + 0.05))
    words = [{"w": w, "s": round(t[0], 2), "e": round(t[1], 2)} for w, t in zip(toks, times)]
    return words, dropped


def fallback_align_from_audio(wav_path: str, text: str) -> list[dict]:
    """Pause-based proportional alignment fallback when ASR cannot run (lower accuracy; document it)."""
    repo_scripts = Path(__file__).resolve().parents[1]
    if str(repo_scripts) not in sys.path:
        sys.path.insert(0, str(repo_scripts))
    from techcm.timing import align, weight  # type: ignore

    r = align(text, wav_path)
    words = []
    for s in r["sentences"]:
        toks = s["text"].split()
        if not toks:
            continue
        ws = [max(1.0, weight(t)) for t in toks]
        tot = sum(ws)
        dur = max(0.05, s["end"] - s["start"])
        acc = 0.0
        for tok, w in zip(toks, ws):
            a = s["start"] + dur * acc / tot
            acc += w
            b = s["start"] + dur * acc / tot
            words.append({"w": tok, "s": round(a, 2), "e": round(b, 2)})
    return words


def caption_words_from_asr(asr_words: list[dict]) -> list[dict]:
    """Use ASR transcript directly when the user did not supply caption text."""
    return [{"w": x["w"], "s": float(x["s"]), "e": float(x["e"])} for x in asr_words if x.get("w")]


def split_sentences(words: list[dict]) -> list[list[int]]:
    sents, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        tok = w["w"].rstrip('"')
        if re.search(r"[.?!](\.\.\.)?$", tok) or tok.endswith("..."):
            sents.append(cur)
            cur = []
    if cur:
        sents.append(cur)
    return sents


def wrap_caption(txt: str, max_chars: int = 27) -> list[str]:
    if len(txt) <= max_chars:
        return [txt]
    mid = len(txt) // 2
    sp = txt.rfind(" ", 0, mid + 3)
    if sp < 4:
        sp = txt.find(" ", mid - 8)
    if sp < 0:
        return [txt]
    return [txt[:sp], txt[sp + 1:]]


def build_caption_chunks(words: list[dict], max_chars: int = 38, duration: float | None = None) -> list[dict]:
    """Chunk word-timed tokens into short 1-2 line caption events."""
    sents = split_sentences(words)

    def chunk_sent(idxs: list[int]) -> list[list[int]]:
        out, c = [], []
        for pos, i in enumerate(idxs):
            c.append(i)
            nxt = idxs[pos + 1] if pos + 1 < len(idxs) else None
            gap = (words[nxt]["s"] - words[i]["e"]) if nxt is not None else 0
            text = " ".join(words[j]["w"] for j in c)
            if (nxt is None or (len(c) >= 4 and (words[i]["w"].endswith((",", ";", "...")) or gap > 0.45))
                    or len(c) >= 6 or len(text) > max_chars):
                out.append(c)
                c = []
        if c:
            out.append(c)
        while len(out) > 1 and len(out[-1]) <= 2 and len(out[-2]) + len(out[-1]) <= 7:
            out[-2] += out[-1]
            out.pop()
        if len(out) > 1 and len(out[0]) <= 2:
            out[1] = out[0] + out[1]
            out.pop(0)
        return out

    raw = []
    for s in sents:
        raw += chunk_sent(s)
    chunks = []
    for idx, c in enumerate(raw):
        a = words[c[0]]["s"]
        b = words[c[-1]]["e"]
        nxt = words[raw[idx + 1][0]]["s"] if idx + 1 < len(raw) else (duration or (b + 0.5))
        b = min(b + 0.30, nxt - 0.04)
        if b - a < 0.85:
            b = min(a + 0.85, nxt - 0.04) if nxt - 0.04 > a + 0.4 else b
        txt = " ".join(words[j]["w"] for j in c)
        if idx == 0 and txt:
            txt = txt[0].upper() + txt[1:]
        if idx == len(raw) - 1 and txt and not txt.endswith((".", "!", "?")):
            txt += "."
        chunks.append({"start": round(a, 2), "end": round(max(b, a + 0.35), 2),
                       "text": txt, "lines": wrap_caption(txt)})
    return chunks


def write_srt(chunks: list[dict], path: str) -> str:
    def ts(t: float) -> str:
        ms = int(round(max(0.0, t) * 1000))
        h, rem = divmod(ms, 3600000)
        m, rem = divmod(rem, 60000)
        s, mmm = divmod(rem, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{mmm:03d}"

    lines = []
    for i, ch in enumerate(chunks, 1):
        lines.append(f"{i}\n{ts(ch['start'])} --> {ts(ch['end'])}\n{ch['text'].strip()}\n")
    Path(path).write_text("\n".join(lines), encoding="utf-8")
    return path
