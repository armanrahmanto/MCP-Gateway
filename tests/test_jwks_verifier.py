import time
import unittest
from unittest.mock import Mock
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from oauth_verifier import JWTVerifier

class JWKSTest(unittest.IsolatedAsyncioTestCase):
    async def test_rotation(self):
        keys = {kid: rsa.generate_private_key(public_exponent=65537, key_size=2048)
                for kid in ("old", "new")}
        client = Mock()
        def resolve(token):
            kid = jwt.get_unverified_header(token)["kid"]
            if kid not in keys:
                raise jwt.PyJWKClientError("Unknown key")
            return Mock(key=keys[kid].public_key())
        client.get_signing_key_from_jwt.side_effect = resolve
        verifier = JWTVerifier(issuer="https://issuer.invalid/", audience="https://gateway.invalid/mcp",
                               jwks_client=client)
        claims = dict(iss=verifier.issuer, aud=verifier.audience, exp=int(time.time())+300,
                      sub="user", client_id="client", scope="gateway:read")
        def token(kid, key):
            return jwt.encode(claims, key, algorithm="RS256", headers={"typ":"at+jwt","kid":kid})
        old_token = token("old", keys["old"])
        self.assertIsNotNone(await verifier.verify_token(old_token))
        self.assertIsNotNone(await verifier.verify_token(token("new", keys["new"])))
        self.assertIsNone(await verifier.verify_token(token("unknown", keys["new"])))
        self.assertIsNone(await verifier.verify_token(token("old", keys["new"])))
        del keys["old"]
        self.assertIsNone(await verifier.verify_token(old_token))
