# Legacy I/O

## Control file

Current compatibility: **Level 1: read-only**.

The supported legacy-style control file is a documented `KEY = VALUE` dialect
intended to ease migration from MAKEGEO workflows without copying any upstream
fixed-format parser. Required keys are:

- `NX`, `NY`
- `DX_M`, `DY_M`
- `TERRAIN_FILE`
- `LANDUSE_FILE`

Optional keys include `TITLE`, `ORIGIN_X_M`, `ORIGIN_Y_M`, `CRS`,
`SURFACE_TABLE_FILE`, `OUTPUT_GEO_FILE`, `OUTPUT_LIST_FILE`, and
`WRITE_FRACTIONAL_LANDUSE`.

## Terrain and land-use rasters

Current compatibility: **Level 1: read-only**.

The initial reader accepts a practical ESRI ASCII grid subset with `ncols`,
`nrows`, `xllcorner`, `yllcorner`, `cellsize`, optional `NODATA_value`, and row
major values.

## GEO.DAT-style output

Current compatibility: **Level 2: read/write for PyMakegeo dialect**.

The writer emits a deterministic, self-describing geophysical text file with grid
metadata and fields. It is intentionally not a byte-for-byte reproduction of any
copyrighted upstream output.
