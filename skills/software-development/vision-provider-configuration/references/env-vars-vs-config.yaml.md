# AUXILIARY_VISION_* env vars vs config.yaml

## Проблема

На сервере acetennis.ru `AUXILIARY_VISION_*` env-переменные установлены в `/opt/data/.env`:
```
AUXILIARY_VISION_PROVIDER=openai
AUXILIARY_VISION_MODEL=gemini-2.5-flash
AUXILIARY_VISION_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
AUXILIARY_VISION_API_KEY=AQ.Ab8...8WvA
```

Но Hermes не читает их напрямую. `_resolve_task_provider_model()` в `agent/auxiliary_client.py` читает только из `config.yaml` (через `_get_auxiliary_task_config()`). Без `~/.hermes/config.yaml` DEFAULT_CONFIG ставит `auxiliary.vision.provider: auto`, авто-детект пробует основную модель (DeepSeek, без vision) → ошибка `unknown variant 'image_url'`.

## Корень

En vars ставятся в `cli.py` (строки 694-704) из config.yaml → env, а не наоборот:
```python
for task_key, env_map in auxiliary_task_env.items():
    task_cfg = auxiliary_config.get(task_key, {})
    prov = str(task_cfg.get("provider", "")).strip()
    if prov and prov != "auto":
        os.environ[env_map["provider"]] = prov
```

Но `_get_auxiliary_task_config("vision")` → `load_config()` → `_load_config_impl()` читает config.yaml, а не env vars.

`_expand_env_vars()` расширяет `${VAR}` только внутри существующих значений config.yaml, не читает env vars как новые ключи.

## Решение

Создать `~/.hermes/config.yaml` с auxiliary.vision:

```yaml
auxiliary:
  vision:
    provider: custom
    model: gemini-2.5-flash
    base_url: https://generativelanguage.googleapis.com/v1beta/openai/
    api_key: "${GOOGLE_API_KEY}"
    timeout: 120
```

После создания — `/reset` для перезагрузки конфига.

Вариант через CLI (создаёт config.yaml автоматически):
```bash
hermes config set auxiliary.vision.provider openai
hermes config set auxiliary.vision.model "gemini-2.5-flash"
hermes config set auxiliary.vision.base_url "https://generativelanguage.googleapis.com/v1beta/openai/"
hermes config set auxiliary.vision.api_key "${GOOGLE_API_KEY}"
```

## Проверка

```python
from hermes_cli.config import _LOAD_CONFIG_CACHE, load_config
_LOAD_CONFIG_CACHE.clear()

cfg = load_config()
vision = cfg.get("auxiliary", {}).get("vision", {})
print("vision config:", dict(vision))

from agent.auxiliary_client import resolve_vision_provider_client
provider, client, model = resolve_vision_provider_client(
    provider=None, model=None, base_url=None, api_key=None, async_mode=False
)
print(f"Resolved: provider={provider}, model={model}, client_ok={client is not None}")
```

Ожидаемый вывод:
```
vision config: {'provider': 'openai'|'custom', 'model': 'gemini-2.5-flash', 'base_url': 'https://...', 'api_key': '...', ...}
Resolved: provider=custom, model=gemini-2.5-flash, client_ok=True
```

## История

- 27.06.2026 — обнаружено при попытке посмотреть скриншоты. Фёдор сообщил о белых кругах на слайдерах. Андрей потребовал починить "скриншоты не работают". Создан config.yaml, найден корень (env vars без config не читаются).
