from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional
from urllib.parse import urlparse

# You will implement this using your existing web_selenium.py logic next.
# For now we define the stable interface.

@dataclass
class ScrapeResult:
    url: str
    title: Optional[str]
    text: str
    links: List[str]


def is_valid_http_url(url: str) -> bool:
    try:
        u = urlparse(url)
        return u.scheme in ("http", "https") and bool(u.netloc)
    except Exception:
        return False


def scrape_url(url: str, *, browser: str = "chrome", timeout_s: int = 25) -> ScrapeResult:
    """
    Canonical scraper entrypoint. Implement with Selenium/Playwright etc.
    """
    raise NotImplementedError("scrape_url not implemented yet")
