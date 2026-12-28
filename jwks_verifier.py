"""Trusted JWKS source; no token-controlled URL or algorithm."""
import asyncio
import json
import time
import httpx
from urllib.parse import urlsplit
import jwt
from token_verifier import JwtVerifier
from mcp.server.auth.provider import TokenVerifier, AccessToken

class BoundedJwkClient(jwt.PyJWKClient):
    def __init__(self, url):
        super().__init__(url, cache_keys=False, lifespan=300, timeout=3)
        self.next_fetch = 0.0

    def fetch_data(self):
        now = time.monotonic()
        if now < self.next_fetch:
            raise jwt.PyJWKClientConnectionError("JWKS refresh throttled")
        self.next_fetch = now + 5
        try:
            with httpx.Client(timeout=3, follow_redirects=False, trust_env=False) as client:
                with client.stream("GET", self.uri, headers={"Accept": "application/json"}) as response:
                    response.raise_for_status()
                    data = bytearray()
                    for chunk in response.iter_bytes():
                        data.extend(chunk)
                        if len(data) > 65536 or time.monotonic() > now + 5:
                            raise ValueError("JWKS response limit exceeded")
            result = json.loads(data)
            if not isinstance(result, dict) or not isinstance(result.get("keys"), list) or not result["keys"] or len(result["keys"]) > 64:
                raise ValueError("Invalid JWKS")
            self.jwk_set_cache.put(result)
            return result
        except (httpx.HTTPError, jwt.PyJWTError, ValueError, OSError) as exc:
            raise jwt.PyJWKClientConnectionError("JWKS fetch failed") from exc


class JwksVerifier(TokenVerifier):
    def __init__(self, jwks_url: str, issuer: str, audience: str):
        url = urlsplit(jwks_url)
        if url.scheme != "https" or not url.hostname or url.username or url.password or url.fragment or url.query:
            raise ValueError("Trusted HTTPS JWKS URL required")
        self.client = BoundedJwkClient(jwks_url)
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
