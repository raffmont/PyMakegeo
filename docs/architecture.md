# Architecture

PyMakegeo uses a layered design:

```text
legacy files  <->  legacy parser/writer  <->  canonical config/result  <->  engine
JSON config   <->  JSON parser           <->  canonical config/result  <->  engine
NetCDF CF     <->  NetCDF writer          <->  canonical result
```

The scientific engine does not parse files. It consumes `MakegeoConfig`, reads
terrain and land-use rasters through small adapters, resamples them to the target
grid, applies optional surface lookup tables, and returns `MakegeoResult`.
