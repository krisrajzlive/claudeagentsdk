#!/usr/bin/env python3
"""
09: Permission handling

Two layers control what a tool call is allowed to do:
  - `permission_mode` sets the overall policy (default = ask for
    anything risky, acceptEdits = auto-approve file edits, plan = plan
    only, no execution, bypassPermissions = never ask).
  - `can_use_tool` is a per-call Python callback that runs *regardless*
    of mode - your last word on whether a specific tool call proceeds,
    with the actual tool name and arguments in front of you. Hooks (see
    02_hooks.py) can also deny, but can_use_tool is the dedicated
    approval hook and is easier to reason about for this purpose.

This example approves Read calls automatically but requires the
in-process callback to explicitly approve every Write, and rejects
writes outside the sandbox directory.
"""

import asyncio
import shutil
import tempfile
from pathlib import Path

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    PermissionResultAllow,
    PermissionResultDeny,
    ResultMessage,
    TextBlock,
    ToolPermissionContext,
    query,
)


def make_sandbox() -> Path:
    return Path(tempfile.mkdtemp(prefix="claude_permissions_demo_"))


async def approve_writes_in_sandbox(tool_name: str, tool_input: dict, context: ToolPermissionContext):
    if tool_name != "Write":
        return PermissionResultAllow(behavior="allow", updated_input=None, updated_permissions=None)

    file_path = Path(tool_input.get("file_path", ""))
    print(f"  [can_use_tool] Write requested -> {file_path}")

    if sandbox_dir not in file_path.parents and file_path != sandbox_dir:
        return PermissionResultDeny(
            behavior="deny", message="Writes are only allowed inside the sandbox directory.", interrupt=False
        )
    return PermissionResultAllow(behavior="allow", updated_input=None, updated_permissions=None)


sandbox_dir: Path


async def main() -> None:
    global sandbox_dir
    sandbox_dir = make_sandbox()

    options = ClaudeAgentOptions(
        model="claude-sonnet-4-5-20250929",
        cwd=str(sandbox_dir),
        allowed_tools=["Read", "Write"],
        permission_mode="default",
        can_use_tool=approve_writes_in_sandbox,
    )

    prompt = f"Write a file named note.txt with the text 'hi' inside {sandbox_dir}."
    print(f"Sandbox dir: {sandbox_dir}")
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
        shutil.rmtree(sandbox_dir, ignore_errors=True)


if __name__ == "__main__":
    asyncio.run(main())
