from pathlib import Path

from pymakegeo.legacy import read_legacy_config


def test_read_legacy_config():
    config = read_legacy_config(Path("examples/minimal.inp"))
    assert config.title.startswith("Minimal legacy")
    assert config.grid.nx == 4
    assert config.write_fractional_landuse is True
    assert config.extras["unknown_future_key"] == "kept-for-forward-compatibility"
    assert config.metadata["legacy_comments"]
