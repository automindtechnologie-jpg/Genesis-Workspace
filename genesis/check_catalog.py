"""Check the private MCP package against the public contract without a backend."""
import asyncio
import json
import os
from pathlib import Path
import secrets
from uuid import UUID

from fastmcp import Client
from fastmcp.exceptions import ToolError
from jsonschema import Draft202012Validator

# This test intentionally does not load account or server configuration.
os.environ["GENESIS_JOURNAL"] = ":memory:"
from appflowy_mcp import server
from appflowy_mcp.config import AppFlowyConfig, Settings, TokenConfig
import genesis

catalog = json.loads(Path(__file__).with_name("catalog.json").read_text())
assert len(catalog) == len(set(catalog)) == 94
server.build(Settings(
    appflowy=AppFlowyConfig(base_url="http://127.0.0.1:1"),
    require_auth=True,
    tokens=[TokenConfig(token=secrets.token_urlsafe(40))],
))

async def run():
    async with Client(server.mcp) as client:
        tools = await client.list_tools()
        assert sorted(t.name for t in tools) == catalog
        assert len(genesis.registry) == 64
        for item in tools:
            schema = item.inputSchema
            Draft202012Validator.check_schema(schema)
            if item.name in genesis.registry:
                write = genesis.registry[item.name][1]
                required = set(schema.get("required", []))
                assert "workspace_id" in required
                assert write == ("request_id" in required)
            print("SCHEMA OK", item.name)
        # No credentials. Both generations must reject before a backend call.
        for name, args in [
            ("get_workspace_list", {}),
            ("get_workspace_statistics", {"workspace_id": str(UUID(int=1))}),
        ]:
            try:
                await client.call_tool(name, args)
            except ToolError as err:
                assert "unauthorized" in str(err).lower(), str(err)
            else:
                raise AssertionError(name)
        print("PASS 94 schemas, 2 unauthenticated calls denied. No backend exercised.")

if __name__ == "__main__":
    asyncio.run(run())
