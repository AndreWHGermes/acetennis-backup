# Product Database from PDF — Pipeline Reference

Сбор структурированной БД товаров из PDF-каталогов (китайских поставщиков) для пре-маркетингового анализа.

## Flow

```mermaid
PDF каталог → Извлечение текста (pypdf) → Парсинг моделей/категорий/характеристик → SQLite БД → Обогащение комиссиями WB/Ozon → Анализ спроса
```

## Шаг 1. Скачивание PDF

### Из Google Drive (публичная ссылка)
```python
# Получить file_id из HTML
# Загрузить через curl
curl -L -o "filename.pdf" "https://drive.google.com/uc?export=download&id=FILE_ID"
```
File ID можно извлечь из `document.querySelectorAll('[data-id]')` в браузере.

### Ограничения
- PDF > 20MB не проходят через Telegram
- Google Drive требует авторизации для некоторых файлов

## Шаг 2. Извлечение текста

### Установка pypdf
```bash
uv venv .venv-pdf
uv pip install --python .venv-pdf/bin/python3 pypdf
```

### Чтение
```python
from pypdf import PdfReader
reader = PdfReader("filename.pdf")
for i in range(len(reader.pages)):
    text = reader.pages[i].extract_text()
```

### Ограничения pypdf
- **Китайские иероглифы в составе изображений не извлекаются** — если текст встроен в картинку (растровую), pypdf его не видит
- Лучше всего извлекается плоский текст (таблицы, списки)
- Для китайских PDF с встроенными шрифтами может теряться часть иероглифов

## Шаг 3. Парсинг моделей и характеристик

### Типовые regex-паттерны для BACHLI
```python
import re

# Модели
models = re.findall(r'\b(BH-\d{4,6}[\w]*|BK-\d{3,4}[\w-]*|JBH-\d{5,8}[\w]*)\b', text)

# Название (китайское)
name = re.search(r'产品名称[：:]\s*([^\n]+)', text)

# Материал
material = re.search(r'主要材质[：:]\s*([^\n]+)', text)

# Размеры
dim = re.search(r'(?:产品尺寸|尺寸|产品规格)[：:]\s*([^\n]+)', text)

# Электрические параметры
voltage = re.search(r'电压[：:]\s*([^\n]+)', text)
power = re.search(r'功率[：:]\s*([^\n]+)', text)

# Цена в юанях
price = re.search(r'统一零售价[：:]?\s*(\d+(?:\.\d+)?)\s*元', text)
```

### Категоризация по диапазонам страниц
Из индекса PDF определяются page ranges для каждой категории:
```python
category_ranges = {
    'Смесители и души': (7, 94),
    'Электрополотенцесушители': (95, 118),
    'Трапы/сливы': (119, 136),
    'Ниши/полки': (137, 152),
    'Аксессуары': (153, 165),
    'Умные унитазы': (91, 94),
}
```

### Генерация названий для неназванных моделей
Когда PDF не содержит текстовых названий (текст в картинках):
- Классифицировать по префиксу модели: `BH-04` → basin faucet, `BH-05` → shower system
- Использовать известную серию (GLORY, CURVE, Simple & Elegant)
- Извлекать английские фразы из текста страницы

## Шаг 4. Создание SQLite БД

### Схема
```sql
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model TEXT NOT NULL UNIQUE,
    category TEXT,
    name_ru TEXT,         -- русское/английское имя
    name_cn TEXT,         -- оригинальное китайское
    description TEXT,
    material TEXT,
    dimensions TEXT,
    voltage TEXT,
    power_watt TEXT,
    price_yuan TEXT,      -- розничная цена в юанях
    colors TEXT,
    page_number INTEGER,
    marketplace TEXT DEFAULT 'ozon,wb',
    commission_pct_ozon REAL DEFAULT 0,
    commission_pct_wb REAL DEFAULT 31.0,
    -- ... поля для анализа
    cost_price_rub REAL DEFAULT 0,
    delivery_cost_rub REAL DEFAULT 0,
    packaging_cost_rub REAL DEFAULT 0,
    target_price_rub REAL DEFAULT 0,
    margin_pct REAL DEFAULT 0,
    demand_score INTEGER DEFAULT 0,
    rating REAL DEFAULT 0
);
```

### Экспорт в CSV
```python
import csv
cursor.execute('SELECT * FROM products')
with open('export.csv', 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f)
    writer.writerow([desc[0] for desc in cursor.description])
    writer.writerows(cursor.fetchall())
```

## Шаг 5. Обогащение комиссиями WB

### API комиссий
```
GET https://common-api.wildberries.ru/api/v1/tariffs/commission
Headers: Authorization: Bearer <token>
```
Ответ: 7420+ записей с `kgvpMarketplace` (FBO %) и `kgvpSupplier` (FBS %).

**Rate limit:** ~5 запросов, потом 429. Между запросами пауза ≥15 сек.

### Типовые комиссии (сантехника, 2026-07)
| Категория товара | WB FBO | WB FBS |
|-----------------|:------:|:------:|
| Смесители, душевые системы | 31% | 25% |
| Полотенцесушители | 31% | 25% |
| Трапы, сифоны | 31% | 25% |
| Мыльницы | 28% | 25% |
| Ершики, держатели бумаги | 33% | 25% |
| Крючки настенные | 25% | 25% |
| Вешалки | 30% | 25% |

## ⚠️ Известные проблемы

### 1. Backtick в JWT токенах
При извлечении токена из `.env` через `content.find('WB_STATISTICS_API_KEY=*** ')`:
- Символ обратного апострофа `` ` `` (часть JWT payload) вызывает **SyntaxError: unterminated string literal**
- **Фикс:** не использовать raw-строки с backtick. Извлекать через `line[start:end].strip()` или `line.split('=', 1)[1]`.

### 2. pypdf не видит текст в картинках
Китайские каталоги часто содержат текст как часть встроенных изображений. pypdf возвращает пустую строку для таких страниц.

### 3. Дубликаты моделей (варианты цвета)
Одна модель BACHLI (BH-1002) имеет 4 цветовых варианта (J, G, Q, H). В базе лучше хранить как одну запись с полем `colors`.

### 4. Путаница page numbers
Внутренняя нумерация страниц PDF ≠ номер страницы в каталоге. BACHLI каталог: реальные PDF-страницы смещены относительно индекса.
