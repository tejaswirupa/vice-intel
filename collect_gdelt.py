"""Collect and save real GTA VI news metadata from GDELT."""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from vice_intel.config import load_source_registry
from vice_intel.gdelt import build_gdelt_url
from vice_intel.news_processing import (
    process_gdelt_articles,
    process_gdelt_json,
)
from vice_intel.news_storage import save_news_csv


def main() -> None:
    """Run one GDELT news collection."""

    parser = argparse.ArgumentParser(
        description="Collect and process GTA VI news metadata."
    )
    parser.add_argument(
        "--from-file",
        type=Path,
        help="Process a local GDELT JSON file without internet access.",
    )

    args = parser.parse_args()

    print("VICE INTEL — GDELT News Collection")

    try:
        if args.from_file is not None:
            print(f"Reading local JSON: {args.from_file}")
            processed = process_gdelt_json(args.from_file)
        else:
            registry = load_source_registry("configs/data_sources.yaml")
            source_config = registry["sources"]["gdelt"]

            url = build_gdelt_url(source_config)

            request = Request(
                url,
                headers={"User-Agent": "VICE-INTEL-Portfolio/0.1"},
            )

            print("Requesting GTA VI news metadata...")

            with urlopen(request, timeout=30) as response:
                data = json.load(response)

            articles = data.get("articles", [])
            print(f"Articles received: {len(articles)}")

            processed = process_gdelt_articles(articles)

        print(f"Articles after cleaning: {len(processed)}")

        if processed.empty:
            print("No matching articles. Nothing was saved.")
            return

        timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")

        output_path = Path("data/processed/gdelt") / f"gta6_news_{timestamp}.csv"

        saved_path = save_news_csv(processed, output_path)

        print(f"Dataset saved: {saved_path}")
        print("Collection completed successfully.")

    except HTTPError as exc:
        print(f"GDELT returned HTTP {exc.code}")

        if exc.code == 429:
            print("Rate limited. Do not retry immediately.")

    except (URLError, TimeoutError) as exc:
        print(f"Network error: {exc}")

    except (OSError, ValueError, TypeError, UnicodeError) as exc:
        print(f"Collection failed: {exc}")


if __name__ == "__main__":
    main()
