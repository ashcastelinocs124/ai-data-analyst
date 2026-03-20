# Sage — AI Business Analyst

An agentic data analyst that ingests any data format (CSV, Excel, PowerPoint, PDF), runs autonomous Python analysis on Google Colab, generates charts, and answers follow-up questions in natural language.

## Features

- **Multi-format ingestion** — CSV, Excel (.xlsx/.xls), PowerPoint (.pptx), PDF
- **Autonomous agentic analysis** — Two-agent system writes and executes Python in iterative steps, then produces a polished summary
- **Google Colab execution** — AI-generated code runs on a real Colab Jupyter kernel via MCP protocol — fully sandboxed
- **Chart generation** — Matplotlib/Seaborn charts captured from Colab and served as images
- **Natural language Q&A** — Ask follow-up questions with full conversation context
- **Text-only chat** — No file needed for conceptual or general questions
- **Smart suggestions** — Context-aware analysis suggestions based on your dataset
- **Real-time status** — WebSocket-powered step-by-step progress updates

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| **Frontend** | Next.js 16, React 19, TypeScript, Tailwind CSS v4 |
| **Backend** | Python 3.11, FastAPI, Uvicorn |
| **AI** | OpenAI GPT-5 (analysis), GPT-4o-mini (rewriting/suggestions) |
| **Execution** | Google Colab MCP (sandboxed Jupyter kernel) |
| **Data** | pandas, numpy, scipy, matplotlib, seaborn |
| **Parsing** | openpyxl, python-pptx, PyMuPDF, pdfplumber |

## Prerequisites

- Python 3.11+
- Node.js 18+
- [`uvx`](https://github.com/astral-sh/uv) installed (for spawning colab-mcp)
- Google Colab MCP OAuth config at `~/.config/colab-mcp/colab-mcp-oauth-config.json`
- Valid OpenAI API key

## Setup

### Backend

```bash
cd aidataanalyst/backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in `aidataanalyst/`:

```
OPENAI_API_KEY=sk-your-key-here
```

Start the server:

```bash
OAUTHLIB_RELAX_TOKEN_SCOPE=1 uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd aidataanalyst/frontend
npm install
npm run dev
```

The app runs at `http://localhost:3000` with the API at `http://localhost:8000`.

## How It Works

1. **Upload** — Drop a file (CSV, Excel, PPTX, PDF) onto the app
2. **Parse** — The backend extracts DataFrames and text content using format-specific parsers
3. **Analyze** — The orchestrator agent spawns a sandbox agent that iteratively writes and executes Python on a Colab kernel (up to 10 steps)
4. **Visualize** — Charts from `plt.show()` are captured as PNGs and served via the API
5. **Summarize** — Raw analysis is rewritten into polished business-friendly markdown
6. **Ask** — Follow-up questions trigger new analysis cycles with full conversation context

## Architecture

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Next.js   │────▶│    FastAPI        │────▶│  Google Colab   │
│   Frontend  │◀────│    Backend        │◀────│  MCP Kernel     │
└─────────────┘     └──────────────────┘     └─────────────────┘
                    │                   │
                    ├─ OrchestratorAgent│
                    ├─ SandboxAgent     │
                    ├─ ColabExecutor    │
                    ├─ File Parsers     │
                    └─ SessionManager   │
```

- **OrchestratorAgent** — Routes requests, manages sessions, rewrites outputs
- **SandboxAgent** — ReAct-style agentic loop executing Python via Colab
- **ColabExecutor** — Parses Jupyter kernel outputs, extracts charts
- **SessionManager** — In-memory session state with filesystem-backed data storage

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/api/session` | Create empty session (text-only chat) |
| `POST` | `/api/upload` | Upload and parse a file |
| `POST` | `/api/analyze/{session_id}` | Run autonomous analysis |
| `POST` | `/api/ask/{session_id}` | Ask a follow-up question |
| `POST` | `/api/suggest/{session_id}` | Generate analysis suggestions |
| `GET` | `/api/session/{session_id}` | Get session state |
| `GET` | `/api/charts/{session_id}/{filename}` | Serve chart image |
| `WS` | `/ws/{session_id}` | Real-time status updates |

## Testing

```bash
cd aidataanalyst/backend
source venv/bin/activate
pytest tests/ -v
```

53+ tests covering parsers, agents, executors, and end-to-end flows.

## License

MIT
