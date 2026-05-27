# AGENTS.md

## Mission
Create and maintain a clean-room, pure Python implementation of a MAKEGEO-like
geophysical preprocessor while preserving legacy workflow interoperability and
adding JSON and NetCDF CF interfaces.

## Non-negotiable rules
- Do not copy original Fortran source, comments, manuals, examples, tables, or data.
- Do not perform line-by-line translation from any upstream implementation.
- Keep original distributions outside this repository.
- Preserve legacy input/output compatibility where implemented.
- Add or update tests for every behavior change.
- Keep `docs/getting-started.md` working.
- Run compile, pytest, ruff, format check, mypy, and build before release.

## Code style
- Use typed Python and standard-library data structures by default.
- Keep scientific code independent of file parsers and writers.
- Use SI units internally.
- Keep parsers and writers small and heavily tested.
- Prefer explicit errors with file names and line numbers.

## Documentation style
- Update README and relevant docs for every user-visible change.
- Document legacy compatibility level for each file type.
- Document JSON keys and NetCDF variables.

## Release checklist
- Clean-room notice present.
- License present.
- Examples runnable.
- Getting-started guide tested.
- NetCDF output validated when optional dependencies are installed.
- No original upstream files included.
