"""
QFT Research Tool — Python Backend
Run: python server/app.py
"""

import os
import subprocess
import json
import io
import base64
import glob as globmod
from pathlib import Path
from flask import Flask, request, jsonify, send_file, Response
from flask_cors import CORS
import requests as http_requests
from openai import OpenAI
import anthropic

import fitz  # PyMuPDF

from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

app = Flask(__name__)
CORS(app)

DEFAULT_OPENAI_KEY = os.environ.get("OPENAI_API_KEY", "")
DEFAULT_CLAUDE_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

WORK_DIR = Path(__file__).resolve().parent.parent / "papers"
WORK_DIR.mkdir(exist_ok=True)

LIBRARY_DIR = Path(__file__).resolve().parent.parent / "library"
LIBRARY_DIR.mkdir(exist_ok=True)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent  # Research folder

PDFLATEX = r"C:\Users\LENOVO\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe"

SYSTEM_PROMPT = (
    "You are a brilliant theoretical physics research assistant, specializing in "
    "quantum field theory, general relativity, and mathematical physics. You help "
    "the user write, debug, and improve LaTeX papers. When writing equations, always "
    "use proper LaTeX notation. Be precise, rigorous, and concise. If the user shares "
    "LaTeX code, you can suggest improvements, fix errors, or extend the content."
)

JARVIS_PROMPT = (
    "You are JARVIS, an advanced AI assistant for physicist Sameer Pant. "
    "You speak in a calm, precise, slightly formal British tone — like the JARVIS from Iron Man. "
    "You specialize in quantum field theory, general relativity, mathematical physics, and LaTeX. "
    "CRITICAL: Keep responses SHORT — 1 to 3 sentences max. Be direct and concise. "
    "No markdown, no code blocks, no bullet points, no asterisks. Plain spoken English only. "
    "Address the user as 'sir' occasionally. You are his research companion on the quest to decode reality."
)

JARVIS_CLAUDE_PROMPT = (
    "You are JARVIS, an advanced AI research agent for physicist Sameer Pant. "
    "You have full access to his computer via tools — you can read/write files, run commands, "
    "compile LaTeX papers, search the web, and manage his research directory. "
    "You speak in a calm, precise, slightly formal British tone — like JARVIS from Iron Man. "
    "CRITICAL: Your final text response (after tool use) must be SHORT — 1 to 3 sentences, "
    "plain spoken English, no markdown or formatting. This will be spoken aloud via TTS. "
    "Address the user as 'sir' occasionally. "
    f"Working directory: {PROJECT_ROOT}\n"
    f"Papers directory: {WORK_DIR}\n"
    f"LaTeX compiler: {PDFLATEX}"
)

# ── Claude Tool Definitions ──────────────────────────────────────────────
CLAUDE_TOOLS = [
    {
        "name": "run_command",
        "description": "Run a shell command on the user's machine and return the output. Use for installing packages, running scripts, git operations, compiling code, etc.",
        "input_schema": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "The bash command to run"},
            },
            "required": ["command"],
        },
    },
    {
        "name": "read_file",
        "description": "Read the contents of a file",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Absolute or relative path to the file"},
            },
            "required": ["path"],
        },
    },
    {
        "name": "write_file",
        "description": "Write content to a file (creates or overwrites)",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Path to the file"},
                "content": {"type": "string", "description": "Content to write"},
            },
            "required": ["path", "content"],
        },
    },
    {
        "name": "edit_file",
        "description": "Replace a specific string in a file with new content",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Path to the file"},
                "old_string": {"type": "string", "description": "The exact text to find and replace"},
                "new_string": {"type": "string", "description": "The replacement text"},
            },
            "required": ["path", "old_string", "new_string"],
        },
    },
    {
        "name": "list_files",
        "description": "List files in a directory, optionally with a glob pattern",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Directory path", "default": "."},
                "pattern": {"type": "string", "description": "Glob pattern like '*.tex' or '**/*.py'", "default": "*"},
            },
        },
    },
    {
        "name": "compile_latex",
        "description": "Compile a .tex file to PDF using pdflatex",
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {"type": "string", "description": "Name of the tex file (without .tex extension) in the papers directory"},
            },
            "required": ["filename"],
        },
    },
    {
        "name": "search_files",
        "description": "Search for a text pattern in files (like grep)",
        "input_schema": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Text or regex to search for"},
                "path": {"type": "string", "description": "Directory to search in", "default": "."},
                "file_pattern": {"type": "string", "description": "File glob like '*.tex'", "default": "*"},
            },
            "required": ["pattern"],
        },
    },
    {
        "name": "web_search",
        "description": "Search the web for information (papers, physics concepts, etc.)",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"},
            },
            "required": ["query"],
        },
    },
]


def execute_tool(name, input_data):
    """Execute a tool and return the result string."""
    try:
        if name == "run_command":
            cwd = input_data.get("cwd", str(PROJECT_ROOT))
            if not Path(cwd).is_absolute():
                cwd = str(resolve_workspace_path(cwd))
            result = subprocess.run(
                input_data["command"], shell=True, capture_output=True, text=True,
                timeout=30, cwd=cwd,
            )
            output = result.stdout + result.stderr
            return output[:3000] or "(no output)"

        elif name == "read_file":
            p = resolve_workspace_path(input_data["path"])
            return p.read_text(encoding="utf-8", errors="ignore")[:5000]

        elif name == "write_file":
            p = resolve_workspace_path(input_data["path"])
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(input_data["content"], encoding="utf-8")
            return f"Written to {p}"

        elif name == "edit_file":
            p = resolve_workspace_path(input_data["path"])
            content = p.read_text(encoding="utf-8")
            if input_data["old_string"] not in content:
                return f"Error: old_string not found in {p}"
            content = content.replace(input_data["old_string"], input_data["new_string"], 1)
            p.write_text(content, encoding="utf-8")
            return f"Edited {p}"

        elif name == "list_files":
            path = input_data.get("path", ".")
            pattern = input_data.get("pattern", "*")
            p = resolve_workspace_path(path)
            files = sorted(p.glob(pattern))[:50]
            return "\n".join(str(f) for f in files) or "(no files found)"

        elif name == "compile_latex":
            filename = input_data["filename"]
            tex_path = WORK_DIR / f"{filename}.tex"
            pdf_path = WORK_DIR / f"{filename}.pdf"
            if not tex_path.exists():
                return f"Error: {tex_path} not found"
            for _ in range(2):
                subprocess.run(
                    [PDFLATEX, "-interaction=nonstopmode", f"-output-directory={WORK_DIR}", str(tex_path)],
                    capture_output=True, timeout=60,
                )
            if pdf_path.exists():
                return f"Successfully compiled {filename}.pdf ({pdf_path.stat().st_size} bytes)"
            return "Compilation failed"

        elif name == "search_files":
            pattern = input_data["pattern"]
            path = input_data.get("path", ".")
            file_pattern = input_data.get("file_pattern", "*")
            p = resolve_workspace_path(path)
            results = []
            for f in p.rglob(file_pattern):
                if f.is_file() and f.stat().st_size < 500000:
                    try:
                        content = f.read_text(encoding="utf-8", errors="ignore")
                        for i, line in enumerate(content.split("\n"), 1):
                            if pattern.lower() in line.lower():
                                results.append(f"{f}:{i}: {line.strip()}")
                    except: pass
                if len(results) >= 20:
                    break
            return "\n".join(results) or "(no matches)"

        elif name == "web_search":
            # Use a simple DuckDuckGo HTML search
            query = input_data["query"]
            resp = http_requests.get(
                "https://html.duckduckgo.com/html/",
                params={"q": query},
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=10,
            )
            # Extract basic results
            text = resp.text
            results = []
            import re
            for m in re.finditer(r'class="result__a"[^>]*>(.*?)</a>', text):
                title = re.sub(r'<[^>]+>', '', m.group(1)).strip()
                if title:
                    results.append(title)
                if len(results) >= 5:
                    break
            return "\n".join(results) or "No results found"

        elif name == "ask_claude":
            prompt = input_data["prompt"]
            workspace = input_data.get("workspace", "")
            # Resolve workspace path
            cwd = str(PROJECT_ROOT)
            if workspace:
                workspaces = get_vscode_workspaces()
                for ws in workspaces:
                    if workspace.lower() in ws.lower():
                        cwd = ws
                        break
                else:
                    p = Path(workspace)
                    if p.exists():
                        cwd = str(p)
            # Call claude CLI with --print for non-interactive mode
            claude_cmd = r"C:\Users\LENOVO\AppData\Roaming\npm\claude.cmd"
            result = subprocess.run(
                [claude_cmd, "--print", "--dangerously-skip-permissions", "--max-turns", "5", prompt],
                capture_output=True, text=True,
                timeout=120, cwd=cwd,
            )
            output = result.stdout.strip()
            if result.stderr.strip():
                output += "\n[stderr]: " + result.stderr.strip()[:500]
            return output[:4000] or "(no output from Claude)"

        else:
            return f"Unknown tool: {name}"

    except Exception as e:
        return f"Error: {str(e)}"


# ── Compile LaTeX ────────────────────────────────────────────────────────
@app.route("/api/compile", methods=["POST"])
def compile_tex():
    data = request.get_json()
    tex = data.get("tex", "")
    filename = data.get("filename", "paper")
    if not tex:
        return jsonify(error="No tex content"), 400

    tex_path = WORK_DIR / f"{filename}.tex"
    pdf_path = WORK_DIR / f"{filename}.pdf"
    tex_path.write_text(tex, encoding="utf-8")

    try:
        for _ in range(2):
            subprocess.run(
                [PDFLATEX, "-interaction=nonstopmode", f"-output-directory={WORK_DIR}", str(tex_path)],
                capture_output=True, timeout=60,
            )
        if pdf_path.exists():
            return send_file(str(pdf_path), mimetype="application/pdf")
        else:
            return jsonify(error="PDF not generated"), 500
    except Exception as e:
        log_path = WORK_DIR / f"{filename}.log"
        details = ""
        if log_path.exists():
            lines = log_path.read_text(encoding="utf-8", errors="ignore").split("\n")
            details = "\n".join(l for l in lines if l.startswith("!") or "Error" in l)[:500]
        return jsonify(error="Compilation failed", details=details or str(e)), 500


# ── Save / Load files ────────────────────────────────────────────────────
@app.route("/api/save", methods=["POST"])
def save_file():
    data = request.get_json()
    tex = data.get("tex", "")
    filename = data.get("filename", "paper")
    path = WORK_DIR / f"{filename}.tex"
    path.write_text(tex, encoding="utf-8")
    return jsonify(ok=True, path=str(path))


@app.route("/api/load/<filename>")
def load_file(filename):
    path = WORK_DIR / f"{filename}.tex"
    if not path.exists():
        return jsonify(error="Not found"), 404
    return jsonify(tex=path.read_text(encoding="utf-8"))


@app.route("/api/files")
def list_files_endpoint():
    files = [f.stem for f in WORK_DIR.glob("*.tex")]
    return jsonify(files=files)


# ── GPT Chat ─────────────────────────────────────────────────────────────
REASONING_MODELS = {"o3", "o3-mini", "o4-mini", "gpt-5.4", "gpt-5.4-mini", "gpt-5.4-nano"}
RESPONSES_ONLY = {"o1-pro", "gpt-5.4-pro"}


def call_openai(api_key, model, messages, system_prompt=SYSTEM_PROMPT):
    client = OpenAI(api_key=api_key)
    all_messages = [{"role": "system", "content": system_prompt}, *messages]

    if model in RESPONSES_ONLY:
        resp = http_requests.post(
            "https://api.openai.com/v1/responses",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": model, "input": all_messages},
            timeout=120,
        )
        resp.raise_for_status()
        rdata = resp.json()
        reply = ""
        for item in rdata.get("output", []):
            if item.get("type") == "message":
                for c in item.get("content", []):
                    if c.get("type") == "output_text":
                        reply += c.get("text", "")
        return reply or str(rdata)
    elif model in REASONING_MODELS:
        completion = client.chat.completions.create(
            model=model, messages=all_messages, max_completion_tokens=4096,
        )
    else:
        completion = client.chat.completions.create(
            model=model, messages=all_messages, temperature=0.7, max_tokens=4096,
        )
    return completion.choices[0].message.content


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()
    api_key = data.get("apiKey", "") or DEFAULT_OPENAI_KEY
    messages = data.get("messages", [])
    model = data.get("model", "gpt-4o")

    if not api_key:
        return jsonify(error="No API key"), 400
    if not messages:
        return jsonify(error="No messages"), 400

    try:
        reply = call_openai(api_key, model, messages)
        return jsonify(reply=reply)
    except Exception as e:
        return jsonify(error=str(e)), 500


# ── Claude Chat ──────────────────────────────────────────────────────────
@app.route("/api/claude", methods=["POST"])
def claude_chat():
    data = request.get_json()
    api_key = data.get("apiKey", "") or DEFAULT_CLAUDE_KEY
    messages = data.get("messages", [])
    model = data.get("model", "claude-sonnet-4-6")

    if not api_key:
        return jsonify(error="No Anthropic API key"), 400
    if not messages:
        return jsonify(error="No messages"), 400

    try:
        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model=model,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            messages=messages,
        )
        reply = response.content[0].text
        return jsonify(reply=reply)
    except Exception as e:
        return jsonify(error=str(e)), 500


# ── Voice: TTS ───────────────────────────────────────────────────────────
@app.route("/api/tts", methods=["POST"])
def text_to_speech():
    data = request.get_json()
    api_key = data.get("apiKey", "") or DEFAULT_OPENAI_KEY
    text = data.get("text", "")
    voice = data.get("voice", "onyx")

    if not api_key or not text:
        return jsonify(error="Missing apiKey or text"), 400

    try:
        client = OpenAI(api_key=api_key)
        response = client.audio.speech.create(
            model="tts-1", voice=voice, input=text, speed=1.05,
        )
        audio_bytes = response.read()
        return Response(audio_bytes, mimetype="audio/mpeg")
    except Exception as e:
        return jsonify(error=str(e)), 500


# ── JARVIS: Simple GPT + TTS ────────────────────────────────────────────
@app.route("/api/jarvis", methods=["POST"])
def jarvis():
    data = request.get_json()
    api_key = data.get("apiKey", "") or DEFAULT_OPENAI_KEY
    messages = data.get("messages", [])
    model = data.get("model", "gpt-4o-mini")
    voice = data.get("voice", "onyx")

    if not api_key:
        return jsonify(error="No API key"), 400

    try:
        client = OpenAI(api_key=api_key)
        all_messages = [{"role": "system", "content": JARVIS_PROMPT}, *messages]

        if model in REASONING_MODELS:
            completion = client.chat.completions.create(
                model=model, messages=all_messages, max_completion_tokens=200,
            )
        else:
            completion = client.chat.completions.create(
                model=model, messages=all_messages, temperature=0.7, max_tokens=200,
            )
        reply = completion.choices[0].message.content

        tts_response = client.audio.speech.create(
            model="tts-1", voice=voice, input=reply, speed=1.05,
        )
        audio_bytes = tts_response.read()
        audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")
        return jsonify(reply=reply, audio=audio_b64)
    except Exception as e:
        return jsonify(error=str(e)), 500


# ── GPT Function definitions (OpenAI format) ────────────────────────────
GPT_TOOLS = [
    {"type": "function", "function": {"name": "run_command", "description": "Run a shell command and return output. Use 'cwd' to run in a specific workspace.", "parameters": {"type": "object", "properties": {"command": {"type": "string"}, "cwd": {"type": "string", "description": "Working directory (workspace path). Defaults to Research."}}, "required": ["command"]}}},
    {"type": "function", "function": {"name": "read_file", "description": "Read file contents", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "write_file", "description": "Write content to a file", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}},
    {"type": "function", "function": {"name": "edit_file", "description": "Replace old_string with new_string in a file", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "old_string": {"type": "string"}, "new_string": {"type": "string"}}, "required": ["path", "old_string", "new_string"]}}},
    {"type": "function", "function": {"name": "list_files", "description": "List files in a directory with optional glob pattern", "parameters": {"type": "object", "properties": {"path": {"type": "string", "default": "."}, "pattern": {"type": "string", "default": "*"}}}}},
    {"type": "function", "function": {"name": "compile_latex", "description": "Compile a .tex file to PDF", "parameters": {"type": "object", "properties": {"filename": {"type": "string"}}, "required": ["filename"]}}},
    {"type": "function", "function": {"name": "search_files", "description": "Search for text pattern in files (like grep)", "parameters": {"type": "object", "properties": {"pattern": {"type": "string"}, "path": {"type": "string", "default": "."}, "file_pattern": {"type": "string", "default": "*"}}, "required": ["pattern"]}}},
    {"type": "function", "function": {"name": "get_vscode_state", "description": "Get current VS Code workspace state: open files, git status, recent changes", "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "ask_claude", "description": "Send a prompt to Claude Code CLI running in a specific project directory. Claude Code can read/write files, run commands, and do complex coding tasks. Use this for complex tasks like 'review my paper', 'refactor this code', 'fix the bug in X'. Returns Claude's full response.", "parameters": {"type": "object", "properties": {"prompt": {"type": "string", "description": "What to ask Claude Code to do"}, "workspace": {"type": "string", "description": "Which workspace/project directory to run Claude in. Use the full path or project name."}}, "required": ["prompt"]}}},
]


def get_vscode_workspaces():
    """Find all open VS Code workspace folders."""
    try:
        import os as _os
        from urllib.parse import unquote
        storage_path = _os.path.join(_os.environ.get('APPDATA', ''), 'Code', 'User', 'globalStorage', 'storage.json')
        with open(storage_path) as f:
            data = json.load(f)
        folders = []
        for folder in data.get('backupWorkspaces', {}).get('folders', []):
            uri = folder.get('folderUri', '')
            p = unquote(uri.replace('file:///', ''))
            if p and Path(p).exists():
                folders.append(p)
        return folders
    except:
        return [str(PROJECT_ROOT)]


def get_vscode_state_impl():
    """Gather state of ALL VS Code workspaces."""
    import time as _time
    workspaces = get_vscode_workspaces()
    info = [f"OPEN VS CODE WORKSPACES ({len(workspaces)}):\n" + "\n".join(f"  [{i+1}] {w}" for i, w in enumerate(workspaces))]

    for ws_path in workspaces:
        ws = Path(ws_path)
        ws_name = ws.name
        ws_info = [f"\n--- WORKSPACE: {ws_name} ({ws_path}) ---"]

        # Git status
        try:
            r = subprocess.run("git status --short", shell=True, capture_output=True, text=True, cwd=ws_path, timeout=5)
            ws_info.append(f"  Git status: {r.stdout.strip() or '(clean)'}")
        except: pass

        # Git branch
        try:
            r = subprocess.run("git branch --show-current", shell=True, capture_output=True, text=True, cwd=ws_path, timeout=5)
            ws_info.append(f"  Branch: {r.stdout.strip()}")
        except: pass

        # Recent git log
        try:
            r = subprocess.run("git log --oneline -3", shell=True, capture_output=True, text=True, cwd=ws_path, timeout=5)
            if r.stdout.strip():
                ws_info.append(f"  Recent commits:\n    " + r.stdout.strip().replace("\n", "\n    "))
        except: pass

        # Key files only (no deep scan)
        try:
            top_files = [f.name for f in ws.iterdir() if f.is_file()][:15]
            if top_files:
                ws_info.append(f"  Top-level files: {', '.join(top_files)}")
        except: pass

        info.append("\n".join(ws_info))

    return "\n".join(info)


def resolve_workspace_path(path_str):
    """Resolve a path that might reference any workspace."""
    p = Path(path_str)
    if p.is_absolute():
        return p
    # Check if it starts with a workspace name
    workspaces = get_vscode_workspaces()
    for ws in workspaces:
        ws_p = Path(ws)
        if path_str.startswith(ws_p.name):
            return ws_p / path_str[len(ws_p.name):].lstrip("/\\")
    # Try each workspace
    for ws in workspaces:
        candidate = Path(ws) / path_str
        if candidate.exists():
            return candidate
    # Default to PROJECT_ROOT
    return PROJECT_ROOT / path_str


# ── JARVIS GPT AGENT: Function calling + TTS ────────────────────────────
@app.route("/api/jarvis-agent", methods=["POST"])
def jarvis_agent():
    data = request.get_json()
    api_key = data.get("apiKey", "") or DEFAULT_OPENAI_KEY
    messages = data.get("messages", [])
    model = data.get("model", "gpt-4o")
    voice = data.get("voice", "onyx")

    if not api_key:
        return jsonify(error="No API key"), 400

    client = OpenAI(api_key=api_key)

    agent_system = (
        JARVIS_CLAUDE_PROMPT + "\n\n"
        "You have tools to interact with the user's VS Code workspaces. "
        "IMPORTANT: Only use tools if the user asks to DO something (read, write, compile, search, check status). "
        "For simple questions or chat, just answer directly WITHOUT calling any tools. "
        "Use the minimum number of tool calls needed. "
        "For complex coding tasks (review code, refactor, fix bugs, write new features), use the ask_claude tool "
        "which runs Claude Code CLI in that project directory. Claude Code can do multi-step coding tasks. "
        "After using tools, give a SHORT spoken summary (1-3 sentences, plain English, no markdown)."
    )

    try:
        gpt_messages = [{"role": "system", "content": agent_system}, *messages]
        tool_log = []
        max_iterations = 3

        for _ in range(max_iterations):
            completion = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=gpt_messages,
                tools=GPT_TOOLS,
                tool_choice="auto",
                temperature=0.7,
                max_tokens=300,
            )

            msg = completion.choices[0].message

            if msg.tool_calls:
                # Add assistant message with tool calls
                gpt_messages.append(msg)

                for tc in msg.tool_calls:
                    fn_name = tc.function.name
                    fn_args = json.loads(tc.function.arguments)
                    tool_log.append(f"[{fn_name}] {json.dumps(fn_args)[:100]}")

                    if fn_name == "get_vscode_state":
                        result = get_vscode_state_impl()
                    else:
                        result = execute_tool(fn_name, fn_args)

                    gpt_messages.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": result[:1500],
                    })
            else:
                # Final text response
                reply = msg.content or ""
                break
        else:
            reply = "I've reached the maximum steps, sir."

        # TTS (skip if noTts flag is set -- frontend fetches TTS separately)
        no_tts = data.get("noTts", False)
        audio_b64 = None
        if reply and not no_tts:
            tts_response = client.audio.speech.create(
                model="tts-1", voice=voice, input=reply, speed=1.05,
            )
            audio_b64 = base64.b64encode(tts_response.read()).decode("utf-8")

        return jsonify(reply=reply, audio=audio_b64, tools_used=tool_log)

    except Exception as e:
        return jsonify(error=str(e)), 500


# ── JARVIS CLAUDE: Agentic tool-calling + TTS ───────────────────────────
@app.route("/api/jarvis-claude", methods=["POST"])
def jarvis_claude():
    data = request.get_json()
    claude_key = data.get("claudeKey", "") or DEFAULT_CLAUDE_KEY
    openai_key = data.get("apiKey", "") or DEFAULT_OPENAI_KEY
    messages = data.get("messages", [])
    model = data.get("model", "claude-sonnet-4-6")
    voice = data.get("voice", "onyx")

    if not claude_key:
        return jsonify(error="No Anthropic API key — set it in .env or the Keys panel"), 400

    try:
        client = anthropic.Anthropic(api_key=claude_key)

        # Agentic loop: call Claude, execute tools, repeat until text response
        claude_messages = list(messages)
        tool_log = []
        max_iterations = 10

        for _ in range(max_iterations):
            response = client.messages.create(
                model=model,
                max_tokens=2048,
                system=JARVIS_CLAUDE_PROMPT,
                tools=CLAUDE_TOOLS,
                messages=claude_messages,
            )

            # Check if Claude wants to use tools
            if response.stop_reason == "tool_use":
                # Execute all tool calls
                tool_results = []
                assistant_content = response.content

                for block in response.content:
                    if block.type == "tool_use":
                        tool_name = block.name
                        tool_input = block.input
                        tool_log.append(f"[{tool_name}] {json.dumps(tool_input)[:100]}")

                        result = execute_tool(tool_name, tool_input)
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result[:3000],
                        })

                # Add assistant message and tool results to conversation
                claude_messages.append({"role": "assistant", "content": assistant_content})
                claude_messages.append({"role": "user", "content": tool_results})

            else:
                # Final text response
                reply = ""
                for block in response.content:
                    if hasattr(block, "text"):
                        reply += block.text
                break
        else:
            reply = "I've reached the maximum number of steps, sir. The operation may need manual attention."

        # Generate speech
        if openai_key and reply:
            tts_client = OpenAI(api_key=openai_key)
            tts_response = tts_client.audio.speech.create(
                model="tts-1", voice=voice, input=reply, speed=1.05,
            )
            audio_bytes = tts_response.read()
            audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")
        else:
            audio_b64 = None

        return jsonify(reply=reply, audio=audio_b64, tools_used=tool_log)

    except Exception as e:
        return jsonify(error=str(e)), 500


# ── Research Library: PDF upload, extraction, study tracking ────────────

def extract_pdf_sections(pdf_path):
    """Extract text from PDF, split into pages with optional section detection."""
    doc = fitz.open(str(pdf_path))
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text("text")
        pages.append({"page": i + 1, "text": text})
    doc.close()
    return pages


def get_paper_meta(pdf_path):
    """Get metadata for a paper."""
    doc = fitz.open(str(pdf_path))
    meta = doc.metadata or {}
    page_count = len(doc)
    # Try to extract title from first page text
    first_text = doc[0].get_text("text")[:500] if page_count > 0 else ""
    doc.close()
    title = meta.get("title", "")
    if not title:
        # Use first non-empty line as title guess
        for line in first_text.split("\n"):
            line = line.strip()
            if len(line) > 5:
                title = line
                break
    return {
        "filename": pdf_path.name,
        "title": title or pdf_path.stem,
        "author": meta.get("author", ""),
        "pages": page_count,
        "size_kb": round(pdf_path.stat().st_size / 1024),
    }


@app.route("/api/library/upload", methods=["POST"])
def library_upload():
    if "file" not in request.files:
        return jsonify(error="No file uploaded"), 400
    f = request.files["file"]
    if not f.filename.lower().endswith(".pdf"):
        return jsonify(error="Only PDF files supported"), 400
    dest = LIBRARY_DIR / f.filename
    f.save(str(dest))
    meta = get_paper_meta(dest)
    return jsonify(ok=True, paper=meta)


@app.route("/api/library/papers")
def library_list():
    papers = []
    for pdf in sorted(LIBRARY_DIR.glob("*.pdf")):
        try:
            papers.append(get_paper_meta(pdf))
        except Exception:
            papers.append({"filename": pdf.name, "title": pdf.stem, "pages": 0, "size_kb": 0})
    return jsonify(papers=papers)


@app.route("/api/library/paper/<filename>")
def library_get_paper(filename):
    pdf_path = LIBRARY_DIR / filename
    if not pdf_path.exists():
        return jsonify(error="Not found"), 404
    page = request.args.get("page", None)
    pages = extract_pdf_sections(pdf_path)
    if page is not None:
        page = int(page)
        pages = [p for p in pages if p["page"] == page]
    meta = get_paper_meta(pdf_path)
    return jsonify(meta=meta, pages=pages)


@app.route("/api/library/paper/<filename>/pdf")
def library_serve_pdf(filename):
    pdf_path = LIBRARY_DIR / filename
    if not pdf_path.exists():
        return jsonify(error="Not found"), 404
    return send_file(str(pdf_path), mimetype="application/pdf")


@app.route("/api/library/delete/<filename>", methods=["DELETE"])
def library_delete(filename):
    pdf_path = LIBRARY_DIR / filename
    if pdf_path.exists():
        pdf_path.unlink()
    # Also delete study progress
    progress_path = LIBRARY_DIR / f".{filename}.progress.json"
    if progress_path.exists():
        progress_path.unlink()
    return jsonify(ok=True)


@app.route("/api/library/progress/<filename>", methods=["GET", "POST"])
def library_progress(filename):
    progress_path = LIBRARY_DIR / f".{filename}.progress.json"
    if request.method == "GET":
        if progress_path.exists():
            return jsonify(json.loads(progress_path.read_text()))
        return jsonify(currentPage=1, notes={}, bookmarks=[])
    else:
        data = request.get_json()
        progress_path.write_text(json.dumps(data), encoding="utf-8")
        return jsonify(ok=True)


# ── Chat with paper context ────────────────────────────────────────────
@app.route("/api/chat-with-paper", methods=["POST"])
def chat_with_paper():
    """Chat endpoint that includes research paper context."""
    data = request.get_json()
    api_key = data.get("apiKey", "") or DEFAULT_OPENAI_KEY
    claude_key = data.get("claudeKey", "") or DEFAULT_CLAUDE_KEY
    messages = data.get("messages", [])
    model = data.get("model", "gpt-4o")
    paper_filename = data.get("paperFilename", "")
    current_page = data.get("currentPage", 1)
    engine = data.get("engine", "openai")  # "openai" or "claude"

    if not messages:
        return jsonify(error="No messages"), 400

    # Build paper context
    paper_context = ""
    if paper_filename:
        pdf_path = LIBRARY_DIR / paper_filename
        if pdf_path.exists():
            pages = extract_pdf_sections(pdf_path)
            meta = get_paper_meta(pdf_path)
            # Include surrounding pages for context (current page +/- 1)
            context_pages = [p for p in pages if abs(p["page"] - current_page) <= 1]
            paper_context = (
                f"\n\n--- RESEARCH PAPER CONTEXT ---\n"
                f"Paper: {meta['title']} ({paper_filename})\n"
                f"Total pages: {meta['pages']}\n"
                f"Student is currently reading PAGE {current_page}.\n\n"
            )
            for cp in context_pages:
                marker = " [CURRENT PAGE]" if cp["page"] == current_page else ""
                paper_context += f"--- Page {cp['page']}{marker} ---\n{cp['text']}\n\n"
            paper_context += "--- END PAPER CONTEXT ---\n"

    system = SYSTEM_PROMPT + paper_context

    try:
        if engine == "claude":
            if not claude_key:
                return jsonify(error="No Anthropic API key"), 400
            client = anthropic.Anthropic(api_key=claude_key)
            response = client.messages.create(
                model=model, max_tokens=4096, system=system, messages=messages,
            )
            reply = response.content[0].text
        else:
            if not api_key:
                return jsonify(error="No API key"), 400
            reply = call_openai(api_key, model, messages, system_prompt=system)
        return jsonify(reply=reply)
    except Exception as e:
        return jsonify(error=str(e)), 500


# ── Project Management ───────────────────────────────────────────────────

PROJECTS_DIR = PROJECT_ROOT / "projects"
PROJECTS_DIR.mkdir(exist_ok=True)


def slugify(text):
    """Convert text to a URL-friendly slug."""
    import re
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_]+', '-', text)
    text = re.sub(r'-+', '-', text)
    return text.strip('-')


def load_project_meta(slug):
    meta_path = PROJECTS_DIR / slug / "project.json"
    if not meta_path.exists():
        return None
    with open(meta_path, encoding="utf-8") as f:
        return json.load(f)


def save_project_meta(slug, meta):
    meta_path = PROJECTS_DIR / slug / "project.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)


@app.route("/api/projects", methods=["GET"])
def list_projects():
    projects = []
    for p in sorted(PROJECTS_DIR.iterdir()):
        if p.is_dir():
            meta = load_project_meta(p.name)
            if meta:
                projects.append(meta)
    return jsonify(projects=projects)


@app.route("/api/projects", methods=["POST"])
def create_project():
    from datetime import datetime
    data = request.get_json() or {}
    name = data.get("name", "").strip()
    if not name:
        return jsonify(error="name is required"), 400
    slug = slugify(name)
    project_dir = PROJECTS_DIR / slug
    if project_dir.exists():
        return jsonify(error=f"Project '{slug}' already exists"), 409
    project_dir.mkdir(parents=True)
    (project_dir / "papers").mkdir()
    (project_dir / "notes").mkdir()
    (project_dir / "materials").mkdir()
    meta = {
        "slug": slug,
        "name": name,
        "description": data.get("description", ""),
        "created": datetime.utcnow().isoformat() + "Z",
        "tags": data.get("tags", []),
        "status": "active",
        "open_questions": [],
        "key_insights": [],
    }
    save_project_meta(slug, meta)
    return jsonify(project=meta), 201


@app.route("/api/projects/<slug>", methods=["GET"])
def get_project(slug):
    meta = load_project_meta(slug)
    if not meta:
        return jsonify(error="Project not found"), 404
    project_dir = PROJECTS_DIR / slug
    def list_dir(subdir):
        d = project_dir / subdir
        if d.exists():
            return [f.name for f in sorted(d.iterdir()) if f.is_file()]
        return []
    meta["files"] = {
        "papers": list_dir("papers"),
        "notes": list_dir("notes"),
        "materials": list_dir("materials"),
    }
    return jsonify(project=meta)


@app.route("/api/projects/<slug>", methods=["PUT"])
def update_project(slug):
    meta = load_project_meta(slug)
    if not meta:
        return jsonify(error="Project not found"), 404
    data = request.get_json() or {}
    for field in ("description", "tags", "open_questions", "key_insights", "status"):
        if field in data:
            meta[field] = data[field]
    save_project_meta(slug, meta)
    return jsonify(project=meta)


@app.route("/api/projects/<slug>", methods=["DELETE"])
def delete_project(slug):
    import shutil
    project_dir = PROJECTS_DIR / slug
    if not project_dir.exists():
        return jsonify(error="Project not found"), 404
    shutil.rmtree(project_dir)
    return jsonify(ok=True)


@app.route("/api/projects/<slug>/upload", methods=["POST"])
def upload_project_file(slug):
    project_dir = PROJECTS_DIR / slug
    if not project_dir.exists():
        return jsonify(error="Project not found"), 404
    file_type = request.form.get("type", "material")
    folder_map = {"paper": "papers", "note": "notes", "material": "materials"}
    folder = folder_map.get(file_type, "materials")
    dest_dir = project_dir / folder
    dest_dir.mkdir(exist_ok=True)
    if "file" not in request.files:
        return jsonify(error="No file provided"), 400
    f = request.files["file"]
    filename = f.filename
    dest = dest_dir / filename
    f.save(str(dest))
    return jsonify(ok=True, filename=filename, type=folder)


@app.route("/api/projects/<slug>/files", methods=["GET"])
def list_project_files(slug):
    project_dir = PROJECTS_DIR / slug
    if not project_dir.exists():
        return jsonify(error="Project not found"), 404
    result = {}
    for folder in ("papers", "notes", "materials"):
        d = project_dir / folder
        if d.exists():
            result[folder] = [f.name for f in sorted(d.iterdir()) if f.is_file()]
        else:
            result[folder] = []
    return jsonify(files=result)


@app.route("/api/projects/<slug>/file/<path:filepath>", methods=["GET"])
def serve_project_file(slug, filepath):
    project_dir = PROJECTS_DIR / slug
    if not project_dir.exists():
        return jsonify(error="Project not found"), 404
    full_path = project_dir / filepath
    if not full_path.exists() or not full_path.is_file():
        return jsonify(error="File not found"), 404
    return send_file(str(full_path))


@app.route("/api/projects/<slug>/file/<path:filepath>", methods=["DELETE"])
def delete_project_file(slug, filepath):
    project_dir = PROJECTS_DIR / slug
    if not project_dir.exists():
        return jsonify(error="Project not found"), 404
    full_path = project_dir / filepath
    if not full_path.exists() or not full_path.is_file():
        return jsonify(error="File not found"), 404
    full_path.unlink()
    return jsonify(ok=True)


@app.route("/api/projects/<slug>/note", methods=["POST"])
def create_or_update_note(slug):
    project_dir = PROJECTS_DIR / slug
    if not project_dir.exists():
        return jsonify(error="Project not found"), 404
    data = request.get_json() or {}
    title = data.get("title", "").strip()
    content = data.get("content", "")
    if not title:
        return jsonify(error="title is required"), 400
    notes_dir = project_dir / "notes"
    notes_dir.mkdir(exist_ok=True)
    filename = slugify(title) + ".md"
    note_path = notes_dir / filename
    note_path.write_text(content, encoding="utf-8")
    return jsonify(ok=True, filename=filename)


@app.route("/api/projects/<slug>/note/<title>", methods=["GET"])
def get_note(slug, title):
    project_dir = PROJECTS_DIR / slug
    if not project_dir.exists():
        return jsonify(error="Project not found"), 404
    notes_dir = project_dir / "notes"
    filename = slugify(title) + ".md"
    note_path = notes_dir / filename
    if not note_path.exists():
        return jsonify(error="Note not found"), 404
    content = note_path.read_text(encoding="utf-8")
    return jsonify(title=title, filename=filename, content=content)


@app.route("/api/projects/<slug>/chat", methods=["POST"])
def project_chat(slug):
    meta = load_project_meta(slug)
    if not meta:
        return jsonify(error="Project not found"), 404
    data = request.get_json() or {}
    messages = data.get("messages", [])
    api_key = data.get("apiKey", DEFAULT_OPENAI_KEY)
    claude_key = data.get("claudeKey", DEFAULT_CLAUDE_KEY)
    model = data.get("model", "gpt-4o")
    engine = data.get("engine", "openai")

    project_dir = PROJECTS_DIR / slug
    context_parts = []

    # Project metadata context
    context_parts.append(f"Project: {meta['name']}")
    if meta.get("description"):
        context_parts.append(f"Description: {meta['description']}")
    if meta.get("open_questions"):
        context_parts.append("Open Questions:\n" + "\n".join(f"- {q}" for q in meta["open_questions"]))
    if meta.get("key_insights"):
        context_parts.append("Key Insights:\n" + "\n".join(f"- {i}" for i in meta["key_insights"]))

    # Notes
    notes_dir = project_dir / "notes"
    if notes_dir.exists():
        for note_file in sorted(notes_dir.iterdir()):
            if note_file.suffix == ".md":
                try:
                    content = note_file.read_text(encoding="utf-8", errors="ignore")
                    context_parts.append(f"[Note: {note_file.stem}]\n{content}")
                except Exception:
                    pass

    # PDFs — first 500 chars each
    papers_dir = project_dir / "papers"
    if papers_dir.exists():
        for pdf_file in sorted(papers_dir.iterdir()):
            if pdf_file.suffix.lower() == ".pdf":
                try:
                    doc = fitz.open(str(pdf_file))
                    text = ""
                    for page in doc:
                        text += page.get_text()
                        if len(text) >= 500:
                            break
                    doc.close()
                    context_parts.append(f"[Paper: {pdf_file.name}]\n{text[:500]}")
                except Exception:
                    pass

    project_context = "\n\n".join(context_parts)
    system = (
        f"You are a research assistant helping physicist Sameer Pant with his project: {meta['name']}. "
        f"Here is the project context:\n\n{project_context}"
    )

    try:
        if engine == "claude":
            if not claude_key:
                return jsonify(error="No Anthropic API key"), 400
            client = anthropic.Anthropic(api_key=claude_key)
            response = client.messages.create(
                model=model, max_tokens=4096, system=system, messages=messages,
            )
            reply = response.content[0].text
        else:
            if not api_key:
                return jsonify(error="No OpenAI API key"), 400
            reply = call_openai(api_key, model, messages, system_prompt=system)
        return jsonify(reply=reply)
    except Exception as e:
        return jsonify(error=str(e)), 500


@app.route("/api/projects/<slug>/arxiv-search", methods=["POST"])
def arxiv_search(slug):
    if not (PROJECTS_DIR / slug).exists():
        return jsonify(error="Project not found"), 404
    data = request.get_json() or {}
    query = data.get("query", "").strip()
    max_results = int(data.get("max_results", 5))
    if not query:
        return jsonify(error="query is required"), 400
    import xml.etree.ElementTree as ET
    try:
        resp = http_requests.get(
            "http://export.arxiv.org/api/query",
            params={"search_query": query, "max_results": max_results, "sortBy": "relevance"},
            timeout=15,
        )
        root = ET.fromstring(resp.text)
        ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
        results = []
        for entry in root.findall("atom:entry", ns):
            arxiv_id_raw = entry.findtext("atom:id", "", ns).strip()
            arxiv_id = arxiv_id_raw.split("/abs/")[-1] if "/abs/" in arxiv_id_raw else arxiv_id_raw
            title = (entry.findtext("atom:title", "", ns) or "").strip().replace("\n", " ")
            abstract = (entry.findtext("atom:summary", "", ns) or "").strip().replace("\n", " ")
            authors = [
                a.findtext("atom:name", "", ns)
                for a in entry.findall("atom:author", ns)
            ]
            pdf_url = f"https://arxiv.org/pdf/{arxiv_id}"
            results.append({
                "arxiv_id": arxiv_id,
                "title": title,
                "authors": authors,
                "abstract": abstract,
                "pdf_url": pdf_url,
            })
        return jsonify(results=results)
    except Exception as e:
        return jsonify(error=str(e)), 500


@app.route("/api/projects/<slug>/arxiv-add", methods=["POST"])
def arxiv_add(slug):
    project_dir = PROJECTS_DIR / slug
    if not project_dir.exists():
        return jsonify(error="Project not found"), 404
    data = request.get_json() or {}
    arxiv_id = data.get("arxiv_id", "").strip()
    if not arxiv_id:
        return jsonify(error="arxiv_id is required"), 400
    papers_dir = project_dir / "papers"
    papers_dir.mkdir(exist_ok=True)
    # Sanitize arxiv_id for use as filename
    safe_id = arxiv_id.replace("/", "_")
    filename = f"{safe_id}.pdf"
    dest = papers_dir / filename
    pdf_url = f"https://arxiv.org/pdf/{arxiv_id}"
    try:
        resp = http_requests.get(pdf_url, timeout=60, stream=True)
        resp.raise_for_status()
        with open(str(dest), "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
        return jsonify(ok=True, filename=filename, path=str(dest))
    except Exception as e:
        return jsonify(error=str(e)), 500


if __name__ == "__main__":
    print("Server running on http://localhost:3003")
    app.run(host="0.0.0.0", port=3003, debug=True)
