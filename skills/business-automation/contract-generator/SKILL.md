---
name: contract-generator
description: "Генерация договоров подряда из шаблона DOCX. Заполняет реквизиты заказчика, спецификацию (таблицу материалов), сумму, этапы оплаты, сроки. Два файла на выходе: договор + приложения."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
---

# Contract Generator — Договор подряда из шаблона DOCX

## Что делает

На основе шаблонов DOCX (договор + приложения) генерирует заполненные документы для нового заказчика.
Меняются: заказчик, адрес объекта, спецификация (таблица материалов), общая сумма, этапы оплаты, контакты, сроки.

## Исходники (шаблоны)

Шаблоны хранятся в `references/` этой папки:
- `Договор_шаблон.docx` — оригинальный шаблон договора с реквизитами Подрядчика
- `Приложения_шаблон.docx` — оригинальный шаблон приложений №1, №2, №3

**Никогда не редактировать шаблоны напрямую.** Каждый раз — копия из шаблона → заполнение → сохранение.

## Поля, которые меняются каждый раз

| Поле | Где в шаблоне | Пример |
|---|---|---|
| Номер договора | Заголовок «Договор подряда №» | 1006 |
| Дата | «г. Санкт-Петербург ___.» | 10.07.2026 |
| Заказчик (юрлицо) | Абзац «именуемый в дальнейшем Заказчик» | ООО «Абсолют» |
| Гендир заказчика | Там же | Мучичка Денис Иванович |
| Адрес объекта | Абзац «по адресу: ___» | Иннола Парк, Чемпионская ул. |
| ИНН/КПП заказчика | Таблица реквизитов | 7810597170 / 780501001 |
| ОГРН заказчика | Таблица реквизитов | 1107847252930 |
| Юр.адрес заказчика | Таблица реквизитов | 196084, СПб, Московский пр., д. 109 |
| р/с заказчика | Таблица реквизитов | 40702810120090004156 |
| Банк заказчика | Таблица реквизитов | Северо-Западный филиал, ЗАО "Банк Интеза" |
| Контакт заказчика | Таблица, строка «Телефон» | +7 911 235-05-08 (Али) |
| Контакт подрядчика | Таблица, строка «Телефон» | +7 981 722-76-65 (Илья) |
| Общая цена договора | П.4.1 | 400 000,00 ₽ |
| Этап 1 (предоплата) | П.4.2 | 300 000 ₽ |
| Этап 2 (доставка) | П.4.2 | 80 000 ₽ |
| Этап 3 (сдача) | П.4.2 | 20 000 ₽ |
| Позиции спецификации | Приложение №1 (2 таблицы) | Массив (№, Наименование, Кол-во, Цена, Сумма) |
| Срок изготовления | Приложение №3 | 45 рабочих дней |

## Критическое ограничение: python-docx + lxml

**Используем ВЫСОКОУРОВНЕВЫЙ python-docx API для заполнения** (`.paragraphs`, `.runs`, `.tables`, `.cells`).

**Используем НИЗКОУРОВНЕВЫЙ lxml для очистки шаблона и мержа** — через RAW ZIP (не через python-docx save).

Причина: python-docx оборачивает элементы в `CT_P` / `CT_R`, которые блокируют запись `.text` на элемент (`property 'text' has no setter`). Прямая работа с lxml через ZIP обходит это.

### Рабочая схема (3 стадии)

```
fix_docx(template)   # очистка element.text в шаблоне
       ↓
generate_from_template()  # python-docx API: заполнение полей
       ↓
fix_docx(output)     # очистка element.text в результате
       ↓
merge/table fixes    # только через w:t, не itertext()
```

### fix_docx — единственный надёжный способ очистить задвоения

```python
import zipfile, shutil
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def fix_docx(path):
    with zipfile.ZipFile(path, 'r') as z:
        files = {n: z.read(n) for n in z.namelist()}
    root = etree.fromstring(files['word/document.xml'])
    
    for elem in root.iter():
        tag = elem.tag.split('}')[-1]
        if tag != 't' and elem.text is not None:
            elem.text = None
    
    files['word/document.xml'] = etree.tostring(
        root, xml_declaration=True, encoding='UTF-8', standalone=True)
    
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for name, data in files.items():
            zout.writestr(name, data)
    shutil.move(tmp, path)
```

Эта функция ДОЛЖНА быть вызвана:
1. На шаблоне ДО генерации
2. На сгенерированном файле ПОСЛЕ сохранения python-docx

### Шаг 1 — Загрузка шаблона

```python
from docx import Document
doc = Document('references/Договор_шаблон.docx')
```

### Шаг 2 — Замена текста в параграфах

Текст в шаблоне может быть разбит на несколько runs. Простой `if old in r.text` не сработает.
**Правильный подход — очистить все runs и записать новое значение в первый run:**

```python
for p in doc.paragraphs:
    if 'именуемый в дальнейшем «Заказчик»' in p.text:
        for r in p.runs:
            r.text = ''
        p.runs[0].text = 'Новый текст с реквизитами заказчика'
        break
```

### Шаг 3 — Заполнение таблицы реквизитов

Доступ через `doc.tables[0]`. Ячейки: `table.rows[ri].cells[ci]`.

```python
t = doc.tables[0]
t.rows[1].cells[0].paragraphs[0].clear()
t.rows[1].cells[0].paragraphs[0].add_run('ООО «Абсолют»').font.size = Pt(9)
```

### Шаг 4 — Заполнение спецификации (Приложение №1)

Две таблицы: `doc2.tables[0]` (строки 1-15) и `doc2.tables[1]` (строки 16-26).

```python
all_rows = list(doc2.tables[0].rows) + list(doc2.tables[1].rows)
for idx, (num, name, qty, price, total) in enumerate(items):
    ri = idx + 1
    row = all_rows[ri]
    row.cells[0].paragraphs[0].clear()
    row.cells[0].paragraphs[0].add_run(num).font.size = Pt(7)
    # ... остальные ячейки
```

### Шаг 5 — Уменьшение подписных строк в договоре (важно!)

Таблица реквизитов в договоре имеет строки 14 и 15 с фиксированной высотой 756-754 (~2.6см).
После заполнения уменьшить до 400:

```python
from lxml import etree
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
w = lambda t: '{%s}%s' % (W, t)
for ri in [14, 15]:
    trPr = doc.tables[0].rows[ri]._tr.find(w('trPr'))
    if trPr is not None:
        th = trPr.find(w('trHeight'))
        if th is not None:
            th.set(w('val'), '400')
```

### Шаг 6 — Удаление пустых параграфов

```python
body = doc.element.body
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
w = lambda t: '{%s}%s' % (W, t)
ps = list(body.iterchildren(w('p')))
to_remove = []
i = 0
while i < len(ps):
    texts = list(ps[i].itertext())
    if not any(t.strip() for t in texts):
        run_end = i + 1
        while run_end < len(ps) and not any(t.strip() for t in ps[run_end].itertext()):
            run_end += 1
        if run_end - i >= 3:
            for j in range(i + 1, run_end):
                to_remove.append(ps[j])
        i = run_end
    else:
        i += 1
for p in to_remove:
    try: body.remove(p)
    except: pass
```

### Шаг 7 — Сохранение двух файлов

```python
doc.save('Договор_{number}.docx')
doc2.save('Приложения_{number}.docx')
```

## Питфоллы

### ❌ Разбитый текст на несколько runs
В шаблоне «Договор подряда №» разбит на 4 runs: «Договор», « », «подряда», « №». 
`replace_text()` через `if old in r.text` не найдёт.
**Фикс:** очищать все runs и писать в первый.

### ❌ Deepcopy XML ломает документ
Копирование вложенных XML-элементов (через `etree.SubElement` или `deepcopy(child)`) между разными документами ломает реляции стилей/нумерации.
**Фикс:** не объединять документы, не копировать XML. Только высокоуровневый API.

### ❌ `merge_paras()` создаёт дубли — itertext() включает element.text

При мерже двух параграфов в один через `p1.clear()` + `SubElement(w('r'))`:
- `p1.clear()` удаляет ДОЧЕРНИЕ элементы, но СОХРАНЯЕТ `element.text`
- `''.join(p1.itertext()).strip()` возвращает ИСТОРИЧЕСКИЙ `p.text` + тексты из `w:t`
- После мержа получаем текст в 2-3 экземплярах

**Фикс:** читать текст ТОЛЬКО из `w:t`:
```python
def get_text_from_t_only(elem):
    result = []
    for r in elem.iterchildren(w2('r')):
        for t_elem in r.iterchildren(w2('t')):
            if t_elem.text:
                result.append(t_elem.text)
    return ''.join(result).strip()
```
**Фикс для самого мержа:** удалять детей ВРУЧНУЮ, не `clear()`:
```python
for child in list(p1):
    p1.remove(child)
```

### ❌ Column break в одноколоночном документе = разрыв страницы

В шаблоне приложений есть <w:br w:type="column"/>. В одноколоночном макете он работает как page break — после подписей каждого приложения возникает дыра.

**Фикс:**
```python
for elem in list(body2.iter()):
    if elem.tag == w('br') and elem.get(w('type')) == 'column':
        parent = elem.getparent()
        if parent is not None: parent.remove(elem)
```

### ❌ Скрытые разрывы разделов (nested sectPr в pPr)

Самая частая причина пустых страниц — sectPr, вложенные в w:pPr. В OOXML каждый sectPr внутри pPr означает разрыв раздела (по умолчанию page break). Проверять через XPath .//w:sectPr, а не через body.iterchildren().

**Поиск:**
```python
import zipfile
from lxml import etree
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
with zipfile.ZipFile(path) as z:
    root = etree.fromstring(z.read('word/document.xml'))
all = root.findall(f'.//{{{W}}}sectPr')
print(f'{len(all)} sectPr: {len([s for s in all if s.getparent() == root.find(f"{{{W}}}body")])} direct + {len(all)-1} nested')
```

**Фикс — удалить все вложенные sectPr, оставить последний (прямой ребёнок body):**
```python
body = root.find(f'{{{W}}}body')
for sp in root.findall(f'.//{{{W}}}sectPr'):
    if sp.getparent() != body:
        sp.getparent().remove(sp)
```

Проверка: Python `content.count('<w:sectPr')` должен вернуть 1.

### ❌ Table width + layout fixed + auto = кривая ширина

### ❌ Фиксированная высота строк таблицы
Строки 14-15 таблицы реквизитов имеют `trHeight="756"` — создают ~5см пустоты внизу страницы.
**Фикс:** уменьшить до 400.

### ❌ Строки 860 высоты в таблице спецификации
Оригинальный шаблон имеет высоту строк 860-862 во всех таблицах спецификации. Это нормально для ручного заполнения, но с заполненными данными создаёт избыточную высоту.
**Фикс:** не трогать — пользователь их не замечает. Только подписные строки в договоре.

### ❌ «Итого на сумму:» не заменяется
Параграф «Итого на сумму:» имеет текст разбитый на 18 runs. Нужно очистить весь параграф и добавить новый run.
```python
for p in doc2.paragraphs:
    if 'Итого на сумму:' in p.text:
        p.clear()
        p.add_run(f'Итого на сумму: {amount}').font.size = Pt(11)
```

### ❌ OfficeCLI resident mode кэширует файл

OfficeCLI держит файл в памяти (resident mode). Если изменить файл через Python/lxml (через ZIP), а потом вызвать `officecli view` или `officecli close`, резидент перезапишет диск старой версией.

**Фикс:** перед внешним изменением — закрыть резидент:
```bash
officecli close file.docx
```
После правки через Python — файл на диске свежий, OfficeCLI прочитает его заново.

## Setup — OfficeCLI

OfficeCLI (`iOfficeAI/OfficeCLI`) — CLI для Word/Excel/PowerPoint, спроектированный под AI-агентов. Даёт прямой доступ к OOXML без python-docx.

```bash
curl -fsSL https://raw.githubusercontent.com/iOfficeAI/OfficeCLI/main/install.sh | bash
export PATH="$HOME/.local/bin:$PATH"
```

**Важно:** на системах без libicu требуется `DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1`:
```bash
DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 officecli --version
```
Лучше добавить в `~/.bashrc`: `export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1`

## Альтернатива: OfficeCLI вместо/вместе python-docx

OfficeCLI даёт возможности, недоступные через python-docx:

### 1. Диагностика перед работой

```bash
DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 officecli view Договор.docx issues
```
Покажет: пустые параграфы, отсутствие отступов, лишние разрывы, проблемы стилей.

### 2. Проверка raw XML на скрытые разрывы

```bash
DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 officecli raw Договор.docx | grep -c 'w:br'
# column break: grep 'w:type="column"'
# лишние sectPr: grep -c 'w:sectPr'  # должно быть 1 (конец) + кол-во промежуточных
```

### 3. Просмотр структуры

```bash
DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 officecli view Договор.docx text
DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 officecli get Договор.docx /body --depth 1 --json
DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 officecli query Договор.docx 'p:contains(Заказчик)' --json
```

### 4. Визуальная проверка

```bash
DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 officecli view Договор.docx html -o /tmp/preview.html
DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 officecli view Договор.docx screenshot -o /tmp/preview.png
```

### 5. Merge по шаблону (замена placeholders)

```bash
DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 officecli merge template.docx output.docx '{"key":"value"}'
```

### 6. Удаление column break через raw XML

Вместо lxml-фикса можно проверить результат через OfficeCLI:
```bash
DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 officecli raw fixed.docx | grep 'w:type="column"'
```
Если вывод пустой — column breaks удалены.

## Проверка результата

### Через python-docx
- Открывается (не падает `Document(path)`)
- Номер договора, дата, адрес, сумма — присутствуют
- Таблица спецификации заполнена (ячейки не пустые)
- Нет page break / column break элементов в body
- Нет sectPr кроме последнего (конец документа)
- **Нет задвоенных слов** — проверить через `Counter`:
  ```python
  from collections import Counter
  for p in doc.paragraphs:
      words = p.text.split()
      dupes = {w: c for w, c in Counter(w for w in words if len(w) > 3).items() if c > 1}
      # отфильтровать ложные срабатывания
      real = {k: v for k, v in dupes.items()
              if any(g in k for g in ['НеНе', 'поздн', 'рабоч', 'днейд', 'моментм'])}
  ```

### Через OfficeCLI (рекомендуется)

```bash
DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 officecli view Договор_1006.docx issues
```
- Должно быть **0 критических** (пустые параграфы длиной ≥3 допустимы как отбивки)
- **0 column break** в raw XML
- **1 sectPr** (только в конце документа)

## Связанные скиллы

- `contract-from-kp` (business-automation) — перекрывается. Уже: КП→договор для лестниц (ИП Никандров). Должен быть поглощён этим скиллом.

## Trigger

Использовать когда нужно подготовить договор подряда для нового заказчика по шаблону ИП Никандров Л.А. Или когда нужно проверить/починить существующий DOCX от скрытых разрывов, column breaks, пустых параграфов.
