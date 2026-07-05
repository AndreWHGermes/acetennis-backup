# Headroom — Context Compression for LLM Calls

**Source:** GitHub — `headroomlabs-ai/headroom` (56k+ ⭐)
**Category:** Prompt optimization / token reduction
**Language:** Python (library + MCP server + proxy)

## What It Does

Headroom compresses tool outputs, logs, file contents, and RAG chunks **before** sending them to an LLM. Claims **60–95% fewer tokens** with the same response quality.

## Why It Matters

- Each tool call result inflates the context window with verbose output
- Logs, error traces, file dumps, and HTML/CSS are full of low-entropy tokens
- Headroom strips those down to the semantic core before the LLM sees them
- Result: fewer API tokens → lower cost + faster responses

## Architecture

Three delivery modes:

| Mode | Description | Use Case |
|---|---|---|
| **Library** | `pip install headroom`, call `headroom.compress(text)` | Inline in existing Python code |
| **Proxy** | Standalone HTTP proxy — sits between agent and LLM API | Drop-in for any HTTP client |
| **MCP Server** | Model Context Protocol server | Hermes MCP integration |

## Hermes Integration Points

### 1. Inline (execute_code / scripts)

```python
from headroom import compress

# Before sending tool output to LLM
compressed = compress(tool_output, target_token_ratio=0.3)
# 70% fewer tokens, same semantic content
```

### 2. Proxy mode (gateway-level)

Run Headroom as middleware between Hermes and the LLM provider:

```bash
headroom proxy --port 8080 --target https://api.deepseek.com
# Then configure Hermes to use http://localhost:8080 as base_url
```

### 3. MCP server (tool-level)

```bash
npx @headroom/mcp-server
# Hermes can call compress_tool_output as a tool
```

## When to Use

- **Long tool outputs** — `browser_snapshot(full=True)`, build logs, file dumps
- **RAG contexts** — large chunks before sending to LLM for summarization
- **Multi-step chains** — compress intermediate results to stay within context limits
- **High-volume API calls** — reduce token spend on repetitive patterns

## Known Limitations

- Adds latency (~50–200ms per compression call)
- Aggressive compression may lose subtle details (test before production use)
- Proxy mode adds a moving part to the stack

## Links

- GitHub: https://github.com/headroomlabs-ai/headroom
- Docs: https://headroomlabs.ai (check for latest)
- Installation: `pip install headroom` or `npx @headroom/mcp-server`
