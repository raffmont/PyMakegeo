"""Core MAKEGEO-like geophysical merge engine.

The engine operates only on the canonical configuration and raster objects.  It
therefore remains independent from legacy control-file syntax, JSON key names,
and output formats.
"""

from __future__ import annotations

import numpy as np

from .config import MakegeoConfig, MakegeoResult
from .grid import Raster, nearest_resample, validate_same_shape
from .landuse import categories, read_landuse
from .surface import parameter_grids, read_surface_table
from .terrain import read_terrain


def _replace_nodata(values: np.ndarray, nodata: float | None, replacement: float) -> np.ndarray:
    out = values.astype(np.float64, copy=True)
    if nodata is not None:
        out[np.isclose(out, nodata)] = replacement
    return out


def run_makegeo(config: MakegeoConfig) -> MakegeoResult:
    """Merge terrain and land-use rasters onto the configured target grid."""

    terrain = read_terrain(config.terrain_file)
    landuse = read_landuse(config.landuse_file)

    terrain_values = _replace_nodata(terrain.values, terrain.nodata, config.missing_elevation)
    landuse_values = _replace_nodata(landuse.values, landuse.nodata, float(config.missing_landuse))

    terrain_on_grid = nearest_resample(Raster(terrain.grid, terrain_values, terrain.nodata), config.grid)
    landuse_float = nearest_resample(Raster(landuse.grid, landuse_values, landuse.nodata), config.grid, integer=True)
    landuse_on_grid = np.rint(landuse_float).astype(np.int64)

    validate_same_shape("terrain_elevation_m", config.grid, terrain_on_grid)
    validate_same_shape("landuse_category", config.grid, landuse_on_grid)

    table = read_surface_table(config.surface_table_file)
    surface_grids = parameter_grids(landuse_on_grid, table)

    fractions: dict[int, np.ndarray] = {}
    if config.write_fractional_landuse:
        for category in categories(landuse_on_grid):
            fractions[category] = (landuse_on_grid == category).astype(np.float64)

    warnings: list[str] = []
    if not surface_grids and config.surface_table_file is None:
        warnings.append("No surface-parameter table was provided; only terrain and land-use are written.")
    elif config.surface_table_file is not None:
        missing_categories = [
            category for category in categories(landuse_on_grid) if category not in table.parameters
        ]
        if missing_categories:
            warnings.append(
                "Surface table has no entries for land-use categories: "
                + ", ".join(str(category) for category in missing_categories)
            )

    return MakegeoResult(
        config=config,
        terrain_elevation_m=terrain_on_grid,
        landuse_category=landuse_on_grid,
        surface_parameters=surface_grids,
        landuse_fractions=fractions,
        warnings=warnings,
    )
