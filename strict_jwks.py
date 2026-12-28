"""Bounded JWKS retrieval from a configured HTTPS endpoint."""
import json
from http.client import HTTPSConnection, HTTPException
from urllib.parse import urlsplit
from threading import RLock
from time import monotonic

from jwt import PyJWKClient
from jwt.exceptions import PyJWKClientConnectionError, PyJWKClientError

MAX_JWKS_BYTES = 256 * 1024
MAX_JWKS_KEYS = 64
MIN_FETCH_INTERVAL = 5


class StrictJWKClient(PyJWKClient):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._lookup_lock = RLock()
        self._next_fetch = float("-inf")

    def get_signing_key(self, kid):
        # Keep PyJWT's cache lookup and refresh serialized.
        with self._lookup_lock:
            return super().get_signing_key(kid)

    def fetch_data(self):
        with self._lookup_lock:
            now = monotonic()
            if now < self._next_fetch:
                raise PyJWKClientError("JWKS refresh temporarily limited")
            self._next_fetch = now + MIN_FETCH_INTERVAL
            return self._fetch_data()

    def _fetch_data(self):
        url = urlsplit(self.uri)
        if url.scheme != "https" or not url.hostname or url.username or url.password or url.fragment:
            raise PyJWKClientError("Invalid configured HTTPS JWKS endpoint")
        path = url.path or "/"
        if url.query:
            path += "?" + url.query
        # Direct HTTPS with system trust; no redirects or implicit proxy.
        connection = HTTPSConnection(url.hostname, url.port, timeout=self.timeout,
                                     context=self.ssl_context)
        try:
            connection.request("GET", path, headers=self.headers)
            response = connection.getresponse()
            if response.status != 200:
                raise PyJWKClientConnectionError("JWKS endpoint did not return HTTP 200")
            raw = response.read(MAX_JWKS_BYTES + 1)
            if len(raw) > MAX_JWKS_BYTES:
                raise PyJWKClientError("JWKS response too large")
            data = json.loads(raw)
            keys = data.get("keys") if isinstance(data, dict) else None
            if (not isinstance(keys, list) or not 1 <= len(keys) <= MAX_JWKS_KEYS
                    or not all(isinstance(key, dict) for key in keys)):
                raise PyJWKClientError("Invalid JWKS key set")
        except (OSError, HTTPException, ValueError, RecursionError) as exc:
            raise PyJWKClientConnectionError("JWKS retrieval failed") from exc
        finally:
            connection.close()
        if self.jwk_set_cache is not None:
            self.jwk_set_cache.put(data)
        return data
