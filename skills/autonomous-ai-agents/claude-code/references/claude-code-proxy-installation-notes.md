# Claude Code Proxy — Installation and Diagnostics Notes

## Summary

Claude Code speaks Anthropic API format (`POST /v1/messages`). Most non-Anthropic providers (DeepSeek, OpenRouter, EastAI, OpenAI) speak OpenAI format (`POST /v1/chat/completions`). A proxy is needed to translate.

## Two Proxy Options

### Option A: Custom Python Proxy (lightweight)

Location: `/opt/data/scripts/anthropic_deepseek_proxy.py`

A synchronous single-threaded proxy. Converts Anthropic → OpenAI format and back.

```bash
python3 /opt/data/scripts/anthropic_deepseek_proxy.py <port>
```

Limitation: synchronous, single-threaded. Good for dev testing.

### Option B: claude-code-proxy (production-ready)

GitHub: https://github.com/fuergaosi233/claude-code-proxy

Installation:
```bash
cd /opt
git clone https://github.com/fuergaosi233/claude-code-proxy
cd claude-code-proxy
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

Configure `.env`:
```
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=https://api.deepseek.com/v1
BIG_MODEL=deepseek-chat
MIDDLE_MODEL=deepseek-chat
SMALL_MODEL=deepseek-chat
```

Run (port 8082 by default):
```bash
source .venv/bin/activate && python start_proxy.py
```

## Verification

```bash
curl -s http://localhost:8082/v1/messages \
  -H "x-api-key: test" \
  -H "Content-Type: application/json" \
  -d '{"model":"deepseek-chat","messages":[{"role":"user","content":"say ok"}],"max_tokens":10}'
```

## Claude Code Config for Proxy

```bash
export ANTHROPIC_BASE_URL=http://localhost:8082
export ANTHROPIC_AUTH_TOKEN=any-string   # proxy ignores this
export ANTHROPIC_MODEL=deepseek-chat
```

## Known Failure: Headless Server Auth

Claude Code v2.1.167 **still requires OAuth** even with `--bare` + `ANTHROPIC_API_KEY` when using a non-Anthropic base URL. On a headless Linux server without a browser, there is no known auth method that works for third-party providers.

Only known working setup: user's Windows PC running Claude Code with DeepSeek through `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic` and `ANTHROPIC_AUTH_TOKEN`.

All proxy attempts on this server failed because **the backend API (DeepSeek, EastAI, OpenRouter) returned 401** from the server IP. This is a network-level restriction, not a proxy problem.
