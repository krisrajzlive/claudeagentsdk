#!/usr/bin/env python3
"""
08: LSP tool

Claude Code can drive a real language server (the same protocol your
editor uses) instead of guessing about code from plain text. The built-in
LSP tool gives Claude language-aware operations - go-to-definition,
find-references, hover info, and live diagnostics - which catches things
grep-and-read can miss, like a name that resolves to the wrong symbol.

This example writes a tiny Python file with a genuine bug (a call to an
undefined function) into a throwaway project and asks Claude to use LSP
diagnostics to find it, rather than just reading the source.
"""

import asyncio
import shutil
import tempfile
from pathlib import Path

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, query

BUGGY_SOURCE = """def total(items):
    return calculate_sum(items)  # calculate_sum is never defined anywhere


if __name__ == "__main__":
    print(total([1, 2, 3]))
"""


def make_demo_project() -> Path:
    project_dir = Path(tempfile.mkdtemp(prefix="claude_lsp_demo_"))
    (project_dir / "app.py").write_text(BUGGY_SOURCE)
    return project_dir


options = ClaudeAgentOptions(
    model="claude-sonnet-4-5-20250929",
    allowed_tools=["LSP", "Read"],
    permission_mode="acceptEdits",
)


async def main() -> None:
    project_dir = make_demo_project()
    options.cwd = str(project_dir)

    prompt = "Use the language server to check app.py for diagnostics and tell me exactly what's wrong."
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
