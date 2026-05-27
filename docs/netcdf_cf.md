# NetCDF CF output

Optional NetCDF output is written with `pymakegeo[netcdf]` installed.

Dimensions:

- `y`
- `x`

Coordinates:

- `x(x)`, units `m`, standard name `projection_x_coordinate`
- `y(y)`, units `m`, standard name `projection_y_coordinate`

Core variables:

- `terrain_elevation(y, x)`, units `m`, standard name `surface_altitude`
- `landuse_category(y, x)`, units `1`

Optional variables are written when supplied by a surface table:

- `albedo`
- `bowen_ratio`
- `roughness_length_m`
- `soil_heat_flux_parameter`
- `anthropogenic_heat_w_m2`
- `leaf_area_index`

Global attributes include `Conventions = CF-1.8`, title, source, history, and a
legacy compatibility note.
