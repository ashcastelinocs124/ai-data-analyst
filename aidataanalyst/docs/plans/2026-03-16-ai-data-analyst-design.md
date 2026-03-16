# AI Data Analyst — Design Document

**Date:** 2026-03-16
**Status:** Approved

## Overview

An autonomous AI data analyst web app. Users upload files (CSV, Excel, PowerPoint, PDF), and a multi-agent system autonomously parses, explores, analyzes, and summarizes the data. Users can then ask follow-up questions in natural language.

## Tech Stack

- **Frontend:** Next.js + React
- **Backend:** Python + FastAPI
- **LLM:** OpenAI GPT-4o
- **Key Libraries:** pandas, openpyxl, python-pptx, PyMuPDF, pdfplumber, matplotlib, seaborn, numpy, scipy

## Architecture: Two-Agent System

### Orchestrator Agent
- Receives user uploads and questions
- Delegates analysis work to the sandbox agent
- Synthesizes final answers for the user
- Manages conversation history and session state
- Streams status updates to the frontend via WebSocket

### Sandbox Agent
- Lives inside a sandboxed Python execution environment
- Has data loaded directly in memory (dataframes, text)
- Autonomously explores data: writes code, executes it, sees results, iterates
- Self-corrects on errors (up to 3 retries)
- Returns structured findings (text + chart images) to the orchestrator

### Handoff Flow
1. Orchestrator receives user upload + question
2. Orchestrator sends sandbox agent a task with data references
3. Sandbox agent autonomously explores — has its own GPT-4o loop, writes and executes code iteratively
4. Sandbox agent returns: structured findings (text + chart images)
5. Orchestrator formats and presents to user

## File Parsing Pipeline

| Format | Library | Output |
|--------|---------|--------|
| CSV | pandas | DataFrame |
| Excel (.xlsx/.xls) | openpyxl / pandas | DataFrame per sheet |
| PowerPoint (.pptx) | python-pptx | Structured text (titles, bullets, tables) |
| PDF | PyMuPDF + pdfplumber | Text + table extraction |

- Multi-sheet Excel: each sheet becomes a separate DataFrame
- PPT: extract text + embedded tables; images described via alt-text if available
- PDF: text + table extraction; fallback to raw text if tables not detectable

## Sandboxed Executor (v1: Restricted Subprocess)

- Spawn Python subprocess with restricted environment
- Pre-imported safe libraries: pandas, numpy, matplotlib, seaborn, scipy
- Blocked: os, sys, subprocess, shutil, socket, network access, filesystem writes outside temp dir
- Timeout: 30 seconds per execution
- Memory limit: 512MB per execution
- Captures stdout, stderr, and generated plot images

## Frontend Layout

Three-panel layout:
- **Left sidebar:** uploaded files list, drag-and-drop upload zone
- **Main area:** chat-style conversation with agent findings, inline charts, markdown text
- **Input bar:** natural language question input
- **Status bar:** real-time agent progress via WebSocket

## Project Structure

```
aidataanalyst/
├── frontend/                # Next.js app
│   ├── app/
│   │   ├── page.tsx
│   │   ├── layout.tsx
│   │   └── api/
│   ├── components/
│   │   ├── FileUploader.tsx
│   │   ├── ChatPanel.tsx
│   │   ├── MessageBubble.tsx
│   │   ├── ChartDisplay.tsx
│   │   └── StatusBar.tsx
│   └── lib/
│       └── ws.ts
│
├── backend/
│   ├── main.py
│   ├── parsers/
│   │   ├── csv_parser.py
│   │   ├── excel_parser.py
│   │   ├── pptx_parser.py
│   │   └── pdf_parser.py
│   ├── agents/
│   │   ├── orchestrator.py
│   │   └── sandbox_agent.py
│   ├── sandbox/
│   │   ├── executor.py
│   │   └── restrictions.py
│   ├── models/
│   │   └── schemas.py
│   └── sessions/
│       └── manager.py
│
└── requirements.txt
```

## Session Management

- Each upload + conversation gets a unique session ID
- Parsed dataframes stored in-memory (temp files for large datasets)
- Conversation history + analysis results stored per session
- Sessions expire after 1 hour of inactivity (configurable)

## Future Enhancements (Not in v1)

- Docker-based sandbox isolation for multi-tenant production
- Chart generation (matplotlib/plotly rendered inline)
- Database connectivity (Postgres, MySQL)
- Image/screenshot analysis
- Export reports as PDF
