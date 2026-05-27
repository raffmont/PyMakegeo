# Architecture

PyMakegeo follows a clean migration pipeline:

```text
legacy/JSON files -> parsers -> MakegeoConfig -> engine -> MakegeoResult -> writers
```

Modules:

- `config.py`: canonical dataclasses.
- `legacy.py`: tolerant legacy control parser and ESRI ASCII grid reader.
- `json_config.py`: JSON parser and validator.
- `projection.py`: pyproj-based origin conversion and CRS helpers.
- `terrain.py` and `landuse.py`: input adapters.
- `surface.py`: JSON/CSV surface-property lookup tables.
- `makegeo.py`: deterministic terrain/land-use merge.
- `writers.py`: GEO.DAT-style text writer.
- `diagnostics.py`: listing writer.
- `netcdf.py`: optional CF-oriented output.
- `cli.py`: command-line interface.

The engine never parses text files directly. It receives canonical objects and
arrays, which makes the scientific behavior easier to test and extend.
