---
name: static-content-serving
description: Serve static web content (HTML, CSS, JS, images) on the server via the host's Caddy reverse proxy, making it publicly accessible through a URL on a dedicated port or subdomain. Covers finding existing content, configuring Caddy, verifying accessibility, and debugging "link doesn't work" reports.
category: devops
---

# Static Content Serving

Serve static web pages/sites on the server so they are publicly accessible. This applies whenever the user asks "сделай сайт доступным", "выдай на порт", "подними сайт", "дай ссылку", or already has a static HTML file/directory to share.

## Environment Context

- **Hermes runs in a Docker container WITHOUT host port mappings** — any service started inside the container on any port is INVISIBLE from outside. Python http.server or any web server inside the container is unreachable from the internet.
- **Caddy IS available on the host** (`/usr/bin/caddy v2.11.3`) but may not be running. Starting Caddy on the host via SSH is the preferred method for serving static content on custom ports (see "Аварийный деплой: запуск Caddy на хосте" below).
- **SSH to the host works with PASSWORD auth**, not key-based auth. The root password is stored in vault as `server_root`. Use `setsid + SSH_ASKPASS + execute_code` (subprocess) — terminal kills are blocked (see `hermes-context-diagnostics` for the workaround).
- **Accessible ports** (Docker containers with host port mappings): 80 (nginx/ace tennis), 7777 (LifeOS), 8093 (cms-php), 8094 (builder), 8095 (wp-demo/WordPress), 8100 (cloude-test), 8101 (BormoStats), 8760 (stairs). Host Caddy can also serve on any free port (8080-8099).

## Deployment Strategy

### 1. Find a Docker container with a port mapping AND a shared volume

Check `ssh root@172.17.0.1 "docker ps --format 'table {{.Names}}\t{{.Ports}}'"`

On this server, the most useful containers for static file serving:

| Container | Port | Host Volume → Container Path | Best for |
|-----------|------|------------------------------|----------|
| builder | 8094 | `/opt/data/builder/` → `/var/www/html/` | Static HTML files, demos |
| cms-php | 8093 | Serves `/opt/data/cms-php/` via PHP routing | Limited static serving |

## 📁 Container Shared Directory Discovery

Before deploying a file, find which Docker containers have shared volumes accessible from Hermes:

```bash
ssh -i ~/.ssh/id_rsa root@172.17.0.1 "docker inspect CONTAINER_NAME --format '{{json .Mounts}}' | python3 -m json.tool"
```

This shows `Source` (host path) and `Destination` (container path) for each mount. **Crucially, Hermes container's `/opt/data` maps to `/opt/hermes/data/` on the host, NOT `/opt/data/`** — so files at `/opt/data/foo.html` inside Hermes live at `/opt/hermes/data/foo.html` on the host. Other containers mounting `/opt/data/builder/` expect files at the host's literal `/opt/data/builder/`, which is a DIFFERENT directory.

**Key containers with shared volumes for static serving:**

| Container | Port | Host Path → Container Path |
|-----------|------|---------------------------|
| builder | 8094 | `/opt/data/builder/` → `/var/www/html/` |
| cms-php | 8093 | PHP routing; static files may be overridden |

### 2. Copy the file to the shared volume

**Method A — Base64 pipe (most reliable, use when SSH pipe fails):**

```bash
base64 /opt/data/path/to/file.html | ssh -i ~/.ssh/id_rsa root@172.17.0.1 "base64 -d > /opt/data/builder/file.html"
```

Then verify:
```bash
# Check file exists and correct size on host
ssh -i ~/.ssh/id_rsa root@172.17.0.1 "ls -la /opt/data/builder/file.html"
# Check content is served correctly
curl -s http://172.17.0.1:8094/file.html | wc -c
# Should match original file size
```

**Method B — Direct SSH pipe (simpler, for small files):**

```bash
cat /opt/data/path/to/file.html | ssh -i ~/.ssh/id_rsa root@172.17.0.1 "cat > /opt/data/builder/file.html"
```

⚠️ Direct pipe can fail with `Connection reset by peer` on files >~100KB or unstable connections. Fall back to Method A if it fails.

**Method C — write_file to wrong path + SSH copy (if you already wrote to container's /opt/data):**

```bash
# The file is at /opt/hermes/data/builder/ on host, need to get it to /opt/data/builder/
cat /opt/data/builder/file.html | ssh -i ~/.ssh/id_rsa root@172.17.0.1 "cat > /opt/data/builder/file.html"
# Or base64 variant if pipe fails
base64 /opt/data/builder/file.html | ssh -i ~/.ssh/id_rsa root@172.17.0.1 "base64 -d > /opt/data/builder/file.html"
```

### 3. Verify from outside

```bash
# From inside container → host (tests host reachability)
curl -s --connect-timeout 3 -o /dev/null -w "%{http_code}" "http://172.17.0.1:8094/file.html"

# From external (test that it's publicly accessible)
# Use sandbox browser
browser_navigate("http://91.132.57.16:8094/file.html")
browser_snapshot()
```

### 4. Fallback: Python http.server on an accessible port

If the file can't be served through a Docker container, SSH to host and start Python http.server directly:

```bash
ssh -i ~/.ssh/id_rsa root@172.17.0.1 "cd /opt/data/builder && nohup python3 -m http.server 8096 > /dev/null 2>&1 &"
```

But note: this only works if port 8096 is mapped from Docker host to the builder container (check `docker ps` first). Most ports in the 8080-8100 range are NOT mapped.

### 5. Direct file delivery (last resort)

If no port is available, send the HTML file as a platform attachment:
- `MEDIA:/opt/data/path/to/file.html` — Telegram delivers it as a downloadable file
- The user opens it locally in their browser

## Approach

1. **Find the content** — locate HTML files on the filesystem
2. **Check existing Caddy config FIRST** — the host may already serve the content
3. **Configure or add** — add a Caddyfile directive and reload
4. **Verify** — test from multiple angles (internal curl, host curl, external sandbox browser)
5. **Debug if user says "link doesn't work"** — use multi-angle verification

## 🚨 ЖЕЛЕЗНОЕ ПРАВИЛО: ПРОВЕРЬ ССЫЛКУ ПЕРЕД ОТПРАВКОЙ

**Если порт не отвечает извне (curl с хоста возвращает 000 или Connection refused), НЕ отправляй пользователю ссылку.** Сначала найди работающий способ раздачи — через Docker контейнер с портами (8094, 8093), через MEDIA-доставку файла, или спроси у пользователя какой порт использовать.

**Протокол быстрой проверки:**
```bash
# 1. Быстрая проба curl с хоста
curl -s --connect-timeout 3 -o /dev/null -w "%{http_code}" "http://172.17.0.1:PORT/file.html"

# 2. Если не работает — не отправлять. Искать альтернативу.
# 3. Если работает — проверить что контент правильный (grep уникальную строку)
curl -s "http://172.17.0.1:PORT/file.html" | grep -c "UNIQUE_STRING"
```

**Никогда не отправляй пользователю ссылку, не проверив что она реально открывается и показывает контент.**

Обязательный протокол перед каждой отправкой URL:

```
1. browser_navigate(URL)          ← открыть как пользователь (не curl!)
2. browser_snapshot()             ← страница содержит контент? (не пустая, не 404, не заглушка)
3. browser_console()              ← нет JS-ошибок? нет 404 на ресурсы?
4. browser_vision()               ← скриншот: всё ли рендерится?
```

Если хоть один пункт FAIL — ссылка НЕ отправляется. Исправить, проверить снова, только потом давать.

**Последствия нарушения:** пользователь видит битую/пустую страницу → потеря доверия → «ты не доделал работу, ты тратишь наше время».

## 🚨 Apache на порту 8094: файлы — на ХОСТЕ, а не в контейнере

Порт 8094 обслуживается **Apache на хосте** (Timeweb), а не внутри контейнера. Apache берёт файлы из `/opt/data/builder/` на **хосте**. Hermes контейнер тоже видит `/opt/data/builder/`, но это ДРУГОЙ каталог (контейнерная файловая система).

**Протокол доставки файлов на порт 8094:**

```bash
# 1. Файлы пишутся в /opt/data/builder/ ВНУТРИ контейнера
# 2. Они НЕ видны Apache на хосте — нужно скопировать через SCP
scp -i /opt/data/home/.ssh/id_ed25519 \
    -o StrictHostKeyChecking=no \
    /opt/data/builder/your_file.html \
    root@91.132.57.16:/opt/data/builder/

# 3. Apache на хосте работает от www-data — нужно поправить права
ssh -i /opt/data/home/.ssh/id_ed25519 root@91.132.57.16 \
    "chown www-data:www-data /opt/data/builder/your_file.html && chmod 644 /opt/data/builder/your_file.html"

# 4. Проверить что файл отдаётся
curl -s -o /dev/null -w "%{http_code}" http://91.132.57.16:8094/your_file.html
# → 200
```

**Симптомы проблем:**
| Симптом | Причина | Фикс |
|---------|---------|------|
| `curl` возвращает 404 | Файл не скопирован на хост | Выполнить SCP |
| `curl` возвращает 403 | Файл на хосте, но Apache не может его прочитать (root:root 600) | `chown www-data:www-data` + `chmod 644` |
| `curl` возвращает 200, но контент — "AI Page Builder" | Apache intercepts запрос PHP-роутером | См. раздел про PHP/CMS override выше |
| Файл виден на диске внутри контейнера, но не на порту | Файл не на хосте | Файлы в `/opt/data/builder/` внутри контейнера и на хосте — РАЗНЫЕ |

**Если SCP не работает** (Connection reset): используй base64 pipe:
```bash
base64 /opt/data/builder/your_file.html | \
  ssh -i /opt/data/home/.ssh/id_ed25519 root@91.132.57.16 \
  "base64 -d > /opt/data/builder/your_file.html && chown www-data:www-data /opt/data/builder/your_file.html && chmod 644 /opt/data/builder/your_file.html"
```

## 🚨 КРИТИЧЕСКОЕ: ПУСТЫЕ СТРОКИ В Caddyfile — НЕ УДАЛЯТЬ

**Caddyfile использует пустые строки как разделители между блоками сайтов.** Если удалить пустые строки (например через `grep -v '^$'` или любое другое сжатие), следующий блок будет интерпретирован как директива предыдущего, а не как новый сайт.

**Симптом ошибки:** `unrecognized directive: sitename.91.132.57.16.nip.io` или `ambiguous site definition`

**Что НЕЛЬЗЯ делать с Caddyfile:**
```bash
# ❌ НИКОГДА — удалит разделители между блоками
grep -v '^$' /etc/caddy/Caddyfile  # СЛОМАЕТ конфиг

# ❌ НИКОГДА — sed с флагом /d без проверки
sed -i '/marketplace/,/^}/d' /etc/caddy/Caddyfile  # Удалит всё между первым совпадением и первой }

# ❌ НИКОГДА — удаление пустых строк
tr -s '\n' < /etc/caddy/Caddyfile  # СЛОМАЕТ конфиг
```

**Что МОЖНО делать:**
```bash
# ✅ Таргетное удаление конкретной строки с директивой
sed -i '/unwanted-directive/d' /etc/caddy/Caddyfile

# ✅ Или удаление конкретной строки по номеру
sed -i '14d' /etc/caddy/Caddyfile

# ✅ Всегда проверять после редактирования:
caddy validate --config /etc/caddy/Caddyfile
```

**Добавление нового блока в конец файла (безопасный способ):**
```bash
cat >> /etc/caddy/Caddyfile << 'EOF'

mysite.91.132.57.16.nip.io {
    reverse_proxy 172.17.0.3:8097
}
EOF
```
Обратите внимание: пустая строка перед `mysite...` — это разделитель, она обязательна.

## 🚨 ОПАСНОСТЬ: `sed -i '/pattern1/,/pattern2/d'` с overlapping паттернами

Когда используешь `sed -i '/START/,/END/d'` для удаления блоков между двумя паттернами, sed удаляет ВСЁ от первого вхождения START до первого вхождения END. Если в файле есть ДВЕ секции, начинающиеся с одной строки (например, два одинаковых комментария `# Marketplace Dashboard`), sed удалит от ПЕРВОЙ такой строки до ПЕРВОЙ закрывающей `}` после неё. Это может уничтожить соседние блоки.

**Симптом:** после `sed -i '/pattern1/,/^}/d'` в файле остаются неполные блоки без закрывающих `}`. Caddy validate может пройти (если файл всё ещё валиден), но блок может быть удалён.

**Правило:** не используй `sed -i '/START/,/END/d'` для удаления блоков в Caddyfile, если START может совпасть с другими строками. Лучше:
1. Удалить конкретные строки по номеру: `sed -i '100d' /etc/caddy/Caddyfile`
2. Или использовать Python для точного удаления: прочитать файл, найти точные границы блоков, перезаписать

**Также опасно:** `sed -i '/marketplace.91/d' /etc/caddy/Caddyfile` — удалит ВСЕ строки с этим паттерном. Если их несколько, удалит все.

## Диагностика: `cat -A` для проверки непечатных символов

Когда Caddyfile не парсится, но выглядит правильным, используй `cat -A` для проверки:

```bash
# Покажет скрытые символы: $ = конец строки, TAB = ^I
cat -A /etc/caddy/Caddyfile | tail -10
```

Полезно когда:
- `echo` команды не дописали содержимое (пустые строки показываются как `$`)
- Файл повреждён спецсимволами
- Надо проверить что блок действительно дописан в конец файла

## Диагностика: `journalctl` для реальных ошибок Caddy

Когда `caddy validate --config` проходит, но `systemctl restart caddy` падает — смотри `journalctl`:

```bash
journalctl -xeu caddy.service --no-pager | grep -i error
# Или
journalctl -xeu caddy.service --no-pager | grep -A 5 "Error:"
```

Типичные ошибки, которые видны только в journalctl:
- `ambiguous site definition: sitename.nip.io` — дубликат блока
- `unrecognized directive: sitename.nip.io` — нет пустой строки-разделителя
- `DNS identifier is invalid [listen]` — блок пытается получить сертификат для неверного домена

## Добавление блоков в Caddyfile: безопасный способ

Проблема с pexpect heredoc: `cat >> file << EOF` через pexpect часто приводит к таймауту, потому что pexpect не может правильно обработать многострочный ввод.

**✅ Надёжный способ — Python на хосте:**

```python
# Внутри pexpect сессии:
child.sendline("python3 << 'PYEOF'")
child.expect('> ', timeout=3)
child.sendline("with open('/etc/caddy/Caddyfile','a') as f:")
child.expect('> ', timeout=3)
child.sendline("    f.write('\\n\\n')")
child.expect('> ', timeout=3)
child.sendline("    f.write('# Marketplace Analytics Dashboard\\n')")
child.expect('> ', timeout=3)
child.sendline("    f.write('http://marketplace.91.132.57.16.nip.io {\\n')")
child.expect('> ', timeout=3)
child.sendline("    f.write('    reverse_proxy 172.17.0.3:8097\\n')")
child.expect('> ', timeout=3)
child.sendline("    f.write('}\\n')")
child.expect('> ', timeout=3)
child.sendline('PYEOF')
child.expect('[#$] ', timeout=5)
```

**ИЛИ — написать Python скрипт на хосте и выполнить:**

```python
# Основной pexpect скрипт:
child.sendline("cat > /tmp/make_caddy.py << 'MAKEPY'")
child.expect('> ', timeout=3)
child.sendline("content = open('/etc/caddy/Caddyfile','r').read()")
child.expect('> ', timeout=3)
child.sendline("content += chr(10) + chr(10)")
child.expect('> ', timeout=3)
child.sendline("content += '# New block\\n'")
child.expect('> ', timeout=3)
child.sendline("content += 'http://domain.nip.io {\\n'")
child.expect('> ', timeout=3)
child.sendline("content += '    reverse_proxy 172.17.0.3:PORT\\n'")
child.expect('> ', timeout=3)
child.sendline("content += '}' + chr(10)")
child.expect('> ', timeout=3)
child.sendline("open('/etc/caddy/Caddyfile','w').write(content)")
child.expect('> ', timeout=3)
child.sendline('MAKEPY')
child.expect('[#$] ', timeout=5)
child.sendline('python3 /tmp/make_caddy.py')
```

**ВАЖНО:** Пиши escape-последовательности как `\\n` (двойной бэкслеш для Python, который будет передан на хост). В Python на хосте они станут `\n` (одинарный).

## 🚨 КРИТИЧЕСКОЕ: reload vs restart

`systemctl reload caddy` — **безопасный**, применяет новый конфиг без остановки сервера. НО если конфиг битый, reload тихо падает, старый конфиг остаётся работать. `systemctl status caddy.service` покажет `active (running)` но с ошибкой в `ExecReload`.

`systemctl restart caddy` — **жёсткий**, полностью перезапускает сервер. Если конфиг битый, сервер не запустится вообще.

**Workflow при проблемах:**
```bash
# 1. Сначала validate
caddy validate --config /etc/caddy/Caddyfile

# 2. Если validate прошёл, но reload не работает — нужен restart
systemctl restart caddy

# 3. Проверить что Caddy запустился
systemctl status caddy.service
systemctl is-active caddy  # должно быть "active"
```

Если `validate` прошёл, а `restart` упал — значит файл конфига на диске ИЗМЕНИЛСЯ между validate и restart. Типичные причины:

1. **Дубликаты блоков** — несколько одинаковых site blocks. Симптом: `ambiguous site definition: sitename.91.132.57.16.nip.io`. Решение: удалить дубликаты (sed или перезаписать файл целиком).
2. **Конкурентный процесс** — другой скрипт/поток дописывает/изменяет Caddyfile параллельно.
3. **Повреждение от sed** — `sed -i '/pattern1/,/pattern2/d'` удалил больше чем нужно (например, удалил блок который начинался с той же строки, что и удаляемый).
4. **`grep -v '^$'` удалил пустые строки** — без пустых строк между блоками Caddyfile не парсится.

Проверить: `journalctl -xeu caddy.service | grep Error`

## Добавление Reverse Proxy (а не только file_server)

Помимо раздачи статики (`file_server`), Caddy может проксировать на внутренние сервисы. Это нужно когда внутри контейнера работает Python/FastAPI сервер.

**Паттерн для reverse_proxy:**
```
marketplace.91.132.57.16.nip.io {
    reverse_proxy 172.17.0.3:8097
}
```

Без `tls internal` и без `http://` префикса — Caddy будет пытаться получить Let's Encrypt сертификат для этого домена. Для nip.io это НЕ сработает (невозможно получить сертификат на *.nip.io). 

**Два варианта для nip.io:**
1. `http://sitename.91.132.57.16.nip.io { ... }` — HTTP только, без TLS. Просто, но не шифровано.
2. `sitename.91.132.57.16.nip.io { tls internal; ... }` — HTTPS с самоподписанным сертификатом. Браузер будет ругаться.

**Глобальная опция `auto_https disable_redirects`:**
В нашем Caddyfile есть эта опция. Она:
- Отключает авторедирект HTTP→HTTPS для всех сайтов
- НО **не отключает** попытки получить Let's Encrypt сертификат для доменов без `http://` префикса
- Если ты добавляешь блок как `sitename.91.132.57.16.nip.io { ... }` (без `http://` префикса, без `tls internal`) — Caddy попытается получить сертификат у Let's Encrypt, что на nip.io НЕ сработает (`DNS identifier is invalid`), и запросы к домену будут падать

**Правило:**
- Для nip.io доменов: всегда используй `http://` префикс → `http://sitename.91.132.57.16.nip.io { ... }`
- Для собственных доменов с Let's Encrypt: просто домен → `example.com { ... }` — Caddy сам получит сертификат
- Для internal-сервисов без домена: порт → `http://:PORT { ... }`

## SSH из контейнера на хост (pexpect)

Внутри контейнера Hermes нет прямого `ssh` клиента, который можно вызывать из shell. Для SSH на хост используй pexpect через `/opt/hermes/.venv/bin/python3`.

**Добавление строк в Caddyfile через pexpect (безопасно, построчно):**
```python
import pexpect
child = pexpect.spawn('ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1', timeout=15)
child.expect('[#$] ', timeout=15)

# Добавить каждую строку отдельно
child.sendline('echo "# comment" >> /etc/caddy/Caddyfile')
child.expect('[#$] ', timeout=3)
child.sendline('echo "sitename.nip.io {" >> /etc/caddy/Caddyfile')
child.expect('[#$] ', timeout=3)
# ... и т.д.
```

**Почему не heredoc:** `cat >> file << EOF` внутри pexpect приводит к таймауту — pexpect не может правильно обработать многострочный ввод.

**Проверка результата:**
```python
child.sendline('caddy validate --config /etc/caddy/Caddyfile 2>&1')
child.expect('[#$] ', timeout=10)
out = child.before.decode()
if 'Error' not in out:
    child.sendline('systemctl reload caddy 2>&1')
    child.expect('[#$] ', timeout=5)
```

## Editing Existing Sites (SSH Workflow)

When an existing deployed site needs CSS/HTML fixes, use the SSH-to-host workflow:

### Read the file
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 -F /opt/data/home/.ssh/config root@172.17.0.1 "cat -n /var/www/<sitename>/index.html"
```

### Edit via sed inline
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 -F /opt/data/home/.ssh/config root@172.17.0.1 "sed -i 's/OLD_TEXT/NEW_TEXT/' /var/www/<sitename>/index.html"
```

### Or copy a Python script to the host and run it
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 -F /opt/data/home/.ssh/config root@172.17.0.1 "cat > /tmp/fix.py << 'PYEOF'
# Python code here
PYEOF
python3 /tmp/fix.py"
```

### ⚠️ Always verify after edit
```bash
# 1. Check the file is still valid (no corruption from sed)
ssh -i /opt/data/home/.ssh/id_ed25519 -F /opt/data/home/.ssh/config root@172.17.0.1 "head -5 /var/www/<sitename>/index.html"

# 2. Check HTTP response
curl -sI http://91.132.57.16:<PORT>/

# 3. Browser check (mandatory)
browser_navigate(url)
browser_console()
```

### Common editing scenarios
- **Adding CSS rules** — insert after the `<style>` tag using sed or Python
- **Fixing broken CSS** — replace specific selectors using Python `str.replace()`
- **Updating image URLs** — replace src attributes in HTML
- **Changing meta tags** — edit <head> content

## 🚨 Аварийный деплой: Python http.server (когда Caddy не работает)

Если Caddy не может стартовать (порт 80/443 занят, systemd упал, конфиг битый), статику можно развернуть через встроенный Python HTTP сервер на любом свободном порту. **Не требует Caddyfile, reload, прав на файлы.**

### На хосте

```bash
# SSH на хост, затем:
cd /var/www/your-project
python3 -m http.server 8093 &

# Проверка
curl -s -o /dev/null -w "%{http_code}" http://localhost:8093/
# → 200

# Убедиться что слушает 0.0.0.0 (доступен извне)
ss -tlnp | grep 8093
```

### Из контейнера через SSH

```bash
export SSH_ASKPASS=/tmp/askpass.sh
export SSH_ASKPASS_REQUIRE=force
export DISPLAY=dummy:0

# Запустить в фоне (команда не возвращает управление — держит порт)
setsid ssh -o ... root@HOST 'cd /var/www/project && python3 -m http.server PORT &'

# Или запустить и проверить в одном SSH сеансе:
setsid ssh -o ... root@HOST '
cd /var/www/project
python3 -m http.server 8093 &
sleep 1
ss -tlnp | grep 8093
curl -s -o /dev/null -w "%{http_code}" http://localhost:8093/
'
```

### Особенности

| Аспект | Python http.server | Caddy |
|--------|-------------------|-------|
| Время запуска | 1 секунда | 5-10 сек + reload |
| Конфигурация | Не нужна | Caddyfile + fmt + reload |
| HTTPS | ❌ | ✅ (Let's Encrypt) |
| Переживёт reboot | ❌ | ✅ (systemd) |
| Multi-site | ❌ (один порт = один проект) | ✅ |
| Производительность | Single-threaded | Промышленный |
| Для чего годится | Временная демка, предпросмотр | Production |

### Когда использовать

- Caddy не стартует (`systemctl status caddy` показывает `failed`)
- Порт 80/443 занят (nginx, другой процесс)
- Нужна ссылка за 1 минуту для предпросмотра
- Временная демка, которую не жалко потерять при ребуте

### Pitfall: процесс умирает при закрытии SSH

Python http.server, запущенный через SSH, умирает когда SSH сессия закрывается. Чтобы жил дольше:

```bash
# Через nohup
nohup python3 -m http.server 8093 > /dev/null 2>&1 &

# Через screen (устойчивее)
screen -dmS grapesjs python3 -m http.server 8093

# Или как systemd-сервис (для постоянной работы):
cat > /etc/systemd/system/static-8093.service << 'EOF'
[Unit]
Description=Static HTTP Server :8093
[Service]
ExecStart=/usr/bin/python3 -m http.server 8093
WorkingDirectory=/var/www/project
Restart=always
User=www-data
[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload && systemctl enable --now static-8093
```

## Steps

### 1. Find Existing Content
Search common locations:
- Container filesystem: `find /opt/data -name "*.html" -type f 2>/dev/null`
- Host filesystem (via SSH): `find /var/www -name "*.html" -type f 2>/dev/null`
- The content may already live at `/var/www/<sitename>/` on the host

### 2. Check Host Caddy Configuration
Before adding anything new:
```
ssh root@172.17.0.1 "cat /etc/caddy/Caddyfile"
```
Look for existing directives that already serve the content. Common patterns:
```
http://:PORT {
    root * /var/www/DIRNAME
    file_server
}

sitename.91.132.57.16.nip.io {
    tls internal
    root * /var/www/sitename
    file_server
}

sitename.domain.ru {
    root * /var/www/sitename
    file_server
}
```
If the content is already served, just give the user the existing URL.

### 3. Add or Create Caddy Directive
**If content is on the host** (most common case), add to Caddyfile.

Two patterns for making it accessible:

**Pattern A: Port-based (non-standard port)**
```
http://:8086 {
    root * /var/www/sitename
    file_server
}
```
URL: `http://91.132.57.16:8086/` — works but some ISPs block non-standard ports.

**Pattern B: nip.io subdomain on port 80 (preferred for preview)**
```
http://sitename.91.132.57.16.nip.io {
    root * /var/www/sitename
    file_server
}
```
URL: `http://sitename.91.132.57.16.nip.io/` — port 80 always works. HTTP-only avoids TLS issues (no self-signed cert warnings, no Let's Encrypt failures). Use this for development/preview/demo. Note the `http://` prefix — without it Caddy tries HTTPS and fails on nip.io domains.

**If content is only inside the container**, copy it to the host. Two approaches:

**Option A — ssh pipe (simpler, avoids permission issues):**
```bash
cat /opt/data/path/to/index.html | ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
  "mkdir -p /var/www/sitename && cat > /var/www/sitename/index.html"
```
✅ Permissions inherited from mkdir (644/755). No chmod needed.
⚠️ Overwrites file — use for initial copy.

**Option B — scp + chmod (traditional):**
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "mkdir -p /var/www/sitename"
scp -i /opt/data/home/.ssh/id_ed25519 /opt/data/path/to/index.html root@172.17.0.1:/var/www/sitename/index.html
```
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "mkdir -p /var/www/sitename"
scp -i /opt/data/home/.ssh/id_ed25519 /opt/data/path/to/index.html root@172.17.0.1:/var/www/sitename/index.html

# ⚠️ Fix permissions — Caddy runs as non-root user, files copied via scp as root
# will be -rw------- (600) which Caddy can't read. Always chmod after copy:
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "chmod -R 644 /var/www/sitename/*"
```
Then add the Caddyfile directive.

### 4. Reload Caddy
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "caddy reload --config /etc/caddy/Caddyfile"
```

**Note:** `caddy validate` or `caddy reload` may warn about unformatted Caddyfile. Run `caddy fmt --overwrite` on the host to fix:
```bash
ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 "caddy fmt --overwrite /etc/caddy/Caddyfile && caddy reload --config /etc/caddy/Caddyfile"
```
This is cosmetic only — the config works either way. But fmt keeps the file clean for manual edits.

### 5. Verify Accessibility (2-angle test)
```
# Angle 1: from container → host (through Docker NAT)
curl -sI http://172.17.0.1:PORT/file.html

# Angle 2: from external browser (sandbox)
browser_navigate(url="http://91.132.57.16:PORT/file.html")
```

⚠️ **Pitfall: PHP/CMS override — ALL file types intercepted.** On ports 8093 and 8094, the Apache PHP server intercepts **ALL** HTTP requests (`.html`, `.md`, `.json`, any path) through its URL routing (index.php FallbackResource / RewriteRule). Even if you copy a file to `/opt/data/builder/your-file.md`, requesting `http://:8094/your-file.md` returns the CMS page content (e.g. "AI Page Builder v2") instead of your file.

**Symptoms of PHP intercept:**
- `curl -sI http://:8094/file.md` returns `200 OK` with `X-Powered-By: PHP/8.x` header
- `curl -s http://:8094/file.md` contains CMS template HTML, NOT your file content
- The file physically exists on disk but is never served

**Non-solutions (won't work):**
- Renaming `.md` to `.html` — PHP routing still intercepts
- Creating subdirectories — routing is global
- Adding `.htaccess` — needs root access to container

**Solutions:**
1. **MEDIA delivery** (fastest, always works) — include `MEDIA:/opt/data/builder/file.md` in your response. Telegram delivers it as a downloadable attachment.
2. **Separate static server** — use a dedicated HTTP server on an unmapped port (see "Аварийный деплой" section below) via SSH to host.
3. **Pass content inline** — for small documents, read the file and paste its contents directly in the conversation.
4. **Disable PHP routing** — if you have root access to the container, modify Apache config to serve static files via `<FilesMatch \.md$>` or remove the FallbackResource directive. But this is fragile and affects other projects on the same container.

## Debugging "Link Doesn't Work"

When a user reports a link doesn't load:

1. **Verify from inside the container** — `curl -sI http://91.132.57.16:PORT/`
   - If 200 OK → the host is serving it correctly. Issue is external.
2. **Check the host directly** — SSH and curl localhost on the port
3. **Check firewalls** — `nft list ruleset` for blocking rules
4. **Check Docker port mappings** — `docker ps --format 'table {{.Names}}\t{{.Ports}}'` — if container has no port mappings, internal services are invisible
5. **Check Caddy logs** — `journalctl -u caddy --no-pager -n 50 | grep -i 'error\|ERR'`
6. **External verification** — use sandbox browser to test from outside the server
7. **Take a screenshot** — `browser_vision()` to show the user it works

### Common Failures

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| curl from container → host: 200 OK, but user says broken | Browser/network/ISP blocking non-standard port | Use port 80 with nip.io subdomain instead, or send MEDIA file |
| Port already in use | Caddy on host already using it | Use a different port or check Caddyfile for existing directives |
| TLS errors | Caddy tries Let's Encrypt with `your-email@example.com` (forbidden domain) | Use `tls internal` for nip.io subdomains, or fix email to a real one |
| Connection refused from host | Caddy not reloaded, or port not configured | Check `ss -tlnp \| grep PORT` and Caddyfile |
| Empty page (Content-Length: 0) | Proxy target down, or wrong root directory | Check `root * /var/www/DIRNAME` matches actual files |

## Pitfalls

- **Docker container has NO port mappings by default** — starting a web server inside the container on any port is INVISIBLE from outside without additional setup. **HOWEVER**, there are two reliable workarounds:
  1. **SSH to host + Docker proxy container** (recommended): stop any container occupying the target port, then start a minimal socat/nginx container with `-p HOST_PORT:80` that proxies to our container's internal IP (e.g., `172.17.0.3:8093`). See `ssh-from-container` skill for the full procedure.
  2. **SSH to host + Python http.server** on the host directly (simpler but less robust). See "Аварийный деплой" section below.
- **Always verify from OUTSIDE** (through the host's public IP), not just from localhost inside the container. `curl http://localhost:PORT` inside the container can succeed even when the port is not accessible from the internet.
- **Caddy TLS with fake email** — `email your-email@example.com` causes Let's Encrypt "forbidden domain" errors. All TLS operations fail. Use `tls internal` for internal/nip.io domains, or fix the email.
- **nftables DNAT can intercept ports** — Docker Swarm may have installed DNAT rules that hijack traffic on certain ports. Check `nft list ruleset` before assuming a port behaves normally.
- **HTTP-only on non-standard ports** — browsers may warn or block HTTP on ports other than 80. Use direct `http://IP:PORT/` links. Avoid subdomains with `tls internal` (self-signed certs trigger warnings).
- **curl inside container hits host, not container** — `curl http://91.132.57.16:PORT/` from inside the container goes through Docker NAT to the HOST's port. It tests the host, not any service running inside the container.
- **No browser screenshots** — if the browser sandbox can load the site, it's accessible from the open internet. If the user still can't open it, the issue is on their end (ISP, VPN, browser settings).
- **File permissions after scp to host** — files copied from container via `scp` as root get `-rw-------` (600) permissions. Caddy runs as a non-root user and will return 404 even though the file exists. Always run `chmod -R 644 /var/www/sitename/*` on the host after copying.
- **HTTP-only nip.io needs `http://` prefix** — without it Caddy auto-redirects to HTTPS, which fails on nip.io domains (Let's Encrypt can't issue certs for wildcard nip.io). Always write `http://sitename.91.132.57.16.nip.io { ... }` with the explicit scheme.
- **browser_vision may be unavailable** — the auxiliary vision model (Gemini/Ollama) can fail due to missing API keys, quota exhaustion, or model 404s. When `browser_vision` fails but `browser_navigate` succeeds, share the screenshot file directly via `MEDIA:<screenshot_path>` — the user can still see it in Telegram.

## References

See `references/sablino-site-2026-06-24.md` for a worked example of finding and verifying a static site served on port 8086.
