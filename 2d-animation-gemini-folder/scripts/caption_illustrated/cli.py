#!/usr/bin/env python3
"""CLI: burn accurate captions (and optional illustrated cutaways) onto a user-supplied video."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import asr, render


def ffmpeg_loudness(out_path: str) -> str:
    e = subprocess.run([asr.ffmpeg_exe(), "-i", str(out_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = re.search(r"Integrated loudness:\s*\n\s*I:\s*([-\d.]+) LUFS", e)
    tp = re.search(r"True peak:\s*\n\s*Peak:\s*([-\d.]+) dBFS", e)
    lra = re.search(r"Loudness range:\s*\n\s*LRA:\s*([-\d.]+) LU", e)
    return f"I={i.group(1) if i else '?'} LUFS, TP={tp.group(1) if tp else '?'} dBFS, LRA={lra.group(1) if lra else '?'} LU"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Caption / illustrated video builder for 9:16 1080x1920.")
    ap.add_argument("--video", required=True, help="source video path (left untouched)")
    ap.add_argument("--out", default=None, help="output mp4 path (default: '<stem> captioned.mp4')")
    ap.add_argument("--caption-file", default=None,
                    help="optional exact caption text; omitted -> auto-transcribe audio")
    ap.add_argument("--spec", default=None,
                    help="JSON spec for photo cutaways / 2D animations / key-point cards (enables illustrated mode)")
    ap.add_argument("--lang", default=None, help="ASR language code, e.g. en; default auto-detect")
    ap.add_argument("--model", default=asr.DEFAULT_MODEL, help="faster-whisper model id")
    ap.add_argument("--font", default=render.FONT_BOLD, help="bold TTF with diacritics (default Noto Sans Bold)")
    ap.add_argument("--proof-out", default=None, help="only render a proof sheet PNG for the spec, no video")
    ap.add_argument("--proof-at", type=float, default=5.0, help="speaker timestamp for proof sheet (sec)")
    ap.add_argument("--srt-out", default=None, help="SRT output path (default: beside output mp4)")
    ap.add_argument("--keep-temp", action="store_true", help="keep temp wav/words json")
    args = ap.parse_args(argv)

    video = Path(args.video).resolve()
    if not video.exists():
        sys.exit(f"video not found: {video}")
    out = Path(args.out).resolve() if args.out else video.with_name(video.stem + " captioned.mp4")
    if out == video:
        sys.exit("refusing to overwrite the source video; choose a new --out path")
    render.configure_font(args.font)

    tmp_root = Path("/tmp/opencode") if Path("/tmp/opencode").exists() else Path(tempfile.gettempdir())
    tmp_root.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="capvid_", dir=str(tmp_root)))
    wav = str(work / "audio.wav")
    print(f"1/4 Extract audio -> {wav}")
    asr.extract_audio(str(video), wav)

    supplied = Path(args.caption_file).read_text(encoding="utf-8").strip() if args.caption_file else None
    duration = render.probe_video(str(video))["duration"]
    words = None
    asr_err = None
    print(f"2/4 Word-level speech timing ({'align supplied text' if supplied else 'transcribe audio'})...")
    try:
        asr_words = asr.transcribe_words(wav, model=args.model, lang=args.lang)
        if supplied:
            words, dropped = asr.align_supplied_text(supplied, asr_words)
            if dropped:
                print(f"    WARNING: dropped {len(dropped)} unspoken trailing caption token(s): {' '.join(dropped[:12])}"
                      + (" ..." if len(dropped) > 12 else ""))
        else:
            words = asr.caption_words_from_asr(asr_words)
        print(f"    ASR ok: {len(asr_words)} spoken words; using {len(words)} caption tokens")
    except Exception as exc:
        asr_err = exc
        print(f"    ASR unavailable/failed: {exc}")
        if not supplied:
            sys.exit(f"ASR failed and no --caption-file supplied: {exc}")
        words = asr.fallback_align_from_audio(wav, supplied)
        print(f"    FALLBACK pause-based alignment (less accurate): {len(words)} tokens")

    chunks = asr.build_caption_chunks(words, duration=duration)
    srt_out = Path(args.srt_out).resolve() if args.srt_out else out.with_suffix(".srt")
    if not args.proof_out or args.srt_out:
        asr.write_srt(chunks, str(srt_out))
        srt_msg = str(srt_out)
    else:
        srt_msg = "(skipped in proof mode)"
    render.write_word_json(words, str(work / "words.json"))
    print(f"    {len(chunks)} caption chunks -> {srt_msg}")

    try:
        spec = render.load_spec(args.spec, args.caption_file)
    except Exception as exc:
        sys.exit(f"bad spec: {exc}")

    if args.proof_out:
        p = render.render_proof(str(video), chunks, spec, str(Path(args.proof_out).resolve()), at_sec=args.proof_at)
        print(f"PROOF: {p}")
        if not args.keep_temp:
            shutil.rmtree(work, ignore_errors=True)
        return 0

    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"3/4 Composite frames + encode -> {out}")
    render.render_full(str(video), chunks, spec, str(out), progress=True)
    loud = ffmpeg_loudness(str(out))
    print(f"4/4 Done: {out} ({out.stat().st_size / (1024 * 1024):.1f} MB)")
    print(f"    SRT: {srt_out}")
    print(f"    Loudness: {loud}")
    if not args.keep_temp:
        shutil.rmtree(work, ignore_errors=True)
    else:
        print(f"    Temp kept: {work}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
