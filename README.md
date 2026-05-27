# PyMakegeo

PyMakegeo is a clean-room, pure Python 3 geophysical preprocessor inspired by
the role of the CALPUFF-suite `MAKEGEO` program. It merges terrain elevation and
land-use/land-cover category rasters onto a target CALMET-style grid, writes a
legacy `GEO.DAT`-style text product, writes a diagnostic listing, and can
optionally write a NetCDF CF-oriented product.

PyMakegeo is **not** an official CALPUFF distribution. It contains no original
Fortran source, executables, manuals, sample inputs, sample outputs, or copied
surface-parameter tables.

## Status

This repository is an initial GitHub-ready scaffold and reference implementation.
It supports synthetic ESRI ASCII grid inputs, a documented legacy-style
`MAKEGEO.INP` dialect, JSON configuration, deterministic text output, diagnostic
listing output, and optional NetCDF output when `netCDF4` is installed.

## Install

```bash
python -m pip install -e .
python -m pip install -e .[dev,netcdf]
```

## Run

```bash
cd examples
pymakegeo minimal.inp
pymakegeo --config minimal.json
pymakegeo --config minimal_netcdf.json --netcdf output/geo.nc
pymakegeo --validate minimal.json
```

## Clean-room scope

Public interface names such as `MAKEGEO.INP`, `MAKEGEO.LST`, and `GEO.DAT` are
used for compatibility. The implementation is independently written and focuses
on documented behavior: read a domain definition, terrain raster, land-use
raster, optional surface table, and produce geophysical fields suitable for
migration and workflow testing.

## Compatibility matrix

| Artifact | Current level | Notes |
| --- | --- | --- |
| Legacy control file | Level 1 | Reads documented key/value `MAKEGEO.INP`-style files. |
| Terrain raster | Level 1 | Reads ESRI ASCII grid subset. |
| Land-use raster | Level 1 | Reads ESRI ASCII grid subset with integer categories. |
| GEO.DAT-style output | Level 2 | Writes deterministic self-describing text output. |
| MAKEGEO.LST-style listing | Level 2 | Writes diagnostics and category counts. |
| JSON config | Level 2 | Reads and validates required paths. |
| NetCDF CF output | Level 2 | Optional, requires `netCDF4`. |

## Development checks

```bash
python -m compileall src tests
python -m pytest -q
python -m ruff check src tests
python -m ruff format --check src tests
python -m mypy src
python -m build
```
