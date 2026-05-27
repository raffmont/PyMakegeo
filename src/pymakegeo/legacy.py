"""Legacy-inspired control and ASCII raster readers.

The control parser supports a tolerant MAKEGEO.INP-style key/value dialect. It
is intentionally independent from any original Fortran implementation: accepted
keys are public-interface concepts, and unknown keys are retained in metadata so
future compatibility can be added safely.
"""

from __future__ import annotations

import shlex
from pathlib import Path
from typing import Any

import numpy as np

from .config import MakegeoConfig
from .errors import ConfigError, LegacyIOError
from .grid import FloatArray, GridSpec
from .projection import project_lonlat, projection_from_mapping

_COMMENT_PREFIXES = ("#", "!", "*", "//")
_TRUE_VALUES = {"1", "t", "true", ".true.", "yes", "y", "on"}
_FALSE_VALUES = {"0", "f", "false", ".false.", "no", "n", "off"}
_KNOWN_KEYS = {
    "title", "nx", "ny", "dx_m", "dy_m", "dgridkm", "xorigkm", "yorigkm",
    "origin_x_m", "origin_y_m", "origin_lon", "origin_lat", "longitude", "latitude",
    "crs", "pmap", "iutmzn", "utmhem", "datum", "terrain_file", "terrel_file",
    "landuse_file", "ctgproc_file", "output_geo_file", "geo_dat", "output_list_file",
    "list_file", "surface_table_file", "landuse_table", "write_fractional_landuse",
    "missing_elevation", "missing_landuse",
}


def _strip_comment(line: str) -> tuple[str, str | None]:
    stripped = line.strip()
    if not stripped:
        return "", None
    if stripped.startswith(_COMMENT_PREFIXES):
        return "", stripped
    for marker in ("#", "!"):
        pos = line.find(marker)
        if pos >= 0:
            return line[:pos].strip(), line[pos:].strip()
    return line.strip(), None


def _parse_value(text: str) -> str:
    lexer = shlex.shlex(text, posix=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    tokens = list(lexer)
    return " ".join(tokens) if tokens else ""


def _bool(raw: str, *, key: str) -> bool:
    value = raw.strip().lower()
    if value in _TRUE_VALUES:
        return True
    if value in _FALSE_VALUES:
        return False
    raise ConfigError(f"Legacy key {key!r} must be a logical value")


def read_legacy_config(path: Path) -> MakegeoConfig:
    """Read a simple MAKEGEO.INP-style key/value configuration."""

    raw: dict[str, str] = {}
    comments: list[str] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise ConfigError(f"Cannot read legacy config {path}: {exc}") from exc

    for lineno, line in enumerate(lines, start=1):
        clean, comment = _strip_comment(line)
        if comment:
            comments.append(comment)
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
        raw[key.strip().lower()] = _parse_value(value.strip())

    def required(*names: str) -> str:
        for name in names:
            if name in raw and raw[name] != "":
                return raw[name]
        raise ConfigError(f"Missing required legacy key among {names!r} in {path}")

    def integer(name: str, default: int | None = None) -> int:
        text = raw.get(name)
        if text is None:
            if default is None:
                raise ConfigError(f"Missing required legacy key {name!r}")
            return default
        try:
            return int(text)
        except ValueError as exc:
            raise ConfigError(f"Legacy key {name!r} must be an integer") from exc

    def floating(name: str, default: float | None = None) -> float:
        text = raw.get(name)
        if text is None:
            if default is None:
                raise ConfigError(f"Missing required legacy key {name!r}")
            return default
        try:
            return float(text)
        except ValueError as exc:
            raise ConfigError(f"Legacy key {name!r} must be a number") from exc

    projection_dict: dict[str, Any] = {
        "pmap": raw.get("pmap", "UTM"),
        "iutmzn": raw.get("iutmzn"),
        "utmhem": raw.get("utmhem", "N"),
        "datum": raw.get("datum", "WGS-84"),
    }
    if raw.get("crs"):
        projection_dict["crs"] = raw["crs"]
    projection = projection_from_mapping(projection_dict)

    if "dx_m" in raw:
        dx_m = floating("dx_m")
    elif "dgridkm" in raw:
        dx_m = floating("dgridkm") * 1000.0
    else:
        raise ConfigError("Missing grid spacing: provide DX_M or DGRIDKM")
    dy_m = floating("dy_m", dx_m)
    if "xorigkm" in raw or "yorigkm" in raw:
        x0 = floating("xorigkm", 0.0) * 1000.0
        y0 = floating("yorigkm", 0.0) * 1000.0
    elif "origin_lon" in raw or "origin_lat" in raw or "longitude" in raw or "latitude" in raw:
        lon = float(raw.get("origin_lon", raw.get("longitude", "0")))
        lat = float(raw.get("origin_lat", raw.get("latitude", "0")))
        x0, y0 = project_lonlat(lon, lat, projection)
    else:
        x0 = floating("origin_x_m", 0.0)
        y0 = floating("origin_y_m", 0.0)

    grid = GridSpec(
        nx=integer("nx"),
        ny=integer("ny"),
        dx_m=dx_m,
        dy_m=dy_m,
        origin_x_m=x0,
        origin_y_m=y0,
        crs=projection.crs_label,
    )
    extras = {key: value for key, value in raw.items() if key not in _KNOWN_KEYS}
    config = MakegeoConfig(
        title=raw.get("title", "PyMakegeo run"),
        grid=grid,
        terrain_file=Path(required("terrain_file", "terrel_file")),
        landuse_file=Path(required("landuse_file", "ctgproc_file")),
        output_geo_file=Path(raw.get("output_geo_file", raw.get("geo_dat", "GEO.DAT"))),
        output_list_file=Path(raw.get("output_list_file", raw.get("list_file", "MAKEGEO.LST"))),
        surface_table_file=Path(raw.get("surface_table_file", raw.get("landuse_table", ""))) if raw.get("surface_table_file") or raw.get("landuse_table") else None,
        missing_elevation=floating("missing_elevation", 0.0),
        missing_landuse=integer("missing_landuse", 10),
        write_fractional_landuse=_bool(raw.get("write_fractional_landuse", "false"), key="write_fractional_landuse"),
        extras=extras,
        metadata={"legacy_keys": dict(raw), "legacy_comments": comments, "config_file": str(path)},
    )
    return config.resolve_paths(path.parent)


def read_ascii_grid(path: Path) -> tuple[GridSpec, FloatArray, float | None]:
    """Read a compact ESRI ASCII grid subset used by examples and tests."""

    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise LegacyIOError(f"Cannot read ASCII grid {path}: {exc}") from exc
    if len(lines) < 6:
        raise LegacyIOError(f"ASCII grid {path} is too short")

    header: dict[str, float] = {}
    data_start = 0
    header_keys = {"ncols", "nrows", "xllcorner", "yllcorner", "xllcenter", "yllcenter", "cellsize", "nodata_value"}
    for idx, line in enumerate(lines):
        parts = line.split()
        if len(parts) < 2:
            continue
        key = parts[0].lower()
        if key in header_keys:
            header[key] = float(parts[1])
            data_start = idx + 1
        elif header:
            break

    missing = {"ncols", "nrows", "cellsize"} - set(header)
    if missing:
        raise LegacyIOError(f"ASCII grid {path} missing header keys: {sorted(missing)}")
    if not ({"xllcorner", "yllcorner"} <= set(header) or {"xllcenter", "yllcenter"} <= set(header)):
        raise LegacyIOError(f"ASCII grid {path} requires x/y lower-left corner or center")

    nx = int(header["ncols"])
    ny = int(header["nrows"])
    rows: list[list[float]] = []
    for row_text in lines[data_start : data_start + ny]:
        if not row_text.strip():
            continue
        row = [float(item) for item in row_text.split()]
        if len(row) != nx:
            raise LegacyIOError(f"ASCII grid {path} row has {len(row)} values, expected {nx}")
        rows.append(row)
    if len(rows) != ny:
        raise LegacyIOError(f"ASCII grid {path} has {len(rows)} rows, expected {ny}")

    cell = float(header["cellsize"])
    if "xllcenter" in header:
        x0 = float(header["xllcenter"])
    else:
        x0 = float(header["xllcorner"]) + cell / 2.0
    if "yllcenter" in header:
        y0 = float(header["yllcenter"])
    else:
        y0 = float(header["yllcorner"]) + cell / 2.0

    # ESRI ASCII grid stores the northern row first.  The canonical PyMakegeo
    # array stores row 0 at the southern edge so y increases with row index.
    values = np.asarray(rows[::-1], dtype=np.float64)
    grid = GridSpec(nx=nx, ny=ny, dx_m=cell, dy_m=cell, origin_x_m=x0, origin_y_m=y0, crs="unknown")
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
        "extras": dict(config.extras),
    }
