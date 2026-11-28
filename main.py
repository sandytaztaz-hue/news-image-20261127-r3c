"""Entry point for the news-image-20261127 broadsheet.

The finished image ships in this repo as entry.png. This script only
copies it to the grader's output directory. Standard library only:
nothing is installed before this runs, so no third-party import may
appear here.
"""

import os
import shutil
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    src = here / "entry.png"
    if not src.is_file():
        raise FileNotFoundError(f"shipped image not found next to main.py: {src}")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, out_dir / "entry.png")


if __name__ == "__main__":
    main()
