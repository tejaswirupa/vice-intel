"""Analytics for GTA VI news metadata."""

import pandas as pd


def count_articles_by_publisher(df: pd.DataFrame) -> pd.DataFrame:
    """Count news articles by publisher domain."""

    if "domain" not in df.columns:
        raise ValueError("Dataset is missing the 'domain' column.")

    counts = (
        df.dropna(subset=["domain"])
        .groupby("domain")
        .size()
        .reset_index(name="article_count")
        .sort_values(
            by=["article_count", "domain"],
            ascending=[False, True],
        )
        .reset_index(drop=True)
    )

    return counts


def count_articles_by_day(df: pd.DataFrame) -> pd.DataFrame:
    """Count articles by their GDELT observation date."""

    if "seendate" not in df.columns:
        raise ValueError("Dataset is missing the 'seendate' column.")

    dates = pd.to_datetime(df["seendate"], errors="coerce", utc=True)

    valid_dates = dates.dropna()

    if valid_dates.empty:
        return pd.DataFrame(columns=["date", "article_count"])

    counts = (
        valid_dates.dt.date.value_counts()
        .rename_axis("date")
        .reset_index(name="article_count")
        .sort_values("date")
        .reset_index(drop=True)
    )

    return counts
