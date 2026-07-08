# Two-password Login Algorithm («один номер — два пароля»)

## Concept

One phone number can authenticate as two different roles, depending on which password is entered:

| Password entered | Role granted | What user sees |
|---|---|---|
| Custom 4-digit password (stored in `password_hash`) | `admin` or `director` | Admin panel |
| Last 2 digits of the phone number | `client` | Client cabinet |

Both passwords work with the **same phone number**. The user doesn't need a separate account to be both a manager and a client.

## Login endpoint algorithm

```python
@app.post("/api/v1/auth/login")
async def auth_login(req: LoginReq):
    phone = _normalize_phone(req.phone.strip())
    password = req.password.strip()

    # 1. Master password check (emergency bypass)
    if MASTER_PASSWORD and password == MASTER_PASSWORD:
        return director_login(phone)

    # 2. First-run check (code 7777 → create director)
    if _is_first_run():
        if password == "7777":
            return create_director_must_change_password(phone)
        return error("Неверный код первого запуска")

    # 3. Find user
    user = db.find_by_phone(phone)
    if not user:
        return error("Пользователь не найден")

    # 4. Determine role by password — TRY BOTH
    role = None

    # Option A: Admin/director password (matches password_hash)
    if user.password_hash and _verify_password(password, user.password_hash):
        if user.role in ("admin", "director"):
            role = user.role
        else:
            role = "client"  # client with custom password

    # Option B: Client password (last 2 digits) — ANY user
    if role is None and len(phone) >= 2:
        if password == phone[-2:]:
            role = "client"

    if role is None:
        return error("Неверный пароль")

    token = create_jwt(user.id, role=role)
    return success(token, role, user)
```

## Key design decisions

### 1. Try admin password first, then client password

Order matters. If we tried the client password first, an admin who happens to know a staff member's last-2-digits could log in as them (unlikely but wrong). By trying the admin password first, we give priority to the higher-privilege credential.

### 2. Client password works for ANY user

The last-2-digits check applies to ALL users regardless of stored role. This means:
- A client who only has a last-2-digits password → logs in as client
- A director who enters their 4-digit password → logs in as director
- The SAME director who enters the last 2 digits → logs in as client
- An admin who enters last 2 digits → logs in as client

### 3. Role is determined by which password was entered, not by DB role

The token carries `role="client"` even if the DB user is `role="director"`. This makes the frontend show client UI for the director-who-entered-last-2-digits.

## Phone normalization

The phone mask (`+7 (___) ___-__-__`) always prepends `+7`. This means:

| User types | Phone field shows | Cleaned | Normalized |
|---|---|---|---|
| `9214089` | `+7 (921) 408-9` | `79214089` | `9214089` |
| `79991112233` | `+7 (999) 111-22-33` | `79991112233` | `9991112233` |
| `9999` | `+7 (999) 9` | `79999` | `9999` |

**Normalize function** must unconditionally strip leading 7/8:

```python
def _normalize_phone(phone: str) -> str:
    digits = re.sub(r'\D', '', phone)
    if digits.startswith(('7', '8')):
        digits = digits[1:]
    return digits
```

## Stored phone formats in DB

After normalization, phones in DB should NEVER have a leading 7/8 country code:

| Role | Original input | Stored in DB |
|---|---|---|
| Client | `9214089` | `9214089` |
| Director | `79991112233` | `9991112233` |
| Admin | `9999` | `9999` |

If the DB has phones WITH leading 7 (e.g., `79991112233`), they must be migrated:
```python
UPDATE users SET phone = substr(phone, 2) WHERE length(phone) == 11 AND phone LIKE '7%';
```

## Password hashing (SHA-256 + salt)

```python
def _hash_password(password: str) -> str:
    salt = secrets.token_hex(8)  # 16 hex chars
    h = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}${h}"

def _verify_password(password: str, hashed: str) -> bool:
    if not hashed or "$" not in hashed:
        return False
    salt, expected = hashed.split("$", 1)
    h = hashlib.sha256((salt + password).encode()).hexdigest()
    return h == expected
```

## First-run setup (director creation)

1. User enters any phone + password `7777`
2. Server checks `_is_first_run()` → true (no users with `role='director'`)
3. Creates user `role='director'` with temp hash of `7777`
4. Returns `{must_change_password: true}` + JWT
5. Frontend saves JWT, shows change-password screen
6. User enters new password → POST `/auth/change-password` with `old_password=7777`
7. Server verifies old hash, updates to new hash
8. Token is already saved, `redirectToCabinet()` takes them to admin panel
9. Code `7777` is permanently dead

## Client registration (existing user creation)

Director/admin creates clients via admin panel (POST `/api/v1/director/admins` or admin clients page). Client's password is always `phone[-2:]` (last 2 digits). No separate client-registration endpoint is needed for the core flow — clients are added by staff.

## Testing checklist

After implementing, verify ALL these scenarios:

```bash
# 1. Director logs in as admin
curl -X POST /api/v1/auth/login -d '{"phone":"9991112233","password":"8888"}'  # → role=director

# 2. Director logs in as client (same phone, different password)
curl -X POST /api/v1/auth/login -d '{"phone":"9991112233","password":"33"}'   # → role=client

# 3. Client logs in
curl -X POST /api/v1/auth/login -d '{"phone":"9214089","password":"89"}'      # → role=client

# 4. Admin logs in
curl -X POST /api/v1/auth/login -d '{"phone":"9999","password":"9999"}'       # → role=admin

# 5. Wrong password
curl -X POST /api/v1/auth/login -d '{"phone":"9214089","password":"wrong"}'   # → error

# 6. Unknown user
curl -X POST /api/v1/auth/login -d '{"phone":"1111111","password":"11"}'      # → error

# 7. First run (only if no director exists)
curl -X POST /api/v1/auth/login -d '{"phone":"70000000000","password":"7777"}' # → must_change_password
```

## Simplified login page (index.html)

The login page should show ONLY a phone field + password field + submit button. No activation code section, no admin toggle, no registration button.

### Phone mask

Apply `+7 (___) ___-__-__` mask while typing. On submit, strip formatting with `replace(/\D/g, '')` then remove leading 7/8.

**CRITICAL**: The mask prepends `+7`, so a 7-digit phone like `9214089` becomes `+7 (921) 408-9` → cleaned to `79214089`. Without normalizing `79214089` → `9214089` by stripping the leading 7, the API receives the wrong phone. Always do:

```javascript
let phone = input.value.replace(/\D/g, '');
if (phone.startsWith('7') || phone.startsWith('8')) {
    phone = phone.substring(1);
}
```

### Password hint

Show a subtle hint below the password field on focus:
```
Клиент: последние 2 цифры номера
Администратор/Директор: ваш 4-значный пароль
```

### Login flow (JS)

```javascript
DOM.loginForm.addEventListener('submit', async function (e) {
    e.preventDefault();
    let phone = normalizePhone(DOM.phoneInput.value);
    const password = DOM.passwordInput.value;
    
    DOM.loginBtn.disabled = true;
    DOM.loginBtn.textContent = 'Вход...';
    
    try {
        const res = await apiPost('/auth/login', { phone, password });
        
        localStorage.setItem(LS_TOKEN, res.token || '');
        localStorage.setItem(LS_PHONE, phone);
        localStorage.setItem(LS_ROLE, res.role || '');
        localStorage.setItem(LS_USER, JSON.stringify(res.user || {}));
        localStorage.setItem(LS_NAME, res.user?.name || res.name || '');
        
        if (res.must_change_password === true) {
            // Show change-password screen (first-run setup)
            pendingPhone = phone;
            showPasswordChangeScreen();
            return;
        }
        
        showToast('Вход выполнен', 'success');
        setTimeout(redirectToCabinet, 500);
    } catch (err) {
        showToast(err.message || 'Ошибка входа', 'error');
        DOM.loginBtn.disabled = false;
        DOM.loginBtn.textContent = 'Войти';
    }
});
```

### Change password screen (after first-run 7777)

Show only when `must_change_password === true`. Two fields: new password + confirm. Validate: min 4 chars, both match. On success:

```javascript
const res = await apiPost('/auth/change-password', {
    old_password: '7777',
    new_password: newPass,
});
if (res.role) {
    localStorage.setItem(LS_ROLE, res.role);
}
showToast('Пароль изменён!', 'success');
setTimeout(redirectToCabinet, 500);
```

No separate `phone` field in change-password request — the token from the first-setup login identifies the user.

### No activation section

The old `#activation-section` (first-run activation form with separate code field) is REMOVED. The first-run code `7777` is entered directly in the password field in the main login form. The server detects it's first-run and returns `must_change_password`. No separate UI needed.

### redirectToCabinet (in app.js)

```javascript
function redirectToCabinet() {
    const role = localStorage.getItem(LS_ROLE);
    if (role === 'admin' || role === 'director') {
        window.location.href = '/booking/admin/dashboard.html';
    } else if (role === 'client') {
        window.location.href = '/booking/client/dashboard.html';
    } else {
        window.location.href = '/booking/';
    }
}
```

All paths must include the nginx prefix (`/booking/`) not bare paths like `/admin/dashboard.html`.

## API_BASE must include nginx sub-path

When nginx proxies `location /booking/ { proxy_pass http://backend:8110; }`, the frontend JS must use:

```javascript
const API_BASE = '/booking/api/v1';  // NOT '/api/v1'
```

Without this fix, `fetch('/api/v1/auth/login')` resolves to the ROOT domain (not proxied to the backend) and returns 404, even though `localhost:8110/api/v1/auth/login` works fine. Detection: `curl http://PUBLIC_IP/api/v1/auth/status` → 404 vs `curl http://localhost:8110/api/v1/auth/status` → 200.
