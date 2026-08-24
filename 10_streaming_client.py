#!/usr/bin/env python3
"""
10: ClaudeSDKClient - multi-turn streaming conversations

`query()` (see 01_basic_query.py) is one-shot: connect, ask, get the
full answer, disconnect. `ClaudeSDKClient` keeps a session open so you
can hold a real back-and-forth conversation - Claude remembers earlier
turns - and lets you interrupt a turn in progress.

This example asks a question, waits for the full answer, asks a
follow-up that only makes sense with that context still loaded, then
demonstrates `interrupt()` on a third turn.
"""

import asyncio

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ClaudeSDKClient, ResultMessage, TextBlock

options = ClaudeAgentOptions(
    model="claude-sonnet-4-5-20250929",
    allowed_tools=[],
    permission_mode="default",
)


async def print_response(client: ClaudeSDKClient) -> None:
    async for message in client.receive_response():
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)
        elif isinstance(message, ResultMessage):
            print(f"--- turns={message.num_turns} ---")


async def main() -> None:
    async with ClaudeSDKClient(options=options) as client:
        print("Turn 1: pick a number\n")
        await client.query("Pick a random number between 1 and 100 and tell me what it is.")
        await print_response(client)

        print("\nTurn 2: follow-up referencing turn 1\n")
        await client.query("Was that number even or odd?")
        await print_response(client)

        print("\nTurn 3: demonstrate interrupt()\n")
        await client.query("Count slowly from 1 to 20, one number at a time.")
        await asyncio.sleep(2)  # let it start responding
        await client.interrupt()
        print("(interrupted)")


if __name__ == "__main__":
    asyncio.run(main())
