"""M2 resource metadata prototype: reject every token until verifier exists."""
from mcp.server.auth.provider import TokenVerifier, AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP
from pydantic import AnyHttpUrl

class DenyAllVerifier(TokenVerifier):
    async def verify_token(self, token: str) -> AccessToken | None:
        return None

mcp = FastMCP("MCP Gateway OAuth Prototype", host="127.0.0.1", port=8872,
              stateless_http=True, json_response=True,
              token_verifier=DenyAllVerifier(),
              auth=AuthSettings(issuer_url=AnyHttpUrl("https://issuer.example.invalid"),
                                resource_server_url=AnyHttpUrl("http://127.0.0.1:8872/mcp"),
                                required_scopes=["gateway.read"]))

@mcp.tool()
def gateway_status() -> str:
    return "synthetic"

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
