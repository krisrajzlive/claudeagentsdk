#!/usr/bin/env python3
"""
14: Session management

Every query has a `session_id` (visible on ResultMessage). Sessions are
persisted to disk per-project, which unlocks three things beyond a
single process's lifetime:

  - `resume=<session_id>` on a later ClaudeAgentOptions continues that
    exact conversation, even from a different script run.
  - `list_sessions()` / `get_session_info()` let you inspect what's on
    disk for a project directory.
  - `fork_session()` branches a past conversation at a point in its
    history without mutating the original.

This example runs one query, then resumes it with a follow-up prompt
in a second query - proving Claude still has the first turn in context.
"""

import asyncio
import shutil
import tempfile
from pathlib import Path

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    TextBlock,
    list_sessions,
    query,
)


async def main() -> None:
    project_dir = Path(tempfile.mkdtemp(prefix="claude_sessions_demo_"))
    session_id: str | None = None

    try:
        first_options = ClaudeAgentOptions(
            model="claude-sonnet-4-5-20250929",
            cwd=str(project_dir),
            allowed_tools=[],
            permission_mode="default",
        )

        print(">>> Turn 1 (new session): pick a number\n")
        async for message in query(prompt="Pick a number between 1 and 10 and remember it.", options=first_options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(block.text)
            elif isinstance(message, ResultMessage):
                session_id = message.session_id
                print(f"--- session_id={session_id} ---")

        print(f"\nSessions on disk for {project_dir}:")
        for info in list_sessions(directory=str(project_dir)):
            print(f"  {info.session_id}")

        resume_options = ClaudeAgentOptions(
            model="claude-sonnet-4-5-20250929",
            cwd=str(project_dir),
            allowed_tools=[],
            permission_mode="default",
            resume=session_id,
        )

        print("\n>>> Turn 2 (resumed session): what number was that?\n")
        async for message in query(prompt="What number did you pick?", options=resume_options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(block.text)
            elif isinstance(message, ResultMessage):
                print(f"--- turns={message.num_turns} ---")
    finally:
        shutil.rmtree(project_dir, ignore_errors=True)


if __name__ == "__main__":
    asyncio.run(main())
