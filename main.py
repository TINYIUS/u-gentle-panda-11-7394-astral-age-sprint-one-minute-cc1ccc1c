"""Copy the bundled keyframe still into the harness output folder.

The entry point for this sprint is deliberately tiny: it takes the
keyframes.jpg sitting next to this script and places a copy at
entry.png inside the directory named by MAKEFUN_OUTPUT_DIR.
"""

import os
import shutil
import sys
from pathlib import Path


def locate_source() -> Path:
    here = Path(__file__).resolve().parent
    return here / "keyframes.jpg"


def destination_folder() -> Path:
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.png")
    candidate = Path(raw)
    if candidate.suffix.lower() == ".png":
        return candidate.parent
    return candidate


def main() -> int:
    picture = locate_source()
    folder = destination_folder()
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "entry.png"
    shutil.copyfile(picture, target)
    print(str(target))
    return 0


if __name__ == "__main__":
    sys.exit(main())
