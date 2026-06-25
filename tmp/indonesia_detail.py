import sqlite3, datetime, json

db = sqlite3.connect('/opt/data/state.db')
c = db.cursor()

# Find all messages that were sent to the supergroup during the Indonesia session
print("=== СООБЩЕНИЯ, ОТПРАВЛЕННЫЕ В СУПЕРГРУППУ ===")
c.execute("SELECT id, role, content FROM messages WHERE session_id='20260623_225252_d1933226' AND role='tool' AND content LIKE '%1003989457196%' ORDER BY id")
for r in c.fetchall():
    try:
        d = json.loads(r[2])
        msg_id = d.get('message_id', '?')
        print(f"  [msg {msg_id}] chat={d.get('chat_id','')} platform={d.get('platform','')}")
    except:
        # Try to parse the content differently - some are errors
        content = r[2][:200]
        print(f"  [raw] {content}")

# Also show the actual assistant messages that were sent as status updates
print("\n=== СТАТУС-СООБЩЕНИЯ В ТОПИК ===")
c.execute("SELECT id, content FROM messages WHERE session_id='20260623_225252_d1933226' AND role='assistant' AND content LIKE '%⏳%' ORDER BY id")
for r in c.fetchall():
    lines = r[1].split('\n')
    first_line = lines[0][:150]
    print(f"  {first_line}")

# Check what research files exist
print("\n=== СОЗДАННЫЕ ФАЙЛЫ ===")
files = [
    '/opt/data/research-plan-kitas.md',
    '/opt/data/kitas-research.md', 
    '/opt/data/competitors-kitas.md',
    '/opt/data/rlm-analysis-kitas.md',
    '/opt/data/kitas-final-report.md'
]
import os
for f in files:
    sz = os.path.getsize(f) if os.path.exists(f) else 0
    mtime = datetime.datetime.fromtimestamp(os.path.getmtime(f)).strftime('%m-%d %H:%M') if os.path.exists(f) else '-'
    print(f"  {f.split('/')[-1]:30s} {sz:>6} bytes {mtime}")

db.close()
