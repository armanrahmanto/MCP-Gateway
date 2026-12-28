"""Read-only Auth0 root-issuer preflight; no credentials or token exchange."""
import argparse
import asyncio
import json
import ssl
from urllib.parse import urlsplit

import httpx
from strict_jwks import StrictJWKClient, MAX_JWKS_BYTES

DISCOVERY_PATH = ".well-known/oauth-authorization-server"
OIDC_PATH = ".well-known/openid-configuration"


def origin(url):
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username
            or parsed.password or parsed.fragment or parsed.query):
        raise ValueError("Expected an HTTPS endpoint without credentials, query or fragment")
    return parsed.hostname, parsed.port or 443


def validate_metadata(issuer, metadata):
    expected = origin(issuer)
    if urlsplit(issuer).path != "/" or not isinstance(metadata, dict):
        raise ValueError("Expected root issuer with trailing slash and JSON metadata")
    if metadata.get("issuer") != issuer:
        raise ValueError("Issuer mismatch")
    for name in ("authorization_endpoint", "token_endpoint", "jwks_uri"):
        url = metadata.get(name)
        if not isinstance(url, str) or origin(url) != expected:
            raise ValueError("Missing or cross-origin " + name)
    def supports(field, value):
        values = metadata.get(field, [])
        return isinstance(values, list) and value in values
    if not supports("response_types_supported", "code"):
        raise ValueError("Authorization code response not advertised")
    if not supports("code_challenge_methods_supported", "S256"):
        raise ValueError("PKCE S256 not advertised")
    if ("grant_types_supported" in metadata
            and not supports("grant_types_supported", "authorization_code")):
        raise ValueError("Authorization code grant not advertised")
    return {
        "issuer": issuer,
        "jwks_uri": metadata["jwks_uri"],
        "refresh_advertised": supports("grant_types_supported", "refresh_token"),
        "gateway_read_advertised": supports("scopes_supported", "gateway:read"),
        "client_secret_basic_advertised": supports("token_endpoint_auth_methods_supported", "client_secret_basic"),
        "client_secret_post_advertised": supports("token_endpoint_auth_methods_supported", "client_secret_post"),
    }


async def get_metadata(client, url):
    raw = bytearray()
    async with asyncio.timeout(5):
        async with client.stream("GET", url, headers={"Accept-Encoding":"identity"}) as response:
            if response.status_code != 200:
                raise ValueError("Discovery HTTP status " + str(response.status_code))
            if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                raise ValueError("Compressed discovery response rejected")
            async for chunk in response.aiter_raw():
                if len(raw) + len(chunk) > MAX_JWKS_BYTES:
                    raise ValueError("Discovery response too large")
                raw.extend(chunk)
    return json.loads(raw)


async def inspect(issuer, *, transport=None):
    origin(issuer)
    if urlsplit(issuer).path != "/":
        raise ValueError("Use exact root issuer ending in /")
    async with httpx.AsyncClient(verify=ssl.create_default_context(), trust_env=False,
                                 follow_redirects=False, timeout=5, transport=transport) as client:
        # Match Google's documented first probe; never hide its failure with OIDC fallback.
        try:
            metadata = await get_metadata(client, issuer + DISCOVERY_PATH)
        except (ValueError, TimeoutError, httpx.HTTPError) as exc:
            raise ValueError("First Gemini discovery endpoint failed: " + str(exc)) from exc
    result = validate_metadata(issuer, metadata)
    resolver = StrictJWKClient(result["jwks_uri"], transport=transport)
    result["usable_rs256_keys"] = await resolver.probe_key_count()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("issuer", help="Exact dedicated Auth0 issuer, including trailing slash")
    args = parser.parse_args()
    try:
        result = asyncio.run(inspect(args.issuer))
        print(json.dumps({"metadata_and_jwks":"PASS", **result}, indent=2))
        print("Actual OAuth grant, token claims, refresh, consent and Gemini flow NOT tested.")
        return 0
    except (ValueError, TimeoutError, httpx.HTTPError) as exc:
        print("FAIL:", str(exc))
    except Exception:
        # Do not print request URLs, complete provider documents or exception traces.
        print("FAIL: JWKS or discovery validation error")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
