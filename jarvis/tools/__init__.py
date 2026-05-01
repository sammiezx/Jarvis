"""Tool registry. Each subdirectory under tools/ that exposes a TOOLS list
gets auto-registered. Drop a new folder, define TOOLS, done.
"""
import importlib
from pathlib import Path

REGISTRY: dict[str, dict] = {}


def _load():
    pkg_dir = Path(__file__).resolve().parent
    for entry in pkg_dir.iterdir():
        if not entry.is_dir():
            continue
        if entry.name.startswith(("_", ".")):
            continue
        if not (entry / "__init__.py").exists():
            continue
        mod = importlib.import_module(f"tools.{entry.name}")
        for t in getattr(mod, "TOOLS", []):
            REGISTRY[t["name"]] = t


_load()


def tool_schemas() -> list[dict]:
    """Tool definitions in OpenAI / Groq format (chat.completions tools=[...])."""
    return [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t["description"],
                "parameters": t["input_schema"],
            },
        }
        for t in REGISTRY.values()
    ]
