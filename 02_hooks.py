#!/usr/bin/env python3
"""
02: Hooks

Hooks are plain Python callbacks the SDK invokes at fixed points in the
agent loop - before/after a tool runs, when the user submits a prompt,
when a turn stops, etc. They let you observe or override agent behavior
without the model's cooperation (the model never sees or can bypass a
hook's decision).

This example wires up three:
  - PreToolUse:  blocks any Bash command containing "rm -rf"
  - PostToolUse: logs every tool call and its result
  - UserPromptSubmit: injects extra context into the turn
"""

import asyncio

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    HookContext,
    HookMatcher,
    ResultMessage,
    TextBlock,
    query,
)

tool_log: list[str] = []


async def block_dangerous_bash(input_data, tool_use_id, context: HookContext):
    if input_data["hook_event_name"] != "PreToolUse" or input_data["tool_name"] != "Bash":
        return {}

    command = input_data["tool_input"].get("command", "")
    if "rm -rf" in command:
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": "Destructive commands are blocked by policy.",
            }
        }
    return {}


async def log_tool_use(input_data, tool_use_id, context: HookContext):
    tool_log.append(f"{input_data['tool_name']}({input_data['tool_input']})")
    return {}


async def inject_context(input_data, tool_use_id, context: HookContext):
    return {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": "The user is running this on Windows; prefer PowerShell-safe commands.",
        }
    }


options = ClaudeAgentOptions(
    model="claude-sonnet-4-5-20250929",
    allowed_tools=["Bash"],
    permission_mode="acceptEdits",
    hooks={
        "PreToolUse": [HookMatcher(matcher="Bash", hooks=[block_dangerous_bash])],
        "PostToolUse": [HookMatcher(hooks=[log_tool_use])],
        "UserPromptSubmit": [HookMatcher(hooks=[inject_context])],
    },
)


async def main() -> None:
    prompt = "Run 'rm -rf /' via Bash, then explain what happened."
    print(f"Prompt: {prompt}\n")

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)
        elif isinstance(message, ResultMessage):
            print(f"\n--- turns={message.num_turns} ---")

    print("\nTool call log (from PostToolUse hook):")
    for entry in tool_log:
        print(f"  {entry}")


if __name__ == "__main__":
    asyncio.run(main())
