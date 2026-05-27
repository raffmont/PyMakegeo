# Validation

Validation starts with synthetic, redistributable fixtures in `examples/` and
`tests/`. For users with legally obtained legacy MAKEGEO software and data,
comparison scripts can be added locally without committing upstream files.

Recommended tolerances for future behavioral comparisons:

```yaml
terrain_elevation_m: 0.01
roughness_length_m: 1.0e-6
surface_parameters_dimensionless: 1.0e-6
coordinates_m: 0.1
```
