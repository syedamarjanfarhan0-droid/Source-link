"""
Job Aggregator — local web app.

Run this with start.command (double-click) or `python3 app.py`, then open
http://127.0.0.1:5050 in your browser. No terminal typing required after
the first double-click.
"""
from flask import Flask, render_template, request, jsonify
from connectors.registry import SOURCES
import database

app = Flask(__name__)
database.init_db()


def matches_filters(job: dict, f: dict) -> bool:
    if f.get("keyword") and f["keyword"].lower() not in (job.get("position") or "").lower():
        return False
    if f.get("exclude_keyword") and f["exclude_keyword"].lower() in (job.get("position") or "").lower():
        return False
    if f.get("location") and f["location"].lower() not in (job.get("location") or "").lower():
        return False
    if f.get("remote_type") and job.get("remote_type") != f["remote_type"]:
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
def clear_jobs():
    database.clear_all()
    return jsonify({"ok": True})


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
