"""Diagnostic listing writer."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import numpy as np

from .config import MakegeoResult


def write_listing(result: MakegeoResult, path: Path | None = None) -> Path:
    target = path or result.config.output_list_file
    target.parent.mkdir(parents=True, exist_ok=True)
    counts = Counter(int(value) for value in result.landuse_category.ravel())

    with target.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("PyMakegeo diagnostic listing\n")
        handle.write(f"Title: {result.config.title}\n")
        handle.write(f"Terrain file: {result.config.terrain_file}\n")
        handle.write(f"Land-use file: {result.config.landuse_file}\n")
        handle.write(f"Grid: {result.config.grid.nx} x {result.config.grid.ny}\n")
        handle.write(
            "Terrain min/max m: "
            f"{float(np.nanmin(result.terrain_elevation_m)):.3f} / {float(np.nanmax(result.terrain_elevation_m)):.3f}\n"
        )
        handle.write("Land-use category counts:\n")
        for category, count in sorted(counts.items()):
            handle.write(f"  {category}: {count}\n")
        if result.surface_parameters:
            handle.write("Surface parameters written:\n")
            for name in sorted(result.surface_parameters):
                handle.write(f"  {name}\n")
        handle.write("Output files produced:\n")
        handle.write(f"  {result.config.output_geo_file}\n")
        handle.write(f"  {target}\n")
        if result.config.output_netcdf_file:
            handle.write(f"  {result.config.output_netcdf_file}\n")
        if result.warnings:
            handle.write("Warnings:\n")
            for warning in result.warnings:
                handle.write(f"  {warning}\n")
    return target
