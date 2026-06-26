# Kie.ai API Reference v2.0 — Image Generation (26.06.2026)

## 🎯 Главное открытие

Kie.ai — это **ДВЕ разных платформы в одном API**:

| Тип | Эндпоинт | Что делает | Статус |
|-----|---------|-----------|--------|
| 🖼️ **Image** | `POST /api/v1/playground/createTask` | Генерация изображений (Nano Banana) | ✅ Работает |
| 🎵 **Music** | `POST /api/v1/generate` | Генерация музыки (Suno AI) | ⚠️ Работает, дорого |

**Источник:** GitHub — `andrewlwn77/kie-ai-mcp-server` (TypeScript, MCP сервер). Код TypeScript — самый точный источник, docs могут отставать.

---

## 🖼️ IMAGE GENERATION (playground API)

### Правильный эндпоинт

```text
POST /api/v1/playground/createTask
GET  /api/v1/playground/recordInfo?taskId={taskId}
```

**НЕ использовать:** `POST /api/v1/jobs/createTask` (callback не приходит, потрачено 52 cred впустую).

### Формат запроса

```json
{
  "model": "google/nano-banana",
  "input": {
    "prompt": "A modern wooden staircase with glass railings..."
  }
}
```

**Параметры:**
- `model` — `google/nano-banana` (единственная проверенная image-модель)
- `input.prompt` — описание на английском, до 1000 символов
- **callbackUrl НЕ НУЖЕН** — результат забирается через polling

### Ответ на createTask

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "taskId": "hex...",
    "recordId": "hex..."
  }
}
```

### Polling (recordInfo)

```text
GET /api/v1/playground/recordInfo?taskId={taskId}
```

Статусы: `waiting` → `success` / `FAILED`. Обычно 9-15 секунд.

**Успешный ответ:**
```json
{
  "code": 200,
  "data": {
    "state": "success",
    "resultJson": "{\"resultUrls\":[\"https://tempfile.aiquickdraw.com/workers/nano/image_xxx.png\"]}",
    "creditsConsumed": 4.0,
    "costTime": 15
  }
}
```

### Скачивание результата

**⚠️ CDN блокирует urllib** — `tempfile.aiquickdraw.com` возвращает 403 на Python urllib.
Используй curl с заголовками:

```bash
curl -sL -o output.png \
  -H "User-Agent: Mozilla/5.0" \
  -H "Referer: https://api.kie.ai/" \
  "https://tempfile.aiquickdraw.com/workers/nano/image_xxx.png"
```

### Цены

| Модель | Credits | USD |
|--------|---------|-----|
| google/nano-banana (1K) | **4** | $0.02 |
| gpt-image-2 (1K) | 6 | $0.03 |
| gpt-image-2 (2K) | 10 | $0.05 |
| Flux-2 Flex (1K) | 14 | $0.07 |

1 credit = $0.005.

### Аккаунты (26.06.2026)

| Аккаунт | Баланс | playground image API |
|---------|--------|-------------------|
| Magilan SS | **24 cred** | ✅ Работает |
| Андрей | **0.5 cred** | ❌ Пустой |

---

## 🎵 MUSIC GENERATION (generate API)

Используется ТОЛЬКО если явно нужно сгенерировать музыку/трек.

```text
POST /api/v1/generate
```

Модели: V3_5, V4, V4_5 (24 cred), V5 (68+ cred) — все Suno AI chirp-auk.

---

## ❌ Мёртвые эндпоинты (не использовать)

| Эндпоинт | Потрачено | Причина |
|----------|-----------|---------|
| `POST /api/v1/jobs/createTask` | 52 cred | Callback не приходит никогда |
| `POST /api/v1/generate` с image-моделями | 84 cred | Музыкальный эндпоинт, не image |
| Extended ключ (027f7...) | — | 401 Unauthorised |

---

## 🔬 Методология исследования API

Пользователь явно потребовал этот порядок:

1. **GitHub** → SDK, клиенты, MCP серверы, примеры кода TypeScript/Python
2. **Документация** → официальные docs (kie.ai/docs)
3. **Web search** → статьи, туториалы, чужой опыт
4. **Тест с 1 cred** → curl, минимальная проверка
5. **Интеграция** → только после подтверждения эндпоинта

**Цена нарушения:** 144 credits на неправильные эндпоинты.
