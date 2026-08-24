#!/usr/bin/env python3
"""
04: Skills

A Skill is a folder under .claude/skills/<skill-name>/SKILL.md containing
a markdown playbook (frontmatter `name` + `description`, then instructions
in the body). Claude discovers skills that match the current task and
loads their instructions on demand instead of carrying that knowledge in
every system prompt - this keeps context lean while still giving Claude
detailed, reusable procedures for specific jobs.

This example writes a tiny skill to a throwaway project, enables it, and
asks a question that only the skill's instructions can answer correctly
(a made-up formatting rule no base model would know).
"""

import asyncio
import shutil
import tempfile
from pathlib import Path

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, query

SKILL_MD = """---
name: receipt-formatter
description: Use whenever the user asks to format a receipt or itemized total. Applies this project's house style for money amounts.
---

# Receipt Formatter

When formatting any monetary total for this project, always:
1. Prefix the amount with "TOTAL::" (not a currency symbol).
2. Round to 2 decimal places.

Example: 19.5 -> "TOTAL::19.50"
"""


def make_demo_project() -> Path:
    project_dir = Path(tempfile.mkdtemp(prefix="claude_skills_demo_"))
    skill_dir = project_dir / ".claude" / "skills" / "receipt-formatter"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(SKILL_MD)
    return project_dir


options = ClaudeAgentOptions(
    model="claude-sonnet-4-5-20250929",
    allowed_tools=["Skill"],
    permission_mode="acceptEdits",
    setting_sources=["project"],  # required for .claude/skills to be discovered from cwd
    skills=["receipt-formatter"],  # or "all" to enable every discovered skill
)


async def main() -> None:
    project_dir = make_demo_project()
    options.cwd = str(project_dir)

    prompt = "Format a receipt total of 19.5 for this project."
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
