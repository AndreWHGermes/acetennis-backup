# Yonote Document Formatting — Visual Best Practices

Yonote uses a block-based editor (Slate.js). Markdown `text` submitted via API gets
**converted to native blocks** — markdown syntax like `| pipes |` and `---` is
stripped; only the semantic content survives.

## What Markdown Features Work Well

| Feature | Example in `text` | Result |
|---|---|---|
| **ATX headings** | `## Section` | Block heading (H1/H2/H3) |
| **Bold** | `**bold**` | Bold text block |
| **Bullet lists** | `- item` | Bullet list blocks |
| **Numbered lists** | `1. item` | Numbered list blocks |
| **Checkboxes** | `- [ ] task` | Task list checkboxes |
| **Inline code** | `` `code` `` | Inline code span |
| **Code blocks** | ` ``` ` | Code block (monospace) |
| **Blockquotes** | `> quote` | Quote block |
| **Emoji** | `🎯 Проект` | Emoji renders natively |
| **Horizontal rules** | `---` | Separator line |
| **Tables** | `\| col \|` | Table block (pipes stripped, content preserved) |

## What Does NOT Work

| Feature | Attempt | Result |
|---|---|---|
| HTML `<details>/<summary>` | Custom collapsible | Raw HTML stripped — Yonote blocks don't support it |
| Inline HTML | `<div>`, `<span>` | Stripped |
| Image URLs | `![alt](url)` | Not supported in text field |
| Links | `[text](url)` | URL part preserved as text (no hyperlink) |
| Nested blockquotes | `> > deep` | Flattened to single quote |

## Structuring a Highly Visual Document

### 1️⃣ Use Emoji as Section Markers
```
## 📋 1. Архитектура системы
## ⚙️ 2. Скиллы
## 🎯 3. Проекты
```
Emoji survive the block conversion and act as visual anchors.

### 2️⃣ Tables for Data — Keep Simple
Yonote tables work but the pipe-and-hyphen syntax is consumed. Write the simplest
possible markdown table:
```
| Компонент | Статус | Версия |
| LLM | 🟢 Активен | deepseek-chat |
```
→ Renders as a proper Yonote table block with data columns.

### 3️⃣ Checkboxes for Task Lists
```
- [x] Done item
- [ ] Pending item
```
→ Converts to interactive checkbox blocks the user can toggle.

### 4️⃣ Code Blocks for Structure Diagrams
Wrap ASCII hierarchy diagrams in ``` fences:
````
```
CEO (Андрей)
 └── Hermes (CAO)
      ├── Tennis Bot
      └── Site Builder
```
````
→ Renders as monospace code block — perfect for tree structures.

### 5️⃣ Blockquotes for Key Info
```
> **Владелец:** Андрей · **Дата:** 03.06.2026
```
→ Colored quote block draws attention to header metadata.

### 6️⃣ Horizontal Rules Between Sections
```
---
```
→ Visual separators break long docs into scannable chunks.

## Avoiding Content Duplication

The block model has no native "collapse/expand" toggle.
To avoid repetition:

- **One authoritative location** for each fact. If a project status appears in
  the Projects section, do NOT repeat it in the Checkist section — reference it.
- **Use summary tables** (Projects → Status) instead of listing the same tasks twice.
- **Separate "done" from "todo"**: Completed items go in a checklist section;
  future work goes in a roadmap/projects table.

## Known `documents_update` Quirk

When updating document `text` via API, the block conversion may not reflect in
`documents_info` immediately after the first call. The internal revision counter
increments, but the exposed `text` field in `documents_info` may still show the
**old** content for ~1 call cycle.

**Workaround:** Call `documents_update` a second time with the same payload, or
simply verify via browser or export rather than `documents_info`. The content
is actually stored correctly — it's a caching/read-path quirk.

## `file_operations_redirect` Return Format

`file_operations_redirect` returns the **raw file content** (e.g. markdown text),
not JSON. The MCP framework attempts to parse it as JSON and will throw:
```
Unexpected token '#' ... is not valid JSON
```
This is **not an error** — the export completed successfully. You just can't
capture the output through the MCP layer. Use the `file_operations_info` to
confirm the export is `state: complete`, then read the document through
`documents_info` or the browser instead.
