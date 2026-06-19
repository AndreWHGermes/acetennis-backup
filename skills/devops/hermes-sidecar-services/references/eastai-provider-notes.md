# EastAI Provider Notes

**Website:** https://token.eastai.com/
**Endpoint:** `https://token.eastai.com/v1/chat/completions`
**Auth:** Bearer token (`sk-gJK...`)
**Models:** `gpt-3.5-turbo`, `deepseek-chat`, and 40+ via unified OpenAI-compatible API
**Account login:** User `linjuan` / Pass `LingJuan123` — login failed on 11.06.2026 ("incorrect or banned")

## Account Groups (defined by EastAI)

- **Default** — основной пул (main pool)
- **Groupable** — официальная пересылка (official relay)
- **Yunzhou** — официальный агент (official agent)

Different token prices per group.

## Key Points

- EastAI exposes an **OpenAI-compatible** API (`/v1/chat/completions`), NOT an Anthropic-compatible one
- This means it works directly with the `claude-code-proxy` (which converts Anthropic→OpenAI format)
- The proxy `.env` config for EastAI:
  ```bash
  OPENAI_API_KEY=sk-gJK...4GP
  OPENAI_BASE_URL=https://token.eastai.com/v1
  BIG_MODEL=deepseek-chat
  MIDDLE_MODEL=deepseek-chat
  SMALL_MODEL=deepseek-chat
  ```

## Testing

```bash
curl https://token.eastai.com/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-your-key-here" \
  -d '{"model":"gpt-3.5-turbo","messages":[{"role":"user","content":"test"}],"temperature":0.7}'
```

## Login Attempt (11.06.2026)

The account `linjuan` with password `LingJuan123` was tested via browser login to `https://token.eastai.com/`. Login form returned: *"Username or password is incorrect, or user has been banned"*.

Tried both `linjuan` (username) and `linjuan@token.eastai.com` (email guess) — same error.

### Recommended actions if EastAI needed again:
1. Ask user (Линьзуань) to check if she can still access her account
2. Suggest password reset via "Forgot password?" link
3. Or generate a new token directly if she has dashboard access

## Troubleshooting

- `401 "Invalid token"` — key expired or blocked from this server IP
- The key format is `sk-gJK...4GP` (~64 chars)
- Both the original key and the replacement key returned 401 on 11.06.2026
- Login to token.eastai.com also failed — account may be banned or credentials outdated
