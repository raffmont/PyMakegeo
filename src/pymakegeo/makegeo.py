"""Core MAKEGEO-like geophysical merge engine."""

from __future__ import annotations

from .config import MakegeoConfig, MakegeoResult
from .grid import nearest_resample
from .landuse import categories, read_landuse
from .surface import parameter_grids, read_surface_table
from .terrain import read_terrain


def run_makegeo(config: MakegeoConfig) -> MakegeoResult:
    """Merge terrain and land-use rasters onto the configured target grid."""

    terrain = read_terrain(config.terrain_file)
    landuse = read_landuse(config.landuse_file)

    terrain_on_grid = nearest_resample(terrain, config.grid, integer=False)
    landuse_float = nearest_resample(landuse, config.grid, integer=True)
    landuse_on_grid = [[int(round(value)) for value in row] for row in landuse_float]

    table = read_surface_table(config.surface_table_file)
    surface_grids = parameter_grids(landuse_on_grid, table)

    fractions: dict[int, list[list[float]]] = {}
    if config.write_fractional_landuse:
        for category in categories(landuse_on_grid):
            fractions[category] = [
                [1.0 if int(value) == category else 0.0 for value in row]
                for row in landuse_on_grid
            ]

    return MakegeoResult(
        config=config,
        terrain_elevation_m=terrain_on_grid,
        landuse_category=landuse_on_grid,
        surface_parameters=surface_grids,
        landuse_fractions=fractions,
    )
