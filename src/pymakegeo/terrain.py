"""Terrain raster readers."""

from __future__ import annotations

from pathlib import Path

from .grid import GridSpec, Raster
from .legacy import read_ascii_grid


def read_terrain(path: Path) -> Raster:
    """Read terrain elevation from an ESRI ASCII grid-like file."""

    grid, values, nodata = read_ascii_grid(path)
    return Raster(grid=grid, values=values, nodata=nodata)
