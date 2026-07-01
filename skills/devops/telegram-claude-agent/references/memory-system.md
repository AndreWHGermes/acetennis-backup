# memory_db.py — Persistent Memory for Claude Code Agent

> **Two memory systems coexist.** `memory_db.py` is a custom explicit database; Claude Code also has a **built-in auto memory** system (see § Auto Memory below). Use both: auto memory for implicit learnings, memory_db.py for explicit queryable facts.

## Location

- Script: `/home/cloud/work/memory_db.py`
- Database: `/home/cloud/work/agent_memory.db` (auto-created on first run)
- Type: SQLite with FTS5 full-text search

## Architecture

### Schema

```
memories
├── id          INTEGER PRIMARY KEY AUTOINCREMENT
├── name        TEXT UNIQUE NOT NULL           -- key for get/delete
├── description TEXT NOT NULL DEFAULT ''       -- one-line summary
├── memory_type TEXT NOT NULL                  -- user|feedback|project|reference
├── content     TEXT NOT NULL                  -- full content
├── metadata    TEXT NOT NULL DEFAULT '{}'     -- JSON for extra fields
├── created_at  TEXT NOT NULL DEFAULT datetime('now')
└── updated_at  TEXT NOT NULL DEFAULT datetime('now')

memory_links
├── id           INTEGER PRIMARY KEY
├── source_id    INTEGER REFERENCES memories(id) ON DELETE CASCADE
├── target_name  TEXT NOT NULL                 -- link to another memory by name
└── created_at   TEXT NOT NULL DEFAULT datetime('now')

FTS5 virtual table: memories_fts (name, description, content) — populated via triggers
```

### Indexes

- `idx_memories_type` on `memory_type`
- `idx_memories_name` on `name` (UNIQUE)
- `idx_memories_updated` on `updated_at`

## CLI Commands

### add — Save a fact

```bash
python3 memory_db.py add <name> <type> <content> [--desc "summary"] [--meta '{"key":"val"}']
```

- Name must be unique. If exists, it's **upserted** (updated_at refreshes)
- Type: `user`, `feedback`, `project`, or `reference`

Examples:
```bash
python3 memory_db.py add "user-andrew-pref" user "Предпочитает краткие ответы без мета-комментариев" --desc "стиль общения"
python3 memory_db.py add "bm-blocks-build" project "Две системы сборки: build-scripts.js и webpack. Ни одна не работает нормально" --meta '{"status":"needs-fix"}'
python3 memory_db.py add "deploy-ports" reference "Порты 8100-8110 для Claude Code, 8085-8099 для Hermes"
```

### get — Retrieve by name

```bash
python3 memory_db.py get <name>
```

Returns full record with links.

### search — Full-text search (FTS5, falls back to LIKE)

```bash
python3 memory_db.py search <query>
```

Returns up to 20 matching memories with relevance ranking. Shows type, name, description, and content preview.

Supports FTS5 syntax: `AND` (default), `OR`, quoted phrases, prefix wildcards.

### list — All memories, optionally filtered by type

```bash
python3 memory_db.py list                    # all
python3 memory_db.py list --type project     # only project memories
```

### link — Create relationship between memories

```bash
python3 memory_db.py link <source_name> <target_name>
```

### delete — Remove a memory

```bash
python3 memory_db.py delete <name>
```

### stats — Database statistics

```bash
python3 memory_db.py stats
```

Shows size, count by type, link count, and last 5 updates.

### init — Force re-initialize schema

```bash
python3 memory_db.py init
```

Safe to re-run — uses `CREATE TABLE IF NOT EXISTS`.

## Integration Patterns

### Bot-side RAG (before each claude --print)

Bot searches memory with the user's query keywords, prepends results to prompt:

```python
async def enrich_with_memory(user_msg: str) -> str:
    """Search memory, return a context block if relevant."""
    proc = await asyncio.create_subprocess_exec(
        "python3", "memory_db.py", "search", user_msg[:100],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        cwd=Path("/home/cloud/work"))
    o, _ = await asyncio.wait_for(proc.communicate(), 10)
    output = o.decode().strip()
    if "No results" in output or "Found 0" in output:
        return ""
    return f"Known facts:\n{output}\n\n"
```

### Claude Code self-serve (via CLAUDE.md)

In CLAUDE.md:

```markdown
## Memory
- Save important decisions: `python3 memory_db.py add "<name>" <type> "<content>"`
- Search before answering: `python3 memory_db.py search "<topic>"`
- Types: user, feedback, project, reference
```

Works because `--dangerously-skip-permissions` allows shell execution.

### Auto-save Q&A pairs (bot-side after each response)

```python
async def save_to_memory(key: str, user_msg: str, assistant_reply: str):
    """Auto-save conversation exchange as a memory reference."""
    name = f"chat-{key}-{int(time.time())}"
    content = f"Human: {user_msg}\nAssistant: {assistant_reply}"
    proc = await asyncio.create_subprocess_exec(
        "python3", "memory_db.py", "add", name, "reference", content,
        "--desc", f"Conversation exchange in thread {key}",
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        cwd=Path("/home/cloud/work"))
    await proc.communicate()
```

## Database Maintenance

```bash
# Backup
cp /home/cloud/work/agent_memory.db /home/cloud/work/agent_memory.db.bak

# Check integrity
python3 -c "
import sqlite3
conn = sqlite3.connect('/home/cloud/work/agent_memory.db')
print('Integrity:', conn.execute('PRAGMA integrity_check;').fetchone()[0])
conn.close()
"

# Switch to WAL mode for crash safety
python3 -c "
import sqlite3
conn = sqlite3.connect('/home/cloud/work/agent_memory.db')
conn.execute('PRAGMA journal_mode=WAL;')
conn.execute('VACUUM;')
conn.close()
"
```

---

## Claude Code Built-in Auto Memory

Claude Code v2.1.59+ includes a **built-in auto memory** system. It stores notes that Claude writes itself based on corrections, preferences, and insights discovered during sessions.

### Key characteristics

| Property | Detail |
|----------|--------|
| Minimum version | 2.1.59+ (`claude --version`) |
| Enabled by default | Yes |
| Storage | `~/.claude/projects/<project-slug>/memory/` |
| What's loaded | `MEMORY.md` — first 200 lines or 25KB per session |
| Source of truth | `CLAUDE.md` files (you write) + Auto memory (Claude writes) |

### How it works

1. Claude discovers project conventions, mistakes, preferences during a session
2. On session end (Stop hook) or during work, Claude writes notes to the memory directory
3. Every session start reads MEMORY.md — Claude loads its past notes automatically
4. Subagents can also maintain their own auto memory

### Storage location

```
~/.claude/projects/<project>/memory/
├── MEMORY.md          # Concise index, loaded into every session
├── debugging.md       # Detailed notes on debugging patterns
├── api-conventions.md # API design decisions
└── ...                # Any other topic files Claude creates
```

The `<project>` name is derived from the working directory (e.g. `-home-cloud-work` for `/home/cloud/work`).

### How to verify it's active

```bash
# Check if auto memory directory exists
ls ~/.claude/projects/*/memory/MEMORY.md

# Check version
claude --version
```

### Configuration

In `.claude/settings.json`:

```json
{
  "autoMemoryEnabled": true,
  "autoMemoryDirectory": "~/my-custom-memory-dir"
}
```

### Auto memory vs --print mode

⚠️ **Important caveat for `claude --print`:** Auto memory loading (reading MEMORY.md at start) likely works in `--print` mode. However, **writing** to auto memory (via Stop/PreCompact hooks) may NOT trigger in `--print` mode, since hooks and lifecycle events are designed for interactive/TUI sessions.

**To work around this in a Telegram bot proxy:**

1. Add `"autoMemoryEnabled": true` explicitly in `.claude/settings.json`
2. Structure CLAUDE.md to include key known facts (they load every session)
3. For writes that must persist, use `memory_db.py` (see above) or add explicit instructions in CLAUDE.md to save key outputs to a file before exit

### The `--bare` flag

`--bare`, `--bare` mode `--bare` **skips** auto memory entirely:
- No MEMORY.md loaded
- No auto-memory writes
- No hooks, no LSP, no plugin sync

Do NOT use `--bare` if memory is needed.

### Relation to --resume

The `--resume <session_id>` flag restores the **conversation history** from a previous `claude --print` call. This is separate from auto memory:

| Mechanism | What it preserves | Use case |
|-----------|------------------|----------|
| `--resume` | Full chat transcript of one conversation thread | Continuity within one topic |
| Auto memory | Factual notes across all sessions | Cross-session learning |
| memory_db.py | Explicit, searchable facts | Permanent knowledge base |

### References

- Official docs: https://docs.anthropic.com/en/docs/claude-code/memory
- `claude --help` for `--bare`, `--resume`, `--print` flags
