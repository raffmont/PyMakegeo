"""Legacy-style output writers."""

from __future__ import annotations

from pathlib import Path

from .config import MakegeoResult


def write_legacy_geo(result: MakegeoResult, path: Path | None = None) -> Path:
    """Write a deterministic GEO.DAT-style text file.

    The file is self-describing and intentionally simple. It preserves the
    purpose of legacy GEO.DAT interchange without copying upstream formatting.
    """

    target = path or result.config.output_geo_file
    target.parent.mkdir(parents=True, exist_ok=True)
    grid = result.config.grid
    with target.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("PYMAKEGEO_GEO_DAT 1\n")
        handle.write(f"TITLE {result.config.title}\n")
        handle.write(
            "GRID "
            f"NX={grid.nx} NY={grid.ny} DX_M={grid.dx_m:g} DY_M={grid.dy_m:g} "
            f"X0_M={grid.origin_x_m:g} Y0_M={grid.origin_y_m:g} CRS={grid.crs}\n"
        )
        handle.write("FIELD terrain_elevation_m\n")
        for row in result.terrain_elevation_m:
            handle.write(" ".join(f"{value:.3f}" for value in row) + "\n")
        handle.write("FIELD landuse_category\n")
        for row in result.landuse_category:
            handle.write(" ".join(str(int(value)) for value in row) + "\n")
        for name, values in result.surface_parameters.items():
            handle.write(f"FIELD {name}\n")
            for row in values:
                handle.write(" ".join("nan" if value != value else f"{value:.6g}" for value in row) + "\n")
        for category, values in result.landuse_fractions.items():
            handle.write(f"FIELD landuse_fraction_{category}\n")
            for row in values:
                handle.write(" ".join(f"{value:.3f}" for value in row) + "\n")
    return target
