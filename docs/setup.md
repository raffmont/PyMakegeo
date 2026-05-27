# Setup

PyMakegeo requires Python 3.10 or newer and has no mandatory runtime dependencies.
Optional NetCDF output requires the `netCDF4` extra:

```bash
python -m pip install -e .[netcdf]
```

Developer tools are installed with:

```bash
python -m pip install -e .[dev,netcdf]
```
