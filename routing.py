"""Explicit synthetic routes; no production credentials or endpoints."""
from http_adapter import HttpAdapter
from stdio_adapter import StdioAdapter
from typing import Literal
from pydantic import BaseModel

Backend = Literal["ssh", "memory", "backtest"]

class BackendStatus(BaseModel):
    backend: Backend
    mode: Literal["synthetic"] = "synthetic"
    upstream_connected: Literal[False] = False


def route_status(backend: Backend) -> BackendStatus:
    return BackendStatus(backend=backend)


async def forward_status(backend: Backend) -> BackendStatus:
    if backend == "ssh":
        result = await StdioAdapter().call_tool("workspace_status", {})
        expected = {"workspace": "wanusada", "synthetic": True}
    elif backend in ("memory", "backtest"):
        result = await HttpAdapter("http://127.0.0.1:8871/mcp").call_tool("service_status", {"backend": backend})
        expected = {"backend": backend, "synthetic": True}
    else:
        raise ValueError("Unknown backend")
    if result.isError or result.structuredContent != expected:
        raise RuntimeError("Synthetic backend response rejected")
    return route_status(backend)
