"""Optional NetCDF CF writer."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from .config import MakegeoResult
from .errors import PyMakegeoError
from .projection import inverse_project_grid


def require_netcdf4() -> Any:
    """Return netCDF4.Dataset or raise a clear optional-dependency error."""

    try:
        from netCDF4 import Dataset  # type: ignore[import-not-found]
    except Exception as exc:  # pragma: no cover - depends on optional dependency
        raise PyMakegeoError("NetCDF output requires installing pymakegeo[netcdf]") from exc
    return Dataset


def write_netcdf(result: MakegeoResult, path: Path) -> Path:
    """Write a NetCDF CF-style file using the optional netCDF4 dependency."""

    Dataset = require_netcdf4()

    grid = result.config.grid
    path.parent.mkdir(parents=True, exist_ok=True)
    xs = [grid.x(i) for i in range(grid.nx)]
    ys = [grid.y(j) for j in range(grid.ny)]
    lonlat = inverse_project_grid(xs, ys, grid.crs)

    with Dataset(path, "w") as ds:  # type: ignore[no-untyped-call]
        ds.Conventions = "CF-1.8"
        ds.title = result.config.title
        ds.institution = "PyMakegeo clean-room implementation"
        ds.source = "pymakegeo"
        ds.history = "Created by pymakegeo"
        ds.references = "Independent clean-room MAKEGEO-inspired migration project"
        ds.legacy_compatibility = "GEO.DAT-style geophysical preprocessing product"

        ds.createDimension("y", grid.ny)
        ds.createDimension("x", grid.nx)

        x = ds.createVariable("x", "f8", ("x",))
        y = ds.createVariable("y", "f8", ("y",))
        x.units = "m"
        y.units = "m"
        x.standard_name = "projection_x_coordinate"
        y.standard_name = "projection_y_coordinate"
        x[:] = xs
        y[:] = ys

        mapping = ds.createVariable("crs", "i4")
        mapping.grid_mapping_name = "transverse_mercator" if "326" in grid.crs or "327" in grid.crs else "unknown"
        mapping.crs_wkt = grid.crs

        if lonlat is not None:
            lon_values, lat_values = lonlat
            lon = ds.createVariable("lon", "f8", ("y", "x"))
            lat = ds.createVariable("lat", "f8", ("y", "x"))
            lon.units = "degrees_east"
            lat.units = "degrees_north"
            lon.standard_name = "longitude"
            lat.standard_name = "latitude"
            lon[:, :] = lon_values
            lat[:, :] = lat_values

        _write_2d(ds, "terrain_elevation", result.terrain_elevation_m, "m", "surface_altitude")
        _write_2d(ds, "land_use_category", result.landuse_category, "1", None, dtype="i4", fill_value=-9999)
        aliases = {"roughness_length_m": "surface_roughness_length"}
        for name, values in sorted(result.surface_parameters.items()):
            out_name = aliases.get(name, name)
            _write_2d(ds, out_name, values, _surface_units(name), None)
        for category, values in sorted(result.landuse_fractions.items()):
            _write_2d(ds, f"land_use_fraction_{category}", values, "1", None)
    return path


def _write_2d(
    ds: Any,
    name: str,
    values: np.ndarray,
    units: str,
    standard_name: str | None,
    dtype: str = "f8",
    fill_value: float | int = -9999.0,
) -> None:
    var = ds.createVariable(name, dtype, ("y", "x"), zlib=True, fill_value=fill_value)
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
