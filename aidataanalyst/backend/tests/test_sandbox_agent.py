import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
import pandas as pd
from unittest.mock import patch, MagicMock, AsyncMock
from agents.sandbox_agent import SandboxAgent
from sandbox.executor import ExecutionResult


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


@patch("agents.sandbox_agent.openai_client")
def test_sandbox_agent_accepts_custom_executor(mock_client, data_setup):
    mock_executor = MagicMock()
    agent = SandboxAgent(
        data_files=data_setup["data_files"],
        data_dir=data_setup["data_dir"],
        chart_dir=data_setup["chart_dir"],
        executor=mock_executor,
    )
    assert agent.executor is mock_executor


@patch("agents.sandbox_agent.openai_client")
def test_colab_prompt_uses_plt_show(mock_client, data_setup):
    mock_executor = MagicMock()
    agent = SandboxAgent(
        data_files=data_setup["data_files"],
        data_dir=data_setup["data_dir"],
        chart_dir=data_setup["chart_dir"],
        executor=mock_executor,
    )
    prompt = agent._build_system_prompt()
    assert "plt.show()" in prompt
    assert "savefig" not in prompt.lower()


@pytest.mark.asyncio
@patch("agents.sandbox_agent.openai_client")
async def test_analyze_with_colab_executor(mock_openai, data_setup):
    mock_executor = AsyncMock()
    mock_executor.execute_code.return_value = ExecutionResult(
        success=True, stdout="count    3\nmean   200", stderr="", chart_paths=[]
    )

    mock_openai.chat.completions.create.side_effect = [
        MagicMock(choices=[MagicMock(message=MagicMock(content='{"action":"execute","description":"stats","code":"print(df.describe())"}'))]),
        MagicMock(choices=[MagicMock(message=MagicMock(content='{"action":"done","summary":"Analysis done.","chart_paths":[]}'))]),
    ]

    agent = SandboxAgent(
        data_files=data_setup["data_files"],
        data_dir=data_setup["data_dir"],
        chart_dir=data_setup["chart_dir"],
        executor=mock_executor,
    )

    result = await agent.analyze("Analyze this data")
    assert result.summary == "Analysis done."
    mock_executor.execute_code.assert_called_once()
    called_code = mock_executor.execute_code.call_args[0][0]
    assert "print(df.describe())" in called_code
