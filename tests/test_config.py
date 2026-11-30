import pytest

from vice_intel.config import load_source_registry


def test_load_valid_registry(tmp_path):
    file_path = tmp_path / "sources.yaml"

    file_path.write_text(
        "version: 1\nsources:\n  gdelt:\n    name: GDELT Project\n",
        encoding="utf-8",
    )

    registry = load_source_registry(file_path)

    assert registry["version"] == 1
    assert registry["sources"]["gdelt"]["name"] == "GDELT Project"


def test_missing_registry_file(tmp_path):
    file_path = tmp_path / "missing.yaml"

    with pytest.raises(FileNotFoundError):
        load_source_registry(file_path)


def test_empty_registry(tmp_path):
    file_path = tmp_path / "empty.yaml"
    file_path.write_text("", encoding="utf-8")

    with pytest.raises(TypeError, match="YAML mapping"):
        load_source_registry(file_path)


def test_registry_missing_sources(tmp_path):
    file_path = tmp_path / "invalid.yaml"
    file_path.write_text("version: 1\n", encoding="utf-8")

    with pytest.raises(ValueError, match="missing 'sources'"):
        load_source_registry(file_path)


def test_registry_sources_must_be_mapping(tmp_path):
    file_path = tmp_path / "invalid.yaml"
    file_path.write_text(
        "sources:\n  - gdelt\n",
        encoding="utf-8",
    )

    with pytest.raises(TypeError, match="must be a YAML mapping"):
        load_source_registry(file_path)
