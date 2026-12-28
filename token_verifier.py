"""JWT access-token verifier for a configured issuer; no token issuance."""
import jwt
from mcp.server.auth.provider import AccessToken, TokenVerifier


class JwtVerifier(TokenVerifier):
    def __init__(self, public_key, issuer: str, audience: str):
        self.key = public_key
        self.issuer = issuer
        self.audience = audience

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            claims = jwt.decode(token, self.key, algorithms=["RS256"],
                                issuer=self.issuer, audience=self.audience,
                                options={"require": ["iss", "aud", "exp", "sub", "client_id", "scope"]})
            if jwt.get_unverified_header(token).get("typ") not in ("at+jwt", "application/at+jwt"):
                return None
            if not all(isinstance(claims[k], str) and claims[k].strip() for k in ("sub", "client_id", "scope")):
                return None
            if type(claims["exp"]) is not int:
                return None
            scopes = claims["scope"].split()
            if "gateway.read" not in scopes:
                return None
            return AccessToken(token=token, client_id=claims["client_id"], scopes=scopes, expires_at=claims["exp"])
        except (jwt.PyJWTError, ValueError, TypeError):
            return None
