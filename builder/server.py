#!/usr/bin/env python3
"""Тело в балансе — FastAPI-бэкенд системы управления клубом.

Версия 3.0 — парольная аутентификация, роли, первый запуск.
"""

import json, os, sqlite3, time, uuid, secrets, re
from pathlib import Path
from datetime import datetime, timedelta
from contextlib import contextmanager

import jwt
from fastapi import FastAPI, HTTPException, Header, Query, Body
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn

# ── Константы ──────────────────────────────────────────────────────────────
JWT_SECRET = os.environ.get("JWT_SECRET", "bodybalance-secret-key-2026")
MASTER_PASSWORD = os.environ.get("MASTER_PASSWORD", "SuperSecret999!")
JWT_ALGO = "HS256"
JWT_EXPIRY_DAYS = 30
FIRST_SETUP_CODE = "7777"
SYSTEM_ACTIVATION_CODE = os.environ.get("SYSTEM_ACTIVATION_CODE", "7777")
MAX_LOGIN_ATTEMPTS = 5
LOGIN_BLOCK_MINUTES = 15

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "booking.db"
SETTINGS_PATH = BASE_DIR / "settings.json"
STATIC_DIR = BASE_DIR / "tele-v-balance"

# ═══════════════════════════════════════════════════════════════════════════
#  БАЗА ДАННЫХ
# ═══════════════════════════════════════════════════════════════════════════

@contextmanager
def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            phone TEXT UNIQUE NOT NULL,
            name TEXT DEFAULT '',
            password_hash TEXT NOT NULL DEFAULT '',
            role TEXT NOT NULL DEFAULT 'client',
            is_active INTEGER DEFAULT 1,
            birthday TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS bookings (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            equip_id TEXT DEFAULT '',
            equip_name TEXT DEFAULT '',
            status TEXT DEFAULT 'confirmed',
            is_trial INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS abonement_history (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            abonement_type TEXT NOT NULL,
            sessions_total INTEGER NOT NULL,
            sessions_used INTEGER DEFAULT 0,
            start_date TEXT NOT NULL,
            end_date TEXT,
            status TEXT DEFAULT 'active',
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS teacher_profiles (
            user_id TEXT PRIMARY KEY,
            photo_url TEXT DEFAULT '',
            description TEXT DEFAULT '',
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS shifts (
            id TEXT PRIMARY KEY,
            admin_id TEXT NOT NULL,
            date TEXT NOT NULL,
            time_start TEXT NOT NULL,
            time_end TEXT NOT NULL,
            FOREIGN KEY (admin_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS login_attempts (
            ip TEXT NOT NULL,
            attempt_time TEXT DEFAULT (datetime('now'))
        );
    """)
    conn.commit()
    # ── Миграция: is_owner ──
    try:
        conn.execute("ALTER TABLE users ADD COLUMN is_owner INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    try:
        yield conn
    finally:
        conn.close()


def _is_first_run():
    """True если в системе нет ни одного директора."""
    with get_db() as conn:
        row = conn.execute("SELECT COUNT(*) as cnt FROM users WHERE role='director'").fetchone()
        return row["cnt"] == 0


def _gen_id() -> str:
    return str(uuid.uuid4())


def _normalize_phone(phone: str) -> str:
    """Очищает телефон от форматирования, оставляет только цифры.
    Убирает ведущую 7/8, которая добавляется маской.
    Примеры: '+7 (999) 111-22-33' → '9991112233',
             '+7 (921) 408-9' → '9214089',
             '9999' → '9999'"""
    digits = re.sub(r'\D', '', phone)
    if digits.startswith(('7', '8')):
        digits = digits[1:]
    return digits


# ═══════════════════════════════════════════════════════════════════════════
#  ПАРОЛИ (bcrypt-подобный через hashlib, чтобы без внешних зависимостей)
# ═══════════════════════════════════════════════════════════════════════════

import hashlib, base64

def _hash_password(password: str) -> str:
    """SHA-256 с солью (uuid). Хранится как salt$hash."""
    salt = secrets.token_hex(8)
    h = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}${h}"

def _verify_password(password: str, hashed: str) -> bool:
    if not hashed or "$" not in hashed:
        return False
    salt, expected = hashed.split("$", 1)
    h = hashlib.sha256((salt + password).encode()).hexdigest()
    return h == expected


# ═══════════════════════════════════════════════════════════════════════════
#  НАСТРОЙКИ
# ═══════════════════════════════════════════════════════════════════════════

DEFAULT_SETTINGS = {
    "equipment": [],
    "passes": [],
    "workStart": "09:00",
    "workEnd": "21:00",
    "slotDuration": 60,
    "maxDays": 14,
    "cancelHours": 24,
    "closedDays": [],
    "clubPhone": "",
    "clubAddress": "",
}

def _load_settings() -> dict:
    if SETTINGS_PATH.exists():
        try:
            data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            return {**DEFAULT_SETTINGS, **data}
        except (json.JSONDecodeError, OSError):
            pass
    return dict(DEFAULT_SETTINGS)

def _save_settings(data: dict) -> None:
    merged = {**DEFAULT_SETTINGS, **data}
    SETTINGS_PATH.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")


# ═══════════════════════════════════════════════════════════════════════════
#  JWT / AUTH
# ═══════════════════════════════════════════════════════════════════════════

def _create_token(sub: str, role: str = "client") -> str:
    payload = {
        "sub": sub,
        "role": role,
        "iat": int(time.time()),
        "exp": int(time.time()) + JWT_EXPIRY_DAYS * 86400,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)

def _decode_token(token: str):
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO])
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None

def _check_login_attempts(ip: str) -> bool:
    """Проверить, не заблокирован ли IP. Если заблокирован — False."""
    with get_db() as conn:
        cutoff = (datetime.now() - timedelta(minutes=LOGIN_BLOCK_MINUTES)).isoformat()
        conn.execute("DELETE FROM login_attempts WHERE attempt_time < ?", (cutoff,))
        row = conn.execute(
            "SELECT COUNT(*) as cnt FROM login_attempts WHERE ip=? AND attempt_time > ?",
            (ip, cutoff),
        ).fetchone()
        if row["cnt"] >= MAX_LOGIN_ATTEMPTS:
            return False
        conn.execute("INSERT INTO login_attempts (ip) VALUES (?)", (ip,))
        conn.commit()
    return True

def _require_auth(auth: str, allowed_roles: list = None):
    """Return (user_dict | None, is_admin bool)."""
    if not auth:
        return None, False
    payload = _decode_token(auth.replace("Bearer ", ""))
    if not payload:
        return None, False
    role = payload.get("role", "client")
    if allowed_roles and role not in allowed_roles:
        return None, False
    if role in ("admin", "director"):
        return None, role == "director"
    with get_db() as conn:
        row = conn.execute("SELECT * FROM users WHERE id=?", (payload["sub"],)).fetchone()
        return (dict(row), False) if row else (None, False)

def _require_role(auth: str, roles: list):
    """Проверить, что роль из списка. Возвращает (user_dict или None, role_str)."""
    if not auth:
        return _respond_error("UNAUTHORIZED", "Необходима авторизация", 401)
    payload = _decode_token(auth.replace("Bearer ", ""))
    if not payload:
        return _respond_error("UNAUTHORIZED", "Недействительный токен", 401)
    role = payload.get("role", "")
    if role not in roles:
        return _respond_error("FORBIDDEN", "Недостаточно прав", 403)
    if role == "client":
        with get_db() as conn:
            row = conn.execute("SELECT * FROM users WHERE id=?", (payload["sub"],)).fetchone()
            if not row:
                return _respond_error("UNAUTHORIZED", "Пользователь не найден", 401)
            return dict(row), role
    return None, role

def _respond_success(data, total: int | None = None) -> dict:
    if total is not None:
        return {"success": True, "data": data, "total": total}
    return {"success": True, "data": data}

def _respond_error(code: str, message: str, status_code: int = 400):
    return JSONResponse(
        status_code=status_code,
        content={"success": False, "error": {"code": code, "message": message}},
    )


# ── Pydantic models ───────────────────────────────────────────────────────

class LoginReq(BaseModel):
    phone: str
    password: str = ""

class FirstSetupReq(BaseModel):
    phone: str
    password: str  # must be 7777

class ChangePasswordReq(BaseModel):
    old_password: str
    new_password: str

class BookReq(BaseModel):
    date: str
    time: str
    equip_id: str = ""
    equip_name: str = ""
    is_trial: bool = False

class AddClientReq(BaseModel):
    name: str = ""
    phone: str
    birthday: str = ""
    notes: str = ""

class AssignAbonementReq(BaseModel):
    abonement_type: str
    sessions_total: int
    days: int = 30

class AddAdminReq(BaseModel):
    name: str
    phone: str
    password: str

class UpdateTeacherProfileReq(BaseModel):
    photo_url: str = ""
    description: str = ""

class ShiftReq(BaseModel):
    admin_id: str
    date: str
    time_start: str
    time_end: str

class SettingsUpdate(BaseModel):
    workStart: str = "09:00"
    workEnd: str = "21:00"
    slotDuration: int = 60
    maxDays: int = 14
    cancelHours: int = 24
    clubPhone: str = ""
    clubAddress: str = ""
    equipment: list = []
    passes: list = []
    closedDays: list = []


# ═══════════════════════════════════════════════════════════════════════════
#  ПРИЛОЖЕНИЕ
# ═══════════════════════════════════════════════════════════════════════════

app = FastAPI(title="Тело в балансе — API клуба")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ═══════════════════════════════════════════════════════════════════════════
#  AUTH ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/v1/auth/status")
async def auth_status():
    """Возвращает информацию о состоянии системы (первый запуск или нет)."""
    return _respond_success({
        "first_run": _is_first_run(),
    })

@app.post("/api/v1/auth/first-setup")
async def first_setup(req: FirstSetupReq):
    """Первый запуск: пароль 7777 → создание директора → принудительная смена пароля."""
    if not _is_first_run():
        return _respond_error("ALREADY_SETUP", "Система уже настроена", 400)
    if req.password != FIRST_SETUP_CODE:
        return _respond_error("INVALID_CODE", "Неверный код первого запуска", 401)
    phone = req.phone.strip()
    # Создаём директора с временным хешем (сразу заставим сменить пароль)
    temp_hash = _hash_password(FIRST_SETUP_CODE)
    user_id = _gen_id()
    with get_db() as conn:
        conn.execute(
            "INSERT INTO users (id, phone, name, password_hash, role) VALUES (?, ?, ?, ?, 'director')",
            (user_id, phone, "Директор", temp_hash),
        )
        conn.commit()
    token = _create_token(user_id, role="director")
    return _respond_success({
        "token": token,
        "role": "director",
        "user": {"id": user_id, "name": "Директор", "phone": phone},
        "must_change_password": True,
    })

@app.post("/api/v1/auth/login")
async def auth_login(req: LoginReq, request=None):
    """Вход по номеру телефона и паролю.
    
    Логика:
    - Клиент: пароль = последние 2 цифры номера
    - Админ/директор: пароль = 4 цифры (хранится в password_hash)
    - Один номер → два пароля: админ вводит 4 цифры → админка, те же 2 цифры → клиент
    - Мастер-пароль: emergency вход
    - Первый запуск: 7777 → создание директора → смена пароля
    """
    input_phone = req.phone.strip()
    password = req.password.strip()
    
    if not password:
        return _respond_error("INVALID_INPUT", "Пароль обязателен", 400)
    
    # ─── Секретный кабинет (без номера, только пароль) ───
    if not input_phone and password == MASTER_PASSWORD:
        token = _create_token("secret", role="director")
        return _respond_success({
            "token": token, "role": "director",
            "user": {"id": "secret", "name": "Настройки", "phone": ""},
            "master_login": True, "is_technical": True,
        })
    
    if not input_phone:
        return _respond_error("INVALID_INPUT", "Номер телефона обязателен", 400)
    
    phone = _normalize_phone(input_phone)
    
    # ─── Мастер-пароль (аварийный вход) ───
    if MASTER_PASSWORD and password == MASTER_PASSWORD:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM users WHERE phone=?", (phone,)).fetchone()
            if row:
                user = dict(row)
                token = _create_token(user["id"], role="director")
                return _respond_success({
                    "token": token, "role": "director",
                    "user": {"id": user["id"], "name": user["name"], "phone": user["phone"]},
                    "master_login": True,
                })
            # Создаём нового директора по мастер-паролю
            user_id = _gen_id()
            conn.execute(
                "INSERT INTO users (id, phone, name, password_hash, role) VALUES (?, ?, ?, ?, 'director')",
                (user_id, phone, "Директор", _hash_password(MASTER_PASSWORD)),
            )
            conn.commit()
            token = _create_token(user_id, role="director")
            return _respond_success({
                "token": token, "role": "director",
                "user": {"id": user_id, "name": "Директор", "phone": phone},
                "master_login": True,
            })
    
    # ─── Первый запуск: код 7777 → создание директора ───
    if _is_first_run():
        if password != FIRST_SETUP_CODE:
            return _respond_error("FIRST_RUN", "Неверный код первого запуска. Используйте 7777", 401)
        # Создаём директора с временным хешем (7777) — сразу заставим сменить пароль
        temp_hash = _hash_password(FIRST_SETUP_CODE)
        user_id = _gen_id()
        with get_db() as conn:
            # Проверяем, нет ли уже такого номера
            existing = conn.execute("SELECT id FROM users WHERE phone=?", (phone,)).fetchone()
            if existing:
                return _respond_error("PHONE_EXISTS", "Этот номер уже зарегистрирован", 400)
            conn.execute(
                "INSERT INTO users (id, phone, name, password_hash, role) VALUES (?, ?, ?, ?, 'director')",
                (user_id, phone, "Директор", temp_hash),
            )
            conn.commit()
        token = _create_token(user_id, role="director")
        return _respond_success({
            "token": token,
            "role": "director",
            "user": {"id": user_id, "name": "Директор", "phone": phone},
            "must_change_password": True,
        })
    
    # ─── Проверка блокировки IP ───
    client_ip = request.client.host if request else "unknown"
    if not _check_login_attempts(client_ip):
        remain = LOGIN_BLOCK_MINUTES
        return _respond_error("BLOCKED", f"Слишком много попыток. Повторите через {remain} мин.", 429)
    
    # ─── Поиск пользователя ───
    with get_db() as conn:
        row = conn.execute("SELECT * FROM users WHERE phone=?", (phone,)).fetchone()
        if not row:
            # Пользователь не найден — предложим зарегистрироваться как клиент
            return _respond_error("USER_NOT_FOUND", "Пользователь не найден. Обратитесь к администратору", 404)
        
        user = dict(row)
        if not user["is_active"]:
            return _respond_error("BLOCKED", "Пользователь заблокирован", 403)
        
        # ─── Определяем роль по паролю ───
        role = None
        
        # Вариант А: админ/директор — проверяем сохранённый хеш пароля (4 цифры)
        if user["password_hash"] and _verify_password(password, user["password_hash"]):
            if user["role"] in ("admin", "director"):
                role = user["role"]
            else:
                role = "client"
        
        # Вариант Б: последние 2 цифры номера (клиентский вход для ЛЮБОГО пользователя)
        if role is None and len(phone) >= 2:
            last_two = phone[-2:]
            if password == last_two:
                role = "client"
        
        if role is None:
            return _respond_error("INVALID_PASSWORD", "Неверный пароль", 401)
        
        token = _create_token(user["id"], role=role)
        return _respond_success({
            "token": token,
            "role": role,
            "user": {"id": user["id"], "name": user["name"], "phone": user["phone"]},
        })

@app.post("/api/v1/auth/change-password")
async def change_password(req: ChangePasswordReq, authorization: str = Header("")):
    """Смена пароля (для админа/директора)."""
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    user_obj, role = result
    phone = ""  # for admins/directors we use the token sub
    payload = _decode_token(authorization.replace("Bearer ", ""))
    user_id = payload["sub"]

    with get_db() as conn:
        if user_obj:
            row = conn.execute("SELECT * FROM users WHERE id=?", (user_obj["id"],)).fetchone()
        else:
            row = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
        if not row:
            return _respond_error("USER_NOT_FOUND", "Пользователь не найден", 404)
        user = dict(row)
        if not _verify_password(req.old_password, user["password_hash"]):
            return _respond_error("INVALID_PASSWORD", "Неверный старый пароль", 401)
        if len(req.new_password) < 4 or len(req.new_password) > 20:
            return _respond_error("INVALID_PASSWORD", "Пароль должен быть от 4 до 20 символов", 400)
        new_hash = _hash_password(req.new_password)
        conn.execute("UPDATE users SET password_hash=? WHERE id=?", (new_hash, user["id"]))
        conn.commit()
    return _respond_success({"message": "Пароль изменён"})


# ═══════════════════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════
#  /api/login — SPEC v3.0 (приоритетный логин)
# ═══════════════════════════════════════════════════════════════

@app.post("/api/login")
async def api_login(req: LoginReq, request=None):
    """Вход по спецификации v3.0.
    
    Приоритет:
    1. MASTER_PASSWORD → директор (телефон игнорируется)
    2. SYSTEM_ACTIVATION_CODE → создание директора
    3. Номер + пароль из БД → клиент/админ
    """
    password = req.password.strip()
    
    if not password:
        return _respond_error("INVALID_INPUT", "Пароль обязателен", 400)
    
    # ─── ШАГ 1: Мастер-пароль ───
    if MASTER_PASSWORD and password == MASTER_PASSWORD:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM users WHERE role='director' AND is_owner=1 ORDER BY created_at LIMIT 1").fetchone()
            if row:
                user = dict(row)
            else:
                user_id = _gen_id()
                conn.execute(
                    "INSERT INTO users (id, phone, name, password_hash, role, is_owner) VALUES (?, ?, ?, ?, 'director', 1)",
                    (user_id, '+700****0000', 'Директор', _hash_password(MASTER_PASSWORD)),
                )
                conn.commit()
                user = dict(conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone())
        token = _create_token(user["id"], role='director')
        return JSONResponse({
            "success": True, "token": token, "role": 'director', "is_owner": True,
            "redirect_url": '/director/dashboard',
        })
    
    # ─── ШАГ 2: Код активации ───
    activation_active = SYSTEM_ACTIVATION_CODE is not None
    if activation_active and password == SYSTEM_ACTIVATION_CODE:
        with get_db() as conn:
            existing = conn.execute("SELECT id FROM users WHERE role='director' AND is_owner=1").fetchone()
            if existing:
                return _respond_error("ALREADY_SETUP", "Код активации уже использован", 400)
        phone = req.phone.strip()
        if not phone:
            return _respond_error("PHONE_REQUIRED", "Введите номер телефона для активации", 400)
        normalized = _normalize_phone(phone)
        temp_hash = _hash_password(SYSTEM_ACTIVATION_CODE)
        user_id = _gen_id()
        with get_db() as conn:
            conn.execute(
                "INSERT INTO users (id, phone, name, password_hash, role, is_owner) VALUES (?, ?, ?, ?, 'director', 1)",
                (user_id, normalized, 'Директор', temp_hash),
            )
            conn.commit()
        return JSONResponse({
            "success": True, "message": "Директор создан. Установите постоянный пароль.",
            "require_password_change": True, "redirect_url": '/setup-password',
            "user_id": user_id,
        })
    
    # ─── ШАГ 3: Обычный вход ───
    input_phone = req.phone.strip()
    if not input_phone:
        return _respond_error("PHONE_REQUIRED", "Введите номер телефона", 400)
    
    phone = _normalize_phone(input_phone)
    
    # Проверка блокировки IP
    client_ip = request.client.host if request else "unknown"
    if not _check_login_attempts(client_ip):
        return _respond_error("BLOCKED", f"Слишком много попыток. Повторите через {LOGIN_BLOCK_MINUTES} мин.", 429)
    
    with get_db() as conn:
        row = conn.execute("SELECT * FROM users WHERE phone=?", (phone,)).fetchone()
        if not row:
            return _respond_error("USER_NOT_FOUND", "Пользователь не найден", 404)
        user = dict(row)
        if not user["is_active"]:
            return _respond_error("BLOCKED", "Пользователь заблокирован", 403)
        if not _verify_password(password, user["password_hash"]):
            return _respond_error("WRONG_PASSWORD", "Неверный пароль", 401)
    
    role = user["role"]
    is_owner = user.get("is_owner", 0)
    if role == 'admin' and is_owner:
        role = 'director'
    
    token = _create_token(user["id"], role=role)
    redirect_map = {'client': '/client/dashboard', 'admin': '/admin/dashboard', 'director': '/director/dashboard'}
    
    return JSONResponse({
        "success": True, "token": token, "role": role, "is_owner": bool(is_owner),
        "redirect_url": redirect_map.get(role, '/'),
    })

#  DIRECTOR ENDPOINTS (только директор)
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/v1/director/admins")
async def director_list_admins(authorization: str = Header("")):
    result = _require_role(authorization, ["director"])
    if isinstance(result, JSONResponse):
        return result
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, phone, name, role, is_active, created_at FROM users WHERE role IN ('admin', 'director')"
        ).fetchall()
    return _respond_success([dict(r) for r in rows])

@app.post("/api/v1/director/admins")
async def director_add_admin(req: AddAdminReq, authorization: str = Header("")):
    result = _require_role(authorization, ["director"])
    if isinstance(result, JSONResponse):
        return result
    phone = req.phone.strip()
    if len(req.password) != 4 or not req.password.isdigit():
        return _respond_error("INVALID_PASSWORD", "Пароль должен быть 4 цифры", 400)
    name = req.name.strip() or "Администратор"
    with get_db() as conn:
        existing = conn.execute("SELECT id FROM users WHERE phone=?", (phone,)).fetchone()
        if existing:
            return _respond_error("PHONE_EXISTS", "Номер уже зарегистрирован", 400)
        user_id = _gen_id()
        pwd_hash = _hash_password(req.password)
        conn.execute(
            "INSERT INTO users (id, phone, name, password_hash, role) VALUES (?, ?, ?, ?, 'admin')",
            (user_id, phone, name, pwd_hash),
        )
        conn.execute("INSERT INTO teacher_profiles (user_id, photo_url, description) VALUES (?, '', '')", (user_id,))
        conn.commit()
    return _respond_success({"id": user_id, "name": name, "phone": phone, "role": "admin"})

@app.delete("/api/v1/director/admins/{admin_id}")
async def director_remove_admin(admin_id: str, authorization: str = Header("")):
    result = _require_role(authorization, ["director"])
    if isinstance(result, JSONResponse):
        return result
    with get_db() as conn:
        row = conn.execute("SELECT * FROM users WHERE id=? AND role='admin'", (admin_id,)).fetchone()
        if not row:
            return _respond_error("NOT_FOUND", "Администратор не найден", 404)
        conn.execute("UPDATE users SET is_active=0 WHERE id=?", (admin_id,))
        conn.commit()
    return _respond_success({"message": "Администратор уволен"})

@app.post("/api/v1/director/admins/{admin_id}/reset-password")
async def director_reset_admin_password(admin_id: str, req: AddAdminReq, authorization: str = Header("")):
    """Сброс пароля администратора (только директор)."""
    result = _require_role(authorization, ["director"])
    if isinstance(result, JSONResponse):
        return result
    if len(req.password) != 4 or not req.password.isdigit():
        return _respond_error("INVALID_PASSWORD", "Пароль должен быть 4 цифры", 400)
    with get_db() as conn:
        row = conn.execute("SELECT id, role FROM users WHERE id=? AND role='admin'", (admin_id,)).fetchone()
        if not row:
            return _respond_error("NOT_FOUND", "Администратор не найден", 404)
        conn.execute("UPDATE users SET password_hash=?, is_active=1 WHERE id=?",
                     (_hash_password(req.password), admin_id))
        conn.commit()
    return _respond_success({"message": "Пароль сброшен"})


# ═══════════════════════════════════════════════════════════════════════════
#  ADMIN ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

# -- Настройки --

@app.get("/api/v1/admin/settings")
async def admin_get_settings(authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    return _respond_success(_load_settings())

@app.post("/api/v1/admin/settings")
async def admin_save_settings(req: SettingsUpdate, authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    data = req.model_dump()
    _save_settings(data)
    return _respond_success({"message": "Настройки сохранены"})

# -- Клиенты --

@app.get("/api/v1/admin/clients")
async def admin_list_clients(
    filter: str = Query(""),
    search: str = Query(""),
    authorization: str = Header("", alias="Authorization")
):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    with get_db() as conn:
        query = "SELECT u.*, COALESCE(SUM(ah.sessions_total), 0) as total_sessions FROM users u LEFT JOIN abonement_history ah ON u.id = ah.user_id WHERE u.role='client'"
        params = []
        if filter == "active":
            query += " AND u.id IN (SELECT user_id FROM abonement_history WHERE status='active')"
        elif filter == "expired":
            query += " AND u.id NOT IN (SELECT user_id FROM abonement_history WHERE status='active')"
        elif filter == "trial":
            query += " AND u.id IN (SELECT user_id FROM abonement_history WHERE status='active' AND abonement_type='Пробное')"
        elif filter == "new":
            query += " AND u.id NOT IN (SELECT DISTINCT user_id FROM bookings)"
        elif filter == "birthday":
            query += " AND u.birthday != ''"
        elif filter == "inactive":
            query += " AND u.id NOT IN (SELECT DISTINCT user_id FROM bookings WHERE date > date('now', '-30 days'))"
        query += " GROUP BY u.id ORDER BY u.created_at DESC"
        rows = conn.execute(query, params).fetchall()
        clients = []
        for r in rows:
            user = dict(r)
            # Get current abonement
            ab = conn.execute(
                "SELECT * FROM abonement_history WHERE user_id=? AND status='active' ORDER BY created_at DESC LIMIT 1",
                (user["id"],),
            ).fetchone()
            clients.append({
                "id": user["id"],
                "name": user["name"],
                "phone": user["phone"],
                "birthday": user.get("birthday", ""),
                "notes": user.get("notes", ""),
                "total_sessions": user["total_sessions"],
                "abonement_type": ab["abonement_type"] if ab else "",
                "abonement_sessions_left": ab["sessions_total"] - ab["sessions_used"] if ab else 0,
                "abonement_sessions_total": ab["sessions_total"] if ab else 0,
                "abonement_status": ab["status"] if ab else "none",
                "created_at": user["created_at"],
            })
    return _respond_success(clients)

@app.post("/api/v1/admin/clients")
async def admin_add_client(req: AddClientReq, authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    phone = req.phone.strip()
    with get_db() as conn:
        existing = conn.execute("SELECT id FROM users WHERE phone=?", (phone,)).fetchone()
        if existing:
            return _respond_error("PHONE_EXISTS", "Клиент с таким номером уже существует", 400)
        user_id = _gen_id()
        # Пароль клиента = последние 2 цифры номера
        pwd_hash = _hash_password(phone[-2:])
        conn.execute(
            "INSERT INTO users (id, phone, name, password_hash, role, birthday, notes) VALUES (?, ?, ?, ?, 'client', ?, ?)",
            (user_id, phone, req.name, pwd_hash, req.birthday, req.notes),
        )
        conn.commit()
    return _respond_success({"id": user_id, "name": req.name, "phone": phone})

@app.get("/api/v1/admin/clients/{client_id}")
async def admin_get_client(client_id: str, authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    with get_db() as conn:
        row = conn.execute("SELECT * FROM users WHERE id=? AND role='client'", (client_id,)).fetchone()
        if not row:
            return _respond_error("NOT_FOUND", "Клиент не найден", 404)
        user = dict(row)
        # Current abonement
        ab = conn.execute(
            "SELECT * FROM abonement_history WHERE user_id=? AND status='active' ORDER BY created_at DESC LIMIT 1",
            (client_id,),
        ).fetchone()
        # History
        history = conn.execute(
            "SELECT * FROM abonement_history WHERE user_id=? ORDER BY created_at DESC LIMIT 20",
            (client_id,),
        ).fetchall()
        # Bookings
        bookings = conn.execute(
            "SELECT * FROM bookings WHERE user_id=? ORDER BY date DESC, time DESC LIMIT 50",
            (client_id,),
        ).fetchall()
    return _respond_success({
        "user": user,
        "abonement": dict(ab) if ab else None,
        "history": [dict(h) for h in history],
        "bookings": [dict(b) for b in bookings],
    })

@app.post("/api/v1/admin/clients/{client_id}/abonement")
async def admin_assign_abonement(client_id: str, req: AssignAbonementReq, authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    with get_db() as conn:
        row = conn.execute("SELECT id FROM users WHERE id=? AND role='client'", (client_id,)).fetchone()
        if not row:
            return _respond_error("NOT_FOUND", "Клиент не найден", 404)
        # Закрываем старый активный абонемент
        conn.execute("UPDATE abonement_history SET status='expired' WHERE user_id=? AND status='active'", (client_id,))
        # Создаём новый
        hist_id = _gen_id()
        start = datetime.now().strftime("%Y-%m-%d")
        end = (datetime.now() + timedelta(days=req.days)).strftime("%Y-%m-%d")
        conn.execute(
            "INSERT INTO abonement_history (id, user_id, abonement_type, sessions_total, sessions_used, start_date, end_date, status) VALUES (?, ?, ?, ?, 0, ?, ?, 'active')",
            (hist_id, client_id, req.abonement_type, req.sessions_total, start, end),
        )
        conn.commit()
    return _respond_success({"message": "Абонемент назначен", "id": hist_id})

@app.post("/api/v1/admin/clients/{client_id}/trial")
async def admin_assign_trial(client_id: str, authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    with get_db() as conn:
        row = conn.execute("SELECT id FROM users WHERE id=?", (client_id,)).fetchone()
        if not row:
            return _respond_error("NOT_FOUND", "Клиент не найден", 404)
        hist_id = _gen_id()
        start = datetime.now().strftime("%Y-%m-%d")
        end = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        conn.execute(
            "INSERT INTO abonement_history (id, user_id, abonement_type, sessions_total, sessions_used, start_date, end_date, status) VALUES (?, ?, 'Пробное', 1, 0, ?, ?, 'active')",
            (hist_id, client_id, start, end),
        )
        conn.commit()
    return _respond_success({"message": "Пробное занятие добавлено"})

@app.post("/api/v1/admin/clients/{client_id}/decrement")
async def admin_decrement_session(client_id: str, authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    with get_db() as conn:
        row = conn.execute("SELECT id FROM users WHERE id=?", (client_id,)).fetchone()
        if not row:
            return _respond_error("NOT_FOUND", "Клиент не найден", 404)
        ab = conn.execute(
            "SELECT * FROM abonement_history WHERE user_id=? AND status='active' ORDER BY created_at DESC LIMIT 1",
            (client_id,),
        ).fetchone()
        if not ab:
            return _respond_error("NO_ABONEMENT", "Нет активного абонемента", 400)
        if ab["sessions_used"] >= ab["sessions_total"]:
            conn.execute("UPDATE abonement_history SET status='expired' WHERE id=?", (ab["id"],))
            conn.commit()
            return _respond_error("NO_SESSIONS", "Занятия закончились", 400)
        conn.execute("UPDATE abonement_history SET sessions_used = sessions_used + 1 WHERE id=?", (ab["id"],))
        conn.commit()
    return _respond_success({"message": "Занятие списано"})

@app.post("/api/v1/admin/clients/{client_id}/reset-password")
async def admin_reset_client_password(client_id: str, authorization: str = Header("")):
    """Сброс пароля клиента на последние 2 цифры номера."""
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    with get_db() as conn:
        row = conn.execute("SELECT phone FROM users WHERE id=? AND role='client'", (client_id,)).fetchone()
        if not row:
            return _respond_error("NOT_FOUND", "Клиент не найден", 404)
        phone = row["phone"]
        pwd_hash = _hash_password(phone[-2:])
        conn.execute("UPDATE users SET password_hash=? WHERE id=?", (pwd_hash, client_id))
        conn.commit()
    return _respond_success({"message": "Пароль сброшен на последние 2 цифры номера"})

# -- Статистика --

@app.get("/api/v1/admin/stats")
async def admin_stats(authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    today = datetime.now().strftime("%Y-%m-%d")
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    with get_db() as conn:
        today_bookings = conn.execute(
            "SELECT COUNT(*) as cnt FROM bookings WHERE date=?", (today,)
        ).fetchone()["cnt"]
        week_bookings = conn.execute(
            "SELECT COUNT(*) as cnt FROM bookings WHERE date>=?", (week_ago,)
        ).fetchone()["cnt"]
        total_bookings = conn.execute("SELECT COUNT(*) as cnt FROM bookings").fetchone()["cnt"]
        total_clients = conn.execute("SELECT COUNT(*) as cnt FROM users WHERE role='client'").fetchone()["cnt"]
        active_abs = conn.execute(
            "SELECT COUNT(DISTINCT user_id) as cnt FROM abonement_history WHERE status='active'"
        ).fetchone()["cnt"]
        today_trials = conn.execute(
            "SELECT COUNT(*) as cnt FROM bookings WHERE date=? AND is_trial=1", (today,)
        ).fetchone()["cnt"]
        today_bookings_list = conn.execute(
            "SELECT b.*, u.name as client_name FROM bookings b LEFT JOIN users u ON b.user_id = u.id WHERE b.date=? ORDER BY b.time",
            (today,),
        ).fetchall()
        equipment_pop = conn.execute(
            "SELECT equip_name as name, COUNT(*) as count FROM bookings GROUP BY equip_name ORDER BY count DESC LIMIT 10"
        ).fetchall()
    return _respond_success({
        "today_bookings": today_bookings,
        "week_bookings": week_bookings,
        "total_bookings": total_bookings,
        "total_clients": total_clients,
        "active_abonements": active_abs,
        "today_trials": today_trials,
        "today_bookings_list": [dict(b) for b in today_bookings_list],
        "equipment_popularity": [dict(e) for e in equipment_pop],
    })

# -- Календарь (админ) --

@app.get("/api/v1/admin/calendar")
async def admin_calendar(date: str = Query(""), authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    with get_db() as conn:
        rows = conn.execute(
            "SELECT b.*, u.name as client_name, u.phone as client_phone FROM bookings b LEFT JOIN users u ON b.user_id = u.id WHERE b.date=? ORDER BY b.time",
            (date,),
        ).fetchall()
    return _respond_success([dict(r) for r in rows])

@app.post("/api/v1/admin/booking")
async def admin_add_booking(req: BookReq, authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    bk_id = _gen_id()
    with get_db() as conn:
        conn.execute(
            "INSERT INTO bookings (id, user_id, date, time, equip_id, equip_name, is_trial, status) VALUES (?, ?, ?, ?, ?, ?, ?, 'confirmed')",
            (bk_id, "", req.date, req.time, req.equip_id, req.equip_name, 1 if req.is_trial else 0),
        )
        conn.commit()
    return _respond_success({"id": bk_id})

@app.post("/api/v1/admin/booking/{booking_id}/cancel")
async def admin_cancel_booking(booking_id: str, authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    with get_db() as conn:
        conn.execute("UPDATE bookings SET status='cancelled' WHERE id=?", (booking_id,))
        conn.commit()
    return _respond_success({"message": "Бронь отменена"})

# -- Учителя (профили) --

@app.get("/api/v1/admin/teachers")
async def admin_list_teachers(authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    with get_db() as conn:
        rows = conn.execute(
            "SELECT u.id, u.name, u.phone, u.is_active, tp.photo_url, tp.description "
            "FROM users u LEFT JOIN teacher_profiles tp ON u.id = tp.user_id "
            "WHERE u.role IN ('admin', 'director')"
        ).fetchall()
    return _respond_success([dict(r) for r in rows])

@app.post("/api/v1/admin/teachers/{teacher_id}/profile")
async def admin_update_teacher_profile(teacher_id: str, req: UpdateTeacherProfileReq, authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    with get_db() as conn:
        row = conn.execute("SELECT id FROM users WHERE id=? AND role IN ('admin','director')", (teacher_id,)).fetchone()
        if not row:
            return _respond_error("NOT_FOUND", "Преподаватель не найден", 404)
        conn.execute(
            "INSERT INTO teacher_profiles (user_id, photo_url, description) VALUES (?, ?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET photo_url=?, description=?",
            (teacher_id, req.photo_url, req.description, req.photo_url, req.description),
        )
        conn.commit()
    return _respond_success({"message": "Профиль обновлён"})

# -- Смены --

@app.get("/api/v1/admin/shifts")
async def admin_get_shifts(date: str = Query(""), authorization: str = Header("")):
    result = _require_role(authorization, ["admin", "director"])
    if isinstance(result, JSONResponse):
        return result
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    with get_db() as conn:
        rows = conn.execute(
            "SELECT s.*, u.name as admin_name FROM shifts s LEFT JOIN users u ON s.admin_id = u.id WHERE s.date=? ORDER BY s.time_start",
            (date,),
        ).fetchall()
    return _respond_success([dict(r) for r in rows])

@app.post("/api/v1/admin/shifts")
async def admin_create_shift(req: ShiftReq, authorization: str = Header("")):
    result = _require_role(authorization, ["director"])
    if isinstance(result, JSONResponse):
        return result
    shift_id = _gen_id()
    with get_db() as conn:
        conn.execute(
            "INSERT INTO shifts (id, admin_id, date, time_start, time_end) VALUES (?, ?, ?, ?, ?)",
            (shift_id, req.admin_id, req.date, req.time_start, req.time_end),
        )
        conn.commit()
    return _respond_success({"id": shift_id})

@app.delete("/api/v1/admin/shifts/{shift_id}")
async def admin_delete_shift(shift_id: str, authorization: str = Header("")):
    result = _require_role(authorization, ["director"])
    if isinstance(result, JSONResponse):
        return result
    with get_db() as conn:
        conn.execute("DELETE FROM shifts WHERE id=?", (shift_id,))
        conn.commit()
    return _respond_success({"message": "Смена удалена"})


# ═══════════════════════════════════════════════════════════════════════════
#  CLIENT ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/v1/client/bookings")
async def client_bookings(authorization: str = Header("")):
    result = _require_role(authorization, ["client"])
    if isinstance(result, JSONResponse):
        return result
    user, _ = result
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM bookings WHERE user_id=? ORDER BY date DESC, time DESC LIMIT 50",
            (user["id"],),
        ).fetchall()
    return _respond_success([dict(r) for r in rows])

@app.post("/api/v1/client/book")
async def client_book(req: BookReq, authorization: str = Header("")):
    result = _require_role(authorization, ["client"])
    if isinstance(result, JSONResponse):
        return result
    user, _ = result
    # Проверяем настройки отмены
    settings = _load_settings()
    # Проверяем, есть ли свободное место (не более 1 брони на слот)
    with get_db() as conn:
        existing = conn.execute(
            "SELECT COUNT(*) as cnt FROM bookings WHERE date=? AND time=? AND equip_id=? AND status='confirmed'",
            (req.date, req.time, req.equip_id),
        ).fetchone()["cnt"]
        if existing > 0:
            return _respond_error("SLOT_BUSY", "Это время уже занято", 409)

        # Проверяем абонемент клиента
        ab = conn.execute(
            "SELECT * FROM abonement_history WHERE user_id=? AND status='active' ORDER BY created_at DESC LIMIT 1",
            (user["id"],),
        ).fetchone()

        is_trial = 0
        if ab and ab["abonement_type"] == "Пробное":
            is_trial = 1

        bk_id = _gen_id()
        conn.execute(
            "INSERT INTO bookings (id, user_id, date, time, equip_id, equip_name, status, is_trial) VALUES (?, ?, ?, ?, ?, ?, 'confirmed', ?)",
            (bk_id, user["id"], req.date, req.time, req.equip_id, req.equip_name, is_trial),
        )

        # Списываем занятие
        if ab and ab["sessions_used"] < ab["sessions_total"] and ab["abonement_type"] != "Пробное":
            conn.execute("UPDATE abonement_history SET sessions_used = sessions_used + 1 WHERE id=?", (ab["id"],))
            # Если занятия кончились — закрываем абонемент
            updated = conn.execute("SELECT * FROM abonement_history WHERE id=?", (ab["id"],)).fetchone()
            if updated["sessions_used"] >= updated["sessions_total"]:
                conn.execute("UPDATE abonement_history SET status='expired' WHERE id=?", (ab["id"],))

        conn.commit()

    return _respond_success({
        "id": bk_id,
        "message": "Запись подтверждена",
        "is_trial": bool(is_trial),
    })

@app.post("/api/v1/client/cancel/{booking_id}")
async def client_cancel_booking(booking_id: str, authorization: str = Header("")):
    result = _require_role(authorization, ["client"])
    if isinstance(result, JSONResponse):
        return result
    user, _ = result
    with get_db() as conn:
        bk = conn.execute("SELECT * FROM bookings WHERE id=? AND user_id=?", (booking_id, user["id"])).fetchone()
        if not bk:
            return _respond_error("NOT_FOUND", "Бронь не найдена", 404)
        if bk["status"] != "confirmed":
            return _respond_error("ALREADY_CANCELLED", "Бронь уже отменена", 400)

        settings = _load_settings()
        cancel_hours = settings.get("cancelHours", 24)
        bk_datetime = datetime.strptime(bk["date"] + " " + bk["time"], "%Y-%m-%d %H:%M")
        hours_until = (bk_datetime - datetime.now()).total_seconds() / 3600
        if hours_until < cancel_hours:
            return _respond_error("TOO_LATE", f"Отмена возможна за {cancel_hours} ч. Позвоните администратору", 400)

        conn.execute("UPDATE bookings SET status='cancelled' WHERE id=?", (booking_id,))

        # Возвращаем занятие в абонемент
        ab = conn.execute(
            "SELECT * FROM abonement_history WHERE user_id=? AND status='active' ORDER BY created_at DESC LIMIT 1",
            (user["id"],),
        ).fetchone()
        if ab and ab["sessions_used"] > 0:
            conn.execute("UPDATE abonement_history SET sessions_used = sessions_used - 1 WHERE id=?", (ab["id"],))
            conn.execute("UPDATE abonement_history SET status='active' WHERE id=? AND status='expired'", (ab["id"],))

        conn.commit()
    return _respond_success({"message": "Бронь отменена"})

@app.get("/api/v1/client/abonement")
async def client_abonement(authorization: str = Header("")):
    result = _require_role(authorization, ["client"])
    if isinstance(result, JSONResponse):
        return result
    user, _ = result
    with get_db() as conn:
        ab = conn.execute(
            "SELECT * FROM abonement_history WHERE user_id=? AND status='active' ORDER BY created_at DESC LIMIT 1",
            (user["id"],),
        ).fetchone()
        history = conn.execute(
            "SELECT * FROM abonement_history WHERE user_id=? ORDER BY created_at DESC LIMIT 20",
            (user["id"],),
        ).fetchall()
    return _respond_success({
        "current": dict(ab) if ab else None,
        "history": [dict(h) for h in history],
    })

@app.get("/api/v1/client/teachers")
async def client_teachers():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT u.id, u.name, u.phone, tp.photo_url, tp.description "
            "FROM users u LEFT JOIN teacher_profiles tp ON u.id = tp.user_id "
            "WHERE u.role IN ('admin', 'director') AND u.is_active=1"
        ).fetchall()
    return _respond_success([dict(r) for r in rows])

@app.get("/api/v1/client/settings")
async def client_settings():
    s = _load_settings()
    return _respond_success({
        "clubPhone": s.get("clubPhone", ""),
        "clubAddress": s.get("clubAddress", ""),
        "workStart": s.get("workStart", "09:00"),
        "workEnd": s.get("workEnd", "21:00"),
        "slotDuration": s.get("slotDuration", 60),
        "maxDays": s.get("maxDays", 14),
        "cancelHours": s.get("cancelHours", 24),
        "closedDays": s.get("closedDays", []),
        "equipment": s.get("equipment", []),
        "passes": s.get("passes", []),
    })


# ═══════════════════════════════════════════════════════════════════════════
#  PUBLIC ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/v1/settings")
async def public_settings():
    s = _load_settings()
    return _respond_success({
        "workStart": s.get("workStart", "09:00"),
        "workEnd": s.get("workEnd", "21:00"),
        "clubPhone": s.get("clubPhone", ""),
        "clubAddress": s.get("clubAddress", ""),
        "closedDays": s.get("closedDays", []),
        "equipment": s.get("equipment", []),
        "passes": s.get("passes", []),
    })

@app.get("/api/v1/calendar")
async def public_calendar(date: str = Query("")):
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    settings = _load_settings()
    closed_days = settings.get("closedDays", [])
    if date in closed_days:
        return _respond_success({"date": date, "bookings": [], "closed": True})
    with get_db() as conn:
        rows = conn.execute(
            "SELECT b.*, u.name as client_name FROM bookings b LEFT JOIN users u ON b.user_id = u.id WHERE b.date=? AND b.status='confirmed' ORDER BY b.time",
            (date,),
        ).fetchall()
    return _respond_success({
        "date": date,
        "bookings": [dict(r) for r in rows],
        "closed": False,
    })


# ═══════════════════════════════════════════════════════════════════════════
#  HEALTH
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/v1/health")
async def health():
    try:
        with get_db():
            db_status = "connected"
    except Exception:
        db_status = "disconnected"
    return _respond_success({"status": "ok", "database": db_status})


# ═══════════════════════════════════════════════════════════════════════════
#  STATIC FILES (catch-all — after all API routes)
# ═══════════════════════════════════════════════════════════════════════════

from fastapi.responses import FileResponse

@app.get("/")
async def serve_root():
    file_path = STATIC_DIR / "index.html"
    if file_path.exists():
        return FileResponse(str(file_path))
    return _respond_error("NOT_FOUND", "Not found", 404)

@app.api_route("/{path:path}", methods=["GET"])
async def serve_static(path: str):
    """Serve static frontend files. API routes defined above take priority."""
    if path.startswith("api/"):
        return _respond_error("NOT_FOUND", "Not found", 404)
    file_path = STATIC_DIR / path
    if not file_path.exists():
        file_path = STATIC_DIR / "index.html"
    if file_path.exists() and file_path.is_file():
        return FileResponse(str(file_path))
    return _respond_error("NOT_FOUND", "Not found", 404)


# ═══════════════════════════════════════════════════════════════════════════
#  ЗАПУСК
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8110))
    uvicorn.run(app, host="0.0.0.0", port=port)
