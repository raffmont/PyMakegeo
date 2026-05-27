from pathlib import Path

import pytest

from pymakegeo.json_config import read_json_config
from pymakegeo.makegeo import run_makegeo
from pymakegeo.netcdf import write_netcdf


pytest.importorskip("netCDF4")


def test_write_netcdf(tmp_path):
    config = read_json_config(Path("examples/minimal.json"))
    result = run_makegeo(config)
    out = write_netcdf(result, tmp_path / "geo.nc")
    assert out.exists()
