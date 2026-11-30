"""Copy the bundled entry image to the grader output folder.

The competition gate accepts a PNG or JPEG named entry.png, at most
1048576 bytes and at most 1024 by 1024 pixels, written to /output
(or to $MAKEFUN_OUTPUT_DIR when that variable is set locally).
This program ships the finished picture beside itself and copies
its bytes verbatim, so two runs always produce identical output.
Boundary violations are reported on stderr but never block the copy.
"""

import os
import sys
from pathlib import Path

BYTE_LIMIT = 1048576
PIXEL_LIMIT = 1024
COPY_CHUNK = 65536

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
JPEG_START = b"\xff\xd8"

# Start-of-frame markers that carry image dimensions. The set skips
# the Huffman table (C4), JPEG extension (C8) and arithmetic coding
# conditioning (CC) markers, which share the Cx range but hold no size.
FRAME_MARKERS = frozenset(
    (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
     0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF)
)
# Markers with no length field and no payload.
LONE_MARKERS = frozenset((0x01, 0xD8, 0xD9, 0xD0, 0xD1, 0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7))


def read_png_size(blob):
    """Return (width, height) from the IHDR chunk, or None."""
    if len(blob) < 24:
        return None
    if blob[12:16] != b"IHDR":
        return None
    width = int.from_bytes(blob[16:20], "big")
    height = int.from_bytes(blob[20:24], "big")
    return (width, height)


def read_jpeg_size(blob):
    """Walk JPEG segments until a frame header yields (width, height)."""
    cursor = 2
    total = len(blob)
    while cursor + 4 <= total:
        if blob[cursor] != 0xFF:
            return None
        # Skip any fill bytes padding the marker prefix.
        marker_at = cursor + 1
        while marker_at < total and blob[marker_at] == 0xFF:
            marker_at += 1
        if marker_at >= total:
            return None
        marker = blob[marker_at]
        if marker in LONE_MARKERS:
            cursor = marker_at + 1
            continue
        if marker == 0xDA:  # start of scan: compressed data begins
            return None
        length_at = marker_at + 1
        if length_at + 2 > total:
            return None
        seg_len = int.from_bytes(blob[length_at:length_at + 2], "big")
        if seg_len < 2:
            return None
        if marker in FRAME_MARKERS:
            # Payload layout: precision(1) height(2) width(2)
            dims_at = length_at + 2
            if dims_at + 5 > total:
                return None
            height = int.from_bytes(blob[dims_at + 1:dims_at + 3], "big")
            width = int.from_bytes(blob[dims_at + 3:dims_at + 5], "big")
            return (width, height)
        cursor = length_at + seg_len
    return None


def findProblems(image_path):
    """Collect every gate-boundary violation for image_path.

    Returns a list of human-readable problem strings; an empty list
    means the file sits inside all limits. The caller decides what
    to do with the findings -- this function only inspects.
    """
    problems = []

    if not image_path.is_file():
        problems.append("source image is missing: %s" % image_path)
        return problems

    size_bytes = image_path.stat().st_size
    if size_bytes > BYTE_LIMIT:
        problems.append(
            "file size %d bytes exceeds limit %d bytes" % (size_bytes, BYTE_LIMIT)
        )
    if size_bytes == 0:
        problems.append("file is empty")
        return problems

    try:
        with image_path.open("rb") as handle:
            blob = handle.read()
    except OSError as exc:
        problems.append("source image cannot be read: %s" % exc)
        return problems

    dims = None
    if blob.startswith(PNG_SIGNATURE):
        dims = read_png_size(blob)
        if dims is None:
            problems.append("PNG header is truncated or lacks an IHDR chunk")
    elif blob.startswith(JPEG_START):
        dims = read_jpeg_size(blob)
        if dims is None:
            problems.append("JPEG segments are truncated or lack a frame header")
    else:
        problems.append("file is neither PNG nor JPEG (unrecognised leading bytes)")

    if dims is not None:
        width, height = dims
        if width > PIXEL_LIMIT:
            problems.append("width %d px exceeds limit %d px" % (width, PIXEL_LIMIT))
        if height > PIXEL_LIMIT:
            problems.append("height %d px exceeds limit %d px" % (height, PIXEL_LIMIT))
        if width == 0 or height == 0:
            problems.append("image declares a zero dimension (%dx%d)" % (width, height))

    return problems


def stream_copy(source, target):
    """Copy source to target in fixed-size chunks, byte for byte."""
    with source.open("rb") as reader, target.open("wb") as writer:
        while True:
            block = reader.read(COPY_CHUNK)
            if not block:
                break
            writer.write(block)


def destination_file():
    """Resolve where entry.png must land for this run."""
    override = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    folder = Path(override) if override else Path("/output")
    return folder / "entry.png"


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    target = destination_file()

    for complaint in findProblems(source):
        print("entry.png: %s" % complaint, file=sys.stderr)

    if not source.is_file():
        print("entry.png: cannot copy, source file absent", file=sys.stderr)
        return 1

    target.parent.mkdir(parents=True, exist_ok=True)
    # Local runs may point the output folder at the source folder
    # itself; copying a file onto itself would truncate it, so in
    # that one case the bytes are already where they belong.
    try:
        same_place = target.exists() and source.resolve() == target.resolve()
    except OSError:
        same_place = False
    if not same_place:
        stream_copy(source, target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
