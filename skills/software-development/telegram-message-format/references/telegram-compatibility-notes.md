# Telegram Markdown Compatibility

## What Telegram Bot API Actually Supports

### parse_mode = 'Markdown' (standard)

| Element | Syntax | Works? |
|---------|--------|--------|
| Bold | `**text**` | ✅ |
| Italic | `*text*` | ✅ |
| Code | `` `text` `` | ✅ |
| Code block | ```` ```text``` ```` | ✅ |
| Strikethrough | `~text~` | ✅ |
| Link | `[text](url)` | ✅ |
| # H1/H2/H3 | `# text` | ❌ — renders as plain text |
| Tables | `\| --- \|` | ❌ — renders as plain text |
| Horizontal rule | `---` | ❌ — renders as plain text |

## Why The Screenshots Look Different

GermesPC screenshots showing `#` headers, `###` names, and `| --- |` tables with alternating row colors are likely from:
1. **Telegram X** — third-party client with extended markdown support
2. **Telegram Plus** — another third-party client
3. **Desktop client with custom CSS/plugin**
4. **Web version with user script**

In the **official** Telegram clients (Android, iOS, Desktop, Web), these elements show as raw symbol text.

## Recommended Approach for Universal Rendering

Instead of relying on `#` and `|---|`:
- Use `**bold**` with emoji for headings
- Use `` `code` `` for commands/paths
- Use `- bullet lists` with `→` for structured data
- Use `▬▬▬` as visual separator (plain text)
- For tables: use a monospace code block with pipe alignment, or a structured list

## Hermes Config for Streaming

Enable streaming so messages appear line-by-line:

```bash
# Both are required:
hermes config set agent.streaming true

# Also set gateway-level streaming:
sed -i '/^  port: 8642$/a\\  streaming:\\n    enabled: true\\n    transport: auto' /opt/data/config.yaml
```

Check for duplicate streaming keys:
```bash
grep -n "streaming" /opt/data/config.yaml
```
If two `streaming` entries exist under `agent:`, the last one wins (YAML).

Restart gateway:
```bash
hermes gateway restart
```

## Example: Before vs After

### Before (only works in third-party clients):
```
# Гермес
## Что настроил
| Компонент | Статус |
|-----------|--------|
| Стриминг  | ✅ Включён |
```

### After (works everywhere):
```
**🔥 Гермес**
Готово! Что настроил:

- **Стриминг** → включён ✅

▬▬▬

**Всё работает?**
```
