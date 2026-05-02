#!/usr/bin/env python3
"""
Tool registration test for mcp-tdx-bus.

Part 1 (no credentials needed): verify all tools are registered.
Part 2 (optional): verify TDX OAuth2 credentials work.
"""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Trigger @mcp.tool registration
import tools.bus_tools  # noqa: F401

from app import mcp
import config.settings as settings

EXPECTED_TOOLS = 53
MODULES = ['bus_tools']


def test_tool_count():
    """Verify 53 tools are registered — no credentials needed."""
    tools_list = asyncio.run(mcp.list_tools())
    actual = len(tools_list)
    if actual != EXPECTED_TOOLS:
        print(f"FAIL: expected {EXPECTED_TOOLS} tools, got {actual}")
        sys.exit(1)
    print(f"PASS: {actual}/{EXPECTED_TOOLS} tools registered correctly")


def test_auth():
    """Optional: verify TDX OAuth2 credentials return a token."""
    if not settings.TDX_CLIENT_ID or not settings.TDX_CLIENT_SECRET:
        print("SKIP: TDX_CLIENT_ID / TDX_CLIENT_SECRET not set")
        return
    try:
        token = settings.get_access_token()
        print(f"PASS: Auth OK (token length={len(token)})")
    except Exception as exc:
        print(f"FAIL: cannot obtain TDX token: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    test_tool_count()
    test_auth()
    print("mcp-tdx-bus: all checks passed")
