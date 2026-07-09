#!/usr/bin/env python3
"""Product Card Analysis — объединяет данные карточек с продажами и даёт оценку.

Создаёт mrt_product_analysis с метриками и скорами для вкладки
«Управление карточками» в BormoStats.

Run: cat this_script.py | ssh root@172.17.0.1 \
       "docker exec -i bormostats-worker-1 python3"
"""

import json, os
import clickhouse_connect
from datetime import datetime, timezone, timedelta

PASS = "b0b0ae1c2d3e4f5a6b7c8d9e0f1a2b3c"
CH_HOST = os.environ.get("CLICKHOUSE_HOST", "bormostats-clickhouse-1")
CH_PORT = int(os.environ.get("CLICKHOUSE_PORT", "8123"))
CH_USER = os.environ.get("CLICKHOUSE_USER", "analytics_app")
CH_PASSWORD = PASS
CH_DB = os.environ.get("CLICKHOUSE_DB", "mp_analytics")


# -- Helper functions --


def calc_seo_score(title: str, vendor_code: str) -> int:
    """SEO score: длина названия, наличие ключевых слов."""
    score = 50
    if len(title) > 40: score += 10
    if len(title) > 60: score += 10
    if len(title) > 80: score += 10
    if any(w in title.lower() for w in ["бумажные", "салфетки", "4 слоя"]):
        score += 10
    if vendor_code and vendor_code not in title:
        score -= 10
    return min(max(score, 0), 100)


def calc_completeness_score(char_json: str, photos_json: str, dims_json: str) -> int:
    """Оценка заполненности характеристик."""
    score = 30
    try:
        chars = json.loads(char_json) if isinstance(char_json, str) and char_json else []
        if len(chars) >= 10: score += 20
        elif len(chars) >= 5: score += 10
        
        photos = json.loads(photos_json) if isinstance(photos_json, str) and photos_json else []
        if len(photos) >= 5: score += 20
        elif len(photos) >= 3: score += 10
        
        dims = json.loads(dims_json) if isinstance(dims_json, str) and dims_json else {}
        if dims.get("isValid"): score += 20
    except:
        pass
    return min(score, 100)


def calc_description_score(desc: str) -> int:
    """Оценка качества описания."""
    if not desc or len(desc) < 50:
        return 20
    score = 40
    if len(desc) > 200: score += 10
    if len(desc) > 500: score += 10
    if len(desc) > 1000: score += 10
    sections = ["преимуществ", "характеристик", "использов", "состав", "уход", "гарант", "размер"]
    found = sum(1 for s in sections if s in desc.lower())
    score += found * 5
    return min(score, 100)


def calc_photo_score(photos_json: str) -> int:
    """Оценка количества и качества фото."""
    try:
        photos = json.loads(photos_json) if isinstance(photos_json, str) and photos_json else []
        if len(photos) >= 8: return 100
        if len(photos) >= 5: return 80
        if len(photos) >= 3: return 60
        if len(photos) >= 1: return 40
    except:
        pass
    return 20


def generate_suggestions(seo, desc_score, completeness, photo_score,
                         title, desc_text, sales, conv, days_left, stock):
    """Генерирует предложения по улучшению на основе метрик."""
    suggestions = []
    
    if seo < 70:
        suggestions.append({
            "type": "seo",
            "priority": "high",
            "text": f"Улучшить название (текущий SEO-скор: {seo}/100). "
                    f"Добавить ключевые слова: количество, тип, основные преимущества. "
                    f"Рекомендуемая длина: 60-100 символов."
        })
    
    if desc_score < 60:
        suggestions.append({
            "type": "description",
            "priority": "high",
            "text": f"Переработать описание (скор: {desc_score}/100). "
                    f"Добавить секции: преимущества, характеристики, применение, уход. "
                    f"Рекомендуемый объём: 500-1500 символов."
        })
    
    if completeness < 60:
        suggestions.append({
            "type": "completeness",
            "priority": "medium",
            "text": f"Добавить характеристики: цвет, размер, состав, страна производства, "
                    f"количество в упаковке, срок годности."
        })
    
    if photo_score < 80:
        suggestions.append({
            "type": "photos",
            "priority": "medium",
            "text": f"Добавить фото (сейчас: {photo_score}/100). "
                    f"Минимум 5 фото: общий вид, упаковка, размер, текстура, использование."
        })
    
    if conv is not None and conv > 0 and conv < 5:
        suggestions.append({
            "type": "conversion",
            "priority": "high",
            "text": f"Низкая конверсия ({conv:.1f}%). "
                    f"Проверить цену, фото, отзывы. Возможно: улучшить первые 3 фото."
        })
    
    if days_left is not None and days_left < 7:
        suggestions.append({
            "type": "stock",
            "priority": "critical",
            "text": f"Критический остаток ({int(stock)} шт, хватит на {days_left:.1f} дня). "
                    f"Срочно запланировать поставку!"
        })
    
    return suggestions


# -- Main logic --

ch = clickhouse_connect.get_client(
    host=CH_HOST, port=CH_PORT, username=CH_USER,
    password=CH_PASSWORD, database=CH_DB,
)

today = datetime.now(timezone.utc).date()
print(f"=== Product Card Analysis === {today}")

# Step 1: Get card data
cards = ch.query("""
SELECT 
  c.account_id, c.nm_id, c.vendor_code, c.title, c.subject_name,
  c.description, c.photos, c.characteristics, c.dimensions, c.sizes
FROM mp_analytics.raw_wb_cards c
WHERE toDate(c.snapshot_ts) = (
  SELECT max(toDate(snapshot_ts)) FROM mp_analytics.raw_wb_cards
  WHERE account_id = c.account_id AND nm_id = c.nm_id
)
""")
print(f"Cards loaded: {len(cards.result_rows)}")

# Step 2: Get sales data for each card
rows = []
for card_row in cards.result_rows:
    account_id, nm_id, vendor_code, title, subject_name = card_row[:5]
    description, photos, characteristics, dimensions, sizes_raw = card_row[5:]
    
    # Parse title
    title_str = str(title) if title else ""
    desc_str = str(description) if description else ""
    
    # Get sales for last 7 days
    sales = ch.query(f"""
    SELECT 
      count() as records,
      sum(quantity) as qty,
      sum(price_rub * quantity) as revenue,
      avg(price_rub) as avg_price
    FROM mp_analytics.raw_wb_sales
    WHERE account_id = '{account_id}'
      AND nm_id = {nm_id}
      AND toDate(event_ts) >= '{today - timedelta(days=7)}'
      AND toDate(event_ts) < '{today}'
      AND is_return = 0
    """)
    sales_row = sales.result_rows[0] if sales.result_rows else (0, 0, 0, 0)
    sales_records, qty_7d, revenue_7d, avg_price = sales_row
    
    # Get views (funnel data)
    views = ch.query(f"""
    SELECT sum(open_card_count) as views
    FROM mp_analytics.raw_wb_funnel_daily
    WHERE account_id = '{account_id}'
      AND nm_id = {nm_id}
      AND day >= '{today - timedelta(days=7)}'
      AND day < '{today}'
    """)
    views_count = views.result_rows[0][0] if views.result_rows else 0
    
    # Get stock data
    stock = ch.query(f"""
    SELECT 
      sum(quantity) as total_stock,
      count() as wh_count,
      min(if(daily_sales > 0, quantity / daily_sales, 999)) as min_days
    FROM (
      SELECT 
        s.warehouse_name, s.quantity,
        sum(coalesce(JSONExtractInt(sls.payload, 'paymentSaleAmount'), 0)) / 7.0 as daily_sales
      FROM mp_analytics.raw_wb_stocks_old_api s
      LEFT JOIN mp_analytics.raw_wb_sales sls
        ON sls.account_id = s.account_id 
        AND JSONExtractString(sls.payload, 'warehouseName') = s.warehouse_name
        AND toDate(sls.event_ts) >= '{today - timedelta(days=8)}'
        AND toDate(sls.event_ts) < '{today}'
      WHERE s.account_id = '{account_id}'
        AND s.supplier_article = '{vendor_code}'
        AND toDate(s.snapshot_ts) >= '{today - timedelta(days=1)}'
      GROUP BY s.warehouse_name, s.quantity
    )
    """)
    stock_total = stock.result_rows[0][0] if stock.result_rows else 0
    wh_count = stock.result_rows[0][1] if stock.result_rows else 0
    days_left = stock.result_rows[0][2] if stock.result_rows else 999
    
    # Calculate conversion rate
    conv_rate = 0
    if views_count > 0 and qty_7d > 0:
        conv_rate = round(qty_7d / views_count * 100, 2)
    
    # Card quality scores
    seo_score = calc_seo_score(title_str, vendor_code)
    completeness_score = calc_completeness_score(characteristics, photos, dimensions)
    description_score = calc_description_score(desc_str)
    photo_score = calc_photo_score(photos)
    overall = round((seo_score + completeness_score + description_score + photo_score) / 4)
    
    # Generate suggestions
    suggestions = generate_suggestions(
        seo_score, description_score, completeness_score, photo_score,
        title_str, desc_str, qty_7d, conv_rate, days_left, stock_total
    )
    
    rows.append((
        today, account_id, nm_id, vendor_code, title_str, subject_name or "",
        float(qty_7d), float(revenue_7d), float(avg_price), float(conv_rate), float(views_count),
        int(stock_total), int(wh_count), float(days_left),
        seo_score, completeness_score, description_score, photo_score, overall,
        json.dumps(suggestions, ensure_ascii=True),
        title_str, desc_str,
    ))

# Insert
if rows:
    ch.insert(
        database=CH_DB,
        table="mrt_product_analysis",
        data=rows,
        column_names=[
            "day", "account_id", "nm_id", "vendor_code", "title", "subject_name",
            "sales_7d", "revenue_7d", "avg_price", "conversion_rate", "views_7d",
            "total_stock", "warehouses_count", "days_until_stockout",
            "seo_score", "completeness_score", "description_score", "photo_score", "overall_score",
            "suggestions",
            "title_current", "description_current",
        ],
    )
    print(f"✅ Inserted {len(rows)} product analyses")
else:
    print("❌ No data to insert")

# Show results
result = ch.query("""
SELECT account_id, nm_id, vendor_code, 
       substring(title, 1, 40) as title,
       overall_score, seo_score, completeness_score, description_score, photo_score,
       sales_7d, revenue_7d, total_stock, days_until_stockout
FROM mp_analytics.mrt_product_analysis
WHERE day = today()
ORDER BY overall_score
""")
print(f"\n{'='*100}")
print(f"CARD QUALITY ANALYSIS — {today}")
print(f"{'='*100}")
print(f"{'Account':<10} {'nmID':<12} {'Title':<42} {'Overall':<8} {'SEO':<5} {'Compl':<6} {'Desc':<5} {'Photo':<6} {'Sales':<7} {'Revenue':<12} {'Stock':<6} {'Days':<6}")
print("-" * 100)
for row in result.result_rows:
    acc, nmid, title, overall, seo, comp, desc, photo, sales, rev, stock, days = row[:12]
    print(f"{str(acc):<10} {str(nmid):<12} {str(title)[:40]:<42} {str(overall):<8} {str(seo):<5} {str(comp):<6} {str(desc):<5} {str(photo):<6} {str(sales):<7} {str(round(rev or 0, 0)):<12} {str(stock):<6} {str(round(days or 999, 1)):<6}")
print(f"{'='*100}")
