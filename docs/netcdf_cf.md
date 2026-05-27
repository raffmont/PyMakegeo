# NetCDF CF output

NetCDF output is optional and requires `netCDF4`.

Dimensions:

- `y`
- `x`

Coordinate variables:

- `x` in meters
- `y` in meters
- optional `lon(y, x)` in degrees east when CRS inversion is possible
- optional `lat(y, x)` in degrees north when CRS inversion is possible

Data variables:

- `terrain_elevation(y, x)` in meters
- `land_use_category(y, x)` as integer classes
- optional `surface_roughness_length(y, x)` in meters
- optional `albedo(y, x)`
- optional `bowen_ratio(y, x)`
- optional `leaf_area_index(y, x)`
- optional one-hot `land_use_fraction_<category>(y, x)` fields

Global attributes include `Conventions = "CF-1.8"`, `title`, `source`, `history`,
`institution`, `references`, and a legacy compatibility note.

CRS metadata is stored in a `crs` grid-mapping variable. This initial release
uses a minimal CF mapping and stores the CRS label for future refinement.
