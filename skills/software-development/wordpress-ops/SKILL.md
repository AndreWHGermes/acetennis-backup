---
name: wordpress-ops
description: "Safely edit WordPress content, deploy CSS/JS, manage Gutenberg blocks, and avoid common pitfalls (full-post overwrite, docker cp permission breaks, Swiper CSS conflicts)."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
---

# WordPress Ops — Content Editing, Deployment & Block Management

## ⚡ Оптимальный протокол для программиста (subagent)

### Что доступно на wp-demo (проверено 28.06.2026):

| Инструмент | Статус | Способ вызова |
|---|---|---|
| **WP-CLI** | ✅ **Установлен** в контейнере wp-demo (с версии 2.0+) | `docker exec wp-demo wp <command> --allow-root` |
| **PHP** | ✅ Работает | `docker exec wp-demo php -r "..."` или pipe через SSH: `cat script.php \| ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 "docker exec -i wp-demo php"` |
| **MySQL CLI** | ❌ Нет | Использовать PHP + `$wpdb` |
| **Админка (браузер)** | ❌ Нестабильно | Headless Chromium виснет на Gutenberg. НЕ ИСПОЛЬЗОВАТЬ |
| **REST API** | ❌ Медленно | Требует авторизацию + cookies — лишние шаги |

### 📊 Проверенные лимиты (тест 28.06.2026):

| Метод | Лимит | Статус |
|---|---|---|
| **WP-CLI** (`wp --allow-root`) | без лимита | ✅ Работает |
| **PHP inline base64** | **~130KB base64** (~97KB скрипт) | ✅ Проверено (100KB работает, 135KB падает) |
| **PHP двухшаговый** (base64→хост→контейнер) | без лимита | ✅ Проверено |
| **PHP pipe с wp-load.php** (create_page) | без лимита | ✅ Проверено (170KB+ Gutenberg контент) |
| **Шаблон PHP** (`templates/create-gutenberg-page.php`) | без лимита | ✅ Готовый скрипт для pipe |
| **Бэкап → Modify → Restore** | полный цикл | ✅ Проверено (MD5 сошёлся) |

**🚨 Питфолл: `$(cat)` расширяется на внешнем SSH-хосте, не в Docker-контейнере**

При вызове `ssh host 'docker exec ... --post_content="$(cat /tmp/file)"'`, `$(cat /tmp/file)` интерпретируется bash на SSH-хосте, а не внутри Docker. Если файл есть на хосте, но НЕ внутри контейнера — `cat` вернёт пустую строку, и пост будет создан без контента.

**Правильный паттерн — pipe через stdin с `$(cat)` внутри docker exec:**

```bash
# Файл на локальной машине → pipe через SSH → Docker stdin → WP-CLI читает из $(cat)
cat /tmp/page-content.txt | ssh host 'docker exec -i wp-demo wp post create \
  --post_type=page \
  --post_title="Название" \
  --post_status=publish \
  --post_content="$(cat)" \
  --allow-root'
```

Разница: `$(cat)` без аргумента читает из stdin, который приходит из pipe через SSH от локального файла. Файл не нужно копировать на хост или в контейнер.

`docker exec wp-demo wp post create --post_content="$(cat file)"` **ненадёжен** для Gutenberg-контента из-за специальных символов:
- `<!--` / `-->` интерпретируются как shell-комментарии
- `&quot;` и кавычки ломают экранирование
- `$` интерпретируется как переменная

**Лучший способ — PHP-скрипт, загружающий wp-load.php:**

```php
<?php
require_once '/var/www/html/wp-load.php';
$content = file_get_contents('/tmp/page_content.html');
$post_id = wp_insert_post(array(
    'post_title'   => 'Тестовая страница',
    'post_content' => $content,
    'post_status'  => 'publish',
    'post_type'    => 'page',
));
echo "Page created: ID $post_id\n";
```

**Воркфлоу (3 шага):**
```bash
# 1. Скопировать файл контента в контейнер
scp local.html host:/tmp/ && ssh host "docker cp /tmp/local.html wp-demo:/tmp/page_content.html"

# 2. Написать PHP-скрипт и запустить pipe
cat create_page.php | ssh host "docker exec -i wp-demo php"

# 3. Проверить
ssh host "docker exec wp-demo wp post get <ID> --field=post_content | wc -c"
```

**Подтверждено (29.06.2026):** 170KB контент с Cover, Columns, gblocks/card, SVG, Gallery, Accordion — создан успешно.

### 🧹 Clean WordPress Reinstall (from scratch)

When the user wants to nuke and pave the wp-demo site (drop all data, reinstall clean, deploy their theme + plugins):

### Step 1 — Drop all tables via PHP (no mysql CLI needed)

`wp db reset` fails when `mysql` binary is missing from the container. Use `wpdb` via PHP:

```php
<?php
require_once '/var/www/html/wp-load.php';
global $wpdb;
$wpdb->query('SET FOREIGN_KEY_CHECKS = 0');
$tables = $wpdb->get_col('SHOW TABLES');
foreach ($tables as $t) {
    $wpdb->query("DROP TABLE IF EXISTS `$t`");
}
$wpdb->query('SET FOREIGN_KEY_CHECKS = 1');
```

Pipe it into the container:
```bash
cat drop_tables.php | ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_ed25519 root@172.17.0.1 'docker exec -i wp-demo php'
```

### Step 2 — Install WordPress fresh

```bash
docker exec wp-demo wp core install --url=http://91.132.57.16:8095 \
  --title="..." --admin_user=admin --admin_password=admin \
  --admin_email=admin@example.com --allow-root
```

### Step 3 — Deploy theme + plugins from user's archives

Deliver tarballs to the container:
```bash
# Copy to the host Docker host
scp -i ~/.ssh/id_ed25519 /tmp/theme.tar.gz root@172.17.0.1:/tmp/
# Then docker cp into the container
ssh host 'docker cp /tmp/theme.tar.gz wp-demo:/tmp/'
# Extract inside container
docker exec wp-demo tar xzf /tmp/theme.tar.gz -C /var/www/html/wp-content/themes/
```

Always fix permissions after `docker cp`:
```bash
docker exec wp-demo chown -R www-data:www-data /var/www/html/wp-content/themes/gblocks/
docker exec wp-demo find /var/www/html/wp-content/themes/gblocks -type f -exec chmod 644 {} \;
docker exec wp-demo find /var/www/html/wp-content/themes/gblocks -type d -exec chmod 755 {} \;
```

### Step 4 — Activate everything and clean defaults

```bash
wp theme activate gblocks --allow-root
wp plugin activate gblocks-block-modes --allow-root
wp plugin activate acetennis-internal-links --allow-root
wp post delete 1 --force --allow-root  # Hello World
wp post delete 2 --force --allow-root  # Sample Page
wp rewrite structure '/%postname%/' --allow-root
wp rewrite flush --allow-root
```

### 🚨 Pitfall: wp db reset fails without mysql binary

If `wp db reset` returns `Error: Failed to get current SQL modes. Reason: /usr/bin/env: 'mysql': No such file or directory` — the mysql client is missing. Use the PHP+wpdb approach above.

## 🏆 Оптимальный путь (3 шага, ~4 tool calls):

**Шаг 1 — SSH на хост (ключ `~/.ssh/id_ed25519`):**
```bash
# Проверка соединения
ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_ed25519 root@91.132.57.16 "echo OK"
```

**⚠️ Hermes блокирует `setsid`.** Команды с `setsid ssh ...` триггерят защиту фоновых процессов и падают. Используй обычный `ssh -i ~/.ssh/id_ed25519`.

**Шаг 2 — Получить данные через PHP (wp-cli не установлен):**
```bash
# Чтение контента страницы
ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  'docker exec wp-demo php -r "require \"/var/www/html/wp-load.php\"; echo get_post(5)->post_content;"'
```

**Шаг 3 — Редактирование через PHP (pipe напрямую):**

**Метод A (рекомендуемый — pipe напрямую):**
```bash
# Простейший pipe — PHP-файл через SSH в Docker
cat /path/to/script.php | setsid ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 -o PreferredAuthentications=password root@91.132.57.16 'docker exec -i wp-demo php'
```

**Метод B — inline base64 (для скриптов <130KB):**
```bash
B64=$(cat script.php | base64 -w0)
setsid ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 -o PreferredAuthentications=password root@91.132.57.16 \
  "echo '${B64}' | base64 -d | docker exec -i wp-demo php"
```

**Метод C — двухшаговый (скрипты >130KB):**
```bash
base64 -w0 script.php > /tmp/script.b64
setsid ssh ... root@91.132.57.16 'cat > /tmp/script.php.b64' < /tmp/script.b64
setsid ssh ... root@91.132.57.16 \
  'base64 -d /tmp/script.php.b64 | docker exec -i wp-demo php'
```

### Что НЕ ДЕЛАТЬ — типичные ошибки программиста (занявшие 50 tool calls):

| ❌ Ошибка | ✅ Правильно |
|---|---|
| Логиниться в админку через браузер | Использовать WP-CLI |
| Получать токены/куки для REST API | `docker exec wp-demo wp --allow-root ...` |
| Искать данные БД вручную через SSH | `docker exec wp-demo wp --allow-root db query "..."` |
| Проходить по страницам админки | Работать через WP-CLI (`wp post list`, `wp menu ...`, `wp post get ... --field=post_content`) |
| Редактировать файлы темы через Theme Editor (браузер) | SSH + `docker exec` + `cat` pipe — см. ниже |

### Шпаргалка (WP-CLI, проверено на wp-demo):

```bash
# Список страниц
docker exec wp-demo wp post list --post_type=page --fields=ID,post_title,post_status --orderby=post_title --order=asc --allow-root

# Меню — список
docker exec wp-demo wp menu list --allow-root --format=json

# Меню — добавить все опубликованные страницы
for ID in $(wp post list --post_type=page --post_status=publish --format=ids --allow-root); do
    wp menu item add-post <MENU_ID> $ID --allow-root
done

# Меню — привязать к расположению
docker exec wp-demo wp menu location assign <MENU_ID> menu-1 --allow-root

# Меню — очистить все пункты
for MID in $(wp menu item list <MENU_ID> --allow-root --format=ids); do
    wp menu item delete $MID --allow-root
done

# Получить контент страницы
docker exec wp-demo wp post get <ID> --field=post_content --allow-root

# Обновить контент из файла
docker exec wp-demo wp post update <ID> --post_content="$(cat /tmp/content.html)" --allow-root

# Список revisions
docker exec wp-demo wp post list --post_type=revision --post_parent=<ID> --format=table --fields=ID,post_date --allow-root

# SQL запрос
docker exec wp-demo wp db query "SELECT ID, post_title FROM wp_posts WHERE post_type='page'" --allow-root

# Список плагинов
docker exec wp-demo wp plugin list --allow-root
```

**Примечание:** замени `...` на `-o StrictHostKeyChecking=no -i ~/.ssh/id_ed25519 root@91.132.57.16`

### Лимиты:
- **tool calls per task**: 50 (дефолт). Большие скрипты укладываются в **3-5 вызовов**.
- **PHP inline base64**: **~130KB** (~97KB исходного PHP-файла). Больше — двухшаговый метод.
- **PHP двухшаговый** (>130KB): скопировать base64 на хост (`setsid ssh ... 'cat > /tmp/f.php.b64' < /tmp/f.b64`), потом декодировать в контейнер (`base64 -d /tmp/f.php.b64 | docker exec -i wp-demo php`).

### ⚠️ Как не упереться в лимит 50 tool calls — главная ошибка программистов

Типичная ситуация: программист тратит 40+ вызовов на:
- Подключение к SSH (нормально, 1 вызов)
- Получение данных БД вручную (вместо WP-CLI)
- Навигацию по админке WordPress (вместо PHP str_replace)
- REST API запросы (вместо прямого PHP)
- Попытки залогиниться в браузер (бесполезно, Gutenberg не работает в headless)

**Как уложиться в 3-5 вызовов:**

| Шаг | Действие | tool calls | Пример |
|---|---|---|---|
| 1 | SSH setup + read content | 1 | `setsid ssh ... 'docker exec wp-demo wp --allow-root post get ID --field=post_content'` |
| 2 | Написать PHP скрипт-патч + выполнить pipe | 1 | `cat /path/to/fix.php \| setsid ssh ... 'docker exec -i wp-demo php'` |
| 3 | Проверить (wp-cli read + browser_console) | 1-2 | `setsid ssh ... 'docker exec wp-demo wp --allow-root post get ID --field=post_content \| wc -c'` |

**Если не хватает tool calls — значит подход неоптимальный.** Смени стратегию: не делай шаги через админку/REST API/браузер, делай всё через WP-CLI + PHP pipe.

## ⚠️ Subagent management — всегда проверять результат

При делегировании задач программистам через `delegate_task`:

1. **Сначала бэкап.** Пользователь требует полных бэкапов (БД + все JS/PHP/CSS файлы, которые будут меняться) ДО передачи задачи программисту. Бэкап БД — через PHP+$wpdb (mysqldump может отсутствовать в контейнере). Бэкап файлов — cp file file.bak.$(date +%Y%m%d_%H%M%S).
2. **Subagent может ошибиться.** Отчёт subagent — это self-report, не факт. Он может сказать "всё работает" когда страница пустая.
3. **Обязательно проверять визуально** после subagent-правок: `browser_navigate` + `browser_vision` скриншот.
4. **Subagent может добавить !important** даже если ты сказал не добавлять. Всегда проверяй результат через `browser_console`.
5. **Двойной бэкап:** перед делегированием убедись что есть бэкап и CSS, и post_content.
6. **Восстановление:** если subagent сломал — `cp frontend.css.bak.* frontend.css` + `wp post update ID --post_content="$(cat backup.html)"`.

## Trigger

Use this skill when editing WordPress page/post content, deploying CSS/JS changes to a WordPress site, troubleshooting Gutenberg block rendering issues, or **recovering from accidental edits that broke the site**.

Also use when:
- **Renaming a WP theme** (gblocks → gbm-template) — see `references/theme-rename-class-migration.md`
- **Migrating GBM block mode classes** (mobile-stack-2 → gbm-grid-2-mob) — see `references/theme-rename-class-migration.md`
- **Deploying themes/plugins via Docker** when container has no `unzip` — see `references/theme-rename-class-migration.md` §3
- **Debugging "Invalid block" / "Восстановить контент" warnings** — see `references/block-validity-test-page.md` for the test page recipe (grid+cards with diverse inner blocks)
- **Сброс пароля через curl** (когда SSH/Docker/wp-cli недоступны) — см. `references/wp-password-reset-via-curl.md`
- **Редактирование файлов темы через Theme Editor (curl)** (когда нет доступа к SSH/Docker) — см. `references/theme-editor-via-curl.md`
- **Full-width блоки не работают** (`align="full"` игнорируется) → добавить `add_theme_support('align-wide')` в functions.php + CSS `.alignfull`/`.alignwide` — см. `references/alignfull-wide-support.md` (редактирование файлов через Theme Editor — см. `references/theme-editor-via-curl.md`)

## 🚨 Rule 15: Disaster Recovery — when a Hermes session broke the site

**Problem:** A previous Hermes (or Claude Code) session edited plugin/theme files and the site no longer renders correctly. Pages return 404, blank, or broken layout.

**Recovery protocol — check .bak files first:**

### Step 1 — Check site status

```bash
# Check HTTP codes for key pages
curl -s -o /dev/null -w "%{http_code}" http://localhost:8095/
curl -s -o /dev/null -w "%{http_code}" http://localhost:8095/?page_id=<ID>

# Check if site has content (vs empty body)
curl -sL http://localhost:8095/ | sed -n '/<body/,/<\/body>/p'
```

### Step 2 — Find recently modified files

```bash
# Files modified in last 4 hours (exclude cache/uploads)
find /var/www/html/wp-content -type f -mmin -240 -not -path "*/cache/*" -not -path "*/uploads/*"

# Check for .bak files — Hermes often creates .bak before editing
find /var/www/html/wp-content -name "*.bak*"
```

### Step 3 — Compare with .bak and restore

```bash
# Check which files actually changed
for f in /var/www/html/wp-content/themes/bm-theme/functions.php \
         /var/www/html/wp-content/plugins/gblocks-block-modes/gblocks-block-modes.php; do
  [ -f "${f}.bak" ] && echo "=== $(basename $f): $(diff $f ${f}.bak | wc -l) lines differ ==="
done

# Restore from .bak
cp /path/to/file.php.bak /path/to/file.php
```

### Step 4 — Fix permissions (docker cp may set root:root)

```bash
chown www-data:www-data /path/to/restored/file.php
chmod 644 /path/to/restored/file.php
```

### Step 5 — Flush rewrite rules

```bash
docker exec wp-demo wp rewrite flush --allow-root
```

### Step 6 — Verify all pages

```bash
for slug in slug1 slug2 slug3; do
  code=$(curl -s -o /dev/null -w "%{http_code}" "http://localhost:8095/$slug/")
  size=$(curl -s "http://localhost:8095/$slug/" | wc -c)
  echo "$slug: HTTP $code, $size bytes"
done
```

### Key finding (29 June 2026)

- `curl -L` from INSIDE the Docker container can return HTTP 000 on some URLs due to internal routing. Use SSH to the host and curl from the host to check actual site health.
- `.bak` files created by Hermes are sometimes root-owned. Always `chown www-data:www-data` after restoring.
- If no .bak exists, check WordPress revisions: `wp post list --post_type=revision --post_parent=<ID>`.
- The page `?p=<ID>` may 404 even though the page exists — use the proper slug URL after flushing rewrite rules.

## 🚨 Rule 0: Disaster Recovery — Audit changes after accidental edits

**Scenario:** User reports 'the site is broken after editing'. Need to discover what changed and restore systematically.

### Audit protocol (6 steps, ~10 tool calls)

**Step 1 — Check if site responds:**
```bash
# From host (from Hermes container: SSH via Docker gateway)
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 'curl -s -o /dev/null -w "%{http_code} %{size_download}" http://localhost:8095/'
# Inside container (if direct Docker access)
docker exec wp-demo curl -s -o /dev/null -w "%{http_code}" http://localhost:8095/
```

**Step 2 — Find recently modified pages:**
```bash
# Pages sorted by modification time (latest first)
ssh host 'docker exec wp-demo wp --allow-root post list --post_type=page --fields=ID,post_title,post_modified --orderby=post_modified --order=desc --format=table'
# Posts too
ssh host 'docker exec wp-demo wp --allow-root post list --post_type=post --fields=ID,post_title,post_modified --orderby=post_modified --order=desc --format=table'
```

**Step 3 — Find recently modified files:**
```bash
# Files changed in last N minutes
ssh host 'docker exec wp-demo find /var/www/html/wp-content -type f -mmin -240 -not -path "*/cache/*" -not -path "*/uploads/*" -ls 2>/dev/null'
```

**Step 4 — Find .bak files (sign of backup-before-edit):**
```bash
# Backup copies = versions BEFORE edits
ssh host 'docker exec wp-demo find /var/www/html/wp-content -name "*.bak*" -o -name "*backup*" 2>/dev/null'
```
`.bak` with `root:root` ownership = file was deployed via `docker cp`. `.bak` with `www-data:www-data` = inline edit inside container.

**Step 5 — Diff current vs .bak:**
```bash
# Count changed lines
docker exec wp-demo bash -c 'diff /path/to/file /path/to/file.bak | wc -l'
# See actual changes
docker exec wp-demo bash -c 'diff /path/to/file /path/to/file.bak | head -50'
```
Key files to check: `functions.php`, `gblocks-block-modes.php`, `frontend.css`, `frontend.js`, `editor.js` — these are what the agent typically modifies during CSS/JS deploys.

**Step 6 — Check plugins and theme are still active:**
```bash
docker exec wp-demo wp --allow-root plugin list --format=table
docker exec wp-demo wp --allow-root theme list --format=table
```

### Restoring from .bak files

Once scope is clear:
```bash
# Rollback a single file:
docker exec wp-demo bash -c 'cp /path/to/file.bak /path/to/file'
# Bump mtime for CSS cache busting:
docker exec wp-demo touch /path/to/file.css
# Verify:
docker exec wp-demo curl -s -o /dev/null -w "%{http_code} %{size_download}" http://localhost:8095/?p=<ID>
```

### If no .bak files exist

1. **WordPress revisions** — restore post content from auto-revisions:
   ```bash
   wp post list --post_type=revision --post_parent=<POST_ID> --format=table --fields=ID,post_date
   wp post get <REV_ID> --field=post_content > restored.html
   wp post update <POST_ID> --post_content="$(cat restored.html)"
   ```
2. **SQLite backups** — check `/opt/data/backups/` (see `hermes-backup` skill).
3. **Docker volume snapshots** — check on host: `ls -la /root/.hermes/backups/`.

### What NOT to do during recovery audit

- Dont use browser for visual check first — diagnose technically first
- Dont restore blindly — diff first, then decide
- Dont edit pages via REST API until CSS/JS files are restored (broken CSS makes any page look broken regardless of content)
- Dont overwrite all files at once — only the ones that changed (verified by diff)

## 🚨 Layout: Page content width doesn't match header/footer

**Problem:** Page content (`entry-content`) stretches to 100% width while the header and footer are constrained to `--site-shell-max`. This happens when `.site-main` has `max-width: 100%` in theme CSS and `.entry-content` has no width constraint.

**Fix — add CSS to theme's `page-layout.css` (or equivalent):**

```css
.page .entry-content {
    max-width: var(--site-shell-max);
    margin-left: auto;
    margin-right: auto;
    padding-left: var(--site-shell-pad);
    padding-right: var(--site-shell-pad);
    width: 100%;
    box-sizing: border-box;
}
```

On the gblocks theme (29 June 2026): `--site-shell-max` is defined in `tokens.css` (1280px) and overridden in `style.css` (1180px). The token value wins if loaded after.

**What happens without this:** Cover blocks are constrained via `inner-container`, but Groups, Columns, Galleries, and plain text outside Cover blocks stretch full-width. The entry-content constraint fixes all of them in one rule.

## 🚨 Rule 1: Never Replace — Always Patch

**The critical lesson from a production incident (June 2026):** Using `wp post update --post_content="..."` replaces the ENTIRE page content. If you only want to change one section (e.g., fix the Hero block), you WILL wipe out all other sections.

### Correct workflow for editing page content:

**Option A — Revisions (safe):**
```bash
# 1. Save current content as backup
wp post get <ID> --field=post_content > backup-$(date +%s).html

# 2. Find the latest revision before your changes
wp post list --post_type=revision --post_parent=<ID> --format=table --fields=ID,post_date

# 3. Restore from revision if you broke something
wp post update <ID> --post_content="$(cat revision-file.html)"
```

**Option B — Targeted insert (when adding sections):**
```bash
# 1. Get current content
wp post get <ID> --field=post_content > current.html

# 2. Use Python to do a string-based insert between sections
# Find markers (heading text, block comments) and insert new content

# 3. Use the merged file
wp post update <ID> --post_content="$(cat merged.html)"
```

**Option C — REST API (for single-field updates):**
```bash
# Create application password first:
wp user application-password create admin <name> --porcelain

# Then PATCH via REST:
curl -X POST http://localhost/wp-json/wp/v2/pages/<ID> \
  -H "Content-Type: application/json" \
  -H "Authorization: Basic $(echo -n 'admin:PASSWORD' | base64)" \
  -d '{"content": "new content"}'
```

### Finding markers for insertion

When inserting sections between existing ones, find unique text markers:
```python
# In Python, use string search with the content from `wp post get`
old_marker = 'unique section heading text'
next_marker = 'next section heading text'
old_start = current.find(old_marker)
next_start = current.find(next_marker)
# Insert between them
```

⚠️ **WordPress stores HTML with Gutenberg comment blocks, not just visible text.** Search for the text INSIDE HTML tags (e.g., `2. Карточка stack — картинка сверху, текст снизу (bm-card-stack)`), not just the bare text. Unicode characters (em dashes —, quotes, etc.) may not match plain ASCII — use `grep` to find the exact string first.

### Revisions storage

WordPress keeps automatic revisions. **WordPress auto-deletes old revisions once they exceed ~5 per post** (configurable via `WP_POST_REVISIONS` in wp-config.php). If you update a post 6+ times, the oldest revision with original content is silently deleted.

```bash
# List revisions
wp post list --post_type=revision --post_parent=<POST_ID> --format=table --fields=ID,post_date

# Get the oldest available revision
REV_ID=$(wp db query "SELECT ID FROM wp_posts WHERE post_type='revision' AND post_parent=<ID> ORDER BY ID ASC LIMIT 1")
wp post get $REV_ID --field=post_content > oldest.html
```

**Consequence:** multiple rapid `wp post update` calls (e.g., testing cover block creation) can permanently lose original content. **Always backup BEFORE any content edits:**
```bash
wp post get <ID> --field=post_content > backup-$(date +%s).html
```

The oldest revision often has the original full content (before any edits). But once it's auto-purged, the only recovery option is a database restore from a SQL dump.

## 🚨 Rule 2: Fix File Permissions After `docker cp`

**`docker cp` sets files as `root:root` with `-rw-------` (600) permissions.** Apache/nginx in the container cannot serve these files, returning 403 Forbidden. This breaks ALL CSS/JS for the site.

**Bug symptom:** CSS/JS files return 403 when loaded via the browser, but the file exists on disk with correct content.

**Fix immediately after every docker cp:**
```bash
docker exec <container> chown www-data:www-data /path/to/file
docker exec <container> chmod 644 /path/to/file
# Or fix recursively:
docker exec <container> find /var/www/html/wp-content/plugins/<plugin>/assets/ -type f -exec chown www-data:www-data {} \; -exec chmod 644 {} \;
```

**Cache busting after permission fix:**
```bash
docker exec <container> touch /path/to/file.css  # changes mtime → WordPress updates ver param
```

**Note:** This applies to ALL asset files (CSS, JS, images) that were copied into the container via `docker cp`. Always check permission after deployment.

## Swiper Slider Configuration via CSS Classes (GBM)

📎 **Полная документация:** `references/gbm-slider-class-config.md`

Слайдер конфигурируется CSS-классами формата `gbm-slider-{desktop}-{tablet}`:
- `gbm-slider` — 1 слайд на всех разрешениях
- `gbm-slider-mob` — слайдер только на мобильном (1.12)
- `gbm-slider-2-2` — 2 на десктопе, 2 на планшете, 1.12 на мобильном
- `gbm-slider-3-2` — 3 на десктопе, 2 на планшете
- `gbm-slider-4-3` — 4 на десктопе, 3 на планшете

Мобильный всегда показывает 1.12 (с подглядыванием следующего слайда). Классы парсятся в `buildSwiperOptions()` в `gutenberg-scripts.js`.

**Добавление новых режимов:** через wp_gblocks_block_modes или админку «Режимы блоков» в WordPress. Новые режимы появляются в редакторе автоматически — editor.js читает из БД.

**Внимание:** старые классы `gbm-slider-2` и `gbm-slider-3` НЕ удалять — они нужны для legacy контента. Код сначала проверяет новый формат, потом падает на старый.

## Swiper Slider CSS Pitfalls (Gutenberg + GBM)

When building Gutenberg sliders with Swiper.js in a WordPress theme/plugin context, these CSS rules must be present:

### 1. `overflow: hidden` is MANDATORY

Swiper requires `overflow: hidden` on the `.swiper` container. `overflow: visible` causes ALL slides to be visible at once — "скроллятся все сразу, одним слайдом".

```css
.gbm-slider.swiper {
    overflow: hidden !important;  /* NOT visible! */
}
```

### 2. Wrapper must have `display: flex`

The `.swiper-wrapper` needs explicit `display: flex !important` because theme CSS may override it back to `block`:
```css
.gbm-slider.swiper .swiper-wrapper {
    display: flex !important;
    width: 100% !important;
}
```

### 3. Slides need `flex-shrink: 0`

```css
.gbm-slider.swiper .swiper-slide {
    flex-shrink: 0 !important;
    height: auto !important;
}
```

### 4. `slidesOffsetBefore/After` conflicts with `slidesPerView: auto`

Using `slidesOffsetBefore: 24` in Swiper config with `slidesPerView: 'auto'` can cause layout issues where the slide positions don't account for the offset correctly. **Prefer CSS padding on first/last slides instead:**

```css
@media (max-width: 781px) {
    .gbm-slider.swiper .swiper-slide:first-child {
        padding-left: 24px !important;
    }
    .gbm-slider.swiper .swiper-slide:last-child {
        padding-right: 24px !important;
    }
}
```

### 5. Don't use padding on `.swiper-wrapper`

Adding `padding-left`/`padding-right` to the `.swiper-wrapper` confuses Swiper's width calculations and breaks slide positioning. Use per-slide padding instead.

### 6. Full-width on mobile

To make a slider inside a Cover block stretch full-width on mobile while keeping the Cover's padding:
```css
@media (max-width: 781px) {
    .gbm-slider.swiper {
        width: 100vw !important;
        margin-left: calc(-50vw + 50%) !important;
        margin-right: calc(-50vw + 50%) !important;
        max-width: none !important;
        border-radius: 0 !important;
        overflow: hidden !important;
    }
}
```

### 7. Mobile breakpoint consistency

Ensure the CSS mobile breakpoint (max-width in px) matches the JS breakpoint used in Swiper config:
```js
var MOBILE_BREAKPOINT = 781;  // WordPress tablet breakpoint
```

### 🚨 Pitfall: Swiper navigation arrows oversized

**Symptom:** Swiper prev/next buttons are visibly too large — the arrow icon exceeds the button container.

**Root cause:** Swiper renders arrow icons via `::after` pseudo-element with `font-size: var(--swiper-navigation-size)` (default **44px**). If the theme defines smaller buttons, the 44px icon overflows outside them.

**Fix — override both button size and `::after` `font-size`:**

```css
.gbm-template-swiper-nav .swiper-button-prev,
.gbm-template-swiper-nav .swiper-button-next {
  width: 28px;
  height: 28px;
  min-width: 28px;
  min-height: 28px;
}

.gbm-template-swiper-nav .swiper-button-prev::after,
.gbm-template-swiper-nav .swiper-button-next::after {
  font-size: 14px;
}
```

Current preference (Фёдор, July 2026): **28×28px** buttons with `font-size: 14px` on the icon. Set font-size to exactly half the button dimension.

### 8. Gutenberg comment blocks

All Gutenberg blocks must be wrapped in proper comment tags:
```html
<!-- wp:cover {"align":"full",...} -->
<div class="wp-block-cover alignfull">...</div>
<!-- /wp:cover -->
```

Missing the opening or closing comment tag causes the block to not render properly. The JSON attributes in the opening comment MUST match the actual HTML classes/styles.

## Full-width Slider Base Template (GBM-style)

Template for a working Swiper slider in a Gutenberg page using the gbm-slider pattern:

```html
<!-- wp:group {"className":"gbm-slider","layout":{"type":"flex"}} -->
<div class="wp-block-group gbm-slider"><div class="wp-block-group__inner-container">
<!-- wp:cover {"style":{...}} -->
<div class="wp-block-cover" style="min-height:280px"><span aria-hidden="true" class="wp-block-cover__background has-background-dim-40 has-background-dim"></span><div class="wp-block-cover__inner-container">
<h3 class="wp-block-heading">Slide 1</h3>
</div></div>
<!-- /wp:cover -->
<!-- wp:cover {"style":{...}} -->
<div class="wp-block-cover" style="min-height:280px"><span aria-hidden="true" class="wp-block-cover__background has-background-dim-40 has-background-dim"></span><div class="wp-block-cover__inner-container">
<h3 class="wp-block-heading">Slide 2</h3>
</div></div>
<!-- /wp:cover -->
</div></div>
<!-- /wp:group -->
```

The JS plugin (`frontend.js`) converts `.gbm-slider` → Swiper by:
1. Finding child blocks inside `.wp-block-group__inner-container`
2. Moving them into a dynamically created `.swiper-wrapper`
3. Adding `.swiper-slide` class to each child
4. Initializing `new Swiper(el, config)`

## 🚨 Rule 3: Cover Block Height Traps

Gutenberg Cover blocks with `min-height` in vh units create empty space proportional to the viewport. On large screens, `min-height: 50vh` = ~360-540px of forced height, regardless of content volume.

**When to use min-height:**
- Large images as background: 70-80vh (proper hero)
- Content-heavy sections with columns/stats: auto (let content define height)
- Simple CTA with heading + button: auto or max 40vh

**Best practice when creating Cover blocks:**
- For hero with image → use min-height (60-80vh)
- For stat/chart sections → NO min-height, padding: 4rem
- For CTA sections → NO min-height, padding: 4rem
- **Cover blocks with min-height:** don't add large `min-height` to blocks with minimal content. CSS-only override: `.wp-block-cover { min-height: auto !important; }` if you can't edit page content.

## 🚨 Rule 4: GBM Block Modes & "Восстановить контент" Error

**Critical insight (learned 26.06.2026):** Gutenberg Block Modes (GBM, `gblocks-block-modes` plugin) are NOT separate block types. They're CSS classes on STANDARD Gutenberg blocks (Cover, media-text, columns, group) added via `registerBlockStyle()`.

### Editor UI vs raw content — the common trap

| Что видит пользователь в редакторе | Что реально в `wp post get --field=post_content` |
|---|---|
| `gblocks/hero` как отдельный блок | `<!-- wp:cover {"className":"bm-card-hero",...} -->` (стандартный Cover) |
| `gblocks/card-split` как блок | `<!-- wp:media-text {"className":"bm-card-split",...} -->` (стандартный media-text) |
| `gblocks/stats-grid` как блок | `<!-- wp:columns {"className":"bm-card-stats",...} -->` (стандартные Columns) |

**Diagnostic implication:** `grep -c 'wp:gblocks/hero'` returns 0 even when the user sees 6 Hero blocks in the editor. The blocks ARE there — as standard Cover blocks with `bm-card-hero` CSS class. Search for `bm-card-*` classes instead.

### Why "восстановить контент" / "Recover Content" appears

WordPress Editor shows this warning when:

1. A block uses a **registered block style** (CSS class added via `registerBlockStyle()`)
2. The plugin that registers this style is inactive, deleted, or broken
3. The editor can't find the style definition — and panics with "неожиданное содержимое"
4. The block may render FINE on the frontend (CSS class is still in HTML, just not recognized in editor)

**For GBM blocks specifically:**
- `gblocks-block-modes.php` registers block styles for `core/cover`, `core/media-text`, `core/group`, `core/columns`
- Styles stored in `wp_gblocks_block_modes` DB table + PHP registration
- If registration is broken (plugin damaged, migration not run, file corrupted) — editor can't match the class

### How to diagnose

```bash
# 1. Find all GBM classes in the content
wp post get <ID> --field=post_content | grep -oP 'bm-[a-z-]+' | sort -u

# 2. Verify the plugin is alive (not 500, not deactivated)
curl -s -o /dev/null -w "%{http_code}" \
  'http://localhost/wp-content/plugins/gblocks-block-modes/gblocks-block-modes.php'

# 3. Compare block count DB vs Front
COUNT_DB=$(wp post get <ID> --field=post_content | grep -c 'bm-card-hero')
COUNT_FRONT=$(curl -s 'http://localhost/?p=<ID>' | grep -c 'bm-card-hero')
echo "DB: $COUNT_DB, Front: $COUNT_FRONT"
# If DB > 0, Front = 0 → broken content, restore from revision
```

### How to fix

**A — Reactivate / repair the plugin:**
```bash
docker exec wp-demo wp plugin deactivate gblocks-block-modes --allow-root
docker exec wp-demo wp plugin activate gblocks-block-modes --allow-root
```

**B — Strip GBM classes from content (if ditching the plugin):**
```bash
CONTENT=$(wp post get <ID> --field=post_content | sed 's/ bm-card-hero//g')
# Always backup first!
echo "$CONTENT" > fixed.html
wp post update <ID> --post_content="$(cat fixed.html)"
```

**C — Just ignore** (if the frontend renders fine):
- The warning is editor-only, users can click "Восстановить" or just re-save
- Sometimes the editor panics without a real cause

### Pitfall: don't search for `gblocks/hero` in raw content

If the user says "у нас 6 Hero блоков" and grep shows 0 — **that's normal.** Heroes are Cover/media-text blocks with GBM classes. Search correctly:

```bash
# Count all "Hero" blocks (Cover blocks with GBM classes)
wp post get <ID> --field=post_content | grep -oP '(bm-card-hero|bm-card-split|bm-card-stats)' | sort | uniq -c

# Count all Cover blocks (where most Heroes live)
wp post get <ID> --field=post_content | grep -c 'wp:cover'
```

### File Transfer to Docker Containers

**⚠️ Shell escaping with `$()` and `wp-cli` can corrupt Gutenberg markup.** The `>` symbol in `<!-- -->` may be interpreted as shell redirect in some contexts.

===== Reliable patterns (choose one): =====

**Pattern A — cat pipe (fastest for single files):**
```bash
cat file.css | ssh -i ~/.ssh/id_ed25519 root@91.132.57.16 \
  'docker exec -i wp-demo bash -c "cat > /var/www/html/wp-content/themes/gbm-template/css/file.css"'
```
One SSH connection, no temp files, permissions stay as www-data.

**Pattern B — base64 transfer (for PHP scripts):**
```bash
# 1. Base64 encode the content on the host
base64 -w0 content.html > content.b64

# 2. Copy b64 file to container
docker cp content.b64 container:/tmp/

# 3. Decode inside container
docker exec container sh -c "base64 -d /tmp/content.b64 > /tmp/content.html"

# 4. Use wp-cli
docker exec container sh -c 'wp post update <ID> --allow-root --post_content="$(cat /tmp/content.html)"'
```

### Verify after every content update:
```bash
# Check that the page renders with all sections
curl -s 'http://localhost/?p=<ID>' | grep -c 'wp-block-cover'
# Compare with count in post_content
wp post get <ID> --field=post_content | grep -c 'wp-block-cover'
```

If the rendered count is 0 but the DB count > 0, the Gutenberg comment format is broken — restore from backup.

## CSS Deployment via WordPress Customizer (when plugin editor is read-only)

When `DISALLOW_FILE_EDIT` is set in `wp-config.php` or file permissions prevent direct editing via the Plugin/Theme Editor, use the **WordPress Customizer**:

**Path:** Внешний вид → Настроить → Дополнительные стили

**Когда использовать:**
- Plugin editor shows "Просмотр (неактивен)" — файл нередактируемый
- Нет доступа к Docker контейнеру для `docker cp`
- Нужно быстро протестировать CSS-правило без деплоя

**Как:**
1. `http://site/wp-admin/customize.php`
2. Войти (session может не persist при переходе между админ-страницами — браузерный инструмент не хранит cookies между разными browser_navigate)
3. Найти в боковой панели «Дополнительные стили» (Additional CSS)
4. Вставить CSS-код в текстовое поле
5. Для публикации: кнопка «Опубликовать» (Publish) появляется только при наличии несохранённых изменений. Если кнопка серая «Опубликовано» — изменения уже автосохранены. Если кнопка неактивна, попробовать закрыть кастомайзер — изменения могут быть опубликованы при закрытии.

**Плюсы и минусы:**
- ✅ Не требует файловых прав, SSH, Docker
- ✅ Живой preview (сразу видно результат в iframe)
- ❌ CSS применяется через инлайн `<style>` в `<head>`, а не через файл — ниже специфичность
- ❌ Не подходит для больших объёмов CSS (сотни строк)
- ❌ Не идёт в Git/репозиторий темы
- ❌ `!important` может потребоваться для переопределения существующих правил

**Когда НЕ использовать:**
- Нужно изменить JS (customizer только для CSS)
- Нужны долгоживущие изменения, которые должны пережить смену темы
- Объём CSS > 50-100 строк (лучше деплоить через docker cp/SFTP)

## 🚨 Rule 5: Safe Cover block wrapping — regex over serialize_blocks

**Critical lesson (27.06.2026):** `parse_blocks()` + `serialize_blocks()` can DROP inner block content if `innerHTML` and `innerContent` are not properly populated. Creating a `core/cover` block via the array API loses nested content on serialization.

**🚨 Дополнительная опасность — str_replace('-->', ''):** Никогда не используйте глобальное удаление `-->` для «очистки битых комментариев». WordPress все блоки оборачивает в `<!-- ... -->`, и удаление `-->` превращает КАЖДЫЙ блок в видимый текст `<!— wp:blockname`. Страница становится непригодной. Вместо этого удаляйте ТОЛЬКО точную строку: `str_replace('<!-- wp:separator -->', '', $content)`.

**✅ Safe approach — wrap existing block markup with Cover comments via preg_replace:**

```php
$existing_block_markup = '<!-- wp:heading --><h2>...</h2><!-- /wp:heading -->...';
$cover = '<!-- wp:cover {"overlayColor":"accent","dimRatio":20,"minHeight":300,"align":"full","tagName":"div"} -->'
    . "\n" . '<div class="wp-block-cover" style="min-height:300px">'
    . '<span aria-hidden="true" class="wp-block-cover__background has-accent-background-color has-background-dim-20 has-background-dim"></span>'
    . '<div class="wp-block-cover__inner-container">' . "\n"
    . $existing_block_markup
    . "\n</div></div>\n"
    . '<!-- /wp:cover -->' . "\n";
```

Use regex with `/s` flag for multi-line matching of existing sections.

## 🚨 Rule 6: Gutenberg layout="constrained" breaks Swiper

`layout: {"type":"constrained"}` on Group blocks adds horizontal padding (`padding: 4rem 2rem`) that conflicts with full-width slider styles. **Fix — use `layout: {"type":"flex","flexWrap":"nowrap"}` for slider groups.**

**Diagnosis:** `wp post get <ID> --field=post_content | grep 'constrained'`

## 🚨 Rule 7: Swiper breakpoints = min-width (inverted from CSS)

Breakpoints use **min-width**, not max-width:
- **Base config** → mobile (< breakpoint value)
- **breakpoints[N]** → desktop (≥ N)

```javascript
var BP = 781;
slidesPerView: 1,              // mobile: 1 slide
breakpoints[BP]: {
    slidesPerView: 3,          // desktop: 3 slides
    slidesOffsetBefore: 0,     // reset mobile offset
}
```

## 🚨 Pitfall: `.swiper-wrapper::after` создаёт лишний слайд в Swiper на мобильном

**Проблема (обнаружено 28.06.2026):** Псевдоэлемент `::after` на `.swiper-wrapper` используется для отступа последнего слайда (24px). Но frontend.js на мобильном может воспринять этот псевдоэлемент как дополнительный слайд. Например, gbm-slider-mob с 3 реальными карточками показывает 4 слайда.

```css
/* ❌ Проблемный код — создаёт 4-й слайд */
.gbm-slider-mob.swiper .swiper-wrapper::after {
    content: '';
    display: block;
    width: 24px;
    height: 1px;
}
```

**Фикс:** убрать `gbm-slider-mob` из селектора псевдоэлемента, если мобильный Swiper не должен иметь отступа у последнего слайда:

```css
/* ✅ Только для слайдеров, которым нужен отступ */
.gbm-slider.swiper .swiper-wrapper::after,
.gbm-slider-2.swiper .swiper-wrapper::after,
.gbm-slider-3.swiper .swiper-wrapper::after {
    ...
}
/* gbm-slider-mob — без ::after, чтобы не создавать лишний слайд */
```

## 🚨 Rule 8: Browser sessions don't persist

Headless browser may lose login cookies across `browser_navigate`. Gutenberg editor often times out. **Use wp-cli for admin ops, browser only for visual check.**

## 🚨 Rule 9: SSH file transfer — base64 inline works (NO setsid)

Reliable pattern for deploying PHP to Docker:
```bash
B64=$(cat script.php | base64 -w0)
ssh host "echo '${B64}' | base64 -d | docker exec -i container php"
```

**⚠️ Hermes blocks `setsid`.** Commands with `setsid ssh ...` trigger Hermes' background-process guard and fail. Use plain `ssh`:
```bash
# ✅ Works from Hermes
cat script.php | ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 'docker exec -i wp-demo php'

# ❌ Blocked — triggers background-process guard
cat script.php | setsid ssh ... 'docker exec -i wp-demo php'
```

stdin piping (`< file` after setsid SSH) fails with "Connection closed."

## Giving Claude Code Access to WordPress

When a Claude Code Telegram bot (telegram-claude-agent) needs WordPress access:

1. **Add Docker access:** `usermod -aG docker cloud` + restart bot
2. **Set up SSH askpass:** Create `.ssh_pass` + `askpass.sh` in the work dir (see telegram-claude-agent skill)
3. **Add WP section to CLAUDE.md** on the host with:
   - Site URL, admin URL
   - Docker container name + WP-CLI commands
   - File permission rules (chown www-data after docker cp)
   - Custom plugin paths
4. **Fix file ownership:** `chown cloud:cloud CLAUDE.md; chmod 644`

## 🚨 Rule 10a: Проверка CSS-изменений — всегда через browser_vision

**User preference (Фёдор, закреплено 28.06.2026):** После любых CSS-изменений (деплой, пагинация, карточки, слайдеры) — обязательно делать скриншот страницы через `browser_vision` и анализировать его. Не полагаться только на `browser_console` измерения высот/ширин.

**Протокол проверки после CSS-деплоя:**
```javascript
// Шаг 1 — Измерить через консоль (технические значения)
var el = document.querySelector('.gbm-scroll');
console.log('display:', getComputedStyle(el).display, 'height:', Math.round(el.getBoundingClientRect().height));

// Шаг 2 — Сделать скриншот (визуальная проверка)
// browser_vision(question="Опиши все секции. Карточки одной высоты?")
// Проверить: нет пустых страниц, нет битых секций, карточки ровные
```

**Причина:** CSS может выглядеть правильно в консоли (все высоты совпадают), но визуально страница сломана — пустая, перекрытые элементы, битая сетка. `browser_vision` ловит то, что консоль не показывает.

## 🚨 Rule 11: Технические CSS-значения — только через код файлов

## 🚨 Rule 12: Gutenberg Grid layout — предпочитать layout в post_content, а не CSS display:grid

**User preference (Фёдор):** Для секций gbm-scroll/scroll-sm на десктопе — менять layout в post_content, а не добавлять CSS display: grid.

**Исходный flex layout:**
```
<!-- wp:group {"className":"gbm-scroll swiper","layout":{"type":"flex","flexWrap":"nowrap"}} -->
```

**Правильный grid layout (4 колонки):**
```
<!-- wp:group {"className":"gbm-scroll swiper","layout":{"type":"grid","columnCount":4}} -->
```

WordPress добавит класс is-layout-grid + grid-template-columns: repeat(4, 1fr). На мобильном (< 782px) frontend.js плагина сам преобразует DOM в Swiper.

**Почему так, а не через CSS:**
- Не нужно добавлять CSS-правила в плагин/тему
- Gutenberg сам генерирует правильные классы и grid-template
- Не нужно бороться с is-layout-flex, перебивающим display: grid

## 🚨 Rule 13: !important — минимизировать, предпочитать специфичность

**User preference (Фёдор, закреплено 28.06.2026):** !important крайне нежелательны. Вместо них:
1. **Более специфичные селекторы**: `.gbm-scroll.swiper` (2 класса > 1 класс `.is-layout-flex`)
2. **Порядок загрузки CSS**: плагин после темы или наоборот
3. **Gutenberg настройки layout** (см. Rule 12)
4. **CSS Grid**: stretch по умолчанию, не требует height: 100%

!important допустим только для перебивки inline-стилей (например, min-height на Cover блоках), которые иначе не перебить.

## 🚨 Pitfall: Disabling customizer sections without breaking the theme

If a customizer file (`inc/customizer.php`) adds sections like "Theme colors", "Design tokens", "Button colors", "Main menu colors", or "Typography" that you want to remove while keeping the standard customizer (blogname, description, etc.):

**Safe approach — add `return;` inside the callback AFTER standard setup:**

```php
function gblocks_customize_register( $wp_customize ) {
    // Standard WP setup
    $wp_customize->get_setting( 'blogname' )->transport = 'postMessage';
    // ... selective_refresh ...

    // DISABLED: custom sections moved to CSS files
    return;

    // Everything below is dead code
    $wp_customize->add_section( 'gblocks_typography_headings', ... );
    $wp_customize->add_section( 'gblocks_colors_full', ... );
    // ...
}
```

**⚠️ Do NOT comment out the `require` line in `functions.php`** if the customizer file also defines shared utility functions/classes used elsewhere (e.g. `gblocks_get_zen_color_choices()`, sanitization callbacks, color helpers). Grep for usage first:

```bash
grep -rn 'gblocks_get_zen_color_choices\|gblocks_sanitize_font' /var/www/html/wp-content/themes/gblocks/
```

If the file only contains the sections and no shared code, removing the `require` line is cleaner.

## 🚨 Rule 14: Равная высота карточек в слайдерах — CSS Grid, не flex-row

📎 **Полный протокол с диагностикой:** `references/gbm-slider-equal-height-protocol.md`

**Проблема:** Карточки разного типа (bm-card-stack с картинкой, bm-card-stack без картинки, wp-block-cover) имеют разную высоту в одном ряду.

**❌ Неправильно — flex-row с height: 100%:**
```css
.gbm-scroll {
    display: flex;
    align-items: stretch;
}
.gbm-scroll > * {
    height: 100%;
}
```
`height: 100%` в flex-row не работает — высота контейнера определяется контентом (циклическая зависимость).

**✅ Правильно — CSS Grid (`grid-auto-flow: column`):**
```css
.gbm-scroll.swiper {   /* 2 класса для перебивки is-layout-flex */
    display: grid;
    grid-auto-flow: column;
    grid-auto-columns: 1fr;
    gap: 1rem;
    align-items: stretch;
}
```
Grid всегда делает все ячейки в строке одной высоты.

### Cover блоки в CSS Grid

Cover блоки с inline `style="min-height:250px"` нормально работают в grid — grid устанавливает `height` элемента = row height. `min-height` только не даёт сжаться ниже, но не мешает растянуться выше. **!important не нужен** для растяжения Cover в grid.

Если Cover не растягивается — проверь `align-items` на контейнере (не должен быть `center` или `start`). WordPress `is-layout-flex` добавляет `align-items: center` — при display:grid это ломает stretch.

### Питфолл: WordPress is-layout-flex перебивает display: grid

WordPress Group блоки с `layout="flex"` получают класс `.is-layout-flex` с `display: flex; align-items: center`. Если WP CSS грузится после плагина — перебивает `display: grid`.

**Фикс:** селектор `.gbm-scroll.swiper` (2 класса > 1 класс `.is-layout-flex`).

### Питфолл: Cover блоки с inline min-height

Cover блоки имеют `style="min-height:250px"`. Inline стиль не перебить без `!important`.

**Реально:** Grid stretch устанавливает `height` = row height. Cover получает `height` от grid, `min-height:250px` только не даёт сжаться ниже.

### Минимизация !important

**User preference (Фёдор):** `!important` крайне нежелателен. Вместо:
1. Более специфичные селекторы (`.gbm-scroll.swiper` вместо `.gbm-scroll`)
2. Порядок загрузки (плагин после темы)
3. Grid вместо flex (stretch по умолчанию)

`!important` допустим только для перебивки inline-стилей WordPress.

### Протокол проверки после CSS-деплоя

```javascript
// Консоль: точные высоты
function verify() {
  var r = '';
  ['.gbm-slider','.gbm-slider-2','.gbm-slider-3',
   '.gbm-slider-mob','.gbm-scroll','.gbm-scroll-sm'].forEach(function(s) {
    var el = document.querySelector(s + '.swiper');
    if (!el) return;
    var ch = el.querySelectorAll(':scope > *');
    var h = [];
    for (var i=0;i<ch.length;i++) h.push(Math.round(ch[i].getBoundingClientRect().height));
    var ok = h.every(function(v) { return v === h[0]; });
    r += s + ' ' + JSON.stringify(h) + (ok ? ' OK' : ' DIFF') + '\n';
  });
  return r;
}
verify();

// После: browser_vision скриншот для визуальной проверки
// Если страница пустая — восстановить из бэкапа
```

**User preference (Фёдор, закреплено 27.06.2026):** Для проверки технических CSS-значений (padding, margin, отступы слайдера, slidesOffsetBefore, border-radius и т.п.) — НЕ использовать браузер/скриншоты/визуальную проверку. Только чтение исходных CSS-файлов темы или плагина через `cat`, `grep` и т.д.

**Правильный подход:**
```bash
# ✅ Смотреть padding Cover блока:
docker exec wp-demo sh -c 'grep -A5 "wp-block-cover" /var/www/html/wp-content/themes/bm-theme/assets/css/sections.css'

# ✅ Смотреть конфиг Swiper:
docker exec wp-demo sh -c 'grep -A10 "gbm-slider" /var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.js'
```

**Неправильный подход:**
- ❌ Открывать страницу в браузере и смотреть computed styles через DevTools
- ❌ Делать скриншот и спрашивать "какой тут отступ?"
- ❌ Использовать `browser_vision` для определения CSS-свойств

**Когда можно визуально:**
- Проверка расположения блоков, адаптива, отзывчивости
- Проверка цветов, шрифтов, иконок
- UI/UX ревью (Critic mode)
- НО не для технических значений padding/margin/offset

- **Always backup before edits.** Save the current post content to a file before making ANY changes. Use `wp post get <ID> --field=post_content > backup-$(date +%s).html`.
- **Don't pipe large content through shell.** For content >5KB, write to a temp file and use `--post_content="$(cat /tmp/file.html)"` instead of inline strings.
- **CSS load order matters.** GBM plugin CSS loads AFTER theme CSS. If a rule isn't applied, check for theme overrides with `window.getComputedStyle()` in the browser console.
- **File permission check after ALL docker cp operations.** Even for JS files, PHP files, image uploads — docker cp changes ownership to root.
- **Unicode in marker strings.** WordPress stores em dashes (— U+2014), typographic quotes, non-breaking spaces. These may not match plain ASCII in Python string search. Use `grep` to find the exact bytes first.
