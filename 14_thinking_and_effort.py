#!/usr/bin/env python3
"""
15: Extended thinking and effort levels

Two independent knobs for trading latency/cost against answer quality
on hard problems:

  - `thinking=ThinkingConfigEnabled(...)` gives the model an explicit
    token budget to reason in before answering, surfaced as
    `ThinkingBlock`s you can inspect (or hide with display="omitted").
  - `effort="low"|"medium"|"high"|"xhigh"|"max"` is a coarser dial some
    models support for how hard to try overall, independent of thinking.

This example asks a genuinely tricky logic question with a generous
thinking budget and prints both the reasoning and the final answer.
"""

import asyncio

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    TextBlock,
    ThinkingBlock,
    ThinkingConfigEnabled,
    query,
)

options = ClaudeAgentOptions(
    model="claude-sonnet-4-5-20250929",
    allowed_tools=[],
    permission_mode="default",
    thinking=ThinkingConfigEnabled(type="enabled", budget_tokens=4000, display="summarized"),
    effort="high",
)


async def main() -> None:
    prompt = (
        "Three boxes are labeled 'apples', 'oranges', and 'mixed', but every "
        "label is wrong. You may draw exactly one fruit from exactly one box. "
        "Which box do you draw from, and how do you correctly relabel all three?"
    )
    print(f"Prompt: {prompt}\n")

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, ThinkingBlock):
                    print(f"[thinking] {block.thinking}\n")
                elif isinstance(block, TextBlock):
                    print(block.text)
        elif isinstance(message, ResultMessage):
            print(f"\n--- turns={message.num_turns} cost=${message.total_cost_usd} ---")


if __name__ == "__main__":
    asyncio.run(main())
