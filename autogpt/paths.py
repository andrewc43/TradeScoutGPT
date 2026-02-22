from __future__ import annotations

from pathlib import Path

# Base directory: .../autogpt/
AUTOGPT_DIR = Path(__file__).resolve().parent

# Default workspace name (keep default to avoid breaking assumptions)
WORKSPACE_NAME = "auto_gpt_workspace"

WORKSPACE_DIR = AUTOGPT_DIR / WORKSPACE_NAME


def ensure_workspace() -> Path:
    WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
    return WORKSPACE_DIR
