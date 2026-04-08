"""Lever provider for a given list of company boards."""
from __future__ import annotations

import requests
from typing import Dict, List, Optional

COMPANIES = [
    "netflix",
    "dropbox",
    "shopify",
    "robinhood",
    "cloudflare",
    "hubspot",
    "duolingo",
    "canva",
]


def _fetch_board(company: str) -> List[dict]:
    url = f"https://api.lever.co/v0/postings/{company}?mode=json"
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    return resp.json()


def search(query: str, limit: Optional[int] = None) -> List[Dict[str, str]]:
    query_lower = query.lower()
    listings: List[Dict[str, str]] = []

    for company in COMPANIES:
        try:
            jobs = _fetch_board(company)
        except Exception:
            continue

        for job in jobs:
            title = (job.get("text") or "").strip()
            if query_lower not in title.lower():
                continue
            listings.append(
                {
                    "title": title,
                    "company": job.get("company", {}).get("name", company.capitalize()),
                    "location": (job.get("categories", {}).get("location") or "").strip(),
                    "link": job.get("hostedUrl", "").strip(),
                    "posted_at": job.get("createdAt", ""),
                    "source": f"lever/{company}",
                }
            )
            if limit is not None and len(listings) >= limit:
                return listings
    return listings

