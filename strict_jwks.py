"""Bounded async JWKS retrieval from a configured HTTPS endpoint."""
import asyncio
import json
import ssl
from time import monotonic
from urllib.parse import urlsplit

import httpx
import jwt
from jwt.exceptions import PyJWKClientConnectionError, PyJWKClientError

MAX_JWKS_BYTES = 256 * 1024
MAX_JWKS_KEYS = 64
MIN_FETCH_INTERVAL = 5


class StrictJWKClient:
    def __init__(self, uri, *, lifespan=60, timeout=5, transport=None):
        url = urlsplit(uri)
        if url.scheme != "https" or not url.hostname or url.username or url.password or url.fragment:
            raise ValueError("Invalid configured HTTPS JWKS endpoint")
        self.uri = uri
        self.lifespan = lifespan
        self.timeout = timeout
        self._tls = ssl.create_default_context()
        self._transport = transport  # Optional local test transport; not configurable by the CLI.
        self._lock = asyncio.Lock()
        self._keys = {}
        self._expires = float("-inf")
        self._next_fetch = float("-inf")

    async def get_signing_key_from_jwt(self, token):
        return await self.get_signing_key(jwt.get_unverified_header(token).get("kid"))

    async def get_signing_key(self, kid):
        if not isinstance(kid, str) or not kid:
            raise PyJWKClientError("Missing signing key ID")
        async with self._lock:
            now = monotonic()
            if now < self._expires and kid in self._keys:
                return self._keys[kid]
            if now < self._next_fetch:
                raise PyJWKClientError("JWKS refresh temporarily limited")
            self._next_fetch = now + MIN_FETCH_INTERVAL
            keys = await self._fetch_keys()
            self._keys = keys
            self._expires = monotonic() + self.lifespan
            if kid not in keys:
                raise PyJWKClientError("Unknown signing key")
            return keys[kid]

    async def probe_key_count(self):
        """Standalone preflight only: fetch and validate without changing runtime cache."""
        return len(await self._fetch_keys())

    async def _fetch_keys(self):
        raw = bytearray()
        try:
            # Absolute async deadline covers connecting, headers, and progressive body reads.
            async with asyncio.timeout(self.timeout):
                async with httpx.AsyncClient(verify=self._tls, trust_env=False,
                                             follow_redirects=False, timeout=self.timeout,
                                             transport=self._transport) as client:
                    async with client.stream("GET", self.uri,
                                             headers={"Accept-Encoding":"identity"}) as response:
                        if response.status_code != 200:
                            raise PyJWKClientConnectionError("JWKS endpoint did not return HTTP 200")
                        if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                            raise PyJWKClientError("Compressed JWKS response rejected")
                        async for chunk in response.aiter_raw():
                            if len(raw) + len(chunk) > MAX_JWKS_BYTES:
                                raise PyJWKClientError("JWKS response too large")
                            raw.extend(chunk)
        except (httpx.HTTPError, TimeoutError) as exc:
            raise PyJWKClientConnectionError("JWKS retrieval failed") from exc
        try:
            data = json.loads(raw)
            items = data.get("keys") if isinstance(data, dict) else None
            if (not isinstance(items, list) or not 1 <= len(items) <= MAX_JWKS_KEYS
                    or not all(isinstance(item, dict) for item in items)):
                raise PyJWKClientError("Invalid JWKS key set")
            keys = {}
            for item in items:
                kid = item.get("kid")
                if (item.get("kty") != "RSA" or item.get("alg") not in (None, "RS256")
                        or item.get("use") not in (None, "sig") or not isinstance(kid, str) or not kid):
                    continue
                ops = item.get("key_ops")
                if ops is not None and (not isinstance(ops, list) or "verify" not in ops):
                    continue
                if kid in keys:
                    raise PyJWKClientError("Duplicate signing key ID")
                keys[kid] = jwt.PyJWK.from_dict(item, algorithm="RS256")
            if not keys:
                raise PyJWKClientError("No usable signing keys")
            return keys
        except (jwt.PyJWTError, ValueError, TypeError, RecursionError) as exc:
            raise PyJWKClientError("Invalid JWKS key set") from exc
