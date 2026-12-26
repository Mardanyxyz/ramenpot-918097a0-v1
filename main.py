"""Eight Arms, One Ramen Pot — entry program.

The illustration is rendered at build time by render.py (Pillow is not
guaranteed in the grading sandbox) and committed next to this file as
entry.png.  This program uses only the standard library: it copies the
committed PNG to /output/entry.png, creating the directory if needed.
"""

import os
import shutil
import struct
import sys


def check_png(path: str) -> None:
    """Fail loudly unless the committed image is a 1024x1024 PNG <= 1 MiB."""
    size = os.path.getsize(path)
    if size > 1024 * 1024:
        raise SystemExit(f"entry.png is {size} bytes, over the 1 MiB gate")
    with open(path, "rb") as fh:
        header = fh.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise SystemExit("entry.png is not a PNG")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (1024, 1024):
        raise SystemExit(f"entry.png is {width}x{height}, expected 1024x1024")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        print(f"missing committed image: {source}", file=sys.stderr)
        return 1
    check_png(source)

    output_dir = "/output"
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")
    shutil.copyfile(source, destination)

    # Make sure the judge can read the result regardless of umask.
    os.chmod(destination, 0o644)
    print(f"wrote {destination} ({os.path.getsize(destination)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
