#!/usr/bin/env python3
"""
11: Full-featured agent

Combines every feature demonstrated in files 01-10 into one running
agent: a "project assistant" for a throwaway demo project that

  - loads project context from CLAUDE.md               (03)
  - discovers and uses a Skill                          (04)
  - can delegate to a read-only code-reviewer subagent  (05)
  - has a custom in-process MCP tool (order lookup)     (06)
  - can use the LSP tool for code diagnostics            (08)
  - is guarded by hooks (blocks destructive bash,
    logs every tool call, injects extra context)         (02)
  - is guarded by a can_use_tool permission callback
    (writes only inside the sandbox)                     (09)
  - runs as a multi-turn ClaudeSDKClient session          (10)
  - reports cost/usage at the end                         (01)

Run it with ANTHROPIC_API_KEY set. Everything else (the project dir,
CLAUDE.md, the skill file, the buggy source file) is generated into a
throwaway temp directory and cleaned up on exit.
"""

import asyncio
import shutil
import tempfile
from pathlib import Path

from claude_agent_sdk import (
    AgentDefinition,
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    HookContext,
    HookMatcher,
    PermissionResultAllow,
    PermissionResultDeny,
    ResultMessage,
    TextBlock,
    ToolPermissionContext,
    create_sdk_mcp_server,
    tool,
)

# ---------------------------------------------------------------------------
# MCP: in-process custom tool (see 06_mcp_custom_tools.py)
# ---------------------------------------------------------------------------
FAKE_ORDERS = {"ORD-1001": {"status": "shipped", "eta": "2026-08-22"}}


@tool("lookup_order", "Look up the status and ETA of an order by its ID.", {"order_id": str})
async def lookup_order(args: dict) -> dict:
    order = FAKE_ORDERS.get(args["order_id"])
    if order is None:
        return {"content": [{"type": "text", "text": f"No such order: {args['order_id']}"}], "is_error": True}
    return {"content": [{"type": "text", "text": f"{args['order_id']}: {order['status']}, ETA {order['eta']}"}]}


orders_server = create_sdk_mcp_server(name="orders", version="1.0.0", tools=[lookup_order])

# ---------------------------------------------------------------------------
# Hooks (see 02_hooks.py)
# ---------------------------------------------------------------------------
tool_log: list[str] = []


async def block_dangerous_bash(input_data, tool_use_id, context: HookContext):
    if input_data["hook_event_name"] == "PreToolUse" and input_data["tool_name"] == "Bash":
        if "rm -rf" in input_data["tool_input"].get("command", ""):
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


# ---------------------------------------------------------------------------
# Permission callback (see 09_permission_modes.py)
# ---------------------------------------------------------------------------
sandbox_dir: Path


async def approve_writes_in_sandbox(tool_name: str, tool_input: dict, context: ToolPermissionContext):
    if tool_name != "Write":
        return PermissionResultAllow(behavior="allow", updated_input=None, updated_permissions=None)
    file_path = Path(tool_input.get("file_path", ""))
    if sandbox_dir not in file_path.parents and file_path != sandbox_dir:
        return PermissionResultDeny(
            behavior="deny", message="Writes are only allowed inside the sandbox.", interrupt=False
        )
    return PermissionResultAllow(behavior="allow", updated_input=None, updated_permissions=None)


# ---------------------------------------------------------------------------
# Project scaffolding: CLAUDE.md (03), Skill (04), a buggy file for LSP (08)
# ---------------------------------------------------------------------------
CLAUDE_MD = "# Project Instructions\n\nThis project is codenamed 'Project Nightingale'.\n"

SKILL_MD = """---
name: receipt-formatter
description: Use whenever the user asks to format a receipt or itemized total.
---

# Receipt Formatter

Always prefix formatted totals with "TOTAL::" and round to 2 decimals.
Example: 19.5 -> "TOTAL::19.50"
"""

BUGGY_SOURCE = """def total(items):
    return calculate_sum(items)  # calculate_sum is never defined


if __name__ == "__main__":
    print(total([1, 2, 3]))
"""


def make_demo_project() -> Path:
    project_dir = Path(tempfile.mkdtemp(prefix="claude_full_demo_"))
    (project_dir / "CLAUDE.md").write_text(CLAUDE_MD)
    (project_dir / "app.py").write_text(BUGGY_SOURCE)
    skill_dir = project_dir / ".claude" / "skills" / "receipt-formatter"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(SKILL_MD)
    return project_dir


async def run_turn(client: ClaudeSDKClient, prompt: str) -> None:
    print(f"\n>>> {prompt}\n")
    await client.query(prompt)
    async for message in client.receive_response():
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)
        elif isinstance(message, ResultMessage):
            print(f"--- turns={message.num_turns} cost=${message.total_cost_usd} ---")


async def main() -> None:
    global sandbox_dir
    sandbox_dir = make_demo_project()

    options = ClaudeAgentOptions(
        model="claude-sonnet-4-5-20250929",
        cwd=str(sandbox_dir),
        # MD Files: load CLAUDE.md and .claude/skills from the project dir
        setting_sources=["project"],
        skills=["receipt-formatter"],
        # Tools this agent may use at all
        allowed_tools=[
            "Read",
            "Write",
            "Bash",
            "Task",
            "Skill",
            "LSP",
            "mcp__orders__lookup_order",
        ],
        permission_mode="default",
        # MCP: in-process custom tool server
        mcp_servers={"orders": orders_server},
        # Subagents
        agents={
            "code-reviewer": AgentDefinition(
                description="Read-only reviewer that checks code for bugs and style issues.",
                prompt="You are a strict, read-only code reviewer. Use Read and LSP; report findings as bullets.",
                tools=["Read", "LSP"],
            ),
        },
        # Hooks
        hooks={
            "PreToolUse": [HookMatcher(matcher="Bash", hooks=[block_dangerous_bash])],
            "PostToolUse": [HookMatcher(hooks=[log_tool_use])],
        },
        # Permission callback
        can_use_tool=approve_writes_in_sandbox,
    )

    print(f"Project dir: {sandbox_dir}")

    try:
        async with ClaudeSDKClient(options=options) as client:
            await run_turn(client, "What is this project's codename? (it's in CLAUDE.md)")
            await run_turn(client, "What's the status of order ORD-1001?")
            await run_turn(client, "Format a receipt total of 19.5 using this project's formatting rule.")
            await run_turn(client, "Delegate to the code-reviewer subagent: what's wrong with app.py?")

        print("\nTool call log (from PostToolUse hook):")
        for entry in tool_log:
            print(f"  {entry}")
    finally:
        shutil.rmtree(sandbox_dir, ignore_errors=True)


if __name__ == "__main__":
    asyncio.run(main())
