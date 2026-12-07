"""
config.py: loads settings from config.yaml (next to this file) into a dict.

Why YAML and .env both? config.yaml holds settings that are safe to commit (model name,
index name). .env holds secrets (API keys, passwords) and is never committed.

Not run directly. Use it like:  from my_claude.config import config
"""

from pathlib import Path

import yaml


def load_config() -> dict:
    """Load settings from config.yaml in this package folder."""
    return yaml.safe_load((Path(__file__).parent / "config.yaml").read_text())


config = load_config()
