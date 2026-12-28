import json
import unittest
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm
from jwt.exceptions import PyJWKClientError
from strict_jwks import StrictJWKClient, MAX_JWKS_BYTES, MAX_JWKS_KEYS, MIN_FETCH_INTERVAL


class StrictJWKSTest(unittest.TestCase):
    def setUp(self):
        self.client = StrictJWKClient("https://issuer.invalid/keys?v=1", timeout=5, lifespan=60)
        self.patcher = patch("strict_jwks.HTTPSConnection")
        self.factory = self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.conn = self.factory.return_value
        self.response = self.conn.getresponse.return_value
        self.response.status = 200

    def test_cache_and_direct_https(self):
        public = rsa.generate_private_key(public_exponent=65537, key_size=2048).public_key()
        jwk = json.loads(RSAAlgorithm.to_jwk(public))
        jwk.update(kid="test", use="sig", alg="RS256")
        self.response.read.return_value = json.dumps({"keys": [jwk]}).encode()
        self.assertEqual(self.client.get_signing_key("test").key_id, "test")
        self.assertEqual(self.client.get_signing_key("test").key_id, "test")
        self.factory.assert_called_once_with("issuer.invalid", None, timeout=5, context=None)
        self.conn.request.assert_called_once_with("GET", "/keys?v=1", headers={})
        self.response.read.assert_called_once_with(MAX_JWKS_BYTES + 1)
        self.conn.close.assert_called_once()

    def test_no_redirect(self):
        for status in (301, 302, 303, 307, 308):
            with self.subTest(status=status):
                self.client = StrictJWKClient("https://issuer.invalid/keys")
                self.response.status = status
                with self.assertRaises(PyJWKClientError):
                    self.client.fetch_data()
        self.assertEqual(self.conn.request.call_count, 5)
        self.response.read.assert_not_called()

    def test_invalid_responses(self):
        for raw in (b"x" * (MAX_JWKS_BYTES + 1), b"not json", b"[]", b'{"keys":[]}',
                    b'{"keys":[null]}', json.dumps({"keys": [{}] * (MAX_JWKS_KEYS + 1)}).encode()):
            with self.subTest(size=len(raw)), self.assertRaises(PyJWKClientError):
                self.client = StrictJWKClient("https://issuer.invalid/keys")
                self.response.read.return_value = raw
                self.client.fetch_data()
        self.assertEqual(self.conn.close.call_count, 6)

    def test_timeout(self):
        self.conn.request.side_effect = TimeoutError()
        with self.assertRaises(PyJWKClientError):
            self.client.fetch_data()
        self.conn.close.assert_called_once()

    def test_refresh_rate_and_rotation(self):
        public = rsa.generate_private_key(public_exponent=65537, key_size=2048).public_key()
        jwk = json.loads(RSAAlgorithm.to_jwk(public))
        jwk.update(kid="old", use="sig", alg="RS256")
        self.response.read.return_value = json.dumps({"keys": [jwk]}).encode()
        with patch("strict_jwks.monotonic", return_value=100) as clock:
            self.assertEqual(self.client.get_signing_key("old").key_id, "old")
            for kid in ("unknown", "another"):
                with self.assertRaises(PyJWKClientError):
                    self.client.get_signing_key(kid)
            self.assertEqual(self.client.get_signing_key("old").key_id, "old")
            self.factory.assert_called_once()
            clock.return_value = 100 + MIN_FETCH_INTERVAL
            jwk["kid"] = "new"
            self.response.read.return_value = json.dumps({"keys": [jwk]}).encode()
            self.assertEqual(self.client.get_signing_key("new").key_id, "new")
            with self.assertRaises(PyJWKClientError):
                self.client.get_signing_key("old")
            self.assertEqual(self.factory.call_count, 2)

    def test_failed_fetch_is_rate_limited(self):
        self.conn.request.side_effect = TimeoutError()
        with patch("strict_jwks.monotonic", return_value=100):
            for _ in range(4):
                with self.assertRaises(PyJWKClientError):
                    self.client.fetch_data()
        self.factory.assert_called_once()
