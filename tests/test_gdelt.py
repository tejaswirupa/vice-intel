from urllib.parse import parse_qs, urlparse

from vice_intel.gdelt import (
    build_gdelt_url,
    deduplicate_articles,
    filter_gta6_articles,
)


def test_build_gdelt_url():
    """GDELT URL should contain the correct API parameters."""

    config = {
        "endpoint": "https://api.gdeltproject.org/api/v2/doc/doc",
        "query": {
            "keywords": '"Grand Theft Auto VI" OR "GTA 6"',
            "mode": "ArtList",
            "format": "json",
            "max_records": 50,
        },
    }

    url = build_gdelt_url(config)

    parsed_url = urlparse(url)
    params = parse_qs(parsed_url.query)

    assert parsed_url.scheme == "https"
    assert parsed_url.netloc == "api.gdeltproject.org"
    assert params["query"] == ['("Grand Theft Auto VI" OR "GTA 6")']
    assert params["mode"] == ["ArtList"]
    assert params["format"] == ["json"]
    assert params["maxrecords"] == ["50"]
    assert params["timespan"] == ["7d"]
    assert params["sort"] == ["DateDesc"]


def test_build_gdelt_url_encodes_special_characters():
    """Search terms containing spaces and symbols must be encoded."""

    config = {
        "endpoint": "https://api.gdeltproject.org/api/v2/doc/doc",
        "query": {
            "keywords": '"GTA VI" OR "GTA 6" & news',
            "mode": "ArtList",
            "format": "json",
            "max_records": 10,
        },
    }

    url = build_gdelt_url(config)
    params = parse_qs(urlparse(url).query)

    assert params["query"] == ['("GTA VI" OR "GTA 6" & news)']
    assert params["maxrecords"] == ["10"]


def test_filter_gta6_articles():
    """Filter unrelated headlines while keeping GTA VI news."""

    articles = [
        {"title": "GTA 6 release date discussion", "url": "https://example.com/1"},
        {"title": "GTA VI trailer analysis", "url": "https://example.com/2"},
        {"title": "Grand Theft Auto VI news", "url": "https://example.com/3"},
        {"title": "Concert ticket investigation", "url": "https://example.com/4"},
        {"title": "GTA V anniversary", "url": "https://example.com/5"},
    ]

    relevant = filter_gta6_articles(articles)

    assert len(relevant) == 3
    assert relevant[0]["title"] == "GTA 6 release date discussion"
    assert relevant[1]["title"] == "GTA VI trailer analysis"
    assert relevant[2]["title"] == "Grand Theft Auto VI news"


def test_deduplicate_articles():
    """Duplicate URLs should only appear once."""

    articles = [
        {"title": "GTA 6 News", "url": "https://example.com/gta6"},
        {"title": "GTA 6 News Copy", "url": "https://example.com/gta6"},
        {"title": "GTA VI Trailer", "url": "https://news.com/trailer"},
        {"title": "Missing URL"},
    ]

    unique = deduplicate_articles(articles)

    assert len(unique) == 2
    assert unique[0]["title"] == "GTA 6 News"
    assert unique[1]["title"] == "GTA VI Trailer"


def test_filter_and_deduplicate_pipeline():
    """Clean an API response without making a network request."""

    articles = [
        {
            "title": "GTA 6 trailer analysis",
            "url": "https://example.com/gta6",
        },
        {
            "title": "GTA 6 trailer analysis",
            "url": "https://example.com/gta6",
        },
        {
            "title": "Unrelated concert news",
            "url": "https://example.com/concert",
        },
        {
            "title": "Grand Theft Auto VI updates",
            "url": "https://example.com/updates",
        },
    ]

    relevant = filter_gta6_articles(articles)
    unique = deduplicate_articles(relevant)

    assert len(articles) == 4
    assert len(relevant) == 3
    assert len(unique) == 2

    assert unique[0]["title"] == "GTA 6 trailer analysis"
    assert unique[1]["title"] == "Grand Theft Auto VI updates"
