"""
Job Aggregator — local web app.

Run this with start.command (double-click) or `python3 app.py`, then open
http://127.0.0.1:5050 in your browser. No terminal typing required after
the first double-click.
"""
import hmac
import os
from functools import wraps

from flask import Flask, render_template, request, jsonify
from connectors.registry import SOURCES
from connectors import resolver, date_utils
import database

app = Flask(__name__)
database.init_db()

# IM.01 — closed 4 September 2026.
#
# Two routes were reachable by anyone on the internet: /api/jobs/clear, which
# empties the job table, and /api/jobs/<id>/resolve, which spends the paid
# Serper quota. The service had no authentication of any kind and the
# repository was public, so the URLs were discoverable.
#
# Both now require ADMIN_API_KEY, sent as X-Admin-Key. The check fails closed:
# if the variable is unset the routes refuse every caller rather than falling
# open. Whole-service authentication is IM.02; this ticket only shuts the two
# routes that destroy data or cost money.
ADMIN_API_KEY = os.environ.get("ADMIN_API_KEY", "")


def require_admin_key(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        supplied = request.headers.get("X-Admin-Key", "")
        if not ADMIN_API_KEY or not supplied:
            return jsonify({"error": "Not authorised"}), 401
        # compare_digest so a wrong key cannot be guessed by timing the reply
        if not hmac.compare_digest(supplied, ADMIN_API_KEY):
            return jsonify({"error": "Not authorised"}), 401
        return view(*args, **kwargs)

    return wrapper


def matches_filters(job: dict, f: dict) -> bool:
    if f.get("keyword") and f["keyword"].lower() not in (job.get("position") or "").lower():
        return False
    if f.get("exclude_keyword") and f["exclude_keyword"].lower() in (job.get("position") or "").lower():
        return False
    # "worldwide" / blank / "any" all mean: don't filter by location at all
    location_filter = (f.get("location") or "").strip().lower()
    if location_filter and location_filter not in ("worldwide", "world wide", "any", "anywhere"):
        if location_filter not in (job.get("location") or "").lower():
            return False
    if f.get("remote_type") and job.get("remote_type") != f["remote_type"]:
        return False
    if f.get("posted_within_hours"):
        hrs = date_utils.hours_ago(job.get("posted_epoch"))
        # If we don't know the posting date, don't exclude it — better to
        # show an unknown-date job than silently hide it.
        if hrs is not None and hrs > float(f["posted_within_hours"]):
            return False
    if f.get("hide_easy_apply") and job.get("easy_apply"):
        return False
    return True


@app.route("/")
def index():
    return render_template("index.html", sources=list(SOURCES.keys()))


@app.route("/api/search", methods=["POST"])
def search():
    try:
        body = request.get_json(force=True) or {}

        selected_sources = body.get("sources") or list(SOURCES.keys())
        connector_filters = {
            "greenhouse_companies": body.get("greenhouse_companies", []),
            "lever_companies": body.get("lever_companies", []),
            "adzuna_app_id": body.get("adzuna_app_id", ""),
            "adzuna_app_key": body.get("adzuna_app_key", ""),
            "adzuna_countries": body.get("adzuna_countries", []),
            "keyword": body.get("keyword", ""),
            "location": body.get("location", ""),
        }

        all_jobs = []
        errors = []
        for name in selected_sources:
            fn = SOURCES.get(name)
            if not fn:
                continue
            try:
                jobs = fn(connector_filters)
                all_jobs.extend(jobs)
            except Exception as e:
                errors.append(f"{name}: {e}")

        filtered = [j for j in all_jobs if matches_filters(j, body)]
        added = database.save_jobs(filtered)

        return jsonify({
            "fetched": len(all_jobs),
            "matched": len(filtered),
            "new_saved": added,
            "errors": errors,
            "jobs": filtered,
        })
    except Exception as e:
        # Catch-all so the frontend always gets valid JSON back, even if
        # something unexpected breaks — never a raw 500 HTML error page.
        return jsonify({"fetched": 0, "matched": 0, "new_saved": 0, "errors": [str(e)], "jobs": []}), 200


@app.route("/api/jobs", methods=["GET"])
def list_jobs():
    status = request.args.get("status")
    return jsonify(database.get_jobs(status))


@app.route("/api/jobs/<int:job_id>/status", methods=["POST"])
def update_status(job_id):
    body = request.get_json(force=True) or {}
    new_status = body.get("status", "new")
    database.mark_action(job_id, new_status)
    return jsonify({"ok": True})


@app.route("/api/jobs/clear", methods=["POST"])
@require_admin_key
def clear_jobs():
    database.clear_all()
    return jsonify({"ok": True})


@app.route("/api/jobs/<int:job_id>/resolve", methods=["POST"])
@require_admin_key
def resolve_apply_link(job_id):
    """Use Google Custom Search to find the employer's own application
    page for a job — useful when a listing only offers a platform's native
    Easy Apply and you'd rather apply directly on the company's site."""
    job = database.get_job(job_id)
    if not job:
        return jsonify({"found": False, "error": "Job not found"}), 404

    result = resolver.find_apply_link(job["company"], job["position"])
    if result["found"]:
        database.update_apply_link(job_id, result["url"])
    return jsonify(result)


@app.route("/api/config", methods=["GET"])
def config():
    """Lets the frontend know whether the Google resolver is available,
    so it can hide/show the 'Find real apply link' button accordingly."""
    return jsonify({"resolver_configured": resolver.is_configured()})


if __name__ == "__main__":
    import os
    import webbrowser
    import threading

    port = int(os.environ.get("PORT", 5050))
    is_local = "PORT" not in os.environ  # Render sets PORT; local double-click doesn't

    if is_local:
        def open_browser():
            webbrowser.open(f"http://127.0.0.1:{port}")
        threading.Timer(1.2, open_browser).start()

    app.run(host="0.0.0.0", port=port, debug=False)
