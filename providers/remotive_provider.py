"""Remotive API provider (remote-friendly jobs)."""
from __future__ import annotations

import requests
from typing import Dict, List, Optional

API_URL = "https://remotive.com/api/remote-jobs"
SOFTWARE_CATEGORY = "software-dev"


def _fetch(params: dict) -> List[dict]:
    resp = requests.get(API_URL, params=params, timeout=30)
    resp.raise_for_status()
    return resp.json().get("jobs", [])


def search(query: str, page: int = 1, limit: Optional[int] = None) -> List[Dict[str, str]]:
    # Try software category with intern-focused search first, then fallback.
    jobs = _fetch({"search": f"{query} intern", "page": page, "category": SOFTWARE_CATEGORY})
    if not jobs:
        jobs = _fetch({"search": query, "page": page})

    listings: List[Dict[str, str]] = []
    for job in jobs:
        listings.append(
            {
                "title": job.get("title", "").strip(),
                "company": job.get("company_name", "").strip(),
                "location": job.get("candidate_required_location", "").strip(),
                "link": job.get("url", "").strip(),
                "posted_at": job.get("publication_date", "").strip(),
                "source": "remotive",
            }
        )
        if limit is not None and len(listings) >= limit:
            break
    return listings
