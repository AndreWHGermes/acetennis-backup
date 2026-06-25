# Cloud Code — DeepSeek Workaround

When Codex CLI is unavailable or incompatible with the available provider (DeepSeek), use the custom `cloud-code.py` script instead.

## Location

`/opt/data/tools/cloud-code.py`

## Requirements

- Python 3.13+
- `openai` Python package installed (`pip install openai`)
- DeepSeek API key in either:
  - Environment variable `DEEPSEEK_API_KEY`
  - `/opt/data/.env` with `DEEPSEEK_API_KEY=sk-...`

## Usage

```bash
# Generate code
python3 /opt/data/tools/cloud-code.py "напиши парсер цен на Python"

# Generate and execute
python3 /opt/data/tools/cloud-code.py "hello world" --exec

# Edit an existing file
python3 /opt/data/tools/cloud-code.py --file /path/to/file.py "добавь обработку ошибок"

# Explain existing code
python3 /opt/data/tools/cloud-code.py --explain /path/to/file.py

# Use a specific model
python3 /opt/data/tools/cloud-code.py "промпт" --model deepseek-chat
```

## How it works

- Uses the standard OpenAI Python library (`openai.ChatCompletion`)
- Points to `https://api.deepseek.com/v1` as base URL
- Uses `deepseek-chat` model by default
- Generated code runs in `/opt/data/sandboxes/` for isolation
- Backups original files before editing (`.bak` suffix)

## Why not Codex CLI

Codex CLI v0.5.0+ uses OpenAI's Responses API with WebSocket transport. DeepSeek (and most non-OpenAI providers) only support standard REST Chat Completions API. The two protocols are incompatible.

## Pitfalls

- The `.env` file may contain multiple `DEEPSEEK_API_KEY` lines. The script picks the LAST one with a key longer than 10 characters (skips placeholder values like `***`)
- Generated code runs in a temporary file inside `/opt/data/sandboxes/` — ensure this directory exists
- Large generation requests may timeout. Keep prompts focused on single files/modules
