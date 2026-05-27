from pathlib import Path

from pymakegeo.cli import main


def test_cli_validate_json():
    assert main(["--validate", "examples/minimal.json"]) == 0


def test_cli_legacy_run(tmp_path, monkeypatch):
    work = tmp_path / "case"
    work.mkdir()
    examples = Path("examples")
    for name in ["minimal.inp", "sample_terrain.asc", "sample_landuse.asc", "sample_landuse_table.json"]:
        (work / name).write_text((examples / name).read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.chdir(work)
    assert main(["minimal.inp"]) == 0
    assert (work / "output" / "GEO_LEGACY.DAT").exists()
    assert (work / "output" / "MAKEGEO_LEGACY.LST").exists()


def test_cli_json_run(tmp_path, monkeypatch):
    work = tmp_path / "case"
    work.mkdir()
    examples = Path("examples")
    for name in ["minimal.json", "sample_terrain.asc", "sample_landuse.asc", "sample_landuse_table.json"]:
        (work / name).write_text((examples / name).read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.chdir(work)
    assert main(["--config", "minimal.json"]) == 0
    assert (work / "output" / "GEO.DAT").exists()
    assert (work / "output" / "MAKEGEO.LST").exists()
