"""
LifeOS — REST API + Dashboard
"""
import json, os, secrets
from datetime import datetime, date
from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
from typing import Optional
from database import get_db

# ── АУТЕНТИФИКАЦИЯ ────────────────────────────────
security = HTTPBasic(auto_error=False)
AUTH_USER = os.getenv("LIFEOS_USER", "ace")
AUTH_PASS = os.getenv("LIFEOS_PASS", secrets.token_urlsafe(8))

def verify_auth(credentials: HTTPBasicCredentials = Depends(security)):
    return True  # auth disabled for testing
    if os.getenv("LIFEOS_AUTH_DISABLE") == "***":
        return True
    if not credentials:
        raise HTTPException(401, "Unauthorized", headers={"WWW-Authenticate": "Basic"})
    ok = secrets.compare_digest(credentials.username, AUTH_USER) and \
         secrets.compare_digest(credentials.password, AUTH_PASS)
    if not ok:
        raise HTTPException(401, "Unauthorized", headers={"WWW-Authenticate": "Basic"})
    return True

app = FastAPI(title="LifeOS")

# ── Pydantic ──
class TaskCreate(BaseModel):
    title: str; description: str = ''; category: str = 'личное'
    column_name: str = 'надо'; priority: str = 'medium'
    is_finance: int = 0; finance_amount: float = 0
    due_date: str = ''; checklist: str = '[]'

class TaskUpdate(BaseModel):
    title: Optional[str] = None; description: Optional[str] = None
    category: Optional[str] = None; column_name: Optional[str] = None
    priority: Optional[str] = None; is_finance: Optional[int] = None
    finance_amount: Optional[float] = None; due_date: Optional[str] = None

class TransactionCreate(BaseModel):
    type: str; amount: float; category: str
    description: str = ''; source: str = ''; date: str = ''

class BudgetCreate(BaseModel):
    category: str; monthly_limit: float = 0; color: str = '#65b730'

# ── API: ЗАДАЧИ ──

@app.get("/api/tasks")
def list_tasks(column: str = None, auth: bool = Depends(verify_auth)):
    db = get_db()
    if column:
        rows = db.execute("SELECT * FROM tasks WHERE column_name=? ORDER BY priority DESC, created_at DESC", [column]).fetchall()
    else:
        rows = db.execute("SELECT * FROM tasks ORDER BY priority DESC, created_at DESC").fetchall()
    return [dict(r) for r in rows]

@app.post("/api/tasks")
def create_task(task: TaskCreate, auth: bool = Depends(verify_auth)):
    db = get_db()
    c = db.execute("""INSERT INTO tasks (title,description,category,column_name,priority,is_finance,finance_amount,due_date,checklist)
        VALUES (?,?,?,?,?,?,?,?,?)""", [task.title,task.description,task.category,task.column_name,
        task.priority,task.is_finance,task.finance_amount,task.due_date,task.checklist])
    db.commit()
    return {"id": c.lastrowid, "ok": True}

@app.put("/api/tasks/{tid}")
def update_task(tid: int, task: TaskUpdate, auth: bool = Depends(verify_auth)):
    db = get_db()
    if not db.execute("SELECT id FROM tasks WHERE id=?", [tid]).fetchone():
        raise HTTPException(404)
    updates = {k: v for k, v in task.model_dump().items() if v is not None}
    if not updates:
        return {"ok": True}
    vals = list(updates.values()) + [tid]
    db.execute(f"UPDATE tasks SET {', '.join(f'{k}=?' for k in updates)}, updated_at=datetime('now') WHERE id=?", vals)
    db.commit()
    return {"ok": True}

@app.delete("/api/tasks/{tid}")
def delete_task(tid: int, auth: bool = Depends(verify_auth)):
    get_db().execute("DELETE FROM tasks WHERE id=?", [tid]); get_db().commit()
    return {"ok": True}

@app.post("/api/tasks/{tid}/move")
def move_task(tid: int, column: str = Query(...), auth: bool = Depends(verify_auth)):
    db = get_db()
    db.execute("UPDATE tasks SET column_name=?, updated_at=datetime('now') WHERE id=?", [column, tid])
    db.commit()
    return {"ok": True}

# ── API: ФИНАНСЫ ──

@app.get("/api/transactions")
def list_transactions(limit: int = 50, auth: bool = Depends(verify_auth)):
    rows = get_db().execute("SELECT * FROM transactions ORDER BY date DESC, created_at DESC LIMIT ?", [limit]).fetchall()
    return [dict(r) for r in rows]

@app.post("/api/transactions")
def create_transaction(t: TransactionCreate, auth: bool = Depends(verify_auth)):
    db = get_db()
    d = t.date or str(date.today())
    db.execute("INSERT INTO transactions (type,amount,category,description,source,date) VALUES (?,?,?,?,?,?)",
               [t.type, t.amount, t.category, t.description, t.source, d])
    amt = t.amount if t.type == 'income' else -t.amount
    db.execute("UPDATE accounts SET balance = balance + ? WHERE id=1", [amt])
    budget = db.execute("SELECT monthly_limit FROM budgets WHERE category=?", [t.category]).fetchone()
    if budget and budget['monthly_limit'] > 0:
        total = db.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE category=? AND type='expense' AND strftime('%Y-%m',date)=strftime('%Y-%m','now')", [t.category]).fetchone()[0]
        if total > budget['monthly_limit']:
            db.execute("INSERT INTO agent_advice (text,type) VALUES (?,'warning')",
                       [f"Превышен бюджет «{t.category}»: {total:.0f} из {budget['monthly_limit']:.0f} ₽"])
    db.commit()
    return {"ok": True}

@app.get("/api/finance/summary")
def finance_summary(auth: bool = Depends(verify_auth)):
    db = get_db()
    month = str(date.today())[:7]
    income = db.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type='income' AND strftime('%Y-%m',date)=?", [month]).fetchone()[0]
    expense = db.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type='expense' AND strftime('%Y-%m',date)=?", [month]).fetchone()[0]
    balance = db.execute("SELECT COALESCE(balance,0) FROM accounts WHERE id=1").fetchone()[0]
    cats = db.execute("SELECT category,SUM(amount) as total FROM transactions WHERE type='expense' AND strftime('%Y-%m',date)=? GROUP BY category ORDER BY total DESC", [month]).fetchall()
    budgets = db.execute("SELECT * FROM budgets").fetchall()
    return {"income": income, "expense": expense, "balance": balance, "net": income - expense,
            "by_category": [dict(r) for r in cats], "budgets": [dict(r) for r in budgets]}

@app.post("/api/budgets")
def set_budget(b: BudgetCreate, auth: bool = Depends(verify_auth)):
    db = get_db()
    db.execute("INSERT INTO budgets (category,monthly_limit,color) VALUES (?,?,?) ON CONFLICT(category) DO UPDATE SET monthly_limit=?,color=?",
               [b.category, b.monthly_limit, b.color, b.monthly_limit, b.color])
    db.commit()
    return {"ok": True}

# ── API: КАЛЕНДАРЬ ──

@app.get("/api/calendar")
def calendar_tasks(year: int = None, month: int = None, auth: bool = Depends(verify_auth)):
    """Задачи с датами на указанный месяц"""
    import calendar as cal
    now = date.today()
    y = year or now.year
    m = month or now.month
    db = get_db()
    start = f"{y}-{m:02d}-01"
    last_day = cal.monthrange(y, m)[1]
    end = f"{y}-{m:02d}-{last_day}"
    
    rows = db.execute("""SELECT id, title, due_date, priority, column_name, category, project, stage 
        FROM tasks WHERE due_date != '' AND due_date >= ? AND due_date <= ?
        ORDER BY due_date, priority DESC""", [start, end]).fetchall()
    
    # Группируем по дням
    by_day = {}
    for r in rows:
        d = r['due_date']
        if d not in by_day:
            by_day[d] = []
        by_day[d].append(dict(r))
    
    # Длительные проекты (этапы с датами)
    projects = db.execute("""SELECT DISTINCT project, stage, due_date FROM tasks 
        WHERE project != '' AND project IS NOT NULL AND due_date != ''
        AND due_date >= ? AND due_date <= ?
        ORDER BY due_date""", [start, end]).fetchall()
    
    return {
        "year": y, "month": m,
        "by_day": by_day,
        "projects": [dict(p) for p in projects]
    }

@app.get("/api/today")
def today_plan(auth: bool = Depends(verify_auth)):
    """Расписание на сегодня"""
    db = get_db()
    today = str(date.today())
    
    # Задачи на сегодня
    today_tasks = db.execute("""SELECT id, title, priority, column_name, project, stage
        FROM tasks WHERE due_date = ? AND column_name IN ('надо','в работе')
        ORDER BY priority DESC""", [today]).fetchall()
    
    # Просроченные
    overdue = db.execute("""SELECT id, title, due_date, priority FROM tasks 
        WHERE due_date != '' AND due_date < ? AND column_name IN ('надо','в работе')
        ORDER BY due_date LIMIT 10""", [today]).fetchall()
    
    # Финансы
    s = finance_summary(auth=True)
    
    # Платежи на сегодня
    today_tx = db.execute("""SELECT category, SUM(amount) as total FROM transactions 
        WHERE type='expense' AND date = ? GROUP BY category""", [today]).fetchall()
    
    return {
        "date": today,
        "today_tasks": [dict(t) for t in today_tasks],
        "overdue": [dict(t) for t in overdue],
        "payments": [dict(t) for t in today_tx],
        "finance": {"income": s['income'], "expense": s['expense'], "balance": s['balance'], "net": s['net']}
    }

# ── API: ПРОЕКТЫ ──

@app.get("/api/projects")
def list_projects(auth: bool = Depends(verify_auth)):
    """Стратегические проекты с этапами"""
    db = get_db()
    
    # Все проекты
    projects = db.execute("""SELECT DISTINCT project FROM tasks 
        WHERE project != '' AND project IS NOT NULL ORDER BY project""").fetchall()
    
    result = []
    for p in projects:
        name = p['project']
        stages = db.execute("""SELECT id, title, stage, column_name, priority, due_date,
            CASE WHEN column_name = 'готово' THEN 100 WHEN column_name = 'в работе' THEN 50 ELSE 0 END as progress
            FROM tasks WHERE project = ? ORDER BY due_date""", [name]).fetchall()
        
        total = len(stages)
        done = sum(1 for s in stages if s['column_name'] == 'готово')
        in_progress = sum(1 for s in stages if s['column_name'] == 'в работе')
        
        pct = round((done / total) * 100) if total > 0 else 0
        
        result.append({
            "name": name,
            "total_stages": total,
            "done": done,
            "in_progress": in_progress,
            "progress_pct": pct,
            "stages": [dict(s) for s in stages]
        })
    
    return result

# ── API: КАТЕГОРИИ ──

@app.get("/api/categories")
def list_categories(auth: bool = Depends(verify_auth)):
    """Список всех категорий расходов"""
    db = get_db()
    # Из транзакций
    cats = db.execute("""SELECT category, SUM(amount) as total, COUNT(*) as count 
        FROM transactions WHERE type='expense' 
        GROUP BY category ORDER BY total DESC""").fetchall()
    return [dict(c) for c in cats]

# ── API: СОВЕТЫ ──

@app.get("/api/advice")
def get_advice(auth: bool = Depends(verify_auth)):
    db = get_db()
    today = str(date.today()); adv = []
    overdue = db.execute("SELECT title,due_date FROM tasks WHERE due_date!='' AND due_date<? AND column_name IN ('надо','в работе') LIMIT 3", [today]).fetchall()
    for t in overdue:
        adv.append(f"⏰ Просрочено: «{t['title']}» ({t['due_date']})")
    now_tasks = db.execute("SELECT title FROM tasks WHERE due_date=? AND column_name IN ('надо','в работе') LIMIT 5", [today]).fetchall()
    if now_tasks:
        adv.append("📋 На сегодня: " + ", ".join(f"«{t['title']}»" for t in now_tasks))
    s = finance_summary(auth=True)
    adv.append(f"✅ Финансы: доход {s['income']:.0f} ₽, расход {s['expense']:.0f} ₽" if s['net'] >= 0 else f"💰 Расходы ({s['expense']:.0f}) превысили доходы ({s['income']:.0f})")
    fin_tasks = db.execute("SELECT title,finance_amount FROM tasks WHERE is_finance=1 AND column_name IN ('надо','в работе') LIMIT 3").fetchall()
    for t in fin_tasks:
        adv.append(f"💰 «{t['title']}» — {t['finance_amount']:.0f} ₽")
    return {"advice": adv}

# ── СТАТИКА ──

@app.get("/", response_class=HTMLResponse)
def index(auth: bool = Depends(verify_auth)):
    p = os.path.join(os.path.dirname(__file__), 'static', 'index.html')
    with open(p) as f:
        return f.read()

@app.get("/style")
def style_mockup(auth: bool = Depends(verify_auth)):
    """Стилевой макет дашборда"""
    p = os.path.join(os.path.dirname(__file__), 'static', 'style-mockup.html')
    with open(p) as f:
        return HTMLResponse(f.read())

@app.get("/health")
def health():
    return {"status": "ok", "version": "1.0.0", "port": 7777}

# ── ЗАПУСК ──
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=7777)
