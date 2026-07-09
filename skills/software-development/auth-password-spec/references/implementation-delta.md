# Implementation delta: Spec vs Current (Тело в балансе CRM)

Date: 2026-07-08 (updated after session 2)
System: Booking CRM at /opt/data/builder/server.py
Frontend: /opt/data/builder/tele-v-balance/

## Matches spec ✅

| Spec item | Status |
|-----------|--------|
| Client password = last 2 digits of phone | ✅ |
| Admin password = 4 digits | ✅ |
| Director created via first-run (7777) | ✅ |
| Master password in .env, not in DB | ✅ |
| Priority: master → activation → normal | ✅ |
| Activation code destroyed after use | ✅ |
| 5 failed attempts → 15 min block | ✅ |
| Inactive admin blocking (`is_active`) | ✅ |
| One phone → two roles (client + admin) | ✅ |
| Password visibility toggle (👁) | ✅ |
| No password hints on login page | ✅ |

## Deviations ⚠️

| Spec | Current implementation |
|------|----------------------|
| bcrypt (12 rounds) | SHA-256 with random salt (no external deps at time). Later upgraded to bcrypt with SHA-256 fallback migration. |
| `admin` role + `is_owner` boolean | Originally `client/admin/director`. Migrated to `admin` + `is_owner`. |
| API endpoint `/api/login` | `/api/v1/auth/login` (frontend calls this path) |
| Response includes `redirect_url` | Redirect handled client-side by `redirectToCabinet()` |
| `password_logs` audit table | Added during migration. Logs all login attempts, master logins, password changes. |
| Phone normalization: `+7` prefix | Stores bare digits without `+`. Short codes (9999) pass through unchanged. |

## New features from session 2 (2026-07-08) 🆕

### New client auto-creation with trial
- Phone NOT in DB + password = last 2 digits → create user (role='client'), auto-book trial for next day 10:00
- Response includes `is_new: true`, `message: "Вы впервые у нас! Вам выдано пробное занятие"`
- Server endpoints: `/api/v1/auth/login` (same endpoint, expanded logic)
- Frontend: index.html handles `is_new` flag, shows toast and redirects

### Developer panel (reset DB/setup code)
- `POST /api/v1/director/reset-database` — full wipe (users, bookings, logs)
- `POST /api/v1/director/reset-setup-code` — wipe + reset 7777
- `GET /api/v1/director/admins` — list admins (for tech page)
- Frontend: technical.html has red card with reset buttons (double confirm)
- Only accessible with role='director' check (`_require_role(authorization, ["director"])`)

### Master password with empty phone
- `adminpas5` works with ANY phone (including empty string)
- No DB record created — virtual user_id = `"dev-" + uuid[:8]`, name = "Разработчик"
- Still returns JWT token with role=admin, is_owner=true

### 7777 first-run → director creation
- `must_change_password: true` in response triggers change-password form on login page
- Director's temporary password is `7777` (bcrypt-hashed)
- After password change, director uses new 4-digit password + phone to login
- If phone already exists in DB when 7777 is entered → error "Номер уже зарегистрирован"

## Missing from implementation ❌

- Password complexity validation for master password (user explicitly chose simple `adminpas5`)
- Redis for failed_attempts tracking (uses SQLite login_attempts table)
- Password change logging to `password_logs` (only login events logged)

## Notes

- The bcrypt migration was done live: old SHA-256 hashes verified on login, then auto-upgraded to bcrypt via `_migrate_to_bcrypt_if_needed()`
- Old JWT tokens with `role: "director"` still accepted via `_require_role` backward-compat check
- Director endpoints still use role-check `["director"]` in `_require_role` — now resolved via `is_owner` token field
- The login module is ~190 lines in server.py (lines 449-638)
- `togglePwdVisibility` was moved to global scope (outside IIFE) to fix onclick not found
