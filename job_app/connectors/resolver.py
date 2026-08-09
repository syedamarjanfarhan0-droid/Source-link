"""
Resolves a job's real application page using Google Custom Search, for
cases where a job board only gives you a native "Easy Apply" form and you
want the employer's own career-site listing instead.

Requires a (free-tier available) Google Custom Search setup:
  1. Create a Programmable Search Engine at https://programmablesearchengine.google.com/
     - Set it to search the entire web.
     - Copy its Search engine ID (this is GOOGLE_CSE_ID).
  2. Get an API key at https://console.cloud.google.com/apis/credentials
     - Enable the "Custom Search API" for your project.
     - Copy the key (this is GOOGLE_CSE_API_KEY).
  3. Set both as environment variables wherever you run this app
     (locally: export GOOGLE_CSE_API_KEY=... ; on Render: Environment tab).

Free tier: 100 queries/day at no cost, then paid per 1,000 queries beyond
that — fine for occasional manual "find the real link" clicks, not for
resolving hundreds of jobs automatically on every search.
"""
import os
import requests

SEARCH_URL = "https://www.googleapis.com/customsearch/v1"


def is_configured() -> bool:
    return bool(os.environ.get("GOOGLE_CSE_API_KEY") and os.environ.get("GOOGLE_CSE_ID"))


def find_apply_link(company: str, position: str) -> dict:
    """
    Returns {"found": bool, "url": str|None, "title": str|None, "error": str|None}
    Tries a targeted query first (company careers page), falls back to a
    broader query if nothing comes back.
    """
    api_key = os.environ.get("GOOGLE_CSE_API_KEY")
    cse_id = os.environ.get("GOOGLE_CSE_ID")
    if not api_key or not cse_id:
        return {"found": False, "url": None, "title": None,
                "error": "Google Custom Search isn't configured (missing GOOGLE_CSE_API_KEY / GOOGLE_CSE_ID)."}

    queries = [
        f'{company} careers "{position}"',
        f'{company} "{position}" apply',
    ]

    for query in queries:
        try:
            resp = requests.get(SEARCH_URL, params={
                "key": api_key,
                "cx": cse_id,
                "q": query,
                "num": 3,
            }, timeout=10)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            return {"found": False, "url": None, "title": None, "error": f"Search failed: {e}"}

        items = data.get("items", [])
        if items:
            top = items[0]
            return {"found": True, "url": top.get("link"), "title": top.get("title"), "error": None}

    return {"found": False, "url": None, "title": None, "error": "No matching career page found."}
