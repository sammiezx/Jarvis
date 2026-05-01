"""Tools for features/hawking-study/ (annotated Hawking 1975)."""
from pathlib import Path

STUDY_DIR = Path(__file__).resolve().parents[3] / "features" / "hawking-study"


def hawking_list_topics(args: dict) -> str:
    if not STUDY_DIR.exists():
        return f"hawking-study/ not found at {STUDY_DIR}"
    topics = sorted(p.name for p in STUDY_DIR.iterdir() if p.is_dir() and p.name[:1].isdigit())
    if not topics:
        return "no topics found"
    return "\n".join(f"- {t}" for t in topics)


TOOLS = [
    {
        "name": "hawking_list_topics",
        "description": "List the topic folders inside the Hawking 1975 study guide.",
        "input_schema": {"type": "object", "properties": {}},
        "handler": hawking_list_topics,
    },
]
