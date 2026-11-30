"""Transform GDELT article metadata into structured data."""

import json
from pathlib import Path

import pandas as pd

from vice_intel.gdelt import deduplicate_articles, filter_gta6_articles

NEWS_COLUMNS = [
    "title",
    "url",
    "domain",
    "seendate",
    "language",
    "sourcecountry",
    "collected_at",
]


def articles_to_dataframe(articles: list[dict]) -> pd.DataFrame:
    """Convert article metadata into a consistent DataFrame."""

    records = []

    for article in articles:
        record = {
            column: article.get(column)
            for column in NEWS_COLUMNS
            if column != "collected_at"
        }
        records.append(record)

    df = pd.DataFrame(records, columns=NEWS_COLUMNS)
    df["collected_at"] = pd.Timestamp.now(tz="UTC")

    df["seendate"] = pd.to_datetime(
        df["seendate"],
        format="%Y%m%dT%H%M%SZ",
        errors="coerce",
        utc=True,
    )

    return df


def process_gdelt_articles(articles: list[dict]) -> pd.DataFrame:
    """Filter, deduplicate, and structure GDELT news articles."""

    relevant_articles = filter_gta6_articles(articles)
    unique_articles = deduplicate_articles(relevant_articles)

    return articles_to_dataframe(unique_articles)


def process_gdelt_json(file_path: str | Path) -> pd.DataFrame:
    """Process articles from a locally stored GDELT JSON response."""

    path = Path(file_path)

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise TypeError("GDELT response must be a JSON object.")

    articles = data.get("articles", [])

    if not isinstance(articles, list):
        raise TypeError("GDELT articles must be a list.")

    return process_gdelt_articles(articles)


def validate_news_dataframe(df: pd.DataFrame) -> dict:
    """Validate the structure of a processed news dataset."""

    required_columns = {
        "title",
        "url",
        "domain",
        "seendate",
        "collected_at",
    }

    errors = []

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        errors.append(f"Missing news columns: {sorted(missing_columns)}")

    if df.empty:
        errors.append("News dataset is empty.")

    if missing_columns:
        return {"valid": False, "errors": errors}

    if df["url"].isna().any():
        errors.append("News dataset contains missing URLs.")

    if df["url"].duplicated().any():
        errors.append("News dataset contains duplicate URLs.")

    if df["title"].isna().any():
        errors.append("News dataset contains missing titles.")

    for column in ("seendate", "collected_at"):
        dates = pd.to_datetime(df[column], errors="coerce", utc=True)

        if dates.isna().any():
            errors.append(f"News dataset contains invalid {column} values.")

    return {"valid": not errors, "errors": errors}
