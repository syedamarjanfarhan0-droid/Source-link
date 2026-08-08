#!/usr/bin/env python3
"""
Job aggregator — pulls listings from multiple sources, applies filters,
and writes out CSV / JSON / an interactive HTML dashboard.

USAGE
-----
  python scraper.py                                   # all sources, no filters
  python scraper.py --sources remoteok weworkremotely
  python scraper.py --keyword "backend engineer"
  python scraper.py --keyword python --remote-type remote
  python scraper.py --greenhouse-companies stripe airbnb figma
  python scraper.py --lever-companies netflix

See `python scraper.py --help` for all options.
"""
import argparse
import csv
import json
import sys
from datetime import datetime
from pathlib import Path

from connectors.registry import SOURCES

OUTPUT_DIR = Path(__file__).parent / "output"


def parse_args():
    p = argparse.ArgumentParser(description="Aggregate job listings from multiple platforms.")
    p.add_argument("--sources", nargs="+", choices=list(SOURCES.keys()), default=list(SOURCES.keys()),
                    help="Which connectors to run (default: all)")
    p.add_argument("--keyword", type=str, default=None,
                    help="Keyword to match against position title (case-insensitive)")
    p.add_argument("--location", type=str, default=None,
                    help="Substring to match against location")
    p.add_argument("--remote-type", choices=["remote", "hybrid", "onsite"], default=None,
                    help="Filter to a specific work arrangement")
    p.add_argument("--exclude-keyword", type=str, default=None,
                    help="Exclude positions containing this keyword")
    p.add_argument("--greenhouse-companies", nargs="+", default=[],
                    help="Greenhouse board tokens to query, e.g. stripe airbnb")
    p.add_argument("--lever-companies", nargs="+", default=[],
                    help="Lever company slugs to query, e.g. netflix")
    return p.parse_args()


def matches_filters(job: dict, args) -> bool:
    if args.keyword and args.keyword.lower() not in job.get("position", "").lower():
        return False
    if args.exclude_keyword and args.exclude_keyword.lower() in job.get("position", "").lower():
        return False
    if args.location and args.location.lower() not in (job.get("location") or "").lower():
        return False
    if args.remote_type and job.get("remote_type") != args.remote_type:
        return False
    return True


def run():
    args = parse_args()
    filters = {
        "greenhouse_companies": args.greenhouse_companies,
        "lever_companies": args.lever_companies,
    }

    all_jobs = []
    for name in args.sources:
        fn = SOURCES[name]
        print(f"Fetching from {name}...")
        jobs = fn(filters)
        print(f"  -> {len(jobs)} jobs found")
        all_jobs.extend(jobs)

    filtered = [j for j in all_jobs if matches_filters(j, args)]
    print(f"\nTotal: {len(all_jobs)} jobs fetched, {len(filtered)} match filters")

    OUTPUT_DIR.mkdir(exist_ok=True)
    write_csv(filtered)
    write_json(filtered)
    write_html(filtered)

    print(f"\nDone. Open {OUTPUT_DIR / 'jobs.html'} in your browser.")


def write_csv(jobs):
    path = OUTPUT_DIR / "jobs.csv"
    fields = ["source", "company", "position", "link", "location", "remote_type", "salary", "posted_date"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(jobs)
    print(f"Wrote {path}")


def write_json(jobs):
    path = OUTPUT_DIR / "jobs.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(jobs, f, indent=2)
    print(f"Wrote {path}")


def write_html(jobs):
    """Self-contained HTML dashboard with the data embedded inline, so it
    opens directly in a browser with no server needed."""
    template_path = Path(__file__).parent / "dashboard_template.html"
    template = template_path.read_text(encoding="utf-8")

    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    html = template.replace("__JOBS_JSON__", json.dumps(jobs))
    html = html.replace("__GENERATED_AT__", generated_at)
    html = html.replace("__JOB_COUNT__", str(len(jobs)))

    path = OUTPUT_DIR / "jobs.html"
    path.write_text(html, encoding="utf-8")
    print(f"Wrote {path}")


if __name__ == "__main__":
    sys.exit(run())
