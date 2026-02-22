import subprocess
from pathlib import Path
from autogpt.paths import WORKSPACE_DIR


WORKING_DIRECTORY = WORKSPACE_DIR


def run_shell(command: str) -> str:
    """Executes shell command in workspace."""
    if ";" in command or "&&" in command or "|" in command:
        return "Error: Multiple commands not allowed for safety."
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=WORKING_DIRECTORY,
            capture_output=True,
            text=True,
            timeout=60
        )
        output = result.stdout
        errors = result.stderr
        if errors:
            return f"STDOUT:\n{output}\n\nSTDERR:\n{errors}"
        return output
    except Exception as e:
        return f"Error executing shell command: {str(e)}"
