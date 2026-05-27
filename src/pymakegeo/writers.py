"""Legacy-style output writers."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .config import MakegeoResult


def write_legacy_geo(result: MakegeoResult, path: Path | None = None) -> Path:
    """Write a deterministic GEO.DAT-style text file.

    This is not a byte-for-byte clone of any upstream product. It is a stable,
    self-describing compatibility target for tests and future legacy adapters.
    """

    target = path or result.config.output_geo_file
    target.parent.mkdir(parents=True, exist_ok=True)
    grid = result.config.grid
    with target.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("PYMAKEGEO_GEO_DAT 1\n")
        handle.write(f"TITLE {result.config.title}\n")
        handle.write(
            "GRID "
            f"NX={grid.nx} NY={grid.ny} DX_M={grid.dx_m:g} DY_M={grid.dy_m:g} "
            f"X0_M={grid.origin_x_m:g} Y0_M={grid.origin_y_m:g} CRS={grid.crs}\n"
        )
        _write_float_field(handle, "terrain_elevation_m", result.terrain_elevation_m, decimals=3)
        _write_int_field(handle, "landuse_category", result.landuse_category)
        for name in sorted(result.surface_parameters):
            _write_float_field(handle, name, result.surface_parameters[name], decimals=6)
        for category in sorted(result.landuse_fractions):
            _write_float_field(handle, f"landuse_fraction_{category}", result.landuse_fractions[category], decimals=3)
    return target


def _write_float_field(handle, name: str, values: np.ndarray, *, decimals: int) -> None:  # type: ignore[no-untyped-def]
    handle.write(f"FIELD {name}\n")
    fmt = f"{{:.{decimals}f}}"
    for row in values:
        handle.write(" ".join("nan" if np.isnan(value) else fmt.format(float(value)) for value in row) + "\n")


def _write_int_field(handle, name: str, values: np.ndarray) -> None:  # type: ignore[no-untyped-def]
    handle.write(f"FIELD {name}\n")
    for row in values:
        handle.write(" ".join(str(int(value)) for value in row) + "\n")
