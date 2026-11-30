"""Build requests for the GDELT news API."""

import re
from urllib.parse import urlencode


def build_gdelt_url(source_config: dict) -> str:
    """Build a GDELT article search URL from configuration."""

    endpoint = source_config["endpoint"]
    query_config = source_config["query"]

    params = {
        "query": f"({query_config['keywords']})",
        "mode": query_config["mode"],
        "format": query_config["format"],
        "maxrecords": query_config["max_records"],
        "timespan": "7d",
        "sort": "DateDesc",
    }

    return f"{endpoint}?{urlencode(params)}"


def filter_gta6_articles(articles: list[dict]) -> list[dict]:
    """Keep articles with GTA VI-related keywords in their titles."""

    pattern = re.compile(
        r"\bGTA[\s-]*(?:6|VI)\b|\bGrand Theft Auto[\s-]*(?:6|VI)\b",
        re.IGNORECASE,
    )

    return [
        article for article in articles if pattern.search(article.get("title") or "")
    ]


def deduplicate_articles(articles: list[dict]) -> list[dict]:
    """Remove articles with duplicate URLs, keeping the first occurrence."""

    seen_urls = set()
    unique_articles = []

    for article in articles:
        url = article.get("url")

        if not url or url in seen_urls:
            continue

        seen_urls.add(url)
        unique_articles.append(article)

    return unique_articles
