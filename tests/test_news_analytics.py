import pandas as pd
import pytest

from vice_intel.news_analytics import (
    count_articles_by_day,
    count_articles_by_publisher,
)


def test_count_articles_by_publisher():
    df = pd.DataFrame(
        {
            "domain": [
                "ign.com",
                "gamerant.com",
                "ign.com",
                "gamesradar.com",
                "gamerant.com",
                "ign.com",
            ]
        }
    )

    result = count_articles_by_publisher(df)

    assert result["domain"].tolist() == [
        "ign.com",
        "gamerant.com",
        "gamesradar.com",
    ]

    assert result["article_count"].tolist() == [3, 2, 1]


def test_missing_publisher_column():
    df = pd.DataFrame({"title": ["GTA 6 news"]})

    with pytest.raises(ValueError, match="domain"):
        count_articles_by_publisher(df)


def test_empty_news_dataset():
    df = pd.DataFrame({"domain": []})

    result = count_articles_by_publisher(df)

    assert result.empty


def test_missing_publisher_values():
    df = pd.DataFrame(
        {
            "domain": ["ign.com", None, "ign.com"],
        }
    )

    result = count_articles_by_publisher(df)

    assert len(result) == 1
    assert result.iloc[0]["article_count"] == 2


def test_count_articles_by_day():
    df = pd.DataFrame(
        {
            "seendate": [
                "2026-11-27T10:00:00Z",
                "2026-11-27T18:00:00Z",
                "2026-11-28T09:00:00Z",
            ]
        }
    )

    result = count_articles_by_day(df)

    assert result["article_count"].tolist() == [2, 1]
    assert result["date"].astype(str).tolist() == [
        "2026-11-27",
        "2026-11-28",
    ]


def test_count_articles_by_day_missing_column():
    df = pd.DataFrame({"title": ["GTA 6 news"]})

    with pytest.raises(ValueError, match="seendate"):
        count_articles_by_day(df)


def test_count_articles_by_day_invalid_dates():
    df = pd.DataFrame(
        {
            "seendate": [None, "not-a-date"],
        }
    )

    result = count_articles_by_day(df)

    assert result.empty
    assert result.columns.tolist() == ["date", "article_count"]
