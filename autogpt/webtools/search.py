from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

import requests


BRAVE_ENDPOINT = "https://api.search.brave.com/res/v1/web/search"


def brave_search_results(query: str, num_results: int = 8, timeout_s: int = 20) -> List[Dict[str, Any]]:
    """
    Returns a list of dicts: [{title, url, snippet}, ...]
    This is the "clean" function you want other code to call.
    """
    query = (query or "").strip()
    if not query:
        return []

    token = os.getenv("BRAVE_SUBSCRIPTION_TOKEN")
    if not token:
        raise ValueError("BRAVE_SUBSCRIPTION_TOKEN not set in environment")

    headers = {
        "Accept": "application/json",
        "X-Subscription-Token": token,
    }
    params = {"q": query, "count": int(num_results)}

    r = requests.get(BRAVE_ENDPOINT, headers=headers, params=params, timeout=timeout_s)
    if r.status_code != 200:
        # Helpful on-server debugging
        raise RuntimeError(f"Brave API error {r.status_code}: {r.text[:500]}")

    data = r.json()
    out: List[Dict[str, Any]] = []
    for item in data.get("web", {}).get("results", []) or []:
        out.append(
            {
                "title": item.get("title"),
                "url": item.get("url"),
                "snippet": item.get("description") or item.get("snippet"),
            }
        )
    return out


def brave_search(query: str, num_results: int = 8) -> str:
    """
    Backwards-compatible wrapper that returns JSON string (your old command does this).
    Useful if existing AutoGPT command plumbing expects a string.
    """
    return json.dumps(brave_search_results(query, num_results=num_results), ensure_ascii=False, indent=4)
