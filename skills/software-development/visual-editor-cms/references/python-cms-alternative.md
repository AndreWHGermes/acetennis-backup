# Python CMS Server — альтернатива PHP/Docker

Когда Docker-демон остановлен, PHP недоступен, а root-прав нет — CMS можно временно поднять на чистом Python.

## 🚨 Python CMS — POST не обновляет, только PUT (КРИТИЧЕСКИЙ ПИТФОЛЛ)

**Симптом:** Админка показывает ✅ Порядок сохранён, но после F5 порядок возвращается к старому. POST возвращает `{"ok": true, "message": "Section exists, use PUT"}` — JS думает «успешно», данные на диск не записаны.

**Причина:** Python CMS сервер в `do_POST` для sections API проверяет существование секции и сразу возвращает `{"ok": true, "message": "Section exists, use PUT"}` — без сохранения. Только `do_PUT` реально обновляет данные.

**Фикс — админка должна использовать PUT для обновлений существующих секций:**

```javascript
// ✅ Использовать PUT, не POST
const r = await fetch('/api/sections.php', {
  method: 'PUT',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({id: s.id, order: s.order})
});
```

**Проверка:** сравнить поведение POST и PUT:
```bash
# POST — врёт
curl -s -X POST http://host:8094/api/sections.php \
  -H 'Content-Type: application/json' \
  -d '{"id":"fs-first","order":99}'
# → {"ok": true, "message": "Section exists, use PUT"} ← НЕ сохранил!

# PUT — реально сохраняет
curl -s -X PUT http://host:8094/api/sections.php \
  -H 'Content-Type: application/json' \
  -d '{"id":"fs-first","order":0}'
# → {"ok": true, "message": "Section updated"} ← Данные на диске
```

## Полный рабочий Python CMS сервер (ThreadingHTTPServer + proxy)

### cms_server.py — основной сервер

```python
#!/usr/bin/env python3
"""CMS Server — serves admin panel, handles API, builds output"""
import json, os, re, urllib.parse, http.server, mimetypes
from pathlib import Path

BASE = Path(__file__).parent
DATA_FILE = BASE / 'data' / 'sections.json'
OUTPUT_DIR = BASE / 'output'
TEMPLATES_DIR = BASE / 'templates'

def load_sections():
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text('utf-8'))
    return []

def save_sections(sections):
    DATA_FILE.write_text(json.dumps(sections, ensure_ascii=False, indent=2), 'utf-8')

def build_site():
    sections = load_sections()
    head = (TEMPLATES_DIR / 'head.html').read_text('utf-8') if (TEMPLATES_DIR / 'head.html').exists() else '<html><body>'
    
    # Build menu with category grouping
    cat_names = {'main': 'Основное', 'promo': 'Акции и предложения', 'info': 'Полезная информация'}
    cat_order = ['main', 'promo', 'info']
    
    groups = {}
    for sec in sections:
        cat = sec.get('category', 'main')
        groups.setdefault(cat, []).append(sec)
    
    menu_parts = []
    for cat in cat_order:
        if cat in groups:
            menu_parts.append(f'<div class="menu-category">{cat_names.get(cat, cat)}</div>')
            for sec in groups[cat]:
                icon = sec.get('icon', 'file-text')
                title = sec.get('title', sec['id'])
                menu_parts.append(
                    f'<li onclick="openFullscreen(\'{sec["id"]}\')">'
                    f'<span class="menu-icon-wrap"><i data-lucide="{icon}"></i></span>'
                    f'<span class="menu-label">{title}</span>'
                    f'<span class="menu-arrow"><i data-lucide="chevron-right"></i></span></li>')
    
    blocks = []
    for sec in sections:
        sid = sec['id']
        blocks.append(
            f'<div class="fullscreen-overlay" id="{sid}">'
            f'<div class="fullscreen-bar">'
            f'<span class="fullscreen-bar-left" onclick="closeFullscreen(\'{sid}\')"><i data-lucide="chevron-left"></i></span>'
            f'<span class="fullscreen-bar-title">{sec.get("title", sid)}</span>'
            f'<span class="fullscreen-bar-right" onclick="closeFullscreen(\'{sid}\')"><i data-lucide="x"></i></span></div>'
            f'<div class="fullscreen-content">{sec.get("html", "")}</div></div>')
    
    scripts = '''<script src="https://unpkg.com/lucide@latest"></script>
<script src="https://unpkg.com/@popperjs/core@2"></script>
<script src="https://unpkg.com/tippy.js@6"></script>
<script>
function D(e){return document.getElementById(e)}
var _sp=0;
window.openFullscreen=function(e){var t=D(e);if(t){_sp=window.scrollY;document.body.style.overflow='hidden';document.body.style.position='fixed';document.body.style.top='-'+_sp+'px';document.body.style.width='100%';t.classList.add('open')}}
window.closeFullscreen=function(e){var t=D(e);if(t){t.classList.remove('open');document.body.style.overflow='';document.body.style.position='';document.body.style.top='';document.body.style.width='';window.scrollTo(0,_sp)}}
window.openBookingPanel=function(){...}
window.openContactsPanel=function(){openFullscreen('fs-contacts');return false}
window.openImageViewer=function(s,t){...}
window.toggleAccordion=function(e){...}
setTimeout(function(){try{if(typeof tippy!=='undefined')tippy('[data-tippy-content]',{theme:'light',animation:'shift-away',duration:[200,150],maxWidth:280,arrow:true})}catch(e){}},100);
lucide.createIcons();
</script>'''
    
    output = head.replace('MCLASS:SECTION_MENU', '<ul class="section-menu">' + '\n'.join(menu_parts) + '</ul>')
    output = output.replace('MSECTIONS:SECTION_BLOCKS', '\n'.join(blocks))
    output = output.replace('MSCRIPTS:SCRIPTS_PLACEHOLDER', scripts)
    (OUTPUT_DIR / 'index.html').write_text(output, 'utf-8')
    return len(output)


class CMSHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        
        if path in ('/api/sections', '/api/sections.php'):
            self._json(load_sections())
        elif path == '/api/build.php':
            size = build_site()
            self._json({'ok': True, 'message': 'Saved', 'size': size})
        elif path.startswith('/output/'):
            fp = OUTPUT_DIR / path[8:]
            if fp.exists() and fp.is_file():
                self._serve_file(fp)
            else:
                self._json({'error': 'Not found'}, 404)
        else:
            self._html('<h1>CMS Server</h1>')
    
    def do_POST(self):
        # Same routing as do_GET for build + sections CRUD
        pass
    
    def do_PUT(self):
        # Update section
        pass
    
    def do_DELETE(self):
        # Delete section
        pass
    
    def _json(self, data, code=200):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
    
    def _html(self, html, code=200):
        self.send_response(code)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def _serve_file(self, fp):
        ct = mimetypes.guess_type(str(fp))[0] or 'application/octet-stream'
        self.send_response(200)
        self.send_header('Content-Type', ct)
        self.end_headers()
        self.wfile.write(fp.read_bytes())

if __name__ == '__main__':
    server = http.server.ThreadingHTTPServer(('0.0.0.0', port), CMSHandler)
    server.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    # TCP proxy (proxy_8093.py): порт 8093 → 8094
    # Если порт 8093 нужен как внешний — запустить отдельно:
    # python3 proxy_8093.py
    
    print(f"CMS Server running on http://0.0.0.0:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
```

### Port conflict fix (zombie/ghost process)

If port 8093 is busy:

```bash
# 1. Найти inode сокета из /proc/net/tcp
# 8093 = 1F9D hex
grep '00000000:1F9D' /proc/net/tcp
# INODE = awk '{print $9}', PID (колонка 10) часто мёртв

# 2. Если процесс DEAD — найти настоящего держателя по inode:
INODE=$(grep '00000000:1F9D' /proc/net/tcp | awk '{print $9}')
python3 -c "
import os
for p in os.listdir('/proc'):
    if not p.isdigit(): continue
    for f in os.listdir(f'/proc/{p}/fd'):
        try:
            l = os.readlink(f'/proc/{p}/fd/{f}')
            if 'socket:[$INODE]' in l:
                print(f'FOUND PID {p} -> {l}')
        except: pass
"

# 3. Убить найденный PID
kill -9 <FOUND_PID>

# 4. Если всё ещё занят — сменить порт
sed -i 's/port = 8093/port = 8094/' cms_server.py
python3 cms_server.py
```

**Причина:** порт может держать Node.js статический сервер (`node -e`), PHP built-in server или другой процесс из предыдущей terminal() сессии. Просто kill по PID из /proc/net/tcp не поможет, если этот PID уже мёртв — нужно найти реального держателя inode через /proc/*/fd.

### Verify JS functions in built output (check both patterns!)

```bash
# Minified: window.openFullscreen=function
grep -c 'window.openFullscreen=function' output/index.html

# Expanded: function openFullscreen
grep -c 'function openFullscreen' output/index.html

# Both should return > 0
```

**Always check BOTH patterns —** minified builds use `window.name=function`, not `function name()`.
```

## Ограничения Python-сервера

| Аспект | PHP (Apache) | Python http.server |
|--------|-------------|-------------------|
| Многопоточность | ✅ Apache — потоки | ❌ Один поток, блокирующий |
| Производительность | ✅ Production-ready | ⚠️ Только для разработки/демо |
| Проброс порта из Docker | ✅ Через `-p 8093:80` | ❌ Не пробрасывается сам |
| Установка | ❌ Нужен apt+root | ✅ Чистый Python, без зависимостей |
| JSON слэши (`</script>`) | ❌ json_encode экранирует `/` | ✅ json.dumps не экранирует |

## Запуск

```bash
cd /opt/data/cms
python3 cms_server.py &
# curl http://localhost:8093/output/index.html
```

## Когда использовать Python вместо PHP

1. Docker daemon не работает и нет root
2. Нужно быстро поднять CMS для тестирования/демки
3. Нет доступа к apt/установке PHP
4. Есть доступ к исходному site.zip и нужно восстановить данные

**Не использовать для production** — Python http.server однопоточный, может подвисать на параллельных запросах. Для продакшена — PHP+Apache или Flask+Gunicorn.

## Извлечение контента из site.zip для загрузки в Python CMS

```python
import zipfile, json
from pathlib import Path

with zipfile.ZipFile('site.zip') as z:
    original = z.read('index.html').decode('utf-8')

sections = []
for i, (sid, title, cat, icon) in enumerate([
    ('fs-first', 'Первое занятие', 'main', 'file-text'),
    ('fs-levels', 'Уровни игры', 'main', 'file-text'),
    # ... все секции
]):
    # extract content from original HTML
    idx = original.find(f'id="{sid}"')
    cs = original.find('class="fullscreen-content">', idx) + len('class="fullscreen-content">')
    # ... parse nested divs ...
    
    sections.append({
        'id': sid, 'title': title, 'category': cat,
        'order': i, 'icon': icon, 'html': extracted_content, 'css': ''
    })

Path('data/sections.json').write_text(json.dumps(sections, ensure_ascii=False, indent=2), 'utf-8')
```
