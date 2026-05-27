from pathlib import Path

from pymakegeo.json_config import read_json_config, validate_json_config


def test_read_json_config_example():
    config = read_json_config(Path("examples/minimal.json"))
    assert config.title.startswith("Minimal")
    assert config.grid.dx_m == 1000
    assert config.landuse_file.name == "sample_landuse.asc"


def test_validate_json_config_example():
    assert validate_json_config(Path("examples/minimal.json")) == []
