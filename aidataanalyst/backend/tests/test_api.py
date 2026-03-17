import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import io
import pytest
from unittest.mock import patch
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
