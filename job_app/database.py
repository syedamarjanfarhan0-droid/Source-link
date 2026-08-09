"""
Simple SQLite storage for scraped jobs.

Designed to be swapped out later: everything the app needs goes through
save_jobs() / get_jobs() / mark_action(), so if you later want this backed
by your own database or synced to Dropbox, only this file needs to change.
"""
import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent / "jobs.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            link TEXT UNIQUE NOT NULL,
            source TEXT,
            source_link TEXT,
            apply_link TEXT,
            easy_apply INTEGER DEFAULT 0,
            company TEXT,
            position TEXT,
            location TEXT,
            remote_type TEXT,
            salary TEXT,
            posted_date TEXT,
            posted_epoch INTEGER,
            tags TEXT,
            status TEXT DEFAULT 'new',
            found_at TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_jobs(jobs: list[dict]) -> int:
    """Insert new jobs, skip ones already saved (matched by link). Returns count of new jobs added."""
    conn = sqlite3.connect(DB_PATH)
    added = 0
    for j in jobs:
        try:
            conn.execute("""
                INSERT INTO jobs (link, source, source_link, apply_link, easy_apply, company, position,
                                   location, remote_type, salary, posted_date, posted_epoch, tags, status, found_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'new', ?)
            """, (
                j.get("link"), j.get("source"), j.get("source_link") or j.get("link"),
                j.get("apply_link") or j.get("link"), 1 if j.get("easy_apply") else 0,
                j.get("company"), j.get("position"),
                j.get("location"), j.get("remote_type"), j.get("salary"),
                j.get("posted_date"), j.get("posted_epoch"), json.dumps(j.get("tags", [])),
                datetime.now().isoformat()
            ))
            added += 1
        except sqlite3.IntegrityError:
            pass  # already have this job (same link)
    conn.commit()
    conn.close()
    return added


def get_jobs(status: str = None) -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    if status:
        rows = conn.execute("SELECT * FROM jobs WHERE status = ? ORDER BY found_at DESC", (status,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM jobs ORDER BY found_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def mark_action(job_id: int, status: str):
    """e.g. status = 'applied', 'saved', 'dismissed' — for future ATS/tracking integration."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE jobs SET status = ? WHERE id = ?", (status, job_id))
    conn.commit()
    conn.close()


def update_apply_link(job_id: int, url: str):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE jobs SET apply_link = ? WHERE id = ?", (url, job_id))
    conn.commit()
    conn.close()


def get_job(job_id: int) -> dict | None:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def clear_all():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM jobs")
    conn.commit()
    conn.close()
