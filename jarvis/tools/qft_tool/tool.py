"""Tools for features/qft-tool/ (React + Flask paper-reader app)."""
from pathlib import Path

QFT_DIR = Path(__file__).resolve().parents[3] / "features" / "qft-tool"


def qft_status(args: dict) -> str:
    parts = []
    for label, name in [("backend", ".pid_backend"), ("frontend", ".pid_frontend")]:
        p = QFT_DIR / name
        parts.append(f"{label}={p.read_text().strip() if p.exists() else 'no pid'}")
    return "; ".join(parts)


def qft_start(args: dict) -> str:
    return f"stub: would run start.sh in {QFT_DIR}"


def qft_stop(args: dict) -> str:
    return f"stub: would run stop.sh in {QFT_DIR}"


TOOLS = [
    {
        "name": "qft_status",
        "description": "Report whether qft-tool servers are running (reads .pid_backend / .pid_frontend).",
        "input_schema": {"type": "object", "properties": {}},
        "handler": qft_status,
    },
    {
        "name": "qft_start",
        "description": "Start qft-tool dev servers (frontend + backend).",
        "input_schema": {"type": "object", "properties": {}},
        "handler": qft_start,
    },
    {
        "name": "qft_stop",
        "description": "Stop qft-tool dev servers.",
        "input_schema": {"type": "object", "properties": {}},
        "handler": qft_stop,
    },
]
