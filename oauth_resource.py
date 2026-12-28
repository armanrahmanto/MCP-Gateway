"""Loopback OAuth prototype; default deny-all, optional synthetic public key."""
import os
from pathlib import Path
from token_verifier import JwtVerifier
from mcp.server.auth.provider import TokenVerifier, AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP
from pydantic import AnyHttpUrl

class DenyAllVerifier(TokenVerifier):
    async def verify_token(self, token: str) -> AccessToken | None:
        return None

ISSUER = "https://issuer.example.invalid/"
RESOURCE = "http://127.0.0.1:8872/mcp"
key_path = os.environ.get("GATEWAY_SYNTHETIC_PUBLIC_KEY")
verifier = JwtVerifier(Path(key_path).read_bytes(), ISSUER, RESOURCE) if key_path else DenyAllVerifier()

mcp = FastMCP("MCP Gateway OAuth Prototype", host="127.0.0.1", port=8872,
              stateless_http=True, json_response=True,
              token_verifier=verifier,
              auth=AuthSettings(issuer_url=AnyHttpUrl(ISSUER),
                                resource_server_url=AnyHttpUrl(RESOURCE),
                                required_scopes=["gateway.read"]))

@mcp.tool()
def gateway_status() -> str:
    return "synthetic"

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
