#!/usr/bin/env python3
"""Mouth-openness curve from a voiceover: python3 make_lipsync.py voice.mp3 [--out lipsync.json] [--fps 30]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from techcm.lipsync import main
main()
