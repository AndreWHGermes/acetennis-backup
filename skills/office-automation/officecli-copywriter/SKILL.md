---
name: officecli-copywriter
description: 'Набор команд OfficeCLI для копирайтера: создание и редактирование Word-документов (договоры, КП, счета, акты) и Excel-таблиц (сметы, спецификации). Работает без Microsoft Office — единый бинарник.'
---

# OfficeCLI для копирайтера

OfficeCLI — CLI-утилита для Word (.docx), Excel (.xlsx) и PowerPoint (.pptx). Создана специально для AI-агентов. Один бинарник, без Office, без зависимостей.

## Установка

Если OfficeCLI не установлен:

```bash
curl -fsSL https://raw.githubusercontent.com/iOfficeAI/OfficeCLI/main/install.sh | bash
```

На серверах без libicu (например, в Docker-контейнерах) запускать с флагом:

```bash
export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1
officecli --version   # проверить установку
```

**Важно:** после установки перезагрузить PATH или явно указать `export PATH="$HOME/.local/bin:$PATH"`.

---

## Стратегия работы с документами

**L1 → L2 → L3**
1. **L1: Прочитать** — `view`, `get`, `query`, `view issues`
2. **L2: DOM-правки** — `set`, `add`, `remove`, `move`
3. **L3: Сырой XML** — `raw`, `raw-set` (когда L2 не хватает)

Всегда добавляйте `--json` для структурированного вывода.

---

## Word (.docx) — основные команды

### Создать документ

```bash
officecli create document.docx
```

### Прочитать документ

```bash
officecli view document.docx text              # Простой текст
officecli view document.docx outline           # Структура документа
officecli view document.docx annotated         # Текст с разметкой форматирования
officecli view document.docx issues            # Проблемы форматирования (пустые строки, отступы)
officecli view document.docx html              # HTML-превью (открыть в браузере)
officecli view document.docx screenshot -o page.png  # Скриншот страницы
officecli get document.docx '/body/p[3]' --json      # Получить конкретный параграф
officecli query document.docx 'paragraph[style=Normal]'  # Найти все параграфы со стилем
```

### Редактировать

```bash
# Добавить параграф
officecli add document.docx /body --type paragraph --prop text="Новый текст" --prop style=Normal

# Изменить текст в параграфе
officecli set document.docx '/body/p[3]' --prop text="Новый текст параграфа"

# Найти и заменить текст (по всему документу)
officecli set document.docx / --find "Старый текст" --replace "Новый текст"

# Найти и отформатировать
officecli set document.docx / --find "ключевая фраза" --prop bold=true --prop color=FF0000

# Удалить параграф
officecli remove document.docx '/body/p[4]'

# Переместить параграф
officecli move document.docx '/body/p[5]' --to /body --index 1
```

### Продвинутая работа с текстом

```bash
# Добавить таблицу
officecli add document.docx /body --type table --prop rows=5 --prop cols=3
officecli set document.docx '/body/tbl[1]/tr[1]/tc[1]' --prop text="Заголовок"

# Проверить корректность
officecli validate document.docx

# Resident mode (держать открытым для серии правок)
officecli open document.docx
officecli set document.docx '/body/p[2]' --prop bold=true
officecli set document.docx '/body/p[3]' --prop italic=true
officecli close document.docx
```

---

## Excel (.xlsx) — основные команды

```bash
# Создать книгу
officecli create table.xlsx

# Установить значения ячеек
officecli set table.xlsx /Sheet1/A1 --prop value="Наименование" --prop bold=true
officecli set table.xlsx /Sheet1/A2 --prop value="Товар 1"
officecli set table.xlsx /Sheet1/B2 --prop value=1000

# Прочитать
officecli view table.xlsx text --cols A,B,C   # Только колонки A,B,C
officecli get table.xlsx /Sheet1/A1 --json     # Конкретная ячейка

# Добавить строку
officecli add table.xlsx /Sheet1 --type row --index 5
officecli set table.xlsx /Sheet1/A5 --prop value="Новый товар"

# Создать сводную таблицу
officecli add table.xlsx /Sheet2 --type pivottable \
  --prop source="Sheet1!A1:E100" --prop rows=Категория \
  --prop values="Сумма:sum"
```

---

## Шаблоны и слияние (merge)

Создайте шаблон .docx с `{{placeholders}}`, затем заполните данными:

```bash
officecli merge template.docx output.docx '{"client":"ООО «Ромашка»","sum":"150 000"}'
officecli merge template.docx output.docx data.json   # из JSON-файла
```

Удобно для массовой генерации договоров, актов, счетов.

---

## Типовые задачи копирайтера

### 1. Убрать пустые строки и разрывы в договоре

```bash
officecli view contract.docx issues   # Показать проблемы
```

Для удаления лишних пустых параграфов используйте python3 (через python-docx) или `raw-set`.

### 2. Удалить скрытые column breaks (разрывы колонок)

```bash
# Проверить raw XML на наличие column breaks
officecli raw contract.docx /document | grep -i 'w:br\|column'

# Если есть <w:br w:type="column"/> — удалить через raw-set:
officecli raw-set contract.docx /document --xpath "//w:br[@w:type='column']" --action remove
```

### 3. Склеить разорванные предложения

Если предложение разорвано пустыми параграфами:

```bash
# Проверить текст
officecli view contract.docx text | grep -A2 "часть текста"

# Восстановить — удалить пустые параграфы
officecli remove contract.docx '/body/p[X]'   # подставить номер пустого параграфа
```

### 4. Создать КП (коммерческое предложение) с таблицей

```bash
officecli create kp.docx
officecli add kp.docx /body --type paragraph --prop text="Коммерческое предложение" --prop style=Title
officecli add kp.docx /body --type paragraph --prop text="Дата: 10.07.2026"
officecli add kp.docx /body --type table --prop rows=10 --prop cols=5

# Заполнить заголовки
officecli set kp.docx '/body/tbl[1]/tr[1]/tc[1]' --prop text="№"
officecli set kp.docx '/body/tbl[1]/tr[1]/tc[2]' --prop text="Наименование"
officecli set kp.docx '/body/tbl[1]/tr[1]/tc[3]' --prop text="Кол-во"
officecli set kp.docx '/body/tbl[1]/tr[1]/tc[4]' --prop text="Цена"
officecli set kp.docx '/body/tbl[1]/tr[1]/tc[5]' --prop text="Сумма"
```

### 5. Массовое увеличение цен на N%

Через merge с JSON:

```bash
# Создать JSON с новыми ценами
echo '{"items":[{"name":"Замер","price":4550},{"name":"Проект","price":6500}]}' > data.json

# Заполнить шаблон
officecli merge template-kp.docx kp-final.docx data.json
```

### 6. Преобразовать PDF в текст для анализа

OfficeCLI не читает PDF напрямую. Используйте:

```bash
pdf2txt.py input.pdf > output.txt
```

---

## Особенности и pitfalls

| Ситуация | Решение |
|----------|---------|
| `officecli` не найден после установки | `export PATH="$HOME/.local/bin:$PATH"` |
| `Couldn't find a valid ICU package` | `export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1` перед запуском |
| Нужно сделать много правок подряд | Используйте `open` / `close` — resident mode |
| Не уверены в названии свойства | `officecli help docx paragraph` — покажет все свойства |
| Файл занят другой программой | Закрыть в Word/Excel, затем `officecli open` |
| Сломанный документ после правок | `officecli validate file.docx` — покажет ошибки XML |
| Найти скрытые разрывы | `officecli raw file.docx /document | grep -i 'w:br'` |
| **Внешняя правка файла** | **OfficeCLI держит файл в памяти (resident). Если изменить .docx через Python/lxml, а потом вызвать `officecli view` — покажет старую версию. А `officecli close` перезапишет диск старой. Фикс: `officecli close file.docx` ДО внешней правки.** |
| **Проверить разрывы разделов** | `grep -c 'w:sectPr'` в raw XML должен вернуть 1. Если >1 — лишние sectPr создают page breaks. Удалить через lxml. |
| **Экспорт DOTNET_SYSTEM_GLOBALIZATION_INVARIANT** | Добавить в `~/.bashrc`: `export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1` |

---

## Примеры конкретных документов

### Договор подряда

```bash
officecli create contract.docx

# Заголовок
officecli add contract.docx /body --type paragraph --prop text="Договор подряда № 1006" --prop style=Title

# Дата
officecli add contract.docx /body --type paragraph --prop text="г. Санкт-Петербург	10.07.2026"

# Преамбула
officecli add contract.docx /body --type paragraph --prop text="Общество с ограниченной ответственностью «Заказчик»..." --prop style=Normal

# Раздел
officecli add contract.docx /body --type paragraph --prop text="1. Предмет Договора" --prop style=Heading1

# Пункт
officecli add contract.docx /body --type paragraph --prop text="1.1. Подрядчик обязуется выполнить работы..." --prop style=Normal

# Таблица реквизитов
officecli add contract.docx /body --type table --prop rows=15 --prop cols=2
```

### Спецификация (таблица Excel)

```bash
officecli create spec.xlsx

officecli set spec.xlsx /Sheet1/A1 --prop value="№" --prop bold=true
officecli set spec.xlsx /Sheet1/B1 --prop value="Наименование работ" --prop bold=true
officecli set spec.xlsx /Sheet1/C1 --prop value="Кол-во" --prop bold=true
officecli set spec.xlsx /Sheet1/D1 --prop value="Цена" --prop bold=true
officecli set spec.xlsx /Sheet1/E1 --prop value="Сумма" --prop bold=true

# Заполнить строки
officecli set spec.xlsx /Sheet1/A2 --prop value=1
officecli set spec.xlsx /Sheet1/B2 --prop value="Изготовление каркаса"
officecli set spec.xlsx /Sheet1/C2 --prop value=1
officecli set spec.xlsx /Sheet1/D2 --prop value=73500
officecli set spec.xlsx /Sheet1/E2 --prop value=73500
```

### Акт выполненных работ

```bash
officecli create act.docx

officecli add act.docx /body --type paragraph --prop text="Акт выполненных работ № 1" --prop style=Title
officecli add act.docx /body --type paragraph --prop text="от 10.07.2026"
officecli add act.docx /body --type paragraph --prop text="Заказчик: ООО «Абсолют»"
officecli add act.docx /body --type paragraph --prop text="Подрядчик: ИП Никандров Л.А."
officecli add act.docx /body --type table --prop rows=5 --prop cols=4
```

---

## Автоматизация через batch

Для серии однотипных правок используйте batch-режим:

```bash
echo '[
  {"command":"set","path":"/body/p[3]","props":{"text":"Новый текст","bold":"true"}},
  {"command":"set","path":"/body/p[4]","props":{"color":"FF0000"}}
]' | officecli batch document.docx --json
```

Или dump → правим JSON → batch для копирования документов:

```bash
officecli dump template.docx -o blueprint.json
# правим blueprint.json
officecli batch new.docx --input blueprint.json
```

---

## Полезные сокращения

- `officecli --help` — полный список команд
- `officecli help docx paragraph` — все свойства параграфа
- `officecli help docx table` — все свойства таблицы
- `officecli help xlsx cell` — все свойства ячейки
- `officecli help docx` — все типы элементов Word
