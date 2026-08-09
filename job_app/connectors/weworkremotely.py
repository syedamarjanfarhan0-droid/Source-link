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
import re

FEEDS = {
    "all": "https://weworkremotely.com/remote-jobs.rss",
}


def fetch_jobs(filters: dict) -> list[dict]:
    feed_url = FEEDS["all"]
    try:
        parsed = feedparser.parse(feed_url)
    except Exception as e:
        print(f"[WeWorkRemotely] fetch failed: {e}")
        return []

    jobs = []
    for entry in parsed.entries:
        title = entry.get("title", "")
        # WWR titles are usually "Company: Position"
        if ":" in title:
            company, position = title.split(":", 1)
        else:
            company, position = "Unknown", title

        jobs.append({
            "source": "WeWorkRemotely",
            "company": company.strip(),
            "position": position.strip(),
            "link": entry.get("link"),
            "location": "Remote",
            "remote_type": "remote",
            "salary": None,
            "posted_date": entry.get("published"),
            "tags": [t.term for t in entry.get("tags", [])] if entry.get("tags") else [],
        })
    return jobs
