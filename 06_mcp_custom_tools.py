#!/usr/bin/env python3
"""
06: MCP - in-process custom tools

MCP (Model Context Protocol) is how Claude Code talks to tool servers,
whether they're external processes or, as here, plain Python functions
running inside your own script. `@tool` turns an async function into an
MCP tool definition; `create_sdk_mcp_server` bundles a set of them into a
server the agent can call - no subprocess, no network hop.

This example exposes a tiny "order lookup" tool backed by an in-memory
dict, so Claude can answer a question your training data could never
contain.
"""

import asyncio

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    TextBlock,
    create_sdk_mcp_server,
    query,
    tool,
)

FAKE_ORDERS = {
    "ORD-1001": {"status": "shipped", "eta": "2026-08-22"},
    "ORD-1002": {"status": "processing", "eta": "2026-08-25"},
}


@tool("lookup_order", "Look up the status and ETA of an order by its ID.", {"order_id": str})
async def lookup_order(args: dict) -> dict:
    order = FAKE_ORDERS.get(args["order_id"])
    if order is None:
        return {"content": [{"type": "text", "text": f"No such order: {args['order_id']}"}], "is_error": True}
    return {
        "content": [
            {"type": "text", "text": f"{args['order_id']}: {order['status']}, ETA {order['eta']}"}
        ]
    }


orders_server = create_sdk_mcp_server(name="orders", version="1.0.0", tools=[lookup_order])

options = ClaudeAgentOptions(
    model="claude-sonnet-4-5-20250929",
    mcp_servers={"orders": orders_server},
    # SDK MCP tool names are namespaced: mcp__<server_name>__<tool_name>
    allowed_tools=["mcp__orders__lookup_order"],
    permission_mode="acceptEdits",
)


async def main() -> None:
    prompt = "What's the status of order ORD-1002?"
    print(f"Prompt: {prompt}\n")

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)
        elif isinstance(message, ResultMessage):
            print(f"\n--- turns={message.num_turns} ---")


if __name__ == "__main__":
    asyncio.run(main())
