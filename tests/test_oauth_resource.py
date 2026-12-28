import subprocess
import os
import tempfile
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
import sys
import time
import unittest
import httpx

BASE = "http://127.0.0.1:8872"
METADATA = BASE + "/.well-known/oauth-protected-resource/mcp"

class OAuthResourceTest(unittest.TestCase):
    def test_metadata_and_denial(self):
        env = dict(os.environ)
        env.pop("GATEWAY_SYNTHETIC_PUBLIC_KEY", None)
        with subprocess.Popen([sys.executable, "oauth_resource.py"], env=env) as proc:
            try:
                with httpx.Client(timeout=2, trust_env=False) as client:
                    for _ in range(100):
                        if proc.poll() is not None:
                            self.fail("OAuth resource exited")
                        try:
                            metadata = client.get(METADATA)
                            break
                        except httpx.ConnectError:
                            time.sleep(0.1)
                    else:
                        self.fail("OAuth resource startup timeout")
                    self.assertEqual(metadata.status_code, 200)
                    data = metadata.json()
                    self.assertEqual(data["resource"], BASE + "/mcp")
                    self.assertEqual(data["authorization_servers"], ["https://issuer.example.invalid/"])
                    self.assertIn("gateway.read", data["scopes_supported"])
                    for token in (None, "invalid-token"):
                        headers = {"Accept": "application/json, text/event-stream"}
                        if token:
                            headers["Authorization"] = "Bearer " + token
                        response = client.post(BASE + "/mcp", headers=headers, json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
                        self.assertEqual(response.status_code, 401)
                        self.assertIn("Bearer", response.headers["WWW-Authenticate"])
                        self.assertIn(METADATA, response.headers["WWW-Authenticate"])
            finally:
                proc.terminate()
                proc.wait(timeout=10)

    def test_authenticated_mcp(self):
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        claims = {"iss": "https://issuer.example.invalid/", "aud": BASE + "/mcp", "exp": int(time.time()) + 120, "sub": "test-user", "client_id": "test-client", "scope": "gateway.read"}
        def sign(values):
            return jwt.encode(values, key, algorithm="RS256", headers={"typ": "at+jwt"})
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "public.pem")
            with open(path, "wb") as f:
                f.write(key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
            env = dict(os.environ, GATEWAY_SYNTHETIC_PUBLIC_KEY=path)
            with subprocess.Popen([sys.executable, "oauth_resource.py"], env=env) as proc:
                try:
                    with httpx.Client(timeout=3, trust_env=False) as client:
                        for _ in range(100):
                            if proc.poll() is not None:
                                self.fail("OAuth resource exited")
                            try:
                                if client.get(METADATA).status_code == 200:
                                    break
                            except httpx.ConnectError:
                                pass
                            time.sleep(0.1)
                        else:
                            self.fail("OAuth resource startup timeout")
                        def post(token, method, params=None):
                            payload = {"jsonrpc": "2.0", "id": 1, "method": method}
                            if params is not None:
                                payload["params"] = params
                            return client.post(BASE + "/mcp", headers={"Authorization": "Bearer " + token, "Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2025-11-25"}, json=payload)
                        token = sign(claims)
                        response = post(token, "initialize", {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}})
                        self.assertEqual(response.status_code, 200)
                        self.assertIn("result", response.json())
                        response = post(token, "tools/list")
                        self.assertEqual(response.status_code, 200)
                        self.assertEqual([t["name"] for t in response.json()["result"]["tools"]], ["gateway_status"])
                        response = post(token, "tools/call", {"name": "gateway_status", "arguments": {}})
                        self.assertEqual(response.status_code, 200)
                        self.assertFalse(response.json()["result"].get("isError", False))
                        for field, value in (("aud", "wrong"), ("iss", "wrong"), ("scope", "other"), ("exp", 1)):
                            self.assertEqual(post(sign(dict(claims, **{field: value})), "tools/list").status_code, 401)
                finally:
                    proc.terminate()
                    proc.wait(timeout=10)
