#!/usr/bin/env python3
"""Mirror root skill source files into 2d-animation-gemini-folder/ so duplicates never drift.

  python3 scripts/sync_bundle.py            # sync files (preserves lite Gemini SKILL.md frontmatter option)
  python3 scripts/sync_bundle.py --check    # verify no drift, exit 1 if out of sync
"""
import argparse, filecmp, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "2d-animation-gemini-folder"
COPY_FILES = ("README.md", "LICENSE.txt", "SKILL.md")
COPY_DIRS = ("examples", "licenses", "references", "scripts")
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "*.tmp", "work-*")


def sync_dir(src: Path, dst: Path, check: bool, diffs: list):
    if not src.exists():
        return
    if not check:
        dst.mkdir(parents=True, exist_ok=True)
    for item in sorted(src.iterdir()):
        if item.name in ("__pycache__", ".DS_Store") or item.name.endswith((".pyc", ".tmp")):
            continue
        out = dst / item.name
        if item.is_dir():
            sync_dir(item, out, check, diffs)
        else:
            same = out.exists() and filecmp.cmp(item, out, shallow=False)
            if not same:
                diffs.append(str(out.relative_to(ROOT)))
                if not check:
                    shutil.copy2(item, out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="Report drift without modifying files")
    args = ap.parse_args()
    if not TARGET.exists():
        if args.check:
            print(f"MISSING: {TARGET}")
            return 1
        TARGET.mkdir(parents=True, exist_ok=True)
    diffs = []
    for name in COPY_FILES:
        src, dst = ROOT / name, TARGET / name
        if src.exists():
            same = dst.exists() and filecmp.cmp(src, dst, shallow=False)
            if not same:
                diffs.append(str(dst.relative_to(ROOT)))
                if not args.check:
                    shutil.copy2(src, dst)
    for dname in COPY_DIRS:
        sync_dir(ROOT / dname, TARGET / dname, args.check, diffs)
    if args.check:
        if diffs:
            print("OUT OF SYNC:\n  " + "\n  ".join(diffs))
            return 1
        print("IN SYNC: 2d-animation-gemini-folder matches root.")
        return 0
    print(f"Synced {len(diffs)} file(s) -> {TARGET}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
