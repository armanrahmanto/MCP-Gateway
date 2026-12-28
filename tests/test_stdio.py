import unittest
from stdio_adapter import StdioAdapter

class StdioTest(unittest.IsolatedAsyncioTestCase):
    async def test_discovery_and_call(self):
        adapter = StdioAdapter()
        listed = await adapter.list_tools()
        self.assertEqual([t.name for t in listed.tools], ["workspace_status"])
        result = await adapter.call_tool("workspace_status", {})
        self.assertFalse(result.isError)
        self.assertEqual(result.structuredContent, {"workspace": "wanusada", "synthetic": True})
        denied = await adapter.call_tool("unknown_tool", {})
        self.assertTrue(denied.isError)
