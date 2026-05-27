# JSON configuration

JSON is the preferred modern configuration format. Required sections are:

- `grid.shape.nx`, `grid.shape.ny`
- `grid.spacing.x_m` and `grid.spacing.y_m`, or `x_km` and `y_km`
- `input.terrain`
- `input.landuse`

Optional sections include:

- `projection.name` or `projection.crs`
- `grid.origin.x_m`, `grid.origin.y_m`
- `input.surface_table`
- `output.legacy_data`
- `output.legacy_list`
- `options.write_fractional_landuse`

All internal distances are meters. Paths are resolved relative to the JSON file.
