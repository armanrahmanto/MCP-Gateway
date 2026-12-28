import unittest
from unittest.mock import patch
from authenticated_gateway import build_gateway, build_from_env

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

    def test_pilot_binding(self):
        env = {"GATEWAY_ISSUER":"https://issuer.invalid/", "GATEWAY_RESOURCE":"https://gateway.invalid/mcp",
               "GATEWAY_JWKS_URL":"https://issuer.invalid/keys",
               "GATEWAY_ALLOWED_SUBJECT":"owner", "GATEWAY_ALLOWED_CLIENT_ID":"gemini"}
        self.assertEqual(build_from_env(env).settings.host, "127.0.0.1")
        self.assertEqual(build_from_env(env).settings.port, 8872)
        self.assertEqual(build_from_env(dict(env, GATEWAY_PORT="18872")).settings.port, 18872)
        for port in ("8870", "8871", "0", "65536", "bad"):
            with self.subTest(port=port), self.assertRaises(ValueError):
                build_from_env(dict(env, GATEWAY_PORT=port))
        for key, value in (("GATEWAY_ISSUER", "https://issuer.invalid"),
                           ("GATEWAY_RESOURCE", "https://gateway.invalid/other"),
                           ("GATEWAY_RESOURCE", "https://gateway.invalid/mcp?x=1")):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                build_from_env(dict(env, **{key:value}))
