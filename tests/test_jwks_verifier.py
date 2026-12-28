import json
import time
import unittest
from unittest.mock import patch
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from jwks_verifier import JwksVerifier

class JwksTest(unittest.IsolatedAsyncioTestCase):
    async def test_rotation_and_failure(self):
        keys = [rsa.generate_private_key(public_exponent=65537, key_size=2048) for _ in range(2)]
        def jwk(i):
            return dict(json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(keys[i].public_key())), kid=str(i), alg="RS256", use="sig")
        verifier = JwksVerifier("https://issuer.example.invalid/jwks", "issuer", "resource")
        claims = dict(iss="issuer", aud="resource", exp=int(time.time())+60, sub="user", client_id="client", scope="gateway.read")
        def token(i):
            return jwt.encode(claims, keys[i], algorithm="RS256", headers={"kid": str(i), "typ": "at+jwt"})
        def publish(i):
            data = {"keys": [jwk(i)]}
            verifier.client.jwk_set_cache.put(data)
            return data
        with patch.object(verifier.client, "fetch_data", side_effect=lambda: publish(1)) as fetch:
            publish(0)
            self.assertIsNotNone(await verifier.verify_token(token(0)))
            self.assertIsNotNone(await verifier.verify_token(token(1)))
            self.assertEqual(fetch.call_count, 1)
            self.assertIsNone(await verifier.verify_token(token(0)))
            fetch.side_effect = jwt.PyJWKClientConnectionError("offline")
            self.assertIsNone(await verifier.verify_token(token(0)))
            self.assertIsNone(await verifier.verify_token("bad"))
    def test_untrusted_url(self):
        for url in ("http://example.invalid/jwks", "https://user@example.invalid/jwks", "https://example.invalid/jwks?x=1"):
            with self.assertRaises(ValueError):
                JwksVerifier(url, "issuer", "resource")
