#!/usr/bin/env python3
"""Generate a synthetic embeddings array for experimentation."""

from __future__ import annotations

import argparse

import numpy as np

from embedcubed.io import save_array


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate random embeddings and save them as .npy.")
    parser.add_argument("--rows", type=int, default=8, help="Number of embedding rows to generate.")
    parser.add_argument("--length", type=int, default=16, help="Length of each embedding vector.")
    parser.add_argument("--min", type=float, default=0.0, dest="min_value", help="Minimum random value.")
    parser.add_argument("--max", type=float, default=1.0, dest="max_value", help="Maximum random value.")
    parser.add_argument(
        "--out",
        default="data/embeddings.npy",
        help="Path to the output .npy file (directories are created automatically).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.rows <= 0:
        raise SystemExit("--rows must be positive.")
    if args.length <= 0:
        raise SystemExit("--length must be positive.")
    if args.max_value <= args.min_value:
        raise SystemExit("--max must be greater than --min.")

    rng = np.random.default_rng()
    embeddings = rng.uniform(args.min_value, args.max_value, size=(args.rows, args.length))
    save_array(args.out, embeddings)
    print(f"Saved embeddings with shape {embeddings.shape} to {args.out}.")


if __name__ == "__main__":
    main()
