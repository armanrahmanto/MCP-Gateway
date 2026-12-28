import unittest
from oauth_resource import configure, DenyAllVerifier
from jwks_verifier import JwksVerifier

class ConfigTest(unittest.TestCase):
    def test_default(self):
        self.assertIsInstance(configure({})[2], DenyAllVerifier)

    def test_jwks(self):
        env = {"GATEWAY_ISSUER": "https://issuer.example.invalid/", "GATEWAY_RESOURCE": "https://gateway.example.invalid/mcp", "GATEWAY_JWKS_URL": "https://issuer.example.invalid/jwks"}
        issuer, resource, verifier = configure(env)
        self.assertIsInstance(verifier, JwksVerifier)
        self.assertEqual(verifier.issuer, issuer)
        self.assertEqual(verifier.audience, resource)
        for key in env:
            partial = dict(env)
            del partial[key]
            with self.assertRaises(ValueError):
                configure(partial)
        for change in ({"GATEWAY_SYNTHETIC_PUBLIC_KEY": "test.pem"}, {"GATEWAY_RESOURCE": "http://gateway.example.invalid/mcp"}, {"GATEWAY_RESOURCE": "https://gateway.example.invalid/other"}, {"GATEWAY_JWKS_URL": "https://user@issuer.example.invalid/jwks"}):
            with self.assertRaises(ValueError):
                configure(dict(env, **change))
