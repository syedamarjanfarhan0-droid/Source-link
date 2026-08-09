"""
Resolves a job's real application page using Serper.dev (a Google Search
API wrapper), for cases where a job board only gives you a native
"Easy Apply" form and you want the employer's own career-site listing
instead.

Setup (much simpler than Google Custom Search — no separate search engine
to configure, no "entire web" restriction):
  1. Go to https://serper.dev and sign up (free tier: 2,500 searches,
     no credit card required to start).
  2. Copy your API key from the dashboard.
  3. Set it as an environment variable wherever you run this app:
     SERPER_API_KEY=your_key_here
     - Locally: export SERPER_API_KEY=... before running start.command
     - On Render: dashboard -> your service -> Environment tab
"""
import os
import requests

SEARCH_URL = "https://google.serper.dev/search"


def is_configured() -> bool:
    return bool(os.environ.get("SERPER_API_KEY"))


def find_apply_link(company: str, position: str) -> dict:
    """
    Returns {"found": bool, "url": str|None, "title": str|None, "error": str|None}
    Tries a targeted query first (company careers page), falls back to a
    broader query if nothing comes back.
    """
    api_key = os.environ.get("SERPER_API_KEY")
    if not api_key:
        return {"found": False, "url": None, "title": None,
                "error": "Serper isn't configured (missing SERPER_API_KEY)."}

    queries = [
        f'{company} careers "{position}"',
        f'{company} "{position}" apply',
    ]

    for query in queries:
        try:
            resp = requests.post(
                SEARCH_URL,
                headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
                json={"q": query, "num": 5},
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            return {"found": False, "url": None, "title": None, "error": f"Search failed: {e}"}

        results = data.get("organic", [])
        if results:
            top = results[0]
            return {"found": True, "url": top.get("link"), "title": top.get("title"), "error": None}

    return {"found": False, "url": None, "title": None, "error": "No matching career page found."}
