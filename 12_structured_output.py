#!/usr/bin/env python3
"""
13: Structured output

Instead of parsing free-form text out of TextBlocks, give the agent a
JSON schema via `output_format` and it returns data that actually
matches it. The parsed result lands in `ResultMessage.structured_output`
- no regex, no "please respond only in JSON" prompt-wrangling.
"""

import asyncio
import json

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, query

RECIPE_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "minutes": {"type": "integer"},
        "ingredients": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["name", "minutes", "ingredients"],
}

options = ClaudeAgentOptions(
    model="claude-sonnet-4-5-20250929",
    allowed_tools=[],
    permission_mode="default",
    output_format={"type": "json_schema", "schema": RECIPE_SCHEMA},
)


async def main() -> None:
    prompt = "Give me a simple recipe for scrambled eggs."
    print(f"Prompt: {prompt}\n")

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)
        elif isinstance(message, ResultMessage):
            print("\nStructured output:")
            print(json.dumps(message.structured_output, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
