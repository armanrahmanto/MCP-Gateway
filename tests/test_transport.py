import asyncio
from http_adapter import HttpAdapter
import subprocess
import sys
import time
import unittest
import urllib.request
import urllib.error
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

URL = "http://127.0.0.1:8870/mcp"

class TransportTest(unittest.TestCase):
    def test_roundtrip(self):
        with subprocess.Popen([sys.executable, "gateway.py"]) as proc:
            try:
                for _ in range(100):
                    if proc.poll() is not None:
                        self.fail("Gateway exited")
                    try:
                        urllib.request.urlopen(URL, timeout=0.2).close()
                        break
                    except urllib.error.HTTPError:
                        break
                    except OSError:
                        time.sleep(0.1)
                else:
                    self.fail("Gateway startup timeout")
                asyncio.run(asyncio.wait_for(self.roundtrip(), timeout=15))
            finally:
                proc.terminate()
                proc.wait(timeout=10)

    def test_adapter_rejects_external_endpoint(self):
        for url in ('https://example.com/mcp', 'http://localhost/mcp', 'http://127.0.0.1:8870/mcp?token=x'):
            with self.assertRaises(ValueError):
                HttpAdapter(url)

    async def roundtrip(self):
        adapter = HttpAdapter(URL)
        listed = await adapter.list_tools()
        self.assertEqual({t.name for t in listed.tools}, {'gateway_status', 'backend_status'})
        routed = await adapter.call_tool('backend_status', {'backend': 'memory'})
        self.assertFalse(routed.isError)
        self.assertEqual(routed.structuredContent['backend'], 'memory')
        denied = await adapter.call_tool('unknown_tool', {})
        self.assertTrue(denied.isError)
        async with streamable_http_client(URL) as (read, write, _):
            async with ClientSession(read, write) as session:
                result = await session.initialize()
                self.assertTrue(result.protocolVersion)
                tools = await session.list_tools()
                self.assertEqual({t.name for t in tools.tools}, {"gateway_status", "backend_status"})
                response = await session.call_tool("gateway_status", {})
                self.assertFalse(response.isError)
                self.assertIsNotNone(response.structuredContent)
                self.assertEqual(response.structuredContent, {"status": "ok", "mode": "synthetic", "upstream_connected": False})
                for backend in ("ssh", "memory", "backtest"):
                    routed = await session.call_tool("backend_status", {"backend": backend})
                    self.assertFalse(routed.isError)
                    self.assertEqual(routed.structuredContent, {"backend": backend, "mode": "synthetic", "upstream_connected": False})
                invalid = await session.call_tool("backend_status", {"backend": "production"})
                self.assertTrue(invalid.isError)
                denied = await session.call_tool("unknown_tool", {})
                self.assertTrue(denied.isError)
