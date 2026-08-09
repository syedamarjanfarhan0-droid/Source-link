"""
RemoteOK connector.

RemoteOK exposes a public JSON feed at https://remoteok.com/api which is
explicitly meant for programmatic/RSS-style consumption, so this is safe
to poll (be a good citizen: cache results, don't hammer it).
"""
import requests
from . import date_utils

API_URL = "https://remoteok.com/api"
HEADERS = {"User-Agent": "job-aggregator/1.0 (personal use)"}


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
    try:
        resp = requests.get(API_URL, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        # Surface the failure instead of silently returning nothing —
        # app.py catches this per-source and shows it in the UI.
        raise RuntimeError(f"RemoteOK unavailable ({e})")

    # First element is usually a metadata/legal notice entry, skip non-job dicts
    jobs = []
    for item in data:
        if not isinstance(item, dict) or "position" not in item:
            continue

        salary = None
        if item.get("salary_min") and item.get("salary_max"):
            salary = f"${int(item['salary_min']):,} - ${int(item['salary_max']):,}"

        location = item.get("location") or "Remote"
        # RemoteOK's listing page and the real apply link are the same URL —
        # it's a job board that links straight to the employer's application,
        # not a native "Easy Apply" system.
        apply_url = item.get("url") or f"https://remoteok.com/l/{item.get('id', '')}"
        posted_iso, posted_epoch = date_utils.from_iso(item.get("date"))

        jobs.append({
            "source": "RemoteOK",
            "company": item.get("company", "Unknown"),
            "position": item.get("position", "Unknown"),
            "link": apply_url,
            "source_link": apply_url,
            "apply_link": apply_url,
            "easy_apply": False,
            "location": location,
            "remote_type": _guess_remote_type(location) if location else "remote",
            "salary": salary,
            "posted_date": posted_iso,
            "posted_epoch": posted_epoch,
            "tags": item.get("tags", []),
        })
    return jobs
