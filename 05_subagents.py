#!/usr/bin/env python3
"""
05: Subagents

Subagents are named, purpose-built personas the main agent can delegate
to via the built-in Task tool - each with its own system prompt, its own
restricted tool list, and optionally its own model. They're useful for
splitting a job into specialists (e.g. a read-only "code-reviewer" that
can never edit files) instead of trusting one general agent with
everything.

This example defines a "code-reviewer" subagent that can only Read and
Grep (no Write/Edit/Bash), and asks the main agent to use it.
"""

import asyncio

from claude_agent_sdk import AgentDefinition, AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, query

options = ClaudeAgentOptions(
    model="claude-sonnet-4-5-20250929",
    allowed_tools=["Task", "Read", "Grep"],
    permission_mode="acceptEdits",
    agents={
        "code-reviewer": AgentDefinition(
            description="Read-only reviewer that checks code for bugs and style issues. Cannot edit files.",
            prompt=(
                "You are a strict, read-only code reviewer. Use Read and Grep to inspect "
                "code, then report findings as a short bullet list. Never suggest using "
                "Write, Edit, or Bash - you don't have access to them."
            ),
            tools=["Read", "Grep"],
            model="claude-sonnet-4-5-20250929",
        ),
    },
)


async def main() -> None:
    prompt = (
        "Delegate to the code-reviewer subagent: review this snippet for issues and "
        "list them.\n\ndef add(a, b):\n    return a+b\n\nprint(add(1))"
    )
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
