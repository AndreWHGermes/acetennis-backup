# FastAPI template for booking CRM system
# Copy this as a starting point, then add club-specific logic

import json, os, sqlite3, time, uuid, threading
from pathlib import Path
from datetime import datetime, timedelta
import jwt
from fastapi import FastAPI, HTTPException, Header, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

JWT_SECRET="change...ALGO = "HS256"
JWT_EXPIRY_DAYS = 30
BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "tele-v-balance"
DB_PATH = BASE_DIR / "booking.db"
SETTINGS_PATH = BASE_DIR / "settings.json"
_sms_codes = {}
_sms_lock = threading.Lock()

def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY, phone TEXT UNIQUE NOT NULL, name TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now')),
            abonement_type TEXT DEFAULT '', abonement_sessions_total INTEGER DEFAULT 0,
            abonement_sessions_left INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS bookings (
            id TEXT PRIMARY KEY, user_id TEXT, date TEXT NOT NULL, time TEXT NOT NULL,
            equip_id TEXT NOT NULL, equip_name TEXT DEFAULT '', client_name TEXT NOT NULL,
            client_phone TEXT NOT NULL, status TEXT DEFAULT 'confirmed', is_trial INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS session_log (
            id TEXT PRIMARY KEY, user_id TEXT, booking_id TEXT,
            date TEXT NOT NULL, time TEXT NOT NULL, equip_name TEXT DEFAULT '',
            attended INTEGER DEFAULT 1, created_at TEXT DEFAULT (datetime('now'))
        );
    """)
    conn.commit()
    return conn

def _gen_id(): return str(uuid.uuid4())
def _gen_code(): return str(1000 + uuid.uuid4().int % 9000)
def _load_settings():
    d = {"equipment": [{"id":"1","name":"Тренажёр №1"},{"id":"2","name":"Тренажёр №2"}],
         "passes": [{"name":"Пробное","days":1},{"name":"Базовый","days":30},{"name":"Безлимит","days":0}],
         "workStart":"09:00","workEnd":"22:00","slotDuration":60,"maxDays":14,
         "trialNoReg":True,"trialSms":True,"trialConfirmText":"Спасибо!","closedDays":[]}
    if SETTINGS_PATH.exists():
        try: return {**d, **json.loads(open(SETTINGS_PATH).read())}
        except: pass
    return d
def _save_settings(d): open(SETTINGS_PATH,"w").write(json.dumps(d,ensure_ascii=False,indent=2))
def _create_token(uid):
    return jwt.encode({"sub":uid,"iat":int(time.time()),"exp":int(time.time())+JWT_EXPIRY_DAYS*86400},JWT_SECRET,algorithm=JWT_ALGO)
def _decode_token(t):
    try: return jwt.decode(t,JWT_SECRET,algorithms=[JWT_ALGO])
    except: return None

app = FastAPI(title="Booking CRM")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])

class SendCodeReq(BaseModel): phone: str
class LoginReq(BaseModel): phone: str; code: str
class BookReq(BaseModel):
    date: str; time: str; equip_id: str = ""; equipId: str = ""
    equip_name: str = ""; client_name: str = ""; client_phone: str = ""; is_trial: bool = False
class AssignReq(BaseModel): user_id: str; type: str = ""; sessions_count: int = 0
class StatusReq(BaseModel): status: str

@app.post("/api/auth/send-code")
async def send_code(req: SendCodeReq):
    code = _gen_code()
    with _sms_lock: _sms_codes[req.phone.strip()] = {"code":code,"expires":time.time()+300}
    return {"ok":True,"code":code}

@app.post("/api/auth/login")
async def login(req: LoginReq):
    with _sms_lock:
        s = _sms_codes.get(req.phone.strip())
        if not s or s["code"]!=req.code.strip() or s["expires"]<time.time():
            raise HTTPException(401,"Invalid or expired code")
        _sms_codes.pop(req.phone.strip(),None)
    conn = get_db()
    try:
        u = conn.execute("SELECT * FROM users WHERE phone=?",(req.phone.strip(),)).fetchone()
        if not u:
            uid = _gen_id(); conn.execute("INSERT INTO users (id,phone) VALUES (?,?)",(uid,req.phone.strip()))
            conn.commit(); u = conn.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone()
        d = dict(u); tok = _create_token(d["id"])
        return {"token":tok,"user":d}
    finally: conn.close()

@app.get("/api/auth/me")
async def auth_me(auth: str = Header("")):
    if not auth: raise HTTPException(401)
    payload = _decode_token(auth.replace("Bearer ",""))
    if not payload: raise HTTPException(401)
    conn = get_db()
    try:
        u = conn.execute("SELECT * FROM users WHERE id=?",(payload["sub"],)).fetchone()
        if not u: raise HTTPException(401)
        return {"user": dict(u)}
    finally: conn.close()

@app.post("/api/book")
async def create_booking(req: BookReq, auth: str = Header("")):
    conn = get_db()
    try:
        eid = req.equip_id or req.equipId
        if not eid: raise HTTPException(422,"equip_id required")
        settings = _load_settings()
        equip = next((e for e in settings["equipment"] if e["id"]==eid),None)
        ename = req.equip_name or (equip["name"] if equip else "Тренажёр")
        existing = conn.execute("SELECT id FROM bookings WHERE date=? AND time=? AND equip_id=? AND status!='cancelled'",(req.date,req.time,eid)).fetchone()
        if existing: raise HTTPException(409,"Это время уже занято")
        uid, cn, cp = None, req.client_name, req.client_phone
        if auth:
            try:
                payload = _decode_token(auth.replace("Bearer ",""))
                if payload:
                    u = conn.execute("SELECT * FROM users WHERE id=?",(payload["sub"],)).fetchone()
                    if u: uid = u["id"]; cn = cn or u["name"]; cp = cp or u["phone"]
            except: pass
        bid = _gen_id()
        conn.execute("INSERT INTO bookings (id,user_id,date,time,equip_id,equip_name,client_name,client_phone,status,is_trial) VALUES (?,?,?,?,?,?,?,?,'confirmed',?)",
                     (bid,uid,req.date,req.time,eid,ename,cn,cp,1 if req.is_trial else 0))
        conn.commit()
        return {"ok":True,"booking":dict(conn.execute("SELECT * FROM bookings WHERE id=?",(bid,)).fetchone())}
    finally: conn.close()

@app.get("/api/bookings")
async def get_bookings(date: str = Query(...)):
    conn = get_db()
    try:
        return {"bookings":[dict(r) for r in conn.execute("SELECT * FROM bookings WHERE date=? ORDER BY time",(date,)).fetchall()],"date":date}
    finally: conn.close()

@app.get("/api/my-bookings")
async def my_bookings(auth: str = Header("")):
    payload = _decode_token(auth.replace("Bearer ",""))
    if not payload: raise HTTPException(401)
    conn = get_db()
    try:
        return {"bookings":[dict(r) for r in conn.execute("SELECT * FROM bookings WHERE user_id=? ORDER BY date,time",(payload["sub"],)).fetchall()]}
    finally: conn.close()

@app.post("/api/book/cancel/{bid}")
async def cancel_booking(bid: str, auth: str = Header("")):
    payload = _decode_token(auth.replace("Bearer ",""))
    if not payload: raise HTTPException(401)
    conn = get_db()
    try:
        conn.execute("UPDATE bookings SET status='cancelled' WHERE id=?",(bid,))
        conn.commit(); return {"ok":True}
    finally: conn.close()

@app.get("/api/profile/history")
async def get_history(auth: str = Header("")):
    payload = _decode_token(auth.replace("Bearer ",""))
    if not payload: raise HTTPException(401)
    conn = get_db()
    try:
        return {"history":[dict(r) for r in conn.execute("SELECT * FROM session_log WHERE user_id=? ORDER BY date DESC LIMIT 50",(payload["sub"],)).fetchall()]}
    finally: conn.close()

@app.get("/api/bookings/all")
async def all_bookings():
    conn = get_db()
    try:
        return {"bookings":[dict(r) for r in conn.execute("SELECT * FROM bookings ORDER BY date DESC LIMIT 200").fetchall()]}
    finally: conn.close()

@app.put("/api/bookings/{bid}/status")
async def update_status(bid: str, req: StatusReq):
    if req.status not in ("confirmed","cancelled","completed","visited"): raise HTTPException(422)
    conn = get_db()
    try:
        b = conn.execute("SELECT * FROM bookings WHERE id=?",(bid,)).fetchone()
        if not b: raise HTTPException(404)
        conn.execute("UPDATE bookings SET status=? WHERE id=?",(req.status,bid))
        if req.status in ("visited","completed") and b["user_id"]:
            conn.execute("INSERT INTO session_log (id,user_id,booking_id,date,time,equip_name) VALUES (?,?,?,?,?,?)",(_gen_id(),b["user_id"],bid,b["date"],b["time"],b["equip_name"]))
            conn.execute("UPDATE users SET abonement_sessions_left = MAX(0,abonement_sessions_left-1) WHERE id=?",(b["user_id"],))
        conn.commit()
        return {"ok":True,"booking":dict(conn.execute("SELECT * FROM bookings WHERE id=?",(bid,)).fetchone())}
    finally: conn.close()

@app.post("/api/abonement/assign")
async def assign_abonement(req: AssignReq):
    conn = get_db()
    try:
        conn.execute("UPDATE users SET abonement_type=?,abonement_sessions_total=?,abonement_sessions_left=? WHERE id=?",(req.type,req.sessions_count,req.sessions_count,req.user_id))
        conn.commit()
        return {"ok":True,"user":dict(conn.execute("SELECT * FROM users WHERE id=?",(req.user_id,)).fetchone())}
    finally: conn.close()

@app.get("/api/clients")
async def get_clients():
    conn = get_db()
    try:
        return {"clients":[dict(r) for r in conn.execute("SELECT u.*,(SELECT MAX(date) FROM bookings WHERE user_id=u.id) as last_visit FROM users u ORDER BY u.created_at DESC").fetchall()]}
    finally: conn.close()

@app.get("/api/settings")
async def get_settings(): return _load_settings()

@app.post("/api/settings")
async def update_settings(data: dict):
    _save_settings(data); return {"ok":True,"settings":_load_settings()}

@app.get("/api/stats")
async def get_stats():
    t = datetime.now().strftime("%Y-%m-%d")
    w = (datetime.now()-timedelta(days=7)).strftime("%Y-%m-%d")
    conn = get_db()
    try:
        return {"today":conn.execute("SELECT COUNT(*) FROM bookings WHERE date=?",(t,)).fetchone()[0],
                "week":conn.execute("SELECT COUNT(*) FROM bookings WHERE date>=?",(w,)).fetchone()[0],
                "clients":conn.execute("SELECT COUNT(DISTINCT phone) FROM bookings").fetchone()[0],
                "bookings":conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]}
    finally: conn.close()

@app.get("/api/health")
async def health(): return {"status":"ok","database":"connected"}

if STATIC_DIR.exists():
    app.mount("/",StaticFiles(directory=str(STATIC_DIR),html=True),name="static")

if __name__ == "__main__":
    port = int(os.environ.get("PORT",8110))
    uvicorn.run(app,host="0.0.0.0",port=port)
