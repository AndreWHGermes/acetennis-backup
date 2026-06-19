# Claude Code + DeepSeek Setup Guide (User's Official Instructions)

> User provided these instructions during 2026-06-06 session. This is the canonical setup procedure.

## Step 1 — Install Node.js 18+

```bash
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs
node --version  # должно быть 18+
```

## Step 2 — Install Claude Code

```bash
npm install -g @anthropic-ai/claude-code
# May need sudo on Linux: sudo npm install -g @anthropic-ai/claude-code
claude --version  # проверка установки
```

## Step 3 — Get DeepSeek API Key

Register at [platform.deepseek.com](https://platform.deepseek.com/api_keys) and create an API key.

## Step 4 — Configure Environment Variables

DeepSeek provides an Anthropic-compatible endpoint at `https://api.deepseek.com/anthropic`.

```bash
export ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic
export ANTHROPIC_AUTH_TOKEN=<your DeepSeek API Key>
export ANTHROPIC_MODEL=deepseek-v4-pro
export ANTHROPIC_DEFAULT_OPUS_MODEL=deepseek-v4-pro
export ANTHROPIC_DEFAULT_SONNET_MODEL=deepseek-v4-pro
export ANTHROPIC_DEFAULT_HAIKU_MODEL=deepseek-v4-flash
export CLAUDE_CODE_SUBAGENT_MODEL=deepseek-v4-flash
export CLAUDE_CODE_EFFORT_LEVEL=max
```

> **Important:** Use `ANTHROPIC_AUTH_TOKEN`, NOT `ANTHROPIC_API_KEY`. The DeepSeek Anthropic endpoint requires the key as `ANTHROPIC_AUTH_TOKEN`.

Add to `~/.bashrc` or `~/.profile` for persistence:

```bash
nano ~/.bashrc
# вставь все export строки в конец файла
source ~/.bashrc
```

## Step 5 — Launch

```bash
cd /path/to/my-project
claude
```

After startup, run `/status` to verify the base URL points to DeepSeek.

## Model Reference

| Variable | Model | When Used |
|----------|-------|-----------|
| `ANTHROPIC_MODEL` | `deepseek-v4-pro` | Main model |
| `ANTHROPIC_DEFAULT_OPUS_MODEL` | `deepseek-v4-pro` | Complex tasks |
| `ANTHROPIC_DEFAULT_SONNET_MODEL` | `deepseek-v4-pro` | Balanced tasks |
| `ANTHROPIC_DEFAULT_HAIKU_MODEL` | `deepseek-v4-flash` | Fast/cheap tasks |
| `CLAUDE_CODE_SUBAGENT_MODEL` | `deepseek-v4-flash` | Sub-agents |

The `[1m]` suffix (e.g. `deepseek-v4-pro[1m]`) denotes the 1M context window variant.

## Note: Server-Side Authentication Limitation

On this server (EU datacenter, no browser), Claude Code cannot authenticate through the DeepSeek Anthropic endpoint. The endpoint returns 401 from this IP. See `references/deepseek-auth-server-notes.md` for details and workarounds.

## Shell Script (Server)

A convenience script exists at `/opt/data/scripts/claude_deepseek.sh`:

```bash
#!/bin/bash
export ANTHROPIC_BASE_URL="https://api.deepseek.com/anthropic"
export ANTHROPIC_AUTH_TOKEN=***export ANTHROPIC_MODEL="deepseek-v4-pro"
export ANTHROPIC_DEFAULT_OPUS_MODEL="deepseek-v4-pro"
export ANTHROPIC_DEFAULT_SONNET_MODEL="deepseek-v4-pro"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="deepseek-v4-flash"
export CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1
claude "$@"
```
