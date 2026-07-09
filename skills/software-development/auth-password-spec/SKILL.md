---
title: Техническая спецификация — Управление паролями и аутентификация
name: auth-password-spec
description: >-
  Полная спецификация системы аутентификации с четырьмя типами паролей:
  клиентский (2 цифры), административный (4 цифры), директорский (4+ цифр),
  мастер-пароль (.env). Bcrypt, JWT, приоритетная проверка, аудит.
version: 1.1
tags: [auth, passwords, authentication, security, jwt, bcrypt, specification]
---

# Техническая спецификация: Управление паролями и аутентификация

**Версия:** 1.0  
**Статус:** К реализации

---

## 1. Общие принципы

### 1.1. Хранение паролей

- Все пароли (кроме мастер-пароля) хранятся в базе данных ТОЛЬКО в хешированном виде.
- Алгоритм хеширования: **bcrypt** (солью 12 раундов).
- Мастер-пароль НЕ ХРАНИТСЯ в базе данных. Он хранится в переменной окружения на сервере.

### 1.2. Поля в таблице users

| Поле | Тип | Описание |
|------|-----|----------|
| id | INTEGER | Первичный ключ |
| phone | VARCHAR(15) | Уникальный номер телефона (логин) |
| password_hash | VARCHAR(255) | Хеш пароля (bcrypt) |
| role | ENUM | `client`, `admin` |
| is_owner | BOOLEAN | TRUE только для директора (не более 1 записи) |
| created_at | TIMESTAMP | Дата создания |
| is_active | BOOLEAN | FALSE если администратор уволен |

---

## 2. Виды паролей и их логика

### 2.1. Пароль клиента (Client Password)

**Характеристики:**
- Формат: ровно 2 цифры (от 00 до 99)
- Значение: последние 2 цифры номера телефона
- Способ установки: автоматический при создании клиента
- Смена: ТОЛЬКО администратором (в карточке клиента). Клиент НЕ может менять самостоятельно

**Алгоритм создания:**
```
Функция generateClientPassword(phone):
    digits = phone.replace(/\D/g, '')
    password = digits.slice(-2)
    return password
```

**Пример:** Телефон +7 (999) 333-44-55 → цифры 79993334455 → пароль 55

### 2.2. Пароль администратора (Admin Password)

**Характеристики:**
- Формат: ровно 4 цифры (от 0000 до 9999)
- Значение: уникальный пароль, назначаемый директором
- Установка: вручную директором при создании администратора
- Смена: администратор может сменить самостоятельно (через профиль) или директор может сбросить (через технастройки)

**Алгоритм установки:**
```
Функция createAdmin(phone, temporaryPassword):
    validatePhone(phone)
    validatePassword(temporaryPassword, length=4, digitsOnly=true)
    hash = bcrypt.hash(temporaryPassword, saltRounds=12)
    INSERT INTO users (phone, password_hash, role='admin', is_owner=false)
```

**Алгоритм смены пароля администратором:**
```
Функция changeAdminPassword(userId, oldPassword, newPassword):
    user = findUserById(userId)
    if !bcrypt.compare(oldPassword, user.password_hash):
        return ERROR("Неверный текущий пароль")
    validatePassword(newPassword, length=4, digitsOnly=true)
    newHash = bcrypt.hash(newPassword)
    UPDATE users SET password_hash = newHash WHERE id = userId
    return SUCCESS
```

**Алгоритм сброса пароля директором:**
```
Функция resetAdminPassword(adminId, newPassword):
    user = findUserById(adminId)
    if user.is_owner == true:
        return ERROR("Нельзя сбросить пароль директора через эту функцию")
    validatePassword(newPassword, length=4, digitsOnly=true)
    newHash = bcrypt.hash(newPassword)
    UPDATE users SET password_hash = newHash WHERE id = adminId
    return SUCCESS
```

### 2.3. Пароль директора (Owner Password)

**Характеристики:**
- Формат: ровно 4 цифры (от 0000 до 9999) или более сложный
- Значение: уникальный пароль, заданный при первом запуске
- Установка: при первом входе после активации
- Смена: директор может сменить самостоятельно (через профиль). Невозможно сбросить через интерфейс (только мастер-паролем)

**Алгоритм создания при первом запуске:**
```
Функция activateFirstOwner(phone, activationCode, newPassword):
    if activationCode != SYSTEM_ACTIVATION_CODE:
        return ERROR("Неверный код активации")
    if existsUserWithRole('admin', is_owner=true):
        return ERROR("Директор уже существует")
    validatePassword(newPassword, length=4, digitsOnly=true)
    hash = bcrypt.hash(newPassword)
    INSERT INTO users (phone, password_hash, role='admin', is_owner=true)
    SYSTEM_ACTIVATION_CODE = null   // Уничтожаем код
    return SUCCESS
```

**Алгоритм смены пароля директором:**
```
Функция changeOwnerPassword(userId, oldPassword, newPassword):
    user = findUserById(userId)
    if !bcrypt.compare(oldPassword, user.password_hash):
        return ERROR("Неверный текущий пароль")
    validatePassword(newPassword, length=4, digitsOnly=true)
    newHash = bcrypt.hash(newPassword)
    UPDATE users SET password_hash = newHash WHERE id = userId
    return SUCCESS
```

### 2.4. Единоразовый код активации (Activation Code)

**Характеристики:**
- Формат: 4 цифры (по умолчанию 7777)
- Назначение: только для первого запуска. Создаёт первого директора
- Хранение: хардкод в логике (не в БД)
- Жизненный цикл: активен до первого использования, после уничтожается навсегда

**Алгоритм проверки:**
```
Функция login(phone, password):
    // 1. Проверка мастер-пароля (см. раздел 2.5)
    if password == MASTER_PASSWORD:
        return loginAsMaster()

    // 2. Проверка активационного кода
    if SYSTEM_ACTIVATION_CODE != null && password == SYSTEM_ACTIVATION_CODE:
        if existsUserWithRole('admin', is_owner=true):
            SYSTEM_ACTIVATION_CODE = null
            return ERROR("Код активации уже использован")
        else:
            return redirectToSetupFirstOwner(phone)

    // 3. Обычный вход
    return standardLogin(phone, password)
```

### 2.5. Мастер-пароль (Master Password)

**Характеристики:**
- Формат: произвольная строка (минимум 8 символов, буквы+цифры)
- Назначение: экстренный доступ ко всей системе («developer space»)
- Хранение: только в переменной окружения (MASTER_PASSWORD в .env)
- Жизненный цикл: постоянно активен (не уничтожается). Меняется ТОЛЬКО вручную через .env
- Игнорирование номера: при вводе мастер-пароля номер телефона не проверяется (любой, можно ничего)
- Права: при входе пользователь получает role=admin + is_owner=true (директор)
- Пример: `adminpas5` — достаточно простой, т.к. это экстренный доступ, а не основной пароль

**⚠️ Питфолл — не усложнять мастер-пароль:**
Пользователь явно выбрал простой мастер-пароль (`adminpas5`). Не навязывать требования 12+ символов со спецсимволами — это экстренный доступ, который вводится руками. Длина 8+ символов + буквы + цифры достаточно.

**Алгоритм проверки:**
```
Функция login(phone, password):
    // 1. Мастер-пароль (ПРИОРИТЕТ 1)
    if password == env.get('MASTER_PASSWORD'):
        return loginAsMaster()

    // 2. Код активации (ПРИОРИТЕТ 2)
    if SYSTEM_ACTIVATION_CODE != null && password == SYSTEM_ACTIVATION_CODE:
        // ...

    // 3. Обычный вход (ПРИОРИТЕТ 3)
    return standardLogin(phone, password)
```

**Функция входа под мастер-паролем:**
```
Функция loginAsMaster():
    owner = findUserByRole('admin', is_owner=true)
    if owner == null:
        return ERROR("Директор не найден в системе. Используйте активацию.")
    token = generateJWT(owner.id, role='admin', is_owner=true, fromMaster=true)
    // Мастер-пароль теперь НЕ требует существующего директора в БД.
    // Если пользователь с номером не найден — генерируется dev-токен без записи в БД.
```

**Смена мастер-пароля:**
```
1. Открыть файл /etc/app/.env
2. Найти строку MASTER_PASSWORD=старое_значение
3. Заменить на MASTER_PASSWORD=новое_значение
4. Сохранить файл
5. Перезапустить сервер (или перезагрузить переменные окружения)
```

---

## 3. Логика аутентификации (Полный алгоритм)

### 3.1. Эндпоинт /api/login (Метод POST)

**Вход:**
```json
{
    "phone": "string",
    "password": "string"
}
```

**Выход (успех):**
```json
{
    "success": true,
    "token": "jwt_token",
    "role": "client|admin",
    "is_owner": true/false,
    "redirect_url": "/client/dashboard" | "/admin/dashboard"
}
```

**Полный алгоритм:**
```
function login(phone, password):
    // Шаг 1: Мастер-пароль
    if password == env.MASTER_PASSWORD:
        owner = findUserByRole('admin', is_owner=true)
        if owner == null:
            return error("Директор не найден. Используйте активацию.")
        token = generateJWT(owner.id, 'admin', true, fromMaster=true)
        return success(token, 'admin', true)

    // Шаг 2: Код активации
    if SYSTEM_ACTIVATION_CODE != null && password == SYSTEM_ACTIVATION_CODE:
        if existsUserByRole('admin', is_owner=true):
            SYSTEM_ACTIVATION_CODE = null
            return error("Код активации уже использован")
        else:
            return redirect("/setup-owner?phone=" + phone)

    // Шаг 3: Обычный вход
    normalizedPhone = normalizePhone(phone)
    user = findUserByPhone(normalizedPhone)
    if user == null:
        return error("Пользователь не найден. Обратитесь к администратору.")
    if user.is_active == false:
        return error("Учётная запись заблокирована.")
    if !bcrypt.compare(password, user.password_hash):
        logFailedAttempt(phone, ip)
        return error("Неверный пароль.")
    token = generateJWT(user.id, user.role, user.is_owner, fromMaster=false)
    redirect_url = user.role == 'client' ? '/client/dashboard' : '/admin/dashboard'
    return success(token, user.role, user.is_owner, redirect_url)
```

### 3.2. Нормализация номера телефона
```
function normalizePhone(phone):
    digits = phone.replace(/\D/g, '')
    // Короткие номера (админские коды 4-7 цифр) — не трогаем
    if digits.length < 7:
        return digits
    // Нормальные номера: убираем 8→7, убираем ведущую 7
    if digits.startsWith('8'):
        digits = '7' + digits[1:]
    if digits.startsWith('7') && digits.length > 7:
        digits = digits[1:]
    return digits
```

### 3.3. Логика входа: дуальность паролей

Один и тот же номер телефона может входить в две разные роли — это **ключевая особенность** системы:

| Вводит пароль | Роль | Условие |
|---|---|---|
| Последние 2 цифры номера | Клиент | Пользователь существует в БД |
| 4-значный пароль (хеш) | Администратор | Совпадает с bcrypt-хешем в БД |

**Алгоритм проверки (псевдокод):**
```
function standardLogin(phone, password):
    user = findUserByPhone(phone)
    if !user:
        return ERROR("Вы новый пользователь. Обратитесь к администратору.")

    // Вариант А: проверяем сохранённый хеш (4-значный пароль админа/директора)
    role = null
    if bcrypt.compare(password, user.password_hash):
        role = user.role

    // Вариант Б: последние 2 цифры номера (клиентский вход для ЛЮБОГО пользователя)
    if role == null && phone.length >= 2:
        lastTwo = phone.slice(-2)
        if password == lastTwo:
            role = "client"

    if role == null:
        return ERROR("Неверный пароль")

    return loginAs(role)
```

**Важно:** последние 2 цифры проверяются **только** если не сработала проверка по хешу. Это позволяет одному человеку с одним номером иметь два входа — клиентский и административный.

### 3.4. Безопасность UI

- На странице входа **НЕТ** подсказок про формат пароля (не писать «последние 2 цифры» или «4-значный пароль»)
- Футер «Забыли пароль?» скрыт — это внутренняя информация
- Все поля пароля имеют кнопку 👁 показать/скрыть пароль (password visibility toggle)

### 3.5. Password visibility toggle (глазок)

На всех полях пароля (логин, смена пароля, подтверждение) добавить кнопку-глаз:

```html
<div style="position:relative;">
  <input type="password" id="password" style="padding-right:44px;">
  <button type="button" onclick="togglePwdVisibility('password', this)"
    style="position:absolute;right:12px;top:50%;transform:translateY(-50%);
    background:none;border:none;cursor:pointer;color:#9CA3AF;font-size:18px;" tabindex="-1">
    👁
  </button>
</div>
```

**⚠️ Функция togglePwdVisibility должна быть глобальной (на window).**\nЕсли поместить её внутрь IIFE `(function() { ... })()`, она будет недоступна из `onclick`-атрибутов HTML. Решение: определить функцию ДО IIFE:

```javascript
// Глобальная функция — работает из onclick
function togglePwdVisibility(inputId, btn) {
    const input = document.getElementById(inputId);
    if (!input) return;
    if (input.type === 'password') {
        input.type = 'text';
        btn.textContent = '🙈';
    } else {
        input.type = 'password';
        btn.textContent = '👁';
    }
}
```

---

## 4. Валидация паролей

### 4.1. Клиентский пароль (2 цифры)
```
function validateClientPassword(phone, password):
    expected = phone.replace(/\D/g, '').slice(-2)
    return password === expected
```

### 4.2. Пароль администратора (4 цифры)
```
function validateAdminPassword(password):
    if password.length != 4: return false
    if !password.isDigit(): return false
    return true
```

### 4.3. Мастер-пароль (сложность)
```\nfunction validateMasterPassword(password):\n    if password.length < 8: return false\n    if !/[a-zA-Z]/.test(password): return false\n    if !/[0-9]/.test(password): return false\n    return true\n```

---

## 5. Хранение в БД

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    phone VARCHAR(15) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'client' CHECK (role IN ('client', 'admin')),
    is_owner BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    name VARCHAR(100),
    birth_date DATE,
    comment TEXT,
    INDEX idx_phone (phone),
    INDEX idx_role (role),
    INDEX idx_is_owner (is_owner)
);
CREATE UNIQUE INDEX idx_unique_owner ON users (is_owner) WHERE is_owner = TRUE;
```

---

## 6. Логирование (Аудит)

```sql
CREATE TABLE password_logs (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR(50) NOT NULL,  -- 'login_success', 'login_failed', 'password_change', 'password_reset'
    phone VARCHAR(15),
    ip_address VARCHAR(45),
    user_agent TEXT,
    timestamp TIMESTAMP NOT NULL DEFAULT NOW()
);
```

- При 5 неудачных попытках с одного IP за 15 минут — блокировка на 15 минут.
- Реализовать через Redis или отдельную таблицу failed_attempts.

---

## 7. Восстановление паролей

| Сценарий | Решение |
|----------|---------|
| Клиент забыл пароль | Администратор сбрасывает на последние 2 цифры номера |
| Администратор забыл пароль | Директор сбрасывает через «Технические настройки» |
| Директор забыл пароль | Только через мастер-пароль |
| ВСЕ забыли пароли | Мастер-пароль → директор сбрасывает всем администраторам |

---

## 8. Примеры API

### 8.1. Логин
```
POST /api/login
Content-Type: application/json
{"phone": "+7 (999) 333-44-55", "password": "55"}

→ {"success": true, "token": "...", "role": "client", "is_owner": false, "redirect_url": "/client/dashboard"}
```

### 8.2. Смена пароля администратором
```
POST /api/admin/change-password
Authorization: Bearer {jwt}
{"old_password": "1111", "new_password": "2222"}

→ {"success": true, "message": "Пароль успешно изменён"}
```

### 8.3. Сброс пароля администратора (Только директор)
```
POST /api/admin/reset-password
Authorization: Bearer {jwt}  // is_owner=true
{"admin_id": 15, "new_password": "3333"}

→ {"success": true, "message": "Пароль администратора сброшен"}
```

---

## 9. Переменные окружения (.env)

```env
DB_HOST=localhost
DB_NAME=fitness_club
DB_USER=admin
DB_PASSWORD=secure_password
JWT_SECRET=very_long_secret_key_32chars_min
MASTER_PASSWORD=adminpas5
SYSTEM_ACTIVATION_CODE=7777
MAX_LOGIN_ATTEMPTS=5
LOGIN_BLOCK_TIME_MINUTES=15
```

---

## Справочные файлы

- `references/migration-sha256-to-bcrypt.md` — процесс миграции существующей SHA-256 системы на bcrypt + is_owner, включая SQL и Python код

## 10. Резюме для агента

«Реализовать систему аутентификации с четырьмя типами паролей:

1. Клиентский (2 цифры, последние 2 цифры номера, автоматическая генерация).
2. Административный (4 цифры, ручная установка директором, смена самим админом).
3. Директорский (4+ цифр, установка при активации, смена самим директором).
4. Мастер-пароль (произвольный, в .env, для экстренного доступа).

При входе проверять пароли в порядке приоритета: мастер-пароль → код активации → обычный пароль. Использовать bcrypt для хеширования. Хранить мастер-пароль ТОЛЬКО в .env. Уничтожать код активации после первого использования. Логировать все попытки входа и смены паролей».

## Reference files

- `references/migration-sha256-to-bcrypt.md` — процесс миграции существующей SHA-256 системы на bcrypt + is_owner, включая SQL и Python код
- `references/implementation-delta.md` — comparison of spec vs actual implementation in the «Тело в балансе» booking CRM

## 11. Авто-создание нового клиента (пробное занятие)

Если номер телефона НЕ НАЙДЕН в БД, а пароль = **последние 2 цифры** номера:
- Система создаёт нового user с role='client', хеширует пароль (bcrypt)
- Автоматически создаёт booking с is_trial=1, на следующий день, 10:00
- Возвращает is_new=true, message='Вы впервые у нас! Вам выдано пробное занятие'

## 12. Панель разработчика (только мастер-пароль)

Эндпоинты (требуют role='director' / is_owner=true):

| Endpoint | Описание |
|----------|----------|
| POST /api/v1/director/reset-database | Полный сброс БД (users, bookings, логи) |
| POST /api/v1/director/reset-setup-code | Сброс кода 7777 (аналог полного сброса) |
| GET /api/v1/director/admins | Список администраторов |
| POST /api/v1/director/admins | Создать администратора |
| DELETE /api/v1/director/admins/{id} | Уволить (is_active=0) |
| POST /api/v1/director/admins/{id}/reset-password | Сбросить пароль админа |

Фронтенд: админ/техническая страница → красная карточка с кнопками «Сбросить базу» и «Сбросить код 7777», двойное подтверждение.

## 13. Мастер-пароль с пустым номером

При master-пароле поле телефона может быть пустым. Система не создаёт запись в БД:
- user_id = "dev-" + uuid
- user_name = "Разработчик"
- role = admin, is_owner = true

## Pitfalls

### 3.6. Frontend: `is_owner` localStorage constant

The director is identified on the frontend by a combination of `role === 'admin'` AND `is_owner === true`. Since `is_owner` comes from the JWT token (not from the user object), it must be stored separately in localStorage:

```javascript
const LS_OWNER = 'fc_owner';  // stored as string 'true' or 'false'

// After login:
localStorage.setItem(LS_OWNER, res.is_owner === true ? 'true' : 'false');

// On logout AND stale-token cleanup:
localStorage.removeItem(LS_OWNER);

// Check function:
function isDirector() {
    return localStorage.getItem(LS_ROLE) === 'admin' 
        && localStorage.getItem(LS_OWNER) === 'true';
}
```

**Without this:** All `isDirector()` checks silently return false. Director-only UI (Technical page, teacher hiring, admin management) stays hidden even for logged-in directors. The user will report "нет возможности добавить нового тренера" or "нет кнопки Технические".

### 3.7. togglePwdVisibility must be globally accessible

The password visibility toggle function is called via `onclick` HTML attributes. Functions called from `onclick="fn(...)"` MUST be globally accessible (on `window`). If placed inside a `(function() { ... })()` IIFE, they will be undefined at call time. Solution: define the toggle function OUTSIDE the IIFE, before it.
