"""Surface-parameter lookup tables for land-use categories."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from .config import SurfaceTable
from .errors import ConfigError
from .grid import FloatArray, IntArray

SURFACE_PARAMETER_NAMES = (
    "albedo",
    "bowen_ratio",
    "roughness_length_m",
    "soil_heat_flux_parameter",
    "anthropogenic_heat_w_m2",
    "leaf_area_index",
)


def read_surface_table(path: Path | None) -> SurfaceTable:
    """Read JSON or CSV surface parameters keyed by integer land-use category."""

    if path is None:
        return SurfaceTable({})
    if path.suffix.lower() == ".csv":
        return _read_surface_csv(path)
    return _read_surface_json(path)


def _read_surface_json(path: Path) -> SurfaceTable:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ConfigError(f"Cannot read surface table {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Invalid surface table JSON {path}: {exc}") from exc

    table = raw.get("categories", raw) if isinstance(raw, dict) else raw
    if not isinstance(table, dict):
        raise ConfigError("Surface table must be a JSON object or contain a 'categories' object")
    parsed: dict[int, dict[str, float]] = {}
    for key, value in table.items():
        if not isinstance(value, dict):
            raise ConfigError(f"Surface-table category {key!r} must map to an object")
        try:
            category = int(key)
            parsed[category] = {name: float(value[name]) for name in SURFACE_PARAMETER_NAMES if name in value}
        except ValueError as exc:
            raise ConfigError(f"Surface-table category {key!r} must be an integer") from exc
    return SurfaceTable(parsed)


def _read_surface_csv(path: Path) -> SurfaceTable:
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
    except OSError as exc:
        raise ConfigError(f"Cannot read surface table {path}: {exc}") from exc
    parsed: dict[int, dict[str, float]] = {}
    for row in rows:
        if "category" not in row:
            raise ConfigError("CSV surface table requires a 'category' column")
        try:
            category = int(row["category"])
            parsed[category] = {
                name: float(row[name]) for name in SURFACE_PARAMETER_NAMES if row.get(name) not in (None, "")
            }
        except ValueError as exc:
            raise ConfigError(f"Invalid numeric value in surface table row {row!r}") from exc
    return SurfaceTable(parsed)


def parameter_grids(landuse: IntArray, table: SurfaceTable) -> dict[str, FloatArray]:
    grids: dict[str, FloatArray] = {}
    for name in SURFACE_PARAMETER_NAMES:
        out = np.full(landuse.shape, np.nan, dtype=np.float64)
        found = False
        for category in np.unique(landuse):
            value = table.get(int(category), name)
            if not np.isnan(value):
                out[landuse == int(category)] = value
                found = True
        if found:
            grids[name] = out
    return grids
