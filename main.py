"""Copy the finished entry image to the grader's output directory.

The repository already holds the finished image as entry.png next to
this file. This program just copies it into MAKEFUN_OUTPUT_DIR
(default /output) as entry.png, using only the Python standard
library so it runs on the grader's stdlib-only Python 3.13.
"""

import os
import shutil
from pathlib import Path


def main():
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)

    source = Path(__file__).resolve().parent / "entry.png"
    destination = output_dir / "entry.png"

    if not source.is_file():
        raise FileNotFoundError(
            f"entry.png not found next to main.py: {source}"
        )

    shutil.copyfile(source, destination)


if __name__ == "__main__":
    main()
