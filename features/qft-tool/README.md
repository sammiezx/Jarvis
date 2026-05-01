# qft-tool

Local web app for reading and annotating physics PDFs alongside an
LLM-powered notepad. Built around the workflow of working through papers
like Hawking 1975 — load the PDF, take structured notes per section,
ask questions, keep everything organised by project.

## Stack

| Layer | Tech |
|-------|------|
| Frontend | React 19 + Vite, Monaco editor, KaTeX, react-pdf |
| Backend | Python Flask ([server/app.py](server/app.py)) |
| LLM | OpenAI (model defined in backend) |
| Storage | Filesystem — `library/`, `papers/`, `projects/` |

## Run

```bash
cd features/qft-tool
npm install                 # first time only
# .env must contain OPENAI_API_KEY
npm run dev                 # starts Vite + Flask concurrently
```

Or use the shell helpers:

```bash
./start.sh    # background-launches both servers, writes .pid_* files
./stop.sh     # reads .pid_* files, kills both
./restart.sh
```

Frontend: http://localhost:5173 (default Vite port)
Backend:  http://localhost:5000 (default Flask port)

## Layout

```
qft-tool/
├── src/                React frontend
│   ├── App.jsx         main reader UI
│   ├── App.css
│   ├── Projects.jsx    project picker / dashboard
│   └── main.jsx
├── server/
│   ├── app.py          Flask backend (LLM, project storage, PDF handling)
│   └── index.js        legacy Express stub (unused — package.json points at app.py)
├── library/            PDFs you've uploaded
├── projects/           per-project state
│   └── hwking/         Hawking 1975 reading project
├── public/             Vite static assets
├── package.json
├── vite.config.js
├── eslint.config.js
└── start.sh / stop.sh / restart.sh
```

## Projects

Each project lives at `projects/<slug>/` with:

- `project.json` — slug, name, description, tags, status, open_questions, key_insights
- `papers/` — PDFs associated with the project
- `materials/` — supporting files
- `notes/` — long-form notes

The frontend's project picker writes to these directories via the Flask backend.

## Jarvis integration

The Jarvis agent has tools for this app in
[../../jarvis/tools/qft_tool/](../../jarvis/tools/qft_tool/) — currently
`qft_status`, `qft_start`, `qft_stop`. Most are stubs; wire them up to
`start.sh` / `stop.sh` when ready.
