"""Offline JWT access-token validation; no production issuer configured."""
import asyncio
import jwt
from mcp.server.auth.provider import AccessToken, TokenVerifier

MAX_JWKS_WORKERS = 8
MAX_JWKS_WAIT_SECONDS = 8

class JWTVerifier(TokenVerifier):
    def __init__(self, *, issuer: str, audience: str, public_key=None, jwks_client=None,
                 allowed_subject=None, allowed_client_id=None):
        if (public_key is None) == (jwks_client is None):
            raise ValueError("Exactly one trusted key source required")
        pins = (allowed_subject, allowed_client_id)
        if jwks_client is not None or any(value is not None for value in pins):
            if not all(isinstance(value, str) and value.strip() for value in pins):
                raise ValueError("Exact owner subject and OAuth client ID required")
        self.allowed_subject = allowed_subject
        self.allowed_client_id = allowed_client_id
        self.jwks_client = jwks_client
        self.issuer = issuer
        self.audience = audience
        self.public_key = public_key
        self._jwks_inflight = 0

    async def _resolve_key(self, token):
        if self._jwks_inflight >= MAX_JWKS_WORKERS:
            raise jwt.PyJWKClientError("JWKS lookup capacity reached")
        self._jwks_inflight += 1
        try:
            async with asyncio.timeout(MAX_JWKS_WAIT_SECONDS):
                return (await self.jwks_client.get_signing_key_from_jwt(token)).key
        finally:
            self._jwks_inflight -= 1

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            header = jwt.get_unverified_header(token)
            if header.get("typ") not in ("at+jwt", "application/at+jwt"):
                return None
            if header.get("alg") != "RS256":
                return None
            key = self.public_key
            if self.jwks_client is not None:
                if not isinstance(header.get("kid"), str) or not header["kid"]:
                    return None
                key = await self._resolve_key(token)
            claims = jwt.decode(token, key, algorithms=["RS256"],
                                issuer=self.issuer, audience=self.audience,
                                options={"require": ["iss", "aud", "exp", "sub", "client_id", "scope"]})
            if not isinstance(claims["sub"], str) or not claims["sub"]:
                return None
            scope = claims["scope"]
            client = claims["client_id"]
            if not isinstance(scope, str) or not isinstance(client, str) or not client:
                return None
            if self.allowed_subject is not None and (
                    claims["sub"] != self.allowed_subject or client != self.allowed_client_id):
                return None
            scopes = scope.split()
            if "gateway:read" not in scopes:
                return None
            return AccessToken(token=token, client_id=client, scopes=scopes,
                               expires_at=int(claims["exp"]))
        except (jwt.PyJWTError, ValueError, TypeError, OverflowError, TimeoutError):
            return None
