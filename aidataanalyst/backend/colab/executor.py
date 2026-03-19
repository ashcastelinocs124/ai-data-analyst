import asyncio
import base64
import os
import uuid
from typing import Any

from sandbox.executor import ExecutionResult


class ColabExecutor:
    """Executes code via an injected MCP client and parses outputs.

    The client must expose an ``async execute_code(code: str) -> list`` method
    that returns a list of output items.  Each item is expected to have a
    ``type`` attribute (``"text"`` or ``"image"``) and, depending on type,
    ``.text`` or ``.mimeType`` / ``.data`` attributes.

    PNG images are decoded from base64 and persisted to *chart_dir*.
    """

    def __init__(self, client: Any, chart_dir: str, timeout: int = 30) -> None:
        self._client = client
        self._chart_dir = chart_dir
        self.timeout = timeout

    async def execute_code(self, code: str, **kwargs: Any) -> ExecutionResult:
        """Execute *code* via the client and return a parsed ExecutionResult."""
        try:
            outputs: list = await asyncio.wait_for(
                self._client.execute_code(code),
                timeout=self.timeout,
            )
        except asyncio.TimeoutError:
            return ExecutionResult(
                success=False,
                stdout="",
                stderr="Execution timed out",
            )
        except Exception as exc:
            return ExecutionResult(
                success=False,
                stdout="",
                stderr=str(exc),
            )

        stdout_parts: list[str] = []
        chart_paths: list[str] = []

        for item in outputs:
            if getattr(item, "type", None) == "text":
                stdout_parts.append(item.text)
            elif (
                getattr(item, "type", None) == "image"
                and getattr(item, "mimeType", None) == "image/png"
            ):
                image_bytes = base64.b64decode(item.data)
                filename = f"chart_{uuid.uuid4().hex[:8]}.png"
                path = os.path.join(self._chart_dir, filename)
                os.makedirs(self._chart_dir, exist_ok=True)
                with open(path, "wb") as f:
                    f.write(image_bytes)
                chart_paths.append(path)

        return ExecutionResult(
            success=True,
            stdout="\n".join(stdout_parts),
            stderr="",
            chart_paths=chart_paths,
        )
