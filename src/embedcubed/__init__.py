"""EmbedCubed: render embedding vectors as rows of shaded cubes."""

from .aggregation import BUILTIN_AGGREGATIONS, apply_aggregation, resolve_aggregation
from .colormap import BUILTIN_COLORMAPS, resolve_colormap
from .io import load_embeddings, save_array
from .rendering import (
    DEFAULT_DEPTH_DEG,
    DEFAULT_DEPTH_SCALE,
    DEFAULT_DPI,
    DEFAULT_EDGE_PX,
    build_colorbar,
    render_cube_row,
)

__all__ = [
    "BUILTIN_AGGREGATIONS",
    "BUILTIN_COLORMAPS",
    "DEFAULT_DEPTH_DEG",
    "DEFAULT_DEPTH_SCALE",
    "DEFAULT_DPI",
    "DEFAULT_EDGE_PX",
    "apply_aggregation",
    "build_colorbar",
    "load_embeddings",
    "render_cube_row",
    "resolve_aggregation",
    "resolve_colormap",
    "save_array",
]
