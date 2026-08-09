"""
Jobicy connector.

Jobicy publishes a free, public, no-auth JSON API for remote job listings
across many categories (including marketing/SEO):
https://jobicy.com/api/v2/remote-jobs
"""
import requests
from . import date_utils

API_URL = "https://jobicy.com/api/v2/remote-jobs"
HEADERS = {"User-Agent": "job-aggregator/1.0 (personal use)"}


def _guess_remote_type(text: str) -> str:
    text = (text or "").lower()
    if "hybrid" in text:
        return "hybrid"
    if "remote" in text:
        return "remote"
    if "onsite" in text or "on-site" in text:
        return "onsite"
    return "remote"  # Jobicy is a remote-only board


def fetch_jobs(filters: dict) -> list[dict]:
    try:
        resp = requests.get(API_URL, headers=HEADERS, params={"count": 50}, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        raise RuntimeError(f"Jobicy unavailable ({e})")

    jobs = []
    for item in data.get("jobs", []):
        salary = None
        if item.get("annualSalaryMin") and item.get("annualSalaryMax"):
            currency = item.get("salaryCurrency", "$")
            salary = f"{currency}{item['annualSalaryMin']:,} - {currency}{item['annualSalaryMax']:,}"

        link = item.get("url")
        location = item.get("jobGeo") or "Remote"
        posted_iso, posted_epoch = date_utils.from_iso(item.get("pubDate"))

        jobs.append({
            "source": "Jobicy",
            "company": item.get("companyName", "Unknown"),
            "position": item.get("jobTitle", "Unknown"),
            "link": link,
            "source_link": link,
            "apply_link": link,
            "easy_apply": False,
            "location": location,
            "remote_type": _guess_remote_type(location),
            "salary": salary,
            "posted_date": posted_iso,
            "posted_epoch": posted_epoch,
            "tags": [item.get("jobIndustry", ""), item.get("jobType", "")],
        })
    return jobs
