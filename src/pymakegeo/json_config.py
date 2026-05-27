"""JSON configuration reader and validator for PyMakegeo.

The JSON reader maps a modern, explicit configuration file into the same
``MakegeoConfig`` dataclass used by the legacy parser.  That keeps the scientific
engine independent from user-facing syntax and makes it easier to test.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import MakegeoConfig
from .errors import ConfigError
from .grid import GridSpec
from .projection import project_lonlat, projection_from_mapping

_TRUE_VALUES = {"1", "t", "true", ".true.", "yes", "y", "on"}
_FALSE_VALUES = {"0", "f", "false", ".false.", "no", "n", "off"}


def _require_object(raw: Any, name: str) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ConfigError(f"{name} must be a JSON object")
    return raw


def _optional_object(raw: Any, name: str) -> dict[str, Any]:
    if raw is None:
        return {}
    return _require_object(raw, name)


def _as_int(raw: Any, name: str) -> int:
    try:
        value = int(raw)
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"{name} must be an integer") from exc
    return value


def _as_float(raw: Any, name: str) -> float:
    try:
        value = float(raw)
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"{name} must be a number") from exc
    return value


def _as_bool(raw: Any, name: str) -> bool:
    if isinstance(raw, bool):
        return raw
    if isinstance(raw, int) and raw in (0, 1):
        return bool(raw)
    if isinstance(raw, str):
        lowered = raw.strip().lower()
        if lowered in _TRUE_VALUES:
            return True
        if lowered in _FALSE_VALUES:
            return False
    raise ConfigError(f"{name} must be a boolean or common logical string")


def _grid_from_json(grid_obj: dict[str, Any], projection_obj: dict[str, Any]) -> GridSpec:
    projection = projection_from_mapping(projection_obj)

    if "nx" not in grid_obj or "ny" not in grid_obj:
        raise ConfigError("grid.nx and grid.ny are required")
    nx = _as_int(grid_obj["nx"], "grid.nx")
    ny = _as_int(grid_obj["ny"], "grid.ny")

    if "dx_m" in grid_obj:
        dx_m = _as_float(grid_obj["dx_m"], "grid.dx_m")
    elif "dgridkm" in grid_obj:
        dx_m = _as_float(grid_obj["dgridkm"], "grid.dgridkm") * 1000.0
    else:
        raise ConfigError("grid must define dx_m or dgridkm")
    dy_m = _as_float(grid_obj.get("dy_m", dx_m), "grid.dy_m")

    origin = _optional_object(grid_obj.get("origin"), "grid.origin")
    if "xorigkm" in grid_obj or "yorigkm" in grid_obj:
        x0 = _as_float(grid_obj.get("xorigkm", 0.0), "grid.xorigkm") * 1000.0
        y0 = _as_float(grid_obj.get("yorigkm", 0.0), "grid.yorigkm") * 1000.0
    elif "x_m" in origin or "y_m" in origin:
        x0 = _as_float(origin.get("x_m", 0.0), "grid.origin.x_m")
        y0 = _as_float(origin.get("y_m", 0.0), "grid.origin.y_m")
    elif "longitude" in origin and "latitude" in origin:
        x0, y0 = project_lonlat(
            _as_float(origin["longitude"], "grid.origin.longitude"),
            _as_float(origin["latitude"], "grid.origin.latitude"),
            projection,
        )
    else:
        x0 = _as_float(origin.get("x", 0.0), "grid.origin.x")
        y0 = _as_float(origin.get("y", 0.0), "grid.origin.y")

    return GridSpec(nx=nx, ny=ny, dx_m=dx_m, dy_m=dy_m, origin_x_m=x0, origin_y_m=y0, crs=projection.crs_label)


def read_json_config(path: Path) -> MakegeoConfig:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ConfigError(f"Cannot read JSON config {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Invalid JSON config {path}: {exc}") from exc

    obj = _require_object(raw, "Configuration")
    grid_obj = _require_object(obj.get("grid"), "grid")
    inputs = _optional_object(obj.get("inputs", obj.get("input")), "inputs")
    output = _optional_object(obj.get("output"), "output")
    projection = _optional_object(obj.get("projection"), "projection")
    options = _optional_object(obj.get("options"), "options")

    try:
        grid = _grid_from_json(grid_obj, projection)
        terrain_file = Path(str(inputs["terrain"]))
        landuse_file = Path(str(inputs["landuse"]))
    except KeyError as exc:
        raise ConfigError(f"Missing required JSON key: {exc}") from exc

    surface = inputs.get("landuse_table", inputs.get("surface_table"))
    config = MakegeoConfig(
        title=str(obj.get("title", obj.get("description", "PyMakegeo run"))),
        grid=grid,
        terrain_file=terrain_file,
        landuse_file=landuse_file,
        output_geo_file=Path(str(output.get("geo_dat", output.get("legacy_data", "GEO.DAT")))),
        output_list_file=Path(str(output.get("list_file", output.get("legacy_list", "MAKEGEO.LST")))),
        output_netcdf_file=Path(str(output["netcdf"])) if output.get("netcdf") else None,
        surface_table_file=Path(str(surface)) if surface else None,
        missing_elevation=_as_float(options.get("missing_elevation", 0.0), "options.missing_elevation"),
        missing_landuse=_as_int(options.get("missing_landuse", 10), "options.missing_landuse"),
        write_fractional_landuse=_as_bool(
            options.get("write_fractional_landuse", False),
            "options.write_fractional_landuse",
        ),
        extras={
            "json_unhandled_keys": sorted(
                set(obj) - {"title", "description", "projection", "grid", "input", "inputs", "output", "options"}
            )
        },
        metadata={"json": obj, "config_file": str(path)},
    )
    return config.resolve_paths(path.parent)


def validate_json_config(path: Path) -> list[str]:
    """Validate a JSON config and return human-readable diagnostic strings."""

    problems: list[str] = []
    try:
        config = read_json_config(path)
    except ConfigError as exc:
        return [str(exc)]
    for label, file_path in (("terrain", config.terrain_file), ("landuse", config.landuse_file)):
        if not file_path.exists():
            problems.append(f"Missing {label} file: {file_path}")
    if config.surface_table_file is not None and not config.surface_table_file.exists():
        problems.append(f"Missing surface table: {config.surface_table_file}")
    return problems
