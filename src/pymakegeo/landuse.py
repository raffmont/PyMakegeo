"""Land-use raster readers and category utilities."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .grid import IntArray, Raster
from .legacy import read_ascii_grid


def read_landuse(path: Path) -> Raster:
    """Read integer land-use categories from an ESRI ASCII grid-like file."""

    grid, values, nodata = read_ascii_grid(path)
    rounded = np.rint(values).astype(np.float64)
    return Raster(grid=grid, values=rounded, nodata=nodata)


def categories(values: IntArray) -> list[int]:
    return sorted(int(value) for value in np.unique(values))
