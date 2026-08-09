# Job Aggregator — Web App

A no-terminal-typing version of the job aggregator: open it as a live web
link (via Render) or double-click one file to run it locally. Search and
filter jobs from a form, results get saved to a database with Applied/
Dismiss tracking.

## What's included out of the box

| Source | How it works | Notes |
|---|---|---|
| **RemoteOK** | Public JSON API | No setup needed |
| **We Work Remotely** | Public RSS feed | No setup needed |
| **Arbeitnow** | Public JSON API | No setup needed — EU/remote tech + non-tech roles |
| **Jobicy** | Public JSON API | No setup needed — remote roles across many industries |
| **Adzuna** | Free-tier API (needs a key) | Real server-side keyword + country search across ~20 countries — best source for specific titles like "SEO Specialist" |
| **Greenhouse** | Public per-company JSON API | You provide company board tokens |
| **Lever** | Public per-company JSON API | You provide company slugs |

### Getting an Adzuna key (recommended for specific job titles)

Adzuna is the one source here that actually searches by keyword server-side
instead of fetching everything and filtering afterward — worth it if
you're hunting for specific titles like "SEO."

1. Register free at https://developer.adzuna.com/ (1,000 calls/month free).
2. Copy your `app_id` and `app_key`.
3. Paste them into the "Adzuna App ID" / "Adzuna App Key" fields in the
   app, and list which countries to search (e.g. `us, gb, de`) —
   comma-separated. It only queries the countries you list, to conserve
   your free quota.

## Option A — Deploy to Render (a live link)

1. Go to **render.com** → New → Web Service.
2. Connect your GitHub account and pick the **Source-link** repo.
3. Set **Root Directory** to `job_app`.
4. Confirm:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. Click **Create Web Service**. After the first deploy, Render gives you
   a URL like `https://your-app-name.onrender.com` — open that and it's live.

**Important limitation:** Render's free tier has a temporary filesystem —
the SQLite database (`jobs.db`) resets whenever the service restarts or
redeploys (free instances also sleep after inactivity and wipe on wake).
For long-term persistence you'd want Render's paid persistent disk, or an
external database — say the word and I'll wire that up.

## Option B — Run locally (Mac)

Double-click `start.command`. A small terminal window will flash open
(installing dependencies the first time), then your browser opens
automatically to the app.

If double-clicking gives a security warning the first time ("unidentified
developer"), right-click `start.command` → Open → Open, once. After that
it opens normally.

## Using it

1. Type a job title in **Keyword** (e.g. "SEO specialist"), optionally
   set location ("worldwide" or a country/city), work type
   (remote/hybrid/onsite), posted-within window, or exclude a keyword.
2. To pull from specific companies on Greenhouse or Lever, add their
   board name/slug (found in their careers page URL) in those fields.
3. Click **Search jobs**. Results appear below and are saved automatically.
4. Click a job title to open the real application page.
5. Use **Applied** / **Dismiss** / **Reset** on each row to track status —
   this persists even after you close the app and reopen it later
   (unless you're on Render's free tier — see limitation above).
6. **View all saved** shows everything you've collected across searches.
   **Clear all data** wipes the saved list (can't be undone).

## Filters and the "find real apply link" feature

- **Posted within** — 24 hours / 3 days / 7 days / any time.
- **Location** — type a country/city, or type "worldwide" (or leave blank)
  to skip location filtering entirely.
- **Hide Easy Apply-only listings** — checkbox to exclude jobs where no
  external application link is available.
- **Find real apply link** button (per job row) — uses Serper.dev to look
  up the employer's own careers page for that role, instead of relying on
  a platform's native application form.

### Setting up "Find real apply link"

Uses [Serper.dev](https://serper.dev) — a simple Google Search API with a
free tier (2,500 searches, no credit card needed to start):

1. Go to https://serper.dev and sign up.
2. Copy your API key from the dashboard.
3. Set it as an environment variable wherever you run the app:
   - `SERPER_API_KEY`
   - **Locally:** `export SERPER_API_KEY=...` before running `start.command`.
   - **On Render:** dashboard → your service → Environment tab → Add
     Environment Variable → key `SERPER_API_KEY`, value = your key.

Without this set, the app still works fully — that one button will just
say the feature isn't configured instead of erroring.

(We initially tried Google Custom Search directly, but Google now blocks
new search engines from searching the whole web — only older accounts
retain that option. Serper doesn't have that restriction.)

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

Drop a `fetch_jobs(filters)` function into `connectors/`, register it in
`connectors/registry.py`, and it automatically shows up as a checkbox in
the web form.

## About LinkedIn

There's no public API for searching LinkedIn job listings, and scraping
their site directly breaks their Terms of Service and gets blocked
quickly. This app can't pull live LinkedIn listings. If you want LinkedIn
roles included, you'd need to add them manually, or look into LinkedIn's
official Talent Solutions partnership API (requires a business
relationship with LinkedIn).
