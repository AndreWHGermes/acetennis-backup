"""
LifeOS Bot — финансовый ассистент в Telegram
"""

import json, os, sys, logging, re, sqlite3, requests
from datetime import datetime, date
from typing import Optional
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s')
BASE_DIR = Path(__file__).parent
BOT_TOKEN=*** / 'bot_token.txt').read().strip()
DB_PATH = str(BASE_DIR / 'lifeos.db')

def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    return db

def add_transaction(ttype, amount, category, description='', source='telegram'):
    db = get_db()
    today = str(date.today())
    db.execute("INSERT INTO transactions (type,amount,category,description,source,date) VALUES (?,?,?,?,?,?)",
               [ttype, amount, category, description, source, today])
    amt = amount if ttype == 'income' else -amount
    db.execute("UPDATE accounts SET balance = balance + ? WHERE id=1", [amt])
    db.commit()
    return True

def get_balance():
    db = get_db()
    row = db.execute("SELECT COALESCE(balance,0) as b FROM accounts WHERE id=1").fetchone()
    return row['b'] if row else 0

def get_month():
    db = get_db()
    m = str(date.today())[:7]
    inc = db.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type='income' AND strftime('%Y-%m',date)=?", [m]).fetchone()[0]
    exp = db.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type='expense' AND strftime('%Y-%m',date)=?", [m]).fetchone()[0]
    return inc, exp

def get_today_tasks():
    db = get_db()
    today = str(date.today())
    rows = db.execute("SELECT title,priority FROM tasks WHERE due_date=? AND column_name IN ('надо','в работе') ORDER BY priority DESC LIMIT 5", [today]).fetchall()
    return [dict(r) for r in rows]

def parse_finance(text):
    text = text.lower().strip()
    m = re.search(r'(потратил|потратила|купил|купила|расход|оплатил|заплатил)\s+(\d[\d\s]*)(?:[.,](\d+))?\s*(?:руб|₽|р)?\s*(?:на)?\s(.+)', text)
    if m:
        amt = float(m.group(2).replace(' ','') + '.' + (m.group(3) or '0'))
        return {'type':'expense','amount':amt,'description':m.group(4).strip(),'category':guess_cat(m.group(4))}
    m = re.search(r'(зарплата|доход|аванс|получил|получила)\s+(\d[\d\s]*)(?:[.,](\d+))?', text)
    if m:
        amt = float(m.group(2).replace(' ','') + '.' + (m.group(3) or '0'))
        return {'type':'income','amount':amt,'description':m.group(0),'category':'зарплата'}
    m = re.search(r'^(\d[\d\s]*)(?:[.,](\d+))?\s*(?:руб|₽|р)?\s+(.+)', text)
    if m:
        amt = float(m.group(1).replace(' ','') + '.' + (m.group(2) or '0'))
        return {'type':'expense','amount':amt,'description':m.group(3).strip(),'category':guess_cat(m.group(3))}
    return None

def guess_cat(desc):
    desc = desc.lower()
    cats = {
        'продукты':['продукт','еда','магазин','пятёрочка','лента','магнит'],
        'транспорт':['такси','метро','бензин','заправк','парковк'],
        'кафе':['кафе','ресторан','кофе','обед','ланч','пицц','суши','доставк'],
        'здоровье':['аптек','лекарств','врач','больниц'],
        'жильё':['квартплат','жкх','коммунал','интернет'],
        'развлечения':['кино','театр','концерт','подписк'],
        'одежда':['одежд','обувь'],
        'техника':['техник','телефон','ноутбук'],
    }
    for cat, kws in cats.items():
        for kw in kws:
            if kw in desc:
                return cat
    return 'прочее'

def say(chat_id, text):
    try:
        requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                      json={'chat_id':chat_id,'text':text,'parse_mode':'Markdown'}, timeout=10)
    except: pass

def main():
    logging.info("Starting LifeOS Bot...")
    offset = 0
    while True:
        try:
            r = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates",
                           params={'offset':offset,'timeout':30}, timeout=35)
            data = r.json()
            if not data.get('ok'): continue
            for upd in data['result']:
                offset = upd['update_id'] + 1
                msg = upd.get('message')
                if not msg or not msg.get('text'): continue
                cid = msg['chat']['id']
                txt = msg['text'].strip()
                name = msg['from'].get('first_name','')
                logging.info(f"← {cid}: {txt[:50]}")
                
                if txt == '/start':
                    say(cid, f"🌿 *LifeOS* — финпомощник\n\nПривет{', '+name if name else ''}!\n\n💰 Расход: «потратил 500 на продукты»\n💵 Доход: «зарплата 150000»\n📊 Баланс: «сколько денег?»\n📋 Задачи: «что сегодня?»\n\n🔗 Дашборд: https://lifeos.91.132.57.16.nip.io/lifeos/\nПароль: `2026`")
                elif txt == '/help':
                    bal = get_balance()
                    inc, exp = get_month()
                    say(cid, f"💰 *Баланс:* {bal:,.0f} ₽\n📊 Месяц: +{inc:,.0f} / −{exp:,.0f}")
                elif any(k in txt.lower() for k in ['сколько денег','баланс','итог']):
                    bal = get_balance()
                    inc, exp = get_month()
                    say(cid, f"💰 *Баланс:* {bal:,.0f} ₽\n📊 За месяц: +{inc:,.0f} / −{exp:,.0f}\nЧистыми: *{inc-exp:+,.0f} ₽*")
                elif txt.lower() in ['что сегодня','задачи','план','сегодня']:
                    tasks = get_today_tasks()
                    bal = get_balance()
                    lines = [f"📅 *{date.today().strftime('%d %B %Y')}*", f"💰 Баланс: {bal:,.0f} ₽"]
                    if tasks:
                        lines.append("\n📋 *Задачи:*")
                        for t in tasks: lines.append(f"{'🔴' if t['priority']=='high' else '🟡'} {t['title']}")
                    else: lines.append("\n✅ Задач нет")
                    say(cid, '\n'.join(lines))
                else:
                    p = parse_finance(txt)
                    if p:
                        add_transaction(p['type'], p['amount'], p['category'], p['description'])
                        bal = get_balance()
                        emoji = '✅ Расход' if p['type']=='expense' else '💵 Доход'
                        sign = '−' if p['type']=='expense' else '+'
                        say(cid, f"{emoji}\n{sign}{p['amount']:,.0f} ₽ — {p['description']}\n🏷️ {p['category']}\n💰 Баланс: *{bal:,.0f} ₽*")
                    else:
                        say(cid, "🤖 Не понял. Напиши «потратил 500 на продукты» или «сколько денег?»")
        except requests.Timeout: continue
        except Exception as e: logging.error(f"Error: {e}"); continue

if __name__ == '__main__':
    main()
