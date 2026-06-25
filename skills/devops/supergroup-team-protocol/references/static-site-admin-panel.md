# Admin panel for static sites

When a user asks for CMS / admin panel to manage static site content — use the **Node.js + Express + Markdown editor** pattern. Do NOT attempt Decap CMS — it has a browser compatibility issue (see § Decap CMS failure below).

## Architecture

```
Browser ──HTTP──> Caddy / Node.js (:8090)
                    │
                    ├── GET /        → public/index.html (login → admin UI)
                    ├── GET/PUT /api/page → content/*.md
                    ├── POST /api/upload → content/images/
                    ├── POST /api/publish → build.py + scp deploy
                    └── GET /images/ → content/images/ (static)
```

## Components

| File | Purpose |
|---|---|
| `server.js` | Express server: auth, API, static files, decap-server proxy (ignored) |
| `public/index.html` | Login page + admin SPA (sidebar, editor, preview, publish) |

## API endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/api/login` | No | Body: `{login, password}` → cookie session_token |
| POST | `/api/logout` | Yes | Clears session |
| GET | `/api/pages` | Yes | Recursively finds all `.md` files from pages/ and blog/ |
| GET | `/api/page?path=...` | Yes | Returns `.md` file content as `{content: string}` |
| PUT | `/api/page?path=...` | Yes | Body: `{content}` — saves `.md` file |
| POST | `/api/upload` | Yes | Multipart `image` file → saves to `content/images/` with UUID filename |
| POST | `/api/publish` | Yes | Runs `python3 build.py` then `scp output/*` to host |

## Admin panel features (built-in SPA, no external CMS)

- **Sidebar navigation**: All / Pages / Blog filters with live counts
- **Page list**: searchable, shows name + path + type for each page
- **Split-view editor**: textarea (left) + live Markdown preview (right)
- **Markdown preview**: client-side regex renderer (headers, bold/italic, links, images, lists, code, tables, blockquotes)
- **Drag & drop image upload**: drop zone + file picker → auto-inserts `![name](/images/file.jpg)` at cursor position
- **Publish button**: floating green button → `POST /api/publish` → runs build + deploy
- **Settings page**: shows page/blog stats, publish button
- **Keyboard shortcuts**: Ctrl+S saves current page
- **Light theme**: soft gray (#F5F7FA) background, white cards, blue accent (#3182CE)
- **Mobile responsive**: sidebar collapses behind burger menu on small screens

## Security

- Simple session token: `crypto.randomUUID()` stored in `Map`
- Cookie: `session_token`, httpOnly, maxAge: 24h
- All `/api/*` endpoints check session except `/api/login`
- Login: hardcoded (login: 1, password: 1) for MVP — upgrade to env vars for production
- Path traversal protection: `resolveContentPath()` checks resolved path starts with `CONTENT_DIR`

## Setup

```bash
cd /opt/data/admin
npm install express cookie-parser multer http-proxy-middleware
node server.js
```

Single file deployment: `server.js` + `public/index.html`. That's it.

## Key patterns in server.js

### Content path resolver (path traversal protection)

```javascript
async function resolveContentPath(queryPath) {
  let filePath = path.join(CONTENT_DIR, queryPath);
  const resolvedPath = path.resolve(filePath);
  if (!resolvedPath.startsWith(path.resolve(CONTENT_DIR))) {
    return null;  // SECURITY: block ../ traversal
  }
  // Try exact path, then with .md extension
  try { await fs.access(filePath); } catch {
    const withMd = filePath + '.md';
    try { await fs.access(withMd); filePath = withMd; } catch { return null; }
  }
  return filePath;
}
```

### Recursive Markdown file discovery

```javascript
async function readMdFiles(dir, type) {
  const result = [];
  async function walk(dirPath, relPrefix) {
    const entries = await fs.readdir(dirPath, { withFileTypes: true });
    for (const entry of entries) {
      const fullPath = path.join(dirPath, entry.name);
      if (entry.isDirectory()) {
        await walk(fullPath, relPrefix + entry.name + '/');
      } else if (entry.name.endsWith('.md')) {
        result.push({ path: relPrefix + entry.name, name: entry.name.replace('.md', ''), type });
      }
    }
  }
  await walk(dir, type + '/');
  return result;
}
```

## Decap CMS failure (June 2026)

**Do not attempt to install Decap CMS (ex-Netlify CMS) for this project.** It fails with:

```
TypeError: crypto.randomUUID is not a function
NotFoundError: Failed to execute 'removeChild' on 'Node'
```

**Root cause:** Decap CMS 3.14.1 (both CDN and local npm) has a React rendering bug in the proxy backend mode when the browser environment doesn't support `crypto.randomUUID()` in the specific way Decap expects. This occurs even in modern Chrome headless and persists across CDN/local versions.

**Attempted fixes that didn't work:**
- Switching from unpkg CDN to local node_modules copy
- Serving chunk files from /admin/dist/ path
- Different Express proxy configurations (path rewrite, changeOrigin)

**Better approach:** Build a custom admin SPA (see above). It's 250 lines of HTML/CSS/JS, has no external dependencies, and takes 1 hour to build vs 2+ hours debugging Decap.

## Markdown preview renderer (client-side, no deps)

The `public/index.html` includes a simple regex-based Markdown-to-HTML converter:

```javascript
function updatePreview() {
  let html = text;
  // Escape HTML tags
  html = html.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  // Headers: ### → <h3>, ## → <h2>, # → <h1>
  html = html.replace(/^### (.+)$/gm, '<h3>$1</h3>');
  html = html.replace(/^## (.+)$/gm, '<h2>$1</h2>');
  html = html.replace(/^# (.+)$/gm, '<h1>$1</h1>');
  // Bold/italic
  html = html.replace(/\*\*\*(.+?)\*\*\*/g, '<strong><em>$1</em></strong>');
  html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');
  // Images, links, lists, code, blockquotes... see full implementation
  // Wrap in <p> tags, then clean up nesting
}
```

**Limitations:** This is not a full CommonMark parser. It handles the 80% use case (headers, bold, italic, links, images, lists, code, blockquotes, tables). For complex Markdown, use `marked.js` or `showdown.js` from CDN.

## When to use

- Static site with Markdown content needs a web-based editor
- Non-technical users need to edit site content (Russian interface)
- Single-tenant admin (one login for one site)
- Lightweight: 0% CPU, 64MB RAM for Node.js server

## When to consider alternatives

- Multi-user with roles/permissions → use Strapi (requires DB migration)
- Need true WYSIWYG (not Markdown) → use Editor.js or TinyMCE
- Large media library (1000+ images) → use dedicated DAM
- Git-based workflow → use TinaCMS (requires React/Next.js setup)
