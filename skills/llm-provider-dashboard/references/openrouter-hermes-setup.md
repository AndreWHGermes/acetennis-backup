# OpenRouter + Hermes Configuration

## Quick Setup Pattern

When user says "я добавил ключ OpenRouter" - check if Hermes config is already updated:

1. **Check current config**: `read_file(/opt/data/config.yaml)` - look for provider + api_key
2. **Test key validity**: curl with models endpoint (requires HTTP-Referer header)
3. **Test model selection**: small chat completion to verify

## Hermes Config Pattern

```yaml
model:
  provider: openrouter
  default: anthropic/claude-sonnet-4
  base_url: https://openrouter.ai/api/v1
providers:
  openrouter:
    base_url: https://openrouter.ai/api/v1
    api_key: sk-or-...
fallback_providers: '[{"provider":"deepseek","models":["deepseek-chat"]},{"provider":"openrouter","models":["google/gemini-2.5-flash"]}]'
```

## Model Testing Script

```python
import requests

headers = {
    "Authorization": "Bearer sk-or-...",
    "HTTP-Referer": "http://localhost",  # Required!
    "Content-Type": "application/json"
}

# List models
models_response = requests.get("https://openrouter.ai/api/v1/models", headers=headers)
models = models_response.json()

print(f"Available models: {len(models.get('data', []))}")

# Test specific model
test_data = {
    "model": "anthropic/claude-sonnet-4",
    "messages": [{"role": "user", "content": "Hello"}],
    "max_tokens": 50
}

chat_response = requests.post(
    "https://openrouter.ai/api/v1/chat/completions",
    json=test_data,
    headers=headers
)

if chat_response.status_code == 200:
    result = chat_response.json()
    content = result['choices'][0]['message']['content']
    usage = result['usage']
    print(f"✅ Model works: {content}")
    print(f"Usage: {usage}")
else:
    print(f"❌ Error {chat_response.status_code}: {chat_response.text}")
```

## Key OpenRouter Features

- **337+ models** including Claude, GPT-4, open source models
- **Free tier models** available (nvidia/nemotron, etc.)
- **HTTP-Referer required** for some operations
- **Credit-based billing** with per-key limits
- **Model routing** - OpenRouter handles provider failovers

## Common Issues

1. **401 without HTTP-Referer** - Always include referer header
2. **Rate limits** - OpenRouter has per-key rate limits
3. **Model availability** - Some models require specific tier/credits
4. **Context limits** - Each model has different max context (128K to 1M+)

## Integration Benefits vs DeepSeek

| Feature | OpenRouter | DeepSeek |
|---------|------------|----------|
| Model quality | Claude Sonnet 4 | DeepSeek v4-pro |
| Context length | Up to 1M tokens | 128K tokens |
| Cost | ~$0.003/1K | ~$0.0006/1K |
| Reliability | Multiple providers | Single provider |
| Model choice | 337 options | 2-3 models |

Setup allows fallback: OpenRouter → DeepSeek if needed.