"""make.fun news-image entry: 5 December 2026 world news in one image.

The repository holds the finished image, entry.jpg: a 1024x1024
newspaper front page summing up the world's news of Saturday
5 December 2026. This program copies those exact bytes to the
output directory, as entry.png and entry.jpg.

Deterministic, no network, no randomness, no timestamps. It never
writes into its own repository directory; it only reads entry.jpg
from beside itself and writes into MAKEFUN_OUTPUT_DIR.

Uses only the Python standard library, because the grader's image
does not provide Pillow or any third-party package.
"""

import hashlib
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.jpg"
MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def parse_jpeg_dimensions(data):
    """Return (width, height) from a JPEG's SOF0/SOF2 segment.

    Pure stdlib: walk the markers from the SOI marker, skipping
    segments by their declared length, until a Start Of Frame
    segment (0xC0 or 0xC2) is found. Returns None if the bytes
    are not a readable JPEG or no SOF segment is found.
    """
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        return None
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        # Standalone markers with no length field.
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        if marker == 0x00 or marker == 0xFF:
            pos += 1
            continue
        length = (data[pos + 2] << 8) | data[pos + 3]
        if length < 2 or pos + 2 + length > len(data):
            return None
        if marker in (0xC0, 0xC2):
            # SOF segment: [precision:1][height:2][width:2]...
            segment = data[pos + 4:pos + 2 + length]
            if len(segment) < 5:
                return None
            height = (segment[1] << 8) | segment[2]
            width = (segment[3] << 8) | segment[4]
            return width, height
        pos += 2 + length
    return None


def main():
    if not SOURCE.is_file():
        fail(f"entry.jpg not found beside main.py ({SOURCE})")
    data = SOURCE.read_bytes()
    if len(data) > MAX_BYTES:
        fail(f"entry.jpg is {len(data)} bytes, over the 1 MiB limit")
    digest = hashlib.sha256(data).hexdigest()

    # Fail fast: validate the source image itself before writing
    # anything, so a corrupt or wrong-sized entry.jpg is caught
    # up front instead of after partial output.
    source_dims = parse_jpeg_dimensions(data)
    if source_dims is None:
        fail("entry.jpg: not a readable JPEG")
    if source_dims != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail(f"entry.jpg: dimensions {source_dims[0]}x{source_dims[1]}, "
             f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")
    print(f"source entry.jpg: {source_dims[0]}x{source_dims[1]} OK")

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)

    for name in ("entry.png", "entry.jpg"):
        target = out_dir / name
        target.write_bytes(data)
        written = target.read_bytes()
        if written != data:
            fail(f"{name}: written bytes differ from entry.jpg")
        dims = parse_jpeg_dimensions(written)
        if dims is None:
            fail(f"{name}: not a readable JPEG")
        width, height = dims
        if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
            fail(f"{name}: dimensions {width}x{height}, "
                 f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")
        print(f"{name}: {len(written)} bytes sha256={digest}")
        print(f"{name}: {width}x{height} OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
