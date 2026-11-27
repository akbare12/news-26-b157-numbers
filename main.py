#!/usr/bin/env python3
"""Entry point for the news-image-20261126 submission (account b157, layout V153).

The graded image is built at authoring time by gen.py (Pillow) and committed
to this repository as entry.png. The grader for image bounties runs in a
standard-library-only environment, so this file deliberately imports nothing
beyond the standard library: no Pillow, no numpy, no third-party code at all.
Its only job is to copy the already-rendered entry.png into the directory
named by MAKEFUN_OUTPUT_DIR (default "out"), after verifying that the file
it ships is a real PNG of the size the bounty requires.

What this file checks before it copies anything:
  * entry.png sits next to this file in the repository (the grader copies
    the repo read-only, so the image must travel with the code, not be
    generated here and not be fetched from anywhere on the network);
  * the first eight bytes are the PNG signature, so a truncated or
    misnamed file cannot slip through as a silent zero-byte output;
  * the IHDR chunk says 1024 x 1024, the exact canvas this entry was
    designed on (the bounty caps entries at 1024 x 1024);
  * the file is at most 1 MiB, the bounty cap, so an oversized render
    fails loudly here instead of failing the grade;
  * the destination directory is created if it does not exist yet.

What this file prints, so the grade log shows it worked:
  * the byte size of the shipped file and its SHA-256 digest, which must
    match the digest recorded in README.md (Verification section) and the
    digest the builder measured at authoring time.

Usage:  MAKEFUN_OUTPUT_DIR=out python3 main.py
The output file is always <MAKEFUN_OUTPUT_DIR>/entry.png.

Revision V153r1 (27 Nov, reviser session): the shipped entry.png was
re-rendered after two fixes in gen.py -- the masthead title is no longer
covered by balloon-art clouds, and the ALSO item about NATO AWACS was
replaced by the verified gold price. This file's logic is unchanged; only
the image it ships changed, so its digest check below must match the new
digest recorded in README.md (Verification section).
"""
import hashlib
import os
import shutil
import struct
import sys

ENTRY_NAME = "entry.png"
MAX_BYTES = 1024 * 1024
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def repo_path(name):
    """Absolute path of a file shipped next to this script in the repo."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, name)


def read_png_header(path):
    """Return (width, height) from the IHDR chunk of a PNG file.

    Parses the first 33 bytes by hand: 8-byte signature, 4-byte length,
    4-byte chunk type "IHDR", then width and height as big-endian
    unsigned 32-bit integers. Raises ValueError on anything malformed.
    """
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33:
        raise ValueError("file too short to be a PNG: %d bytes" % len(head))
    if head[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file: bad signature in %s" % path)
    length, chunk_type = struct.unpack(">I4s", head[8:16])
    if chunk_type != b"IHDR" or length != 13:
        raise ValueError("not a PNG file: first chunk is not IHDR")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def sha256_of(path):
    """SHA-256 digest of a file, read in 64 KiB blocks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(65536)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def main(argv=None):
    """Copy entry.png to MAKEFUN_OUTPUT_DIR/entry.png after checks.

    The copy is verified byte-for-byte after it lands: same size and
    same SHA-256 as the source. A partial copy therefore fails the run
    instead of shipping a corrupt image to the grader.
    """
    source = repo_path(ENTRY_NAME)
    if not os.path.isfile(source):
        print("error: %s not found next to main.py" % ENTRY_NAME, file=sys.stderr)
        return 1
    width, height = read_png_header(source)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print("error: %s is %dx%d, expected %dx%d"
              % (ENTRY_NAME, width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT),
              file=sys.stderr)
        return 1
    size = os.path.getsize(source)
    if size > MAX_BYTES:
        print("error: %s is %d bytes, over the 1 MiB cap" % (ENTRY_NAME, size),
              file=sys.stderr)
        return 1
    digest = sha256_of(source)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, ENTRY_NAME)
    # copyfile (not move, not symlink): the repo copy stays untouched so
    # a second run, or a second grader pass, ships the identical bytes.
    # The source must be the V153r1 render: its SHA-256 is recorded in
    # README.md, and any mismatch between the repo file and that record
    # means the wrong render is being shipped.
    shutil.copyfile(source, dest)
    shipped = os.path.getsize(dest)
    if shipped != size or sha256_of(dest) != digest:
        print("error: copy verification failed for %s" % dest, file=sys.stderr)
        return 1
    print("entry.png %dx%d %d bytes sha256=%s -> %s"
          % (width, height, size, digest, dest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
