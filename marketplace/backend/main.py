"""
Marketplace Dashboard — Backend API
Сбор данных из Ozon и Wildberries + аналитика
"""
import json
import sqlite3
import os
from datetime import datetime, timedelta
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

DB_PATH = Path(__file__).parent.parent / "data" / "marketplace.db"
FRONTEND = Path(__file__).parent.parent / "frontend"

app = FastAPI(title="Marketplace Analytics", version="1.0.0")

# ─── Database ─────────────────────────────────────────────

def get_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            marketplace TEXT NOT NULL CHECK(marketplace IN ('ozon','wildberries')),
            orders INTEGER DEFAULT 0,
            revenue REAL DEFAULT 0.0,
            commissions REAL DEFAULT 0.0,
            profit REAL DEFAULT 0.0,
            products_sold INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sku TEXT NOT NULL,
            name TEXT NOT NULL,
            marketplace TEXT NOT NULL,
            price REAL DEFAULT 0.0,
            stock INTEGER DEFAULT 0,
            orders_30d INTEGER DEFAULT 0,
            revenue_30d REAL DEFAULT 0.0,
            rating REAL DEFAULT 0.0,
            updated_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            marketplace TEXT NOT NULL,
            type TEXT NOT NULL,
            amount REAL DEFAULT 0.0,
            description TEXT
        );
        CREATE TABLE IF NOT EXISTS recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT DEFAULT (datetime('now')),
            category TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            impact TEXT CHECK(impact IN ('high','medium','low')),
            status TEXT DEFAULT 'new' CHECK(status IN ('new','applied','dismissed'))
        );
    """)
    conn.commit()
    conn.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    # seed demo data if empty
    conn = get_db()
    count = conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    if count == 0:
        _seed_demo_data(conn)
    conn.close()
    yield

app = FastAPI(title="Marketplace Analytics", version="1.0.0", lifespan=lifespan)

# ─── Demo data ────────────────────────────────────────────

def _seed_demo_data(conn):
    import random
    today = datetime.now()
    for i in range(30):
        d = (today - timedelta(days=29-i)).strftime("%Y-%m-%d")
        ozon_orders = random.randint(5, 25)
        wb_orders = random.randint(8, 30)
        conn.execute(
            "INSERT INTO sales (date, marketplace, orders, revenue, commissions, profit, products_sold) VALUES (?,?,?,?,?,?,?)",
            (d, 'ozon', ozon_orders, round(ozon_orders * random.uniform(1500, 3500), 2),
             round(ozon_orders * random.uniform(100, 250), 2), round(ozon_orders * random.uniform(200, 500), 2),
             ozon_orders * random.randint(1, 3))
        )
        conn.execute(
            "INSERT INTO sales (date, marketplace, orders, revenue, commissions, profit, products_sold) VALUES (?,?,?,?,?,?,?)",
            (d, 'wildberries', wb_orders, round(wb_orders * random.uniform(1200, 3000), 2),
             round(wb_orders * random.uniform(80, 200), 2), round(wb_orders * random.uniform(150, 400), 2),
             wb_orders * random.randint(1, 3))
        )
    # demo products
    products = [
        ("ART-001", "Лестница на второй этаж", "ozon", 45000, 5, 12, 540000, 4.8),
        ("ART-002", "Лестница винтовая", "ozon", 38000, 3, 8, 304000, 4.5),
        ("ART-003", "Перила для лестницы", "ozon", 15000, 15, 20, 300000, 4.7),
        ("ART-004", "Ступени дубовые", "ozon", 2500, 200, 150, 375000, 4.6),
        ("WB-001", "Лестница компактная", "wildberries", 35000, 7, 15, 525000, 4.4),
        ("WB-002", "Балясины деревянные", "wildberries", 800, 500, 300, 240000, 4.3),
        ("WB-003", "Поручень для лестницы", "wildberries", 12000, 20, 25, 300000, 4.6),
        ("WB-004", "Кованые перила", "wildberries", 28000, 4, 10, 280000, 4.2),
    ]
    for p in products:
        conn.execute(
            "INSERT INTO products (sku, name, marketplace, price, stock, orders_30d, revenue_30d, rating) VALUES (?,?,?,?,?,?,?,?)",
            p
        )
    # demo recommendations
    recs = [
        ("pricing", "Цены на WB выше среднего по рынку", "Ваши цены на 8% выше конкурентов на Wildberries. Рекомендуется скорректировать.", "high", "new"),
        ("stock", "Низкий остаток: Лестница винтовая (3 шт)", "Осталось 3 единицы. Средняя скорость продаж — 2 шт/нед. Закажите поставку.", "high", "new"),
        ("cards", "Фото карточки 'Лестница компактная' устарели", "Загрузите новые фото с разных ракурсов для повышения конверсии.", "medium", "new"),
        ("rating", "Снижение рейтинга: Кованые перила", "Рейтинг упал до 4.2. Проверьте отзывы, возможно质量问题.", "medium", "new"),
    ]
    for r in recs:
        conn.execute(
            "INSERT INTO recommendations (category, title, description, impact, status) VALUES (?,?,?,?,?)",
            r
        )
    conn.commit()

# ─── API Routes ───────────────────────────────────────────

@app.get("/api/health")
def health():
    return {"status": "ok", "time": datetime.now().isoformat()}

@app.get("/api/overview")
def overview():
    """Главные KPI: выручка, заказы, средний чек, прибыль"""
    conn = get_db()
    today = datetime.now().strftime("%Y-%m-%d")
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    month_ago = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

    def period_stats(start, end):
        rows = conn.execute(
            "SELECT marketplace, SUM(orders) orders, SUM(revenue) revenue, SUM(profit) profit, SUM(products_sold) sold "
            "FROM sales WHERE date >= ? AND date <= ? GROUP BY marketplace", (start, end)
        ).fetchall()
        total = {"orders": 0, "revenue": 0, "profit": 0, "sold": 0}
        per_market = {}
        for r in rows:
            d = dict(r)
            per_market[r['marketplace']] = d
            for k in total:
                total[k] += d[k] or 0
        total['avg_check'] = round(total['revenue'] / total['orders'], 2) if total['orders'] else 0
        return {"total": total, "per_marketplace": per_market}

    return {
        "today": period_stats(today, today),
        "week": period_stats(week_ago, today),
        "month": period_stats(month_ago, today),
    }

@app.get("/api/sales/daily")
def daily_sales(days: int = Query(30, ge=1, le=90)):
    """Продажи по дням"""
    conn = get_db()
    start = (datetime.now() - timedelta(days=days-1)).strftime("%Y-%m-%d")
    rows = conn.execute(
        "SELECT date, marketplace, orders, revenue, profit FROM sales WHERE date >= ? ORDER BY date", (start,)
    ).fetchall()
    result = {}
    for r in rows:
        d = r['date']
        if d not in result:
            result[d] = {"date": d, "ozon_orders": 0, "ozon_revenue": 0, "wb_orders": 0, "wb_revenue": 0, "total_revenue": 0}
        key = "ozon" if r['marketplace'] == 'ozon' else "wb"
        result[d][f"{key}_orders"] = r['orders']
        result[d][f"{key}_revenue"] = r['revenue']
        result[d]["total_revenue"] += r['revenue']
    return sorted(result.values(), key=lambda x: x['date'])

@app.get("/api/products/top")
def top_products(limit: int = Query(10, ge=1, le=50)):
    """ТОП товаров по выручке"""
    conn = get_db()
    rows = conn.execute(
        "SELECT sku, name, marketplace, price, stock, orders_30d, revenue_30d, rating "
        "FROM products ORDER BY revenue_30d DESC LIMIT ?", (limit,)
    ).fetchall()
    return [dict(r) for r in rows]

@app.get("/api/products/low-stock")
def low_stock(threshold: int = Query(10, ge=1)):
    """Товары с низким остатком"""
    conn = get_db()
    rows = conn.execute(
        "SELECT sku, name, marketplace, price, stock, orders_30d FROM products WHERE stock <= ? ORDER BY stock", (threshold,)
    ).fetchall()
    return [dict(r) for r in rows]

@app.get("/api/recommendations")
def recommendations(status: str = Query("new")):
    """Рекомендации AI-ассистента"""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM recommendations WHERE status = ? ORDER BY CASE impact WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, created_at DESC",
        (status,)
    ).fetchall()
    return [dict(r) for r in rows]

@app.get("/api/recommendations/{rec_id}/apply")
def apply_recommendation(rec_id: int):
    """Применить рекомендацию"""
    conn = get_db()
    conn.execute("UPDATE recommendations SET status='applied' WHERE id=?", (rec_id,))
    conn.commit()
    return {"status": "applied"}

@app.get("/api/marketplace/{name}/summary")
def marketplace_summary(name: str):
    """Сводка по конкретному маркетплейсу"""
    if name not in ('ozon', 'wildberries'):
        raise HTTPException(400, "unknown marketplace")
    conn = get_db()
    # last 30 days
    month_ago = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    stats = conn.execute(
        "SELECT SUM(orders) orders, SUM(revenue) revenue, SUM(profit) profit, SUM(products_sold) sold, AVG(revenue*1.0/orders) avg_check "
        "FROM sales WHERE marketplace=? AND date >= ?", (name, month_ago)
    ).fetchone()
    top = conn.execute(
        "SELECT sku, name, price, stock, orders_30d, revenue_30d, rating "
        "FROM products WHERE marketplace=? ORDER BY revenue_30d DESC LIMIT 5", (name,)
    ).fetchall()
    return {"stats": dict(stats), "top_products": [dict(r) for r in top]}

@app.get("/api/alerts")
def alerts():
    """Алерты: низкие остатки, падение продаж, рекомендации"""
    conn = get_db()
    low = conn.execute(
        "SELECT sku, name, marketplace, stock FROM products WHERE stock <= 5 ORDER BY stock"
    ).fetchall()
    alerts_list = []
    for r in low:
        alerts_list.append({
            "type": "low_stock",
            "severity": "high",
            "message": f"⚠️ {r['name']} — осталось {r['stock']} шт на {r['marketplace']}"
        })
    high_impact = conn.execute(
        "SELECT title, description FROM recommendations WHERE impact='high' AND status='new'"
    ).fetchall()
    for r in high_impact:
        alerts_list.append({
            "type": "recommendation",
            "severity": "high",
            "message": f"💡 {r['title']}"
        })
    return alerts_list

# ─── Serve frontend ──────────────────────────────────────

app.mount("/", StaticFiles(directory=str(FRONTEND), html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8097)
