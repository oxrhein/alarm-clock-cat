#!/usr/bin/env python3
"""He Tucked the Clock In.

World's Worst Alarm Clock: Wake the Cat -- one caption-free picture.

The gag: a huge, blissfully asleep orange tabby curls around a tiny
twin-bell alarm clock and, with one big paw, pulls a little knitted
blanket over it, tucking the clock into bed like a parent. The clock
is utterly spent -- droopy half-closed eyes, bells slumped like tired
ears, tiny arms limp, its ringing hammer dropped on the rug, mouth
open in a small defeated yawn. It came to wake the cat; the cat put
it to sleep instead. No text, letters or numerals anywhere: the
clock face carries only tick marks, so the joke needs no caption.

The finished picture ships in this repository as ``clock.jpg``
(1024x1024 JPEG). This program validates it and copies it, byte for
byte, to ``/output/entry.png`` (or ``$MAKEFUN_OUTPUT_DIR/entry.png``).

Stdlib only, on purpose: the grader may not have an image library,
so no PIL import anywhere. The JPEG is checked by walking its own
markers (SOI, EOI and the SOF frame header), which means the bytes
that reach the judge are exactly the picture in this repository.
"""

import os
import sys

PICTURE = "clock.jpg"
ENTRY_NAME = "entry.png"
BYTE_CAP = 1_048_576  # the sealed gate: at most 1 MiB
WANT_W = 1024
WANT_H = 1024


def here():
    """Folder holding this file and the bundled picture."""
    return os.path.dirname(os.path.abspath(__file__))


def out_folder():
    """Where the grader wants the entry.

    Honour MAKEFUN_OUTPUT_DIR when set, else fall back to /output.
    The folder is created if missing but never deleted or emptied:
    on the grader it can be a mount point, and removing it would
    fail with EBUSY.
    """
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def jpeg_size(data):
    """(width, height) from the first SOF marker, or None.

    Walks the marker segments after SOI. Standalone markers carry
    no payload; every other segment starts with a two-byte length
    that counts its own two bytes.
    """
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        return None
    sof = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
           0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    pos = 2
    while pos + 1 < len(data):
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker == 0xD8:            # stray SOI: skip it
            pos += 2
            continue
        if marker == 0xD9:            # EOI before any frame
            return None
        if 0xD0 <= marker <= 0xD7 or marker == 0x01:
            pos += 2                  # standalone, no payload
            continue
        if pos + 4 > len(data):
            return None
        length = (data[pos + 2] << 8) | data[pos + 3]
        if length < 2 or pos + 2 + length > len(data):
            return None
        if marker in sof:
            height = (data[pos + 5] << 8) | data[pos + 6]
            width = (data[pos + 7] << 8) | data[pos + 8]
            return (width, height)
        pos += 2 + length
    return None


def check_picture(data):
    """Fail loudly unless the bytes pass the competition gate.

    The sealed scorer wants a whole PNG or JPEG, at most 1 MiB,
    exactly 1024 by 1024. Better to stop here than ship an entry
    the gate would mark invalid.
    """
    if len(data) > BYTE_CAP:
        raise SystemExit(
            "clock.jpg is %d bytes, over the 1 MiB cap" % len(data))
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        raise SystemExit("clock.jpg lacks a JPEG SOI marker")
    if data[-2:] != b"\xff\xd9":
        raise SystemExit("clock.jpg lacks a JPEG EOI marker")
    size = jpeg_size(data)
    if size is None:
        raise SystemExit("clock.jpg has no readable SOF frame header")
    if size != (WANT_W, WANT_H):
        raise SystemExit(
            "clock.jpg is %dx%d, expected %dx%d"
            % (size[0], size[1], WANT_W, WANT_H))
    return size


def main():
    source = os.path.join(here(), PICTURE)
    if not os.path.isfile(source):
        raise SystemExit("bundled picture not found: %s" % source)
    with open(source, "rb") as handle:
        data = handle.read()
    width, height = check_picture(data)

    folder = out_folder()
    os.makedirs(folder, exist_ok=True)
    destination = os.path.join(folder, ENTRY_NAME)
    # Copy the validated bytes unchanged: what was checked is what
    # the judge sees, with no re-encode in between.
    with open(destination, "wb") as handle:
        handle.write(data)

    # One line for the log; the picture itself does the talking.
    print("wrote %s (%dx%d JPEG, %d bytes, gate cap %d)"
          % (destination, width, height, len(data), BYTE_CAP))
    return 0


if __name__ == "__main__":
    sys.exit(main())
