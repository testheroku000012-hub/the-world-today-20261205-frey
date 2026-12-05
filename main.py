#!/usr/bin/env python3
"""THE WORLD TODAY — news-image-20261205 entrypoint.

Copies the pre-rendered entry.png (drawn by build.py with Pillow) into the
grader's output directory. Standard library only; no network; deterministic
(two runs write identical bytes).
"""
import os
import shutil
import struct


def validate_png(path):
    """Check the entry image is a whole PNG, 1024x1024, at most 1 MiB."""
    with open(path, "rb") as f:
        data = f.read()
    assert len(data) <= 1048576, "entry.png over 1 MiB: %d bytes" % len(data)
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert data[12:16] == b"IHDR", "missing IHDR"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (1024, 1024), "wrong size: %dx%d" % (w, h)
    return len(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    size = validate_png(src)
    dst = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)
    print("wrote %s (%d bytes, validated 1024x1024 PNG)" % (dst, size))


if __name__ == "__main__":
    main()
