from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple
import concurrent.futures
import logging

from bs4 import BeautifulSoup

from selenium import webdriver
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager

from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.safari.options import Options as SafariOptions

from autogpt.config import Config


CFG = Config()


@dataclass
class ScrapeResult:
    url: str
    title: Optional[str]
    text: str
    links: List[str]
    driver: Optional[WebDriver] = None  # returned only when keep_driver=True


def close_browser(driver: WebDriver) -> None:
    """Quit browser without hanging forever."""
    def _quit():
        try:
            driver.quit()
        except Exception:
            pass

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
        fut = ex.submit(_quit)
        try:
            fut.result(timeout=3)
        except Exception:
            pass


def _build_driver() -> WebDriver:
    logging.getLogger("selenium").setLevel(logging.CRITICAL)

    options_available = {
        "chrome": ChromeOptions,
        "safari": SafariOptions,
        "firefox": FirefoxOptions,
    }
    browser = getattr(CFG, "selenium_web_browser", "chrome")
    options = options_available.get(browser, ChromeOptions)()

    # Default to headless chrome for servers
    if browser == "chrome":
        options.headless = True
        options.binary_location = "/usr/bin/google-chrome"
        options.add_argument("--headless=new")
        options.add_argument("--disable-features=VizDisplayCompositor")
        try:
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--window-size=1920,1080")
        except Exception:
            pass

        from selenium.webdriver.chrome.service import Service
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.set_page_load_timeout(20)
        driver.set_script_timeout(20)
        return driver

    if browser == "firefox":
        driver = webdriver.Firefox(
            executable_path=GeckoDriverManager().install(),
            options=options,
        )
        driver.set_page_load_timeout(20)
        return driver

    if browser == "safari":
        return webdriver.Safari(options=options)

    # Fallback
    from selenium.webdriver.chrome.service import Service
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    return driver


def _extract_text_and_links(driver: WebDriver) -> Tuple[str, List[str]]:
    page_source = driver.execute_script("return document.body.outerHTML;")
    soup = BeautifulSoup(page_source, "lxml")

    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator="\n", strip=True)

    hyperlinks = [(a.get_text(strip=True), a.get("href")) for a in soup.find_all("a", href=True)]
    links = [f"{t} ({u})" for (t, u) in hyperlinks if u]

    return text, links


def scrape_url(
    url: str,
    *,
    keep_driver: bool = False,
    max_links: int = 5,
) -> ScrapeResult:
    """
    Canonical scraper entrypoint. Returns structured data.
    If keep_driver=False (default), it closes the browser before returning.
    """
    driver: Optional[WebDriver] = None
    try:
        driver = _build_driver()
        driver.get(url)
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))

        text, links = _extract_text_and_links(driver)
        title = None
        try:
            title = driver.title
        except Exception:
            pass

        links = links[:max_links] if max_links is not None else links

        res = ScrapeResult(
            url=url,
            title=title,
            text=text,
            links=links,
            driver=(driver if keep_driver else None),
        )

        if not keep_driver and driver is not None:
            close_browser(driver)

        return res
    except Exception:
        if not keep_driver and driver is not None:
            close_browser(driver)
        raise
