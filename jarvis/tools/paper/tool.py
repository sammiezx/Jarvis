"""Tools for features/paper-builder/ (the LaTeX paper)."""
import subprocess
import sys
from pathlib import Path

PAPER_DIR = Path(__file__).resolve().parents[3] / "features" / "paper-builder"


def paper_build(args: dict) -> str:
    """Compile paper.tex -> paper.pdf by running build_pdf.py."""
    script = PAPER_DIR / "build_pdf.py"
    if not script.exists():
        return f"build_pdf.py not found at {script}"
    pdf = PAPER_DIR / "paper.pdf"
    pdf_mtime_before = pdf.stat().st_mtime if pdf.exists() else 0
    try:
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(PAPER_DIR),
            capture_output=True,
            text=True,
            timeout=120,
        )
    except subprocess.TimeoutExpired:
        return "Build timed out (>120s)."
    except Exception as e:
        return f"Build failed: {e}"

    if result.returncode != 0:
        tail = (result.stderr or result.stdout or "")[-400:]
        return f"Build failed (exit {result.returncode}). Last output:\n{tail}"

    if pdf.exists() and pdf.stat().st_mtime > pdf_mtime_before:
        return f"Build succeeded — paper.pdf updated."
    return "Build returned 0 but paper.pdf wasn't updated."


def paper_read(args: dict) -> str:
    tex = PAPER_DIR / "paper.tex"
    if not tex.exists():
        return f"paper.tex not found at {tex}"
    content = tex.read_text(encoding="utf-8")
    section = args.get("section")
    if not section:
        return content
    marker = f"\\section{{{section}}}"
    i = content.find(marker)
    if i == -1:
        return f"section {section!r} not found"
    j = content.find("\\section{", i + len(marker))
    return content[i:j] if j != -1 else content[i:]


TOOLS = [
    {
        "name": "paper_build",
        "description": "Compile the LaTeX paper (paper.tex -> paper.pdf) via build_pdf.py.",
        "input_schema": {"type": "object", "properties": {}},
        "handler": paper_build,
    },
    {
        "name": "paper_read",
        "description": "Read paper.tex. Optionally pass a section name to read just that section.",
        "input_schema": {
            "type": "object",
            "properties": {
                "section": {
                    "type": "string",
                    "description": "Section title, e.g. 'Introduction'.",
                },
            },
        },
        "handler": paper_read,
    },
]
