from pathlib import Path

from pymakegeo.json_config import read_json_config
from pymakegeo.landuse import read_landuse
from pymakegeo.makegeo import run_makegeo
from pymakegeo.terrain import read_terrain


def test_ascii_terrain_reader():
    raster = read_terrain(Path("examples/sample_terrain.asc"))
    assert raster.values.shape == (3, 4)
    assert raster.values[0, 0] == 20.0
    assert raster.values[-1, 0] == 10.0


def test_ascii_landuse_reader():
    raster = read_landuse(Path("examples/sample_landuse.asc"))
    assert raster.values.shape == (3, 4)
    assert raster.values[1, 1] == 3.0


def test_run_makegeo_core():
    config = read_json_config(Path("examples/minimal.json"))
    result = run_makegeo(config)
    assert result.terrain_elevation_m[0, 0] == 20.0
    assert result.landuse_category[1, 1] == 3
    assert "albedo" in result.surface_parameters
    assert result.surface_parameters["roughness_length_m"][0, 0] == 0.01
    assert set(result.landuse_fractions) == {1, 2, 3, 4}
