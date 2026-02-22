from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional

from autogpt.webtools.search import brave_search_results
from autogpt.webtools.scrape import scrape_url
from tradescout.storage.db import init_db, upsert_opportunity

EVENT_KEYWORDS = [
    "listing", "listed", "airdrop", "mainnet", "testnet",
    "partnership", "acquires", "merger",
    "exploit", "hack", "breach",
    "token unlock", "unlock", "burn",
    "governance", "proposal", "vote",
    "sec", "etf", "approval",
]

# very lightweight sentiment (fast, deterministic)
POS_WORDS = {"surge", "soars", "bullish", "breakout", "record", "rally", "pumps"}
NEG_WORDS = {"crash", "dump", "bearish", "hack", "exploit", "lawsuit", "breach"}


def _simple_sentiment(text: str) -> int:
    t = text.lower()
    score = 0
    for w in POS_WORDS:
        if w in t:
            score += 1
    for w in NEG_WORDS:
        if w in t:
            score -= 1
    return score


def _keyword_flags(text: str) -> List[str]:
    t = text.lower()
    return [k for k in EVENT_KEYWORDS if k in t]


def tradescout_hunt(
    focus: str,
    max_queries: int = 4,
    results_per_query: int = 5,
    scrape_top_k: int = 5,
) -> str:
    """
    High-level hunting command:
    - generates a few search queries around `focus`
    - searches Brave
    - scrapes top URLs
    - returns ranked candidates as JSON string
    """
    focus = (focus or "").strip()
    if not focus:
        focus = "crypto high volatility catalysts"

    queries = [
        f"{focus} listing",
        f"{focus} airdrop",
        f"{focus} exploit hack",
        f"{focus} partnership",
        f"{focus} mainnet launch",
        f"{focus} token unlock",
    ][: max(1, int(max_queries))]

    candidates: List[Dict[str, Any]] = []

    # 1) search
    for q in queries:
        try:
            for r in brave_search_results(q, num_results=int(results_per_query)):
                candidates.append({"query": q, **r})
        except Exception as e:
            candidates.append({"query": q, "error": str(e)})

    # Deduplicate by url
    seen = set()
    deduped = []
    for c in candidates:
        u = c.get("url")
        if not u or u in seen:
            continue
        seen.add(u)
        deduped.append(c)

    # 2) scrape top k
    results: List[Dict[str, Any]] = []
    for c in deduped[: int(scrape_top_k)]:
        url = c["url"]
        try:
            scraped = scrape_url(url, keep_driver=False, max_links=5)
            text = scraped.text or ""
            snippet = (text[:1200] + "…") if len(text) > 1200 else text

            flags = _keyword_flags(text + " " + (c.get("snippet") or ""))
            sent = _simple_sentiment((c.get("title") or "") + " " + (c.get("snippet") or "") + " " + snippet)

            score = 0
            score += 2 * len(flags)
            score += sent

            results.append(
                {
                    "score": score,
                    "flags": flags,
                    "sentiment_hint": sent,
                    "query": c.get("query"),
                    "title": c.get("title"),
                    "url": url,
                    "snippet": c.get("snippet"),
                    "page_title": scraped.title,
                    "sample_text": snippet,
                    "links": scraped.links,
                }
            )
        except Exception as e:
            results.append(
                {
                    "score": -999,
                    "query": c.get("query"),
                    "title": c.get("title"),
                    "url": url,
                    "error": str(e),
                }
            )

    results.sort(key=lambda x: x.get("score", -999), reverse=True)
    # Rank best-first
    results.sort(key=lambda x: x.get("score", -999), reverse=True)

    # Persist results (don’t break hunt if DB fails)
    try:
        from tradescout.storage.db import init_db, upsert_opportunity
        init_db()
        for r in results:
            if isinstance(r, dict) and r.get("url") and "error" not in r:
                upsert_opportunity(r)
    except Exception as e:
        # Optional: surface DB problems to the agent without failing the command
        results.append({"db_warning": str(e)})

    return json.dumps(results, ensure_ascii=False, indent=2)
