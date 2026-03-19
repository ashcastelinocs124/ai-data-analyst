import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest

COLAB_AVAILABLE = os.environ.get("COLAB_MCP_TEST", "0") == "1"


@pytest.mark.integration
@pytest.mark.skipif(not COLAB_AVAILABLE, reason="Set COLAB_MCP_TEST=1 to run Colab integration tests")
class TestColabIntegration:
    @pytest.mark.asyncio
    async def test_execute_print(self):
        from colab.client import ColabMCPClient

        client = ColabMCPClient()
        await client.connect()
        try:
            outputs = await client.execute_code("print('hello from colab')")
            text = "".join(getattr(o, "text", "") for o in outputs)
            assert "hello from colab" in text
        finally:
            await client.disconnect()

    @pytest.mark.asyncio
    async def test_execute_chart(self, tmp_path):
        from colab.client import ColabMCPClient
        from colab.executor import ColabExecutor

        client = ColabMCPClient()
        await client.connect()
        chart_dir = str(tmp_path / "charts")
        os.makedirs(chart_dir)
        executor = ColabExecutor(client=client, chart_dir=chart_dir)
        try:
            result = await executor.execute_code(
                "import matplotlib.pyplot as plt\nplt.plot([1,2,3],[1,4,9])\nplt.show()"
            )
            assert result.success is True
            assert len(result.chart_paths) >= 1
        finally:
            await client.disconnect()
