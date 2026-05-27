# JSON configuration

A compact configuration follows this structure:

```json
{
  "description": "Minimal PyMakegeo configuration",
  "projection": {"pmap": "UTM", "iutmzn": 33, "utmhem": "N", "datum": "WGS-84"},
  "grid": {"xorigkm": 0.0, "yorigkm": 0.0, "dgridkm": 1.0, "nx": 4, "ny": 3},
  "inputs": {
    "terrain": "sample_terrain.asc",
    "landuse": "sample_landuse.asc",
    "landuse_table": "sample_landuse_table.json"
  },
  "output": {"geo_dat": "GEO.DAT", "list_file": "MAKEGEO.LST", "netcdf": "geo.nc"},
  "options": {"missing_elevation": 0.0, "missing_landuse": 10, "write_fractional_landuse": false}
}
```

## Projection

Currently UTM is supported first. Use `pmap`, `iutmzn`, `utmhem`, and `datum`, or
provide a `crs` value accepted by pyproj.

## Grid

The grid can use projected origin keys `xorigkm` and `yorigkm`, SI keys
`origin.x_m` and `origin.y_m`, or geographic origin keys `origin.longitude` and
`origin.latitude`. Geographic origins are projected using pyproj.

## Inputs

`terrain` and `landuse` are required. `landuse_table` is optional and may be JSON
or CSV.

## Output

`geo_dat` and `list_file` default to `GEO.DAT` and `MAKEGEO.LST`. `netcdf` is
optional and can also be overridden on the CLI with `--netcdf`.

## Options

`missing_elevation` and `missing_landuse` replace nodata values before merging.
`write_fractional_landuse` writes one-hot category fractions for the current
nearest-neighbor categorical implementation.
