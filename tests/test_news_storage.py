import pandas as pd
import pytest

from vice_intel.news_storage import save_news_csv


def test_save_news_csv(tmp_path):
    df = pd.DataFrame(
        {
            "title": ["GTA 6 trailer analysis"],
            "url": ["https://example.com/gta6"],
            "seendate": [pd.Timestamp("2026-11-28T20:30:00Z")],
        }
    )

    file_path = tmp_path / "processed" / "news.csv"

    saved_path = save_news_csv(df, file_path)

    assert saved_path.exists()

    loaded = pd.read_csv(saved_path)

    assert len(loaded) == 1
    assert loaded.iloc[0]["title"] == "GTA 6 trailer analysis"


def test_save_news_csv_does_not_overwrite(tmp_path):
    df = pd.DataFrame({"title": ["GTA VI news"]})
    file_path = tmp_path / "news.csv"

    save_news_csv(df, file_path)

    with pytest.raises(FileExistsError):
        save_news_csv(df, file_path)


def test_save_news_csv_rejects_empty_data(tmp_path):
    df = pd.DataFrame()
    file_path = tmp_path / "empty.csv"

    with pytest.raises(ValueError, match="empty news dataset"):
        save_news_csv(df, file_path)

    assert not file_path.exists()
