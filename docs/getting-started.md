# Getting started

Create an environment and install PyMakegeo from a clean clone:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -U pip
python -m pip install -e .[dev,netcdf]
```

Run the synthetic examples:

```bash
cd examples
pymakegeo minimal.inp
pymakegeo --config minimal.json
pymakegeo --config minimal_netcdf.json --netcdf output/geo.nc
pymakegeo --validate minimal.json
```

Expected products:

- `output/GEO.DAT`: deterministic GEO.DAT-style geophysical text product.
- `output/MAKEGEO.LST`: diagnostic listing with grid, terrain range, and category counts.
- `output/geo.nc`: optional NetCDF product when `netCDF4` is installed.

Run tests from the repository root:

```bash
python -m pytest -q
```
