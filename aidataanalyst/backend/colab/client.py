"""MCP client wrapper for the colab-mcp server.

Spawns colab-mcp as a subprocess via uvx and communicates over stdio
using the MCP Python SDK.
"""

from __future__ import annotations

import os

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class ColabMCPClient:
    """Async wrapper around a colab-mcp subprocess managed via MCP stdio transport."""

    def __init__(self) -> None:
        self._session: ClientSession | None = None
        self._stdio_context = None
        self._session_context = None
        self._read = None
        self._write = None

    @property
    def connected(self) -> bool:
        """Return True if the MCP session is active."""
        return self._session is not None

    async def connect(self) -> None:
        """Spawn the colab-mcp subprocess and establish an MCP session."""
        server_params = StdioServerParameters(
            command="uvx",
            args=[
                "--from", "git+https://github.com/googlecolab/colab-mcp",
                "colab-mcp",
                "--enable-runtime",
                "--client-oauth-config", os.environ.get(
                    "COLAB_MCP_OAUTH_CONFIG",
                    os.path.expanduser("~/.config/colab-mcp/colab-mcp-oauth-config.json"),
                ),
            ],
            env={"OAUTHLIB_RELAX_TOKEN_SCOPE": "1"},
        )

        self._stdio_context = stdio_client(server_params)
        self._read, self._write = await self._stdio_context.__aenter__()

        self._session_context = ClientSession(self._read, self._write)
        self._session = await self._session_context.__aenter__()

        await self._session.initialize()

    async def execute_code(self, code: str) -> list:
        """Execute code on the Colab runtime via the MCP tool.

        Args:
            code: Python code string to execute remotely.

        Returns:
            List of content items from the MCP tool result.

        Raises:
            RuntimeError: If the client is not connected.
        """
        if self._session is None:
            raise RuntimeError("Not connected. Call connect() first.")

        result = await self._session.call_tool(
            "runtime_execute_code",
            arguments={"code": code},
        )
        return result.content

    async def disconnect(self) -> None:
        """Shut down the MCP session and the colab-mcp subprocess."""
        if self._session_context is not None:
            await self._session_context.__aexit__(None, None, None)
            self._session_context = None
            self._session = None

        if self._stdio_context is not None:
            await self._stdio_context.__aexit__(None, None, None)
            self._stdio_context = None
            self._read = None
            self._write = None
