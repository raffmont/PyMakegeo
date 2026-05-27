# Validation

Current validation uses synthetic examples that are safe to redistribute. Tests
cover:

- legacy configuration parsing;
- JSON configuration parsing;
- projected and lon/lat grid origins;
- ESRI ASCII terrain and land-use readers;
- geophysical merge behavior;
- GEO.DAT-style output;
- diagnostic listing output;
- optional NetCDF writing with skip logic when `netCDF4` is absent.

Run:

```bash
python -m compileall src tests
PYTHONPATH=src python -m pytest -q
```

Future validation against official executables should be performed locally by a
user who has a lawful copy of the original software and data. Do not commit
upstream files. Commit only independently created fixtures, tolerance settings,
and comparison scripts.
