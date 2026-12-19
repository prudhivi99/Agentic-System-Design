"""
mcp_config.py: reads mcp_servers.json and fills in ${VAR} placeholders.

Why placeholders: the JSON file is committed to git, so it must not hold secrets. It says
"${GITHUB_TOKEN}", and the real token comes from capstone_project/.env at run time.

${CWD} is special: it becomes the folder you started my_claude in (the project you're working
on). The shell doesn't set a CWD variable, so without this it would become "" and the
filesystem server would get no folder.
"""

import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv

from my_claude.observability.logger import get_logger

# .env lives in capstone_project/, two levels above this file
load_dotenv(Path(__file__).parent.parent.parent / ".env")
logger = get_logger(__name__)

_CONFIG_PATH = Path(__file__).parent.parent / "mcp_servers.json"


def _resolve(match: re.Match) -> str:
    name = match.group(1)
    if name == "CWD":
        return str(Path.cwd())
    value = os.getenv(name, "")
    if not value:
        logger.warning(f"MCP config: ${{{name}}} is not set in .env (the server may not work)")
    return value


def load_mcp_configs() -> dict:
    """Return the mcp_servers dict from mcp_servers.json, with ${VAR} placeholders filled in."""
    raw = json.loads(_CONFIG_PATH.read_text())
    # Replace ${VAR} placeholders with real values
    resolved = re.sub(r"\$\{(\w+)\}", _resolve, json.dumps(raw))
    return json.loads(resolved).get("mcp_servers", {})
