"""
Command-layer wrapper for Brave search.
Keeps AutoGPT command surface stable, while implementation lives in autogpt.webtools.
"""
from autogpt.webtools.search import brave_search, brave_search_results

__all__ = ["brave_search", "brave_search_results"]
