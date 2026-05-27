# Legacy I/O

## Control file

PyMakegeo reads a tolerant key/value `MAKEGEO.INP`-style dialect. Supported
assignment forms include:

```text
KEY = VALUE
KEY=VALUE
KEY: VALUE
KEY VALUE
```

Supported logical values include `T/F`, `.TRUE./.FALSE.`, `TRUE/FALSE`, `1/0`,
`YES/NO`, and `ON/OFF`. Comments beginning with `!`, `#`, `*`, or `//` are
ignored; comment lines are retained in metadata.

Important keys:

- `TITLE`
- `PMAP`, `IUTMZN`, `UTMHEM`, `DATUM`
- `NX`, `NY`, `DGRIDKM` or `DX_M`/`DY_M`
- `XORIGKM`/`YORIGKM`, `ORIGIN_X_M`/`ORIGIN_Y_M`, or lon/lat origin keys
- `TERRAIN_FILE`
- `LANDUSE_FILE`
- `LANDUSE_TABLE` or `SURFACE_TABLE_FILE`
- `OUTPUT_GEO_FILE`
- `OUTPUT_LIST_FILE`
- `WRITE_FRACTIONAL_LANDUSE`

Unknown keys are stored in `MakegeoConfig.extras` for forward compatibility.

## Terrain and land use

Implemented now:

- ESRI ASCII grid terrain with `ncols`, `nrows`, lower-left coordinate,
  `cellsize`, and optional `NODATA_value`.
- ESRI ASCII grid categorical land use, rounded to integer classes.

Documented placeholders:

- TERREL/PyTerrel-compatible terrain adapters.
- CTGPROC-style categorical grid adapters.

These placeholders are not implemented until independently described format
specifications and synthetic tests are added.

## GEO.DAT-style output

The writer emits deterministic text beginning with `PYMAKEGEO_GEO_DAT 1`. It is
not a byte-for-byte official MAKEGEO file. It contains domain metadata, terrain,
land-use categories, optional surface properties, and optional fractional fields.
