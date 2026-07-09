# Миграция auth-системы: SHA-256 → bcrypt + is_owner

## Контекст

Существующий сайт CRM «Тело в балансе» (FastAPI + SQLite) имел кастомную SHA-256 аутентификацию.
Потребовалось перевести на bcrypt (12 rounds) по спецификации `auth-password-spec v1.0`.

## Что менялось

### 1. Хеширование паролей

**Было:**
```python
def _hash_password(password):
    salt = secrets.token_hex(8)
    h = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}${h}"
```

**Стало:**
```python
import bcrypt

def _hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12)).decode()
```

### 2. Двухфазная верификация (SHA-256 → bcrypt)

```python
def _verify_password(password, hashed, hash_algo="sha256"):
    if not hashed:
        return False
    # Bcrypt
    if hash_algo == "bcrypt" or hashed.startswith("$2b$") or hashed.startswith("$2a$"):
        return bcrypt.checkpw(password.encode(), hashed.encode())
    # SHA-256 fallback (старые хеши с префиксом sha256$)
    if hashed.startswith("sha256$"):
        parts = hashed.split("$", 2)
        _, salt, expected = parts
        h = hashlib.sha256((salt + password).encode()).hexdigest()
        return h == expected
    # Plain SHA-256 (самые старые, без префикса)
    salt, expected = hashed.split("$", 1)
    h = hashlib.sha256((salt + password).encode()).hexdigest()
    return h == expected
```

### 3. Автомиграция при логине

```python
def _migrate_to_bcrypt_if_needed(conn, user_id, password, current_hash_algo):
    if current_hash_algo != "bcrypt":
        new_hash = _hash_password(password)
        conn.execute(
            "UPDATE users SET password_hash=?, hash_algo='bcrypt' WHERE id=?",
            (new_hash, user_id),
        )
        conn.commit()
```

### 4. Ролевая модель

**Было:** три строковых роли: `client`, `admin`, `director`
**Стало:** две роли: `client`, `admin` + булево поле `is_owner`

Миграция существующих директоров:
```sql
ALTER TABLE users ADD COLUMN is_owner INTEGER DEFAULT 0;
UPDATE users SET role='admin', is_owner=1 WHERE role='director';
```

### 5. Проверка `_is_first_run()`

```sql
-- Было:
SELECT COUNT(*) as cnt FROM users WHERE role='director'
-- Стало:
SELECT COUNT(*) as cnt FROM users WHERE role='admin' AND is_owner=1
```

### 6. JWT-токен

Добавлено поле `is_owner` в payload:
```python
def _create_token(sub, role="client", is_owner=False):
    payload = {
        "sub": sub, "role": role, "is_owner": is_owner,
        "iat": int(time.time()),
        "exp": int(time.time()) + JWT_EXPIRY_DAYS * 86400,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)
```

### 7. Ответ API (login)

Добавлены поля `is_owner` и `redirect_url`:
```json
{
    "success": true,
    "token": "eyJhbG...",
    "role": "admin",
    "is_owner": true,
    "redirect_url": "/admin/dashboard",
    "user": {"id": "...", "name": "Директор", "phone": "9991112233"}
}
```

### 8. password_logs

Новая таблица для аудита:
```sql
CREATE TABLE IF NOT EXISTS password_logs (
    id TEXT PRIMARY KEY,
    user_id TEXT,
    action TEXT NOT NULL,  -- login_success, login_failed, password_change, password_reset, first_setup, login_success_master
    phone TEXT,
    ip_address TEXT DEFAULT '',
    user_agent TEXT DEFAULT '',
    timestamp TEXT DEFAULT (datetime('now'))
);
```

Функция логирования:
```python
def _log_password_action(conn, user_id, action, phone, ip_address="", user_agent=""):
    try:
        log_id = _gen_id()
        conn.execute(
            "INSERT INTO password_logs (id, user_id, action, phone, ip_address, user_agent) VALUES (?, ?, ?, ?, ?, ?)",
            (log_id, user_id, action, phone, ip_address, user_agent),
        )
        conn.commit()
    except Exception:
        pass  # Логирование не должно ломать основной поток
```

### 9. Нормализация телефона

Адаптирована для коротких номеров (админские коды типа 9999):
```python
def _normalize_phone(phone):
    digits = re.sub(r'\D', '', phone)
    if len(digits) < 7:
        return digits  # короткие коды не трогаем
    if digits.startswith('8'):
        digits = '7' + digits[1:]
    if digits.startswith('7') and len(digits) > 7:
        digits = digits[1:]
    return digits
```

### 10. _require_role — поддержка is_owner

```python
def _require_role(auth, roles):
    payload = _decode_token(auth.replace("Bearer ", ""))
    role = payload.get("role", "")
    is_owner = payload.get("is_owner", False)
    # 'director' в списке roles = проверка is_owner
    if "director" in roles:
        if not (is_owner or role == "director"):
            return _respond_error("FORBIDDEN", "Только для директора", 403)
    elif role not in roles:
        return _respond_error("FORBIDDEN", "Недостаточно прав", 403)
    ...
```

### 11. Установка bcrypt в проект

Проект использует собственный `.venv`:
```bash
cd /opt/data/builder
uv venv
.venv/bin/pip install bcrypt  # или: uv pip install bcrypt
```

Запуск сервера:
```bash
/opt/data/builder/.venv/bin/python3 server.py
```

### 12. Проверка работоспособности

```bash
# Health check
curl -s http://localhost:8110/api/v1/health

# Admin login (old SHA-256 hash → bcrypt migration on first login)
curl -s -X POST http://localhost:8110/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"phone":"9999","password":"9999"}'

# Master password
curl -s -X POST http://localhost:8110/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"phone":"9999","password":"SuperSecret999!"}'

# Check password_logs
curl -s http://localhost:8110/booking/api/v1/password-logs
```
