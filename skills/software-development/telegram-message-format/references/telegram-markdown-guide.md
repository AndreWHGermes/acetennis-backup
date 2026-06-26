# Telegram Bot API Markdown Guide

## Supported elements in Telegram Bot API

### Text formatting
| Style | Markdown | MarkdownV2 | HTML |
|---|---|---|---|
| Bold | `**text**` | `**text**` | `<b>text</b>` |
| Italic | `*text*` | `*text*` | `<i>text</i>` |
| Underline | - | `__text__` | `<u>text</u>` |
| Strikethrough | `~text~` | `~text~` | `<s>text</s>` |
| Spoiler | `||text||` | `||text||` | `<tg-spoiler>text</tg-spoiler>` |
| Code (inline) | `` `code` `` | `` `code` `` | `<code>code</code>` |
| Code block | ` ``` ` | ` ``` ` | `<pre>code</pre>` |
| Link | `[text](url)` | `[text](url)` | `<a href="url">text</a>` |

### Lists
- Bullet lists with `- ` work in all modes
- Numbered lists with `1. ` work in all modes
- Nested lists: indent with 2 spaces

### What does NOT work in any mode
- `#`, `##`, `###` headers — render as plain text with hash symbols
- Pipe tables `| --- |` — not supported, render as plain text
- Horizontal rules `---`, `***`, `___` — not supported
- Blockquotes `>` — not supported in Markdown mode (partial in HTML)
- Task lists `- [ ]` — not supported

## Markdown vs MarkdownV2

### Standard Markdown (Hermes default)
- Simple and forgiving
- Special characters do NOT need escaping
- Less formatting options (no underline, no spoiler in some versions)
- Tables and headers show as plain text (no error, just ugly)

### MarkdownV2
- More features (underline, spoiler)
- **Must escape** these characters with `\\` when they appear as literal text:
  ```
  _ * [ ] ( ) ~ ` > # + - = | { } . !
  ```
- If you forget to escape, Telegram silently fails to render ANY formatting in the message

## Practical formatting patterns

### Instead of H1/H2
```
❌ # Important Update
✅ **🔥 Important Update**
```

### Instead of H3
```
❌ ### Section name
✅ **Section name**
```

### Instead of pipe tables
```
❌ | Name | Status |
   |------|--------|
   | Item | ✅ Done |

✅ **Name** → ✅ Done
   **Item2** → ❌ Failed
```

### Instead of horizontal rules
```
❌ ---

✅ ▬▬▬
```

## Message templates

### Status report
```
**🔥 Agent Name**
Brief what happened:

- **Component** → status ✅
- **Feature** → status ✅

▬▬▬

**What's next:**
Run `command` and restart.

**Question?**
```

### Error message
```
**⚠️ Issue name**
Brief what went wrong.

- **Cause** → one sentence
- **Fix** → one sentence

**Want me to fix it?**
```

### Question / decision
```
**🤔 Question**
Context in one sentence.

- **Option A** → pro/con
- **Option B** → pro/con

**Which one?**
```
