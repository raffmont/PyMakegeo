from pathlib import Path

import pytest

from pymakegeo.json_config import read_json_config
from pymakegeo.makegeo import run_makegeo
from pymakegeo.netcdf import write_netcdf

netCDF4 = pytest.importorskip("netCDF4")


def test_netcdf_writer(tmp_path):
    config = read_json_config(Path("examples/minimal_netcdf.json"))
    result = run_makegeo(config)
    path = write_netcdf(result, tmp_path / "geo.nc")
    with netCDF4.Dataset(path) as ds:
        assert ds.Conventions == "CF-1.8"
        assert "terrain_elevation" in ds.variables
        assert "land_use_category" in ds.variables
        assert "surface_roughness_length" in ds.variables
        assert "lon" in ds.variables
        assert ds.dimensions["x"].size == 4
