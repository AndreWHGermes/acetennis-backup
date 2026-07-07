"""LifeOS Bot — финансовый ассистент"""
import json,os,sys,logging,re,sqlite3,requests
from datetime import date,datetime
from pathlib import Path
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s')

TOKEN=open(str(Path(__file__).parent / 'bot_token.txt')).read().strip()
DB = Path(__file__).parent / 'lifeos.db'

def db():
    d = sqlite3.connect(str(DB))
    d.row_factory = sqlite3.Row
    d.execute("PRAGMA journal_mode=WAL")
    return d

def add_tx(tp, amt, cat, desc='', src='bot'):
    d = db()
    d.execute("INSERT INTO transactions(type,amount,category,description,source,date) VALUES(?,?,?,?,?,?)",
              [tp,amt,cat,desc,src,str(date.today())])
    d.execute("UPDATE accounts SET balance=balance+? WHERE id=1", [amt if tp=='income' else -amt])
    d.commit()

def bal():
    d = db()
    r = d.execute("SELECT COALESCE(balance,0) FROM accounts WHERE id=1").fetchone()
    return r[0] if r else 0

def month():
    m = str(date.today())[:7]
    d = db()
    inc = d.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type='income' AND strftime('%Y-%m',date)=?",[m]).fetchone()[0]
    exp = d.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type='expense' AND strftime('%Y-%m',date)=?",[m]).fetchone()[0]
    return inc, exp

def tasks_today():
    d = db()
    t = str(date.today())
    rows = d.execute("SELECT title,priority FROM tasks WHERE due_date=? AND column_name IN ('надо','в работе') ORDER BY priority DESC LIMIT 5",[t]).fetchall()
    return [dict(r) for r in rows]

def parse_fin(text):
    t = text.lower().strip()
    m = re.search(r'(потратил|купил|расход|оплатил)\s+(\d[\d\s]*)(?:[.,](\d+))?\s*(?:руб|₽)?\s*(?:на)?\s(.+)', t)
    if m: return ('expense',float(m.group(2).replace(' ','')+'.'+(m.group(3) or '0')),m.group(4).strip())
    m = re.search(r'(зарплата|доход|аванс|получил)\s+(\d[\d\s]*)(?:[.,](\d+))?', t)
    if m: return ('income',float(m.group(2).replace(' ','')+'.'+(m.group(3) or '0')),m.group(0))
    m = re.search(r'^(\d[\d\s]*)(?:[.,](\d+))?\s*(?:руб|₽)?\s+(.+)', t)
    if m: return ('expense',float(m.group(1).replace(' ','')+'.'+(m.group(2) or '0')),m.group(3).strip())
    return None

def cat(desc):
    d = desc.lower()
    for kw,cat in [('продукт','продукты'),('еда','продукты'),('магазин','продукты'),
                    ('такси','транспорт'),('метро','транспорт'),('бензин','транспорт'),
                    ('кафе','кафе'),('ресторан','кафе'),('кофе','кафе'),('обед','кафе'),
                    ('аптек','здоровье'),('лекарств','здоровье'),
                    ('квартплат','жильё'),('жкх','жильё'),('интернет','жильё'),
                    ('кино','досуг'),('подписк','досуг'),
                    ('одежд','одежда'),('обувь','одежда')]:
        if kw in d: return cat
    return 'прочее'

def say(cid, txt):
    try:
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                      json={'chat_id':cid,'text':txt,'parse_mode':'Markdown'}, timeout=10)
    except: pass

def main():
    logging.info("Bot starting...")
    off = 0
    while True:
        try:
            r = requests.get(f"https://api.telegram.org/bot{TOKEN}/getUpdates",
                           params={'offset':off,'timeout':30}, timeout=35)
            data = r.json()
            if not data.get('ok'): continue
            for u in data['result']:
                off = u['update_id']+1
                m = u.get('message')
                if not m or not m.get('text'): continue
                cid = m['chat']['id']; txt = m['text'].strip(); name = m['from'].get('first_name','')
                logging.info(f"<- {cid}: {txt[:50]}")
                if txt == '/start':
                    say(cid, f"🌿 *LifeOS* — финпомощник\n\nПривет{', '+name if name else ''}!\n\n💰 Расход: «потратил 500 на продукты»\n💵 Доход: «зарплата 100000»\n📊 Баланс: «сколько денег?»\n\n🔗 Дашборд: https://lifeos.91.132.57.16.nip.io/lifeos/\nПароль: `2026`")
                elif any(k in txt.lower() for k in ['сколько денег','баланс','итог','осталось']):
                    b = bal(); i,e = month()
                    say(cid, f"💰 *Баланс:* {b:,.0f} ₽\n📊 Месяц: +{i:,.0f} / -{e:,.0f}\nЧистыми: *{i-e:+,.0f} ₽*")
                elif txt.lower() in ['что сегодня','задачи','план','сегодня']:
                    ts = tasks_today(); b = bal()
                    lines = [f"📅 *{date.today().strftime('%d %B %Y')}*", f"💰 Баланс: {b:,.0f} ₽"]
                    if ts:
                        lines.append("\n📋 *Задачи:*")
                        for t in ts: lines.append(f"{'🔴' if t['priority']=='high' else '🟡'} {t['title']}")
                    else: lines.append("\n✅ Без задач")
                    say(cid, '\n'.join(lines))
                else:
                    p = parse_fin(txt)
                    if p:
                        add_tx(p[0],p[1],cat(p[2]),p[2])
                        b = bal()
                        sign = '-' if p[0]=='expense' else '+'
                        emj = '✅ Расход' if p[0]=='expense' else '💵 Доход'
                        say(cid, f"{emj}\n{sign}{p[1]:,.0f} ₽ — {p[2][:40]}\n🏷️ {cat(p[2])}\n💰 Баланс: *{b:,.0f} ₽*")
                    else:
                        say(cid, "🤖 Не понял. Напиши «потратил 500 на продукты» или «сколько денег?»")
        except requests.Timeout: continue
        except Exception as e: logging.error(f"Error: {e}")
if __name__ == '__main__':
    main()
