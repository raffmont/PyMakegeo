"""Projection helpers built on pyproj.

Only UTM is promoted to first-class configuration in this initial release. The
module returns standard CRS labels and projected origins so other CALPUFF-style
projections can be added without touching parsers or the merge engine.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pyproj import CRS, Transformer

from .errors import ConfigError


@dataclass(frozen=True)
class Projection:
    """Small wrapper around a pyproj CRS plus legacy projection metadata."""

    pmap: str = "UTM"
    datum: str = "WGS-84"
    iutmzn: int | None = None
    utmhem: str = "N"
    crs: CRS | None = None

    @property
    def crs_obj(self) -> CRS:
        if self.crs is not None:
            return self.crs
        if self.pmap.upper() == "UTM":
            if self.iutmzn is None:
                raise ConfigError("UTM projection requires iutmzn")
            south = self.utmhem.upper().startswith("S")
            return CRS.from_dict({"proj": "utm", "zone": self.iutmzn, "south": south, "datum": "WGS84"})
        raise ConfigError(f"Unsupported projection pmap={self.pmap!r}; only UTM is implemented")

    @property
    def crs_label(self) -> str:
        crs = self.crs_obj
        epsg = crs.to_epsg()
        return f"EPSG:{epsg}" if epsg else crs.to_string()


def projection_from_mapping(mapping: dict[str, Any]) -> Projection:
    """Create a projection from JSON or legacy-style keys."""

    if "crs" in mapping:
        try:
            return Projection(crs=CRS.from_user_input(mapping["crs"]))
        except Exception as exc:  # pragma: no cover - pyproj message varies
            raise ConfigError(f"Invalid CRS {mapping['crs']!r}: {exc}") from exc
    return Projection(
        pmap=str(mapping.get("pmap", mapping.get("name", "UTM"))),
        iutmzn=int(mapping["iutmzn"]) if mapping.get("iutmzn") is not None else None,
        utmhem=str(mapping.get("utmhem", mapping.get("hemisphere", "N"))),
        datum=str(mapping.get("datum", "WGS-84")),
    )


def project_lonlat(lon: float, lat: float, projection: Projection) -> tuple[float, float]:
    """Project geographic longitude/latitude to the configured projected CRS."""

    transformer = Transformer.from_crs("EPSG:4326", projection.crs_obj, always_xy=True)
    x_m, y_m = transformer.transform(lon, lat)
    return float(x_m), float(y_m)


def inverse_project_grid(xs: list[float], ys: list[float], projection_label: str) -> tuple[list[list[float]], list[list[float]]] | None:
    """Return lon/lat grids when pyproj can invert the CRS label."""

    if projection_label == "unknown":
        return None
    try:
        transformer = Transformer.from_crs(CRS.from_user_input(projection_label), "EPSG:4326", always_xy=True)
    except Exception:
        return None
    lon_rows: list[list[float]] = []
    lat_rows: list[list[float]] = []
    for y in ys:
        lon_row: list[float] = []
        lat_row: list[float] = []
        for x in xs:
            lon, lat = transformer.transform(x, y)
            lon_row.append(float(lon))
            lat_row.append(float(lat))
        lon_rows.append(lon_row)
        lat_rows.append(lat_row)
    return lon_rows, lat_rows
