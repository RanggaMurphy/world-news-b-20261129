"""Grader entrypoint for the 29 November 2026 edition.

Stdlib only: the grader image is python:3.13-slim with no Pillow and
no fonts, so this module must not import anything beyond the standard
library. It copies the pre-rendered entry.png to the output directory
the grader provides.

Output directory precedence:
    1. MAKEFUN_BOT_DIR
    2. MAKEFUN_OUTPUT_DIR
    3. this file's own folder
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = os.path.join(HERE, "entry.png")


def output_dir():
    return (os.environ.get("MAKEFUN_BOT_DIR")
            or os.environ.get("MAKEFUN_OUTPUT_DIR")
            or HERE)


def main(argv):
    if not os.path.exists(ENTRY):
        print("error: entry.png missing next to main.py", file=sys.stderr)
        return 1
    dest_dir = output_dir()
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, "entry.png")
    shutil.copyfile(ENTRY, dest)
    size = os.path.getsize(dest)
    print("copied entry.png (%d bytes) to %s" % (size, dest))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
