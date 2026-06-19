# Reg.ru Setup Session (10 June 2026) — Complete

## Account Created & Verified

- **Registrar**: Reg.ru (reg.ru)
- **Login/Email**: magilanss80@gmail.com
- **Password**: stored in Vault as `regru_account.password`
- **Alternative password (API)**: stored in Vault as `regru_account.alt_password` = `Aybuqelkz`
- **Email status**: ✅ Confirmed (user clicked confirmation link)
- **Account owner**: Андрей (he explicitly granted permission to use this email)
- **API IP whitelist**: NOT yet added — server IP 91.132.57.16 needs to be added to Настройки API → Диапазоны IP-адресов. Without this, API returns `ACCESS_DENIED_FROM_IP`

## Account Registration Flow (captured live)

1. User went to reg.ru → clicked "Войти" → "Регистрация"
2. Entered email: magilanss80@gmail.com
3. Received welcome email with password: C5_2xKcU
4. User clicked "Подтвердить email" (important step!)
5. User clicked "Перейти в Личный кабинет" in the email
6. User navigated to Настройки → API (NOT "Security" or separate API menu)
7. User set Альтернативный пароль → "Aybuqelkz"
8. IP whitelist section was visible but user didn't add IP yet → this blocks API calls

## IP Whitelist Complete (10 June 2026)

- **IP whitelisted**: ✅ 91.132.57.16 added by user via Reg.ru Настройки API → Диапазоны IP-адресов → Добавить IP
- **API confirmed working**: ✅ `nop` returns success, `domain/get_prices` returns price list
- **Alternative password note**: User tried numeric password first (1144115266), then `A6b8q3lkz` → `A6b7q3lkz`, but these failed. The working auth is:
  - **Main account password**: `C5_2xKcU` (works for API)
  - The alternative password `Aybuqelkz` was not tested after IP whitelist — main password was used.
  - Lesson: if a user sets a numeric alt password, they may confuse letters. Default to main password for API auth.

## Verified Prices (from API)

From `domain/get_prices` on 10 June 2026:
- `.info` — **559 ₽**/год reg, max 10 years, IDN supported
- `.com` — **1 792 ₽**/год reg, max 10 years
- `.ru` — **169 ₽**/год reg, 1 year max
- `.su` — **669 ₽**/год reg, 1 year max, IDN supported
- `.рф` — **169 ₽**/год reg, 1 year max

## Where to Find API Settings in Reg.ru

1. Login → click top-right profile icon/email → "Настройки"
2. In the settings menu, find and click "API" (NOT "Безопасность")
3. Three sections:
   - **Альтернативный пароль** — click "Настроить", set a password (this IS the API auth password)
   - **Диапазоны IP-адресов** — click "+ Добавить IP", enter the server IP
   - **Аутентификация по SSL** — optional for production

## Completed Steps and Next Steps

### ✅ Done
1. ✅ IP 91.132.57.16 whitelisted
2. ✅ API works with main account password C5_2xKcU
3. ✅ Prices verified: .info = 559₽, .com = 1792₽
4. ✅ API query format confirmed: form-encoded POST (`-d` params) works; JSON body gives NO_AUTH

### Next Steps
1. Check account balance: need at least 559 ₽ for .info or 1792 ₽ for .com
2. Register domain (skip domain/check — it's reseller-only)
3. Configure DNS A-record → 91.132.57.16
4. Set up Caddy on server

## Critical Lesson: API Request Format

Reg.ru API v2 accepts **form-encoded POST data** (`-d` params), NOT JSON body. If you send JSON body, you get:
```json
{"error_code": "NO_AUTH", "error_text": "No authorization mechanism selected"}
```
The fix is to use `-d 'username=...' -d 'password=...'` format with curl, not a JSON payload.

## Other Accounts

- **Timeweb cm35768** — 14,048 ₽ balance (bonus, not real deposits). NOT used for domain registration (no API without support ticket). Reserved for future hosting needs.
- **Registrar for future**: Reg.ru (ready) or Beget (user knows it).

## Domain Zone Decision (Approved by User)

- **.info** — ~500-700 ₽/year, no Gosuslugi required, fits well
- **.com** — ~1100 ₽/year, no Gosuslugi required, more international
- **.ru / .рф** — AVOID from Sept 2026 (mandatory Gosuslugi ID)
