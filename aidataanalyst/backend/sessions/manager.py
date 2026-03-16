import os
import uuid
import pandas as pd
from models.schemas import SessionState, ChatMessage, ParsedFile


class SessionManager:
    def __init__(self, base_dir: str = "/tmp/ai_analyst_sessions"):
        self.base_dir = base_dir
        self._sessions: dict[str, SessionState] = {}

    def create_session(self) -> str:
        session_id = str(uuid.uuid4())[:8]
        session_dir = os.path.join(self.base_dir, session_id)
        os.makedirs(session_dir, exist_ok=True)
        os.makedirs(os.path.join(session_dir, "data"), exist_ok=True)
        os.makedirs(os.path.join(session_dir, "charts"), exist_ok=True)
        self._sessions[session_id] = SessionState(session_id=session_id)
        return session_id

    def get_session(self, session_id: str) -> SessionState | None:
        return self._sessions.get(session_id)

    def store_dataframe(self, session_id: str, name: str, df: pd.DataFrame) -> str:
        session_dir = os.path.join(self.base_dir, session_id, "data")
        path = os.path.join(session_dir, f"{name}.pkl")
        df.to_pickle(path)
        state = self._sessions[session_id]
        state.dataframe_paths[name] = path
        return path

    def get_data_files(self, session_id: str) -> dict[str, str]:
        state = self._sessions.get(session_id)
        if state is None:
            return {}
        return dict(state.dataframe_paths)

    def get_chart_dir(self, session_id: str) -> str:
        return os.path.join(self.base_dir, session_id, "charts")

    def get_data_dir(self, session_id: str) -> str:
        return os.path.join(self.base_dir, session_id, "data")

    def add_message(self, session_id: str, role: str, content: str, charts: list[str] | None = None):
        state = self._sessions[session_id]
        state.messages.append(ChatMessage(role=role, content=content, charts=charts or []))

    def add_file(self, session_id: str, parsed_file: ParsedFile):
        state = self._sessions[session_id]
        state.files.append(parsed_file)
