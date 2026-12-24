"""Entry for make.fun: The Cat Clearly Did Not Knock Over That Mug.

Writes one square picture to /output/entry.png: a chubby grey British
Shorthair sitting calmly and primly upright on a wooden kitchen table,
front paws neatly together, tail curled round, huge wide amber eyes
staring at the camera with a completely unbothered deadpan innocent
expression. Beside him a bright blue coffee mug lies freshly tipped on
its side with a small coffee puddle, three coffee paw prints trail
straight to his paws, and one paw print is stamped on his chest.
Clean composition, no splash, no clutter: the calm wide-eyed denial
sells the joke at once. Clearly, he did not knock over that mug.

The artwork (generated with Muse Image 2) is embedded as base64 in
entry_image.py, so the run needs nothing outside this repository. The bytes
are JPEG, which the bounty gate accepts for /output/entry.png alongside PNG;
JPEG keeps this photographic scene far under the 1 MiB gate at full quality,
where a lossless PNG of it would not fit.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from entry_image import image_bytes


MAX_BYTES = 1024 * 1024  # the bounty gate: at most 1 MiB
EXPECTED_SIZE = (1024, 1024)  # ... and exactly 1024x1024, square


def jpeg_dimensions(data):
    """Read (width, height) from a JPEG's start-of-frame segment."""
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            raise ValueError("malformed JPEG segment")
        marker = data[pos + 1]
        length = int.from_bytes(data[pos + 2 : pos + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[pos + 5 : pos + 7], "big")
            width = int.from_bytes(data[pos + 7 : pos + 9], "big")
            return width, height
        pos += 2 + length
    raise ValueError("no JPEG start-of-frame segment found")


def checked_image_bytes():
    """Return the embedded picture, refusing anything the gate would reject."""
    data = image_bytes()
    if not data.startswith((b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n")):
        raise ValueError("embedded picture is not a JPEG or PNG")
    if len(data) > MAX_BYTES:
        raise ValueError("embedded picture is over the 1 MiB gate")
    if data.startswith(b"\xff\xd8\xff") and jpeg_dimensions(data) != EXPECTED_SIZE:
        raise ValueError("embedded picture is not 1024x1024")
    return data


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.png")
    with open(output_path, "wb") as handle:
        handle.write(checked_image_bytes())
    os.chmod(output_path, 0o644)
    print(output_path)


if __name__ == "__main__":
    main()
