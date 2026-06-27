# Root Cause: Почему pipe-таблицы превращаются в bullets на серверном Hermes

**Дата:** 26.06.2026
**Файл:** `/opt/hermes/agent/markdown_tables.py::realign_markdown_tables()`
**Функция:** `_render_block()` → `_render_vertical()` fallback

## Причина

Когда Hermes отправляет pipe-таблицу `| --- |`, текст проходит через
`realign_markdown_tables()` в `/opt/hermes/agent/markdown_tables.py`.

**Логика функции:**
1. Обнаруживает `| ... |` + divider `|---|---|` → распознаёт как таблицу
2. Измеряет ширину всех колонок через `wcwidth.wcswidth()`
3. Получает `panel_width` из терминала: `shutil.get_terminal_size((80,24)).columns - 12`
4. **Если ширина таблицы > panel_width → вызывает `_render_vertical()`**
5. `_render_vertical()` конвертирует таблицу в:
```
Компонент: Ярлык на рабочем столе
Статус: ✅ Запустить Hermes.bat
────────────────────────────────────────
```

## Условие триггера (из кода)

```python
horizontal_width = sum(widths) + 3 * ncols + 1
if available_width is not None and horizontal_width > max(available_width, 20):
    return _render_vertical(rows, ncols, available_width)
```

Параметры по умолчанию: терминал 80 колонок → panel_width = max(20, 80-12) = 68.

## Как это проявляется

| Таблица | Ширина | Влезает? |
|---|---|---|
| 2 колонки, короткие данные | ~50-60 | ✅ при 68 |
| 2 колонки, длинные данные | ~70-80 | ❌ > 68 → bullets |
| 3 колонки, средние данные | ~80-100 | ❌ > 68 → bullets |

## Почему на локальном Hermes (ПК) работает

1. Терминал Windows шире (120+ колонок) → panel_width = 108+
2. Даже 3-колоночные таблицы влезают

## Почему COLUMNS=200 не решает проблему полностью

- Установка `COLUMNS=200` через `echo 'COLUMNS=200' >> /opt/data/.env` + `hermes gateway restart`
- Panel_width становится 188 → таблицы влезают
- НО: gateway мог уже быть запущен ДО установки → env не подхватывается
- НУЖЕН restart gateway после изменения .env

## Проверка (без перезапуска)

```bash
COLUMNS=200 /opt/hermes/.venv/bin/python3 -c "
from agent.markdown_tables import realign_markdown_tables
import shutil
w = shutil.get_terminal_size((80,24)).columns - 12
print(realign_markdown_tables('''| Компонент | Статус |
|---|---|
| Ярлык | ✅ Запустить |''', w))
"
```

## Допустимые значения `final_response_markdown`

- `strip` (default) — срезает Markdown-синтаксис
- `render` — рендерит Markdown (НЕ отключает vertical fallback для таблиц)
- `raw` — оставляет как есть

## Telegram parse_mode

- `Markdown` — стандартный, не требует экранирования ✅
- `HTML` — `<b>`, `<code>`, `<pre>` работают, `<table>` ❌
- `MarkdownV2` — требует экранирования спецсимволов — не рекомендуется

**Вывод:** Причина не в parse_mode. Причина в `realign_markdown_tables()` в gateway.
Ни `final_response_markdown`, ни `telegram.parse_mode`, ни `COLUMNS` не отключают этот код
полностью — COLUMNS только меняет порог срабатывания.

## Важнейшее открытие (26.06.2026, вторая сессия)

**Проблема не в конфиге, а в версии gateway.**

Серверный Hermes: **v0.15.1** (29.05.2026)
Локальный Hermes (ПК): **v0.17.0** (19.06.2026)

Между ними ~3 недели разработки. В одной из этих версий код `realign_markdown_tables()`
был изменён или удалён. На v0.17.0 pipe-таблицы работают «из коробки» без костылей.

**Доказательство:** пользователь установил свежий Hermes на ПК (Windows),
никаких дополнительных настроек не делал — `##` заголовки, `|` таблицы и `---`
разделители работают сразу.

**Что это значит для будущих диагностик:**
1. Если pipe-таблицы не работают → **первым делом проверить версию**
2. `hermes --version` — если < v0.17.0, проблема может быть в gateway
3. Не тратить время на настройки parse_mode/final_response_markdown/COLUMNS
4. Единственное решение — обновление до v0.17.0+
5. До обновления — использовать ` ``` ` code block или скриншот как запасной вариант
