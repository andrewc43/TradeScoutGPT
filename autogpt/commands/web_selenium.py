"""Selenium web scraping module (command wrapper)."""

from pathlib import Path
from typing import List

import autogpt.processing.text as summary
from selenium.webdriver.remote.webdriver import WebDriver

from autogpt.webtools.scrape import scrape_url, close_browser


FILE_DIR = Path(__file__).parent.parent


def browse_website(url: str, question: str) -> str:
    """Browse a website and return an answer + a few links."""
    driver: WebDriver | None = None
    try:
        res = scrape_url(url, keep_driver=True, max_links=5)
        driver = res.driver

        # Optional overlay (don’t hard fail)
        try:
            add_header(driver)
        except Exception:
            pass

        summary_text = summary.summarize_text(url, res.text, question, driver)
        links: List[str] = res.links or []

        return f"Answer gathered from website: {summary_text}\n\nLinks: {links}"
    finally:
        if driver is not None:
            close_browser(driver)


def add_header(driver: WebDriver) -> None:
    """Add a header overlay to the website."""
    driver.execute_script(open(f"{FILE_DIR}/js/overlay.js", "r").read())
