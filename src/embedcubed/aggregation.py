"""Aggregation helpers for embedding arrays."""

from __future__ import annotations

from typing import Callable

import numpy as np

from .utils import load_callable

Aggregator = Callable[[np.ndarray], np.ndarray]


def _agg_max(data: np.ndarray) -> np.ndarray:
    return np.max(data, axis=0)


def _agg_mean(data: np.ndarray) -> np.ndarray:
    return np.mean(data, axis=0)


def _agg_median(data: np.ndarray) -> np.ndarray:
    return np.median(data, axis=0)


BUILTIN_AGGREGATIONS: dict[str, Aggregator] = {
    "max": _agg_max,
    "mean": _agg_mean,
    "median": _agg_median,
}


def resolve_aggregation(spec: str) -> tuple[str, Aggregator]:
    """Resolve an aggregation specification with custom support."""
    if not spec:
        raise ValueError("Aggregation specification must be a non-empty string.")

    lowered = spec.lower()
    if lowered in BUILTIN_AGGREGATIONS:
        return lowered, BUILTIN_AGGREGATIONS[lowered]

    if ":" not in spec:
        raise ValueError(
            "Unknown aggregation. Use one of 'max', 'mean', 'median', or provide "
            "a custom callable via 'module:function'."
        )

    custom = load_callable(spec)
    return spec, _wrap_custom_aggregator(custom)


def apply_aggregation(data: np.ndarray, aggregator: Aggregator) -> np.ndarray:
    """Apply *aggregator* to *data* ensuring a 1D result."""
    array = np.asarray(data)
    if array.ndim == 1:
        array = array.reshape(1, -1)
    if array.ndim != 2:
        raise ValueError("Embeddings array must be 1D or 2D.")

    result = aggregator(array)

    if not isinstance(result, np.ndarray):
        result = np.asarray(result)

    if result.ndim == 2 and result.shape[0] == 1:
        result = np.squeeze(result, axis=0)
    if result.ndim != 1:
        raise ValueError(
            "Aggregation result must be a 1D array representing a single embedding."
        )
    return result


def _wrap_custom_aggregator(func: Aggregator) -> Aggregator:
    def wrapper(data: np.ndarray) -> np.ndarray:
        array = np.asarray(data)
        if array.ndim == 1:
            array = array.reshape(1, -1)
        if array.ndim != 2:
            raise ValueError("Embeddings array passed to aggregator must be 1D or 2D.")
        result = func(array)
        if not isinstance(result, np.ndarray):
            result = np.asarray(result)
        if result.ndim == 2 and result.shape[0] == 1:
            result = np.squeeze(result, axis=0)
        if result.ndim != 1:
            raise ValueError(
                "Custom aggregation result must be a 1D array representing a single embedding."
            )
        return result

    return wrapper
