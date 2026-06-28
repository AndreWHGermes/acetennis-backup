# Headless Browser + Gutenberg — known limitations

## Gutenberg editor DOES NOT load in headless Chromium

The WordPress Gutenberg block editor is a heavy SPA (Single Page Application). When loaded through Hermes' headless browser (browser_navigate), it consistently times out at 30+ seconds.

**Do NOT attempt to use browser tools for:**
- Editing page/post content in Gutenberg
- Adding/changing blocks through the editor UI
- Saving drafts or publishing through the editor
- Any operation that requires the Gutenberg iframe canvas

## What DOES work in the headless browser
- WordPress admin dashboard navigation (pages list, settings)
- Login/logout
- Frontend page viewing (browser_navigate to any rendered page)
- Customizer (lighter than Gutenberg — may work)
- Plugin/theme management pages

## Safe fallback for content changes
1. Log out the admin credentials so Фёдор can do it himself
2. Or: use minimal PHP str_replace operations with mandatory backup (see wordpress-safe-editing skill)

## Symptoms of failed Gutenberg load
- browser_snapshot times out after 30s
- browser returns empty page content
- browser_console works but document.body is empty (iframe content not loaded)
