"""Surface-parameter lookup tables."""

from __future__ import annotations

import json
from pathlib import Path

from .config import SurfaceTable
from .errors import ConfigError

SURFACE_PARAMETER_NAMES = (
    "albedo",
    "bowen_ratio",
    "roughness_length_m",
    "soil_heat_flux_parameter",
    "anthropogenic_heat_w_m2",
    "leaf_area_index",
)


def read_surface_table(path: Path | None) -> SurfaceTable:
    if path is None:
        return SurfaceTable({})
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ConfigError(f"Cannot read surface table {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Invalid surface table JSON {path}: {exc}") from exc

    table = raw.get("categories", raw)
    if not isinstance(table, dict):
        raise ConfigError("Surface table must be a JSON object or contain a 'categories' object")

    parsed: dict[int, dict[str, float]] = {}
    for key, value in table.items():
        try:
            category = int(key)
        except ValueError as exc:
            raise ConfigError(f"Surface-table category {key!r} is not an integer") from exc
        if not isinstance(value, dict):
            raise ConfigError(f"Surface-table category {key!r} must map to an object")
        parsed[category] = {
            name: float(value[name]) for name in SURFACE_PARAMETER_NAMES if name in value
        }
    return SurfaceTable(parsed)


def parameter_grids(
    landuse: list[list[int]], table: SurfaceTable
) -> dict[str, list[list[float]]]:
    grids: dict[str, list[list[float]]] = {}
    for name in SURFACE_PARAMETER_NAMES:
        rows: list[list[float]] = []
        found = False
        for row in landuse:
            out_row: list[float] = []
            for category in row:
                value = table.get(category, name)
                if value == value:
                    found = True
                out_row.append(value)
            rows.append(out_row)
        if found:
            grids[name] = rows
    return grids
