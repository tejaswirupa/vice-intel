import pandas as pd

from vice_intel.news_processing import process_gdelt_articles
from vice_intel.news_storage import save_news_csv


def test_complete_news_pipeline(tmp_path):
    """Process sample articles, save them, and load them again."""

    articles = [
        {
            "title": "GTA 6 trailer analysis",
            "url": "https://example.com/gta6",
            "domain": "example.com",
            "seendate": "20261128T203000Z",
            "language": "English",
            "sourcecountry": "United States",
        },
        {
            "title": "GTA 6 duplicate",
            "url": "https://example.com/gta6",
            "domain": "example.com",
            "seendate": "20261128T203000Z",
        },
        {
            "title": "Unrelated concert news",
            "url": "https://example.com/concert",
            "domain": "example.com",
            "seendate": "20261128T204000Z",
        },
        {
            "title": "Grand Theft Auto VI updates",
            "url": "https://news.example.com/update",
            "domain": "news.example.com",
            "seendate": "20261128T210000Z",
        },
    ]

    # Step 1: Filter, deduplicate, and structure articles.
    processed = process_gdelt_articles(articles)

    assert len(processed) == 2

    # Step 2: Save the cleaned dataset.
    output_path = tmp_path / "processed" / "gta6_news.csv"
    save_news_csv(processed, output_path)

    assert output_path.exists()

    # Step 3: Load the saved dataset.
    loaded = pd.read_csv(output_path, parse_dates=["seendate"])

    assert len(loaded) == 2
    assert loaded["url"].is_unique
    assert loaded["seendate"].notna().all()
    assert loaded.iloc[0]["title"] == "GTA 6 trailer analysis"
    assert loaded.iloc[1]["title"] == "Grand Theft Auto VI updates"
