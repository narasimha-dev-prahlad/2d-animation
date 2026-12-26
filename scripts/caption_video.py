#!/usr/bin/env python3
"""Thin CLI entry: python3 scripts/caption_video.py --video in.mp4 [--caption-file captions.txt] [--spec spec.json]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from caption_illustrated.cli import main

if __name__ == "__main__":
    sys.exit(main())
