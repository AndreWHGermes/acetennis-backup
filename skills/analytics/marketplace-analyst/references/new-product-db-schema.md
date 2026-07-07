# SQLite схема базы данных для пре-маркетингового анализа новых товаров

## Полная схема (BACHLI наработка, июль 2026)

```sql
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    -- Идентификация
    model TEXT NOT NULL UNIQUE,        -- Артикул (BH-043400, BK-001-GB)
    category TEXT,                      -- Категория из каталога
    subcategory TEXT,                   -- Подкатегория (из детального разбора)
    name_ru TEXT,                       -- Название на русском/английском
    name_cn TEXT,                       -- Оригинальное китайское название
    description TEXT,                   -- Описание
    
    -- Характеристики
    material TEXT,                      -- Материал (304SS, латунь, ABS)
    dimensions TEXT,                    -- Размеры
    voltage TEXT,                       -- Напряжение (для электроприборов)
    power_watt TEXT,                    -- Мощность (для электроприборов)
    price_yuan TEXT,                    -- Розничная цена в юанях из каталога
    colors TEXT,                        -- Доступные цвета
    page_number INTEGER,                -- Страница в PDF-каталоге
    
    -- Маркетинговые настройки
    marketplace TEXT DEFAULT 'ozon,wb', -- Целевые площадки
    
    -- Комиссии marketplace
    commission_pct_ozon REAL DEFAULT 0, -- Комиссия Ozon (%)
    commission_pct_wb REAL DEFAULT 31.0, -- Комиссия WB (%)
    
    -- Себестоимость
    cost_price_cny REAL DEFAULT 0,      -- Себестоимость в юанях
    cost_price_usd REAL DEFAULT 0,      -- Себестоимость в USD
    cost_price_rub REAL DEFAULT 0,      -- Себестоимость в рублях
    
    -- Логистика
    logistics_cn_rub REAL DEFAULT 0,    -- Логистика Китай -> РФ
    logistics_to_wb_rub REAL DEFAULT 0, -- Доставка до склада WB
    logistics_to_ozon_rub REAL DEFAULT 0, -- Доставка до склада Ozon
    ozon_last_mile_rub REAL DEFAULT 0,  -- Последняя миля Ozon (не включена в комиссию)
    packaging_rub REAL DEFAULT 50,      -- Упаковка
    
    -- Складские издержки
    storage_returns_pct REAL DEFAULT 2.0, -- Возвраты + хранение (% от цены)
    
    -- Полная стоимость
    total_cost_rub REAL DEFAULT 0,      -- Полные затраты (для WB)
    total_costs_wb_rub REAL DEFAULT 0,
    total_costs_ozon_rub REAL DEFAULT 0,
    
    -- Ценообразование
    target_price_wb REAL DEFAULT 0,     -- Целевая цена WB
    target_price_ozon REAL DEFAULT 0,   -- Целевая цена Ozon
    
    -- Маржинальность
    margin_wb_pct REAL DEFAULT 0,        -- Маржа WB (предварительная)
    margin_ozon_pct REAL DEFAULT 0,
    net_margin_wb_pct REAL DEFAULT 0,    -- Чистая маржа WB (после всех расходов)
    net_margin_ozon_pct REAL DEFAULT 0,
    net_profit_wb_rub REAL DEFAULT 0,
    net_profit_ozon_rub REAL DEFAULT 0,
    
    -- Конкурентная среда (из WB Search API)
    competitors_wb_count REAL DEFAULT 0,   -- Всего товаров в категории на WB
    competitors_ozon_count REAL DEFAULT 0, -- Оценка (~60% от WB)
    price_min_wb REAL DEFAULT 0,           -- Мин. цена в категории WB
    price_max_wb REAL DEFAULT 0,           -- Макс. цена в категории WB
    price_avg_wb REAL DEFAULT 0,           -- Средняя цена WB
    price_min_ozon REAL DEFAULT 0,
    price_max_ozon REAL DEFAULT 0,
    price_avg_ozon REAL DEFAULT 0,
    
    -- Рейтинг приоритета
    demand_score INTEGER DEFAULT 0,       -- Спрос (1-10)
    margin_score INTEGER DEFAULT 0,       -- Маржа (1-10)
    logistics_score INTEGER DEFAULT 0,    -- Логистика (1-10)
    install_score INTEGER DEFAULT 0,      -- Монтаж (1-10)
    rating REAL DEFAULT 0,                -- Финальный рейтинг
    
    -- Флаги и мета
    is_large_format INTEGER DEFAULT 0,    -- 1 = крупногабарит (исключается)
    recommendation TEXT,                   -- Рекомендация
    notes TEXT,
    
    -- Служебные
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Индексы

```sql
CREATE INDEX idx_category ON products(category);
CREATE INDEX idx_rating ON products(rating);
CREATE INDEX idx_subcategory ON products(subcategory);
```

## Запросы

### Топ по рейтингу
```sql
SELECT model, name_ru, category, rating, net_margin_wb_pct 
FROM products WHERE is_large_format = 0 
ORDER BY rating DESC LIMIT 20;
```

### Средние по категориям
```sql
SELECT category, count(*) as cnt, 
       round(avg(rating),1) as avg_rating,
       round(avg(net_margin_wb_pct),1) as avg_margin
FROM products WHERE is_large_format = 0
GROUP BY category ORDER BY avg_rating DESC;
```

### Товары с лучшей маржой
```sql
SELECT model, name_ru, target_price_wb, net_margin_wb_pct
FROM products WHERE is_large_format = 0 AND net_margin_wb_pct > 0
ORDER BY net_margin_wb_pct DESC LIMIT 10;
```
