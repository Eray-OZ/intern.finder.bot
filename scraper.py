"""Scraper for ErasmusIntern.org traineeships search.

Extracts: title, link, company, location (country+city), posted_at (text).

Usage (manual test):
    python scraper.py "software" --limit 5

The parser targets the current Drupal markup:
- Each listing lives in div.node-traineeship
- Title link: .field-name-title h3 a
- Company: .field-name-recruiter-name a
- Location: .field-name-field-traineeship-full-location .field-item (country, city)
- Post date: .field-name-post-date .field-item
"""
from __future__ import annotations

import argparse
import sys
from typing import Iterable, List, Dict
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://erasmusintern.org"
SEARCH_PATH = "/traineeships"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}


def fetch_listings(query: str, page: int | None = None) -> List[Dict[str, str]]:
    """Fetch traineeship listings for a query.

    Parameters
    ----------
    query : str
        Search keywords.
    page : int | None
        Page index starting from 0 (Drupal uses page=N in query string). Optional.

    Returns
    -------
    List[Dict[str, str]]
        Each dict has keys: title, link, company, location, posted_at.
    """
    params = {"search": query}
    if page is not None:
        params["page"] = str(page)

    resp = requests.get(urljoin(BASE_URL, SEARCH_PATH), params=params, headers=HEADERS, timeout=30)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "lxml")
    nodes = soup.select("div.node-traineeship")

    listings: List[Dict[str, str]] = []
    for node in nodes:
        title_tag = node.select_one(".field-name-title h3 a")
        if not title_tag:
            continue
        title = title_tag.get_text(strip=True)
        link = urljoin(BASE_URL, title_tag.get("href", ""))

        company_tag = node.select_one(".field-name-recruiter-name a")
        company = company_tag.get_text(strip=True) if company_tag else ""

        # Location: collect country + city text parts if present
        loc_parts = [item.get_text(strip=True) for item in node.select(
            ".field-name-field-traineeship-full-location .field-item"
        )]
        location = ", ".join([p for p in loc_parts if p])

        posted_tag = node.select_one(".field-name-post-date .field-item")
        posted_at = posted_tag.get_text(strip=True) if posted_tag else ""

        listings.append(
            {
                "title": title,
                "link": link,
                "company": company,
                "location": location,
                "posted_at": posted_at,
            }
        )

    return listings


def main(argv: Iterable[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("query", help="Search keyword, e.g. 'software'")
    parser.add_argument("--page", type=int, default=None, help="Page index (0-based)")
    parser.add_argument("--limit", type=int, default=10, help="Max results to print")
    args = parser.parse_args(list(argv))

    listings = fetch_listings(args.query, page=args.page)
    for idx, item in enumerate(listings[: args.limit], start=1):
        print(f"{idx}. {item['title']} — {item['company']} ({item['location']})")
        print(f"   {item['link']}  | Posted: {item['posted_at']}")
    if not listings:
        print("No results parsed. The site markup may have changed.")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main(sys.argv[1:]))
