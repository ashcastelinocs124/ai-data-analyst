import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import json
import pytest
import pandas as pd
from unittest.mock import AsyncMock, patch, MagicMock
from agents.orchestrator import OrchestratorAgent
from sessions.manager import SessionManager


@pytest.fixture
def session_manager(tmp_path):
    return SessionManager(base_dir=str(tmp_path))


# ---------------------------------------------------------------------------
# Unit tests for OrchestratorAgent.generate_suggestions
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
@patch("agents.orchestrator.OpenAI")
async def test_generate_suggestions_with_data(MockOpenAI, session_manager):
    """Suggestions are returned for a session with uploaded data."""
    suggestions_response = json.dumps({
        "suggestions": [
            {"title": "Revenue trends", "description": "Analyze revenue over time"},
            {"title": "Top products", "description": "Find best-selling products"},
        ]
    })
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content=suggestions_response))]
    )
    MockOpenAI.return_value = mock_client

    agent = OrchestratorAgent(session_manager=session_manager)
    session_id = session_manager.create_session()
    df = pd.DataFrame({"product": ["A", "B", "C"], "revenue": [100, 200, 300]})
    session_manager.store_dataframe(session_id, "sales", df)

    result = await agent.generate_suggestions(session_id)

    # Should have the LLM suggestions plus the appended "Full overview"
    assert len(result["suggestions"]) == 3
    assert result["suggestions"][0]["title"] == "Revenue trends"
    assert result["suggestions"][-1]["title"] == "Full overview"
    assert "Comprehensive analysis" in result["suggestions"][-1]["description"]

    # Preview should be populated
    assert result["preview"] is not None
    assert result["preview"]["filename"] == "sales"
    assert result["preview"]["rows"] == 3
    assert result["preview"]["columns"] == 2
    assert len(result["preview"]["column_info"]) == 2
    col_names = [c["name"] for c in result["preview"]["column_info"]]
    assert "product" in col_names
    assert "revenue" in col_names


@pytest.mark.asyncio
async def test_generate_suggestions_no_data(session_manager):
    """Sessions without data files return empty suggestions and null preview."""
    agent = OrchestratorAgent(session_manager=session_manager)
    session_id = session_manager.create_session()

    result = await agent.generate_suggestions(session_id)

    assert result["suggestions"] == []
    assert result["preview"] is None


@pytest.mark.asyncio
async def test_generate_suggestions_invalid_session(session_manager):
    """Non-existent session raises ValueError."""
    agent = OrchestratorAgent(session_manager=session_manager)

    with pytest.raises(ValueError, match="not found"):
        await agent.generate_suggestions("nonexistent")


@pytest.mark.asyncio
@patch("agents.orchestrator.OpenAI")
async def test_generate_suggestions_uses_rewrite_model(MockOpenAI, session_manager):
    """Suggestions should use the rewrite_model (gpt-4o-mini), not the main model."""
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content='{"suggestions": []}'))]
    )
    MockOpenAI.return_value = mock_client

    agent = OrchestratorAgent(session_manager=session_manager)
    session_id = session_manager.create_session()
    df = pd.DataFrame({"x": [1, 2, 3]})
    session_manager.store_dataframe(session_id, "test", df)

    await agent.generate_suggestions(session_id)

    call_kwargs = mock_client.chat.completions.create.call_args
    assert call_kwargs.kwargs["model"] == "gpt-4o-mini"
    assert call_kwargs.kwargs["response_format"] == {"type": "json_object"}


@pytest.mark.asyncio
@patch("agents.orchestrator.OpenAI")
async def test_generate_suggestions_includes_chat_context(MockOpenAI, session_manager):
    """Recent chat messages should be included in the prompt."""
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content='{"suggestions": []}'))]
    )
    MockOpenAI.return_value = mock_client

    agent = OrchestratorAgent(session_manager=session_manager)
    session_id = session_manager.create_session()
    df = pd.DataFrame({"x": [1, 2, 3]})
    session_manager.store_dataframe(session_id, "test", df)

    # Add some messages to the session
    session_manager.add_message(session_id, "user", "Show me revenue trends")
    session_manager.add_message(session_id, "assistant", "Here are the revenue trends...")

    await agent.generate_suggestions(session_id)

    # The messages content should appear in the prompt sent to OpenAI
    call_args = mock_client.chat.completions.create.call_args
    messages = call_args.kwargs["messages"]
    user_msg_content = messages[-1]["content"]
    assert "revenue trends" in user_msg_content.lower()


@pytest.mark.asyncio
@patch("agents.orchestrator.OpenAI")
async def test_generate_suggestions_full_overview_always_last(MockOpenAI, session_manager):
    """Full overview card should always be appended as the last item."""
    mock_client = MagicMock()
    # LLM returns suggestions that already include a "Full overview" — ours should still be last
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content=json.dumps({
            "suggestions": [
                {"title": "Trend analysis", "description": "Look at trends"},
            ]
        })))]
    )
    MockOpenAI.return_value = mock_client

    agent = OrchestratorAgent(session_manager=session_manager)
    session_id = session_manager.create_session()
    df = pd.DataFrame({"a": [1], "b": [2]})
    session_manager.store_dataframe(session_id, "data", df)

    result = await agent.generate_suggestions(session_id)

    last = result["suggestions"][-1]
    assert last["title"] == "Full overview"
    assert last["description"] == "Comprehensive analysis of all dimensions"


@pytest.mark.asyncio
@patch("agents.orchestrator.OpenAI")
async def test_generate_suggestions_preview_column_info(MockOpenAI, session_manager):
    """Preview column_info includes name and dtype for each column."""
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content='{"suggestions": []}'))]
    )
    MockOpenAI.return_value = mock_client

    agent = OrchestratorAgent(session_manager=session_manager)
    session_id = session_manager.create_session()
    df = pd.DataFrame({
        "name": ["Alice", "Bob"],
        "age": [30, 25],
        "score": [95.5, 88.0],
    })
    session_manager.store_dataframe(session_id, "people", df)

    result = await agent.generate_suggestions(session_id)

    preview = result["preview"]
    assert preview["rows"] == 2
    assert preview["columns"] == 3
    dtypes = {c["name"]: c["dtype"] for c in preview["column_info"]}
    assert "name" in dtypes
    assert "age" in dtypes
    assert "score" in dtypes


@pytest.mark.asyncio
@patch("agents.orchestrator.OpenAI")
async def test_generate_suggestions_prompt_includes_sample_values(MockOpenAI, session_manager):
    """The prompt sent to the LLM should include sample values from the data."""
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content='{"suggestions": []}'))]
    )
    MockOpenAI.return_value = mock_client

    agent = OrchestratorAgent(session_manager=session_manager)
    session_id = session_manager.create_session()
    df = pd.DataFrame({"city": ["London", "Paris", "Tokyo", "Berlin", "Rome"]})
    session_manager.store_dataframe(session_id, "cities", df)

    await agent.generate_suggestions(session_id)

    call_args = mock_client.chat.completions.create.call_args
    messages = call_args.kwargs["messages"]
    user_msg = messages[-1]["content"]
    # At least some sample values should be present
    assert "London" in user_msg or "Paris" in user_msg or "Tokyo" in user_msg


@pytest.mark.asyncio
@patch("agents.orchestrator.OpenAI")
async def test_generate_suggestions_text_file_no_preview(MockOpenAI, session_manager):
    """Text files (non-pickle) should result in no preview but suggestions still work."""
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content=json.dumps({
            "suggestions": [{"title": "Summarize", "description": "Summarize the document"}]
        })))]
    )
    MockOpenAI.return_value = mock_client

    agent = OrchestratorAgent(session_manager=session_manager)
    session_id = session_manager.create_session()

    # Store a text file (like PPT/PDF text extraction)
    data_dir = session_manager.get_data_dir(session_id)
    text_path = os.path.join(data_dir, "slides.txt")
    with open(text_path, "w") as f:
        f.write("Slide 1: Introduction\nSlide 2: Data")
    state = session_manager.get_session(session_id)
    state.dataframe_paths["slides"] = text_path

    result = await agent.generate_suggestions(session_id)

    # Suggestions should still come through (with Full overview appended)
    assert len(result["suggestions"]) == 2
    assert result["suggestions"][-1]["title"] == "Full overview"
    # Preview should be None since it's a text file, not a pickle
    assert result["preview"] is None


# ---------------------------------------------------------------------------
# API endpoint tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_suggest_endpoint_404_for_unknown_session():
    """POST /api/suggest/{session_id} returns 404 for unknown sessions."""
    from httpx import AsyncClient, ASGITransport
    from main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/suggest/nonexistent")
    assert response.status_code == 404


@pytest.mark.asyncio
@patch("agents.orchestrator.OpenAI")
async def test_suggest_endpoint_returns_suggestions(MockOpenAI):
    """POST /api/suggest/{session_id} returns suggestions for a valid session with data."""
    from httpx import AsyncClient, ASGITransport
    from main import app, session_manager, orchestrator

    suggestions_json = json.dumps({
        "suggestions": [
            {"title": "Analyze trends", "description": "Look at trends over time"}
        ]
    })
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content=suggestions_json))]
    )
    MockOpenAI.return_value = mock_client

    session_id = session_manager.create_session()
    df = pd.DataFrame({"x": [1, 2, 3], "y": [4, 5, 6]})
    session_manager.store_dataframe(session_id, "test_data", df)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(f"/api/suggest/{session_id}")

    assert response.status_code == 200
    data = response.json()
    assert "suggestions" in data
    assert "preview" in data
    assert data["suggestions"][-1]["title"] == "Full overview"
