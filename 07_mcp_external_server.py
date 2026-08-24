#!/usr/bin/env python3
"""
07: MCP - external server

The other MCP pattern: instead of an in-process Python server (see
06_mcp_custom_tools.py), point at an external MCP server process. The
SDK launches it over stdio and Claude calls its tools the same way it
calls built-ins. This is how you plug in the wider MCP ecosystem
(filesystem servers, databases, SaaS integrations, etc.) without writing
any tool code yourself.

This example spawns the reference filesystem MCP server (via `npx`,
requires Node.js) scoped to a throwaway sandbox directory, and asks
Claude to use it to create and read back a file.
"""

import asyncio
import shutil
import tempfile
from pathlib import Path

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, query


def make_sandbox() -> Path:
    sandbox = Path(tempfile.mkdtemp(prefix="claude_mcp_fs_demo_"))
    return sandbox


async def main() -> None:
    sandbox = make_sandbox()

    options = ClaudeAgentOptions(
        model="claude-sonnet-4-5-20250929",
        mcp_servers={
            "filesystem": {
                "type": "stdio",
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-filesystem", str(sandbox)],
            }
        },
        # allow every tool exposed by the "filesystem" MCP server
        allowed_tools=["mcp__filesystem"],
        permission_mode="acceptEdits",
    )

    prompt = "Create a file called hello.txt containing 'Hello from MCP!' and then read it back to me."
    print(f"Sandbox dir: {sandbox}")
    print(f"Prompt: {prompt}\n")

    try:
        async for message in query(prompt=prompt, options=options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(block.text)
            elif isinstance(message, ResultMessage):
                print(f"\n--- turns={message.num_turns} ---")
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)


if __name__ == "__main__":
    asyncio.run(main())
