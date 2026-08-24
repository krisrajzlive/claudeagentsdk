# Claude Agent SDK Chat App

A minimal full-stack demo: a React chat UI talking to a FastAPI backend
that streams a live `ClaudeSDKClient` conversation over a WebSocket. Same
SDK usage pattern as [`10_streaming_client.py`](../10_streaming_client.py)
and [`01_basic_query.py`](../01_basic_query.py), wired into a real
frontend/backend split and containerized with Docker.

```
webapp/
├── backend/    FastAPI + claude-agent-sdk (Python, managed with uv)
├── frontend/   React + Vite chat UI
└── docker-compose.yml
```

## Run with Docker

```bash
cp .env.example .env   # fill in ANTHROPIC_API_KEY
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend: http://localhost:8000 (`/health`, `/ws/chat`)

## Run locally without Docker

```bash
# backend
cd backend
uv sync
uv run uvicorn agent_chat_backend.main:app --reload --port 8000

# frontend (separate terminal)
cd frontend
npm install
npm run dev
```

Set `ANTHROPIC_API_KEY` in the backend's environment before starting it
(or be logged in via `claude login` - see the repo root README).

## Windows note

`claude-agent-sdk` shells out to a native `claude` executable. If your
only `claude` on PATH is the npm-installed `claude.CMD` shim, the SDK
refuses to run it (Windows executes `.cmd` files through `cmd.exe`,
which has no reliable argument-escaping, so batch-script CLIs are
rejected as an injection risk). Install Claude Code natively
(`irm https://claude.ai/install.ps1 | iex`) or point
`ClaudeAgentOptions(cli_path=...)` in `backend/src/agent_chat_backend/main.py`
at a native `claude.exe` to get past this.

## Knowledge graph

This app's own source is documented with
[Graphify](https://graphify.net) - see [`graphify-out/`](graphify-out/)
for the generated `graph.html`, `graph.json` and `GRAPH_REPORT.md`.
Regenerate after making changes:

```bash
uv tool run --from graphifyy graphify extract . --code-only
```
