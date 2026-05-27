"""Grid definitions and lightweight gridded-array helpers."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

from .errors import GridError

NumberGrid = list[list[float]]
IntGrid = list[list[int]]


@dataclass(frozen=True)
class GridSpec:
    """A rectilinear modeling grid using SI distances internally."""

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
        if not isfinite(self.dx_m) or not isfinite(self.dy_m) or self.dx_m <= 0 or self.dy_m <= 0:
            raise GridError("Grid spacing dx_m and dy_m must be positive finite values")

    def x(self, i: int) -> float:
        return self.origin_x_m + i * self.dx_m

    def y(self, j: int) -> float:
        return self.origin_y_m + j * self.dy_m

    def extent(self) -> tuple[float, float, float, float]:
        return (
            self.origin_x_m,
            self.origin_x_m + (self.nx - 1) * self.dx_m,
            self.origin_y_m,
            self.origin_y_m + (self.ny - 1) * self.dy_m,
        )


@dataclass(frozen=True)
class Raster:
    """A small in-memory raster with row-major data indexed as data[y][x]."""

    grid: GridSpec
    values: NumberGrid
    nodata: float | None = None

    def __post_init__(self) -> None:
        if len(self.values) != self.grid.ny:
            raise GridError("Raster row count does not match grid ny")
        for row in self.values:
            if len(row) != self.grid.nx:
                raise GridError("Raster column count does not match grid nx")


def make_constant(grid: GridSpec, value: float) -> NumberGrid:
    return [[float(value) for _ in range(grid.nx)] for _ in range(grid.ny)]


def nearest_resample(source: Raster, target: GridSpec, *, integer: bool = False) -> NumberGrid:
    """Resample a raster to a target grid using nearest-neighbor lookup."""

    result: NumberGrid = []
    for j in range(target.ny):
        row: list[float] = []
        y = target.y(j)
        sj = round((y - source.grid.origin_y_m) / source.grid.dy_m)
        sj = min(max(sj, 0), source.grid.ny - 1)
        for i in range(target.nx):
            x = target.x(i)
            si = round((x - source.grid.origin_x_m) / source.grid.dx_m)
            si = min(max(si, 0), source.grid.nx - 1)
            value = source.values[sj][si]
            row.append(float(int(round(value))) if integer else float(value))
        result.append(row)
    return result


def validate_same_shape(name: str, grid: GridSpec, values: NumberGrid) -> None:
    if len(values) != grid.ny or any(len(row) != grid.nx for row in values):
        raise GridError(f"{name} has shape inconsistent with grid {grid.nx}x{grid.ny}")
