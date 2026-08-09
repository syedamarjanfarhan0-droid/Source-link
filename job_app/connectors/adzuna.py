"""
Adzuna connector.

Adzuna aggregates listings from many boards across ~20 countries and has
a genuinely useful free tier: 1,000 API calls/month, no credit card.
Unlike the other connectors here, Adzuna supports real server-side
keyword search — so a search for "SEO" actually queries for SEO roles
instead of fetching everything and filtering afterward.

Setup:
  1. Register free at https://developer.adzuna.com/
  2. Copy your app_id and app_key from the dashboard.
  3. Pass them per-search via filters["adzuna_app_id"] / filters["adzuna_app_key"]
     (the web app has fields for this), or hardcode below for personal use.

Supported country codes: us, gb, at, au, br, ca, de, fr, in, it, mx, nl,
nz, pl, ru, sg, za, es, se, ch

To conserve your free monthly quota, this only queries the country/countries
you specify (filters["adzuna_countries"]) — it does NOT loop over all ~20
countries automatically. Default: US only if none specified.
"""
import requests
from . import date_utils

HEADERS = {"User-Agent": "job-aggregator/1.0 (personal use)"}

# Optionally hardcode these for personal use instead of passing per-search
DEFAULT_APP_ID = ""
DEFAULT_APP_KEY = ""


def _guess_remote_type(text: str) -> str:
    text = (text or "").lower()
    if "hybrid" in text:
        return "hybrid"
    if "remote" in text:
        return "remote"
    return "onsite"


def fetch_jobs(filters: dict) -> list[dict]:
    app_id = filters.get("adzuna_app_id") or DEFAULT_APP_ID
    app_key = filters.get("adzuna_app_key") or DEFAULT_APP_KEY
    if not app_id or not app_key:
        # Not configured — return quietly rather than erroring, since Adzuna
        # is opt-in (needs a free account) unlike the no-key sources.
        return []

    countries = filters.get("adzuna_countries") or ["us"]
    keyword = filters.get("keyword") or ""
    location = filters.get("location") or ""
    if location.strip().lower() in ("worldwide", "world wide", "any", "anywhere"):
        location = ""

    jobs = []
    for country in countries:
        url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"
        params = {
            "app_id": app_id,
            "app_key": app_key,
            "results_per_page": 50,
            "content-type": "application/json",
        }
        if keyword:
            params["what"] = keyword
        if location:
            params["where"] = location

        try:
            resp = requests.get(url, headers=HEADERS, params=params, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            raise RuntimeError(f"Adzuna ({country}) unavailable ({e})")

        for item in data.get("results", []):
            salary = None
            if item.get("salary_min") and item.get("salary_max"):
                salary = f"${int(item['salary_min']):,} - ${int(item['salary_max']):,}"

            loc_name = (item.get("location") or {}).get("display_name", "")
            link = item.get("redirect_url")
            posted_iso, posted_epoch = date_utils.from_iso(item.get("created"))

            jobs.append({
                "source": f"Adzuna ({country.upper()})",
                "company": (item.get("company") or {}).get("display_name", "Unknown"),
                "position": item.get("title", "Unknown"),
                "link": link,
                "source_link": link,
                "apply_link": link,
                "easy_apply": False,
                "location": loc_name,
                "remote_type": _guess_remote_type(loc_name + " " + (item.get("description") or "")),
                "salary": salary,
                "posted_date": posted_iso,
                "posted_epoch": posted_epoch,
                "tags": [(item.get("category") or {}).get("label", "")],
            })
    return jobs
