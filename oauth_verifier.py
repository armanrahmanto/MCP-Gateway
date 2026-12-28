"""Offline JWT access-token validation; no production issuer configured."""
import jwt
from mcp.server.auth.provider import AccessToken, TokenVerifier

class JWTVerifier(TokenVerifier):
    def __init__(self, *, issuer: str, audience: str, public_key: str):
        self.issuer = issuer
        self.audience = audience
        self.public_key = public_key

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            header = jwt.get_unverified_header(token)
            if header.get("typ") not in ("at+jwt", "application/at+jwt"):
                return None
            claims = jwt.decode(token, self.public_key, algorithms=["RS256"],
                                issuer=self.issuer, audience=self.audience,
                                options={"require": ["iss", "aud", "exp", "sub", "client_id", "scope"]})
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
