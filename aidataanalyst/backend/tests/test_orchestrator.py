import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
import pandas as pd
from unittest.mock import AsyncMock, patch, MagicMock
from agents.orchestrator import OrchestratorAgent
from sessions.manager import SessionManager
from models.schemas import AnalysisResult


@pytest.fixture
def session_manager(tmp_path):
    return SessionManager(base_dir=str(tmp_path))


def test_orchestrator_init(session_manager):
    agent = OrchestratorAgent(session_manager=session_manager)
    assert agent.session_manager is session_manager


@pytest.mark.asyncio
@patch("agents.orchestrator.ColabMCPClient")
@patch("agents.orchestrator.SandboxAgent")
async def test_orchestrator_handle_upload(MockSandboxAgent, mock_client_cls, session_manager):
    mock_client = AsyncMock()
    mock_client_cls.return_value = mock_client

    mock_instance = MagicMock()
    mock_instance.analyze = AsyncMock(return_value=AnalysisResult(
        summary="Found 3 rows", steps=[], chart_paths=[]
    ))
    MockSandboxAgent.return_value = mock_instance

    agent = OrchestratorAgent(session_manager=session_manager)
    agent._rewrite = AsyncMock(side_effect=lambda s, on_status=None: s)
    session_id = session_manager.create_session()
    # Store a dataframe so handle_upload proceeds past the empty-files check
    df = pd.DataFrame({"a": [1, 2, 3]})
    session_manager.store_dataframe(session_id, "test_data", df)
    result = await agent.handle_upload(session_id)
    assert result.summary == "Found 3 rows"


@pytest.mark.asyncio
@patch("agents.orchestrator.ColabMCPClient")
@patch("agents.orchestrator.SandboxAgent")
async def test_orchestrator_handle_question_with_data(MockSandboxAgent, mock_client_cls, session_manager):
    mock_client = AsyncMock()
    mock_client_cls.return_value = mock_client

    mock_instance = MagicMock()
    mock_instance.analyze = AsyncMock(return_value=AnalysisResult(
        summary="Average is 42", steps=[], chart_paths=[]
    ))
    MockSandboxAgent.return_value = mock_instance

    agent = OrchestratorAgent(session_manager=session_manager)
    agent._rewrite = AsyncMock(side_effect=lambda s, on_status=None: s)
    session_id = session_manager.create_session()
    # Store data so the question goes through SandboxAgent path
    df = pd.DataFrame({"value": [40, 42, 44]})
    session_manager.store_dataframe(session_id, "test_data", df)
    result = await agent.handle_question(session_id, "What is the average?")
    assert "42" in result.summary


@pytest.mark.asyncio
@patch("agents.orchestrator.OpenAI")
async def test_orchestrator_handle_question_without_data(MockOpenAI, session_manager):
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content="Hello! I'm your AI data analyst."))]
    )
    MockOpenAI.return_value = mock_client

    agent = OrchestratorAgent(session_manager=session_manager)
    session_id = session_manager.create_session()
    result = await agent.handle_question(session_id, "Hello")
    assert "AI data analyst" in result.summary
    assert result.chart_paths == []


@pytest.mark.asyncio
@patch("agents.orchestrator.OpenAI")
async def test_rewrite_polishes_summary(MockOpenAI, session_manager):
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content="## Executive Summary\n\nThe dataset contains 3 rows of data."))]
    )
    MockOpenAI.return_value = mock_client

    agent = OrchestratorAgent(session_manager=session_manager)
    result = await agent._rewrite("Found 3 rows raw data dump")
    assert "Executive Summary" in result
    # Verify the rewrite model was called (not the main model)
    call_kwargs = mock_client.chat.completions.create.call_args
    assert call_kwargs.kwargs["model"] == "gpt-4o-mini"


@pytest.mark.asyncio
@patch("agents.orchestrator.ColabMCPClient")
@patch("agents.sandbox_agent.openai_client")
async def test_orchestrator_creates_colab_executor(mock_openai, mock_client_cls, session_manager):
    from models.schemas import ExecutionResult

    mock_client = AsyncMock()
    mock_client.execute_code.return_value = [MagicMock(type="text", text="ok")]
    mock_client_cls.return_value = mock_client

    mock_openai.chat.completions.create.side_effect = [
        MagicMock(choices=[MagicMock(message=MagicMock(content='{"action":"done","summary":"Done.","chart_paths":[]}'))]),
    ]

    sm = session_manager
    session_id = sm.create_session()
    df = pd.DataFrame({"x": [1, 2, 3]})
    sm.store_dataframe(session_id, "test", df)

    orch = OrchestratorAgent(session_manager=sm)
    orch._rewrite = AsyncMock(side_effect=lambda s, on_status=None: s)
    result = await orch.handle_upload(session_id)
    assert result.summary == "Done."
    mock_client.connect.assert_called_once()
