"""Draw the Cutest Puppy — make.fun entry.

The puppy is drawn by this repository's own program: `draw.py` renders
it in code with Pillow (ellipses, arcs, polygons, rounded rectangles —
floppy ears, huge glossy eyes, pink nose, tongue out, red collar, a bone)
and ships the finished picture as entry.png. This entrypoint only checks
that picture against the bounty gate — a whole PNG or JPEG, at most 1 MiB
and at most 1024 by 1024 pixels — and copies it to the output directory,
using the standard library only, so it runs in the grading sandbox with
no network and nothing installed. The copy is byte for byte identical on
every run.
"""

import os
import shutil
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
BYTE_CAP = 1_048_576
SIDE_CAP = 1024
PNG_SIG = b"\x89PNG\r\n\x1a\n"
JPEG_SIG = b"\xff\xd8\xff"


def png_size(blob):
    """Width and height from a PNG IHDR chunk."""
    if len(blob) < 24 or blob[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk where one belongs")
    return struct.unpack(">II", blob[16:24])


def jpeg_size(blob):
    """Width and height from a JPEG start-of-frame segment."""
    at = 2
    while at + 9 <= len(blob):
        if blob[at] != 0xFF:
            raise ValueError("JPEG marker stream is broken")
        while at + 1 < len(blob) and blob[at + 1] == 0xFF:
            at += 1
        marker = blob[at + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            at += 2
            continue
        span = struct.unpack(">H", blob[at + 2:at + 4])[0]
        if span < 2 or at + 2 + span > len(blob):
            raise ValueError("JPEG segment runs past the end of the file")
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", blob[at + 5:at + 9])
            return width, height
        at += 2 + span
    raise ValueError("JPEG has no start-of-frame block")


def validate(path):
    """Gate-check the shipped picture; return (format, bytes, w, h)."""
    if not path.is_file():
        raise ValueError(f"{path.name} is missing from the repository")
    blob = path.read_bytes()
    if len(blob) < 8:
        raise ValueError(f"{path.name} is {len(blob)} bytes, not a whole image")
    if len(blob) > BYTE_CAP:
        raise ValueError(f"{path.name} is {len(blob)} bytes, over the 1 MiB cap")
    if blob[:8] == PNG_SIG:
        fmt, (wide, high) = "PNG", png_size(blob)
    elif blob[:3] == JPEG_SIG:
        fmt, (wide, high) = "JPEG", jpeg_size(blob)
    else:
        raise ValueError(f"{path.name} is neither a PNG nor a JPEG")
    if wide > SIDE_CAP or high > SIDE_CAP:
        raise ValueError(f"{path.name} is {wide}x{high}, over the 1024 cap")
    return fmt, len(blob), wide, high


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    src = HERE / "entry.png"
    fmt, size, wide, high = validate(src)
    dst = out_dir / "entry.png"
    shutil.copyfile(src, dst)
    if dst.stat().st_size != size:
        raise ValueError(f"copy landed short: expected {size} bytes")
    print(f"wrote {dst} ({fmt}, {size} bytes, {wide}x{high})")


if __name__ == "__main__":
    main()
