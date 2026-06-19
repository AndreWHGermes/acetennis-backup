# Claude Code OAuth Login Required — Reproduction and Workaround

## Reproduction (June 2026, Hermes server)

Claude Code v2.1.167 installed globally via `npm install -g @anthropic-ai/claude-code`.

Running any command:
```bash
claude --print -p 'echo test'
# Output: "Not logged in · Please run /login"
```

DeepSeek Anthropic-compatible endpoint configured:
- `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic`
- `ANTHROPIC_API_KEY=sk-...`
- `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`

The `--print` flag does NOT bypass login. Claude Code requires a browser-based OAuth flow (`/login`) that associates the CLI with an Anthropic account. This flow is interactive and cannot be automated.

## Workaround: Direct Code Writing

When Claude Code is unavailable, Hermes writes code directly using built-in tools:

```python
from hermes_tools import write_file, patch, terminal

# 1. Write the file
write_file("/path/to/file.js", content)

# 2. Fix syntax issues
terminal("node -c /path/to/file.js")

# 3. Deploy
terminal("docker cp /path/to/file.js container:/target/")
```

**Advantages over Claude Code fallback:**
- No OAuth dependency
- No 300s timeout limit
- Full context in a single turn (no subagent context loss)
- Easier debugging (see errors instantly)

**Disadvantage:**
- More tokens per task for Hermes (have to write code inline)
- No auto-git-commit pattern

## Verification that DeepSeek API itself works

```python
import json, urllib.request
key = json.load(open('/opt/data/vault/keys.json'))['keys']['ds01']['value']
req = urllib.request.Request(
    'https://api.deepseek.com/chat/completions',
    data=json.dumps({'model':'deepseek-chat','messages':[{'role':'user','content':'say OK'}],'max_tokens':10}).encode(),
    headers={'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'}
)
resp = json.loads(urllib.request.urlopen(req,timeout=15).read())
print(resp['choices'][0]['message']['content'])
# → "K" (or similar single-token response)
```

The API itself works fine — the problem is ONLY the Claude Code CLI's OAuth requirement.
