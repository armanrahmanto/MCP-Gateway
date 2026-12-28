"""Loopback OAuth prototype; default deny-all, optional synthetic public key."""
import os
from pathlib import Path
from urllib.parse import urlsplit
from jwks_verifier import JwksVerifier
from token_verifier import JwtVerifier
from mcp.server.auth.provider import TokenVerifier, AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP
from pydantic import AnyHttpUrl

class DenyAllVerifier(TokenVerifier):
    async def verify_token(self, token: str) -> AccessToken | None:
        return None

def configure(env):
    issuer = env.get("GATEWAY_ISSUER")
    resource = env.get("GATEWAY_RESOURCE")
    jwks = env.get("GATEWAY_JWKS_URL")
    key_path = env.get("GATEWAY_SYNTHETIC_PUBLIC_KEY")
    if any((issuer, resource, jwks)):
        if not all((issuer, resource, jwks)) or key_path:
            raise ValueError("Complete JWKS configuration required; modes cannot be mixed")
        for value in (issuer, resource, jwks):
            url = urlsplit(value)
            if url.scheme != "https" or not url.hostname or url.username or url.password or url.query or url.fragment:
                raise ValueError("HTTPS configuration required")
        if urlsplit(resource).path != "/mcp":
            raise ValueError("Resource must identify /mcp")
        return issuer, resource, JwksVerifier(jwks, issuer, resource)
    issuer = "https://issuer.example.invalid/"
    resource = "http://127.0.0.1:8872/mcp"
    verifier = JwtVerifier(Path(key_path).read_bytes(), issuer, resource) if key_path else DenyAllVerifier()
    return issuer, resource, verifier

ISSUER, RESOURCE, verifier = configure(os.environ)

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
