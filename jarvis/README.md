# Jarvis

Voice-driven research agent. Listens for "hey jarvis", transcribes the command,
sends it to an LLM with the full tool registry attached, executes any tool
calls, and speaks the response.

All audio runs **locally on the CPU** (no cloud STT/TTS). The only network call
is to the LLM, and that's on a free tier.

## Stack

| Stage | Engine | Where it runs | Cost |
|-------|--------|---------------|------|
| Wake word | [openWakeWord](https://github.com/dscripka/openWakeWord) (`hey_jarvis`) | local CPU | free |
| Speech-to-text | [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (`distil-small.en`) | local CPU | free |
| Text-to-speech | [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (`am_michael`) | local CPU | free |
| Reasoning + tool-calling | [Groq](https://console.groq.com/) (`llama-3.3-70b-versatile`) | cloud | free tier |
| Audio I/O | `sounddevice` + `numpy` | local | free |

## Run

From the repo root:

```powershell
pip install -r jarvis\requirements.txt
copy jarvis\.env.example jarvis\.env     # then paste your free Groq key
.\start.bat
```

(Or `./start.sh` if you're in Git Bash / WSL.)

Get a free Groq key at <https://console.groq.com/keys>. The first run downloads
~550 MB of model weights for Whisper + Kokoro + openWakeWord; subsequent runs
use the cache.

The launcher prints a banner, sanity-checks `.env` and `python`, then runs
`python jarvis/main.py`. The startup sound plays from inside `main` itself, so
running `python jarvis/main.py` directly works the same way.

## Flow

```
openWakeWord    listens continuously, near-zero CPU
     │  fires on "hey jarvis"
     ▼
sounddevice     records until silence
     │
faster-whisper  transcribes (CPU, ~150-500ms)
     │
Groq llama-3.3  reasons + may call tools
     │
     ├── tool_calls → handler → tool result → loop back to Groq
     └── final text → return
     │
Kokoro          synthesises speech
     │
sounddevice     plays it back
     │
     └────────► back to wake-word listen
```

## Layout

```
jarvis/
├── main.py              voice loop + tool-calling dispatcher
├── audio.py             wake word, STT, TTS, recording (CPU)
├── config.py            wake-word, models, audio thresholds, system prompt
├── startup_sound.py     synthesised dark Gm drone, played at boot
├── tools/
│   ├── __init__.py      auto-discovers subdirs that export TOOLS
│   ├── paper/           features/paper-builder/ → paper_build, paper_read
│   ├── qft_tool/        features/qft-tool/      → qft_status, qft_start, qft_stop
│   └── hawking_study/   features/hawking-study/ → hawking_list_topics
├── models/              auto-populated cache (Kokoro weights). Gitignore-able.
├── .env.example
└── requirements.txt
```

## Adding a tool

Each tool lives in its own folder under `tools/`. The registry walks every
subdirectory at startup and loads anything that exports a `TOOLS` list.

1. **Create the folder** — `mkdir jarvis/tools/<feature_name>`

2. **`jarvis/tools/<feature_name>/__init__.py`** — re-export `TOOLS`:

   ```python
   from .tool import TOOLS

   __all__ = ["TOOLS"]
   ```

3. **`jarvis/tools/<feature_name>/tool.py`** — define handlers and the
   `TOOLS` list. Each tool dict needs four keys:

   ```python
   def my_handler(args: dict) -> str:
       return "result"

   TOOLS = [
       {
           "name": "my_tool",
           "description": "What this tool does. Be specific — the LLM reads this.",
           "input_schema": {
               "type": "object",
               "properties": {
                   "some_arg": {"type": "string", "description": "..."},
               },
               "required": ["some_arg"],
           },
           "handler": my_handler,
       },
   ]
   ```

   - `name` — what the LLM calls. Use snake_case.
   - `description` — the LLM uses this to decide when to call the tool.
   - `input_schema` — JSON Schema. Empty `properties: {}` is fine for tools
     that take no arguments.
   - `handler` — `(args: dict) -> Any`. The return value is `str()`-d into
     the tool result.

4. **Restart Jarvis.** Auto-discovery picks the folder up.

The handler should reach into `features/<your-feature>/` for its actual work —
keep the tool wrapper thin. Path convention used by existing tools:

```python
FEATURE_DIR = Path(__file__).resolve().parents[3] / "features" / "your-feature"
```

## Configuration knobs

All in [config.py](config.py):

| Variable | Purpose |
|----------|---------|
| `WAKE_WORD`, `WAKE_THRESHOLD` | openWakeWord model name + sensitivity (0..1). |
| `SILENCE_THRESHOLD`, `SILENCE_DURATION` | When recording auto-stops. Lower threshold = more sensitive. |
| `STT_MODEL`, `STT_BEAM_SIZE` | faster-whisper model + decoding beam. |
| `TTS_VOICE`, `TTS_SPEED`, `TTS_LANG` | Kokoro voice + speed + language. |
| `LLM_MODEL`, `MAX_TOKENS` | Groq model + response length. |
| `SYSTEM_PROMPT` | The agent's persona and context. |

## Swapping providers

The Groq client uses an OpenAI-compatible chat-completions API. Two cheap swaps:

- **OpenAI / Together / OpenRouter / etc.** — change `Groq(...)` in
  [main.py](main.py) to `OpenAI(api_key=..., base_url=...)`. Same code path.
- **Local Ollama** — point at `http://localhost:11434/v1` with the OpenAI client.
  Slower on CPU-only hardware than Groq.

If you want Anthropic Claude (paid, but better at tool use), the message format
differs — `messages.create(...)`, `stop_reason == "tool_use"`, `input_schema`
instead of `parameters`. Worth a separate branch if you go that route.
