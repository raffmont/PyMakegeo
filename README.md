# PyMakegeo

PyMakegeo is a clean-room, pure Python 3 geophysical preprocessor inspired by
the role of the CALPUFF-suite `MAKEGEO` program. It combines terrain elevation
and land-use/land-cover category rasters onto a target CALMET-style grid,
optionally maps land-use categories to surface parameters, and writes a
`GEO.DAT`-style geophysical product plus a diagnostic listing.

PyMakegeo is **not** an official CALPUFF distribution. It does not include or
translate original Fortran source, executables, manuals, sample inputs, sample
outputs, or copyrighted parameter tables.

## What PyMakegeo is

- A small, deterministic Python implementation for scientific-software migration
  and workflow testing.
- A clean-room package that reads documented, key/value `MAKEGEO.INP`-style
  control files and modern JSON configuration.
- A bridge toward modern Python/GIS/HPC workflows through optional NetCDF CF
  output.

## What PyMakegeo is not

- It is not a byte-for-byte replacement for official MAKEGEO.
- It is not an official CALPUFF, CALMET, or Exponent product.
- It currently implements a compact, documented compatibility subset intended
  for extension and validation.

## Installation

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -U pip
python -m pip install -e .
```

For NetCDF output and development checks:

```bash
python -m pip install -e .[dev,netcdf]
```

## Quick start: legacy `.INP`

```bash
cd examples
pymakegeo minimal.inp
```

Expected outputs:

- `output/GEO_LEGACY.DAT`
- `output/MAKEGEO_LEGACY.LST`

## Quick start: JSON

```bash
cd examples
pymakegeo --config minimal.json
pymakegeo --validate minimal.json
```

Expected outputs:

- `output/GEO.DAT`
- `output/MAKEGEO.LST`

## NetCDF example

```bash
cd examples
pymakegeo --config minimal_netcdf.json --netcdf output/geo.nc
```

If `netCDF4` is not installed, the command fails with a clear message explaining
that `pymakegeo[netcdf]` is required.

## Compatibility status

| Artifact | Current level | Notes |
| --- | --- | --- |
| Legacy control file | Level 1 | Reads tolerant key/value `MAKEGEO.INP`-style files, preserves unknown keys in `extras`. |
| Terrain raster | Level 1 | Reads ESRI ASCII grid subset; placeholder docs describe future TERREL/PyTerrel adapters. |
| Land-use raster | Level 1 | Reads ESRI ASCII grid categorical rasters; placeholder docs describe future CTGPROC adapters. |
| GEO.DAT-style output | Level 2 | Writes deterministic self-describing text output for tests and future adapters. |
| MAKEGEO.LST-style listing | Level 2 | Writes inputs, grid summary, terrain min/max, category counts, outputs, warnings. |
| JSON config | Level 2 | Reads prompt-style and expanded JSON forms. |
| Surface table | Level 2 | Reads JSON and CSV tables keyed by category. |
| NetCDF CF output | Level 2 | Optional; writes `x`, `y`, optional `lon`, `lat`, terrain, land-use, and surface parameters. |

## Clean-room notice

Public interface names such as `MAKEGEO.INP`, `MAKEGEO.LST`, and `GEO.DAT` are
used only for compatibility. The implementation is independently written from
public behavior concepts and synthetic examples. See `NOTICE` and
`docs/migration_notes.md`.

## Development commands

```bash
python -m compileall src tests
PYTHONPATH=src python -m pytest -q
python -m ruff check src tests
python -m ruff format --check src tests
python -m mypy src
python -m build
```


## Production readiness

See `docs/production-readiness.md` for the precise hardening status, validation boundary, and operational deployment checklist.
