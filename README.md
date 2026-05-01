# Research

Sameer Pant's research workspace. The active project is a paper extending
Hawking 1975 ("Particle Creation by Black Holes") to the black hole interior:
tracing scalar-field modes through the horizon and computing the Bogoliubov
transformation that connects past null infinity to interior modes.

The workspace is organised as **one central voice agent + a set of
self-contained feature subprojects**. Jarvis is the agent; everything else
is a feature it can drive via tool-calling.

```
Research/
├── start.bat                     Windows launcher (PowerShell / cmd / double-click)
├── start.sh                      Git Bash / WSL launcher
├── jarvis/                       central voice agent (local CPU audio + Groq LLM)
│   └── tools/                    one folder per tool (auto-discovered)
├── features/                     each subproject is fully self-contained
│   ├── paper-builder/            the LaTeX paper itself
│   ├── qft-tool/                 React + Flask app for reading QFT papers
│   └── hawking-study/            annotated Hawking 1975 + Python visualisations
├── notes.txt                     scratch TODOs
└── README.md                     this file
```

## Quick start

```powershell
pip install -r jarvis\requirements.txt
copy jarvis\.env.example jarvis\.env     # then paste a free Groq key
.\start.bat
```

Free key from <https://console.groq.com/keys>. The first run also downloads
~550 MB of local-CPU model weights (Whisper + Kokoro + openWakeWord) into
`jarvis/models/`; subsequent runs use the cache.

## Subprojects

| Path | What it is |
|------|------------|
| [jarvis/](jarvis/) | Voice-driven research agent. Wake word + STT + TTS run locally on CPU; an LLM (Groq free tier) does reasoning and tool calls. See [jarvis/README.md](jarvis/README.md). |
| [features/paper-builder/](features/paper-builder/) | The paper extending Hawking 1975. LaTeX source + build script. See [features/paper-builder/README.md](features/paper-builder/README.md). |
| [features/qft-tool/](features/qft-tool/) | Local web app for reading and annotating physics PDFs (React + Flask + OpenAI). See [features/qft-tool/README.md](features/qft-tool/README.md). |
| [features/hawking-study/](features/hawking-study/) | Topic-by-topic study guide for Hawking 1975 with runnable Python visualisations. See [features/hawking-study/README.md](features/hawking-study/README.md). |

## Adding a feature

1. Create a self-contained subproject under `features/<name>/`. It should
   own its own deps, scripts, README, and data.
2. Expose it to Jarvis by adding a tool folder under
   [jarvis/tools/](jarvis/tools/) — see
   [jarvis/README.md](jarvis/README.md#adding-a-tool).

The rule of thumb: features know nothing about Jarvis, and Jarvis only
touches features through the thin tool wrappers in `jarvis/tools/`.
