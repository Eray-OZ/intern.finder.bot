"""Adapter around scraper.fetch_listings for ErasmusIntern."""
from __future__ import annotations

from typing import Dict, List, Optional

from scraper import fetch_listings


def search(query: str, page: Optional[int] = None, limit: Optional[int] = None) -> List[Dict[str, str]]:
    listings = fetch_listings(query, page=page)
    if limit is not None:
        listings = listings[:limit]
    for item in listings:
        item["source"] = "erasmusintern"
    return listings

