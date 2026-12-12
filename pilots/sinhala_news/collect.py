"""Bounded, read-only publisher collection. Results are returned to the pilot CLI."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import zip_longest
from urllib.parse import urljoin, urlsplit

import httpx

from .relevance import matched_terms, script_language
from .sources import PUBLISHER_HOSTS, SECTIONS, extract_article, listing_links, story_key, story_url


def fetch(client: httpx.Client, url: str) -> tuple[str, str]:
    for _ in range(4):
        parts = urlsplit(url)
        if parts.scheme != "https" or parts.netloc not in PUBLISHER_HOSTS:
            raise ValueError("URL or redirect outside this pilot's publisher hosts")
        response = client.get(url)
        if response.is_redirect and "location" in response.headers:
            url = urljoin(str(response.url), response.headers["location"])
            continue
        response.raise_for_status()
        if "text/html" not in response.headers.get("content-type", "").lower():
            raise ValueError("publisher response was not HTML")
        return str(response.url), response.text
    raise ValueError("too many publisher redirects")


def collect(start: str, end: str, pages: int, article_limit: int, direct: bool) -> tuple[list[dict], dict]:
    candidates = {}
    listing_reports = []
    issues = []
    with httpx.Client(
        timeout=20, trust_env=not direct, follow_redirects=False,
        headers={"User-Agent": "Mozilla/5.0 (compatible; NewsScrap Sinhala pilot)", "Accept": "text/html"},
    ) as client, ThreadPoolExecutor(max_workers=2) as executor:
        for section in SECTIONS:
            seen_pages = set()
            for page in range(1, (pages if section.paginated else 1) + 1):
                url = section.page_url(page)
                report = {"publisher": section.publisher, "section": section.name, "page": page, "url": url, "status": "ok", "keys": []}
                listing_reports.append(report)
                try:
                    final_url, html = fetch(client, url)
                    links = listing_links(section, final_url, html)
                    keys = [story_key(link) for link in links]
                    signature = frozenset(keys)
                    if not keys or signature in seen_pages:
                        raise ValueError("listing had no article links or repeated an earlier page")
                    seen_pages.add(signature)
                except (httpx.HTTPError, ValueError) as exc:
                    report["status"] = "error"
                    issues.append({"type": "listing", "url": url, "error": str(exc)})
                    continue
                report["keys"] = keys
                for key, link in zip(keys, links):
                    row = candidates.setdefault(key, {"url": link, "publisher": section.publisher, "sections": []})
                    if section.name not in row["sections"]:
                        row["sections"].append(section.name)

        selected = {}
        per_source = Counter()
        for keys in zip_longest(*(row["keys"] for row in sorted(listing_reports, key=lambda row: row["page"]))):
            for key in keys:
                if key is None or key in selected:
                    continue
                row = candidates[key]
                if per_source[row["publisher"]] < article_limit:
                    selected[key] = row
                    per_source[row["publisher"]] += 1

        def get_story(item):
            key, candidate = item
            url = candidate["url"]
            try:
                final_url, html = fetch(client, url)
                if story_key(story_url(final_url)) != key:
                    raise ValueError("publisher redirected to a different story")
                return key, {**candidate, "url": story_url(final_url), **extract_article(final_url, html)}, None
            except (httpx.HTTPError, ValueError) as exc:
                return key, None, {"type": "article", "url": url, "error": str(exc)}

        articles = []
        extracted_dates = {}
        for key, story, issue in executor.map(get_story, selected.items()):
            if issue:
                issues.append(issue)
                continue
            published_date = story["published_at"][:10]
            extracted_dates[key] = published_date
            if not start <= published_date <= end:
                continue
            story["id"] = key
            story["language"] = script_language(story["body"])
            story["signals"] = matched_terms(story["title"], story["body"])
            articles.append(story)

    for row in listing_reports:
        keys = row.pop("keys")
        dates = [extracted_dates[key] for key in keys if key in extracted_dates]
        row.update(discovered=len(keys), extracted=len(dates), earliest_date=min(dates, default=None), latest_date=max(dates, default=None))
    articles.sort(key=lambda row: (row["published_at"], row["id"]), reverse=True)
    return articles, {
        "status": "partial" if issues or len(selected) < len(candidates) or not articles else "sample_collected",
        "window": {"start": start, "end": end, "timezone": "Asia/Colombo"},
        "max_pages_per_section": pages,
        "article_limit_per_publisher": article_limit,
        "listings": listing_reports,
        "discovered": len(candidates),
        "articles_fetched": len(selected),
        "article_bodies_extracted": len(extracted_dates),
        "articles_in_window": dict(Counter(row["publisher"] for row in articles)),
        "language_counts": dict(Counter(row["language"] for row in articles)),
        "articles_with_signals": sum(bool(row["signals"]) for row in articles),
        "issues": issues,
    }
