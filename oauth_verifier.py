"""Offline JWT access-token validation; no production issuer configured."""
import asyncio
import jwt
from mcp.server.auth.provider import AccessToken, TokenVerifier

class JWTVerifier(TokenVerifier):
    def __init__(self, *, issuer: str, audience: str, public_key=None, jwks_client=None):
        if (public_key is None) == (jwks_client is None):
            raise ValueError("Exactly one trusted key source required")
        self.jwks_client = jwks_client
        self.issuer = issuer
        self.audience = audience
        self.public_key = public_key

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
                key = (await asyncio.to_thread(self.jwks_client.get_signing_key_from_jwt, token)).key
            claims = jwt.decode(token, key, algorithms=["RS256"],
                                issuer=self.issuer, audience=self.audience,
                                options={"require": ["iss", "aud", "exp", "sub", "client_id", "scope"]})
            if not isinstance(claims["sub"], str) or not claims["sub"]:
                return None
            scope = claims["scope"]
            client = claims["client_id"]
            if not isinstance(scope, str) or not isinstance(client, str) or not client:
                return None
            scopes = scope.split()
            if "gateway:read" not in scopes:
                return None
            return AccessToken(token=token, client_id=client, scopes=scopes,
                               expires_at=int(claims["exp"]))
        except (jwt.PyJWTError, ValueError, TypeError, OverflowError):
            return None
