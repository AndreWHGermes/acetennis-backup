# Cloud Code with DeepSeek — Chief Programmer's Coding Tool

## What it is

Cloud Code is NOT an agent — it's a **tool** that Chief Programmer uses to generate, edit, and test code. It replaces manual coding for boilerplate, parsers, API clients, and scripts.

## Components

| Component | Path | Purpose |
|---|---|---|
| Python script | `/opt/data/tools/cloud-code.py` | Main engine — sends prompts to DeepSeek, returns code |
| Shell wrapper | `/opt/data/tools/cloud-code.sh` | Convenience CLI (`cloud-code "prompt" --exec`) |
| Backend | DeepSeek API `deepseek-chat` | Code generation model |

## Multi-Agent Access Levels

Cloud Code is available to multiple agents, each at an appropriate access level:

| Agent | Access | What they use it for |
|---|---|---|
| **chief-programmer** | Full | Generate, edit, execute any code |
| **scout** | Limited | Prototype solutions, test API calls, verify hypotheses |
| **rlm-analyst** | Limited | Generate analysis scripts, data viz, calculations |
| **keeper** | Limited | Generate monitoring scripts, metric collectors, report tools |
| **critic** | Read-only | `--explain` only — understand code during review, never write |
| *(copywriter, designer, synthesizer)* | None | Don't need code generation |

## Usage

```bash
# Generate code (any agent with Limited or Full access)
cloud-code "write a price parser in Python using aiohttp"

# Generate + execute (Full only)
cloud-code "write hello world" --exec

# Edit existing file (Full only)
cloud-code --file /opt/data/project/main.py "add error handling with retry"

# Explain code (Read-only or Limited)
cloud-code --explain /opt/data/app/some_module.py

# Find bugs (Critic use case)
cloud-code "find bugs in this code: [paste code here]"
```

## Installation

```bash
# Cloud Code script
chmod +x /opt/data/tools/cloud-code.py

# Shell wrapper
chmod +x /opt/data/tools/cloud-code.sh
```

## Requirements

- `openai` Python package (for the OpenAI-compatible DeepSeek API)
- `DEEPSEEK_API_KEY` in `/opt/data/.env`

## How it connects

The script uses the OpenAI Python library with DeepSeek's API endpoint (`https://api.deepseek.com/v1`). DeepSeek is OpenAI-API-compatible, so no separate SDK is needed.

## Pitfalls

| Pitfall | Workaround |
|---|---|
| **`.env` has duplicate DEEPSEEK_API_KEY** | First key might be placeholder `***`. Script reads LAST valid key (>10 chars, != `***`). Add real key AFTER placeholder in `.env`. |
| **Codex CLI (OpenAI) doesn't work with DeepSeek** | OpenAI Codex CLI uses WebSockets and Responses API — DeepSeek doesn't support either. Don't use it. Use the Python script instead. |
| **Aider fails to install (numpy build)** | `uv tool install aider-chat` fails due to numpy C extension build. Use the custom Python script which only needs `openai` package. |
| **No GPU** | DeepSeek API is cloud-based. No GPU needed on the server. |
