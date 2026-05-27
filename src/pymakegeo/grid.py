"""Grid definitions and deterministic gridded-array helpers.

PyMakegeo keeps all computational grids in SI units.  Each ``GridSpec`` stores
cell-centre coordinates for index ``(0, 0)``.  File readers are responsible for
converting legacy or GIS conventions, such as ESRI ASCII lower-left corners,
into this canonical representation before the scientific engine runs.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import floor, isfinite

import numpy as np
from numpy.typing import NDArray

from .errors import GridError

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]


@dataclass(frozen=True)
class GridSpec:
    """A rectilinear modeling grid using meters and cell-centre origins."""

    nx: int
    ny: int
    dx_m: float
    dy_m: float
    origin_x_m: float = 0.0
    origin_y_m: float = 0.0
    crs: str = "unknown"

    def __post_init__(self) -> None:
        if self.nx <= 0 or self.ny <= 0:
            raise GridError("Grid dimensions nx and ny must be positive")
        if not isfinite(self.dx_m) or not isfinite(self.dy_m):
            raise GridError("Grid spacing must be finite")
        if self.dx_m <= 0.0 or self.dy_m <= 0.0:
            raise GridError("Grid spacing dx_m and dy_m must be positive")
        if not isfinite(self.origin_x_m) or not isfinite(self.origin_y_m):
            raise GridError("Grid origin coordinates must be finite")

    def x(self, i: int) -> float:
        """Return projected x coordinate for column index *i*."""

        if i < 0 or i >= self.nx:
            raise GridError(f"Column index {i} outside 0..{self.nx - 1}")
        return self.origin_x_m + i * self.dx_m

    def y(self, j: int) -> float:
        """Return projected y coordinate for row index *j*."""

        if j < 0 or j >= self.ny:
            raise GridError(f"Row index {j} outside 0..{self.ny - 1}")
        return self.origin_y_m + j * self.dy_m

    def x_values(self) -> FloatArray:
        return self.origin_x_m + np.arange(self.nx, dtype=np.float64) * self.dx_m

    def y_values(self) -> FloatArray:
        return self.origin_y_m + np.arange(self.ny, dtype=np.float64) * self.dy_m

    def extent(self) -> tuple[float, float, float, float]:
        """Return cell-centre extent as ``xmin, xmax, ymin, ymax``."""

        return (self.x(0), self.x(self.nx - 1), self.y(0), self.y(self.ny - 1))


@dataclass(frozen=True)
class Raster:
    """A small in-memory raster with values indexed as ``values[y, x]``."""

    grid: GridSpec
    values: FloatArray
    nodata: float | None = None

    def __post_init__(self) -> None:
        if self.values.shape != (self.grid.ny, self.grid.nx):
            raise GridError(
                f"Raster shape {self.values.shape} does not match "
                f"grid ({self.grid.ny}, {self.grid.nx})"
            )


def nearest_resample(source: Raster, target: GridSpec, *, integer: bool = False) -> FloatArray:
    """Resample a raster to a target grid using deterministic nearest neighbor.

    The index calculation uses ``floor(delta + 0.5)`` rather than Python's
    banker's ``round`` so exact half-cell cases are deterministic and familiar
    to scientific programmers.
    """

    out = np.empty((target.ny, target.nx), dtype=np.float64)
    for j in range(target.ny):
        sj = floor((target.y(j) - source.grid.origin_y_m) / source.grid.dy_m + 0.5)
        sj = min(max(sj, 0), source.grid.ny - 1)
        for i in range(target.nx):
            si = floor((target.x(i) - source.grid.origin_x_m) / source.grid.dx_m + 0.5)
            si = min(max(si, 0), source.grid.nx - 1)
            value = source.values[sj, si]
            out[j, i] = float(int(round(value))) if integer else float(value)
    return out


def validate_same_shape(name: str, grid: GridSpec, values: FloatArray | IntArray) -> None:
    if values.shape != (grid.ny, grid.nx):
        raise GridError(f"{name} has shape {values.shape}; expected ({grid.ny}, {grid.nx})")
