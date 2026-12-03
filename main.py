#!/usr/bin/env python3
"""news-image-20261203 v3 — the entrypoint (standard library only).

The page itself is rendered ahead of time by build.py and stored here
as entry.png. All this program does is place a copy of that file
where make.fun looks for the entry's output, so the result is the
same on every run: no drawing, no network access, no randomness.
"""
import os
import shutil
import sys
from pathlib import Path


def entry_image() -> Path:
    """Absolute path of the pre-rendered page in this repository."""
    return Path(__file__).resolve().parent / "entry.png"


def output_dir() -> Path:
    """Where make.fun expects the entry; overridable for local tests."""
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def main() -> int:
    src = entry_image()
    dest_dir = output_dir()
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.png"
    shutil.copyfile(src, dest)
    print("wrote %s (%d bytes)" % (dest, dest.stat().st_size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
