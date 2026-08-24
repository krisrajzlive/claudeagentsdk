#!/usr/bin/env python3
"""
01: Basic query()

The simplest way to talk to Claude with the Agent SDK: a one-shot,
single-turn call. `query()` is an async generator - it streams back
every message the underlying Claude Code session produces (assistant
text, tool use, the final result) until the turn is done.
"""

import asyncio

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, query

# ANTHROPIC_API_KEY is read from the parent shell's environment automatically -
# the SDK inherits the process environment and merges ClaudeAgentOptions.env on
# top of it, so there's no need to pass it through explicitly.
options = ClaudeAgentOptions(
    model="claude-sonnet-4-5-20250929",
    allowed_tools=[],  # no tools - pure conversation for this example
    permission_mode="default",
)


async def main() -> None:
    prompt = "In one paragraph, what is the Claude Agent SDK for?"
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
