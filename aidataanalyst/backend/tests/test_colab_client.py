import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from colab.client import ColabMCPClient


@pytest.fixture
def client():
    """Return a fresh, unconnected ColabMCPClient."""
    return ColabMCPClient()


@pytest.mark.asyncio
async def test_connect_initializes_session(client):
    """connect() should spawn stdio_client, create a ClientSession, and call initialize()."""
    mock_read = MagicMock()
    mock_write = MagicMock()

    # Build the mock async context manager for stdio_client
    mock_stdio_cm = AsyncMock()
    mock_stdio_cm.__aenter__ = AsyncMock(return_value=(mock_read, mock_write))
    mock_stdio_cm.__aexit__ = AsyncMock(return_value=False)

    # Build the mock async context manager for ClientSession
    mock_session = AsyncMock()
    mock_session.initialize = AsyncMock()

    mock_session_cm = AsyncMock()
    mock_session_cm.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session_cm.__aexit__ = AsyncMock(return_value=False)

    with patch("colab.client.stdio_client", return_value=mock_stdio_cm) as mock_stdio_fn, \
         patch("colab.client.ClientSession", return_value=mock_session_cm):

        await client.connect()

        # stdio_client was called with StdioServerParameters
        mock_stdio_fn.assert_called_once()
        args = mock_stdio_fn.call_args
        server_params = args[0][0]
        assert server_params.command == "uvx"
        assert server_params.args == ["colab-mcp"]

        # Session was initialized
        mock_session.initialize.assert_awaited_once()

        # Client reports as connected
        assert client.connected is True


@pytest.mark.asyncio
async def test_execute_code_returns_content(client):
    """execute_code() should call the runtime_execute_code tool and return content list."""
    mock_text_content = MagicMock()
    mock_text_content.type = "text"
    mock_text_content.text = "Hello, Colab!"

    mock_result = MagicMock()
    mock_result.content = [mock_text_content]

    mock_session = AsyncMock()
    mock_session.call_tool = AsyncMock(return_value=mock_result)

    # Directly set the session to simulate a connected state
    client._session = mock_session

    content = await client.execute_code("print('Hello, Colab!')")

    mock_session.call_tool.assert_awaited_once_with(
        "runtime_execute_code",
        arguments={"code": "print('Hello, Colab!')"},
    )
    assert len(content) == 1
    assert content[0].text == "Hello, Colab!"


@pytest.mark.asyncio
async def test_execute_code_raises_when_not_connected(client):
    """execute_code() should raise RuntimeError when not connected."""
    assert client.connected is False
    with pytest.raises(RuntimeError, match="Not connected"):
        await client.execute_code("print('fail')")


@pytest.mark.asyncio
async def test_disconnect_cleans_up(client):
    """disconnect() should exit both context managers and reset state."""
    mock_stdio_cm = AsyncMock()
    mock_stdio_cm.__aexit__ = AsyncMock(return_value=False)

    mock_session_cm = AsyncMock()
    mock_session_cm.__aexit__ = AsyncMock(return_value=False)

    # Simulate a connected state by setting internal attributes
    client._stdio_context = mock_stdio_cm
    client._session_context = mock_session_cm
    client._session = AsyncMock()
    client._read = MagicMock()
    client._write = MagicMock()

    await client.disconnect()

    mock_session_cm.__aexit__.assert_awaited_once_with(None, None, None)
    mock_stdio_cm.__aexit__.assert_awaited_once_with(None, None, None)
    assert client.connected is False
    assert client._stdio_context is None
    assert client._session_context is None
    assert client._read is None
    assert client._write is None


@pytest.mark.asyncio
async def test_disconnect_when_not_connected(client):
    """disconnect() on an unconnected client should be a safe no-op."""
    await client.disconnect()
    assert client.connected is False
