import json

import pandas as pd

from vice_intel.news_processing import (
    NEWS_COLUMNS,
    articles_to_dataframe,
    process_gdelt_articles,
    process_gdelt_json,
    validate_news_dataframe,
)


def test_articles_to_dataframe():
    articles = [
        {
            "title": "GTA 6 trailer analysis",
            "url": "https://example.com/gta6",
            "domain": "example.com",
            "seendate": "20261128T203000Z",
            "language": "English",
            "sourcecountry": "United States",
        }
    ]

    df = articles_to_dataframe(articles)

    assert len(df) == 1
    assert list(df.columns) == NEWS_COLUMNS
    assert df.iloc[0]["title"] == "GTA 6 trailer analysis"
    assert df.iloc[0]["seendate"] == pd.Timestamp("2026-11-28 20:30:00+00:00")


def test_missing_article_fields():
    articles = [
        {
            "title": "GTA VI news",
            "url": "https://example.com/news",
        }
    ]

    df = articles_to_dataframe(articles)

    assert len(df) == 1
    assert pd.isna(df.iloc[0]["domain"])
    assert pd.isna(df.iloc[0]["seendate"])


def test_empty_article_list():
    df = articles_to_dataframe([])

    assert df.empty
    assert list(df.columns) == NEWS_COLUMNS


def test_invalid_article_date():
    articles = [
        {
            "title": "GTA VI update",
            "url": "https://example.com/update",
            "seendate": "not-a-date",
        }
    ]

    df = articles_to_dataframe(articles)

    assert pd.isna(df.iloc[0]["seendate"])


def test_process_gdelt_articles():
    """The complete processing pipeline should clean article metadata."""

    articles = [
        {
            "title": "GTA 6 trailer analysis",
            "url": "https://example.com/gta6",
            "seendate": "20261128T203000Z",
        },
        {
            "title": "GTA 6 trailer analysis duplicate",
            "url": "https://example.com/gta6",
            "seendate": "20261128T203000Z",
        },
        {
            "title": "Unrelated concert news",
            "url": "https://example.com/concert",
            "seendate": "20261128T203000Z",
        },
        {
            "title": "Grand Theft Auto VI update",
            "url": "https://example.com/update",
            "seendate": "20261128T210000Z",
        },
    ]

    df = process_gdelt_articles(articles)

    assert len(df) == 2
    assert list(df.columns) == NEWS_COLUMNS
    assert df["url"].is_unique
    assert df.iloc[0]["title"] == "GTA 6 trailer analysis"
    assert df.iloc[1]["title"] == "Grand Theft Auto VI update"
    assert pd.api.types.is_datetime64_any_dtype(df["seendate"])


def test_collection_timestamp():
    """Processed articles should record when VICE INTEL collected them."""

    articles = [
        {
            "title": "GTA 6 trailer news",
            "url": "https://example.com/gta6",
            "seendate": "20261128T203000Z",
        }
    ]

    df = articles_to_dataframe(articles)

    assert "collected_at" in df.columns
    assert df["collected_at"].notna().all()
    assert str(df["collected_at"].dt.tz) == "UTC"


def test_process_gdelt_json(tmp_path):
    """Local JSON files should work without API access."""

    sample_data = {
        "articles": [
            {
                "title": "GTA 6 trailer analysis",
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

    file_path = tmp_path / "sample_response.json"

    file_path.write_text(
        json.dumps(sample_data),
        encoding="utf-8",
    )

    result = process_gdelt_json(file_path)

    assert len(result) == 1
    assert result.iloc[0]["title"] == "GTA 6 trailer analysis"
    assert "collected_at" in result.columns


def test_validate_news_dataframe_rejects_duplicates():
    """News datasets with duplicate URLs must be rejected."""

    df = pd.DataFrame(
        {
            "title": ["GTA 6 News", "GTA VI Update"],
            "url": [
                "https://example.com/gta6",
                "https://example.com/gta6",
            ],
            "domain": ["example.com", "example.com"],
            "seendate": [
                "2026-11-28T20:30:00Z",
                "2026-11-28T21:00:00Z",
            ],
            "collected_at": [
                "2026-11-29T12:00:00Z",
                "2026-11-29T12:00:00Z",
            ],
        }
    )

    result = validate_news_dataframe(df)

    assert result["valid"] is False
    assert "News dataset contains duplicate URLs." in result["errors"]
