"""
RemoteOK connector.

RemoteOK exposes a public JSON feed at https://remoteok.com/api which is
explicitly meant for programmatic/RSS-style consumption, so this is safe
to poll (be a good citizen: cache results, don't hammer it).
"""
import requests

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

        jobs.append({
            "source": "RemoteOK",
            "company": item.get("company", "Unknown"),
            "position": item.get("position", "Unknown"),
            "link": item.get("url") or f"https://remoteok.com/l/{item.get('id', '')}",
            "location": location,
            "remote_type": _guess_remote_type(location) if location else "remote",
            "salary": salary,
            "posted_date": item.get("date"),
            "tags": item.get("tags", []),
        })
    return jobs
