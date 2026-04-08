"""Reddit RSS search provider for internship posts."""
from __future__ import annotations

from typing import Dict, List, Optional
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

BASE_URL = "https://www.reddit.com/search.rss"
DEFAULT_SUBREDDITS = [
    "Internships",
    "cscareerquestions",
    "cscareerquestionsEU",
    "forhire",
]


def _fetch_sub(query: str, subreddit: str, limit: Optional[int]) -> List[Dict[str, str]]:
    q = f"{query} subreddit:{subreddit}"
    params = {"q": q, "sort": "new", "t": "month", "limit": limit or 25}
    headers = {"User-Agent": "intern-finderbot/0.1"}
    resp = requests.get(BASE_URL, params=params, headers=headers, timeout=30)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "xml")
    items = soup.find_all("entry")
    listings: List[Dict[str, str]] = []
    for entry in items:
        title = entry.title.text if entry.title else ""
        link = entry.link.get("href") if entry.link else ""
        posted_at = entry.updated.text if entry.updated else ""
        listings.append(
            {
                "title": title.strip(),
                "company": "[Reddit post]",
                "location": "",
                "link": link,
                "posted_at": posted_at,
                "source": f"reddit/{subreddit.lower()}",
            }
        )
        if limit is not None and len(listings) >= limit:
            break
    return listings


def search(query: str, subreddits: Optional[list[str]] = None, limit: Optional[int] = 10) -> List[Dict[str, str]]:
    subs = subreddits or DEFAULT_SUBREDDITS
    all_items: List[Dict[str, str]] = []
    for sub in subs:
        try:
            all_items.extend(_fetch_sub(query, sub, limit))
        except Exception:
            continue
    return all_items
