# Setup

PyMakegeo requires Python 3.10 or newer.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -U pip
python -m pip install -e .
```

Runtime dependencies are intentionally small:

- `numpy` for gridded arrays;
- `pyproj` for coordinate transformations.

Optional dependencies:

```bash
python -m pip install -e .[netcdf]
python -m pip install -e .[dev]
```

The base package runs without NetCDF support. NetCDF writing fails clearly unless
`netCDF4` is installed.
