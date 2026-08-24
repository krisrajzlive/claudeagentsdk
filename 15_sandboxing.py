#!/usr/bin/env python3
"""
16: Sandboxing

`allowed_tools` controls *which* tools Claude may call; `sandbox=`
controls what those tools can actually reach once running - independent
of the model's cooperation. `SandboxSettings` restricts Bash to a
sandboxed execution environment and can lock its network access down to
an explicit domain allowlist.

`SandboxSettings` / `SandboxNetworkConfig` are TypedDicts with every key
optional (`total=False`) - only set the ones you care about.

This example allows Bash but confines its network access to nothing but
pypi.org, then asks Claude to try reaching two different hosts so you
can see the allowlist actually bite.
"""

import asyncio

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, query

options = ClaudeAgentOptions(
    model="claude-sonnet-4-5-20250929",
    allowed_tools=["Bash"],
    permission_mode="acceptEdits",
    sandbox={
        "enabled": True,
        "autoAllowBashIfSandboxed": True,
        "network": {
            "allowedDomains": ["pypi.org"],
        },
    },
)


async def main() -> None:
    prompt = (
        "Using Bash and curl, try to reach https://pypi.org and then "
        "https://example.com. Report the outcome of each attempt."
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
