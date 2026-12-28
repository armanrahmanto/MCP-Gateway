import unittest
from unittest.mock import patch
from authenticated_gateway import build_gateway

class IssuerConfigTest(unittest.TestCase):
    def test_key_source(self):
        issuer = "https://issuer.invalid/"
        resource = "https://gateway.invalid/mcp"
        for options in ({}, {"public_key":"test","jwks_url":issuer+"keys"},
                        {"jwks_url":"http://issuer.invalid/keys"},
                        {"jwks_url":"https://user:pass@issuer.invalid/keys"},
                        {"jwks_url":"https://issuer.invalid/keys#fragment"}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                build_gateway(issuer, resource, **options)
        with patch("authenticated_gateway.StrictJWKClient") as factory:
            build_gateway(issuer, resource, jwks_url=issuer+"keys")
            factory.assert_called_once_with(issuer+"keys", cache_keys=False, lifespan=60, timeout=5)
