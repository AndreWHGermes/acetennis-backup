# EastAI / TokenDance — китайский LLM API-агрегатор

**Тип:** API-ключ (Bearer token)
**Базовый URL:** `https://token.eastai.com`
**Движок:** [New API](https://github.com/Calcium-Ion/new-api) — open-source LLM Gateway (форк One API)
**Документация:** https://www.newapi.ai/en/docs (полная API Reference: Model List, Chat, Completions, Embeddings, Rerank, Audio, Images, Video)
**Apifox Playground:** https://www.newapi.ai/en/docs (вкладка API Reference → кнопка Apifox Playground)
**Модели:** GPT-4o-mini, Claude Sonnet 4-6, DeepSeek V4 Flash/Pro, GLM-5-Turbo, Doubao Seedance 2.0, Dreamina Seedance 2.0 и др. (полный список — через `GET /v1/models`)

## Архитектура

EastAI (TokenDance) работает на **New API** — это полноценный LLM Gateway с открытым исходным кодом. API полностью OpenAI-совместим. Никакого "нестандартного" формата вызова нет — это стандартный OpenAI `/v1/chat/completions`.

## API Endpoints

### Список моделей
```bash
GET https://token.eastai.com/v1/models
Authorization: Bearer sk-xxxxxx
```
Возвращает OpenAI-формат: `{"object":"list","data":[{"id":"gpt-4","object":"model",...}]}`

### Чат-комплекшн
```bash
POST https://token.eastai.com/v1/chat/completions
Content-Type: application/json
Authorization: Bearer sk-xxxxxx

{
  "model": "gpt-4o-mini",
  "messages": [{"role": "user", "content": "hi"}],
  "max_tokens": 10
}
```

### Другие эндпоинты (OpenAI-совместимые)
- `POST /v1/completions` — текстовая генерация
- `POST /v1/embeddings` — эмбеддинги
- `POST /v1/moderations` — модерация

## Альтернативные протоколы (для make.com и других платформ)

New API поддерживает несколько форматов аутентификации, которые определяются по заголовкам:

| Протокол | Заголовки | Пример |
|----------|-----------|--------|
| **OpenAI** | `Authorization: Bearer sk-...` | Стандартный |
| **Anthropic** | `x-api-key: sk-...` + `anthropic-version: 2023-06-01` | Для Claude-формата |
| **Gemini** | `x-goog-api-key: ...` или query param `?key=...` | Для Google-формата |

API сам определяет формат ответа по переданным заголовкам — не нужно указывать отдельный эндпоинт.

## Веб-интерфейс (панель управления)

**Важно:** панель управления находится НЕ по адресу `/login` или `/admin` (они отдают 404).

**Рабочий путь:**
1. Открыть https://token.eastai.com/ (корень — лендинг, на китайском)
2. Нажать кнопку **"登录"** (Login) в навигации
3. Откроется форма Sign in на английском

**Попытки входа (аккаунт Lingjuan Li):**

| Дата | Логин | Пароль | Результат |
|------|-------|--------|-----------|
| 26.06 | `linjuan` | `LingJuan123` | ❌ Не прошёл (неверный пароль или забанен) |
| 27.06 | `linjuan` | `LingJuan123` | ❌ "Username or password is incorrect, or user has been banned" |
| 27.06 | `linjuan` | `123` | ❌ "Password must be at least 8 characters long" (клиентская валидация) |

**Вывод:** аккаунт `linjuan` либо забанен, либо пароль изменён. Нужен новый аккаунт или восстановление доступа.

## Аутентификация

Формат ключа: `sk-...` (OpenAI-стиль) или `tx-...` (как показано в коде на лендинге).
Ключ в vault ключ `ea01` хранился как `value=sk-gJK...o4GP` — префикс `value=` от vault, сам ключ `sk-...`.

**Пароль: минимум 8 символов** — клиентская валидация на странице входа.

## Итоги тестирования

| Дата | Статус | Детали |
|------|--------|--------|
| 26.06 | 🟡 Ключ живой, модели пустые | Аутентификация OK, но все модели возвращают ошибку о пустой группе (нет доступных каналов) |
| 27.06 | 🔴 Invalid token | Все сохранённые ключи (`sk-4tk...Ngpa`, `sk-gJK...o4GP`) невалидны |
| 27.06 | 🔴 Логин заблокирован | `linjuan / LingJuan123` — неверный пароль или аккаунт забанен |

## Модели и группы (устаревшая информация 26.06)

EastAI использует концепцию **групп** (distributor → group). У ключа есть группа по умолчанию (обычно `default`), которая пуста, если в неё не добавлены каналы/модели.

Тестировались:
- **X-Group header:** `default`, `groupable`, `yunzhou` — ни одна не дала доступа к моделям
- **Префикс в имени модели:** `Default/gpt-4o-mini`, `Groupable/claude-sonnet-4-6`, `Yunzhou/gpt-4o-mini` — тоже пусто
- **Формат с двоеточием:** `default:gpt-4o-mini` — пусто

**Важно:** эти эксперименты с группами были на старом ключе (26.06). После получения нового ключа нужно сначала вызвать `GET /v1/models` — он покажет реально доступные модели по подписке.

## Выводы (по состоянию на 27.06)

1. ✅ **API полностью OpenAI-совместим** — нестандартного формата нет, make.com просто использует обычный OpenAI connector
2. ❌ **Ключи истекли** — и `sk-4tk...` и `sk-gJK...` возвращают Invalid token
3. ❌ **Логин `linjuan / LingJuan123`** — аккаунт забанен или пароль неверный
4. ❌ **Веб-панель работает** (корень + кнопка "登录"), но войти нечем
5. 🔴 **Нужен свежий токен** — либо восстановить доступ к `linjuan`, либо зарегистрировать новый аккаунт

## Процедура: что делать со свежим токеном

```bash
# 1. Проверить токен и получить список моделей
curl -s https://token.eastai.com/v1/models \
  -H "Authorization: Bearer НОВЫЙ_ТОКЕН"

# 2. Протестировать чат
curl -s https://token.eastai.com/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer НОВЫЙ_ТОКЕН" \
  -d '{"model":"gpt-4o-mini","messages":[{"role":"user","content":"hi"}]}'

# 3. Подключить как провайдера в Hermes
# Добавить в .env или config.yaml:
# EASTAI_API_KEY=НОВЫЙ_ТОКЕН
# EASTAI_BASE_URL=https://token.eastai.com
```

## Полезные ссылки

- EastAI / TokenDance: https://token.eastai.com
- New API GitHub: https://github.com/Calcium-Ion/new-api
- New API документация: https://www.newapi.ai/en/docs
- New API Docs (Redirect): https://docs.newapi.pro/en/docs
- Альтернативы: DeepSeek напрямую (уже настроен), SillyFox (требует отдельного ключа)