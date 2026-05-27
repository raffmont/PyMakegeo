from pathlib import Path

from pymakegeo.json_config import read_json_config
from pymakegeo.makegeo import run_makegeo
from pymakegeo.writers import write_legacy_geo


def test_write_legacy_geo(tmp_path):
    config = read_json_config(Path("examples/minimal.json"))
    result = run_makegeo(config)
    out = write_legacy_geo(result, tmp_path / "GEO.DAT")
    text = out.read_text(encoding="utf-8")
    assert "PYMAKEGEO_GEO_DAT" in text
    assert "FIELD terrain_elevation_m" in text
    assert "FIELD landuse_category" in text
