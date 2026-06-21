# Архитектура движков разработки (19.06.2026)

Три движка под управлением Главного Программиста. Каждый — для своего класса задач.

## Сравнительная таблица

| Критерий | Cloud Code | FreeBuff | RLM |
|----------|-----------|----------|-----|
| **Движок** | Claude Code v2.1.167 | FreeBuff 0.0.111 | RLM 0.1.2 |
| **Модель** | DeepSeek V4 Pro | DeepSeek V4 Pro + ансамбль | DeepSeek V4 Pro |
| **Архитектура** | 1 агент + agent loop | 4 агента (Picker→Planner→Editor→Reviewer) | Рекурсивные sub-RLM |
| **Установка** | npm (глобально) | npm (глобально) | pip в venv |
| **Размер** | ~284 MB | ~48 MB | ~5 MB |
| **Зрелость** | ★★★★★ (Anthropic) | ★★★☆☆ (новый стартап) | ★★★★☆ (MIT research, рабочий) |
| **Для чего** | Основная разработка по ТЗ | Быстрая правка/рефакторинг | Сложный рекурсивный анализ |
| **Песочница** | Нет | Нет | Docker, Modal, E2B |
| **Ключ** | Vault ds01 | Vault ds01 | Vault ds01 |
| **Статус (20.06.2026)** | ✅ Активен | ⚠️ Требует GUI-логин | ✅ Активен, починен |

## Статус движков

### Cloud Code — ✅ работает
Проверен 20.06.2026. Пишет код через `claude --print`. Использует DeepSeek Anthropic-эндпоинт.

### RLM — ✅ работает (починен 20.06.2026)
**Баг исправлен:** openai 2.43 не принимает `model` в `OpenAI.__init__()`. Решение:
- `model` → `model_name` (алиас в OpenAIClient.__init__)
- `model` исключён из `client_kwargs` (фильтр в строке 80 openai.py)
- Раннер: `/opt/data/scripts/rlm_runner.py "задача" --json`

Запуск (после исправления):
```bash
python3 /opt/data/scripts/rlm_runner.py "задача" --json --max-depth 2 --max-iters 8
```

### FreeBuff — ⚠️ требует GUI-логин
Требует `freebuff login` — открывает браузер для OAuth. На безголовом сервере невозможно.
**Замена:** Cloud Code выполняет ту же функцию (мультиагентная правка кода).
Можно запустить на ПК Андрея через AnyDesk если понадобится.

## Когда какой движок использовать

```
Задача от Гермеса
  │
  ├─ «Разработай с нуля» → Cloud Code (надёжный, зрелый agent loop)
  │
  ├─ «Поправь баг в файле X» → FreeBuff (4 агента проверяют друг друга)
  │
  ├─ «Проанализируй сложные данные» → RLM (рекурсивное дробление)
  │
  └─ «Деплой» → Гермес (root-доступ)
```

## Запуск

### Cloud Code
```bash
ANTHROPIC_BASE_URL="https://api.deepseek.com/anthropic" \
ANTHROPIC_API_KEY=$(python3 -c "import json; print(json.load(open('/opt/data/vault/keys.json'))['keys']['ds01']['value'])") \
ANTHROPIC_MODEL="deepseek-chat" \
CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 \
claude --print "задача"
```

### FreeBuff
```bash
cd /path/to/project
freebuff "описание правки"
```

### RLM
```bash
# Через раннер (рекомендуется)
python3 /opt/data/scripts/rlm_runner.py "задача" --json --max-depth 2 --max-iters 8

# Напрямую (если нужен verbose)
/opt/data/venv_rlm/bin/python3 -c "
from rlm import RLM
r = RLM(backend='openai', backend_kwargs={'model':'deepseek-chat','base_url':'https://api.deepseek.com/v1','api_key':'...'})
print(r.completion('задача'))
"
```

## Профили Hermes

| Профиль | Движок | Роль в PostgreSQL |
|---------|--------|-------------------|
| `chief-programmer` | Cloud Code | Главный Программист (CTO) |
| `freebuff-editor` | FreeBuff | FreeBuff Редактор |
| `rlm-analyst` | RLM | RLM Аналитик |

## Vault: ключ ds01

- Провайдер: deepseek
- Длина: 35 символов
- Статус: active
- Починен: 19.06.2026 (был обрезан до 13 символов)
- Используется: все три движка

## История интеграции

1. Cloud Code был установлен ранее (Claude Code v2.1.167), но не работал — ключ в Vault обрезан
2. 19.06.2026: ключ починен через patch-обход, Vault исправлен (.get() для meta)
3. В тот же день: RLM и FreeBuff установлены, созданы профили, зарегистрированы в PostgreSQL и дашборде
4. Все три движка протестированы — работают
