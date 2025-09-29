"""Rendering helpers for cube rows."""

from __future__ import annotations

import math
import pathlib
from typing import Iterable, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw

from .colormap import Color, ColorMap

MM_PER_INCH = 25.4
DEFAULT_EDGE_PX = 30
DEFAULT_DPI = 300
DEFAULT_DEPTH_SCALE = 0.5
DEFAULT_DEPTH_DEG = 45.0
MARGIN = 12
VIEW_DIR = (0.0, -1.0, 0.0)
OUTLINE = (40, 40, 40, 255)

VERTICES_3D = [
    (0.0, 0.0, 0.0),
    (1.0, 0.0, 0.0),
    (1.0, 0.0, 1.0),
    (0.0, 0.0, 1.0),
    (0.0, 1.0, 0.0),
    (1.0, 1.0, 0.0),
    (1.0, 1.0, 1.0),
    (0.0, 1.0, 1.0),
]

FACE_SPECS = [
    ("front", [0, 1, 2, 3]),
    ("right", [1, 5, 6, 2]),
    ("top", [3, 2, 6, 7]),
]

Orientation = str


def render_cube_row(
    values: Sequence[float],
    out_path: pathlib.Path,
    colormap: ColorMap,
    *,
    edge_px: float = DEFAULT_EDGE_PX,
    dpi: float = DEFAULT_DPI,
    depth_scale: float = DEFAULT_DEPTH_SCALE,
    depth_deg: float = DEFAULT_DEPTH_DEG,
    orientation: Orientation = "horizontal",
) -> None:
    basis = _compute_basis(edge_px, depth_scale, depth_deg)
    colors = [colormap(value) for value in values]
    faces, min_x, min_y, max_x, max_y = _prepare_faces(values, basis, colors, orientation)

    width = math.ceil(max_x - min_x) + MARGIN * 2
    height = math.ceil(max_y - min_y) + MARGIN * 2
    origin_x = -min_x + MARGIN
    origin_y = -min_y + MARGIN

    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    for _depth, polygon, colour in sorted(faces):
        screen_poly = [
            (round(px + origin_x), round(py + origin_y))
            for px, py in polygon
        ]
        draw.polygon(screen_poly, fill=colour, outline=OUTLINE)

    img.save(out_path, format="PNG", dpi=(dpi, dpi))


def build_colorbar(
    out_path: pathlib.Path,
    colormap: ColorMap,
    cube_count: int,
    *,
    edge_px: float = DEFAULT_EDGE_PX,
    dpi: float = DEFAULT_DPI,
    depth_scale: float = DEFAULT_DEPTH_SCALE,
    depth_deg: float = DEFAULT_DEPTH_DEG,
) -> None:
    if cube_count <= 1:
        values = [0.0]
    else:
        values = list(np.linspace(0.0, 1.0, cube_count))

    render_cube_row(
        values,
        out_path,
        colormap,
        edge_px=edge_px,
        dpi=dpi,
        depth_scale=depth_scale,
        depth_deg=depth_deg,
        orientation="vertical",
    )


def _compute_basis(
    edge_px: float,
    depth_scale: float,
    depth_deg: float,
) -> tuple[tuple[float, float], ...]:
    angle = math.radians(depth_deg)
    vx = (edge_px, 0.0)
    vy = (math.cos(angle) * edge_px * depth_scale, -math.sin(angle) * edge_px * depth_scale)
    vz = (0.0, -edge_px)
    return vx, vy, vz


def _prepare_faces(
    values: Sequence[float],
    basis: tuple[tuple[float, float], ...],
    colors: Iterable[Color],
    orientation: Orientation,
) -> tuple[list[tuple[float, list[tuple[float, float]], Color]], float, float, float, float]:
    faces: list[tuple[float, list[tuple[float, float]], Color]] = []
    min_x = float("inf")
    min_y = float("inf")
    max_x = float("-inf")
    max_y = float("-inf")

    count = len(values)

    for idx, base_color in enumerate(colors):
        if orientation == "horizontal":
            offset = (float(idx), 0.0, 0.0)
        elif orientation == "vertical":
            offset = (0.0, 0.0, float(idx))
        else:
            raise ValueError(f"Unsupported orientation '{orientation}'.")

        front_color = base_color
        right_color = _adjust_brightness(base_color, 0.88)
        top_color = _adjust_brightness(base_color, 1.06)

        for name, indices in FACE_SPECS:
            if orientation == "horizontal" and name == "right" and idx < count - 1:
                continue
            if orientation == "vertical" and name == "top" and idx < count - 1:
                continue

            world_vertices = [
                (
                    VERTICES_3D[i][0] + offset[0],
                    VERTICES_3D[i][1] + offset[1],
                    VERTICES_3D[i][2] + offset[2],
                )
                for i in indices
            ]

            if _dot(_face_normal(indices), VIEW_DIR) < 0:
                continue

            poly = []
            for vertex in world_vertices:
                px, py = _project_point(vertex, basis)
                poly.append((px, py))
                min_x = min(min_x, px)
                min_y = min(min_y, py)
                max_x = max(max_x, px)
                max_y = max(max_y, py)

            if name == "front":
                colour = front_color
            elif name == "right":
                colour = right_color
            else:
                colour = top_color

            depth = sum(_dot(vertex, VIEW_DIR) for vertex in world_vertices) / len(world_vertices)
            faces.append((depth, poly, colour))

    return faces, min_x, min_y, max_x, max_y


def _face_normal(indices: Sequence[int]) -> tuple[float, float, float]:
    a = VERTICES_3D[indices[0]]
    b = VERTICES_3D[indices[1]]
    c = VERTICES_3D[indices[2]]
    return _cross(
        (b[0] - a[0], b[1] - a[1], b[2] - a[2]),
        (c[0] - a[0], c[1] - a[1], c[2] - a[2]),
    )


def _project_point(point: Sequence[float], basis: tuple[tuple[float, float], ...]) -> tuple[float, float]:
    vx, vy, vz = basis
    x, y, z = point
    px = x * vx[0] + y * vy[0] + z * vz[0]
    py = x * vx[1] + y * vy[1] + z * vz[1]
    return px, py


def _adjust_brightness(color: Color, factor: float) -> Color:
    r, g, b, a = color
    return (
        int(max(0, min(255, round(r * factor)))),
        int(max(0, min(255, round(g * factor)))),
        int(max(0, min(255, round(b * factor)))),
        a,
    )


def _dot(a: Sequence[float], b: Sequence[float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(u: Sequence[float], v: Sequence[float]) -> tuple[float, float, float]:
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
