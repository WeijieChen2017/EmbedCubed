"""Colormap utilities for mapping scalar values to RGBA colours."""

from __future__ import annotations

from typing import Callable, Sequence, Tuple

from .utils import clamp, load_callable

Color = Tuple[int, int, int, int]
ColorMap = Callable[[float], Color]


def _clamp_byte(value: float) -> int:
    return int(max(0, min(255, round(value))))


def jet(value: float) -> Color:
    """Return a soft Jet-inspired colour for *value* in [0, 1]."""
    v = clamp(float(value))
    r = clamp(1.5 - abs(4.0 * v - 3.0))
    g = clamp(1.5 - abs(4.0 * v - 2.0))
    b = clamp(1.5 - abs(4.0 * v - 1.0))

    base = [int(round(channel * 255.0)) for channel in (r, g, b)]
    gray_target = 180
    saturation = 0.35

    softened = [
        _clamp_byte(gray_target + (channel - gray_target) * saturation)
        for channel in base
    ]
    return softened[0], softened[1], softened[2], 255


BUILTIN_COLORMAPS: dict[str, ColorMap] = {"jet": jet}


def resolve_colormap(spec: str) -> tuple[str, ColorMap]:
    """Resolve a colour map specification.

    * ``jet`` uses the built-in soft Jet palette.
    * ``name`` (without colon) tries to load a Matplotlib colormap of the same name.
    * ``module:function`` or ``path/to/file.py:function`` loads a custom callable.
    """
    if not spec:
        raise ValueError("Colormap specification must be a non-empty string.")

    lowered = spec.lower()
    if lowered in BUILTIN_COLORMAPS:
        return lowered, BUILTIN_COLORMAPS[lowered]

    if ":" in spec:
        custom = load_callable(spec)
        return spec, _wrap_custom_colormap(custom)

    try:
        return spec, _matplotlib_colormap(spec)
    except ImportError as exc:
        raise ImportError(
            "Matplotlib is required for non-built-in colormaps. Install 'matplotlib' "
            "or provide a custom callable via 'module:function'."
        ) from exc
    except ValueError as exc:
        raise ValueError(f"Unknown Matplotlib colormap '{spec}'.") from exc


def _wrap_custom_colormap(func: Callable[[float], Sequence[float]]) -> ColorMap:
    def wrapper(value: float) -> Color:
        colour = func(value)
        return _normalize_colour(colour)

    return wrapper


def _matplotlib_colormap(name: str) -> ColorMap:
    import matplotlib.cm as cm

    cmap = cm.get_cmap(name)

    def wrapper(value: float) -> Color:
        r, g, b, a = cmap(clamp(value))
        return (
            _clamp_byte(r * 255.0),
            _clamp_byte(g * 255.0),
            _clamp_byte(b * 255.0),
            _clamp_byte(a * 255.0),
        )

    return wrapper


def _normalize_colour(colour: Sequence[float]) -> Color:
    values = list(colour)
    if len(values) not in (3, 4):
        raise ValueError("Custom colormap functions must return 3 or 4 values.")

    if len(values) == 3:
        values.append(1.0)

    if any(abs(component) > 1.0 for component in values):
        bytes_values = [_clamp_byte(component) for component in values]
    else:
        bytes_values = [_clamp_byte(component * 255.0) for component in values]

    return bytes_values[0], bytes_values[1], bytes_values[2], bytes_values[3]
