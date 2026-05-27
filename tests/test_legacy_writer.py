from pathlib import Path

from pymakegeo.diagnostics import write_listing
from pymakegeo.json_config import read_json_config
from pymakegeo.makegeo import run_makegeo
from pymakegeo.writers import write_legacy_geo


def test_legacy_geo_writer(tmp_path):
    result = run_makegeo(read_json_config(Path("examples/minimal.json")))
    path = write_legacy_geo(result, tmp_path / "GEO.DAT")
    text = path.read_text(encoding="utf-8")
    assert "PYMAKEGEO_GEO_DAT 1" in text
    assert "FIELD terrain_elevation_m" in text
    assert "FIELD landuse_category" in text
    assert "FIELD roughness_length_m" in text


def test_listing_writer(tmp_path):
    result = run_makegeo(read_json_config(Path("examples/minimal.json")))
    path = write_listing(result, tmp_path / "MAKEGEO.LST")
    text = path.read_text(encoding="utf-8")
    assert "Terrain min/max" in text
    assert "Land-use category counts" in text
    assert "Surface parameters written" in text
