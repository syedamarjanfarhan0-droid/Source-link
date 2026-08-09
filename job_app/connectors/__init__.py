"""
Job connector package.

Every connector is a function that takes a `filters` dict and returns a list
of job dicts with this common shape:

{
    "source":       "RemoteOK",              # which platform it came from
    "company":      "Acme Inc",
    "position":     "Senior Backend Engineer",
    "link":         "https://actual-application-link...",
    "location":     "Remote (US)",
    "remote_type":  "remote" | "hybrid" | "onsite" | "unknown",
    "salary":       "$120k - $150k" | None,
    "posted_date":  "2026-08-01" | None,
}

To add a new platform:
1. Create connectors/yourplatform.py with a function fetch_jobs(filters) -> list[dict]
   that returns dicts in the shape above.
2. Register it in connectors/registry.py (SOURCES dict).
That's it — scraper.py and the HTML viewer don't need any changes.
"""
