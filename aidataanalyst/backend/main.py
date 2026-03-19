import os
import tempfile
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))
from fastapi import FastAPI, UploadFile, File, HTTPException, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import pandas as pd

from parsers.router import parse_file
from sessions.manager import SessionManager
from agents.orchestrator import OrchestratorAgent

app = FastAPI(title="AI Data Analyst")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

session_manager = SessionManager()
orchestrator = OrchestratorAgent(session_manager=session_manager)

_ws_connections: dict[str, list[WebSocket]] = {}


class AskRequest(BaseModel):
    query: str


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/session")
async def create_session():
    session_id = session_manager.create_session()
    return {"session_id": session_id}


@app.post("/api/upload")
async def upload_file_endpoint(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename or "file")[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        parsed = parse_file(tmp_path, file.filename or "file")
    except ValueError as e:
        os.unlink(tmp_path)
        raise HTTPException(status_code=400, detail=str(e))

    session_id = session_manager.create_session()

    if parsed.metadata.file_type in ("csv", "excel"):
        if parsed.metadata.file_type == "csv":
            df = pd.read_csv(tmp_path)
            name = os.path.splitext(file.filename or "data")[0]
            session_manager.store_dataframe(session_id, name, df)
        else:
            sheets = pd.read_excel(tmp_path, sheet_name=None)
            for sheet_name, df in sheets.items():
                session_manager.store_dataframe(session_id, sheet_name, df)
    elif parsed.text_content:
        # For PPT/PDF: store text content as a text file the agent can read
        name = os.path.splitext(file.filename or "data")[0]
        text_path = os.path.join(
            session_manager.get_data_dir(session_id), f"{name}.txt"
        )
        with open(text_path, "w") as f:
            f.write(parsed.text_content)
        state = session_manager.get_session(session_id)
        state.dataframe_paths[name] = text_path

    session_manager.add_file(session_id, parsed)
    os.unlink(tmp_path)

    return {"session_id": session_id, "file": parsed.model_dump()}


@app.post("/api/suggest/{session_id}")
async def suggest(session_id: str):
    state = session_manager.get_session(session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return await orchestrator.generate_suggestions(session_id)


@app.post("/api/analyze/{session_id}")
async def analyze(session_id: str):
    state = session_manager.get_session(session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Session not found")

    async def on_status(msg: str):
        await broadcast_status(session_id, msg)

    result = await orchestrator.handle_upload(session_id, on_status=on_status)
    await broadcast_status(session_id, "Analysis complete")
    return result.model_dump()


@app.post("/api/ask/{session_id}")
async def ask(session_id: str, request: AskRequest):
    state = session_manager.get_session(session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Session not found")

    async def on_status(msg: str):
        await broadcast_status(session_id, msg)

    result = await orchestrator.handle_question(session_id, request.query, on_status=on_status)
    await broadcast_status(session_id, "Done")
    return result.model_dump()


@app.get("/api/session/{session_id}")
async def get_session(session_id: str):
    state = session_manager.get_session(session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return state.model_dump()


@app.get("/api/charts/{session_id}/{filename}")
async def get_chart(session_id: str, filename: str):
    if ".." in filename or "/" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")
    chart_dir = session_manager.get_chart_dir(session_id)
    path = os.path.realpath(os.path.join(chart_dir, filename))
    if not path.startswith(os.path.realpath(chart_dir)):
        raise HTTPException(status_code=403, detail="Access denied")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Chart not found")
    return FileResponse(path, media_type="image/png")


@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await websocket.accept()
    if session_id not in _ws_connections:
        _ws_connections[session_id] = []
    _ws_connections[session_id].append(websocket)

    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except Exception:
        if session_id in _ws_connections:
            try:
                _ws_connections[session_id].remove(websocket)
            except ValueError:
                pass


async def broadcast_status(session_id: str, message: str):
    connections = _ws_connections.get(session_id, [])
    for ws in connections:
        try:
            await ws.send_json({"type": "status", "message": message})
        except Exception:
            pass
