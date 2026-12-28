"""Isolated synthetic transport; never expose publicly before M2."""
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel

class GatewayStatus(BaseModel):
    status: str
    mode: str
    upstream_connected: bool


mcp = FastMCP("MCP Gateway Synthetic", host="127.0.0.1", port=8870,
              stateless_http=True, json_response=True)

@mcp.tool()
def gateway_status() -> GatewayStatus:
    """Return synthetic gateway status; no upstream access."""
    return GatewayStatus(status="ok", mode="synthetic", upstream_connected=False)

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
