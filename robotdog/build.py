#!/usr/bin/env python3
"""
RobotDog Static Site Generator v2.
Usage: python3 build.py [--deploy]

Design source: ../index.html
Content: ./content/blog/*.md + ./content/pages/**/*.md + ./content/cities.json
Output: ./output/
"""

import json, os, re, shutil, sys, subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
CONTENT = ROOT / 'content'
OUTPUT = ROOT / 'output'
SOURCE = ROOT.parent / 'index.html'

# ─── Template extraction ──────────────────────────────────────────────

def extract_template():
    html = SOURCE.read_text(encoding='utf-8')
    css_match = re.search(r'<style>(.*?)</style>', html, re.DOTALL)
    css = css_match.group(1).strip() if css_match else ''
    header_match = re.search(
        r'(<header.*?</header>\s*<!-- Mobile Menu -->.*?</div>\s*</div>\s*)', html, re.DOTALL)
    header = header_match.group(1).strip() if header_match else ''
    footer_match = re.search(r'(<footer.*?</footer>)', html, re.DOTALL)
    footer = footer_match.group(1).strip() if footer_match else ''
    scripts_match = re.search(r'(<script>.*?</script>)', html, re.DOTALL)
    scripts = scripts_match.group(1).strip() if scripts_match else ''

    fonts = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
             '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
             '<link href="https://fonts.googleapis.com/css2?family=Golos+Text:'
             'wght@400;500;600;700;900&display=swap" rel="stylesheet">')

    # Ensure blog link
    nav_blog = '<a href="/blog/">Блог</a>'
    if nav_blog not in header:
        header = header.replace('<a href="#faq">FAQ</a>', f'{nav_blog}\n      <a href="#faq">FAQ</a>')
    mobile_blog = '<a href="/blog/" class="mobile-link">Блог</a>'
    if mobile_blog not in header:
        header = header.replace(
            '<a href="#faq" class="mobile-link">FAQ</a>',
            f'{mobile_blog}\n  <a href="#faq" class="mobile-link">FAQ</a>')

    # Subpage header: keep id="header" but add scrolled class, fix section links
    header_sub = header
    header_sub = re.sub(r'href="#(capabilities|tariffs|how|gallery|faq|contacts)"',
                        r'href="/#\1"', header_sub)
    header_sub = header_sub.replace('href="#" class="logo"', 'href="/" class="logo"')
    # Add 'scrolled' class so header has background on subpages
    header_sub = header_sub.replace('class="header"', 'class="header scrolled"')

    return {'css': css, 'header': header, 'header_sub': header_sub,
            'footer': footer, 'scripts': scripts, 'fonts': fonts}


def wrap_page(tpl, content_html, title, meta_desc, canonical='/'):
    hdr = tpl['header_sub']
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{meta_desc}">
<link rel="canonical" href="http://91.132.57.16:8088{canonical}">
{tpl['fonts']}
<style>
{tpl['css']}
html{{scroll-behavior:smooth}}
</style>
</head>
<body>
{hdr}
<main>
{content_html}
</main>
{tpl['footer']}
{tpl['scripts']}
</body>
</html>'''


# ─── Markdown → HTML ──────────────────────────────────────────────────

def md_to_html(md_text):
    """Convert Markdown to HTML. Tables, lists, headers, bold, italic, links."""
    lines = md_text.split('\n')
    result = []
    i = 0
    in_table = False
    in_list = False
    in_code = False
    table_headers = []
    table_rows = []
    list_items = []

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Code block
        if stripped.startswith('```'):
            if in_code:
                result.append('</code></pre>')
                in_code = False
            else:
                result.append('<pre><code>')
                in_code = True
            i += 1
            continue
        if in_code:
            result.append(line)
            i += 1
            continue

        # Flush pending table
        if in_table and not ('|' in stripped and stripped.count('|') >= 2):
            _flush_table(result, table_headers, table_rows)
            table_headers, table_rows = [], []
            in_table = False

        # Flush pending list
        if in_list and not stripped.startswith('- '):
            result.append('<ul>' + ''.join(f'<li>{it}</li>' for it in list_items) + '</ul>')
            list_items = []
            in_list = False

        # Horizontal rule
        if re.match(r'^-{3,}\s*$', stripped):
            result.append('<hr>')
            i += 1
            continue

        # Table row
        if stripped.startswith('|') and stripped.endswith('|') and stripped.count('|') >= 3:
            cells = [c.strip() for c in stripped.strip('|').split('|')]
            in_table = True
            # Check if it's a separator row
            if re.match(r'^[\s|:\-]+$', stripped):
                i += 1
                continue
            if not table_headers:
                table_headers = cells
            else:
                table_rows.append(cells)
            i += 1
            continue

        # Header
        hm = re.match(r'^(#{1,3})\s+(.+)$', stripped)
        if hm:
            level = len(hm.group(1))
            result.append(f'<h{level}>{hm.group(2)}</h{level}>')
            i += 1
            continue

        # List item
        if stripped.startswith('- '):
            in_list = True
            list_items.append(_inline_md(stripped[2:]))
            i += 1
            continue

        # Empty line = paragraph break
        if not stripped:
            result.append('')
            i += 1
            continue

        # Regular paragraph
        result.append(f'<p>{_inline_md(stripped)}</p>')
        i += 1

    # Flush remaining
    if in_table:
        _flush_table(result, table_headers, table_rows)
    if in_list:
        result.append('<ul>' + ''.join(f'<li>{it}</li>' for it in list_items) + '</ul>')

    return '\n'.join(result)


def _flush_table(result, headers, rows):
    """Render accumulated table."""
    if not headers:
        return
    html = '<table>\n<thead><tr>'
    for h in headers:
        html += f'<th>{_inline_md(h)}</th>'
    html += '</tr></thead>\n<tbody>\n'
    for row in rows:
        html += '<tr>' + ''.join(f'<td>{_inline_md(c)}</td>' for c in row) + '</tr>\n'
    html += '</tbody>\n</table>'
    result.append(html)


def _inline_md(text):
    """Convert inline Markdown (bold, italic, links, images) in a single line."""
    text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'<img src="\2" alt="\1" loading="lazy" style="width:100%;border-radius:12px;margin:24px 0">', text)
    text = re.sub(r'\*\*\*(.+?)\*\*\*', r'<b><i>\1</i></b>', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
    text = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', text)
    return text


# ─── Page builders ────────────────────────────────────────────────────

def render_cta(text='Готовы заказать?'):
    return f'''
<div style="margin-top:60px;padding:40px;background:#1A1A1A;border-radius:16px;text-align:center">
  <p style="font-size:20px;font-weight:600;margin-bottom:20px;color:#fff">{text}</p>
  <a href="/#contacts" style="display:inline-flex;align-items:center;gap:8px;padding:16px 36px;background:#0088FF;color:#000;border-radius:100px;font-weight:700;text-decoration:none">Оставить заявку</a>
</div>'''


def page_styles():
    return '''
<style>
.page-body p{margin-bottom:20px}
.page-body h2{font-size:28px;font-weight:700;margin:40px 0 16px;color:#fff}
.page-body h3{font-size:22px;font-weight:600;margin:32px 0 12px;color:#fff}
.page-body ul,.page-body ol{margin:16px 0;padding-left:24px}
.page-body li{margin-bottom:8px}
.page-body li::marker{color:#0088FF}
.page-body a{color:#0088FF;text-decoration:underline}
.page-body table{width:100%;border-collapse:collapse;margin:24px 0}
.page-body th,.page-body td{padding:12px 16px;border:1px solid #2A2A2A;text-align:left;font-size:15px}
.page-body th{background:#1A1A1A;font-weight:700}
.blog-body p{margin-bottom:20px}
.blog-body h2{font-size:28px;font-weight:700;margin:40px 0 16px;color:#fff}
.blog-body h3{font-size:22px;font-weight:600;margin:32px 0 12px;color:#fff}
.blog-body ul,.blog-body ol{margin:16px 0;padding-left:24px}
.blog-body li{margin-bottom:8px}
.blog-body li::marker{color:#0088FF}
.blog-body a{color:#0088FF;text-decoration:underline}
.blog-body table{width:100%;border-collapse:collapse;margin:24px 0}
.blog-body th,.blog-body td{padding:12px 16px;border:1px solid #2A2A2A;text-align:left;font-size:15px}
.blog-body th{background:#1A1A1A;font-weight:700}
</style>'''


def build_blog(tpl):
    blog_dir = CONTENT / 'blog'
    articles = []
    if not blog_dir.exists():
        return articles

    for md_file in sorted(blog_dir.glob('*.md')):
        slug = md_file.stem
        text = md_file.read_text(encoding='utf-8')
        title = slug.replace('-', ' ').title()
        meta_desc = ''
        body = text
        if text.startswith('---'):
            parts = text.split('---', 2)
            if len(parts) >= 3:
                fm, body = parts[1], parts[2]
                for line in fm.strip().split('\n'):
                    if ':' in line:
                        k, v = line.split(':', 1)
                        k, v = k.strip(), v.strip()
                        if k == 'title': title = v.strip('"\'')
                        if k == 'desc': meta_desc = v.strip('"\'')

        body_html = md_to_html(body.strip())
        content = f'''
<article style="padding-top:120px;padding-bottom:80px">
  <div style="max-width:800px;margin:0 auto;padding:0 20px">
    <div style="font-size:14px;color:rgba(255,255,255,0.4);margin-bottom:40px">
      <a href="/blog/" style="color:#0088FF">&larr; Все статьи</a> / {date.today().strftime('%d.%m.%Y')}
    </div>
    <h1 style="font-size:36px;font-weight:800;margin-bottom:24px;line-height:1.2">{title}</h1>
    <div class="blog-body">{body_html}</div>
    {render_cta('Хотите арендовать робота-собаку?')}
  </div>
</article>{page_styles()}'''

        html = wrap_page(tpl, content, f'{title} | Аренда робота-собаки', meta_desc, f'/blog/{slug}/')
        out_dir = OUTPUT / 'blog' / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / 'index.html').write_text(html, encoding='utf-8')
        articles.append({'slug': slug, 'title': title, 'desc': meta_desc})
        print(f'  /blog/{slug}/')

    # Blog index
    items = ''.join(f'''
  <a href="/blog/{a['slug']}/" class="blog-card">
    <h3>{a['title']}</h3>
    <p>{a['desc']}</p>
  </a>''' for a in articles)
    index = f'''
<section style="padding-top:120px;padding-bottom:80px">
  <div class="container">
    <h1 style="font-size:42px;font-weight:800;margin-bottom:16px">Блог</h1>
    <p style="font-size:18px;color:rgba(255,255,255,0.5);margin-bottom:48px;max-width:600px">
      Полезные статьи об аренде робота-собаки Unitree Go2 PRO.
    </p>
    <div class="blog-grid">{items}</div>
  </div>
</section>
<style>
.blog-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:20px}}
.blog-card{{display:block;padding:32px;background:#1A1A1A;border:1px solid #2A2A2A;border-radius:16px;transition:all 0.3s;text-decoration:none}}
.blog-card:hover{{border-color:#0088FF;transform:translateY(-4px)}}
.blog-card h3{{font-size:20px;font-weight:700;margin-bottom:12px;color:#fff}}
.blog-card p{{font-size:15px;color:rgba(255,255,255,0.5);line-height:1.6}}
</style>'''
    html = wrap_page(tpl, index, 'Блог | Аренда робота-собаки',
                     'Статьи об аренде робота-собаки Unitree Go2 PRO.', '/blog/')
    (OUTPUT / 'blog' / 'index.html').write_text(html, encoding='utf-8')
    print(f'  /blog/index.html ({len(articles)} stat\'i)')
    return articles


def build_pages(tpl):
    pages_dir = CONTENT / 'pages'
    pages = []
    if not pages_dir.exists():
        return pages
    for md_file in sorted(pages_dir.rglob('*.md')):
        rel = md_file.relative_to(pages_dir)
        slug = rel.stem
        parent = str(rel.parent) if str(rel.parent) != '.' else ''
        text = md_file.read_text(encoding='utf-8')
        title = slug.replace('-', ' ').title()
        meta_desc = ''
        h1 = title
        body = text
        if text.startswith('---'):
            parts = text.split('---', 2)
            if len(parts) >= 3:
                fm, body = parts[1], parts[2]
                for line in fm.strip().split('\n'):
                    if ':' in line:
                        k, v = line.split(':', 1)
                        k, v = k.strip(), v.strip()
                        if k == 'title': title = v.strip('"\'')
                        if k == 'desc': meta_desc = v.strip('"\'')
                        if k == 'h1': h1 = v.strip('"\'')

        body_html = md_to_html(body.strip())
        canonical = f'/{parent}/{slug}/' if parent else f'/{slug}/'

        content = f'''
<section style="padding-top:120px;padding-bottom:80px">
  <div style="max-width:800px;margin:0 auto;padding:0 20px">
    <div style="margin-bottom:16px">
      <a href="/" style="color:#0088FF;font-size:14px">&larr; На главную</a>
    </div>
    <h1 style="font-size:36px;font-weight:800;margin-bottom:32px;line-height:1.2">{h1}</h1>
    <div class="page-body">{body_html}</div>
    {render_cta()}
  </div>
</section>{page_styles()}'''

        html = wrap_page(tpl, content, f'{title} | Аренда робота-собаки', meta_desc, canonical)
        out_dir = OUTPUT / parent / slug if parent else OUTPUT / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / 'index.html').write_text(html, encoding='utf-8')
        pages.append({'slug': slug, 'path': canonical, 'title': title, 'desc': meta_desc})
        print(f'  {canonical}')
    return pages


def build_cities(tpl, cities):
    for city in cities:
        features = ''.join(f'<li>{f}</li>' for f in city['features'])
        content = f'''
<section class="hero" style="min-height:60vh">
  <div class="hero-bg"><img src="https://www.unitree.com/images/ea2d2b637df84e3bacd508cd1f2711e5_2744x1596.jpg" alt="" loading="eager"></div>
  <div class="hero-overlay"></div>
  <div style="position:relative;z-index:2" class="container">
    <div class="hero-badge"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>Unitree Go2 PRO</div>
    <h1 style="font-size:clamp(32px,5vw,48px);font-weight:900;line-height:1.1;margin-bottom:16px">{city['h1']}</h1>
    <p style="font-size:20px;color:rgba(255,255,255,0.6);margin-bottom:32px;max-width:600px">Технологичное шоу, AI-интерактив и съёмка. Робот-собака для вашего мероприятия в {city['name_prep']}.</p>
    <div style="display:flex;gap:16px;flex-wrap:wrap">
      <a href="/#contacts" style="display:inline-flex;align-items:center;gap:8px;padding:16px 36px;background:#0088FF;color:#000;border-radius:100px;font-weight:700;text-decoration:none">Забронировать</a>
      <a href="/price/" style="display:inline-flex;align-items:center;gap:8px;padding:16px 36px;border:1px solid rgba(255,255,255,0.2);border-radius:100px;color:#fff;font-weight:600;text-decoration:none">Цены</a>
    </div>
  </div>
</section>
<section class="section">
  <div class="container">
    <div class="section-label">Аренда в {city['name_prep']}</div>
    <h2 style="font-size:clamp(28px,4vw,36px);font-weight:800;margin-bottom:24px">Почему выбирают нас</h2>
    <div class="caps-grid" style="margin-top:40px">
      <div class="cap-card"><h3>🚚 {city['delivery']}</h3><p>Привозим, настраиваем, забираем.</p></div>
      <div class="cap-card"><h3>💰 От 8 000 ₽</h3><p>Доступные тарифы: от получаса до полного дня.</p></div>
      <div class="cap-card"><h3>🎯 Работаем в {city['name_prep']}</h3><p>Знаем локальные площадки и особенности.</p></div>
    </div>
    <h2 style="font-size:28px;font-weight:700;margin:60px 0 24px;color:#fff">Идеально подходит для</h2>
    <ul style="font-size:18px;color:rgba(255,255,255,0.7);line-height:2.2;padding-left:20px">{features}</ul>
    {render_cta(f'Готовы устроить шоу в {city["name_prep"]}?')}
    <p style="margin-top:32px;font-size:15px;color:rgba(255,255,255,0.3);text-align:center">Работаем также в <a href="/" style="color:#0088FF">Москве</a> и других городах России</p>
  </div>
</section>'''
        html = wrap_page(tpl, content, city['h1'] + ' | RobotDog', city['meta_desc'], f"/{city['slug']}/")
        out_dir = OUTPUT / city['slug']
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / 'index.html').write_text(html, encoding='utf-8')
        print(f'  /{city["slug"]}/')


def build_sitemap(articles, pages, cities):
    urls = ['<url><loc>http://91.132.57.16:8088/</loc><priority>1.0</priority></url>',
            '<url><loc>http://91.132.57.16:8088/blog/</loc><priority>0.8</priority></url>']
    for a in articles:
        urls.append(f'<url><loc>http://91.132.57.16:8088/blog/{a["slug"]}/</loc><priority>0.6</priority></url>')
    for p in pages:
        urls.append(f'<url><loc>http://91.132.57.16:8088{p["path"]}</loc><priority>0.7</priority></url>')
    for c in cities:
        urls.append(f'<url><loc>http://91.132.57.16:8088/{c["slug"]}/</loc><priority>0.7</priority></url>')
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += '\n'.join('  ' + u for u in urls) + '\n</urlset>'
    (OUTPUT / 'sitemap.xml').write_text(sm, encoding='utf-8')
    print('  /sitemap.xml')


# ─── Main ─────────────────────────────────────────────────────────────

def build():
    print('RobotDog Static Site Generator v2')
    print('=' * 40)
    if not SOURCE.exists():
        print(f'Source not found: {SOURCE}')
        return
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir(parents=True)

    tpl = extract_template()
    print(f'Template: {SOURCE.name}')
    print(f'  CSS: {len(tpl["css"])} chars')

    shutil.copy2(SOURCE, OUTPUT / 'index.html')
    print('\n/ (glavnaya)')

    print('\nBlog:')
    articles = build_blog(tpl)

    print('\nPages:')
    pages = build_pages(tpl)

    cities_path = CONTENT / 'cities.json'
    cities = json.loads(cities_path.read_text(encoding='utf-8')) if cities_path.exists() else []
    print(f'\nGeo ({len(cities)}):')
    build_cities(tpl, cities)

    print('\nSitemap:')
    build_sitemap(articles, pages, cities)

    html_files = list(OUTPUT.rglob('*.html'))
    total_size = sum(f.stat().st_size for f in html_files)
    print(f'\n{"=" * 40}')
    print(f'Done! {len(html_files)} HTML')
    print(f'Size: {total_size/1024:.0f} KB')
    print(f'Output: {OUTPUT}/')
    if '--deploy' in sys.argv:
        deploy()


def deploy():
    print('\nDeploying...')
    host = 'root@172.17.0.1'
    dest = '/var/www/robotdog/'
    subprocess.run(['ssh', '-i', '/opt/data/home/.ssh/id_ed25519',
                    '-o', 'StrictHostKeyChecking=no', host, f'rm -rf {dest}*'],
                   capture_output=True, timeout=15)
    for item in os.listdir(OUTPUT):
        src = os.path.join(OUTPUT, item)
        subprocess.run(['scp', '-r', '-i', '/opt/data/home/.ssh/id_ed25519',
                        '-o', 'StrictHostKeyChecking=no', src, f'{host}:{dest}'],
                       capture_output=True, timeout=30)
    subprocess.run(['ssh', '-i', '/opt/data/home/.ssh/id_ed25519',
                    '-o', 'StrictHostKeyChecking=no', host,
                    f'chmod -R 644 {dest} && find {dest} -type d -exec chmod 755 {{}} \\; && chown -R caddy:caddy {dest}'],
                   capture_output=True, timeout=15)
    r = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}',
                        'http://91.132.57.16:8088/', '--connect-timeout', '10'],
                       capture_output=True, text=True, timeout=15)
    print(f'HTTP {r.stdout} — {"OK" if r.stdout == "200" else "FAIL"}')
    print('URL: http://91.132.57.16:8088/')


if __name__ == '__main__':
    build()
