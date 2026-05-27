"""Land-use raster readers and category utilities."""

from __future__ import annotations

from pathlib import Path

from .grid import GridSpec, Raster
from .legacy import read_ascii_grid


def read_landuse(path: Path) -> Raster:
    """Read integer land-use categories from an ESRI ASCII grid-like file."""

    grid, values, nodata = read_ascii_grid(path)
    rounded = [[float(int(round(value))) for value in row] for row in values]
    return Raster(grid=grid, values=rounded, nodata=nodata)


def categories(values: list[list[int]]) -> list[int]:
    return sorted({int(value) for row in values for value in row})
