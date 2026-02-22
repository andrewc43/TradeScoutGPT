from __future__ import annotations

import json
from typing import Any, Dict, Tuple

from autogpt.commands.brave_search import brave_search
from autogpt.commands.web_selenium import browse_website
from autogpt.commands.tradescout_hunt import tradescout_hunt

def get_command(response: str) -> Tuple[str, Dict[str, Any]]:
    """
    Extract command name + arguments from an LLM response.

    Supports multiple schemas:
      - {"command": "...", "arguments": {...}}
      - {"name": "...", "args": {...}}
      - Raw text that includes "COMMAND = {...}" somewhere inside
    """
    if not response:
        return "", {}

    # Try to locate an inline dict payload like: COMMAND = {...}
    text = response.strip()
    payload = None

    # Common case in this fork: "COMMAND = {...}"
    if "COMMAND" in text and "{" in text and "}" in text:
        start = text.find("{")
        end = text.rfind("}")
        if 0 <= start < end:
            payload = text[start : end + 1]
    else:
        payload = text

    try:
        data = json.loads(payload)
    except Exception:
        # If it's not JSON, fail gracefully
        return "ERROR: could not parse command", {}

    # 1) Canonical format in this fork:
    # {"command": {"name": "...", "args": {...}}, "thoughts": {...}}
    if isinstance(data, dict) and "command" in data and isinstance(data["command"], dict):
        cmd = data["command"]
        name = cmd.get("name") or ""
        args = cmd.get("args") or {}
        return str(name), (args if isinstance(args, dict) else {})

    # 2) Alternate flat formats
    if isinstance(data, dict) and "command" in data and isinstance(data["command"], str):
        name = data.get("command") or ""
        args = data.get("arguments") or {}
        return str(name), (args if isinstance(args, dict) else {})

    if isinstance(data, dict) and "name" in data:
        name = data.get("name") or ""
        args = data.get("args") or {}
        return str(name), (args if isinstance(args, dict) else {})

    return "ERROR: unrecognized command schema", {}

def execute_command(command_name: str, arguments: Dict[str, Any], **kwargs) -> Any:
    # kwargs may include user_input or other fields depending on agent loop; ignore safely
    """
    Executes allowed commands. Keep this module free of Agent/AgentManager imports.
    """
    if command_name in ("google", "brave_search"):
        # existing code path expects {"input": "..."}
        query = arguments.get("input") or arguments.get("query") or ""
        return brave_search(query)

    if command_name == "browse_website":
        url = arguments.get("url", "")
        return browse_website(url, arguments.get("question", ""))

    if command_name == "tradescout_hunt":
        focus = arguments.get("focus", arguments.get("input", ""))
        return tradescout_hunt(
            focus=focus,
            max_queries=int(arguments.get("max_queries", 4)),
            results_per_query=int(arguments.get("results_per_query", 5)),
            scrape_top_k=int(arguments.get("scrape_top_k", 5)),
        )

    return f"Error: Unknown command '{command_name}'"
