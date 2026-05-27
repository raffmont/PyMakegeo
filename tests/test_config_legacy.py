from pathlib import Path

from pymakegeo.legacy import read_legacy_config


def test_read_legacy_config_example():
    config = read_legacy_config(Path("examples/minimal.inp"))
    assert config.grid.nx == 4
    assert config.grid.ny == 3
    assert config.terrain_file.name == "sample_terrain.asc"
    assert config.write_fractional_landuse is True
