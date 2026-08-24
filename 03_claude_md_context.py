#!/usr/bin/env python3
"""
03: CLAUDE.md / project markdown context

Claude Code automatically reads project instructions out of CLAUDE.md
files (and .claude/settings.json) when `setting_sources` includes
"project" and `cwd` points at that project. This is how a codebase's
conventions, constitution, or house style reach the model without you
repeating them in every prompt.

This example creates a throwaway project directory with a CLAUDE.md,
points the SDK at it, and asks a question that only makes sense if the
model actually read that file - proving the markdown context loaded.
"""

import asyncio
import shutil
import tempfile
from pathlib import Path

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, query


def make_demo_project() -> Path:
    project_dir = Path(tempfile.mkdtemp(prefix="claude_md_demo_"))
    (project_dir / "CLAUDE.md").write_text(
        "# Project Instructions\n\n"
        "This project's secret codename is 'Project Nightingale'.\n"
        "Always answer in a single short sentence.\n"
    )
    return project_dir


options = ClaudeAgentOptions(
    model="claude-sonnet-4-5-20250929",
    allowed_tools=[],
    permission_mode="default",
    setting_sources=["project"],  # load CLAUDE.md / .claude/settings.json from cwd
)


async def main() -> None:
    project_dir = make_demo_project()
    options.cwd = str(project_dir)

    prompt = "What is this project's codename? Follow the project's own answer-format rule."
    print(f"Project dir: {project_dir}")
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
        shutil.rmtree(project_dir, ignore_errors=True)


if __name__ == "__main__":
    asyncio.run(main())
