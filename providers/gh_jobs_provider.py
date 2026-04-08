"""Greenhouse provider for a given list of company GH boards."""
from __future__ import annotations

import requests
from typing import Dict, List, Optional

# Add Greenhouse board tokens (the subdomain before .greenhouse.io)
COMPANIES = [
    "stripe",
    "datadog",
    "figma",
    "atlassian",
    "snowflake",
    "openai",
    "brex",
    "spotify",
]


def _fetch_board(board: str) -> List[dict]:
    url = f"https://boards.greenhouse.io/{board}/embed/job_board"
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    return resp.json().get("jobs", [])


def search(query: str, limit: Optional[int] = None) -> List[Dict[str, str]]:
    query_lower = query.lower()
    listings: List[Dict[str, str]] = []

    for board in COMPANIES:
        try:
            jobs = _fetch_board(board)
        except Exception:
            continue
        for job in jobs:
            title = (job.get("title") or "").strip()
            if query_lower not in title.lower():
                continue
            listings.append(
                {
                    "title": title,
                    "company": board.capitalize(),
                    "location": (job.get("location", {}).get("name") or "").strip(),
                    "link": job.get("absolute_url", "").strip(),
                    "posted_at": "",  # not provided in embed api
                    "source": f"greenhouse/{board}",
                }
            )
            if limit is not None and len(listings) >= limit:
                return listings
    return listings

