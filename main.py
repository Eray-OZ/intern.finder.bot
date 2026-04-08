"""Run-once pipeline: scrape ErasmusIntern by query, store new ones, notify via Telegram."""
from __future__ import annotations

import argparse
import asyncio
from typing import Iterable, List, Dict

from bot_manager import send_message
from db_manager import init_db, save_many
from aggregator import gather


async def notify_new(listings: List[Dict[str, str]]) -> None:
    if not listings:
        return

    chunks: List[str] = []
    for item in listings:
        line = (
            f"📌 {item['title']}\n"
            f"🏢 {item.get('company', '')}\n"
            f"📍 {item.get('location', '')}\n"
            f"🔗 {item['link']}\n"
            f"🗓 {item.get('posted_at', '')}\n"
            f"🪪 {item.get('source', '')}"
        )
        chunks.append(line)

    message = "\n\n".join(chunks)
    await send_message(message)


DEFAULT_INCLUDE = [
    "software",
    "developer",
    "engineer",
    "intern",
    "backend",
    "frontend",
    "full stack",
    "data",
    "ml",
    "ai",
    "python",
    "django",
    "flask",
    "fastapi",
    "javascript",
    "typescript",
    "react",
    "node",
    "golang",
    "go ",
    "rust",
    "java",
    "kotlin",
    "swift",
    "flutter",
    "android",
    "ios",
    "devops",
    "cloud",
    "qa",
    "test",
    "mobile",
    "cyber",
]

DEFAULT_EXCLUDE = [
    "design",
    "designer",
    "graphic",
    "ux",
    "ui",
    "marketing",
    "sales",
    "writer",
    "storyteller",
    "copy",
    "business",
    "finance",
    "hr",
]


def run_once(query: str, limit: int | None = None, include=None, exclude=None) -> int:
    init_db()
    listings = gather(
        query,
        limit_per_source=limit,
        include_keywords=include or DEFAULT_INCLUDE,
        exclude_keywords=exclude or DEFAULT_EXCLUDE,
    )
    print(f"Gathered {len(listings)} filtered listings for query '{query}'.")

    inserted_items = save_many(listings)

    if inserted_items:
        asyncio.run(notify_new(inserted_items))
        print(f"Sent {len(inserted_items)} new listings to Telegram.")
    else:
        print("No new listings found (all were already in DB).")
    return 0


def main(argv: Iterable[str] | None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("query", help="Search keyword, e.g. 'software'")
    parser.add_argument("--limit", type=int, default=None, help="Max results per source")
    parser.add_argument(
        "--include",
        nargs="+",
        default=None,
        help="Keywords that MUST appear in title (case-insensitive). Default: software stack list.",
    )
    parser.add_argument(
        "--exclude",
        nargs="+",
        default=None,
        help="Keywords to filter out if found in title. Default: design/marketing list.",
    )
    if argv is None:
        import sys

        argv = sys.argv[1:]

    args = parser.parse_args(list(argv))

    return run_once(args.query, limit=args.limit, include=args.include, exclude=args.exclude)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main(None))
