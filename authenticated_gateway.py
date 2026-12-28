"""Isolated OAuth resource server; loopback only, synthetic tools."""
import os
from strict_jwks import StrictJWKClient
from pathlib import Path
from urllib.parse import urlsplit
from mcp.server.fastmcp import FastMCP
from mcp.server.auth.settings import AuthSettings
from oauth_verifier import JWTVerifier
from gateway import gateway_status

DEFAULT_PORT = 8872

def build_gateway(issuer: str, resource: str, public_key=None, *, jwks_url=None,
                  allowed_subject=None, allowed_client_id=None, port=DEFAULT_PORT):
    if type(port) is not int or not 1024 <= port <= 65535 or port in (8870, 8871):
        raise ValueError("Use a separate unprivileged pilot port, not 8870/8871")
    if (public_key is None) == (jwks_url is None):
        raise ValueError("Exactly one trusted key source required")
    for url in (issuer, resource, *([jwks_url] if jwks_url is not None else [])):
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.fragment:
            raise ValueError("HTTPS issuer, resource and JWKS endpoints required")
    if urlsplit(issuer).query or urlsplit(resource).query or urlsplit(resource).path != "/mcp":
        raise ValueError("Use an exact issuer and a resource URL ending in /mcp without query")
    jwks_client = StrictJWKClient(jwks_url, cache_keys=False, lifespan=60, timeout=5) if jwks_url else None
    auth = AuthSettings(issuer_url=issuer, resource_server_url=resource,
                        required_scopes=["gateway:read"])
    if str(auth.issuer_url) != issuer or str(auth.resource_server_url) != resource:
        raise ValueError("Use canonical issuer/resource URLs exactly as advertised")
    server = FastMCP("MCP Gateway OAuth Synthetic", host="127.0.0.1", port=port,
                     stateless_http=True, json_response=True, auth=auth,
                     token_verifier=JWTVerifier(issuer=issuer, audience=resource, public_key=public_key,
                                                jwks_client=jwks_client, allowed_subject=allowed_subject,
                                                allowed_client_id=allowed_client_id))
    server.tool()(gateway_status)
    return server

def build_from_env(env):
    key_file = env.get("GATEWAY_PUBLIC_KEY_FILE")
    return build_gateway(env["GATEWAY_ISSUER"], env["GATEWAY_RESOURCE"],
                         Path(key_file).read_text() if key_file else None,
                         jwks_url=env.get("GATEWAY_JWKS_URL"),
                         allowed_subject=env.get("GATEWAY_ALLOWED_SUBJECT"),
                         allowed_client_id=env.get("GATEWAY_ALLOWED_CLIENT_ID"),
                         port=int(env.get("GATEWAY_PORT", str(DEFAULT_PORT))))


if __name__ == "__main__":
    build_from_env(os.environ).run(transport="streamable-http")
