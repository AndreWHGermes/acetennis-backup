---
name: telegram-table-image
description: |
  Generate tables with alternating gray/white rows, thin borders (#d9d9d9),
  and rounded corners (18px) for Telegram. Telegram Bot API does not support
  HTML tables — render via HTML + browser screenshot → send as MEDIA: image.
  The only reliable way to get the "HermesPC table look" on the server Hermes.
tags: [telegram, table, image, screenshot, css, format]
---

# Telegram Table Image Generator

## When to use

- User asks for a table with alternating gray/white rows, borders, rounded corners
- User explicitly wants the "HermesPC style" table
- Pipe tables (`| --- |`) would get converted to bullets by the server gateway
- ANY structured data that should look visually polished

## 💡 Quick check

On this server Hermes (Docker), pipe tables `| --- |` are auto-converted to
bullet lists. The ONLY way to get a proper table with alternating stripes,
borders, and rounded corners is via HTML → screenshot → MEDIA: image.

## Complete Process (~20 seconds)

### Step 1: Generate HTML

```bash
python3 /opt/data/tools/table-gen.py \
  "Header1|Header2|Header3" \
  "Row1Col1|Row1Col2|Row1Col3" \
  "Row2Col1|Row2Col2|Row2Col3"
```

Output: `/opt/data/table_output.html`

### Step 2: Start HTTP server

```bash
terminal(background=true, command="cd /opt/data && python3 -m http.server 8099")
```

### Step 3: Open in browser + screenshot

```python
browser_navigate("http://localhost:8099/table_output.html")
browser_vision(question="Screenshot table")
```

Ignore the vision API error — screenshot is captured anyway.
Path: `/opt/data/cache/screenshots/browser_screenshot_*.png`

### Step 4: Send to Telegram

```python
send_message(target="telegram:<CHAT_ID>",
             message="MEDIA:/opt/data/cache/screenshots/browser_screenshot_XXX.png")
```

### Step 5: Clean up

```python
process(action="kill", session_id="<server_session>")
```

## CSS Spec (HermesPC, confirmed by user 26.06.2026)

```css
.report {
  border: 1px solid #d9d9d9;
  border-radius: 18px;
  overflow: hidden;
  background: #ffffff;
}
table { width: 100%; border-collapse: collapse; }
th {
  background: #efefef;
  padding: 18px;
  font-weight: 600;
  text-align: left;
  border-right: 1px solid #d9d9d9;
}
td {
  background: #ffffff;
  padding: 18px;
  border-top: 1px solid #d9d9d9;
  border-right: 1px solid #d9d9d9;
  vertical-align: top;
}
th:last-child, td:last-child { border-right: none; }
```

## Files

- Template: `/opt/data/templates/table-template.html`
- Generator: `/opt/data/tools/table-gen.py`

Usage: `python3 /opt/data/tools/table-gen.py "H1|H2" "R1C1|R1C2" "R2C1|R2C2"`
