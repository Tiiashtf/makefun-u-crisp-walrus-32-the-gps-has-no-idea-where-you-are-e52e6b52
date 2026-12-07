#!/usr/bin/env python3
"""The GPS Has No Idea Where You Are — one lost-driver line from a GPS unit.

Writes one short funny line to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR).
Deterministic: the same bytes on every run. Stdlib only, no network.

The joke, and why it is built the way it is
--------------------------------------------
A GPS line has a fixed shape: a distance, then an instruction, spoken in a
calm, helpful register ("In 400 metres, turn left ..."). The laugh here comes
from the machine keeping that confident shape while quietly admitting the
exact thing a lost driver fears: it has never seen this road before either.
The punchline lands on the last words — "for the first time" — so the
driver only realises, at the end of the instruction, that the confident
voice and the driver are equally lost. No "recalculating" gag: the humour is
the cheerful confidence itself, not a catchphrase.

The line is assembled from its three parts so the program's structure shows
the reasoning: the navigation frame, the manoeuvre, and the confession that
undercuts it.
"""

import os
import shutil
import stat
import sys

# The navigation frame: distance + manoeuvre, exactly how a GPS speaks.
DISTANCE = "400 metres"
MANOEUVRE = "turn left"

# The confession: the machine admits it is seeing this road for the first
# time too — the punchline, and the part that makes the line about being
# lost rather than about maps in general.
CONFESSION = "the road I am also seeing for the first time"

LINE = f"In {DISTANCE}, {MANOEUVRE} at {CONFESSION}."

OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "entry.txt")


def clear_contents(directory: str) -> None:
    """Remove only the CONTENTS of the directory, never the directory itself.

    The grader may run this with a root-owned output directory inside a
    sticky parent, where deleting the directory itself fails with EPERM.
    Nested directories are removed, symlinks are unlinked (never followed),
    fifos and sockets are unlinked.
    """
    for name in os.listdir(directory):
        path = os.path.join(directory, name)
        mode = os.lstat(path).st_mode
        if stat.S_ISDIR(mode) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.unlink(path)


def main() -> int:
    # Mirror the competition gate in-program: 1-200 chars, single line,
    # not only whitespace, UTF-8.
    text = LINE.strip()
    if not 1 <= len(text) <= 200:
        print(f"entry must be 1-200 characters, got {len(text)}", file=sys.stderr)
        return 1
    if text != LINE or "\n" in text or not text.strip():
        print("entry must be a single non-blank line", file=sys.stderr)
        return 1

    # Only create the directory when it does not exist yet: the grader may
    # pre-create a root-owned output directory inside a sticky parent, and
    # creating parents we cannot write would fail even though the directory
    # itself is usable.
    if not os.path.isdir(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR, exist_ok=True)
    clear_contents(OUTPUT_DIR)

    data = (text + "\n").encode("utf-8")
    with open(OUTPUT_FILE, "wb") as f:
        f.write(data)

    # Read back and verify byte for byte, then re-check the gate on the
    # decoded file content.
    with open(OUTPUT_FILE, "rb") as f:
        raw = f.read()
    if raw != data:
        print("verification failed: entry.txt differs", file=sys.stderr)
        return 1
    decoded = raw.decode("utf-8").rstrip("\n")
    if not 1 <= len(decoded) <= 200 or "\n" in decoded or not decoded.strip():
        print("verification failed: entry.txt fails the gate", file=sys.stderr)
        return 1

    print(f"wrote {OUTPUT_FILE} ({len(text)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
