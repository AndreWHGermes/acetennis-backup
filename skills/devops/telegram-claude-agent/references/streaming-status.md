# Streaming Status with stream-json

## Why

`claude --print` without streaming shows nothing until the entire response is ready. For complex tasks (npm install, webpack build, docker deploy), the user sees only "Thinking..." for 3-10 minutes and assumes the bot froze.

## Solution

Use `--output-format stream-json` + a background updater task that edits the Telegram message every 5s.

## stream-json Event Types

| Event | When | What's in it |
|-------|------|-------------|
| `message_start` | Start of response | message metadata, session ID |
| `content_block_start` | Start of a text/tool block | `content_block.type` = `text` / `tool_use`, `content_block.name` = `Bash` / `Edit` / `Read` / `Write`, `content_block.input.command` for Bash |
| `content_block_delta` | Incremental text | `delta.type` = `text_delta`, `delta.text` = new text fragment |
| `content_block_stop` | End of a block | — |
| `message_delta` | End of response metadata | stop_reason, usage |
| `message_stop` | Complete response | — |
| `tool_result` | Tool finished | Tool output content |

## Critical: --verbose required

`--output-format stream-json` **requires** the `--verbose` flag when used with `--print`. Without it, Claude immediately errors:

```
Error: When using --print, --output-format=stream-json requires --verbose
```

**Correct invocation:**
```bash
claude --print --output-format stream-json --verbose --dangerously-skip-permissions "prompt"
```

## Tool Mapping for Status

| Claude Tool | User-friendly label | Input field to show |
|-------------|-------------------|-------------------|
| `Bash` | `Bash: npm install` | `input.command[:60]` |
| `Edit` | `Edit: src/index.js` | `input.file_path[:40]` |
| `Read` | `Read: block.json` | `input.file_path[:40]` |
| `Write` | `Write: style.css` | `input.file_path` or `input.path` |
| `Read` (multiple) | `Read (search)` | `input.pattern` |

## Timeout Mechanism

The main readline loop uses a per-line timeout equal to the overall timeout (e.g. 600s). If no new line arrives for 600s, `timed_out` is set. This is safer than `asyncio.wait_for` on the whole process because it resets on every line.

## 3P Provider Compatibility (DeepSeek)

DeepSeek's Anthropic-compatible endpoint **does not emit** `content_block_start`/`tool_use` events. The stream contains only three event types:

| Event | Data | What it means |
|-------|------|-------------|
| `system` | `estimated_tokens`, `session_id` | Model processing |
| `assistant` | `message` (full text), `parent_tool_use_id` | Claude generated text |
| `result` | `result` (final), `stop_reason`, `usage` | Response complete |

This means **tool-level status (Bash/Edit/Read names) cannot be extracted from the stream**. The `json.JSONDecodeError` catch will collect plain text output, but without tool names in the status.

**Workaround — ps-based activity monitoring:** Since the stream doesn't reveal tool calls, poll `ps aux` every 5 seconds to detect Claude's spawned subprocesses (bash snapshots, docker, npm, node). See `references/deepseek-stream-format.md` for full details and code.

## Full Implementation

Two modes in order of preference:
1. **stream-json mode** (`run_claude_stream`) — parses real-time JSON events, shows tool actions. Works natively with Anthropic's API.
2. **Timer + ps mode** (`run_claude_with_timer`) — fallback for 3P providers. Shows elapsed time + checks `ps aux` for activity. Simpler, more reliable across providers.

See mcp_bot.py on the server for both implementations.
