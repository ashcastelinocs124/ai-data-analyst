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
@patch("agents.orchestrator.SandboxAgent")
async def test_orchestrator_handle_upload(MockSandboxAgent, session_manager):
    mock_instance = MagicMock()
    mock_instance.analyze = AsyncMock(return_value=AnalysisResult(
        summary="Found 3 rows", steps=[], chart_paths=[]
    ))
    MockSandboxAgent.return_value = mock_instance

    agent = OrchestratorAgent(session_manager=session_manager)
    session_id = session_manager.create_session()
    # Store a dataframe so handle_upload proceeds past the empty-files check
    df = pd.DataFrame({"a": [1, 2, 3]})
    session_manager.store_dataframe(session_id, "test_data", df)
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
