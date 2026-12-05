#!/usr/bin/env python3
"""Place the 5 December 2026 front page where the grader expects it.

The picture is baked into this repository as entry.png; this program only
carries it into the output folder, verifies it still fits the competition's
limits (a PNG no bigger than 1 MiB and 1024 by 1024), and leaves the copy
world-readable. Standard library only, no network, and the same bytes come
out on every run because the file is copied, never redrawn.
"""

import os
import shutil
import struct
import sys

PICTURE = "entry.png"
LIMIT_BYTES = 1_048_576
LIMIT_SIDE = 1024


def complain(message):
    print("error:", message, file=sys.stderr)
    raise SystemExit(1)


def picture_size(path):
    """Return (width, height) read from a PNG's IHDR chunk."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        complain("entry.png is not a PNG file")
    if header[12:16] != b"IHDR":
        complain("entry.png has no IHDR chunk where one belongs")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def picture_complete(path):
    """Return True when the file ends with a whole PNG IEND chunk."""
    with open(path, "rb") as handle:
        handle.seek(-12, os.SEEK_END)
        tail = handle.read(12)
    return len(tail) == 12 and tail[4:8] == b"IEND" and tail[8:] == b"\xaeB`\x82"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, PICTURE)
    if not os.path.isfile(source):
        complain("entry.png is missing next to main.py")

    size = os.path.getsize(source)
    if size > LIMIT_BYTES:
        complain(f"entry.png is {size} bytes, over the 1 MiB cap")
    width, height = picture_size(source)
    if width > LIMIT_SIDE or height > LIMIT_SIDE:
        complain(f"entry.png is {width}x{height}, over 1024x1024")
    if not picture_complete(source):
        complain("entry.png ends without a whole IEND chunk")

    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, PICTURE)
    shutil.copyfile(source, target)
    if os.path.getsize(target) != size:
        complain("the copy came out a different size than entry.png")
    os.chmod(target, 0o644)
    print(f"wrote {target} ({width}x{height}, {size} bytes)")


if __name__ == "__main__":
    main()
