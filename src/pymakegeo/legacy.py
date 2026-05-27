"""Legacy-inspired control and ASCII raster readers.

The control parser intentionally supports a small, documented MAKEGEO.INP-style
key/value dialect. It is forgiving about comments and separators, but it does
not copy any upstream fixed-format implementation.
"""

from __future__ import annotations

import shlex
from pathlib import Path
from typing import Any

from .config import MakegeoConfig
from .errors import ConfigError, LegacyIOError
from .grid import GridSpec

_COMMENT_PREFIXES = ("#", "!", "*", "//")


def _strip_comment(line: str) -> str:
    stripped = line.strip()
    if not stripped or stripped.startswith(_COMMENT_PREFIXES):
        return ""
    for marker in ("#", "!"):
        pos = line.find(marker)
        if pos >= 0:
            line = line[:pos]
    return line.strip()


def _parse_value(text: str) -> str:
    lexer = shlex.shlex(text, posix=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    tokens = list(lexer)
    if not tokens:
        return ""
    return " ".join(tokens)


def read_legacy_config(path: Path) -> MakegeoConfig:
    """Read a simple MAKEGEO.INP-style key/value configuration."""

    raw: dict[str, str] = {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise ConfigError(f"Cannot read legacy config {path}: {exc}") from exc

    for lineno, line in enumerate(lines, start=1):
        clean = _strip_comment(line)
        if not clean:
            continue
        if "=" in clean:
            key, value = clean.split("=", 1)
        elif ":" in clean:
            key, value = clean.split(":", 1)
        else:
            parts = clean.split(None, 1)
            if len(parts) != 2:
                raise ConfigError(f"{path}:{lineno}: expected KEY = VALUE")
            key, value = parts
        key = key.strip().lower()
        raw[key] = _parse_value(value.strip())

    def required(name: str) -> str:
        if name not in raw or raw[name] == "":
            raise ConfigError(f"Missing required legacy key {name!r} in {path}")
        return raw[name]

    def integer(name: str) -> int:
        try:
            return int(required(name))
        except ValueError as exc:
            raise ConfigError(f"Legacy key {name!r} must be an integer") from exc

    def floating(name: str) -> float:
        try:
            return float(required(name))
        except ValueError as exc:
            raise ConfigError(f"Legacy key {name!r} must be a number") from exc

    grid = GridSpec(
        nx=integer("nx"),
        ny=integer("ny"),
        dx_m=floating("dx_m"),
        dy_m=floating("dy_m"),
        origin_x_m=float(raw.get("origin_x_m", 0.0)),
        origin_y_m=float(raw.get("origin_y_m", 0.0)),
        crs=raw.get("crs", "unknown"),
    )
    config = MakegeoConfig(
        title=raw.get("title", "PyMakegeo run"),
        grid=grid,
        terrain_file=Path(required("terrain_file")),
        landuse_file=Path(required("landuse_file")),
        output_geo_file=Path(raw.get("output_geo_file", "GEO.DAT")),
        output_list_file=Path(raw.get("output_list_file", "MAKEGEO.LST")),
        surface_table_file=Path(raw["surface_table_file"]) if raw.get("surface_table_file") else None,
        write_fractional_landuse=raw.get("write_fractional_landuse", "false").lower()
        in {"1", "true", "yes", "on"},
        metadata={"legacy_keys": dict(raw), "config_file": str(path)},
    )
    return config.resolve_paths(path.parent)


def read_ascii_grid(path: Path) -> tuple[GridSpec, list[list[float]], float | None]:
    """Read an ESRI ASCII grid subset used by the examples and tests."""

    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise LegacyIOError(f"Cannot read ASCII grid {path}: {exc}") from exc
    if len(lines) < 6:
        raise LegacyIOError(f"ASCII grid {path} is too short")

    header: dict[str, float] = {}
    data_start = 0
    for idx, line in enumerate(lines):
        parts = line.split()
        if len(parts) < 2:
            continue
        key = parts[0].lower()
        if key in {"ncols", "nrows", "xllcorner", "yllcorner", "cellsize", "nodata_value"}:
            header[key] = float(parts[1])
            data_start = idx + 1
        if len(header) >= 5 and idx >= 4:
            if key not in {"ncols", "nrows", "xllcorner", "yllcorner", "cellsize", "nodata_value"}:
                break
            if key == "nodata_value":
                data_start = idx + 1
                break
    missing = {"ncols", "nrows", "xllcorner", "yllcorner", "cellsize"} - set(header)
    if missing:
        raise LegacyIOError(f"ASCII grid {path} missing header keys: {sorted(missing)}")

    nx = int(header["ncols"])
    ny = int(header["nrows"])
    values: list[list[float]] = []
    for row_text in lines[data_start : data_start + ny]:
        if not row_text.strip():
            continue
        row = [float(item) for item in row_text.split()]
        if len(row) != nx:
            raise LegacyIOError(f"ASCII grid {path} row has {len(row)} values, expected {nx}")
        values.append(row)
    if len(values) != ny:
        raise LegacyIOError(f"ASCII grid {path} has {len(values)} rows, expected {ny}")

    grid = GridSpec(
        nx=nx,
        ny=ny,
        dx_m=float(header["cellsize"]),
        dy_m=float(header["cellsize"]),
        origin_x_m=float(header["xllcorner"]),
        origin_y_m=float(header["yllcorner"]),
        crs="unknown",
    )
    return grid, values, header.get("nodata_value")


def legacy_config_to_dict(config: MakegeoConfig) -> dict[str, Any]:
    return {
        "title": config.title,
        "nx": config.grid.nx,
        "ny": config.grid.ny,
        "dx_m": config.grid.dx_m,
        "dy_m": config.grid.dy_m,
        "origin_x_m": config.grid.origin_x_m,
        "origin_y_m": config.grid.origin_y_m,
        "crs": config.grid.crs,
        "terrain_file": str(config.terrain_file),
        "landuse_file": str(config.landuse_file),
        "output_geo_file": str(config.output_geo_file),
        "output_list_file": str(config.output_list_file),
        "surface_table_file": str(config.surface_table_file) if config.surface_table_file else None,
        "write_fractional_landuse": config.write_fractional_landuse,
    }
