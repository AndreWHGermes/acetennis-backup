---
name: cms-dev-rules
description: "Правила разработки для CMS проекта — предотвращение регрессий, обязательные бэкапы, поэтапные изменения"
version: 1.9.0
author: Hermes Agent
platforms: [linux]
---

# CMS Development Rules

## 🔴 Жёсткие правила (нарушение = сбой)

### 1. Бэкап ДО — не ПОСЛЕ
**Перед ЛЮБЫМ изменением** admin.php, admin.css, API-файлов или js-файлов:

```bash
# Бэкап admin.php (обязательно!)
docker cp cms-php:/var/www/html/start/admin.php /root/backup/admin-$(date +%Y%m%d_%H%M%S).php

# Бэкап admin.css
docker cp cms-php:/var/www/html/start/admin.css /root/backup/admin-css-$(date +%Y%m%d_%H%M%S).css

# Полный бэкап проекта
docker exec cms-php sh -c 'cd /var/www/html/start && tar czf /tmp/full-$(date +%Y%m%d_%H%M%S).tar.gz .'
docker cp cms-php:/tmp/full-*.tar.gz /root/backup/
```

Бэкап делается ДО правок. Если изменение сломалось — откат за 1 минуту.
Не делай бэкап ПОСЛЕ изменений — это бесполезно для отката.

### 2. Одно изменение за один цикл
Запрещено делать несколько изменений в одном ответе:
- Сначала: бэкап
- Потом: ОДНО изменение (например, только модалку иконок)
- Проверка: curl + браузер
- Только после подтверждения — следующее изменение

### 3. Проверка после каждого деплоя
Сразу после деплоя проверить:

```bash
# PHP не упал?
curl -s -o /dev/null -w "%{http_code}" http://localhost:8093/start/admin.php

# CSS подгружается?
curl -s http://localhost:8093/start/admin.css | head -3

# API работает?
curl -s http://localhost:8093/start/api/sections.php | head -5

# Нет битых путей?
curl -s http://localhost:8093/start/admin.php | grep -c 'href="/'  # должно быть 0 (все пути ./)
```

Если код ответа не 200 — НЕМЕДЛЕННО откатить из бэкапа.

### 4. «Золотая версия» — всегда под рукой
Хранить эталонную версию проекта. Перед любой серией изменений убедиться, что «золотая версия» существует. Если нет — создать.

Известные «золотые версии» (проверено пользователем):
```
/root/start-20260702-ver-original.tar.gz  — зелёная тема, lucide иконки, поле ввода + ❓, модалка иконок, логотип школы
```

### 5. Дизайн-изменения — только после согласования
Изменение внешнего вида админки (цвета, расположение кнопок, модальные окна, шрифты, замена эмодзи на иконки):
1. Показать пользователю что планируется изменить
2. Дождаться явного «да» / «делай»
3. Только потом приступать

Без согласования — только bugfix'ы (сломанные кнопки, 404, 500, отсутствующая функциональность).

---

## 🟡 Мягкие правила (рекомендации)

### 6. Сообщать о каждом шаге
Перед действием писать кратко: «Шаг 1: бэкап → Шаг 2: меняю X → Шаг 3: проверка»
Пользователь должен видеть план до его выполнения.

### 7. Не удалять функциональность без замены
Если убираешь модалку выбора иконок — предложи альтернативу (поле ввода, список, поиск).
Голая потеря функциональности = баг. Пользователь сразу заметит.

### 8. Приоритет стабильности над новыми фичами
- Починить сломанное → важнее новой анимации
- Откатить до рабочей версии → лучше чем чинить на продакшене
- Если не уверен — спроси

### 9. Деплой — только по шаблону (ONE-LINER)
Для быстрого деплоя файла напрямую (без scp) используй этот шаблон — он надёжнее, потому что не требует временных файлов:

```bash
ssh -i /opt/data/home/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@172.17.0.1 \
  "docker exec -i cms-php sh -c 'cat > /var/www/html/start/ФАЙЛ'" < /opt/data/ФАЙЛ
```

Принцип: stdin передаётся через ssh в docker exec, который пишет cat'ом. Не требует scp.

### 10. Фиксировать «золотую версию» в памяти
После подтверждения пользователем, что всё работает — сохранить в memory:
- Путь к бэкапу «золотой версии»
- Что было изменено
- Дата

---

## 💀 Критические грабли (из реальных сессий)

Избегай этих ошибок — каждая уже ломала сайт:

### Грабли 1: `sed`/`perl` для PHP/HTML файлов
**НИКОГДА** не используй `sed` или `perl` для редактирования PHP или HTML файлов на сервере через SSH. `sed`:
- Ломает escape-последовательности в PHP строках (`\\\\\\\\\\\\\\\"`, `\\\\\\\\$`)
- Неправильно обрабатывает точки и слэши в CSS селекторах
- Может обнулить файл при ошибке пайпа

`perl -i -pe`:
- Ещё хуже: при передаче через SSH пайпы, кодировка или escape-последовательности могут вызвать полное обнуление файла (0 байт)
- Не даёт никаких предупреждений при ошибке
- Особенно опасно при замене `\\` и `'` в PHP-файлах с двойными/одинарными кавычками

**Правильный способ — execute_code с subprocess (PHP внутри Docker):**

Когда PHP-файл лежит внутри Docker-контейнера на удалённом хосте, используй Python через `execute_code`:

```python
import subprocess

# 1. Читаем файл с сервера через SSH + docker exec
result = subprocess.run([
    'ssh', '-i', '/opt/data/home/.ssh/id_ed25519', '-o', 'StrictHostKeyChecking=no',
    'root@172.17.0.1',
    'docker exec cms-php cat /var/www/html/start/api/build.php'
], capture_output=True, text=True, timeout=15)

content = result.stdout

# 2. Редактируем в Python
content = content.replace('foo', 'bar')

# 3. Пишем обратно через SSH + docker exec
proc = subprocess.run([
    'ssh', '-i', '/opt/data/home/.ssh/id_ed25519', '-o', 'StrictHostKeyChecking=no',
    'root@172.17.0.1',
    'docker exec -i cms-php sh -c \"cat > /var/www/html/start/api/build.php\"'
], input=content, capture_output=True, text=True, timeout=15)
```

**Вариант A (локальные файлы):** `read_file` + `patch` — для простых замен в файлах, доступных локально.
**Вариант B (Docker на том же хосте):** `docker exec -i cms-php cat >` напрямую — без SSH.
**Вариант C (Docker на удалённом хосте):** execute_code с subprocess (как выше) — через SSH в docker exec.

**⚠️ Особо опасно: PHP escape-последовательности через SSH**
При попытке вставить `\\\"` (один обратный слеш + кавычка) в PHP-строку внутри двойных кавычек через SSH-команду, каждый уровень shell (локальный bash → SSH → docker exec → sh → sed) интерпретирует обратные слеши. Результат: `\\\\\\\"` вместо `\\\"` в файле.

**Никогда** не используй bash-команды с sed/awk с обратными слешами для PHP-файлов через SSH. Только execute_code с subprocess.

### Грабли 6: Lucide v0.130+ — новый API `createIcons()`

**Lucide v0.130.0 (UMD-сборка) изменил API.** Вызов `lucide.createIcons()` без аргументов теперь выбрасывает ошибку. Нужно передавать `{icons, nameAttr}`:

```javascript
// ❌ Бросает ошибку в v0.130+
lucide.createIcons();

// ✅ Правильно
lucide.createIcons({icons: lucide.icons, nameAttr: "data-lucide"});
```

**Что изменилось:**
- `nameAttr` по умолчанию теперь `"icon-name"`, а не `"data-lucide"`
- Если не найден — иконка не рендерится
- `icons` обязателен — проверяется `Object.values(t).length`

**Где править (все места):**
- `admin.php` — все inline-вызовы после innerHTML (обычно 6-8 мест)
- `api/build.php` — генератор index.html (2 места)
- **`editor.html`** — строка ~339: `lucide.createIcons()` — критично, т.к. редактор часто упускают
- После пересборки — проверять сгенерированный `index.html` (в корне проекта)

**Проверка в браузере:**
```javascript
// Успех: все иконки заменились на SVG
document.querySelectorAll('svg.lucide').length  // должно быть > 0

// Провал: lucide не нашёл иконки
document.querySelectorAll('[data-lucide]').length  // будет > 0, но svg.lucide = 0
```

### Грабли 12: GrapesJS v0.23.2 — `type: 'button'` в traits НЕ работает

**Симптом:** Кнопка «➕ Добавить секцию» не отображается в панели свойств при выделении аккордеона. В консоли нет ошибок. Другие traits (text, select) работают нормально.

**Причина:** `type: 'button'` в traits — функция GrapesJS Studio SDK (платная, v30+). Open-source GrapesJS v0.23.2 поддерживает ТОЛЬКО: `text`, `number`, `select`, `checkbox`, `color`. Любой другой `type` игнорируется молча.

```javascript
// ❌ НЕ РАБОТАЕТ в v0.23.2 — кнопка не появится
traits: [
  { type: 'button', text: '➕ Добавить', command: 'do-something' }
]

// ✅ РАБОТАЕТ — кнопка в левой панели редактора (панель views)
// 1. Зарегистрировать команду:
editor.Commands.add('do-something', {
  run: function(editor, sender) {
    var sel = editor.getSelected();
    if (sel) sel.append({ type: 'my-child-item' });
  }
});

// 2. Добавить кнопку в панель слоёв:
editor.Panels.addButton('views', {
  id: 'do-something',
  className: 'gjs-pn-btn',
  label: '➕',
  command: 'do-something',
  attributes: { title: 'Добавить секцию' }
});
```

**Альтернативные панели для addButton:**
- `'views'` — левая панель (блоки/слои/стили), кнопка в её тулбаре
- `'options'` — верхняя панель (рядом с Undo/Redo/Preview)
- `'commands'` — верхняя левая панель

**Лучшее решение — кастомный trait `button-action` (если Traits Manager виден):**

Вместо `Panels.addButton` (кнопка в тулбаре) можно добавить кнопку прямо в панель свойств через кастомный trait:

```javascript
// Регистрируем кастомный тип trait
var trm = ed.Traits;
trm.addType('button-action', {
  createInput: function() {
    var btn = document.createElement('button');
    btn.className = 'gjs-btn-prim gjs-field-btn';
    btn.style.cssText = 'background:#7C3AED;color:#fff;border:none;border-radius:6px;padding:8px 16px;cursor:pointer;font-size:13px;font-weight:500;width:100%;margin-top:4px';
    return btn;
  },
  onRender: function() {
    var self = this;
    var el = self.inputEl;
    if (!el) return;
    el.textContent = self.trait.get('label') || 'Button';
    el.onclick = function(e) {
      e.stopPropagation();
      var target = self.target || ed.getSelected();
      var cmd = self.trait.get('command');
      if (target && cmd) ed.runCommand(cmd, { target: target });
    };
  }
});

// Использование в traits компонента:
traits: [
  { type: 'button-action', label: '➕ Добавить пункт', command: 'add-accordion-section' }
]
```

**⚠️ Но Traits Manager может быть скрыт.** Если пользователь не видит вкладку Traits в правой панели — кнопка не отображается. В этом случае — кнопка в шапке редактора (наиболее надёжный подход).

**Предпочтение пользователя (Фёдор):** Traits Manager не используется. Кнопки должны быть ВИДИМЫМИ в интерфейсе — в верхней панели, не в скрытых панелях.

**🆕 Traits Manager в v0.23.2 может НЕ отображаться даже с `showTraits: true`.** Проверка: `document.querySelector('.gjs-traits-c')` → null. В этом случае все traits-решения (включая button-action trait) бесполезны — пользователь их не видит. 

**Лучшее решение для v0.23.2 (Фёдор):** не использовать traits вообще. Всё редактирование — двойным кликом. Кнопки — в шапке редактора. См. `references/accordion-plugins.md` → «Упрощённая архитектура (без traits)».

**Диагностика:**
1. Проверить версию: `console.log(grapesjs.version)` в браузере
2. Если версия < 30.x (например 0.23.2) — button trait не поддерживается
3. Выделить компонент с traits → открыть панель Traits → traits других типов (text, select) отображаются, а button — нет

**Профилактика:** В коде editor.html сразу имплементировать кнопки через `Panels.addButton`, а не через button trait. Использовать traits только для: `text`, `number`, `select`, `checkbox`, `color`.

### Грабли 13: SCP деплой при недоступном Docker daemon

**Симптом:** `docker exec` возвращает `Cannot connect to the Docker daemon`. Файлы необходимо редактировать на сервере, но docker недоступен.

**Причина:** Docker daemon остановлен или перезагружен. Файлы проекта физически находятся в overlay2 директории Docker и доступны напрямую через файловую систему хоста.

**Фикс — деплой через SCP напрямую в overlay2 слой:**

```bash
# 1. Найти путь к файлу в overlay2:
ssh root@host "find /var/lib/docker/overlay2 -name 'filename' 2>/dev/null"

# 2. Скопировать локальный файл на сервер:
scp -i ~/.ssh/id_ed25519 /tmp/local_file.html \
  root@host:/var/lib/docker/overlay2/XXXXXX/merged/var/www/html/start/filename.html

# 3. Или наоборот — прочитать с сервера на локальную машину:
ssh root@host "cat /var/lib/docker/overlay2/XXXXXX/merged/var/www/html/start/filename.html" > /tmp/local_copy.html
```

**Проверка после SCP:**
```bash
ssh root@host "wc -c /var/lib/docker/overlay2/XXXXXX/merged/var/www/html/start/filename.html"
ssh root@host "grep -n 'expected-content' /var/lib/docker/overlay2/XXXXXX/merged/var/www/html/start/filename.html"
```

⚠️ SCP не поддерживает pipes — для редактирования файла на сервере используй Python subprocess через execute_code (см. Грабли 1) или SSH + heredoc + base64.

### Грабли 14: execute_code write_file — файлы недоступны из основного terminal

**Симптом:** Внутри execute_code скрипта вызов `write_file('/tmp/out.html', content)` проходит успешно. Но после завершения скрипта файл `/tmp/out.html` не найден.

**Причина:** execute_code работает в изолированном sandbox-окружении с отдельным /tmp. Все файлы, созданные через write_file внутри execute_code, существуют только внутри этого sandbox и не видны из основного terminal.

**Фикс — передавать контент за пределы sandbox:**

```python
# Вариант A: Вывести контент в stdout + base64, потом сохранить из terminal
from hermes_tools import terminal
import base64

content = '...patched html...'
b64 = base64.b64encode(content.encode()).decode()
print(f"B64_LEN={len(b64)}")

# В terminal: echo '<base64>' | base64 -d > /tmp/file.html

# Вариант B: Использовать subprocess внутри execute_code с прямым SSH
import subprocess
proc = subprocess.run([
    'ssh', '-i', '/opt/data/home/.ssh/id_ed25519',
    'root@host', 'cat > /path/to/file.html'
], input=content.encode(), capture_output=True, timeout=15)
print(f"SCP done: {proc.returncode}")
```

**Профилактика:** Для операций с удалёнными файлами (read/edit/write) используй subprocess внутри execute_code с прямым SSH или SCP. Не полагайся на write_file/read_file для удалённых хостов.

### Грабли 8: Относительные пути при index.php → output/index.html
```

**Профилактика:** В PHP double-quoted строках пиши `'` (одинарную кавычку) напрямую — она не требует экранирования. `\'` никогда не используй в PHP DQ строках. Если нужно экранировать — используй `\"` для двойных кавычек и просто `'` для одинарных.

**Связанные грабли:** Грабли 9 (обратная ситуация — `\"` в одинарных кавычках PHP).

### Грабли 8: Относительные пути при index.php → output/index.html

Если `index.php` в корне проекта читает и выводит `output/index.html`, относительные пути `js/lucide.min.js` не работают — браузер ищет их относительно корня, а не `output/`.

**Симптомы:** lucide.js не загружается (404) → `lucide` undefined → `createIcons()` не выполняется → иконок нет, `openFullscreen` может быть не определён.

**Решение А (рекомендуемое):** Заменять пути в PHP перед выводом:
```php
// index.php
$content = file_get_contents('output/index.html');
$content = str_replace('src="js/', 'src="output/js/', $content);
$content = str_replace('href="js/', 'href="output/js/', $content);
$content = str_replace('src="images/', 'src="output/images/', $content);
$content = str_replace('src="video/', 'src="output/video/', $content);
echo $content;
```

**Решение Б (не рекомендуется):** `<base href="/start/output/">` — ломает якоря и другие ссылки.

**Решение В (альтернатива):** Скопировать JS/CSS в корневую папку.

**Проверка:**
```bash
curl -s http://site/ | grep -o 'src="[^"]*lucide[^"]*"'
# Должно показывать: src="output/js/lucide.min.js?v=..."
# Если src="js/lucide.min.js" — пути не исправлены, будут 404
```

### Грабли 9: PHP `str_replace` с одинарными кавычками — `\"` НЕ экранирует `"`

**Симптом:** В index.php пути к скриптам не заменяются. `curl -s http://site/ | grep 'src="js/'` показывает `src="js/lucide.min.js"` вместо `src="output/js/lucide.min.js"`. Все относительные пути остаются как в output/index.html. Иконки не грузятся, JS не выполняется.

**Причина:** В PHP одинарных кавычках `\"` — это **не экранированная двойная кавычка**, а два литеральных символа: обратный слеш `\` + двойная кавычка `"`.

```php
// index.php

// ❌ НЕ РАБОТАЕТ — ищет src=\"js/ (с обратным слешем!)
$content = str_replace('src=\"js/', 'src=\"output/js/', $content);

// ✅ РАБОТАЕТ — ищет src="js/ (простая двойная кавычка)
$content = str_replace('src="js/', 'src="output/js/', $content);
```

**Почему так происходит:**
- PHP одинарные кавычки (`'...'`) распознают только `\\` (экран. обратный слеш) и `\'` (экранированная кавычка)
- `\"` в одинарных кавычках — это просто слеш + кавычка, не escape-последовательность
- В HTML пути пишутся без слеша: `src="js/..."`
- `str_replace('src=\"js/', ...)` никогда не совпадёт с `src="js/..."` в HTML
- В результате пути НЕ заменяются, и браузер ищет файлы относительно корня сайта

**Диагностика:**

```bash
# Сервер отдаёт правильный HTML с путями js/ вместо output/js/?
curl -s http://site/ | grep -o 'src="[^"]*lucide[^"]*"'
# → src="js/lucide.min.js"  ← пути НЕ исправлены, баг в str_replace

# Проверка шестнадцатеричного содержимого PHP-строки
# В PHP: 'src=\"js/' — char by char: s r c = \ " j s /
# В HTML: src="js/ — char by char: s r c = " j s /
# Разница: слеш перед кавычкой!
```

**Фикс:** Заменить все `'src=\"...'` на `'src="...'` в index.php, убрать обратные слеши перед кавычками внутри одинарных PHP-строк.

**Профилактика:** При использовании `str_replace` в PHP:
- В одинарных кавычках: пиши `'src="js/'` (прямая двойная кавычка)
- В двойных кавычках: пиши `"src=\"js/\""` (экранированная двойная кавычка)
- Не путай синтаксис PHP с синтаксисом JSON или JS

**Проверка фикса (hex):**
```bash
docker exec cms-php sh -c 'cat /var/www/html/start/index.php | grep -o "src.*js/" | head -1 | od -c'
# Должно показать: s r c = " j s /   (нет \ перед ")
# Если есть \ — строка не сработает
```

**Связанные грабли:** Грабли 7 (PHP-экранирование в двойных кавычках) — обратная ситуация.

### Грабли 10: Кэш браузера при правках PHP/HTML

После исправления PHP-файла на сервере браузер может показывать старый закешированный HTML. Симптомы:
- `curl -s` возвращает правильный код, но в браузере — старый
- JS-консоль показывает `\"data-lucide\"` (битый), а hex на сервере — `"data-lucide"` (корректный)

**Anti-cache меры:**
1. **Cache-Control заголовки** в index.php:
   ```php
   header('Cache-Control: no-cache, no-store, must-revalidate');
   header('Pragma: no-cache');
   header('Expires: 0');
   ```
2. **Версионирование скриптов** в build.php при генерации HTML:
   ```php
   '. '<script src="js/lucide.min.js?v=' . time() . '"></script>'
   ```
3. **Пользователю:** `Ctrl+Shift+R` (жёсткая перезагрузка) или F12 → Network → Disable cache

### Грабли 2: `textContent` vs `innerHTML` в JS
Когда вставляешь HTML с lucide-иконками через JS, используй `innerHTML`, НЕ `textContent`:

```javascript
// ❌ Будет показан как текст: '<i data-lucide="refresh-cw"></i>'
btn.textContent = '<i data-lucide="refresh-cw"></i> Собрать сайт';

// ✅ Вставится как HTML, lucide.createIcons() превратит в SVG
btn.innerHTML = '<i data-lucide="refresh-cw"></i> Собрать сайт';
try { lucide.createIcons(); } catch(e) {}
```

После `innerHTML` с `<i data-lucide="">` ВСЕГДА вызывай `lucide.createIcons()`.

### Грабли 3: inline SVG на тёмном фоне
SVG логотипа школы (из `config.json`) имеет тёмные fill (`#293753`, `#82B343`). На тёмном фоне админки (`#0F172A`) они не видны.

**Фикс:** менять fill на светлые цвета через sed/Python перед вставкой:
```python
svg = svg.replace('fill:#293753', 'fill:#CBD5E1')  # светло-серый
svg = svg.replace('fill:#82B343', 'fill:#A3E635')  # салатовый
```

### Грабли 4: CSS селекторы без скоупа
Когда генерируешь CSS для `[data-cat-color]`, ВСЕГДА указывай элемент:

```css
/* ❌ Применяется и к menu-category (заголовки) */
[data-cat-color="#3B82F6"]:hover { border-color: #3B82F6; }

/* ✅ Только к пунктам меню */
.section-menu li[data-cat-color="#3B82F6"]:hover { border-color: #3B82F6; }

/* ✅ Только к заголовкам категорий (только ::before) */
.menu-category[data-cat-color="#3B82F6"]::before { background: #3B82F6; }
```

Без скоупа hover-эффекты применяются к заголовкам категорий — это баг.

### Грабли 17: `href="/"` в editor.html — возвращает в корень домена, а не в папку проекта

**Симптом:** Кнопка «Назад» в GrapesJS редакторе (`editor.html`) ведёт на `http://domain:8093/` (корень домена), а не на `http://domain:8093/start/` (админка). Пользователь видит 404 или другой сайт.

**Причина:** `href="/"` — абсолютный путь от корня домена. Если проект находится в подпапке (`/start/`), относительный путь `./` корректно ведёт в ту же папку, а `/` — в корень веб-сервера.

**Фикс — все навигационные ссылки должны быть относительными (`./`):**
```html
<!-- ❌ Неправильно — ведёт в корень домена -->
<a class="btn btn-back" href="/">Назад</a>

<!-- ✅ Правильно — ведёт в текущую папку -->
<a class="btn btn-back" href="./">Назад</a>
```

**Проверка — нет ли абсолютных путей без `/start/`:**
```bash
# В admin.php и editor.html не должно быть href="/" (кроме внешних ссылок)
docker exec cms-php sh -c 'grep -n "href=\"/\"" /var/www/html/start/admin.php /var/www/html/start/editor.html'

# Должно быть 0 совпадений (все ссылки ./)
```
При редактировании head.html через пайп:
```bash
# ❌ Если sed упадёт — файл станет пустым
cat head.html | sed 's/.../' | ssh ... "cat > head.html"
```
Всегда делай backup ДО редактирования шаблонов.

### Грабли 15: build.php — куда генерировать index.html

**Пользовательское предпочтение (Фёдор, 2026-07-07):** Итоговый HTML в корне проекта, без папки `output/` в URL.

**Текущее состояние:**
```php
// api/build.php:
$outputFile = __DIR__ . '/../index.html';  // → /var/www/html/start/index.html
```
`index.php` → `index.php.bak`. Apache/Nginx отдаёт `index.html` как статику.

**Проверка:**
```bash
grep 'outputFile' /var/www/html/start/api/build.php
# Должно: $outputFile = __DIR__ . '/../index.html';
```

### Грабли 16: Legacy `/var/www/html/output/` на уровне корня контейнера

**Симптом:** После удаления `start/output/index.html` пользователь всё равно видит страницу по `/output/index.html`. Кэш не помогает.

**Причина:** В контейнере cms-php ДВЕ папки:
- `/var/www/html/start/output/` — подпапка CMS (удалена)
- `/var/www/html/output/` — отдельная папка на уровне корня, отдаётся как `http://host:8093/output/`

**Фикс:**
```bash
docker exec cms-php sh -c 'rm -rf /var/www/html/output && echo deleted'
curl -s -o /dev/null -w '%{http_code}' 'http://localhost:8093/output/'  # → 404
```

### Грабли 18: Удаление функций из editor.html — всегда сначала делать backup

**Симптом:** Пользователь просит удалить кнопку/функцию. Вы удаляете, и ломаете editor.html, потому что не сделали backup.

**Причина:** У editor.html **нет** золотой версии (в отличие от admin.php). Любое некорректное удаление кода — и редактор перестаёт работать.

**Фикс — всегда делать backup editor.html перед любым редактированием:**
```bash
docker exec cms-php sh -c 'cp /var/www/html/start/editor.html /var/www/html/start/editor.html.bak.$(date +%Y%m%d_%H%M%S)'
```

**При массовом удалении (функция + кнопка):**
1. Backup editor.html
2. Прочитать весь файл через execute_code (не terminal — shell ломает кавычки)
3. Удалить точными строками в Python
4. Проверить баланс скобок после записи
5. Тест: открыть editor.html в браузере

**Диагностика после удаления:** 
```python
# Проверить, что все критические функции на месте
crucial = ['loadSects', 'loadSection', 'registerComponentTypes', 'preview', 'save']
for fn in crucial:
    if fn in content: print(f"OK {fn}") else print(f"MISSING {fn}!")
# Проверить баланс скобок
print({: content.count('{'), '}': content.count('}')})
```

### Грабли 19: canvasCss — отступы в редакторе НЕ влияют на сайт

**Ситуация:** Пользователь хочет увеличить отступы между элементами в GrapesJS редакторе, чтобы визуально понимать вложенность блоков.

**Решение — canvasCss (стили только для canvas редактора):**

```javascript
// В editor.html, в конфиге grapesjs.init():
editor = grapesjs.init({
  canvasCss: '.section-block>*{margin:14px!important}',  // ← только в редакторе!
  ...
});
```

**Правила:**
- `canvasCss` — применяется ТОЛЬКО внутри iframe редактора, на реальный сайт не влияет
- `!important` в canvasCss — допустим, т.к. нужно перебить дефолтные стили сайта внутри canvas
- Для grid-контейнеров margin убирать: `.section-block>.grid,.section-block>.grid>*{margin:0!important}`

**Типовые стили для читаемости в редакторе:**
```javascript
canvasCss: '.section-block>*{margin:14px!important}' +
  // Grid — без margin, только gap
  '.section-block>.grid,.section-block>.grid>*{margin:0!important}' +
  '.section-block>.grid{display:grid;gap:16px}' +
  // Аккордеон — увеличенные отступы
  '.accordion-item{margin-bottom:10px;border-radius:8px!important}' +
  '.accordion-header{padding:14px 20px;background:var(--surface2)}' +
  '.accordion-body{padding:16px 20px}'
```

**Пользовательское предпочтение (Фёдор, 2026-07-07):** 
- Видимая иерархия элементов — приоритет. Если элементы визуально накладываются — непонятно, где какой уровень вложенности.
- Отступы должны быть со всех сторон (margin), не только снизу.
- Для grid и его детей margin обнуляем, чтобы не ломать сетку.

### Грабли 20: Кнопка-функция, которую пользователь считает неправильной — удалять полностью

**Ситуация:** Пользователь говорит «этот функционал сделан неправильно, не нужно». Например, кнопка «➕ Пункт» и функция `addAccordionSection()` для аккордеона.

**Протокол удаления:**
1. Backup editor.html (см. Грабли 18)
2. Удалить кнопку из HTML (точная строка с class и onclick)
3. Удалить функцию целиком (от `function addAccordionSection()` до её закрывающей скобки)
4. Проверить баланс скобок после записи
5. Проверить, что не задел соседние функции (grep на оставшиеся функции)
6. Может потребоваться Ctrl+Shift+R в браузере

**Контрольный вопрос пользователю:** «Только кнопку убрать или весь тип компонента тоже?» — аккордеон как блок может остаться в палитре, даже если кнопка добавления пунктов убрана.

## 🎯 Проверенные паттерны изменений (из реальных сессий)

> См. также: `references/accordion-plugins.md` — полное описание найденных плагинов аккордеона с опциями и совместимостью.

### Паттерн A: Замена эмодзи на lucide иконки

Не пытайся делать это `patch`-запросами — их слишком много. Используй Python-скрипт через `execute_code` или `terminal`:

```python
# Шаблон замены эмодзи на lucide через Python
import re
content = open('admin.php').read()

# Все замены делаются одним проходом
replacements = {
    '📄': '<i data-lucide="file-text" style="width:16px;height:16px"></i>',
    '🏷️': '<i data-lucide="tag" style="width:16px;height:16px"></i>',
    '⚙️': '<i data-lucide="settings" style="width:16px;height:16px"></i>',
    '✏️': '<i data-lucide="edit-3" style="width:16px;height:16px"></i>',
    '🌐': '<i data-lucide="globe" style="width:16px;height:16px"></i>',
    '♻️': '<i data-lucide="refresh-cw" style="width:14px;height:14px"></i>',
    '🗑️': '<i data-lucide="trash-2" style="width:14px;height:14px"></i>',
    '💾': '<i data-lucide="save" style="width:14px;height:14px"></i>',
    '➕': '<i data-lucide="plus" style="width:12px;height:12px"></i>',
    '⏳': '<i data-lucide="clock" style="width:14px;height:14px"></i>',
    '🎾': '',  # заменяется на логотип школы
}

for old, new in replacements.items():
    content = content.replace(old, new)

# Проверка оставшихся эмодзи
emojis = re.findall('[\U0001F300-\U0001FAFF\U00002600-\U000027BF]', content)
for e in sorted(set(emojis)):
    print(f'{e}: {content.count(e)}')

open('admin.php', 'w').write(content)
```

**Категории эмодзи которые НЕ нужно заменять:**
- ❓ — пользователь просил оставить как fallback для отсутствующей иконки
- ✅, ❌ — статусные сообщения (toast, уведомления)
- ▶ — стрелка сворачивания категории (UI-элемент)
- × — кнопка закрытия/удаления

**Важно:** Некоторые эмодзи имеют variation selector U+FE0F (например, ✏️ vs ✏). Оба варианта нужно проверять через regex.

### Паттерн B: Добавление модалки иконок

Модалка выбора иконок — стандартная для этого проекта. Состоит из 3 частей:

**1. HTML модалки** — добавляется перед editModal:
```html
<!-- Modal: Выбор иконки -->
<div id="iconModal" class="modal-overlay modal" style="z-index:3000"
     onclick="if(event.target===this)closeIconPicker()">
  <div class="modal-content" onclick="event.stopPropagation()" style="width:500px;max-width:92vw">
    <h3>Выберите иконку</h3>
    <input type="text" id="iconSearch" class="cfg-input" style="margin-bottom:8px"
           placeholder="Поиск..." oninput="filterIcons()" autofocus>
    <div id="iconGrid" class="icon-picker-grid"></div>
    <div id="iconCount" style="font-size:11px;color:var(--text3);margin-top:6px;text-align:center"></div>
    <div class="modal-actions">
      <button class="btn" onclick="closeIconPicker()">Отмена</button>
    </div>
  </div>
</div>
```

**2. Кнопка «Выбрать»** — рядом с полем ввода иконки в editForm:
```html
<button class="btn btn-xs" onclick="openIconPicker()" type="button"
        style="padding:6px 10px;background:var(--green-light);color:var(--green);
               border:1px solid var(--green);white-space:nowrap;flex-shrink:0">Выбрать</button>
```

**3. JS функции** — перед `load();` в конце скрипта: `ALL_ICONS`, `openIconPicker()`, `closeIconPicker()`, `renderIcons()`, `filterIcons()`, `selectIcon()`. Смотри `references/lucide-icons.md` для точного кода.

CSS для icon-picker уже есть в оригинальном admin.css (из бэкапа 20260702_000646) — `.icon-picker-grid`, `.icon-picker-item`, `.icon-search`, `.icon-picker-count`.

### Паттерн C: Добавление логотипа школы

Логотип школы лежит в `./images/acetennis_logo.svg`. Вставляется в `.sidebar-logo-icon`:

### Паттерн D: GrapesJS — кастомные типы компонентов

Для решения проблем с редактированием встроенных элементов (аккордеоны, тултипы, модальные окна) в GrapESJS editor.html используй два подхода:

**1. canvasCss — сделать скрытые элементы видимыми в редакторе**

Аккордеоны скрыты через CSS (`height: 0`). GrapesJS отображает их как пустые блоки. Добавь `canvasCss` в конфиг инициализации редактора:

```javascript
editor = grapesjs.init({
  container: '#gjs',
  canvas: { 
    styles: ['output/site.css'], 
    scripts: ['js/lucide.min.js'] 
  },
  canvasCss: '.accordion-body{height:auto!important}',  // ← раскрыть аккордеоны
  ...
});
```

**2. dc.addType — кастомный тип компонента с traits**

Для элементов, чьи атрибуты не видны в редакторе (например `data-tippy-content`), создай кастомный тип компонента с traits в `registerComponentTypes()`:

```javascript
function registerComponentTypes(ed) {
  var dc = ed.DomComponents;

  // Tooltip — data-tippy-content как trait
  dc.addType('gjs-tip', {
    isComponent: function(el) {
      if (el && el.classList && el.classList.contains('tip')) {
        return { type: 'gjs-tip' };
      }
    },
    model: {
      defaults: {
        name: 'Подсказка',
        draggable: true,
        droppable: false,
        traits: [
          { type: 'text', name: 'data-tippy-content', label: 'Текст подсказки' }
        ]
      },
      init: function() { this.set('name', 'Подсказка'); }
    }
  });
  
  // ... другие типы
}
```

### Паттерн E: Авто-пересборка сайта после сохранения

**Проблема:** После сохранения секции через редактор или настройки через админку changes сохраняются в `sections.json`/`config.json`, но `index.html` не обновляется. Пользователь видит «Сохранено», но на сайте — старый контент.

**Решение:** Добавлять вызов `api/build.php` (GET) после каждого успешного сохранения.

**В editor.html (save function — реализовано 2026-07-07):**
```javascript
if (d.ok) { 
  t('✅ Сохранено!', 'success');
  // Auto-rebuild site
  try {
    var br = await fetch('api/build.php');
    var bd = await br.json();
    if (bd.ok) { t('🔄 Сайт обновлён (' + Math.round((bd.size||0)/1024) + ' KB)', 'success'); }
  } catch(e) {}
}
```

**В admin.php (saveEdit, saveConfig, confirmDelete — если ещё не добавлено):**
```javascript
// После успешного сохранения — пересобрать сайт
if ((await r.json()).ok) { 
  toast('✅ Сохранено');
  await rebuild();  // ← пересборка
}
```

**Где добавить:**
- `saveEdit()` — сохранение заголовка/иконки/описания секции
- `saveConfig()` — сохранение контактов/настроек
- `confirmDelete()` — удаление секции
- `updateCategory()` — переименование категории
- `deleteCategory()` — удаление категории
- `addCategory()` — создание категории

**⚠️ ВАЖНО:** `rebuild()` в admin.php — уже `async function rebuild()`. В консоли браузера можно вызвать напрямую для диагностики.

### Паттерн G: Bottom-Sheet для модальных разделов сайта (v2 — openMode)

**Когда:** Нужно, чтобы определённые разделы сайта открывались как панель снизу (bottom-sheet), а не полноэкранно.

**Где:** build.php (генерация), data/sections.json (сохранение настройки), admin.php (UI).

**Принцип (v2):** Каждая секция имеет поле `openMode` (`fullscreen` | `bottom-sheet`). Build.php читает его и генерирует правильный HTML. Универсальная функция `openSection(id)` маршрутизирует открытие секции в зависимости от её `openMode`. Anchor-ссылки `<a href="#section-id">` перехватываются и открывают секцию с правильным режимом.

**Важно:** Старая версия (хардкод `['fs-booking-panel', 'fs-contacts']`) заменена на динамическую через `openMode`. Подробнее: `references/bottom-sheet.md`.

---

### Паттерн F: GrapesJS-аккордеон — реализация

**⚠️ 2026-07-07: Кнопка «➕ Пункт» и функция `addAccordionSection()` удалены по просьбе пользователя.** Фёдор посчитал функционал неправильным — кнопка и всё, что к ней относится, удалены из editor.html. Аккордеон как блок остался в палитре, секции добавляются через копирование существующих.

**Итоговое решение: кастомный компонент в editor.html (без внешних плагинов)**

Внешние плагины (`grapesjs-accordion`, `grapesjs-accordion-builder`) используют свои CSS-классы, несовместимые с проектом. Проще написать свой компонент прямо в `registerComponentTypes()` editor.html, используя существующие CSS-классы (`.accordion`, `.accordion-item`, `.accordion-header`, `.accordion-body`).

**Архитектура (v2 — иерархическая):**

```
gjs-accordion (.accordion)
  └─ gjs-accordion-section (.accordion-item)
       ├─ accordion-header (.accordion-header) ← double-click editable
       └─ accordion-body (.accordion-body) ← droppable
```

**Ключевые моменты реализации:**

1. **Кастомный trait `button-action`** — кнопка в панели свойств (из grapesjs-accordion-builder). Регистрируется через `trm.addType('button-action', { createInput, onRender })`. Кнопка отображается в Traits Manager, когда выделена обёртка аккордеона.

2. **Кнопка «➕ Пункт» в шапке редактора** — когда Traits Manager не виден/не используется. Зелёная кнопка в `.header-right`, вызывает `addAccordionSection()`.

3. **Два способа добавить пункт:** traits-кнопка (если Traits панель видна) + кнопка в шапке (всегда видна).

4. **Типы:** только обёртка и пункт. Header и body — обычные div, кастомные типы для них не нужны.

5. **Имя компонента пункта:** `gjs-accordion-section` (не `gjs-accordion-item`), чтобы не путать с item.

6. **Пользовательское предпочтение (Фёдор):** Traits Manager не используется — кнопки должны быть ВИДИМЫМИ в интерфейсе, не в скрытых панелях.

**Полный код, примеры, под-блоки и поток пользователя:** `references/accordion-plugins.md`

**Эволюция (2026-07-02):**

| Этап | Подход | Статус |
|------|--------|--------|
| 1 | Static HTML | Работает, нередактируемый |
| 2 | `type:'button'` в traits | ❌ не работает в v0.23.2 |
| 3 | Panels.addButton('views') | ✅ кнопка в скрытой панели |
| 4 | button-action trait + header кнопка | ✅ работает, если Traits Manager виден |
| 5 | Упрощённый (без traits, двойной клик) | ✅ текущее, пользователь доволен |
| 6 | **2026-07-07:** Кнопка «➕ Пункт» удалена, addAccordionSection() выпилена | ✅ фича убрана, пользователь просил |

```html
<div class="sidebar-logo-icon">
  <img src="./images/acetennis_logo.svg" alt="Эйс" style="width:28px;height:28px">
</div>
```

Все пути в admin.php должны быть относительными (`./images/...`), не абсолютными (`/images/...`).

---

### Пайплайн сборки и диагностика «сайт не обновляется»

### Архитектура рендеринга

```

Редактор (editor.html) / Админка (admin.php)
      │                    │
      ▼ POST               ▼ saveEdit/saveConfig/delete
 api/sections.php      api/sections.php
      │                    │
      ▼                    ▼
 api/sections.php ────► api/build.php ──► index.html (корень проекта)
                                           ──► http://91.132.57.16:8093/start/
```

**Три уровня хранения:**
| Уровень | Файл | Что содержит |
|---|---|---|
| **Редактируемые данные** | `data/sections.json` | Сырые HTML/CSS каждой секции |
| **Собранный сайт** | `index.html` (в корне проекта) | Финальный HTML с меню, блоками, скриптами |
| **Точка входа** | `index.html` (статический файл) | Apache/Nginx отдаёт напрямую, без PHP-прослойки |

**Важно:** `index.php` удалён (переименован в `.bak`). `index.html` отдаётся как статика — быстрее, без замены путей.  
JS/CSS/изображения остались на своих местах (`js/`, `images/`, `video/`).

### Диагностика «редактировал, сохранил, но на сайте не отображается»

**Шаг 1 — Сравнить даты изменения:**
```bash
docker exec cms-php sh -c 'ls -la /var/www/html/start/data/sections.json /var/www/html/start/index.html'
```
Если `sections.json` свежее, а `index.html` старый — сайт не пересобран после правок.

**Шаг 2 — Проверить сборку вручную:**
```bash
# Вызвать build.php напрямую
docker exec cms-php sh -c 'cd /var/www/html/start/api && php build.php'
# Проверить, что корневой index.html обновился
docker exec cms-php sh -c 'ls -la /var/www/html/start/index.html'
```

**Шаг 3 — Проверить rebuild() в админке:**
В админке кнопка «Собрать сайт» вызывает `rebuild()`:
```javascript
async function rebuild() {
  const btn = document.querySelector('.btn-success');
  btn.innerHTML = '... Собираю...';
  try {
    const r = await fetch('./api/build.php');      // GET, не POST
    const data = await r.json();
    // data = {ok: true, message: "Saved", size: N}
  } catch(e) { /* ошибка */ }
}
```
Проверить в консоли браузера:
```javascript
rebuild().then(() => console.log('OK')).catch(e => console.error(e));
```

**Шаг 4 — Проверить кэш браузера:**
`index.php` уже отправляет `Cache-Control: no-cache`. Но если build не вызван — файл старый.
Жёсткая перезагрузка: `Ctrl+Shift+R` или F12 → Network → Disable cache.

### Известные грабли сборки

| Симптом | Причина | Фикс |
|---|---|---|
| sections.json свежий, output/index.html старый | build() не вызван после save | Нажать «Собрать сайт» или вызвать `fetch('./api/build.php')` |
| rebuild() молча не срабатывает | `async function rebuild()` использует `await` — если не async, SyntaxError | Проверить: `typeof rebuild === 'function'` в консоли |
| Кнопка «Собрать сайт» нажата, но текст не меняется | `querySelector('.btn-success')` может найти другую кнопку | Проверить, что у кнопки уникальный класс |
| После сборки сайт показывает старый контент | Браузер закешировал страницу | `Ctrl+Shift+R` или F12 → Disable cache |

### Когда нужно пересобирать сайт

После каждого сохранения, которое меняет отображаемый контент:
- Редактирование секции в GrapesJS (editor.html → save)
- Изменение заголовка/иконки/описания секции (admin.php → saveEdit)
- Изменение настроек (admin.php → saveConfig)
- Удаление/создание секции (admin.php → confirmDelete)
- Изменение категорий (admin.php → updateCategory / deleteCategory / addCategory)

**Авто-пересборка** (см. Паттерн E) добавлена не везде — если её нет, изменения видны только после ручного нажатия «Собрать сайт».

## 🚨 Аварийный протокол

Если после деплоя что-то сломалось:

```bash
# 1. Откатить admin.php из последнего бэкапа
ssh root@172.17.0.1 "docker exec -i cms-php sh -c 'cat > /var/www/html/start/admin.php'" \
  < /root/backup/admin-СВЕЖИЙ.php

# 2. Если не помогло — откатить весь проект из «золотой версии»
ssh root@172.17.0.1 \
  "docker cp /root/start-20260702-ver-original.tar.gz cms-php:/tmp/ && \
   docker exec cms-php sh -c 'cd /var/www/html/start && tar xzf /tmp/start-20260702-ver-original.tar.gz'"

# 3. Сообщить пользователю: «Откатил до золотой версии, проблема решена»
```
