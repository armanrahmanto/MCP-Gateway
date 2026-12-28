from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel

mcp = FastMCP("Synthetic SSH")

class WorkspaceStatus(BaseModel):
    workspace: str
    synthetic: bool = True

@mcp.tool()
def workspace_status() -> WorkspaceStatus:
    """Synthetic workspace status only."""
    return WorkspaceStatus(workspace="wanusada")

if __name__ == "__main__":
    mcp.run(transport="stdio")
