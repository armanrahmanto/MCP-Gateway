from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel
from typing import Literal

mcp = FastMCP("Synthetic HTTP backend", host="127.0.0.1", port=8871, stateless_http=True, json_response=True)

class Status(BaseModel):
    backend: Literal["memory", "backtest"]
    synthetic: Literal[True] = True

@mcp.tool()
def service_status(backend: Literal["memory", "backtest"]) -> Status:
    return Status(backend=backend)

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
