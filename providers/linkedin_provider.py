"""LinkedIn jobs-guest scraper (best effort, no login) for internships."""
from __future__ import annotations

import math
from typing import Dict, List, Optional

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9,tr;q=0.8",
}


def fetch_page(keywords: str, location: str, start: int) -> List[Dict[str, str]]:
    params = {
        "keywords": keywords,
        "location": location,
        "start": start,
    }
    resp = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=30)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "lxml")
    listings: List[Dict[str, str]] = []

    for card in soup.select("li"):  # each job card is an <li>
        title_tag = card.select_one(".base-search-card__title")
        link_tag = card.select_one("a.base-card__full-link")
        company_tag = card.select_one(".base-search-card__subtitle")
        location_tag = card.select_one(".job-search-card__location")
        time_tag = card.select_one("time")

        if not title_tag or not link_tag:
            continue

        title = title_tag.get_text(strip=True)
        link = link_tag.get("href", "").split("?")[0]
        company = company_tag.get_text(strip=True) if company_tag else ""
        location_text = location_tag.get_text(strip=True) if location_tag else ""
        posted_at = time_tag.get("datetime", "") if time_tag else ""

        listings.append(
            {
                "title": title,
                "company": company,
                "location": location_text,
                "link": link,
                "posted_at": posted_at,
                "source": "linkedin",
            }
        )

    return listings


def search(keywords: str, location: str = "Turkey", limit: Optional[int] = 20) -> List[Dict[str, str]]:
    all_items: List[Dict[str, str]] = []
    page_size = 25
    max_pages = math.ceil((limit or page_size) / page_size)

    for page in range(max_pages):
        start = page * page_size
        page_items = fetch_page(keywords, location, start)
        if not page_items:
            break
        all_items.extend(page_items)
        if limit and len(all_items) >= limit:
            break

    if limit:
        all_items = all_items[:limit]
    return all_items

