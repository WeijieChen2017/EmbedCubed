"""Command-line interface for rendering embedding rows as cube visuals."""

from __future__ import annotations

import argparse
import pathlib
from typing import Iterable

import numpy as np

from .aggregation import apply_aggregation, resolve_aggregation
from .colormap import resolve_colormap
from .io import load_embeddings, save_array
from .rendering import (
    DEFAULT_DEPTH_DEG,
    DEFAULT_DEPTH_SCALE,
    DEFAULT_DPI,
    DEFAULT_EDGE_PX,
    build_colorbar,
    render_cube_row,
)


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render each embedding row as an isometric cube strip.",
    )
    parser.add_argument(
        "--embeddings",
        default="data/embeddings.npy",
        help="Path to a .npy file containing embeddings (1D or 2D array).",
    )
    parser.add_argument(
        "--output-dir",
        default="artifacts",
        help="Directory to store rendered PNGs and aggregated arrays.",
    )
    parser.add_argument(
        "--colormap",
        default="jet",
        help="Colormap to use. 'jet' or any Matplotlib colormap, or module:function.",
    )
    parser.add_argument(
        "--aggregation",
        default="max",
        help="Aggregation method: max, mean, median, or custom callable via module:function.",
    )
    parser.add_argument(
        "--edge-px",
        type=float,
        default=DEFAULT_EDGE_PX,
        help="Pixels used to represent one millimetre edge length.",
    )
    parser.add_argument(
        "--dpi",
        type=float,
        default=DEFAULT_DPI,
        help="Target DPI for the output PNGs.",
    )
    parser.add_argument(
        "--depth-scale",
        type=float,
        default=DEFAULT_DEPTH_SCALE,
        help="Foreshortening factor applied to the depth axis (0-1].",
    )
    parser.add_argument(
        "--depth-deg",
        type=float,
        default=DEFAULT_DEPTH_DEG,
        help="Angle in degrees for the depth axis.",
    )
    parser.add_argument(
        "--no-colorbar",
        action="store_true",
        help="Skip generating a vertical colorbar.",
    )
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> None:
    args = parse_args(argv)

    if args.edge_px <= 0:
        raise SystemExit("--edge-px must be positive.")
    if args.dpi <= 0:
        raise SystemExit("--dpi must be positive.")
    if not (0.0 < args.depth_scale <= 1.0):
        raise SystemExit("--depth-scale must be in (0, 1].")

    embeddings = load_embeddings(args.embeddings)
    if embeddings.size == 0:
        raise SystemExit("Embeddings array is empty.")

    colormap_name, colormap = resolve_colormap(args.colormap)
    aggregation_name, aggregation = resolve_aggregation(args.aggregation)

    output_dir = pathlib.Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    for idx, row in enumerate(embeddings):
        out_path = output_dir / f"embedding_{idx:02d}.png"
        render_cube_row(
            row,
            out_path,
            colormap,
            edge_px=args.edge_px,
            dpi=args.dpi,
            depth_scale=args.depth_scale,
            depth_deg=args.depth_deg,
            orientation="horizontal",
        )

    aggregated = apply_aggregation(embeddings, aggregation)
    agg_slug = _slugify(aggregation_name)

    aggregation_image = output_dir / f"aggregation_{agg_slug}.png"
    render_cube_row(
        aggregated,
        aggregation_image,
        colormap,
        edge_px=args.edge_px,
        dpi=args.dpi,
        depth_scale=args.depth_scale,
        depth_deg=args.depth_deg,
        orientation="horizontal",
    )

    aggregation_array = output_dir / f"aggregation_{agg_slug}.npy"
    save_array(aggregation_array, aggregated)

    if not args.no_colorbar:
        build_colorbar(
            output_dir / "colorbar.png",
            colormap,
            cube_count=aggregated.shape[0],
            edge_px=args.edge_px,
            dpi=args.dpi,
            depth_scale=args.depth_scale,
            depth_deg=args.depth_deg,
        )

    _print_summary(
        output_dir,
        num_rows=embeddings.shape[0],
        colormap=colormap_name,
        aggregation=aggregation_name,
        aggregation_image=aggregation_image,
        aggregation_array=aggregation_array,
    )


def _slugify(text: str) -> str:
    cleaned = [c.lower() if c.isalnum() else "_" for c in text]
    slug = "".join(cleaned).strip("_")
    return slug or "custom"


def _print_summary(
    output_dir: pathlib.Path,
    *,
    num_rows: int,
    colormap: str,
    aggregation: str,
    aggregation_image: pathlib.Path,
    aggregation_array: pathlib.Path,
) -> None:
    print(f"Rendered {num_rows} embedding row(s) to {output_dir}.")
    print(f"Colormap: {colormap}")
    print(f"Aggregation: {aggregation}")
    print(f"Aggregation image: {aggregation_image}")
    print(f"Aggregation data: {aggregation_array}")


if __name__ == "__main__":  # pragma: no cover
    main()
