import time
import unittest
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from oauth_verifier import JWTVerifier

class OAuthVerifierTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.verifier = JWTVerifier(issuer="https://issuer.invalid",
                                    audience="https://gateway.invalid/mcp",
                                    public_key=self.key.public_key())
        self.claims = dict(iss="https://issuer.invalid", aud="https://gateway.invalid/mcp",
                           exp=int(time.time())+300, sub="synthetic-user",
                           client_id="synthetic-client", scope="gateway:read")

    def token(self, claims=None, key=None, typ="at+jwt"):
        return jwt.encode(self.claims if claims is None else claims,
                          key or self.key, algorithm="RS256", headers={"typ": typ})

    async def test_valid(self):
        result = await self.verifier.verify_token(self.token())
        self.assertIsNotNone(result)
        self.assertEqual(result.client_id, "synthetic-client")

    async def test_invalid_claims(self):
        for field, value in [("iss", "wrong"), ("aud", "wrong"), ("exp", 1),
                             ("scope", "other"), ("sub", None), ("client_id", "")]:
            with self.subTest(field=field):
                self.assertIsNone(await self.verifier.verify_token(self.token(dict(self.claims, **{field: value}))))
        for field in self.claims:
            claims = dict(self.claims)
            del claims[field]
            with self.subTest(missing=field):
                self.assertIsNone(await self.verifier.verify_token(self.token(claims)))

    async def test_invalid_signature_type_algorithm(self):
        other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        for token in [self.token(key=other), self.token(typ="JWT"), "malformed", "",
                      jwt.encode(self.claims, "synthetic-secret", algorithm="HS256", headers={"typ":"at+jwt"})]:
            self.assertIsNone(await self.verifier.verify_token(token))
