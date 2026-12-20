#!/usr/bin/env python3
"""Entry point: copy the pre-rendered wordless heist image to the output.

Stdlib only. The artwork (entry.png, 1024x1024) was rendered locally by
render.py; the grader environment needs no imaging library.
"""
import os
import shutil
from pathlib import Path


def output_dir() -> Path:
    # MAKEFUN_OUTPUT_DIR wins when set; otherwise the sealed /output gate.
    env = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return Path(env) if env else Path("/output")


def main() -> None:
    # Resolve beside this file so cwd / read-only repo mounts still work;
    # never clear the output directory, just place entry.png inside it.
    src = Path(__file__).resolve().parent / "entry.png"
    dst_dir = output_dir()
    dst_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst_dir / "entry.png")
    print(f"wrote {dst_dir / 'entry.png'} ({src.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
