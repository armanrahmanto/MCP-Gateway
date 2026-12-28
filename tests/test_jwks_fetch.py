import unittest
import json
from cryptography.hazmat.primitives.asymmetric import rsa
from unittest.mock import patch
import httpx
import jwt
from jwks_verifier import BoundedJwkClient

class FetchTest(unittest.TestCase):
    def test_fetch_limits(self):
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        valid = {"keys": [dict(json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key())), kid="test", alg="RS256", use="sig")]}
        cases = [(302, b"", {"Location": "https://other.invalid/jwks"}), (200, b"x"*65537, {}), (200, b'{"keys":[]}', {}), (200, json.dumps(valid).encode(), {})]
        for status, body, headers in cases:
            calls = []
            def handler(request):
                calls.append(request.url)
                return httpx.Response(status, content=body, headers=headers)
            real_client = httpx.Client
            def factory(**kwargs):
                self.assertFalse(kwargs["follow_redirects"])
                self.assertFalse(kwargs["trust_env"])
                return real_client(transport=httpx.MockTransport(handler), **kwargs)
            jwks = BoundedJwkClient("https://issuer.example.invalid/jwks")
            with patch("jwks_verifier.httpx.Client", side_effect=factory):
                if body == json.dumps(valid).encode():
                    self.assertEqual(jwks.fetch_data(), valid)
                else:
                    with self.assertRaises(jwt.PyJWKClientConnectionError):
                        jwks.fetch_data()
                with self.assertRaises(jwt.PyJWKClientConnectionError):
                    jwks.fetch_data()
                self.assertEqual(len(calls), 1)
