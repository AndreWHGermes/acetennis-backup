# Groq — Free API Tier

## Overview
GroqCloud offers a **generous free tier** for LLM inference — no credit card required, just email registration. Extremely fast inference hardware.

## Available Free Models
| Model | Type | Notes |
|---|---|---|
| Llama 4 Scout | Text + Vision | Meta, 109B MoE (17B active) |
| Llama 3.3 70B | Text | Meta, good general purpose |
| Qwen 3 32B | Text | Alibaba, strong reasoning (QwQ) |
| GPT OSS 120B | Text + Function Calling | Open-source LLM |
| GPT OSS 20B | Text + Function Calling | Lightweight |
| Whisper Large v3 | Speech-to-Text | OpenAI |
| Whisper Large v3 Turbo | Speech-to-Text | Faster variant |
| Orpheus | Text-to-Speech | Multiple languages |

## Rate Limits (Free Tier)
- ~30 requests/minute (varies by model)
- No daily cap advertised

## Registration Flow

### Via Email
1. Navigate to `https://console.groq.com/`
2. Click "Create Account or Login" → enter email
3. Email sent with confirmation code
4. Enter code → choose name → set password → done

### Via GitHub
1. Click "Continue with GitHub"
2. Authorize Groq app (needs browser-based GitHub login)
3. Works if GitHub session is active

## API Configuration

```yaml
# Hermes config (provider section)
providers:
  groq:
    api_key: gsk_<your_key>
    base_url: https://api.groq.com/openai/v1
```

```bash
# Environment variable
export GROQ_API_KEY="gsk_<key>"
```

**API Key format:** `gsk_...` (starts with `gsk_`)

**API endpoint:** `https://api.groq.com/openai/v1` (OpenAI-compatible)

### Test via curl
```bash
curl https://api.groq.com/openai/v1/chat/completions \
  -H "Authorization: Bearer gsk_<key>" \
  -H "Content-Type: application/json" \
  -d '{"model":"llama-3.3-70b-versatile","messages":[{"role":"user","content":"hello"}],"temperature":0.7}'
```

## Known Issues

1. **Email verification loop** — if browser closes before code is entered, re-send via "Try again"
2. **Google blocks this browser** — if using Gmail for verification, user must check email manually (on phone). Alternative: register via GitHub or use a different email provider
3. **No Russian models** — mainly Llama/Meta, Qwen (Alibaba), and custom OSS models
4. **Not suitable for production** — free tier has rate limits, use paid providers for production workloads

## When to Use Groq
- As a **free fallback** when DeepSeek/OpenRouter are down
- For **quick tests** and prototyping (30 req/min is usually enough)
- For **Whisper STT** (speech recognition) — faster than local whisper
- For **vision tasks** (Llama 4 Scout supports images)
