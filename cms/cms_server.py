#!/usr/bin/env python3
"""CMS Server - serves admin panel, handles API, builds output"""
import json, os, re, shutil, urllib.parse, http.server, mimetypes
from pathlib import Path

BASE = Path(__file__).parent
DATA_FILE = BASE / 'data' / 'sections.json'
OUTPUT_DIR = BASE / 'output'
TEMPLATES_DIR = BASE / 'templates'

# Ensure dirs exist
for d in [BASE/'data', OUTPUT_DIR, OUTPUT_DIR/'images', TEMPLATES_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Default sections from original site
DEFAULT_SECTIONS = []

CATEGORIES_FILE = BASE / 'data' / 'categories.json'

DEFAULT_CATEGORIES = [
    {'id': 'main', 'name': 'Основное', 'order': 0},
    {'id': 'promo', 'name': 'Акции и предложения', 'order': 1},
    {'id': 'info', 'name': 'Полезная информация', 'order': 2},
]

def load_categories():
    if CATEGORIES_FILE.exists():
        try:
            return json.loads(CATEGORIES_FILE.read_text('utf-8'))
        except:
            pass
    return list(DEFAULT_CATEGORIES)

def save_categories(cats):
    CATEGORIES_FILE.write_text(json.dumps(cats, ensure_ascii=False, indent=2), 'utf-8')

def load_sections():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text('utf-8'))
        except:
            pass
    return list(DEFAULT_SECTIONS)

def save_sections(sections):
    DATA_FILE.write_text(json.dumps(sections, ensure_ascii=False, indent=2), 'utf-8')

def build_site():
    sections = load_sections()
    head_template = (TEMPLATES_DIR / 'head.html').read_text('utf-8') if (TEMPLATES_DIR / 'head.html').exists() else '<!DOCTYPE html><html><head><title>CMS Site</title></head><body>'
    
    # Build menu HTML
    menu_items = []
    for sec in sections:
        sid = sec['id']
        title = sec.get('title', sid)
        icon = sec.get('icon', 'file-text')
        cat = sec.get('category', 'main')
        
        desc = sec.get('menuDesc', '')
        label_html = f'<span class="menu-label">{title}{"<small>"+desc+"</small>" if desc else ""}</span>'
        icon_html = f'<span class="menu-icon-wrap"><i data-lucide="{icon}"></i></span>'
        arrow = '<span class="menu-arrow"><i data-lucide="chevron-right"></i></span>'
        
        menu_items.append({
            'id': sid,
            'title': title,
            'icon': icon,
            'category': cat,
            'html': f'<li onclick="openFullscreen(\'{sid}\')">{icon_html}{label_html}{arrow}</li>'
        })
    
    # Dynamic categories from categories.json
    cat_file = BASE / 'data' / 'categories.json'
    default_cats = [
        {'id': 'main', 'name': 'Основное', 'order': 0},
        {'id': 'promo', 'name': 'Акции и предложения', 'order': 1},
        {'id': 'info', 'name': 'Полезная информация', 'order': 2},
    ]
    if cat_file.exists():
        try:
            categories = json.loads(cat_file.read_text('utf-8'))
        except:
            categories = list(default_cats)
    else:
        categories = list(default_cats)
    
    cat_names = {c['id']: c.get('name', c['id']) for c in categories}
    # Sort by order
    categories.sort(key=lambda c: c.get('order', 0))
    cat_order = [c['id'] for c in categories]
    
    # Group by category
    groups = {}
    for item in menu_items:
        cat = item['category']
        if cat not in groups:
            groups[cat] = []
        groups[cat].append(item)
    
    menu_html_parts = []
    for cat in cat_order:
        if cat in groups and groups[cat]:
            display_name = cat_names.get(cat, cat)
            menu_html_parts.append(f'<div class="menu-category">{display_name}</div>')
            for item in groups[cat]:
                menu_html_parts.append(item['html'])
    
    menu_html = '\n'.join(menu_html_parts)
    
    # Build blocks HTML
    blocks = []
    for sec in sections:
        sid = sec['id']
        title = sec.get('title', sid)
        html = sec.get('html', '')
        
        block = f'''<div class="fullscreen-overlay" id="{sid}">
            <div class="fullscreen-bar">
                <span class="fullscreen-bar-left" onclick="closeFullscreen('{sid}')"><i data-lucide="chevron-left"></i></span>
                <span class="fullscreen-bar-title">{title}</span>
                <span class="fullscreen-bar-right" onclick="closeFullscreen('{sid}')"><i data-lucide="x"></i></span>
            </div>
            <div class="fullscreen-content">
                {html}
            </div>
        </div>'''
        blocks.append(block)
    
    blocks_html = '\n'.join(blocks)
    
    # Scripts
    scripts = '''<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🎾</text></svg>">
<script src="js/popper.min.js"></script>
<script src="js/tippy.min.js"></script>
<script src="js/lucide.min.js"></script>
<script>
function D(e){return document.getElementById(e)}
var _sp=0;
window.openFullscreen=function(e){var t=D(e);if(t){_sp=window.scrollY;document.body.style.overflow='hidden';document.body.style.position='fixed';document.body.style.top='-'+_sp+'px';document.body.style.width='100%';t.classList.add('open')}}
window.closeFullscreen=function(e){var t=D(e);if(t){t.classList.remove('open');document.body.style.overflow='';document.body.style.position='';document.body.style.top='';document.body.style.width='';window.scrollTo(0,_sp)}}
window.openBookingPanel=function(){var p=D('fs-booking-panel');if(p){document.querySelectorAll('.fullscreen-overlay.open').forEach(function(o){if(o.id!=='fs-booking-panel')o.classList.remove('open')});openFullscreen('fs-booking-panel')}else openFullscreen('fs-contacts');return false}
window.openContactsPanel=function(){openFullscreen('fs-contacts');return false}
window.openImageViewer=function(s,t){var o=document.createElement('div');o.style.cssText='position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.85);display:flex;align-items:center;justify-content:center;cursor:pointer';var l=document.createElement('div');l.style.cssText='max-width:90vw;max-height:90vh;position:relative';var i=document.createElement('img');i.src=s;i.style.cssText='max-width:100%;max-height:90vh;border-radius:8px;box-shadow:0 8px 32px rgba(0,0,0,.3)';var c=document.createElement('div');c.textContent='\\u2715 \\u0417\\u0430\\u043a\\u0440\\u044b\\u0442\\u044c';c.style.cssText='position:absolute;top:-32px;right:0;color:#fff;font-size:14px;cursor:pointer;padding:4px 8px;border-radius:4px;background:rgba(0,0,0,.3)';l.appendChild(i);l.appendChild(c);o.appendChild(l);document.body.appendChild(o);o.onclick=function(){document.body.removeChild(o)};return false}
window.toggleAccordion=function(e){var t=e.nextElementSibling;if(t){var n=e.querySelector('.accordion-arrow');if(t.classList.contains('open')){t.classList.remove('open');t.style.height='0';if(n)n.style.transform='rotate(0deg)'}else{t.classList.add('open');t.style.height=t.scrollHeight+'px';if(n)n.style.transform='rotate(180deg)'}}}
// Init tippy
setTimeout(function(){try{if(typeof tippy!=='undefined'){tippy('[data-tippy-content]',{theme:'light',animation:'shift-away',duration:[200,150],maxWidth:280,arrow:true})}}catch(e){}},100);
// Video error handling
setTimeout(function(){var v=D('bookingVideo');if(v){var s=v.querySelector('source');if(s){s.onerror=function(){v.style.display='none';var p=v.parentElement;if(p){p.innerHTML='<div class=\\"callout callout-gray\\"><span class=\\"callout-icon\\"><i data-lucide=\\"info\\"></i></span><div class=\\"callout-body\\">\\u0412\\u0438\\u0434\\u0435\\u043e\\u0438\\u043d\\u0441\\u0442\\u0440\\u0443\\u043a\\u0446\\u0438\\u044f \\u0432\\u0440\\u0435\\u043c\\u0435\\u043d\\u043d\\u043e \\u043d\\u0435\\u0434\\u043e\\u0441\\u0442\\u0443\\u043f\\u043d\\u0430</div></div>';lucide.createIcons()}}}}},200);
lucide.createIcons();
</script>'''
    
    # Assemble
    output = head_template.replace('MCLASS:SECTION_MENU', f'<ul class="section-menu">\n{menu_html}\n</ul>')
    output = output.replace('MSECTIONS:SECTION_BLOCKS', blocks_html)
    output = output.replace('MSCRIPTS:SCRIPTS_PLACEHOLDER', scripts)
    
    (OUTPUT_DIR / 'index.html').write_text(output, 'utf-8')
    return len(output)


class CMSHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)
        
        # API routes
        if path == '/api/sections.php' or path == '/api/sections':
            sections = load_sections()
            self._json_response(sections)
            return
        
        if path == '/api/categories.php' or path == '/api/categories':
            cats = load_categories()
            self._json_response(cats)
            return
        
        if path == '/api/build.php':
            # If save param, save to file
            if query.get('save') or query.get('save') == ['1']:
                size = build_site()
                self._json_response({'ok': True, 'message': 'Saved to output/index.html', 'size': size})
            else:
                # Return built page
                size = build_site()
                output_html = (OUTPUT_DIR / 'index.html').read_text('utf-8')
                self._html_response(output_html)
            return
        
        # Output files
        if path.startswith('/output/'):
            rel = path[len('/output/'):]
            file_path = OUTPUT_DIR / rel
            if file_path.exists() and file_path.is_file():
                self._serve_file(file_path)
            else:
                self._json_response({'error': 'Not found'}, 404)
            return
        
        # Admin panel
        if path == '/' or path == '/index.html':
            admin_html = (BASE / 'public' / 'index.html')
            if admin_html.exists():
                self._serve_file(admin_html)
            else:
                # Simple admin page
                self._html_response('<html><body><h1>CMS Admin</h1><p>API running</p></body></html>')
            return
        
        # Static files
        file_path = BASE / 'public' / path.lstrip('/')
        if file_path.exists() and file_path.is_file():
            self._serve_file(file_path)
            return
        
        self._json_response({'error': 'Not found'}, 404)
    
    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        
        content_len = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_len)
        
        if path == '/api/sections.php' or path == '/api/sections':
            try:
                data = json.loads(body)
                sections = load_sections()
                
                # Check if already exists (update)
                existing = [s for s in sections if s['id'] == data['id']]
                if existing:
                    self._json_response({'ok': True, 'message': 'Section exists, use PUT'})
                    return
                
                # Create new
                new_sec = {
                    'id': data['id'],
                    'title': data.get('title', data['id']),
                    'category': data.get('category', 'main'),
                    'order': len(sections),
                    'icon': data.get('icon', 'file-text'),
                    'menuLabel': data.get('menuLabel', ''),
                    'menuDesc': data.get('menuDesc', ''),
                    'html': data.get('html', ''),
                    'css': data.get('css', '')
                }
                sections.append(new_sec)
                save_sections(sections)
                self._json_response(new_sec)
            except Exception as e:
                self._json_response({'error': str(e)}, 400)
            return
        
        if path == '/api/build.php':
            query = urllib.parse.parse_qs(parsed.query)
            size = build_site()
            if query.get('save') or query.get('save') == ['1']:
                self._json_response({'ok': True, 'message': 'Saved to output/index.html', 'size': size})
            else:
                self._json_response({'ok': True, 'size': size})
            return
        
        self._json_response({'error': 'Not found'}, 404)
    
    def do_PUT(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        
        content_len = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_len)
        
        if path == '/api/sections.php' or path == '/api/sections':
            try:
                data = json.loads(body)
                sections = load_sections()
                for i, s in enumerate(sections):
                    if s['id'] == data['id']:
                        for key in data:
                            sections[i][key] = data[key]
                        save_sections(sections)
                        self._json_response({'ok': True, 'message': 'Section updated'})
                        return
                self._json_response({'error': 'Section not found'}, 404)
            except Exception as e:
                self._json_response({'error': str(e)}, 400)
            return
        
        if path == '/api/categories.php' or path == '/api/categories':
            try:
                data = json.loads(body)
                # Accepts full list: [{id, name, order}, ...] or single rename: {id, name}
                if isinstance(data, list):
                    save_categories(data)
                    self._json_response({'ok': True, 'message': 'Categories updated'})
                elif data.get('id') and data.get('name'):
                    cats = load_categories()
                    found = False
                    for c in cats:
                        if c['id'] == data['id']:
                            c['name'] = data['name']
                            found = True
                            break
                    if not found:
                        cats.append({'id': data['id'], 'name': data['name'], 'order': len(cats)})
                    cats.sort(key=lambda c: c.get('order', 0))
                    save_categories(cats)
                    self._json_response({'ok': True, 'message': 'Category updated'})
                else:
                    self._json_response({'error': 'Invalid data. Send array or {id, name}'}, 400)
                return
            except Exception as e:
                self._json_response({'error': str(e)}, 400)
            return
        
        self._json_response({'error': 'Not found'}, 404)
    
    def do_DELETE(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)
        
        if path == '/api/sections.php' or path == '/api/sections':
            section_id = query.get('id', [None])[0]
            if not section_id:
                self._json_response({'error': 'id required'}, 400)
                return
            sections = load_sections()
            sections = [s for s in sections if s['id'] != section_id]
            save_sections(sections)
            self._json_response({'ok': True, 'message': 'Deleted'})
            return
        
        self._json_response({'error': 'Not found'}, 404)
    
    def _json_response(self, data, code=200):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
    
    def _html_response(self, html, code=200):
        self.send_response(code)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def _serve_file(self, file_path):
        content_type, _ = mimetypes.guess_type(str(file_path))
        if content_type is None:
            content_type = 'application/octet-stream'
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        if content_type and content_type.startswith('text/html'):
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.end_headers()
        self.wfile.write(file_path.read_bytes())
    
    def log_message(self, format, *args):
        print(f"[CMS] {args[0]} {args[1]} {args[2]}")


if __name__ == '__main__':
    port = 8094
    server = http.server.ThreadingHTTPServer(('0.0.0.0', port), CMSHandler)
    print(f"CMS Server running on http://0.0.0.0:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
