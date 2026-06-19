# DeepSeek Anthropic API — Live Testing Notes

## Endpoint
- Base URL: `https://api.deepseek.com/anthropic`
- Uses standard Anthropic SDK or Claude Code

## Authentication
- Variable: **`ANTHROPIC_API_KEY`** (NOT `ANTHROPIC_AUTH_TOKEN` — this was the cause of earlier 401 errors!)
- Use the same DeepSeek API key as normal chat completions

## Model Mapping (automatic)
| Claude model prefix | Mapped to |
|---|---|
| `claude-opus-*` | `deepseek-v4-pro` |
| `claude-sonnet-*` | `deepseek-v4-flash` |
| `claude-haiku-*` | `deepseek-v4-flash` |
| Unsupported model name | auto-maps to `deepseek-v4-flash` |

## Supported Features
- ✅ Tool calls (`name`, `input_schema`, `description`)
- ✅ Streaming (`stream: true`)
- ✅ Thinking (reasoning)
- ✅ `max_tokens`, `stop_sequences`, `system`, `temperature`, `top_p`
- ✅ Text content, `tool_use`, `tool_result`

## NOT Supported
- ❌ Images/vision
- ❌ Documents/files
- ❌ Search results
- ❌ `anthropic-beta` headers (ignored)

## Claude Code Setup
```bash
export ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic
export ANTHROPIC_API_KEY=sk-your-key-here
# Do NOT set ANTHROPIC_MODEL — let the automatic mapping handle it
claude --print "Hello" --model claude-sonnet-4  # auto-mapped to flash
```

## Important: `--model` flag behavior
When using Claude Code with DeepSeek backend, pass the Claude-style model name (e.g. `claude-sonnet-4`). DeepSeek automatically maps it. If you pass a direct DeepSeek model name like `deepseek-v4-flash`, Claude Code may fail with "unsupported model" because it validates against its own model list first.

## Troubleshooting
- **401 Unauthorized**: use `ANTHROPIC_API_KEY` not `ANTHROPIC_AUTH_TOKEN`
- **Timeout/Connection refused**: DeepSeek Anthropic endpoint may be georestricted; try OpenRouter as fallback
- **"model not found"**: use a Claude-style name (`claude-sonnet-4`) not a DeepSeek name
