"""Explicit synthetic routes; no network, subprocess or credentials."""
from typing import Literal
from pydantic import BaseModel

Backend = Literal["ssh", "memory", "backtest"]

class BackendStatus(BaseModel):
    backend: Backend
    mode: Literal["synthetic"] = "synthetic"
    upstream_connected: Literal[False] = False


def route_status(backend: Backend) -> BackendStatus:
    return BackendStatus(backend=backend)
