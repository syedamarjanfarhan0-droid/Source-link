"""
Greenhouse connector.

Thousands of companies host their job boards on Greenhouse, and Greenhouse
exposes a public, unauthenticated JSON API per company:

    https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs?content=true

The board_token is usually visible in the company's careers page URL, e.g.
boards.greenhouse.io/stripe -> board_token = "stripe".

Add the companies you care about to COMPANY_BOARD_TOKENS below (or pass
filters["greenhouse_companies"] = ["stripe", "airbnb", ...]).
"""
import re
import requests
from . import date_utils

HEADERS = {"User-Agent": "job-aggregator/1.0 (personal use)"}

# Add company board tokens here, e.g. "stripe", "airbnb", "figma"
COMPANY_BOARD_TOKENS: list[str] = []


def _guess_remote_type(text: str) -> str:
    text = (text or "").lower()
    if "hybrid" in text:
        return "hybrid"
    if "remote" in text:
        return "remote"
    if "onsite" in text or "on-site" in text or "in office" in text:
        return "onsite"
    return "unknown"


def fetch_jobs(filters: dict) -> list[dict]:
    tokens = filters.get("greenhouse_companies") or COMPANY_BOARD_TOKENS
    jobs = []

    for token in tokens:
        url = f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            print(f"[Greenhouse:{token}] fetch failed: {e}")
            continue

        for item in data.get("jobs", []):
            location = (item.get("location") or {}).get("name", "")
            content = re.sub("<[^<]+?>", " ", item.get("content", ""))  # strip HTML
            link = item.get("absolute_url")
            posted_iso, posted_epoch = date_utils.from_iso(item.get("updated_at"))

            jobs.append({
                "source": f"Greenhouse ({token})",
                "company": token,
                "position": item.get("title", "Unknown"),
                "link": link,
                "source_link": link,
                "apply_link": link,  # Greenhouse job pages ARE the application form — no easy-apply ambiguity
                "easy_apply": False,
                "location": location,
                "remote_type": _guess_remote_type(location + " " + content),
                "salary": None,
                "posted_date": posted_iso,
                "posted_epoch": posted_epoch,
                "tags": [],
            })
    return jobs
