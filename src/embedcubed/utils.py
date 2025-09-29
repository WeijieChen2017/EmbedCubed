"""Utility helpers for dynamic imports and numeric clamps."""

from __future__ import annotations

import importlib
import importlib.util
import pathlib
import sys
from types import ModuleType
from typing import Callable, TypeVar

T = TypeVar("T")


def clamp(value: float, minimum: float = 0.0, maximum: float = 1.0) -> float:
    """Clamp *value* to the inclusive range [minimum, maximum]."""
    if value < minimum:
        return minimum
    if value > maximum:
        return maximum
    return value


def load_callable(spec: str) -> Callable[..., object]:
    """Load a callable from a ``module:object`` or ``/path/to/file.py:object`` spec."""
    if ":" not in spec:
        raise ValueError(
            "Custom callable specifications must use the 'module:object' format."
        )

    module_part, attr_name = spec.split(":", 1)
    module = _load_module(module_part)

    try:
        target = getattr(module, attr_name)
    except AttributeError as exc:
        raise AttributeError(
            f"Callable '{attr_name}' not found in module '{module.__name__}'."
        ) from exc

    if not callable(target):
        raise TypeError(
            f"Loaded object '{attr_name}' from module '{module.__name__}' is not callable."
        )

    return target


def _load_module(module_part: str) -> ModuleType:
    path = pathlib.Path(module_part)
    if path.suffix == ".py" and path.exists():
        module_name = path.stem
        spec = importlib.util.spec_from_file_location(module_name, path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load module from path '{module_part}'.")
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        return module

    return importlib.import_module(module_part)
