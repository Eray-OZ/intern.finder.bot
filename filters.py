"""Simple keyword-based filtering utilities."""
from __future__ import annotations

from typing import Iterable, Mapping, List


def filter_listings(
    listings: Iterable[Mapping[str, str]],
    include_keywords: Iterable[str],
    exclude_keywords: Iterable[str],
) -> List[Mapping[str, str]]:
    inc = [k.lower() for k in include_keywords] if include_keywords else []
    exc = [k.lower() for k in exclude_keywords] if exclude_keywords else []

    def ok(item: Mapping[str, str]) -> bool:
        title = (item.get("title") or "").lower()
        if inc and not any(word in title for word in inc):
            return False
        if any(word in title for word in exc):
            return False
        return True

    return [item for item in listings if ok(item)]
