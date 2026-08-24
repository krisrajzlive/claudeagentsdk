#!/usr/bin/env python3
"""
12: WebSearch / WebFetch

Two more built-in tools, enabled the same way as Bash or LSP: WebSearch
lets Claude search the live web and get back result snippets/citations;
WebFetch retrieves and summarizes a specific URL's content. Together
they let an agent answer questions your training data can't - anything
time-sensitive or behind a URL the user hands you.
"""

import asyncio

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, query

options = ClaudeAgentOptions(
    model="claude-sonnet-4-5-20250929",
    allowed_tools=["WebSearch", "WebFetch"],
    permission_mode="acceptEdits",
)


async def main() -> None:
    prompt = (
        "Search the web for the current stable version of Python, then fetch "
        "https://www.python.org/downloads/ and confirm it matches what you found."
    )
    print(f"Prompt: {prompt}\n")

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)
        elif isinstance(message, ResultMessage):
            print(f"\n--- turns={message.num_turns} cost=${message.total_cost_usd} ---")


if __name__ == "__main__":
    asyncio.run(main())
