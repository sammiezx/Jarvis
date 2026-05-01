"""Web portal for Jarvis.

Flask app that serves a single-page sci-fi chat UI and exposes
  POST /api/chat   — streams Llama responses + tool calls over SSE
  GET  /api/tools  — lists registered tools

Reuses the same `tools.REGISTRY`, `config.SYSTEM_PROMPT`, and Groq client as
the voice agent. The browser holds the conversation history; the server is
stateless per request.
"""
import json
import os
import sys
import threading
import webbrowser
from pathlib import Path

from flask import Flask, request, Response, send_from_directory

JARVIS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_DIR))

from dotenv import load_dotenv
load_dotenv(JARVIS_DIR / ".env")

from openai import OpenAI
import config
from tools import REGISTRY, tool_schemas

LLM_KEY = os.environ.get(config.LLM_KEY_ENV, "")
if not LLM_KEY:
    sys.exit(
        f"ERROR: set {config.LLM_KEY_ENV} in jarvis/.env "
        f"(provider={config.LLM_PROVIDER}, model={config.LLM_MODEL})"
    )
llm = OpenAI(api_key=LLM_KEY, base_url=config.LLM_BASE_URL)

HERE = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=str(HERE / "static"), static_url_path="")


def _sse(event_type: str, **payload) -> str:
    return f"data: {json.dumps({'type': event_type, **payload})}\n\n"


@app.route("/")
def index():
    return send_from_directory(str(HERE / "static"), "index.html")


@app.route("/kruskal")
def kruskal_page():
    return send_from_directory(str(HERE / "static"), "kruskal.html")


@app.route("/api/tools")
def list_tools():
    return {
        "tools": [
            {"name": t["name"], "description": t["description"]}
            for t in REGISTRY.values()
        ]
    }


@app.route("/api/chat", methods=["POST"])
def chat():
    body = request.json or {}
    user_message = (body.get("message") or "").strip()
    history = body.get("history") or []

    def stream():
        messages = [{"role": "system", "content": config.SYSTEM_PROMPT}]
        messages.extend(history)
        messages.append({"role": "user", "content": user_message})
        tools = tool_schemas()

        try:
            while True:
                resp = llm.chat.completions.create(
                    model=config.LLM_MODEL,
                    messages=messages,
                    tools=tools,
                    max_tokens=config.MAX_TOKENS,
                    stream=True,
                )

                full_content = ""
                tool_calls_acc: dict[int, dict] = {}

                for chunk in resp:
                    if not chunk.choices:
                        continue
                    delta = chunk.choices[0].delta
                    if delta.content:
                        full_content += delta.content
                        yield _sse("text", content=delta.content)
                    if delta.tool_calls:
                        for tc in delta.tool_calls:
                            idx = tc.index
                            if idx not in tool_calls_acc:
                                tool_calls_acc[idx] = {
                                    "id": "",
                                    "type": "function",
                                    "function": {"name": "", "arguments": ""},
                                }
                            if tc.id:
                                tool_calls_acc[idx]["id"] = tc.id
                            if tc.function:
                                if tc.function.name:
                                    tool_calls_acc[idx]["function"]["name"] += tc.function.name
                                if tc.function.arguments:
                                    tool_calls_acc[idx]["function"]["arguments"] += tc.function.arguments

                if not tool_calls_acc:
                    yield _sse("done", content=full_content)
                    return

                # Append the assistant turn (with tool_calls) so the model sees its own request.
                messages.append({
                    "role": "assistant",
                    "content": full_content if full_content else None,
                    "tool_calls": [tool_calls_acc[i] for i in sorted(tool_calls_acc)],
                })

                for idx in sorted(tool_calls_acc):
                    tc = tool_calls_acc[idx]
                    tool_name = tc["function"]["name"]
                    args_str = tc["function"]["arguments"] or "{}"
                    try:
                        args = json.loads(args_str)
                    except json.JSONDecodeError:
                        args = {}

                    yield _sse("tool_call", id=tc["id"], name=tool_name, args=args)

                    handler = REGISTRY.get(tool_name, {}).get("handler")
                    if handler is None:
                        result = f"unknown tool: {tool_name}"
                        is_error = True
                    else:
                        try:
                            result = str(handler(args))
                            is_error = False
                        except Exception as e:
                            result = f"Error: {e}"
                            is_error = True

                    yield _sse("tool_result", id=tc["id"], result=result, error=is_error)

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": result,
                    })
        except Exception as e:
            yield _sse("error", message=f"{type(e).__name__}: {e}")

    return Response(stream(), mimetype="text/event-stream")


def main():
    print("=" * 50)
    print("  JARVIS WEB PORTAL")
    print("=" * 50)
    print(f"  Tools     : {sorted(REGISTRY.keys())}")
    print(f"  LLM       : {config.LLM_PROVIDER} / {config.LLM_MODEL}")
    print(f"  URL       : http://127.0.0.1:5050")
    print()
    # Open the browser after Flask has had ~1.5s to bind
    threading.Timer(1.5, lambda: webbrowser.open("http://127.0.0.1:5050")).start()
    app.run(host="127.0.0.1", port=5050, debug=False, threaded=True)


if __name__ == "__main__":
    main()
