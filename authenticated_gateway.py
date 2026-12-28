"""Isolated OAuth resource server; loopback only, synthetic tools."""
import os
from strict_jwks import StrictJWKClient
from pathlib import Path
from urllib.parse import urlsplit
from mcp.server.fastmcp import FastMCP
from mcp.server.auth.settings import AuthSettings
from oauth_verifier import JWTVerifier
from gateway import gateway_status, backend_status

def build_gateway(issuer: str, resource: str, public_key=None, *, jwks_url=None,
                  allowed_subject=None, allowed_client_id=None):
    if (public_key is None) == (jwks_url is None):
        raise ValueError("Exactly one trusted key source required")
    for url in (issuer, resource, *([jwks_url] if jwks_url is not None else [])):
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.fragment:
            raise ValueError("HTTPS issuer and resource required")
    jwks_client = StrictJWKClient(jwks_url, cache_keys=False, lifespan=60, timeout=5) if jwks_url else None
    server = FastMCP("MCP Gateway OAuth Synthetic", host="127.0.0.1", port=8871,
                     stateless_http=True, json_response=True,
                     auth=AuthSettings(issuer_url=issuer, resource_server_url=resource,
                                       required_scopes=["gateway:read"]),
                     token_verifier=JWTVerifier(issuer=issuer, audience=resource, public_key=public_key,
                                                jwks_client=jwks_client, allowed_subject=allowed_subject,
                                                allowed_client_id=allowed_client_id))
    server.tool()(gateway_status)
    server.tool()(backend_status)
    return server

if __name__ == "__main__":
    key_file = os.environ.get("GATEWAY_PUBLIC_KEY_FILE")
    build_gateway(os.environ["GATEWAY_ISSUER"], os.environ["GATEWAY_RESOURCE"],
                  Path(key_file).read_text() if key_file else None,
                  jwks_url=os.environ.get("GATEWAY_JWKS_URL"),
                  allowed_subject=os.environ.get("GATEWAY_ALLOWED_SUBJECT"),
                  allowed_client_id=os.environ.get("GATEWAY_ALLOWED_CLIENT_ID")).run(transport="streamable-http")
