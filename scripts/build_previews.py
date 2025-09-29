#!/usr/bin/env python3
"""Generate stacked embedding previews with a compact colour bar."""

from __future__ import annotations

import argparse
import pathlib
from typing import Iterable

from PIL import Image

DEMO_COUNT = 8
GAP = 16


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "paths",
        nargs="+",
        help=(
            "Directories containing embedding_XX.png and colorbar.png files. "
            "Outputs are written beside the inputs as 'embedding_stack.png'."
        ),
    )
    return parser.parse_args(argv)


def build_stack(directory: pathlib.Path) -> None:
    embeds = [directory / f"embedding_{idx:02d}.png" for idx in range(DEMO_COUNT)]
    if not all(path.exists() for path in embeds):
        raise FileNotFoundError(f"Missing embedding images in {directory}.")

    rows = [Image.open(path) for path in embeds]
    colorbar_path = directory / "colorbar.png"
    if not colorbar_path.exists():
        raise FileNotFoundError(f"Missing colorbar.png in {directory}.")
    colorbar = Image.open(colorbar_path)

    row_width = max(img.width for img in rows)
    total_height = sum(img.height for img in rows)

    if colorbar.height != total_height:
        scale = total_height / colorbar.height
        new_width = max(1, int(round(colorbar.width * scale)))
        colorbar = colorbar.resize((new_width, total_height), Image.LANCZOS)

    canvas = Image.new("RGBA", (row_width + GAP + colorbar.width, total_height), (255, 255, 255, 0))

    y = 0
    for img in rows:
        canvas.paste(img, (0, y))
        y += img.height

    canvas.paste(colorbar, (row_width + GAP, 0))

    out_path = directory / "embedding_stack.png"
    canvas.save(out_path)
    print(f"Wrote {out_path}")


def main(argv: Iterable[str] | None = None) -> None:
    args = parse_args(argv)
    for raw_path in args.paths:
        build_stack(pathlib.Path(raw_path))


if __name__ == "__main__":
    main()
