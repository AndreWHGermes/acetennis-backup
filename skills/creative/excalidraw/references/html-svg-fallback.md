# HTML/SVG Fallback for Quick Visual Diagrams

When you need to show a diagram to the user in real-time (e.g., during a conversation where they want to see progress) and Excalidraw API manipulation from the browser fails, use this pipeline:

## Pipeline

1. **Write HTML+SVG** — create a self-contained `.html` file with inline SVG for the diagram
2. **Open in browser** — `browser_navigate(url="file:///tmp/diagram.html")`
3. **Screenshot** — `browser_vision(question="...")` → returns `screenshot_path`
4. **Deliver** — `MEDIA:<screenshot_path>` in your message

## When to use this vs .excalidraw files

| .excalidraw files | HTML/SVG → screenshot |
|---|---|
| Final, polished diagrams | Real-time collaborative sketching |
| User can edit later | User needs to see NOW |
| Shareable via excalidraw.com | One-shot visual feedback |
| Hand-drawn style | Clean, crisp SVG look |

## SVG template

```html
<!DOCTYPE html>
<html><head><meta charset="UTF-8"><style>
body { margin: 0; background: #fff; font-family: -apple-system, sans-serif; }
svg { display: block; margin: 40px auto; }
</style></head><body>
<svg width="900" height="400" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#555"/>
    </marker>
    <filter id="shadow" x="-5%" y="-5%" width="115%" height="115%">
      <feDropShadow dx="2" dy="2" stdDeviation="3" flood-opacity="0.15"/>
    </filter>
  </defs>
  <!-- blocks, arrows, text here -->
</svg></body></html>
```

## Pitfalls

- **Google blocks automated Gmail login** — can't screenshot emails for codes. Ask user to check mail manually.
- **Excalidraw's browser API** (`window.__EXCALIDRAW_INSTANCE__`) is not accessible from browser tools in practice. Don't try to inject elements via JavaScript — use the file-based approach from SKILL.md instead.
- **No playwright/cutycapt** on most servers — `browser_navigate` + `browser_vision` is the only reliable screenshot method.
- **Yandex registration requires phone** — can't create Yandex ID without a working SMS-capable number.
