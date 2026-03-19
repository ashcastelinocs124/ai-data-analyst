import asyncio
import base64
import json
import logging
import os
import uuid
from typing import Any

from models.schemas import ExecutionResult

logger = logging.getLogger(__name__)


class ColabExecutor:
    """Executes code via an injected MCP client and parses Colab kernel outputs.

    The Colab MCP server returns results as TextContent items where the ``.text``
    field contains a JSON array of Jupyter kernel output objects.  Each object has
    an ``output_type`` (``"stream"``, ``"display_data"``, ``"execute_result"``,
    ``"error"``) and type-specific payload fields.

    PNG images embedded in ``display_data`` outputs are decoded from base64 and
    persisted to *chart_dir*.
    """

    def __init__(self, client: Any, chart_dir: str, timeout: int = 60) -> None:
        self._client = client
        self._chart_dir = chart_dir
        self.timeout = timeout

    def _parse_kernel_outputs(self, raw_items: list) -> tuple[list[str], list[str], list[str]]:
        """Parse MCP result items into stdout lines, stderr lines, and chart paths.

        The Colab MCP server wraps kernel outputs as a JSON string inside a
        TextContent(type="text", text="[...]") object.
        """
        stdout_parts: list[str] = []
        stderr_parts: list[str] = []
        chart_paths: list[str] = []

        for item in raw_items:
            text = getattr(item, "text", None)
            if text is None:
                continue

            # Try to parse the text as a JSON array of kernel outputs
            try:
                kernel_outputs = json.loads(text)
            except (json.JSONDecodeError, TypeError):
                # Not JSON — treat as plain text stdout
                stdout_parts.append(text)
                continue

            if not isinstance(kernel_outputs, list):
                stdout_parts.append(text)
                continue

            for output in kernel_outputs:
                output_type = output.get("output_type", "")

                if output_type == "stream":
                    stream_text = output.get("text", "")
                    if output.get("name") == "stderr":
                        stderr_parts.append(stream_text)
                    else:
                        stdout_parts.append(stream_text)

                elif output_type in ("display_data", "execute_result"):
                    data = output.get("data", {})
                    # Extract PNG image if present
                    if "image/png" in data:
                        b64_png = data["image/png"]
                        image_bytes = base64.b64decode(b64_png)
                        filename = f"chart_{uuid.uuid4().hex[:8]}.png"
                        path = os.path.join(self._chart_dir, filename)
                        os.makedirs(self._chart_dir, exist_ok=True)
                        with open(path, "wb") as f:
                            f.write(image_bytes)
                        chart_paths.append(path)
                    # Also capture text/plain representation
                    if "text/plain" in data:
                        stdout_parts.append(data["text/plain"])

                elif output_type == "error":
                    ename = output.get("ename", "Error")
                    evalue = output.get("evalue", "")
                    traceback_lines = output.get("traceback", [])
                    stderr_parts.append(f"{ename}: {evalue}")
                    if traceback_lines:
                        stderr_parts.extend(traceback_lines)

        return stdout_parts, stderr_parts, chart_paths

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

        stdout_parts, stderr_parts, chart_paths = self._parse_kernel_outputs(outputs)

        # If there are error outputs, mark as failure
        success = len(stderr_parts) == 0

        return ExecutionResult(
            success=success,
            stdout="\n".join(stdout_parts),
            stderr="\n".join(stderr_parts),
            chart_paths=chart_paths,
        )
