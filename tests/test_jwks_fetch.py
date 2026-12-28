import unittest
from unittest.mock import patch
import httpx
import jwt
from jwks_verifier import BoundedJwkClient

class FetchTest(unittest.TestCase):
    def test_fetch_limits(self):
        cases = [(302, b"", {"Location": "https://other.invalid/jwks"}), (200, b"x"*65537, {}), (200, b'{"keys":[]}', {})]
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
                if status == 200 and len(body) < 65536:
                    self.assertEqual(jwks.fetch_data(), {"keys": []})
                else:
                    with self.assertRaises(jwt.PyJWKClientConnectionError):
                        jwks.fetch_data()
                with self.assertRaises(jwt.PyJWKClientConnectionError):
                    jwks.fetch_data()
                self.assertEqual(len(calls), 1)
