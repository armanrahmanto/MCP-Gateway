"""Loopback TLS JWKS integration: no external issuer or network."""
import datetime as dt
import ipaddress
import json
import os
import ssl
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import httpx
import jwt
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID
from jwt.algorithms import RSAAlgorithm
from jwt.exceptions import PyJWKClientError

from authenticated_gateway import build_gateway
from strict_jwks import StrictJWKClient


def new_key():
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


def certificates(directory):
    now = dt.datetime.now(dt.timezone.utc)
    ca_key, server_key = new_key(), new_key()
    ca_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Synthetic JWKS CA")])
    server_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "127.0.0.1")])

    def builder(subject, issuer, key):
        return (x509.CertificateBuilder().subject_name(subject).issuer_name(issuer)
                .public_key(key.public_key()).serial_number(x509.random_serial_number())
                .not_valid_before(now - dt.timedelta(minutes=5))
                .not_valid_after(now + dt.timedelta(days=1)))

    ca_ski = x509.SubjectKeyIdentifier.from_public_key(ca_key.public_key())
    ca = (builder(ca_name, ca_name, ca_key)
          .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
          .add_extension(ca_ski, critical=False)
          .add_extension(x509.KeyUsage(digital_signature=False, content_commitment=False,
              key_encipherment=False, data_encipherment=False, key_agreement=False,
              key_cert_sign=True, crl_sign=True, encipher_only=None, decipher_only=None), critical=True)
          .sign(ca_key, hashes.SHA256()))
    leaf = (builder(server_name, ca_name, server_key)
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]), critical=False)
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_subject_key_identifier(ca_ski), critical=False)
            .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
            .sign(ca_key, hashes.SHA256()))
    directory = Path(directory)
    ca_path, cert_path, key_path = (directory / name for name in ("ca.pem", "tls.pem", "tls.key"))
    ca_path.write_bytes(ca.public_bytes(serialization.Encoding.PEM))
    cert_path.write_bytes(leaf.public_bytes(serialization.Encoding.PEM))
    key_path.write_bytes(server_key.private_bytes(serialization.Encoding.PEM,
                      serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    return ca_path, cert_path, key_path


class TLSJWKSTest(unittest.IsolatedAsyncioTestCase):
    async def test_real_https_jwks_and_mcp_boundary(self):
        signing_key = new_key()
        jwk = json.loads(RSAAlgorithm.to_jwk(signing_key.public_key()))
        jwk.update(kid="tls-test", use="sig", alg="RS256")
        payload = json.dumps({"keys": [jwk]}).encode()

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path not in ("/keys", "/slow"):
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                if self.path == "/slow":
                    try:
                        for byte in payload:
                            self.wfile.write(bytes([byte]))
                            self.wfile.flush()
                            time.sleep(0.03)
                    except OSError:
                        pass
                else:
                    self.wfile.write(payload)

            def log_message(self, *args):
                pass

        with tempfile.TemporaryDirectory() as directory:
            ca, cert, private = certificates(directory)
            with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as http:
                context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                context.load_cert_chain(cert, private)
                http.socket = context.wrap_socket(http.socket, server_side=True)
                thread = threading.Thread(target=http.serve_forever, daemon=True)
                thread.start()
                try:
                    await self.check_gateway(http.server_port, ca, signing_key)
                finally:
                    http.shutdown()
                    thread.join(timeout=5)

    async def check_gateway(self, port, ca, signing_key):
        uri = f"https://127.0.0.1:{port}/keys"
        # The ephemeral CA is not in the default trust store.
        with self.assertRaises(PyJWKClientError):
            await StrictJWKClient(uri, timeout=5).get_signing_key("tls-test")
        with patch.dict(os.environ, {"SSL_CERT_FILE": str(ca)}):
            # Trusting the CA does not bypass hostname verification.
            with self.assertRaises(PyJWKClientError):
                await StrictJWKClient(
                    f"https://localhost:{port}/keys", timeout=5).get_signing_key("tls-test")
            started = time.monotonic()
            with self.assertRaises(PyJWKClientError):
                await StrictJWKClient(f"https://127.0.0.1:{port}/slow", timeout=0.25).get_signing_key("tls-test")
            self.assertLess(time.monotonic() - started, 2)
            issuer = "https://issuer.invalid/"
            resource = "https://gateway.invalid/mcp"
            app = build_gateway(issuer, resource, jwks_url=uri,
                                allowed_subject="synthetic-user", allowed_client_id="test").streamable_http_app()
            claims = dict(iss=issuer, aud=resource, exp=int(time.time())+300,
                          sub="synthetic-user", client_id="test", scope="gateway:read")

            def token(audience, **overrides):
                return jwt.encode({**claims, "aud": audience, **overrides}, signing_key, algorithm="RS256",
                                  headers={"typ":"at+jwt", "kid":"tls-test"})

            headers = {"Accept": "application/json, text/event-stream"}
            body = {"jsonrpc":"2.0", "id":1, "method":"initialize", "params":{
                "protocolVersion":"2025-11-25", "capabilities":{},
                "clientInfo":{"name":"tls-test", "version":"1"}}}
            async with app.router.lifespan_context(app):
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                             base_url="http://127.0.0.1:8872") as client:
                    denied = await client.post("/mcp", json=body,
                        headers={**headers, "Authorization":"Bearer "+token("https://wrong.invalid/")})
                    self.assertEqual(denied.status_code, 401)
                    for wrong in ({"sub":"another-user"}, {"client_id":"another-client"}):
                        denied = await client.post("/mcp", json=body,
                            headers={**headers, "Authorization":"Bearer "+token(resource, **wrong)})
                        self.assertEqual(denied.status_code, 401)
                    authorized = {**headers, "Authorization":"Bearer "+token(resource)}
                    accepted = await client.post("/mcp", json=body, headers=authorized)
                    self.assertEqual(accepted.status_code, 200)
                    self.assertIn("result", accepted.json())
                    for method, params in [("tools/list", {}), ("tools/call", {
                        "name":"gateway_status", "arguments":{}})]:
                        result = await client.post("/mcp", headers=authorized,
                            json={"jsonrpc":"2.0", "id":2, "method":method, "params":params})
                        self.assertEqual(result.status_code, 200)
                        self.assertIn("result", result.json())
                        self.assertFalse(result.json()["result"].get("isError", False))
