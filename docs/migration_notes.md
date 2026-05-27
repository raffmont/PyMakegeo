# Migration notes

PyMakegeo is a clean-room implementation. The repository must not include
original MAKEGEO Fortran source, comments, manuals, executables, screenshots,
example inputs, or output files unless their license clearly permits
redistribution and the copied material is recorded.

The implementation strategy is:

1. Define public behavior at the file-interface level.
2. Write independent parsers into a canonical configuration model.
3. Keep scientific merge behavior small and testable.
4. Write deterministic outputs that can evolve toward stricter legacy
   compatibility.
5. Add NetCDF CF output for modern workflows.

Future work:

- add independently specified TERREL/PyTerrel terrain readers;
- add independently specified CTGPROC categorical readers;
- add categorical majority resampling and terrain interpolation options;
- improve CF grid-mapping metadata for non-UTM projections;
- build local comparison scripts that never redistribute upstream artifacts.
