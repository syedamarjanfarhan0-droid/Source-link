# Job Aggregator

Pulls job listings from multiple platforms, filters them, and helps you
track which ones you've applied to.

There are two ways to use this project:

- **`job_app/`** — a local web app. Double-click one file, it opens in
  your browser, search with a form, results are saved to a database with
  Applied/Dismiss tracking. No command-line typing required. **Start here
  if you're not comfortable with a terminal.**
- **Root folder (this one)** — the original command-line version. Runs
  from a terminal with flags like `--keyword` and `--remote-type`, outputs
  an HTML dashboard, CSV, and JSON. Good for scripting or one-off searches.

Both share the same connector code, so any job source added to one works
in the other too.

## What's included out of the box

| Source | How it works | Notes |
|---|---|---|
| **RemoteOK** | Public JSON API | No setup needed |
| **We Work Remotely** | Public RSS feed | No setup needed |
| **Greenhouse** | Public per-company JSON API | You provide company board tokens |
| **Lever** | Public per-company JSON API | You provide company slugs |

Greenhouse and Lever host job boards for thousands of companies (Stripe,
Airbnb, Figma, Netflix, Coinbase, etc.) — this lets you pull directly from
a specific company's listings without touching a platform that blocks
scraping.

## A note on LinkedIn / Indeed / Glassdoor

These platforms explicitly prohibit scraping in their Terms of Service and
run active anti-bot detection — LinkedIn in particular has sued scrapers
and aggressively bans accounts/IPs. I didn't build connectors for them.
If you need listings from there, your safest options are:
- **Indeed Publisher Program** (requires approval, has usage terms)
- **Google for Jobs** structured data (many company career pages expose
  it — I can add a connector for pages that use it)
- Manually exporting saved searches

Tell me which specific boards you want next and I'll check whether each
has a public/official way in before building a connector for it.

## Setup

```bash
cd job_scraper
pip install -r requirements.txt
```

## Usage

```bash
# Run everything, no filters
python scraper.py

# Only specific sources
python scraper.py --sources remoteok weworkremotely

# Filter by keyword + remote type
python scraper.py --keyword "backend engineer" --remote-type remote

# Pull specific companies from Greenhouse / Lever
python scraper.py --greenhouse-companies stripe airbnb figma
python scraper.py --lever-companies netflix

# Exclude senior roles, search a location
python scraper.py --keyword engineer --exclude-keyword senior --location "New York"
```

All filter flags: `python scraper.py --help`

## Output

Everything lands in `output/`:
- `jobs.html` — interactive dashboard (search box, dropdown filters, sortable columns, click a row to open the real application link)
- `jobs.csv` — spreadsheet-friendly
- `jobs.json` — raw data for further processing

## Adding a new platform later

1. Create `connectors/yourboard.py` with a function:
   ```python
   def fetch_jobs(filters: dict) -> list[dict]:
       # return list of dicts: source, company, position, link,
       # location, remote_type, salary, posted_date
   ```
2. Register it in `connectors/registry.py`.
3. Done — the CLI, filtering, CSV/JSON, and dashboard all pick it up
   automatically.

## Testing

This sandbox can't reach job-site domains, so the live scraping wasn't
verified end-to-end here — only syntax/import-checked. Run it locally and
let me know if any connector errors out; job-board APIs occasionally
change their response shape.
