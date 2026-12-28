import unittest
from unittest.mock import patch
from authenticated_gateway import build_gateway

class IssuerConfigTest(unittest.TestCase):
    def test_key_source(self):
        issuer = "https://issuer.invalid/"
        resource = "https://gateway.invalid/mcp"
        pins = {"allowed_subject":"owner", "allowed_client_id":"gemini"}
        for options in ({}, {"public_key":"test","jwks_url":issuer+"keys"},
                        {"jwks_url":"http://issuer.invalid/keys"},
                        {"jwks_url":"https://user:pass@issuer.invalid/keys"},
                        {"jwks_url":"https://issuer.invalid/keys#fragment"}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                build_gateway(issuer, resource, **pins, **options)
        with patch("authenticated_gateway.StrictJWKClient") as factory:
            build_gateway(issuer, resource, jwks_url=issuer+"keys", **pins)
            factory.assert_called_once_with(issuer+"keys", cache_keys=False, lifespan=60, timeout=5)

    def test_jwks_requires_both_pins(self):
        issuer = "https://issuer.invalid/"
        resource = "https://gateway.invalid/mcp"
        for options in ({}, {"allowed_subject":"owner"}, {"allowed_client_id":"client"},
                        {"allowed_subject":" ", "allowed_client_id":"gemini"},
                        {"allowed_subject":"owner", "allowed_client_id":""}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                build_gateway(issuer, resource, jwks_url=issuer+"keys", **options)
