"""JSON configuration reader and validator."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import MakegeoConfig
from .errors import ConfigError
from .grid import GridSpec


def _require_object(raw: Any, name: str) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ConfigError(f"{name} must be a JSON object")
    return raw


def read_json_config(path: Path) -> MakegeoConfig:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ConfigError(f"Cannot read JSON config {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Invalid JSON config {path}: {exc}") from exc

    obj = _require_object(raw, "Configuration")
    grid_obj = _require_object(obj.get("grid"), "grid")
    input_obj = _require_object(obj.get("input"), "input")
    output_obj = _require_object(obj.get("output", {}), "output")

    try:
        spacing = _require_object(grid_obj.get("spacing"), "grid.spacing")
        origin = _require_object(grid_obj.get("origin", {}), "grid.origin")
        shape = _require_object(grid_obj.get("shape"), "grid.shape")
        dx_m = float(spacing["x_m"]) if "x_m" in spacing else float(spacing["x_km"]) * 1000.0
        dy_m = float(spacing["y_m"]) if "y_m" in spacing else float(spacing["y_km"]) * 1000.0
        projection = _require_object(obj.get("projection", {}), "projection")
        grid = GridSpec(
            nx=int(shape["nx"]),
            ny=int(shape["ny"]),
            dx_m=dx_m,
            dy_m=dy_m,
            origin_x_m=float(origin.get("x_m", 0.0)),
            origin_y_m=float(origin.get("y_m", 0.0)),
            crs=str(projection.get("crs", projection.get("name", "unknown"))),
        )
        terrain_file = Path(str(input_obj["terrain"]))
        landuse_file = Path(str(input_obj["landuse"]))
    except KeyError as exc:
        raise ConfigError(f"Missing required JSON key: {exc}") from exc
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"Invalid JSON configuration value: {exc}") from exc

    options = _require_object(obj.get("options", {}), "options")
    config = MakegeoConfig(
        title=str(obj.get("title", obj.get("description", "PyMakegeo run"))),
        grid=grid,
        terrain_file=terrain_file,
        landuse_file=landuse_file,
        output_geo_file=Path(str(output_obj.get("legacy_data", "GEO.DAT"))),
        output_list_file=Path(str(output_obj.get("legacy_list", "MAKEGEO.LST"))),
        surface_table_file=Path(str(input_obj["surface_table"])) if input_obj.get("surface_table") else None,
        write_fractional_landuse=bool(options.get("write_fractional_landuse", False)),
        metadata={"json": obj, "config_file": str(path)},
    )
    return config.resolve_paths(path.parent)


def validate_json_config(path: Path) -> list[str]:
    """Validate a JSON config and return human-readable diagnostic strings."""

    config = read_json_config(path)
    problems: list[str] = []
    for label, file_path in (
        ("terrain", config.terrain_file),
        ("landuse", config.landuse_file),
    ):
        if not file_path.exists():
            problems.append(f"Missing {label} file: {file_path}")
    if config.surface_table_file is not None and not config.surface_table_file.exists():
        problems.append(f"Missing surface table: {config.surface_table_file}")
    return problems
