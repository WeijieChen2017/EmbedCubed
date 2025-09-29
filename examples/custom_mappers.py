"""Examples of custom aggregation and colormap functions."""

from __future__ import annotations

import numpy as np


def rms(data: np.ndarray) -> np.ndarray:
    """Root-mean-square aggregation normalised to [0, 1]."""
    squared = np.square(data)
    rms_values = np.sqrt(np.mean(squared, axis=0))
    max_value = rms_values.max(initial=1.0)
    if max_value == 0:
        return rms_values
    return rms_values / max_value


def hot_map(value: float) -> tuple[float, float, float, float]:
    """Classic HOT palette (black → red → yellow → white)."""
    v = max(0.0, min(1.0, float(value)))

    if v < 1.0 / 3.0:
        r = 3.0 * v
        g = 0.0
        b = 0.0
    elif v < 2.0 / 3.0:
        r = 1.0
        g = 3.0 * v - 1.0
        b = 0.0
    else:
        r = 1.0
        g = 1.0
        b = 3.0 * v - 2.0

    return r, g, b, 1.0
