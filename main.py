#!/usr/bin/env python3
"""He Tucked the Clock In.

Entry for "World's Worst Alarm Clock: Wake the Cat".

The picture tells the whole joke without a caption. A very large
orange tabby is fast asleep, curled protectively around a tiny
twin-bell alarm clock. One heavy paw is pulling a small knitted
blanket over the clock, exactly the way a parent tucks a child
into bed at night.

The clock, meanwhile, has clearly lost. Its eyelids droop, its
two bells sag like exhausted ears, its little arms hang limp,
its ringing hammer lies dropped on the rug, and its mouth is
open in a small, defeated yawn. It arrived to wake the cat up.
Instead, the cat put the alarm clock to sleep.

There is no text in the image at all: no letters, no numerals,
and no words on the clock face, only plain tick marks. Anyone
can read the scene in a second, in any language.

How this program works
-----------------------
The finished artwork ships in this repository as ``clock.jpg``,
a 1024x1024 JPEG. At grading time this script:

1. locates ``clock.jpg`` next to itself,
2. reads the file and validates it against the entry gate,
3. copies the validated bytes, unchanged, to ``entry.png``
   inside ``$MAKEFUN_OUTPUT_DIR`` (or ``/output`` by default).

Only the Python standard library is used. In particular there
is no PIL import, because the grading environment is not
guaranteed to provide an image library. JPEG validation is
done by walking the file's own markers, so the exact bytes
that were checked are the exact bytes the judge receives.
"""

import os
import sys

# Name of the artwork bundled in this repository.
PICTURE_NAME = "clock.jpg"

# Name the grader expects for the submitted entry file.
ENTRY_NAME = "entry.png"

# The sealed gate accepts at most one mebibyte.
BYTE_CAP = 1_048_576

# The sealed gate requires exactly this frame size.
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024

# JPEG start-of-image and end-of-image markers.
SOI = b"\xff\xd8"
EOI = b"\xff\xd9"

# Start-of-frame markers that carry the image dimensions.
# The gaps (C4, C8, CC) are deliberately excluded: those are
# Huffman-table, reserved, and arithmetic-coding markers,
# not frame headers, and must never be read as dimensions.
SOF_MARKERS = frozenset(
    [
        0xC0,
        0xC1,
        0xC2,
        0xC3,
        0xC5,
        0xC6,
        0xC7,
        0xC9,
        0xCA,
        0xCB,
        0xCD,
        0xCE,
        0xCF,
    ]
)


def script_folder():
    """Return the folder that contains this file.

    The bundled picture lives beside the script, so resolving
    paths from ``__file__`` keeps the program working no matter
    which working directory the grader launches it from.
    """
    return os.path.dirname(os.path.abspath(__file__))


def picture_path():
    """Return the absolute path of the bundled artwork."""
    return os.path.join(script_folder(), PICTURE_NAME)


def output_folder():
    """Return the folder the entry must be written to.

    ``MAKEFUN_OUTPUT_DIR`` wins when it is set; otherwise the
    conventional ``/output`` folder is used. Callers create the
    folder if needed but must never delete or empty it: on the
    grader it may be a mount point, where removal fails.
    """
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        return configured
    return "/output"


def entry_path():
    """Return the absolute path of the entry file to write."""
    return os.path.join(output_folder(), ENTRY_NAME)


def read_picture(path):
    """Read the bundled picture, failing clearly if absent."""
    if not os.path.isfile(path):
        raise SystemExit("bundled picture not found: %s" % path)
    with open(path, "rb") as handle:
        return handle.read()


def is_standalone(marker):
    """Return True for markers that carry no payload segment.

    Restart markers (D0-D7) and TEM (01) stand alone in the
    stream, so the marker walk simply steps over them instead
    of trying to read a segment length that is not there.
    """
    if 0xD0 <= marker <= 0xD7:
        return True
    return marker == 0x01


def segment_length(data, pos):
    """Return the payload length of the segment at ``pos``.

    ``pos`` points at the 0xFF byte of a marker. The two bytes
    after the marker code hold a big-endian length that counts
    its own two bytes. ``None`` means the segment is truncated
    or malformed, in which case the file cannot be trusted.
    """
    if pos + 4 > len(data):
        return None
    length = (data[pos + 2] << 8) | data[pos + 3]
    if length < 2:
        return None
    if pos + 2 + length > len(data):
        return None
    return length


def frame_size(data, pos):
    """Read (width, height) from a start-of-frame segment.

    After the marker and length come one byte of sample
    precision, then height and width as big-endian shorts.
    """
    height = (data[pos + 5] << 8) | data[pos + 6]
    width = (data[pos + 7] << 8) | data[pos + 8]
    return (width, height)


def jpeg_size(data):
    """Return (width, height) from the first frame header.

    The walk starts just after the start-of-image marker and
    steps from segment to segment. Entropy-coded scan data is
    never entered, because the frame header always appears
    before the scan begins. ``None`` is returned when no
    readable frame header exists.
    """
    if len(data) < 4 or data[0:2] != SOI:
        return None
    pos = 2
    while pos + 1 < len(data):
        if data[pos] != 0xFF:
            # Not a marker start; resynchronise one byte on.
            pos += 1
            continue
        marker = data[pos + 1]
        if marker == 0xD8:
            # A stray start-of-image marker: skip over it.
            pos += 2
            continue
        if marker == 0xD9:
            # End of image before any frame: nothing to size.
            return None
        if is_standalone(marker):
            pos += 2
            continue
        length = segment_length(data, pos)
        if length is None:
            return None
        if marker in SOF_MARKERS:
            return frame_size(data, pos)
        pos += 2 + length
    return None


def check_picture(data):
    """Validate the artwork against the competition gate.

    The gate wants a whole JPEG, at most 1 MiB, exactly
    1024x1024. Every failure stops the program with a plain
    explanation, because shipping an entry the gate would
    reject helps nobody. On success the frame size is
    returned for the log line.
    """
    if len(data) > BYTE_CAP:
        raise SystemExit(
            "clock.jpg is %d bytes, over the 1 MiB cap (%d)"
            % (len(data), BYTE_CAP)
        )
    if len(data) < 4 or data[0:2] != SOI:
        raise SystemExit("clock.jpg lacks a JPEG SOI marker")
    if data[-2:] != EOI:
        raise SystemExit("clock.jpg lacks a JPEG EOI marker")
    size = jpeg_size(data)
    if size is None:
        raise SystemExit("clock.jpg has no readable SOF frame header")
    if size != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise SystemExit(
            "clock.jpg is %dx%d, expected %dx%d"
            % (size[0], size[1], EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    return size


def write_entry(data, destination):
    """Write the validated bytes to the entry path.

    The destination folder is created when missing, but it is
    never removed or cleared first. The bytes are written
    exactly as read: no re-encoding, no metadata rewriting,
    so what was validated is what gets judged.
    """
    folder = os.path.dirname(destination)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(destination, "wb") as handle:
        handle.write(data)


def main():
    """Validate the bundled picture and emit it as the entry."""
    data = read_picture(picture_path())
    width, height = check_picture(data)
    assert (width, height) == (EXPECTED_WIDTH, EXPECTED_HEIGHT)
    destination = entry_path()
    write_entry(data, destination)
    assert os.path.getsize(destination) == len(data)
    print(
        "entry ready: wrote %s (%dx%d JPEG, %d bytes, gate cap %d)"
        % (destination, width, height, len(data), BYTE_CAP)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
