# FreeBuff — Limitation on Headless Servers

## What it is
FreeBuff v0.0.112 — multi-agent code editor. It spawns sub-agents that independently edit different parts of a codebase, then merge results.

## The problem
FreeBuff requires **interactive GUI authentication** (`freebuff login` opens a browser). It cannot be used on a headless Linux server (no display, no browser for OAuth flow).

## Attempted workarounds
- `echo "" | freebuff login` — hangs, waits for TTY input
- Environment variables — no `FREE BUFF_API_KEY` or similar env var exists (checked binary strings)
- Config files — `~/.config/manicode/settings.json` only has `mode: DEFAULT` and `adsEnabled: true`, no token field
- Headless browser login — impractical for a one-time setup

## Replacement
Use **Cloud Code** (Claude Code v2.1.167 via DeepSeek Anthropic endpoint) for the same class of tasks — it works on the server without GUI and supports the same multi-step code editing workflow via `claude --print`.

## If GUI becomes available
If the user's PC can run FreeBuff with GUI login, the workflow would be:
1. User logs in once via `freebuff login` (browser opens)
2. Token cached in `~/.config/manicode/`
3. Subsequent calls work without browser
4. Hermes could then delegate code tasks via `freebuff --cwd /path/to/project "fix the bug in X"`

## Verdict
FreeBuff is installed but **unusable on the server**. Do NOT spend time trying to automate its login — it's a dead end without GUI. Use Cloud Code instead.
