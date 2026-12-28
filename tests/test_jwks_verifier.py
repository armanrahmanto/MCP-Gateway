import asyncio
import time
import unittest
from unittest.mock import Mock, patch
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from oauth_verifier import JWTVerifier, MAX_JWKS_WORKERS

class JWKSTest(unittest.IsolatedAsyncioTestCase):
    async def test_rotation(self):
        keys = {kid: rsa.generate_private_key(public_exponent=65537, key_size=2048)
                for kid in ("old", "new")}
        client = Mock()
        def resolve(token):
            kid = jwt.get_unverified_header(token)["kid"]
            if kid not in keys:
                raise jwt.PyJWKClientError("Unknown key")
            return Mock(key=keys[kid].public_key())
        client.get_signing_key_from_jwt.side_effect = resolve
        verifier = JWTVerifier(issuer="https://issuer.invalid/", audience="https://gateway.invalid/mcp",
                               jwks_client=client, allowed_subject="user", allowed_client_id="client")
        claims = dict(iss=verifier.issuer, aud=verifier.audience, exp=int(time.time())+300,
                      sub="user", client_id="client", scope="gateway:read")
        def token(kid, key):
            return jwt.encode(claims, key, algorithm="RS256", headers={"typ":"at+jwt","kid":kid})
        old_token = token("old", keys["old"])
        self.assertIsNotNone(await verifier.verify_token(old_token))
        self.assertIsNotNone(await verifier.verify_token(token("new", keys["new"])))
        self.assertIsNone(await verifier.verify_token(token("unknown", keys["new"])))
        self.assertIsNone(await verifier.verify_token(token("old", keys["new"])))
        del keys["old"]
        self.assertIsNone(await verifier.verify_token(old_token))

    async def test_capacity_and_cancellation(self):
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        verifier = JWTVerifier(issuer="https://issuer.invalid/", audience="https://gateway.invalid/mcp",
                               jwks_client=Mock(), allowed_subject="user", allowed_client_id="client")
        token = jwt.encode(dict(iss=verifier.issuer, aud=verifier.audience, exp=int(time.time())+300,
                                sub="user", client_id="client", scope="gateway:read"),
                           key, algorithm="RS256", headers={"typ":"at+jwt","kid":"test"})
        started = asyncio.Event()
        release = asyncio.Event()
        calls = 0

        async def resolve(*args):
            nonlocal calls
            calls += 1
            if calls == MAX_JWKS_WORKERS:
                started.set()
            await release.wait()
            return Mock(key=key.public_key())

        with patch("oauth_verifier.asyncio.to_thread", side_effect=resolve):
            requests = [asyncio.create_task(verifier.verify_token(token))
                        for _ in range(MAX_JWKS_WORKERS)]
            try:
                await asyncio.wait_for(started.wait(), timeout=3)
                self.assertIsNone(await verifier.verify_token(token))
                requests[0].cancel()
                with self.assertRaises(asyncio.CancelledError):
                    await requests[0]
                self.assertIsNone(await verifier.verify_token(token))
                self.assertEqual(calls, MAX_JWKS_WORKERS)
            finally:
                release.set()
                results = await asyncio.gather(*requests, return_exceptions=True)
            self.assertTrue(all(result is not None and not isinstance(result, BaseException)
                                for result in results[1:]))
            self.assertIsNotNone(await verifier.verify_token(token))
