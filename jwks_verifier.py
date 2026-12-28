"""Trusted JWKS source; no token-controlled URL or algorithm."""
import asyncio
from urllib.parse import urlsplit
import jwt
from token_verifier import JwtVerifier
from mcp.server.auth.provider import TokenVerifier, AccessToken

class JwksVerifier(TokenVerifier):
    def __init__(self, jwks_url: str, issuer: str, audience: str):
        url = urlsplit(jwks_url)
        if url.scheme != "https" or not url.hostname or url.username or url.password or url.fragment or url.query:
            raise ValueError("Trusted HTTPS JWKS URL required")
        self.client = jwt.PyJWKClient(jwks_url, cache_keys=False, lifespan=300, timeout=3)
        self.issuer = issuer
        self.audience = audience
        self.lock = asyncio.Lock()

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            header = jwt.get_unverified_header(token)
            if header.get("alg") != "RS256" or header.get("typ") not in ("at+jwt", "application/at+jwt"):
                return None
            if not isinstance(header.get("kid"), str) or not header["kid"] or len(header["kid"]) > 256:
                return None
            async with self.lock:
                key = await asyncio.to_thread(self.client.get_signing_key_from_jwt, token)
            if key.algorithm_name != "RS256":
                return None
            return await JwtVerifier(key.key, self.issuer, self.audience).verify_token(token)
        except (jwt.PyJWTError, ValueError, TypeError, OSError):
            return None
