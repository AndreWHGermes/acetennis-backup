# Key Test Matrix — 25.06.2026

Complete test results from daily verification. Update after each run.

## Active (working)

| Key ID | Provider | Type | Test Endpoint | Method | Result |
|--------|----------|------|---------------|--------|--------|
| ds01 | DeepSeek | api | `GET https://api.deepseek.com/models` | Bearer | ✅ v4-flash, v4-pro |
| google-gemini | Google | api_key | `GET ...models?key={KEY}` | Query param | ✅ 50 models |
| gh02 | GitHub | api_key | `GET https://api.github.com/user` | Bearer | ✅ AndreWHGermes |
| google_anres87 | Google SMTP | app_password | `smtp.gmail.com:587` | LOGIN | ✅ Success |
| regru_account | Reg.ru | basic_auth | `POST /api/regru2/nop` | Form-encoded | ✅ success |

## Inactive (broken/obfuscated)

| Key ID | Provider | Issue | Action Needed |
|--------|----------|-------|---------------|
| tg_main | Telegram | `8751647587:***` — obfuscated, 14 chars | Full token via `🔑 tg_main=...` |
| tg_office | Telegram | `8745439816:***` — obfuscated, 14 chars | Full token via `🔑 tg_office=...` |
| tg_voice | Telegram | `PLACEHOLDER_VOICE_BOT` — never set | Token from @BotFather |
| ea01 | EastAI | `value=sk-gJK...o7DL` — 401 Invalid token | New key from EastAI |
| gh01 | GitHub | `ghp_Jm...jX2I` — obfuscated, 13 chars | New PAT or delete |
| google_magilanss80 | Google SMTP | `PLACEHOLDER_MAGILANSS` | App Password needed |
| server_root | SSH | `PLACEHOLDER_ROOT_PWD` | Real password needed |

## Placeholder (not real keys)

td00–td06: `type=api_key` — stub entries, no provider, no description. Safe to ignore or delete.

## Missing from vault

- **OpenRouter** — balance $0 since 15.06.2026, key not stored
- **Yonote API** — may not need separate key (works via MCP)
