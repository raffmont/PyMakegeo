"""Optional NetCDF CF writer."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import MakegeoResult
from .errors import PyMakegeoError


def write_netcdf(result: MakegeoResult, path: Path) -> Path:
    """Write a NetCDF CF-style file using the optional netCDF4 dependency."""

    try:
        from netCDF4 import Dataset  # type: ignore[import-not-found]
    except Exception as exc:  # pragma: no cover - depends on optional dependency
        raise PyMakegeoError("NetCDF output requires installing pymakegeo[netcdf]") from exc

    grid = result.config.grid
    path.parent.mkdir(parents=True, exist_ok=True)
    with Dataset(path, "w") as ds:  # type: ignore[no-untyped-call]
        ds.Conventions = "CF-1.8"
        ds.title = result.config.title
        ds.institution = "PyMakegeo clean-room implementation"
        ds.source = "pymakegeo"
        ds.history = "Created by pymakegeo"
        ds.legacy_compatibility = "GEO.DAT-style geophysical preprocessing product"

        ds.createDimension("y", grid.ny)
        ds.createDimension("x", grid.nx)

        x = ds.createVariable("x", "f8", ("x",))
        y = ds.createVariable("y", "f8", ("y",))
        x.units = "m"
        y.units = "m"
        x.standard_name = "projection_x_coordinate"
        y.standard_name = "projection_y_coordinate"
        x[:] = [grid.x(i) for i in range(grid.nx)]
        y[:] = [grid.y(j) for j in range(grid.ny)]

        mapping = ds.createVariable("crs", "i4")
        mapping.grid_mapping_name = "latitude_longitude" if grid.crs.upper() == "EPSG:4326" else "unknown"
        mapping.crs_wkt = grid.crs

        _write_2d(ds, "terrain_elevation", result.terrain_elevation_m, "m", "surface_altitude")
        _write_2d(ds, "landuse_category", result.landuse_category, "1", None, dtype="i4")
        for name, values in result.surface_parameters.items():
            units = _surface_units(name)
            _write_2d(ds, name, values, units, None)
        for category, values in result.landuse_fractions.items():
            _write_2d(ds, f"landuse_fraction_{category}", values, "1", None)
    return path


def _write_2d(
    ds: Any,
    name: str,
    values: list[list[float]] | list[list[int]],
    units: str,
    standard_name: str | None,
    dtype: str = "f8",
) -> None:
    var = ds.createVariable(name, dtype, ("y", "x"), zlib=True, fill_value=-9999.0)
    var.units = units
    var.long_name = name.replace("_", " ")
    var.grid_mapping = "crs"
    if standard_name:
        var.standard_name = standard_name
    var[:, :] = values


def _surface_units(name: str) -> str:
    if name == "roughness_length_m":
        return "m"
    if name == "anthropogenic_heat_w_m2":
        return "W m-2"
    return "1"
