"""Internal synthetic STDIO adapter; no caller-controlled executable."""
import asyncio
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class StdioAdapter:
    def __init__(self):
        fixture = Path(__file__).resolve().parent / "tests" / "stdio_fixture.py"
        self._params = StdioServerParameters(command=sys.executable, args=[str(fixture)], env={})

    async def list_tools(self):
        async with asyncio.timeout(10):
            async with stdio_client(self._params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    return await session.list_tools()

    async def call_tool(self, name: str, arguments: dict):
        async with asyncio.timeout(10):
            async with stdio_client(self._params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    return await session.call_tool(name, arguments)
