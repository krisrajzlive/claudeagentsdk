# Local Setup (Windows)

The lab files were written for a Linux container (LiteLLM proxy + `/root/markers`).
To run them on this machine, the following was done / is required.

## Done for you

- **`claude-agent-sdk` installed** — `pip install claude-agent-sdk` (v0.2.140), via
  [requirements.txt](requirements.txt).
- **Marker paths fixed** — task scripts now write to a local `markers/` folder next to
  the script instead of the Linux-only `/root/markers`.
- **`.gitignore` added** — keeps `markers/`, `__pycache__/`, and venvs out of git.

## Still required from you

1. **Claude Code CLI** — already installed and on `PATH` (`claude --version` → `2.1.217`).
   The SDK shells out to this binary, so no action needed unless it's missing.

2. **Set `ANTHROPIC_API_KEY`** (required). In PowerShell:
   ```powershell
   $env:ANTHROPIC_API_KEY = "sk-ant-..."
   ```
   Without it, `query()` calls will fail auth.

3. **`ANTHROPIC_BASE_URL`** (optional). The original lab points this at a local
   LiteLLM proxy (`http://localhost:4000`) that routes `claude-sonnet-4-6` to a
   backend model. You don't have that proxy running locally, so either:
   - Leave `ANTHROPIC_BASE_URL` unset and call the real Anthropic API directly
     (works as-is, since `os.getenv` returns `None` and the SDK falls back to
     the default endpoint), **or**
   - Stand up your own LiteLLM proxy and set `ANTHROPIC_BASE_URL` to it.

4. **Model name** — the task files hardcode `model="claude-sonnet-4-20250514"`.
   Change this to whatever model you actually have access to via your API key
   (e.g. `claude-sonnet-4-5-20250929`) if that model isn't available.

5. **AWS CLI** (Task 5 only) — install and `aws configure` with credentials if you
   want `aws sts get-caller-identity` to succeed when Claude runs it via the Bash tool.
   Without valid AWS credentials, Claude will still run the command but the CLI call
   itself will fail (which is fine for observing the Bash-tool flow).

## Install & run

```bash
pip install -r requirements.txt
python task3_first_query.py
python task4_extract_response.py
python task5_aws_identity.py
```

Completion markers land in `./markers/` instead of `/root/markers/`.
