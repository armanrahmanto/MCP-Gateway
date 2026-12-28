"""Internal HTTP adapter. Endpoints are operator configuration, never tool input."""
import asyncio
from urllib.parse import urlsplit
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


class HttpAdapter:
    def __init__(self, endpoint: str):
        parsed = urlsplit(endpoint)
        if parsed.scheme != "http" or parsed.hostname != "127.0.0.1" or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("M1 adapter accepts only local synthetic HTTP endpoints")
        self.endpoint = endpoint

    async def list_tools(self):
        async with asyncio.timeout(10):
            async with streamable_http_client(self.endpoint) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    return await session.list_tools()

    async def call_tool(self, name: str, arguments: dict):
        async with asyncio.timeout(10):
            async with streamable_http_client(self.endpoint) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    return await session.call_tool(name, arguments)
