# Job Aggregator — Web App

A no-terminal-typing version of the job aggregator: double-click one file,
it opens in your browser, you search and filter jobs from a form, and
results get saved to a local database so they persist between sessions.

## Option A — Deploy to Render (a live link, like your ATS)

1. Go to **render.com** → New → Web Service.
2. Connect your GitHub account and pick the **Source-link** repo.
3. Set **Root Directory** to `job_app`.
4. Render should auto-detect the settings from this folder, but confirm:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. Click **Create Web Service**. After the first deploy (a couple of
   minutes), Render gives you a URL like
   `https://your-app-name.onrender.com` — open that and it's live.

**Important limitation:** Render's free tier has a temporary filesystem —
the SQLite database (`jobs.db`) resets whenever the service restarts or
redeploys (free instances also sleep after inactivity and wipe on wake).
Your saved jobs won't survive long-term on the free tier. For that you'd
want either Render's paid persistent disk, or swap `database.py` to use
an external database (Render's free Postgres tier works well) — say the
word and I'll wire that up.

## Option B — Run locally (Mac)

Double-click `start.command`. A small terminal window will flash open
(installing dependencies the first time), then your browser opens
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

## Notes

- This runs entirely on your own machine — nothing is sent to any server
  except the job-board APIs themselves.
- LinkedIn/Indeed/Glassdoor aren't included as connectors — see the main
  project README for why.
