import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import asyncio
import base64
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from colab.executor import ColabExecutor
from sandbox.executor import ExecutionResult


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_text_output(text: str) -> SimpleNamespace:
    return SimpleNamespace(type="text", text=text)


def _make_image_output(data_bytes: bytes, mime: str = "image/png") -> SimpleNamespace:
    return SimpleNamespace(
        type="image",
        mimeType=mime,
        data=base64.b64encode(data_bytes).decode(),
    )


# A minimal valid PNG (1x1 transparent pixel) for tests that check file I/O.
_TINY_PNG = (
    b"\x89PNG\r\n\x1a\n"
    b"\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
    b"\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01"
    b"\r\n\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_text_output_parsing(tmp_path):
    """Text items should be collected into result.stdout."""
    mock_client = AsyncMock()
    mock_client.execute_code.return_value = [
        _make_text_output("Hello"),
        _make_text_output("World"),
    ]

    executor = ColabExecutor(client=mock_client, chart_dir=str(tmp_path))
    result = await executor.execute_code("print('hi')")

    assert isinstance(result, ExecutionResult)
    assert result.success is True
    assert "Hello" in result.stdout
    assert "World" in result.stdout
    assert result.stderr == ""
    assert result.chart_paths == []


@pytest.mark.asyncio
async def test_image_output_saved_as_png(tmp_path):
    """Base64-encoded PNG images should be decoded and saved to chart_dir."""
    mock_client = AsyncMock()
    mock_client.execute_code.return_value = [
        _make_image_output(_TINY_PNG),
    ]

    chart_dir = str(tmp_path / "charts")
    executor = ColabExecutor(client=mock_client, chart_dir=chart_dir)
    result = await executor.execute_code("make_chart()")

    assert result.success is True
    assert len(result.chart_paths) == 1

    saved_path = result.chart_paths[0]
    assert saved_path.startswith(chart_dir)
    assert saved_path.endswith(".png")
    assert os.path.isfile(saved_path)

    with open(saved_path, "rb") as f:
        assert f.read() == _TINY_PNG


@pytest.mark.asyncio
async def test_mixed_text_and_images(tmp_path):
    """Mixed outputs should populate both stdout and chart_paths."""
    mock_client = AsyncMock()
    mock_client.execute_code.return_value = [
        _make_text_output("summary line"),
        _make_image_output(_TINY_PNG),
        _make_text_output("done"),
    ]

    executor = ColabExecutor(client=mock_client, chart_dir=str(tmp_path))
    result = await executor.execute_code("code")

    assert result.success is True
    assert "summary line" in result.stdout
    assert "done" in result.stdout
    assert len(result.chart_paths) == 1


@pytest.mark.asyncio
async def test_non_png_image_ignored(tmp_path):
    """Images with a MIME type other than image/png should be ignored."""
    mock_client = AsyncMock()
    mock_client.execute_code.return_value = [
        SimpleNamespace(type="image", mimeType="image/jpeg", data="abc"),
    ]

    executor = ColabExecutor(client=mock_client, chart_dir=str(tmp_path))
    result = await executor.execute_code("code")

    assert result.success is True
    assert result.chart_paths == []


@pytest.mark.asyncio
async def test_exception_handling(tmp_path):
    """Exceptions from the client should be caught and returned as failures."""
    mock_client = AsyncMock()
    mock_client.execute_code.side_effect = RuntimeError("kernel crashed")

    executor = ColabExecutor(client=mock_client, chart_dir=str(tmp_path))
    result = await executor.execute_code("bad code")

    assert result.success is False
    assert "kernel crashed" in result.stderr
    assert result.stdout == ""


@pytest.mark.asyncio
async def test_timeout_handling(tmp_path):
    """A slow client should trigger a timeout with an informative message."""

    async def slow_execute(code: str) -> list:
        await asyncio.sleep(10)
        return []

    mock_client = AsyncMock()
    mock_client.execute_code.side_effect = slow_execute

    executor = ColabExecutor(client=mock_client, chart_dir=str(tmp_path), timeout=0.1)
    result = await executor.execute_code("slow code")

    assert result.success is False
    assert "timed out" in result.stderr.lower()
    assert result.stdout == ""


@pytest.mark.asyncio
async def test_empty_outputs(tmp_path):
    """An empty output list should return success with empty stdout."""
    mock_client = AsyncMock()
    mock_client.execute_code.return_value = []

    executor = ColabExecutor(client=mock_client, chart_dir=str(tmp_path))
    result = await executor.execute_code("pass")

    assert result.success is True
    assert result.stdout == ""
    assert result.chart_paths == []
