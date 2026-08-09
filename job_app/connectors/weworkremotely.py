"""
We Work Remotely connector.

WWR publishes public RSS feeds per category (this is their sanctioned way
of syndicating listings), e.g.:
  https://weworkremotely.com/categories/remote-programming-jobs.rss
  https://weworkremotely.com/categories/remote-design-jobs.rss
  https://weworkremotely.com/categories/remote-customer-support-jobs.rss
  https://weworkremotely.com/categories/remote-sales-and-marketing-jobs.rss
  https://weworkremotely.com/remote-jobs.rss   (all categories combined)
"""
import feedparser
import requests
from . import date_utils

FEEDS = {
    "all": "https://weworkremotely.com/remote-jobs.rss",
}
HEADERS = {"User-Agent": "job-aggregator/1.0 (personal use)"}


def fetch_jobs(filters: dict) -> list[dict]:
    feed_url = FEEDS["all"]
    try:
        resp = requests.get(feed_url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        parsed = feedparser.parse(resp.content)
    except Exception as e:
        raise RuntimeError(f"WeWorkRemotely unavailable ({e})")

    jobs = []
    for entry in parsed.entries:
        title = entry.get("title", "")
        # WWR titles are usually "Company: Position"
        if ":" in title:
            company, position = title.split(":", 1)
        else:
            company, position = "Unknown", title

        link = entry.get("link")
        posted_iso, posted_epoch = date_utils.from_struct_time(entry.get("published_parsed"))

        jobs.append({
            "source": "WeWorkRemotely",
            "company": company.strip(),
            "position": position.strip(),
            "link": link,
            "source_link": link,
            "apply_link": link,   # WWR listing pages link straight to the employer's own application
            "easy_apply": False,
            "location": "Remote",
            "remote_type": "remote",
            "salary": None,
            "posted_date": posted_iso,
            "posted_epoch": posted_epoch,
            "tags": [t.term for t in entry.get("tags", [])] if entry.get("tags") else [],
        })
    return jobs
