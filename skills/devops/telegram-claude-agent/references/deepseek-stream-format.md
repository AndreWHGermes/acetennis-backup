# DeepSeek (3P) stream-json: Observed Format

## Summary

DeepSeek's Anthropic-compatible endpoint does **not** emit standard Anthropic stream-json events (`content_block_start` with `tool_use`). Instead it uses a simpler format with only 3 event types.

## Event Types Observed

| Event Type | Data Keys | Contains | When |
|------------|-----------|----------|------|
| `system` | `type`, `subtype`, `estimated_tokens`, `uuid`, `session_id` | Token usage estimates, session ID | During model processing |
| `assistant` | `type`, `message`, `parent_tool_use_id`, `session_id`, `uuid` | Full text response in `message` field | When Claude produces text |
| `result` | `type`, `subtype`, `result`, `stop_reason`, `session_id`, `usage`, `duration_ms` | Complete final response in `result` field | When Claude finishes |

## What's Missing vs Anthropic

| Anthropic Standard | DeepSeek | Impact |
|--------------------|----------|--------|
| `content_block_start` with `tool_use` (Bash, Edit, Read) | ❌ Not emitted | Cannot extract real-time tool actions from stream |
| `content_block_delta` with `text_delta` | ❌ Not emitted | No incremental text streaming — `assistant` events contain full text, not deltas |
| `tool_result` | ❌ Not emitted | No tool result tracking |
| `message_stop` | ❌ Not emitted | Use `result` event as terminal signal instead |

## What Can Still Work

| Use Case | How | Limitation |
|----------|-----|------------|
| Show timer | Count seconds from `system` event start | No action info |
| Show response text | Collect from `assistant.message` | Comes in chunks, not deltas |
| Detect completion | Wait for `result` event | Works |
| Get session ID | From `system.session_id` or `result.session_id` | Useful for `--resume` |

## Fallback: ps-based Activity Monitoring

Since stream-json doesn't provide tool-level events from DeepSeek, monitor Claude's actual OS-level activity:

```python
async def get_claude_activity():
    """Check what bash commands Claude is currently running via ps."""
    try:
        p = await asyncio.create_subprocess_exec(
            "ps", "aux", "--no-headers",
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        o, _ = await p.communicate()
        out = o.decode()
        # Find Claude's bash subprocesses (run via eval in shell snapshots)
        for line in out.split("\n"):
            if "claude" in line and "bash" in line and "snapshot" in line:
                if "eval" in line:
                    parts = line.split("eval")[1].strip()
                    parts = parts.split("&&")[0].strip()[:60]
                    if parts:
                        return f"Bash: {parts}"
        # Also check for docker/npm/node/tar/ssh processes
        for line in out.split("\n"):
            if any(x in line for x in ["docker ", "npm ", "node ", "tar ", "ssh "]):
                cmd = line.split()[-1] if line.split() else ""
                return f"Running: {cmd[:40]}"
    except Exception:
        pass
    return ""
```

Caveats:
- Only catches **active** processes — fast commands (e.g. `mkdir`, `cp`) may complete between ps checks
- `ps aux` is cheap (<5ms) but runs every 5 seconds — acceptable overhead
- The command string is extracted from Claude's obfuscated shell-snapshot eval, which is fragile
