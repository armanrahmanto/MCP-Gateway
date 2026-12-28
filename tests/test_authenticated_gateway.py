import time
import unittest
import httpx
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from authenticated_gateway import build_gateway

class AuthHTTPTest(unittest.IsolatedAsyncioTestCase):
    async def test_auth_boundary(self):
        issuer = "https://issuer.invalid/"
        resource = "https://gateway.invalid/mcp"
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        server = build_gateway(issuer, resource, key.public_key())
        app = server.streamable_http_app()
        claims = dict(iss=issuer, aud=resource, exp=int(time.time())+300,
                      sub="synthetic-user", client_id="test", scope="gateway:read")
        token = jwt.encode(claims, key, algorithm="RS256", headers={"typ":"at+jwt"})
        headers = {"Accept":"application/json, text/event-stream"}
        body = {"jsonrpc":"2.0","id":1,"method":"initialize","params":{
            "protocolVersion":"2025-11-25","capabilities":{},
            "clientInfo":{"name":"test","version":"1"}}}
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                         base_url="http://127.0.0.1:8872") as client:
                for credential in ("", "Bearer invalid"):
                    response = await client.post("/mcp", json=body,
                        headers={**headers, **({"Authorization":credential} if credential else {})})
                    self.assertEqual(response.status_code, 401)
                    self.assertIn("Bearer", response.headers.get("WWW-Authenticate",""))
                challenge = response.headers["WWW-Authenticate"]
                self.assertIn('resource_metadata="https://gateway.invalid/.well-known/oauth-protected-resource/mcp"', challenge)
                metadata = await client.get("/.well-known/oauth-protected-resource/mcp")
                self.assertEqual(metadata.status_code, 200)
                document = metadata.json()
                self.assertEqual(document["resource"], resource)
                self.assertIn(issuer, document["authorization_servers"])
                self.assertIn("gateway:read", document["scopes_supported"])
                authorized = {**headers,"Authorization":"Bearer "+token}
                response = await client.post("/mcp", json=body, headers=authorized)
                self.assertEqual(response.status_code, 200)
                self.assertIn("result", response.json())
                for method, params in [("tools/list",{}),("tools/call",{"name":"gateway_status","arguments":{}})]:
                    response = await client.post("/mcp", headers=authorized,
                        json={"jsonrpc":"2.0","id":2,"method":method,"params":params})
                    self.assertEqual(response.status_code,200)
                    self.assertIn("result",response.json())
                    self.assertFalse(response.json()["result"].get("isError",False))
                    if method == "tools/list":
                        self.assertEqual([tool["name"] for tool in response.json()["result"]["tools"]],
                                         ["gateway_status"])
                unavailable = await client.post("/mcp", headers=authorized, json={
                    "jsonrpc":"2.0", "id":3, "method":"tools/call",
                    "params":{"name":"backend_status","arguments":{"backend":"memory"}}})
                result = unavailable.json()
                self.assertTrue("error" in result or result.get("result", {}).get("isError"))
