# Claude Agent SDK - Feature Demos

Sixteen runnable Python scripts. Files 01-15 each demonstrate one Claude
Agent SDK feature in isolation; file 16 wires all of the core ones
together into a single "project assistant" agent. Every script is
self-contained - any project files a demo needs (CLAUDE.md, a skill, a
buggy source file) are generated into a throwaway temp directory and
deleted on exit.

Every type/field used here was checked directly against the installed
`claude-agent-sdk` package - not guessed from memory - so the API calls
match what's actually importable.

## Setup (uv)

```bash
uv venv
uv pip install -r requirements.txt
```

Set your API key before running anything:

```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
```

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

Then run any script with:

```bash
uv run python 01_basic_query.py
```

(If you're logged in via `claude login` instead of an API key, that
session is used automatically - you don't need `ANTHROPIC_API_KEY` set.)

Two scripts have an extra dependency:
- **07** (external MCP server) needs Node.js/`npx` on PATH.
- **11** (WebSearch/WebFetch) needs those tools enabled on your account/plan.

## Files

| File | Feature | What it shows |
|---|---|---|
| [01_basic_query.py](01_basic_query.py) | Foundation | One-shot `query()`, streaming message types, cost/usage from `ResultMessage` |
| [02_hooks.py](02_hooks.py) | **Hooks** | `PreToolUse` blocking a dangerous Bash command, `PostToolUse` logging, `UserPromptSubmit` context injection |
| [03_claude_md_context.py](03_claude_md_context.py) | **MD Files** | `CLAUDE.md` project instructions auto-loaded via `setting_sources=["project"]` |
| [04_skills.py](04_skills.py) | **Skills** | A `.claude/skills/<name>/SKILL.md` playbook discovered and applied by Claude |
| [05_subagents.py](05_subagents.py) | **Sub-Agents** | `AgentDefinition` - a read-only "code-reviewer" persona invoked via the `Task` tool |
| [06_mcp_custom_tools.py](06_mcp_custom_tools.py) | **MCP** (in-process) | `@tool` + `create_sdk_mcp_server` - a custom Python tool with no subprocess |
| [07_mcp_external_server.py](07_mcp_external_server.py) | **MCP** (external) | Wiring an external stdio MCP server (reference filesystem server via `npx`) |
| [08_lsp_tool.py](08_lsp_tool.py) | **LSP** | The built-in `LSP` tool for language-aware diagnostics instead of grep-and-read |
| [09_permission_modes.py](09_permission_modes.py) | Permissions | `can_use_tool` callback approving/denying individual tool calls at runtime |
| [10_streaming_client.py](10_streaming_client.py) | Multi-turn | `ClaudeSDKClient` for a stateful conversation across turns, plus `interrupt()` |
| [11_web_tools.py](11_web_tools.py) | Web access | Built-in `WebSearch` + `WebFetch` tools |
| [12_structured_output.py](12_structured_output.py) | Structured output | `output_format` (JSON schema) -> `ResultMessage.structured_output` |
| [13_session_management.py](13_session_management.py) | Sessions | `resume=`, `list_sessions()` - continuing a conversation across separate script runs |
| [14_thinking_and_effort.py](14_thinking_and_effort.py) | Reasoning controls | Extended `thinking` budget + `effort` level on a hard logic problem |
| [15_sandboxing.py](15_sandboxing.py) | Sandboxing | `sandbox=` network domain allowlist, independent of `allowed_tools` |
| [16_full_featured_agent.py](16_full_featured_agent.py) | **Everything** | 02-10's features combined into one agent: CLAUDE.md + a skill + a subagent + a custom MCP tool + LSP + hooks + a permission callback, run as a multi-turn session |

## Features touched on but without a dedicated file

- **Session forking** - `fork_session()` branches a past conversation at
  a point in its history without mutating the original; same family as
  13's `resume=`.
- **Plugins** - `plugins=[SdkPluginConfig(...)]` bundles skills/agents/
  hooks as an installable unit rather than wiring each piece by hand the
  way these demos do.
- **Custom permission UI** - `permission_prompt_tool_name` lets you
  route permission prompts through your own MCP tool instead of the
  callback shown in 09.

## Notes

- All 16 scripts were syntax-checked, import-checked (module-level SDK
  object construction runs without error), and smoke-run end-to-end
  against the real `claude` CLI subprocess - each one gets correctly
  through option construction, subprocess spawn, and message parsing.
  Full runs to a completed model answer require your own valid
  `ANTHROPIC_API_KEY` or `claude login` session.
