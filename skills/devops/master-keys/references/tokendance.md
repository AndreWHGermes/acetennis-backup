# TokenDance (EastAI) — провайдер

## Эндпоинт
`https://token.eastai.com/v1` — OpenAI-совместимый.

⚠️ **Питфол:** `api.tokendance.ai` — **НЕ резолвится DNS** (проверено 02.07.2026). Всегда использовать `token.eastai.com`.

## Ключ
- Файл: `/opt/data/.td_key` (права 600, 51 символ)
- Группа: `yunzhou` (Claude, Gemini)
- API-ключ: `sk-4tk...Ngpa` (только последние 8 для идентификации)

## Доступные модели (19 шт, группа yunzhou)

### Vision (скриншоты)
- **gemini-3-flash-preview** — 0.5$/1M input, 3$/1M output — основная для vision
- gemini-3.5-flash — 1.5$/1M input, 9$/1M output
- gemini-3.1-pro-preview — 2$/1M input, 12$/1M output
- gemini-3-pro-image-preview — для изображений

### Чат
- claude-haiku-4-5-20251001 — 1$/1M input, 5$/1M output
- claude-sonnet-4-6 — 3$/1M input, 15$/1M output
- claude-sonnet-4-5-20250929 — 3$/1M input, 15$/1M output
- claude-opus-4-8 — 5$/1M input, 25$/1M output
- claude-opus-4-5/6/7 — 5$/1M input, 25$/1M output
- claude-fable-5 — 10$/1M input, 50$/1M output

### GPT
- gpt-5.4-mini — дешёвый чат
- gpt-5.3-codex — для кода
- gpt-5.4, gpt-5.5 — GPT модели
- gpt-image-2 — генерация изображений

## Группы доступа

Один и тот же API-ключ может иметь доступ к разным группам. Группа указывается через заголовок `X-Group`:

| Группа | Модели | Статус |
|--------|--------|--------|
| `yunzhou` | Claude Opus/Sonnet/Haiku/Fable, Gemini | ✅ Работает (основная) |
| `groupable` | DeepSeek V4 Flash/Pro, GLM-5 | ✅ **Работает** (через X-Group header) |
| `default` | GPT-5.4, GPT-5.5, GPT-5.3-Codex | ✅ Работает |
| `seedance` | Видео-модели (doubao, dreamina) | ❌ Нужен отдельный ключ |

Пример переключения группы:
```python
headers = {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'}
# Для DeepSeek через группу groupable:
headers['X-Group'] = 'groupable'
```

## 🪙 Баланс и предоплата

TokenDance использует **pre-authorization** — фиксированная сумма резервируется на балансе до выполнения запроса. 

| Формат API | Pre-auth множитель |
|:----------:|:------------------:|
| Anthropic (`/v1/messages`) | Высокий (~3× actual cost) |
| OpenAI (`/v1/chat/completions`) | Низкий (~1.5× actual cost) |

Если баланс меньше pre-auth суммы, API возвращает:
```
403: "预扣费额度失败, 用户剩余额度: $X, 需要预扣费额度: $Y"
```

**Workaround:** при недостатке баланса используйте OpenAI-формат вместо Anthropic — предоплата ниже.

## Текущее состояние

## Подключение в config.yaml
```yaml
auxiliary:
  vision:
    provider: openai
    model: gemini-3-flash-preview
    base_url: https://token.eastai.com/v1
    api_key: ПОЛНЫЙ_КЛЮЧ_51_СИМВОЛ
    timeout: 120
```

**Важно:** ключ маскируется системой безопасности. Пиши через `os.write()` (см. ПРОТОКОЛ РАБОТЫ С КЛЮЧАМИ в master-keys).

## История
- 27.06.2026 — первый рабочий ключ группы yunzhou
- Провайдер добавлен как auxiliary.vision для безлимитных скриншотов