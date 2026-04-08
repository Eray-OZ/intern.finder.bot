"""SQLite helper for storing scraped Erasmus listings.

- De-duplicates on `link` (UNIQUE).
- Stores basic metadata for later filtering.
"""
from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from typing import Iterable, Mapping, Optional

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "data" / "jobs.db"


def _ensure_db_dir() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_connection() -> sqlite3.Connection:
    _ensure_db_dir()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create table if it doesn't exist."""
    with closing(get_connection()) as conn, conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS listings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                link TEXT NOT NULL UNIQUE,
                company TEXT,
                location TEXT,
                posted_at TEXT,
                found_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            """
        )
        # Add source column if it doesn't exist (backward compatible).
        try:
            conn.execute("ALTER TABLE listings ADD COLUMN source TEXT")
        except sqlite3.OperationalError:
            # Column likely exists; ignore.
            pass


def listing_exists(link: str) -> bool:
    with closing(get_connection()) as conn:
        row = conn.execute(
            "SELECT 1 FROM listings WHERE link = ? LIMIT 1", (link,)
        ).fetchone()
        return row is not None


def save_listing(
    *,
    title: str,
    link: str,
    company: Optional[str] = None,
    location: Optional[str] = None,
    posted_at: Optional[str] = None,
    source: Optional[str] = None,
) -> bool:
    """Insert a new listing if not present.

    Returns True if inserted, False if it already existed.
    """
    with closing(get_connection()) as conn, conn:
        try:
            conn.execute(
                """
                INSERT INTO listings (title, link, company, location, posted_at, source)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (title, link, company, location, posted_at, source),
            )
            return True
        except sqlite3.IntegrityError:
            return False


def save_many(listings: Iterable[Mapping[str, str]]) -> list[Mapping[str, str]]:
    """Bulk insert listings, skipping duplicates. Returns list of inserted items."""
    inserted_items: list[Mapping[str, str]] = []
    with closing(get_connection()) as conn, conn:
        for item in listings:
            try:
                conn.execute(
                    """
                    INSERT INTO listings (title, link, company, location, posted_at, source)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item.get("title"),
                        item.get("link"),
                        item.get("company"),
                        item.get("location"),
                        item.get("posted_at"),
                        item.get("source"),
                    ),
                )
                inserted_items.append(item)
            except sqlite3.IntegrityError:
                continue
    return inserted_items


if __name__ == "__main__":
    init_db()
    print(f"Database ready at {DB_PATH}")
