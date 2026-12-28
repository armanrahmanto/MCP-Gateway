import subprocess
import sys
import time
import unittest
import httpx

BASE = "http://127.0.0.1:8872"
METADATA = BASE + "/.well-known/oauth-protected-resource/mcp"

class OAuthResourceTest(unittest.TestCase):
    def test_metadata_and_denial(self):
        with subprocess.Popen([sys.executable, "oauth_resource.py"]) as proc:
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
