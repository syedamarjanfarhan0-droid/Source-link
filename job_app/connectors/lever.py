"""
Lever connector.

Companies hosting on Lever expose a public JSON API:

    https://api.lever.co/v0/postings/{company}?mode=json

The {company} slug is visible in their careers URL, e.g.
jobs.lever.co/netflix -> company = "netflix".

Add companies to COMPANY_SLUGS below, or pass
filters["lever_companies"] = ["netflix", ...]
"""
import requests
from . import date_utils

HEADERS = {"User-Agent": "job-aggregator/1.0 (personal use)"}

COMPANY_SLUGS: list[str] = []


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
    companies = filters.get("lever_companies") or COMPANY_SLUGS
    jobs = []

    for company in companies:
        url = f"https://api.lever.co/v0/postings/{company}?mode=json"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            print(f"[Lever:{company}] fetch failed: {e}")
            continue

        for item in data:
            categories = item.get("categories", {})
            location = categories.get("location", "")
            commitment = categories.get("commitment", "")
            link = item.get("hostedUrl")
            posted_iso, posted_epoch = date_utils.from_epoch_millis(item.get("createdAt"))

            jobs.append({
                "source": f"Lever ({company})",
                "company": company,
                "position": item.get("text", "Unknown"),
                "link": link,
                "source_link": link,
                "apply_link": link,  # Lever job pages ARE the application form
                "easy_apply": False,
                "location": location,
                "remote_type": _guess_remote_type(location + " " + commitment),
                "salary": None,
                "posted_date": posted_iso,
                "posted_epoch": posted_epoch,
                "tags": [categories.get("team", ""), categories.get("department", "")],
            })
    return jobs
