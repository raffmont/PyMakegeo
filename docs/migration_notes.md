# Migration notes

PyMakegeo is intended for staged migration:

1. Represent an existing MAKEGEO case as documented legacy key/value input.
2. Confirm that terrain and land-use rasters load correctly.
3. Run PyMakegeo and inspect `MAKEGEO.LST` diagnostics.
4. Convert operational workflows to JSON configuration.
5. Enable NetCDF output for Python, GIS, and workflow integration.

Current limitations:

- The initial legacy parser is not a byte-compatible parser for all historical
  MAKEGEO control-file variants.
- Rasters are limited to an ESRI ASCII grid subset.
- Surface parameter values must be provided by the user as a JSON table.
