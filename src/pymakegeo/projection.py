"""Projection metadata helpers.

PyMakegeo stores coordinates already projected onto a rectilinear grid. This
module intentionally avoids embedding projection algorithms in the scientific
core. Future adapters can add pyproj-based transformations as optional extras.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Projection:
    name: str = "unknown"
    epsg: int | None = None
    datum: str | None = None
    units: str = "m"

    @property
    def crs_label(self) -> str:
        if self.epsg is not None:
            return f"EPSG:{self.epsg}"
        if self.datum:
            return f"{self.name} / {self.datum}"
        return self.name
