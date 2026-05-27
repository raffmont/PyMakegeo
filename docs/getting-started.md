# Getting started

This tutorial uses only synthetic files shipped in `examples/`. It does not
require internet access or original CALPUFF files.

```bash
git clone <your-fork-or-repository-url> pymakegeo
cd pymakegeo
python -m venv .venv
. .venv/bin/activate
python -m pip install -U pip
python -m pip install -e .[dev,netcdf]
```

Run the legacy-style example:

```bash
cd examples
pymakegeo minimal.inp
```

This creates:

- `output/GEO_LEGACY.DAT`
- `output/MAKEGEO_LEGACY.LST`

Run the JSON example:

```bash
pymakegeo --config minimal.json
pymakegeo --validate minimal.json
```

This creates:

- `output/GEO.DAT`
- `output/MAKEGEO.LST`

Run NetCDF output:

```bash
pymakegeo --config minimal_netcdf.json --netcdf output/geo.nc
```

Return to the repository root and run tests:

```bash
cd ..
python -m compileall src tests
PYTHONPATH=src python -m pytest -q
```
