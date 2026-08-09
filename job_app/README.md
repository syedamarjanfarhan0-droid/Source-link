# Job Aggregator — Web App

A no-terminal-typing version of the job aggregator: double-click one file,
it opens in your browser, you search and filter jobs from a form, and
results get saved to a local database so they persist between sessions.

## Setup (one-time)

You need Python 3 installed on your Mac. Everything else installs itself
the first time you run it.

## Running it

**Mac:** double-click `start.command`. A small terminal window will flash
open (installing dependencies the first time), then your browser opens
automatically to the app.

If double-clicking gives a security warning the first time ("unidentified
developer"), right-click `start.command` → Open → Open, once. After that
it opens normally.

## Using it

1. Type a job title in **Keyword** (e.g. "backend engineer"), optionally
   set location, work type (remote/hybrid/onsite), or exclude a keyword.
2. To pull from specific companies on Greenhouse or Lever, add their
   board name/slug (found in their careers page URL) in those fields.
3. Click **Search jobs**. Results appear below and are saved automatically.
4. Click a job title to open the real application page.
5. Use **Applied** / **Dismiss** / **Reset** on each row to track status —
   this persists even after you close the app and reopen it later.
6. **View all saved** shows everything you've collected across searches.
   **Clear all data** wipes the saved list (can't be undone).

## Where your data lives

Everything is stored in `jobs.db`, a SQLite file created automatically in
this folder. It's excluded from git (`.gitignore`) so your personal search
history never gets pushed to GitHub.

## Connecting your own database or Dropbox later

All storage goes through four functions in `database.py`:
`save_jobs()`, `get_jobs()`, `mark_action()`, `clear_all()`. To swap SQLite
for your own database, or add a Dropbox sync (like your resume tool does),
you only need to change what's inside those four functions — nothing else
in the app needs to know the storage changed.

## Adding more job sources

Same as the command-line version: drop a `fetch_jobs(filters)` function
into `connectors/`, register it in `connectors/registry.py`, and it
automatically shows up as a checkbox in the web form.

## New: filters and the "find real apply link" feature

- **Posted within** — 24 hours / 3 days / 7 days / any time.
- **Location** — type a country/city, or type "worldwide" (or leave blank)
  to skip location filtering entirely.
- **Hide Easy Apply-only listings** — checkbox to exclude jobs where no
  external application link is available.
- **Find real apply link** button (per job row) — uses Google Custom
  Search to look up the employer's own careers page for that role,
  instead of relying on a platform's native application form.

### Setting up the "Find real apply link" feature

This uses [Serper.dev](https://serper.dev) — a simple Google Search API
with a free tier (2,500 searches, no credit card needed to start):

1. Go to https://serper.dev and sign up.
2. Copy your API key from the dashboard.
3. Set it as an environment variable wherever you run the app:
   - `SERPER_API_KEY`
   - **Locally:** `export SERPER_API_KEY=...` before running `start.command`,
     or add it to your shell profile.
   - **On Render:** dashboard → your service → Environment tab → Add
     Environment Variable → key `SERPER_API_KEY`, value = your key.

Without this set, the app still works fully — that one button will just
say the feature isn't configured instead of erroring.

(We initially tried Google Custom Search directly, but Google now blocks
new search engines from searching the whole web — only older accounts
retain that option. Serper doesn't have that restriction.)

## About LinkedIn

There's no public API for searching LinkedIn job listings, and scraping
their site directly breaks their Terms of Service and gets blocked
quickly. This app can't pull live LinkedIn listings. If you want LinkedIn
roles included, you'd need to add them manually, or look into LinkedIn's
official Talent Solutions partnership API (requires a business
relationship with LinkedIn).

