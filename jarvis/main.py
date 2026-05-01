"""Jarvis: voice-driven research agent.

Run from the Research/ directory:
    .\\start.bat        (Windows)
    ./start.sh          (Git Bash / WSL)
    python jarvis/main.py

Flow:
    wake-word → record → STT → streaming LLM (with tools) → streaming TTS
    All audio runs locally on CPU. Only the LLM is a cloud call (Groq, free tier).

Barge-in: while Jarvis is speaking, say "hey jarvis" again to interrupt.
The watchdog stops playback and drops you into a fresh recording.

Logging: stdout is teed to jarvis/logs/jarvis-<timestamp>.log so you can
share the full trace if anything goes wrong.
"""
import json
import os
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parent))

load_dotenv(Path(__file__).resolve().parent / ".env")


# ─── Tee stdout/stderr to a log file ───────────────────────────────────
class _Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, data):
        for s in self.streams:
            try:
                s.write(data)
            except Exception:
                pass

    def flush(self):
        for s in self.streams:
            try:
                s.flush()
            except Exception:
                pass


_LOG_DIR = Path(__file__).resolve().parent / "logs"
_LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = _LOG_DIR / f"jarvis-{datetime.now():%Y%m%d-%H%M%S}.log"
_log_fh = open(LOG_FILE, "a", encoding="utf-8", buffering=1)
sys.stdout = _Tee(sys.__stdout__, _log_fh)
sys.stderr = _Tee(sys.__stderr__, _log_fh)

from openai import OpenAI

import config
import audio
import startup_sound
from tools import REGISTRY, tool_schemas

LLM_KEY = os.environ.get(config.LLM_KEY_ENV, "")
if not LLM_KEY:
    sys.exit(
        f"ERROR: set {config.LLM_KEY_ENV} in jarvis/.env "
        f"(provider={config.LLM_PROVIDER}, model={config.LLM_MODEL})"
    )

llm = OpenAI(api_key=LLM_KEY, base_url=config.LLM_BASE_URL)

# Conversation memory across turns. Stores plain (user, assistant) text pairs
# so follow-ups like "tell me more" or "what about the second one" work.
# Tool-call exchanges are NOT stored here — only the final-answer text — to
# keep the format simple and the prompt small.
_history: list[dict] = []


def run_agent_streaming(user_message: str):
    """Generator yielding text deltas from the LLM. Handles tool_calls between
    turns: when the model emits tool_calls, we run the handlers and continue
    streaming the next assistant turn until we get a final-answer."""
    messages = [{"role": "system", "content": config.SYSTEM_PROMPT}]
    messages.extend(_history)
    messages.append({"role": "user", "content": user_message})
    tools = tool_schemas()

    final_parts: list[str] = []

    try:
        while True:
            stream = llm.chat.completions.create(
                model=config.LLM_MODEL,
                messages=messages,
                tools=tools,
                max_tokens=config.MAX_TOKENS,
                stream=True,
            )

            full_content = ""
            tool_calls_acc: dict[int, dict] = {}

            for chunk in stream:
                if audio.is_interrupted():
                    return
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                if delta.content:
                    full_content += delta.content
                    final_parts.append(delta.content)
                    yield delta.content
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
                return  # final answer streamed completely

            # Tool calls came back — append the assistant turn and run them.
            messages.append({
                "role": "assistant",
                "content": full_content if full_content else None,
                "tool_calls": [tool_calls_acc[i] for i in sorted(tool_calls_acc)],
            })
            for idx in sorted(tool_calls_acc):
                tc = tool_calls_acc[idx]
                handler = REGISTRY[tc["function"]["name"]]["handler"]
                try:
                    args = json.loads(tc["function"]["arguments"]) if tc["function"]["arguments"] else {}
                    output = handler(args)
                    content = str(output)
                except Exception as e:
                    content = f"Error: {e}"
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": content,
                })
    except Exception as e:
        print(f"  [LLM error: {type(e).__name__}: {e}]")
        yield "Sorry, the language model returned an error."
    finally:
        # Save the turn into conversation history (plain text only — tool-call
        # exchanges aren't replayed). Skip saving if the response was empty.
        final_text = "".join(final_parts).strip()
        if final_text:
            _history.append({"role": "user", "content": user_message})
            _history.append({"role": "assistant", "content": final_text})
            cap = getattr(config, "MAX_HISTORY", 8) * 2
            if len(_history) > cap:
                del _history[:-cap]


def _stream_and_collect(it, collector):
    """Pass-through generator that also accumulates chunks into `collector`."""
    for chunk in it:
        collector.append(chunk)
        yield chunk


def main():
    import sounddevice as sd
    try:
        mic_name = sd.query_devices(kind="input")["name"]
    except Exception:
        mic_name = "?"

    print("=" * 50)
    print("  JARVIS — Research Agent")
    print("=" * 50)
    print(f"  Wake word : {config.WAKE_WORD}")
    print(f"  STT       : faster-whisper / {config.STT_MODEL}")
    print(f"  TTS       : Kokoro / {config.TTS_VOICE}")
    print(f"  LLM       : {config.LLM_PROVIDER} / {config.LLM_MODEL}")
    print(f"  Mic       : {mic_name}")
    print(f"  Log file  : {LOG_FILE}")
    print(f"  Tools     : {sorted(REGISTRY.keys())}")
    print()
    # Log a snapshot of all input devices for debugging
    try:
        print("  [input devices]")
        for i, d in enumerate(sd.query_devices()):
            if d["max_input_channels"] > 0:
                marker = "*" if i == sd.default.device[0] else " "
                print(f"    {marker} [{i}] {d['name']} ({d['max_input_channels']}ch @ {int(d['default_samplerate'])}Hz)")
        print()
    except Exception as e:
        print(f"  [device list error: {e}]")

    # Load audio engines in a background thread while the startup sound plays.
    init_thread = threading.Thread(target=audio.init, daemon=True)
    init_thread.start()
    startup_sound.play()
    init_thread.join()

    print("  online — say 'hey jarvis' to wake.")
    print()

    while True:
        try:
            # Unified wake+record on a single InputStream — no audio dead-zone
            # between wake firing and command recording.
            recording = audio.listen_then_record()

            # Inner loop handles barge-in: after an interrupted response, the
            # user can immediately speak a new command without re-saying the
            # wake word.
            while True:
                if recording is None:
                    print("  [no speech detected — check mic gain / device]")
                    break
                command = audio.transcribe(recording)
                if not command or len(command) < 2:
                    print("  [transcription empty]")
                    break
                print(f"  command: {command}")

                audio.clear_interrupt()
                audio.start_wake_watchdog()

                parts: list[str] = []
                try:
                    audio.speak_streaming(
                        _stream_and_collect(run_agent_streaming(command), parts)
                    )
                finally:
                    audio.stop_wake_watchdog()

                response = "".join(parts).strip()
                print(f"  jarvis : {response}")

                if audio.is_interrupted():
                    print("  [interrupted — listening for new command]")
                    audio.clear_interrupt()
                    # Re-record without requiring a fresh wake word.
                    recording = audio.record_until_silence()
                    continue
                break  # done; back to wake-word wait

        except KeyboardInterrupt:
            print("\n  Jarvis offline.")
            break
        except Exception as e:
            print(f"  [error: {e}]")
            time.sleep(1)


if __name__ == "__main__":
    main()
