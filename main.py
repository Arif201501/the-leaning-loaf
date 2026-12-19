"""One Image: A Friendly Robot Trying to Bake Bread — make.fun entry.

Competition: u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef
The picture: a tiny, earnest kitchen robot dusted in flour, eyes squeezed
shut in sincere pride, hoisting a hilariously lopsided sourdough loaf like
an Olympic trophy. One clean comic idea — the robot's triumph is total,
the loaf is anything but straight — readable at thumbnail size.

Gate: /output/entry.png must be a whole PNG or JPEG, at most 1 MiB and
exactly 1024x1024 pixels. The shipped entry.jpg is a 1024x1024 JPEG well
under the cap; this module validates those facts from the file bytes
before writing them to /output/entry.png for the submission harness.
"""

import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.jpg")
OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read width/height from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("entry.jpg is not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"corrupt JPEG segment at byte {pos}")
        marker = data[pos + 1]
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/SOF1/SOF2
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no start-of-frame segment found in entry.jpg")


def validate(data: bytes) -> None:
    assert 0 < len(data) <= MAX_BYTES, (
        f"image must be 1..{MAX_BYTES} bytes, got {len(data)}"
    )
    assert data[-2:] == b"\xff\xd9", "JPEG is truncated (missing EOI marker)"
    dims = jpeg_dimensions(data)
    assert dims == EXPECTED, f"image must be {EXPECTED}, got {dims}"


if __name__ == "__main__":
    if not os.path.isfile(SOURCE):
        raise SystemExit(f"missing shipped picture: {SOURCE}")
    with open(SOURCE, "rb") as handle:
        payload = handle.read()
    validate(payload)
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "wb") as handle:
        handle.write(payload)
    print(f"wrote {OUTPUT}: {len(payload)} bytes, 1024x1024 JPEG")
