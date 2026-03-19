from dataclasses import dataclass, field
from pydantic import BaseModel
from typing import Any


@dataclass
class ExecutionResult:
    success: bool
    stdout: str
    stderr: str
    chart_paths: list[str] = field(default_factory=list)


class FileMetadata(BaseModel):
    filename: str
    file_type: str  # csv, excel, pptx, pdf
    size_bytes: int


class DataFrameInfo(BaseModel):
    name: str
    columns: list[str]
    dtypes: dict[str, str]
    shape: tuple[int, int]
    sample_rows: list[dict[str, Any]]


class ParsedFile(BaseModel):
    metadata: FileMetadata
    dataframes: dict[str, DataFrameInfo]  # name -> info
    text_content: str | None = None


class AnalysisRequest(BaseModel):
    session_id: str
    query: str | None = None


class AnalysisStep(BaseModel):
    description: str
    code: str
    output: str
    success: bool
    chart_path: str | None = None


class AnalysisResult(BaseModel):
    summary: str
    steps: list[AnalysisStep]
    chart_paths: list[str]


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    charts: list[str] = []


class SessionState(BaseModel):
    session_id: str
    files: list[ParsedFile] = []
    messages: list[ChatMessage] = []
    dataframe_paths: dict[str, str] = {}  # name -> pickle path on disk
