"""Offline integration tests for the GDELT collector."""

import json
import sys
from io import BytesIO

import pandas as pd

import collect_gdelt


def test_collector_saves_processed_articles(tmp_path, monkeypatch):
    """The collector should save cleaned news data without an API call."""

    sample_response = {
        "articles": [
            {
                "title": "GTA 6 trailer news",
                "url": "https://example.com/gta6",
                "domain": "example.com",
                "seendate": "20261128T203000Z",
            },
            {
                "title": "GTA 6 duplicate",
                "url": "https://example.com/gta6",
                "seendate": "20261128T203000Z",
            },
            {
                "title": "Unrelated concert news",
                "url": "https://example.com/concert",
                "seendate": "20261128T204000Z",
            },
        ]
    }

    class FakeResponse(BytesIO):
        """Simulate a successful HTTP response."""

    def fake_urlopen(request, timeout):
        return FakeResponse(json.dumps(sample_response).encode("utf-8"))

    monkeypatch.setattr(collect_gdelt, "urlopen", fake_urlopen)

    # Run in a temporary directory so real project data is untouched.
    monkeypatch.chdir(tmp_path)

    config_dir = tmp_path / "configs"
    config_dir.mkdir()

    (config_dir / "data_sources.yaml").write_text(
        'sources:\n  gdelt:\n    endpoint: "https://example.com"\n'
        "    query:\n      keywords: '\"GTA 6\"'\n"
        '      mode: "ArtList"\n'
        '      format: "json"\n'
        "      max_records: 50\n",
        encoding="utf-8",
    )

    monkeypatch.setattr(sys, "argv", ["collect_gdelt.py"])

    collect_gdelt.main()

    saved_files = list((tmp_path / "data" / "processed" / "gdelt").glob("*.csv"))

    assert len(saved_files) == 1

    saved_data = pd.read_csv(saved_files[0])

    assert len(saved_data) == 1
    assert saved_data.iloc[0]["title"] == "GTA 6 trailer news"
    assert "collected_at" in saved_data.columns
    assert saved_data["collected_at"].notna().all()


def test_collector_offline_mode(tmp_path, monkeypatch):
    """Offline mode should process JSON without contacting GDELT."""

    sample_response = {
        "articles": [
            {
                "title": "GTA 6 trailer breakdown",
                "url": "https://example.com/gta6",
                "seendate": "20261128T203000Z",
            },
            {
                "title": "Unrelated music news",
                "url": "https://example.com/music",
                "seendate": "20261128T204000Z",
            },
        ]
    }

    input_file = tmp_path / "sample_gdelt.json"
    input_file.write_text(
        json.dumps(sample_response),
        encoding="utf-8",
    )

    # Keep generated CSV files inside pytest's temporary folder.
    monkeypatch.chdir(tmp_path)

    # Simulate a user selecting the offline command-line option.
    monkeypatch.setattr(
        sys,
        "argv",
        ["collect_gdelt.py", "--from-file", str(input_file)],
    )

    def forbid_network(*args, **kwargs):
        raise AssertionError("Offline mode must not access the internet.")

    monkeypatch.setattr(collect_gdelt, "urlopen", forbid_network)

    collect_gdelt.main()

    output_dir = tmp_path / "data" / "processed" / "gdelt"
    saved_files = list(output_dir.glob("*.csv"))

    assert len(saved_files) == 1

    df = pd.read_csv(saved_files[0])

    assert len(df) == 1
    assert df.iloc[0]["title"] == "GTA 6 trailer breakdown"
    assert df["collected_at"].notna().all()
