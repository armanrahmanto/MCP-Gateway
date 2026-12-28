import asyncio
import json
import unittest
from unittest.mock import patch

import httpx
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm
from jwt.exceptions import PyJWKClientError
from strict_jwks import StrictJWKClient, MAX_JWKS_BYTES, MAX_JWKS_KEYS, MIN_FETCH_INTERVAL


class StrictJWKSTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        public = rsa.generate_private_key(public_exponent=65537, key_size=2048).public_key()
        self.jwk = json.loads(RSAAlgorithm.to_jwk(public))
        self.jwk.update(kid="test", use="sig", alg="RS256")
        self.raw = json.dumps({"keys": [self.jwk]}).encode()
        self.status = 200
        self.headers = {}
        self.requests = []

    def client(self, timeout=5):
        async def handler(request):
            self.requests.append(request)
            return httpx.Response(self.status, headers=self.headers, stream=httpx.ByteStream(self.raw))
        return StrictJWKClient("https://issuer.invalid/keys?v=1", timeout=timeout,
                               transport=httpx.MockTransport(handler))

    async def test_cache_and_direct_https(self):
        client = self.client()
        self.assertEqual((await client.get_signing_key("test")).key_id, "test")
        self.assertEqual((await client.get_signing_key("test")).key_id, "test")
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(str(self.requests[0].url), "https://issuer.invalid/keys?v=1")
        self.assertEqual(self.requests[0].headers["Accept-Encoding"], "identity")

    async def test_no_redirect(self):
        self.headers = {"Location":"https://other.invalid/keys"}
        for status in (301, 302, 303, 307, 308):
            with self.subTest(status=status), self.assertRaises(PyJWKClientError):
                self.status = status
                await self.client().get_signing_key("test")
        self.assertEqual(len(self.requests), 5)

    async def test_invalid_responses(self):
        for raw in (b"x" * (MAX_JWKS_BYTES + 1), b"not json", b"[]", b'{"keys":[]}',
                    b'{"keys":[null]}', json.dumps({"keys": [{}] * (MAX_JWKS_KEYS + 1)}).encode(),
                    json.dumps({"keys": [self.jwk, self.jwk]}).encode()):
            with self.subTest(size=len(raw)), self.assertRaises(PyJWKClientError):
                self.raw = raw
                await self.client().get_signing_key("test")
        self.raw = json.dumps({"keys": [self.jwk]}).encode()
        self.headers = {"Content-Encoding":"gzip"}
        with self.assertRaises(PyJWKClientError):
            await self.client().get_signing_key("test")

    async def test_refresh_rate_rotation_and_expiry(self):
        client = self.client()
        with patch("strict_jwks.monotonic", return_value=100) as clock:
            self.assertEqual((await client.get_signing_key("test")).key_id, "test")
            for kid in ("unknown", "another"):
                with self.assertRaises(PyJWKClientError):
                    await client.get_signing_key(kid)
            self.assertEqual((await client.get_signing_key("test")).key_id, "test")
            self.assertEqual(len(self.requests), 1)
            clock.return_value = 100 + MIN_FETCH_INTERVAL
            self.jwk["kid"] = "new"
            self.raw = json.dumps({"keys": [self.jwk]}).encode()
            self.assertEqual((await client.get_signing_key("new")).key_id, "new")
            with self.assertRaises(PyJWKClientError):
                await client.get_signing_key("test")
            self.assertEqual(len(self.requests), 2)
            clock.return_value += 60
            self.status = 503
            with self.assertRaises(PyJWKClientError):
                await client.get_signing_key("new")
            with self.assertRaises(PyJWKClientError):
                await client.get_signing_key("new")
            self.assertEqual(len(self.requests), 3)

    async def test_slow_progressive_body_closes_and_recovers(self):
        closed = asyncio.Event()

        class SlowStream(httpx.AsyncByteStream):
            async def __aiter__(self):
                while True:
                    await asyncio.sleep(0.01)
                    yield b"x"

            async def aclose(self):
                closed.set()

        calls = 0

        async def handler(request):
            nonlocal calls
            calls += 1
            stream = SlowStream() if calls == 1 else httpx.ByteStream(self.raw)
            return httpx.Response(200, stream=stream)

        client = StrictJWKClient("https://issuer.invalid/keys", timeout=0.1,
                                 transport=httpx.MockTransport(handler))
        with patch("strict_jwks.monotonic", return_value=100) as clock:
            with self.assertRaises(PyJWKClientError):
                await asyncio.wait_for(client.get_signing_key("test"), timeout=2)
            self.assertTrue(closed.is_set())
            with self.assertRaises(PyJWKClientError):
                await client.get_signing_key("test")
            self.assertEqual(calls, 1)
            clock.return_value += MIN_FETCH_INTERVAL
            self.assertEqual((await client.get_signing_key("test")).key_id, "test")
