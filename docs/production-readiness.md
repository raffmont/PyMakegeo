# Production-readiness checklist

PyMakegeo is designed as a production-quality **foundation** for clean-room MAKEGEO-style workflows, not as a certified byte-for-byte replacement for an official CALPUFF distribution.

## Current hardening status

- Typed package with a canonical internal model.
- Deterministic NumPy-based merge engine.
- Tolerant legacy and JSON configuration readers.
- ESRI ASCII terrain and categorical land-use readers.
- JSON/CSV surface-parameter tables.
- Deterministic GEO.DAT-style and MAKEGEO.LST-style outputs.
- Optional NetCDF CF-oriented writer with dependency checks.
- CLI tests, parser tests, grid tests, writer tests, and optional NetCDF test.
- GitHub Actions CI workflow for Python 3.10, 3.11, and 3.12.
- Clean-room NOTICE and AGENTS.md rules.

## Boundary of the production claim

This release is production-ready for synthetic, documented, open workflows that use the supported formats. It is not yet production-certified for regulatory CALPUFF submissions requiring exact official MAKEGEO output semantics.

## Before operational deployment

1. Validate every target legacy format against locally held, legally usable examples.
2. Decide whether the GEO.DAT adapter must become byte-compatible, record-compatible, or only semantically compatible.
3. Add regression tests for representative domains, projections, and land-use classes.
4. Pin dependency versions in deployment environments.
5. Archive input files, JSON/legacy configs, logs, and generated output manifests for auditability.
