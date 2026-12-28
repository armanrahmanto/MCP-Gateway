import time
import unittest
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from token_verifier import JwtVerifier

class TokenTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.verifier = JwtVerifier(self.key.public_key(), "https://issuer.example.invalid", "https://gateway.example.invalid/mcp")
        self.claims = {"iss": self.verifier.issuer, "aud": self.verifier.audience, "exp": int(time.time()) + 60, "sub": "synthetic-user", "client_id": "synthetic-client", "scope": "gateway.read"}

    def sign(self, claims, key=None, typ="at+jwt"):
        return jwt.encode(claims, key or self.key, algorithm="RS256", headers={"typ": typ})

    async def test_valid(self):
        result = await self.verifier.verify_token(self.sign(self.claims))
        self.assertIsNotNone(result)
        self.assertEqual(result.client_id, "synthetic-client")
        self.assertEqual(result.scopes, ["gateway.read"])

    async def test_invalid(self):
        for field, value in (("iss", "wrong"), ("aud", "wrong"), ("exp", 1), ("nbf", int(time.time()) + 3600), ("scope", "other"), ("client_id", ""), ("sub", "")):
            with self.subTest(field=field):
                self.assertIsNone(await self.verifier.verify_token(self.sign(dict(self.claims, **{field: value}))))
        for field in self.claims:
            claims = dict(self.claims)
            del claims[field]
            self.assertIsNone(await self.verifier.verify_token(self.sign(claims)))
        other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.assertIsNone(await self.verifier.verify_token(self.sign(self.claims, other)))
        self.assertIsNone(await self.verifier.verify_token(self.sign(self.claims, typ="JWT")))
        self.assertIsNone(await self.verifier.verify_token(jwt.encode(self.claims, "synthetic-secret", algorithm="HS256")))
        self.assertIsNone(await self.verifier.verify_token("malformed"))
