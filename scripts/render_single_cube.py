#!/usr/bin/env python3
"""Render a row of 1×1×1 mm cubes with configurable pixel density and DPI."""

import argparse
import math
from typing import Sequence

from PIL import Image, ImageDraw

MM_PER_INCH = 25.4
DEFAULT_EDGE_PX = 15
DEFAULT_COUNT = 1
DEFAULT_OUT_PATH = "cube_row.png"
DEPTH_SCALE = 0.5
DEPTH_ANGLE_DEG = 45.0

# Cube vertices in model space (mm units)
VERTICES_3D = [
    (0.0, 0.0, 0.0),  # 0: front-bottom-left
    (1.0, 0.0, 0.0),  # 1: front-bottom-right
    (1.0, 0.0, 1.0),  # 2: front-top-right
    (0.0, 0.0, 1.0),  # 3: front-top-left
    (0.0, 1.0, 0.0),  # 4: back-bottom-left
    (1.0, 1.0, 0.0),  # 5: back-bottom-right
    (1.0, 1.0, 1.0),  # 6: back-top-right
    (0.0, 1.0, 1.0),  # 7: back-top-left
]

# Face definitions (front plane faces viewer directly)
FACE_SPECS = [
    ("front", [0, 1, 2, 3], (215, 220, 230, 255)),
    ("right", [1, 5, 6, 2], (185, 190, 200, 255)),
    ("top",   [3, 2, 6, 7], (235, 240, 245, 255)),
]

VIEW_DIR = (0.0, -1.0, 0.0)
MARGIN = 8


def dot(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(u: tuple[float, float, float], v: tuple[float, float, float]) -> tuple[float, float, float]:
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render a row of 1 mm cubes.")
    parser.add_argument(
        "--edge-px",
        type=float,
        default=DEFAULT_EDGE_PX,
        help="Pixel length that represents 1 mm along the cube edge (default: %(default)s)",
    )
    parser.add_argument(
        "--dpi",
        type=float,
        default=None,
        help="Output DPI; defaults to edge_px × 25.4 so 1 mm stays true size.",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=DEFAULT_COUNT,
        help="Number of cubes arranged side by side in a single row (default: %(default)s)",
    )
    parser.add_argument(
        "--out-path",
        default=DEFAULT_OUT_PATH,
        help="Destination PNG path (default: %(default)s)",
    )

    args = parser.parse_args()
    if args.edge_px <= 0:
        parser.error("--edge-px must be positive")
    if args.dpi is not None and args.dpi <= 0:
        parser.error("--dpi must be positive when provided")
    if args.count < 1:
        parser.error("--count must be at least 1")
    return args


def main() -> None:
    args = parse_args()

    edge_px = args.edge_px
    dpi = args.dpi if args.dpi is not None else edge_px * MM_PER_INCH
    cube_count = args.count
    out_path = args.out_path

    depth_angle = math.radians(DEPTH_ANGLE_DEG)
    vx = (edge_px, 0.0)
    vy = (
        math.cos(depth_angle) * edge_px * DEPTH_SCALE,
        -math.sin(depth_angle) * edge_px * DEPTH_SCALE,
    )
    vz = (0.0, -edge_px)

    def project_point(point: Sequence[float]) -> tuple[float, float]:
        x, y, z = point
        px = x * vx[0] + y * vy[0] + z * vz[0]
        py = x * vx[1] + y * vy[1] + z * vz[1]
        return px, py

    faces: list[tuple[float, list[tuple[float, float]], tuple[int, int, int, int]]] = []
    min_x = float("inf")
    min_y = float("inf")
    max_x = float("-inf")
    max_y = float("-inf")

    for idx in range(cube_count):
        offset_x = float(idx)

        for name, indices, colour in FACE_SPECS:
            if name == "right" and idx < cube_count - 1:
                continue

            a = VERTICES_3D[indices[0]]
            b = VERTICES_3D[indices[1]]
            c = VERTICES_3D[indices[2]]
            u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
            v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
            normal = cross(u, v)
            if dot(normal, VIEW_DIR) < 0:
                continue

            world_vertices = [
                (VERTICES_3D[i][0] + offset_x, VERTICES_3D[i][1], VERTICES_3D[i][2])
                for i in indices
            ]

            poly_2d = []
            for vertex in world_vertices:
                px, py = project_point(vertex)
                poly_2d.append((px, py))
                if px < min_x:
                    min_x = px
                if py < min_y:
                    min_y = py
                if px > max_x:
                    max_x = px
                if py > max_y:
                    max_y = py

            depth = sum(dot(vertex, VIEW_DIR) for vertex in world_vertices) / len(world_vertices)
            faces.append((depth, poly_2d, colour))

    width = math.ceil(max_x - min_x) + MARGIN * 2
    height = math.ceil(max_y - min_y) + MARGIN * 2
    origin_x = -min_x + MARGIN
    origin_y = -min_y + MARGIN

    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    outline = (40, 40, 40, 255)

    for depth, polygon, colour in sorted(faces):
        screen_poly = [
            (round(px + origin_x), round(py + origin_y))
            for px, py in polygon
        ]
        draw.polygon(screen_poly, fill=colour, outline=outline)

    img.save(out_path, format="PNG", dpi=(dpi, dpi))
    print(
        f"Saved: {out_path} ({width}x{height}px) at {dpi:.1f} DPI with {cube_count} cube(s)"
    )


if __name__ == "__main__":
    main()
