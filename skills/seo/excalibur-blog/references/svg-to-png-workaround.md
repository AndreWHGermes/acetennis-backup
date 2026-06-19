# SVG infographics in WordPress — pitfall and fix

## Problem

WordPress strips inline `<svg>` tags from post content via the `wp_kses_post` filter. Any SVG in `article.html` will be silently removed on publish.

WordPress also blocks `.svg` file uploads via media library (`Sorry, this file type is not permitted for security reasons`).

## Solution: SVG → PNG conversion

1. Keep SVG in the local `article.html` for the HTML linter (SVG tags are whitelisted)
2. Before publishing, convert to PNG using cairosvg
3. Upload PNG via XML-RPC `wp.uploadFile`
4. Replace `<svg>...</svg>` in post content with `<img src="...png">`
5. Set as featured image via `wp.editPost(post_thumbnail=...)`

## Conversion command

```bash
/opt/hermes/.venv/bin/python3 -c "
import cairosvg
cairosvg.svg2png(
    url='/path/to/diagram.svg',
    write_to='/path/to/diagram.png',
    output_width=1200,
    output_height=640
)
"
```

## Upload + embed via XML-RPC

```python
import xmlrpc.client, re

wp = xmlrpc.client.ServerProxy('https://TARGET/xmlrpc.php')

# Upload
with open('/path/to/diagram.png', 'rb') as f:
    data = {'name': 'diagram.png', 'type': 'image/png',
            'bits': xmlrpc.client.Binary(f.read()), 'overwrite': True}
result = wp.wp.uploadFile(1, 'admin', 'PASS', data)

# Replace SVG with img in content
html = re.sub(r'<svg[^>]*>.*?</svg>', 
    f'<img src="{result["url"]}" alt="..." style="width:100%;max-width:600px"/>',
    html, flags=re.DOTALL)

# Update post + set featured image
wp.wp.editPost(1, 'admin', 'PASS', post_id, {
    'post_content': html,
    'post_thumbnail': str(result['id'])
})
```

## Dependencies

- `cairosvg` (pip) — installed in /opt/hermes/.venv
- `libcairo2` (system) — already installed
