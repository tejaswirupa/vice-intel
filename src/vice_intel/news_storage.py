"""Store processed GTA VI news metadata safely."""

from pathlib import Path

import pandas as pd


def save_news_csv(df: pd.DataFrame, file_path: str | Path) -> Path:
    """Save processed news data without overwriting existing files."""

    if df.empty:
        raise ValueError("Cannot save an empty news dataset.")

    path = Path(file_path)

    path.parent.mkdir(parents=True, exist_ok=True)

    # Exclusive mode prevents overwriting an existing file.
    with path.open("x", encoding="utf-8", newline="") as file:
        df.to_csv(file, index=False)

    return path
