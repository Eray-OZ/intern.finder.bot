"""Aggregate listings from multiple providers, de-duplicate by link."""
from __future__ import annotations

from typing import Dict, Iterable, List, Optional

from providers import (
    erasmus_provider,
    remotive_provider,
    reddit_provider,
    lever_provider,
    gh_jobs_provider,
    linkedin_provider,
)
from filters import filter_listings


def gather(
    query: str,
    limit_per_source: Optional[int] = None,
    include_keywords: Optional[List[str]] = None,
    exclude_keywords: Optional[List[str]] = None,
) -> List[Dict[str, str]]:
    """Collect listings from all providers and de-duplicate by link."""
    results: List[Dict[str, str]] = []

    providers = [
        ("erasmusintern", lambda: erasmus_provider.search(query, limit=limit_per_source)),
        ("remotive", lambda: remotive_provider.search(query, limit=limit_per_source)),
        # reddit removed per user request
        ("lever", lambda: lever_provider.search(query, limit=limit_per_source)),
        ("greenhouse", lambda: gh_jobs_provider.search(query, limit=limit_per_source)),
        ("linkedin", lambda: linkedin_provider.search(query, limit=limit_per_source)),
    ]

    seen_links = set()
    for name, fn in providers:
        try:
            listings = fn()
        except Exception as exc:  # pragma: no cover - robust against network failures
            print(f"[warn] {name} provider failed: {exc}")
            continue

        print(f"[debug] {name}: fetched {len(listings)} items")

        for item in listings:
            link = item.get("link")
            if not link or link in seen_links:
                continue
            seen_links.add(link)
            results.append(item)

    if include_keywords or exclude_keywords:
        before = len(results)
        results = filter_listings(results, include_keywords or [], exclude_keywords or [])
        print(
            f"[debug] filtering: {before} -> {len(results)} "
            f"(include={include_keywords}, exclude={exclude_keywords})"
        )

    return results
