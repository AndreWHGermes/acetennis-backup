"""
LifeOS — база данных (SQLite)
"""
import sqlite3, os, json
from datetime import datetime, date

DB_PATH = os.path.join(os.path.dirname(__file__), 'lifeos.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Задачи
    c.executescript('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            category TEXT DEFAULT 'личное',
            column_name TEXT DEFAULT 'надо',
            priority TEXT DEFAULT 'medium',
            is_finance INTEGER DEFAULT 0,
            finance_amount REAL DEFAULT 0,
            due_date TEXT DEFAULT '',
            checklist TEXT DEFAULT '[]',
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now'))
        );
        
        -- Финансы: доходы/расходы
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL CHECK(type IN ('income','expense')),
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT DEFAULT '',
            source TEXT DEFAULT '',
            date TEXT DEFAULT (date('now')),
            receipt_image TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now'))
        );
        
        -- Категории расходов с бюджетом
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL UNIQUE,
            monthly_limit REAL DEFAULT 0,
            color TEXT DEFAULT '#65b730'
        );
        
        -- Финансовые счета
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            balance REAL DEFAULT 0,
            type TEXT DEFAULT 'card'
        );
        
        -- Напоминания/заметки агента
        CREATE TABLE IF NOT EXISTS agent_advice (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            type TEXT DEFAULT 'advice',
            is_read INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now'))
        );
    ''')
    
    # Миграции
    # Добавляем колонки project и stage (если ещё нет)
    try:
        c.execute("ALTER TABLE tasks ADD COLUMN project TEXT DEFAULT ''")
    except sqlite3.OperationalError:
        pass
    try:
        c.execute("ALTER TABLE tasks ADD COLUMN stage TEXT DEFAULT ''")
    except sqlite3.OperationalError:
        pass
    try:
        c.execute("ALTER TABLE tasks ADD COLUMN recurring TEXT DEFAULT ''")
    except sqlite3.OperationalError:
        pass
    try:
        c.execute("ALTER TABLE tasks ADD COLUMN recurring_day INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    try:
        c.execute("ALTER TABLE tasks ADD COLUMN assignee TEXT DEFAULT ''")
    except sqlite3.OperationalError:
        pass
    
    # Начальные данные: счета
    c.execute("SELECT COUNT(*) FROM accounts").fetchone()[0] or c.execute(
        "INSERT INTO accounts (name, balance, type) VALUES ('Основная карта', 0, 'card')"
    )
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

init_db()
