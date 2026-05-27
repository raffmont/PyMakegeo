from pathlib import Path

from pymakegeo.json_config import read_json_config, validate_json_config


def test_read_prompt_style_json_config():
    config = read_json_config(Path("examples/minimal.json"))
    assert config.grid.nx == 4
    assert config.grid.ny == 3
    assert config.grid.dx_m == 1000.0
    assert config.grid.crs.startswith("EPSG:")
    assert config.terrain_file.name == "sample_terrain.asc"
    assert config.surface_table_file is not None


def test_validate_json_config():
    assert validate_json_config(Path("examples/minimal.json")) == []


def test_read_lonlat_origin_json_config():
    config = read_json_config(Path("examples/minimal_netcdf.json"))
    assert config.grid.origin_x_m != 0.0
    assert config.grid.origin_y_m == 0.0
    assert config.output_netcdf_file is not None


def test_json_boolean_string_false(tmp_path):
    source = Path("examples/minimal.json").read_text(encoding="utf-8")
    path = tmp_path / "case.json"
    path.write_text(source.replace('"write_fractional_landuse": true', '"write_fractional_landuse": "false"'), encoding="utf-8")
    config = read_json_config(path)
    assert config.write_fractional_landuse is False
