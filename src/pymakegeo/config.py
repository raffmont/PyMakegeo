"""Canonical configuration model."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .grid import GridSpec


@dataclass(frozen=True)
class SurfaceTable:
    """Land-use category to surface-parameter mapping."""

    parameters: dict[int, dict[str, float]] = field(default_factory=dict)

    def get(self, category: int, key: str, default: float = float("nan")) -> float:
        return float(self.parameters.get(int(category), {}).get(key, default))


@dataclass(frozen=True)
class MakegeoConfig:
    """Canonical configuration consumed by the MAKEGEO-like engine."""

    title: str
    grid: GridSpec
    terrain_file: Path
    landuse_file: Path
    output_geo_file: Path = Path("GEO.DAT")
    output_list_file: Path = Path("MAKEGEO.LST")
    surface_table_file: Path | None = None
    write_fractional_landuse: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)

    def resolve_paths(self, base_dir: Path) -> "MakegeoConfig":
        def resolve(path: Path | None) -> Path | None:
            if path is None or path.is_absolute():
                return path
            return (base_dir / path).resolve()

        return MakegeoConfig(
            title=self.title,
            grid=self.grid,
            terrain_file=resolve(self.terrain_file) or self.terrain_file,
            landuse_file=resolve(self.landuse_file) or self.landuse_file,
            output_geo_file=resolve(self.output_geo_file) or self.output_geo_file,
            output_list_file=resolve(self.output_list_file) or self.output_list_file,
            surface_table_file=resolve(self.surface_table_file),
            write_fractional_landuse=self.write_fractional_landuse,
            metadata=dict(self.metadata),
        )


@dataclass(frozen=True)
class MakegeoResult:
    """Gridded result produced by the engine."""

    config: MakegeoConfig
    terrain_elevation_m: list[list[float]]
    landuse_category: list[list[int]]
    surface_parameters: dict[str, list[list[float]]] = field(default_factory=dict)
    landuse_fractions: dict[int, list[list[float]]] = field(default_factory=dict)
