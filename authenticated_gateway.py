"""Isolated OAuth resource server; loopback only, synthetic tools."""
import os
from pathlib import Path
from urllib.parse import urlsplit
from mcp.server.fastmcp import FastMCP
from mcp.server.auth.settings import AuthSettings
from oauth_verifier import JWTVerifier
from gateway import gateway_status, backend_status

def build_gateway(issuer: str, resource: str, public_key):
    for url in (issuer, resource):
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.fragment:
            raise ValueError("HTTPS issuer and resource required")
    server = FastMCP("MCP Gateway OAuth Synthetic", host="127.0.0.1", port=8871,
                     stateless_http=True, json_response=True,
                     auth=AuthSettings(issuer_url=issuer, resource_server_url=resource,
                                       required_scopes=["gateway:read"]),
                     token_verifier=JWTVerifier(issuer=issuer, audience=resource, public_key=public_key))
    server.tool()(gateway_status)
    server.tool()(backend_status)
    return server

if __name__ == "__main__":
    build_gateway(os.environ["GATEWAY_ISSUER"], os.environ["GATEWAY_RESOURCE"],
                  Path(os.environ["GATEWAY_PUBLIC_KEY_FILE"]).read_text()).run(transport="streamable-http")
