# EastAI Provider Notes

**Endpoint:** `https://token.eastai.com/v1/chat/completions`
**Auth:** Bearer token (`sk-gJ...`)
**Models:** `deepseek-chat` (tested and working), `gpt-3.5-turbo`

## Key Points

- EastAI exposes an **OpenAI-compatible** API (`/v1/chat/completions`), NOT an Anthropic-compatible one
- This means it works directly with the `claude-code-proxy` (which converts Anthropic→OpenAI format)
- The proxy `.env` config for EastAI:
  ```
  OPENAI_API_KEY=sk-gJ...4GP
  OPENAI_BASE_URL=https://token.eastai.com/v1
  BIG_MODEL=deepseek-chat
  MIDDLE_MODEL=deepseek-chat
  SMALL_MODEL=deepseek-chat
  ```

## Testing

```bash
curl https://token.eastai.com/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer *** \
  -d '{"model":"deepseek-chat","messages":[{"role":"user","content":"test"}],"temperature":0.7}'
```

## Troubleshooting

- `401 "Invalid token"` — key expired or blocked from this server IP
- The key format is `sk-gJ...4GP` (~64 chars)
