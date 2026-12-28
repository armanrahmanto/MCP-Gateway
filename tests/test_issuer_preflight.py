import json
import unittest

import httpx
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm
from issuer_preflight import inspect, validate_metadata


ISSUER = "https://issuer.invalid/"


class IssuerPreflightTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048).public_key()
        self.jwk = json.loads(RSAAlgorithm.to_jwk(key))
        self.jwk.update(kid="test", use="sig", alg="RS256")
        self.metadata = dict(issuer=ISSUER, authorization_endpoint=ISSUER+"authorize",
                             token_endpoint=ISSUER+"oauth/token", jwks_uri=ISSUER+"keys",
                             response_types_supported=["code"], code_challenge_methods_supported=["S256"],
                             grant_types_supported=["authorization_code","refresh_token"])
        self.requests = []
        self.discovery_status = 200

    def transport(self):
        async def handler(request):
            self.requests.append(str(request.url))
            if request.url.path == "/.well-known/oauth-authorization-server":
                return httpx.Response(self.discovery_status, stream=httpx.ByteStream(json.dumps(self.metadata).encode()))
            if request.url.path == "/keys":
                return httpx.Response(200, stream=httpx.ByteStream(json.dumps({"keys":[self.jwk]}).encode()))
            return httpx.Response(200, stream=httpx.ByteStream(json.dumps(self.metadata).encode()))
        return httpx.MockTransport(handler)

    async def test_metadata_and_jwks(self):
        result = await inspect(ISSUER, transport=self.transport())
        self.assertEqual(result["usable_rs256_keys"], 1)
        self.assertTrue(result["refresh_advertised"])
        self.assertFalse(result["gateway_read_advertised"])
        self.assertEqual(self.requests, [ISSUER+".well-known/oauth-authorization-server", ISSUER+"keys"])

    async def test_no_silent_fallback(self):
        for status in (302, 404, 500):
            with self.subTest(status=status), self.assertRaises(ValueError):
                self.discovery_status = status
                await inspect(ISSUER, transport=self.transport())
        self.assertEqual(self.requests, [ISSUER+".well-known/oauth-authorization-server"]*3)

    def test_invalid_metadata(self):
        for key, value in (("issuer", "https://other.invalid/"),
                           ("jwks_uri","https://other.invalid/keys"),
                           ("token_endpoint","http://issuer.invalid/token"),
                           ("response_types_supported", ["token"]),
                           ("code_challenge_methods_supported", ["plain"]),
                           ("grant_types_supported", ["client_credentials"])):
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_metadata(ISSUER, dict(self.metadata, **{key:value}))
