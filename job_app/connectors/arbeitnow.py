"""
Arbeitnow connector.

Arbeitnow publishes a free, public, no-auth JSON API meant for exactly
this kind of use: https://www.arbeitnow.com/api/job-board-api
Mostly EU/remote tech + non-tech roles including marketing/SEO postings.
"""
import requests
from . import date_utils

API_URL = "https://www.arbeitnow.com/api/job-board-api"
HEADERS = {"User-Agent": "job-aggregator/1.0 (personal use)"}


def _guess_remote_type(is_remote: bool, location: str, tags: list) -> str:
    text = (location or "").lower() + " " + " ".join(tags).lower()
    if is_remote:
        if "hybrid" in text:
            return "hybrid"
        return "remote"
    if "hybrid" in text:
        return "hybrid"
    return "onsite"


def fetch_jobs(filters: dict) -> list[dict]:
    jobs = []
    try:
        # Pull a couple of pages — the API paginates, most recent first.
        for page in (1, 2):
            resp = requests.get(API_URL, headers=HEADERS, params={"page": page}, timeout=15)
            resp.raise_for_status()
            data = resp.json()
            items = data.get("data", [])
            if not items:
                break

            for item in items:
                link = item.get("url")
                tags = item.get("tags", []) or []
                posted_iso, posted_epoch = date_utils.from_epoch_millis(
                    (item.get("created_at") or 0) * 1000 if item.get("created_at") else None
                )

                jobs.append({
                    "source": "Arbeitnow",
                    "company": item.get("company_name", "Unknown"),
                    "position": item.get("title", "Unknown"),
                    "link": link,
                    "source_link": link,
                    "apply_link": link,
                    "easy_apply": False,
                    "location": item.get("location") or ("Remote" if item.get("remote") else "Unknown"),
                    "remote_type": _guess_remote_type(item.get("remote", False), item.get("location", ""), tags),
                    "salary": None,
                    "posted_date": posted_iso,
                    "posted_epoch": posted_epoch,
                    "tags": tags,
                })
    except Exception as e:
        raise RuntimeError(f"Arbeitnow unavailable ({e})")

    return jobs
