import sqlite3, datetime

db = sqlite3.connect('/opt/data/state.db')
c = db.cursor()

# Get the Indonesia session details
print("=== ИНДОНЕЗИЯ СЕССИЯ ===")
c.execute("SELECT id, title, started_at, ended_at, source, end_reason, message_count FROM sessions WHERE id='20260623_225252_d1933226'")
r = c.fetchone()
if r:
    print(f"ID: {r[0]}")
    print(f"Title: {r[1]}")
    print(f"Started: {datetime.datetime.fromtimestamp(r[2])}")
    print(f"Ended: {datetime.datetime.fromtimestamp(r[3]) if r[3] else 'running'}")
    print(f"Source: {r[4]}")
    print(f"End reason: {r[5]}")
    print(f"Messages: {r[6]}")

# Get ALL sessions with their source 
print("\n=== ВСЕ СЕССИИ ЗА ПОСЛЕДНИЕ 24ч ===")
c.execute("SELECT id, title, source, started_at, ended_at, end_reason FROM sessions WHERE started_at > 1782280000 ORDER BY started_at DESC")
for r in c.fetchall():
    s = datetime.datetime.fromtimestamp(r[3])
    e = datetime.datetime.fromtimestamp(r[4]) if r[4] else 'активна'
    src = r[2] or '?'
    print(f"  {r[0][:30]:30s} | {s.strftime('%m-%d %H:%M')} -> {str(e)[:16] if isinstance(e, datetime.datetime) else e:16s} | {src:15s} | {str(r[1] or '?')[:40]}")

# Get messages from the Indonesia session using LIKE
print("\n=== СООБЩЕНИЯ ИНДОНЕЗИЯ (первые 40) ===")
c.execute("SELECT id, role, substr(content, 1, 250) FROM messages WHERE session_id LIKE '20260623_225252%' ORDER BY id LIMIT 40")
for r in c.fetchall():
    print(f"  [{r[0]:4d}] {r[1]:10s} | {r[2]}")

# Check if there are recent sessions with source info showing chat_id
print("\n=== СЕССИИ С ИНДОНЕЗИЕЙ В НАЗВАНИИ ===")
c.execute("SELECT id, title, source, started_at FROM sessions WHERE title LIKE '%индон%' OR title LIKE '%виз%' OR title LIKE '%indon%' OR title LIKE '%kitas%'")
for r in c.fetchall():
    s = datetime.datetime.fromtimestamp(r[3])
    print(f"  {r[0][:30]:30s} | {s.strftime('%m-%d %H:%M')} | {r[2]:20s} | {r[1]}")

# Check handoff_state for clues about topic
print("\n=== СЕССИИ С HANDOFF (передача в топик) ===")
c.execute("SELECT id, title, handoff_state, handoff_platform FROM sessions WHERE handoff_state IS NOT NULL ORDER BY started_at DESC LIMIT 5")
for r in c.fetchall():
    print(f"  {r[0][:30]:30s} | {r[2]} | {r[3]} | {r[1]}")

db.close()
