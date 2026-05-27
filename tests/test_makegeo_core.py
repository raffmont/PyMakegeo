from pathlib import Path

from pymakegeo.json_config import read_json_config
from pymakegeo.makegeo import run_makegeo


def test_run_makegeo_core():
    config = read_json_config(Path("examples/minimal.json"))
    result = run_makegeo(config)
    assert result.terrain_elevation_m[0][0] == 10.0
    assert result.landuse_category[1][1] == 3
    assert "albedo" in result.surface_parameters
    assert result.surface_parameters["roughness_length_m"][0][0] == 0.15
    assert set(result.landuse_fractions) == {1, 2, 3, 4}
