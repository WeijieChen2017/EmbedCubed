"""I/O helpers for embedding data."""

from __future__ import annotations

import pathlib
from typing import Iterable

import numpy as np


PathLike = str | pathlib.Path


def load_embeddings(path: PathLike) -> np.ndarray:
    array = np.load(path)
    if array.ndim == 1:
        return array.reshape(1, -1)
    if array.ndim != 2:
        raise ValueError(
            f"Unsupported array with shape {array.shape} in '{path}'. Expected 1D or 2D."
        )
    return array


def save_array(path: PathLike, array: Iterable[float]) -> None:
    target = pathlib.Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    np.save(target, np.asarray(array))
