"""Exercise the actual local listener, not only an in-process ASGI transport."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest

import httpx
import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa


class PilotRuntimeTest(unittest.TestCase):
    def test_loopback_startup(self):
        issuer = "https://issuer.invalid/"
        resource = "https://gateway.invalid/mcp"
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        with tempfile.TemporaryDirectory() as directory:
            key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
            pem = Path(directory) / "public.pem"
            pem.write_bytes(key.public_key().public_bytes(
                serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
            env = {k:v for k,v in os.environ.items() if not k.startswith("GATEWAY_")}
            env.update(GATEWAY_ISSUER=issuer, GATEWAY_RESOURCE=resource,
                       GATEWAY_PUBLIC_KEY_FILE=str(pem), GATEWAY_PORT=str(port),
                       GATEWAY_ALLOWED_SUBJECT="owner", GATEWAY_ALLOWED_CLIENT_ID="client")
            root = Path(__file__).resolve().parents[1]
            process = subprocess.Popen([sys.executable, "authenticated_gateway.py"],
                                       cwd=root, env=env, stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL)
            try:
                with httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=1,
                                  trust_env=False) as client:
                    deadline = time.monotonic() + 15
                    while True:
                        self.assertIsNone(process.poll(), "Pilot exited before readiness")
                        try:
                            metadata = client.get("/.well-known/oauth-protected-resource/mcp")
                            break
                        except httpx.TransportError:
                            if time.monotonic() >= deadline:
                                self.fail("Pilot readiness timed out")
                            time.sleep(0.1)
                    self.assertEqual(metadata.status_code, 200)
                    self.assertEqual(metadata.json()["resource"], resource)
                    body = {"jsonrpc":"2.0","id":1,"method":"initialize","params":{
                        "protocolVersion":"2025-11-25","capabilities":{},
                        "clientInfo":{"name":"startup-test","version":"1"}}}
                    headers = {"Accept":"application/json, text/event-stream"}
                    self.assertEqual(client.post("/mcp", json=body, headers=headers).status_code, 401)
                    token = jwt.encode(dict(iss=issuer, aud=resource, exp=int(time.time())+60,
                                            sub="owner", client_id="client", scope="gateway:read"),
                                       key, algorithm="RS256", headers={"typ":"at+jwt"})
                    response = client.post("/mcp", json=body,
                                           headers={**headers, "Authorization":"Bearer "+token})
                    self.assertEqual(response.status_code, 200)
                    self.assertIn("result", response.json())
            finally:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
