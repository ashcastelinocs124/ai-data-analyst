import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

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
