"""Command-line interface for PyMakegeo."""

from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path
from typing import Sequence

from .diagnostics import write_listing
from .errors import PyMakegeoError
from .json_config import read_json_config, validate_json_config
from .legacy import read_legacy_config
from .makegeo import run_makegeo
from .netcdf import require_netcdf4, write_netcdf
from .writers import write_legacy_geo


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pymakegeo", description="Clean-room MAKEGEO-like preprocessor")
    parser.add_argument("legacy_config", nargs="?", help="Legacy MAKEGEO.INP-style config")
    parser.add_argument("--config", help="JSON configuration file")
    parser.add_argument("--netcdf", help="Optional NetCDF output path")
    parser.add_argument("--validate", help="Validate a JSON configuration and exit")
    parser.add_argument("--version", action="store_true", help="Print package version and exit")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.version:
        from . import __version__

        print(__version__)
        return 0

    try:
        if args.validate:
            problems = validate_json_config(Path(args.validate))
            if problems:
                for problem in problems:
                    print(f"ERROR: {problem}")
                return 1
            print("Configuration is valid")
            return 0

        if args.config:
            config = read_json_config(Path(args.config))
        elif args.legacy_config:
            config = read_legacy_config(Path(args.legacy_config))
        else:
            parser.error("provide a legacy config, --config JSON, or --validate JSON")

        if args.netcdf:
            config = replace(config, output_netcdf_file=Path(args.netcdf))

        # Fail before writing partial legacy outputs when the user explicitly
        # requested NetCDF but the optional dependency is unavailable.
        if config.output_netcdf_file is not None:
            require_netcdf4()

        result = run_makegeo(config)
        geo_path = write_legacy_geo(result)
        lst_path = write_listing(result)
        print(f"Wrote {geo_path}")
        print(f"Wrote {lst_path}")
        if config.output_netcdf_file is not None:
            nc_path = write_netcdf(result, config.output_netcdf_file)
            print(f"Wrote {nc_path}")
        return 0
    except PyMakegeoError as exc:
        print(f"ERROR: {exc}")
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
