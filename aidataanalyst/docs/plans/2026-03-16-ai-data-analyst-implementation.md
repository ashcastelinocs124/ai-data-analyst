# AI Data Analyst — Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build an autonomous AI data analyst web app where users upload files (CSV, Excel, PPT, PDF) and a two-agent system (orchestrator + sandbox agent) autonomously analyzes data and answers follow-up questions.

**Architecture:** Next.js frontend communicates via REST + WebSocket with a Python/FastAPI backend. The backend has an orchestrator agent that delegates to a sandbox agent. The sandbox agent has its own GPT-4o loop and executes Python code in a restricted subprocess to explore data autonomously.

**Tech Stack:** Next.js, React, TypeScript, Python 3.11+, FastAPI, OpenAI GPT-4o, pandas, openpyxl, python-pptx, PyMuPDF, pdfplumber, matplotlib, numpy

**Design doc:** `aidataanalyst/docs/plans/2026-03-16-ai-data-analyst-design.md`

---

## Task 1: Backend Project Scaffolding

**Files:**
- Create: `aidataanalyst/backend/main.py`
- Create: `aidataanalyst/backend/requirements.txt`
- Create: `aidataanalyst/backend/parsers/__init__.py`
- Create: `aidataanalyst/backend/agents/__init__.py`
- Create: `aidataanalyst/backend/sandbox/__init__.py`
- Create: `aidataanalyst/backend/models/__init__.py`
- Create: `aidataanalyst/backend/sessions/__init__.py`
- Create: `aidataanalyst/backend/tests/__init__.py`
- Create: `aidataanalyst/backend/tests/conftest.py`

**Step 1: Create requirements.txt**

```txt
fastapi==0.115.0
uvicorn[standard]==0.30.0
python-multipart==0.0.9
openai==1.50.0
pandas==2.2.0
openpyxl==3.1.5
python-pptx==1.0.0
PyMuPDF==1.24.0
pdfplumber==0.11.0
matplotlib==3.9.0
seaborn==0.13.0
numpy==2.1.0
scipy==1.14.0
pytest==8.3.0
pytest-asyncio==0.24.0
httpx==0.27.0
```

**Step 2: Create main.py with health check**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AI Data Analyst")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok"}
```

**Step 3: Create all `__init__.py` files (empty) and conftest.py**

```python
# backend/tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    return TestClient(app)
```

**Step 4: Install dependencies and run health check test**

```bash
cd aidataanalyst/backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Step 5: Write and run a health check test**

Create `aidataanalyst/backend/tests/test_health.py`:

```python
def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

Run: `cd aidataanalyst/backend && python -m pytest tests/test_health.py -v`
Expected: PASS

**Step 6: Commit**

```bash
git add aidataanalyst/backend/
git commit -m "feat: scaffold backend with FastAPI, health check, and dependencies"
```

---

## Task 2: Pydantic Models (Schemas)

**Files:**
- Create: `aidataanalyst/backend/models/schemas.py`
- Test: `aidataanalyst/backend/tests/test_schemas.py`

**Step 1: Write the failing test**

```python
# tests/test_schemas.py
from models.schemas import (
    FileMetadata,
    DataFrameInfo,
    ParsedFile,
    AnalysisRequest,
    AnalysisStep,
    AnalysisResult,
    ChatMessage,
    SessionState,
)


def test_file_metadata():
    meta = FileMetadata(filename="test.csv", file_type="csv", size_bytes=1024)
    assert meta.filename == "test.csv"
    assert meta.file_type == "csv"


def test_dataframe_info():
    info = DataFrameInfo(
        name="sheet1",
        columns=["a", "b"],
        dtypes={"a": "int64", "b": "object"},
        shape=(100, 2),
        sample_rows=[{"a": 1, "b": "x"}],
    )
    assert info.shape == (100, 2)


def test_parsed_file():
    meta = FileMetadata(filename="test.csv", file_type="csv", size_bytes=100)
    pf = ParsedFile(metadata=meta, dataframes={}, text_content="hello")
    assert pf.text_content == "hello"


def test_analysis_result():
    step = AnalysisStep(description="Check nulls", code="df.isnull().sum()", output="0", success=True)
    result = AnalysisResult(summary="No nulls found", steps=[step], chart_paths=[])
    assert len(result.steps) == 1


def test_chat_message():
    msg = ChatMessage(role="user", content="What is the average?")
    assert msg.role == "user"
```

Run: `python -m pytest tests/test_schemas.py -v`
Expected: FAIL — module not found

**Step 2: Implement schemas**

```python
# models/schemas.py
from pydantic import BaseModel
from typing import Any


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
    query: str | None = None  # None = auto-analyze on upload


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
```

**Step 3: Run tests**

Run: `python -m pytest tests/test_schemas.py -v`
Expected: PASS

**Step 4: Commit**

```bash
git add aidataanalyst/backend/models/ aidataanalyst/backend/tests/test_schemas.py
git commit -m "feat: add Pydantic models for files, analysis, sessions"
```

---

## Task 3: CSV Parser

**Files:**
- Create: `aidataanalyst/backend/parsers/csv_parser.py`
- Test: `aidataanalyst/backend/tests/test_csv_parser.py`
- Create: `aidataanalyst/backend/tests/fixtures/sample.csv`

**Step 1: Create test fixture**

```csv
name,age,city,salary
Alice,30,NYC,75000
Bob,25,LA,68000
Charlie,35,Chicago,92000
Diana,28,NYC,81000
```

**Step 2: Write the failing test**

```python
# tests/test_csv_parser.py
import os
import pytest
from parsers.csv_parser import parse_csv
from models.schemas import ParsedFile

FIXTURE_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


def test_parse_csv_returns_parsed_file():
    path = os.path.join(FIXTURE_DIR, "sample.csv")
    result = parse_csv(path, "sample.csv")
    assert isinstance(result, ParsedFile)
    assert result.metadata.file_type == "csv"
    assert result.metadata.filename == "sample.csv"


def test_parse_csv_extracts_dataframe_info():
    path = os.path.join(FIXTURE_DIR, "sample.csv")
    result = parse_csv(path, "sample.csv")
    assert "sample" in result.dataframes
    info = result.dataframes["sample"]
    assert info.shape == (4, 4)
    assert "name" in info.columns
    assert "salary" in info.columns
    assert len(info.sample_rows) <= 5


def test_parse_csv_returns_pickle_path():
    path = os.path.join(FIXTURE_DIR, "sample.csv")
    result = parse_csv(path, "sample.csv")
    # The dataframe should be saved as pickle for sandbox access
    assert result.metadata.filename == "sample.csv"
```

Run: `python -m pytest tests/test_csv_parser.py -v`
Expected: FAIL

**Step 3: Implement CSV parser**

```python
# parsers/csv_parser.py
import os
import pandas as pd
from models.schemas import ParsedFile, FileMetadata, DataFrameInfo


def parse_csv(file_path: str, filename: str) -> ParsedFile:
    df = pd.read_csv(file_path)
    name = os.path.splitext(filename)[0]

    info = DataFrameInfo(
        name=name,
        columns=df.columns.tolist(),
        dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
        shape=(len(df), len(df.columns)),
        sample_rows=df.head(5).to_dict(orient="records"),
    )

    metadata = FileMetadata(
        filename=filename,
        file_type="csv",
        size_bytes=os.path.getsize(file_path),
    )

    return ParsedFile(metadata=metadata, dataframes={name: info})
```

**Step 4: Run tests**

Run: `python -m pytest tests/test_csv_parser.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add aidataanalyst/backend/parsers/csv_parser.py aidataanalyst/backend/tests/test_csv_parser.py aidataanalyst/backend/tests/fixtures/
git commit -m "feat: add CSV parser with dataframe extraction"
```

---

## Task 4: Excel Parser

**Files:**
- Create: `aidataanalyst/backend/parsers/excel_parser.py`
- Test: `aidataanalyst/backend/tests/test_excel_parser.py`
- Create: `aidataanalyst/backend/tests/fixtures/sample.xlsx` (generated in test setup)

**Step 1: Write the failing test**

```python
# tests/test_excel_parser.py
import os
import pandas as pd
import pytest
from parsers.excel_parser import parse_excel
from models.schemas import ParsedFile

FIXTURE_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


@pytest.fixture
def sample_excel(tmp_path):
    path = tmp_path / "sample.xlsx"
    df1 = pd.DataFrame({"product": ["A", "B"], "revenue": [100, 200]})
    df2 = pd.DataFrame({"region": ["North", "South"], "count": [10, 20]})
    with pd.ExcelWriter(path) as writer:
        df1.to_excel(writer, sheet_name="Sales", index=False)
        df2.to_excel(writer, sheet_name="Regions", index=False)
    return str(path)


def test_parse_excel_returns_parsed_file(sample_excel):
    result = parse_excel(sample_excel, "sample.xlsx")
    assert isinstance(result, ParsedFile)
    assert result.metadata.file_type == "excel"


def test_parse_excel_extracts_all_sheets(sample_excel):
    result = parse_excel(sample_excel, "sample.xlsx")
    assert "Sales" in result.dataframes
    assert "Regions" in result.dataframes


def test_parse_excel_sheet_shapes(sample_excel):
    result = parse_excel(sample_excel, "sample.xlsx")
    assert result.dataframes["Sales"].shape == (2, 2)
    assert result.dataframes["Regions"].shape == (2, 2)
    assert "product" in result.dataframes["Sales"].columns
```

Run: `python -m pytest tests/test_excel_parser.py -v`
Expected: FAIL

**Step 2: Implement Excel parser**

```python
# parsers/excel_parser.py
import os
import pandas as pd
from models.schemas import ParsedFile, FileMetadata, DataFrameInfo


def parse_excel(file_path: str, filename: str) -> ParsedFile:
    sheets = pd.read_excel(file_path, sheet_name=None)
    dataframes = {}

    for sheet_name, df in sheets.items():
        dataframes[sheet_name] = DataFrameInfo(
            name=sheet_name,
            columns=df.columns.tolist(),
            dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
            shape=(len(df), len(df.columns)),
            sample_rows=df.head(5).to_dict(orient="records"),
        )

    metadata = FileMetadata(
        filename=filename,
        file_type="excel",
        size_bytes=os.path.getsize(file_path),
    )

    return ParsedFile(metadata=metadata, dataframes=dataframes)
```

**Step 3: Run tests**

Run: `python -m pytest tests/test_excel_parser.py -v`
Expected: PASS

**Step 4: Commit**

```bash
git add aidataanalyst/backend/parsers/excel_parser.py aidataanalyst/backend/tests/test_excel_parser.py
git commit -m "feat: add Excel parser with multi-sheet support"
```

---

## Task 5: PowerPoint Parser

**Files:**
- Create: `aidataanalyst/backend/parsers/pptx_parser.py`
- Test: `aidataanalyst/backend/tests/test_pptx_parser.py`

**Step 1: Write the failing test**

```python
# tests/test_pptx_parser.py
import pytest
from pptx import Presentation
from pptx.util import Inches
from parsers.pptx_parser import parse_pptx
from models.schemas import ParsedFile


@pytest.fixture
def sample_pptx(tmp_path):
    path = tmp_path / "sample.pptx"
    prs = Presentation()
    # Slide 1: title slide
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "Q4 Revenue Report"
    slide.placeholders[1].text = "Company Overview"
    # Slide 2: bullet points
    slide2 = prs.slides.add_slide(prs.slide_layouts[1])
    slide2.shapes.title.text = "Key Findings"
    tf = slide2.placeholders[1].text_frame
    tf.text = "Revenue grew 12%"
    tf.add_paragraph().text = "Costs decreased 5%"
    prs.save(str(path))
    return str(path)


def test_parse_pptx_returns_parsed_file(sample_pptx):
    result = parse_pptx(sample_pptx, "sample.pptx")
    assert isinstance(result, ParsedFile)
    assert result.metadata.file_type == "pptx"


def test_parse_pptx_extracts_text(sample_pptx):
    result = parse_pptx(sample_pptx, "sample.pptx")
    assert result.text_content is not None
    assert "Q4 Revenue Report" in result.text_content
    assert "Revenue grew 12%" in result.text_content
```

Run: `python -m pytest tests/test_pptx_parser.py -v`
Expected: FAIL

**Step 2: Implement PPTX parser**

```python
# parsers/pptx_parser.py
import os
from pptx import Presentation
from pptx.table import Table
from models.schemas import ParsedFile, FileMetadata, DataFrameInfo


def parse_pptx(file_path: str, filename: str) -> ParsedFile:
    prs = Presentation(file_path)
    slides_text = []
    dataframes = {}

    for i, slide in enumerate(prs.slides, 1):
        slide_lines = [f"--- Slide {i} ---"]
        for shape in slide.shapes:
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    text = paragraph.text.strip()
                    if text:
                        slide_lines.append(text)
            if shape.has_table:
                table: Table = shape.table
                headers = [cell.text for cell in table.rows[0].cells]
                rows = []
                for row in table.rows[1:]:
                    rows.append({headers[j]: cell.text for j, cell in enumerate(row.cells)})
                table_name = f"slide_{i}_table"
                dataframes[table_name] = DataFrameInfo(
                    name=table_name,
                    columns=headers,
                    dtypes={h: "object" for h in headers},
                    shape=(len(rows), len(headers)),
                    sample_rows=rows[:5],
                )
        slides_text.append("\n".join(slide_lines))

    metadata = FileMetadata(
        filename=filename,
        file_type="pptx",
        size_bytes=os.path.getsize(file_path),
    )

    return ParsedFile(
        metadata=metadata,
        dataframes=dataframes,
        text_content="\n\n".join(slides_text),
    )
```

**Step 3: Run tests**

Run: `python -m pytest tests/test_pptx_parser.py -v`
Expected: PASS

**Step 4: Commit**

```bash
git add aidataanalyst/backend/parsers/pptx_parser.py aidataanalyst/backend/tests/test_pptx_parser.py
git commit -m "feat: add PowerPoint parser with text and table extraction"
```

---

## Task 6: PDF Parser

**Files:**
- Create: `aidataanalyst/backend/parsers/pdf_parser.py`
- Test: `aidataanalyst/backend/tests/test_pdf_parser.py`

**Step 1: Write the failing test**

```python
# tests/test_pdf_parser.py
import os
import pytest
from parsers.pdf_parser import parse_pdf
from models.schemas import ParsedFile


@pytest.fixture
def sample_pdf(tmp_path):
    """Create a simple PDF with fitz (PyMuPDF)."""
    import fitz
    path = tmp_path / "sample.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Quarterly Report\n\nRevenue: $1.2M\nExpenses: $800K\nProfit: $400K")
    doc.save(str(path))
    doc.close()
    return str(path)


def test_parse_pdf_returns_parsed_file(sample_pdf):
    result = parse_pdf(sample_pdf, "sample.pdf")
    assert isinstance(result, ParsedFile)
    assert result.metadata.file_type == "pdf"


def test_parse_pdf_extracts_text(sample_pdf):
    result = parse_pdf(sample_pdf, "sample.pdf")
    assert result.text_content is not None
    assert "Quarterly Report" in result.text_content
    assert "Revenue" in result.text_content
```

Run: `python -m pytest tests/test_pdf_parser.py -v`
Expected: FAIL

**Step 2: Implement PDF parser**

```python
# parsers/pdf_parser.py
import os
import fitz  # PyMuPDF
import pdfplumber
from models.schemas import ParsedFile, FileMetadata, DataFrameInfo


def parse_pdf(file_path: str, filename: str) -> ParsedFile:
    # Extract text with PyMuPDF (better text extraction)
    doc = fitz.open(file_path)
    pages_text = []
    for i, page in enumerate(doc, 1):
        text = page.get_text().strip()
        if text:
            pages_text.append(f"--- Page {i} ---\n{text}")
    doc.close()

    # Extract tables with pdfplumber
    dataframes = {}
    with pdfplumber.open(file_path) as pdf:
        for i, page in enumerate(pdf.pages, 1):
            tables = page.extract_tables()
            for j, table in enumerate(tables):
                if len(table) < 2:
                    continue
                headers = [str(h or f"col_{k}") for k, h in enumerate(table[0])]
                rows = []
                for row in table[1:]:
                    rows.append({headers[k]: str(cell or "") for k, cell in enumerate(row)})
                table_name = f"page_{i}_table_{j}"
                dataframes[table_name] = DataFrameInfo(
                    name=table_name,
                    columns=headers,
                    dtypes={h: "object" for h in headers},
                    shape=(len(rows), len(headers)),
                    sample_rows=rows[:5],
                )

    metadata = FileMetadata(
        filename=filename,
        file_type="pdf",
        size_bytes=os.path.getsize(file_path),
    )

    return ParsedFile(
        metadata=metadata,
        dataframes=dataframes,
        text_content="\n\n".join(pages_text) if pages_text else None,
    )
```

**Step 3: Run tests**

Run: `python -m pytest tests/test_pdf_parser.py -v`
Expected: PASS

**Step 4: Commit**

```bash
git add aidataanalyst/backend/parsers/pdf_parser.py aidataanalyst/backend/tests/test_pdf_parser.py
git commit -m "feat: add PDF parser with text and table extraction"
```

---

## Task 7: File Parser Router

**Files:**
- Create: `aidataanalyst/backend/parsers/router.py`
- Test: `aidataanalyst/backend/tests/test_parser_router.py`

**Step 1: Write the failing test**

```python
# tests/test_parser_router.py
import os
import pytest
from parsers.router import parse_file
from models.schemas import ParsedFile

FIXTURE_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


def test_parse_csv_via_router():
    path = os.path.join(FIXTURE_DIR, "sample.csv")
    result = parse_file(path, "sample.csv")
    assert isinstance(result, ParsedFile)
    assert result.metadata.file_type == "csv"


def test_parse_unsupported_format():
    with pytest.raises(ValueError, match="Unsupported file type"):
        parse_file("/tmp/fake.xyz", "fake.xyz")
```

Run: `python -m pytest tests/test_parser_router.py -v`
Expected: FAIL

**Step 2: Implement router**

```python
# parsers/router.py
import os
from models.schemas import ParsedFile
from parsers.csv_parser import parse_csv
from parsers.excel_parser import parse_excel
from parsers.pptx_parser import parse_pptx
from parsers.pdf_parser import parse_pdf

EXTENSION_MAP = {
    ".csv": parse_csv,
    ".xlsx": parse_excel,
    ".xls": parse_excel,
    ".pptx": parse_pptx,
    ".pdf": parse_pdf,
}


def parse_file(file_path: str, filename: str) -> ParsedFile:
    ext = os.path.splitext(filename)[1].lower()
    parser = EXTENSION_MAP.get(ext)
    if parser is None:
        raise ValueError(f"Unsupported file type: {ext}")
    return parser(file_path, filename)
```

**Step 3: Run tests**

Run: `python -m pytest tests/test_parser_router.py -v`
Expected: PASS

**Step 4: Commit**

```bash
git add aidataanalyst/backend/parsers/router.py aidataanalyst/backend/tests/test_parser_router.py
git commit -m "feat: add file parser router for format dispatch"
```

---

## Task 8: Sandboxed Code Executor

**Files:**
- Create: `aidataanalyst/backend/sandbox/executor.py`
- Create: `aidataanalyst/backend/sandbox/restrictions.py`
- Test: `aidataanalyst/backend/tests/test_executor.py`

**Step 1: Write the failing test**

```python
# tests/test_executor.py
import os
import pytest
import pandas as pd
from sandbox.executor import execute_code, ExecutionResult


def test_execute_simple_code():
    result = execute_code("print(1 + 1)", data_dir=None)
    assert isinstance(result, ExecutionResult)
    assert result.success is True
    assert "2" in result.stdout


def test_execute_with_dataframe(tmp_path):
    df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    df.to_pickle(tmp_path / "test_data.pkl")
    code = 'import pandas as pd\ndf = pd.read_pickle(DATA_FILES["test_data"])\nprint(df["a"].sum())'
    result = execute_code(code, data_dir=str(tmp_path), data_files={"test_data": str(tmp_path / "test_data.pkl")})
    assert result.success is True
    assert "6" in result.stdout


def test_execute_timeout():
    code = "import time\ntime.sleep(60)"
    result = execute_code(code, data_dir=None, timeout=2)
    assert result.success is False
    assert "timeout" in result.stderr.lower() or "timed out" in result.stderr.lower()


def test_blocked_imports():
    code = "import subprocess\nsubprocess.run(['ls'])"
    result = execute_code(code, data_dir=None)
    assert result.success is False


def test_execute_captures_chart(tmp_path):
    code = """
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.figure()
plt.plot([1, 2, 3], [1, 4, 9])
plt.savefig(CHART_DIR + '/test_chart.png')
print('chart saved')
"""
    chart_dir = str(tmp_path / "charts")
    os.makedirs(chart_dir)
    result = execute_code(code, data_dir=None, chart_dir=chart_dir)
    assert result.success is True
    assert len(result.chart_paths) == 1
```

Run: `python -m pytest tests/test_executor.py -v`
Expected: FAIL

**Step 2: Implement restrictions**

```python
# sandbox/restrictions.py
BLOCKED_MODULES = [
    "subprocess", "shutil", "socket", "http", "urllib",
    "ftplib", "smtplib", "telnetlib", "xmlrpc",
    "ctypes", "multiprocessing", "signal",
]

PREAMBLE = '''
import importlib
_original_import = __builtins__.__import__ if hasattr(__builtins__, '__import__') else __import__

BLOCKED = {blocked}

def _restricted_import(name, *args, **kwargs):
    top = name.split('.')[0]
    if top in BLOCKED:
        raise ImportError(f"Import of '{{name}}' is blocked for security")
    return _original_import(name, *args, **kwargs)

import builtins
builtins.__import__ = _restricted_import

import os as _os
# Block dangerous os functions
for _attr in ['system', 'popen', 'exec', 'execl', 'execle', 'execlp',
              'execv', 'execve', 'execvp', 'execvpe', 'fork', 'kill',
              'remove', 'unlink', 'rmdir']:
    if hasattr(_os, _attr):
        delattr(_os, _attr)
'''

def get_preamble() -> str:
    blocked_str = "{" + ", ".join(f'"{m}"' for m in BLOCKED_MODULES) + "}"
    return PREAMBLE.format(blocked=blocked_str)
```

**Step 3: Implement executor**

```python
# sandbox/executor.py
import os
import subprocess
import tempfile
import glob as glob_module
from dataclasses import dataclass, field
from sandbox.restrictions import get_preamble


@dataclass
class ExecutionResult:
    success: bool
    stdout: str
    stderr: str
    chart_paths: list[str] = field(default_factory=list)


def execute_code(
    code: str,
    data_dir: str | None,
    data_files: dict[str, str] | None = None,
    chart_dir: str | None = None,
    timeout: int = 30,
) -> ExecutionResult:
    if chart_dir is None:
        chart_dir = tempfile.mkdtemp()

    # Build the full script
    preamble = get_preamble()
    data_files_str = repr(data_files or {})
    full_code = f"""{preamble}

DATA_FILES = {data_files_str}
CHART_DIR = {repr(chart_dir)}

{code}
"""

    # Write to temp file and execute
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(full_code)
        script_path = f.name

    try:
        result = subprocess.run(
            ["python", script_path],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=data_dir or tempfile.gettempdir(),
        )
        charts = glob_module.glob(os.path.join(chart_dir, "*.png"))
        return ExecutionResult(
            success=result.returncode == 0,
            stdout=result.stdout,
            stderr=result.stderr,
            chart_paths=charts,
        )
    except subprocess.TimeoutExpired:
        return ExecutionResult(
            success=False,
            stdout="",
            stderr="Execution timed out",
        )
    finally:
        os.unlink(script_path)
```

**Step 4: Run tests**

Run: `python -m pytest tests/test_executor.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add aidataanalyst/backend/sandbox/
git commit -m "feat: add sandboxed Python code executor with security restrictions"
```

---

## Task 9: Session Manager

**Files:**
- Create: `aidataanalyst/backend/sessions/manager.py`
- Test: `aidataanalyst/backend/tests/test_sessions.py`

**Step 1: Write the failing test**

```python
# tests/test_sessions.py
import os
import pytest
import pandas as pd
from sessions.manager import SessionManager


@pytest.fixture
def manager(tmp_path):
    return SessionManager(base_dir=str(tmp_path))


def test_create_session(manager):
    session_id = manager.create_session()
    assert session_id is not None
    state = manager.get_session(session_id)
    assert state.session_id == session_id


def test_get_nonexistent_session(manager):
    assert manager.get_session("nonexistent") is None


def test_store_dataframe(manager):
    session_id = manager.create_session()
    df = pd.DataFrame({"x": [1, 2, 3]})
    path = manager.store_dataframe(session_id, "test_df", df)
    assert os.path.exists(path)
    loaded = pd.read_pickle(path)
    assert len(loaded) == 3


def test_add_message(manager):
    session_id = manager.create_session()
    manager.add_message(session_id, "user", "Hello")
    state = manager.get_session(session_id)
    assert len(state.messages) == 1
    assert state.messages[0].content == "Hello"


def test_session_data_files(manager):
    session_id = manager.create_session()
    df = pd.DataFrame({"x": [1]})
    manager.store_dataframe(session_id, "my_data", df)
    files = manager.get_data_files(session_id)
    assert "my_data" in files
```

Run: `python -m pytest tests/test_sessions.py -v`
Expected: FAIL

**Step 2: Implement session manager**

```python
# sessions/manager.py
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
```

**Step 3: Run tests**

Run: `python -m pytest tests/test_sessions.py -v`
Expected: PASS

**Step 4: Commit**

```bash
git add aidataanalyst/backend/sessions/ aidataanalyst/backend/tests/test_sessions.py
git commit -m "feat: add session manager for state, dataframes, and messages"
```

---

## Task 10: Sandbox Agent

**Files:**
- Create: `aidataanalyst/backend/agents/sandbox_agent.py`
- Test: `aidataanalyst/backend/tests/test_sandbox_agent.py`

**Step 1: Write the failing test**

```python
# tests/test_sandbox_agent.py
import os
import pytest
import pandas as pd
from unittest.mock import patch, MagicMock
from agents.sandbox_agent import SandboxAgent


@pytest.fixture
def data_setup(tmp_path):
    df = pd.DataFrame({
        "product": ["A", "B", "C"],
        "revenue": [100, 200, 300],
        "cost": [50, 120, 180],
    })
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    chart_dir = tmp_path / "charts"
    chart_dir.mkdir()
    pkl_path = data_dir / "sales.pkl"
    df.to_pickle(pkl_path)
    return {
        "data_files": {"sales": str(pkl_path)},
        "data_dir": str(data_dir),
        "chart_dir": str(chart_dir),
    }


def test_sandbox_agent_init(data_setup):
    agent = SandboxAgent(
        data_files=data_setup["data_files"],
        data_dir=data_setup["data_dir"],
        chart_dir=data_setup["chart_dir"],
    )
    assert agent.data_files == data_setup["data_files"]
    assert agent.max_retries == 3


@patch("agents.sandbox_agent.openai_client")
def test_sandbox_agent_builds_system_prompt(mock_client, data_setup):
    agent = SandboxAgent(
        data_files=data_setup["data_files"],
        data_dir=data_setup["data_dir"],
        chart_dir=data_setup["chart_dir"],
    )
    prompt = agent._build_system_prompt()
    assert "sales" in prompt
    assert "DATA_FILES" in prompt
```

Run: `python -m pytest tests/test_sandbox_agent.py -v`
Expected: FAIL

**Step 2: Implement sandbox agent**

```python
# agents/sandbox_agent.py
import json
from openai import OpenAI
from sandbox.executor import execute_code, ExecutionResult
from models.schemas import AnalysisResult, AnalysisStep

openai_client = OpenAI()

SYSTEM_PROMPT_TEMPLATE = """You are an autonomous data analysis agent running inside a sandboxed Python environment.

You have access to the following dataframes (loaded via pickle):
{data_description}

To analyze data, respond with a JSON object:
{{"action": "execute", "description": "what this step does", "code": "python code here"}}

The code has access to:
- DATA_FILES: dict mapping names to pickle paths. Load with: pd.read_pickle(DATA_FILES["name"])
- CHART_DIR: directory to save charts. Save with: plt.savefig(CHART_DIR + '/chart_name.png')
- Pre-installed: pandas, numpy, matplotlib, seaborn, scipy

When you have gathered enough information, respond with:
{{"action": "done", "summary": "your findings in markdown", "chart_paths": ["list of chart filenames you saved"]}}

Rules:
- Always load dataframes using DATA_FILES, never hardcode paths
- Use matplotlib with Agg backend: matplotlib.use('Agg')
- Save all charts to CHART_DIR
- Be thorough: check data types, missing values, distributions, correlations
- If code errors, read the error and fix it
"""


class SandboxAgent:
    def __init__(
        self,
        data_files: dict[str, str],
        data_dir: str,
        chart_dir: str,
        model: str = "gpt-4o",
        max_retries: int = 3,
    ):
        self.data_files = data_files
        self.data_dir = data_dir
        self.chart_dir = chart_dir
        self.model = model
        self.max_retries = max_retries
        self.steps: list[AnalysisStep] = []
        self.messages: list[dict] = []

    def _build_system_prompt(self) -> str:
        data_desc = "\n".join(
            f"- {name}: load with pd.read_pickle(DATA_FILES[\"{name}\"])"
            for name in self.data_files
        )
        return SYSTEM_PROMPT_TEMPLATE.format(data_description=data_desc)

    async def analyze(self, task: str, on_status=None) -> AnalysisResult:
        self.messages = [
            {"role": "system", "content": self._build_system_prompt()},
            {"role": "user", "content": task},
        ]

        max_iterations = 10
        for i in range(max_iterations):
            response = openai_client.chat.completions.create(
                model=self.model,
                messages=self.messages,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content
            self.messages.append({"role": "assistant", "content": content})

            try:
                action = json.loads(content)
            except json.JSONDecodeError:
                self.messages.append({"role": "user", "content": "Invalid JSON. Respond with valid JSON."})
                continue

            if action.get("action") == "done":
                return AnalysisResult(
                    summary=action.get("summary", "Analysis complete."),
                    steps=self.steps,
                    chart_paths=action.get("chart_paths", []),
                )

            if action.get("action") == "execute":
                description = action.get("description", "Running code")
                code = action.get("code", "")

                if on_status:
                    await on_status(f"Step {i + 1}: {description}")

                result = execute_code(
                    code=code,
                    data_dir=self.data_dir,
                    data_files=self.data_files,
                    chart_dir=self.chart_dir,
                )

                step = AnalysisStep(
                    description=description,
                    code=code,
                    output=result.stdout if result.success else result.stderr,
                    success=result.success,
                )
                self.steps.append(step)

                feedback = f"Output:\n{result.stdout}" if result.success else f"Error:\n{result.stderr}"
                self.messages.append({"role": "user", "content": feedback})

        return AnalysisResult(
            summary="Analysis reached maximum iterations.",
            steps=self.steps,
            chart_paths=[],
        )
```

**Step 3: Run tests**

Run: `python -m pytest tests/test_sandbox_agent.py -v`
Expected: PASS

**Step 4: Commit**

```bash
git add aidataanalyst/backend/agents/sandbox_agent.py aidataanalyst/backend/tests/test_sandbox_agent.py
git commit -m "feat: add sandbox agent with autonomous code execution loop"
```

---

## Task 11: Orchestrator Agent

**Files:**
- Create: `aidataanalyst/backend/agents/orchestrator.py`
- Test: `aidataanalyst/backend/tests/test_orchestrator.py`

**Step 1: Write the failing test**

```python
# tests/test_orchestrator.py
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from agents.orchestrator import OrchestratorAgent
from sessions.manager import SessionManager
from models.schemas import AnalysisResult, AnalysisStep


@pytest.fixture
def session_manager(tmp_path):
    return SessionManager(base_dir=str(tmp_path))


def test_orchestrator_init(session_manager):
    agent = OrchestratorAgent(session_manager=session_manager)
    assert agent.session_manager is session_manager


@pytest.mark.asyncio
@patch("agents.orchestrator.SandboxAgent")
async def test_orchestrator_handle_upload(MockSandboxAgent, session_manager):
    mock_instance = MagicMock()
    mock_instance.analyze = AsyncMock(return_value=AnalysisResult(
        summary="Found 3 rows", steps=[], chart_paths=[]
    ))
    MockSandboxAgent.return_value = mock_instance

    agent = OrchestratorAgent(session_manager=session_manager)
    session_id = session_manager.create_session()
    result = await agent.handle_upload(session_id)
    assert result.summary == "Found 3 rows"


@pytest.mark.asyncio
@patch("agents.orchestrator.SandboxAgent")
async def test_orchestrator_handle_question(MockSandboxAgent, session_manager):
    mock_instance = MagicMock()
    mock_instance.analyze = AsyncMock(return_value=AnalysisResult(
        summary="Average is 42", steps=[], chart_paths=[]
    ))
    MockSandboxAgent.return_value = mock_instance

    agent = OrchestratorAgent(session_manager=session_manager)
    session_id = session_manager.create_session()
    result = await agent.handle_question(session_id, "What is the average?")
    assert "42" in result.summary
```

Run: `python -m pytest tests/test_orchestrator.py -v`
Expected: FAIL

**Step 2: Implement orchestrator**

```python
# agents/orchestrator.py
from agents.sandbox_agent import SandboxAgent
from sessions.manager import SessionManager
from models.schemas import AnalysisResult


class OrchestratorAgent:
    def __init__(self, session_manager: SessionManager, model: str = "gpt-4o"):
        self.session_manager = session_manager
        self.model = model

    async def handle_upload(self, session_id: str, on_status=None) -> AnalysisResult:
        state = self.session_manager.get_session(session_id)
        if state is None:
            raise ValueError(f"Session {session_id} not found")

        data_files = self.session_manager.get_data_files(session_id)
        if not data_files:
            return AnalysisResult(summary="No data files found to analyze.", steps=[], chart_paths=[])

        file_list = ", ".join(data_files.keys())
        task = (
            f"Analyze the uploaded data. Available dataframes: {file_list}. "
            "Provide a comprehensive summary including: data overview, key statistics, "
            "notable patterns or trends, any data quality issues, and actionable insights."
        )

        agent = SandboxAgent(
            data_files=data_files,
            data_dir=self.session_manager.get_data_dir(session_id),
            chart_dir=self.session_manager.get_chart_dir(session_id),
            model=self.model,
        )

        result = await agent.analyze(task, on_status=on_status)
        self.session_manager.add_message(session_id, "assistant", result.summary, result.chart_paths)
        return result

    async def handle_question(self, session_id: str, question: str, on_status=None) -> AnalysisResult:
        state = self.session_manager.get_session(session_id)
        if state is None:
            raise ValueError(f"Session {session_id} not found")

        self.session_manager.add_message(session_id, "user", question)
        data_files = self.session_manager.get_data_files(session_id)

        # Build context from conversation history
        history = "\n".join(
            f"{m.role}: {m.content}" for m in state.messages[-10:]  # last 10 messages
        )

        task = (
            f"Previous conversation:\n{history}\n\n"
            f"User question: {question}\n\n"
            "Answer the question using the available data. Write and execute code to get precise answers."
        )

        agent = SandboxAgent(
            data_files=data_files,
            data_dir=self.session_manager.get_data_dir(session_id),
            chart_dir=self.session_manager.get_chart_dir(session_id),
            model=self.model,
        )

        result = await agent.analyze(task, on_status=on_status)
        self.session_manager.add_message(session_id, "assistant", result.summary, result.chart_paths)
        return result
```

**Step 3: Run tests**

Run: `python -m pytest tests/test_orchestrator.py -v`
Expected: PASS

**Step 4: Commit**

```bash
git add aidataanalyst/backend/agents/orchestrator.py aidataanalyst/backend/tests/test_orchestrator.py
git commit -m "feat: add orchestrator agent for upload and question handling"
```

---

## Task 12: FastAPI Routes — File Upload & Analysis

**Files:**
- Modify: `aidataanalyst/backend/main.py`
- Test: `aidataanalyst/backend/tests/test_api.py`

**Step 1: Write the failing test**

```python
# tests/test_api.py
import os
import io
import pytest
from unittest.mock import patch, AsyncMock
from fastapi.testclient import TestClient
from main import app
from models.schemas import AnalysisResult


@pytest.fixture
def client():
    return TestClient(app)


def test_upload_csv(client):
    csv_content = b"name,age\nAlice,30\nBob,25"
    response = client.post(
        "/api/upload",
        files={"file": ("test.csv", io.BytesIO(csv_content), "text/csv")},
    )
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert data["file"]["metadata"]["file_type"] == "csv"


def test_upload_unsupported_format(client):
    response = client.post(
        "/api/upload",
        files={"file": ("test.xyz", io.BytesIO(b"data"), "application/octet-stream")},
    )
    assert response.status_code == 400


@patch("main.orchestrator.handle_upload")
def test_analyze_endpoint(mock_handle, client):
    mock_handle.return_value = AnalysisResult(
        summary="Test summary", steps=[], chart_paths=[]
    )
    # First upload
    csv_content = b"a,b\n1,2"
    upload_resp = client.post(
        "/api/upload",
        files={"file": ("test.csv", io.BytesIO(csv_content), "text/csv")},
    )
    session_id = upload_resp.json()["session_id"]
    # Then analyze
    response = client.post(f"/api/analyze/{session_id}")
    assert response.status_code == 200


@patch("main.orchestrator.handle_question")
def test_ask_endpoint(mock_handle, client):
    mock_handle.return_value = AnalysisResult(
        summary="The average is 42", steps=[], chart_paths=[]
    )
    csv_content = b"a,b\n1,2"
    upload_resp = client.post(
        "/api/upload",
        files={"file": ("test.csv", io.BytesIO(csv_content), "text/csv")},
    )
    session_id = upload_resp.json()["session_id"]
    response = client.post(
        f"/api/ask/{session_id}",
        json={"query": "What is the average?"},
    )
    assert response.status_code == 200
```

Run: `python -m pytest tests/test_api.py -v`
Expected: FAIL

**Step 2: Update main.py with all routes**

```python
# main.py
import os
import shutil
import tempfile
from fastapi import FastAPI, UploadFile, File, HTTPException, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import pandas as pd

from parsers.router import parse_file
from sessions.manager import SessionManager
from agents.orchestrator import OrchestratorAgent

app = FastAPI(title="AI Data Analyst")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

session_manager = SessionManager()
orchestrator = OrchestratorAgent(session_manager=session_manager)


class AskRequest(BaseModel):
    query: str


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    # Save uploaded file to temp location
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

    # Create session and store data
    session_id = session_manager.create_session()

    # For tabular data, store dataframes as pickles
    if parsed.metadata.file_type in ("csv", "excel"):
        if parsed.metadata.file_type == "csv":
            df = pd.read_csv(tmp_path)
            name = os.path.splitext(file.filename or "data")[0]
            session_manager.store_dataframe(session_id, name, df)
        else:
            sheets = pd.read_excel(tmp_path, sheet_name=None)
            for sheet_name, df in sheets.items():
                session_manager.store_dataframe(session_id, sheet_name, df)

    session_manager.add_file(session_id, parsed)
    os.unlink(tmp_path)

    return {"session_id": session_id, "file": parsed.model_dump()}


@app.post("/api/analyze/{session_id}")
async def analyze(session_id: str):
    state = session_manager.get_session(session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Session not found")

    result = await orchestrator.handle_upload(session_id)
    return result.model_dump()


@app.post("/api/ask/{session_id}")
async def ask(session_id: str, request: AskRequest):
    state = session_manager.get_session(session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Session not found")

    result = await orchestrator.handle_question(session_id, request.query)
    return result.model_dump()


@app.get("/api/session/{session_id}")
async def get_session(session_id: str):
    state = session_manager.get_session(session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return state.model_dump()


@app.get("/api/charts/{session_id}/{filename}")
async def get_chart(session_id: str, filename: str):
    from fastapi.responses import FileResponse
    chart_dir = session_manager.get_chart_dir(session_id)
    path = os.path.join(chart_dir, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Chart not found")
    return FileResponse(path, media_type="image/png")
```

**Step 3: Run tests**

Run: `python -m pytest tests/test_api.py -v`
Expected: PASS

**Step 4: Commit**

```bash
git add aidataanalyst/backend/main.py aidataanalyst/backend/tests/test_api.py
git commit -m "feat: add FastAPI routes for upload, analyze, ask, and session"
```

---

## Task 13: WebSocket for Real-Time Status

**Files:**
- Modify: `aidataanalyst/backend/main.py` (add WebSocket endpoint)
- Test: `aidataanalyst/backend/tests/test_websocket.py`

**Step 1: Write the failing test**

```python
# tests/test_websocket.py
import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_websocket_connection(client):
    with client.websocket_connect("/ws/test-session") as ws:
        ws.send_json({"type": "ping"})
        data = ws.receive_json()
        assert data["type"] == "pong"
```

Run: `python -m pytest tests/test_websocket.py -v`
Expected: FAIL

**Step 2: Add WebSocket endpoint to main.py**

Add after the existing routes:

```python
# Add to main.py — WebSocket connections
_ws_connections: dict[str, list[WebSocket]] = {}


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
        _ws_connections[session_id].remove(websocket)


async def broadcast_status(session_id: str, message: str):
    connections = _ws_connections.get(session_id, [])
    for ws in connections:
        try:
            await ws.send_json({"type": "status", "message": message})
        except Exception:
            pass
```

Update the `analyze` and `ask` endpoints to pass `on_status`:

```python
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
```

**Step 3: Run tests**

Run: `python -m pytest tests/test_websocket.py -v`
Expected: PASS

**Step 4: Commit**

```bash
git add aidataanalyst/backend/main.py aidataanalyst/backend/tests/test_websocket.py
git commit -m "feat: add WebSocket endpoint for real-time status updates"
```

---

## Task 14: Frontend Project Scaffolding

**Files:**
- Create: `aidataanalyst/frontend/` (via create-next-app)

**Step 1: Scaffold Next.js app**

```bash
cd aidataanalyst
npx create-next-app@latest frontend --typescript --tailwind --eslint --app --src-dir=false --import-alias="@/*" --no-turbopack
```

**Step 2: Install additional deps**

```bash
cd aidataanalyst/frontend
npm install react-markdown react-dropzone
```

**Step 3: Verify it runs**

```bash
cd aidataanalyst/frontend && npm run build
```
Expected: Build succeeds

**Step 4: Commit**

```bash
git add aidataanalyst/frontend/
git commit -m "feat: scaffold Next.js frontend with TypeScript and Tailwind"
```

---

## Task 15: Frontend — TypeScript Types & API Client

**Files:**
- Create: `aidataanalyst/frontend/lib/types.ts`
- Create: `aidataanalyst/frontend/lib/api.ts`
- Create: `aidataanalyst/frontend/lib/ws.ts`

**Step 1: Create types**

```typescript
// lib/types.ts
export interface FileMetadata {
  filename: string;
  file_type: string;
  size_bytes: number;
}

export interface DataFrameInfo {
  name: string;
  columns: string[];
  dtypes: Record<string, string>;
  shape: [number, number];
  sample_rows: Record<string, unknown>[];
}

export interface ParsedFile {
  metadata: FileMetadata;
  dataframes: Record<string, DataFrameInfo>;
  text_content: string | null;
}

export interface UploadResponse {
  session_id: string;
  file: ParsedFile;
}

export interface AnalysisStep {
  description: string;
  code: string;
  output: string;
  success: boolean;
  chart_path: string | null;
}

export interface AnalysisResult {
  summary: string;
  steps: AnalysisStep[];
  chart_paths: string[];
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  charts: string[];
}

export interface SessionState {
  session_id: string;
  files: ParsedFile[];
  messages: ChatMessage[];
}
```

**Step 2: Create API client**

```typescript
// lib/api.ts
const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function uploadFile(file: File): Promise<{ session_id: string; file: any }> {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${API_BASE}/api/upload`, { method: "POST", body: formData });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function analyzeSession(sessionId: string): Promise<any> {
  const res = await fetch(`${API_BASE}/api/analyze/${sessionId}`, { method: "POST" });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function askQuestion(sessionId: string, query: string): Promise<any> {
  const res = await fetch(`${API_BASE}/api/ask/${sessionId}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getSession(sessionId: string): Promise<any> {
  const res = await fetch(`${API_BASE}/api/session/${sessionId}`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export function chartUrl(sessionId: string, filename: string): string {
  return `${API_BASE}/api/charts/${sessionId}/${filename}`;
}
```

**Step 3: Create WebSocket client**

```typescript
// lib/ws.ts
const WS_BASE = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";

export function connectWebSocket(
  sessionId: string,
  onStatus: (message: string) => void,
): WebSocket {
  const ws = new WebSocket(`${WS_BASE}/ws/${sessionId}`);

  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    if (data.type === "status") {
      onStatus(data.message);
    }
  };

  ws.onopen = () => {
    ws.send(JSON.stringify({ type: "ping" }));
  };

  return ws;
}
```

**Step 4: Commit**

```bash
git add aidataanalyst/frontend/lib/
git commit -m "feat: add TypeScript types, API client, and WebSocket client"
```

---

## Task 16: Frontend — FileUploader Component

**Files:**
- Create: `aidataanalyst/frontend/components/FileUploader.tsx`

**Step 1: Implement FileUploader**

```tsx
// components/FileUploader.tsx
"use client";

import { useCallback } from "react";
import { useDropzone } from "react-dropzone";

interface FileUploaderProps {
  onUpload: (file: File) => void;
  uploadedFiles: { filename: string; file_type: string }[];
  isUploading: boolean;
}

const ACCEPTED_TYPES: Record<string, string[]> = {
  "text/csv": [".csv"],
  "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": [".xlsx"],
  "application/vnd.ms-excel": [".xls"],
  "application/vnd.openxmlformats-officedocument.presentationml.presentation": [".pptx"],
  "application/pdf": [".pdf"],
};

export default function FileUploader({ onUpload, uploadedFiles, isUploading }: FileUploaderProps) {
  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      if (acceptedFiles.length > 0) {
        onUpload(acceptedFiles[0]);
      }
    },
    [onUpload],
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: ACCEPTED_TYPES,
    multiple: false,
    disabled: isUploading,
  });

  return (
    <div className="flex flex-col h-full p-4">
      <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-4">Files</h2>

      <div className="space-y-2 mb-4">
        {uploadedFiles.map((f, i) => (
          <div key={i} className="flex items-center gap-2 p-2 bg-gray-50 rounded text-sm">
            <span className="text-gray-400">
              {f.file_type === "csv" ? "📊" : f.file_type === "excel" ? "📗" : f.file_type === "pptx" ? "📑" : "📄"}
            </span>
            <span className="truncate">{f.filename}</span>
          </div>
        ))}
      </div>

      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors
          ${isDragActive ? "border-blue-500 bg-blue-50" : "border-gray-300 hover:border-gray-400"}
          ${isUploading ? "opacity-50 cursor-not-allowed" : ""}`}
      >
        <input {...getInputProps()} />
        {isUploading ? (
          <p className="text-sm text-gray-500">Uploading...</p>
        ) : isDragActive ? (
          <p className="text-sm text-blue-600">Drop file here</p>
        ) : (
          <div>
            <p className="text-sm text-gray-600">Drop a file here or click to browse</p>
            <p className="text-xs text-gray-400 mt-1">CSV, Excel, PowerPoint, PDF</p>
          </div>
        )}
      </div>
    </div>
  );
}
```

**Step 2: Commit**

```bash
git add aidataanalyst/frontend/components/FileUploader.tsx
git commit -m "feat: add FileUploader component with drag-and-drop"
```

---

## Task 17: Frontend — ChatPanel & MessageBubble Components

**Files:**
- Create: `aidataanalyst/frontend/components/ChatPanel.tsx`
- Create: `aidataanalyst/frontend/components/MessageBubble.tsx`
- Create: `aidataanalyst/frontend/components/ChartDisplay.tsx`

**Step 1: Implement MessageBubble**

```tsx
// components/MessageBubble.tsx
"use client";

import ReactMarkdown from "react-markdown";
import ChartDisplay from "./ChartDisplay";

interface MessageBubbleProps {
  role: "user" | "assistant";
  content: string;
  charts: string[];
  sessionId: string;
}

export default function MessageBubble({ role, content, charts, sessionId }: MessageBubbleProps) {
  return (
    <div className={`flex ${role === "user" ? "justify-end" : "justify-start"} mb-4`}>
      <div
        className={`max-w-[80%] rounded-lg px-4 py-3 ${
          role === "user" ? "bg-blue-600 text-white" : "bg-gray-100 text-gray-900"
        }`}
      >
        <div className="prose prose-sm max-w-none">
          <ReactMarkdown>{content}</ReactMarkdown>
        </div>
        {charts.length > 0 && (
          <div className="mt-3 space-y-2">
            {charts.map((chart, i) => (
              <ChartDisplay key={i} sessionId={sessionId} filename={chart} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
```

**Step 2: Implement ChartDisplay**

```tsx
// components/ChartDisplay.tsx
"use client";

import { chartUrl } from "@/lib/api";

interface ChartDisplayProps {
  sessionId: string;
  filename: string;
}

export default function ChartDisplay({ sessionId, filename }: ChartDisplayProps) {
  return (
    <div className="rounded-lg overflow-hidden border border-gray-200">
      <img
        src={chartUrl(sessionId, filename)}
        alt="Analysis chart"
        className="w-full"
        loading="lazy"
      />
    </div>
  );
}
```

**Step 3: Implement ChatPanel**

```tsx
// components/ChatPanel.tsx
"use client";

import { useState, useRef, useEffect } from "react";
import MessageBubble from "./MessageBubble";
import type { ChatMessage } from "@/lib/types";

interface ChatPanelProps {
  messages: ChatMessage[];
  sessionId: string | null;
  onAsk: (query: string) => void;
  isLoading: boolean;
}

export default function ChatPanel({ messages, sessionId, onAsk, isLoading }: ChatPanelProps) {
  const [input, setInput] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || !sessionId || isLoading) return;
    onAsk(input.trim());
    setInput("");
  };

  return (
    <div className="flex flex-col h-full">
      {/* Messages area */}
      <div className="flex-1 overflow-y-auto p-4">
        {messages.length === 0 && (
          <div className="flex items-center justify-center h-full text-gray-400">
            <p>Upload a file to get started</p>
          </div>
        )}
        {messages.map((msg, i) => (
          <MessageBubble
            key={i}
            role={msg.role}
            content={msg.content}
            charts={msg.charts}
            sessionId={sessionId || ""}
          />
        ))}
        <div ref={messagesEndRef} />
      </div>

      {/* Input bar */}
      <form onSubmit={handleSubmit} className="border-t p-4">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={sessionId ? "Ask a question about your data..." : "Upload a file first"}
            disabled={!sessionId || isLoading}
            className="flex-1 rounded-lg border border-gray-300 px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={!sessionId || isLoading || !input.trim()}
            className="rounded-lg bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700 disabled:opacity-50"
          >
            Send
          </button>
        </div>
      </form>
    </div>
  );
}
```

**Step 4: Commit**

```bash
git add aidataanalyst/frontend/components/
git commit -m "feat: add ChatPanel, MessageBubble, and ChartDisplay components"
```

---

## Task 18: Frontend — StatusBar Component

**Files:**
- Create: `aidataanalyst/frontend/components/StatusBar.tsx`

**Step 1: Implement StatusBar**

```tsx
// components/StatusBar.tsx
"use client";

interface StatusBarProps {
  status: string | null;
  isConnected: boolean;
}

export default function StatusBar({ status, isConnected }: StatusBarProps) {
  return (
    <div className="border-t bg-gray-50 px-4 py-2 text-xs text-gray-500 flex items-center gap-2">
      <span className={`w-2 h-2 rounded-full ${isConnected ? "bg-green-500" : "bg-gray-300"}`} />
      {status || "Ready"}
    </div>
  );
}
```

**Step 2: Commit**

```bash
git add aidataanalyst/frontend/components/StatusBar.tsx
git commit -m "feat: add StatusBar component for real-time agent status"
```

---

## Task 19: Frontend — Main Page Integration

**Files:**
- Modify: `aidataanalyst/frontend/app/page.tsx`
- Modify: `aidataanalyst/frontend/app/layout.tsx`

**Step 1: Update layout.tsx**

```tsx
// app/layout.tsx
import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Data Analyst",
  description: "Upload data, get autonomous AI-powered analysis",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="h-screen overflow-hidden">{children}</body>
    </html>
  );
}
```

**Step 2: Implement main page**

```tsx
// app/page.tsx
"use client";

import { useState, useEffect, useCallback } from "react";
import FileUploader from "@/components/FileUploader";
import ChatPanel from "@/components/ChatPanel";
import StatusBar from "@/components/StatusBar";
import { uploadFile, analyzeSession, askQuestion } from "@/lib/api";
import { connectWebSocket } from "@/lib/ws";
import type { ChatMessage } from "@/lib/types";

export default function Home() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [uploadedFiles, setUploadedFiles] = useState<{ filename: string; file_type: string }[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [status, setStatus] = useState<string | null>(null);
  const [wsConnected, setWsConnected] = useState(false);

  // Connect WebSocket when session is created
  useEffect(() => {
    if (!sessionId) return;
    const ws = connectWebSocket(sessionId, (msg) => setStatus(msg));
    ws.onopen = () => setWsConnected(true);
    ws.onclose = () => setWsConnected(false);
    return () => ws.close();
  }, [sessionId]);

  const handleUpload = useCallback(async (file: File) => {
    setIsUploading(true);
    setStatus("Uploading file...");
    try {
      const result = await uploadFile(file);
      setSessionId(result.session_id);
      setUploadedFiles((prev) => [
        ...prev,
        { filename: result.file.metadata.filename, file_type: result.file.metadata.file_type },
      ]);

      // Auto-analyze
      setStatus("Analyzing data...");
      setIsLoading(true);
      const analysis = await analyzeSession(result.session_id);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: analysis.summary, charts: analysis.chart_paths },
      ]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: `Error: ${err.message}`, charts: [] },
      ]);
    } finally {
      setIsUploading(false);
      setIsLoading(false);
      setStatus(null);
    }
  }, []);

  const handleAsk = useCallback(
    async (query: string) => {
      if (!sessionId) return;
      setMessages((prev) => [...prev, { role: "user", content: query, charts: [] }]);
      setIsLoading(true);
      setStatus("Thinking...");
      try {
        const result = await askQuestion(sessionId, query);
        setMessages((prev) => [
          ...prev,
          { role: "assistant", content: result.summary, charts: result.chart_paths },
        ]);
      } catch (err: any) {
        setMessages((prev) => [
          ...prev,
          { role: "assistant", content: `Error: ${err.message}`, charts: [] },
        ]);
      } finally {
        setIsLoading(false);
        setStatus(null);
      }
    },
    [sessionId],
  );

  return (
    <div className="flex flex-col h-screen">
      {/* Header */}
      <header className="border-b px-6 py-3 flex items-center justify-between bg-white">
        <h1 className="text-lg font-semibold">AI Data Analyst</h1>
      </header>

      {/* Main content */}
      <div className="flex flex-1 overflow-hidden">
        {/* Sidebar */}
        <aside className="w-64 border-r bg-white">
          <FileUploader
            onUpload={handleUpload}
            uploadedFiles={uploadedFiles}
            isUploading={isUploading}
          />
        </aside>

        {/* Chat area */}
        <main className="flex-1">
          <ChatPanel
            messages={messages}
            sessionId={sessionId}
            onAsk={handleAsk}
            isLoading={isLoading}
          />
        </main>
      </div>

      {/* Status bar */}
      <StatusBar status={status} isConnected={wsConnected} />
    </div>
  );
}
```

**Step 3: Build and verify**

```bash
cd aidataanalyst/frontend && npm run build
```
Expected: Build succeeds

**Step 4: Commit**

```bash
git add aidataanalyst/frontend/app/
git commit -m "feat: integrate all components into main page with upload, analyze, and Q&A flow"
```

---

## Task 20: End-to-End Smoke Test

**Files:**
- Create: `aidataanalyst/backend/tests/test_e2e.py`

**Step 1: Write an integration test that exercises the full flow (mocked LLM)**

```python
# tests/test_e2e.py
import io
import json
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    return TestClient(app)


@patch("agents.sandbox_agent.openai_client")
def test_full_flow_upload_analyze_ask(mock_openai, client):
    # Mock GPT-4o responses
    # First call: analysis step (execute code)
    # Second call: done with summary
    # Third call for ask: execute code
    # Fourth call for ask: done with answer
    responses = [
        MagicMock(choices=[MagicMock(message=MagicMock(content=json.dumps({
            "action": "execute",
            "description": "Load and describe data",
            "code": "import pandas as pd\ndf = pd.read_pickle(DATA_FILES['sample'])\nprint(df.describe())",
        })))]),
        MagicMock(choices=[MagicMock(message=MagicMock(content=json.dumps({
            "action": "done",
            "summary": "The dataset has 4 rows and 4 columns including name, age, city, salary.",
            "chart_paths": [],
        })))]),
        MagicMock(choices=[MagicMock(message=MagicMock(content=json.dumps({
            "action": "execute",
            "description": "Calculate average salary",
            "code": "import pandas as pd\ndf = pd.read_pickle(DATA_FILES['sample'])\nprint(df['salary'].mean())",
        })))]),
        MagicMock(choices=[MagicMock(message=MagicMock(content=json.dumps({
            "action": "done",
            "summary": "The average salary is $79,000.",
            "chart_paths": [],
        })))]),
    ]
    mock_openai.chat.completions.create.side_effect = responses

    # 1. Upload CSV
    csv_content = b"name,age,city,salary\nAlice,30,NYC,75000\nBob,25,LA,68000\nCharlie,35,Chicago,92000\nDiana,28,NYC,81000"
    upload_resp = client.post(
        "/api/upload",
        files={"file": ("sample.csv", io.BytesIO(csv_content), "text/csv")},
    )
    assert upload_resp.status_code == 200
    session_id = upload_resp.json()["session_id"]

    # 2. Analyze
    analyze_resp = client.post(f"/api/analyze/{session_id}")
    assert analyze_resp.status_code == 200
    assert "4 rows" in analyze_resp.json()["summary"]

    # 3. Ask a question
    ask_resp = client.post(
        f"/api/ask/{session_id}",
        json={"query": "What is the average salary?"},
    )
    assert ask_resp.status_code == 200
    assert "79,000" in ask_resp.json()["summary"]
```

**Step 2: Run the full test suite**

```bash
cd aidataanalyst/backend && python -m pytest tests/ -v
```
Expected: ALL PASS

**Step 3: Commit**

```bash
git add aidataanalyst/backend/tests/test_e2e.py
git commit -m "feat: add end-to-end smoke test for upload → analyze → ask flow"
```

---

## Task 21: Environment Setup & Run Scripts

**Files:**
- Create: `aidataanalyst/.env.example`
- Create: `aidataanalyst/README.md` (minimal, just run instructions)

**Step 1: Create .env.example**

```
OPENAI_API_KEY=sk-your-key-here
```

**Step 2: Create minimal README with run instructions**

```markdown
# AI Data Analyst

## Setup

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env  # add your OpenAI key
uvicorn main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000
```

**Step 3: Commit**

```bash
git add aidataanalyst/.env.example aidataanalyst/README.md
git commit -m "feat: add env example and run instructions"
```

---

## Summary

| Task | Component | Description |
|------|-----------|-------------|
| 1 | Backend scaffolding | FastAPI project, deps, health check |
| 2 | Pydantic models | All data schemas |
| 3 | CSV parser | Parse CSV → DataFrame info |
| 4 | Excel parser | Multi-sheet Excel support |
| 5 | PPTX parser | Text + table extraction |
| 6 | PDF parser | Text + table extraction |
| 7 | Parser router | Format detection and dispatch |
| 8 | Sandbox executor | Restricted Python subprocess |
| 9 | Session manager | Session state, dataframe storage |
| 10 | Sandbox agent | Autonomous GPT-4o code execution loop |
| 11 | Orchestrator agent | Upload/question handling, delegation |
| 12 | FastAPI routes | Upload, analyze, ask, session endpoints |
| 13 | WebSocket | Real-time status updates |
| 14 | Frontend scaffolding | Next.js + Tailwind setup |
| 15 | TS types + API client | Types, fetch helpers, WS client |
| 16 | FileUploader | Drag-and-drop file upload |
| 17 | Chat components | ChatPanel, MessageBubble, ChartDisplay |
| 18 | StatusBar | Real-time agent status |
| 19 | Main page | Full integration of all components |
| 20 | E2E smoke test | Full flow with mocked LLM |
| 21 | Environment setup | .env, README |
