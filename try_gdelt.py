"""Try one live GDELT API request."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from vice_intel.config import load_source_registry
from vice_intel.gdelt import (
    build_gdelt_url,
    deduplicate_articles,
    filter_gta6_articles,
)

registry = load_source_registry("configs/data_sources.yaml")
config = registry["sources"]["gdelt"]

url = build_gdelt_url(config)

print("Connecting to GDELT...")

request = Request(
    url,
    headers={"User-Agent": "VICE-INTEL-Portfolio/0.1"},
)

try:
    with urlopen(request, timeout=30) as response:
        data = json.load(response)

    articles = data.get("articles", [])

    # Keep articles with a GTA VI reference in the headline.
    relevant_articles = filter_gta6_articles(articles)
    unique_articles = deduplicate_articles(relevant_articles)

    print(f"Total articles returned: {len(articles)}")
    print(f"Relevant headlines: {len(relevant_articles)}")
    print(f"Filtered out: {len(articles) - len(relevant_articles)}")
    print(f"Duplicate URLs removed: {len(relevant_articles) - len(unique_articles)}")
    print(f"Final unique articles: {len(unique_articles)}")
    
    for article in relevant_articles[:5]:
        print()
        print("Title:", article.get("title", "Unknown"))
        print("Publisher:", article.get("domain", "Unknown"))
        print("Date:", article.get("seendate", "Unknown"))
        print("URL:", article.get("url", "Unknown"))

except HTTPError as exc:
    print(f"GDELT returned HTTP {exc.code}")
    if exc.code == 429:
        print("The API is rate-limiting requests. Do not retry immediately.")

except (URLError, TimeoutError) as exc:
    print(f"Network request failed: {exc}")

except (ValueError, UnicodeError) as exc:
    print(f"GDELT returned an unexpected response: {exc}")