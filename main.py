#!/usr/bin/env python3
"""Sofa Fluff Denial entry runner.

Copies the committed 1024x1024 entry.png to /output/entry.png.
Pure stdlib only: the grader has no Pillow and no system fonts.
"""
import os
import struct
import sys

MAX_BYTES = 1_048_576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data):
    if not data.startswith(PNG_MAGIC):
        raise ValueError("entry.png is not a PNG")
    # IHDR is the first chunk: 8-byte magic, 4-byte length, b"IHDR",
    # then width and height as big-endian uint32.
    if data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise ValueError("entry.png exceeds %d bytes" % MAX_BYTES)
    width, height = png_dimensions(data)
    if (width, height) != (1024, 1024):
        raise ValueError("entry.png is %dx%d, need 1024x1024" % (width, height))
    os.makedirs("/output", exist_ok=True)
    dst = "/output/entry.png"
    # Write via a temp file + rename so a partial write can never be judged.
    tmp = dst + ".tmp"
    with open(tmp, "wb") as fh:
        fh.write(data)
    os.replace(tmp, dst)
    # Read back and re-verify what actually landed on disk.
    with open(dst, "rb") as fh:
        landed = fh.read()
    if landed != data or png_dimensions(landed) != (1024, 1024):
        raise ValueError("written /output/entry.png failed verification")
    print("wrote %s (%d bytes, %dx%d)" % (dst, len(data), width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main())
